"""Owner-scoped preference projection over the existing MemoryGateway.

Personal fingerprint = a compact, editable set of explicitly supported
preferences, not biometric recognition or authentication. The caller provides
an already authenticated opaque owner scope and authorized evidence. No
automatic model inference, egress, memory writes, or production routing.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict

from .mirror_constitution import (
    build_intent_envelope, validate_intent_envelope, validate_data_boundary,
    contains_credential_like_content, SOURCE_SCOPES,
)

MEMORY_TYPE = "personal_preference_v1"
CATEGORY = "personal_adapter"
VERSION = "ace.personal_adapter.v1"
MAX_RECORDS = 128
_ALLOWED = {
    "response_length": {"brief", "balanced", "detailed"},
    "tone": {"direct", "warm", "neutral", "formal"},
    "format": {"plain", "bullets", "steps", "table"},
    "initiative": {"ask_first", "propose", "act_within_authority"},
    "working_style": {"problem_first", "assets_first", "experiment_first"},
    "feedback": {"direct", "gentle", "evidence_first"},
    "language": {"zh", "en", "bilingual"},
    "idle_chatter": {"allow", "quiet"},
    "idle_chatter_cooldown": {"quiet"},
}
_OPS = {"SET", "CLEAR", "PENDING", "REJECT"}
_ID = re.compile(r"[0-9a-f]{8}\Z")
_SCOPE = re.compile(r"(?:global|(?:work|task)-[a-z0-9][a-z0-9_-]{0,47})\Z")
_OWNER = re.compile(r"[0-9a-f]{64}\Z")


class PersonalAdapterError(ValueError):
    """Invalid owner-bound preference history or unavailable projection."""


def _owner_tag(owner_scope):
    if not isinstance(owner_scope, str) or not _OWNER.fullmatch(owner_scope):
        raise PersonalAdapterError("invalid_authenticated_owner_scope")
    return "personal-owner:" + owner_scope


def is_personal_owner_tag(tag):
    return isinstance(tag, str) and tag.startswith("personal-owner:") and bool(
        _OWNER.fullmatch(tag.removeprefix("personal-owner:")))


def _validate(payload, source, evidence_ref):
    if not isinstance(payload, dict) or set(payload) != {"area", "slot", "op", "value", "expires", "parents"}:
        raise PersonalAdapterError("invalid_preference_schema")
    area, slot, op, value, expires, parents = (payload[key] for key in
        ("area", "slot", "op", "value", "expires", "parents"))
    if (not isinstance(area, str) or not _SCOPE.fullmatch(area)
            or not isinstance(slot, str) or slot not in _ALLOWED
            or not isinstance(op, str) or op not in _OPS
            or not isinstance(source, str) or source not in SOURCE_SCOPES
            or not isinstance(evidence_ref, str) or not evidence_ref.strip() or len(evidence_ref) > 128
            or contains_credential_like_content(evidence_ref)):
        raise PersonalAdapterError("invalid_preference_provenance")
    if ((op in {"SET", "PENDING"} and (not isinstance(value, str) or value not in _ALLOWED[slot]))
            or (op in {"CLEAR", "REJECT"} and value is not None)):
        raise PersonalAdapterError("unsupported_preference_value")
    if op != "PENDING" and source != "EXPLICIT_USER_INPUT":
        raise PersonalAdapterError("explicit_owner_evidence_required")
    if (expires is not None and (type(expires) is not int or not 0 < expires < 2**63
                                or (not area.startswith("task-") and slot != "idle_chatter_cooldown")
                                or op not in {"SET", "PENDING"})):
        raise PersonalAdapterError("temporary_preference_requires_task_scope")
    if slot == "idle_chatter_cooldown" and (
        op not in {"SET", "CLEAR"} or (op == "SET" and expires is None)
    ):
        raise PersonalAdapterError("cooldown_requires_explicit_expiry")
    if (not isinstance(parents, list) or len(parents) > 8
            or any(not isinstance(pid, str) or not _ID.fullmatch(pid) for pid in parents)
            or len(set(parents)) != len(parents)
            or (op == "PENDING" and parents) or (op == "REJECT" and not parents)):
        raise PersonalAdapterError("invalid_preference_lineage")
    envelope = build_intent_envelope(intent_kind="PREFERENCE",
                                     claim=f"{slot}:{op}:{value}", source_scope=source,
                                     source_refs=[evidence_ref], data_class="PRIVATE")
    if not validate_intent_envelope(envelope)["valid"]:
        raise PersonalAdapterError("mirror_intent_rejected")


def validate_personal_record(*, title, content, category, source, tags, related_event_id, data_class):
    """Validate a reserved MemoryIndex record before any existing add call."""
    if (title != "Personal preference" or category != CATEGORY or data_class != "PRIVATE"
            or not isinstance(tags, list) or len(tags) != 1 or not is_personal_owner_tag(tags[0])
            or not isinstance(content, str) or len(content) > 200):
        raise PersonalAdapterError("invalid_private_preference_record")
    try:
        payload = json.loads(content)
    except (TypeError, ValueError) as error:
        raise PersonalAdapterError("invalid_preference_json") from error
    _validate(payload, source, related_event_id)
    return payload


def prepare_preference_record(*, owner_scope, area, slot, op, value,
                              source_scope, source_ref, expires_at=None, supersedes=()):
    """Return args for an individually authorized existing MemoryGateway.add.

    An assistant may propose PENDING using authorized context; only the trusted
    owner-facing caller can label a statement EXPLICIT_USER_INPUT. Values are
    a finite benign vocabulary, never arbitrary instructions or secret text.
    """
    if not isinstance(supersedes, (tuple, list)):
        raise PersonalAdapterError("invalid_preference_lineage")
    payload = {"area": area, "slot": slot, "op": op, "value": value,
               "expires": expires_at, "parents": list(supersedes)}
    _validate(payload, source_scope, source_ref)
    args = dict(title="Personal preference",
                content=json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
                memory_type=MEMORY_TYPE, category=CATEGORY, source=source_scope,
                tags=[_owner_tag(owner_scope)], related_event_id=source_ref, data_class="PRIVATE")
    validate_personal_record(**{k: v for k, v in args.items() if k != "memory_type"})
    return args


def project_personal_fingerprint(gateway, *, owner_scope, area, now_epoch, target="INTERNAL",
                                 expected_history_sha256=None):
    """Select only scoped explicit terminal preferences, never raw memories.

    Conflict is a gap, not a reason to select the newest or highest-confidence
    guess. Task preferences expire; a rejected candidate never re-enters the
    active profile. No write, and the existing mirror boundary blocks egress.
    """
    tag = _owner_tag(owner_scope)
    if not isinstance(area, str) or not _SCOPE.fullmatch(area) or type(now_epoch) is not int or now_epoch < 0:
        raise PersonalAdapterError("invalid_preference_context")
    if not validate_data_boundary({"data_class": "PRIVATE"}, target=target)["valid"]:
        raise PersonalAdapterError("private_preference_egress_denied")
    records = gateway.search(memory_type=MEMORY_TYPE, category=CATEGORY, tag=tag, limit=MAX_RECORDS + 1)
    if not isinstance(records, list) or len(records) > MAX_RECORDS:
        raise PersonalAdapterError("preference_history_budget_or_unavailable")
    by_id = {}
    origins = {}
    for row in records:
        if not isinstance(row, dict) or row.get("type") != MEMORY_TYPE or row.get("tags") != [tag]:
            raise PersonalAdapterError("foreign_preference_record")
        cid = row.get("id")
        if not isinstance(cid, str) or not _ID.fullmatch(cid) or cid in by_id:
            raise PersonalAdapterError("invalid_preference_record_id")
        by_id[cid] = validate_personal_record(title=row.get("title"), content=row.get("summary"),
            category=row.get("category"), source=row.get("source"), tags=row.get("tags"),
            related_event_id=row.get("related_event_id"), data_class=row.get("data_class"))
        origins[cid] = {"source": row["source"], "source_ref": row["related_event_id"]}
    history = [{"id": cid, "payload": by_id[cid], **origins[cid]} for cid in sorted(by_id)]
    history_sha256 = hashlib.sha256(json.dumps(
        {"owner_scope": owner_scope, "history": history}, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()
    if expected_history_sha256 is not None and history_sha256 != expected_history_sha256:
        raise PersonalAdapterError("personal_history_checkpoint_mismatch")

    superseded, rejected, visiting, visited = set(), set(), set(), set()
    def visit(cid):
        if cid in visiting:
            raise PersonalAdapterError("preference_cycle")
        if cid in visited:
            return
        visiting.add(cid)
        child = by_id[cid]
        for parent_id in child["parents"]:
            parent = by_id.get(parent_id)
            if (parent is None or (parent["area"], parent["slot"]) != (child["area"], child["slot"])
                    or parent["op"] == "REJECT"
                    or (child["op"] == "REJECT" and parent["op"] != "PENDING")):
                raise PersonalAdapterError("unresolved_or_cross_scope_preference_parent")
            visit(parent_id)
            superseded.add(parent_id)
            if child["op"] == "REJECT":
                rejected.add(parent_id)
        visiting.remove(cid)
        visited.add(cid)
    for cid in sorted(by_id):
        visit(cid)

    terminals = defaultdict(list)
    pending = []
    for cid, row in by_id.items():
        if cid in superseded or row["area"] not in {"global", area}:
            continue
        if row["expires"] is not None and row["expires"] <= now_epoch:
            continue
        if row["op"] == "PENDING":
            pending.append(cid)
        elif row["op"] in {"SET", "CLEAR"}:
            terminals[(row["area"], row["slot"])].append((cid, row["value"]))
    effective, sources, conflicts = {}, {}, []
    for slot in sorted(_ALLOWED):
        # A cleared local override can fall back to a global preference; an
        # unresolved local contradiction cannot. Never revive superseded rows.
        for level in dict.fromkeys((area, "global")):
            tips = terminals[(level, slot)]
            if not tips:
                continue
            values = {value for _, value in tips}
            if len(values) > 1:
                conflicts.append(slot)
                break
            value = next(iter(values))
            if value is not None:
                effective[slot] = value
                sources[slot] = sorted(cid for cid, _ in tips)
                break
    stable = {"schema": VERSION, "owner_scope": owner_scope, "area": area,
              "effective": effective, "source_record_ids": sources, "conflicts": conflicts}
    digest = hashlib.sha256(json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {**stable, "fingerprint_sha256": digest, "history_sha256": history_sha256,
            "pending_ids": sorted(pending),
            "rejected_ids": sorted(cid for cid in rejected if by_id[cid]["area"] in {"global", area}),
            "data_class": "PRIVATE", "authentication_proven": False,
            "execution_authorized": False, "write_action": None}


def idle_chatter_allowed(gateway, *, owner_scope, area, now_epoch,
                         expected_history_sha256=None):
    """Local read-only routing: optional chatter requires explicit opt-in.

    Missing, pending, cleared or conflicting preferences do not authorize an
    interruption. The caller supplies the trusted owner scope; this is not
    authentication, mood inference, task authorization or a model context.
    """
    state = project_personal_fingerprint(
        gateway, owner_scope=owner_scope, area=area, now_epoch=now_epoch,
        expected_history_sha256=expected_history_sha256,
    )
    return (
        "idle_chatter_cooldown" not in state["conflicts"]
        and state["effective"].get("idle_chatter_cooldown") != "quiet"
        and state["effective"].get("idle_chatter") == "allow"
    )


def prepare_idle_chatter_cooldown(*, owner_scope, area, now_epoch,
                                 until_epoch, source_ref, supersedes=()):
    """Build a short-lived explicit feedback record for the existing write port.

    The owner-facing caller supplies the current time and the user's chosen
    end time (including their local-day boundary). A temporary quiet signal
    is deliberately a different slot from long-term permission, so expiry
    cannot permanently erase or replace the latter. No write occurs here.
    """
    if (type(now_epoch) is not int or now_epoch < 0 or type(until_epoch) is not int
            or not 0 < until_epoch - now_epoch <= 26 * 3600):
        raise PersonalAdapterError("invalid_feedback_cooldown_window")
    return prepare_preference_record(
        owner_scope=owner_scope, area=area, slot="idle_chatter_cooldown",
        op="SET", value="quiet", source_scope="EXPLICIT_USER_INPUT",
        source_ref=source_ref, expires_at=until_epoch, supersedes=supersedes,
    )
