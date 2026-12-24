import json
from datetime import datetime as RealDateTime
from types import SimpleNamespace

import core.experience_deposition as deposition_module
from core.experience_deposition import ExperienceDeposition


class FrozenDateTime:
    @classmethod
    def now(cls):
        return RealDateTime(2026, 8, 25, 9, 4, 41)


def task(task_id, hypothesis="durable conclusion", decision="experience"):
    return SimpleNamespace(
        task_id=task_id,
        guardian_decision=decision,
        hypothesis=hypothesis,
        title=f"Task {task_id}",
        evidence=[{"source": "runtime:test", "content": "measured evidence"}],
        tags=["test"],
    )


def test_two_tasks_deposited_in_the_same_second_never_overwrite(monkeypatch, tmp_path):
    monkeypatch.setattr(deposition_module, "datetime", FrozenDateTime)
    deposition = ExperienceDeposition(str(tmp_path))

    first = deposition.deposit_from_task(task("RQ-001"))
    second = deposition.deposit_from_task(task("RQ-002"))

    assert first.experience_id != second.experience_id
    files = sorted((tmp_path / "pattern").glob("EXP-*.json"))
    assert len(files) == 2
    assert {
        json.loads(path.read_text(encoding="utf-8"))["source_task_id"]
        for path in files
    } == {"RQ-001", "RQ-002"}


def test_replaying_the_same_task_and_type_is_idempotent(monkeypatch, tmp_path):
    monkeypatch.setattr(deposition_module, "datetime", FrozenDateTime)
    deposition = ExperienceDeposition(str(tmp_path))

    first = deposition.deposit(task("RQ-replay", hypothesis="original"), "pattern")
    replay = deposition.deposit(task("RQ-replay", hypothesis="changed replay"), "pattern")

    assert replay.experience_id == first.experience_id
    files = list((tmp_path / "pattern").glob("EXP-*.json"))
    assert len(files) == 1
    persisted = json.loads(files[0].read_text(encoding="utf-8"))
    assert persisted["conclusion"] == "original"
    assert persisted["source_task_id"] == "RQ-replay"


def test_same_task_may_have_one_record_per_distinct_experience_type(tmp_path):
    deposition = ExperienceDeposition(str(tmp_path))
    source = task("RQ-multi")

    pattern = deposition.deposit(source, "pattern")
    lesson = deposition.deposit(source, "lesson")

    assert pattern.experience_id != lesson.experience_id
    assert len(list((tmp_path / "pattern").glob("EXP-*.json"))) == 1
    assert len(list((tmp_path / "lesson").glob("EXP-*.json"))) == 1


def test_legacy_record_is_reused_instead_of_duplicated(tmp_path):
    deposition = ExperienceDeposition(str(tmp_path))
    legacy_id = "EXP-20260825090441"
    legacy_path = tmp_path / "pattern" / f"{legacy_id}.json"
    legacy = {
        "experience_id": legacy_id,
        "source_task_id": "RQ-legacy",
        "experience_type": "pattern",
        "conclusion": "legacy conclusion",
        "evidence": [],
        "constraints_updated": [],
        "related_concepts": [],
        "tags": ["legacy"],
        "created_at": "2026-08-25T09:04:41",
        "reference_count": 0,
        "last_used_at": "2026-08-25T09:04:41",
    }
    legacy_path.write_text(json.dumps(legacy), encoding="utf-8")
    deposition._save_index({
        legacy_id: {
            "path": str(legacy_path),
            "type": "pattern",
            "conclusion": "legacy conclusion",
            "source_task": "RQ-legacy",
        }
    })

    replay = deposition.deposit(task("RQ-legacy", hypothesis="new"), "pattern")

    assert replay.experience_id == legacy_id
    assert replay.conclusion == "legacy conclusion"
    assert len(list((tmp_path / "pattern").glob("EXP-*.json"))) == 1


def test_deterministic_id_is_safe_for_unusual_task_identifiers(tmp_path):
    deposition = ExperienceDeposition(str(tmp_path))
    experience = deposition.deposit(task("RQ:unsafe/path"), "observation")

    path = tmp_path / "observation" / f"{experience.experience_id}.json"
    assert path.exists()
    assert ":" not in experience.experience_id
    assert "/" not in experience.experience_id


def test_persisted_experience_round_trips_through_get_all(tmp_path):
    deposition = ExperienceDeposition(str(tmp_path))
    created = deposition.deposit(task("RQ-roundtrip"), "pattern")

    loaded = deposition.get_all("pattern")

    assert [item.experience_id for item in loaded] == [created.experience_id]
    assert loaded[0].source_task_id == "RQ-roundtrip"


def test_archived_experience_failure_is_counted_and_logged():
    from ace_daemon import AceDaemon, DEPOSITING_LANE

    seen = {}

    class FailingDeposition:
        def deposit_from_task(self, source, lexicon=None, lane=None):
            # Mirror the real signature, and record the lane so the test can
            # say the daemon attributed its deposit rather than assuming it.
            seen["lane"] = lane
            raise RuntimeError("simulated retention failure")

    daemon = AceDaemon.__new__(AceDaemon)
    daemon.experience_deposition = FailingDeposition()
    daemon.lexicon = None
    daemon.state = {}
    result = {
        "experiences_deposited": 0,
        "experience_deposition_failures": 0,
    }

    daemon._deposit_archived_experience(task("RQ-deposition-failure"), result)

    assert result == {
        "experiences_deposited": 0,
        "experience_deposition_failures": 1,
    }
    assert daemon.state["errors"][0]["module"] == "experience_deposition"
    assert daemon.state["errors"][0]["context"] == "RQ-deposition-failure"
    assert daemon.state["errors"][0]["error"] == "simulated retention failure"
    assert seen["lane"] == DEPOSITING_LANE, (
        "the daemon's own deposits must name their window; an anonymous "
        "production record is what left 9 patterns unattributed"
    )



def test_reuse_records_its_actor_and_defaults_unspecified(tmp_path):
    from core.experience_deposition import Experience

    target = tmp_path / "pattern" / "EXP-t1.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    dep = ExperienceDeposition(str(tmp_path))
    exp = Experience(
        experience_id="EXP-t1", source_task_id="RQ-x",
        experience_type="pattern", conclusion="reuse must name its reader",
        evidence=[], tags=["audit"],
        constraints_updated=[], related_concepts=[],
    )
    dep._persist_experience(exp, target)
    found = dep.find_related("reuse", actor="researcher")
    assert [e.experience_id for e in found] == ["EXP-t1"]
    stored = json.loads(target.read_text(encoding="utf-8"))
    assert stored["last_used_by"] == "researcher"
    assert stored["reference_count"] == 1
    # Old records without the field load cleanly.
    del stored["last_used_by"]
    target.write_text(json.dumps(stored), encoding="utf-8")
    reloaded = dep.find_related("reuse")
    assert reloaded[0].last_used_by in {"researcher", "unspecified"}


def test_interrupted_index_write_preserves_prior_experiences(tmp_path, monkeypatch):
    import pytest

    dep = ExperienceDeposition(str(tmp_path))
    first = dep.deposit(task("RQ-first"), "pattern")
    before = dep.index_path.read_bytes()
    original_dump = json.dump

    def interrupted_dump(value, stream, *args, **kwargs):
        if isinstance(value, dict) and first.experience_id in value and len(value) == 2:
            stream.write("{")
            raise OSError("injected interrupted index write")
        return original_dump(value, stream, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(json, "dump", interrupted_dump)
        with pytest.raises(OSError):
            dep.deposit(task("RQ-second"), "pattern")
    assert dep.index_path.read_bytes() == before
    assert not list(tmp_path.glob("index.json.*.tmp"))
    assert len(list((tmp_path / "pattern").glob("EXP-*.json"))) == 2


def test_replay_repairs_unindexed_record_without_rewriting_history(tmp_path, monkeypatch):
    import pytest

    dep = ExperienceDeposition(str(tmp_path))
    first = dep.deposit(task("RQ-older"), "pattern")
    prior_index = dep.index_path.read_bytes()
    with monkeypatch.context() as patch:
        def fail_index(_index):
            raise OSError("injected failure after record commit")
        patch.setattr(dep, "_save_index", fail_index)
        with pytest.raises(OSError):
            dep.deposit(task("RQ-new", hypothesis="original experience"), "pattern")
    new_id = dep._experience_id("RQ-new", "pattern")
    record_path = tmp_path / "pattern" / f"{new_id}.json"
    record_bytes = record_path.read_bytes()
    assert dep.index_path.read_bytes() == prior_index

    reopened = ExperienceDeposition(str(tmp_path))
    replay = reopened.deposit(task("RQ-new", hypothesis="new conflicting claim"), "pattern")
    index = json.loads(reopened.index_path.read_bytes())
    assert set(index) == {first.experience_id, new_id}
    assert replay.experience_id == new_id
    assert replay.conclusion == "original experience"
    assert record_path.read_bytes() == record_bytes
    revision = reopened.index_path.stat().st_mtime_ns
    reopened.deposit(task("RQ-new"), "pattern")
    assert reopened.index_path.stat().st_mtime_ns == revision
