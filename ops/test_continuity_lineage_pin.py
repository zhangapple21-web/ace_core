"""Exercise actual copied checkout ledgers, no daemon or provider."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from core.continuity_audit import ContinuityAuditor
from ops.test_continuity_audit import _root


def prepared(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    _root(root)
    auditor = ContinuityAuditor(root)
    auditor.audit(record=True, host_id="source-host")
    return auditor


def test_exact_snapshot_relocation_and_no_exclusive_claim(tmp_path):
    source = prepared(tmp_path)
    before = source.ledger_path.read_bytes()
    export = source.lineage_pin()
    assert export["status"] == "PIN_EXPORTED"
    assert source.ledger_path.read_bytes() == before
    destination = tmp_path / "copy"
    shutil.copytree(source.root, destination)
    peer = ContinuityAuditor(destination)
    matched = peer.verify_lineage_pin(export["pin"])
    assert matched["status"] == "PIN_MATCH"
    assert matched["exclusive_identity_proven"] is False
    assert peer.compare_lineage(source)["status"] == "SAME_TIP_COPY_UNDISTINGUISHED"
    assert peer.ledger_path.read_bytes() == before


def test_copy_both_progress_and_fork_is_detected(tmp_path):
    source = prepared(tmp_path)
    pin = source.lineage_pin()["pin"]
    dest = tmp_path / "copy"
    shutil.copytree(source.root, dest)
    peer = ContinuityAuditor(dest)
    assert source.audit(host_id="source-host")["continuity_status"] == "CONTINUITY_VERIFIED"
    assert peer.audit(host_id="destination-host")["continuity_status"] == "CONTINUITY_VERIFIED_AFTER_MIGRATION"
    assert peer.verify_lineage_pin(pin)["status"] == "PIN_IS_ANCESTOR"
    result = source.compare_lineage(peer)
    assert result["status"] == "COMMON_HISTORY_DIVERGED"
    assert result["common_entry_count"] == 1
    assert not result["exclusive_identity_proven"]


def test_clean_truncation_detected_even_when_legacy_chain_valid(tmp_path):
    source = prepared(tmp_path)
    source.audit(host_id="source-host")
    pin = source.lineage_pin()["pin"]
    lines = source.ledger_path.read_text().splitlines()
    source.ledger_path.write_text(lines[0] + "\n")
    assert source.audit(record=False, host_id="source-host")["continuity_status"] == "CONTINUITY_VERIFIED"
    assert source.verify_lineage_pin(pin)["status"] == "TRUNCATED_BEFORE_PIN"


def test_unattested_change_does_not_become_pin_verified_by_repeating_or_restoring(tmp_path):
    source = prepared(tmp_path)
    pin = source.lineage_pin()["pin"]
    original = (source.root / "AGENTS.md").read_bytes()
    (source.root / "AGENTS.md").write_text("unapproved edit")
    assert source.lineage_pin()["status"] == "CURRENT_ANCHORS_DIFFER_FROM_RECORDED_PIN"
    assert source.audit(host_id="source-host")["continuity_status"] == "CONTINUITY_CHANGED_UNATTESTED"
    source.audit(host_id="source-host")
    assert source.verify_lineage_pin(pin)["status"] == "ANCHORS_CHANGED_REVIEW_REQUIRED"
    (source.root / "AGENTS.md").write_bytes(original)
    source.audit(host_id="source-host")
    assert source.verify_lineage_pin(pin)["status"] == "ANCHORS_CHANGED_REVIEW_REQUIRED"


def test_fresh_individual_without_owner_history_is_distinct(tmp_path):
    source = prepared(tmp_path)
    root = tmp_path / "new"
    root.mkdir()
    _root(root)  # same seed code and anchors, no ledger/memory history
    new = ContinuityAuditor(root)
    assert new.verify_lineage_pin(source.lineage_pin()["pin"])["status"] == "MISSING_LEDGER"
    new.audit(host_id="new-host")
    assert source.compare_lineage(new)["status"] == "DISTINCT_GENESIS"
    assert new.verify_lineage_pin(source.lineage_pin()["pin"])["status"] == "DISTINCT_GENESIS"


def test_consistent_rehash_cannot_replace_independent_tip(tmp_path):
    source = prepared(tmp_path)
    source.audit(host_id="source-host")
    pin = source.lineage_pin()["pin"]
    lines = source.ledger_path.read_text().splitlines()
    modified = json.loads(lines[-1])
    modified["host_id"] = "forged-host"
    modified.pop("entry_hash")
    raw = json.dumps(modified, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    modified["entry_hash"] = hashlib.sha256(raw.encode()).hexdigest()
    lines[-1] = json.dumps(modified, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    source.ledger_path.write_text("\n".join(lines) + "\n")
    assert source.audit(record=False)["ledger"]["chain_valid"] is True
    assert source.verify_lineage_pin(pin)["status"] == "PIN_NOT_IN_LOCAL_LINEAGE"


def test_bad_pin_and_corrupt_utf8_fail_closed(tmp_path):
    source = prepared(tmp_path)
    pin = source.lineage_pin()["pin"]
    assert source.verify_lineage_pin({**pin, "entry_count": True})["status"] == "INVALID_PIN"
    source.ledger_path.write_bytes(b"\xff\xfe")
    assert source.verify_lineage_pin(pin)["status"] == "INVALID_SNAPSHOT"


def test_actual_cli_checkpoint_and_compare_read_only(tmp_path):
    source = prepared(tmp_path)
    copy = tmp_path / "clone"
    shutil.copytree(source.root, copy)
    command = [sys.executable, str(Path(__file__).with_name("run_continuity_audit.py"))]
    before = source.ledger_path.read_bytes()
    saved = subprocess.run(command + ["--root", str(source.root), "--export-pin"],
                           capture_output=True, text=True, check=True)
    external = tmp_path / "pin.json"
    external.write_text(saved.stdout)
    verified = subprocess.run(command + ["--root", str(copy), "--verify-pin", str(external)],
                              capture_output=True, text=True, check=True)
    compared = subprocess.run(command + ["--root", str(source.root), "--compare-root", str(copy)],
                              capture_output=True, text=True, check=True)
    assert json.loads(verified.stdout)["status"] == "PIN_MATCH"
    assert json.loads(compared.stdout)["status"] == "SAME_TIP_COPY_UNDISTINGUISHED"
    assert source.ledger_path.read_bytes() == before
    assert ContinuityAuditor(copy).ledger_path.read_bytes() == before
