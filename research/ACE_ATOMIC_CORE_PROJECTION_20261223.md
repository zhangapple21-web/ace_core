# Model-facing atomic claim core projection

Status: bounded, read-only candidate, not production wiring.

The proposed sequence is useful when its mathematical objects are explicit:

```text
typed atomization (existing claim schema)
 -> supplied candidate set and its source audit
 -> expand required claims to include all transitive premises
    and all members of touched opposing-polarity groups
 -> preserve feasibility, then reduce the number of unnecessary atoms
 -> re-audit the candidate subset
 -> HOLD on budget/recheck failure, retain original audited checkpoint
 -> source-bound scalar/ID receipt
```

The actual model-driven semantic atomization and candidate generation are
upstream. This algorithm does not create or validate new semantic content.
It reuses `core/neuro_symbolic_claims.py` and its existing claim schema and
conflict audit, rather than establishing a competing claim store.

## Least core and potential

Let C be the source set of valid typed claims, R the caller's explicit
nonempty goal roots, P(a) the premises of atom a, and G(a) all members of
its opposing-polarity group (if any). Define
T(S) = S union R union (union of P(a) and G(a) for each a in S).
Iterate from R to the least fixed point S*. Any feasible subset containing
R and closed under these obligations must contain S*. Thus S* is the
unique inclusion-minimal and minimum-cardinality set **under these exact
declared constraints**, not a general minimum semantic hitting set.

Use a lexicographic discrete diagnostic potential
(hard violations, atom count). Both full valid checkpoint and successfully
projected set have zero hard violations. Atom count can decrease without
removing a required premise or resolving a contradiction by deleting the
opposition. Unrelated conflicts left outside the task scope are counted
and explicitly not called resolved. This is not the continuous cognitive
field's identity energy U and does not prove factual consistency or model
stability. A fully relevant claim set may have no reduction.

Expansion is monotonic and bounded by 32 atoms at this entry point. There
is no oscillating optimizer in this procedure; its breaker is a finite
round budget and audit failure, not a fabricated dynamic stability claim.
A HOLD returns no partial core and names only the full source checkpoint.
Invalid source audit is FAIL, never made "valid" by selecting fewer rows.
Receipt hashes bind normalized claim contents, not the truth or full bytes
of referenced evidence. Omitted atoms remain in the original source;
compression does not authorize deletion or promotion.

## Acceptance

Tests compare the result to exhaustive feasible subsets for a small graph,
preserve an opposing claim and its dependency, demonstrate a 32-to-4
projection (87.5% atom-count reduction for a synthetic case), preserve
unknown roots, detect bad references, and HOLD on insufficient budget.
Existing symbolic audit and lifecycle tests run unchanged. The current
implementation emits only source and core IDs/hashes and diagnostics, no
raw claim or memory writes. No runtime consumer is enabled.

The natural next consumer is a task-scoped, evidence-linked model handoff
or the semantic-seed pipeline, through existing admitted context only.
Before activation, test on actual candidate sets from independently
verified tasks, measure token savings and retention of goal-critical
evidence versus an uncompressed baseline, and assess real model outputs.
Cardinality reduction is not a measured token saving, quality improvement
or proof of memory compression across an entire chip.
