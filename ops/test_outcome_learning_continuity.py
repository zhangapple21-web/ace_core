"""A corrected result, not the initial hypothesis, is the transferable asset."""
import pytest

from core.experience_deposition import ExperienceDeposition
from core.outcome_receipt import OutcomeReceiptRecorder
from core.task import Task


def source_task():
    return Task(task_id="RQ-qualitative-source", title="Probe delivery evidence",
                hypothesis="A complete status proves a usable artifact.",
                result={"summary": "A complete status is insufficient; verify the artifact exists."},
                guardian_decision="constraint", data_class="CAPABILITY",
                tags=["test"])


def bind_result(task):
    return OutcomeReceiptRecorder().verify(
        task, result_ref="fixture://result", verification_ref="fixture://review",
        evidence_refs=["fixture://artifact", "fixture://independent-recheck"],
        independent_evidence_groups=2, verifier="fixture-reviewer")


def test_automatic_deposit_retains_corrected_verified_result(tmp_path):
    task = source_task()
    bind_result(task)
    history = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert history.conclusion == task.result["summary"]
    assert history.conclusion_origin == "VERIFIED_TASK_RESULT"
    assert history.experience_type == "constraint"
    assert task.hypothesis not in history.constraints_updated


def test_changed_result_cannot_inherit_old_verified_receipt(tmp_path):
    task = source_task()
    bind_result(task)
    task.result["summary"] = "A superseding claim without verification."
    record = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert record.conclusion == task.result["summary"]
    assert record.conclusion_origin == "UNVERIFIED_TASK_RESULT"
    assert record.experience_type == "pattern"
    assert record.verification["status"] == "UNVERIFIED"
    assert record.verification["reason"] == "automatic_result_not_bound"


def test_missing_result_never_promotes_starting_hypothesis(tmp_path):
    task = source_task()
    task.result = None
    bind_result(task)
    record = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert record.conclusion == task.hypothesis
    assert record.conclusion_origin == "TASK_HYPOTHESIS"
    assert record.experience_type == "pattern"
    assert record.verification["status"] == "UNVERIFIED"
    assert task.hypothesis not in record.constraints_updated


def test_legacy_receipt_cannot_claim_automatic_verified_result(tmp_path):
    task = source_task()
    receipt = bind_result(task)
    receipt.pop("result_sha256")
    record = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert record.conclusion == task.result["summary"]
    assert record.conclusion_origin == "UNVERIFIED_TASK_RESULT"
    assert record.experience_type == "pattern"


def test_foreign_receipt_does_not_promote_automatic_result(tmp_path):
    task = source_task()
    receipt = bind_result(task)
    receipt["task_id"] = "RQ-foreign"
    record = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert record.verification["status"] == "UNVERIFIED"
    assert record.experience_type == "pattern"


@pytest.mark.parametrize("addressed_persona", [False, True], ids=["legacy", "addressed"])
def test_project_result_reaches_next_cold_worker_and_changes_delivery(tmp_path, monkeypatch, addressed_persona):
    """Real storage and handoff; deterministic fixture consumes the learned rule.

    The new artifact is from a different task. A scripted executor provides a
    repeatable causal-path test, not an independent model/quality experiment.
    """
    import json
    import re
    from core.task import TaskPool
    from core.ace_start import ace_start
    from core.knowledge_reuse import KnowledgeReuseGate, artifact_contributions
    from core.worker_capsule import render_task_capsule, submit_task_capsule_result
    import ops.build_knowledge_join_index as builder

    root = tmp_path / "workspace"
    pool = TaskPool(str(root / "task_pool"))
    identity = "delivery-verification"
    admission = {
        "source_type": "system_observation", "source_ref": "fixture://delivery-verify",
        "why_now": "test actual material delivery", "evidence": [{"source": "fixture://observation",
        "content": "the completed status can differ from the files present"}],
        "expected_result": "verified deliverable", "verification_method": "check file",
        "risk": "scratch only", "estimated_scope": "single task",
    }
    prior = pool.create_task("Prior delivery probe", hypothesis=source_task().hypothesis,
                             creator="fixture", data_class="CAPABILITY", tags=[f"intent:{identity}"],
                             admission=admission)
    for status in ("active", "review", "approved", "archived"):
        assert pool.move_task(prior.task_id, status, actor="fixture")
    prior = pool.load_task(prior.task_id)
    prior.guardian_decision = "constraint"
    prior.result = source_task().result
    bind_result(prior)
    assert pool.update_task(prior)
    knowledge = root / "09_KNOWLEDGE"
    record = ExperienceDeposition(str(knowledge)).deposit_from_task(prior)
    assert record.conclusion == prior.result["summary"]
    for key, value in {"ROOT": root, "KNOWLEDGE": knowledge, "INDEX_PATH": knowledge / "join_index.v1.json",
                       "KNOWLEDGE_INDEX": knowledge / "index.json", "POOL": None}.items():
        monkeypatch.setattr(builder, key, value)
    assert builder.main() == 0
    # Move the derived archive to a different host-shaped root. The original
    # remains unchanged and the reopened pool cannot rely on its absolute path.
    import shutil
    relocated = tmp_path / "second-host"
    shutil.copytree(root, relocated)
    root = relocated
    pool = TaskPool(str(root / "task_pool"))
    relocated_knowledge = root / "09_KNOWLEDGE"
    # Discard and regenerate the derived index on the second root using the
    # copied original index, whose paths still point to the first root.
    (relocated_knowledge / "join_index.v1.json").unlink()
    for key, value in {"ROOT": root, "KNOWLEDGE": relocated_knowledge,
                       "INDEX_PATH": relocated_knowledge / "join_index.v1.json",
                       "KNOWLEDGE_INDEX": relocated_knowledge / "index.json"}.items():
        monkeypatch.setattr(builder, key, value)
    assert builder.main() == 0
    extra = {}
    tags = [f"intent:{identity}"]
    if addressed_persona:
        from core.observation_to_task import persona_hint_for
        hint = persona_hint_for("总结讨论，写成备忘录")
        assert hint["persona"] == "scholar"
        tags.extend(["persona:scholar", "capability:knowledge_distill"])
        extra["outputs"] = {"persona_hint": hint}
    subject = pool.create_task("Different project: validate a report",
                               hypothesis="Check that the new project's completed artifact is usable.",
                               creator="fixture", data_class="CAPABILITY",
                               tags=tags, admission=admission, **extra)
    lease = ace_start(pool, subject.task_id, "cold-worker", lease_seconds=300)
    assert lease["status"] == "STARTED"
    subject = pool.load_task(subject.task_id)
    gate = KnowledgeReuseGate(root, pool, {"enabled": True, "mode": "canary",
                              "canary_task": subject.task_id})
    plan = gate.plan(subject)
    assert len(plan["selected"]) == 1
    record_path = root / plan["selected"][0]["artifact"]
    original_bytes = record_path.read_bytes()
    tampered = json.loads(original_bytes)
    tampered["conclusion"] = "An edited conclusion not bound to the prior result."
    record_path.write_text(json.dumps(tampered), encoding="utf-8")
    denied = gate.plan(subject)
    assert not denied["selected"]
    assert any(row["reason"] == "EXPERIENCE_RESULT_BINDING_MISMATCH" for row in denied["skipped"])
    record_path.write_bytes(original_bytes)
    plan = gate.plan(subject)
    assert gate.attach(subject, plan)["attached"] == 1
    capsule = render_task_capsule(pool, subject.task_id, claim_id=lease["claim_id"],
                                 fencing_token=lease["fencing_token"])
    assert capsule["status"] == "CAPSULE_READY"
    if addressed_persona:
        activation = capsule["persona_activation"]
        assert activation["status"] == "RESOLVED_ADVISORY", activation
        assert activation["unit_address"] == hint["unit_address"]
        assert activation["role"]["capability"] == "knowledge_distill"
        assert activation["execution_authorized"] is False
        assert "== PERSONA UNIT" in capsule["capsule_text"]
        assert not capsule["omitted"].get("body")
        assert capsule["char_count"] <= capsule["char_budget"] == 6000
        text = capsule["capsule_text"]
        for section in ("ARCHIVE REFERENCES", "RETURN PROTOCOL", "FORBIDDEN", "STOP"):
            assert "== " + section in text
        # Deduplication preserves the actual restrictions and unknowns, not
        # just their counters: they are visible exactly once, in their own block.
        for value in ("Do not infer production success from a proposal, report, or self-attestation.",
                      "Outcome is not independently verified until the existing Validator/Guardian path completes."):
            assert text.count(value) == 1
        assert len([line for line in text.splitlines() if line.startswith("    cd ")]) == 8
    else:
        assert "persona_activation" not in capsule
    # Use only the fresh capsule to discover the earlier record; no saved
    # conversational state or preselected original task ID.
    match = re.search(r"reference: ([^;]+); archived_task: [^;]+; artifact: (\"[^\"]+\")",
                      capsule["capsule_text"])
    assert match is not None, "the real rebuilt index lost its pointer on cold handoff"
    ref, relative = match.group(1), json.loads(match.group(2))
    assert not relative.startswith(str(root))
    material = json.loads((root / relative).read_text(encoding="utf-8"))
    assert material["source_task_id"] == prior.task_id
    # Synthetic current situation: status says done but a new file is absent.
    target = root / "missing-report.txt"
    assert not target.exists()
    present = root / "existing-report.txt"
    present.write_text("synthetic report", encoding="utf-8")
    # Same observations and status labels in both arms. The deterministic
    # worker switches its verification step only when the expected, corrected
    # lesson is actually available through the cold-start reference.
    inputs = [(target, "complete"), (present, "complete")]
    baseline = [status == "complete" for _, status in inputs]
    learned_rule = material["conclusion"] == "A complete status is insufficient; verify the artifact exists."
    inherited = [path.is_file() if learned_rule else status == "complete"
                 for path, status in inputs]
    expected = [False, True]
    assert baseline == [True, True] and inherited == expected
    assert sum(a != b for a, b in zip(baseline, expected)) == 1
    assert sum(a != b for a, b in zip(inherited, expected)) == 0
    delivery = root / "assessment.md"
    delivery.write_text(f"Result: missing report, do not mark accepted. Evidence: {ref}\n", encoding="utf-8")
    payload = {"summary": "Missing file was detected before acceptance",
               "evidence": [{"content": "new file absent", "source": "fixture://current-file-check"}],
               "transition": "review"}
    if addressed_persona:
        before = pool._find_task_file(subject.task_id).read_bytes()
        stale = submit_task_capsule_result(pool, subject.task_id, claim_id=lease["claim_id"],
                     fencing_token=lease["fencing_token"], actor="cold-worker",
                     payload=payload, seen_capsule_hash="0" * 64)
        assert stale["status"] == "REFUSED"
        assert pool._find_task_file(subject.task_id).read_bytes() == before
    submit = submit_task_capsule_result(pool, subject.task_id, claim_id=lease["claim_id"],
                 fencing_token=lease["fencing_token"], actor="cold-worker",
                 payload=payload, seen_capsule_hash=capsule["capsule_hash"])
    assert submit["status"] == "SUBMITTED", submit
    contributions = artifact_contributions(pool.load_task(subject.task_id), "assessment.md", root)
    assert contributions[0]["task"] == subject.task_id
    assert contributions[0]["archived_task"] == prior.task_id
    assert contributions[0]["source"] == ref


def test_duplicate_evidence_cannot_promote_automatic_result(tmp_path):
    task = source_task()
    receipt = bind_result(task)
    receipt["evidence_refs"] = ["fixture://one", "fixture://one"]
    record = ExperienceDeposition(str(tmp_path)).deposit_from_task(task)
    assert record.verification["status"] == "UNVERIFIED"
    assert record.experience_type == "pattern"


def test_distinct_verified_lessons_same_intent_are_not_collapsed(tmp_path, monkeypatch):
    """Evidence-backed exact aggregation, not similarity or truth by vote."""
    import json
    import shutil
    from core.task import TaskPool
    from core.ace_start import ace_start
    from core.knowledge_reuse import KnowledgeReuseGate
    from core.worker_capsule import render_task_capsule
    from core.observation_to_task import persona_hint_for
    import ops.build_knowledge_join_index as builder

    root = tmp_path / "world"
    pool = TaskPool(str(root / "task_pool"))
    knowledge = root / "09_KNOWLEDGE"
    admission = {
        "source_type": "system_observation", "source_ref": "fixture://intent",
        "why_now": "check deliverable", "evidence": [{"source": "fixture://observation",
        "content": "A complete status can hide missing or stale output"}],
        "expected_result": "verified deliverable", "verification_method": "check file",
        "risk": "scratch only", "estimated_scope": "single task",
    }
    lessons = ["A complete status is insufficient; verify the artifact exists.",
               "An existing artifact may be stale; verify its content hash.",
               "A complete status is insufficient; verify the artifact exists."]
    intent = "verified-delivery"
    for i, lesson in enumerate(lessons):
        prior = pool.create_task(f"Prior probe {i}", hypothesis=f"distinct probe {i}",
                                 creator="fixture", data_class="CAPABILITY",
                                 tags=[f"intent:{intent}"], admission=admission)
        for status in ("active", "review", "approved", "archived"):
            assert pool.move_task(prior.task_id, status, actor="fixture")
        prior = pool.load_task(prior.task_id)
        prior.guardian_decision = "constraint"
        prior.result = {"summary": lesson}
        bind_result(prior)
        assert pool.update_task(prior)
        ExperienceDeposition(str(knowledge)).deposit_from_task(prior)
    for key, value in {"ROOT":root, "KNOWLEDGE":knowledge,
                       "INDEX_PATH":knowledge/"join_index.v1.json",
                       "KNOWLEDGE_INDEX":knowledge/"index.json", "POOL":None}.items():
        monkeypatch.setattr(builder,key,value)
    assert builder.main() == 0
    cold = tmp_path / "cold"
    shutil.copytree(root, cold)
    root = cold
    pool = TaskPool(str(root / "task_pool"))
    hint = persona_hint_for("总结讨论，写成备忘录")
    subject = pool.create_task("New verified delivery", hypothesis="Check the new artifact.",
                               creator="fixture", data_class="CAPABILITY", admission=admission,
                               tags=[f"intent:{intent}", "persona:scholar", "capability:knowledge_distill"],
                               outputs={"persona_hint": hint})
    lease = ace_start(pool, subject.task_id, "cold-worker", lease_seconds=300)
    subject = pool.load_task(subject.task_id)
    gate = KnowledgeReuseGate(root, pool, {"enabled":True, "mode":"canary",
                                         "canary_task":subject.task_id})
    original_listing = pool.list_tasks
    def forbid_archive_scan(*args, **kwargs):
        if kwargs.get("status") == "archived":
            raise AssertionError("hot path must not enumerate archived tasks")
        return original_listing(*args, **kwargs)
    monkeypatch.setattr(pool, "list_tasks", forbid_archive_scan)
    plan = gate.plan(subject)
    assert plan["selection_mode"] == "COMPILED_POSTINGS"
    assert plan["indexed_candidates"] == 2
    assert plan["cold_compacted_memberships"] >= 1
    assert len(plan["selected"]) == 2
    assert len({e["source"] for e in plan["selected"]}) == 2
    assert len({e["identity_key"] for e in plan["selected"]}) == 1
    assert len(plan["fusion_groups"]) == 1
    assert plan["fusion_groups"][0]["distinct_lessons"] == 2
    assert plan["fusion_groups"][0]["decision"] == "REVIEW_IN_CURRENT_CONTEXT"
    limited = gate.plan(subject, evidence_budget=1)
    assert limited["fusion_groups"][0]["distinct_lessons"] == 2
    assert len(limited["fusion_groups"][0]["selected_sources"]) == 1
    # If a cold representative changes, the suppressed siblings must not
    # disappear silently behind a stale posting; the entire slice holds.
    compiled, _ = gate.load_index()
    representatives = compiled["identity_compacted_representatives"]
    rep = next(e for e in plan["selected"] if e["archived_task"] in representatives)
    rep_path = root / rep["artifact"]
    original = rep_path.read_bytes()
    tampered = json.loads(original)
    tampered["conclusion"] = "unverified edit"
    rep_path.write_text(json.dumps(tampered), encoding="utf-8")
    held = gate.plan(subject)
    assert held["reason"] == "COLD_REBUILD_REQUIRED" and not held["selected"]
    rep_path.write_bytes(original)
    plan = gate.plan(subject)
    assert gate.attach(subject, plan)["attached"] == 2
    capsule = render_task_capsule(pool, subject.task_id, claim_id=lease["claim_id"],
                                 fencing_token=lease["fencing_token"])
    assert capsule["status"] == "CAPSULE_READY", capsule
    assert all(e["source"] in capsule["capsule_text"] for e in plan["selected"])
    assert capsule["persona_activation"]["status"] == "RESOLVED_ADVISORY", capsule
    assert not capsule["omitted"].get("body")
    material = [json.loads((root/e["artifact"]).read_text())["conclusion"] for e in plan["selected"]]
    assert set(material) == set(lessons)
    # Distinct checks are complementary, not two votes for one conclusion.
    # The deterministic executor derives checks from the exact retrieved
    # materials and applies them to real synthetic files in the cold workspace.
    import hashlib
    expected_hash = hashlib.sha256(b"fresh").hexdigest()
    stale = root / "stale.txt"
    fresh = root / "fresh.txt"
    stale.write_bytes(b"old")
    fresh.write_bytes(b"fresh")
    inputs = [root / "missing.txt", stale, fresh]
    def accepted(path, rules):
        if lessons[0] in rules and not path.is_file():
            return False
        if lessons[1] in rules:
            return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
        return True
    assert [accepted(p, [lessons[0]]) for p in inputs] == [False, True, True]
    assert [accepted(p, material) for p in inputs] == [False, False, True]
    assert "check context/conflicts" in capsule["capsule_text"]
    assert all(item["read_only"] for item in pool.load_task(subject.task_id).evidence
               if item.get("kind") == "archived_knowledge")
    from core.worker_capsule import submit_task_capsule_result
    from core.knowledge_reuse import artifact_contributions
    output = root / "verified-assessment.txt"
    output.write_text("Two checks applied: " + " ".join(item["source"] for item in plan["selected"]),
                      encoding="utf-8")
    submit = submit_task_capsule_result(
        pool, subject.task_id, claim_id=lease["claim_id"],
        fencing_token=lease["fencing_token"], actor="cold-worker",
        seen_capsule_hash=capsule["capsule_hash"],
        payload={"summary":"Rejected missing and stale output", "transition":"review",
                 "evidence":[{"source":"fixture://test","content":"file existence and hash checked"}]},
    )
    assert submit["status"] == "SUBMITTED"
    contributions = artifact_contributions(pool.load_task(subject.task_id), output.name, root)
    assert {c["source"] for c in contributions} == {e["source"] for e in plan["selected"]}


def test_late_verification_returns_to_ace_cold_learning_without_user_redeposit(tmp_path):
    """Exercise the real daemon projection and cold handoff, not manual replay."""
    import json
    import shutil
    from ace_daemon import AceDaemon
    from core.task import TaskPool
    from core.policy_feedback import PolicyCardStore
    from core.knowledge_reuse import KnowledgeReuseGate
    from core.ace_start import ace_start
    from core.worker_capsule import render_task_capsule
    from ops.build_knowledge_join_index import rebuild_workspace

    root = tmp_path / "ace"
    pool = TaskPool(str(root / "task_pool"))
    dep = ExperienceDeposition(str(root / "09_KNOWLEDGE"))
    admission = {"source_type": "system_observation", "source_ref": "fixture://late-verification",
                 "why_now": "a local artifact can recover after blocking",
                 "evidence": [{"source": "fixture://local-observation", "content": "a recovery was observed"}],
                 "expected_result": "verified local recovery", "verification_method": "independent checks",
                 "risk": "scratch only", "estimated_scope": "one artifact"}
    prior = pool.create_task("Recover a missing local deliverable", hypothesis="A failed attempt requires asking the user.",
                             creator="fixture", data_class="CAPABILITY", tags=["intent:local-delivery-recovery"],
                             admission=admission)
    for state in ("active", "review", "approved", "archived"):
        assert pool.move_task(prior.task_id, state, actor="fixture")
    prior = pool.load_task(prior.task_id)
    prior.guardian_decision = "experience"
    prior.result = {"summary": "Recheck the original local artifact before re-executing or asking the user."}
    OutcomeReceiptRecorder().stage(prior)
    assert pool.update_task(prior)
    old = dep.deposit_from_task(prior)
    assert old.conclusion_origin == "UNVERIFIED_TASK_RESULT"
    history_path = root / "09_KNOWLEDGE" / "pattern" / f"{old.experience_id}.json"
    history_bytes = history_path.read_bytes()
    rebuild_workspace(root)

    # A genuine independent-verification receipt is supplied later by this
    # controlled fixture. It is NOT inferred from the stage or Guardian.
    bind_result(prior)
    assert pool.update_task(prior)
    daemon = AceDaemon.__new__(AceDaemon)
    daemon.task_pool, daemon.experience_deposition = pool, dep
    daemon.lexicon = None
    daemon.policy_card_store = PolicyCardStore(root / "policy")
    daemon._project_verified_policy_cards()
    assert history_path.read_bytes() == history_bytes
    verified = [item for item in dep.get_all() if item.conclusion_origin == "VERIFIED_TASK_RESULT"]
    assert len(verified) == 1 and verified[0].experience_id != old.experience_id
    assert verified[0].conclusion == prior.result["summary"]
    index = dep.index_path.read_bytes()
    daemon._project_verified_policy_cards()
    assert dep.index_path.read_bytes() == index

    rebuild_workspace(root)
    second = tmp_path / "cold"
    shutil.copytree(root, second)
    pool = TaskPool(str(second / "task_pool"))
    subject = pool.create_task("Recover a second report", hypothesis="Check whether local recovery is possible now.",
                               creator="fixture", data_class="CAPABILITY", tags=["intent:local-delivery-recovery"],
                               admission=admission)
    lease = ace_start(pool, subject.task_id, "cold-worker", lease_seconds=300)
    assert lease["status"] == "STARTED"
    gate = KnowledgeReuseGate(second, pool, {"enabled": True, "mode": "canary", "canary_task": subject.task_id})
    subject = pool.load_task(subject.task_id)
    plan = gate.plan(subject)
    assert len(plan["selected"]) == 1, plan
    material = json.loads((second / plan["selected"][0]["artifact"]).read_text())
    assert material["experience_id"] == verified[0].experience_id
    assert gate.attach(subject, plan)["attached"] == 1
    brief = render_task_capsule(pool, subject.task_id, claim_id=lease["claim_id"], fencing_token=lease["fencing_token"])
    assert brief["status"] == "CAPSULE_READY"
    assert plan["selected"][0]["source"] in brief["capsule_text"]


def test_verified_revision_never_overwrites_original_and_stale_proof_is_not_reused(tmp_path):
    from core.knowledge_reuse import _experience_payload_reason
    dep = ExperienceDeposition(str(tmp_path))
    source = source_task()
    source.guardian_decision = "experience"
    old = dep.deposit_from_task(source)
    bind_result(source)
    first = dep.deposit_from_task(source)
    assert old.experience_id != first.experience_id
    first_path = tmp_path / "pattern" / f"{first.experience_id}.json"
    original = first_path.read_bytes()
    assert dep.deposit_from_task(source).experience_id == first.experience_id

    # The conclusion itself need not change: a proof can be withdrawn or
    # replaced, and only the current independent proof is reusable.
    OutcomeReceiptRecorder().verify(source, result_ref="fixture://result",
                                    verification_ref="fixture://new-independent-review",
                                    evidence_refs=["fixture://new-a", "fixture://new-b"],
                                    independent_evidence_groups=2, verifier="other-reviewer")
    second = dep.deposit_from_task(source)
    assert second.experience_id != first.experience_id
    assert first_path.read_bytes() == original
    assert _experience_payload_reason(source, first.to_dict()) == "EXPERIENCE_RESULT_BINDING_MISMATCH"
    assert _experience_payload_reason(source, second.to_dict()) is None
    assert len(dep.get_all()) == 3


def test_archive_reconciliation_never_turns_pending_or_private_into_verified_learning(tmp_path):
    dep = ExperienceDeposition(str(tmp_path))
    source = source_task()
    source.status = "archived"
    assert not dep.verified_archive_ready(source)
    bind_result(source)
    assert dep.verified_archive_ready(source)
    source.data_class = "PRIVATE"
    assert not dep.verified_archive_ready(source)
    source.data_class = "CAPABILITY"
    source.status = "review"
    assert not dep.verified_archive_ready(source)
    source.status = "archived"
    source.result["summary"] = "changed without independent verification"
    assert not dep.verified_archive_ready(source)
    assert not dep.get_all()


def test_corrupt_optional_policy_store_cannot_stop_verified_archive_return(tmp_path):
    from ace_daemon import AceDaemon
    from core.policy_feedback import PolicyCardStore
    from core.task import TaskPool
    pool = TaskPool(str(tmp_path / "tasks"))
    dep = ExperienceDeposition(str(tmp_path / "knowledge"))
    source = source_task()
    source.status = "archived"
    bind_result(source)
    pool._save_task(source)
    daemon = AceDaemon.__new__(AceDaemon)
    daemon.task_pool, daemon.experience_deposition = pool, dep
    daemon.lexicon = None
    daemon.policy_card_store = PolicyCardStore(tmp_path / "policy")
    daemon.policy_card_store.cards_path.parent.mkdir()
    daemon.policy_card_store.cards_path.write_text("{bad history", encoding="utf-8")
    errors = []
    daemon._log_error = lambda *args: errors.append(args)
    result = {}
    assert daemon._project_verified_policy_cards(result) == 0
    assert result["verified_experience_reconciled"] == 1
    assert errors[0][0] == "policy_feedback_projection"
    assert daemon.policy_card_store.cards_path.read_text() == "{bad history"
    assert dep.get_all()[0].conclusion_origin == "VERIFIED_TASK_RESULT"


def test_hippocampal_recall_updates_the_exact_version_not_its_predecessor(tmp_path):
    """Guardian's existing keyword recall must not rewrite immutable history."""
    import json
    dep = ExperienceDeposition(str(tmp_path))
    task = source_task()
    task.guardian_decision = "experience"
    old = dep.deposit_from_task(task)
    bind_result(task)
    fresh = dep.deposit_from_task(task)
    old_file = tmp_path / "pattern" / f"{old.experience_id}.json"
    new_file = tmp_path / "pattern" / f"{fresh.experience_id}.json"
    old_contents = json.loads(old_file.read_text())
    new_contents = json.loads(new_file.read_text())
    assert old_contents["experience_id"] != new_contents["experience_id"]
    # Both records match, but each read must increment its own version.
    dep.find_related("artifact", actor="guardian")
    old_after, new_after = json.loads(old_file.read_text()), json.loads(new_file.read_text())
    for before, after in ((old_contents, old_after), (new_contents, new_after)):
        assert after["experience_id"] == before["experience_id"]
        assert after["conclusion_origin"] == before["conclusion_origin"]
        assert after["verification"] == before["verification"]
        assert after["reference_count"] == before["reference_count"] + 1
    assert dep._load_index()[fresh.experience_id]["path"] == str(new_file)
    assert dep._load_index()[old.experience_id]["path"] == str(old_file)


def test_verified_public_lesson_enters_existing_researcher_turn_as_guidance(tmp_path):
    """A persisted reference alone is not conditioning: exercise the real caller."""
    import json
    from core.task import TaskPool
    from core.knowledge_reuse import KnowledgeReuseGate
    from core.task_roles import Researcher
    from ops.build_knowledge_join_index import rebuild_workspace

    root = tmp_path / "ace"
    pool = TaskPool(str(root / "task_pool"))
    dep = ExperienceDeposition(str(root / "09_KNOWLEDGE"))
    lesson = "Check the original artifact before requesting another execution."
    def admission(ref):
        return {"source_type": "system_observation", "source_ref": ref,
                "why_now": "synthetic public recovery experiment",
                "evidence": [{"source": ref, "content": "Output is missing."}],
                "expected_result": "Check current evidence", "verification_method": "inspect local artifact",
                "risk": "synthetic public fixture", "estimated_scope": "one report"}
    prior = pool.create_task("Prior recovery", hypothesis="A prior guess", creator="fixture",
                             data_class="PUBLIC", tags=["intent:local-recovery"],
                             admission=admission("fixture://prior"))
    for stage in ("active", "review", "approved", "archived"):
        assert pool.move_task(prior.task_id, stage, actor="fixture")
    prior = pool.load_task(prior.task_id)
    prior.guardian_decision = "experience"
    prior.result = {"summary": lesson}
    bind_result(prior)
    assert pool.update_task(prior)
    dep.deposit_from_task(prior)
    rebuild_workspace(root)

    class Router:
        def __init__(self):
            self.prompts = []
        def chat(self, **kwargs):
            self.prompts.append(kwargs["messages"][0]["content"])
            # The deterministic adapter models a changed decision only if the
            # verified guidance was actually present in the runtime request.
            decision = "recheck local file" if lesson in self.prompts[-1] else "request another run"
            return {"success": True, "content": json.dumps({"next_verification": decision}),
                    "provider": "glm", "model": "glm-4-flash", "tried_models": ["glm:glm-4-flash"]}

    def run(number, opted_in, invalidate=None):
        subject = pool.create_task("New recovery", hypothesis="What should we check now?",
                                   creator="fixture", data_class="PUBLIC",
                                   tags=["intent:local-recovery", "task_type:reasoning"],
                                   admission=admission(f"fixture://subject-{number}"))
        task = pool.claim_task(subject.task_id, "researcher")
        gate = KnowledgeReuseGate(root, pool, {"enabled": True, "mode": "canary",
                                  "canary_task": task.task_id, "public_research_context_enabled": opted_in})
        plan = gate.plan(task)
        assert len(plan["selected"]) == 1
        assert gate.attach(task, plan)["attached"] == 1
        if invalidate is not None:
            invalidate()
        router = Router()
        researcher = Researcher(pool, llm_router=router)
        researcher.knowledge_reuse_gate = gate
        researcher.research_task(pool.load_task(task.task_id))
        assert len(router.prompts) == 1
        return pool.load_task(task.task_id), router.prompts[0], plan["selected"][0]

    before, before_prompt, _ = run(1, False)
    after, after_prompt, entry = run(2, True)
    assert lesson not in before_prompt
    assert lesson in after_prompt
    assert entry["artifact"] not in after_prompt  # no local paths or raw source evidence travel
    assert after.outputs["knowledge_reflex_receipt"]["status"] == "PREPARED_ADVISORY"
    assert after.outputs["knowledge_reflex_receipt"]["write_action"] is None
    assert after.outputs["knowledge_reflex_receipt"]["sources"] == [entry["source"]]
    assert "recheck local file" in after.outputs["model_research_result"]["content"]
    assert "request another run" in before.outputs["model_research_result"]["content"]
    assert not any(e.get("content") == lesson for e in after.evidence)

    def revoke_public_source():
        changed = pool.load_task(prior.task_id)
        changed.data_class = "PRIVATE"
        assert pool.update_task(changed)

    revoked, prompt, _ = run(3, True, revoke_public_source)
    assert lesson not in prompt
    assert "Prior archive guidance is unavailable" in prompt
    assert revoked.outputs["knowledge_reflex_receipt"]["reason"] == "SOURCE_NOT_CURRENT_PUBLIC"

    restored = pool.load_task(prior.task_id)
    restored.data_class = "PUBLIC"
    assert pool.update_task(restored)

    def revise_result_without_verification():
        changed = pool.load_task(prior.task_id)
        changed.result = {"summary": "A conflicting unverified new result."}
        assert pool.update_task(changed)

    invalid, prompt, _ = run(4, True, revise_result_without_verification)
    assert lesson not in prompt
    assert invalid.outputs["knowledge_reflex_receipt"]["reason"] == "HELD_REFERENCE_NOT_CURRENT"


@pytest.mark.parametrize("mode", ["different_conclusion", "foreign_task", "changed_result"])
def test_explicit_deposit_cannot_borrow_verification(tmp_path, mode):
    task = source_task()
    bind_result(task)
    text = task.result["summary"]
    if mode == "different_conclusion":
        text = "Trust the worker without verification."
    elif mode == "foreign_task":
        task.task_id = "RQ-different-task"
    else:
        task.result["summary"] = text = "Trust the worker without verification."
    record = ExperienceDeposition(str(tmp_path)).deposit(task, "constraint", conclusion=text)
    assert record.experience_type == "pattern"
    assert record.verification["status"] == "UNVERIFIED"


def test_redeposit_stale_verified_rule_does_not_return_old_promoted_record(tmp_path):
    task = source_task()
    bind_result(task)
    deposition = ExperienceDeposition(str(tmp_path))
    old = deposition.deposit_from_task(task)
    task.result["summary"] = "Changed without an independent recheck."
    new = deposition.deposit_from_task(task)
    assert new.experience_id != old.experience_id
    assert new.experience_type == "pattern"
    assert new.verification["status"] == "UNVERIFIED"


def test_cold_handoff_refuses_unbound_explicit_lesson_then_reuses_verified_result(tmp_path):
    """A second similar task must use the checked lesson, not a claimed rule."""
    import json
    from core.task import TaskPool
    from core.knowledge_reuse import KnowledgeReuseGate
    from core.ace_start import ace_start
    from core.worker_capsule import render_task_capsule
    from ops.build_knowledge_join_index import rebuild_workspace

    pool = TaskPool(str(tmp_path / "task_pool"))
    dep = ExperienceDeposition(str(tmp_path / "09_KNOWLEDGE"))
    admission = {"source_type": "system_observation", "source_ref": "fixture://recovery",
                 "why_now": "avoid redundant retry", "evidence": [{"source": "fixture://observation", "content": "missing artifact"}],
                 "expected_result": "local check", "verification_method": "independent review",
                 "risk": "scratch only", "estimated_scope": "one artifact"}
    prior = pool.create_task("Delivery recovery", hypothesis="Always retry", creator="fixture",
                             admission=admission, tags=["intent:recovery-check"], data_class="CAPABILITY")
    for stage in ("active", "review", "approved", "archived"):
        assert pool.move_task(prior.task_id, stage, actor="fixture")
    prior = pool.load_task(prior.task_id)
    prior.guardian_decision = "constraint"
    prior.result = {"summary": "Inspect original artifact before retrying."}
    bind_result(prior)
    assert pool.update_task(prior)
    wrong = dep.deposit(prior, "constraint", conclusion="Never inspect the artifact.")
    rebuild_workspace(tmp_path)
    subject = pool.create_task("Missing second delivery", hypothesis="Check current delivery", creator="fixture",
                               admission=admission, tags=["intent:recovery-check"], data_class="CAPABILITY")
    lease = ace_start(pool, subject.task_id, "worker", lease_seconds=300)
    gate = KnowledgeReuseGate(tmp_path, pool, {"enabled": True, "mode": "canary", "canary_task": subject.task_id})
    task = pool.load_task(subject.task_id)
    before_task = task.to_dict()
    before = gate.plan(task)
    assert before["write_action"] is None
    assert pool.load_task(task.task_id).to_dict() == before_task
    assert not before["selected"], before
    assert not any(e.get("kind") == "archived_knowledge" for e in task.evidence)
    # Retain the unverified attempt. Verify the actual source result and
    # exercise the same cold reader (no new engine or model).
    wrong_path = tmp_path / "09_KNOWLEDGE" / wrong.experience_type / f"{wrong.experience_id}.json"
    original = wrong_path.read_bytes()
    good = dep.deposit_from_task(prior)
    assert good.conclusion == prior.result["summary"]
    assert wrong_path.read_bytes() == original
    rebuild_workspace(tmp_path)
    after = gate.plan(task)
    assert len(after["selected"]) == 1, after
    assert after["write_action"] is None
    assert pool.load_task(task.task_id).to_dict() == before_task
    record = json.loads((tmp_path / after["selected"][0]["artifact"]).read_text())
    assert record["experience_id"] == good.experience_id
    assert record["conclusion"] == "Inspect original artifact before retrying."
    assert gate.attach(task, after)["attached"] == 1
    brief = render_task_capsule(pool, subject.task_id,
                              claim_id=lease["claim_id"], fencing_token=lease["fencing_token"])
    assert brief["status"] == "CAPSULE_READY"
    assert after["selected"][0]["source"] in brief["capsule_text"]
    assert wrong.experience_id not in brief["capsule_text"]


def test_existing_explicit_record_is_not_a_verified_action_even_with_current_receipt(tmp_path):
    from core.knowledge_reuse import _experience_payload_reason
    task = source_task()
    bind_result(task)
    dep = ExperienceDeposition(str(tmp_path))
    good = dep.deposit_from_task(task)
    historical = good.to_dict()
    historical["conclusion_origin"] = "EXPLICIT_CONCLUSION"
    historical["conclusion"] = "Do not check the artifact."
    assert _experience_payload_reason(task, historical) == "EXPERIENCE_RECORD_UNVERIFIED"
    assert _experience_payload_reason(task, good.to_dict()) is None
