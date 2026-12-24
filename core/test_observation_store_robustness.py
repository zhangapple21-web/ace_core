"""One malformed row must not be able to empty the observation store.

What the store does today
-------------------------
`_load()` builds the whole list inside one try, and any failure - a truncated line, a
row written before a field existed, an encoding hiccup - falls into
`self._observations = []`. The store then believes it has never seen an observation.
The rewrite that follows writes from that empty list, so a single bad row is enough to
replace two hundred good ones with nothing, silently, in a process that will never say
a word about it.

Two things make that survivable, and both are small:

  one row is one row   a row that cannot be built is skipped and counted, so the other
                       rows still load and the loss is visible rather than total
  the rewrite is atomic  the store is written to a temporary file and moved into place,
                       so a process killed mid-write leaves the previous file intact
                       rather than a truncated one that poisons the next load

The atomic pattern is not invented here: `core/continuity_audit.py::_atomic_write` and
`ops/runtime_identity_receipt.py::write_receipt` already do exactly this.

Why this is filed as its own concern
------------------------------------
The store is shared by several processes, at least one of them runs unattended, and the
day's earlier defect - a rewrite from a stale in-memory snapshot erasing another
process's rows - was fixed by making appends adopt. That fix made appends safer; it did
nothing about a row that cannot be parsed, which is the failure that turns a partial
problem into a total one.
"""
from __future__ import annotations

import json
import sys

import pytest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from core.observation import RuntimeObserver  # noqa: E402


def _observer(tmp_path) -> RuntimeObserver:
    return RuntimeObserver(data_dir=str(tmp_path / "observations"))


def _record(observer: RuntimeObserver, description: str = "condition"):
    return observer.record(description=description, system_state={"n": 1},
                           source="daemon_loop", category="gap")


def test_one_unparseable_row_does_not_empty_the_store(tmp_path):
    observer = _observer(tmp_path)
    keep = _record(observer, "a row that must survive")
    other = _record(observer, "another row that must survive")
    path = observer.observations_file

    # A row written by an older writer, or truncated by a crash mid-write.
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"obs_id": "OBS-BROKEN", "description": "no fields"})
                     + "\n")

    fresh = RuntimeObserver(data_dir=str(path.parent))
    loaded = {row.obs_id for row in fresh._observations}

    assert keep.obs_id in loaded, (
        "a malformed row emptied the store; the other rows were lost with it"
    )
    assert other.obs_id in loaded, "a malformed row cost unrelated observations"
    assert len(fresh.skipped_rows) == 1, (
        f"the skipped row was not counted, so the loss is invisible: "
        f"{fresh.skipped_rows!r}"
    )
    assert fresh.skipped_rows[0].startswith("OBS-BROKEN"), (
        f"the skip does not name the row that was lost: {fresh.skipped_rows!r}"
    )
    assert "missing" in fresh.skipped_rows[0], (
        f"the skip does not say what was wrong with it: {fresh.skipped_rows!r}"
    )


def test_a_write_interrupted_mid_rewrite_leaves_the_previous_file_intact(tmp_path):
    """The reason to move the rename in: a crash must not truncate the store."""
    observer = _observer(tmp_path)
    first = _record(observer, "survives the interrupted rewrite")
    path = observer.observations_file
    before = path.read_text(encoding="utf-8")

    class _Exploding(dict):
        """A row whose serialisation fails halfway through the rewrite."""

        def items(self):
            raise RuntimeError("serialisation died mid-write")

    original = json.dumps
    calls = {"n": 0}

    def flaky(obj, *args, **kwargs):
        if isinstance(obj, dict) and "obs_id" in obj:
            calls["n"] += 1
            if calls["n"] > 1:
                raise RuntimeError("serialisation died mid-write")
        return original(obj, *args, **kwargs)

    json.dumps = flaky
    try:
        try:
            fresh = RuntimeObserver(data_dir=str(path.parent))
            fresh.mark_consumed(first.obs_id, "RQ-20261018-001")
        except RuntimeError:
            pass  # the crash is the point; the store must not be the casualty
    finally:
        json.dumps = original

    after = path.read_text(encoding="utf-8")
    assert first.obs_id in after, (
        "an interrupted rewrite destroyed the store instead of leaving it alone"
    )
    readable = RuntimeObserver(data_dir=str(path.parent))
    assert first.obs_id in {row.obs_id for row in readable._observations}, (
        "the store no longer loads after an interrupted rewrite"
    )
    assert not list(path.parent.glob("*.tmp")), (
        "an interrupted rewrite left temporary files beside the store"
    )


def test_the_store_still_works_after_a_row_is_skipped(tmp_path):
    """Skipping must not make the store refuse to be written again - and the next
    rewrite heals the malformed row away.

    The loss is reported at load time, when it happens and can still be investigated.
    Once the store is rewritten the bad row is simply gone, which is the better
    outcome: a file that cannot be read no longer sits in the middle of the history.
    """
    observer = _observer(tmp_path)
    keep = _record(observer, "row before the damage")
    path = observer.observations_file
    with path.open("a", encoding="utf-8") as handle:
        handle.write("{not json at all\n")

    fresh = RuntimeObserver(data_dir=str(path.parent))
    assert len(fresh.skipped_rows) == 1, (
        f"the malformed row was not reported at load time: {fresh.skipped_rows!r}"
    )
    assert keep.obs_id in {row.obs_id for row in fresh._observations}

    obs = _record(fresh, "row after the damage")
    fresh.mark_consumed(obs.obs_id, "RQ-20261018-002")

    reloaded = RuntimeObserver(data_dir=str(path.parent))
    stored = {row.obs_id: row for row in reloaded._observations}
    assert obs.obs_id in stored, "the store stopped accepting new rows"
    assert stored[obs.obs_id].task_generated == "RQ-20261018-002"
    assert reloaded.skipped_rows == [], (
        "the malformed row survived a rewrite that should have healed it"
    )
    assert keep.obs_id in stored, "healing one row lost an unrelated one"

@pytest.mark.parametrize("bad_rows", [b"{not json\n", b"{not json\n\xff\n"])
def test_live_converter_adopts_valid_watch_rows_despite_corrupt_record(tmp_path, bad_rows):
    from core.observation_to_task import ObservationToTaskConverter
    from core.task import TaskPool

    daemon = _observer(tmp_path)
    # Keep a valid but unrelated record in the daemon's startup snapshot.
    own = daemon.record(description="unrelated host perception", system_state={},
                        source="host_session", category="environment_change")
    with daemon.observations_file.open("ab") as handle:
        handle.write(bad_rows)
    watch = _observer(tmp_path)
    finding = watch.record(
        description="daemon liveness watch: daemon not running",
        system_state={"kind": "DAEMON_STOPPED", "severity": "high",
                      "rule": None, "task_id": None, "disposition": "start_task"},
        severity="high", source="daemon_liveness_watch",
        category="structural_gap", dedup_key="daemon_liveness:DAEMON_STOPPED")
    # Old record format before related_tasks existed must follow the same
    # decoding contract, whether seen at startup or during live adoption.
    rows = daemon.observations_file.read_bytes().split(b"\n")
    payload = json.loads(rows[-2])
    payload.pop("related_tasks")
    rows[-2] = json.dumps(payload).encode()
    daemon.observations_file.write_bytes(b"\n".join(rows))

    pending = daemon.get_unprocessed()
    assert {row.obs_id for row in pending} == {own.obs_id, finding.obs_id}
    assert len(daemon.skipped_rows) == bad_rows.count(b"\n")
    pool = TaskPool(str(tmp_path / "pool"))
    converter = ObservationToTaskConverter(daemon, pool)
    result = converter.convert()
    assert result["tasks_created"] == 1
    task = pool.list_tasks(status="pending", limit=10)[0]
    assert task.outputs["source_obs_id"] == finding.obs_id
    reloaded = _observer(tmp_path)
    stored = {row.obs_id: row for row in reloaded.get_recent()}
    assert own.obs_id in stored
    assert stored[finding.obs_id].task_generated == task.task_id
    assert stored[finding.obs_id].related_tasks == [task.task_id]
    assert reloaded.skipped_rows == []
    assert ObservationToTaskConverter(reloaded, pool).convert()["tasks_created"] == 0


def test_unreadable_live_store_cannot_be_rewritten_from_stale_snapshot(tmp_path, monkeypatch):
    daemon = _observer(tmp_path)
    own = _record(daemon, "previous record")
    watch = _observer(tmp_path)
    unseen = _record(watch, "new report")
    before = daemon.observations_file.read_bytes()
    original = Path.read_bytes
    original_text = Path.read_text

    def blocked(path):
        if path == daemon.observations_file:
            raise PermissionError("injected read error")
        return original(path)

    def blocked_text(path, *args, **kwargs):
        if path == daemon.observations_file:
            raise PermissionError("injected read error")
        return original_text(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "read_bytes", blocked)
        patch.setattr(Path, "read_text", blocked_text)
        assert daemon.get_unprocessed() == []
        assert daemon.skipped_rows
        with pytest.raises(OSError):
            daemon.mark_consumed(own.obs_id, "RQ-20261224-001")
    assert daemon.observations_file.read_bytes() == before
    assert {row.obs_id for row in daemon.get_unprocessed()} == {own.obs_id, unseen.obs_id}
