#!/usr/bin/env python3
"""Focused tests for PR-B host-side pure protocol primitives."""
from __future__ import annotations

import copy
from datetime import datetime, timezone

import pytest

from core.ace_host_protocol import (
    ProtocolValidationError,
    assemble_tensor_context,
    digest,
    slice_digest,
    validate_route_decision,
    validate_slice,
)


def make_slice(slice_id="S-1", version=1, **overrides):
    record = {
        "slice_id": slice_id,
        "slice_version": version,
        "slice_type": "KnowledgeSlice",
        "content": {"claim": "bounded fact"},
        "source_refs": ["source:1"],
        "constraint_refs": [],
        "capability_refs": [],
        "counterexample_refs": [],
        "provenance": {"origin": "test"},
        "lifecycle_state": "VALIDATED",
    }
    record.update(overrides)
    record["hash"] = slice_digest(record)
    return record


def make_context(slice_record):
    return {
        "schema_version": 1,
        "root_id": "ROOT_164",
        "owner_id": "owner:test",
        "intent": {"kind": "inspect"},
        "constraints": [{"id": "no-external-actions"}],
        "observations": [],
        "selected_slices": [{
            "slice_id": slice_record["slice_id"],
            "slice_version": slice_record["slice_version"],
            "hash": slice_record["hash"],
        }],
        "capability_view": [],
        "risk": {"level": "LOW"},
    }


def make_route(context, *, expires_at="2099-01-01T00:00:00+00:00"):
    return {
        "route_id": "route:test",
        "route_class": "DIRECT_RESPONSE",
        "decision": "PASS",
        "selected_slice_ids": ["S-1"],
        "suppressed_slice_ids": [],
        "reason_codes": ["MATCHED_CONTEXT"],
        "evidence_refs": ["source:1"],
        "expires_at": expires_at,
    }


def test_slice_hash_and_reference_are_validated():
    record = make_slice()
    ref = {
        "slice_id": record["slice_id"],
        "slice_version": record["slice_version"],
        "hash": record["hash"],
    }
    assert validate_slice(record, ref)["slice_id"] == "S-1"


@pytest.mark.parametrize("mutation,code", [
    (lambda r: r.update(hash="0" * 64), "SLICE_HASH_MISMATCH"),
    (lambda r: r.update(slice_version=True), "SLICE_VERSION_INVALID"),
    (lambda r: r.update(slice_type=[]), "SLICE_TYPE_INVALID"),
    (lambda r: r.update(unregistered=True), "SLICE_FIELDS_UNKNOWN"),
])
def test_slice_rejects_invalid_records(mutation, code):
    record = make_slice()
    mutation(record)
    with pytest.raises(ProtocolValidationError) as exc:
        validate_slice(record)
    assert exc.value.code == code


def test_slice_reference_rejects_boolean_version_even_when_integer_equal():
    record = make_slice()
    ref = {"slice_id": "S-1", "slice_version": True, "hash": record["hash"]}
    with pytest.raises(ProtocolValidationError) as exc:
        validate_slice(record, ref)
    assert exc.value.code == "SLICE_VERSION_MISMATCH"


def test_tensor_context_is_deterministic_and_catalog_is_read_only():
    record = make_slice()
    catalog = {"S-1": record}
    original = copy.deepcopy(catalog)
    first = assemble_tensor_context(make_context(record), catalog)
    second = assemble_tensor_context(make_context(record), catalog)
    assert first == second
    assert first["state_digest"] == second["state_digest"]
    assert catalog == original


def test_tensor_context_rejects_missing_slice_and_duplicate_ids():
    record = make_slice()
    context = make_context(record)
    with pytest.raises(ProtocolValidationError) as missing:
        assemble_tensor_context(context, {})
    assert missing.value.code == "SLICE_NOT_FOUND"

    context = make_context(record)
    context["selected_slices"].append(dict(context["selected_slices"][0]))
    with pytest.raises(ProtocolValidationError) as duplicate:
        assemble_tensor_context(context, {"S-1": record})
    assert duplicate.value.code == "DUPLICATE_SLICE_ID"


def test_tensor_context_rejects_malformed_nested_work_records():
    record = make_slice()
    context = make_context(record)
    context["open_work"] = ["not-an-object"]
    with pytest.raises(ProtocolValidationError) as exc:
        assemble_tensor_context(context, {"S-1": record})
    assert exc.value.code == "OBJECT_REQUIRED"


def test_route_pass_is_not_execution_authorization():
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    route = make_route(context)
    result = validate_route_decision(
        route, context, now=datetime(2026, 12, 25, tzinfo=timezone.utc)
    )
    assert result["decision"] == "PASS"
    assert result["tensor_context_hash"] == digest(context)
    assert "lease" not in result
    assert "authorization" not in result


@pytest.mark.parametrize("mutation,code", [
    (lambda r: r.update(route_class=[]), "ROUTE_CLASS_INVALID"),
    (lambda r: r.update(decision={}), "ROUTE_DECISION_INVALID"),
    (lambda r: r.update(selected_slice_ids=["OUTSIDE"]), "ROUTE_SLICE_OUTSIDE_CONTEXT"),
    (lambda r: r.update(suppressed_slice_ids=["S-1"]), "ROUTE_SLICE_OVERLAP"),
    (lambda r: r.update(expires_at="2099-01-01T00:00:00"), "ROUTE_EXPIRY_TIMEZONE_REQUIRED"),
    (lambda r: r.update(expires_at="2000-01-01T00:00:00+00:00"), "ROUTE_EXPIRED"),
])
def test_route_rejects_invalid_proposals(mutation, code):
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    route = make_route(context)
    mutation(route)
    with pytest.raises(ProtocolValidationError) as exc:
        validate_route_decision(
            route, context, now=datetime(2026, 12, 25, tzinfo=timezone.utc)
        )
    assert exc.value.code == code



def test_capability_view_is_descriptive_and_cannot_claim_grants():
    record = make_slice()
    context = make_context(record)
    context["capability_view"] = [{
        "slice_id": "S-1",
        "capability_refs": ["search"],
        "grant_source": "NONE",
    }]
    assembled = assemble_tensor_context(context, {"S-1": record})
    assert assembled["capability_view"][0]["grant_source"] == "NONE"

    forged = make_context(record)
    forged["capability_view"] = [{
        "slice_id": "S-1",
        "capability_refs": ["filesystem.write"],
        "grant_source": "LEASE",
    }]
    with pytest.raises(ProtocolValidationError) as exc:
        assemble_tensor_context(forged, {"S-1": record})
    assert exc.value.code == "CAPABILITY_VIEW_CANNOT_GRANT"


def test_capability_view_rejects_unknown_fields_and_out_of_context_slices():
    record = make_slice()
    forged = make_context(record)
    forged["capability_view"] = [{
        "slice_id": "S-1",
        "capability_refs": [],
        "grant_source": "NONE",
        "authorized": True,
    }]
    with pytest.raises(ProtocolValidationError) as unknown:
        assemble_tensor_context(forged, {"S-1": record})
    assert unknown.value.code == "CAPABILITY_VIEW_SHAPE_INVALID"

    forged["capability_view"] = [{
        "slice_id": "OUTSIDE",
        "capability_refs": [],
        "grant_source": "NONE",
    }]
    with pytest.raises(ProtocolValidationError) as outside:
        assemble_tensor_context(forged, {"S-1": record})
    assert outside.value.code == "CAPABILITY_VIEW_SLICE_OUTSIDE_CONTEXT"


def test_route_rejects_modified_context_digest():
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    changed = dict(context)
    changed["owner_id"] = "other-owner"
    with pytest.raises(ProtocolValidationError) as exc:
        validate_route_decision(make_route(context), changed)
    assert exc.value.code == "TENSOR_CONTEXT_DIGEST_MISMATCH"


def test_route_rejects_naive_validation_clock():
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    with pytest.raises(ProtocolValidationError) as exc:
        validate_route_decision(
            make_route(context), context, now=datetime(2026, 12, 25)
        )
    assert exc.value.code == "VALIDATION_TIMEZONE_REQUIRED"

def test_slice_type_uses_canonical_pr_a_type_name():
    record = make_slice(slice_type="KnowledgeSlice")
    assert validate_slice(record)["slice_type"] == "KnowledgeSlice"


def test_digest_rejects_non_string_nested_json_keys():
    with pytest.raises(ProtocolValidationError) as exc:
        digest({"outer": {1: "ambiguous", "1": "collision"}})
    assert exc.value.code == "JSON_OBJECT_KEY_NOT_STRING"


def test_digest_rejects_non_finite_numbers():
    with pytest.raises(ProtocolValidationError) as exc:
        digest({"value": float("nan")})
    assert exc.value.code == "NON_JSON_VALUE"

def test_tensor_context_rejects_nested_non_string_json_keys():
    record = make_slice()
    context = make_context(record)
    context["intent"] = {1: "ambiguous", "1": "collision"}
    with pytest.raises(ProtocolValidationError) as exc:
        assemble_tensor_context(context, {"S-1": record})
    assert exc.value.code == "JSON_OBJECT_KEY_NOT_STRING"

def _reseal_context(context):
    context = copy.deepcopy(context)
    context.pop("state_digest", None)
    context["state_digest"] = digest(context)
    return context


def test_route_rejects_forged_context_with_malformed_slice_ref_even_if_rehashed():
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    forged = copy.deepcopy(context)
    forged["selected_slices"] = [{"slice_id": "S-1"}]
    forged = _reseal_context(forged)
    with pytest.raises(ProtocolValidationError) as exc:
        validate_route_decision(make_route(context), forged)
    assert exc.value.code == "SLICE_REF_SHAPE_INVALID"


def test_route_rejects_unknown_context_fields_even_if_rehashed():
    record = make_slice()
    context = assemble_tensor_context(make_context(record), {"S-1": record})
    forged = copy.deepcopy(context)
    forged["unregistered_authority"] = True
    forged = _reseal_context(forged)
    with pytest.raises(ProtocolValidationError) as exc:
        validate_route_decision(make_route(context), forged)
    assert exc.value.code == "TENSOR_CONTEXT_FIELDS_UNKNOWN"
