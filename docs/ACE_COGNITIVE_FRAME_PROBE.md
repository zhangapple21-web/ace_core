# ACE model-facing cognitive frame: open-slot probe (v1)

**Status:** sandbox candidate, not a production capability claim.

R1's model-facing pseudocode has a distinct purpose from executable source:
a compact description of relationships, goals, state and transition rules that
a model can interpret with its own general abilities. Intentional incompleteness
is valuable: stable shared structure leaves the individual's preferences and
experience open to development. An empty slot is not an invitation to invent
a memory or apply somebody else's preferences.

ACE already has a model-facing handoff in `core/worker_capsule.py`, contextual
facts and competing hypotheses in `core/contextual_state_packet.py`, and the
isolated model adapter in `core/free_zone_model_research.py`. Do not add a
second runtime, persona engine, memory store or governance layer just to
implement this idea. The probe reuses the existing adapter, without changing
the worker or production memory path.

## Trial

`ops/cognitive_frame_probe.py` supplies four synthetic histories: two different
users' preferences, a new user without a learned style, and an explicit
correction. Each receives the same goal and response contract in three arms:
baseline, plain prose rules, and semantically equivalent compact pseudocode.
The blank slot remains unknown; neutral wording is a fallback, not memory.
The current goal is stable while the style may change from evidence.

```python
# In an authorized, isolated experiment, supply an existing pool.
from ops.cognitive_frame_probe import run_probe

report = run_probe(pool, selected_model=approved_provider_model)
```

A run performs at most 12 pinned turns with a 256-output-token cap per turn.
Repeat on separately authorized models and rotate arm order to reduce ordering
effects. No call occurs when the module is imported; no automatic selection,
production writes, task creation or promotion. The synthetic episodes contain
no real user history. The receipt keeps the prior user-message hash and adds a
declared request-context hash covering the system frame, response contract,
role, pinned model and token limit. Provider-side hidden context is not known.

## Interpret the evidence

Measure style selection, source ownership and recency, explicit unknown
retention, and preservation of the requested deliverable. Report failed and
unscored turns separately, alongside usage and latency. Score only the
retained structured items, not hidden reasoning or unretained raw output.
A transport fixture verifies the mechanics, not the value of pseudocode.
For promotion, require repeated real-model comparisons, holdout scenarios,
human evaluation of naturalness and user satisfaction, and no regression in
authorization or factual accuracy. An equal or worse result is useful
negative evidence; do not force a pseudocode win. No claim of native model
memory, consciousness or control of model internals is made.
