"""
经验沉积系统 — 任务完成后的知识沉淀

每当任务从 approved/ 进入 archived/ 时，自动生成一条经验记录。

经验记录不独立存在，必须关联到：
  - 来源任务
  - 证据
  - 约束更新（如果有）
  - 词库概念（如果有）

经验分类（同时也是认知等级，不得混用）：
  - axiom: 公理 — VERIFIED_FACT，必须有独立验证收据
  - constraint: 约束 — RULE，必须有独立验证收据
  - pattern: 模式 — EVIDENCE，反复出现的结构，仍是可复核证据
  - lesson: 教训 — COUNTEREXAMPLE，失败或被废弃的经验
  - observation: 观察 — OBSERVATION，弱结论，供参考

升级闸门：一次执行结果在拿到 ``verified_outcome_receipt``（由
``core.outcome_receipt.OutcomeReceiptRecorder`` 产生，至少两份独立证据组）
之前只能停在 observation/pattern；未经独立验证的观察不得成为长期规则。
"""

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from .mirror_constitution import DATA_CLASSES, validate_data_boundary
from .outcome_receipt import OutcomeReceiptRecorder

# 经验类型 -> 认知等级。等级不可凭“证据条数”跳级。
EPISTEMIC_STATUS = {
    "observation": "OBSERVATION",
    "pattern": "EVIDENCE",
    "lesson": "COUNTEREXAMPLE",
    "constraint": "RULE",
    "axiom": "VERIFIED_FACT",
}

# 只有这两个等级属于“长期规则”，因此必须经过独立验证闸门。
LONG_TERM_TYPES = ("axiom", "constraint")

# 未验证时允许降级到的最高等级。
MAX_UNVERIFIED_TYPE = "pattern"


class Experience:
    """经验记录"""

    EXPERIENCE_TYPES = ["axiom", "constraint", "pattern", "lesson", "observation"]

    def __init__(
        self,
        experience_id: str,
        source_task_id: str,
        experience_type: str,
        conclusion: str,
        evidence: List[Dict],
        constraints_updated: List[str],
        related_concepts: List[str],
        tags: Optional[List[str]] = None,
        created_at: Optional[str] = None,
        data_class: str = "PRIVATE",
        epistemic_status: Optional[str] = None,
        verification: Optional[Dict] = None,
        downgrade_reason: str = "",
        depositing_lane: Optional[str] = None,
        conclusion_origin: str = "LEGACY_UNKNOWN",
    ):
        # Defaulted, not required: records written before this field existed
        # load clean, and a default of "unattributed" says so rather than
        # inventing a window that did the depositing.
        self.depositing_lane = depositing_lane or "unattributed"
        self.experience_id = experience_id
        self.source_task_id = source_task_id
        self.experience_type = experience_type if experience_type in self.EXPERIENCE_TYPES else "observation"
        self.conclusion = conclusion
        self.conclusion_origin = conclusion_origin
        self.evidence = evidence
        self.constraints_updated = constraints_updated
        self.related_concepts = related_concepts
        self.tags = tags or []
        classification = str(data_class or "PRIVATE").strip().upper()
        self.data_class = classification if classification in DATA_CLASSES else "PRIVATE"
        self.created_at = created_at or datetime.now().isoformat()
        self.reference_count = 0
        self.last_used_at = self.created_at
        self.last_used_by = "unspecified"
        self.epistemic_status = epistemic_status or EPISTEMIC_STATUS.get(self.experience_type, "OBSERVATION")
        self.verification = dict(verification or {})
        self.downgrade_reason = downgrade_reason
        # Which window deposited this. The shared substrate is where windows
        # meet; without provenance a steward reading a lesson cannot tell which
        # window learned it, and "who taught this" is the difference between a
        # shared result and an anonymous pile.
        self.depositing_lane = depositing_lane or "unattributed"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "experience_id": self.experience_id,
            "source_task_id": self.source_task_id,
            "experience_type": self.experience_type,
            "epistemic_status": self.epistemic_status,
            "conclusion": self.conclusion,
            "conclusion_origin": self.conclusion_origin,
            "evidence": self.evidence,
            "constraints_updated": self.constraints_updated,
            "related_concepts": self.related_concepts,
            "tags": self.tags,
            "data_class": self.data_class,
            "created_at": self.created_at,
            "reference_count": self.reference_count,
            "last_used_at": self.last_used_at,
            "last_used_by": self.last_used_by,
            "verification": self.verification,
            "downgrade_reason": self.downgrade_reason,
            "depositing_lane": self.depositing_lane,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Experience":
        value = dict(data)
        reference_count = int(value.pop("reference_count", 0) or 0)
        last_used_at = value.pop("last_used_at", None)
        last_used_by = value.pop("last_used_by", None)
        experience = cls(**value)
        experience.reference_count = reference_count
        experience.last_used_at = last_used_at or experience.created_at
        experience.last_used_by = last_used_by or "unspecified"
        return experience

    def touch(self, actor: str = "unspecified"):
        self.last_used_at = datetime.now().isoformat()
        self.reference_count += 1
        self.last_used_by = actor or "unspecified"


class ExperienceDeposition:
    """
    经验沉积器 — 负责将任务产出转化为可复用的知识

    目录结构：
    09_KNOWLEDGE/
        axiom/        公理
        constraint/   约束
        pattern/      模式
        lesson/       教训
        observation/  观察
        index.json    全局索引
    """

    EXPERIENCE_DIRS = {
        "axiom": "axiom",
        "constraint": "constraint",
        "pattern": "pattern",
        "lesson": "lesson",
        "observation": "observation",
    }

    def __init__(self, knowledge_dir: str):
        self.knowledge_dir = Path(knowledge_dir)
        self.index_path = self.knowledge_dir / "index.json"
        self._ensure_dirs()

    def _ensure_dirs(self):
        for subdir in self.EXPERIENCE_DIRS.values():
            (self.knowledge_dir / subdir).mkdir(parents=True, exist_ok=True)
        if not self.index_path.exists():
            self._save_index({})

    def _load_index(self) -> Dict:
        if self.index_path.exists():
            with open(self.index_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_index(self, index: Dict):
        # The record and the index have separate commit points. An interrupted
        # index write must leave the previous complete catalog available, not
        # truncate all previously indexed experience.
        temporary = None
        try:
            descriptor, name = tempfile.mkstemp(prefix="index.json.", suffix=".tmp",
                                                dir=self.knowledge_dir)
            temporary = Path(name)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(index, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.index_path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    @staticmethod
    def _experience_id(source_task_id: str, experience_type: str) -> str:
        """Return a stable, filesystem-safe identity for one deposition kind."""
        identity = f"{source_task_id}|{experience_type}"
        safe_task_id = re.sub(r"[^A-Za-z0-9._-]+", "_", source_task_id).strip("._-")
        safe_task_id = (safe_task_id or "task")[:48]
        digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:12]
        return f"EXP-{safe_task_id}-{experience_type}-{digest}"

    @staticmethod
    def _load_experience(path: Path) -> Optional[Experience]:
        try:
            with open(path, "r", encoding="utf-8") as f:
                value = json.load(f)
            return Experience.from_dict(value) if isinstance(value, dict) else None
        except (OSError, TypeError, ValueError, json.JSONDecodeError):
            return None

    def _find_existing(self, source_task_id: str, experience_type: str) -> Optional[Experience]:
        """Find current or legacy deposition without creating a duplicate."""
        index = self._load_index()
        for experience_id, record in index.items():
            if not isinstance(record, dict):
                continue
            if (
                record.get("source_task") != source_task_id
                or record.get("type") != experience_type
            ):
                continue
            path = Path(record.get("path", ""))
            experience = self._load_experience(path)
            if (
                experience
                and experience.source_task_id == source_task_id
                and experience.experience_type == experience_type
            ):
                return experience

        subdir = self.EXPERIENCE_DIRS.get(experience_type, "observation")
        for path in sorted((self.knowledge_dir / subdir).glob("EXP-*.json")):
            experience = self._load_experience(path)
            if (
                experience
                and experience.source_task_id == source_task_id
                and experience.experience_type == experience_type
            ):
                # A previous commit may have persisted the immutable record
                # but failed to register it. Replaying must finish the index
                # commit, without replacing the original conclusion.
                self._index_experience(experience, path)
                return experience
        return None


    @staticmethod
    def _verification_state(task) -> Dict[str, Any]:
        """Read the existing outcome-receipt proof instead of inferring trust."""
        outputs = getattr(task, "outputs", None)
        outputs = outputs if isinstance(outputs, dict) else {}
        receipt = outputs.get("verified_outcome_receipt")
        if not isinstance(receipt, dict) or receipt.get("status") != "VERIFIED":
            return {"status": "UNVERIFIED", "reason": "no_verified_outcome_receipt"}
        try:
            groups = int(receipt.get("independent_evidence_groups", 0) or 0)
        except (ValueError, TypeError, OverflowError):
            groups = 0
        raw_refs = receipt.get("evidence_refs")
        refs = list(dict.fromkeys(ref.strip() for ref in raw_refs
                    if isinstance(ref, str) and ref.strip())) if isinstance(raw_refs, list) else []
        if groups < 2 or len(refs) < 2:
            return {
                "status": "UNVERIFIED",
                "reason": "independent_evidence_required",
                "independent_evidence_groups": groups,
            }
        return {
            "status": "VERIFIED",
            "verifier": str(receipt.get("verifier", "")),
            "verified_at": str(receipt.get("verified_at", "")),
            "result_ref": str(receipt.get("result_ref", "")),
            "verification_ref": str(receipt.get("verification_ref", "")),
            "independent_evidence_groups": groups,
            "evidence_refs": refs,
        }

    @staticmethod
    def _automatic_conclusion(task, verification: Dict[str, Any]):
        """Project a textual result, never promote the starting hypothesis.

        Existing explicitly supplied conclusions retain their old path. Automatic
        archive deposits must have a receipt tied to the current task and result
        to claim a verified result. Missing/legacy/mismatched receipts remain
        non-promotional; old records are not silently rewritten.
        """
        result = getattr(task, "result", None)
        text = result.strip() if isinstance(result, str) else ""
        if isinstance(result, dict):
            values = {result[key].strip() for key in ("summary", "conclusion", "finding")
                      if isinstance(result.get(key), str) and result[key].strip()}
            if len(values) == 1:
                text = next(iter(values))
        outputs = getattr(task, "outputs", {})
        receipt = outputs.get("verified_outcome_receipt", {}) if isinstance(outputs, dict) else {}
        digest = OutcomeReceiptRecorder._hash(result)
        refs = receipt.get("evidence_refs", []) if isinstance(receipt, dict) else []
        bound = (
            bool(text) and isinstance(receipt, dict)
            and OutcomeReceiptRecorder.current_verified_receipt(task) is not None
            and verification.get("status") == "VERIFIED"
            and receipt.get("task_id") == task.task_id
            and receipt.get("result_sha256") == digest
            and all(str(receipt.get(key) or "").strip() for key in (
                "verifier", "verified_at", "result_ref", "verification_ref"))
            and isinstance(refs, list)
            and len({ref.strip() for ref in refs if isinstance(ref, str) and ref.strip()}) >= 2
        )
        if bound:
            return text, "VERIFIED_TASK_RESULT", {**verification, "result_sha256": digest}
        if verification.get("status") == "VERIFIED":
            verification = {"status": "UNVERIFIED", "reason": "automatic_result_not_bound"}
        if text:
            return text, "UNVERIFIED_TASK_RESULT", verification
        # Historical hypothesis remains a reference, not an established fact.
        return task.hypothesis or task.title, "TASK_HYPOTHESIS", verification

    def _persist_experience(self, experience: Experience, path: Path) -> None:
        """Persist one experience record atomically, then refresh the index."""
        temporary = path.with_suffix(".json.tmp")
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(experience.to_dict(), handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        self._index_experience(experience, path)

    def _index_experience(self, experience: Experience, path: Path) -> None:
        index = self._load_index()
        entry = {
            "path": str(path),
            "type": experience.experience_type,
            "epistemic_status": experience.epistemic_status,
            "conclusion": experience.conclusion[:100],
            "source_task": experience.source_task_id,
        }
        existing = index.get(experience.experience_id)
        if experience.experience_id in index and (
            not isinstance(existing, dict)
            or existing.get("source_task") not in (None, "", experience.source_task_id)
            or existing.get("type") not in (None, "", experience.experience_type)
        ):
            raise RuntimeError(f"experience_index_identity_collision:{experience.experience_id}")
        if existing != entry:
            index[experience.experience_id] = entry
            self._save_index(index)

    def _local_version_record(self, experience: "Experience"):
        """Resolve only this exact experience version inside its local store."""
        index = self._load_index()
        record = index.get(experience.experience_id)
        subdir = self.EXPERIENCE_DIRS.get(experience.experience_type, "observation")
        fallback = self.knowledge_dir / subdir / f"{experience.experience_id}.json"
        candidates = [fallback]
        if (isinstance(record, dict) and record.get("source_task") == experience.source_task_id
                and record.get("type") == experience.experience_type and record.get("path")):
            candidates.insert(0, Path(record["path"]))
        root = self.knowledge_dir.resolve()
        for path in candidates:
            try:
                path = path.resolve()
                path.relative_to(root)
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError, TypeError, RuntimeError):
                continue
            if (isinstance(data, dict) and data.get("experience_id") == experience.experience_id
                    and data.get("source_task_id") == experience.source_task_id
                    and data.get("experience_type") == experience.experience_type):
                return path, data
        return None, None

    @staticmethod
    def _write_reference_metadata(path: Path, data: Dict[str, Any]) -> None:
        """Update read metadata without rewriting/indexing another version."""
        temporary = None
        try:
            descriptor, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
            temporary = Path(name)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def _persist_lane_only(self, experience: "Experience") -> None:
        """Attach donating-lane metadata to the exact persisted version."""
        path, data = self._local_version_record(experience)
        if path is None or data.get("depositing_lane") == experience.depositing_lane:
            return
        data["depositing_lane"] = experience.depositing_lane
        self._write_reference_metadata(path, data)

    def deposit(
        self,
        task,
        experience_type: Optional[str] = None,
        conclusion: Optional[str] = None,
        constraints_updated: Optional[List[str]] = None,
        related_concepts: Optional[List[str]] = None,
        lane: Optional[str] = None,
    ) -> Experience:
        """
        将任务转化为经验记录并沉积

        未经独立验证的执行结果不会成为长期规则：``axiom``/``constraint``
        会降到 ``pattern``，并在记录里留下降级原因与验证缺口。

        ``lane`` is the depositing window's claim on the ``09_KNOWLEDGE``
        area. It is recorded on the experience itself so the shared verified
        substrate says who put what in it, instead of a flat pile where a
        steward reading a lesson cannot tell which window learned it. It does
        not gate the write: 09_KNOWLEDGE is the shared substrate every window
        is meant to reach, and a refusal here would close the very door this
        closes. The lane is provenance, not permission.
        """
        if experience_type is None:
            if task.guardian_decision in Experience.EXPERIENCE_TYPES:
                experience_type = task.guardian_decision
            else:
                experience_type = "observation"
        if experience_type not in Experience.EXPERIENCE_TYPES:
            experience_type = "observation"

        verification = self._verification_state(task)
        actual, origin, current_verification = self._automatic_conclusion(task, verification)
        if isinstance(conclusion, str) and conclusion.strip():
            # A supplied summary cannot borrow a receipt for different text.
            if origin == "VERIFIED_TASK_RESULT" and conclusion.strip() == actual:
                resolved_conclusion, conclusion_origin, verification = actual, origin, current_verification
            else:
                resolved_conclusion, conclusion_origin = conclusion, "EXPLICIT_CONCLUSION"
                if verification.get("status") == "VERIFIED":
                    verification = {"status": "UNVERIFIED", "reason": "explicit_conclusion_not_bound"}
        else:
            resolved_conclusion, conclusion_origin, verification = actual, origin, current_verification

        downgrade_reason = ""
        if experience_type in LONG_TERM_TYPES and verification["status"] != "VERIFIED":
            downgrade_reason = "downgraded_from_{}:{}".format(
                experience_type, verification.get("reason", "unverified")
            )
            experience_type = MAX_UNVERIFIED_TYPE

        # An independently verified result is a different immutable observation
        # from an earlier unverified deposit of the same task and kind. Bind its
        # address to the proof rather than overwriting the earlier history.
        verified_revision = conclusion_origin == "VERIFIED_TASK_RESULT"
        exp_id = self._experience_id(task.task_id, experience_type)
        if verified_revision:
            revision = OutcomeReceiptRecorder._hash({
                "verification": verification,
                "data_class": getattr(task, "data_class", "PRIVATE"),
            })
            exp_id = f"{exp_id}-v{revision[:24]}"
            path = self.knowledge_dir / self.EXPERIENCE_DIRS[experience_type] / f"{exp_id}.json"
            if path.exists():
                current = self._load_experience(path)
                if (not current or current.source_task_id != task.task_id
                        or current.experience_type != experience_type
                        or current.conclusion_origin != conclusion_origin
                        or current.conclusion != resolved_conclusion or current.verification != verification
                        or current.data_class != getattr(task, "data_class", "PRIVATE")):
                    raise RuntimeError(f"experience_identity_collision:{exp_id}")
                self._index_experience(current, path)
                return current

        existing = self._find_existing(task.task_id, experience_type)
        if existing is not None and (
            (not verified_revision and existing.verification.get("status") != "VERIFIED") or (
                existing.conclusion_origin == conclusion_origin and existing.conclusion == resolved_conclusion
                and existing.verification == verification and existing.data_class == getattr(task, "data_class", "PRIVATE"))):
            # A re-deposit of something already on file must still carry its
            # provenance. Before this the early return handed back the stored
            # record untouched, so a depositing lane passed on the second and
            # later attempts was silently dropped - 67 lessons written by
            # tombstoning all came back unattributed because every one of them
            # hit this branch. Claiming the substrate records its authors is
            # worthless if the second writer is invisible.
            if lane and existing.depositing_lane in ("", "unattributed"):
                existing.depositing_lane = lane
                self._persist_lane_only(existing)
            return existing

        if not verified_revision:
            exp_id = self._experience_id(task.task_id, experience_type)

        evidence = []
        for ev in (task.evidence or [])[:10]:
            if isinstance(ev, dict):
                evidence.append({
                    "content": ev.get("content", "")[:300],
                    "source": ev.get("source", ""),
                })

        exp = Experience(
            experience_id=exp_id,
            source_task_id=task.task_id,
            experience_type=experience_type,
            conclusion=resolved_conclusion,
            evidence=evidence,
            constraints_updated=constraints_updated or [],
            related_concepts=related_concepts or [],
            tags=task.tags + [experience_type],
            data_class=getattr(task, "data_class", "PRIVATE"),
            verification=verification,
            downgrade_reason=downgrade_reason,
            depositing_lane=lane or "unattributed",
            conclusion_origin=conclusion_origin,
        )

        boundary = validate_data_boundary({"data_class": exp.data_class}, target="INTERNAL")
        if not boundary["valid"]:
            raise ValueError("experience_data_boundary_invalid:" + ",".join(boundary["errors"]))

        subdir = self.EXPERIENCE_DIRS.get(experience_type, "observation")
        exp_path = self.knowledge_dir / subdir / f"{exp_id}.json"
        if exp_path.exists():
            concurrent = self._load_experience(exp_path)
            if (
                not concurrent
                or concurrent.source_task_id != task.task_id
                or concurrent.experience_type != experience_type
                or (verification.get("status") != "VERIFIED" and concurrent.verification.get("status") == "VERIFIED")
            ):
                raise RuntimeError(f"experience_identity_collision:{exp_id}")
            self._index_experience(concurrent, exp_path)
            return concurrent

        try:
            self._persist_experience(exp, exp_path)
        except FileExistsError:
            concurrent = self._load_experience(exp_path)
            if (
                not concurrent
                or concurrent.source_task_id != task.task_id
                or concurrent.experience_type != experience_type
                or (verification.get("status") != "VERIFIED" and concurrent.verification.get("status") == "VERIFIED")
            ):
                raise RuntimeError(f"experience_identity_collision:{exp_id}")
            self._index_experience(concurrent, exp_path)
            return concurrent

        return exp

    def deposit_from_task(self, task, lexicon=None, lane: Optional[str] = None) -> Optional[Experience]:
        """
        根据 Guardian 判决自动选择经验类型并沉积

        guardian_decision 映射：
          axiom → axiom
          constraint → constraint
          experience → pattern
          discard → lesson

        ``lane`` names the depositing window. The daemon's archivist calls this,
        and before the parameter existed every record the production lifecycle
        wrote was anonymous - 9 patterns created on 2026-10-15 alone, and the
        whole historical population before that. Optional so callers that have
        no window to name still work; they simply deposit unattributed.
        """
        decision = task.guardian_decision or "observation"

        type_map = {
            "axiom": "axiom",
            "constraint": "constraint",
            "experience": "pattern",
            "discard": "lesson",
        }
        exp_type = type_map.get(decision, "observation")

        related = []
        if lexicon:
            for kw in task.title.split()[:5]:
                kw = kw.strip()
                if len(kw) >= 2:
                    c = lexicon.get_concept(kw)
                    if c:
                        related.append(c["name"])

        constraints = []
        if exp_type == "constraint":
            constraints.append(f"来自任务: {task.task_id}")
            actual, origin, _ = self._automatic_conclusion(task, self._verification_state(task))
            if origin == "VERIFIED_TASK_RESULT":
                constraints.append(actual)

        return self.deposit(
            task=task,
            experience_type=exp_type,
            constraints_updated=constraints,
            related_concepts=related,
            lane=lane,
        )

    @classmethod
    def verified_archive_ready(cls, task) -> bool:
        """The existing independent outcome and Guardian gates must both pass."""
        return (
            getattr(task, "status", None) == "archived"
            and getattr(task, "guardian_decision", None) in {"experience", "constraint", "axiom"}
            and getattr(task, "data_class", None) in {"PUBLIC", "CAPABILITY", "STRUCTURE"}
            and cls._automatic_conclusion(task, cls._verification_state(task))[1] == "VERIFIED_TASK_RESULT"
        )

    def get_all(self, experience_type: Optional[str] = None, limit: int = 50) -> List[Experience]:
        """获取所有经验记录"""
        experiences = []
        types_to_check = [experience_type] if experience_type else list(self.EXPERIENCE_DIRS.keys())

        for etype in types_to_check:
            subdir = self.EXPERIENCE_DIRS.get(etype, "observation")
            exp_dir = self.knowledge_dir / subdir
            if not exp_dir.exists():
                continue
            for fpath in exp_dir.glob("EXP-*.json"):
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    experiences.append(Experience.from_dict(data))
                except Exception:
                    pass

        experiences.sort(key=lambda e: e.reference_count, reverse=True)

        # Sort by reuse, but do not let age hide a freshly written record: a
        # deposit made moments ago has reference_count 0 and would be pushed
        # outside any limit by the 900 records that predate it, which makes a
        # window unable to read back what it just learned - the loop closing
        # nowhere. Recent records are therefore always in the window; the
        # remaining budget goes to the most reused, as before.
        newest_first = sorted(experiences, key=lambda e: e.created_at, reverse=True)
        keep = min(len(newest_first), max(limit // 2, 25))
        recent_ids = {e.experience_id for e in newest_first[:keep]}

        head = [e for e in experiences if e.experience_id in recent_ids]
        tail = [e for e in experiences if e.experience_id not in recent_ids]
        return (head + tail)[:limit]

    def find_related(self, keyword: str, limit: int = 10,
                     actor: str = "unspecified",
                     from_lane: Optional[str] = None) -> List[Experience]:
        """根据关键词查找相关经验；调用方具名，复用可审计归属。

        ``from_lane`` scopes the search to what one window deposited. Without it
        the store is one undifferentiated pile, and a window asking about its own
        subject gets everybody else's answers mixed in - which is how the shared
        substrate becomes noise again. The default stays open: lineage may weight
        a retrieval, but it must never seal off what another window learned.

        A reading of what another window deposited is *not* reuse. A lesson rises
        to a shared result only when the window that deposited it reads it back,
        so cross-lane hits are still shown but are not counted as provenance for
        the reader - otherwise "the same words appeared somewhere" would launder
        itself into "this window learned".
        """
        all_exp = self.get_all(limit=200)
        results = []
        kw = keyword.lower()
        for exp in all_exp:
            score = 0
            if kw in exp.conclusion.lower():
                score += 3
            if kw in exp.source_task_id.lower():
                score += 2
            for tag in exp.tags:
                if kw in tag.lower():
                    score += 1
            if score > 0:
                exp.touch(actor=actor)
                results.append((score, exp))
        results.sort(key=lambda x: -x[0])
        selected = [e for _, e in results[:limit]]
        if from_lane:
            wanted = [e for e in selected if e.depositing_lane == from_lane]
            others = [e for e in selected if e.depositing_lane != from_lane]
            # same lane first, then everything else, so scoping is a preference
            # and not a wall
            selected = wanted + others
        selected = selected[:limit]
        # Persist the exact version's retrieval metadata. This counts a read,
        # not a verified changed decision or a closed learning loop.
        for exp in selected:
            self._record_reuse(exp)
        return selected

    def _record_reuse(self, experience: Experience) -> None:
        """Record retrieval metadata only; retrieval is not proof of benefit."""
        try:
            path, current = self._local_version_record(experience)
            if path is None:
                return
            current["reference_count"] = int(current.get("reference_count", 0) or 0) + 1
            current["last_used_at"] = experience.last_used_at
            current["last_used_by"] = experience.last_used_by
            self._write_reference_metadata(path, current)
            experience.reference_count = current["reference_count"]
        except (OSError, ValueError, TypeError, OverflowError):
            # Read bookkeeping cannot break a research path or claim a write
            # succeeded on corrupt/missing history.
            return

    def get_stats(self) -> Dict[str, Any]:
        """获取经验库统计"""
        stats = {}
        total = 0
        for etype, subdir in self.EXPERIENCE_DIRS.items():
            count = len(list((self.knowledge_dir / subdir).glob("EXP-*.json")))
            stats[etype] = count
            total += count
        return {"total": total, "by_type": stats}
