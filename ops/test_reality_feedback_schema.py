#!/usr/bin/env python3
"""Executable JSON Schema contract tests for ACE Reality Feedback Boundary v0.1."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "04_PROTOCOLS" / "ACE_REALITY_FEEDBACK_SCHEMA_v0.1.json"
schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema, format_checker=FormatChecker())


def base_record():
    return {
        "schema_version": "ace.reality_feedback.v0.1",
        "reality_feedback": {
            "feedback_id": "feedback:test-1",
            "status": "REALITY_OBSERVED",
            "category": "STRUCTURAL_CONTRADICTION",
            "observed_at": "2026-12-25T00:00:00Z",
            "source_receipt_refs": ["receipt:test-1"],
            "facts_summary": "A protocol invariant failed under a reproducible input.",
            "evidence": [{
                "ref": "evidence:test-1",
                "kind": "TEST",
                "summary": "A deterministic regression test reproduces the failure.",
            }],
            "counterexamples": ["counterexample:test-1"],
            "cost_risk": {
                "cost_summary": "Additional validation work is required.",
                "risk_summary": "A malformed proposal could cross a governance boundary.",
            },
            "applicability_boundary": "Host-side protocol candidate only.",
            "affected_refs": ["protocol:route-decision"],
        },
        "r2_revision_proposal": {
            "proposal_id": "proposal:test-1",
            "status": "R2_REVISION_PROPOSED",
            "feedback_refs": ["feedback:test-1"],
            "proposed_at": "2026-12-25T00:01:00Z",
            "revision_summary": "Tighten the computable protocol contract.",
            "target_layer": "COGNITIVE_RUNTIME",
            "affected_refs": ["protocol:route-decision"],
            "evidence_refs": ["evidence:test-1"],
            "counterexample_refs": ["counterexample:test-1"],
            "compatibility_impact": "Existing candidate records require revalidation.",
            "validation_plan": "Run schema and focused contract tests.",
            "recovery_ref": "checkpoint:test-1",
            "sovereign_review_required": False,
        },
        "sovereign_review": None,
    }


def expect_valid(record, label):
    errors = list(validator.iter_errors(record))
    assert not errors, f"{label} unexpectedly invalid: {[e.message for e in errors]}"


def expect_invalid(record, label):
    errors = list(validator.iter_errors(record))
    assert errors, f"{label} unexpectedly passed schema validation"


# Ordinary engineering proposal.
expect_valid(base_record(), "ordinary proposal")

# HOLD can omit the evidence-gate fields, but must explain why it is held.
held = base_record()
held["r2_revision_proposal"] = {
    "proposal_id": "proposal:hold-1",
    "status": "HOLD",
    "feedback_refs": ["feedback:test-1"],
    "proposed_at": "2026-12-25T00:01:00Z",
    "revision_summary": "Insufficient evidence to proceed.",
    "target_layer": "COGNITIVE_RUNTIME",
    "affected_refs": ["protocol:route-decision"],
    "sovereign_review_required": False,
    "hold_reasons": ["Missing independent reproduction."],
}
expect_valid(held, "incomplete HOLD proposal")

missing_hold_reason = copy.deepcopy(held)
missing_hold_reason["r2_revision_proposal"].pop("hold_reasons")
expect_invalid(missing_hold_reason, "HOLD without hold_reasons")

# Referral and decided states must carry an explicit sovereign trigger.
referral = base_record()
referral["r2_revision_proposal"]["status"] = "R1_REFERRAL"
referral["r2_revision_proposal"]["sovereign_review_required"] = True
referral["r2_revision_proposal"]["sovereign_trigger_refs"] = ["trigger:ROOT_164"]
expect_valid(referral, "valid R1 referral")

false_referral = copy.deepcopy(referral)
false_referral["r2_revision_proposal"]["sovereign_review_required"] = False
expect_invalid(false_referral, "R1 referral marked as not requiring review")

missing_trigger = copy.deepcopy(referral)
missing_trigger["r2_revision_proposal"].pop("sovereign_trigger_refs")
expect_invalid(missing_trigger, "R1 referral without trigger references")

# A completed sovereign decision requires a separate, explicit review record.
decided = copy.deepcopy(referral)
decided["r2_revision_proposal"]["status"] = "SOVEREIGN_DECIDED"
decided["sovereign_review"] = {
    "review_id": "review:test-1",
    "proposal_ref": "proposal:test-1",
    "status": "SOVEREIGN_DECIDED",
    "referral_basis": ["ROOT_164_OR_USER_SOVEREIGNTY"],
    "decision_maker": "USER",
    "decision": "DEFER",
    "rationale": "The proposal requires further owner deliberation.",
    "decided_at": "2026-12-25T00:02:00Z",
}
expect_valid(decided, "valid sovereign decision")

missing_review = copy.deepcopy(decided)
missing_review["sovereign_review"] = None
expect_invalid(missing_review, "SOVEREIGN_DECIDED without sovereign_review")

premature_review = base_record()
premature_review["sovereign_review"] = copy.deepcopy(decided["sovereign_review"])
expect_invalid(premature_review, "sovereign_review before SOVEREIGN_DECIDED")

print("Reality Feedback JSON Schema: valid Draft 2020-12 schema")
print("Contract cases: 8 passed")
