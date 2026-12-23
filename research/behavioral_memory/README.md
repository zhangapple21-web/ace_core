# ACE behavioral memory seed and evaluation

Status: synthetic training seed + fixture-based evaluation contract.
No fine-tuning was performed. No runtime, MemoryIndex, or model write
permissions are added. Behavior is an interface, not proof of the model's
internal state or persistent memory.

Three distinct forms have different verification requirements:

- Procedural prior learned in weights: test independent baseline vs SFT/DPO
  checkpoint on episode-level held-out trajectories. Portable only as rules,
  examples or an authorized model adapter; not an external memory database.
- Working memory carried in the supplied state: inspect cross-turn retention,
  correction and uncertainty. A fresh worker receives a minimized prior
  receipt, not the full conversation. Its hash is computed outside the model.
- Externalized state in returned tokens: explicit atoms, core IDs, conflict
  IDs, checkpoint, decision and uncertainty. The output is not trusted as
  authority, hidden reasoning, or permission for persistent writing.

The experiment uses the existing typed atom schema and the draft #21
least-closed projection. A stable goal constraint must survive compression.
New authorized evidence may change the active checkpoint, rather than be
forced toward an obsolete one. In particular, unresolved contemporaneous
contradiction must remain visible even after HOLD; returning to an earlier
checkpoint must not present outdated information as current. No numerical
confidence or cosine emitted by a model is accepted as measured certainty;
learned probabilities and external behavioral scores should be calibrated
on held-out outcomes if used.

## Files

- `sft.jsonl`: 9 positive cold-turn messages across 3 synthetic episodes.
- `dpo.jsonl`: 9 matched preference pairs. The negative differs by a targeted
  behavior fault (fake write, dropped constraint, stale checkpoint,
  unmarked conflict or inappropriate PASS).
- `holdout.jsonl`: a separate three-turn device-test episode with gold
  receipts kept outside the model prompt. Do not train on this episode.
  Prior state slots in the file are empty, so a runner must replace them
  with the actual minimized prior output using `make_input`.

Regenerate explicitly with:

```sh
python -m ops.behavioral_memory_probe research/behavioral_memory
python -m pytest -q ops/test_behavioral_memory_probe.py
```

These seed samples intentionally use synthetic, public-safe observations with
stable IDs, not any user's private history. The small fixed examples and
exact oracle are a first contract test, not a sufficient data corpus for
meaningful fine-tuning. Export to the target trainer's schema explicitly
rather than assuming all providers accept the same JSONL. Grow a separate
human-reviewed corpus of varied natural-language observations, actual consented
corrections, failure cases and unambiguous policy constraints; hold out entire
task families/episodes before training, not random turns.

## Actual model protocol

For authorized model runs, freeze model/version and budgets. Compare isolated
baseline (no previous state), natural-language prior, and the structured
prior. Use the same observations and independently labeled outcomes. For each
turn send only the relevant prompt and `make_input(episode, turn, actual_prior)`;
retain actual output as the next prior. Score with `score_episode`, which
uses independent fixture references rather than treating a model's previous
mistake as the new ground truth. Do not reveal any `expected` field or previous
gold answer to a held-out model. The test fixture runs no provider. Score on
goals/constraint retention, evidence, conflicts, appropriate correction,
HOLD/INCONCLUSIVE, no write claim; report format errors separately. Also
measure input/output tokens, latency, and human judgment of user value.
Simple cardinality reductions or synthetic oracle passes do not establish
behavioral gains or trained weight change.

The state block is an internal proposal/handoff format. Ordinary users
should still receive natural, appropriately brief answers. The model need not
dump the state block into the user's chat.

## 2026-12-23 conceptual formula/reference cross-check

The later reference expands the behavioral candidate with weighted conflict,
confidence entropy, task-anchor energy, Jaccard alignment, fractional
checkpoint retraction and a breaker. Selectively adopt the measurable
observables, not a new duplicate engine:

- Set overlap and evidence coverage are useful externally computed
  diagnostics. The score now reports Jaccard against the **current independent
  oracle**, retained evidence coverage, conflict precision/recall and atom
  ratio. Undefined denominators stay null. An authorized correction is not
  a failure merely because overlap with the older core falls.
- A normalized distribution of self-reported confidences is not a probability
  distribution over exclusive outcomes. Its Shannon entropy is not the
  historical log-amplitude variance, factual uncertainty, or quality. Using
  it to reduce energy can reward deleting low-confidence contradictions.
- Selecting the higher-confidence member of a contradictory pair does not
  establish it as true. Substring anchor matching can treat a negated
  constraint as a match. Greedy top-K is not proof of minimum core or preserved
  dependencies. Keep typed claims and the verified structural closure.
- Fabricating `evidence="checkpoint"` and `confidence=1.0` on rollback
  invents evidence. Retain original references, preserve UNKNOWN and the
  actual conflict group, and distinguish historical checkpoint from current
  observation. The targeted DPO negative demonstrates this error.
- A fresh breaker per single-turn call that immediately returns a terminal
  receipt cannot detect repeated changes across turns. The dataset exercises
  repeated unsupported change counts and an explicit HOLD. Such counts
  must be supplied/checked externally; a model cannot unilaterally reset them.
- A pre-retraction energy/overlap measurement cannot certify the final core.
  Recompute on the actual returned state. Weighted semantic-energy
  minimization remains a separate hypothesis, not an integrated proof.

No new vector formula or source of truth is inferred from the reference.
