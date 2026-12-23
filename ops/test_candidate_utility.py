"""Replay through the existing Evolution Kernel canonical evaluation."""
import hashlib
import json
from copy import deepcopy

import pytest

from core.evolution_kernel import (
    make_packet, replay_candidate_utility, route_learning, utility_history_digest,
    utility_review_target,
)


def h(value):
    return hashlib.sha256(value.encode()).hexdigest()


CTX = h("environment A")
SCOPE = "synthetic"
CID = "candidate-A"


def packet(tag, changed, *, painful=True, candidate_id=CID, direction="lower", evaluation=None):
    exp = {
        "baseline": {"failure_rate": 0.2}, "changed": {"failure_rate": changed},
        "directions": {"failure_rate": direction},
        "change": "candidate replay " + tag, "test": {"passed": True},
        "evaluation": evaluation or {"reviewed": True}, "comparison": {"method": "matched fixture"},
    }
    if painful:
        exp["painful_review"] = {"cost": "time", "counterfactual": "baseline",
                                 "recurrence_risk": "known", "reusable_lesson": "check output",
                                 "retain": True}
    return make_packet(scope=SCOPE, candidate={"candidate_id": candidate_id, "source_content_key": tag,
                                                "source_ref": "artifact:" + tag},
                       observation={"evidence": ["artifact:" + tag]}, experiment=exp)


def event(tag, at, *, changed=None, ver="1", ctx=CTX, evidence=None, painful=True, **kwargs):
    return {
        "event_id": tag, "op": "REEVALUATE" if changed is None else "REVIEW",
        "at": at, "context_sha256": ctx, "version": ver, "reason": "test " + tag,
        "evidence_sha256": [h(tag)] if evidence is None else evidence,
        "packet": None if changed is None else packet(tag, changed, painful=painful, **kwargs),
    }


def replay(events, **policy):
    return replay_candidate_utility(scope=SCOPE, candidate_id=CID, events=events,
                                    expected_history_sha256=utility_history_digest(events), **policy)


def test_failure_is_not_deletion_and_recovery_reruns_canonical_gate():
    events = [event("failed", 1, changed=.3), event("reopen", 2, ver="2"),
              event("passed", 3, changed=.1, ver="2")]
    original = deepcopy(events)
    result = replay(events)
    assert [row["to"] for row in result["transitions"]] == ["FAILED", "PENDING", "CORE"]
    assert [row["weight_after"] for row in result["transitions"]] == [900, 900, 1100]
    assert result["failure_history"][0]["version"] == "1"
    assert result["failure_history"][0]["evidence_sha256"] == [h("failed")]
    assert result["failure_history"][0]["packet_sha256"] == events[0]["packet"]["packet_sha256"]
    assert result["phase"] == "CORE" and result["promotion_authorized"] is False
    assert result["write_action"] is None and events == original
    # Reload the same portable history; no provider or prior in-memory state.
    assert replay(json.loads(json.dumps(events))) == result


def test_no_gain_submerges_neutral_does_not_penalize():
    no_gain = replay([event("equal", 1, changed=.2)])
    assert (no_gain["phase"], no_gain["weight"]) == ("SUBMERGED", 900)
    unknown = replay([event("missing", 1, changed=.1, painful=False)])
    assert (unknown["phase"], unknown["weight"]) == ("PENDING", 1000)


def test_repeated_failures_saturate_positive_floor_never_delete():
    events = []
    for i in range(12):
        if i:
            events.append(event(f"reopen-{i}", 2*i, ver=str(i)))
        events.append(event(f"failed-{i}", 2*i+1, changed=.3, ver=str(i)))
    state = replay(events, initial_weight=300, weight_min=100)
    assert state["weight"] == 100
    assert len(state["failure_history"]) == 12 and state["retention_required"]
    assert all(row["weight_after"] >= 100 for row in state["transitions"])


def test_repeated_successes_saturate_upper_bound():
    state = replay([event(f"ok{i}", i, changed=.1) for i in range(8)])
    assert state["weight"] == 2000


def test_requires_reopen_then_new_canonical_review():
    first = event("failed", 1, changed=.3)
    with pytest.raises(ValueError, match="reopen_required"):
        replay([first, event("pass", 2, changed=.1)])
    with pytest.raises(ValueError, match="without_trigger"):
        replay([first, event("repeat", 2, evidence=[h("failed")])])
    reopened = replay([first, event("reopen", 2, ver="2", evidence=[])])
    assert reopened["phase"] == "PENDING" and reopened["weight"] == 900
    assert len(reopened["failure_history"]) == 1


@pytest.mark.parametrize("trigger,kwargs,at", [
    ("NEW_EVIDENCE", {"evidence":[h("new")]}, 2),
    ("NEW_CONTEXT", {"ctx":h("context B"), "evidence":[]}, 2),
    ("NEW_VERSION", {"ver":"2", "evidence":[]}, 2),
    ("PERIODIC_REVIEW", {"evidence":[]}, 101),
])
def test_all_four_reassessment_triggers(trigger, kwargs, at):
    result = replay([event("failed", 1, changed=.3), event("reopen", at, **kwargs)],
                    revisit_after_seconds=100)
    assert trigger in result["transitions"][-1]["reevaluation_triggers"]
    assert result["phase"] == "PENDING"


def test_reuse_failure_target_in_existing_routing_even_at_floor():
    state = replay([event("failed", 1, changed=.3)], initial_weight=100, weight_min=100)
    not_due = utility_review_target(state, context_sha256=CTX, version="1",
                                    evidence_sha256=[], at=2)
    assert not_due["target"] is None
    due = utility_review_target(state, context_sha256=CTX, version="2",
                                evidence_sha256=[], at=3)
    assert due["triggers"] == ["NEW_VERSION"]
    selected = route_learning([{"candidate_id": "new-external", "source_kind": "external_primary"},
                               due["target"]])
    assert selected["selected"]["candidate_id"] == CID
    assert not due["execution_authorized"]


def test_repeated_same_evidence_cannot_farm_reward_and_fake_evaluation_neutral():
    first = event("ok", 1, changed=.1)
    with pytest.raises(ValueError, match="duplicate_review"):
        replay([first, event("duplicate", 2, changed=.1, evidence=[h("ok")])])
    forged = event("forged", 1, changed=.2, evaluation={"measurable_gain": True})
    assert replay([forged])["phase"] == "PENDING"


def test_foreign_candidate_and_tampered_history_fail_closed():
    events = [event("ok", 1, changed=.1)]
    digest = utility_history_digest(events)
    events[0]["reason"] = "tampered"
    with pytest.raises(ValueError, match="history_digest"):
        replay_candidate_utility(scope=SCOPE, candidate_id=CID, events=events,
                                 expected_history_sha256=digest)
    with pytest.raises(ValueError, match="foreign_candidate"):
        replay([event("foreign", 1, changed=.1, candidate_id="someone-else")])
    with pytest.raises(ValueError, match="invalid_policy"):
        replay([], weight_min=0)


def test_budget_stops_without_history_truncation():
    with pytest.raises(ValueError, match="event_budget"):
        replay([{}] * 129)


def test_positive_verified_experiment_selects_optional_while_counter_stays():
    from core.evolution_kernel import project_reviewed_claim_core, _utility_digest
    from ops.behavioral_memory_probe import atom
    from core.neuro_symbolic_claims import audit_symbolic_claims, claims_from_audit

    mandatory = atom("must", "task", "requires", "test")
    candidate = atom("good", "test", "passes", "yes")
    counter = atom("counter", "test", "passes", "yes", polarity="REFUTES")
    noise = atom("noise", "room", "temperature", "neutral")
    claims = [mandatory, candidate, counter, noise]
    evidence = [{"source": row["evidence_refs"][0]} for row in claims]
    canonical = {row["claim_id"]: row for row in claims_from_audit(
        audit_symbolic_claims(claims, evidence))}
    reviewed = event("positive", 1, changed=.1)
    orig = reviewed["packet"]
    reviewed["packet"] = make_packet(
        scope=SCOPE, candidate={"candidate_id":"good",
                                "source_content_key":"claim:" + _utility_digest(canonical["good"]),
                                "source_ref":"artifact:positive"},
        observation=orig["observation"], experiment=orig["experiment"])
    events = [reviewed]
    histories = {"good": {"events": events, "history_sha256": utility_history_digest(events)}}
    result = project_reviewed_claim_core(claims, evidence, scope=SCOPE, context_sha256=CTX,
                                        version="1", mandatory_ids=["must"], review_histories=histories)
    assert result["selected_optional_ids"] == ["good"]
    assert result["projection"]["core_ids"] == ["counter", "good", "must"]
    assert result["projection"]["status"] == "CORE_NEEDS_REVIEW"
    assert "counter" in result["partitions"]["PENDING"]
    assert result["promotion_authorized"] is False
    stale = project_reviewed_claim_core(claims, evidence, scope=SCOPE, context_sha256=CTX,
                                       version="2", mandatory_ids=["must"], review_histories=histories)
    assert stale["selected_optional_ids"] == [] and "good" in stale["partitions"]["PENDING"]
    mutated = deepcopy(claims)
    mutated[1]["object"] = "no"
    with pytest.raises(ValueError, match="not_bound_to_claim"):
        project_reviewed_claim_core(mutated, evidence, scope=SCOPE, context_sha256=CTX,
                                    version="1", mandatory_ids=["must"], review_histories=histories)
