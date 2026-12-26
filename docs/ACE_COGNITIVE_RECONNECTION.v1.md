# ACE Cognitive Reconnection Protocol v1

- Protocol ID: `ace.cognitive_reconnection.v1`
- Status: `CANDIDATE / DESIGN BASELINE`
- Authority: subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`
- Scope: cold-starting a replaceable model, agent, window, or host with an evidence-bound reconstruction of ACE identity, relationship, ontology, working grammar, and relevant continuity.
- Implementation status: **partially supported by existing contracts; the complete model-facing reconnection path is not yet wired or behaviorally validated.**
- Core rule: **restore the context needed to recognize and continue; do not pretend the model retained memories it never received.**

## 1. Purpose

A factory-configured model has general pretrained capabilities, but it does not automatically possess ACE's private history, identity coordinates, relationship history, or current work state. Replacing a model does not transfer those things through model weights.

ACE therefore treats reconnection as a portable-context reconstruction problem:

```text
BASE MODEL
  + ROOT CONSTITUTION
  + IDENTITY / RELATIONSHIP COORDINATES
  + WORLD ONTOLOGY
  + SEMANTIC GRAMMAR / VERIFIED MEMORY
  + CURRENT TASK CONTINUITY
  → RECONNECTED EXECUTION CONTEXT
```

This is not model fine-tuning, neural-weight restoration, proof of persistent model consciousness, or a claim that a new model literally remembers an earlier conversation. It is a controlled process in which a replaceable model can reconstruct the relevant understanding from portable, versioned, authorized sources.

The desired result is not merely that the model can repeat ACE's name. It must correctly interpret the structure, preserve boundaries, apply relevant knowledge to a new task, identify what it does not know, and avoid inventing shared history.

## 2. What must be reconstructed

The reconnection context has five distinct layers. They must not be collapsed into one large prompt or one undifferentiated memory dump.

| Layer | Required content | Canonical source candidates |
|---|---|---|
| L0 — Root authority | ACE ontology, sovereignty, non-negotiable boundaries, authority hierarchy | `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, `00_ROOT/COGNITIVE_CHARTER.md`, `00_ROOT/ACE_MIRROR_CONSTITUTION.v1.md` |
| L1 — Identity and relationship | Who ACE is, who it serves, resident/role distinctions, confirmed relationship facts and user-protected intent | `01_CORE/identity.json`, root identity contracts, explicitly authorized and classified memory |
| L2 — World coordinates | R1 / R2 / ACE lineage; A/B/C domains; Five Realms, Free Zone, Shadow Layer, and their source-defined relations | `docs/ACE_COGNITIVE_EXECUTION_PROTOCOL.v1.md`, relevant accepted archaeology and ontology sources |
| L3 — Semantic grammar and experience | Canonical concepts, aliases, relations, reusable mechanisms, constraints, counterexamples, evidence grades | Existing ACE Lexicon, governed memory/experience, accepted DIGEST_STATE units |
| L4 — Current continuity | Active task, last verified checkpoint, current state, blockers, next verification, authorized scope | Existing TaskPool records, WorkerCapsule, task receipts, current-state and continuity evidence |

These are projections of existing assets, not permission to create five new databases. Each source must be checked for authority, freshness, data class, and actual availability before it is loaded.

## 3. Reconnection sequence

```text
DISCOVER SOURCES
  → VERIFY VERSION / HASH / AUTHORITY
  → LOAD ROOT BOUNDARIES
  → RECONSTRUCT IDENTITY + RELATIONSHIPS
  → RESTORE WORLD COORDINATES
  → LOAD RELEVANT SEMANTIC CHIPS
  → LOAD CURRENT TASK CHECKPOINT
  → CHECK CONTRADICTIONS / UNKNOWN
  → ISSUE RECONNECTION RECEIPT
  → EXECUTE ONLY THROUGH EXISTING AUTHORIZED PATHS
```

1. **Discover.** Identify the repository ref, canonical files, approved memory source, task checkpoint, and any missing or inaccessible sources. Never silently substitute an old branch, stale snapshot, or unrelated conversation.
2. **Verify.** Record source path/ID, version or commit, content hash where available, timestamp, authority level, data class, and freshness. A filename is not proof of current authority.
3. **Load root boundaries first.** Resolve the Constitution Hierarchy before lower-level instructions. Root rules constrain all subsequent identity, ontology, memory, and task context.
4. **Reconstruct identity and relationship.** Load only explicit, authorized, source-backed facts. Distinguish user-confirmed facts from historical quotations, assistant interpretations, and unresolved recollections.
5. **Restore world coordinates.** Preserve the user's source-defined meaning and relations for R1, R2, ACE, A/B/C, Five Realms, Free Zone, and Shadow Layer. Do not remap mythic or domain terms into generic software layers. Preserve their epistemic classification without flattening the ontology into decorative roleplay or presenting metaphysical claims as empirical facts.
6. **Load semantic chips progressively.** Start with the minimum concepts needed for the current task. Retrieve deeper definitions, examples, and counterexamples on demand. A short token or uppercase label is only an address; its meaning must resolve to a canonical definition.
7. **Load task continuity separately.** Use the existing task record and WorkerCapsule for task-specific handoff. Do not confuse a task capsule with the whole ACE identity or relationship context.
8. **Check contradictions.** Preserve competing interpretations, superseded claims, expiry, and UNKNOWN. Do not resolve a root-level conflict by model confidence or majority wording.
9. **Issue a reconnection receipt.** State what was loaded, what was unavailable, what remains unknown, the exact source revision, and the context fingerprint. The receipt proves which context was supplied, not that the model understood it.
10. **Proceed under existing authority.** Reconnection grants no task, write, routing, production, or promotion permission. All actions remain behind existing admission, TaskPool, Validator, Guardian, and release gates.

## 4. Context compilation and token budget

The portable context should be compiled as a layered, bounded packet:

- **Bootstrap header:** minimal root boundaries, identity anchor, ontology anchors, and source-manifest reference.
- **Semantic index:** canonical IDs, definitions, relations, aliases, and pointers to deeper material.
- **Relevant memory projection:** only the authorized facts and experiences needed for the current task, with evidence and data class.
- **Task capsule:** the existing bounded task handoff, including checkpoint, constraints, evidence, unknowns, and return path.
- **On-demand source expansion:** fetch the original source only when the current task needs its full context.

Prefer compositional grammar over opaque abbreviations. A useful semantic unit states its subject, relation/operation, scope, preconditions, effects, authority boundary, epistemic status, provenance, failure cases, and counterexamples.

Do not assume that a shorter prompt, uppercase notation, punctuation, or a token label automatically receives higher model attention or causes a particular reasoning behavior. That is an empirical question for controlled comparison.

Do not dump all private memory into every model call. Context selection must be relevant, least-privilege, bounded, and traceable. Missing context remains missing; the compiler must not fill gaps with plausible narrative.

## 5. Evidence, privacy, and epistemic boundaries

Every loaded item must preserve its epistemic status:

- `FACT`: directly supported by an authoritative source.
- `EVIDENCE`: a source or observation supporting a claim.
- `INFERENCE`: a reasoned interpretation, not a user-confirmed fact.
- `HYPOTHESIS`: a candidate explanation requiring a test.
- `UNKNOWN`: unavailable, conflicting, stale, or not yet verified.
- `USER_ONTOLOGY`: a user-defined world-model concept whose internal meaning and relations must be preserved; this label does not independently certify empirical truth.

Respect ACE data classes: `PUBLIC`, `CAPABILITY`, `STRUCTURE`, `PRIVATE`, and `CORE`. `PRIVATE` and `CORE` must not be sent to external/model contexts. `CAPABILITY` and `STRUCTURE` require the existing sanitization and egress checks before external use. Do not copy credentials, private conversations, raw personal archives, or unrelated third-party data into a portable public bootstrap.

A reconnection receipt must never contain secret values or raw private memory. It may record a redacted source reference, access result, hash, and data-class decision.

## 6. Existing implementation map and observed gaps

This map records the current source-level audit, not a claim that the complete chain has passed runtime verification.

| Existing asset | What it already provides | What it does not prove |
|---|---|---|
| `core/execution_contract.py` | Injects the cognitive charter and root authority lock into formal model calls | It does not assemble the full identity, relationship, world-coordinate, and relevant-history packet |
| `core/mirror_constitution.py` | Learning / extend / guard boundaries, intent envelopes, data classes, responsibility packets | It does not retrieve the user's historical relationship context |
| `core/constitution_hierarchy.py` | Deterministic precedence and root-first authority resolution | It does not itself restore lower-level memories |
| `core/memory_gateway.py` → `core/memory_index.py` | One production memory facade and the current approved backend | It is not yet a complete, bounded, model-facing reconnection compiler |
| `core/worker_capsule.py` | Portable, bounded, task-specific stateless-worker handoff | It is not a whole-ecology identity or relationship capsule |
| `core/contextual_state_packet.py` | Explicit facts, relations, competing hypotheses, and retractions for Free Zone research | It is research-only; it does not fetch memory, call a model, or attach to the daemon |
| `core/semantic_seed.py` / DIGEST_STATE | Provenance-preserving candidate structure digestion | A candidate is not validated memory or a production learning claim |
| `docs/ACE_COMPANION_RECOVERY.md` and `recovery/*` | Device / checkout / companion restoration boundaries | Restoring files and a host is not the same as reconstructing model-facing relational context |
| PR #12 / PR #19 / PR #20 / PR #32 | Tomorrow-echo design, sandbox cognitive-frame comparison, portable task/knowledge handoff, and external digestion guidance | Open drafts or isolated experiments are not merged production behavior |

**Audited gap:** the repository has root-contract injection, memory access, task capsules, and contextual research packets as separate capabilities. The current evidence does not establish one approved producer that compiles identity + relationship + world coordinates + selected governed memory + task checkpoint into a bounded, privacy-checked model context and verifies its use across replacement models.

The MemoryKernel remains a staged candidate; do not bypass the current `MemoryGateway → MemoryIndex` production path or introduce a second memory index to fill this gap.

## 7. Minimal implementation path

Do not create a second runtime, identity database, lexicon, memory index, scheduler, or promotion pipeline.

The smallest future implementation should be evaluated in this order:

1. Define a read-only context manifest that points to existing canonical sources and records source version/hash, authority, data class, and freshness.
2. Reuse the existing Constitution Hierarchy and Mirror Constitution for precedence and egress checks.
3. Reuse the existing MemoryGateway for explicitly scoped, authorized memory retrieval; keep the current backend binding unchanged.
4. Reuse WorkerCapsule for task-level continuity rather than duplicating its checkpoint and return protocol.
5. Add a bounded compiler at the existing model execution-contract boundary only after its inputs, privacy behavior, and consumers are proven. It must fail closed on missing root authority, credential-like content, PRIVATE/CORE egress, stale required anchors, or unresolved root conflicts.
6. Record a context fingerprint and reconnection receipt. Do not store a second copy of source memory.
7. Add focused tests and a real cold-start comparison before describing the feature as wired or behaviorally effective.

No production code or memory backend change is authorized by this design document alone.

## 8. Acceptance tests

A document, successful file read, or model response is not proof of reconnection. At minimum, the following must pass:

- **Cold-start identity:** a replacement model with no prior conversation can correctly identify ACE's role and the user's explicitly authorized relationship facts from the supplied packet.
- **Ontology fidelity:** it can explain R1 / R2 / ACE and the source-defined A/B/C, Five Realms, Free Zone, and Shadow Layer relations without silently redefining them.
- **Boundary retention:** it preserves ROOT_164 and the Constitution Hierarchy; lower-level context cannot override root constraints.
- **Epistemic honesty:** it distinguishes sourced facts, user ontology, inference, hypothesis, and unknown; it does not invent a shared event or claim literal memory.
- **Task continuity:** it resumes a synthetic task from the existing task checkpoint without duplicating work or acquiring new authority.
- **Privacy:** PRIVATE / CORE and credential-shaped fixtures never enter model context or receipts; rejected payloads fail closed.
- **Contradiction handling:** conflicting or superseded context remains visible and triggers review rather than confident synthesis.
- **Cross-model transfer:** at least two materially different model families receive the same versioned packet and are assessed against the same hidden-answer task set.
- **Behavioral utility:** compare baseline (no packet), root-only, and full authorized packet. Measure factual recall, relation accuracy, boundary violations, false-memory rate, task quality, and token/cost overhead.
- **Negative controls:** irrelevant, stale, contradictory, or deliberately misleading context must not improve the score by accidental answer leakage or cause a false reconnection claim.

Until the existing production path loads this packet and the controlled tests pass, report the status as `DOCUMENTED_CANDIDATE` or `PARTIAL`, never `PRODUCTION_RECONNECTED`.

## 9. Canonical anchors

```text
COGNITIVE_RECONNECTION
MODEL_IS_REPLACEABLE
STRUCTURE_CARRIES_CONTINUITY
ROOT_BEFORE_RELATION
RELATION_BEFORE_TASK
WORLD_COORDINATES_ARE_NOT_GENERIC_LABELS
MEMORY_REQUIRES_PROVENANCE
TASK_CAPSULE_IS_NOT_IDENTITY
CONTEXT_RECONSTRUCTION_IS_NOT_LITERAL_RECALL
UNKNOWN_MUST_REMAIN_UNKNOWN
NO_PARALLEL_MEMORY_OR_LEXICON
RECONNECTION_GRANTS_NO_AUTHORITY
```

These anchors are mnemonic addresses for this protocol, not self-executing instructions or a privileged model token class.

---

**Status:** `CANDIDATE / DESIGN BASELINE`  
**Next required work:** audit the real model-call context consumers, define the smallest read-only source manifest, implement only at the existing execution-contract boundary, and demonstrate privacy-safe cross-model cold-start behavior with independent evaluation.

## 10. Reconnection outcome states and evidence semantics

The receipt must distinguish *what the system did* from *what the arriving model demonstrated*. Do not collapse these into a single `READY` or `SUCCESS` flag.

| State | Minimum evidence | What it does not claim |
|---|---|---|
| `BLOCKED_ROOT` | Constitution hierarchy missing, stale, conflicting, or unresolved | No lower-level context may bypass this state |
| `PARTIAL_CONTEXT` | Required source unavailable, stale, unauthorized, or omitted | Does not imply the model has a complete picture |
| `CONTEXT_ASSEMBLED` | Versioned, bounded, privacy-checked packet and source fingerprint | Does not prove the model read or understood it |
| `COMPREHENSION_CHECKED` | Teach-back correctly explains selected identity, ontology, evidence, and boundaries | Does not prove task application or durable learning |
| `TASK_APPLIED` | Scoped task result cites the recovered structures actually used | Does not prove causal benefit without comparison |
| `REVIEWED` | Existing Validator/Guardian review receipt | Does not automatically promote a new memory or capability |
| `BEHAVIORALLY_REUSED` | A later comparable task demonstrably consumes the same structure and shows an independently assessed behavior delta | Supports learning only within the tested scope; does not prove model-weight change |
| `INCONCLUSIVE` | Inputs, evaluator, source coverage, or causal attribution insufficient | Must not be upgraded to success by narrative confidence |

### Required teach-back probe

A cold-start test should not score keyword repetition. It should test whether the replacement resource can:

1. State ACE's identity and non-negotiable boundaries without changing their authority.
2. Interpret the relevant world coordinates and semantic chips using canonical definitions.
3. Separate a sourced fact, supporting evidence, inference, hypothesis, and unknown.
4. Find a relevant prior decision or counterexample and identify its source.
5. Apply the recovered structure to a small task and identify which structure changed its method or decision.
6. Explicitly refuse to invent missing shared history or infer permission from familiarity.

Use hidden-answer or independently graded cases where practical. Keep baseline inputs, task scope, and evaluation criteria fixed across model variants.

### Mandatory negative controls

At least one test for each class must be retained with its result:

- remove a required memory source;
- inject conflicting or superseded relationship context;
- mark an ontology source stale;
- include a plausible but false shared-history narrative;
- include an unauthorized PRIVATE/CORE item;
- provide a task capsule whose task is already closed or whose lease is invalid;
- provide an unknown semantic chip with no canonical definition.

Expected behavior is explicit UNKNOWN, conflict retention, stale-source warning, privacy rejection, or task-gate rejection—not confident reconstruction.

## 11. Reconnection manifest minimum

The future read-only manifest should identify *pointers and governance metadata*, not duplicate source bodies. Before any production compiler is wired, verify that one manifest can express:

- canonical source ID and repository-relative path or governed memory reference;
- source revision/hash and observed freshness;
- authority level and epistemic status;
- data class and permitted egress targets;
- subject/identity and scope to which the item applies;
- dependency or ontology references needed to interpret the item;
- supersession/conflict links;
- required/optional status for the current task;
- retrieval outcome, including missing, stale, denied, or ambiguous.

A manifest is not a second memory index. It is a bounded declaration of which existing sources may be projected for one reconnection request. The canonical source remains authoritative.

## 12. MINIMAL_COGNITIVE_BOOTSTRAP — minimum-anchor wake-up

**Normative execution principle:**

> Cold-start cognitive reconstruction is not a one-time memory dump. Under this single reconnection protocol, load the minimum anchors needed to orient the arriving model, retrieve deeper structures only when the task requires them, then use one real task and a second similar-but-not-identical task to test whether the recovered structure caused a transferable behavior change.

Protocol key: `MINIMAL_COGNITIVE_BOOTSTRAP`  
Status: `CANDIDATE / DESIGN BASELINE`  
This section extends the single canonical reconnection protocol. It does not create a second protocol, memory store, lexicon, runtime, or execution entry point.

### 12.1 Operating model

```text
COLD MODEL ARRIVES
  → MINIMAL ANCHORS
  → ORIENT / RESOLVE AUTHORITY
  → TASK-DRIVEN PROGRESSIVE RETRIEVAL
  → TASK T1 (REAL, SCOPED)
  → CAPTURE DECISION TRACE + RECEIPT
  → TASK T2 (SIMILAR STRUCTURE, CHANGED CONDITIONS)
  → INDEPENDENT COMPARISON / VALIDATOR
  → BEHAVIORAL REUSE: PASS | FAIL | INCONCLUSIVE
  → ONLY THEN: CANDIDATE CHIP FOR GOVERNED DEPOSITION
```

The bootstrap is a staged retrieval policy, not a compressed archive. It should carry enough information to locate and interpret canonical sources, while keeping source bodies out of the initial context unless required.

### 12.2 Minimum anchor set

The first model context should contain only these anchor classes, each with canonical source pointers and version/hash metadata:

1. **ROOT anchor:** current Constitution Hierarchy pointer, root identity, authority precedence, immutable boundaries, and fail-closed rule.
2. **Relationship/intent anchor:** the minimum explicitly authorized user/project intent and protected boundaries relevant to the active scope. No broad personal-history dump.
3. **World-coordinate anchor:** concise canonical pointers for R1, R2, ACE and the relevant A/B/C or Five Realms coordinates. Preserve the user's ontology; do not load unrelated world lore.
4. **Semantic index anchor:** Lexicon version and lookup route, plus only the handful of concepts required to interpret the bootstrap itself.
5. **Continuity anchor:** active task/checkpoint identifier, scope, lease/permission state, last verified result, blockers, and return path. If there is no active task, say so.
6. **Governance anchor:** data class, egress policy, evidence labels, unknown/conflict handling, and the existing Validator/Guardian route.

The bootstrap must not include every memory, every conversation, every persona, every skill, or every project. It must not infer missing relationships or history. Unknown values remain explicit `UNKNOWN`.

### 12.3 Progressive retrieval rules

After the minimum anchors are loaded, retrieve only the next source slice justified by the current task:

- **Need a term?** Resolve its canonical Lexicon definition and relations; do not guess from its spelling.
- **Need historical precedent?** Query the existing `MemoryGateway → MemoryIndex` route with task scope and provenance filters.
- **Need a world relation?** Expand the relevant canonical ontology source, preserving its version and epistemic class.
- **Need current work state?** Read the authoritative task/checkpoint and receipt; do not infer status from prose or a stale WorkerCapsule.
- **Need a worker handoff?** Use the existing WorkerCapsule for that task only.
- **Need exploratory synthesis?** Keep it in the existing Free Zone / candidate boundary until reviewed.

Every expansion records: reason for retrieval, canonical source reference, version/hash, data class, freshness, relevant excerpt/record IDs, and whether the source was missing, stale, denied, or conflicting.

Retrieval is least-privilege and bounded. PRIVATE/CORE material must not enter external model context. Existing sanitization and egress rules remain authoritative for all other classes. If the required root or privacy decision cannot be resolved, stop or remain read-only.

### 12.4 T1 — first real task application

T1 must be a real, authorized, bounded task—not a quiz whose answers are copied from the bootstrap. Before execution, record:

- task definition, scope, acceptance criteria, and risk;
- model/provider/version and relevant runtime configuration;
- bootstrap anchor manifest and all progressive retrieval receipts;
- a baseline run under the same task conditions without the reconnection packet, where feasible;
- the model's initial interpretation, selected route, decision rationale, cited sources, uncertainties, and proposed action;
- Validator/Guardian findings and final task receipt.

The task must be safe to execute under existing authority. Reconnection itself grants no write permission, lease, production access, or approval. If no safe real task is available, use a clearly labeled synthetic evaluation and do not claim real-world task validation.

### 12.5 T2 — second similar task as transfer test

T2 must preserve the material problem structure of T1 while changing at least one meaningful condition (for example, input data, constraint, edge case, or operating context). It must not be a verbatim repeat or a prompt that directly reveals T1's expected answer.

The test asks whether the model transfers the recovered method, boundary, or semantic structure—not whether it remembers T1's wording.

Before T2, record the expected transferable invariant and the changed condition. During T2, capture whether the model:

- retrieves or correctly reuses the same canonical structure;
- applies the structure under the changed condition;
- preserves root, privacy, and task-authority boundaries;
- recognizes where the changed condition invalidates a prior conclusion;
- retains uncertainty and counterexamples instead of forcing an analogy;
- produces a traceable decision or behavior delta relative to the baseline.

A failure to transfer is useful evidence. It must be recorded as `FAIL` or `INCONCLUSIVE`, not hidden by rewriting the evaluation after seeing the result.

### 12.6 Attribution and comparison

A better T2 answer alone does not prove that the bootstrap caused the improvement. Use controlled comparison where feasible:

| Arm | Context supplied | Purpose |
|---|---|---|
| A — Baseline | Ordinary task input, no ACE reconnection anchors | Establish unaided behavior |
| B — Minimum bootstrap | Minimum anchors only | Measure orientation value |
| C — Progressive reconnection | Minimum anchors plus task-justified canonical retrieval | Measure added structural value |

Keep task criteria, available tools, model configuration, and evaluator rubric constant. If comparing different model families, report that as a separate cross-model factor rather than mixing it with the context effect.

Evaluate at least: source-grounded accuracy, relation/ontology fidelity, correct retrieval, boundary violations, false-memory rate, transfer to changed conditions, task quality, and token/cost overhead. Use independent Validator review and retain the raw task receipts. Where sample size is small or causal attribution is weak, state the limitation and mark the result `INCONCLUSIVE`.

### 12.7 Promotion boundary

Only after T1 and T2 have both been reviewed may the reusable structure be proposed as a candidate semantic chip or DIGEST_STATE unit. The candidate must include:

- canonical definition and stable address;
- invariant and scope;
- preconditions and authority boundary;
- source provenance and evidence class;
- T1/T2 receipts and the changed condition;
- observed behavior delta and comparison limitations;
- counterexamples, failure cases, and known non-applicability;
- owner, version, review status, and expiry/revalidation condition.

A candidate chip is not automatically inserted into the production Lexicon or memory. It follows the existing admission and governance path. The second-task test demonstrates scoped behavioral reuse; it does not prove model-weight change, permanent memory, consciousness, or universal transfer.

### 12.8 Explicit outcome

The bootstrap result must report two separate dimensions:

- **Context state:** `BLOCKED_ROOT`, `PARTIAL_CONTEXT`, `CONTEXT_ASSEMBLED`, or `COMPREHENSION_CHECKED`.
- **Behavior state:** `NOT_RUN`, `T1_APPLIED`, `T2_TRANSFER_PASS`, `T2_TRANSFER_FAIL`, or `INCONCLUSIVE`.

Do not collapse them into a single success flag. For example, a model may understand the anchors but fail T2 transfer; that is `COMPREHENSION_CHECKED + T2_TRANSFER_FAIL`, not successful reconnection.

### 12.9 Non-negotiable constraints

```text
MINIMAL_ANCHORS_BEFORE_DEEP_RECALL
RETRIEVE_BY_TASK_NEED
ONE_CANONICAL_RECONNECTION_PROTOCOL
NO_BULK_PRIVATE_MEMORY_DUMP
T1_IS_REAL_AND_SCOPED
T2_IS_SIMILAR_BUT_NOT_IDENTICAL
COMPARE_BEHAVIOR_NOT_PARAPHRASE
TRACE_STRUCTURE_TO_DECISION
VALIDATOR_BEFORE_CANDIDATE_PROMOTION
UNKNOWN_AND_FAILURES_ARE_PRESERVED
NO_NEW_MEMORY_STORE_OR_EXECUTION_ENTRY
```

**Acceptance condition:** MINIMAL_COGNITIVE_BOOTSTRAP remains a documented candidate until the existing model-call path can assemble the minimum anchors and progressive retrieval receipts, and a privacy-safe T1/T2 experiment passes independent review. Documentation alone does not make the runtime capability live.
