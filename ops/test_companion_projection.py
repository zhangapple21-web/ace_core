"""A body can present read-only ACE records, not invent kernel state."""
from core.companion.companion import AceCompanion
import pytest
from core.event_bus import EventBus
from core.identity import Identity


def test_two_bodies_read_same_bus_without_inventing_stage_or_user_state(tmp_path):
    bus = EventBus(tmp_path / "events", Identity(tmp_path, {"identity": {"core_name": "synthetic-ace"}}))
    pets = [AceCompanion(events_dir=bus.events_dir) for _ in range(2)]
    results = [[], []]
    spoken = []
    for pet, received in zip(pets, results):
        pet.subscriber._scan_existing()
        # Capture the actual presentation input, then exercise the real
        # dialogue generator. Disable only the wall-clock throttle.
        callback = pet.subscriber.callback
        # The subscriber is a real file reader. Capture only its projection.
        # Each iteration binds its own pet to avoid an accidental shared face.
        def capture(event, metadata, *, output=received, call=callback, face=pet):
            call(event, metadata)
            output.append((event, metadata, face.mood_engine.state.mood))
        pet.subscriber.callback = capture
        pet.dialogue.generate = lambda *a: spoken.append(a) or "unexpected"
        pet.freq_controller.can_output = lambda *a, **k: True

    # Registry categories are records, not stage receipts. A negated phrase
    # must never be transformed into an approval or successful writeback.
    ids = [
        bus.emit("OBS", "用户很累？", "假设，未证实"),
        bus.emit("TASK", "实验", "计划验证，尚未执行"),
        bus.emit("RFC", "讨论", "待审"),
        bus.emit("CONST", "验证未通过", "不能写入；等待证据"),
    ]
    before = {p.name: p.read_bytes() for p in bus.events_dir.glob("*.json")}
    expected = {
        "OBS": "bus:observation", "TASK": "bus:task",
        "RFC": "bus:proposal", "CONST": "bus:constraint",
    }
    for pet, received in zip(pets, results):
        pet.subscriber._check_new_events()
        assert len(received) == 4
        for event, meta, mood in received:
            from core.companion.dialogue import DialogueGenerator
            text = DialogueGenerator().generate(event, meta, mood)
            assert event == expected[meta["raw_type"]]
            assert meta["event_id"] in ids
            assert meta["continuity"]["identity"] == "synthetic-ace"
            assert mood == "neutral"
            assert "记录" in text
            assert "通过" not in text and "已写" not in text and "可靠" not in text
        assert pet.mood_engine.state.consecutive_success == 0
        assert pet.mood_engine.state.consecutive_fail == 0
        assert {p.name: p.read_bytes() for p in bus.events_dir.glob("*.json")} == before
        pet.subscriber._check_new_events()
        assert len(received) == 4
    assert spoken == []


def test_expression_preview_does_not_change_runtime_status():
    pytest.importorskip("tkinter")
    from core.companion.desktop_pet import DesktopPet
    face = DesktopPet.__new__(DesktopPet)
    face._current_status = "critic"
    face._current_mood = "neutral"
    events = []
    face.say = lambda text, mood, status: events.append((text, mood, status))
    face.set_status = lambda status, mood: events.append(("set_status", mood, status))
    face._cycle_mood()
    assert events
    assert all(status == "critic" for _, _, status in events)
    assert events[-1][0].startswith("表情预览")

def test_startup_does_not_render_an_unconditional_greeting(monkeypatch):
    pytest.importorskip("tkinter")
    from core.companion import desktop_pet
    created = []
    utterances = []
    class FakeDesktop:
        def __init__(self, **kwargs):
            created.append(kwargs)
        def say(self, *args):
            utterances.append(args)
        def run(self):
            pass
        def after(self, ms, callback):
            pass
    monkeypatch.setattr(desktop_pet, "DesktopPet", FakeDesktop)
    pet = AceCompanion(enable_subscriber=False, idle_chatter_policy=lambda: False)
    pet.start()
    assert created[0]["show_initial_bubble"] is False
    assert utterances == []
