#!/usr/bin/env python3
"""Run ACE's portable, fail-closed continuity audit without starting ACE."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.continuity_audit import ContinuityAuditor


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Read evidence only; do not append a receipt.")
    mode.add_argument("--export-pin", action="store_true", help="Export an exact, read-only checkpoint for separate custody.")
    mode.add_argument("--verify-pin", metavar="FILE", help="Verify against a previously exported, independently held pin JSON.")
    mode.add_argument("--compare-root", metavar="ROOT", help="Compare local continuity ledger histories without merging or recording.")
    args = parser.parse_args()
    auditor = ContinuityAuditor(args.root)
    if args.export_pin:
        report = auditor.lineage_pin()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "PIN_EXPORTED" else 2
    if args.verify_pin:
        try:
            with Path(args.verify_pin).open("rb") as handle:
                raw = handle.read(4097)
            if len(raw) > 4096:
                raise ValueError("pin_file_budget_exceeded")
            data = json.loads(raw)
            pin = data.get("pin") if isinstance(data, dict) and data.get("status") == "PIN_EXPORTED" else data
            report = auditor.verify_lineage_pin(pin)
        except (OSError, ValueError, UnicodeError):
            report = {"status": "INVALID_PIN_FILE", "write_action": None}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "PIN_MATCH" else 2
    if args.compare_root:
        report = auditor.compare_lineage(ContinuityAuditor(args.compare_root))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2 if report["status"] in {"INVALID_LEDGER", "NO_HISTORY_TO_COMPARE",
                                         "COMMON_HISTORY_DIVERGED"} else 0
    report = auditor.audit(record=not args.check)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    # An absent predecessor is an honest bootstrap result, not a shell error.
    # Corrupt/missing anchor evidence is a distinct fail-closed audit result.
    return 2 if report["continuity_status"] == "CONTINUITY_DEGRADED" else 0


if __name__ == "__main__":
    raise SystemExit(main())

