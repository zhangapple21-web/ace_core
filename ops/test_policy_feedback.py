from ace_daemon import AceDaemon
from core.outcome_receipt import OutcomeReceiptRecorder
from core.policy_feedback import PolicyCardStore
from core.task import Task, TaskPool
from core.task_roles import Researcher


def _task():
    return Task(
        task_id="RQ-POLICY-1",
        data_class="PUBLIC",
        title="Provider recovery verification",
        hypothesis="Retrying the provider after a bounded outage restores service.",
        tags=["provider", "recovery"],
        evidence=[
            {"source": "fixture://source-a"},
            {"source": "fixture://source-b"},
        ],
        result={"finding": "recovery confirmed"},
    )


def _verify(task):
    return OutcomeReceiptRecorder().verify(
        task,
        result_ref="fixture://result",
        verification_ref="fixture://verification",
        evidence_refs=["fixture://source-a", "fixture://source-b"],
        independent_evidence_groups=2,
        verifier="independent_rechecker",
        verified_at="2026-09-03T12:00:00",
    )


def test_projects_verified_outcome_into_idempotent_policy_card(tmp_path):
    task = _task()
    _verify(task)
    store = PolicyCardStore(tmp_path)

    first = store.project(task)
    second = store.project(task)

    assert first["status"] == "active"
    assert first["source_receipt"] == "RQ-POLICY-1"
    assert first["action"] == "research:provider recovery verification"
    assert first["evidence_refs"] == ["fixture://source-a", "fixture://source-b"]
    assert second["card_id"] == first["card_id"]
    assert len(store.list_cards()) == 1


def test_rejects_pending_or_incomplete_receipts(tmp_path):
    task = _task()
    store = PolicyCardStore(tmp_path)

    assert store.project(task) is None

    task.outputs["verified_outcome_receipt"] = {
        "status": "VERIFIED",
        "evidence_refs": ["fixture://source-a"],
        "independent_evidence_groups": 1,
    }

    assert store.project(task) is None
    assert store.list_cards() == []


def test_rejects_receipt_bound_to_a_different_task(tmp_path):
    task = _task()
    _verify(task)
    task.outputs["verified_outcome_receipt"]["task_id"] = "RQ-OTHER"
    store = PolicyCardStore(tmp_path)

    assert store.project(task) is None
    assert store.list_cards() == []


def test_ranks_matching_candidates_with_policy_provenance(tmp_path):
    source_task = _task()
    _verify(source_task)
    store = PolicyCardStore(tmp_path)
    card = store.project(source_task)
    target_task = Task(
        task_id="RQ-POLICY-2",
        data_class="PUBLIC",
        title="Provider recovery follow-up",
        hypothesis="Check provider recovery behavior.",
        tags=["provider", "recovery"],
    )
    candidates = [
        {"candidate_id": "A", "hypothesis": "Provider recovery investigation", "keywords": ["provider"], "confidence": 0.8},
        {"candidate_id": "B", "hypothesis": "Lexicon expansion", "keywords": ["lexicon"], "confidence": 0.9},
    ]

    ranked = store.rank_candidates(target_task, candidates, source_task_loader=lambda _: source_task)

    assert [candidate["candidate_id"] for candidate in ranked] == ["A", "B"]
    assert ranked[0]["policy_feedback"][0]["card_id"] == card["card_id"]
    assert ranked[0]["confidence"] == 0.8
    assert ranked[0]["policy_feedback"][0]["applicability"] == "REVIEW_IN_CURRENT_CONTEXT"
    assert "policy_feedback" not in ranked[1]


def test_ranks_chinese_context_with_policy_provenance(tmp_path):
    source_task = Task(
        task_id="RQ-POLICY-CN-1",
        data_class="PUBLIC",
        title="供应商恢复验证",
        hypothesis="受限中断后重试供应商可恢复服务。",
        tags=["供应商", "恢复"],
        result={"finding": "恢复确认"},
    )
    _verify(source_task)
    store = PolicyCardStore(tmp_path)
    card = store.project(source_task)
    target_task = Task(
        task_id="RQ-POLICY-CN-2",
        data_class="PUBLIC",
        title="供应商恢复跟进",
        hypothesis="检查供应商恢复行为。",
        tags=["供应商", "恢复"],
    )

    ranked = store.rank_candidates(
        target_task,
        [
            {"candidate_id": "A", "hypothesis": "供应商恢复调查", "keywords": ["供应商"], "confidence": 0.8},
            {"candidate_id": "B", "hypothesis": "词库扩展", "keywords": ["词库"], "confidence": 0.9},
        ],
        source_task_loader=lambda _: source_task,
    )

    assert [candidate["candidate_id"] for candidate in ranked] == ["A", "B"]
    assert ranked[0]["policy_feedback"][0]["card_id"] == card["card_id"]


def test_researcher_applies_policy_ranking_after_candidate_generation(tmp_path):
    source_task = _task()
    _verify(source_task)
    store = PolicyCardStore(tmp_path)
    card = store.project(source_task)
    target_task = Task(
        task_id="RQ-POLICY-3",
        data_class="PUBLIC",
        title="Provider recovery follow-up",
        hypothesis="Check provider recovery behavior.",
        tags=["provider", "recovery"],
    )
    pool = TaskPool(str(tmp_path / "tasks"))
    pool._save_task(source_task)
    researcher = Researcher(pool, policy_card_store=store)

    candidates = researcher.generate_candidates(target_task)

    assert candidates[0]["candidate_id"] == "A"
    assert candidates[0]["policy_feedback"][0]["card_id"] == card["card_id"]


def test_daemon_projects_only_verified_task_receipts(tmp_path):
    daemon = AceDaemon.__new__(AceDaemon)
    daemon.task_pool = TaskPool(str(tmp_path / "tasks"))
    daemon.policy_card_store = PolicyCardStore(tmp_path / "policy")
    verified_task = _task()
    pending_task = _task()
    pending_task.task_id = "RQ-POLICY-PENDING"
    _verify(verified_task)
    daemon.task_pool._save_task(verified_task)
    daemon.task_pool._save_task(pending_task)

    projected = daemon._project_verified_policy_cards()

    assert projected == 1
    assert len(daemon.policy_card_store.list_cards()) == 1
    assert daemon._project_verified_policy_cards() == 0





def test_verified_receipt_cannot_project_revised_result(tmp_path):
    task = _task()
    task.data_class = "PUBLIC"
    _verify(task)
    task.result = {"finding": "the earlier claim was disproved"}
    store = PolicyCardStore(tmp_path)
    assert store.project(task) is None
    assert not store.list_cards()


def test_researcher_does_not_reuse_invalidated_policy_premise(tmp_path):
    pool = TaskPool(str(tmp_path / "tasks"))
    store = PolicyCardStore(tmp_path / "policy")
    source = _task()
    source.data_class = "PUBLIC"
    _verify(source)
    pool._save_task(source)
    card = store.project(source)
    target = Task(task_id="RQ-POLICY-RECHECK", title="Provider recovery follow-up",
                  hypothesis="Check provider recovery behavior.", tags=["provider", "recovery"],
                  data_class="PUBLIC")
    researcher = Researcher(pool, policy_card_store=store)
    assert researcher.generate_candidates(target)[0]["policy_feedback"][0]["card_id"] == card["card_id"]
    before = store.cards_path.read_bytes()

    # Current persisted result no longer matches the original verifier's proof.
    # The next use must notice this even if daemon projection has not run again.
    source.result = {"finding": "provider retry did not restore service"}
    pool._save_task(source)
    next_candidates = researcher.generate_candidates(target)
    assert all("policy_feedback" not in candidate for candidate in next_candidates)
    assert store.cards_path.read_bytes() == before
    assert store.project(source) is None


def test_policy_hint_does_not_raise_epistemic_confidence(tmp_path):
    source = _task()
    source.data_class = "PUBLIC"
    _verify(source)
    pool = TaskPool(str(tmp_path / "tasks"))
    pool._save_task(source)
    store = PolicyCardStore(tmp_path / "policy")
    store.project(source)
    target = Task(task_id="RQ-POLICY-CONFIDENCE", title="Provider recovery follow-up",
                  hypothesis="Check provider recovery behavior.", data_class="PUBLIC")
    candidates = Researcher(pool, policy_card_store=store).generate_candidates(target)
    assert candidates[0]["confidence"] == 0.8
    assert candidates[0]["policy_feedback"]


def test_reverification_can_issue_new_card_without_erasing_history(tmp_path):
    pool = TaskPool(str(tmp_path / "tasks"))
    store = PolicyCardStore(tmp_path / "policy")
    source = _task()
    _verify(source)
    pool._save_task(source)
    first = store.project(source)
    target = Task(task_id="RQ-POLICY-NEW", title="Provider recovery follow-up",
                  data_class="PUBLIC")
    researcher = Researcher(pool, policy_card_store=store)
    source.result = {"finding": "the old retry failed; independent correction"}
    pool._save_task(source)
    assert "policy_feedback" not in researcher.generate_candidates(target)[0]
    _verify(source)  # same ref strings, but newly checked result digest
    pool._save_task(source)
    corrected = store.project(source)
    assert corrected["card_id"] != first["card_id"]
    assert len(store.list_cards()) == 2
    matches = researcher.generate_candidates(target)[0]["policy_feedback"]
    assert [m["card_id"] for m in matches] == [corrected["card_id"]]


def test_missing_legacy_and_private_sources_are_not_ranked(tmp_path):
    store = PolicyCardStore(tmp_path)
    source = _task()
    _verify(source)
    card = store.project(source)
    baseline = [{"candidate_id": "A", "hypothesis": "Provider recovery", "confidence": 0.8}]
    target = Task(task_id="RQ-POLICY-B", title="Provider recovery", data_class="PUBLIC")
    assert store.rank_candidates(target, baseline) == baseline
    assert store.rank_candidates(target, baseline, source_task_loader=lambda _: None) == baseline
    target.data_class = "PRIVATE"
    assert store.rank_candidates(target, baseline, source_task_loader=lambda _: source) == baseline
    target.data_class = "PUBLIC"
    source.data_class = "PRIVATE"
    assert store.project(source) is None
    assert store.rank_candidates(target, baseline, source_task_loader=lambda _: source) == baseline
    source.data_class = "PUBLIC"
    legacy = dict(card, schema_version=1)
    store._save([legacy])
    unchanged = store.cards_path.read_bytes()
    assert store.rank_candidates(target, baseline, source_task_loader=lambda _: source) == baseline
    assert store.cards_path.read_bytes() == unchanged


def test_policy_reads_at_most_eight_sources_and_does_not_use_partial_context(tmp_path):
    store = PolicyCardStore(tmp_path)
    sources = {}
    for number in range(9):
        source = _task()
        source.task_id = f"RQ-POLICY-{number}"
        _verify(source)
        store.project(source)
        sources[source.task_id] = source
    target = Task(task_id="RQ-POLICY-B", title="Provider recovery", data_class="PUBLIC")
    candidates = [{"candidate_id": "A", "hypothesis": "Provider recovery", "confidence": 0.8}]
    calls = []
    def load_source(task_id):
        calls.append(task_id)
        return sources[task_id]
    assert store.rank_candidates(target, candidates, source_task_loader=load_source) == candidates
    assert not calls
    store._save(store.list_cards()[:8])
    result = store.rank_candidates(target, candidates, source_task_loader=load_source)
    assert len(calls) == 8
    assert len(result[0]["policy_feedback"]) == 8
    assert result[0]["confidence"] == 0.8


def test_new_projection_does_not_overwrite_unreadable_policy_history(tmp_path):
    store = PolicyCardStore(tmp_path)
    store.cards_path.write_bytes(b'{"cards": [')
    source = _task()
    _verify(source)
    import pytest
    with pytest.raises(ValueError):
        store.project(source)
    assert store.cards_path.read_bytes() == b'{"cards": ['
    assert store.list_cards() == []


def test_candidate_budget_preserves_explicit_counterexample_branch(tmp_path):
    class Lexicon:
        def get_concept(self, key):
            return {"related": [key + "_alternate"]}

    pool = TaskPool(str(tmp_path / "tasks"))
    store = PolicyCardStore(tmp_path / "policy")
    source = _task()
    _verify(source)
    pool._save_task(source)
    store.project(source)
    target = Task(task_id="RQ-POLICY-REFUTE", title="Provider recovery verification",
                  hypothesis="Check provider recovery behavior.", data_class="PUBLIC",
                  counter_examples=[{"content": "retry left service unavailable"}])
    researcher = Researcher(pool, lexicon=Lexicon(), policy_card_store=store)
    candidates = researcher.generate_candidates(target, max_candidates=3)
    assert len(candidates) == 3
    assert any(c["type"] == "primary" for c in candidates)
    assert any(c["type"] == "negation" for c in candidates)
    assert target.counter_examples == [{"content": "retry left service unavailable"}]


def test_old_policy_is_not_reused_when_source_premise_changes(tmp_path):
    store = PolicyCardStore(tmp_path)
    source = _task()
    _verify(source)
    store.project(source)
    target = Task(task_id="RQ-POLICY-CHANGED", title="Provider recovery", data_class="PUBLIC")
    candidates = [{"candidate_id": "A", "hypothesis": "Provider recovery", "confidence": 0.8}]
    assert store.rank_candidates(target, candidates, source_task_loader=lambda _: source)[0]["policy_feedback"]
    source.hypothesis = source.hypothesis.upper()
    # Same lookup tokens but a different recorded premise; old card is not current.
    assert store.rank_candidates(target, candidates, source_task_loader=lambda _: source) == candidates
