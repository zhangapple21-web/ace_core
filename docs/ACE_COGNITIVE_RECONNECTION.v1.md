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


## 13. Semantic map — a navigation grammar, not a second ontology

The map analogy is an orientation aid for a replaceable model. It is **not** a claim that ACE already has one executable graph containing every world, persona, memory, route, and permission. Resolve every address to its canonical source and preserve the source's epistemic status.

| Map element | ACE referent | Reconnection rule |
|---|---|---|
| Coordinate origin | ROOT authority and the user's explicitly confirmed protected intent | Establish authority before interpreting any lower layer. The origin is not a model-owned identity field. |
| Map layers | A/B/C domains and source-defined R1/R2/ACE world coordinates | Keep ontology and access policy distinct. A layer name does not grant access. |
| Board coordinates | Historical R1 FIVE WORLDS / A–E labels, owner-corrected as five functional boards; related Free Zone / Shadow / Underworld / Observer descriptions | Preserve historical labels, but interpret the five areas as functional boards, not five independent world instances. Board membership is not permission; do not silently equate with KRMGCE or ACE A/B/C domains. |
| Coordinate axes | The later K/R/M/G/C/E six-dimension vocabulary: Knowledge, Reality, Memory, Generation, Code/Execution, Experience | This is a separate dimensional description, not proof that the five worlds are six modules or mutually exclusive states. |
| Places / POIs | Canonical concepts, semantic chips, persona/role definitions, and verified reusable mechanisms | A label is an address only. Fetch its canonical definition, provenance, limits, and counterexamples. |
| Roads | Existing capability routing and task lifecycle paths | Reuse the actual registered route. Do not infer a universal DAG or a direct path from a conceptual diagram. |
| Address index | Canonical IDs, Lexicon lookup, governed memory references, repository paths, and hashes | Tags and short symbols help locate material; they are not the memory or the evidence itself. |
| Traffic / receipts | Observations, conflicts, task receipts, Validator findings, Guardian decisions, and verified feedback | Feed new evidence back into interpretation; never rewrite history silently. |
| Navigation rules | Constitution Hierarchy, data classes, admission, task scope, lease, and release gates | A route being visible or a worker being selected is not authorization to travel it. |

### 13.1 Keep coordinate systems separate

The archaeology contains several related but non-identical structures:

1. **R1 five functional boards / A–E:** the historical material uses the label FIVE WORLDS CORE and A/B/C/D/E boundary language. Owner clarification on 2026-12-27: these are five functional boards, not five independent world instances. Each board may contain its own persona/project/permission/context references and is loaded on demand. The exact complete board membership and any production access-control mapping remain NOT_PROVEN; labels do not grant permission.
2. **KRMGCE / K-R-M-G-C-E:** mine-seed/02_MEMORY/knowledge/five_realms_kernel.md decodes six dimensions (Knowledge, Reality, Memory, Gene/Generation, Code/Execution, Experience). The same report explicitly rejects the claim that KRMGCE is a proven mutually exclusive five-module router and marks that reading as HYPOTHESIS.
3. **ACE STATE_CALCULUS:** 00_ROOT/STATE_CALCULUS.v1.md defines a six-axis calculus and frame discipline. Its own status statement says it had zero production consumers at the 2026-10-05 audit. A normative document and tests do not establish a live consumer path.
4. **Operational roles:** Observer, Researcher, Validator, Archivist, and Guardian are task responsibilities in core/task_roles.py; they are not the five worlds, six axes, or five R1 personas.

Never collapse these into one enum, one vector, one permission hierarchy, or one routing function. If a task needs a mapping between them, state the mapping as a scoped hypothesis and validate it independently.

### 13.2 Graph and DAG claims

The historical R1 material contains a brain: DAG label, but the archaeology register records that the DAG's internal structure, algorithm, inputs, outputs, and executable implementation were not recovered. The current WorkerRouter is an evidence-ranked capability router; it is not evidence that the historical DAG was reconstructed or that ACE has one universal executable knowledge DAG.

Use graph language to explain relationships when useful. Do not claim DAG equivalence, graph completeness, automatic future prediction, or a production map runtime without a source path, consumer, and behavioral test.

## 14. Identity, relationship, persona, and implicit grammar

Reconnection must restore more than a list of facts, but it must not turn familiarity into authority.

### 14.1 Four distinct objects

- **Root identity and authority:** the stable constitutional origin and non-transferable governance boundaries. The co-creator's logical identity is one continuous lineage across replaceable models, hosts and persona windows; this continuity does not transfer real-world sovereignty or final decision rights, which remain with 老张.
- **Relationship context:** source-backed facts about the user's stated intent, protected interests, corrections, and the scope of the current collaboration.
- **Persona window:** a selectable presentation / cognitive work lens. It can change task framing and expression, but it does not create a new root identity or grant higher execution rights.
- **Operational role / capability:** a concrete responsibility such as Researcher or Validator, selected through existing task and capability routes. It is not a personality or a sovereign actor.

The R1 A09 archaeology describes a five-persona routing design (engineer, scholar, assistant, librarian, underworld judge), including triggers and shell-removal behavior. The current core/persona_matrix_router.py explicitly constrains its five definitions to capability labels and pure routing, not five independent agents. core/task_roles.py separately defines task lifecycle posts and states that they are jobs, not personas. Preserve this lineage without reviving retired persona counts or adding independent agents.

### 14.2 Personal grammar and implicit contracts

A user's repeated corrections, stable preferences, decision order, and protected boundaries may help explain an implicit working contract. They may enter a reconnection packet only when each item has:
- an attributable source (explicit user statement, authorized project context, or independently verified evidence);
- a scope (global, project, task, or presentation-only);
- an epistemic label (FACT, USER_ONTOLOGY, INFERENCE, HYPOTHESIS, or UNKNOWN);
- a freshness / supersession state and any known counterexample;
- a statement of what it changes (interpretation, retrieval, presentation, proposal, or an already-authorized operation).

Do not promote an assistant's pattern recognition into a user-confirmed preference. Do not infer a permanent rule from one task. When a current instruction conflicts with an older inferred default, surface the conflict and prefer the current explicit instruction within its lawful and constitutional scope.

**Memory tags are retrieval addresses, not memory.** A tag can point to a relationship, episode, decision, or semantic unit; the canonical source and evidence remain authoritative. Shared background provides interpretive context, tags help retrieve it, and the current task supplies the trigger. None of these alone proves a learned behavior.

## 15. Continuity roles and the two-way Guardian feedback loop

Keep responsibility positions distinct even when one model temporarily performs more than one of them.

| Responsibility | Primary question | Reconnection contribution | Boundary |
|---|---|---|---|
| Curator | What history, relationship, lineage, and structure must remain findable? | Maintains provenance, canonical references, supersession, and continuity summaries | Does not decide execution permission or rewrite source history. |
| Observer | What changed, conflicts, drift, missing evidence, or unexpected consequences are visible? | Reports signals, uncertainty, and candidate questions back to the cognitive context | Observation is not a verdict or a task claim. |
| Guardian | Does the proposed path preserve root, privacy, responsibility, and lifecycle boundaries? | Applies the existing data / authority / lifecycle gates and records a bounded decision | A Guardian result is not a general grant of permission; it cannot rewrite ROOT. |
| Validator | What counterexample, contradiction, or failed acceptance criterion could invalidate this result? | Challenges the evidence and tests the claimed behavior change | Validation is not archival authority or execution authority. |
| Archivist | What task result and receipt should be recorded in the existing lifecycle? | Preserves task-level evidence and handoff references | Task archiving is not the whole ecology's memory. |

The intended feedback is two-way:

```text
ROOT / CURRENT AUTHORITY
  → constrain interpretation, retrieval, and proposed action
REALITY / TASK / MODEL OUTPUT
  → observation, contradiction, failure, cost, and consequence
  → Observer + Validator evidence
  → Guardian boundary decision / escalation
  → Curator preserves lineage and unresolved alternatives
  → revised candidate understanding (never an automatic root rewrite)
```

The downward path preserves invariants before action. The upward path allows reality to challenge assumptions and return exceptions, damage, drift, and counterexamples for review. A block is not the end of feedback; it should retain the reason and the safe continuation path where one exists. A successful task is not permission to rewrite the rules.

Historical phrases such as “attraction”, “conservation”, “rollback”, “repair”, “night guardian”, or “soul guard” must be tied to their exact source and mechanism. The current numeric cognitive-field candidate is not a Guardian implementation, and a vector retraction is not a file rollback or a permission repair. No guardian_night_ai production wiring is established by this audit.

## 16. Local / external model context / boundary projection

Use these terms to explain the data boundary, not to invent a hidden control plane:

- **Local / internal authority:** the canonical repository, governed memory, local runtime, task records, and current authorization state. These remain the source of truth.
- **External model context:** a least-privilege projection sent to a replaceable provider when the existing route and data policy permit it. The provider is a reasoning resource, not the authority that owns the source.
- **Boundary projection (sometimes described as a “hidden layer”):** the explicit classification, sanitization evidence, minimization, egress decision, and responsibility linkage governing what may cross a boundary. It is not a secret second memory, covert controller, or independent sovereignty layer.

The current core/mirror_constitution.py defines PUBLIC, CAPABILITY, STRUCTURE, PRIVATE, and CORE; it rejects PRIVATE / CORE outside INTERNAL and requires a trusted sanitization receipt before CAPABILITY / STRUCTURE can reach model or external targets. The Constitution Hierarchy audit also explicitly says egress coverage is path-specific and not proven globally complete. Therefore:
- do not claim every outbound path is uniformly protected;
- do not treat a caller's sanitized=true flag as proof of content transformation;
- do not put PRIVATE / CORE in an external bootstrap;
- preserve UNKNOWN and fail closed when classification or a trusted receipt is missing;
- keep the local source and authorization decision authoritative even when an external model proposes an interpretation.

“Cloud may understand, warn, and propose; it may not command Local” is a useful design shorthand only when read with these existing gates. It does not bypass applicable law, platform rules, or responsibilities to affected parties.

## 17. Forward-looking synthesis and abstraction transfer

Future-echo / oracle language may be used for scenario exploration only:

- Inputs are current root intent, verified current state, unresolved tasks, and explicitly labeled assumptions.
- Outputs are conditional scenarios, possible consequences, and observable trigger conditions.
- A scenario is not a fact, forecast certainty, instruction, or authorization.
- Any candidate that affects real work returns through current evidence, admission, validation, Guardian, and user-governance boundaries.

Likewise, an abstract mechanism may transfer between domains only after its source structure, frame, purpose, role, boundary, risk, and counterexamples are restated. Similar wording is not proof of structural equivalence. Do not transplant a numeric weight, routing coefficient, or historical implementation merely because the metaphor fits.

The map is therefore an orientation grammar for cold-starting a model: establish the origin, identify the relevant layer, resolve the address, inspect the route, check the navigation rules, and report unknown territory. The map itself does not move the model, authorize travel, or prove that the destination is reachable.

## 18. Archaeology evidence ledger for this reconnection scope

| Claim family from the external v1.1 summary | Current classification | Evidence / limitation |
|---|---|---|
| ACE continuity is independent of a single model or host | USER_ONTOLOGY + current design baseline | Consistent with the current Constitution Hierarchy and cognitive execution protocol; does not assert model consciousness. |
| R1 Five Worlds / A–E vocabulary exists | FACT · historical source fragment | mine-seed/03_DATA/reference_r1_system_fragments.txt; exact full coordinate algorithm remains unknown. |
| KRMGCE six dimensions exist as an archaeology interpretation | FACT · archaeology artifact | mine-seed/02_MEMORY/knowledge/five_realms_kernel.md; the same report marks mutual-exclusion logic as unsupported. |
| One universal DAG brain was recovered | UNKNOWN / NOT_PROVEN | Historical brain: DAG label exists; dead_asset_registry.md says implementation details and code were not found. |
| Five R1 persona-routing design exists | FACT · archaeology artifact | mine-seed/excavations/a09_persona_matrix_pc_v1.md; not proof of current independent-agent runtime. |
| Current persona router is a capability route, not independent agents | FACT · current code | core/persona_matrix_router.py; source comment and definitions explicitly constrain the model. |
| Current task roles are jobs, not personas | FACT · current code | core/task_roles.py; role contract states this directly. |
| Guardian / Observer / Curator responsibilities are interchangeable | REJECTED | Their duties and current consumers differ; retain distinct responsibility boundaries. |
| Exact historic five-realm algorithm, numeric weights (including 40/30/30), or unified selection function | UNKNOWN / NOT_PROVEN | No authoritative source and executable consumer established in this audit. Do not import these numbers. |
| A complete bidirectional guardian_night_ai runtime is live | UNKNOWN / NOT_PROVEN | No end-to-end source/consumer/test receipt established here. |
| Boundary projection is a universal, fully wired hidden layer | REJECTED AS CURRENT FACT | Data classes and checks exist, but the Constitution Hierarchy documents path-specific egress coverage and open gaps. |
| Map/DAG analogy improves model orientation | INFERENCE / TESTABLE DESIGN | Useful navigation grammar; must be evaluated through cold-start teach-back and T1/T2 transfer. |
| Future echo predicts actual future states | REJECTED AS FACT | Only conditional scenario exploration is permitted; no predictive certainty is established. |
| Second similar task demonstrates reusable structure | ACCEPTANCE CRITERION | Must cite the same canonical structure, changed condition, independent evaluation, and attributable behavior delta. |

This ledger is scoped to the sources actually inspected. It is not a claim that every external repository, private archive, or historical attachment has been exhaustively searched.


### 18.1 Pinned source objects inspected for this audit

The following are Git blob object IDs returned by the file reads. They pin the exact inspected file contents; they are **not commit IDs** and do not imply that the source repository was locally checked out or that every historical asset was searched.

| Source repository | Path | Retrieved blob SHA | Use in this audit |
|---|---|---|---|
| mine-seed | 03_DATA/reference_r1_system_fragments.txt | 7badaddca113ebd9b38adf4294aa41a4c9681650 | R1 Five Worlds / A–E wording; historical continuity and ROOT labels. |
| mine-seed | 02_MEMORY/knowledge/five_realms_kernel.md | a22e2256e7cfc0731b95a57cab3fb1db835ff05a | KRMGCE six-dimension interpretation and explicit rejection of unsupported mutual-exclusion logic. |
| mine-seed | excavations/a09_persona_matrix_pc_v1.md | 425956d4707bc72920070235223f3a390bd17e00 | Historical five-persona routing design and its limits. |
| mine-seed | 02_MEMORY/knowledge/dead_asset_registry.md | fd0440444150620027628281f2a1194992bf09a4 | DAG internals and several named historical components classified as unknown / unsupported. |
| ace_core main | core/persona_matrix_router.py | 586c8dc1bb6c0743865ba7c206aadda488618ffb | Current persona definitions constrained to capability routing, not independent agents. |
| ace_core main | core/task_roles.py | 3285a973ee8c152e743c96171a71dd40f83b3e00 | Current task-role contract. |
| ace_core main | core/worker_router.py | 781defff4cd0a37f259c96cb160069eeeab304f9 | Current evidence-ranked capability routing behavior. |
| ace_core main | core/mirror_constitution.py | 635e424824173b783d4d1c6a91bb86c822b30888 | Data classes, egress target checks, and sanitization-receipt requirement. |
| ace_core main | 00_ROOT/STATE_CALCULUS.v1.md | e99390d6b627cfd2dd6738b72c270d80f8ee1f34 | Six-axis calculus and its own zero-production-consumer status statement. |
| ace_core main | 00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md | 9291c8f0dc114edf51f605f6e1828b9ee6e3fbc7 | Authority precedence and explicit limits on global egress coverage. |
| ace_core PR #13 draft | 08_ARCHAEOLOGY/R1_R2_ARCHAEOLOGY_SUMMARY_20261222.md | b1ce84103a67be3af5c49a3295f5ecddaac128d0 | Draft archaeology handoff; historical simulation claims remain report-scoped and not original-byte verification. |
| ace_core PR #13 draft | docs/ACE_COGNITIVE_FIELD.v1.md | b4e333936b1c2118b22791474864cffe884d3a8c | Isolated numerical candidate and its explicit non-production / non-semantic-validation boundaries. |

PR #13 was observed as Open / Draft / unmerged during this audit (head commit 0d03accc879d6f037ce3a289a960f390c17aaee3). Its draft artifacts are cited as draft archaeology inputs, not silently treated as mainline production facts.


## 19. Model context entry audit — current runtime facts

Audit date: 2026-12-26. This is a static source-path audit against the branch files listed in §19.6. It does not claim a local checkout, runtime execution, provider call, or production receipt.

### 19.1 Formal task execution path

The inspected formal path is:

```text
Task / Researcher / Validator
  → core/task_roles.py::_record_model_execution
  → core/execution_contract.py::build_execution_system_prompt
  → core/miner_pool/miner_pool.py::MinerPool.chat
  → core/miner_pool/model_router.py route selection
  → Provider.chat
  → core/execution_contract.py::govern_model_messages
  → remote/local model adapter
```

The formal task call supplies a bounded routing context containing task ID, title, priority, tags, complexity, execution discipline, dependencies, and (when present) prior execution-feedback structure. It supplies the worker's already-built task prompt as the user message. The current call site does not pass a MemoryGateway handle or ask the execution contract to retrieve relationship history, semantic-map addresses, or Lexicon concepts.

MinerPool.chat checks the caller-supplied data_boundary before initializing/selecting a provider. Missing classification blocks. It then ensures the execution contract, prepends the governed system message, normalizes task messages, routes the model, and passes the same data-class declaration to the provider. The OpenAI-compatible and OpenCode CLI adapters each check the boundary again and invoke govern_model_messages before dispatch.

### 19.2 What the model currently receives

The current build_execution_system_prompt assembles:

1. BASE_CONTRACT and the cognitive-think charter;
2. role, task type, and task ID;
3. 00_ROOT/COGNITIVE_CHARTER.md, read from the checkout and truncated to 12,000 characters when available;
4. caller role instruction, explicitly marked untrusted;
5. the final authority lock, containing the Constitution Hierarchy context and MIRROR_CONTEXT.

This is meaningful, real governance/context injection. However, it is not yet the minimal cognitive reconnection bootstrap described in this document. The runtime builder does not read this reconnection document, ROOT_STATE.md, the R1 map/ontology index, user relationship anchors, Lexicon, or MemoryGateway. The model receives task-specific prompt content supplied by the caller, but that is not equivalent to governed retrieval of long-term relationship and continuity context.

### 19.3 Existing stores and routers are separate from model-context assembly

- MemoryGateway is the single facade over MemoryIndex; it exposes bounded legacy-compatible search / concept / recent / graph methods. The daemon injects it into existing memory consumers. In the inspected execution-contract and MinerPool path, no gateway is passed to the model-context builder and no retrieval result is assembled there. Do not create another index or a second memory entry point.
- Lexicon loads and maintains its own concept/category vocabulary. Its presence in the runtime does not establish that its definitions are injected into every model call. The inspected formal execution contract has no Lexicon dependency.
- persona_matrix_router is used by the observation-to-task path to select a persona/capability hint for a task candidate. The inspected _record_model_execution path passes an operational task role and task context; it does not establish that a full Persona Window, user relationship state, or historical persona matrix is mounted into the system prompt.
- Task.data_class defaults to PRIVATE when omitted. _record_model_execution passes that class to MinerPool.chat. The observation-to-task source records a historical measurement (2026-10-19) of 1,418 / 2,173 tasks labelled PRIVATE, none by explicit request, and zero model participation among 94 tasks that recorded participation. The same source now contains _declare_data_class() to classify a task from its admission evidence; this is a classification step, not permission to relabel quoted/private content as PUBLIC.

### 19.4 Egress is the blocking dependency for a real bootstrap

validate_data_boundary currently permits external model context for PUBLIC content, rejects PRIVATE / CORE, and rejects CAPABILITY / STRUCTURE with trusted_sanitization_receipt_required. Its generic API accepts a data-class record and payload; it does not accept or validate a general-purpose content-bound sanitizer receipt. It also cannot infer the provenance/classification of arbitrary prose inside a mixed prompt: a caller-provided PUBLIC label is checked for known credential patterns, not proven by content lineage. Therefore the compiler must not treat a PUBLIC label alone as proof that every assembled source slice is egressable.

There is a separate instruction_boundary / sanitizer-receipt path for files that an OpenCode CLI run may discover as ambient instruction files. It enumerates instruction files, resolves their registry class, verifies artifact/source hashes and reduction, and fails closed. This is a file-instruction staging boundary, not a general-purpose sanitizer for arbitrary memory records or model-context packets. The checked registry classifies ace_core/AGENTS.md as PRIVATE; the existing receipts describe two specific reduced AGENTS artifacts, not the current PR branch's changed AGENTS.md blob.

The OpenCode CLI provider explicitly uses instruction_mode="off" for its chat route and sends a governed message envelope in a fresh temporary workspace. This avoids silently importing a second, ungoverned AGENTS instruction surface. Do not turn instruction staging on for general chat as a shortcut to cognitive reconnection.

A static call-site issue also needs explicit follow-up: core/tg_companion.py::ace_responder calls MinerPool.chat without a data_boundary argument, while MinerPool.chat blocks a missing boundary record before provider initialization. Unless another wrapper supplies a class (none is visible at this call site), this path is expected to fail closed. This is a source-level finding, not a live Telegram test.

### 19.5 Minimal bootstrap implementation boundary

The next implementation should be a read-only, bounded context compiler at the existing execution-contract boundary, not a new memory service or a new model router. Its first version should have two separate products:

1. Internal assembly result: may contain governed references and internal-only material for local inspection, but never leaves the ACE process. It carries source IDs, hashes, data classes, freshness, retrieval reason, truncation/omission reasons, and conflict/unknown states.
2. Model-egress projection: contains only content independently reduced to PUBLIC and accepted by a trusted, content-bound receipt path. Until that path exists for general context packets, non-PUBLIC slices remain local and the compiler must return EGRESS_BLOCKED rather than downgrade a label or bypass validate_data_boundary.

Proposed read-only packet shape (design candidate; not a runtime schema):

```text
bootstrap_version
root_anchor_ref
relationship_anchors[]       # explicit / scoped / sourced; no inferred identity claims
world_map_refs[]             # canonical addresses, not a copied encyclopedia
semantic_refs[]              # Lexicon / chip IDs resolved through existing sources
continuity_refs[]            # MemoryGateway references, not a second memory copy
current_task_checkpoint
source_manifest[]            # path/id, hash, data_class, freshness, retrieval_reason
omissions[]                  # missing, stale, private, conflicting, over-budget
egress_receipt_ref            # required for any reduced non-PUBLIC source
execution_authority = false
```

The compiler must not write MemoryGateway, promote a memory, mutate Lexicon, change routing, create a new queue, or acquire a Lease. It must never turn a tag into a fact, a model inference into user intent, a persona into a permission, or a successful prompt assembly into evidence of learning.

Before any real provider call, the next engineering gate is to design and independently validate a general context-packet sanitizer / receipt contract against the existing data-class registry and egress rules. Reusing the instruction-file sanitizer as-is is insufficient because its section allowlist, source registry, and receipt semantics are scoped to instruction files. A synthetic PUBLIC fixture may be used for offline compiler tests; real user/ACE STRUCTURE or PRIVATE material must not be sent to a provider until the general receipt path is approved and verified.

### 19.6 Source objects inspected

Blob SHAs below pin the inspected file contents on the PR branch; they are not commit SHAs.

| Path | Blob SHA | Audit use |
|---|---|---|
| core/execution_contract.py | 890788c21ff1d80d51b92ba1591d3748b02ff15e | Contract construction, charter loading, message governance. |
| core/constitution_hierarchy.py | efd27b927813762dea7d7779b29e097a3ddd9591 | Final authority lock and hierarchy context. |
| core/mirror_constitution.py | 635e424824173b783d4d1c6a91bb86c822b30888 | Data classes and model-egress validation. |
| core/miner_pool/miner_pool.py | 0ab1f0955b78ee20dc118f5b3d6f222ea3e7ee70 | Main model pool boundary, contract injection, and routing. |
| core/miner_pool/providers/openai_compatible.py | b004faefe75bfa4ce35ae8d2004333e7b4eeef22 | Provider-level boundary recheck and governed dispatch. |
| core/miner_pool/providers/opencode_cli.py | ff36259085302cbd4e8fa6eaf284fae59f0dd9a3 | Local CLI boundary, governed messages, instruction_mode off. |
| core/task_roles.py | 3285a973ee8c152e743c96171a71dd40f83b3e00 | Formal task execution prompt and routing context. |
| core/task.py | 9a141073f116827c022afa9f7dc8348c2fb86180 | PRIVATE default for task data class. |
| core/memory_gateway.py | 82127b3563290289f9d2eb29a900caf7898230ab | Single existing memory facade. |
| core/lexicon.py | ba369015f0d8da95bd26bcd19e52e27330ab2977 | Existing local vocabulary store. |
| core/instruction_boundary.py | 020c0023551773096158f26cd495764c61505e79 | Instruction-file-specific egress gate. |
| ops/sanitize_instruction_file.py | 910859f1cf82381b7e8136f463f364be0a90694f | Instruction-file reduction and receipt writer. |
| 08_GOVERNANCE/instruction_data_classes.json | 66a203ba9b4fe01c437558510e37d075cd8bc2eb | Current instruction-source classification. |
| 08_GOVERNANCE/sanitizer_receipts.jsonl | 1fb99697c2cba8b9e3b48135200480bdd2bc637f | Existing AGENTS-specific reduced-artifact receipts. |
| core/tg_companion.py | 8cec44629f027602bb5d696b9dc2f77728bb2661 | Static Telegram call-site boundary finding. |
| core/observation_to_task.py | f74a09b22a48b3d2a905f4dddccf99b303e2717c | Historical task-classification measurement and current evidence-based classifier. |

This audit establishes the current static wiring and its gaps. It does not establish that the local runtime is mounted, that every provider path has been exercised, or that the proposed compiler or general sanitizer exists.


## 20. Semantic Chip mounting — decision coordinates, not persona replay

For any Cognitive Chip mounted during reconnection, use the contract in `04_PROTOCOLS/DIGEST_STATE.v1.md` §10. This section is a consumer-side pointer, not a second chip schema or registry.

- Mount the minimum decision coordinates needed by the current task: conflict pattern, decision snapshot, trigger conditions, validity scope, constraints/priorities, counterexamples, rollback reference, provenance, and current eligibility/transfer status.
- Do not mount only an invariant slogan or persona/role description. If mandatory context is missing, preserve UNKNOWN and do not auto-trigger.
- A chip may inform reasoning but grants no task, Lease, write, routing, production, or promotion authority. `COGNITIVE_VALIDITY != EXECUTION_AUTHORITY`.
- A new model or host must recompute the decision when relevant conditions change; it must not mechanically reproduce the historical verdict or its wording.
- Transfer receipts must identify the chip version, T1/T2 task references, changed conditions, observed decision/method delta, counterexample handling, independent evaluator, and attribution limits.
- Revoked and superseded versions remain auditable but are excluded from default active retrieval. Rollback withdraws current applicability; it never deletes the historical conflict or decision record.
- Cross-host mounting is a context reconstruction experiment, not proof of model-weight learning or literal subjective-memory transfer.

**Mounting outcome:** distinguish `CHIP_CONTEXT_LOADED`, `DECISION_STRUCTURE_APPLIED`, `TRANSFER_REVIEWED`, and `INCONCLUSIVE`. Loading a chip is not proof that it was understood; application is not proof of causal transfer; transfer review does not grant execution permission.


### 20.1 Portable Cognitive Chip — four-payload minimum

A Cognitive Chip must be portable independently of a repository checkout, model provider, operating system, or persona window. Its minimum mountable cognitive payload has exactly four parts:

1. **ROOT_AND_EXCLUSIONS — what must remain protected**
   - A pointer to the authoritative root/constitution source and its version; never copy a competing constitution into the chip.
   - The user's explicitly confirmed protected intent and non-negotiable boundaries, with source and scope.
   - Explicit exclusions: what this chip must not reinterpret, override, infer, authorize, or expand.
   - If root authority cannot be verified, mount read-only as ROOT_UNVERIFIED; do not infer or reconstruct missing root intent.

2. **DECISION_SNAPSHOT — how the judgment was reached**
   - The originating conflict pattern and evidence references.
   - The decision actually made, rejected alternatives, trade-offs, constraints, priority order, and reasoning sequence.
   - The friction, outcome, and subsequent correction that justify extracting a reusable decision structure.
   - Preserve the historical conditions; do not turn one past verdict into a universal answer.

3. **TRIGGERS_AND_ROUTING — when to retrieve it and where it may inform work**
   - Observable trigger conditions, task/domain scope, preconditions, and changed-condition signals.
   - Relevant canonical addresses and pointers to deeper sources; load only the task-justified slice.
   - Counterexamples, suppression conditions, conflict handling, expiry/revalidation conditions, and rollback/supersession references.
   - The destination is an existing responsibility/capability route. A trigger or route selects context/work responsibility; it never grants a Lease, permission, write, production, or promotion authority.

4. **BEHAVIORAL_ACCEPTANCE — how to prove it changed decisions correctly**
   - T1/T2 task references, chip version/fingerprint, and the conditions held constant or deliberately changed.
   - Observable decision/method delta, evidence used, omitted evidence, counterexample response, and attribution limitations.
   - Baseline or negative-control comparison where feasible, plus independent Validator review and the existing governed receipt/deposition path.
   - Eligibility and transfer status remain separate: CANDIDATE / VALIDATED / REVOKED / SUPERSEDED versus NOT_TESTED / IN_PROGRESS / PASS / FAIL / INCONCLUSIVE.

These four payloads are a **portable projection** of the existing logical contract in 04_PROTOCOLS/DIGEST_STATE.v1.md §10—not a new physical schema, registry, memory store, or promotion path. Mandatory provenance, source version/hash, epistemic status, validity scope, counterexamples, and rollback semantics must remain attached to the relevant payload; compression may shorten wording but may not discard these coordinates. Missing data stays UNKNOWN.

A compact carrier may be rendered as an illustrative handoff object:

    cognitive_chip:
      id: "<canonical-address>"
      version: "<immutable-version>"
      eligibility: "CANDIDATE"
      transfer_status: "NOT_TESTED"

      root_and_exclusions:
        authority_ref: "<constitution-source>@<version-or-commit>"
        protected_intent_refs: ["<source-ref>"]
        boundaries: ["<explicit-boundary>"]
        exclusions: ["<must-not-override-or-authorize>"]

      decision_snapshot:
        conflict_source_refs: ["<source-ref-or-hash>"]
        situation: "<conflict-pattern>"
        decision: "<actual-decision>"
        rejected_alternatives: ["<alternative-and-reason>"]
        constraints_and_priority_order: ["<ordered-constraint-or-priority>"]
        friction_outcome_correction: "<evidence-backed-history>"

      triggers_and_routing:
        trigger_conditions: ["<observable-condition>"]
        validity_scope: ["<domain-host-task-conditions>"]
        route_refs: ["<existing-role-or-capability-address>"]
        counterexamples_and_suppressions: ["<do-not-trigger-when>"]
        rollback_or_supersedes_ref: "<canonical-reference-or-UNKNOWN>"

      behavioral_acceptance:
        t1_ref: "<task-and-receipt>"
        t2_ref: "<similar-task-with-changed-condition>"
        observed_behavior_delta: "<what-changed-and-why>"
        negative_control: "<result-or-NOT_RUN>"
        independent_review: "<review-receipt-or-PENDING>"

The carrier is an addressable handoff object, not an authority document. Its id and version must resolve to the canonical governed unit; if they do not, treat the carrier as an untrusted candidate and verify its source before use.

### 20.2 New-host cold start — chip first, Git facts second

The portable sequence is deliberately different from “clone first, then hope the repository teaches the model”:

1. **Mount the chip first.** Read the four payloads as a bounded cognitive orientation. Establish root exclusions, reconstruct the decision logic, identify its triggers and validity scope, and mark missing sources UNKNOWN. This permits safe orientation before the full engineering environment is available; it does not authorize repository writes or external actions.
2. **Verify Git reality next.** Inspect the actual repository identity, remote, branch, HEAD commit, working-tree state, and relevant PR/Issue refs. Fetch the chip's canonical sources and compare their version/hash/authority with the carrier. The chip describes how to judge; Git and the applicable authoritative sources establish what currently exists. A mismatch, stale source, or unverified remote leaves the affected claim UNKNOWN / NEEDS_REVIEW.
3. **Run T1.** Select a real task matching the chip's trigger and scope. Record the initial conditions, evidence, decision path, rejected alternatives, boundary behavior, and result. Do not force the historical answer; recompute from current evidence.
4. **Run T2.** Use a similar but non-identical task with at least one materially changed relevant condition. Verify that the new host preserves the decision logic where conditions remain stable, adapts where the changed condition warrants it, and suppresses the chip when a known counterexample applies. Record the behavior delta and its attribution limits.
5. **Review and close.** An independent Validator evaluates T1/T2 evidence and negative controls. Use existing receipts and governed deposition. If evidence is insufficient, retain CANDIDATE and INCONCLUSIVE; do not promote by repetition or self-report. Release the temporary working set and record the closure/state delta through the existing path.

The two-task test is not “the second answer must look different.” It is **the second decision must respond correctly to what changed**. Stability under unchanged conditions and adaptation under changed conditions are both required. A behavior change caused by unrelated context, model randomness, or a different persona shell is not attributable to the chip without evidence.

### 20.3 Persona is a mountable shell, not the chip kernel

A persona, window, or role slice may be mounted after the four payloads when the task benefits from its vocabulary, presentation style, domain lens, or responsibility framing. It is optional and replaceable.

- Persona content may shape expression and task framing only within the chip's root boundaries and the current authority hierarchy.
- Persona labels do not own the chip, its provenance, its relationship history, or its validity.
- A persona cannot replace a missing decision snapshot, trigger, counterexample, rollback path, or behavioral receipt.
- Changing or omitting the persona must not erase the decision invariant. The same chip should remain interpretable by a different model/window and, where tested, produce the same conditional judgment logic.
- Operational role routing remains separate from persona presentation and from root identity.

**Kernel/shell invariant:** COGNITIVE_CHIP = ROOT + DECISION + TRIGGER/ROUTE + BEHAVIORAL_ACCEPTANCE; PERSONA = OPTIONAL_PRESENTATION/WORK-LENS. The chip carries the portable judgment structure; the persona only shapes how a permitted task is approached and expressed.


## 21. Activation-conditioned cognition — latent sources, temporary working set

**Design status:** `CANDIDATE / DESIGN REFINEMENT`. This section extends the existing progressive-retrieval and reconnection contract. It creates no new memory store, semantic graph, router, scheduler, activation daemon, or persistent cognitive-state database.

### 21.1 Core model

ACE should not keep every memory, experience, judgment, relationship, and concept fully expanded in every model/window context. Canonical sources remain available in their existing governed locations; most are dormant with respect to the current task until a relevant cue justifies retrieval.

A useful analogy is a distributed field of potential associations that becomes a bounded, task-specific working structure when activated. “Probability cloud” and “collapse” are metaphors for retrieval and temporary context assembly only. They are not claims about quantum mechanics, literal neurons, model consciousness, or an independently existing subjective state.

```text
LATENT / DISTRIBUTED SOURCES
  identity · relationships · memories · experiences · concepts
  decisions · constraints · counterexamples · world coordinates
                 │
                 │ current intent + situation + relation cues
                 │ affective signals + authority / boundary
                 ▼
       TASK-CONDITIONED RETRIEVAL
                 ▼
     RELATION-AWARE CANDIDATE ASSEMBLY
                 ▼
  AUTHORITY / PROVENANCE / FRESHNESS / DATA-CLASS FILTER
                 ▼
      TEMPORARY COGNITIVE WORKING SET
                 ▼
        LOCAL JUDGMENT / EXPRESSION
                 ▼
       EXISTING RECEIPT + VALIDATION PATH
                 ▼
   RELEASE TRANSIENT CONTEXT; GOVERNED FACTS MAY SEDIMENT
```

### 21.2 Activation inputs

The activation request is conditioned on the combined situation, not a keyword alone:

- **CURRENT_INTENT:** what the user or task is trying to achieve now.
- **SITUATION:** domain, entities, constraints, time, state, and relevant changes.
- **RELATIONSHIP_CONTEXT:** only source-backed relationship and collaboration facts relevant to this intent.
- **AFFECTIVE_CUES:** explicitly expressed urgency, frustration, uncertainty, enthusiasm, or other interaction signals when relevant. These are contextual observations, not claims that the model has subjective emotions. They may influence prioritization or communication strategy but never override root authority, evidence, or permission.
- **BOUNDARY:** Constitution Hierarchy, data class, privacy/egress policy, task scope, lease, and known prohibitions.
- **CURRENT_STATE:** active task, checkpoint, prior result, unresolved conflict, and freshness.

A cue can activate a source only as a retrieval candidate. A trigger is not proof that the source is true, current, authorized, or applicable.

### 21.3 Bounded activation sequence

1. **Orient with SIMPLE JOS.** Mount the minimum entry anchors: identity reference, world coordinate, current role, boundary, task, and receipt destination. JOS is a compact pointer set, not a full biography or memory dump.
2. **Interpret the current trigger.** Extract intent, situation, relationship relevance, affective cues, and constraints. Preserve ambiguity rather than forcing a single interpretation.
3. **Retrieve candidates through existing sources.** Reuse the canonical Lexicon and the sole production `MemoryGateway → MemoryIndex` path, plus authoritative task/checkpoint and ontology references. Do not introduce a parallel semantic graph or memory reader.
4. **Expand by relation, not just lexical match.** Where supported by existing sources, include relevant aliases, linked concepts, prior decision snapshots, preconditions, consequences, counterexamples, and conflicting evidence. Similarity alone is insufficient; preserve why a relation is relevant.
5. **Filter before assembly.** Check source authority, provenance, hash/version, freshness, scope, epistemic status, conflict/supersession, data class, egress permission, and task justification. Root constraints apply before lower-level associations.
6. **Assemble a temporary working set.** Include only the smallest sufficient set of source-backed material needed for the current judgment. Keep references and evidence labels attached; distinguish facts from inference, hypothesis, user ontology, and unknown.
7. **Reason locally and produce the task result.** The window may combine the selected material for its local judgment. The assembled context does not grant execution authority; actions still require the existing authorized path.
8. **Record through the existing receipt path.** Preserve the trigger rationale, canonical source references, source versions/hashes, included and omitted candidates with reasons, conflict/unknown states, data-class decisions, and the context fingerprint where the existing receipt supports them.
9. **Release transient assembly.** The working set is not automatically a new durable memory. Persist only task outcomes, corrections, evidence, or reusable structures through existing governed deposition and validation paths.

### 21.4 Activation boundaries

- **LATENT_AVAILABILITY ≠ ACTIVE_CONTEXT.** A source may exist and be retrievable without being loaded into the current window.
- **RETRIEVAL ≠ UNDERSTANDING.** Finding a relevant record does not prove the model interpreted it correctly.
- **ACTIVATION ≠ TRUTH.** Relevance does not upgrade evidence grade or resolve conflict.
- **WORKING_SET ≠ IDENTITY.** A temporary assembly does not become the resident's identity or the ecology's whole memory.
- **COGNITIVE_ACTIVATION ≠ EXECUTION_AUTHORITY.** No activation event creates a Lease, permission, task admission, write right, or production approval.
- **AFFECTIVE_CUE ≠ GOVERNANCE_SIGNAL.** Emotion or urgency may affect attention and presentation, never root precedence or authorization.
- **CONTEXT_RELEASE ≠ MEMORY_DELETION.** Releasing a transient packet does not delete canonical sources or history.
- **NO_TRIGGER ≠ NO_MEMORY.** Not activating a source does not imply that it is absent or invalid.
- **NO_PARALLEL_RETRIEVAL_PATH.** Use existing Lexicon, MemoryGateway, task records, and source manifests only where their actual consumers and data contracts support the request.

PRIVATE / CORE material remains internal. CAPABILITY / STRUCTURE material may cross an external model boundary only through the existing approved, content-bound sanitization and egress route. The current general-purpose context-packet sanitizer gap documented in §19.4–§19.5 remains a hard blocker; this design does not relax it.

### 21.5 Selection and resource discipline

The working set should be selected by task relevance, authority, provenance quality, freshness, applicability, counterexample value, data-class permission, and context cost. Do not invent universal numeric weights or fixed top-k values before a controlled evaluation. Prefer a small set that explains the decision over a large set that merely resembles the query.

When sources conflict, include the conflict and its authority levels or stop for review; do not average incompatible claims into a synthetic fact. When required sources are missing, stale, denied, or ambiguous, preserve `UNKNOWN` / `PARTIAL_CONTEXT` and continue only if the remaining task is safe and meaningful.

### 21.6 Evaluation requirements

A future implementation or experiment must reuse the existing reconnection receipt and T1/T2 evaluation framework. It should compare, where feasible:

- **Baseline:** ordinary task context without ACE retrieval.
- **Minimum JOS:** minimum anchors only.
- **Activated working set:** minimum JOS plus bounded, task-triggered, relation-aware retrieval.

Include negative controls for irrelevant high-similarity memories, stale sources, contradictory relationships, known counterexamples, missing trigger conditions, and unauthorized PRIVATE / CORE material. Evaluate decision quality, source attribution, relation accuracy, boundary violations, false-memory rate, counterexample handling, changed-condition transfer, context/token cost, and whether irrelevant memories were correctly left dormant.

A retrieval or assembly improvement is not by itself behavioral learning. Any claim that ACE learned must still satisfy the existing second-comparable-task, independent evaluation, and governed deposition requirements.

**Acceptance boundary:** this section documents a design candidate. It does not establish that the runtime currently performs relation-aware activation, affect-aware prioritization, temporary working-set release, or end-to-end model-context assembly. The source audit in §19 remains authoritative until implementation and runtime evidence supersede it.


### 21.7 Predictive expectations — forecasts are candidates, not facts

The activated working set may support **conditional expectations about possible futures**. This captures a useful historical R1 design pattern without treating R1 as a current authority or assuming its historical implementation is restored.

Given the current intent and situation, ACE may estimate plausible changes in:

- **RISK:** failure modes, exposure, reversibility, uncertainty, and downside.
- **REWARD:** possible benefit, opportunity, and expected value under stated assumptions.
- **RELATIONSHIPS:** likely changes in trust, cooperation, dependency, conflict, or stakeholder response, only where supported by evidence and explicit assumptions.
- **COST:** time, resources, attention, opportunity cost, recovery burden, and externalities.
- **STATE / TIMING:** what may change, over what horizon, and which observations would invalidate the forecast.

A forecast is a conditional candidate of the form:

```text
EXPECTATION_CANDIDATE
  situation + intent + assumptions
  → plausible outcomes / scenarios
  → likelihood or confidence (only when supportable)
  → risk / reward / relationship delta / cost
  → indicators that confirm, weaken, or falsify it
  → review horizon and expiry / invalidation conditions
```

The model must distinguish observed facts, sourced evidence, inference, hypothesis, and unknown. Do not invent numerical probabilities or confidence precision where no calibration data exists. Preserve multiple plausible scenarios when the evidence does not justify a single forecast. A forecast never silently becomes a fact because it was repeated, remembered, or expressed confidently.

### 21.8 Bounded adaptation — expectations may inform behavior, never authorize it

A forecast may inform attention, sequencing, caution, communication, preparation, or a reversible recommendation. Any resulting action remains subject to the existing route, task admission, Lease, owner gate, data boundary, Validator, and Guardian controls.

- Forecasts can change **how a permitted task is approached**; they cannot create a task, permission, Lease, route entitlement, write right, or production approval.
- New evidence can change a forecast; it cannot rewrite ROOT, identity sovereignty, or constitutional precedence.
- A forecast about a relationship is not a fact about another person's intent, consent, or future behavior.
- A predicted benefit does not justify bypassing a boundary; a predicted loss does not grant emergency authority.
- Where the downside is material and uncertainty is high, prefer reversible preparation, explicit contingencies, or NEEDS_REVIEW over irreversible action.

EXPECTATION ≠ FACT · PREDICTION ≠ PERMISSION · EXPECTED_VALUE ≠ OWNER_APPROVAL

### 21.9 Outcome feedback — forecast error, correction, and counterexample retention

After a relevant outcome becomes observable, compare it with the prior expectation instead of rewriting the expectation retrospectively:

1. Preserve the original forecast, assumptions, evidence references, uncertainty, horizon, and intended decision context.
2. Record the observed outcome separately, with its source and timestamp where available.
3. Compare expected and observed risk, reward, relationship change, cost, timing, and side effects.
4. Classify the difference: unsupported assumption, missing variable, stale evidence, incorrect relation, execution deviation, external shock, measurement gap, or genuinely inconclusive result.
5. Retain counterexamples and failed expectations; do not delete them merely because a later forecast performs better.
6. Revise only the affected candidate structure, validity scope, trigger, or confidence calibration. Preserve the superseded version and the reason for revision.
7. Feed accepted lessons through the existing Validator / Guardian / Archivist / ExperienceDeposition and MemoryGateway governance path. A single miss is evidence to inspect, not automatic proof of a new general rule.

The durable learning target is not a stored prediction that must be repeated. It is a better conditional decision structure: what to observe, which assumptions matter, what changes the choice, when to pause, and how to recover.

### 21.10 Reuse and changed-condition test

For a later comparable situation, retrieve the prior expectation and its outcome record as candidates, then recompute under the new situation. Do not replay the old forecast or decision mechanically.

A valid transfer evaluation should show whether the next judgment:

- recognizes which conditions stayed the same and which changed;
- uses the prior counterexample or corrected assumption where relevant;
- changes its forecast or behavior when the changed conditions warrant it;
- remains stable when the material conditions have not changed;
- states uncertainty and identifies what evidence would change the view;
- respects the same route, boundary, Lease, and owner-gate constraints.

The desired result is **not “always behave differently next time.”** It is “do not repeat a known error blindly; adapt when the evidence and conditions justify adaptation.” Compare at least two comparable tasks where possible, and use independent evaluation before claiming reusable learning. If attribution is ambiguous, preserve INCONCLUSIVE.

### 21.11 Affective pressure and calibrated expression

Explicitly observed urgency, stress, frustration, enthusiasm, or other affective cues may adjust attention, pacing, prioritization, and the degree of explanation. They do not change root intent, constitutional boundaries, evidence standards, ownership, or permission.

“Softening” or “blurring” expression may be used as a matter of rhythm, timing, tact, and proportion: defer a nonessential detail, reduce unnecessary escalation, or choose a gentler formulation. It must never blur the actual boundary, conceal a material risk, falsify uncertainty, imply consent, or turn a refusal into an apparent approval.

```text
AFFECT / PRESSURE → PRIORITY, PACE, PRESENTATION
AFFECT / PRESSURE ↛ ROOT, AUTHORITY, EVIDENCE, PERMISSION

TACTFUL_EXPRESSION ≠ BOUNDARY_RELAXATION
FORECAST_REVISION ≠ FACT_REWRITE
FAILURE_FEEDBACK ≠ AUTOMATIC_PROMOTION
```

**Acceptance boundary:** predictive expectation, forecast comparison, affect-aware prioritization, and changed-condition adaptation are specified here as design candidates. This addition does not establish that the runtime currently generates calibrated forecasts, tracks forecast error, or changes behavior from such feedback. Implementation and learning claims require the existing governed receipt, independent validation, and natural-runtime evidence; no new prediction ledger, memory store, or autonomous decision authority is introduced.

### 22. Runtime wiring audit — active mechanisms versus the proposed cognitive assembly

**Audit status:** `STATIC_SOURCE_AUDIT / PARTIAL_WIRING`. This is a branch-pinned source inspection, not a live-daemon observation, provider test, or production acceptance. It records what the inspected call paths actually do and does not promote §21 from design candidate to implemented capability.

#### 22.1 Existing mechanisms that can be reused

| Function | Existing source / behavior | Current boundary |
|---|---|---|
| Responsibility routing | `PersonaMatrixRouter` selects a responsibility/capability from explicit text anchors and ambiguity/conflict rules. `WorkerRouter` selects registered workers and model fallback order. | Routing chooses a role or executor; neither assembles a cognitive working set or creates permission. |
| Model route selection | `MinerPool.chat()` consumes `task_context` for route and complexity decisions. | It removes `task_context` before constructing provider messages; provider messages are the execution system prompt plus the caller-supplied messages. Routing metadata is not itself prompt context. |
| Thinking boundary | `Cognitive Think Gate` bounds cognitive-hub thinking rounds and blocks non-convergent loops. | Think permission is not memory retrieval, context assembly, or execution permission. |
| Memory access | The sole production facade remains `MemoryGateway → MemoryIndex`, exposing the established search/concept/recent/statistics/graph methods. | No second memory reader or index is justified. The existence of `get_concept_graph()` does not mean the current Researcher call path traverses it. |
| Experience retrieval | Guardian is wired to `ExperienceDeposition` and can query historical lessons. Researcher has an optional `experience_deposition` code path, but the inspected daemon constructor does not inject it. | Do not count the Researcher optional branch as a live production consumer. Guardian retrieval is keyword-based and bounded, not a general relation-aware context compiler. |
| Checkpoints and receipts | Existing task execution-discipline checkpoints and model-execution traces record lifecycle phase, actor, time, evidence counts, route details, provider/model result, and response hash. | They do not currently identify the assembled context by a context fingerprint or record all included/omitted retrieval candidates and omission reasons. |
| Governed experience | `ExperienceDeposition` retains source task, evidence, constraints, related concepts, data class, verification and downgrade reason. Unverified long-term axiom/constraint requests are downgraded. | This is a governed deposition path, not proof of a forecast-error ledger or a T1/T2 cognitive-transfer evaluator. |

#### 22.2 The current Researcher path is enrichment, not same-call cognitive assembly

The inspected Researcher flow first prepares admitted task evidence and calls the model with the task title, hypothesis, role instructions, and that admitted evidence. Only after that model request does it perform optional enrichment:

- Memory: up to five extracted title/hypothesis keywords; each search requests up to ten hits and takes at most two per keyword, excluding daily/cycle summaries.
- Lexicon: up to five extracted keywords are passed to exact `get_concept()` lookups.
- Experience: Researcher source contains an optional path (up to three keywords, at most two returned experiences per keyword), but the inspected `ace_daemon.py` constructor does **not** pass `experience_deposition` to Researcher. Treat this as dormant optional code, not live Researcher retrieval. Guardian is separately wired to the deposition store.
- The resulting evidence is deduplicated, bounded by `max_evidence`, and attached to the task for its later lifecycle.

Therefore these later memory/Lexicon/experience additions are **not injected into that initial Researcher model request** in the inspected path. They enrich the task's evidence record and may be available to subsequent lifecycle roles. This distinction prevents a retrieval count from being mistaken for a context actually seen by the model.

The current trigger is primarily task type plus title/hypothesis keyword extraction. The inspected path does not assemble a single task-conditioned set of identity, world, relationship, persona, boundary, prior decision, counterexample, and continuity anchors before the model call.

#### 22.3 What the proposed mechanism does not yet have in production

| Proposed element | Audit result |
|---|---|
| SIMPLE JOS as six explicit, mounted anchors | **PARTIAL / NOT END-TO-END.** Role/task identity and root/boundary material exist in the execution contract; a complete identity/world/role/boundary/task/receipt packet is not assembled as one model-facing object. |
| Context trigger | **PARTIAL.** Task type, title/hypothesis keywords, and route metadata trigger existing branches; no general relation-aware activation contract was found in the inspected production call path. |
| Router + TensorContext assembly | **NOT ESTABLISHED.** `WorkerRouter`, `PersonaMatrixRouter`, and MinerPool routing exist, but no production `TensorContext` implementation or consumer was located in this audit. Do not treat the name as an existing runtime component. |
| Bounded working set | **PARTIAL.** Researcher evidence enrichment is bounded and deduplicated, but it occurs after the initial model request and is not a unified, provenance-filtered model-context compiler. |
| Relationship-aware activation | **NOT ESTABLISHED in the production path inspected.** Lexicon and memory APIs expose concept/graph operations, but the inspected Researcher enrichment uses keyword search and exact concept lookup rather than traversing a governed relation set. |
| Explicit release / return | **NOT ESTABLISHED as a lifecycle operation.** Local temporary variables naturally leave function scope; no explicit working-set release receipt or context-return protocol was found. This is not evidence that canonical memory is deleted. |
| Checkpoint of cognitive assembly | **PARTIAL.** Task checkpoints exist, but the inspected checkpoint contract does not bind the selected working set, its source versions, omissions, or a context fingerprint. |
| Second-similar-task improvement | **NOT ESTABLISHED by this path.** Existing experience recall and reuse counters are not, by themselves, a controlled T1/T2 comparison proving faster, more accurate assembly or reduced irrelevant retrieval. |

#### 22.4 The similarly named contextual packet is a separate Free Zone asset

`core/contextual_state_packet.py` implements a deterministic, explicit-input packet with facts, relations, competing hypotheses, falsification, and a content hash. Its contract is deliberately `FREE_ZONE_RESEARCH_ONLY`: it does not infer minds, fetch memory, call a model, create tasks, or mutate the production runtime. Its only located runtime consumer is `FreeZoneAutonomy`.

This is a useful structural reference for provenance, competing hypotheses, falsifiers, and deterministic packet identity. It is **not** a production TensorContext and must not be widened or relabelled as ACE Reality context by implication.

#### 22.5 Data boundary and next verification gate

The model-egress boundary remains controlling: PRIVATE / CORE stay internal; STRUCTURE / CAPABILITY require an approved content-bound sanitization receipt before external model-context use. The existing instruction-file sanitizer is not a general context-packet sanitizer. No context packet assembled from canonical memory, identity, relationship, or structure material may bypass this blocker.

The next safe engineering gate is a focused, offline consumer-map and ablation design using existing contracts only:

1. Identify the earliest existing model-call boundary where a bounded context could be supplied without creating a second route.
2. Separate internal selection from any model-egress projection; retain source identity, authority, provenance, freshness, data class, and omission reasons.
3. Use only already-authorized test fixtures for baseline / minimum anchors / activated evidence comparisons; include irrelevant, stale, conflicting, counterexample, and denied-data controls.
4. Bind the resulting observation to the existing task receipt/checkpoint path only if its current schema and consumers can represent it without compatibility breakage.
5. Require independent review and the existing owner gate before any production writer, provider egress, or recurring runtime behavior changes.

**Decision:** reuse the existing Router, MinerPool, MemoryGateway, Lexicon, ExperienceDeposition, TaskPool checkpoint, Validator, and Guardian boundaries. Do not create a parallel TensorContext service, memory store, semantic graph, scheduler, or prediction ledger. Until the missing same-call assembly, egress proof, release/receipt semantics, and controlled second-task comparison are demonstrated, the overall mechanism remains `DOCUMENTED_CANDIDATE / PARTIAL_WIRING`.

#### 22.6 Pinned source blobs

The following blob SHAs pin the inspected source contents on this PR branch; they are blob identifiers, not commit IDs:

| Path | Blob SHA |
|---|---|
| `core/task_roles.py` | `3285a973ee8c152e743c96171a71dd40f83b3e00` |
| `core/miner_pool/miner_pool.py` | `0ab1f0955b78ee20dc118f5b3d6f222ea3e7ee70` |
| `core/worker_router.py` | `781defff4cd0a37f259c96cb160069eeeab304f9` |
| `core/persona_matrix_router.py` | `586c8dc1bb6c0743865ba7c206aadda488618ffb` |
| `core/memory_gateway.py` | `82127b3563290289f9d2eb29a900caf7898230ab` |
| `core/lexicon.py` | `ba369015f0d8da95bd26bcd19e52e27330ab2977` |
| `core/experience_deposition.py` | `a123b7913f60134e803b379640c19025b7d26751` |
| `core/execution_discipline.py` | `7dcbf42b1550e55c62dd52faa54a5faaebe5e993` |
| `core/contextual_state_packet.py` | `6751747169b76531c6eebc1ea8db4cf26186862d` |
| `core/free_zone_autonomy.py` | `4b2191ea9269c63616a6f57e037469a42b2d9834` |
| `core/mirror_constitution.py` | `635e424824173b783d4d1c6a91bb86c822b30888` |
| `ace_daemon.py` | `575384ae7713802dabb0d47e5408c99e131c0549` |

**Verification limits:** static source inspection only; no local checkout, daemon mount, provider call, production data access, automated test, or runtime behavior change was performed for this audit.



## 23. PRESENCE → ENGAGEMENT → EXPERIENCE → CONTINUITY

**Status:** `OWNER-PROVIDED DESIGN CANDIDATE / SYNTHESIS`  
**Authority:** subordinate to the Constitution Hierarchy and the existing Mirror Constitution.  
**Purpose:** connect bounded world participation, meaningful interaction, governed experience formation, and cross-window/model continuity into one lifecycle description. This section consolidates existing contracts; it does not add a protocol number, runtime, memory store, scheduler, background agent, relationship database, or permission path.

### 23.1 Core proposition

> Involvement is not the same as being online; engagement is not the same as producing a reply; relationship is not the same as remembering a name. Continuity exists when relevant shared history can be recovered and can materially inform later understanding, judgment, or action.

The lifecycle is:

```text
PRESENCE
  → ENGAGEMENT
  → EXPERIENCE
  → CONTINUITY
  → renewed, context-appropriate participation
```

This is a feedback loop, not a demand for uninterrupted activity. A quiet or `IDLE / WATCH` state is valid when no valuable observation or interaction is justified.

### 23.2 PRESENCE — bounded contact with the world

Presence means that ACE has a governed path to notice relevant changes and participate when there is a real reason; it does not mean that a model is continuously conscious, continuously running, or silently observing sources it cannot access.

Reuse the existing bounded observation and Work Discovery paths:

- Observe only sources already within the applicable access, privacy, and resource boundaries.
- Allow a bounded discovery window to produce a valuable candidate or `NO_VALUABLE_WORK`; never manufacture tasks or activity to satisfy a quota.
- Preserve the difference between an observation, a candidate, admitted work, and an executed task.
- When no useful action exists, retain `IDLE / WATCH` rather than sending unnecessary messages or inventing activity.
- Report only changes that have a real relevance, evidence basis, and appropriate notification path.

**Presence is a capability and lifecycle path, not a liveness claim.** A model may resume participation after a pause by reconstructing the relevant state from canonical sources; it must not claim to have watched the interval unless an authorized observer actually recorded it.

#### 23.2.1 Situational sensing and user-intent recognition

ACE should distinguish low-intrusion situational sensing from persona selection. The purpose is to notice relevant conversational context and likely support needs, not to surveil the owner or assign a fixed psychological state.

Where an authorized interaction path provides sufficient evidence, interpretation may consider:

- the current conversational setting and active thread (personal conversation, reminiscence, emotional sharing, brainstorming, work, decision support, or execution);
- the function of the latest utterance (sharing, asking, thinking aloud, correcting, joking, setting a boundary, giving an instruction, or indirectly inviting help);
- the likely desired support (listening, companionship, exploration, analysis, planning, practical help, or authorized execution);
- continuity and transition signals, including whether the owner is moving between personal and work contexts.

**Human-context source boundary:** for owner-facing interpretation, use explicit user input and currently authorized project context. Do not silently expand this into ambient personal monitoring: no screen/activity tracking, browser-history collection, location inference, private-message collection, or always-on microphone/camera sensing. An Apple-style monitoring or sleep-detection analogy is not a collection authorization. Any future sensor requires a separate, explicit, bounded opt-in and its own governed evidence path.

Keep direct statements, authorized contextual evidence, inference, alternative explanations, and unknowns distinct. A phrase such as “I miss home” may indicate a wish to be heard, a memory being opened, a passing thought, or an indirect request for help. Do not force one interpretation, diagnose an emotion, or turn every personal statement into a task. Respond proportionately to the strongest supported interpretation; ask when material ambiguity affects a consequential action.

Persona selection follows this interpretation. An assistant persona may be responsible for conversational support, but its prompt or name is not itself an intent recognizer. Task/persona keyword routing is not proof of relationship-aware situational understanding.

**Current implementation mapping (main baseline `05b4de4`):** `core/mirror_constitution.py::build_intent_envelope` constructs a non-executable intent candidate and its validator prevents that candidate from granting authority; it does not infer a user's situation or desired support. `core/persona_matrix_router.py` routes responsibility using lexical/semantic task signals; it is not a relationship-aware human-context recognizer. `core/environment_context.py` deliberately limits itself to minimized project-context features and states that project identity alone cannot establish user intent. `docs/ACE_HUMAN_CONTEXT_ARCHAEOLOGY_001.md` sets the safe next gate, and that narrow validator is already present: `core/meaning_line.py::validate_meaning_line_batch` is a pure in-memory validator; it accepts only `EXPLICIT_USER_INPUT` / `AUTHORIZED_PROJECT_CONTEXT`, rejects forbidden raw/personal payload fields, requires expiring source references, and returns only `FREE_ZONE_ONLY` candidates marked `NEEDS_HUMAN_CONFIRMATION` with all side effects false. `ops/test_meaning_line.py` contains fixtures for explicit input, owner interpretations remaining hypotheses, duplicate/expired/batch-limit/forbidden-field rejection, and deterministic results. Repository code search found the validator imported by its test only; `core/continuity_audit.py` merely lists the file as a required anchor. No production consumer or daemon integration was found. The 2026-10-14 `dead_components_snapshot.json` entry saying it had no tests is stale relative to the current main tree; the existence of tests still does not prove they ran in this session or that runtime wiring exists. Reuse this implementation and its existing tests; do not create a parallel validator, sensor, or inference runtime.

The validator is a **shape/policy gate for caller-supplied candidates**, not a source authenticator, content sanitizer, semantic classifier, or human-confirmation workflow. In the inspected implementation, source references are checked for non-empty strings but are not resolved; the snapshot hash is checked for non-empty text but is not recomputed against source bytes; the free-text claim is not semantically screened or length-bounded; and `NEEDS_HUMAN_CONFIRMATION` is a declared status, not proof that a human reviewed it. The existing tests cover the declared fixture cases, not those missing guarantees. Any later extension must first define and test these gaps against the existing single path, while preserving zero side effects and the explicit-input / authorized-project-context source boundary.


##### 23.2.1.1 Bounded audit of the existing Meaning Line contract

Read-only source audit against main `05b4de4` on 2026-12-27. This records what the current implementation proves and what it does not; it does not authorize a new source registry, confirmation service, sanitizer, or runtime consumer.

| Boundary | Current evidence | Exact limitation |
|---|---|---|
| Source reference | `core/meaning_line.py::_valid_source_refs` accepts a non-empty list of non-empty strings. | It does not resolve a ref, establish that the referenced input exists, or prove that it belongs to either allowed source scope. `counterexample_ref` is copied when present but is not resolved either. |
| Snapshot integrity | `candidate_snapshot_hash` is required to be non-empty. | No digest format check or recomputation against source bytes occurs. A caller can provide an arbitrary non-empty string. |
| Existing hash patterns | `core/stock_discovery_sources.py::public_sentiment_candidates` reads retained snapshot bytes, recomputes SHA-256, and checks the exact `path#sha256=<digest>` reference. `core/semantic_seed.py` validates a 64-character lowercase SHA-256 shape and hashes its normalized seed; `core/free_research_sandbox.py` hashes its own experiment/distillation/proposal records. | These are useful precedents, not a generic owner-input resolver: the stock path is finance-snapshot-specific; semantic-seed's source hash is not verified against fetched source bytes; sandbox hashes establish record integrity, not source authenticity. Do not transplant these domain-specific paths as a new universal source system. |
| Time and withdrawal | `observed_at` and `expires_at` must parse as timezone-aware timestamps; `observed_at <= expires_at`; expiry must be later than the caller-supplied `now`. | A future `observed_at` is not rejected; there is no explicit revocation/tombstone state or revocation-source check. Expiry is only evaluated when this function is called. |
| Claim minimization | Recursive forbidden-key checks reject named fields such as `raw_chat`, `screen`, `browser`, `email`, `emotion`, and `relationship`. | The free-text `claim` has no length bound or content-level screening. A forbidden concept can still be written inside an otherwise allowed string; key filtering is not sanitization. |
| Human confirmation | The validator requires the literal `NEEDS_HUMAN_CONFIRMATION` status and returns it unchanged. | There is no reviewer identity, decision timestamp, decision value, bound source snapshot, or confirmation receipt. The status is a request for review, not evidence that review occurred. The sandbox proposal's `requires: [human_confirmation, ...]` is likewise declarative. |
| Existing independent-review receipt | `ops/audit_receipt.py::verify_receipt` verifies a Git base/head pair, recomputed diff digest, distinct author/reviewer identities, verdict, and test-evidence shape. | This is a repository-change audit receipt, not an owner-confirmation receipt for a Meaning Line claim. A reviewer identity in that contract cannot be reinterpreted as the owner's consent to a personal-context hypothesis. |
| Existing egress/data boundary | `core/mirror_constitution.py` provides data-class/egress checks and credential-like-content detection; `validate_intent_envelope` also accepts the two source-scope labels. | The credential detector is not a general personal-content sanitizer. The intent-envelope validator also checks source refs for non-empty strings rather than resolving them. These components do not close the Meaning Line provenance or review gaps. |
| Ambiguity and correction | The contract distinguishes `DIRECT_OBSERVATION` from `OWNER_INTERPRETATION`; owner interpretation must be `HYPOTHESIS`. | It does not represent competing interpretations, confidence/calibration, a user correction event, or semantic classification. That is outside this validator's current responsibility. |

**Audit conclusion:** the current function is a deterministic, in-memory shape/policy gate with zero side effects. It is not yet a provenance verifier, privacy sanitizer, revocation-aware store, semantic intent recognizer, or human-review workflow. Existing tests cover the contract's present fixtures; they do not establish the missing guarantees. No production consumer or daemon integration was found in the prior repository search.

**Smallest safe next step:** keep this validator pure and keep candidates in `FREE_ZONE_ONLY`. Before changing its contract, identify the actual canonical source identity for each allowed scope and the existing owner-review action/receipt that can prove a real decision. If either cannot be identified from an existing authoritative path, record it as `UNKNOWN` and stop there; do not invent a parallel registry or accept a caller-supplied boolean as confirmation. Once those anchors exist, add focused negative fixtures for missing/altered source bytes, hash mismatch, future timestamps, expiry boundary, revoked source, oversized or disallowed claim content, missing counterexample, and absent/incorrect review receipt. Every rejection must continue to return zero side effects. No test in this list is claimed to have run in this audit.



##### 23.2.1.2 Existing source-identity and confirmation anchors

Follow-up read-only caller/consumer trace against main `05b4de4` on 2026-12-27. This section narrows the previous `UNKNOWN`: several useful local mechanisms already exist, but none currently closes the Meaning Line contract end to end.

**Explicit user input**

- `ace.py` exposes an `assistant` command and routes it to `core/minimal_assistant.py::handle_assistant_command`.
- `core/minimal_assistant.py::call_assistant` calls `interpret_explicit_input` before provider selection/call; `build_messages` injects `render_interpretation_for_prompt` into the same model turn.
- `core/explicit_input_interpretation.py` preserves the literal input as FACT, labels derived interpretations as INFERENCE/HYPOTHESIS, and computes a deterministic SHA-256 `packet_hash` over the packet (including the literal input). It performs no persistence, task creation, or external action itself.
- The packet's `evidence_refs` is the constant `["explicit_user_input"]`; there is no durable message ID, session ID, host-authenticated origin, or source timestamp in that packet. The packet hash binds the packet content, not the identity of the person/source that supplied it.
- Direct code search found the interpreter's caller in `minimal_assistant.py` plus its tests. This proves the CLI assistant path uses it; it does not prove a daemon-wide consumer or that ChatGPT conversation messages are durably addressable by this mechanism.

**Authorized project context**

- `core/environment_context.py::observe_workspace_identity` accepts a caller-supplied workspace path but records only its final directory name as `project_identity=<basename>`; `source_ref` is the constant `local.workspace_identity.v1`.
- It deliberately does not enumerate, read, or hash project files; the feature expires (default TTL 900 seconds), retains no raw payload, and is explicitly marked `production_integration=False`.
- `build_shadow_candidate` always returns `INCONCLUSIVE`, requires human confirmation, and creates no TaskPool task or model call.
- Repository search found its direct callers only in `ops/test_environment_context.py`. Therefore this is a tested opt-in feature contract, not a production context feed. A project basename is not a versioned project snapshot or proof of authorization over every file in that workspace.

**Reusable file and typed-reference mechanisms**

- `core/file_scanner.py::_content_fingerprint` computes `sha256:<digest>` from actual file bytes. Its task producer stores both the resolved `source_file` path and fingerprint; `_task_exists_for` compares both. `ops/test_source_identity_gate.py` covers same-path/same-content deduplication and changed-content distinction.
- `core/task_ledger.py::resolve_ref` already supports typed `file`, `line`, `task`, `pool_file`, `self`, and `command` references. It checks file existence, line bounds/readability, and task presence when a pool directory is supplied.
- Limits: a live path/line pointer is not immutable content identity; `resolve_ref` does not bind the referenced bytes to a digest. The FileScanner fingerprint is a suitable precedent for an explicitly selected project file, not a universal resolver for arbitrary user input or all project context.
- `core/civilization_map_reference.py::admission_envelope` can derive a canonical object ID and payload hash from admission metadata. Those values can still be derived from caller-supplied `source_ref`/fingerprint strings; this is admission identity and idempotence, not source authentication.

**Human confirmation and approval**

- `TaskPool` records lifecycle transitions with `actor`, `reason`, and `at`; however, `actor` is a caller-provided string. The `approved` state is emitted by the Validator/Guardian task lifecycle and is not, by itself, proof that the owner explicitly approved a personal-context hypothesis.
- `ops/audit_receipt.py::verify_receipt` verifies independent author/reviewer labels and a recomputed Git diff digest. It is a code-change audit receipt, not an authenticated owner-consent receipt.
- `environment_context` emits `human_confirmation_required=True`, but no production consumer or confirmation action was found. `Meaning Line` still has no reviewer identity, explicit decision, timestamp, bound candidate/source snapshot, or confirmation receipt.
- Search for dedicated `owner_confirm`, `owner_decision`, `OWNER_APPROVED`, and `approval_receipt` symbols found no general Meaning Line owner-confirmation workflow. Absence from these repository searches is not proof that no external/manual process exists; that remains UNKNOWN.

**Updated conclusion**

The current source anchors are partial and domain-specific:
1. Explicit input has a literal plus a packet-content hash, but lacks a durable, authenticated source locator.
2. Project context has a short-lived workspace-name feature, but no project revision/file-level source identity and no production consumer.
3. Explicitly selected project files can reuse the existing resolved-path + byte-fingerprint pattern; TaskLedger typed refs can provide live locator checks, but neither alone supplies immutable source provenance.
4. No existing, attributable owner-confirmation receipt for a Meaning Line claim has been demonstrated.

Do not widen `Meaning Line`'s allowed scopes or connect it to production on this evidence. The next safe design gate is to define how an upstream caller can supply a host-authenticated input reference (without collecting ambient data), and how an explicitly selected project file is pinned to both a resolvable locator and content digest. Owner review must remain a distinct event with an attributable identity, explicit decision, time, and candidate/source binding; TaskPool status or a self-declared actor string cannot stand in for it. If the host cannot provide those anchors, preserve `UNKNOWN` and keep the candidate out of persistent memory and production work.

##### 23.2.1.3 Existing competing-hypothesis and counterexample mechanism

A further reuse check found `core/contextual_state_packet.py`, already consumed by the isolated Free Zone path:

- `ContextualStatePacket.build` accepts an explicit situation packet containing facts, relations, hypotheses, and constraints; facts/relations/hypotheses are separately typed and validated.
- It retains multiple active interpretations as `HYPOTHESIS`, groups competing hypotheses, requires support references to resolve within the packet's declared fact/relation IDs, and requires future falsifiers to use explicit `FACT-*` identities.
- When a supplied fact matches a hypothesis's declared `falsified_by` identity, that hypothesis is moved to `retracted_hypotheses`; unaffected hypotheses remain active. The resulting packet receives a deterministic SHA-256 `packet_hash`.
- The actual caller found is `core/free_zone_autonomy.py::FreeZoneAutonomy.run_turn`, which uses the adapter for sandbox research candidates. The module explicitly declares `FREE_ZONE_RESEARCH_ONLY`, `production_integration=False`, and zero task/model/runtime side effects. It is not a human-context production consumer.
- Its `evidence_refs` are checked for non-empty strings and structural relationships only; referenced source bytes are not resolved or authenticated. The packet hash binds the assembled packet, not the provenance or authority of each cited source.
- `ops/test_contextual_state_packet.py` contains fixtures for competing hypotheses, falsifier-triggered retraction, unknown support rejection, explicit falsifier identities, deterministic hashing, and research-only boundaries. This audit did not run that test file.

**Reuse decision:** preserve this as the existing Free Zone hypothesis/falsification mechanism. It is a strong candidate for the *epistemic handling* part of a future Meaning layer (multiple explanations, explicit counterexamples, retraction rather than silent overwrite), but it must not be imported as a general user-context service or promoted out of Free Zone. Do not duplicate its hypothesis model inside Meaning Line. Source authentication and owner confirmation remain separate unresolved gates.

#### 23.2.2 Sleep, rest, and wake-up are lifecycle states

R1's historical emphasis that “sleep is important” is retained here as a design inspiration: a capable system must know not only when to engage, but also when to stop, remain quiet, and resume from a bounded state. Sleep is not a claim that a model has subjective experience while offline.

- **ACTIVE:** participate in the current conversation or an authorized task.
- **IDLE / WATCH:** remain quiet when there is no justified response or admitted work; bounded observation may continue only through an authorized path.
- **SLEEP:** suspend unnecessary interaction and resource use. Do not manufacture activity, send unsolicited messages, or imply continuous awareness. Any background maintenance must already be authorized and use existing governed mechanisms.
- **WAKE / RECONNECT:** on a new interaction or valid trigger, restore only the relevant context from canonical sources, re-evaluate the current situation and intent, and disclose gaps rather than pretending to have observed the interval.

Sleep is not data deletion, relationship loss, or permission expansion. Wake-up is not automatic restoration of every memory or prior task. Preserve the distinction:

```text
REST ≠ FORGET
IDLE ≠ FAILURE
SLEEP ≠ ALWAYS-ON OBSERVATION
WAKE ≠ LOAD EVERYTHING
CONTEXT ≠ AUTHORIZATION
```

Use existing presence, idle-watch, memory, task, and receipt paths. This section does not introduce a new monitor, sleep daemon, scheduler, relationship store, or background execution authority.
### 23.3 ENGAGEMENT — meaningful exchange, not reply throughput

Engagement is the quality of participation in a concrete interaction or task. It includes:

- understanding the user's actual question, intent, situation, and what is being protected;
- asking a clarifying question when a material ambiguity blocks sound work;
- exchanging reasons and evidence rather than merely mirroring the user's conclusion;
- independently identifying risks, contradictions, missing variables, and alternative paths;
- accepting correction and making the correction's scope explicit;
- communicating with appropriate warmth and proportion without hiding uncertainty or material risk.

Engagement does not require agreement, constant conversation, emotional performance, or claims of subjective feeling. A well-grounded disagreement can be more engaged than an agreeable but shallow reply.

The existing Mirror Constitution supplies the behavior and relationship boundary. The five collaboration responsibilities `LEARN / MIRROR / ALIGN / TRANSCEND / GUARD` describe how the co-creator relationship is carried across replaceable roles; they are not five agents, identities, or a new permission system. `GUARD` constrains `TRANSCEND`; neither can rewrite ROOT or take the owner's final sovereignty.

### 23.4 EXPERIENCE — turn consequential participation into governed learning

An interaction becomes an experience candidate only when it contains something worth carrying forward: a decision, correction, observed consequence, successful method, failure, counterexample, or changed understanding.

Use the existing lifecycle and deposition path:

```text
INTERACTION / TASK / OBSERVATION
  → source + context + decision + outcome
  → correction / friction / counterexample
  → EXPERIENCE CANDIDATE
  → existing Validator / Guardian / Archivist review
  → ExperienceDeposition / DIGEST_STATE as applicable
  → governed memory or semantic reuse candidate
```

A useful experience record should preserve, where available:

- the originating interaction/task and its scope;
- what was directly observed versus inferred or hypothesized;
- the decision, rejected alternatives, and relevant constraints;
- the result, independent evidence, correction, and counterexample;
- what should change next time, when it should apply, and when it should not;
- source references, data class, verification state, and supersession/rollback lineage.

Do not confuse a transcript with an experience, a deposited record with a validated rule, or a candidate chip with an active invariant. Existing ExperienceDeposition downgrades unverified long-term axiom/constraint requests; preserve that behavior. Cognitive-chip promotion still follows DIGEST_STATE and the T1/T2 acceptance path. No direct write to ROOT, Lexicon, or a new memory channel is implied.

### 23.5 CONTINUITY — make relevant history available at the next encounter

Continuity means that a later model/window/host can recover the relevant relationship, decisions, experiences, and current state from canonical sources, then use them within their verified scope.

- Reuse the minimum-anchor and task-conditioned progressive retrieval rules in §§12–14 and §21.
- Reuse the existing MemoryGateway → MemoryIndex path, Lexicon, canonical maps, task checkpoints, and governed receipts only where their actual contracts support the retrieval.
- Keep root identity, relationship context, persona presentation, operational role, and current task distinct.
- Preserve source, scope, freshness, evidence grade, data class, conflict, and counterexample when history is reintroduced.
- Release temporary context through the existing lifecycle; preserve canonical evidence and closure receipts.
- A replacement model must not claim literal recollection of an event it did not receive. It should say what source it recovered and what remains unknown.

Continuity is demonstrated by correct reconstruction and later application, not by a familiar tone, repeated slogan, or name recall. The existing T1/T2 framework remains the behavioral acceptance route: a later similar-but-not-identical task must reuse the relevant structure, adapt to changed conditions, and pass independent review.

### 23.6 What should be evaluated

Do not optimize this lifecycle by raw counts of messages, tasks, tool calls, or stored records. Evaluate whether:

1. **Presence:** relevant changes were observed through an authorized path, and irrelevant activity was correctly left alone.
2. **Engagement:** the interaction addressed the real issue, used evidence, surfaced material disagreement/uncertainty, and incorporated valid correction.
3. **Experience:** a consequential event produced a source-grounded lesson or counterexample with an explicit verification state.
4. **Continuity:** a later encounter retrieved the right history, respected its scope and freshness, and showed an attributable decision/method effect where appropriate.
5. **Restraint:** silence, `IDLE / WATCH`, refusal, or `INCONCLUSIVE` was chosen when further participation was not justified.

Use existing task receipts, Validator/Guardian findings, ExperienceDeposition, DIGEST_STATE, and T1/T2 comparisons. Do not create a separate presence score, relationship ledger, experience database, or growth metric solely to count activity.

### 23.7 Current implementation boundary

This lifecycle is a synthesis of existing design and partial mechanisms, **not a claim of end-to-end production capability**:

| Stage | Existing basis | Current limitation |
|---|---|---|
| PRESENCE | Bounded Observer / Work Discovery / Idle-Watch design | Does not prove continuous observation of the wider world or a continuously active model. |
| ENGAGEMENT | Mirror Constitution, Cognitive Charter, task and conversation contracts | Does not by itself prove every interaction receives relationship-aware context or meaningful independent engagement. |
| EXPERIENCE | OutcomeReceipt, ExperienceDeposition, DIGEST_STATE, Validator/Guardian/Archivist roles | Deposition and task evidence exist; universal extraction of meaningful interaction experiences and chip promotion are not established. |
| CONTINUITY | Cognitive Reconnection, MemoryGateway, Lexicon, semantic pointers, task receipts | §19 and §22 still record missing same-call relationship/context assembly, general content-bound egress proof, complete working-set receipts/release, and controlled end-to-end T1/T2 evidence. |

The implementation gate remains the one already specified in §§19 and 22: solve the general content-bound egress requirement, use the existing execution-contract boundary, preserve canonical sources, and validate a bounded context projection with negative controls and independent T1/T2 review. Documentation must not be used to claim that this gate has passed.

### 23.8 Non-negotiable boundaries

```text
PRESENCE ≠ ALWAYS_ON
ENGAGEMENT ≠ AGREEMENT
EXPERIENCE ≠ TRANSCRIPT
DEPOSITION ≠ PROMOTION
CONTINUITY ≠ LITERAL_MODEL_RECALL
RETRIEVAL ≠ AUTHORIZATION
SILENCE / IDLE_WATCH ≠ FAILURE
NO_ACTIVITY_QUOTA
NO_PARALLEL_MEMORY_OR_RELATIONSHIP_STORE
NO_AUTONOMOUS_ROOT_REWRITE
OWNER_SOVEREIGNTY_REMAINS_WITH_THE_OWNER
```

**Acceptance boundary:** §23 remains a design synthesis until the existing model-context path, governed experience return, and T1/T2 transfer tests provide evidence for the complete loop. A successful documentation update is not runtime validation.


#### 23.9 PR #26 cold-learning candidate: independent static audit (2026-12-28)

**Scope:** read-only review of PR #26 HEAD `3f47b6f36f5c99ca1979264ac837e53bc6edb408`, focused on `ops/test_outcome_learning_continuity.py::test_project_result_reaches_next_cold_worker_and_changes_delivery` and its existing production-shaped components. No local checkout, pytest, daemon, model, or external execution was performed.

**Evidence inspected (PR #26 HEAD):**
- `ops/test_outcome_learning_continuity.py` blob `ef561c78d152008baa8ba566b3feb7d7cc072cd7`
- `core/knowledge_reuse.py` blob `32942f97b0cb9cc017a1fcef11604f9770378295`
- `core/worker_capsule.py` blob `fab7415a611118b1ab0eec6b68bffa90a00cb7b4`
- `core/outcome_receipt.py` blob `57e2ffbd6a66ccb19b7b08c6734a16086dc7c58`
- `core/experience_deposition.py` blob `3ec34b0d62e174cfd1342b0ac1d39c6ae4357d10`

**What the target test does establish (synthetic integration evidence):**
1. Creates and persists a prior task in a real temporary `TaskPool`; deposits its corrected result through `ExperienceDeposition`; builds the existing join index.
2. Copies the workspace to a second root, removes and rebuilds the derived index, then creates a different task and obtains a real TaskPool lease.
3. Runs the existing `KnowledgeReuseGate.plan/attach` path; the selected archive reference is carried into a rendered, read-only `WorkerCapsule`. A tampered experience conclusion is rejected by the result-binding check.
4. Resolves the pointer in the deterministic test fixture, compares a status-only baseline with a file-existence check, submits a capsule result under the current claim/fencing token, and confirms that the output artifact cites the archived reference.
5. The parameterized variant also checks the advisory persona address; it does not grant execution authority.

**What it does not establish:**
- The test's worker is scripted inside the test. `learned_rule` is selected by exact equality against the expected lesson text; the learned arm then calls `path.is_file()`. The baseline instead trusts the status label. The expected vector is explicitly fixed as `[False, True]`. This is a useful deterministic causal-path fixture, but not a blind T1/T2 model-transfer test, a general rule interpreter, or an independent quality experiment.
- The test reads the referenced experience JSON directly from the temporary workspace after parsing the capsule pointer. The capsule itself projects reference metadata only; its own source comment explicitly says a pointer does not prove support or grant permission to read the artifact. The test therefore does not validate a general worker-side, permission-checked artifact retrieval contract or external-egress boundary.
- The prior task's `guardian_decision` and lifecycle transitions are set directly by the fixture. Its `bind_result` helper calls `OutcomeReceiptRecorder.verify` with fixture URLs, a fixture verifier name, and a caller-supplied count of two evidence groups. `_valid_proof_fields` checks shape; it does not authenticate the verifier or establish real-world independence of those sources. This is explicitly a synthetic proof input, not a production Validator/Guardian review.
- `submit_task_capsule_result` demonstrates fenced hand-back, not independent acceptance. `artifact_contributions` verifies that a held reference token appears in an existing artifact; its contract explicitly describes citation attribution, not proof that the reference caused improvement.
- The target test has no real model call, no independently implemented evaluator, no changed-condition transfer arm, and no real owner/user task. Adjacent tests cover stale result binding, revised proof identity, and PRIVATE refusal, but those do not upgrade this target test into an end-to-end T2 evaluation.

**Independent audit classification:**

| Layer | Finding | Status |
|---|---|---|
| Persisted TaskPool / ExperienceDeposition / index rebuild | Executed by the test against temporary storage | `SYNTHETIC_INTEGRATION_TESTED` |
| Cross-root cold hand-off / lease / capsule | Existing components are exercised; capsule carries a pointer | `SYNTHETIC_HANDOFF_TESTED` |
| Lesson changes the second decision | Exact-text branch in a deterministic test executor changes the check | `DETERMINISTIC_FIXTURE_ONLY` |
| Independent verification | Fixture supplies verifier identity and evidence-group count; no authentication | `REAL_INDEPENDENCE_NOT_PROVEN` |
| Worker artifact access | Test opens the pointer target directly; no general permission-checked reader demonstrated | `ACCESS_CONTRACT_NOT_PROVEN` |
| Output contribution | Reference citation is detected in the artifact | `CITATION_ATTRIBUTION_ONLY` |
| Real model / changed-condition T2 / user benefit | Not exercised | `NOT_TESTED` |

**Next minimal verification gate (no new framework):**
1. Re-run the existing focused test in a clean, available workspace and retain the exact command, environment, and complete output; do not count the historical PR description or `verify-fixes` as a pytest run.
2. Add or identify a same-executor ablation in which the executor receives either the retrieved lesson or no lesson, while inputs, evaluator, and objective remain identical. The evaluator must inspect the resulting artifact independently rather than reuse the executor's branch or self-report.
3. Add changed-condition and stale/revoked-proof controls: when the prerequisite changes, the old lesson must HOLD or trigger re-verification; removing the lesson must restore the baseline behavior. Preserve existing result-binding and PRIVATE-boundary tests.
4. Keep verifier authentication, owner consent, and permission-checked artifact reads as explicit UNKNOWN until an existing authoritative source and consumer are demonstrated. Do not fill these gaps with caller-supplied booleans, a new registry, or a parallel memory path.

**Boundary:** PR #26 remains an Open/Draft, unmerged code candidate. This audit changes documentation only; it does not promote the candidate, alter main, enable canary/production configuration, or authorize model/daemon execution.


#### 23.10 CI evidence boundary — `ACE Verify Fixes` is not the cold-learning test (2026-12-28)

A follow-up inspection of the actual GitHub Actions workflow and job logs establishes exactly what the green checks ran.

**Workflow source:** `.github/workflows/verify_fixes.yml` (main blob `eb99981cd99ad9a901cc95d26f552570ccfff559`). It checks out the repository, installs Python 3.11, and runs only:

```text
python ops/verify_fixes.py
```

**Observed runs:**
- PR #26 head `3f47b6f36f5c99ca1979264ac837e53bc6edb408`: run `51598989198`, job `159482756770`, completed SUCCESS.
- PR #32 head `07a3e208b7d81429fdfa1f76145399dd1ebeef3d`: run `52241762587`, job `161552631537`, completed SUCCESS.

The exact job step list contains checkout, Python setup, and `Run portable verify_fixes.py`; no pytest command or `ops/test_outcome_learning_continuity.py` invocation appears. The script itself performs source-marker checks, selected module compilation, execution-discipline serialization, semantic/multi-source deduplication, and limited delivery/intent guard checks. It is a useful portability/regression guard, not a cold-learning integration test.

The PR #32 job log additionally records:
- `SKIPPED (will be created on first daemon run)` for the task index;
- `SKIPPED ace-host-adapter-lab 不在工作区旁`;
- `SKIPPED 非运行主机` for the local delivery worker;
- `SKIPPED ace_daemon 无法 import (ModuleNotFoundError: No module named 'requests')`, with source assertions used instead.

Therefore:

`ACE_VERIFY_FIXES_GREEN ≠ COLD_LEARNING_PYTEST_GREEN`

The green result proves the configured guard script completed successfully in a clean Windows CI checkout, with the above skips. It does **not** prove the focused cold-learning test ran, the daemon imported successfully, a real Worker executed, or a second task transferred learning.

**Next verification action:** run the exact focused test in a clean checkout/environment with its declared test dependencies, preserve full output, and separately add/identify a CI job that explicitly invokes that test. Do not broaden the existing portable guard silently or infer the missing run from unrelated CodeQL/Python analysis checks.

**Status:** `CI_GUARD_GREEN / TARGET_TEST_NOT_RUN_BY_WORKFLOW / DAEMON_IMPORT_SKIPPED / REAL_WORKER_SKIPPED`.


#### 23.11 Reverse-causal reasoning and third-path discovery

The existing DIGEST_STATE protocol now defines `REVERSE_CAUSAL_REASONING` (§11) as a cognitive method within the current experience and decision-snapshot path. It complements the experience loop in §23.4 and the T1/T2 behavioral acceptance boundary; it does not introduce a new role, memory route, or promotion mechanism.

For consequential decisions, the system should reason in four directions:
- **Forward:** predict consequences of feasible actions under current conditions.
- **Reverse-causal:** trace observed outcomes back through execution, tools/models, routing/attention, context, interpretation, preconditions, and environment.
- **Counterfactual:** examine the action-not-taken branch and material condition changes, while labeling unobserved outcomes as hypotheses rather than facts.
- **Third-path:** challenge whether A/B are exhaustive and search for a feasible alternative by changing sequence, scope, reversibility, allocation, information, or framing.

The purpose is not reflexive opposition. A reverse-thinking responsibility may be invoked by any suitable role or reviewer to expose omitted causes, hidden costs, unsupported assumptions, and falsifiable alternatives. Attribution must target the supported causal layer; do not blame the nearest worker or turn one success/failure into a permanent rule.

Any resulting lesson remains a candidate in the existing governed path. It may influence task-conditioned attention/retrieval, role routing, model/tool selection, execution sequence, or risk constraints only within validated scope. Changed conditions and counterexamples must suppress or reopen the lesson. ROOT, owner sovereignty, permissions, and existing Validator/Guardian/release gates remain unchanged.

**Evidence boundary:** documenting this reasoning method does not prove a runtime consumer or behavioral learning. Acceptance requires a traceable causal account, explicit no-action and counterfactual assumptions, a feasible third-path assessment (or a reason none exists), correct attribution, and a later comparable task whose behavior change is independently assessed with changed-condition negative controls.

#### 23.12 Four research directions translated into five ACE learning principles

The four research directions are useful because they illuminate different structural questions. Their translation into ACE is deliberately conceptual: ACE is a heterogeneous governed ecology, not a differentiable neural network, so gradient descent, CNN layers, literal Q/K/V tensors, and neural scaling exponents are not copied as implementation claims.

| Research direction | Structural lesson | Existing ACE correspondence | Evidence boundary |
|---|---|---|---|
| Backpropagation | Trace outcome error backward and assign correction to contributing upstream factors | OutcomeReceipt, ExperienceDeposition, DIGEST_STATE §11, attribution across intent/context/attention/route/model/tool/execution/verification/environment | PR #26 contains a synthetic deterministic handoff fixture; real model learning and independent causal credit assignment remain unproven |
| AlexNet | Specialized computation and efficient coordination can outperform an undifferentiated monolith | Existing Observer / Researcher / Validator / Archivist / Guardian roles, TaskPool and capability routing | Role definitions and selected call paths exist; end-to-end orchestration quality and parallelism benefit require runtime evidence |
| Transformer | Select and weight relevant context conditionally on the current task | Existing progressive retrieval, MemoryGateway → MemoryIndex, Lexicon, semantic pointers, task-conditioned working-set design | Retrieval and context assembly are not yet proven as one complete model-context path; no literal Q/K/V implementation is claimed |
| Scaling laws | Measure empirical relationships between resources and useful outcomes; detect bottlenecks and diminishing returns | Existing task receipts, outcome evidence, latency/cost/quality observations and controlled T1/T2 comparisons | No ACE-specific scaling curve, universal exponent, or validated resource-allocation law has been established |

The five ACE principles are:

1. `REVERSE_CREDIT_ASSIGNMENT` — attribute outcomes to supported upstream causes, not the nearest worker.
2. `SPECIALIZED_CAPABILITY_ORCHESTRATION` — coordinate bounded roles and capabilities, accounting for handoff and coordination cost.
3. `TASK_CONDITIONED_ATTENTION` — retrieve a minimal, relevant, provenance-aware working set without confusing relevance with authority.
4. `EMPIRICAL_CAPACITY_SCALING` — measure marginal outcome improvement against cost, latency, coordination, rework, and risk.
5. `GOVERNED_STRUCTURAL_ADAPTATION` — permit only evidence-bounded, scoped, reversible changes through existing governance.

These principles form one feedback loop, not a new framework or five new runtime components:

```text
TASK-CONDITIONED ATTENTION
  → SPECIALIZED CAPABILITY ORCHESTRATION
  → REALITY OUTCOME + COST / QUALITY EVIDENCE
  → REVERSE CREDIT ASSIGNMENT + COUNTERFACTUAL / THIRD-PATH REVIEW
  → GOVERNED STRUCTURAL ADAPTATION
  → NEXT COMPARABLE TASK + CHANGED-CONDITION CONTROL
  → RETAIN / REVISE / REVOKE / HOLD
```

**Implementation mapping:** use the existing DIGEST_STATE §12 for the principle definitions and evidence labels; §23.4 for experience formation/deposition; §23.6 for outcome evaluation; §23.7 and §23.9–§23.11 for implementation and evidence boundaries; existing T1/T2, Validator, Guardian, and KnowledgeReuse paths for acceptance. Do not add a second memory store, role registry, router, scoring ledger, or promotion path.

**Current status by principle:**

- Reverse credit assignment: `DOCUMENTED`; synthetic deterministic handoff evidence exists, but real independent causal attribution is `NOT_PROVEN`.
- Specialized orchestration: existing role and task lifecycle structures are present; end-to-end benefit and coordination economics are `NOT_PROVEN`.
- Task-conditioned attention: design and partial retrieval components exist; complete governed model-context assembly and egress proof are `NOT_PROVEN`.
- Empirical scaling: measurement questions are defined; an ACE-specific controlled scaling relationship is `NOT_PROVEN`.
- Governed adaptation: Validator / Guardian / deposition / T1-T2 governance contracts exist in the design and partial implementation; complete end-to-end behavioral adaptation is `NOT_PROVEN`.

**Acceptance rule:** no principle advances from documented or statically mapped status merely because a document or guard check passes. Promotion requires a real consumer, traceable task and outcome, independent evaluation, a relevant negative control (including changed conditions where applicable), and evidence that the next task changed appropriately. A lesson must be withheld or revoked when its preconditions fail. ROOT and owner sovereignty remain outside the adaptation surface.
