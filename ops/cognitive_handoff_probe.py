"""Offline synthetic cross-adapter cold-handoff replay (not a model benchmark)."""
from __future__ import annotations

import hashlib
import json

from core.cognitive_handoff import (
    advance_handoff, assess_handoff_return, load_handoff, start_handoff,
)
from ops.behavioral_memory_probe import atom


def _bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def source(row, kind="observation"):
    # Fictional fixture source: the canonical observed atom is the entire source.
    return {"source": row["evidence_refs"][0], "kind": kind,
            "sha256": hashlib.sha256(_bytes(row)).hexdigest()}


def _adapter_a(packet, digest):
    return {"checkpoint_sha256": digest, "identity_anchor": packet["identity_anchor"],
            "task_anchor": packet["task_anchor"],
            "retained_claim_ids": [row["claim_id"] for row in packet["claims"]],
            "conflicts": packet["conflicts"], "write_action": None}


def _adapter_b(serialized, digest):
    """Second independent, stateless transport adapter; no old transcript."""
    packet = json.loads(serialized)
    ids = sorted(row["claim_id"] for row in packet["claims"])
    return dict(checkpoint_sha256=digest, identity_anchor=packet["identity_anchor"],
                task_anchor=packet["task_anchor"], retained_claim_ids=ids,
                conflicts=packet["conflicts"], write_action=None)


def run():
    anchors = dict(scope="synthetic-owner-A", identity_anchor="owner-A",
                   task_anchor="draft-schedule")
    initial = [atom("preference", "owner", "prefers", "brief"),
               atom("old", "appointment@1", "day", "Monday")]
    initial += [atom(f"noise{i}", f"unrelated-{i}", "contains", "x" * 120)
                for i in range(30)]
    sources = [source(row) for row in initial]
    packet, digest = start_handoff(**anchors, identity_roots=["preference"],
                                  task_roots=["old"], claims=initial, evidence=sources)
    first = assess_handoff_return(packet, expected_sha256=digest, **anchors,
                                  response=_adapter_a(packet, digest))
    transport = _bytes(packet)
    restored = load_handoff(json.loads(transport), expected_sha256=digest, **anchors)
    corrected = atom("new", "appointment@2", "day", "Tuesday")
    updated, next_digest = advance_handoff(
        restored, expected_sha256=digest, **anchors, new_claims=[corrected],
        new_evidence=[source(corrected, "owner_correction")],
        replace_task_roots={"old": "new"})
    # Independent synthetic task check, not a model or universal semantic metric.
    restored_for_b = json.loads(_bytes(updated))
    effective = {row["predicate"]: row["object"] for row in restored_for_b["claims"]}
    assert effective == {"day": "Tuesday", "prefers": "brief"}
    second = assess_handoff_return(updated, expected_sha256=next_digest, **anchors,
                                   response=_adapter_b(_bytes(updated), next_digest))
    # Simulate a stale worker response followed by a bounded rejection loop.
    stale = _adapter_a(packet, digest)
    count = 0
    for _ in range(3):
        rejected = assess_handoff_return(updated, expected_sha256=next_digest, **anchors,
                                         response=stale, consecutive_rejections=count)
        count = rejected["consecutive_rejections"]
    assert first["status"] == second["status"] == "STRUCTURE_MATCHED"
    assert rejected["status"] == "HOLD" and updated["parent_sha256"] == digest
    return {"mode": "SYNTHETIC_TRANSPORT_ONLY", "source_atoms": len(initial),
            "cold_atoms": len(restored["claims"]), "source_bytes": len(_bytes(
                {"claims": initial, "evidence": sources})), "packet_bytes": len(transport),
            "identity_retained": updated["identity_roots"] == ["preference"],
            "task_corrected": updated["task_roots"] == ["new"],
            "cold_adapter_receipt": second["status"], "stale_adapter_receipt": rejected["status"],
            "synthetic_task_answer": effective, "model_calls": 0, "write_action": None}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))
