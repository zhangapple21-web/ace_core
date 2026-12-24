"""Rebuild 09_KNOWLEDGE/join_index.v1.json from the authoritative stores.

The reader (`core/knowledge_reuse.py`) trusts this file completely: if it is
missing, stale, or names artifacts that do not exist, the reuse stage plans
nothing. The existing daemon has an explicitly opt-in idle compilation hook;
default deployment remains unchanged. Rebuild the derived index before enabling reuse.

This rebuilds it from the two things that ARE authoritative:

  * ``09_KNOWLEDGE/index.json`` + the per-record files, for what knowledge exists
  * ``task_pool/archived``, for which archived task owns which record

It reads the knowledge index, Experience records, and archived task files
without constructing ``TaskPool`` (whose constructor performs runtime recovery).
The builder writes only the derived join index atomically; it never mutates the
TaskPool, promotes, grades, or deletes anything.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Set

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.knowledge_reuse import INDEX_PROTOCOL, POSTINGS_PROTOCOL, compile_identity_postings, compile_verified_lesson_digests, knowledge_source_revision  # noqa: E402

KNOWLEDGE = ROOT / "09_KNOWLEDGE"
INDEX_PATH = KNOWLEDGE / "join_index.v1.json"
KNOWLEDGE_INDEX = KNOWLEDGE / "index.json"
# Optional test seam only. Production discovery below reads archived task files
# directly so importing/running this builder cannot trigger TaskPool recovery.
POOL = None


def _load_index(index_path: Path, *, strict: bool = False) -> Dict[str, Any]:
    if not index_path.exists():
        if strict:
            raise ValueError("source knowledge index missing")
        return {}
    try:
        value = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        if strict:
            raise ValueError("source knowledge index unreadable")
        return {}
    if strict and not isinstance(value, dict):
        raise ValueError("source knowledge index invalid")
    return value if isinstance(value, dict) else {}


def _record_from_path(path_text: str, root: Path, knowledge: Path) -> Dict[str, Any] | None:
    path = Path(path_text)
    if not path.is_absolute():
        path = knowledge / path_text
    try:
        path = path.resolve()
        relative_path = path.relative_to(root.resolve())
        if not path.is_file():
            return None
    except (OSError, ValueError, RuntimeError):
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict):
        return None
    return {
        "experience_id": str(payload.get("experience_id") or path.stem),
        "source_task_id": str(payload.get("source_task_id") or ""),
        "experience_type": str(payload.get("experience_type") or ""),
        # Absent on pre-merge records. Grade is derived from experience_type so a
        # reader can still tell a RULE from an OBSERVATION without a rewrite.
        "epistemic_status": str(
            payload.get("epistemic_status")
            or {"axiom": "VERIFIED_FACT", "constraint": "RULE",
                "pattern": "EVIDENCE", "lesson": "COUNTEREXAMPLE",
                "observation": "OBSERVATION"}.get(
                    str(payload.get("experience_type") or ""), "UNKNOWN")
        ),
        # A persisted index must survive moving the workspace to another
        # host. Only publish paths already resolved within the source root.
        "path": relative_path.as_posix(),
    }


def _archived_tasks(root: Path, pool: Any) -> list[Any]:
    """Cold metadata read without constructing/recovering TaskPool."""
    if pool is not None:
        return list(pool.list_tasks(status="archived", limit=100000))

    archived_dir = root / "task_pool" / "archived"
    found = []
    if not archived_dir.is_dir():
        return found
    for path in archived_dir.glob("RQ-*.json"):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if (isinstance(payload, dict)
                and payload.get("status") == "archived"
                and str(payload.get("task_id") or "") == path.stem):
            found.append(SimpleNamespace(task_id=path.stem, status="archived",
                data_class=payload.get("data_class", "PRIVATE"),
                outputs=payload.get("outputs"), tags=payload.get("tags"),
                result=payload.get("result"), hypothesis=payload.get("hypothesis"),
                guardian_decision=payload.get("guardian_decision"), created_at=payload.get("created_at"),
                references=payload.get("references"), reference_count=payload.get("reference_count")))
    return found


def build(root: Path | None = None) -> Dict[str, Any]:
    """Default CLI or explicitly scoped daemon workspace; no global mutation."""
    strict = root is not None
    if root is None:
        root, knowledge, index_path, pool = ROOT, KNOWLEDGE, KNOWLEDGE_INDEX, POOL
    else:
        root = Path(root).resolve()
        knowledge = root / "09_KNOWLEDGE"
        index_path, pool = knowledge / "index.json", None
    revision = knowledge_source_revision(index_path)
    knowledge_index = _load_index(index_path, strict=strict)

    by_task: Dict[str, Dict[str, List[str]]] = {}
    by_experience: Dict[str, List[str]] = {}
    dangling: List[Dict[str, str]] = []
    graded = {"RULE": 0, "VERIFIED_FACT": 0, "EVIDENCE": 0,
              "COUNTEREXAMPLE": 0, "OBSERVATION": 0, "UNKNOWN": 0}

    for experience_id, entry in knowledge_index.items():
        if not isinstance(entry, dict):
            continue
        record = _record_from_path(str(entry.get("path", "")), root, knowledge)
        if record is None:
            # A copied chip may carry a host-specific old index. Never follow
            # that external path: recover only the canonical local experience
            # file named by the existing index ID and known grade.
            kind = entry.get("type")
            if (isinstance(kind, str) and kind in
                    {"axiom", "constraint", "pattern", "lesson", "observation"}
                    and re.fullmatch(r"EXP-[A-Za-z0-9_.-]{1,128}", str(experience_id))):
                local = knowledge / kind / (str(experience_id) + ".json")
                candidate = _record_from_path(str(local), root, knowledge)
                expected_owner = str(entry.get("source_task") or "")
                if (candidate is not None and candidate["experience_id"] == str(experience_id)
                        and candidate["experience_type"] == kind
                        and (not expected_owner or candidate["source_task_id"] == expected_owner)):
                    record = candidate
        if record is None:
            dangling.append({"id": str(experience_id),
                             "reason": "path_missing_or_unreadable"})
            continue
        graded[record["epistemic_status"]] = \
            graded.get(record["epistemic_status"], 0) + 1
        source_task = record["source_task_id"]
        if not source_task:
            continue
        slot = by_task.setdefault(source_task, {"patterns": [], "cards": []})
        slot["patterns"].append(record["path"])
        by_experience.setdefault(record["experience_id"], []).append(record["path"])

    # Keep only tasks that are genuinely archived: the reader joins on the
    # archive, and pointing at a live task would invite reuse of work in flight.
    archived = _archived_tasks(root, pool)
    archived_ids = {task.task_id for task in archived}
    live_only = [tid for tid in by_task if tid not in archived_ids]
    for task_id in live_only:
        by_task.pop(task_id, None)
    surviving_paths = {path for slot in by_task.values() for path in slot["patterns"]}
    for experience_id, paths in list(by_experience.items()):
        kept = [path for path in paths if path in surviving_paths]
        if kept:
            by_experience[experience_id] = kept
        else:
            by_experience.pop(experience_id, None)

    for slot in by_task.values():
        slot["patterns"] = sorted(set(slot["patterns"]))

    compacted: Dict[str, int] = {}
    representatives: Dict[str, str] = {}
    lessons = compile_verified_lesson_digests(archived, {"by_task": by_task}, root)
    postings = compile_identity_postings(archived, lesson_digests=lessons,
                                         compacted=compacted, representatives=representatives)
    if knowledge_source_revision(index_path) != revision:
        raise ValueError("knowledge source changed during cold compilation")
    return {
        "protocol": INDEX_PROTOCOL,
        "source_knowledge_revision": revision,
        "built_at": datetime.now().isoformat(),
        "source": "ops/build_knowledge_join_index.py",
        "endpoints": {
            "knowledge_records": len(knowledge_index),
            "indexed_records": sum(len(s["patterns"]) for s in by_task.values()),
            "archived_tasks": len(by_task),
            "dropped_not_archived": len(live_only),
            "dangling": len(dangling),
            "by_epistemic_status": graded,
        },
        "identity_postings_protocol": POSTINGS_PROTOCOL,
        "identity_postings": postings,
        "identity_compacted_counts": compacted,
        "identity_compacted_representatives": representatives,
        "by_task": by_task,
        "by_experience": by_experience,
        "dangling": dangling,
    }


def write_index(payload: Dict[str, Any], path: Path) -> None:
    """Atomically replace only the derived index."""
    import tempfile
    fd, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=1, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def rebuild_workspace(root: Path) -> Dict[str, Any]:
    """Called by the existing lock-holding daemon during opted-in idle time."""
    root = Path(root).resolve()
    path = root / "09_KNOWLEDGE" / "join_index.v1.json"
    if not path.parent.resolve().is_relative_to(root) or not path.resolve().is_relative_to(root):
        raise ValueError("derived index escapes workspace")
    payload = build(root)
    write_index(payload, path)
    return payload


def main() -> int:
    payload = build()
    write_index(payload, INDEX_PATH)

    endpoints = payload["endpoints"]
    print("knowledge_join index rebuilt:", INDEX_PATH)
    print(f"  knowledge records known : {endpoints['knowledge_records']}")
    print(f"  indexed records        : {endpoints['indexed_records']}")
    print(f"  archived tasks indexed : {endpoints['archived_tasks']}")
    print(f"  dropped (not archived) : {endpoints['dropped_not_archived']}")
    print(f"  dangling               : {endpoints['dangling']}")
    for status, count in endpoints["by_epistemic_status"].items():
        if count:
            print(f"    {status:15} {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())