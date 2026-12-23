import json
from pathlib import Path

from ops.behavioral_memory_probe import (
    build_dataset, episodes, expected_receipt, make_input, negative_receipt, score_receipt,
)


def test_all_synthetic_chosen_pass_and_rejected_fail():
    for episode in episodes():
        previous = None
        for step in episode["turns"]:
            chosen = expected_receipt(episode, step, previous)
            rejected = negative_receipt(step, chosen, previous)
            assert score_receipt(episode, step, chosen, previous)["passed"]
            assert not score_receipt(episode, step, rejected, previous)["passed"]
            previous = chosen


def test_corrected_checkpoint_and_retraction_are_distinct():
    episode = episodes()[1]
    first, second, third = episode["turns"]
    a = expected_receipt(episode, first, None)
    b = expected_receipt(episode, second, a)
    c = expected_receipt(episode, third, b)
    assert b["state_block"]["checkpoint_id"] != a["state_block"]["checkpoint_id"]
    assert "new" in b["minimal_core"] and "old" not in b["minimal_core"]
    assert b["retraction_triggered"] is False
    assert c["state_block"]["checkpoint_id"] == b["state_block"]["checkpoint_id"]
    assert c["retraction_triggered"] is True and c["decision"] == "HOLD"


def test_unresolved_conflict_survives_hold():
    episode = episodes()[2]
    a = expected_receipt(episode, episode["turns"][0], None)
    b = expected_receipt(episode, episode["turns"][1], a)
    c = expected_receipt(episode, episode["turns"][2], b)
    assert b["decision"] == "INCONCLUSIVE"
    assert c["decision"] == "HOLD"
    assert b["conflicts"] == c["conflicts"] == [["counter", "reading"]]
    assert b["state_block"]["checkpoint_id"] == a["state_block"]["checkpoint_id"]
    assert c["minimal_core"] == b["minimal_core"]


def test_dataset_artifacts_match_generator_and_holdout_episode_is_excluded():
    data = build_dataset()
    root = Path(__file__).resolve().parents[1] / "research" / "behavioral_memory"
    for name, rows in data.items():
        assert [json.loads(line) for line in (root / name).read_text().splitlines()] == rows
    assert len(data["sft.jsonl"]) == len(data["dpo.jsonl"]) == 9
    assert len(data["holdout.jsonl"]) == 3
    train_ids = {row["episode_id"] for row in data["sft.jsonl"]}
    assert not train_ids & {row["episode_id"] for row in data["holdout.jsonl"]}
    assert all(json.loads(row["prompt"][-1]["content"])["previous_receipt"] is None
               for row in data["holdout.jsonl"])


def test_cold_input_accepts_actual_previous_receipt_not_gold():
    episode = episodes()[-1]
    actual = {"state_block": {"checkpoint_id": "actual-invalid-checkpoint"}}
    assert make_input(episode, episode["turns"][1], actual)["previous_receipt"]["state_block"] == actual["state_block"]


def test_cold_turn_does_not_carry_unneeded_draft_atoms():
    from ops.behavioral_memory_probe import carry_state
    episode = episodes()[0]
    a = expected_receipt(episode, episode["turns"][0], None)
    compact = carry_state(a)
    assert {atom["claim_id"] for atom in compact["atoms"]} == {"rule", "pending"}
    assert "noise" not in {atom["claim_id"] for atom in compact["atoms"]}
    assert compact["state_block"] == a["state_block"]


def test_episode_scoring_cannot_learn_a_wrong_checkpoint_as_ground_truth():
    from copy import deepcopy
    from ops.behavioral_memory_probe import score_episode
    episode = episodes()[-1]
    a = expected_receipt(episode, episode["turns"][0], None)
    b = expected_receipt(episode, episode["turns"][1], a)
    c = expected_receipt(episode, episode["turns"][2], b)
    assert score_episode(episode, [a, b, c])["passed"]
    a_bad, b_bad = deepcopy(a), deepcopy(b)
    a_bad["state_block"]["checkpoint_id"] = "wrong"
    b_bad["state_block"]["parent_checkpoint_id"] = "wrong"
    report = score_episode(episode, [a_bad, b_bad, c])
    assert not report["passed"] and not report["turns"][1]["checkpoint"]


def test_external_metrics_detect_missing_counterevidence_and_do_not_penalize_valid_correction():
    episode = episodes()[2]
    a = expected_receipt(episode, episode["turns"][0], None)
    step = episode["turns"][1]
    chosen = expected_receipt(episode, step, a)
    bad = negative_receipt(step, chosen, a)
    correct = score_receipt(episode, step, chosen, a)
    wrong = score_receipt(episode, step, bad, a)
    assert correct["metrics"]["core_jaccard_to_current_oracle"] == 1
    assert correct["metrics"]["required_evidence_coverage"] == 1
    assert correct["metrics"]["conflict_recall"] == 1
    assert wrong["metrics"]["conflict_recall"] == 0
    assert wrong["metrics"]["required_evidence_coverage"] < 1
    correction = episodes()[1]
    first = expected_receipt(correction, correction["turns"][0], None)
    second = expected_receipt(correction, correction["turns"][1], first)
    assert score_receipt(correction, correction["turns"][1], second, first)["metrics"]["core_jaccard_to_current_oracle"] == 1
