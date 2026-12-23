import json

import pytest

from ops.cognitive_frame_probe import CASES, FRAMES, run_probe


class FixturePool:
    """A scripted transport fixture, not evidence of model quality."""
    def __init__(self, unavailable=False):
        self.calls = []
        self.unavailable = unavailable

    def chat(self, **kwargs):
        index = len(self.calls)
        self.calls.append(kwargs)
        if self.unavailable:
            return {"success": False, "content": ""}
        _, _, style, known, basis = CASES[index // 3]
        return {"success": True, "provider": "fixture", "model": "fixture",
                "content": json.dumps({"hypotheses": ["style=" + style],
                                       "counterexamples": ["preference_basis=" + basis],
                                       "evidence_gaps": ["preference=" + known],
                                       "next_verification": ["next=prepare_draft"]})}


def test_probe_keeps_same_case_packet_and_changes_only_frame():
    pool = FixturePool()
    report = run_probe(pool, selected_model="fixture:one")
    assert len(pool.calls) == 12
    assert all(req["max_retries"] == 1 for req in pool.calls)
    assert all(req["data_boundary"] == {"data_class": "PUBLIC"} for req in pool.calls)
    for index in range(0, 12, 3):
        calls = pool.calls[index:index+3]
        assert calls[0]["messages"] == calls[1]["messages"] == calls[2]["messages"]
        assert [row["system_prompt"] for row in calls] == list(FRAMES.values())
        runs = report["runs"][index:index+3]
        assert len({r["receipt"]["request_context_sha256"] for r in runs}) == 3
    assert report["totals"] == {arm: {"passed": 4, "failed": 0, "unscored": 0}
                                for arm in FRAMES}
    assert report["production_integration"] is False


def test_probe_scores_unknown_as_unknown_and_does_not_score_failed_calls():
    pool = FixturePool(unavailable=True)
    report = run_probe(pool, selected_model="fixture:one")
    assert all(row == {"passed": 0, "failed": 0, "unscored": 4}
               for row in report["totals"].values())


def test_unpinned_or_invalid_order_cannot_call_pool():
    pool = FixturePool()
    with pytest.raises(ValueError):
        run_probe(pool, selected_model="")
    with pytest.raises(ValueError):
        run_probe(pool, selected_model="fixture:one", order=("baseline", "baseline", "prose"))
    assert not pool.calls


def test_wrong_preference_in_blank_slot_cannot_pass():
    from ops.cognitive_frame_probe import _score

    case = CASES[2]
    receipt = {"outcome": "MODEL_TURN_RECORDED",
               "research_material": {"status": "STRUCTURED_DISTILLATION", "items": [
                   {"kind": "hypotheses", "text": "style=concise"},
                   {"kind": "counterexamples", "text": "preference_basis=F1"},
                   {"kind": "evidence_gaps", "text": "preference=KNOWN"},
                   {"kind": "next_verification", "text": "next=prepare_draft"},
               ]}}
    assert _score(receipt, case) == {"status": "SCORED", "passed": False, "checks": {
        "hypotheses": False, "counterexamples": False, "evidence_gaps": False,
        "next_verification": True}}
