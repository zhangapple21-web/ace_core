"""Archived-knowledge reuse: let a new task be told what the archive already knows.

The point of this module is not to raise reference counts. A rising count is
cited, never a win. The win is a changed piece of work: a traceable old
artifact that shows up in what the task actually produced.

Three rules define what may be attached:

1. Identity, not similarity. A candidate is found through a content/file
   identity key (`source_file`, `from_obs:` tag, `intent:` tag, admission
   `source_ref`, trigger `experience_id`). A title is never a key.
2. One voice per group. Duplicate storms collapsed into one representative
   (the task the rest already reference). 140 identical scans of one file must
   not become 140 pieces of "prior art".
3. Traceable or nothing. Every attached item carries a
   ``knowledge_join:<key>`` source plus the triple needed to walk back:
   archived task id, the artifact path, and the identity key that matched.
   Without the triple the attachment is refused, because a daily report that
   cannot be traced is a daily report that cannot be believed.

Modes are deliberately ordered: ``dry-run`` computes and writes nothing,
``canary`` attaches for exactly one nominated task, ``full`` attaches for any
task. Skipping a level is refused. Until a canary run produces an artifact
that carries a ``knowledge_join:`` trace, the verdict stays ``NOT_YET`` and
the system keeps its own leash.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.delivery_execution import resolve_delivery_path
from core.delivery_execution import verify_delivery
from core.delivery_execution import PROTOCOL as DELIVERY_PROTOCOL

INDEX_PROTOCOL = "ace.knowledge.join.v1"
POSTINGS_PROTOCOL = "ace.knowledge.identity-postings.v1"
HOT_CANDIDATE_LIMIT = 8
HOT_RECORDS_PER_TASK = 8
HOT_RECORD_BYTES = 65536
HOT_DELIVERY_BYTES = 262144
HOT_POINTER_BYTES = 800
PUBLIC_RESEARCH_CONTEXT_BYTES = 800
_ARCHIVED_TASK_ID = re.compile(r"RQ-[A-Za-z0-9_.-]{1,96}\Z")
JOIN_SOURCE_PREFIX = "knowledge_join:"

MODE_ORDER = ("dry-run", "canary", "full")

DEFAULTS: Dict[str, Any] = {
    "enabled": False,
    "mode": "dry-run",
    "budget_evidence_per_task": 3,
    "budget_evidence_per_day": 20,
    "stage_timeout_s": 120,
    "index_max_age_days": 7,
    "allow_legacy_archive_scan": False,
    "idle_compile_enabled": False,
    "public_research_context_enabled": False,
    "canary_task": None,
    "canary_success_receipt": None,
    "index_path": "09_KNOWLEDGE/join_index.v1.json",
    "report_dir": "06_RUNTIME/ace/data/knowledge_reuse",
}

IDENTITY_KEY_LABELS = ("file", "obs", "intent", "adm", "exp")


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def knowledge_source_revision(path: Path) -> Optional[List[int]]:
    """Cheap portable discovery revision; not evidence integrity or authority."""
    from stat import S_ISREG
    try:
        info = path.stat()
    except OSError:
        return None
    if not S_ISREG(info.st_mode):
        return None
    return [info.st_size, info.st_mtime_ns]


def identity_keys(task: Any) -> Dict[str, str]:
    """Identity keys of a task. Title is deliberately absent."""
    outputs = getattr(task, "outputs", None) or {}
    if not isinstance(outputs, dict):
        outputs = {}
    keys: Dict[str, str] = {}
    source_file = _text(outputs.get("source_file"))
    if source_file:
        keys["file"] = source_file
    for tag in (getattr(task, "tags", None) or []):
        tag = _text(tag)
        if tag.startswith("from_obs:") and tag[len("from_obs:"):]:
            keys.setdefault("obs", tag[len("from_obs:"):])
        if tag.startswith("intent:") and tag[len("intent:"):]:
            keys.setdefault("intent", tag[len("intent:"):])
    admission = outputs.get("admission")
    if isinstance(admission, dict) and admission.get("source_ref"):
        # Full-string exact match. Splitting on ":" would cut a Windows path
        # down to "C" and manufacture thousands of false friends.
        keys.setdefault("adm", _text(admission["source_ref"]))
    trigger = outputs.get("trigger")
    if isinstance(trigger, dict) and trigger.get("experience_id"):
        keys.setdefault("exp", _text(trigger["experience_id"]))
    return keys


def match_keys(subject_keys: Dict[str, str], candidate: Any) -> List[str]:
    outputs = getattr(candidate, "outputs", None) or {}
    if not isinstance(outputs, dict):
        outputs = {}
    matched: List[str] = []
    if "file" in subject_keys and _text(outputs.get("source_file")) == subject_keys["file"]:
        matched.append("file")
    tags = [_text(t) for t in (getattr(candidate, "tags", None) or [])]
    if "obs" in subject_keys and f"from_obs:{subject_keys['obs']}" in tags:
        matched.append("obs")
    if "intent" in subject_keys and f"intent:{subject_keys['intent']}" in tags:
        matched.append("intent")
    admission = outputs.get("admission")
    if ("adm" in subject_keys and isinstance(admission, dict)
            and _text(admission.get("source_ref")) == subject_keys["adm"]):
        matched.append("adm")
    trigger = outputs.get("trigger")
    if ("exp" in subject_keys and isinstance(trigger, dict)
            and _text(trigger.get("experience_id")) == subject_keys["exp"]):
        matched.append("exp")
    return matched


def join_key(matched: List[str], keys: Dict[str, str]) -> str:
    label = matched[0] if matched else "unknown"
    value = keys.get(label, "")
    digest = hashlib.sha256(f"{label}|{value}".encode("utf-8")).hexdigest()[:12]
    return f"{label}:{digest}"


def identity_posting_key(label: str, value: str) -> str:
    """Local exact address, not a semantic match or public anonymization."""
    return hashlib.sha256(json.dumps([label, value], ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def compile_identity_postings(archived: Any, *, lesson_digests: Optional[Dict[str, str]] = None,
                              compacted: Optional[Dict[str, int]] = None,
                              representatives: Optional[Dict[str, str]] = None) -> Dict[str, List[str]]:
    """Cold derivation; collapse only exact independently verified lesson digests.

    All archived records remain authoritative and untouched. Representatives
    of collapsed groups must be revalidated on the hot path; a changed
    representative requests a new cold build rather than hiding the group.
    """
    postings: Dict[str, set] = {}
    lessons = lesson_digests or {}
    seen: Dict[Tuple[str, str], str] = {}
    # Deterministic newest representative, preserving former exact-dedup rule.
    ordered = sorted(archived, key=lambda task: (_text(getattr(task, "created_at", "")),
                     _text(getattr(task, "task_id", ""))), reverse=True)
    for task in ordered:
        tid = getattr(task, "task_id", None)
        if (not isinstance(tid, str) or not _ARCHIVED_TASK_ID.fullmatch(tid)
                or getattr(task, "status", None) != "archived"
                or _text(getattr(task, "data_class", "PRIVATE")).strip().upper()
                not in {"PUBLIC", "CAPABILITY", "STRUCTURE"}):
            continue
        keys = set(identity_keys(task).items())
        for tag in getattr(task, "tags", None) or []:
            tag = _text(tag)
            for label, prefix in (("obs", "from_obs:"), ("intent", "intent:")):
                if tag.startswith(prefix) and tag[len(prefix):]:
                    keys.add((label, tag[len(prefix):]))
        for label, value in keys:
            key = identity_posting_key(label, value)
            digest = lessons.get(tid)
            if digest and (key, digest) in seen:
                if compacted is not None:
                    compacted[key] = compacted.get(key, 0) + 1
                if representatives is not None:
                    representatives[seen[(key, digest)]] = digest
                continue
            if digest:
                seen[(key, digest)] = tid
            postings.setdefault(key, set()).add(tid)
    return {key: sorted(ids) for key, ids in postings.items()}


def compile_verified_lesson_digests(archived: Any, index: Dict[str, Any],
                                    workspace: Path) -> Dict[str, str]:
    """Cold-only qualification of modern compact records, with original lineage."""
    found = {}
    for task in archived:
        tid = _text(getattr(task, "task_id", ""))
        keys = identity_keys(task)
        outputs = getattr(task, "outputs", None) or {}
        if (not keys or tid not in (index.get("by_task") or {})
                or (isinstance(outputs, dict) and outputs.get("terminal_non_convergent"))
                or KnowledgeReuseGate.group_of(task)):
            continue
        entry = candidate_evidence(task, list(keys), keys, index, workspace)
        if entry and entry.get("lesson_sha256"):
            found[tid] = entry["lesson_sha256"]
    return found


def lookup_identity_postings(index: Dict[str, Any], keys: Dict[str, str]) -> Tuple[List[str], str]:
    """Warm, bounded exact lookup. Check size before iterating any hot bucket.

    Oversized topics require cold distillation, not silent truncation: a
    missing opposing lesson cannot be treated as a resolved conflict.
    """
    if index.get("identity_postings_protocol") != POSTINGS_PROTOCOL:
        return [], "COMPILED_INDEX_REQUIRED"
    postings = index.get("identity_postings")
    if not isinstance(postings, dict):
        return [], "COMPILED_INDEX_INVALID"
    ids: set[str] = set()
    for label, value in keys.items():
        bucket = postings.get(identity_posting_key(label, value), [])
        if not isinstance(bucket, list):
            return [], "COMPILED_INDEX_INVALID"
        if len(bucket) > HOT_CANDIDATE_LIMIT:
            return [], "COLD_FUSION_REQUIRED"
        if any(not isinstance(tid, str) or not _ARCHIVED_TASK_ID.fullmatch(tid) for tid in bucket):
            return [], "COMPILED_INDEX_INVALID"
        if len(set(bucket)) != len(bucket):
            return [], "COMPILED_INDEX_INVALID"
        ids.update(bucket)
        if len(ids) > HOT_CANDIDATE_LIMIT:
            return [], "COLD_FUSION_REQUIRED"
    return sorted(ids), "OK"


ARCHIVE_COVERAGE_SCHEMA = "ace.knowledge.archive-coverage.v1"
_ARCHIVE_INCOMPLETE_REASONS = {
    "OVER_EVIDENCE_BUDGET", "DAILY_EVIDENCE_BUDGET", "COLD_FUSION_REQUIRED",
    "COLD_REBUILD_REQUIRED", "COMPILED_INDEX_REQUIRED", "COMPILED_INDEX_INVALID",
    "STAGE_TIMEOUT",
}


def incomplete_archive_coverage(plan: Dict[str, Any]) -> Optional[Dict[str, str]]:
    """Record a known gap, never assert archive completeness or authorize action."""
    reason = plan.get("reason")
    if not isinstance(reason, str) or reason not in _ARCHIVE_INCOMPLETE_REASONS:
        reason = "OVER_EVIDENCE_BUDGET" if any(
            row.get("reason") == "OVER_EVIDENCE_BUDGET"
            for row in plan.get("skipped", []) if isinstance(row, dict)
        ) else None
    if reason is None:
        return None
    return {"schema": ARCHIVE_COVERAGE_SCHEMA, "status": "INCOMPLETE", "reason": reason}


def task_archive_coverage(task: Any) -> Optional[Dict[str, str]]:
    outputs = getattr(task, "outputs", None)
    marker = outputs.get("knowledge_reuse_coverage") if isinstance(outputs, dict) else None
    if (isinstance(marker, dict) and marker.get("schema") == ARCHIVE_COVERAGE_SCHEMA
            and marker.get("status") == "INCOMPLETE"
            and isinstance(marker.get("reason"), str)
            and marker["reason"] in _ARCHIVE_INCOMPLETE_REASONS):
        return {"schema": ARCHIVE_COVERAGE_SCHEMA, "status": "INCOMPLETE", "reason": marker["reason"]}
    return None


class KnowledgeReuseGate:
    """Decides whether a task may be told about archived knowledge.

    The gate owns no scheduler. The daemon calls it once per in-flight task;
    scheduling, budgets and the daily report are the caller's bookkeeping.
    """

    def __init__(self, base_dir: Path, task_pool: Any, settings: Optional[Dict[str, Any]] = None):
        self.base_dir = Path(base_dir)
        self.task_pool = task_pool
        self.settings = {**DEFAULTS, **(settings or {})}
        self._archive_cache: Optional[Tuple[Tuple[int, float], List[Any]]] = None
        self._index_cache: Optional[Dict[str, Any]] = None
        self._index_cache_signature: Optional[Tuple[int, int, int, int]] = None
        self._canary_success_verified = False

    # ── switch ────────────────────────────────────────────
    @property
    def enabled(self) -> bool:
        return bool(self.settings.get("enabled"))

    @property
    def mode(self) -> str:
        mode = _text(self.settings.get("mode") or "dry-run").strip().lower()
        return mode if mode in MODE_ORDER else "dry-run"

    def record_canary_success(self, task_id: str, report: Dict[str, Any],
                              *, _trusted: bool = False) -> bool:
        """Advance the mode ladder only from the daemon's generated report."""
        if _trusted is not True:
            return False
        nominated = _text(self.settings.get("canary_task"))
        if not nominated or task_id != nominated or self.mode != "canary":
            return False
        if not isinstance(report, dict) or report.get("verdict") != "BENEFIT_PROVEN":
            return False
        # Citation receipts cannot promote a canary whose archive coverage
        # is explicitly incomplete. Check the current authoritative task too.
        if nominated in (report.get("archive_coverage_incomplete_tasks") or []):
            return False
        try:
            current = self.task_pool.load_task(nominated)
        except (OSError, ValueError, TypeError):
            return False
        if current is None or task_archive_coverage(current):
            return False
        changed = report.get("changed")
        contributions = changed.get("artifact_contributions") if isinstance(changed, dict) else None
        if not isinstance(contributions, list) or not contributions:
            return False
        required = ("task", "artifact", "source", "identity_key", "archived_task")
        if any(
            not isinstance(item, dict)
            or _text(item.get("task")) != nominated
            or any(not _text(item.get(field)).strip() for field in required)
            or not _text(item.get("source")).startswith(JOIN_SOURCE_PREFIX)
            for item in contributions
        ):
            return False
        self._canary_success_verified = True
        self.settings["canary_success_receipt"] = {
            "status": "BENEFIT_PROVEN",
            "task_id": nominated,
            "artifact_contributions": len(contributions),
        }
        return True

    def may_write(self, task_id: str) -> bool:
        """Dry-run never writes; full mode requires a verified canary receipt."""
        if not self.enabled:
            return False
        if self.mode == "dry-run":
            return False
        canary_task = _text(self.settings.get("canary_task"))
        if not canary_task:
            return False
        if self.mode == "canary":
            return task_id == canary_task
        return self._canary_success_verified and task_id != ""

    # ── index health ──────────────────────────────────────
    def index_path(self) -> Path:
        return self.base_dir / _text(self.settings.get("index_path"))

    def load_index(self) -> Tuple[Optional[Dict[str, Any]], str]:
        path = self.index_path()
        try:
            stat = path.stat()
        except FileNotFoundError:
            self._index_cache = None
            self._index_cache_signature = None
            return None, "INDEX_MISSING"
        except OSError as exc:
            self._index_cache = None
            self._index_cache_signature = None
            return None, f"INDEX_UNREADABLE:{type(exc).__name__}"
        signature = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns)
        if (self._index_cache is not None
                and self._index_cache.get("_path") == str(path)
                and self._index_cache_signature == signature):
            index = self._index_cache
        else:
            try:
                index = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                return None, f"INDEX_UNREADABLE:{type(exc).__name__}"
        if not isinstance(index, dict) or index.get("protocol") != INDEX_PROTOCOL:
            return None, "INDEX_PROTOCOL_MISMATCH"
        max_age_days = float(self.settings.get("index_max_age_days") or 7)
        try:
            from datetime import datetime

            built = datetime.fromisoformat(_text(index.get("built_at")))
            age_days = (datetime.now(built.tzinfo) - built).total_seconds() / 86400.0
        except (TypeError, ValueError):
            return None, "INDEX_BUILT_AT_INVALID"
        if age_days > max_age_days:
            return None, f"INDEX_STALE:{age_days:.1f}d"
        index["_path"] = str(path)
        self._index_cache = index
        self._index_cache_signature = signature
        return index, "OK"

    # ── archive view ──────────────────────────────────────
    def archived(self) -> List[Any]:
        # Legacy offline comparison only. Equal row count is NOT a revision:
        # after a task replacement or edit, return current records.
        return self.task_pool.list_tasks(status="archived", limit=10000)

    @staticmethod
    def group_of(task: Any) -> Optional[str]:
        """Group id of an archived task: the primary its references point at.

        Derived from the pool itself, so no external manifest is needed at run
        time and a rebuilt archive cannot desynchronise a side file.
        """
        references = [r for r in (getattr(task, "references", None) or []) if r]
        if not references:
            return None
        if getattr(task, "reference_count", 0) and len(references) != 1:
            return None  # ambiguous: not a clean single-primary collapse
        return references[0]

    # ── the reader ────────────────────────────────────────
    def plan(self, task: Any, evidence_budget: Optional[int] = None) -> Dict[str, Any]:
        """Compute what would be attached. Pure: never writes."""
        started = time.perf_counter()
        report: Dict[str, Any] = {
            "task": getattr(task, "task_id", None),
            "mode": self.mode,
            "enabled": self.enabled,
            "would_write": False,
            "index_status": "NOT_READ",
            "selected": [],
            "skipped": [],
            "expected_writes": {"evidence": 0, "reference_counts": 0},
            "verdict": "NOT_YET",
            "reason": None,
        }
        if not self.enabled:
            report["reason"] = "DISABLED"
            report["skipped_status"] = "DISABLED"
            return report
        subject_class = _text(getattr(task, "data_class", "PRIVATE")).strip().upper()
        if subject_class in {"PRIVATE", "CORE"}:
            report["reason"] = "EXPERIENCE_DATA_BOUNDARY_REFUSED"
            report["skipped_status"] = "EXPERIENCE_DATA_BOUNDARY_REFUSED"
            return report
        index, status = self.load_index()
        report["index_status"] = status
        if index is None:
            report["reason"] = status
            return report

        # A newly deposited lesson can be absent from otherwise valid warm
        # postings. Do not infer completeness from a stale discovery snapshot.
        # The foreground performs exactly one stat, not a source/index walk.
        if ("source_knowledge_revision" in index
                or index.get("source") == "ops/build_knowledge_join_index.py"):
            expected_revision = index.get("source_knowledge_revision")
            actual_revision = knowledge_source_revision(self.base_dir / "09_KNOWLEDGE" / "index.json")
            if ("source_knowledge_revision" not in index or expected_revision != actual_revision
                    or (expected_revision is not None and
                        (not isinstance(expected_revision, list) or len(expected_revision) != 2
                         or any(type(value) is not int for value in expected_revision)))):
                report["reason"] = "COLD_REBUILD_REQUIRED"
                report["skipped"].append({"reason": "SOURCE_KNOWLEDGE_REVISION_CHANGED"})
                report["archive_coverage"] = incomplete_archive_coverage(report)
                return report

        limit = int(evidence_budget if evidence_budget is not None
                    else self.settings.get("budget_evidence_per_task") or 3)
        subject_keys = identity_keys(task)
        report["identity_keys"] = subject_keys
        if not subject_keys:
            report["reason"] = "NO_IDENTITY_KEY"
            report["skipped_status"] = "NO_IDENTITY_KEY"
            return report

        ids, posting_status = lookup_identity_postings(index, subject_keys)
        cold_rebuild = False
        representatives = index.get("identity_compacted_representatives", {})
        compaction = index.get("identity_compacted_counts", {})
        if not isinstance(representatives, dict) or not isinstance(compaction, dict):
            report["reason"] = "COMPILED_INDEX_INVALID"
            return report
        if posting_status == "OK":
            report["selection_mode"] = "COMPILED_POSTINGS"
            report["indexed_candidates"] = len(ids)
            report["cold_compacted_memberships"] = sum(
                value for label, key in subject_keys.items()
                if type(value := compaction.get(identity_posting_key(label, key), 0)) is int
                and value > 0)
            archive = []
            # No list_tasks call, no whole-archive scan and no model call.
            # Re-read only the bounded candidates; the cold postings are
            # discovery hints, not current identity/permission evidence.
            for tid in ids:
                try:
                    candidate = self.task_pool.load_task(tid)
                except (OSError, ValueError, TypeError):
                    candidate = None
                if (candidate is None or getattr(candidate, "task_id", None) != tid
                        or getattr(candidate, "status", None) != "archived"
                        or not match_keys(subject_keys, candidate)):
                    report["skipped"].append({"task": tid, "reason": "POSTING_NO_LONGER_MATCHES"})
                    cold_rebuild = cold_rebuild or tid in representatives
                    continue
                archive.append(candidate)
        elif (posting_status == "COMPILED_INDEX_REQUIRED"
                and "identity_postings_protocol" not in index
                and "identity_postings" not in index
                and self.settings.get("allow_legacy_archive_scan") is True
                and self.mode == "dry-run"):
            report["selection_mode"] = "LEGACY_OFFLINE_SCAN"
            archive = self.archived()
        else:
            report["reason"] = posting_status
            report["archive_coverage"] = incomplete_archive_coverage(report)
            return report
        by_id = {t.task_id: t for t in archive}
        referenced = set(getattr(task, "references", None) or [])
        existing_sources = {
            _text(e.get("source")) for e in (getattr(task, "evidence", None) or [])
            if isinstance(e, dict)
        }

        # Older attachments used one source token per identity. Do not
        # attach a second reference for that same archived artifact merely
        # because a modern result-bound lesson has a more precise token.
        existing_archive_sources = {
            _text(e.get("source")) for e in (getattr(task, "evidence", None) or [])
            if isinstance(e, dict) and e.get("kind") == "archived_knowledge"
            and _text(e.get("source")).startswith(JOIN_SOURCE_PREFIX)
        }
        remaining_evidence = max(0, limit - len(existing_archive_sources))
        report["remaining_evidence_budget"] = remaining_evidence
        existing_artifacts = {
            (_text(e.get("archived_task")), _text(e.get("artifact")))
            for e in (getattr(task, "evidence", None) or [])
            if isinstance(e, dict) and e.get("kind") == "archived_knowledge"
        }
        candidates: Dict[str, List[str]] = {}
        for candidate in archive:
            matched = match_keys(subject_keys, candidate)
            if matched:
                candidates[candidate.task_id] = matched

        # One voice per group: a task that already references a primary is a
        # member of that collapse group, so the primary speaks for it.
        collapsed = 0
        kept: Dict[str, List[str]] = {}
        for tid, matched in candidates.items():
            candidate = by_id[tid]
            if getattr(candidate, "references", None) and self.group_of(candidate):
                collapsed += 1
                cold_rebuild = cold_rebuild or tid in representatives
                continue
            kept[tid] = matched
        if collapsed:
            report["skipped"].append({
                "reason": "GROUP_COLLAPSED_TO_PRIMARY",
                "count": collapsed,
            })

        def newest_first(tid: str) -> str:
            return _text(getattr(by_id[tid], "created_at", ""))

        selected: List[Dict[str, Any]] = []
        chosen_sources: set = set()
        fusion_groups: Dict[str, set] = {}
        for tid in sorted(kept, key=newest_first, reverse=True):
            candidate = by_id[tid]
            matched = kept[tid]
            entry = candidate_evidence(candidate, matched, subject_keys, index,
                                       workspace=self.base_dir)
            if entry is None:
                cold_rebuild = cold_rebuild or tid in representatives
                report["skipped"].append({
                    "task": tid, "via": matched,
                    "reason": _candidate_failure_reason(
                        candidate, index, self.base_dir
                    ),
                })
                continue
            if tid in representatives and entry.get("lesson_sha256") != representatives[tid]:
                cold_rebuild = True
                report["skipped"].append({"task": tid, "reason": "COMPACTED_LESSON_CHANGED"})
                continue
            candidate_outputs = getattr(candidate, "outputs", None) or {}
            if (entry.get("lesson_sha256") and isinstance(candidate_outputs, dict)
                    and not candidate_outputs.get("terminal_non_convergent")):
                fusion_groups.setdefault(entry["identity_key"], set()).add(entry["source"])
            if tid in referenced:
                report["skipped"].append({"task": tid, "via": matched,
                                          "reason": "ALREADY_REFERENCED"})
                continue
            if (entry["source"] in existing_sources
                    or (entry["archived_task"], entry["artifact"]) in existing_artifacts):
                report["skipped"].append({"task": tid, "via": matched,
                                          "reason": "ALREADY_ATTACHED"})
                continue
            if entry["source"] in chosen_sources:
                # Legacy identity-only candidates still collapse. Modern
                # result-bound lessons collapse only on exact content digest,
                # not on the shared intent alone.
                report["skipped"].append({"task": tid, "via": matched,
                                          "reason": "SAME_IDENTITY_AS_SELECTED"})
                continue
            outputs = getattr(candidate, "outputs", None) or {}
            if isinstance(outputs, dict) and outputs.get("terminal_non_convergent"):
                report["skipped"].append({"task": tid, "via": matched,
                                          "reason": "TERMINAL_NON_CONVERGENT"})
                continue
            if len(selected) < remaining_evidence:
                selected.append(entry)
                chosen_sources.add(entry["source"])
            else:
                report["skipped"].append({"task": tid, "via": matched,
                                          "reason": "OVER_EVIDENCE_BUDGET"})

        report["selected"] = selected
        report["fusion_groups"] = [
            {"identity_key": identity, "distinct_lessons": len(sources),
             "selected_sources": sorted(sources & chosen_sources),
             "decision": "REVIEW_IN_CURRENT_CONTEXT"}
            for identity, sources in sorted(fusion_groups.items()) if len(sources) > 1
        ]
        report["expected_writes"] = {
            "evidence": len(selected),
            "reference_counts": len({e["archived_task"] for e in selected}),
        }
        report["would_write"] = self.may_write(_text(getattr(task, "task_id", "")))
        # Bound the optional portable pointer payload in UTF-8 bytes. It is
        # not the full WorkerCapsule and not a model-specific token count.
        pointer_payload = [{key: entry[key] for key in ("source", "archived_task", "artifact")}
                           for entry in selected]
        report["pointer_bytes"] = len(json.dumps(pointer_payload, ensure_ascii=False,
                                                    separators=(",", ":")).encode("utf-8"))
        report["pointer_budget_bytes"] = HOT_POINTER_BYTES
        if report["pointer_bytes"] > HOT_POINTER_BYTES:
            report["skipped"].append({"reason": "COLD_POINTER_BUDGET"})
        if cold_rebuild or any(row.get("reason") in {"COLD_RECORD_FANOUT", "COLD_RECORD_TOO_LARGE",
                                     "COLD_DELIVERY_TOO_LARGE", "COLD_POINTER_BUDGET", "COMPILED_INDEX_INVALID"}
               for row in report["skipped"]):
            report["reason"] = "COLD_REBUILD_REQUIRED" if cold_rebuild else "COLD_FUSION_REQUIRED"
            report["selected"] = []
            report["expected_writes"] = {"evidence": 0, "reference_counts": 0}
            report["would_write"] = False
            for group in report["fusion_groups"]:
                group["selected_sources"] = []
        elapsed = time.perf_counter() - started
        report["elapsed_s"] = round(elapsed, 3)
        timeout = float(self.settings.get("stage_timeout_s") or 120)
        # perf_counter, not time(): on Windows time() has ~15ms granularity and
        # can step backwards, so a real overrun could read as zero.
        if elapsed > timeout:
            report["reason"] = "STAGE_TIMEOUT"
            report["selected"] = []
            for group in report.get("fusion_groups", []):
                group["selected_sources"] = []
            report["expected_writes"] = {"evidence": 0, "reference_counts": 0}
            report["would_write"] = False
        report["archive_coverage"] = incomplete_archive_coverage(report)
        return report

    def public_research_context(self, task: Any) -> Dict[str, Any]:
        """Project a bounded current PUBLIC lesson into the existing model turn.

        This is not a new retrieval owner, evidence grade, external authorization
        or write. The separately opted-in canary may use only the already held,
        currently valid, explicitly public result-bound references.
        """
        from core.mirror_constitution import validate_data_boundary

        def refuse(reason: str):
            return {"status": "HOLD", "reason": reason, "guidance": [], "sources": []}

        if (self.settings.get("public_research_context_enabled") is not True
                or not self.may_write(_text(getattr(task, "task_id", "")))):
            return {"status": "DISABLED", "guidance": [], "sources": []}

        def public_declared(record):
            outputs = getattr(record, "outputs", None)
            provenance = outputs.get("data_class_provenance") if isinstance(outputs, dict) else None
            return getattr(record, "data_class", None) == "PUBLIC" and provenance == {
                "data_class": "PUBLIC", "source": "declared"}

        if not public_declared(task):
            return refuse("MODEL_CONTEXT_NOT_EXPLICIT_PUBLIC")
        pointers = [row for row in (getattr(task, "evidence", None) or [])
                    if isinstance(row, dict) and row.get("kind") == "archived_knowledge"]
        if not pointers:
            return {"status": "NO_HELD_REFERENCE", "guidance": [], "sources": []}
        if len(pointers) > 3 or task_archive_coverage(task):
            return refuse("ARCHIVE_COVERAGE_INCOMPLETE")
        index, status = self.load_index()
        revision = knowledge_source_revision(self.base_dir / "09_KNOWLEDGE" / "index.json")
        if index is None or revision is None or index.get("source_knowledge_revision") != revision:
            return refuse("COLD_REBUILD_REQUIRED")
        keys = identity_keys(task)
        ids, posting_status = lookup_identity_postings(index, keys)
        if posting_status != "OK":
            return refuse("COLD_REBUILD_REQUIRED")
        guidance = []
        for pointer in pointers:
            tid = pointer.get("archived_task")
            if (not isinstance(tid, str) or not _ARCHIVED_TASK_ID.fullmatch(tid)
                    or tid not in ids or pointer.get("read_only") is not True
                    or not isinstance(pointer.get("lesson_sha256"), str)):
                return refuse("HELD_REFERENCE_NOT_CURRENT")
            try:
                source = self.task_pool.load_task(tid)
                if (not public_declared(source) or getattr(source, "status", None) != "archived"
                        or getattr(source, "task_id", None) != tid
                        or source.outputs.get("terminal_non_convergent")):
                    return refuse("SOURCE_NOT_CURRENT_PUBLIC")
                matched = match_keys(keys, source)
                if not matched:
                    return refuse("HELD_REFERENCE_NOT_CURRENT")
                current = candidate_evidence(source, matched, keys, index, workspace=self.base_dir)
                fields = ("source", "archived_task", "artifact", "identity_key", "lesson_sha256")
                if not current or any(current.get(key) != pointer.get(key) for key in fields):
                    return refuse("HELD_REFERENCE_NOT_CURRENT")
                payload, reason = _read_experience(source, current["artifact"], self.base_dir)
                if reason is not None or _bound_lesson_digest(payload) != current["lesson_sha256"]:
                    return refuse("HELD_REFERENCE_NOT_CURRENT")
                row = {"source": current["source"], "prior_verified_guidance": payload["conclusion"]}
                if not validate_data_boundary({"data_class": "PUBLIC"}, target="MODEL_CONTEXT", payload=row)["valid"]:
                    return refuse("MODEL_CONTEXT_BOUNDARY_REFUSED")
                guidance.append(row)
            except (OSError, ValueError, TypeError, KeyError, RuntimeError):
                return refuse("HELD_REFERENCE_UNREADABLE")
        encoded = json.dumps(guidance, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if len(encoded) > PUBLIC_RESEARCH_CONTEXT_BYTES or len({row["source"] for row in guidance}) != len(guidance):
            return refuse("RESEARCH_CONTEXT_BUDGET_OR_DUPLICATE")
        return {"status": "PREPARED_ADVISORY", "guidance": guidance,
                "sources": [row["source"] for row in guidance], "bytes": len(encoded),
                "context_sha256": hashlib.sha256(encoded).hexdigest()}

    # ── the only write, gated ─────────────────────────────
    def attach(self, task: Any, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Attach planned evidence. Refuses unless the gate says this task may write."""
        task_id = _text(getattr(task, "task_id", ""))
        if not self.may_write(task_id):
            return {"attached": 0, "reason": "WRITE_NOT_PERMITTED", "mode": self.mode}
        entries = plan.get("selected") or []
        coverage = incomplete_archive_coverage(plan)
        if not entries and coverage is None:
            return {"attached": 0, "reason": "NOTHING_SELECTED", "mode": self.mode}
        old_evidence = getattr(task, "evidence", None)
        old_outputs = getattr(task, "outputs", None)
        evidence = list(old_evidence or [])
        task.evidence = evidence
        outputs = dict(old_outputs or {})
        # A known gap stays a gap for the lifetime of this task. A later
        # bounded scan alone cannot certify the entire archive was covered.
        changed_coverage = coverage is not None and task_archive_coverage(task) != coverage
        if changed_coverage:
            outputs["knowledge_reuse_coverage"] = coverage
            task.outputs = outputs
        attached = 0
        for entry in entries:
            if entry["source"] in {_text(e.get("source")) for e in evidence if isinstance(e, dict)}:
                continue
            evidence.append({
                "source": entry["source"],
                "kind": "archived_knowledge",
                "detail": entry["note"],
                "archived_task": entry["archived_task"],
                "artifact": entry["artifact"],
                "identity_key": entry["identity_key"],
                "matched_via": entry["matched_via"],
                **({"lesson_sha256": entry["lesson_sha256"]} if entry.get("lesson_sha256") else {}),
                "read_only": True,
                "at": None,
            })
            attached += 1
        if attached or changed_coverage:
            try:
                persisted = self.task_pool.update_task(task)
            except Exception:
                task.evidence = old_evidence
                task.outputs = old_outputs
                raise
            if persisted is False:
                task.evidence = old_evidence
                task.outputs = old_outputs
                return {"attached": 0, "reason": "TASK_UPDATE_REFUSED", "mode": self.mode}
        if coverage and task_id == self.settings.get("canary_task"):
            self._canary_success_verified = False
            self.settings.pop("canary_success_receipt", None)
        return {"attached": attached, "reason": None, "mode": self.mode,
                **({"archive_coverage": task_archive_coverage(task)} if coverage else {})}


def _read_experience(candidate: Any, record_path: str,
                     workspace: Optional[Path]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Read at most one compact record; validate the same bytes used for identity."""
    if workspace is None:
        return None, "EXPERIENCE_RECORD_UNAVAILABLE"
    resolved = resolve_delivery_path(workspace, _text(record_path))
    if resolved is None or not resolved.is_file():
        return None, "EXPERIENCE_RECORD_UNAVAILABLE"
    try:
        with resolved.open("rb") as stream:
            raw = stream.read(HOT_RECORD_BYTES + 1)
        if len(raw) > HOT_RECORD_BYTES:
            return None, "COLD_RECORD_TOO_LARGE"
        payload = json.loads(raw)
    except (OSError, ValueError, UnicodeDecodeError):
        return None, "EXPERIENCE_RECORD_UNREADABLE"
    reason = _experience_payload_reason(candidate, payload)
    return (payload, None) if reason is None else (None, reason)


def _experience_record_reason(candidate: Any, record_path: str,
                               workspace: Optional[Path]) -> Optional[str]:
    return _read_experience(candidate, record_path, workspace)[1]


def _experience_payload_reason(candidate: Any, payload: Any) -> Optional[str]:
    task_id = _text(getattr(candidate, "task_id", ""))
    if not isinstance(payload, dict) or _text(payload.get("source_task_id")) != task_id:
        return "EXPERIENCE_OWNER_MISMATCH"
    candidate_class = _text(getattr(candidate, "data_class", "PRIVATE")).strip().upper()
    if candidate_class not in {"PUBLIC", "CAPABILITY", "STRUCTURE", "PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_CLASS_INVALID"
    if candidate_class in {"PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_BOUNDARY_REFUSED"
    data_class = _text(payload.get("data_class") or "PRIVATE").strip().upper()
    if data_class not in {"PUBLIC", "CAPABILITY", "STRUCTURE", "PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_CLASS_INVALID"
    if data_class in {"PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_BOUNDARY_REFUSED"
    if data_class != candidate_class:
        return "EXPERIENCE_DATA_CLASS_MISMATCH"
    if _text(payload.get("epistemic_status")).strip().upper() not in {
            "RULE", "VERIFIED_FACT", "EVIDENCE"}:
        return "EXPERIENCE_GRADE_NOT_REUSABLE"
    guardian = _text(getattr(candidate, "guardian_decision", "")).strip().lower()
    experience_type = _text(payload.get("experience_type")).strip().lower()
    valid_types = {
        "experience": {"pattern"},
        "constraint": {"constraint"},
        "axiom": {"axiom"},
    }
    if experience_type not in valid_types.get(guardian, set()):
        return "EXPERIENCE_CLASS_MISMATCH"
    verification = payload.get("verification")
    if not _verified_experience_verification(verification):
        return "EXPERIENCE_RECORD_UNVERIFIED"
    origin = payload.get("conclusion_origin")
    if origin is not None and not isinstance(origin, str):
        return "EXPERIENCE_RECORD_UNVERIFIED"
    if origin in {"UNVERIFIED_TASK_RESULT", "TASK_HYPOTHESIS"}:
        return "EXPERIENCE_RECORD_UNVERIFIED"
    if origin == "VERIFIED_TASK_RESULT":
        # New automatic deposits claim a verified *result*, not a verified
        # starting hypothesis. Refuse a modified task/result/record even if
        # its original receipt and filenames still exist.
        from core.experience_deposition import ExperienceDeposition
        conclusion, current_origin, current_verification = ExperienceDeposition._automatic_conclusion(
            candidate, ExperienceDeposition._verification_state(candidate))
        if (current_origin != origin or payload.get("conclusion") != conclusion
                or any(verification.get(key) != value for key, value in current_verification.items())):
            return "EXPERIENCE_RESULT_BINDING_MISMATCH"
    return None


def _candidate_eligibility_reason(candidate: Any) -> Optional[str]:
    """Require a reusable source class, Guardian disposition, and verified receipt."""
    task_id = _text(getattr(candidate, "task_id", ""))
    data_class = _text(getattr(candidate, "data_class", "PRIVATE")).strip().upper()
    if data_class not in {"PUBLIC", "CAPABILITY", "STRUCTURE", "PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_CLASS_INVALID"
    if data_class in {"PRIVATE", "CORE"}:
        return "EXPERIENCE_DATA_BOUNDARY_REFUSED"
    guardian = _text(getattr(candidate, "guardian_decision", "")).strip().lower()
    if guardian not in {"experience", "constraint", "axiom"}:
        return "GUARDIAN_NOT_QUALIFIED"
    outputs = getattr(candidate, "outputs", None)
    outputs = outputs if isinstance(outputs, dict) else {}
    if not _verified_receipt(outputs.get("verified_outcome_receipt"), task_id):
        return "TASK_OUTCOME_UNVERIFIED"
    return None


def _experience_paths(record_paths: List[str]) -> List[str]:
    result = []
    for value in record_paths:
        path_text = _text(value).replace("\\", "/")
        filename = Path(path_text).name
        if filename.startswith("EXP-") and filename.lower().endswith(".json"):
            result.append(path_text)
    return result


def _bounded_record_paths(index: Optional[Dict[str, Any]], task_id: str) -> Tuple[List[str], Optional[str]]:
    by_task = (index or {}).get("by_task") or {}
    if not isinstance(by_task, dict):
        return [], "COMPILED_INDEX_INVALID"
    record = by_task.get(task_id) or {}
    if not isinstance(record, dict):
        return [], "COMPILED_INDEX_INVALID"
    patterns, cards = record.get("patterns") or [], record.get("cards") or []
    if not isinstance(patterns, list) or not isinstance(cards, list):
        return [], "COMPILED_INDEX_INVALID"
    if len(patterns) + len(cards) > HOT_RECORDS_PER_TASK:
        return [], "COLD_RECORD_FANOUT"
    return patterns + cards, None


def _candidate_failure_reason(candidate: Any, index: Optional[Dict[str, Any]],
                              workspace: Optional[Path]) -> str:
    eligibility = _candidate_eligibility_reason(candidate)
    if eligibility:
        return eligibility
    task_id = _text(getattr(candidate, "task_id", ""))
    paths, path_reason = _bounded_record_paths(index, task_id)
    if path_reason:
        return path_reason
    exp_paths = _experience_paths(paths)
    if exp_paths:
        for path in exp_paths:
            reason = _experience_record_reason(candidate, path, workspace)
            if reason is None:
                continue
            if reason != "EXPERIENCE_RECORD_UNAVAILABLE":
                return reason
    if not paths and workspace is not None:
        outputs = getattr(candidate, "outputs", None) or {}
        delivery = outputs.get("delivery") if isinstance(outputs, dict) else None
        required = delivery.get("required_path") if isinstance(delivery, dict) else None
        if isinstance(required, str) and required:
            try:
                resolved = resolve_delivery_path(workspace, required)
                if resolved is not None and resolved.is_file() and resolved.stat().st_size > HOT_DELIVERY_BYTES:
                    return "COLD_DELIVERY_TOO_LARGE"
            except OSError:
                pass
    return "NO_TRACEABLE_ARTIFACT"


def _verified_experience_verification(verification: Any) -> bool:
    """Validate the evidence projection stored in Experience.verification."""
    if not isinstance(verification, dict) or verification.get("status") != "VERIFIED":
        return False
    if not _text(verification.get("verifier")) or not _text(verification.get("verified_at")):
        return False
    if not _text(verification.get("result_ref")) or not _text(verification.get("verification_ref")):
        return False
    try:
        groups = int(verification.get("independent_evidence_groups", 0) or 0)
    except (TypeError, ValueError):
        return False
    refs = verification.get("evidence_refs")
    return groups >= 2 and isinstance(refs, list) and len({
        _text(ref).strip() for ref in refs if _text(ref).strip()
    }) >= 2


def _verified_receipt(receipt: Any, task_id: str) -> bool:
    """Validate the existing receipt's minimum independent-evidence fields."""
    if not isinstance(receipt, dict) or receipt.get("status") != "VERIFIED":
        return False
    if _text(receipt.get("task_id")) != task_id:
        return False
    if not _text(receipt.get("verifier")) or not _text(receipt.get("verified_at")):
        return False
    if not _text(receipt.get("result_ref")) or not _text(receipt.get("verification_ref")):
        return False
    try:
        groups = int(receipt.get("independent_evidence_groups", 0) or 0)
    except (TypeError, ValueError):
        return False
    refs = receipt.get("evidence_refs")
    return groups >= 2 and isinstance(refs, list) and len({
        _text(ref).strip() for ref in refs if _text(ref).strip()
    }) >= 2


def _qualified_experience(candidate: Any, workspace: Optional[Path],
                          record_paths: List[str]) -> bool:
    eligibility = _candidate_eligibility_reason(candidate)
    if eligibility:
        return False
    experience_paths = _experience_paths(record_paths)
    if not experience_paths:
        return not record_paths
    return any(
        _experience_record_reason(candidate, path, workspace) is None
        for path in experience_paths
    )


def _bound_lesson_digest(payload: Optional[Dict[str, Any]]) -> Optional[str]:
    """Exact fingerprint of the already validated record, not semantic proof."""
    if not payload or payload.get("conclusion_origin") != "VERIFIED_TASK_RESULT":
        return None
    conclusion = payload.get("conclusion")
    if not isinstance(conclusion, str) or not conclusion.strip():
        return None
    value = [conclusion, payload.get("experience_type"), payload.get("data_class")]
    return hashlib.sha256(json.dumps(value, ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def candidate_evidence(candidate: Any, matched: List[str], subject_keys: Dict[str, str],
                       index: Optional[Dict[str, Any]],
                       workspace: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Build the traceable triple, or None when no qualified artifact can be named.

    The artifact must be a real file inside the workspace. An indexed experience
    is also screened against the archived owner task and its verified receipt;
    the existence of an EVIDENCE/RULE label alone does not qualify it.
    """
    task_id = _text(getattr(candidate, "task_id", ""))
    outputs = getattr(candidate, "outputs", None)
    if not isinstance(outputs, dict):
        outputs = {}
    artifact = None
    paths, path_reason = _bounded_record_paths(index, task_id)
    if path_reason or _candidate_eligibility_reason(candidate):
        return None
    exp_paths = _experience_paths(paths)
    lesson_payload = None
    if paths and not exp_paths:
        return None
    if workspace is not None:
        # One bounded read per checked record, not repeated parsing/validation.
        for normalized_path in exp_paths:
            payload, reason = _read_experience(candidate, normalized_path, workspace)
            if reason is not None:
                continue
            resolved = resolve_delivery_path(workspace, normalized_path)
            if resolved is not None:
                artifact = resolved.relative_to(Path(workspace).resolve()).as_posix()
                lesson_payload = payload
                break
        if artifact is None and not exp_paths and not paths:
            # A delivery-only candidate may be cited only when the archived
            # delivery verifier stored a matching, successful receipt.
            delivery = outputs.get("delivery")
            delivery = delivery if isinstance(delivery, dict) else {}
            required = _text(delivery.get("required_path")).strip().replace("\\", "/")
            verification = delivery.get("verification")
            if (required and isinstance(verification, dict)
                    and verification.get("protocol") == DELIVERY_PROTOCOL
                    and verification.get("satisfied") is True
                    and _text(verification.get("required_path")).replace("\\", "/") == required):
                resolved = resolve_delivery_path(workspace, required)
                expected_sha256 = _text(verification.get("content_sha256")).strip().lower()
                if resolved is not None and resolved.is_file() and expected_sha256:
                    fresh_verification = verify_delivery(candidate, workspace, max_bytes=HOT_DELIVERY_BYTES)
                    if (fresh_verification.get("protocol") == DELIVERY_PROTOCOL
                            and fresh_verification.get("satisfied") is True
                            and fresh_verification.get("content_sha256") == expected_sha256
                            and fresh_verification.get("required_path", "").replace("\\", "/") == required
                            and fresh_verification.get("success_metric") == verification.get("success_metric")):
                        artifact = resolved.relative_to(Path(workspace).resolve()).as_posix()
    if artifact is None:
        return None
    key = join_key(matched, subject_keys)
    lesson = _bound_lesson_digest(lesson_payload)
    if lesson:
        # Same verified lesson under the same exact intent gets the same
        # citation; distinct evidence-backed lessons get independent tokens.
        label = matched[0]
        key = label + ":" + hashlib.sha256(json.dumps(
            [label, subject_keys[label], lesson], ensure_ascii=False,
            separators=(",", ":")).encode("utf-8")).hexdigest()[:12]
    if not artifact:
        # A task with no knowledge artifact can still be cited, but only by its
        # own identity; without an artifact path the triple is incomplete.
        return None
    return {
        "source": f"{JOIN_SOURCE_PREFIX}{key}",
        "archived_task": task_id,
        "artifact": artifact,
        "identity_key": f"{matched[0]}={subject_keys.get(matched[0], '')}",
        "matched_via": list(matched),
        "created": _text(getattr(candidate, "created_at", ""))[:10],
        **({"lesson_sha256": lesson} if lesson else {}),
        "note": f"archived {task_id} produced {artifact}; matched by "
                f"{'+'.join(matched)} identity key",
    }


def artifact_contributions(task: Any, artifact_path: str, workspace: Path,
                           max_bytes: int = 2_000_000) -> List[Dict[str, Any]]:
    """Record traceable references in the delivered artifact, not causality.

    Bind the receipt to the current task and a held, qualified citation ID.
    Read only the byte budget plus one lookahead byte; exact token matching
    prevents truncated, prefixed or extended IDs from earning credit. This
    signal is evidence of a citation, not an independent proof of improvement.
    """
    task_id = _text(getattr(task, "task_id", "")).strip()
    if (not task_id or not isinstance(max_bytes, int)
            or isinstance(max_bytes, bool) or max_bytes <= 0):
        return []
    target = resolve_delivery_path(Path(workspace), _text(artifact_path).replace("\\", "/"))
    if target is None or not target.is_file():
        return []
    try:
        with target.open("rb") as stream:
            data = stream.read(max_bytes + 1)
    except (OSError, OverflowError):
        return []
    held: Dict[str, Dict[str, Any]] = {}
    for entry in (getattr(task, "evidence", None) or []):
        if not isinstance(entry, dict):
            continue
        source = _text(entry.get("source"))
        if (source.startswith(JOIN_SOURCE_PREFIX) and len(source) > len(JOIN_SOURCE_PREFIX)
                and all(_text(entry.get(field)).strip()
                        for field in ("archived_task", "artifact", "identity_key"))):
            held[source] = entry
    contributions: List[Dict[str, Any]] = []
    for source, entry in held.items():
        try:
            token = source.encode("utf-8")
        except UnicodeEncodeError:
            continue
        # Source IDs are ASCII identifiers; UTF-8 natural-language text can
        # surround them directly. The one-byte lookahead verifies the end of
        # a token even when it lies exactly at the scan budget.
        pattern = rb"(?<![A-Za-z0-9_:-])" + re.escape(token) + rb"(?![A-Za-z0-9_:-])"
        if not any(match.end() <= max_bytes for match in re.finditer(pattern, data)):
            continue
        contributions.append({
            "task": task_id,
            "artifact": _text(artifact_path).replace("\\", "/"),
            "source": source,
            "archived_task": entry.get("archived_task"),
            "cited_artifact": entry.get("artifact"),
            "identity_key": entry.get("identity_key"),
        })
    return contributions


def build_daily_report(date: str, mode: str, entries: List[Dict[str, Any]],
                       skip_reason: Optional[str] = None,
                       contributions: Optional[List[Dict[str, Any]]] = None
                       ) -> Dict[str, Any]:
    """The report must never confuse 'cited' with 'changed'."""
    cited_evidence: List[Dict[str, Any]] = []
    changed: Dict[str, Any] = {
        "duplicates_avoided": 0,
        "revive_instead_of_create": 0,
        "artifact_contributions": [],
        "deliveries": [],
        "failures": [],
        "misattributions": [],
    }
    skipped_reasons: List[str] = []
    for entry in entries:
        if entry.get("skipped_status"):
            skipped_reasons.append(entry["skipped_status"])
        for item in entry.get("selected") or []:
            cited_evidence.append({
                "task": entry.get("task"),
                "source": item.get("source"),
                "archived_task": item.get("archived_task"),
                "artifact": item.get("artifact"),
            })
        # A collapsed group is only a *saved duplicate* when reuse actually
        # reached a real task. In dry-run nothing was influenced, so counting
        # it would let a plan that cited nothing claim a win.
        if int(entry.get("attached") or 0) > 0:
            for item in entry.get("skipped") or []:
                if item.get("reason") == "GROUP_COLLAPSED_TO_PRIMARY":
                    changed["duplicates_avoided"] += int(item.get("count") or 0)
    changed["artifact_contributions"] = [
        c for c in (contributions or []) if c
    ]
    verdict = "BENEFIT_PROVEN" if _changed_nonempty(changed) else "NOT_YET"
    if skip_reason:
        verdict = "NO_RUN"
    return {
        "date": date,
        "mode": mode,
        "cited": {
            "evidence_selected": len(cited_evidence),
            "evidence_attached": sum(int(e.get("attached") or 0) for e in entries),
            "items": cited_evidence,
        },
        "changed": changed,
        "archive_coverage_incomplete_tasks": sorted({
            str(e["task"]) for e in entries if e.get("task") and e.get("archive_coverage")
        }),
        "skipped": {"reasons": sorted(set(skipped_reasons)) or [skip_reason] if (skipped_reasons or skip_reason) else [None]},
        "verdict": verdict,
    }


def _changed_nonempty(changed: Dict[str, Any]) -> bool:
    for key, value in changed.items():
        if isinstance(value, list) and value:
            return True
        if isinstance(value, int) and value:
            return True
    return False


def write_report(base_dir: Path, report: Dict[str, Any], report_dir: str = "06_RUNTIME/ace/data/knowledge_reuse") -> Path:
    """Overwrite-by-date: rerunning a day rewrites the same bytes, never appends."""
    directory = Path(base_dir) / report_dir
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"report-{report['date']}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                    encoding="utf-8", newline="\n")
    return path