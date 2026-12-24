"""
任务生命周期核心模型

任务不是一张纸。
任务有出生、成长、被挑战、被批准、被遗忘。

统一任务格式 + 状态流转 + 热度/死亡机制。
"""

import json
import os
import re
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Iterable, Optional

from core.task_admission import duplicate_task, validate_admission
from core.civilization_map_reference import admission_envelope, same_admission_intent, same_canonical_object
from core.execution_discipline import (
    build_execution_discipline,
    execution_gate,
    ensure_execution_discipline,
    record_checkpoint,
    record_event,
)
from core.delivery_protocols import (
    ensure_task_protocols,
    protocol_errors,
    validate_release_receipt,
)
from core.mirror_constitution import validate_data_boundary
from core.task_ledger import (
    LEDGER_COUNTERS,
    LedgerDriftError,
    LedgerError,
    append_entry,
    counter_values,
    ensure_baseline,
    prior_counters,
    replay,
    write_port_gate,
)
from collections import defaultdict


TASK_STATUSES = [
    "pending",
    "active",
    "blocked",
    "review",
    "approved",
    "archived",
    "rejected",
    "graveyard",
]

STATUS_DIRS = {
    "pending": "pending",
    "active": "active",
    "blocked": "blocked",
    "review": "review",
    "approved": "approved",
    "archived": "archived",
    "rejected": "rejected",
    "graveyard": "graveyard",
}

PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
FAILURE_TYPES = ("retryable", "permanent", "manual_gate", "external_condition")

ALLOWED_TRANSITIONS = {
    "pending": {"active", "blocked", "rejected", "graveyard"},
    "active": {"pending", "blocked", "review", "rejected", "graveyard"},
    "blocked": {"pending", "rejected", "graveyard"},
    "review": {"pending", "active", "approved", "blocked", "rejected", "graveyard"},
    "approved": {"archived", "rejected"},
    "rejected": {"graveyard"},
    "archived": set(),
    "graveyard": set(),
}

# Content fields whose silent rewrite would change what the record claims.
# Status is deliberately absent: it is audited as a transition by _transition.
# Timestamps and bookkeeping are absent because `touch()` updates them on every
# write by design and would otherwise make every update look like a rewrite.
_AUDITED_CONTENT_FIELDS = (
    "title",
    "hypothesis",
    "priority",
    "result",
    "guardian_decision",
    "tags",
    "references",
    "depends_on",
    "failure_reason",
    "blocked_reason",
    "assignee",
)

# Fields that grow by append. A note, a piece of evidence or a counterexample
# being added is the system recording what it just did, and every such write
# carries a timestamp inside the entry itself - so the entry list is already the
# record. Treating "one more note" as a rewrite produced this on live data:
# RQ-20261018-281 reached 20 rows in under an hour, half its audit log, with
# every row saying the same thing. That is not evidence of tampering, it is
# evidence that the guard is wrong about what it is watching. What matters here
# is a rewrite of what was already said: changing a hypothesis, a result, or a
# verdict after the fact.
_APPEND_ONLY_FIELDS = (
    "evidence",
    "counter_examples",
    "validation_notes",
    "research_notes",
    "outputs",
)


def _is_pure_append(before, after) -> bool:
    """True when `after` is `before` plus new entries, with nothing altered.

    Works for lists of dicts by identity of the leading entries, and for dicts
    by requiring every pre-existing key to keep its exact value. A rewrite that
    happens to lengthen the container fails this and is audited.
    """
    if isinstance(before, list) and isinstance(after, list):
        return len(after) >= len(before) and after[: len(before)] == before
    if isinstance(before, dict) and isinstance(after, dict):
        return len(after) >= len(before) and all(
            key in after and after[key] == value for key, value in before.items()
        )
    return False


# The class a task gets when its caller says nothing. Kept as a named constant
# because "was this label chosen or inherited" is now answerable, and that
# question is the one the audit had to guess at.
_DEFAULT_DATA_CLASS = "PRIVATE"


def _rewritten_fields(stored: "Task", incoming: "Task") -> list:
    """Names of the content fields that were rewritten, not merely appended to.

    Returns [] when nothing was rewritten, so the dominant production path -
    a lease renewal, a heartbeat refresh, or a note being added to a task in
    flight - stays silent rather than logging a row on every write.
    """
    changed = []
    for field in _AUDITED_CONTENT_FIELDS:
        before = getattr(stored, field, None)
        after = getattr(incoming, field, None)
        if before == after:
            continue
        if before in (None, [], {}, "") and after in (None, [], {}, ""):
            continue
        changed.append(field)
    for field in _APPEND_ONLY_FIELDS:
        before = getattr(stored, field, None)
        after = getattr(incoming, field, None)
        if before == after:
            continue
        if before in (None, [], {}, "") and after in (None, [], {}, ""):
            continue
        if _is_pure_append(before, after):
            continue
        changed.append(field)
    return changed


class Task:
    """任务对象 — 有生命周期的活物"""

    def __init__(
        self,
        task_id: str,
        title: str,
        creator: str = "observer",
        status: str = "pending",
        priority: str = "medium",
        hypothesis: str = "",
        evidence: Optional[List] = None,
        counter_examples: Optional[List] = None,
        result: Optional[Any] = None,
        tags: Optional[List[str]] = None,
        references: Optional[List[str]] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
        last_referenced_at: Optional[str] = None,
        reference_count: int = 0,
        assignee: Optional[str] = None,
        research_notes: Optional[List] = None,
        validation_notes: Optional[List] = None,
        guardian_decision: Optional[str] = None,
        depends_on: Optional[List[str]] = None,
        blocked_reason: Optional[str] = None,
        parent_task: Optional[str] = None,
        outputs: Optional[Dict] = None,
        failure_reason: Optional[str] = None,
        retry_count: int = 0,
        audit_log: Optional[List] = None,
        selection_trace: Optional[List] = None,
        recursion_depth: int = 0,
        lease_owner: Optional[str] = None,
        lease_expires_at: Optional[str] = None,
        claim_id: Optional[str] = None,
        fencing_token: int = 0,
        block_type: Optional[str] = None,
        retry_after: Optional[str] = None,
        rework_count: int = 0,
        last_claimed_at: Optional[str] = None,
        unchanged_review_count: int = 0,
        consecutive_rework_claims: int = 0,
        starvation_age: int = 0,
        ledger: Optional[List] = None,
        ledger_seq: int = 0,
        **kwargs,
    ):
        self.task_id = task_id
        self.title = title
        self.creator = creator
        self.status = status if status in TASK_STATUSES else "pending"
        self.priority = priority if priority in PRIORITY_ORDER else "medium"
        self.hypothesis = hypothesis or ""
        self.evidence = evidence or []
        self.counter_examples = counter_examples or []
        self.result = result
        self.tags = tags or []
        self.references = references or []
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()
        self.last_referenced_at = last_referenced_at or datetime.now().isoformat()
        self.reference_count = reference_count
        self.assignee = assignee
        self.research_notes = research_notes or []
        self.validation_notes = validation_notes or []
        self.guardian_decision = guardian_decision
        self.review_count = kwargs.get("review_count", 0)
        self.depends_on = depends_on or []
        self.blocked_reason = blocked_reason or ""
        self.parent_task = parent_task or ""
        self.outputs = outputs or {}
        self.failure_reason = failure_reason or ""
        self.retry_count = retry_count
        self.audit_log = audit_log or []
        self.selection_trace = selection_trace or []
        self.recursion_depth = recursion_depth
        self.lease_owner = lease_owner or ""
        self.lease_expires_at = lease_expires_at or ""
        self.claim_id = claim_id or ""
        self.fencing_token = fencing_token
        self.block_type = block_type or ""
        self.retry_after = retry_after or ""
        self.rework_count = rework_count
        self.last_claimed_at = last_claimed_at or ""
        self.unchanged_review_count = unchanged_review_count
        self.consecutive_rework_claims = consecutive_rework_claims
        self.starvation_age = starvation_age
        self.ledger = list(ledger or [])
        self.ledger_seq = int(ledger_seq or 0) or len(self.ledger)
        supplied_data_class = str(kwargs.get("data_class") or "PRIVATE").strip().upper()
        self.data_class = supplied_data_class if supplied_data_class in {"PUBLIC", "CAPABILITY", "STRUCTURE", "PRIVATE", "CORE"} else "PRIVATE"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "creator": self.creator,
            "status": self.status,
            "priority": self.priority,
            "hypothesis": self.hypothesis,
            "evidence": self.evidence,
            "counter_examples": self.counter_examples,
            "result": self.result,
            "tags": self.tags,
            "references": self.references,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_referenced_at": self.last_referenced_at,
            "reference_count": self.reference_count,
            "assignee": self.assignee,
            "research_notes": self.research_notes,
            "validation_notes": self.validation_notes,
            "guardian_decision": self.guardian_decision,
            "review_count": getattr(self, "review_count", 0),
            "depends_on": self.depends_on,
            "blocked_reason": self.blocked_reason,
            "parent_task": self.parent_task,
            "outputs": self.outputs,
            "failure_reason": self.failure_reason,
            "retry_count": self.retry_count,
            "audit_log": self.audit_log,
            "selection_trace": self.selection_trace,
            "recursion_depth": self.recursion_depth,
            "lease_owner": self.lease_owner,
            "lease_expires_at": self.lease_expires_at,
            "claim_id": self.claim_id,
            "fencing_token": self.fencing_token,
            "block_type": self.block_type,
            "retry_after": self.retry_after,
            "rework_count": self.rework_count,
            "last_claimed_at": self.last_claimed_at,
            "unchanged_review_count": self.unchanged_review_count,
            "consecutive_rework_claims": self.consecutive_rework_claims,
            "starvation_age": self.starvation_age,
            "ledger": self.ledger,
            "ledger_seq": self.ledger_seq,
            "data_class": self.data_class,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(**data)

    def touch(self):
        self.updated_at = datetime.now().isoformat()

    def add_reference(self):
        self.reference_count += 1
        self.last_referenced_at = datetime.now().isoformat()
        self.touch()

    def add_evidence(self, evidence: str, source: str = ""):
        self.evidence.append({
            "content": evidence,
            "source": source,
            "added_at": datetime.now().isoformat(),
        })
        self.touch()

    def add_counter_example(self, example: str, source: str = ""):
        self.counter_examples.append({
            "content": example,
            "source": source,
            "added_at": datetime.now().isoformat(),
        })
        self.touch()

    def add_research_note(self, note: str, researcher: str = "researcher"):
        self.research_notes.append({
            "content": note,
            "researcher": researcher,
            "added_at": datetime.now().isoformat(),
        })
        self.touch()

    def add_validation_note(self, note: str, validator: str = "validator"):
        self.validation_notes.append({
            "content": note,
            "validator": validator,
            "added_at": datetime.now().isoformat(),
        })
        self.touch()

    def record_selection(
        self,
        decision_point: str,
        selected: str,
        alternatives: List[str] = None,
        reason: str = "",
        actor: str = "",
    ):
        self.selection_trace.append({
            "decision_point": decision_point,
            "selected": selected,
            "alternatives": alternatives or [],
            "reason": reason,
            "actor": actor,
            "at": datetime.now().isoformat(),
        })
        self.touch()

    def transition_to(self, new_status: str, actor: str = "", reason: str = ""):
        if new_status not in TASK_STATUSES:
            raise ValueError(f"无效状态: {new_status}")
        old_status = self.status
        self.status = new_status
        if old_status != new_status:
            self.audit_log.append({
                "event": "transition",
                "from": old_status,
                "to": new_status,
                "actor": actor,
                "reason": reason,
                "at": datetime.now().isoformat(),
            })
            self.touch()
        return old_status, new_status

    def age_days(self) -> int:
        created = datetime.fromisoformat(self.created_at.replace("Z", ""))
        return (datetime.now() - created).days

    def days_since_reference(self) -> int:
        last = datetime.fromisoformat(self.last_referenced_at.replace("Z", ""))
        return (datetime.now() - last).days


class TaskPool:
    def __init__(self, pool_dir: str):
        self.pool_dir = Path(pool_dir)
        self.lock_file = self.pool_dir / ".task_pool.lock"
        self._ensure_dirs()
        self.recover_incomplete_transitions()

    def _ensure_dirs(self):
        for status in TASK_STATUSES:
            (self.pool_dir / STATUS_DIRS[status]).mkdir(parents=True, exist_ok=True)

    def _remove_stale_lock(self) -> bool:
        try:
            raw_pid = self.lock_file.read_text(encoding="ascii").strip()
            pid = int(raw_pid)
        except (FileNotFoundError, OSError, UnicodeDecodeError, ValueError):
            try:
                age_seconds = time.time() - self.lock_file.stat().st_mtime
            except FileNotFoundError:
                return True
            if age_seconds < 60:
                return False
        else:
            if os.name == "nt":
                import ctypes

                kernel32 = ctypes.windll.kernel32
                handle = kernel32.OpenProcess(0x1000, False, pid)
                if handle:
                    kernel32.CloseHandle(handle)
                    return False
                if ctypes.get_last_error() == 5:
                    return False
            else:
                try:
                    os.kill(pid, 0)
                    return False
                except ProcessLookupError:
                    pass
                except PermissionError:
                    return False
        try:
            self.lock_file.unlink()
            return True
        except FileNotFoundError:
            return True

    @contextmanager
    def _locked(self, timeout_seconds: float = 10.0):
        deadline = time.monotonic() + timeout_seconds
        self.pool_dir.mkdir(parents=True, exist_ok=True)
        descriptor = None
        while descriptor is None:
            try:
                descriptor = os.open(str(self.lock_file), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(descriptor, str(os.getpid()).encode("ascii"))
            except FileExistsError:
                if self._remove_stale_lock():
                    continue
                if time.monotonic() >= deadline:
                    raise TimeoutError("TaskPool lock acquisition timed out")
                time.sleep(0.02)
        try:
            yield
        finally:
            os.close(descriptor)
            try:
                self.lock_file.unlink()
            except FileNotFoundError:
                pass

    def _task_path(self, task_id: str, status: str) -> Path:
        return self.pool_dir / STATUS_DIRS[status] / f"{task_id}.json"

    def _task_files(self, task_id: str) -> List[Path]:
        return [self._task_path(task_id, status) for status in TASK_STATUSES if self._task_path(task_id, status).exists()]

    def _index_path(self) -> Path:
        return self.pool_dir / "task_index.json"

    def _rebuild_index(self):
        """全量重建索引：仅存 task_id, status, priority, created_at, updated_at"""
        index = {"version": 1, "tasks": {}}
        for status in TASK_STATUSES:
            directory = self.pool_dir / STATUS_DIRS[status]
            if not directory.exists():
                continue
            for path in directory.glob("RQ-*.json"):
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    index["tasks"][data["task_id"]] = {
                        "status": status,
                        "priority": data.get("priority", "medium"),
                        "created_at": data.get("created_at", ""),
                        "updated_at": data.get("updated_at", ""),
                    }
                except (OSError, ValueError, json.JSONDecodeError, KeyError):
                    continue
        self._index_path().write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    def _load_index(self) -> dict:
        path = self._index_path()
        if not path.exists():
            return {"version": 1, "tasks": {}}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            return {"version": 1, "tasks": {}}

    def _update_index(self, task: Task, old_status: Optional[str] = None):
        """增量更新单条任务索引"""
        index = self._load_index()
        if old_status and task.task_id in index["tasks"]:
            index["tasks"].pop(task.task_id, None)
        index["tasks"][task.task_id] = {
            "status": task.status,
            "priority": task.priority,
            "created_at": task.created_at,
            "updated_at": task.updated_at,
        }
        path = self._index_path()
        path.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    def _find_task_file(self, task_id: str) -> Optional[Path]:
        files = self._task_files(task_id)
        if not files:
            return None
        # A crash or an external observer can briefly leave the same task in
        # more than one status directory.  Filesystem mtime is not a safe
        # authority on Windows (coarse timestamp resolution can make a newer
        # transition look older).  Prefer the durable task timestamp and use
        # a deterministic lifecycle rank as the final tie-breaker.  This is
        # only a recovery/read decision; it never promotes a status or writes
        # a second lifecycle.
        status_rank = {status: index for index, status in enumerate(TASK_STATUSES)}

        def sort_key(path: Path) -> tuple[datetime, int, int]:
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                raw = payload.get("updated_at") or payload.get("created_at") or ""
                timestamp = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                timestamp = datetime.min
            status = path.parent.name
            return timestamp, path.stat().st_mtime_ns, status_rank.get(status, -1)

        return max(files, key=sort_key)

    def _read_task(self, path: Path) -> Task:
        with open(path, "r", encoding="utf-8") as handle:
            return Task.from_dict(json.load(handle))

    def _write_task_atomic(self, task: Task, path: Path):
        # 唯一落盘口：先过账本写门（补基线 + 账实对账），再写文件。
        write_port_gate(task, path, pool_dir=self.pool_dir)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(f".json.{uuid.uuid4().hex}.tmp")
        payload = json.dumps(task.to_dict(), ensure_ascii=False, indent=2)
        with open(temporary, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)

    def _ledger_open(self, task: Task) -> Path:
        """变更开始前调用：把未入账计数器种成基线（旧值取自落盘快照）。"""
        path = self._find_task_file(task.task_id) or self._task_path(task.task_id, task.status)
        ensure_baseline(task, path, prior=prior_counters(path))
        return path

    def _ledger_close(
        self,
        task: Task,
        kind: str,
        actor: str,
        reason: str,
        ref: Optional[Dict[str, Any]] = None,
        counters: Optional[Iterable[str]] = None,
    ) -> Dict[str, int]:
        """变更结束后调用：把本次实际发生的计数差登记成一行，带来源。

        ``counters`` names the counters this caller is responsible for. Omit it,
        or pass None, and every current difference is absorbed under this row's
        actor and reason.

        Leaving it out of a caller that changed nothing is how a guard defeats
        itself: ``_transition`` used to close the ledger like the lease and
        failure paths do, but a transition moves no counter, so its row absorbed
        whatever unregistered bump was already sitting on the task and labelled it
        ``transition:pending->pending``. The write port then compared ledger to
        reality, found them equal, and reported "clean" — so the one component
        meant to prove "no counter changed without a registered source" silently
        certified every unregistered change. Pass an empty ``counters`` to absorb
        nothing, which is what an operation that caused no counter change should do.
        """
        expected = replay(task)
        actual = counter_values(task)
        allowed = None if counters is None else {str(name) for name in counters}
        deltas = {
            name: actual[name] - expected[name]
            for name in actual
            if name in expected
            and actual[name] != expected[name]
            and (allowed is None or name in allowed)
        }
        if deltas:
            append_entry(
                task,
                kind=kind,
                actor=actor,
                deltas=deltas,
                reason=reason,
                ref=ref or {"type": "self", "task_id": task.task_id},
                pool_dir=self.pool_dir,
            )
        return deltas

    def _save_task(self, task: Task):
        task.touch()
        self._write_task_atomic(task, self._task_path(task.task_id, task.status))
        self._update_index(task)

    def _clear_lease(self, task: Task):
        self._ledger_release(task)
        task.lease_owner = ""
        task.lease_expires_at = ""
        task.claim_id = ""

    def _ledger_release(self, task: Task, actor: str = "task_pool", reason: str = "lease_released") -> None:
        """把本次领取留下的 hold 行配平；没有未配平的 hold 就不写空行。"""
        claim_id = str(task.claim_id or "")
        if not claim_id:
            return
        rows = getattr(task, "ledger", None) or []
        holds = [row for row in rows if row.get("kind") == "hold" and (row.get("ref") or {}).get("claim_id") == claim_id]
        closed = [row for row in rows if row.get("kind") in ("release", "refund") and (row.get("ref") or {}).get("claim_id") == claim_id]
        if not holds or len(closed) >= len(holds):
            return
        append_entry(
            task,
            kind="release",
            actor=actor,
            deltas={},
            reason=f"{reason}:{claim_id}",
            ref={"type": "self", "task_id": task.task_id, "claim_id": claim_id},
            pool_dir=self.pool_dir,
        )

    def _transition(self, task: Task, new_status: str, actor: str = "", reason: str = "") -> Task:
        if new_status not in TASK_STATUSES:
            raise ValueError(f"无效状态: {new_status}")
        old_path = self._find_task_file(task.task_id)
        old_status = task.status
        if old_status != new_status:
            task.audit_log.append({
                "event": "transition",
                "from": old_status,
                "to": new_status,
                "actor": actor,
                "reason": reason,
                "at": datetime.now().isoformat(),
            })
        task.status = new_status
        ensure_execution_discipline(task)
        envelope = task.outputs.get("execution_discipline", {})
        route = envelope.get("constraints", {}).get("route") if isinstance(envelope, dict) else None
        self._ledger_open(task)
        record_event(
            task,
            "lifecycle_transition",
            actor=actor or "task_pool",
            from_status=old_status,
            to_status=new_status,
            reason=reason,
        )
        if new_status == "approved":
            record_event(task, "approved", actor=actor or "task_pool")
        elif new_status == "archived":
            # The status this event sets is superseded by the generic `stop` recorded
            # below, and that ordering is load-bearing. validate_execution_discipline
            # recognises only "stopped" plus the in-flight set; an envelope left at
            # "archived" matches neither branch, so the stopped-without-reason check
            # would stop applying to archived tasks. The event is still recorded so
            # the lifecycle stays auditable. Asserted by
            # ops/test_execution_discipline_envelope_persistence.py
            # ::test_archived_task_ends_stopped_with_a_reason_not_status_archived
            record_event(task, "archived", actor=actor or "task_pool")
        if new_status == "active":
            record_checkpoint(
                task,
                "lifecycle_start",
                actor=actor or "task_pool",
                route=route,
                claim_id=task.claim_id or None,
            )
        if new_status in {"blocked", "rejected", "archived", "graveyard"}:
            record_event(task, "stop", actor=actor or "task_pool", reason=reason or new_status)
            record_checkpoint(
                task,
                "lifecycle_stop",
                status="stopped",
                actor=actor or "task_pool",
                reason=reason or new_status,
            )
        self._ledger_close(
            task,
            kind="consume",
            actor=actor or "task_pool",
            reason=f"transition:{old_status}->{new_status}",
            # A transition moves no counter. Absorbing nothing here is what lets
            # the write port below see a counter change nobody registered, which
            # is the entire reason the ledger exists. ops/test_task_ledger.py
            # pins this: an unregistered bump must become a drift row.
            counters=(),
        )
        self._ledger_open(task)
        task.touch()
        new_path = self._task_path(task.task_id, new_status)
        self._write_task_atomic(task, new_path)
        for path in self._task_files(task.task_id):
            if path != new_path:
                try:
                    path.unlink()
                except FileNotFoundError:
                    pass
        self._update_index(task, old_status=old_status)
        return task

    def recover_incomplete_transitions(self) -> List[str]:
        recovered = []
        for temporary in self.pool_dir.glob("**/*.tmp"):
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass
        task_ids = set()
        for status in TASK_STATUSES:
            task_ids.update(path.stem for path in (self.pool_dir / STATUS_DIRS[status]).glob("RQ-*.json"))
        for task_id in task_ids:
            files = self._task_files(task_id)
            if len(files) <= 1:
                continue
            chosen = self._find_task_file(task_id)
            for path in files:
                if path != chosen:
                    try:
                        path.unlink()
                    except FileNotFoundError:
                        pass
            recovered.append(task_id)
        # 清理后重建索引
        self._rebuild_index()
        return recovered

    def create_task(self, title: str, hypothesis: str = "", creator: str = "observer", priority: str = "medium", tags: Optional[List[str]] = None, depends_on: Optional[List[str]] = None, parent_task: str = "", admission: Optional[Dict[str, Any]] = None, outputs: Optional[Dict[str, Any]] = None, complexity: Optional[str] = None, data_class: str = "PRIVATE") -> Task:
        boundary = validate_data_boundary({"data_class": data_class}, target="INTERNAL")
        if not boundary["valid"]:
            raise ValueError("task_data_boundary_invalid:" + ",".join(boundary["errors"]))
        data_class = boundary["data_class"]
        # A default that was never exercised is not a decision. PRIVATE remains
        # the default here on purpose - loosening it would weaken the boundary for
        # every caller at once - but a caller that knows its own payload may now
        # declare a class, and the class it declared is recorded so a reader can
        # see the label was chosen rather than inherited.
        #
        # Why this exists: measured 2026-10-19, 1418 of 2173 tasks carry
        # data_class=PRIVATE, none of them by explicit request, and of the 94 that
        # recorded whether a model took part, zero did. The three the audit
        # submitted to test closure were refused egress on every attempt and
        # finished as a tokenisation of their own titles. A reasoning task whose
        # entire method is a model call cannot complete while its label forbids
        # the model, so the label - not the boundary rule - was the defect.
        #
        # The boundary itself is unchanged and still fail-closed: PRIVATE and
        # CORE still cannot reach MODEL_CONTEXT, and credential-like content is
        # still refused at every egress target regardless of class.
        data_class_source = "declared" if data_class != _DEFAULT_DATA_CLASS else "default"
        admission = validate_admission(admission)
        if admission:
            admission = {**admission, **admission_envelope(admission, title=title)}
        with self._locked():
            existing = self.list_tasks(limit=10000, sort_by="created")
            if admission:
                for candidate in existing:
                    if candidate.status in {"archived", "graveyard", "rejected"}:
                        continue
                    duplicate = duplicate_task([candidate], admission)
                    if duplicate and same_admission_intent(duplicate, admission, title=title):
                        return duplicate
                for candidate in existing:
                    if candidate.status in {"archived", "graveyard", "rejected"}:
                        continue
                    if same_canonical_object(candidate, admission, title=title) and same_admission_intent(candidate, admission, title=title):
                        return candidate
            today = datetime.now().strftime("%Y%m%d")
            today_count = sum(1 for task in existing if task.task_id.startswith(f"RQ-{today}"))
            task_outputs = dict(outputs or {})
            task_outputs.setdefault(
                "data_class_provenance",
                {"data_class": data_class, "source": data_class_source},
            )
            task_outputs.setdefault(
                "execution_discipline",
                build_execution_discipline(
                    title=title,
                    hypothesis=hypothesis,
                    priority=priority,
                    tags=tags or [],
                    depends_on=depends_on or [],
                    admission=admission,
                    explicit_complexity=complexity,
                ).to_dict(),
            )
            task = Task(
                task_id=f"RQ-{today}-{today_count + 1:03d}", title=title, creator=creator,
                status="pending", priority=priority, hypothesis=hypothesis, tags=tags or [],
                depends_on=depends_on or [], parent_task=parent_task,
                data_class=data_class,
                outputs={**task_outputs, **({"admission": admission} if admission else {})},
            )
            protocols = ensure_task_protocols(task)
            if protocols.get("active") and protocol_errors(protocols):
                raise ValueError("delivery_protocol_invalid:" + ",".join(protocol_errors(protocols)))
            self._save_task(task)
            self._update_index(task)
            return task

    def load_task(self, task_id: str) -> Optional[Task]:
        path = self._find_task_file(task_id)
        return self._read_task(path) if path else None

    def update_task(self, task: Task) -> bool:
        with self._locked():
            stored = self.load_task(task.task_id)
            if not stored:
                return False
            if stored.claim_id and (
                task.claim_id != stored.claim_id
                or task.fencing_token != stored.fencing_token
            ):
                return False
            if task.status not in TASK_STATUSES:
                return False
            protocols = ensure_task_protocols(task)
            if protocols.get("active") and protocol_errors(protocols):
                return False
            # An active task is a leased state.  A malformed active record
            # without a claim may be observed/recovered, but must not be
            # advanced through the lifecycle by an unfenced update.
            if task.status != stored.status and (
                "active" in {task.status, stored.status}
            ) and not stored.claim_id:
                return False
            if task.status == "active" and stored.status != "active":
                ready, _ = execution_gate(task, allow_backfill=False)
                if not ready:
                    return False
            if task.status != stored.status and task.status not in ALLOWED_TRANSITIONS[stored.status]:
                return False
            # Field-level rewrites were silent.  RQ-20261006-009 named this
            # ("归档记录静默改写：update_task经_transition落盘只touch不留audit
            # 痕迹") and it was accurate about the shape: every status change
            # goes through move_task and is audited, but anything written by
            # update_task landed with no trace at all - no audit_log row, no
            # ledger entry.  The ledger's drift check only fires on counters, so
            # rewriting a hypothesis, result or evidence list was indistinguishable
            # from never having touched the task.
            #
            # A task record is evidence for every conclusion drawn from it, so a
            # rewrite has to be visible on the record itself.  The status change
            # is audited by _transition below; this records the content change
            # that accompanies it.
            rewritten = _rewritten_fields(stored, task)
            if rewritten:
                task.audit_log.append({
                    "event": "content_rewritten",
                    "actor": "task_pool.update_task",
                    "fields": rewritten,
                    "at": datetime.now().isoformat(),
                    "detail": "an existing value changed; appends alone are not a rewrite",
                })
            self._transition(task, task.status)
            return True

    def list_tasks(self, status: Optional[str] = None, priority: Optional[str] = None, limit: int = 100, sort_by: str = "priority") -> List[Task]:
        # 优先用索引过滤，再按需回读全量对象
        index = self._load_index()
        candidate_ids = []
        for tid, info in index.get("tasks", {}).items():
            if status and info.get("status") != status:
                continue
            if priority and info.get("priority") != priority:
                continue
            candidate_ids.append((tid, info))
        if sort_by == "priority":
            candidate_ids.sort(key=lambda x: (PRIORITY_ORDER.get(x[1].get("priority", "medium"), 99), x[1].get("created_at", "")))
        elif sort_by == "created":
            candidate_ids.sort(key=lambda x: x[1].get("created_at", ""), reverse=True)
        elif sort_by == "reference_count":
            # 索引里没有 reference_count，回退全表扫描
            pass  # 留给下面的兜底逻辑

        tasks = []
        seen = set()
        for tid, info in candidate_ids[:limit * 2]:  # 多取一点，防止读取失败
            if tid in seen:
                continue
            # 找文件
            status_dir = STATUS_DIRS.get(info.get("status", ""), "")
            if not status_dir:
                continue
            path = self.pool_dir / status_dir / f"{tid}.json"
            if not path.exists():
                # 索引脏了，回退全表
                continue
            try:
                task = self._read_task(path)
            except (OSError, ValueError, json.JSONDecodeError):
                continue
            if priority and task.priority != priority:
                continue
            seen.add(task.task_id)
            tasks.append(task)
            if len(tasks) >= limit:
                break

        # 兜底：索引不全或 sort_by=reference_count 时全表扫描
        if len(tasks) < limit and (sort_by == "reference_count" or not index.get("tasks") or status is not None):
            for current_status in ([status] if status else TASK_STATUSES):
                directory = self.pool_dir / STATUS_DIRS.get(current_status, current_status)
                for path in directory.glob("RQ-*.json") if directory.exists() else []:
                    if path.stem in seen:
                        continue
                    try:
                        task = self._read_task(path)
                    except (OSError, ValueError, json.JSONDecodeError):
                        continue
                    if priority and task.priority != priority:
                        continue
                    seen.add(task.task_id)
                    tasks.append(task)
            if sort_by == "priority":
                tasks.sort(key=lambda task: (PRIORITY_ORDER.get(task.priority, 99), task.created_at))
            elif sort_by == "created":
                tasks.sort(key=lambda task: task.created_at, reverse=True)
            elif sort_by == "reference_count":
                tasks.sort(key=lambda task: task.reference_count, reverse=True)

        return tasks[:limit]

    def move_task(self, task_id: str, new_status: str, actor: str = "", reason: str = "", task: Optional[Task] = None, claim_id: str = "") -> Optional[Task]:
        with self._locked():
            stored = self.load_task(task_id)
            if not stored:
                return None
            task = task or stored
            expected_claim = claim_id or task.claim_id
            if stored.claim_id and (
                expected_claim != stored.claim_id
                or task.fencing_token != stored.fencing_token
            ):
                return None
            if stored.status == "active" and new_status != "active" and not stored.claim_id:
                return None
            # External delivery is a key-node gate, not a default lifecycle
            # requirement.  When it is explicitly declared, an approved task
            # cannot be archived until a verified release receipt exists.
            # This keeps ordinary observation/exploration tasks untouched while
            # preventing "approved" from being mistaken for delivered.
            if new_status == "archived":
                protocols = ensure_task_protocols(task, refresh_evidence=True)
                if protocols.get("active") and protocols.get("scope", {}).get("delivery_required"):
                    receipt = task.outputs.get("release_receipt", {}) if isinstance(task.outputs, dict) else {}
                    receipt_check = validate_release_receipt(
                        receipt,
                        task.task_id,
                        require_verified=True,
                    )
                    if not receipt_check.get("valid"):
                        errors = [
                            f"release_receipt:{error}"
                            for error in receipt_check.get("errors", [])
                        ]
                        task.outputs["delivery_protocol_checks"] = {
                            "checked_by": "task_pool",
                            "at": datetime.now().isoformat(),
                            "errors": errors,
                            "active": True,
                        }
                        self._write_task_atomic(task, self._task_path(task.task_id, stored.status))
                        return None
            if new_status == "active" and stored.status != "active":
                ready, _ = execution_gate(task, allow_backfill=False)
                if not ready:
                    return None
            # ``active`` is a leased state, not a plain status label.  Older
            # callers used move_task(pending -> active) as a shorthand and
            # could therefore create an active record with no owner/claim.
            # Preserve that API only by materialising the authoritative lease
            # here; never persist an unowned active task.
            # Align with claim_task(): execution_gate, retry_after, ledger hold, rework handling.
            if stored.status == "pending" and new_status == "active" and not expected_claim:
                now = datetime.now()
                owner = (actor or "move_task").strip()
                if not isinstance(owner, str) or not owner.strip():
                    return None
                task = self.load_task(task_id)
                if not task:
                    return None
                ready, _ = execution_gate(task, allow_backfill=False)
                if not ready:
                    return None
                if task.status == "pending" and task.retry_after:
                    try:
                        if datetime.fromisoformat(task.retry_after) > now:
                            return None
                    except ValueError:
                        return None
                self._ledger_open(task)
                task.assignee = owner
                task.lease_owner = owner
                task.claim_id = uuid.uuid4().hex
                task.fencing_token = max(task.fencing_token, stored.fencing_token) + 1
                task.last_claimed_at = now.isoformat()
                if task.outputs.get("last_validator_result", {}).get("outcome") == "rework_pending":
                    task.consecutive_rework_claims += 1
                else:
                    task.consecutive_rework_claims = 0
                task.lease_expires_at = (now + timedelta(seconds=300)).isoformat()
                self._ledger_close(
                    task,
                    "hold",
                    owner,
                    f"lease_claimed:{task.claim_id}",
                    ref={"type": "self", "task_id": task.task_id, "claim_id": task.claim_id},
                )
                task.audit_log.append({
                    "event": "lease_claimed",
                    "actor": owner,
                    "at": now.isoformat(),
                    "reason": "move_task_active_compat",
                })
            if new_status != stored.status and new_status not in ALLOWED_TRANSITIONS[stored.status]:
                return None
            if new_status != "active":
                self._clear_lease(task)
            return self._transition(task, new_status, actor, reason)

    def claim_task(self, task_id: str, owner: str, lease_seconds: int = 300) -> Optional[Task]:
        with self._locked():
            if not isinstance(owner, str) or not owner.strip() or not isinstance(lease_seconds, int) or lease_seconds <= 0:
                return None
            task = self.load_task(task_id)
            if not task or task.status not in ("pending", "active"):
                return None
            ready, _ = execution_gate(task, allow_backfill=False)
            if not ready:
                return None
            now = datetime.now()
            if task.status == "pending" and task.retry_after:
                try:
                    if datetime.fromisoformat(task.retry_after) > now:
                        return None
                except ValueError:
                    return None
            if task.status == "active" and task.lease_expires_at:
                try:
                    if datetime.fromisoformat(task.lease_expires_at) > now:
                        return None
                except ValueError:
                    return None
            self._ledger_open(task)
            task.assignee = owner
            task.lease_owner = owner
            task.claim_id = uuid.uuid4().hex
            task.fencing_token += 1
            task.last_claimed_at = now.isoformat()
            if task.outputs.get("last_validator_result", {}).get("outcome") == "rework_pending":
                task.consecutive_rework_claims += 1
            else:
                task.consecutive_rework_claims = 0
            task.lease_expires_at = (now + timedelta(seconds=lease_seconds)).isoformat()
            self._ledger_close(
                task,
                "hold",
                owner,
                f"lease_claimed:{task.claim_id}",
                ref={"type": "self", "task_id": task.task_id, "claim_id": task.claim_id},
            )
            return self._transition(task, "active", owner, "lease_claimed")

    def renew_lease(self, task_id: str, owner: str, claim_id: str, lease_seconds: int = 300, *,
                    fencing_token: Optional[int] = None) -> Optional[Task]:
        """Extend only a live claim; an expired claim must be recovered and reissued."""
        with self._locked():
            if not isinstance(owner, str) or not owner.strip() or not isinstance(claim_id, str) or not claim_id.strip() or type(lease_seconds) is not int or lease_seconds <= 0:
                return None
            task = self.load_task(task_id)
            if not task or task.status != "active" or task.lease_owner != owner or task.claim_id != claim_id:
                return None
            # Compatibility for existing in-process callers; the worker port
            # always supplies its fencing token. Check it under the pool lock.
            if fencing_token is not None and (type(fencing_token) is not int or fencing_token != task.fencing_token):
                return None
            now = datetime.now()
            try:
                if datetime.fromisoformat(task.lease_expires_at) <= now:
                    return None
                new_expiry = now + timedelta(seconds=lease_seconds)
            except (TypeError, ValueError, OverflowError):
                return None
            task.lease_expires_at = new_expiry.isoformat()
            task.audit_log.append({
                "event": "lease_renewed",
                "actor": owner,
                "at": datetime.now().isoformat(),
            })
            self._transition(task, "active", owner, "lease_renewed")
            return task

    def reclaim_stale_leases(self, now: Optional[Any] = None) -> List[Task]:
        reference = datetime.fromisoformat(now) if isinstance(now, str) else now or datetime.now()
        reclaimed = []
        with self._locked():
            for task in self.list_tasks(status="active", limit=10000):
                if not task.lease_expires_at:
                    self._clear_lease(task)
                    task.assignee = None
                    self._transition(task, "pending", "recovery", "orphaned_active_recovered")
                    reclaimed.append(task)
                    continue
                try:
                    expired = datetime.fromisoformat(task.lease_expires_at) <= reference
                except ValueError:
                    expired = True
                if not expired:
                    continue
                self._clear_lease(task)
                task.assignee = None
                self._transition(task, "pending", "recovery", "stale_lease_reclaimed")
                reclaimed.append(task)
        return reclaimed

    def block_task(self, task_id: str, reason: str, actor: str = "", block_type: str = "dependency_blocked") -> Optional[Task]:
        if block_type not in ("dependency_blocked", "external_condition_blocked", "manual_gate_blocked"):
            raise ValueError(f"无效阻塞类型: {block_type}")
        with self._locked():
            task = self.load_task(task_id)
            if not task:
                return None
            task.blocked_reason = reason
            task.block_type = block_type
            task.assignee = None
            self._clear_lease(task)
            return self._transition(task, "blocked", actor, reason)

    def unblock_task(self, task_id: str, actor: str = "") -> Optional[Task]:
        with self._locked():
            task = self.load_task(task_id)
            if not task or task.status != "blocked" or task.outputs.get("terminal_non_convergent"):
                return None
            task.blocked_reason = ""
            task.block_type = ""
            return self._transition(task, "pending", actor, "解除阻塞")

    def reopen_task(
        self,
        task_id: str,
        reason: str,
        actor: str = "",
        new_evidence: Optional[List[Any]] = None,
    ) -> Optional[Task]:
        """Reopen a task that is waiting for human or external new evidence.

        ``unblock_task`` deliberately refuses anything flagged
        ``terminal_non_convergent``, so a task blocked with the reason
        ``相同证据集重复验证达到上限，等待人工或外部新证据`` had no way back:
        the escape hatch the reason promised did not exist. This is that hatch.

        It is fail-closed. A reason is mandatory, the non-convergent flag is
        cleared only on the persisted record, and the reopen is written to the
        audit log as its own event so the repeated-validation history stays
        visible instead of being erased.
        """
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("reopen_reason_required")
        with self._locked():
            task = self.load_task(task_id)
            if not task or task.status != "blocked":
                return None
            if new_evidence:
                task.evidence = list(task.evidence or []) + list(new_evidence)
            task.outputs.pop("terminal_non_convergent", None)
            task.blocked_reason = ""
            task.block_type = ""
            task.audit_log.append({
                "event": "reopened",
                "from": "blocked",
                "to": "pending",
                "actor": actor,
                "reason": reason.strip(),
                "evidence_added": len(list(new_evidence or [])),
                "at": datetime.now().isoformat(),
            })
            task.touch()
            return self._transition(task, "pending", actor, reason.strip())

    @staticmethod
    def _waiting_for_local_delivery(task: Task) -> bool:
        from core.delivery_execution import (SELF_VERIFIABLE_METRICS, REASON_MISSING,
            REASON_EMPTY, REASON_BAD_JSON, delivery_contract)

        if (task.status != "blocked" or task.block_type != "external_condition_blocked"
                or task.claim_id or task.outputs.get("terminal_non_convergent") or task.guardian_decision):
            return False
        delivery = task.outputs.get("delivery")
        if not isinstance(delivery, dict):
            return False
        prior = delivery.get("verification")
        attempt = delivery.get("execution")
        contract = delivery_contract(task)
        if (not isinstance(prior, dict) or not isinstance(attempt, dict)
                or prior.get("satisfied") is not False
                or prior.get("reason") not in {REASON_MISSING, REASON_EMPTY, REASON_BAD_JSON}
                or attempt.get("status") not in {"NO_WORKER_AVAILABLE", "WORKER_FAILED"}
                or attempt.get("verification") != prior
                or not contract["valid"]
                or contract["success_metric"] not in SELF_VERIFIABLE_METRICS
                or prior.get("required_path") != contract["required_path"]
                or prior.get("success_metric") != contract["success_metric"]
                or task.blocked_reason != f"delivery_not_produced:{contract['required_path']}"):
            return False
        # A policy/authorization refusal is not a missing-file condition.
        attempts = attempt.get("attempts", [])
        if not isinstance(attempts, list) or any(
                not isinstance(row, dict) or row.get("instruction_gate_blocked") or row.get("instruction_gate")
                for row in attempts):
            return False
        last_block = next((row for row in reversed(task.audit_log)
                           if isinstance(row, dict) and row.get("event") == "transition"), {})
        return (last_block.get("from") == "review" and last_block.get("to") == "blocked"
                and last_block.get("actor") == "delivery_executor"
                and last_block.get("reason") == task.blocked_reason)

    def _recover_waiting_delivery(self, task_id: str, workspace: Path) -> Optional[Task]:
        """Resume *review*, not execution, when an originally missing local artifact now exists."""
        from core.delivery_execution import verify_delivery

        with self._locked():
            task = self.load_task(task_id)
            if not task or not self._waiting_for_local_delivery(task) or not self.check_depends_satisfied(task):
                return None
            ready, _ = execution_gate(task, allow_backfill=False)
            if not ready:
                return None
            try:
                receipt = verify_delivery(task, workspace, max_bytes=256 * 1024)
            except (OSError, RuntimeError, ValueError):
                return None
            if receipt.get("satisfied") is not True or not receipt.get("content_sha256"):
                return None
            delivery = task.outputs["delivery"]
            # Preserve the actual failed attempt; this recheck is not a worker run.
            delivery["recovery"] = {
                "status": "LOCAL_ARTIFACT_RECHECKED",
                "previous_verification": delivery["verification"],
                "previous_execution": delivery["execution"],
                "previous_blocked_reason": task.blocked_reason,
                "verification": receipt,
            }
            task.audit_log.append({"event": "delivery_rechecked", "actor": "delivery_recovery",
                                   "at": datetime.now().isoformat(), "previous_blocked_reason": task.blocked_reason,
                                   "previous_execution_status": delivery["execution"].get("status"),
                                   "previous_verification_reason": delivery["verification"].get("reason"),
                                   "content_sha256": receipt["content_sha256"]})
            delivery["verification"] = receipt
            entry = {"source": "delivery_verification",
                     "content": f"verified_artifact:{receipt['required_path']}:{receipt['content_sha256']}"}
            if entry not in task.evidence:
                task.evidence = list(task.evidence) + [entry]
            task.blocked_reason = ""
            task.block_type = ""
            # Only this narrow verified recovery can return to the review it
            # originally left. Generic blocked -> review remains disallowed.
            return self._transition(task, "review", "delivery_recovery", "local_artifact_rechecked")

    def unblock_ready_dependencies(self, *, delivery_workspace: Optional[Path] = None) -> List[Task]:
        unblocked = []
        waiting = []
        for task in self.get_blocked():
            if task.block_type == "dependency_blocked" and self.check_depends_satisfied(task):
                recovered = self.unblock_task(task.task_id, actor="dependency_recovery")
                if recovered:
                    unblocked.append(recovered)
            elif delivery_workspace is not None and self._waiting_for_local_delivery(task):
                waiting.append(task.task_id)
        # Piggyback on the existing blocked scan. Rotate five bounded local
        # probes so an older missing artifact cannot starve later candidates.
        waiting.sort()
        cursor = getattr(self, "_delivery_recovery_cursor", "")
        order = [tid for tid in waiting if tid > cursor] + [tid for tid in waiting if tid <= cursor]
        for task_id in order[:5]:
            self._delivery_recovery_cursor = task_id
            recovered = self._recover_waiting_delivery(task_id, delivery_workspace)
            if recovered:
                unblocked.append(recovered)
        return unblocked

    def fail_task(self, task_id: str, reason: str, actor: str = "", failure_type: str = "retryable", *,
                  claim_id: Optional[str] = None, fencing_token: Optional[int] = None) -> Optional[Task]:
        """Record failure against the current attempt, never a successor or delivered result."""
        if failure_type not in FAILURE_TYPES:
            return None
        with self._locked():
            task = self.load_task(task_id)
            if not task:
                return None
            if task.status == "active":
                # The CLI preflight is for useful diagnostics, not atomic
                # authorization: check again at the actual write boundary.
                if (not actor or actor != task.lease_owner
                        or not isinstance(claim_id, str) or not claim_id or claim_id != task.claim_id
                        or type(fencing_token) is not int or fencing_token <= 0 or fencing_token != task.fencing_token):
                    return None
                try:
                    if datetime.fromisoformat(task.lease_expires_at) <= datetime.now():
                        return None
                except (TypeError, ValueError):
                    return None
            elif (task.status != "pending" or task.claim_id or task.fencing_token != 0
                  or claim_id is not None or fencing_token is not None):
                # Retain the existing pre-first-claim scheduler backoff path.
                # Do not let a late worker exception reopen review/approved,
                # blocked or terminal work, or a requeued attempt.
                return None
            self._ledger_open(task)
            task.failure_reason = reason
            task.retry_count += 1
            self._clear_lease(task)
            task.assignee = None
            self._ledger_close(task, "consume", actor, f"failure:{failure_type}")
            if failure_type == "manual_gate":
                task.blocked_reason = reason
                task.block_type = "manual_gate_blocked"
                return self._transition(task, "blocked", actor, reason)
            if failure_type == "external_condition":
                task.blocked_reason = reason
                task.block_type = "external_condition_blocked"
                return self._transition(task, "blocked", actor, reason)
            if failure_type == "permanent" or task.retry_count >= 3:
                return self._transition(task, "graveyard", actor, reason)
            delay = min(300, 2 ** task.retry_count)
            task.retry_after = (datetime.now() + timedelta(seconds=delay)).isoformat()
            return self._transition(task, "pending", actor, f"retry_{task.retry_count}: {reason}")

    def check_depends_satisfied(self, task: Task) -> bool:
        for dependency_id in task.depends_on:
            dependency = self.load_task(dependency_id)
            if not dependency or dependency.status not in ("approved", "archived"):
                return False
        return True

    def get_blocked(self) -> List[Task]:
        return self.list_tasks(status="blocked", limit=10000)

    def get_stats(self) -> Dict[str, Any]:
        stats = {status: 0 for status in TASK_STATUSES}
        by_priority = defaultdict(int)
        for task in self.list_tasks(limit=100000):
            stats[task.status] += 1
            by_priority[task.priority] += 1
        total = sum(stats.values())
        # ``total`` is a historical record count.  Keep it for compatibility,
        # but expose operational counts explicitly so the daemon log cannot be
        # mistaken for a 679-item executable backlog.
        return {
            "total": total,
            "by_status": stats,
            "by_priority": dict(by_priority),
            "executable": stats["pending"],
            "in_flight": stats["active"] + stats["review"] + stats["approved"],
            "blocked": stats["blocked"],
            "historical": stats["archived"] + stats["graveyard"] + stats["rejected"],
        }
    def check_heat_upgrade(self, task: Task) -> bool:
        """连续被引用>=3次，自动升级优先级"""
        if task.reference_count >= 3 and task.priority == "low":
            task.priority = "medium"
            self.update_task(task)
            return True
        if task.reference_count >= 5 and task.priority == "medium":
            task.priority = "high"
            self.update_task(task)
            return True
        if task.reference_count >= 8 and task.priority == "high":
            task.priority = "critical"
            self.update_task(task)
            return True
        return False

    def check_graveyard(self) -> List[Task]:
        """超过30天无人引用的任务移入墓地"""
        moved = []
        now = datetime.now()
        for status in ["pending", "active", "review", "rejected"]:
            tasks = self.list_tasks(status=status, limit=500)
            for task in tasks:
                if status == "active" and task.lease_expires_at:
                    try:
                        if datetime.fromisoformat(task.lease_expires_at) > now:
                            continue
                    except ValueError:
                        pass
                if task.days_since_reference() >= 30 and status != "graveyard":
                    self.move_task(task.task_id, "graveyard", reason="30天无人引用")
                    moved.append(task)
        return moved

    def generate_daily_report(self) -> str:
        """生成每日任务状态报告"""
        stats = self.get_stats()
        today = datetime.now().strftime("%Y-%m-%d")

        lines = [
            f"# 任务池每日报告 — {today}",
            "",
            f"**任务总数**: {stats['total']}",
            "",
            "## 状态分布",
            "",
        ]

        status_labels = {
            "pending": "待领取",
            "active": "研究中",
            "blocked": "被阻塞",
            "review": "待验证",
            "approved": "已通过",
            "archived": "已归档",
            "rejected": "已拒绝",
            "graveyard": "墓地",
        }

        for status, label in status_labels.items():
            count = stats["by_status"].get(status, 0)
            lines.append(f"- **{label}**: {count}")

        lines.extend(["", "## 优先级分布", ""])
        for pri in ["critical", "high", "medium", "low"]:
            count = stats["by_priority"].get(pri, 0)
            if count > 0:
                pri_label = {"critical": "紧急", "high": "高", "medium": "中", "low": "低"}[pri]
                lines.append(f"- **{pri_label}**: {count}")

        lines.extend(["", "## 高优先级待领取", ""])
        pending_high = self.list_tasks(status="pending", priority="high", limit=5)
        pending_high += self.list_tasks(status="pending", priority="critical", limit=5)
        for task in pending_high[:5]:
            lines.append(f"- [{task.task_id}] {task.title} ({task.priority})")

        if not pending_high:
            lines.append("_无_")

        lines.extend(["", "## 研究中任务", ""])
        active_tasks = self.list_tasks(status="active", limit=10)
        for task in active_tasks:
            assignee = task.assignee or "未分配"
            lines.append(f"- [{task.task_id}] {task.title} → {assignee}")

        if not active_tasks:
            lines.append("_无_")

        lines.extend(["", "## 最近完成", ""])
        approved_tasks = self.list_tasks(status="approved", limit=5, sort_by="created")
        for task in approved_tasks:
            lines.append(f"- [{task.task_id}] {task.title}")

        if not approved_tasks:
            lines.append("_无_")

        lines.extend(["", "---"])
        lines.append(f"_自动生成于 {datetime.now().isoformat()}_")

        return "\n".join(lines)
