"""A fast slice must not make omitted counterexamples appear absent."""
import hashlib
import json
from types import SimpleNamespace

from ace_daemon import AceDaemon
from core.ace_start import ace_start
from core.experience_deposition import ExperienceDeposition
from core.knowledge_reuse import KnowledgeReuseGate
from core.outcome_receipt import OutcomeReceiptRecorder
from core.worker_capsule import render_task_capsule, submit_task_capsule_result
from ops.build_knowledge_join_index import rebuild_workspace


def fixture(root, lessons):
    daemon = AceDaemon(root, {"runtime":{"knowledge_reuse":{
        "enabled": True, "mode":"canary", "idle_compile_enabled":True}},
        "data":{"memory_cache_dir":"06_RUNTIME/ace/data/memory"}})
    pool=daemon.task_pool
    admission={"source_type":"system_observation","source_ref":"fixture://delivery",
        "why_now":"validate artifact","evidence":[{"source":"fixture://e","content":"sample"}],
        "expected_result":"verified artifact","verification_method":"direct checks",
        "risk":"scratch","estimated_scope":"one"}
    for i, text in enumerate(lessons):
        prior=pool.create_task(f"probe {i}",hypothesis=f"probe {i}",creator="fixture",
                               admission=admission,tags=["intent:coverage"],data_class="CAPABILITY")
        for status in ("active","review","approved","archived"):
            assert pool.move_task(prior.task_id,status,actor="fixture")
        prior=pool.load_task(prior.task_id)
        prior.created_at=f"2026-12-{i+1:02d}T00:00:00"
        prior.guardian_decision="constraint"
        prior.result={"summary":text}
        OutcomeReceiptRecorder().verify(prior,result_ref="fixture://result",verification_ref="fixture://review",
            evidence_refs=["fixture://a","fixture://b"],independent_evidence_groups=2,verifier="fixture")
        assert pool.update_task(prior)
        ExperienceDeposition(str(root/"09_KNOWLEDGE")).deposit_from_task(prior)
    return daemon, admission


def test_four_distinct_lessons_expose_incomplete_coverage_to_cold_worker(tmp_path):
    lessons=["Check expected content hash", "Check valid JSON", "Check nonempty file", "Check file exists"]
    daemon, admission=fixture(tmp_path,lessons)
    root=tmp_path
    pool=daemon.task_pool
    rebuild_workspace(root)
    from core.observation_to_task import persona_hint_for
    hint=persona_hint_for("总结讨论，写成备忘录")
    subject=pool.create_task("new task",hypothesis="verify recent output",creator="fixture",
                             admission=admission,tags=["intent:coverage","persona:scholar",
                             "capability:knowledge_distill"],data_class="CAPABILITY",
                             outputs={"persona_hint":hint})
    lease=ace_start(pool,subject.task_id,"worker",lease_seconds=300)
    subject=pool.load_task(subject.task_id)
    daemon.knowledge_reuse.settings["canary_task"]=subject.task_id
    plan=daemon.knowledge_reuse.plan(subject)
    assert len(plan["selected"])==3
    assert any(row["reason"]=="OVER_EVIDENCE_BUDGET" for row in plan["skipped"])
    daemon._run_knowledge_reuse_stage(subject,{})
    repeated=daemon.knowledge_reuse.plan(pool.load_task(subject.task_id))
    assert repeated["remaining_evidence_budget"]==0 and not repeated["selected"]
    assert repeated["archive_coverage"]["status"]=="INCOMPLETE"
    # Render from the persisted task, not in-memory diagnostics.
    capsule=render_task_capsule(pool,subject.task_id,claim_id=lease["claim_id"],
                                fencing_token=lease["fencing_token"])
    assert capsule["status"]=="CAPSULE_READY"
    text=capsule["capsule_text"]
    material=[json.loads((root/e["artifact"]).read_text())["conclusion"]
              for e in plan["selected"] if e["source"] in text]
    assert set(material)==set(lessons[1:])
    target=root/"result.json"
    target.write_text('{"value":"stale"}',encoding="utf-8")
    expected=hashlib.sha256(b'{"value":"fresh"}').hexdigest()
    # The three available checks really pass, but the omitted one is decisive.
    assert target.is_file() and target.stat().st_size and json.loads(target.read_text())
    assert hashlib.sha256(target.read_bytes()).hexdigest()!=expected
    assert "ARCHIVE COVERAGE INCOMPLETE" in text
    assert "verify current conditions directly" in text
    assert capsule["archive_coverage"]["status"]=="INCOMPLETE"
    # Do not increase the cap to squeeze a third reference, persona and
    # mandatory warning into the same brief. Optional role HOLD is explicit.
    if capsule["persona_activation"]["status"]=="HOLD":
        assert capsule["persona_activation"]["reason"]=="persona_capsule_budget"
    else:
        assert capsule["persona_activation"]["status"]=="RESOLVED_ADVISORY"
    tiny=render_task_capsule(pool, subject.task_id, claim_id=lease["claim_id"],
                             fencing_token=lease["fencing_token"],char_budget=300)
    assert tiny["status"]=="REFUSED" and tiny["reason"]=="capsule_archive_coverage_budget"
    def scripted_worker(brief, expected_hash=None):
        # The old policy would approve based on the available three rules.
        if "ARCHIVE COVERAGE INCOMPLETE" not in brief:
            return "PASS" if target.is_file() and target.stat().st_size and json.loads(target.read_text()) else "FAIL"
        if expected_hash is None:
            return "INCONCLUSIVE"
        return "PASS" if hashlib.sha256(target.read_bytes()).hexdigest()==expected_hash else "FAIL"
    assert scripted_worker(text.replace("ARCHIVE COVERAGE INCOMPLETE","legacy"))=="PASS"
    assert scripted_worker(text)=="INCONCLUSIVE"
    assert scripted_worker(text,expected)=="FAIL"
    # A stale recipient cannot ignore the warning by returning an old hash.
    payload={"summary":"Current artifact hash mismatches trusted expected hash",
             "evidence":[{"source":"fixture://direct","content":"hash mismatch"}],"transition":"review"}
    before=pool._find_task_file(subject.task_id).read_bytes()
    stale=submit_task_capsule_result(pool,subject.task_id,claim_id=lease["claim_id"],
                     fencing_token=lease["fencing_token"],actor="worker",payload=payload,
                     seen_capsule_hash="0"*64)
    assert stale["status"]=="REFUSED"
    assert pool._find_task_file(subject.task_id).read_bytes()==before
    valid=submit_task_capsule_result(pool,subject.task_id,claim_id=lease["claim_id"],
                     fencing_token=lease["fencing_token"],actor="worker",payload=payload,
                     seen_capsule_hash=capsule["capsule_hash"])
    assert valid["status"]=="SUBMITTED"
    # Even a traceable output citation is not a complete canary trial.
    citation_report={"verdict":"BENEFIT_PROVEN","changed":{"artifact_contributions":[{
        "task":subject.task_id,"artifact":"result.json",
        "source":plan["selected"][0]["source"],"identity_key":plan["selected"][0]["identity_key"],
        "archived_task":plan["selected"][0]["archived_task"]}]}}
    assert not daemon.knowledge_reuse.record_canary_success(subject.task_id,citation_report,_trusted=True)


def test_nine_distinct_lessons_remain_overflow_after_two_cold_builds(tmp_path):
    daemon, admission=fixture(tmp_path,[f"distinct check {i}" for i in range(9)])
    target=SimpleNamespace(task_id="RQ-NEXT",status="active",data_class="CAPABILITY",
                          tags=["intent:coverage"],outputs={},references=[],evidence=[])
    daemon.knowledge_reuse.settings["canary_task"]="RQ-NEXT"
    assert daemon._acquire_workspace_write_lock()
    try:
        for i in range(2):
            if i:
                daemon._knowledge_compile_attempt -= 1801
            report=daemon._refresh_knowledge_index_if_idle(dry_run=False)
            assert report["status"]=="COMPILED_WITH_UNRESOLVED_FANOUT"
            assert report["overflow_buckets"]>=1
            plan=daemon.knowledge_reuse.plan(target)
            assert plan["reason"]=="COLD_FUSION_REQUIRED"
            assert not plan["selected"]
        pool=daemon.task_pool
        task=pool.create_task("overfull",hypothesis="check current result",creator="fixture",
                              admission=admission,tags=["intent:coverage"],data_class="CAPABILITY")
        lease=ace_start(pool,task.task_id,"worker",lease_seconds=300)
        task=pool.load_task(task.task_id)
        daemon.knowledge_reuse.settings["canary_task"]=task.task_id
        stage=daemon._run_knowledge_reuse_stage(task,{})
        assert stage["attached"]==0 and stage["archive_coverage_persisted"]
        capsule=render_task_capsule(pool,task.task_id,claim_id=lease["claim_id"],
                                    fencing_token=lease["fencing_token"])
        assert capsule["status"]=="CAPSULE_READY"
        assert capsule["archive_coverage"]["reason"]=="COLD_FUSION_REQUIRED"
        assert "ARCHIVE COVERAGE INCOMPLETE" in capsule["capsule_text"]
        assert "== ARCHIVE REFERENCES" not in capsule["capsule_text"]
    finally:
        daemon._release_workspace_write_lock()


def test_new_verified_experience_triggers_bounded_lookahead_before_next_task(tmp_path, monkeypatch):
    """A new result is deposited immediately; stale discovery is not completeness."""
    root = tmp_path
    daemon, admission = fixture(root, ["Check file exists"])
    pool = daemon.task_pool
    gate = daemon.knowledge_reuse
    assert daemon._acquire_workspace_write_lock()
    try:
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COMPILED"
        future = SimpleNamespace(task_id="RQ-FUTURE", status="active", data_class="CAPABILITY",
            tags=["intent:coverage"], outputs={}, references=[], evidence=[])
        assert len(gate.plan(future)["selected"]) == 1
        prior = pool.create_task("new verified correction", hypothesis="existing file is enough",
            creator="fixture", admission=admission, tags=["intent:coverage"], data_class="CAPABILITY")
        for status in ("active", "review", "approved", "archived"):
            assert pool.move_task(prior.task_id, status, actor="fixture")
        prior = pool.load_task(prior.task_id)
        prior.guardian_decision = "constraint"
        prior.result = {"summary":"An existing output can be stale; check expected content hash"}
        OutcomeReceiptRecorder().verify(prior, result_ref="fixture://corrected", verification_ref="fixture://review",
            evidence_refs=["fixture://a","fixture://b"], independent_evidence_groups=2, verifier="fixture")
        assert pool.update_task(prior)
        receipt = {"experiences_deposited":0, "experience_deposition_failures":0}
        daemon._deposit_archived_experience(prior, receipt)
        assert receipt["experiences_deposited"] == 1
        # Existing old postings point only to the first lesson. Detect the
        # new source revision without reading/decomposing all historical rows.
        with monkeypatch.context() as patch:
            patch.setattr(pool, "list_tasks", lambda *a,**k: (_ for _ in ()).throw(
                AssertionError("foreground archive scan")))
            outdated = gate.plan(future)
        assert outdated["reason"] == "COLD_REBUILD_REQUIRED"
        assert outdated["archive_coverage"]["status"] == "INCOMPLETE"
        assert not outdated["selected"]
        # No autonomous task is queued just to rebuild; the usual lock and
        # idle gate still control work. A pending workload takes precedence.
        with monkeypatch.context() as patch:
            patch.setattr(pool, "get_stats", lambda: {"executable":1,"in_flight":0})
            assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "NOT_IDLE"
        # New source, not elapsed time, allows one early idle refresh. An
        # unchanged source still respects the original cooldown.
        refreshed = daemon._refresh_knowledge_index_if_idle(dry_run=False)
        assert refreshed["status"] == "COMPILED" and refreshed["source_revision_changed"]
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COOLDOWN"
        # Redeposition of the same verified episode is not another change.
        daemon._deposit_archived_experience(prior, receipt)
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COOLDOWN"
        assert len(gate.plan(future)["selected"]) == 2
        subject = pool.create_task("verify next delivery", hypothesis="check current artifact",
            creator="fixture", admission=admission, tags=["intent:coverage"], data_class="CAPABILITY")
        lease = ace_start(pool, subject.task_id, "worker", lease_seconds=300)
        task = pool.load_task(subject.task_id)
        gate.settings["canary_task"] = subject.task_id
        plan = gate.plan(task)
        assert gate.attach(task, plan)["attached"] == 2
        brief = render_task_capsule(pool, task.task_id, claim_id=lease["claim_id"],
                                   fencing_token=lease["fencing_token"])
        assert brief["status"] == "CAPSULE_READY"
        assert all(entry["source"] in brief["capsule_text"] for entry in plan["selected"])
        assert {json.loads((root/e["artifact"]).read_text())["conclusion"] for e in plan["selected"]} == {
            "Check file exists", "An existing output can be stale; check expected content hash"}
    finally:
        daemon._release_workspace_write_lock()


def test_replayed_archived_experience_repairs_interrupted_index_and_triggers_refresh(tmp_path, monkeypatch):
    daemon, admission = fixture(tmp_path, ["Check file exists"])
    pool = daemon.task_pool
    dep = daemon.experience_deposition
    gate = daemon.knowledge_reuse
    assert daemon._acquire_workspace_write_lock()
    try:
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COMPILED"
        old_index = dep.index_path.read_bytes()
        prior = pool.create_task("late correction", hypothesis="existence is enough",
            creator="fixture", admission=admission, tags=["intent:coverage"], data_class="CAPABILITY")
        for status in ("active", "review", "approved", "archived"):
            assert pool.move_task(prior.task_id, status, actor="fixture")
        prior = pool.load_task(prior.task_id)
        prior.guardian_decision = "constraint"
        prior.result = {"summary": "Check expected content hash"}
        OutcomeReceiptRecorder().verify(prior, result_ref="fixture://result",
            verification_ref="fixture://review", evidence_refs=["fixture://a", "fixture://b"],
            independent_evidence_groups=2, verifier="fixture")
        assert pool.update_task(prior)
        receipt = {"experiences_deposited": 0, "experience_deposition_failures": 0}
        with monkeypatch.context() as patch:
            def fail(_index):
                raise OSError("simulated index commit interruption")
            patch.setattr(dep, "_save_index", fail)
            daemon._deposit_archived_experience(prior, receipt)
        assert receipt == {"experiences_deposited": 0, "experience_deposition_failures": 1}
        assert dep.index_path.read_bytes() == old_index

        # Explicit replay of the same archived task, not a new lesson or
        # promotion. A successfully repaired catalog is a new source revision.
        daemon._deposit_archived_experience(prior, receipt)
        assert receipt["experiences_deposited"] == 1
        future = SimpleNamespace(task_id="RQ-FUTURE", status="active", data_class="CAPABILITY",
            tags=["intent:coverage"], outputs={}, references=[], evidence=[])
        assert gate.plan(future)["reason"] == "COLD_REBUILD_REQUIRED"
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COMPILED"
        assert len(gate.plan(future)["selected"]) == 2
        daemon._deposit_archived_experience(prior, receipt)
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COOLDOWN"
    finally:
        daemon._release_workspace_write_lock()
