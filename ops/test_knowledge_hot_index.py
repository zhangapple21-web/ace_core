"""Bounded hot discovery. The index is derived and never an authority."""
import json
from datetime import datetime, timedelta
from types import SimpleNamespace

from core.knowledge_reuse import (
    HOT_CANDIDATE_LIMIT, POSTINGS_PROTOCOL, KnowledgeReuseGate,
    compile_identity_postings, identity_posting_key, lookup_identity_postings,
)
from ops.test_knowledge_reuse import FakePool, archived_task, make_gate, subject


def test_exact_postings_preserve_all_candidate_tags_and_omit_private():
    shared = archived_task("RQ-ARCHIVE", intent="old")
    shared.tags.append("intent:new")
    shared.data_class = "CAPABILITY"
    private = archived_task("RQ-PRIVATE", intent="new")
    private.data_class = "PRIVATE"
    pool = [shared, private]
    index = {"identity_postings_protocol":POSTINGS_PROTOCOL,
             "identity_postings":compile_identity_postings(pool)}
    assert lookup_identity_postings(index, {"intent":"new"}) == (["RQ-ARCHIVE"], "OK")
    assert lookup_identity_postings(index, {"intent":"old"}) == (["RQ-ARCHIVE"], "OK")
    assert lookup_identity_postings(index, {"intent":"newer"}) == ([], "OK")


def test_overloaded_or_malformed_bucket_never_scans_or_truncates():
    class ExplodingList(list):
        def __iter__(self):
            raise AssertionError("a hot oversized bucket must not be iterated")
    key = identity_posting_key("intent","fixture")
    index = {"identity_postings_protocol":POSTINGS_PROTOCOL,
             "identity_postings":{key:ExplodingList(["RQ-X"] * (HOT_CANDIDATE_LIMIT+1))}}
    assert lookup_identity_postings(index, {"intent":"fixture"}) == ([], "COLD_FUSION_REQUIRED")
    index["identity_postings"][key] = ["../../outside"]
    assert lookup_identity_postings(index, {"intent":"fixture"}) == ([], "COMPILED_INDEX_INVALID")
    index["identity_postings"][key] = ["RQ-X", "RQ-X"]
    assert lookup_identity_postings(index, {"intent":"fixture"}) == ([], "COMPILED_INDEX_INVALID")


def test_warm_plan_rechecks_only_current_matching_candidate(tmp_path, monkeypatch):
    old = archived_task("RQ-KEEP", intent="wanted")
    pool = FakePool([old])
    gate = make_gate(tmp_path, pool, mode="canary", canary_task="RQ-NEW")
    target = subject(task_id="RQ-NEW", intent="wanted")
    # Add many unrelated postings, not task rows; hot lookup must ignore them.
    index = json.loads(gate.index_path().read_text())
    index["identity_postings"].update({
        identity_posting_key("intent",str(i)): [f"RQ-OTHER-{i}"] for i in range(10000)})
    gate.index_path().write_text(json.dumps(index))
    assert gate.load_index()[1] == "OK"  # outside hot request
    loaded = []
    original = pool.load_task
    monkeypatch.setattr(pool, "load_task", lambda tid: loaded.append(tid) or original(tid))
    monkeypatch.setattr(pool, "list_tasks", lambda *a, **kw: (_ for _ in ()).throw(
        AssertionError("archive scan")))
    assert len(gate.plan(target)["selected"]) == 1
    assert loaded == ["RQ-KEEP"]
    # Same count, same index signature, but authoritative key changed.
    old.tags = ["intent:replaced"]
    report = gate.plan(target)
    assert report["selected"] == []
    assert report["skipped"][0]["reason"] == "POSTING_NO_LONGER_MATCHES"
    old.tags = ["intent:wanted"]
    old.data_class = "PRIVATE"
    assert gate.plan(target)["selected"] == []


def test_missing_compilation_requires_cold_rebuild_and_cache_can_expire(tmp_path):
    pool = FakePool([archived_task("RQ-OLD", intent="wanted")])
    gate = make_gate(tmp_path, pool, mode="dry-run")
    target = subject(intent="wanted")
    # Legacy scans can only be deliberately enabled in dry-run.
    gate.settings["allow_legacy_archive_scan"] = False
    assert gate.plan(target)["reason"] == "COMPILED_INDEX_REQUIRED"
    gate.settings["allow_legacy_archive_scan"] = True
    assert gate.plan(target)["selection_mode"] == "LEGACY_OFFLINE_SCAN"
    gate.settings["mode"] = "canary"
    assert gate.plan(target)["reason"] == "COMPILED_INDEX_REQUIRED"
    payload = json.loads(gate.index_path().read_text())
    payload["built_at"] = (datetime.now() - timedelta(days=1)).isoformat()
    gate.index_path().write_text(json.dumps(payload))
    assert gate.load_index()[1] == "OK"
    gate.settings["index_max_age_days"] = .5
    assert gate.load_index()[1].startswith("INDEX_STALE")


def test_oversized_experience_or_record_fanout_holds_without_selection(tmp_path):
    from core.knowledge_reuse import HOT_RECORD_BYTES, HOT_RECORDS_PER_TASK
    old = archived_task("RQ-TOO-BIG", intent="wanted")
    gate = make_gate(tmp_path, FakePool([old]), mode="canary", canary_task="RQ-NEXT")
    target = subject(task_id="RQ-NEXT", intent="wanted")
    artifact = tmp_path / "pattern" / "EXP-RQ-TOO-BIG.json"
    original = artifact.read_bytes()
    artifact.write_bytes(original + b" " * HOT_RECORD_BYTES)
    report = gate.plan(target)
    assert report["selected"] == []
    assert report["reason"] == "COLD_FUSION_REQUIRED"
    assert report["skipped"][0]["reason"] == "COLD_RECORD_TOO_LARGE"
    artifact.write_bytes(original)
    index = json.loads(gate.index_path().read_text())
    index["by_task"][old.task_id]["patterns"] *= HOT_RECORDS_PER_TASK + 1
    gate.index_path().write_text(json.dumps(index))
    report = gate.plan(target)
    assert report["selected"] == []
    assert report["reason"] == "COLD_FUSION_REQUIRED"
    assert report["skipped"][0]["reason"] == "COLD_RECORD_FANOUT"


def test_bounded_delivery_verification_uses_content_hash(tmp_path):
    import hashlib
    from core.delivery_execution import verify_delivery, REASON_BUDGET
    task = SimpleNamespace(outputs={"delivery":{"required_path":"receipt.json",
                                               "success_metric":"schema_valid_json"}})
    data = b'{"ok":true}'
    (tmp_path / "receipt.json").write_bytes(data)
    good = verify_delivery(task, tmp_path, max_bytes=len(data))
    assert good["satisfied"] and good["content_sha256"] == hashlib.sha256(data).hexdigest()
    bad = verify_delivery(task, tmp_path, max_bytes=len(data)-1)
    assert not bad["satisfied"] and bad["reason"] == REASON_BUDGET
    assert verify_delivery(task, tmp_path)["satisfied"]


def test_idle_compilation_requires_opt_in_and_existing_write_lock(tmp_path):
    from ace_daemon import AceDaemon
    root = tmp_path
    daemon = AceDaemon(root, {"runtime":{"knowledge_reuse":{"enabled":True,
                                          "idle_compile_enabled":True}},
                              "data":{"memory_cache_dir":"06_RUNTIME/ace/data/memory"}})
    gate = daemon.knowledge_reuse
    assert daemon._refresh_knowledge_index_if_idle(dry_run=True)["status"] == "DISABLED"
    assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "WRITE_LOCK_REQUIRED"
    assert not gate.index_path().exists()
    assert daemon._acquire_workspace_write_lock()
    try:
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COMPILED"
        assert gate.load_index()[0]["identity_postings_protocol"] == POSTINGS_PROTOCOL
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COOLDOWN"
        original = gate.index_path().read_bytes()
        (gate.index_path().parent / "index.json").write_text("invalid source")
        # Changed source may trigger one early attempt. Corruption does not
        # publish a new derived index or retry the same bad revision each turn.
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COLD_COMPILE_FAILED"
        assert gate.index_path().read_bytes() == original
        assert daemon._refresh_knowledge_index_if_idle(dry_run=False)["status"] == "COOLDOWN"
    finally:
        daemon._release_workspace_write_lock()


def test_pointer_projection_has_a_real_utf8_byte_budget(tmp_path):
    import shutil
    from core.knowledge_reuse import HOT_POINTER_BYTES
    tasks = [archived_task("RQ-A", source_file="file"), archived_task("RQ-B", obs="obs"),
             archived_task("RQ-C", intent="intent")]
    gate = make_gate(tmp_path, FakePool(tasks), mode="canary", canary_task="RQ-NEXT")
    index = json.loads(gate.index_path().read_text())
    directory = tmp_path / ("长" * 60)
    directory.mkdir()
    for task in tasks:
        path = directory / f"EXP-{task.task_id}.json"
        shutil.copyfile(tmp_path / "pattern" / path.name, path)
        index["by_task"][task.task_id]["patterns"] = [path.relative_to(tmp_path).as_posix()]
    gate.index_path().write_text(json.dumps(index))
    plan = gate.plan(subject(task_id="RQ-NEXT",source_file="file",obs="obs",intent="intent"))
    assert plan["pointer_bytes"] > HOT_POINTER_BYTES
    assert plan["reason"] == "COLD_FUSION_REQUIRED"
    assert not plan["selected"] and not plan["would_write"]
