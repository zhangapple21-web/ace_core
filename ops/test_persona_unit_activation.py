"""Addressed advisory role slices through the existing leased WorkerCapsule."""
import pytest

from core import persona_matrix_router as matrix
from core.observation_to_task import persona_hint_for
from core.ace_start import ace_start
from core.worker_capsule import render_task_capsule, submit_task_capsule_result
from ops.test_support import FixtureTaskPool
from ops.test_worker_capsule import ADMISSION


def _hint():
    hint = persona_hint_for("总结讨论，写成备忘录")
    assert hint["persona"] == "scholar"
    assert hint["unit_address"].startswith("ace:persona:")
    return hint


def _start(tmp_path, hint):
    pool = FixtureTaskPool(str(tmp_path / "pool"))
    task = pool.create_task("总结讨论，写成备忘录", hypothesis="synthetic",
                            tags=["persona:scholar", "capability:knowledge_distill"],
                            admission=dict(ADMISSION), outputs={"persona_hint": hint})
    started = ace_start(pool, task.task_id, "fixture-worker", lease_seconds=300)
    assert started["status"] == "STARTED"
    return pool, task.task_id, {"claim_id": started["claim_id"],
                                "fencing_token": started["fencing_token"]}


def test_role_address_and_expression_are_separate():
    hint = _hint()
    plain = matrix.project_persona_unit(hint, expected_capability="knowledge_distill",
                                        expression_mode="raw")
    styled = matrix.project_persona_unit(hint, expected_capability="knowledge_distill",
                                         expression_mode="role_default")
    assert plain["status"] == styled["status"] == "RESOLVED_ADVISORY"
    assert plain["role"] == styled["role"]
    assert plain["expression"] != styled["expression"]
    assert plain["expression"]["label"] is None
    assert plain["execution_authorized"] is False
    assert "triggers" not in str(plain) and "工程师人格" not in str(plain)


@pytest.mark.parametrize("field,value", [
    ("unit_address", "ace:persona:foreign"),
    ("unit_sha256", "0"*64),
    ("capability", "code_exec"),
    ("route_sha256", "1"*64),
    ("persona", "unknown"),
])
def test_unknown_stale_or_mismatched_unit_is_not_loaded(field, value):
    hint = _hint()
    hint[field] = value
    result = matrix.project_persona_unit(hint, expected_capability="knowledge_distill")
    assert result["status"] == "HOLD"
    assert "role" not in result


def test_role_content_update_keeps_address_but_changes_revision(monkeypatch):
    before = _hint()
    monkeypatch.setitem(matrix.PERSONA_DEFS["scholar"], "duties", ["fixture replacement"])
    after = _hint()
    assert before["unit_address"] == after["unit_address"]
    assert before["unit_sha256"] != after["unit_sha256"]
    assert matrix.project_persona_unit(before, expected_capability="knowledge_distill")["status"] == "HOLD"


def test_semantic_arbiter_not_overwritten(monkeypatch):
    monkeypatch.setattr(matrix, "semantic_route", lambda _: {"selected": "underworld_judge"})
    hint = persona_hint_for("总结讨论")
    assert hint["persona"] == "underworld_judge"


def test_lease_and_pinned_advisory_projection_through_real_capsule(tmp_path):
    pool, task_id, credentials = _start(tmp_path, _hint())
    path = pool._find_task_file(task_id)
    before = path.read_bytes()
    refused = render_task_capsule(pool, task_id, **{**credentials, "fencing_token": 0})
    assert refused["status"] == "REFUSED" and "persona_activation" not in refused
    first = render_task_capsule(pool, task_id, **credentials)
    second = render_task_capsule(pool, task_id, **credentials)
    assert first["status"] == "CAPSULE_READY"
    assert first["persona_activation"]["status"] == "RESOLVED_ADVISORY"
    assert first["capsule_hash"] == second["capsule_hash"]
    assert "knowledge_distill" in first["capsule_text"]
    assert "总结、结构化、笔记、协议梳理" in first["capsule_text"]
    assert "工程师人格" not in first["capsule_text"]
    assert path.read_bytes() == before
    # A wrong/absent activation capsule cannot be used as a hand-back receipt.
    rejected = submit_task_capsule_result(pool, task_id, **credentials, actor="fixture-worker",
                                          payload={"summary": "synthetic result"},
                                          seen_capsule_hash="0"*64)
    assert rejected["status"] == "REFUSED"
    assert path.read_bytes() == before
    result = submit_task_capsule_result(pool, task_id, **credentials, actor="fixture-worker",
                                       payload={"summary": "synthetic result"},
                                       seen_capsule_hash=first["capsule_hash"])
    assert result["status"] == "SUBMITTED"


def test_legacy_hint_is_not_silently_upgraded(tmp_path):
    hint = {"persona": "scholar", "capability": "knowledge_distill", "method": "semantic"}
    pool, task_id, credentials = _start(tmp_path, hint)
    result = render_task_capsule(pool, task_id, **credentials)
    assert result["status"] == "CAPSULE_READY"
    assert result["persona_activation"]["status"] == "UNPINNED_LEGACY"
    assert "== PERSONA UNIT" not in result["capsule_text"]


def test_tampered_hint_does_not_activate(tmp_path):
    hint = _hint()
    hint["unit_sha256"] = "bad"
    pool, task_id, credentials = _start(tmp_path, hint)
    result = render_task_capsule(pool, task_id, **credentials)
    assert result["status"] == "CAPSULE_READY"
    assert result["persona_activation"]["status"] == "HOLD"
    assert "== PERSONA UNIT" not in result["capsule_text"]



def test_expression_change_does_not_change_route_or_role(monkeypatch):
    before = _hint()
    monkeypatch.setitem(matrix.PERSONA_DEFS["scholar"], "name", "fixture display label")
    after = _hint()
    assert before["unit_address"] == after["unit_address"]
    assert before["unit_sha256"] == after["unit_sha256"]
    assert before["route_sha256"] == after["route_sha256"]
    assert before["expression_sha256"] != after["expression_sha256"]
    assert matrix.project_persona_unit(before, expected_capability="knowledge_distill",
                                       expression_mode="raw")["status"] == "RESOLVED_ADVISORY"
    assert matrix.project_persona_unit(before, expected_capability="knowledge_distill",
                                       expression_mode="role_default")["status"] == "HOLD"


def test_role_scope_mismatch_refuses_loading():
    result = matrix.project_persona_unit(_hint(), expected_capability="code_exec")
    assert result["status"] == "HOLD" and "role" not in result


def test_budget_never_displaces_core_brief(tmp_path):
    pool, task_id, credentials = _start(tmp_path, _hint())
    full = render_task_capsule(pool, task_id, **credentials)
    small = render_task_capsule(pool, task_id, **credentials, char_budget=full["char_count"] - 1)
    assert small["persona_activation"]["status"] == "HOLD"
    assert small["persona_activation"]["reason"] == "persona_capsule_budget"
    assert "RETURN PROTOCOL" in small["capsule_text"]
    assert "任务" in small["capsule_text"]
    assert "== PERSONA UNIT" not in small["capsule_text"]


def test_pin_change_after_render_blocks_old_receipt(monkeypatch, tmp_path):
    pool, task_id, credentials = _start(tmp_path, _hint())
    first = render_task_capsule(pool, task_id, **credentials)
    before = pool._find_task_file(task_id).read_bytes()
    monkeypatch.setitem(matrix.PERSONA_DEFS["scholar"], "duties", ["changed in fixture"])
    current = render_task_capsule(pool, task_id, **credentials)
    assert current["persona_activation"]["status"] == "HOLD"
    assert current["capsule_hash"] != first["capsule_hash"]
    result = submit_task_capsule_result(pool, task_id, **credentials, actor="fixture-worker",
                                        payload={"summary": "synthetic result"},
                                        seen_capsule_hash=first["capsule_hash"])
    assert result["status"] == "REFUSED"
    assert pool._find_task_file(task_id).read_bytes() == before


def test_observed_keyword_fallback_erased_semantic_uncertainty_before_fix():
    text = "客户报错"
    assert matrix.semantic_route(text)["selected"] == "underworld_judge"
    assert matrix.route(text)["selected"] == "engineer"
    assert persona_hint_for(text)["persona"] == "underworld_judge"


def test_cold_copy_keeps_unit_address_but_not_host_specific_capsule(tmp_path):
    import shutil
    pool, task_id, credentials = _start(tmp_path, _hint())
    first = render_task_capsule(pool, task_id, **credentials)
    shutil.copytree(tmp_path / "pool", tmp_path / "cold_copy")
    recovered = FixtureTaskPool(str(tmp_path / "cold_copy"))
    second = render_task_capsule(recovered, task_id, **credentials)
    assert first["persona_activation"] == second["persona_activation"]
    assert first["capsule_hash"] != second["capsule_hash"]


def test_compact_activation_digest_binds_valid_new_route_revision(monkeypatch, tmp_path):
    """A new valid route pin must not make an old rendered brief reusable."""
    pool, task_id, credentials = _start(tmp_path, _hint())
    old = render_task_capsule(pool, task_id, **credentials)
    monkeypatch.setitem(matrix.SEMANTIC_PROTOTYPES["scholar"], "weight", 1.01)
    task = pool.load_task(task_id)
    task.outputs["persona_hint"] = _hint()
    assert pool.update_task(task)
    new = render_task_capsule(pool, task_id, **credentials)
    assert old["persona_activation"]["status"] == new["persona_activation"]["status"] == "RESOLVED_ADVISORY"
    assert old["persona_activation"]["unit_address"] == new["persona_activation"]["unit_address"]
    assert old["persona_activation"]["route_sha256"] != new["persona_activation"]["route_sha256"]
    assert old["capsule_hash"] != new["capsule_hash"]
    for brief in (old, new):
        assert "activation_revision=" in brief["capsule_text"]
    before = pool._find_task_file(task_id).read_bytes()
    result = submit_task_capsule_result(pool, task_id, **credentials, actor="fixture-worker",
                                        payload={"summary": "synthetic"}, seen_capsule_hash=old["capsule_hash"])
    assert result["status"] == "REFUSED"
    assert pool._find_task_file(task_id).read_bytes() == before


def test_ablate_role_version_binding_on_real_return_after_definition_change(tmp_path, monkeypatch):
    """Both arms see the same role change; only pinned handoff detects stale work.

    Legacy hint compatibility is intentional, not proof of a permission bypass.
    Compare the actual return consumer, independently of any model's prose.
    """
    pinned = _hint()
    legacy = {key: pinned[key] for key in ("persona", "capability", "method")}
    old_pool, old_id, old_creds = _start(tmp_path / "legacy", legacy)
    new_pool, new_id, new_creds = _start(tmp_path / "pinned", pinned)
    old_brief = render_task_capsule(old_pool, old_id, **old_creds)
    new_brief = render_task_capsule(new_pool, new_id, **new_creds)
    assert old_brief["status"] == new_brief["status"] == "CAPSULE_READY"
    assert old_brief["persona_activation"]["status"] == "UNPINNED_LEGACY"
    assert new_brief["persona_activation"]["status"] == "RESOLVED_ADVISORY"
    # Both retain the same return protocol and task rules. Only pinned carries
    # the narrow duties and a version digest, not the full persona matrix.
    for section in ("RETURN PROTOCOL", "FORBIDDEN", "STOP"):
        assert "== " + section in old_brief["capsule_text"]
        assert "== " + section in new_brief["capsule_text"]
    assert new_brief["char_count"] <= new_brief["char_budget"]
    assert new_brief["persona_activation"]["execution_authorized"] is False
    monkeypatch.setitem(matrix.PERSONA_DEFS["scholar"], "duties", ["Revised fixture duties"])
    new_before = new_pool._find_task_file(new_id).read_bytes()
    payload = {"summary": "Synthetic handoff result"}
    legacy_return = submit_task_capsule_result(old_pool, old_id, **old_creds,
        actor="fixture-worker", payload=payload, seen_capsule_hash=old_brief["capsule_hash"])
    pinned_return = submit_task_capsule_result(new_pool, new_id, **new_creds,
        actor="fixture-worker", payload=payload, seen_capsule_hash=new_brief["capsule_hash"])
    assert legacy_return["status"] == "SUBMITTED"
    assert pinned_return["status"] == "REFUSED"
    assert new_pool._find_task_file(new_id).read_bytes() == new_before
    latest = render_task_capsule(new_pool, new_id, **new_creds)
    assert latest["persona_activation"]["status"] == "HOLD"
    # No role is guessed/reloaded on changed definitions; the task itself
    # can still proceed with the current valid, role-free brief.
    assert latest["status"] == "CAPSULE_READY"
    resumed = submit_task_capsule_result(new_pool, new_id, **new_creds,
        actor="fixture-worker", payload=payload, seen_capsule_hash=latest["capsule_hash"])
    assert resumed["status"] == "SUBMITTED"
