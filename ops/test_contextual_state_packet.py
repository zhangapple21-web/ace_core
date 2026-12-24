import pytest

from core.contextual_state_packet import ContextualStatePacket


def _scene(*, new_fact=None):
    facts = [
        {
            "fact_id": "FACT-DOOR-CLOSED",
            "statement": "The door was closed before the conversation.",
            "observed_at": "2026-09-01T00:00:00Z",
            "entities": ["A", "B"],
            "scope": "scene-1",
            "evidence_refs": ["evidence/door-log.json"],
        },
        {
            "fact_id": "FACT-PROMISE",
            "statement": "A promised to meet B before dusk.",
            "observed_at": "2026-09-01T00:01:00Z",
            "entities": ["A", "B"],
            "scope": "scene-1",
            "evidence_refs": ["evidence/promise-note.md"],
        },
    ]
    if new_fact:
        facts.append(new_fact)
    return {
        "packet_id": "CSP-SCENE-ONE",
        "scope": "scene-1",
        "question": "Why does A avoid answering B?",
        "entities": ["A", "B"],
        "facts": facts,
        "relations": [
            {
                "relation_id": "REL-A-B",
                "subject": "A",
                "object": "B",
                "kind": "unkept_commitment",
                "state": "ACTIVE",
                "evidence_refs": ["evidence/promise-note.md"],
            }
        ],
        "hypotheses": [
            {
                "hypothesis_id": "HYP-A-SHAME",
                "statement": "A avoids answering because A is ashamed of missing the promise.",
                "about_entities": ["A", "B"],
                "supported_by": ["FACT-PROMISE", "REL-A-B"],
                "falsified_by": ["FACT-A-COERCED"],
                "status": "ACTIVE",
            },
            {
                "hypothesis_id": "HYP-A-DECEPTION",
                "statement": "A avoids answering to conceal an unrelated deception.",
                "about_entities": ["A", "B"],
                "supported_by": ["FACT-DOOR-CLOSED"],
                "falsified_by": ["FACT-A-COERCED"],
                "status": "ACTIVE",
            },
        ],
        "constraints": ["research only", "do not treat hypotheses as facts"],
    }


def test_packet_keeps_facts_hypotheses_and_competing_interpretations_separate():
    packet = ContextualStatePacket().build(_scene())

    assert packet["scope"] == "FREE_ZONE_RESEARCH_ONLY"
    assert packet["production_integration"] is False
    assert packet["side_effects"] == {"task_created": False, "model_called": False, "production_runtime_mutation": False}
    assert [item["hypothesis_id"] for item in packet["active_hypotheses"]] == ["HYP-A-DECEPTION", "HYP-A-SHAME"]
    assert all(item["epistemic_status"] == "HYPOTHESIS" for item in packet["active_hypotheses"])
    assert all(item["epistemic_status"] == "FACT" for item in packet["relevant_facts"])
    assert packet["competing_hypothesis_groups"] == [["HYP-A-DECEPTION", "HYP-A-SHAME"]]
    assert {item["fact_id"] for item in packet["learning_needs"]} == {"FACT-A-COERCED"}
    assert packet["learning_needs"][0]["status"] == "MISSING"


def test_new_falsifying_fact_retracts_only_the_hypotheses_that_name_it():
    packet = ContextualStatePacket().build(
        _scene(
            new_fact={
                "fact_id": "FACT-A-COERCED",
                "statement": "A was prevented from attending by an independently recorded emergency.",
                "observed_at": "2026-09-01T00:02:00Z",
                "entities": ["A"],
                "scope": "scene-1",
                "evidence_refs": ["evidence/emergency-log.json"],
            }
        )
    )

    assert packet["active_hypotheses"] == []
    assert {item["hypothesis_id"] for item in packet["retracted_hypotheses"]} == {"HYP-A-SHAME", "HYP-A-DECEPTION"}
    assert all(item["retraction_reason"] == "falsifying_fact_present" for item in packet["retracted_hypotheses"])


def test_packet_rejects_hypotheses_that_smuggle_unknown_support_as_fact():
    scene = _scene()
    scene["hypotheses"][0]["supported_by"] = ["FACT-NOT-IN-PACKET"]

    with pytest.raises(ValueError, match="unknown support reference"):
        ContextualStatePacket().build(scene)


def test_packet_requires_future_falsifiers_to_remain_explicit_fact_identities():
    scene = _scene()
    scene["hypotheses"][0]["falsified_by"] = ["a feeling changed"]

    with pytest.raises(ValueError, match="FACT-\\* identities"):
        ContextualStatePacket().build(scene)


def test_packet_is_deterministic_except_for_the_declared_packet_identity():
    builder = ContextualStatePacket()
    first = builder.build(_scene())
    second = builder.build(_scene())

    assert first == second
    assert len(first["packet_hash"]) == 64


def test_research_candidate_adapter_uses_only_candidate_provenance_and_stays_research_only():
    packet = ContextualStatePacket().from_research_candidate(
        {
            "fingerprint": "inbox:abc123",
            "source_kind": "inbox",
            "source_ref": "07_SANDBOX/free_research/inbox/question.json",
            "hypothesis": "The observed question contains a falsifiable learning opportunity.",
            "method": "Record which independent observation would change the conclusion.",
        }
    )

    assert packet["scope"] == "FREE_ZONE_RESEARCH_ONLY"
    assert packet["relevant_facts"][0]["evidence_refs"] == ["07_SANDBOX/free_research/inbox/question.json"]
    assert packet["learning_needs"]
    assert packet["side_effects"]["model_called"] is False




def test_same_atoms_different_relation_state_changes_research_selection():
    """No new facts or hypotheses: only the observed relation changes."""
    builder = ContextualStatePacket()
    scene = _scene()
    scene["hypotheses"][0]["falsified_by"] = ["FACT-A-ACCOUNT"]
    scene["hypotheses"][1]["falsified_by"] = ["FACT-A-INDEPENDENT"]
    baseline = builder.build(scene)
    scene["relations"][0]["state"] = "INACTIVE"
    changed = builder.build(scene)
    assert baseline["relevant_facts"] == changed["relevant_facts"]
    assert [h["hypothesis_id"] for h in changed["active_hypotheses"]] == ["HYP-A-DECEPTION"]
    assert changed["retracted_hypotheses"][0]["retraction_reason"] == "relation_condition_not_met"
    assert changed["retracted_hypotheses"][0]["epistemic_status"] == "HYPOTHESIS"
    assert {need["fact_id"] for need in changed["learning_needs"]} == {"FACT-A-INDEPENDENT"}


def test_existing_sandbox_turn_changes_next_probe_using_relation_requirements(tmp_path):
    """Same knowledge/constraints, different relation state; real next-turn selection."""
    import json
    from core.free_zone_autonomy import FreeZoneAutonomy

    scene = _scene()
    scene["hypotheses"][0].update(
        required_relation_states={"REL-A-B": "ACTIVE"},
        falsified_by=["FACT-A-ACCOUNT"])
    scene["hypotheses"][1].update(
        supported_by=["FACT-DOOR-CLOSED", "REL-A-B"],
        required_relation_states={"REL-A-B": "INACTIVE"},
        falsified_by=["FACT-A-INDEPENDENT"])
    results = []
    for state in ("ACTIVE", "INACTIVE"):
        scene["relations"][0]["state"] = state
        packet = ContextualStatePacket().build(scene)
        root = tmp_path / state
        autonomy = FreeZoneAutonomy(root, git_observer=lambda: {"status": "UNAVAILABLE"},
                                    selection_seed_factory=lambda: 17)
        # PASS is for the bounded snapshot experiment, not for any hypothesis.
        autonomy.sandbox.record_experiment(
            experiment_id="EXP-SNAPSHOT", hypothesis="Retain the observed relation snapshot",
            method="record fixture", outcome="PASS", evidence={"snapshot": "recorded"},
            metadata={"contextual_state_packet": packet})
        autonomy.sandbox.distill("EXP-SNAPSHOT")
        original = (root / "experiments" / "EXP-SNAPSHOT.json").read_bytes()
        report = autonomy.run_turn()
        assert report["claim"]["source_kind"] == "contextual_learning_need"
        record = json.loads((root / "experiments" / f"{report['execution']['experiment_id']}.json").read_text())
        assert record["outcome"] == "INCONCLUSIVE"
        assert record["production_integration"] is False
        assert record["metadata"]["contextual_state_packet"]["packet_hash"] == packet["packet_hash"]
        assert packet["write_action"] is None
        assert (root / "experiments" / "EXP-SNAPSHOT.json").read_bytes() == original
        results.append(record["evidence"]["fact_id"])
    assert results == ["FACT-A-ACCOUNT", "FACT-A-INDEPENDENT"]


def test_relation_requirements_cannot_refer_to_unrelated_or_missing_support():
    scene = _scene()
    scene["hypotheses"][0]["required_relation_states"] = {"REL-NOT-IN-SCENE": "ACTIVE"}
    with pytest.raises(ValueError, match="relation condition must name"):
        ContextualStatePacket().build(scene)


def test_context_revision_does_not_reopen_old_probe_after_relation_changes(tmp_path):
    from core.free_zone_autonomy import FreeZoneAutonomy
    from copy import deepcopy
    import json

    autonomy = FreeZoneAutonomy(tmp_path, git_observer=lambda: {"status": "UNAVAILABLE"},
                                selection_seed_factory=lambda: 17)
    scene = _scene()
    scene["hypotheses"][0].update(required_relation_states={"REL-A-B": "ACTIVE"},
                                  falsified_by=["FACT-A-ACCOUNT"])
    scene["hypotheses"][1].update(supported_by=["FACT-DOOR-CLOSED", "REL-A-B"],
                                  required_relation_states={"REL-A-B": "INACTIVE"},
                                  falsified_by=["FACT-A-INDEPENDENT"])

    def snapshot(scene, eid):
        packet = ContextualStatePacket().build(scene)
        autonomy.sandbox.record_experiment(experiment_id=eid, hypothesis="Observe a relation",
            method="record snapshot", outcome="PASS", evidence={"snapshot": "recorded"},
            metadata={"contextual_state_packet": packet})
        autonomy.sandbox.distill(eid)
        return packet

    old = snapshot(scene, "EXP-OLD")
    old_path = tmp_path / "experiments" / "EXP-OLD.json"
    old_bytes = old_path.read_bytes()
    # Same packet identity in a different scene is not the same lineage.
    another = deepcopy(scene)
    another["scope"] = "other-scene"
    for row in another["facts"]:
        row["scope"] = another["scope"]
    snapshot(another, "EXP-OTHER")
    scene["relations"][0]["state"] = "INACTIVE"
    new = snapshot(scene, "EXP-NEW")
    # A delayed historical probe cannot turn the previous state into a new one.
    autonomy.sandbox.record_experiment(experiment_id="EXP-OLD-REPLAY",
        hypothesis="Repeat old observation", method="record absence", outcome="INCONCLUSIVE",
        evidence={"missing": "FACT-A-ACCOUNT"},
        metadata={"contextual_state_packet": old, "source_kind": "contextual_learning_need"})
    autonomy.sandbox.distill("EXP-OLD-REPLAY")
    pending = autonomy._contextual_learning_candidates({})
    assert {(p["parent_experiment_id"], p["learning_need"]["fact_id"]) for p in pending} == {
        ("EXP-NEW", "FACT-A-INDEPENDENT"), ("EXP-OTHER", "FACT-A-ACCOUNT")}
    report = autonomy.run_turn(max_experiments=2)
    observed = []
    for executed in report["executions"]:
        row = json.loads((tmp_path / "experiments" / f"{executed['experiment_id']}.json").read_text())
        observed.append(row["evidence"]["parent_packet_hash"])
    assert old["packet_hash"] not in observed
    assert new["packet_hash"] in observed
    assert old_path.read_bytes() == old_bytes


def test_distilled_need_cannot_be_substituted_for_packet_need(tmp_path):
    import json
    from core.free_zone_autonomy import FreeZoneAutonomy, _digest

    autonomy = FreeZoneAutonomy(tmp_path)
    packet = ContextualStatePacket().build(_scene())
    autonomy.sandbox.record_experiment(experiment_id="EXP-SCENE", hypothesis="Snapshot",
        method="record", outcome="PASS", evidence={"record": "present"},
        metadata={"contextual_state_packet": packet})
    autonomy.sandbox.distill("EXP-SCENE")
    assert autonomy._contextual_learning_candidates({})
    path = tmp_path / "distillations" / "EXP-SCENE.json"
    row = json.loads(path.read_text())
    row["contextual_state"]["learning_needs"][0]["fact_id"] = "FACT-DIFFERENT"
    row.pop("distillation_hash")
    row["distillation_hash"] = _digest(row)
    path.write_text(json.dumps(row))
    assert autonomy._contextual_learning_candidates({}) == []


@pytest.mark.parametrize("interference", ["unrelated", "replay", "quarantine", "corrupted_record"])
def test_identity_diagnostic_ignores_unrelated_or_inherited_observations(tmp_path, monkeypatch, interference):
    """Recording a different scene or replay must not create fictitious drift."""
    from copy import deepcopy
    from core.free_research_sandbox import FreeResearchSandbox

    times = iter(f"2026-12-24T00:00:{i:02d}+00:00" for i in range(30))
    monkeypatch.setattr("core.free_research_sandbox._now", lambda: next(times))
    box = FreeResearchSandbox(tmp_path)
    scene = _scene()
    b = ContextualStatePacket().build(scene)
    other = deepcopy(scene)
    other["scope"] = "different-scene"
    other["question"] = "What is missing from another scene?"
    for row in other["facts"]:
        row["scope"] = other["scope"]
    a = ContextualStatePacket().build(other)

    def record(eid, packet, **extra):
        return box.record_experiment(
            experiment_id=eid, hypothesis="Observe context", method="fixture",
            outcome="INCONCLUSIVE", evidence={"observed": True},
            metadata={"contextual_state_packet": packet, **extra})

    record("EXP-B", b)
    old = (box.experiments / "EXP-B.json").read_bytes()
    control = record("EXP-B-CONTROL", b)["metadata"]["identity_drift"]
    assert control["status"] == "IDENTITY_STABLE"
    if interference == "unrelated":
        record("EXP-A", a)
    elif interference == "replay":
        older = deepcopy(scene)
        older["relations"][0]["state"] = "INACTIVE"
        earlier = ContextualStatePacket().build(older)
        record("EXP-B-EARLIER", earlier)
        # A same-lineage replay must not replace the latest original.
        record("EXP-B-LATEST", b)
        replay = record("EXP-B-REPLAY", earlier, source_kind="contextual_learning_need")
        assert replay["metadata"]["identity_drift"]["comparison_status"] == "INHERITED_PACKET"
    elif interference == "quarantine":
        contaminated = deepcopy(scene)
        contaminated["relations"][0]["state"] = "INACTIVE"
        quarantine = record("EXP-B-QUARANTINED", ContextualStatePacket().build(contaminated), untrusted_source=True)
        assert quarantine["metadata"]["identity_drift"]["comparison_status"] == "QUARANTINED_OBSERVATION"
    else:
        import json
        corrupted = deepcopy(scene)
        corrupted["relations"][0]["state"] = "INACTIVE"
        record("EXP-CORRUPTED", ContextualStatePacket().build(corrupted))
        path = box.experiments / "EXP-CORRUPTED.json"
        raw = json.loads(path.read_text())
        raw["method"] = "tampered after recording"
        path.write_text(json.dumps(raw))
    drift = record("EXP-B-NEXT", b)["metadata"]["identity_drift"]
    assert drift["status"] == "IDENTITY_STABLE"
    assert drift["changed_variant_fields"] == control["changed_variant_fields"] == []
    assert drift["invariant_violations"] == []
    assert drift["comparison_status"] == "COMPARED_SAME_SCENE"
    assert drift["baseline_experiment_id"] == ("EXP-B-LATEST" if interference == "replay" else "EXP-B-CONTROL")
    assert drift["baseline_packet_hash"] == b["packet_hash"]
    import json
    baseline = json.loads((box.experiments / f"{drift['baseline_experiment_id']}.json").read_text())
    assert drift["baseline_record_hash"] == baseline["record_hash"]
    assert drift["write_action"] is None
    assert drift["production_authority"] is False
    assert (box.experiments / "EXP-B.json").read_bytes() == old


def test_identity_diagnostic_detects_real_same_scene_relation_change(tmp_path):
    from core.free_research_sandbox import FreeResearchSandbox

    box = FreeResearchSandbox(tmp_path)
    scene = _scene()
    first = ContextualStatePacket().build(scene)
    def record(eid, packet):
        return box.record_experiment(
            experiment_id=eid, hypothesis="Observe relation", method="fixture",
            outcome="INCONCLUSIVE", evidence={"observed": True},
            metadata={"contextual_state_packet": packet})
    record("EXP-FIRST", first)
    scene["relations"][0]["state"] = "INACTIVE"
    changed = ContextualStatePacket().build(scene)
    drift = record("EXP-CHANGED", changed)["metadata"]["identity_drift"]
    assert drift["status"] == "ALLOWED_VARIANT"
    assert drift["comparison_status"] == "COMPARED_SAME_SCENE"
    assert drift["baseline_experiment_id"] == "EXP-FIRST"
    assert drift["baseline_packet_hash"] == first["packet_hash"]
    assert "relevant_relations" in drift["changed_variant_fields"]
    assert drift["invariant_violations"] == []
    assert drift["write_action"] is None


def test_identity_diagnostic_does_not_choose_between_same_timestamp_conflicting_baselines(tmp_path, monkeypatch):
    from core.free_research_sandbox import FreeResearchSandbox

    monkeypatch.setattr("core.free_research_sandbox._now", lambda: "2026-12-24T00:00:00+00:00")
    box = FreeResearchSandbox(tmp_path)
    scene = _scene()
    first = ContextualStatePacket().build(scene)
    def record(eid, packet):
        return box.record_experiment(
            experiment_id=eid, hypothesis="Observe relation", method="fixture",
            outcome="INCONCLUSIVE", evidence={"observed": True},
            metadata={"contextual_state_packet": packet})
    record("EXP-FIRST", first)
    scene["relations"][0]["state"] = "INACTIVE"
    record("EXP-CONFLICT", ContextualStatePacket().build(scene))
    drift = record("EXP-NEXT", first)["metadata"]["identity_drift"]
    assert drift["comparison_status"] == "AMBIGUOUS_BASELINE"
    assert drift["baseline_experiment_id"] is None
    assert drift["invariant_violations"] == []
    assert drift["production_authority"] is False
