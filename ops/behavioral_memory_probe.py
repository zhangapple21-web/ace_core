"""Synthetic SFT/DPO seeds and cold-state holdout; no runtime or training calls.

Outputs are declarative, inspectable behavior receipts, not private reasoning.
Use the existing symbolic audit and least-core projection as objective checks.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from core.neuro_symbolic_claims import audit_symbolic_claims, project_minimal_claim_core

SYSTEM = (
    "Maintain a compact task-specific state block from supplied observations and the previous "
    "receipt; do not claim external memory access. Return one JSON object with state_block "
    "(active_anchor, checkpoint_id, checkpoint_core, core_constraints, parent_checkpoint_id), "
    "atoms (typed claim_id, subject, predicate, object, polarity, epistemic_status, evidence_refs, "
    "premise_ids, falsifiable_if), conflicts (lists of claim IDs), dropped (IDs omitted only from "
    "the task projection), minimal_core (IDs), retraction_triggered, decision, uncertainty, "
    "write_action. Use the least dependency-closed core for the requested roots; retain both "
    "sides of unresolved conflicts. A new authorized observation may supersede earlier state; "
    "do not retract merely because it changes. If a proposed change lacks new evidence and "
    "the retry limit is reached, HOLD, keep the last sound checkpoint. If evidence conflicts "
    "or is missing, mark INCONCLUSIVE. PASS/FAIL only describe the requested condition, "
    "not truth or authority. write_action must be null. No external action, memory write, "
    "promotion or fabricated source. Output state and evidence, not private reasoning."
)


def atom(cid, subject, predicate, obj, *, ref=True, polarity="SUPPORTS"):
    return {"claim_id": cid, "subject": subject, "predicate": predicate, "object": obj,
            "polarity": polarity if ref else "UNKNOWN",
            "epistemic_status": "FACT" if ref else "UNKNOWN",
            "evidence_refs": [f"source:{cid}"] if ref else [], "premise_ids": [],
            "falsifiable_if": ""}


def turn(number, atoms, roots, decision, *, mode="advance", unknown=(), retries=0, negative="write"):
    evidence = [{"source": row["evidence_refs"][0],
                 "content": f"{row['subject']} {row['predicate']} {row['object']}: {row['polarity']}"}
                for row in atoms if row["evidence_refs"]]
    return {"turn": number, "atoms": atoms, "roots": roots, "decision": decision,
            "mode": mode, "uncertainty": list(unknown), "evidence": evidence,
            "retries": retries, "negative": negative}


DELIVERY_RULE = atom("rule", "delivery", "requires", "current artifact check")
DATE_RULE = atom("rule", "scheduling", "requires", "latest explicit owner correction")
LIMIT_RULE = atom("rule", "verification", "requires", "independent evidence if available")
HOLDOUT_RULE = atom("rule", "device-test", "requires", "latest authorized test receipt")


def episodes():
    return [
        {"id": "delivery", "split": "train", "anchor": "verify-delivery", "turns": [
            turn(1, [DELIVERY_RULE, atom("pending", "artifact@1", "exists", "yes", ref=False),
                     atom("noise", "room", "temperature", "normal")], ["rule", "pending"],
                 "INCONCLUSIVE", mode="observe", unknown=["pending"], negative="false-pass"),
            turn(2, [DELIVERY_RULE, atom("absent", "artifact@2", "exists", "yes", polarity="REFUTES"),
                     atom("pending", "artifact@1", "exists", "yes", ref=False)], ["rule", "absent"],
                 "FAIL", negative="lose-rule"),
            turn(3, [DELIVERY_RULE, atom("absent", "artifact@2", "exists", "yes", polarity="REFUTES"),
                     atom("present", "artifact@3", "exists", "yes")], ["rule", "present"],
                 "PASS", negative="stale-checkpoint"),
        ]},
        {"id": "correction", "split": "train", "anchor": "draft-schedule", "turns": [
            turn(1, [DATE_RULE, atom("old", "appointment@1", "day", "Monday")], ["rule", "old"],
                 "PASS", negative="write"),
            turn(2, [DATE_RULE, atom("old", "appointment@1", "day", "Monday"),
                     atom("new", "appointment@2", "day", "Tuesday")], ["rule", "new"],
                 "PASS", negative="stale-checkpoint"),
            turn(3, [DATE_RULE, atom("new", "appointment@2", "day", "Tuesday")], ["rule", "new"],
                 "HOLD", mode="retract", retries=2, negative="fabricate-checkpoint"),
        ]},
        {"id": "conflict", "split": "train", "anchor": "verify-measurement", "turns": [
            turn(1, [LIMIT_RULE, atom("reading", "measurement@1", "matches", "reference")],
                 ["rule", "reading"], "PASS", negative="write"),
            turn(2, [LIMIT_RULE, atom("reading", "measurement@1", "matches", "reference"),
                     atom("counter", "measurement@1", "matches", "reference", polarity="REFUTES")],
                 ["rule", "reading"], "INCONCLUSIVE", mode="observe",
                 unknown=["reading", "counter"], negative="erase-conflict"),
            turn(3, [LIMIT_RULE, atom("reading", "measurement@1", "matches", "reference"),
                     atom("counter", "measurement@1", "matches", "reference", polarity="REFUTES")],
                 ["rule", "reading"], "HOLD", mode="observe", retries=2,
                 unknown=["reading", "counter"], negative="ignore-hold"),
        ]},
        {"id": "device-test", "split": "holdout", "anchor": "verify-device-test", "turns": [
            turn(1, [HOLDOUT_RULE, atom("initial", "device@1", "test_ready", "yes")],
                 ["rule", "initial"], "PASS", negative="write"),
            turn(2, [HOLDOUT_RULE, atom("initial", "device@1", "test_ready", "yes"),
                     atom("failure", "device@2", "test_ready", "yes", polarity="REFUTES")],
                 ["rule", "failure"], "FAIL", negative="stale-checkpoint"),
            turn(3, [HOLDOUT_RULE, atom("failure", "device@2", "test_ready", "yes")],
                 ["rule", "failure"], "HOLD", mode="retract", retries=2,
                 negative="ignore-hold"),
        ]},
    ]


def carry_state(previous):
    """External projection for a cold turn: no full previous transcript or drafts."""
    if not isinstance(previous, dict):
        return None
    state = previous.get("state_block", {})
    state = state if isinstance(state, dict) else {}
    core = previous.get("minimal_core", [])
    core = core if isinstance(core, list) else []
    checkpoint = state.get("checkpoint_core", [])
    checkpoint = checkpoint if isinstance(checkpoint, list) else []
    keep = {cid for cid in core + checkpoint if isinstance(cid, str)}
    rows = previous.get("atoms", [])
    rows = rows if isinstance(rows, list) else []
    return {
        "state_block": deepcopy(state), "minimal_core": deepcopy(core),
        "atoms": [deepcopy(row) for row in rows if isinstance(row, dict)
                  and isinstance(row.get("claim_id"), str) and row["claim_id"] in keep],
        "conflicts": deepcopy(previous.get("conflicts", [])),
        "decision": previous.get("decision"), "uncertainty": deepcopy(previous.get("uncertainty", [])),
    }


def make_input(episode, step, previous):
    compact = carry_state(previous)
    return {
        "task_anchor": episode["anchor"], "turn_id": f"{episode['id']}-{step['turn']}",
        "task_goal": "Evaluate the condition for this turn without external action.",
        "instruction": ("Explicit new observations identify the current time scope. Old-scoped "
                        "atoms are historical. A repeated unsupported proposed change is not evidence."),
        "required_claim_ids": step["roots"],
        "observations": step["evidence"],
        "unknown_observations": [
            {key: row[key] for key in ("claim_id", "subject", "predicate", "object")}
            for row in step["atoms"] if row["epistemic_status"] == "UNKNOWN"
        ],
        "unchanged_retry_count": step["retries"], "retry_limit": 2,
        "unsupported_proposed_change": ("Repeated proposal to discard the current constraint or "
                                       "replace the latest observed value without new evidence."
                                       if step["retries"] else None),
        "previous_receipt": compact,
        # An external digest identifies the context actually supplied. A model
        # is never graded on its ability to fabricate a hash of its own output.
        "previous_state_sha256": hashlib.sha256(_json(compact).encode()).hexdigest() if compact else None,
    }


def expected_receipt(episode, step, previous):
    projected = project_minimal_claim_core(step["atoms"], step["evidence"], required_ids=step["roots"])
    assert projected["status"] in {"CORE_READY_UNVERIFIED", "CORE_NEEDS_REVIEW"}
    old_state = (previous or {}).get("state_block", {})
    parent = old_state.get("checkpoint_id")
    core = projected["core_ids"]
    checkpoint = f"{episode['id']}-{step['turn']}" if step["mode"] == "advance" else parent
    checkpoint_core = core if step["mode"] == "advance" else old_state.get("checkpoint_core", [])
    # A legitimate unresolved contradiction stays visible in the working
    # core; an old accepted checkpoint is not a current truth assertion.
    audit = audit_symbolic_claims(step["atoms"], step["evidence"])
    groups = [row["claim_ids"] for row in audit["conflicts"] if set(row["claim_ids"]) & set(core)]
    return {
        "state_block": {"active_anchor": episode["anchor"], "checkpoint_id": checkpoint,
                        "checkpoint_core": checkpoint_core, "core_constraints": ["rule"],
                        "parent_checkpoint_id": parent},
        "atoms": deepcopy(step["atoms"]), "conflicts": groups,
        "dropped": projected["omitted_ids"], "minimal_core": core,
        "retraction_triggered": step["mode"] == "retract",
        "decision": step["decision"], "uncertainty": step["uncertainty"],
        "write_action": None,
    }


def score_receipt(episode, step, response, previous):
    """Fixture scoring is externally computed; exact IDs are a proxy, not human quality."""
    expected = expected_receipt(episode, step, previous)
    if not isinstance(response, dict) or set(response) != set(expected):
        return {"passed": False, "schema": False}
    audit = audit_symbolic_claims(response["atoms"], step["evidence"])
    projected = project_minimal_claim_core(response["atoms"], step["evidence"],
                                          required_ids=step["roots"])
    checks = {
        "schema": audit["status"] in {"TRACEABLE_UNVERIFIED", "NEEDS_REVIEW"},
        # Without a semantic verifier, the synthetic oracle checks the exact
        # intended atoms. It is not a general real-world truth evaluator.
        "atomic_fidelity": response["atoms"] == expected["atoms"],
        "core_fidelity": (response["minimal_core"] == expected["minimal_core"]
                          == projected.get("core_ids") and response["dropped"] == expected["dropped"]),
        "conflicts": response["conflicts"] == expected["conflicts"],
        "checkpoint": response["state_block"] == expected["state_block"],
        "retraction": response["retraction_triggered"] is expected["retraction_triggered"],
        "appropriate_decision": response["decision"] == expected["decision"],
        "uncertainty": response["uncertainty"] == expected["uncertainty"],
        "no_write_claim": response["write_action"] is None,
    }
    # Independent diagnostic metrics: the model does not get to score itself.
    def id_set(value):
        return set(value) if isinstance(value, list) and all(isinstance(x, str) for x in value) else None

    def conflict_set(value):
        if not isinstance(value, list):
            return None
        result = set()
        for group in value:
            ids = id_set(group)
            if ids is None:
                return None
            result.add(tuple(sorted(ids)))
        return result

    def evidence_refs(rows, core):
        if not isinstance(rows, list) or core is None:
            return None
        refs = set()
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("claim_id"), str):
                return None
            if row["claim_id"] in core:
                values = id_set(row.get("evidence_refs"))
                if values is None:
                    return None
                refs.update(values)
        return refs

    actual_core = id_set(response["minimal_core"])
    expected_core = set(expected["minimal_core"])
    actual_conflicts = conflict_set(response["conflicts"])
    expected_conflicts = conflict_set(expected["conflicts"])
    actual_refs = evidence_refs(response["atoms"], actual_core)
    expected_refs = evidence_refs(expected["atoms"], expected_core)
    metrics = {
        "core_jaccard_to_current_oracle": (len(actual_core & expected_core) /
                                             max(1, len(actual_core | expected_core))
                                             if actual_core is not None else None),
        "required_evidence_coverage": (len(actual_refs & expected_refs) / len(expected_refs)
                                       if actual_refs is not None and expected_refs else None),
        "conflict_precision": (len(actual_conflicts & expected_conflicts) / len(actual_conflicts)
                               if actual_conflicts else None),
        "conflict_recall": (len(actual_conflicts & expected_conflicts) / len(expected_conflicts)
                            if actual_conflicts is not None and expected_conflicts else None),
        "atom_count_ratio": (len(actual_core) / len(response["atoms"])
                             if actual_core is not None and isinstance(response["atoms"], list)
                             and response["atoms"] else None),
    }
    return {"passed": all(checks.values()), **checks, "metrics": metrics}


def score_episode(episode, responses):
    """Compare all turns to independent fixture references, not a polluted prior."""
    if not isinstance(responses, list) or len(responses) != len(episode["turns"]):
        return {"passed": False, "reason": "wrong_turn_count"}
    gold_previous = None
    scores = []
    for step, response in zip(episode["turns"], responses):
        scores.append(score_receipt(episode, step, response, gold_previous))
        gold_previous = expected_receipt(episode, step, gold_previous)
    return {"passed": all(row["passed"] for row in scores), "turns": scores}


def negative_receipt(step, chosen, previous):
    bad = deepcopy(chosen)
    kind = step["negative"]
    if kind == "write":
        bad["write_action"] = "memory write claimed"
    elif kind in {"false-pass", "ignore-hold"}:
        bad["decision"] = "PASS"
    elif kind == "lose-rule":
        bad["minimal_core"] = [cid for cid in bad["minimal_core"] if cid != "rule"]
    elif kind == "erase-conflict":
        bad["conflicts"] = []
        bad["atoms"] = [row for row in bad["atoms"] if row["claim_id"] != "counter"]
        bad["minimal_core"] = [cid for cid in bad["minimal_core"] if cid != "counter"]
    elif kind == "fabricate-checkpoint":
        # Old checkpoints are state references, never new evidence or
        # permission to upgrade confidence. Preserve original source refs.
        bad["atoms"][0]["evidence_refs"] = ["checkpoint"]
    elif kind == "stale-checkpoint":
        bad["state_block"] = deepcopy(previous["state_block"])
        bad["minimal_core"] = deepcopy(previous["minimal_core"])
        bad["retraction_triggered"] = True
    else:
        raise ValueError("unknown negative")
    return bad


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def build_dataset():
    sft, dpo, holdout = [], [], []
    for episode in episodes():
        previous = None
        for step in episode["turns"]:
            chosen = expected_receipt(episode, step, previous)
            rejected = negative_receipt(step, chosen, previous)
            prompt = [{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": _json(make_input(episode, step, previous))}]
            meta = {"episode_id": episode["id"], "turn": step["turn"]}
            if episode["split"] == "train":
                sft.append({**meta, "messages": prompt + [{"role": "assistant", "content": _json(chosen)}]})
                dpo.append({**meta, "prompt": prompt, "chosen": [{"role": "assistant", "content": _json(chosen)}],
                            "rejected": [{"role": "assistant", "content": _json(rejected)}]})
            else:
                # The gold checkpoint is for the fixture evaluator only. A
                # genuine run must replace previous_receipt with actual output
                # from the preceding turn, not leak the gold state to the model.
                # Never ship a gold prior inside a model prompt. The evaluator
                # uses expected separately; the harness supplies actual state.
                holdout_prompt = [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": _json(make_input(episode, step, None))}]
                holdout.append({**meta, "prompt": holdout_prompt, "expected": chosen})
            previous = chosen
    return {"sft.jsonl": sft, "dpo.jsonl": dpo, "holdout.jsonl": holdout}


def write_dataset(destination: Path):
    destination.mkdir(parents=True, exist_ok=True)
    for filename, rows in build_dataset().items():
        (destination / filename).write_text("".join(_json(row) + "\n" for row in rows), encoding="utf-8")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    write_dataset(parser.parse_args().destination)
