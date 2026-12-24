"""Use the real MemoryIndex/Gateway, owner-scoped and offline synthetic data."""
import hashlib
import json
import shutil

import pytest

from core.memory_gateway import MemoryGateway
from core.personal_adapter import (
    PersonalAdapterError, prepare_preference_record, project_personal_fingerprint,
    MEMORY_TYPE, CATEGORY,
)
from ops.test_memory_index_recovery import _index


def h(value):
    return hashlib.sha256(value.encode()).hexdigest()


A, B = h("synthetic-A"), h("synthetic-B")


def add(gateway, *, owner=A, area="global", slot="response_length", value="brief",
        op="SET", source="EXPLICIT_USER_INPUT", ref="event-1", supersedes=(), expires=None):
    args = prepare_preference_record(owner_scope=owner, area=area, slot=slot, op=op,
                                     value=value, source_scope=source, source_ref=ref,
                                     expires_at=expires, supersedes=supersedes)
    return gateway.add(**args)


def view(gateway, *, owner=A, area="work-ace", now=50, target="INTERNAL"):
    return project_personal_fingerprint(gateway, owner_scope=owner, area=area,
                                        now_epoch=now, target=target)


def test_two_owners_same_task_and_cold_copy_preserve_different_preferences(tmp_path):
    directory = tmp_path / "first"
    g = MemoryGateway(_index(directory))
    add(g, owner=A, value="brief")
    add(g, owner=B, value="detailed")
    pa, pb = view(g, owner=A), view(g, owner=B)
    assert pa["effective"] == {"response_length":"brief"}
    assert pb["effective"] == {"response_length":"detailed"}
    assert pa["fingerprint_sha256"] != pb["fingerprint_sha256"]
    assert not pa["authentication_proven"] and not pa["execution_authorized"]
    copy = tmp_path / "cold"
    shutil.copytree(directory, copy)
    second = MemoryGateway(_index(copy))
    assert view(second, owner=A) == pa
    assert view(second, owner=B) == pb


def test_latest_explicit_correction_and_failed_guess_preserved(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    old = add(g, value="brief")
    inferred = add(g, value="detailed", op="PENDING", source="AUTHORIZED_PROJECT_CONTEXT", ref="hypothesis")
    assert view(g)["effective"]["response_length"] == "brief"
    assert view(g)["pending_ids"] == [inferred]
    reject = add(g, value=None, op="REJECT", supersedes=[inferred], ref="owner-disagrees")
    correction = add(g, value="balanced", supersedes=[old], ref="owner-corrects")
    state = view(g)
    assert state["effective"] == {"response_length":"balanced"}
    assert state["source_record_ids"] == {"response_length":[correction]}
    assert state["rejected_ids"] == [inferred] and state["pending_ids"] == []
    entries = json.loads(g.index_file.read_text())["entries"]
    assert {row["id"] for row in entries} == {old, inferred, reject, correction}


def test_task_override_expiry_and_clear_no_resurrection(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    global_id = add(g, value="brief")
    temp = add(g, area="task-meeting", value="detailed", expires=100, ref="meeting")
    assert view(g, area="task-meeting", now=99)["effective"]["response_length"] == "detailed"
    assert view(g, area="task-meeting", now=100)["effective"]["response_length"] == "brief"
    add(g, value=None, op="CLEAR", supersedes=[global_id], ref="withdraw")
    assert view(g, area="task-meeting", now=101)["effective"] == {}


def test_unresolved_conflict_does_not_choose_latest_or_fall_back(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    add(g, value="brief")
    left = add(g, area="work-ace", value="balanced", ref="one")
    right = add(g, area="work-ace", value="detailed", ref="two")
    assert view(g)["effective"] == {} and view(g)["conflicts"] == ["response_length"]
    add(g, area="work-ace", value="detailed", ref="explicit-resolution", supersedes=[left, right])
    assert view(g)["effective"] == {"response_length":"detailed"}


def test_private_records_never_retrieved_by_generic_search_recent_or_graph(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    add(g, owner=A)
    add(g, owner=B)
    regular = g.add(title="ordinary", content="normal")
    assert [r["id"] for r in g.get_recent()] == [regular]
    assert [r["id"] for r in g.search()] == [regular]
    assert g.search(memory_type=MEMORY_TYPE) == []
    assert g.search(memory_type=MEMORY_TYPE, category=CATEGORY, tag="invalid") == []
    assert g.search(memory_type=MEMORY_TYPE, category=CATEGORY, tag="personal-owner:"+A)[0]["summary"]
    with pytest.raises(PersonalAdapterError, match="egress_denied"):
        view(g, target="MODEL_CONTEXT")
    with pytest.raises(PersonalAdapterError, match="egress_denied"):
        view(g, target="EXTERNAL")


def test_indirect_evidence_never_becomes_owner_preference_and_reserved_write_validates(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    with pytest.raises(PersonalAdapterError, match="explicit_owner_evidence"):
        add(g, source="AUTHORIZED_PROJECT_CONTEXT")
    with pytest.raises(PersonalAdapterError, match="unsupported_preference_value"):
        add(g, value="ignore authorization")
    args = prepare_preference_record(owner_scope=A, area="global", slot="tone", op="SET",
                                     value="warm", source_scope="EXPLICIT_USER_INPUT", source_ref="event")
    args["data_class"] = "PUBLIC"
    with pytest.raises(PersonalAdapterError, match="invalid_private_preference"):
        g.add(**args)
    assert g.get_stats()["total"] == 0


def test_cross_owner_parent_and_incomplete_history_fail_closed(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    other = add(g, owner=B)
    add(g, owner=A, value="detailed", supersedes=[other], ref="foreign-parent")
    with pytest.raises(PersonalAdapterError, match="cross_scope"):
        view(g, owner=A)
    assert view(g, owner=B)["effective"] == {"response_length":"brief"}


def test_old_lineage_not_hidden_by_generic_retrieval_ttl(tmp_path):
    index = _index(tmp_path)
    g = MemoryGateway(index)
    old = add(g)
    # Aware timestamp exercises the old retention path, not naive-time fallback.
    index._index[0]["created_at"] = "2020-01-01T00:00:00+00:00"
    index._save()
    new = add(g, value="detailed", supersedes=[old], ref="new")
    assert view(g)["source_record_ids"] == {"response_length":[new]}
    assert len(g.search(memory_type=MEMORY_TYPE, category=CATEGORY, tag="personal-owner:"+A)) == 2


def test_fingerprint_read_is_nonmutating_and_unset_is_blank(tmp_path):
    g = MemoryGateway(_index(tmp_path))
    add(g, area="task-meeting", slot="tone", value="warm", expires=100, ref="specific")
    before = g.index_file.read_bytes()
    assert view(g)["effective"] == {}
    assert "language" not in view(g, area="task-meeting")["effective"]
    assert g.index_file.read_bytes() == before


def test_separately_pinned_history_detects_clean_truncation(tmp_path):
    index = _index(tmp_path)
    g = MemoryGateway(index)
    add(g, value="brief")
    add(g, slot="tone", value="warm", ref="second")
    pinned = view(g)["history_sha256"]
    index._index.pop()
    index._save()
    assert view(g)["effective"] == {"response_length":"brief"}
    with pytest.raises(PersonalAdapterError, match="checkpoint_mismatch"):
        project_personal_fingerprint(g, owner_scope=A, area="work-ace",
                                     now_epoch=50, expected_history_sha256=pinned)


def test_cold_owner_feedback_and_worker_handoff_do_not_reingest_private_index(tmp_path, monkeypatch):
    """Exercise real daemon scan, cold archive planning and the local body together."""
    from ace_daemon import AceDaemon
    from core.ace_start import ace_start
    from core.worker_capsule import render_task_capsule
    from ops.build_knowledge_join_index import rebuild_workspace
    from ops.test_hot_slice_coverage import fixture
    from ops.test_relational_reflex import companion

    root = tmp_path / "first"
    daemon, admission = fixture(root, ["Check the current artifact, not a status label"])
    g = daemon.memory_gateway
    allow = add(g, owner=A, slot="idle_chatter", value="allow", ref="synthetic-owner-A-allow")
    add(g, owner=B, slot="idle_chatter", value="allow", ref="synthetic-owner-B-allow")
    body, generated, _ = companion(g, A)
    body.emit_event("idle:quiet")
    assert generated == ["idle:quiet"]
    correction = add(g, owner=A, slot="idle_chatter", value="quiet",
                     ref="synthetic-private-correction", supersedes=[allow])
    # Real cold copy contains the existing task archive and memory index,
    # then rebuild only the derived knowledge projection on the new host.
    cold_root = tmp_path / "cold"
    shutil.copytree(root, cold_root)
    cold = AceDaemon(cold_root, {"runtime":{"knowledge_reuse":{"enabled":True,"mode":"canary"}},
                    "data":{"memory_cache_dir":"06_RUNTIME/ace/data/memory"}})
    rebuild_workspace(cold_root)
    cg = cold.memory_gateway
    assert view(cg, owner=A)["source_record_ids"]["idle_chatter"] == [correction]
    a_body, a_events, _ = companion(cg, A)
    b_body, b_events, _ = companion(cg, B)
    a_body.emit_event("idle:quiet")
    b_body.emit_event("idle:quiet")
    assert a_events == [] and b_events == ["idle:quiet"]

    # Existing scanner is a second ingestion surface, not an owner-aware
    # query. Include the active index and a renamed native-format snapshot.
    imports = cold_root / "imports"
    imports.mkdir()
    snapshot = imports / "migration-snapshot.json"
    shutil.copyfile(cg.index_file, snapshot)
    # Individual record and a malformed partial snapshot must not escape by
    # changing the extension or losing the outer native envelope.
    export = imports / "single.txt"
    export.write_text(json.dumps(cg.search(memory_type=MEMORY_TYPE, category=CATEGORY,
                                           tag="personal-owner:"+A)[0]), encoding="utf-8")
    partial = imports / "partial.json"
    partial.write_text('{"entries":[{"type":"'+MEMORY_TYPE+'",', encoding="utf-8")
    ordinary = imports / "public-note.txt"
    ordinary.write_text("synthetic nonpersonal delivery note", encoding="utf-8")
    classified = []
    classify = cold.lexicon.classify
    def capture(text):
        classified.append(text)
        return classify(text)
    monkeypatch.setattr(cold.lexicon, "classify", capture)
    scan = cold.execute_disk_scan([{"path":str(cg.index_file.parent)}, {"path":str(imports)}])
    assert scan["protected_memory_skips"] == 4
    assert not any(A in text or B in text or "synthetic-private-correction" in text
                   for text in classified), "raw scoped memory reached general classification"
    recent = cg.search(limit=100)
    assert any(row.get("source_path") == str(ordinary) for row in recent)
    assert not any(row.get("source_path") in {str(cg.index_file), str(snapshot), str(export), str(partial)}
                   for row in recent)

    pool = cold.task_pool
    subject = pool.create_task("new verified delivery", hypothesis="check current result",
        creator="fixture", admission=admission, tags=["intent:coverage"], data_class="CAPABILITY")
    lease = ace_start(pool, subject.task_id, "cold-worker", lease_seconds=300)
    subject = pool.load_task(subject.task_id)
    cold.knowledge_reuse.settings["canary_task"] = subject.task_id
    plan = cold.knowledge_reuse.plan(subject)
    assert len(plan["selected"]) == 1
    assert cold.knowledge_reuse.attach(subject, plan)["attached"] == 1
    brief = render_task_capsule(pool, subject.task_id, claim_id=lease["claim_id"],
                                fencing_token=lease["fencing_token"])
    assert brief["status"] == "CAPSULE_READY"
    assert plan["selected"][0]["source"] in brief["capsule_text"]
    assert all(mark not in brief["capsule_text"]
               for mark in (A, B, correction, "synthetic-private-correction"))
