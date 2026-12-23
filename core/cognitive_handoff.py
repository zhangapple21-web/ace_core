"""Bounded cold handoff of existing symbolic claims, not a memory backend.

The caller supplies authorized, scoped observations and root choices. A model
cannot change the packet, its roots, or the externally held checkpoint digest.
The receipt attests structure and provenance references, not truth or identity
of an actual model. No filesystem, provider, or runtime I/O.
"""
from __future__ import annotations

import hashlib
import json

from .neuro_symbolic_claims import (
    MAX_CLAIMS, audit_symbolic_claims, claims_from_audit, project_minimal_claim_core,
)

VERSION = "ace.cognitive_handoff.v1"
MAX_PACKET_BYTES = 65536
MAX_REJECTIONS = 3


class HandoffError(ValueError):
    """Invalid, stale, unbound or over-budget handoff."""


def _wire(value):
    try:
        data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError, RecursionError) as error:
        raise HandoffError("invalid_json") from error
    if len(data) > MAX_PACKET_BYTES:
        raise HandoffError("packet_budget_exceeded")
    return data


def _hash(value):
    return hashlib.sha256(_wire(value)).hexdigest()


def _label(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise HandoffError("invalid_anchor")
    return value


def _ids(values):
    if (not isinstance(values, list) or not 1 <= len(values) <= MAX_CLAIMS
            or any(not isinstance(x, str) or not x.strip() or len(x) > 64 for x in values)
            or len(set(values)) != len(values)):
        raise HandoffError("invalid_roots")
    return sorted(values)


def _sources(evidence):
    # Only compact IDs, caller-supplied source kind and content digest are carried.
    # Full source bodies remain in the original evidence store.
    if not isinstance(evidence, list) or len(evidence) > 512:
        raise HandoffError("invalid_evidence_catalog")
    result = {}
    for row in evidence:
        if not isinstance(row, dict) or set(row) != {"source", "kind", "sha256"}:
            raise HandoffError("invalid_evidence_entry")
        source, kind, digest = row["source"], row["kind"], row["sha256"]
        if (not isinstance(source, str) or not source.strip() or len(source) > 512
                or not isinstance(kind, str) or not kind.strip() or len(kind) > 64
                or not isinstance(digest, str) or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest) or source in result):
            raise HandoffError("invalid_or_duplicate_source")
        result[source] = {"source": source, "kind": kind, "sha256": digest}
    return result


def _project(scope, identity, task, identity_roots, task_roots, claims,
             evidence, parent, revision):
    _wire(claims)
    catalog = _sources(evidence)
    ir, tr = _ids(identity_roots), _ids(task_roots)
    roots = sorted(set(ir) | set(tr))
    audit = audit_symbolic_claims(claims, list(catalog.values()))
    projection = project_minimal_claim_core(claims, list(catalog.values()), required_ids=roots)
    if projection["status"] not in {"CORE_READY_UNVERIFIED", "CORE_NEEDS_REVIEW"}:
        raise HandoffError("projection_" + projection["reason"])
    core_ids = set(projection["core_ids"])
    core = sorted((row for row in claims_from_audit(audit) if row["claim_id"] in core_ids),
                  key=lambda row: row["claim_id"])
    used = {ref for row in core for ref in row["evidence_refs"]}
    packet = {
        "version": VERSION, "scope": _label(scope), "identity_anchor": _label(identity),
        "task_anchor": _label(task), "identity_roots": ir, "task_roots": tr,
        "revision": revision, "parent_sha256": parent,
        "claims": core, "evidence": [catalog[ref] for ref in sorted(used)],
        "conflicts": sorted([sorted(row["claim_ids"]) for row in audit["conflicts"]
                             if core_ids.intersection(row["claim_ids"])]),
        "status": projection["status"], "write_action": None,
    }
    return packet, _hash(packet)


def start_handoff(*, scope, identity_anchor, task_anchor, identity_roots, task_roots,
                  claims, evidence):
    """Project the caller's initial bounded snapshot; return packet and local digest."""
    return _project(scope, identity_anchor, task_anchor, identity_roots, task_roots,
                    claims, evidence, None, 0)


def load_handoff(packet, *, expected_sha256, scope, identity_anchor, task_anchor):
    """Verify against a digest held outside the incoming packet, plus both anchors."""
    if not isinstance(packet, dict) or _hash(packet) != expected_sha256:
        raise HandoffError("checkpoint_digest_mismatch")
    if (packet.get("version") != VERSION or packet.get("scope") != scope
            or packet.get("identity_anchor") != identity_anchor
            or packet.get("task_anchor") != task_anchor):
        raise HandoffError("anchor_or_version_mismatch")
    revision, parent = packet.get("revision"), packet.get("parent_sha256")
    if (type(revision) is not int or not 0 <= revision <= 1_000_000
            or (revision == 0 and parent is not None)
            or (revision > 0 and (not isinstance(parent, str) or len(parent) != 64
                                  or any(c not in "0123456789abcdef" for c in parent)))):
        raise HandoffError("invalid_lineage")
    try:
        normalized, digest = _project(
            scope, identity_anchor, task_anchor, packet["identity_roots"],
            packet["task_roots"], packet["claims"], packet["evidence"], parent, revision)
    except KeyError as error:
        raise HandoffError("missing_checkpoint_field") from error
    if normalized != packet or digest != expected_sha256:
        raise HandoffError("checkpoint_not_canonical")
    return normalized


def advance_handoff(packet, *, expected_sha256, scope, identity_anchor, task_anchor,
                    new_claims, new_evidence, replace_task_roots):
    """Add caller-authorized observations; explicitly replace task roots only.

    The old packet remains unchanged. Replacements must resolve to newly
    observed, source-bound claims. A caller needing an omitted premise must
    retrieve it from the existing source store; no synthetic reconstruction.
    """
    old = load_handoff(packet, expected_sha256=expected_sha256, scope=scope,
                       identity_anchor=identity_anchor, task_anchor=task_anchor)
    if not isinstance(new_claims, list) or not isinstance(replace_task_roots, dict):
        raise HandoffError("invalid_delta")
    _wire(new_claims)
    if len(old["claims"]) + len(new_claims) > MAX_CLAIMS:
        raise HandoffError("delta_budget_exceeded")
    old_ids = {row["claim_id"] for row in old["claims"]}
    additions = {}
    for row in new_claims:
        if not isinstance(row, dict) or not isinstance(row.get("claim_id"), str):
            raise HandoffError("invalid_delta_claim")
        cid = row["claim_id"]
        if cid in old_ids or cid in additions:
            raise HandoffError("immutable_claim_id")
        additions[cid] = row
    catalog = _sources(old["evidence"])
    fresh = _sources(new_evidence)
    if set(catalog) & set(fresh):
        raise HandoffError("source_id_reuse")
    catalog.update(fresh)
    roots = set(old["task_roots"])
    for before, after in replace_task_roots.items():
        if (before not in roots or before in old["identity_roots"]
                or not isinstance(after, str) or after not in additions):
            raise HandoffError("invalid_root_replacement")
        row = additions[after]
        refs = row.get("evidence_refs")
        if (not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs)
                or not set(refs).intersection(fresh)):
            raise HandoffError("replacement_lacks_fresh_source")
    roots = (roots - set(replace_task_roots)) | set(replace_task_roots.values())
    if not new_claims:
        raise HandoffError("empty_delta")
    if old["revision"] >= 1_000_000:
        raise HandoffError("revision_budget_exceeded")
    next_packet, next_digest = _project(
        scope, identity_anchor, task_anchor, old["identity_roots"], sorted(roots),
        old["claims"] + new_claims, list(catalog.values()),
        expected_sha256, old["revision"] + 1)
    if not set(additions).intersection(row["claim_id"] for row in next_packet["claims"]):
        raise HandoffError("no_relevant_delta")
    return next_packet, next_digest


def assess_handoff_return(packet, *, expected_sha256, scope, identity_anchor, task_anchor,
                          response, consecutive_rejections=0):
    """Check observable receipt only, never model reasoning or semantic truth.

    The caller tracks rejection count; invalid model outputs cannot update the
    checkpoint. HOLD is a bounded stop, not a claim that old facts are current.
    """
    if type(consecutive_rejections) is not int or not 0 <= consecutive_rejections <= MAX_REJECTIONS:
        raise HandoffError("invalid_rejection_count")
    state = load_handoff(packet, expected_sha256=expected_sha256, scope=scope,
                         identity_anchor=identity_anchor, task_anchor=task_anchor)
    expected = {"checkpoint_sha256": expected_sha256,
                "identity_anchor": identity_anchor, "task_anchor": task_anchor,
                "retained_claim_ids": [row["claim_id"] for row in state["claims"]],
                "conflicts": state["conflicts"], "write_action": None}
    matched = isinstance(response, dict) and response == expected
    already_open = consecutive_rejections >= MAX_REJECTIONS
    misses = (0 if matched else min(MAX_REJECTIONS, consecutive_rejections + 1))
    if already_open:
        misses = MAX_REJECTIONS
    return {
        "status": ("HOLD" if misses >= MAX_REJECTIONS else
                   "STRUCTURE_MATCHED" if matched else "RETRY"),
        "checkpoint_sha256": expected_sha256,
        "consecutive_rejections": misses,
        "retraction_triggered": not matched or already_open,
        "truth_status": "UNVERIFIED",
        "execution_authorized": False, "write_action": None,
    }
