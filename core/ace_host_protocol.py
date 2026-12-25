"""PR-B host-side pure protocol primitives.

This module is intentionally isolated from AceDaemon, TaskPool, MinerPool,
MemoryGateway, provider clients, and filesystem state. It validates caller-
supplied snapshots; it does not discover context, grant authority, route a
provider call, persist memory, or execute external actions.

Contract scope: Slice reference/hash/version validation, TensorContext
assembly, and RouteDecision validation only.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from typing import Any, Mapping

CONTRACT_VERSION = "ace.host_protocol.pr_b.v0.1"
SLICE_TYPES = frozenset({"KnowledgeSlice", "PersonaSlice", "EvidenceSlice", "WorkSlice"})
ROUTE_CLASSES = frozenset({
    "DIRECT_RESPONSE",
    "DELEGATED_EXECUTION",
    "VALIDATION_ARBITRATION",
    "SANDBOX_EXPLORATION",
    "CONTINUITY_RECOVERY",
})
ROUTE_DECISIONS = frozenset({"PASS", "HOLD", "DENY", "INCONCLUSIVE"})

_SLICE_REQUIRED = frozenset({
    "slice_id", "slice_version", "slice_type", "content", "source_refs", "hash",
})
_SLICE_ALLOWED = _SLICE_REQUIRED | frozenset({
    "constraint_refs", "capability_refs", "counterexample_refs",
    "provenance", "lifecycle_state",
})
_CONTEXT_REQUIRED = frozenset({
    "schema_version", "root_id", "owner_id", "intent", "constraints",
    "observations", "selected_slices", "capability_view",
})
_CONTEXT_ALLOWED = _CONTEXT_REQUIRED | frozenset({
    "user_state", "shared_history_refs", "open_work",
    "failed_counterexamples", "persona_window", "timing", "risk",
    "owner_gate", "evidence_context",
})
_ROUTE_REQUIRED = frozenset({
    "route_id", "route_class", "decision", "selected_slice_ids",
    "suppressed_slice_ids", "reason_codes", "evidence_refs", "expires_at",
})
_ROUTE_ALLOWED = _ROUTE_REQUIRED | frozenset({
    "tensor_context_hash", "required_capability", "tie_break_trace",
})


class ProtocolValidationError(ValueError):
    """A stable, machine-readable protocol rejection."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(code if not detail else f"{code}:{detail}")


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ProtocolValidationError("OBJECT_REQUIRED", label)
    if any(not isinstance(key, str) for key in value):
        raise ProtocolValidationError("JSON_OBJECT_KEY_NOT_STRING", label)
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ProtocolValidationError("NONEMPTY_STRING_REQUIRED", label)
    if value != value.strip():
        raise ProtocolValidationError("NONCANONICAL_STRING", label)
    return value


def _string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise ProtocolValidationError("ARRAY_REQUIRED", label)
    items = [_text(item, label) for item in value]
    if len(items) != len(set(items)):
        raise ProtocolValidationError("DUPLICATE_REFERENCE", label)
    return items


def _json_value(value: Any, label: str) -> Any:
    try:
        encoded = canonical_json(value)
        return json.loads(encoded)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ProtocolValidationError("NON_JSON_VALUE", label) from exc


def _validate_json_tree(value: Any, label: str = "value") -> None:
    """Reject values that JSON would silently coerce or serialize ambiguously."""
    if value is None or isinstance(value, (str, bool, int)):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ProtocolValidationError("NON_JSON_VALUE", label)
        return
    if isinstance(value, Mapping):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ProtocolValidationError("JSON_OBJECT_KEY_NOT_STRING", label)
            _validate_json_tree(item, f"{label}.{key}")
        return
    if isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _validate_json_tree(item, f"{label}[{index}]")
        return
    raise ProtocolValidationError("NON_JSON_VALUE", label)


def canonical_json(value: Any) -> str:
    """Canonical JSON used only for deterministic local digests."""
    _validate_json_tree(value)
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        )
    except (TypeError, ValueError, OverflowError) as exc:
        raise ProtocolValidationError("NON_JSON_VALUE") from exc


def digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def slice_digest(slice_record: Mapping[str, Any]) -> str:
    """Hash a Slice envelope with its self-referential hash field omitted."""
    record = dict(_mapping(slice_record, "slice"))
    record.pop("hash", None)
    return digest(record)


def validate_slice(
    slice_record: Mapping[str, Any],
    expected_ref: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    record = dict(_mapping(slice_record, "slice"))
    missing = _SLICE_REQUIRED - record.keys()
    unknown = record.keys() - _SLICE_ALLOWED
    if missing:
        raise ProtocolValidationError("SLICE_FIELDS_MISSING", ",".join(sorted(missing)))
    if unknown:
        raise ProtocolValidationError("SLICE_FIELDS_UNKNOWN", ",".join(sorted(unknown)))

    _text(record["slice_id"], "slice_id")
    version = record["slice_version"]
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ProtocolValidationError("SLICE_VERSION_INVALID")
    if not isinstance(record["slice_type"], str) or record["slice_type"] not in SLICE_TYPES:
        raise ProtocolValidationError("SLICE_TYPE_INVALID")
    _mapping(record["content"], "content")
    _string_list(record["source_refs"], "source_refs")
    for field in ("constraint_refs", "capability_refs", "counterexample_refs"):
        if field in record:
            _string_list(record[field], field)
    if "provenance" in record:
        _mapping(record["provenance"], "provenance")
    if "lifecycle_state" in record:
        _text(record["lifecycle_state"], "lifecycle_state")

    supplied_hash = _text(record["hash"], "hash")
    calculated_hash = slice_digest(record)
    if supplied_hash != calculated_hash:
        raise ProtocolValidationError("SLICE_HASH_MISMATCH", record["slice_id"])

    if expected_ref is not None:
        ref = _mapping(expected_ref, "expected_ref")
        if _text(ref.get("slice_id"), "expected_ref.slice_id") != record["slice_id"]:
            raise ProtocolValidationError("SLICE_ID_MISMATCH", record["slice_id"])
        ref_version = ref.get("slice_version")
        if isinstance(ref_version, bool) or not isinstance(ref_version, int) or ref_version != version:
            raise ProtocolValidationError("SLICE_VERSION_MISMATCH", record["slice_id"])
        if ref.get("hash") != supplied_hash:
            raise ProtocolValidationError("SLICE_REFERENCE_HASH_MISMATCH", record["slice_id"])
    return _json_value(record, "slice")


def _slice_ref(value: Any) -> dict[str, Any]:
    ref = _mapping(value, "slice_ref")
    required = {"slice_id", "slice_version", "hash"}
    if set(ref) != required:
        raise ProtocolValidationError("SLICE_REF_SHAPE_INVALID")
    slice_id = _text(ref["slice_id"], "slice_ref.slice_id")
    version = ref["slice_version"]
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ProtocolValidationError("SLICE_VERSION_INVALID", slice_id)
    return {
        "slice_id": slice_id,
        "slice_version": version,
        "hash": _text(ref["hash"], "slice_ref.hash"),
    }



def _validate_capability_view(value: Any, selected_slice_ids: list[str]) -> list[dict[str, Any]]:
    """Validate descriptive capability references without granting authority."""
    if not isinstance(value, list):
        raise ProtocolValidationError("ARRAY_REQUIRED", "capability_view")
    selected = set(selected_slice_ids)
    normalized: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        view = dict(_mapping(item, f"capability_view[{index}]"))
        if set(view) != {"slice_id", "capability_refs", "grant_source"}:
            raise ProtocolValidationError("CAPABILITY_VIEW_SHAPE_INVALID", str(index))
        slice_id = _text(view["slice_id"], "capability_view.slice_id")
        if slice_id not in selected:
            raise ProtocolValidationError("CAPABILITY_VIEW_SLICE_OUTSIDE_CONTEXT", slice_id)
        capability_refs = _string_list(view["capability_refs"], "capability_view.capability_refs")
        if view["grant_source"] != "NONE":
            raise ProtocolValidationError("CAPABILITY_VIEW_CANNOT_GRANT", slice_id)
        normalized.append({
            "slice_id": slice_id,
            "capability_refs": capability_refs,
            "grant_source": "NONE",
        })
    return normalized


def _validate_assembled_tensor_context(value: Mapping[str, Any]) -> dict[str, Any]:
    """Validate the complete assembled-context envelope before route binding."""
    context = dict(_mapping(value, "tensor_context"))
    missing = _CONTEXT_REQUIRED - context.keys()
    unknown = context.keys() - (_CONTEXT_ALLOWED | frozenset({"state_digest"}))
    if missing:
        raise ProtocolValidationError("TENSOR_CONTEXT_FIELDS_MISSING", ",".join(sorted(missing)))
    if unknown:
        raise ProtocolValidationError("TENSOR_CONTEXT_FIELDS_UNKNOWN", ",".join(sorted(unknown)))

    version = context["schema_version"]
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ProtocolValidationError("TENSOR_CONTEXT_VERSION_INVALID")
    _text(context["root_id"], "root_id")
    _text(context["owner_id"], "owner_id")
    _mapping(context["intent"], "intent")
    for field in ("constraints", "observations", "capability_view"):
        if not isinstance(context[field], list):
            raise ProtocolValidationError("ARRAY_REQUIRED", field)
        for index, item in enumerate(context[field]):
            _mapping(item, f"{field}[{index}]")
    for field in ("user_state", "persona_window", "timing", "risk", "owner_gate", "evidence_context"):
        if field in context:
            _mapping(context[field], field)
    if "shared_history_refs" in context:
        _string_list(context["shared_history_refs"], "shared_history_refs")
    for field in ("open_work", "failed_counterexamples"):
        if field in context:
            if not isinstance(context[field], list):
                raise ProtocolValidationError("ARRAY_REQUIRED", field)
            for index, item in enumerate(context[field]):
                _mapping(item, f"{field}[{index}]")

    if not isinstance(context["selected_slices"], list):
        raise ProtocolValidationError("ARRAY_REQUIRED", "selected_slices")
    refs = [_slice_ref(item) for item in context["selected_slices"]]
    ids = [item["slice_id"] for item in refs]
    if len(ids) != len(set(ids)):
        raise ProtocolValidationError("DUPLICATE_SLICE_ID")
    context["selected_slices"] = refs
    context["capability_view"] = _validate_capability_view(context["capability_view"], ids)

    supplied_digest = _text(context.get("state_digest"), "state_digest")
    unsigned = dict(context)
    unsigned.pop("state_digest", None)
    if digest(unsigned) != supplied_digest:
        raise ProtocolValidationError("TENSOR_CONTEXT_DIGEST_MISMATCH")
    return _json_value(context, "tensor_context")


def assemble_tensor_context(
    context_input: Mapping[str, Any],
    slice_catalog: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Build a deterministic, read-only TensorContext from explicit inputs.

    The catalog is supplied by the caller; this function performs no retrieval.
    capability_view is descriptive context only and never grants capability.
    """
    source = dict(_mapping(context_input, "tensor_context"))
    missing = _CONTEXT_REQUIRED - source.keys()
    unknown = source.keys() - _CONTEXT_ALLOWED
    if missing:
        raise ProtocolValidationError("TENSOR_CONTEXT_FIELDS_MISSING", ",".join(sorted(missing)))
    if unknown:
        raise ProtocolValidationError("TENSOR_CONTEXT_FIELDS_UNKNOWN", ",".join(sorted(unknown)))

    version = source["schema_version"]
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ProtocolValidationError("TENSOR_CONTEXT_VERSION_INVALID")
    _text(source["root_id"], "root_id")
    _text(source["owner_id"], "owner_id")
    _mapping(source["intent"], "intent")
    for field in ("constraints", "observations", "capability_view"):
        if not isinstance(source[field], list):
            raise ProtocolValidationError("ARRAY_REQUIRED", field)
        for index, item in enumerate(source[field]):
            _mapping(item, f"{field}[{index}]")
    for field in ("user_state", "persona_window", "timing", "risk", "owner_gate", "evidence_context"):
        if field in source:
            _mapping(source[field], field)
    if "shared_history_refs" in source:
        _string_list(source["shared_history_refs"], "shared_history_refs")
    for field in ("open_work", "failed_counterexamples"):
        if field in source:
            if not isinstance(source[field], list):
                raise ProtocolValidationError("ARRAY_REQUIRED", field)
            for index, item in enumerate(source[field]):
                _mapping(item, f"{field}[{index}]")

    if not isinstance(source["selected_slices"], list):
        raise ProtocolValidationError("ARRAY_REQUIRED", "selected_slices")
    refs = [_slice_ref(item) for item in source["selected_slices"]]
    ids = [item["slice_id"] for item in refs]
    if len(ids) != len(set(ids)):
        raise ProtocolValidationError("DUPLICATE_SLICE_ID")

    validated_refs: list[dict[str, Any]] = []
    catalog = _mapping(slice_catalog, "slice_catalog")
    for ref in refs:
        catalog_record = catalog.get(ref["slice_id"])
        if catalog_record is None:
            raise ProtocolValidationError("SLICE_NOT_FOUND", ref["slice_id"])
        validate_slice(catalog_record, ref)
        validated_refs.append(ref)

    context = _json_value(source, "tensor_context")
    context["selected_slices"] = validated_refs
    context["capability_view"] = _validate_capability_view(source["capability_view"], ids)
    context.pop("state_digest", None)
    context["state_digest"] = digest(context)
    return context


def validate_route_decision(
    route_input: Mapping[str, Any],
    tensor_context: Mapping[str, Any],
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Validate a route proposal against one assembled context.

    PASS is a routing result only. It is not a capability lease or execution
    authorization and this function never invokes a route or external action.
    """
    route = dict(_mapping(route_input, "route_decision"))
    missing = _ROUTE_REQUIRED - route.keys()
    unknown = route.keys() - _ROUTE_ALLOWED
    if missing:
        raise ProtocolValidationError("ROUTE_FIELDS_MISSING", ",".join(sorted(missing)))
    if unknown:
        raise ProtocolValidationError("ROUTE_FIELDS_UNKNOWN", ",".join(sorted(unknown)))

    context = _validate_assembled_tensor_context(tensor_context)

    _text(route["route_id"], "route_id")
    if not isinstance(route["route_class"], str) or route["route_class"] not in ROUTE_CLASSES:
        raise ProtocolValidationError("ROUTE_CLASS_INVALID")
    if not isinstance(route["decision"], str) or route["decision"] not in ROUTE_DECISIONS:
        raise ProtocolValidationError("ROUTE_DECISION_INVALID")
    selected = _string_list(route["selected_slice_ids"], "selected_slice_ids")
    suppressed = _string_list(route["suppressed_slice_ids"], "suppressed_slice_ids")
    if set(selected).intersection(suppressed):
        raise ProtocolValidationError("ROUTE_SLICE_OVERLAP")
    context_ids = {
        item["slice_id"] for item in context.get("selected_slices", [])
        if isinstance(item, Mapping) and isinstance(item.get("slice_id"), str)
    }
    if not (set(selected) | set(suppressed)).issubset(context_ids):
        raise ProtocolValidationError("ROUTE_SLICE_OUTSIDE_CONTEXT")
    _string_list(route["reason_codes"], "reason_codes")
    _string_list(route["evidence_refs"], "evidence_refs")
    try:
        expiry = datetime.fromisoformat(_text(route["expires_at"], "expires_at").replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProtocolValidationError("ROUTE_EXPIRY_INVALID") from exc
    if expiry.tzinfo is None:
        raise ProtocolValidationError("ROUTE_EXPIRY_TIMEZONE_REQUIRED")
    validation_time = now if now is not None else datetime.now(timezone.utc)
    if not isinstance(validation_time, datetime) or validation_time.tzinfo is None:
        raise ProtocolValidationError("VALIDATION_TIMEZONE_REQUIRED")
    if expiry <= validation_time:
        raise ProtocolValidationError("ROUTE_EXPIRED")
    if "required_capability" in route and route["required_capability"] is not None:
        _text(route["required_capability"], "required_capability")
    if "tie_break_trace" in route:
        if not isinstance(route["tie_break_trace"], list):
            raise ProtocolValidationError("ARRAY_REQUIRED", "tie_break_trace")
        for index, item in enumerate(route["tie_break_trace"]):
            _mapping(item, f"tie_break_trace[{index}]")

    context_hash = digest(context)
    if route.get("tensor_context_hash") not in (None, context_hash):
        raise ProtocolValidationError("ROUTE_CONTEXT_HASH_MISMATCH")
    normalized = _json_value(route, "route_decision")
    normalized["tensor_context_hash"] = context_hash
    return normalized


__all__ = [
    "CONTRACT_VERSION",
    "ProtocolValidationError",
    "assemble_tensor_context",
    "canonical_json",
    "digest",
    "slice_digest",
    "validate_route_decision",
    "validate_slice",
]
