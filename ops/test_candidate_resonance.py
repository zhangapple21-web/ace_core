from copy import deepcopy
import hashlib

from core.neuro_symbolic_claims import project_candidate_resonance
from core.cognitive_handoff import start_handoff
from ops.behavioral_memory_probe import atom


def claim(cid="x", *, polarity="SUPPORTS", ref="src:shared", subject="device", pred="ready", obj="yes"):
    row = atom(cid, subject, pred, obj, polarity=polarity, ref=ref is not None)
    if ref is not None:
        row["evidence_refs"] = [ref]
    return row


def run(drafts, *, origins=None, refs=None, roots=("a:x",)):
    evidence = sorted({ref for rows in drafts.values() for row in rows for ref in row["evidence_refs"]})
    return project_candidate_resonance(
        drafts, [{"source": ref, "kind": "observation"} for ref in evidence],
        candidate_lineages=origins or {key: key for key in drafts},
        evidence_lineages=refs or {}, required_ids=list(roots))


def test_same_local_id_counterevidence_survives_many_to_one():
    drafts = {"a": [claim()], "b": [claim()], "c": [claim()],
              "d": [claim(polarity="REFUTES", ref="src:counter")]}
    before = deepcopy(drafts)
    result = run(drafts, origins={"a":"shared-model", "b":"shared-model",
                                  "c":"third-model", "d":"counter-model"},
                 refs={"src:shared":"source-A", "src:counter":"source-B"})
    assert result["status"] == "CORE_NEEDS_REVIEW"
    assert result["conflicts"] == [["a:x", "b:x", "c:x", "d:x"]]
    support = next(group for group in result["groups"] if group["polarity"] == "SUPPORTS")
    assert support["candidate_lineage_count"] == 2
    assert support["declared_evidence_lineage_count"] == 1
    assert result["write_action"] is None and not result["promotion_authorized"]
    assert drafts == before


def test_single_draft_not_resonance_and_unknown_retained():
    only = run({"a":[claim()]})
    assert only["resonance"] is None and only["comparable_pairs"] == 0
    result = run({"a":[claim()], "b":[claim(ref=None)], "c":[]})
    assert result["status"] == "CORE_NEEDS_REVIEW"
    assert result["unknown_core_ids"] == ["b:x"]
    assert result["core_ids"] == ["a:x", "b:x"]
    assert result["resonance"] is None
    assert result["abstaining_lineages"] == ["b", "c"]


def test_duplicated_sources_do_not_count_as_independent():
    result = run({"a":[claim(ref="copy-A")], "b":[claim(ref="copy-B")]},
                 refs={"copy-A":"same-document", "copy-B":"same-document"})
    assert result["resonance"] == 1 and result["diversity"] == 0
    assert result["groups"][0]["declared_evidence_lineage_count"] == 1
    assert result["truth_status"] == "UNVERIFIED"
    assert result["status"] == "CORE_READY_UNVERIFIED"


def test_failure_can_be_reassessed_and_unselected_conflict_is_preserved():
    drafts = {"a":[claim(), claim("f", subject="trial", obj="works", polarity="REFUTES")],
              "b":[claim("f", subject="trial", obj="works")]}
    result = run(drafts)
    assert result["core_ids"] == ["a:x"]
    assert result["deferred_ids"] == ["a:f", "b:f"]
    assert result["deferred_conflicts"] == [["a:f", "b:f"]]
    assert sum(g["disposition"] == "DEFER_CONFLICT_REASSESSABLE" for g in result["groups"]) == 2
    next_result = run(drafts, roots=["a:f"])
    assert next_result["status"] == "CORE_NEEDS_REVIEW"
    assert next_result["core_ids"] == ["a:f", "b:f"]


def test_lesser_support_dependency_variant_retained():
    premise = claim("p", subject="artifact", pred="exists")
    target = claim("x")
    target["epistemic_status"] = "INFERENCE"
    target["premise_ids"] = ["p"]
    counter = claim("p", subject="artifact", pred="exists", polarity="REFUTES")
    result = run({"a":[target, premise], "b":[counter],
                  "c":[claim("p", subject="artifact", pred="exists")]})
    assert result["core_ids"] == ["a:p", "a:x", "b:p", "c:p"]
    assert result["conflicts"] == [["a:p", "b:p", "c:p"]]


def test_bad_origin_or_invalid_draft_cannot_be_laundered():
    bad = claim("p")
    bad["premise_ids"] = ["a:x"]
    bad["epistemic_status"] = "INFERENCE"
    result = run({"a":[claim()], "b":[bad]})
    assert result["status"] == "FAIL" and result["reason"] == "invalid_candidate"
    result = run({"a":[claim()], "b":[claim()]}, origins={"a":"a"})
    assert result["status"] == "FAIL"
    result = run({"a":[claim()]}, roots=["a:missing"])
    assert result["status"] == "FAIL"


def test_namespaced_equivalent_aliases_invariant_to_candidate_order():
    drafts = {"a":[claim(subject=" Device ")], "b":[claim(subject="device")]}
    first, second = run(drafts), run(dict(reversed(list(drafts.items()))))
    assert first == second
    assert first["core_ids"] == ["a:x", "b:x"]
    assert first["resonance"] == 1


def test_projection_feeds_existing_cold_handoff_without_deleting_counter():
    identity = claim("identity", subject="owner", pred="prefers", obj="brief",
                     ref="src:owner")
    drafts = {"a":[identity, claim()], "b":[claim(polarity="REFUTES", ref="src:counter")]}
    result = run(drafts, roots=["a:x", "a:identity"])
    evidence = [{"source": ref, "kind": "observation",
                 "sha256": hashlib.sha256(ref.encode()).hexdigest()}
                for ref in sorted({ref for row in result["core_claims"] for ref in row["evidence_refs"]})]
    packet, digest = start_handoff(scope="synthetic-owner", identity_anchor="owner",
                                   task_anchor="device", identity_roots=["a:identity"],
                                   task_roots=[cid for cid in result["core_ids"] if cid != "a:identity"],
                                   claims=result["core_claims"], evidence=evidence)
    assert packet["conflicts"] == [["a:x", "b:x"]]
    assert packet["status"] == "CORE_NEEDS_REVIEW"
    assert len(digest) == 64
