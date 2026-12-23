import hashlib
import json
from copy import deepcopy

import pytest

from core.cognitive_handoff import (
    HandoffError, advance_handoff, assess_handoff_return, load_handoff, start_handoff,
)
from ops.behavioral_memory_probe import atom
from ops.cognitive_handoff_probe import run, _adapter_a, source

ANCHORS = dict(scope="owner-A", identity_anchor="identity-A", task_anchor="task-A")


def fixture():
    rows = [atom("identity", "owner", "prefers", "brief"),
            atom("task", "appointment@1", "day", "Monday"),
            atom("noise", "room", "temperature", "normal")]
    return start_handoff(**ANCHORS, identity_roots=["identity"], task_roots=["task"],
                         claims=rows, evidence=[source(row) for row in rows])


def test_cold_transport_replay():
    result = run()
    assert result["source_atoms"] == 32 and result["cold_atoms"] == 2
    assert result["packet_bytes"] < result["source_bytes"] / 4
    assert result["identity_retained"] and result["task_corrected"]
    assert result["stale_adapter_receipt"] == "HOLD"
    assert result["synthetic_task_answer"] == {"day": "Tuesday", "prefers": "brief"}


def test_digest_does_not_grant_cross_user_access():
    packet, digest = fixture()
    other = {**ANCHORS, "scope": "owner-B"}
    with pytest.raises(HandoffError, match="anchor_or_version"):
        load_handoff(packet, expected_sha256=digest, **other)
    with pytest.raises(HandoffError, match="anchor_or_version"):
        load_handoff(packet, expected_sha256=digest, **{**ANCHORS, "task_anchor": "task-B"})


def test_tampered_packet_and_self_hash_rejected_by_external_checkpoint():
    packet, digest = fixture()
    tampered = deepcopy(packet)
    tampered["claims"][0]["object"] = "verbose"
    fake = hashlib.sha256(json.dumps(tampered, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()
    assert fake != digest
    with pytest.raises(HandoffError, match="digest"):
        load_handoff(tampered, expected_sha256=digest, **ANCHORS)


def test_explicit_correction_preserves_identity_and_old_checkpoint():
    packet, digest = fixture()
    before = deepcopy(packet)
    correction = atom("new", "appointment@2", "day", "Tuesday")
    new, next_digest = advance_handoff(packet, expected_sha256=digest, **ANCHORS,
                                      new_claims=[correction], new_evidence=[source(correction)],
                                      replace_task_roots={"task": "new"})
    assert packet == before
    assert new["identity_roots"] == packet["identity_roots"]
    assert new["task_roots"] == ["new"] and new["parent_sha256"] == digest
    assert load_handoff(new, expected_sha256=next_digest, **ANCHORS) == new
    with pytest.raises(HandoffError, match="digest"):
        load_handoff(packet, expected_sha256=next_digest, **ANCHORS)


def test_conflict_survives_compression():
    packet, digest = fixture()
    counter = atom("counter", "appointment@1", "day", "Monday", polarity="REFUTES")
    new, _ = advance_handoff(packet, expected_sha256=digest, **ANCHORS,
                             new_claims=[counter], new_evidence=[source(counter)],
                             replace_task_roots={})
    assert new["status"] == "CORE_NEEDS_REVIEW"
    assert new["conflicts"] == [["counter", "task"]]
    assert {row["claim_id"] for row in new["claims"]} == {"identity", "task", "counter"}


@pytest.mark.parametrize("bad", ["identity", "missing", "old_id", "no_evidence"])
def test_invalid_delta_cannot_change_previous_state(bad):
    packet, digest = fixture()
    before = deepcopy(packet)
    row = atom("new", "appointment@2", "day", "Tuesday")
    roots = {"task": "new"}
    evidence = [source(row)]
    if bad == "identity":
        roots = {"identity": "new"}
    elif bad == "missing":
        roots = {"task": "missing"}
    elif bad == "old_id":
        row["claim_id"] = "task"
    elif bad == "no_evidence":
        row = atom("new", "appointment@2", "day", "Tuesday", ref=False)
        evidence = []
    with pytest.raises(HandoffError):
        advance_handoff(packet, expected_sha256=digest, **ANCHORS, new_claims=[row],
                        new_evidence=evidence, replace_task_roots=roots)
    assert packet == before


def test_missing_premise_requires_retrieval_without_fabrication():
    packet, digest = fixture()
    row = atom("new", "appointment@2", "day", "Tuesday")
    row["premise_ids"] = ["noise"]  # discarded from previous compact checkpoint
    row["epistemic_status"] = "INFERENCE"
    with pytest.raises(HandoffError, match="projection"):
        advance_handoff(packet, expected_sha256=digest, **ANCHORS, new_claims=[row],
                        new_evidence=[source(row)], replace_task_roots={"task": "new"})


def test_untrusted_receipts_do_not_advance_and_breaker_latches():
    packet, digest = fixture()
    valid = _adapter_a(packet, digest)
    bad = {**valid, "write_action": "MemoryIndex"}
    count = 0
    for expected in ["RETRY", "RETRY", "HOLD"]:
        result = assess_handoff_return(packet, expected_sha256=digest, **ANCHORS,
                                      response=bad, consecutive_rejections=count)
        assert result["status"] == expected and result["execution_authorized"] is False
        count = result["consecutive_rejections"]
    assert assess_handoff_return(packet, expected_sha256=digest, **ANCHORS,
                                 response=valid, consecutive_rejections=count)["status"] == "HOLD"
    assert assess_handoff_return(packet, expected_sha256=digest, **ANCHORS,
                                 response=valid)["status"] == "STRUCTURE_MATCHED"


def test_identity_dependencies_kept_and_source_bodies_not_copied():
    packet, _ = fixture()
    identity = next(row for row in packet["claims"] if row["claim_id"] == "identity")
    assert identity["object"] == "brief"
    assert {r["source"] for r in packet["evidence"]} == {"source:identity", "source:task"}
    assert "noise" not in json.dumps(packet)


def test_blank_personal_field_not_invented():
    rows = [atom("blank", "owner", "prefers", "unknown", ref=False),
            atom("task", "appointment@1", "day", "Monday")]
    packet, digest = start_handoff(**ANCHORS, identity_roots=["blank"], task_roots=["task"],
                                   claims=rows, evidence=[source(rows[1])])
    blank = next(r for r in packet["claims"] if r["claim_id"] == "blank")
    assert blank["epistemic_status"] == "UNKNOWN" and not blank["evidence_refs"]
    assert load_handoff(packet, expected_sha256=digest, **ANCHORS) == packet


def test_source_digest_and_irrelevant_delta_rejected():
    packet, digest = fixture()
    row = atom("other", "room", "temperature", "warm")
    with pytest.raises(HandoffError, match="invalid_or_duplicate_source"):
        advance_handoff(packet, expected_sha256=digest, **ANCHORS, new_claims=[row],
                        new_evidence=[{**source(row), "sha256": "not-a-hash"}],
                        replace_task_roots={})
    with pytest.raises(HandoffError, match="no_relevant_delta"):
        advance_handoff(packet, expected_sha256=digest, **ANCHORS, new_claims=[row],
                        new_evidence=[source(row)], replace_task_roots={})
