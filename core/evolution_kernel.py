"""ACE Evolution Kernel: one governed bridge from observation to capability.

This module is deliberately small and deterministic.  It does not run models,
grant execution rights, install external code, or create media tasks.  It
normalizes evidence from ACE branches (including Video Kingdom), chooses the
best existing learning path, and applies the same promotion/rollback gate to
every candidate.

The kernel is a contract and a receipt producer; the existing DailyLearning,
TaskPool, MinerPool, Guardian, and LearningReturnBridge remain the executors.
That keeps this layer from becoming a second scheduler or a parallel memory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping


SCHEMA = "ace.evolution_kernel.packet.v1"
PROMOTION_STATUSES = {
    "PROMOTE",
    "ROLLBACK_REQUIRED",
    "REJECTED_NO_MEASURABLE_GAIN",
    "REJECTED_MISSING_PAINFUL_REVIEW",
    "BLOCKED_INSUFFICIENT_EVIDENCE",
}

# Internal failure evidence is more valuable than a new external idea.  The
# order is intentional: it makes the system repair repeated local failure
# before it goes shopping for another framework.
SOURCE_PRIORITY = {
    "internal_failure": 0,
    "internal_metric": 1,
    "video_receipt": 2,
    "local_experiment": 3,
    "external_primary": 4,
    "external_secondary": 5,
    "user_reference": 6,
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _unique_strings(values: Any) -> list[str]:
    if values is None:
        return []
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, (list, tuple, set)):
        return []
    output: list[str] = []
    for value in values:
        value = str(value).strip()
        if value and value not in output:
            output.append(value)
    return output


def _as_bool(value: Any) -> bool:
    """Parse boolean evidence without treating the string ``"false"`` as true."""

    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "passed", "pass", "改善", "通过"}
    return False


def _sha(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def normalize_observation(observation: dict[str, Any] | None, *, source_ref: str = "") -> dict[str, Any]:
    """Convert a loose observation into the ACE fact/evidence boundary.

    Text from chats, files, tool output, or remote repositories is never
    treated as a fact automatically.  ``facts`` are claims already supported
    by the caller; ``inferences`` and ``unknowns`` remain explicitly separate.
    """

    raw = observation if isinstance(observation, dict) else {}
    normalized = {
        "facts": _unique_strings(raw.get("facts")),
        "evidence": _unique_strings(raw.get("evidence") or raw.get("evidence_refs")),
        "inferences": _unique_strings(raw.get("inferences") or raw.get("inference")),
        "unknowns": _unique_strings(raw.get("unknowns")),
        "experience": _unique_strings(raw.get("experience") or raw.get("lessons")),
        "source_refs": _unique_strings(raw.get("source_refs") or raw.get("sources")),
        "tags": _unique_strings(raw.get("tags")),
    }
    if source_ref and source_ref not in normalized["source_refs"]:
        normalized["source_refs"].append(source_ref)
    normalized["observation_sha256"] = _sha(normalized)
    return normalized


def route_learning(candidates: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Choose one bounded learning target without creating a new queue.

    Existing internal evidence wins over external inspiration.  Ties are
    resolved deterministically by candidate id, so a replay cannot send work
    down a different route merely because dictionary order changed.
    """

    items: list[dict[str, Any]] = []
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        source_kind = str(candidate.get("source_kind") or "external_secondary").strip().lower()
        item = dict(candidate)
        item["source_kind"] = source_kind
        item["evidence_count"] = len(normalize_observation(candidate.get("observation")).get("evidence", []))
        item["priority_rank"] = SOURCE_PRIORITY.get(source_kind, 99)
        items.append(item)
    if not items:
        return {"status": "NO_TARGET", "selected": None, "reason": "no_candidates"}
    items.sort(key=lambda item: (
        item["priority_rank"],
        -int(item.get("evidence_count", 0)),
        str(item.get("candidate_id") or item.get("title") or ""),
    ))
    selected = items[0]
    return {
        "status": "SELECTED",
        "selected": selected,
        "considered": [item.get("candidate_id") or item.get("title") for item in items],
        "reason": "internal_evidence_first" if selected["priority_rank"] < SOURCE_PRIORITY["external_primary"] else "no_higher_confidence_internal_target",
    }


def assess_promotion(experiment: dict[str, Any] | None) -> dict[str, Any]:
    """Validate a canonical closed-loop evaluation before any promotion.

    ``ClosedLoopEngine`` is the sole owner of metric comparison and lifecycle
    decisions.  This function is only the receipt boundary: it re-runs that
    canonical comparison from the submitted baseline/changed metrics and
    rejects callers that try to smuggle in a hand-written ``measurable_gain``
    or ``regression`` flag.  It never grants execution authority.
    """

    exp = experiment if isinstance(experiment, dict) else {}
    required = ("baseline", "changed", "change", "test", "evaluation", "comparison")
    missing = [field for field in required if not exp.get(field)]
    if missing:
        return {"status": "BLOCKED_INSUFFICIENT_EVIDENCE", "missing": missing, "execution_authorized": False}
    test = exp.get("test")
    if isinstance(test, dict):
        test_passed = _as_bool(test.get("passed"))
    else:
        test_passed = _as_bool(test)
    if not test_passed:
        return {"status": "ROLLBACK_REQUIRED", "reason": "test_failed", "execution_authorized": False}
    baseline = exp.get("baseline")
    changed = exp.get("changed")
    if not isinstance(baseline, Mapping) or not isinstance(changed, Mapping):
        return {
            "status": "BLOCKED_INSUFFICIENT_EVIDENCE",
            "missing": ["baseline_metrics_and_changed_metrics"],
            "execution_authorized": False,
        }
    try:
        # Import lazily to keep the kernel usable by receipt-only tools while
        # making ClosedLoopEngine the one comparison implementation.
        from .closed_loop_engine import ClosedLoopEngine

        canonical = ClosedLoopEngine.__new__(ClosedLoopEngine).evaluate(
            baseline,
            changed,
            exp.get("directions") if isinstance(exp.get("directions"), Mapping) else None,
            float(exp.get("tolerance", 0.0) or 0.0),
        )
    except (TypeError, ValueError) as error:
        return {
            "status": "BLOCKED_INSUFFICIENT_EVIDENCE",
            "reason": f"canonical_evaluation_error:{error}",
            "execution_authorized": False,
        }
    supplied = exp.get("evaluation")
    if not isinstance(supplied, Mapping):
        return {"status": "BLOCKED_INSUFFICIENT_EVIDENCE", "missing": ["evaluation"], "execution_authorized": False}
    # A caller may add annotations, but cannot contradict the canonical
    # metric result with a hand-written boolean.
    if "regression" in supplied and _as_bool(supplied.get("regression")) != bool(canonical.get("regression")):
        return {"status": "ROLLBACK_REQUIRED", "reason": "evaluation_conflicts_with_canonical_comparison", "execution_authorized": False}
    if "measurable_gain" in supplied and _as_bool(supplied.get("measurable_gain")) != bool(canonical.get("measurable_gain")):
        return {"status": "REJECTED_NO_MEASURABLE_GAIN", "reason": "evaluation_conflicts_with_canonical_comparison", "execution_authorized": False}
    if canonical.get("regression"):
        return {"status": "ROLLBACK_REQUIRED", "reason": "regression_detected", "evaluation": canonical, "execution_authorized": False}
    painful = exp.get("painful_review")
    if not isinstance(painful, dict) or not all(str(painful.get(key, "")).strip() for key in ("cost", "counterfactual", "recurrence_risk", "reusable_lesson")):
        return {"status": "REJECTED_MISSING_PAINFUL_REVIEW", "execution_authorized": False}
    if painful.get("retain") is not True:
        return {"status": "REJECTED_REVIEW_DECLINED", "execution_authorized": False}
    if not canonical.get("measurable_gain"):
        return {"status": "REJECTED_NO_MEASURABLE_GAIN", "evaluation": canonical, "execution_authorized": False}
    return {
        "status": "PROMOTE",
        "execution_authorized": False,
        "reason": "canonical_closed_loop_evaluation_and_painful_review_passed",
        "evaluation": canonical,
    }


def validate_packet(packet: Mapping[str, Any] | None, *, require_research: bool = False) -> dict[str, Any]:
    """Validate an Evolution Kernel receipt before runtime consumption.

    Packet IDs and hashes are recomputed from stable semantic content.  A
    hand-edited, stale, promoted, or execution-authorized packet is rejected
    rather than silently becoming a learning task.
    """

    if not isinstance(packet, Mapping) or packet.get("schema") != SCHEMA:
        raise ValueError("invalid_evolution_packet_schema")
    item = dict(packet)
    packet_id = str(item.get("packet_id") or "")
    packet_sha = str(item.get("packet_sha256") or "")
    if not packet_id or not packet_sha:
        raise ValueError("evolution_packet_hash_missing")
    stable = {key: value for key, value in item.items() if key not in {"packet_id", "packet_sha256", "created_at"}}
    expected_id = "EK-" + _sha(stable)[:20]
    if packet_id != expected_id:
        raise ValueError("evolution_packet_id_mismatch")
    expected_sha = _sha({key: value for key, value in item.items() if key not in {"packet_sha256", "created_at"}})
    if packet_sha != expected_sha:
        raise ValueError("evolution_packet_hash_mismatch")
    if item.get("execution_authorized") is not False or item.get("production_integration") is not False:
        raise ValueError("evolution_packet_has_execution_authority")
    decision = item.get("decision") if isinstance(item.get("decision"), Mapping) else {}
    if require_research and decision.get("status") != "RESEARCH":
        raise ValueError("evolution_packet_not_research")
    # New bridge packets carry an explicit kind for operators and downstream
    # audits. Historical packets without this field remain readable because
    # decision.status=RESEARCH already proves their scope.
    if require_research and item.get("kind", "RESEARCH") != "RESEARCH":
        raise ValueError("evolution_packet_kind_not_research")
    if require_research and str(item.get("source_status") or "").upper() != "NEW_OR_CHANGED":
        raise ValueError("evolution_packet_source_not_new_or_changed")
    if require_research and not str(item.get("source_content_key") or "").strip():
        raise ValueError("evolution_packet_source_content_key_missing")
    observation = item.get("observation")
    if not isinstance(observation, Mapping) or not isinstance(observation.get("source_refs"), list):
        raise ValueError("evolution_packet_observation_missing")
    return item


def make_packet(
    *,
    scope: str,
    candidate: dict[str, Any],
    observation: dict[str, Any] | None = None,
    experiment: dict[str, Any] | None = None,
    next_tasks: list[str] | None = None,
) -> dict[str, Any]:
    """Create a stable packet consumed by existing ACE governance components."""

    normalized = normalize_observation(observation or candidate.get("observation"), source_ref=str(candidate.get("source_ref") or ""))
    decision = assess_promotion(experiment) if experiment is not None else {
        "status": "RESEARCH",
        "execution_authorized": False,
        "reason": "candidate_requires_existing_task_pool_validation",
    }
    packet = {
        "schema": SCHEMA,
        "scope": str(scope or "ace"),
        "candidate_id": str(candidate.get("candidate_id") or candidate.get("title") or "unknown"),
        "title": str(candidate.get("title") or "untitled"),
        "source_kind": str(candidate.get("source_kind") or "unknown"),
        "kind": "RESEARCH",
        "source_content_key": str(candidate.get("source_content_key") or ""),
        "source_status": str(candidate.get("source_status") or ""),
        "source_refs": _unique_strings(candidate.get("source_refs")) + [ref for ref in normalized["source_refs"] if ref not in _unique_strings(candidate.get("source_refs"))],
        "observation": normalized,
        "experiment": experiment if isinstance(experiment, dict) else None,
        "decision": decision,
        "next_tasks": _unique_strings(next_tasks),
        "execution_authorized": False,
        "production_integration": False,
        "created_at": _now(),
    }
    stable = dict(packet)
    stable.pop("created_at", None)
    packet["packet_id"] = "EK-" + _sha(stable)[:20]
    packet["packet_sha256"] = _sha({key: value for key, value in packet.items() if key not in {"packet_sha256", "created_at"}})
    return packet


def ingest_video_run(path: str | Path) -> list[dict[str, Any]]:
    """Convert a Video Kingdom learning receipt into ACE packets.

    A receipt is evidence of an observation, not a promotion.  This is the
    only intended cross-branch direction for the learning bridge.
    """

    source_path = Path(path).resolve()
    payload = json.loads(source_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema") != "video_kingdom.external_learning_run.v1":
        raise ValueError("unsupported_video_learning_receipt_schema")
    if payload.get("source_boundary") != "PUBLIC_PRIMARY_SOURCES_ONLY":
        raise ValueError("video_learning_receipt_source_boundary_not_public_primary")
    promotion = payload.get("promotion")
    if not isinstance(promotion, dict) or promotion.get("status") not in {"NONE", "REVIEW_REQUIRED", None}:
        raise ValueError("video_learning_receipt_already_promoted")
    if payload.get("production_integration") is True or payload.get("execution_authorized") is True:
        raise ValueError("video_learning_receipt_has_execution_authority")
    records = payload.get("records", []) if isinstance(payload, dict) else []
    if not isinstance(records, list) or not records:
        raise ValueError("video_learning_receipt_records_missing")
    packets: list[dict[str, Any]] = []
    for index, record in enumerate(records if isinstance(records, list) else []):
        if not isinstance(record, dict):
            continue
        status = str(record.get("status") or "UNKNOWN").upper()
        if status in {"UNCHANGED", "NO_NEW_EVIDENCE"}:
            continue
        if record.get("production_authority") not in {None, "", "NONE"}:
            raise ValueError("video_learning_record_has_production_authority")
        if record.get("production_integration") is True or str(record.get("promotion_status") or "").upper() in {"PROMOTED", "PRODUCTION"}:
            raise ValueError("video_learning_record_already_promoted")
        source_id = str(record.get("source_id") or f"record-{index}")
        status = str(record.get("status") or "UNKNOWN")
        source_content_key = str(record.get("source_content_key") or "").strip()
        # A changed source without a stable content key cannot be made
        # idempotent and must never poison the shared task wall.
        if not source_content_key:
            continue
        observation = {
            "facts": [f"video_learning_receipt_status:{status}"],
            "evidence": [value for value in [str(record.get("readme_sha256") or ""), str(record.get("api_url") or "")] if value],
            "inferences": _unique_strings(record.get("inferences")),
            "unknowns": _unique_strings(record.get("unknowns")) or ["local production benefit not yet proven"],
            "experience": _unique_strings(record.get("experience") or record.get("lessons")),
            "source_refs": [value for value in [str(record.get("readme_url") or ""), str(record.get("api_url") or "")] if value] or [str(source_path)],
            "tags": ["video_kingdom", "external_learning"],
        }
        candidate = {
            "candidate_id": f"video:{payload.get('run_id', source_path.stem)}:{source_id}",
            "title": f"Video Kingdom external learning: {source_id}",
            "source_kind": "video_receipt",
            "source_ref": str(source_path),
            "source_content_key": source_content_key,
            "source_status": status,
            "source_refs": [str(record.get("api_url"))] if record.get("api_url") else [],
            "observation": observation,
        }
        packet = make_packet(scope="video", candidate=candidate, observation=observation, next_tasks=["用本地虚构样本做隔离 A/B", "补 baseline/change/test/evaluation/painful_review 后再判定"])
        validate_packet(packet, require_research=True)
        packets.append(packet)
    return packets


def append_packets(packets: Iterable[dict[str, Any]], out_path: str | Path) -> dict[str, Any]:
    """Append packets idempotently to an ACE receipt stream."""

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    existing_ids: set[str] = set()
    existing_content_keys: set[str] = set()
    if target.exists():
        for line in target.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(item, dict) and item.get("packet_id"):
                existing_ids.add(str(item["packet_id"]))
                content_key = str(item.get("source_content_key") or "")
                if content_key:
                    existing_content_keys.add(content_key)
    added = 0
    with target.open("a", encoding="utf-8") as handle:
        for packet in packets:
            try:
                validate_packet(packet, require_research=(packet.get("scope") == "video"))
            except (AttributeError, ValueError):
                # Never append an unverified packet to the shared stream.
                continue
            packet_id = str(packet.get("packet_id") or "")
            content_key = str(packet.get("source_content_key") or "")
            if not packet_id or packet_id in existing_ids or (content_key and content_key in existing_content_keys):
                continue
            handle.write(json.dumps(packet, ensure_ascii=False, sort_keys=True) + "\n")
            existing_ids.add(packet_id)
            if content_key:
                existing_content_keys.add(content_key)
            added += 1
    return {"status": "RECORDED", "out": str(target), "added": added, "total_seen": len(existing_ids)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ingest-video-run", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if not args.ingest_video_run:
        parser.error("--ingest-video-run is required")
    packets = ingest_video_run(args.ingest_video_run)
    result = {"status": "NO_OUTPUT", "packets": len(packets)}
    if args.out:
        result = append_packets(packets, args.out)
        result["packets"] = len(packets)
    print(json.dumps(result, ensure_ascii=False))
    return 0


# Isolated utility replay. It deliberately consumes the existing Evolution
# Kernel packet and canonical ClosedLoopEngine comparison instead of creating
# another reward verifier, experience store, or scheduling path.
UTILITY_SCHEMA = "ace.evolution.utility_replay.v1"
UTILITY_MAX_EVENTS = 128
UTILITY_MAX_BYTES = 1_048_576


def _utility_digest(value: Any) -> str:
    try:
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError, RecursionError) as error:
        raise ValueError("utility_invalid_json") from error
    if len(encoded) > UTILITY_MAX_BYTES:
        raise ValueError("utility_byte_budget")
    return hashlib.sha256(encoded).hexdigest()


def _utility_hash(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def utility_history_digest(events: list[dict[str, Any]]) -> str:
    """Canonical history digest, to be pinned by the trusted caller externally."""
    if not isinstance(events, list) or len(events) > UTILITY_MAX_EVENTS:
        raise ValueError("utility_event_budget")
    return _utility_digest(events)


def replay_candidate_utility(
    *,
    scope: str,
    candidate_id: str,
    events: list[dict[str, Any]],
    expected_history_sha256: str,
    initial_weight: int = 1000,
    weight_min: int = 100,
    weight_max: int = 2000,
    eta_plus: int = 200,
    eta_minus: int = 100,
    revisit_after_seconds: int = 604800,
) -> dict[str, Any]:
    """Project four utility states from independently pinned review history.

    Integers are fixed-point score units, not a probability or an epistemic
    status. CORE means useful in the experiment/context under review, NOT
    production approval. A trusted caller must check source bytes/receipt
    authenticity before pinning the history; hashes alone prove no truth.
    The original history is not mutated or deleted. No file or model calls.
    """
    ints = (initial_weight, weight_min, weight_max, eta_plus, eta_minus, revisit_after_seconds)
    if (any(type(v) is not int for v in ints)
            or not 0 < weight_min <= initial_weight <= weight_max <= 1_000_000
            or not 0 < eta_plus <= weight_max or not 0 < eta_minus <= weight_max
            or not 0 < revisit_after_seconds <= 31_536_000
            or not isinstance(scope, str) or not scope.strip() or len(scope) > 128
            or not isinstance(candidate_id, str) or not candidate_id.strip() or len(candidate_id) > 128):
        raise ValueError("utility_invalid_policy_or_identity")
    history_hash = utility_history_digest(events)
    if history_hash != expected_history_sha256:
        raise ValueError("utility_history_digest_mismatch")

    phase, weight = "PENDING", initial_weight
    context = version = None
    last_at = None
    failures, transitions = [], []
    seen_event_ids, seen_packet_ids, seen_evidence, seen_reviews = set(), set(), set(), set()
    for event in events:
        if not isinstance(event, dict) or set(event) != {
            "event_id", "op", "at", "context_sha256", "version", "reason",
            "evidence_sha256", "packet",
        }:
            raise ValueError("utility_event_schema")
        eid, at, ctx, ver = event["event_id"], event["at"], event["context_sha256"], event["version"]
        refs = event["evidence_sha256"]
        if (not isinstance(eid, str) or not eid.strip() or len(eid) > 128 or eid in seen_event_ids
                or type(at) is not int or at < 0 or (last_at is not None and at < last_at)
                or not _utility_hash(ctx) or not isinstance(ver, str) or not ver.strip() or len(ver) > 128
                or not isinstance(event["reason"], str) or not event["reason"].strip()
                or len(event["reason"]) > 1024 or not isinstance(refs, list) or len(refs) > 32
                or not all(_utility_hash(ref) for ref in refs) or len(set(refs)) != len(refs)):
            raise ValueError("utility_event_invalid")
        before = phase, weight
        triggers = []
        if last_at is not None:
            if set(refs) - seen_evidence:
                triggers.append("NEW_EVIDENCE")
            if ctx != context:
                triggers.append("NEW_CONTEXT")
            if ver != version:
                triggers.append("NEW_VERSION")
            if at - last_at >= revisit_after_seconds:
                triggers.append("PERIODIC_REVIEW")
        if event["op"] == "REEVALUATE":
            if last_at is None or not triggers or event["packet"] is not None:
                raise ValueError("utility_reevaluation_without_trigger")
            phase, utility, decision = "PENDING", 0, "REEVALUATION_OPENED"
        elif event["op"] == "REVIEW":
            if phase in {"SUBMERGED", "FAILED"}:
                raise ValueError("utility_reopen_required")
            if last_at is not None and (ctx != context or ver != version):
                raise ValueError("utility_context_reopen_required")
            packet = validate_packet(event["packet"])
            if packet.get("scope") != scope or packet.get("candidate_id") != candidate_id:
                raise ValueError("utility_foreign_candidate")
            if (not refs or not packet["observation"].get("evidence")
                    or not packet.get("source_content_key")):
                raise ValueError("utility_evidence_required")
            packet_id = packet["packet_sha256"]
            key = (ctx, ver, tuple(sorted(refs)))
            if packet_id in seen_packet_ids or key in seen_reviews:
                raise ValueError("utility_duplicate_review")
            # Existing canonical comparison, not caller/model self-rated +1.
            verdict = assess_promotion(packet.get("experiment"))
            decision = verdict["status"]
            if packet.get("decision", {}).get("status") != decision:
                raise ValueError("utility_packet_decision_mismatch")
            if verdict.get("reason") in {"evaluation_conflicts_with_canonical_comparison"}:
                phase, utility = "PENDING", 0
            elif decision == "PROMOTE":
                phase, utility = "CORE", 1
                weight = min(weight_max, weight + eta_plus)
            elif decision == "ROLLBACK_REQUIRED":
                phase, utility = "FAILED", -1
                weight = max(weight_min, weight - eta_minus)
                failures.append({"event_id": eid, "candidate_id": candidate_id,
                                 "reason": event["reason"], "evidence_sha256": list(refs),
                                 "packet_sha256": packet_id, "at": at, "version": ver,
                                 "context_sha256": ctx, "decision": decision,
                                 "verification_reason": verdict.get("reason")})
            elif decision == "REJECTED_NO_MEASURABLE_GAIN" and verdict.get("reason") != "evaluation_conflicts_with_canonical_comparison":
                phase, utility = "SUBMERGED", -1
                weight = max(weight_min, weight - eta_minus)
            else:
                phase, utility = "PENDING", 0
            seen_packet_ids.add(packet_id)
            seen_reviews.add(key)
        else:
            raise ValueError("utility_unknown_operation")
        transitions.append({"event_id": eid, "from": before[0], "to": phase,
                            "weight_before": before[1], "weight_after": weight,
                            "utility": utility, "decision": decision,
                            "reevaluation_triggers": triggers if event["op"] == "REEVALUATE" else []})
        seen_event_ids.add(eid)
        seen_evidence.update(refs)
        context, version, last_at = ctx, ver, at

    return {
        "schema": UTILITY_SCHEMA, "scope": scope, "candidate_id": candidate_id,
        "history_sha256": history_hash, "phase": phase, "weight": weight,
        "policy": {"initial_weight": initial_weight, "weight_min": weight_min,
                   "weight_max": weight_max, "eta_plus": eta_plus, "eta_minus": eta_minus,
                   "revisit_after_seconds": revisit_after_seconds},
        "context_sha256": context, "version": version, "last_at": last_at,
        "transitions": transitions, "failure_history": failures,
        "seen_evidence_sha256": sorted(seen_evidence), "retention_required": True,
        "execution_authorized": False, "production_integration": False,
        "promotion_authorized": False, "write_action": None,
    }


def utility_review_target(state: Mapping[str, Any], *, context_sha256: str,
                          version: str, evidence_sha256: list[str], at: int) -> dict[str, Any]:
    """Read-only eligibility for existing route_learning, not another queue."""
    if (not isinstance(state, Mapping) or state.get("schema") != UTILITY_SCHEMA
            or not _utility_hash(context_sha256) or not isinstance(version, str) or not version.strip()
            or type(at) is not int or at < 0 or not isinstance(evidence_sha256, list)
            or len(evidence_sha256) > 32 or not all(_utility_hash(ref) for ref in evidence_sha256)):
        raise ValueError("utility_review_target_invalid")
    revisit_after_seconds = state["policy"]["revisit_after_seconds"]
    last = state.get("last_at")
    if last is not None and at < last:
        raise ValueError("utility_time_regression")
    triggers = []
    if set(evidence_sha256) - set(state["seen_evidence_sha256"]):
        triggers.append("NEW_EVIDENCE")
    if last is not None and context_sha256 != state["context_sha256"]:
        triggers.append("NEW_CONTEXT")
    if last is not None and version != state["version"]:
        triggers.append("NEW_VERSION")
    if last is not None and at - last >= revisit_after_seconds:
        triggers.append("PERIODIC_REVIEW")
    if state["phase"] == "PENDING" and last is None:
        triggers.append("UNREVIEWED")
    target = None
    if triggers:
        target = {"candidate_id": state["candidate_id"],
                  "source_kind": ("internal_failure" if state["phase"] in {"FAILED", "PENDING"}
                                  and state["failure_history"] else "internal_metric"),
                  "observation": {"evidence": [row["packet_sha256"] for row in state["failure_history"]]
                                              + list(evidence_sha256)},
                  "reason": ",".join(triggers)}
    return {"target": target, "triggers": triggers, "execution_authorized": False, "write_action": None}


def project_reviewed_claim_core(
    claims: list[dict[str, Any]], evidence_context: list[Any], *,
    scope: str, context_sha256: str, version: str,
    mandatory_ids: list[str], review_histories: Mapping[str, Any],
    max_optional: int = 4,
) -> dict[str, Any]:
    """Rank optional *reviewed* roots, then reuse mandatory dependency closure.

    Peer/unknown/failed claims required by the task or a counterexample are
    never filtered out by utility. Caller-supplied pinned histories refer to
    the exact normalized claim content key; old context/version is pending.
    """
    from .neuro_symbolic_claims import (
        MAX_CLAIMS, audit_symbolic_claims, claims_from_audit, project_minimal_claim_core,
    )

    if (not _utility_hash(context_sha256) or not isinstance(version, str) or not version.strip()
            or type(max_optional) is not int or not 0 <= max_optional <= MAX_CLAIMS
            or not isinstance(review_histories, Mapping) or len(review_histories) > MAX_CLAIMS):
        raise ValueError("utility_projection_input")
    base = project_minimal_claim_core(claims, evidence_context, required_ids=mandatory_ids)
    if base["status"] not in {"CORE_READY_UNVERIFIED", "CORE_NEEDS_REVIEW"}:
        return {"status": base["status"], "reason": base["reason"], "projection": base,
                "write_action": None, "execution_authorized": False}
    audited = audit_symbolic_claims(claims, evidence_context)
    by_id = {row["claim_id"]: row for row in claims_from_audit(audited)}
    if not set(review_histories).issubset(by_id):
        raise ValueError("utility_projection_unknown_claim")
    states = {}
    partitions = {key: [] for key in ("CORE", "PENDING", "SUBMERGED", "FAILED")}
    scores = []
    required = set(mandatory_ids)
    for cid, claim in sorted(by_id.items()):
        review = review_histories.get(cid)
        if review is None:
            partitions["PENDING"].append(cid)
            continue
        if not isinstance(review, Mapping) or set(review) != {"events", "history_sha256"}:
            raise ValueError("utility_projection_history_schema")
        history = review["events"]
        if not isinstance(history, list) or len(history) > UTILITY_MAX_EVENTS:
            raise ValueError("utility_event_budget")
        content_key = "claim:" + _utility_digest(claim)
        for event in history:
            if not isinstance(event, dict):
                raise ValueError("utility_event_schema")
            if event.get("op") == "REVIEW":
                packet = event.get("packet")
                if not isinstance(packet, Mapping) or packet.get("source_content_key") != content_key:
                    raise ValueError("utility_review_not_bound_to_claim")
        state = replay_candidate_utility(scope=scope, candidate_id=cid, events=history,
                                         expected_history_sha256=review["history_sha256"])
        states[cid] = state
        phase = state["phase"]
        if phase == "CORE" and (state["context_sha256"] != context_sha256
                                or state["version"] != version):
            phase = "PENDING"
        partitions[phase].append(cid)
        if phase == "CORE" and cid not in required:
            scores.append((-state["weight"], cid))
    remaining = MAX_CLAIMS - len(required)
    optional = [cid for _, cid in sorted(scores)[:min(max_optional, remaining)]]
    projection = project_minimal_claim_core(claims, evidence_context,
                                           required_ids=sorted(required | set(optional)))
    return {"status": projection["status"], "projection": projection,
            "partitions": partitions, "selected_optional_ids": optional,
            "mandatory_ids": sorted(required), "states": states,
            "promotion_authorized": False, "execution_authorized": False, "write_action": None}


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "SCHEMA",
    "normalize_observation",
    "route_learning",
    "assess_promotion",
    "validate_packet",
    "make_packet",
    "ingest_video_run",
    "append_packets",
]
