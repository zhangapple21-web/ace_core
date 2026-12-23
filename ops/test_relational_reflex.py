"""Synthetic local owner feedback must change behaviour before expression."""
import shutil

from core.companion.companion import AceCompanion
from core.memory_gateway import MemoryGateway
from core.personal_adapter import idle_chatter_allowed
from ops.test_memory_index_recovery import _index
from ops.test_personal_adapter import A, B, add, view


def companion(gateway, owner=A):
    pet = AceCompanion(enable_subscriber=False)
    pet.idle_chatter_policy = lambda: idle_chatter_allowed(
        gateway, owner_scope=owner, area="global", now_epoch=50)
    generated = []
    delivered = []
    pet.dialogue.generate = lambda event, metadata, mood: generated.append(event) or "synthetic"
    pet._safe_say = lambda text, mood, status: delivered.append(text)
    # A GUI is not required to exercise the real event entry point.
    pet.desktop_pet = type("FakeDesktop", (), {
        "say": lambda self, text, mood, status: delivered.append(text),
        "after": lambda self, ms, callback: None,
    })()
    return pet, generated, delivered


def test_feedback_changes_second_event_and_survives_cold_copy(tmp_path):
    first = tmp_path / "first"
    gateway = MemoryGateway(_index(first))
    permitted = add(gateway, slot="idle_chatter", value="allow", ref="explicit-opt-in")
    add(gateway, owner=B, slot="idle_chatter", value="allow", ref="other-opt-in")
    pet, generated, delivered = companion(gateway)
    pet.emit_event("idle:quiet")
    assert generated == ["idle:quiet"] and delivered == ["synthetic"]
    add(gateway, slot="idle_chatter", value="quiet", ref="owner-request-quiet",
        supersedes=[permitted])
    # Force the existing timer open so time rather than feedback cannot
    # explain the change.  The same event is no longer even generated.
    pet.freq_controller._last_output_time -= pet.freq_controller.idle_interval
    pet.emit_event("idle:quiet")
    assert generated == ["idle:quiet"] and delivered == ["synthetic"]
    copy = tmp_path / "cold"
    shutil.copytree(first, copy)
    cold = MemoryGateway(_index(copy))
    before = cold.index_file.read_bytes()
    p, g, d = companion(cold, A)
    p.emit_event("idle:quiet")
    p._greet()
    p.mood_engine.tick = lambda: type("State", (), {"mood":"tired"})()
    p._idle_check()
    assert g == [] and d == []
    p.emit_event("error")
    assert g == ["error"] and d == ["synthetic"]
    assert cold.index_file.read_bytes() == before
    q, g2, d2 = companion(cold, B)
    q.emit_event("idle:quiet")
    assert g2 == ["idle:quiet"] and d2 == ["synthetic"]


def test_unknown_pending_conflict_and_broken_projection_do_not_chat(tmp_path):
    gateway = MemoryGateway(_index(tmp_path))
    p, g, d = companion(gateway)
    p.emit_event("idle:quiet")
    p._greet()
    assert g == [] and d == []
    add(gateway, slot="idle_chatter", value="allow", op="PENDING",
        source="AUTHORIZED_PROJECT_CONTEXT", ref="not-confirmed")
    p.emit_event("idle:quiet")
    assert g == []
    add(gateway, slot="idle_chatter", value="allow", ref="conflict-one")
    add(gateway, slot="idle_chatter", value="quiet", ref="conflict-two")
    p.emit_event("idle:quiet")
    assert g == []
    p.idle_chatter_policy = lambda: "allow"
    p.emit_event("idle:quiet")
    assert g == []
    def unavailable():
        raise ValueError("synthetic unavailable state")
    p.idle_chatter_policy = unavailable
    p.emit_event("idle:quiet")
    assert g == []
    p.emit_event("error")
    assert g == ["error"]

def test_optional_policy_is_opt_in_and_does_not_block_normal_status():
    p = AceCompanion(enable_subscriber=False, idle_chatter_policy=lambda: False)
    generated = []
    p.dialogue.generate = lambda event, metadata, mood: generated.append(event) or "synthetic"
    p.emit_event("loop:writeback")
    assert generated == ["loop:writeback"]
    legacy = AceCompanion(enable_subscriber=False)
    legacy.dialogue.generate = lambda event, metadata, mood: generated.append(event) or "synthetic"
    legacy.emit_event("idle:quiet")
    assert generated == ["loop:writeback", "idle:quiet"]


def test_temporary_feedback_expires_without_erasing_long_term_preference(tmp_path):
    from core.personal_adapter import (
        idle_chatter_allowed, prepare_idle_chatter_cooldown, PersonalAdapterError,
    )
    import pytest
    first = tmp_path / "original"
    gateway = MemoryGateway(_index(first))
    allow = add(gateway, slot="idle_chatter", value="allow", ref="long-term")
    args = prepare_idle_chatter_cooldown(owner_scope=A, area="global",
                                         now_epoch=100, until_epoch=200,
                                         source_ref="explicit-today-quiet")
    gateway.add(**args)
    copy = tmp_path / "cold"
    shutil.copytree(first, copy)
    cold = MemoryGateway(_index(copy))
    assert not idle_chatter_allowed(cold, owner_scope=A, area="global", now_epoch=199)
    assert idle_chatter_allowed(cold, owner_scope=A, area="global", now_epoch=200)
    assert view(cold, now=200)["source_record_ids"]["idle_chatter"] == [allow]
    clock = [199]
    pet, generated, delivered = companion(cold, A)
    pet.idle_chatter_policy = lambda: idle_chatter_allowed(
        cold, owner_scope=A, area="global", now_epoch=clock[0])
    pet.emit_event("idle:quiet")
    assert generated == []
    clock[0] = 200
    pet.emit_event("idle:quiet")
    assert generated == ["idle:quiet"] and delivered == ["synthetic"]
    with pytest.raises(PersonalAdapterError):
        prepare_idle_chatter_cooldown(owner_scope=A, area="global",
                                      now_epoch=100, until_epoch=100,
                                      source_ref="invalid")
    with pytest.raises(PersonalAdapterError):
        prepare_idle_chatter_cooldown(owner_scope=A, area="global",
                                      now_epoch=100, until_epoch=100+27*3600,
                                      source_ref="too-long")
