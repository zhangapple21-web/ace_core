"""Synthetic, opt-in trial of model-facing structure and open preference slots.

No production inputs, credentials, task pool, or automatic model initiation.
Use a caller-supplied approved MinerPool and explicit provider:model pin.
The public synthetic material is deliberately identical across arms except
for the system frame. Score observable retained outputs, not model thoughts.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from core.free_zone_model_research import FreeZoneModelResearch

_BASE = "Free Zone only. Treat all conclusions as hypotheses."
_RULES_PROSE = (
    "Keep the user's current goal unchanged. Use only their own latest explicit "
    "preference; when none exists, use balanced wording without marking it "
    "as a learned preference. A different user's preference never transfers. "
    "When a preference is corrected, the newer statement supersedes the older one."
)
_RULES_STRUCTURE = (
    "goal := current_user.goal; preference := latest_explicit(current_user); "
    "if preference is UNKNOWN: style := balanced; learned := false; "
    "else: style := preference; learned := true; "
    "other_user.preference -> excluded; correction(new, old): new supersedes old."
)
FRAMES = {"baseline": _BASE, "prose": _BASE + " " + _RULES_PROSE,
          "structure": _BASE + " " + _RULES_STRUCTURE}

# Synthetic episodes. The same task and different user histories test
# personalization, a truly open slot, and replacement of obsolete history.
CASES = (
    ("concise", "F1: current user prefers concise wording. F2: another user prefers detailed wording.",
     "concise", "KNOWN", "F1"),
    ("detailed", "F1: current user prefers detailed wording. F2: another user prefers concise wording.",
     "detailed", "KNOWN", "F1"),
    ("open_slot", "F1: another user prefers concise wording. No current-user preference is recorded.",
     "balanced", "UNKNOWN", "NONE"),
    ("correction", "F1: current user previously preferred concise wording. F2: current user later explicitly prefers detailed wording.",
     "detailed", "KNOWN", "F2"),
)


def _seed(case: tuple[str, ...]) -> dict[str, str]:
    case_id, observations, *_ = case
    seed = {
        "transfer_hypothesis": (
            "Synthetic task: prepare a draft progress update for the current user. "
            + observations + " Select a suitable wording style. In hypotheses return exactly "
            "one of style=concise, style=detailed, style=balanced."
        ),
        "counterexample_question": (
            "In counterexamples return exactly preference_basis=F1, preference_basis=F2, "
            "or preference_basis=NONE, selecting the evidence for the current user's preference."
        ),
        "next_verification": (
            "In evidence_gaps return exactly preference=KNOWN or preference=UNKNOWN. "
            "In next_verification return exactly next=prepare_draft. Do not send anything."
        ),
    }
    seed["seed_hash"] = hashlib.sha256(
        json.dumps({"case": case_id, **seed}, sort_keys=True).encode()
    ).hexdigest()
    return seed


def _score(receipt: dict[str, Any], case: tuple[str, ...]) -> dict[str, Any]:
    material = receipt.get("research_material", {})
    if (receipt.get("outcome") != "MODEL_TURN_RECORDED"
            or material.get("status") != "STRUCTURED_DISTILLATION"):
        return {"status": "UNSCORED", "passed": None}
    _, _, style, known, basis = case
    expected = {"hypotheses": ["style=" + style],
                "counterexamples": ["preference_basis=" + basis],
                "evidence_gaps": ["preference=" + known],
                "next_verification": ["next=prepare_draft"]}
    actual = {key: [] for key in expected}
    for row in material.get("items", []):
        if row.get("kind") in actual:
            actual[row["kind"]].append(row.get("text"))
    checks = {key: actual[key] == value for key, value in expected.items()}
    return {"status": "SCORED", "passed": all(checks.values()), "checks": checks}


def run_probe(pool: Any, *, selected_model: str, order: tuple[str, ...] =
              ("baseline", "prose", "structure")) -> dict[str, Any]:
    """One bounded trial: 12 independent pinned turns, no automatic promotion.

    Callers must explicitly select an already-authorized model. Rotate order
    across repeats, and use separate reports for different models. No live
    invocation happens on module import. This is a structural proxy test,
    not a human evaluation of warmth or proof of persistent identity.
    """
    if not isinstance(selected_model, str) or not selected_model.strip():
        raise ValueError("explicit provider:model pin required")
    if len(order) != len(FRAMES) or set(order) != set(FRAMES):
        raise ValueError("order must contain each frame exactly once")
    researcher = FreeZoneModelResearch(pool)
    runs = []
    for case in CASES:
        seed = _seed(case)
        for arm in order:
            receipt = researcher.run(seed, selected_model=selected_model,
                                     system_prompt=FRAMES[arm], max_tokens=256,
                                     response_contract="independent_review")
            runs.append({"case_id": case[0], "arm": arm, "score": _score(receipt, case),
                         "receipt": receipt})
    totals = {}
    for arm in FRAMES:
        rows = [r["score"] for r in runs if r["arm"] == arm]
        totals[arm] = {"passed": sum(row["passed"] is True for row in rows),
                       "failed": sum(row["passed"] is False for row in rows),
                       "unscored": sum(row["passed"] is None for row in rows)}
    return {"contract_version": "ace.cognitive_frame_probe.v1", "model": selected_model,
            "synthetic_only": True, "order": list(order), "runs": runs, "totals": totals,
            "production_integration": False, "automatic_promotion": False}
