"""Rebuild 09_KNOWLEDGE/join_index.v1.json from the authoritative stores.

The reader (`core/knowledge_reuse.py`) trusts this file completely: if it is
missing, stale, or names artifacts that do not exist, the reuse stage silently
plans nothing. No production daemon path currently refreshes it, so operators
must not enable reuse until the index maintenance path is explicitly governed.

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
from typing import Any, Dict, List, Set

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.knowledge_reuse import INDEX_PROTOCOL  # noqa: E402

KNOWLEDGE = ROOT / "09_KNOWLEDGE"
INDEX_PATH = KNOWLEDGE / "join_index.v1.json"
KNOWLEDGE_INDEX = KNOWLEDGE / "index.json"
# Optional test seam only. Production discovery below reads archived task files
# directly so importing/running this builder cannot trigger TaskPool recovery.
POOL = None


def _load_index() -> Dict[str, Any]:
    if not KNOWLEDGE_INDEX.exists():
        return {}
    try:
        value = json.loads(KNOWLEDGE_INDEX.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def _record_from_path(path_text: str) -> Dict[str, Any] | None:
    path = Path(path_text)
    if not path.is_absolute():
        path = KNOWLEDGE / path_text
    try:
        path = path.resolve()
        relative_path = path.relative_to(ROOT.resolve())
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


def _archived_task_ids() -> Set[str]:
    """Read archived IDs without constructing TaskPool or repairing its state.

    TaskPool.__init__ runs recover_incomplete_transitions(), which may remove
    duplicate/temp files and rebuild task_index.json. An index builder must be
    a read-only consumer of that authoritative directory, not a recovery caller.
    """
    if POOL is not None:
        return {task.task_id for task in POOL.list_tasks(
            status="archived", limit=100000)}

    archived_dir = ROOT / "task_pool" / "archived"
    archived_ids: set[str] = set()
    if not archived_dir.is_dir():
        return archived_ids
    for path in archived_dir.glob("RQ-*.json"):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if (isinstance(payload, dict)
                and payload.get("status") == "archived"
                and str(payload.get("task_id") or "") == path.stem):
            archived_ids.add(path.stem)
    return archived_ids


def build() -> Dict[str, Any]:
    knowledge_index = _load_index()

    by_task: Dict[str, Dict[str, List[str]]] = {}
    by_experience: Dict[str, List[str]] = {}
    dangling: List[Dict[str, str]] = []
    graded = {"RULE": 0, "VERIFIED_FACT": 0, "EVIDENCE": 0,
              "COUNTEREXAMPLE": 0, "OBSERVATION": 0, "UNKNOWN": 0}

    for experience_id, entry in knowledge_index.items():
        if not isinstance(entry, dict):
            continue
        record = _record_from_path(str(entry.get("path", "")))
        if record is None:
            # A copied chip may carry a host-specific old index. Never follow
            # that external path: recover only the canonical local experience
            # file named by the existing index ID and known grade.
            kind = entry.get("type")
            if (isinstance(kind, str) and kind in
                    {"axiom", "constraint", "pattern", "lesson", "observation"}
                    and re.fullmatch(r"EXP-[A-Za-z0-9_.-]{1,128}", str(experience_id))):
                local = KNOWLEDGE / kind / (str(experience_id) + ".json")
                candidate = _record_from_path(str(local))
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
    archived_ids = _archived_task_ids()
    live_only = [tid for tid in by_task if tid not in archived_ids]
    for task_id in live_only:
        by_task.pop(task_id, None)
    for experience_id, paths in list(by_experience.items()):
        if all(not any(p in paths for p in slot["patterns"])
               for slot in by_task.values()):
            by_experience.pop(experience_id, None)

    for slot in by_task.values():
        slot["patterns"] = sorted(set(slot["patterns"]))

    return {
        "protocol": INDEX_PROTOCOL,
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
        "by_task": by_task,
        "by_experience": by_experience,
        "dangling": dangling,
    }


def main() -> int:
    payload = build()
    temporary = INDEX_PATH.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=1, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, INDEX_PATH)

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