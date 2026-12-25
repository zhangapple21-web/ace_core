# ACE Cognitive Reflex Audit — 2026-12-25

Status: READ-ONLY ARCHITECTURE AUDIT / DESIGN REVIEW
Audit branch: `review/cognitive-reflex-audit-20261225`
Audit base: `ace_core@main` — `05b4de434e01c3c90e3fe0d186167ae3b66c6294`
Related candidate: PR #26, head `3f47b6f36f5c99ca1979264ac837e53bc6edb408`
Related governance proposal: PR #16, head `d6cbb3c4785f0aceb4b51dbfe4c406ccfd992ba1`

This document records a source-based architecture assessment. It does not certify a live daemon, current host state, real model behavior, or full test-suite status. No production code, configuration, main branch, or existing PR was changed by this audit. This file is the only intended change on this audit branch.

## 1. Executive finding

ACE is not starting from zero. The main branch already contains a meaningful portion of the intended "natural reflex" substrate:

- A registered L0–L6 authority hierarchy and conflict-resolution contract.
- A Cognitive Think Gate that separates thinking from execution, requires epistemic sediment for future-behavior-changing judgments, and bounds unproductive loops.
- A daemon adapter that persists cognitive-gate decisions.
- A canonical MemoryGateway → MemoryIndex production memory facade.
- A governed knowledge-reuse path with exact identity addressing, evidence traceability, bounded retrieval, and dry-run/canary/full modes.
- Experience deposition that distinguishes observations, patterns, counterexamples, rules, and verified facts, with independent-evidence requirements for long-term rule promotion.
- A role-based task lifecycle with Validator and Guardian responsibilities.

Therefore the immediate architectural task is **not to invent a new Cognitive Reflex Agent, a new memory database, a second scheduler, or a new authority hierarchy**.

The actual gap is that ACE's existing reflex-like mechanisms are distributed across contracts and components. They do not yet amount to one proven, end-to-end, always-on cognitive substrate that consistently binds identity, current context, relationships, routing, memory, validation, and behavior across all relevant production entry points.

The correct direction is to make the existing mechanisms composable and observable, while preserving their distinct authority and lifecycle boundaries.

## 2. Core distinction: model tokenizer vs ACE cognitive substrate

The tokenizer analogy is useful but must not be taken literally.

A model tokenizer supplies a stable symbolization interface: text is segmented into model-specific token IDs. It does not, by itself, define the model's identity, values, permissions, memory, or governance.

ACE needs a higher-level substrate that makes its own concepts and constraints available independently of whichever model is currently executing.

Recommended definition:

> **ACE Cognitive Substrate** is the versioned, governed, model-independent representation of ACE identity, concepts, relations, epistemic status, constraints, role addresses, and reusable behavioral patterns. The Cognitive Runtime assembles a task-bounded view of that substrate; execution resources may reason over it but cannot redefine its authority.

This substrate should not be implemented as one giant prompt or a single opaque vocabulary file. It should consist of typed, addressable, versioned records and deterministic interfaces, with provenance and explicit authority metadata.

A useful distinction:

- **Lexical representation**: canonical concepts, aliases, identifiers, and terminology.
- **Semantic representation**: typed relations, scopes, conditions, and competing interpretations.
- **Epistemic representation**: FACT, EVIDENCE, HYPOTHESIS, UNKNOWN, COUNTEREXAMPLE, and verified status as already defined by the relevant contracts.
- **Normative representation**: L0–L6 authority and explicit supersession rules.
- **Behavioral representation**: validated reflex policies and role/capability addresses.
- **Runtime context**: the bounded, current assembly of the above for one decision.

Do not collapse these into a single "token dictionary". A concept identifier is not a fact, a fact is not a rule, a role is not an identity, and a context projection is not authorization.

## 3. Existing source map and evidence status

### 3.1 Main branch: existing mechanisms

| Mechanism | Source evidence | Assessment |
|---|---|---|
| Authority hierarchy | `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, `core/constitution_hierarchy.py` | Existing L0–L6 authority registry. Same-level conflicts remain NEEDS_REVIEW; external/model/task content cannot override root rules. |
| Cognitive Think Gate | `core/cognitive_think_gate.py`, `core/runtime_cognitive_think.py`, `ace_daemon.py`, `core/task_roles.py` | Existing deterministic think/judgment/execute separation. Daemon adapter persists gate state; task-role path also evaluates the gate. |
| Cognitive charter | `00_ROOT/COGNITIVE_CHARTER.md` | Defines observe → understand → abstract → judge → verify → sediment → learn; external learning is mechanism-first, not blind copying. |
| Memory facade | `core/memory_gateway.py`, `core/memory_index.py`, `CURRENT_STATE.md` | MemoryGateway → MemoryIndex is the production facade. MemoryKernel remains staged; do not create a competing memory path. |
| Knowledge reuse | `core/knowledge_reuse.py`, daemon wiring, Researcher integration | Existing governed reuse mechanism. Exact identity keys and traceable pointers, bounded candidates, explicit modes, disabled/dry-run defaults. |
| Experience deposition | `core/experience_deposition.py`, `core/outcome_receipt.py` | Existing epistemic classification and promotion gate; unverified long-term claims are downgraded. |
| Task lifecycle roles | `core/task_roles.py` | Observer, Researcher, Validator, Archivist, Guardian are responsibility roles, not independent root identities. |
| Free Zone contextual state | `core/contextual_state_packet.py`, `core/free_research_sandbox.py`, `core/free_zone_autonomy.py` | Explicitly isolated exploratory mechanism. Context packets are research-only; production integration is false and write_action is null. Not a production global relationship tensor. |
| Persona matrix | `core/persona_matrix_router.py` | Historical/persona capability labels and pure routing projection exist. A persona address is not identity or authority. |

### 3.2 Candidate branch PR #26

PR #26 is an open Draft PR based on main. Its head is `3f47b6f36f5c99ca1979264ac837e53bc6edb408`. It changes 68 files (7,050 additions / 661 deletions) and combines several previously separate candidates. It must be reviewed as one combined candidate; its own description says not to merge overlapping PRs #15/#20/#25 independently, and it includes #23.

Relevant candidate capabilities include:

- Exact, evidence-bound lesson digests and cold/hot knowledge indexing.
- Bounded knowledge retrieval and explicit incomplete-coverage HOLD behavior.
- Persona unit addressing with role, route, and expression revision separation.
- Owner-scoped personal preference projection over the existing MemoryGateway, with explicit source requirements and PRIVATE classification.
- Contextual relation-state comparison in the Free Zone.
- Worker capsule / portable handoff refinements and TaskPool lease/fencing corrections.

Important limits stated by the candidate itself:

- No real model calls or hardware calls in the reported tests.
- No claim of full test-suite execution; the PR describes focused test scopes and collection counts separately.
- Free Zone contextual comparison does not prove a global Kernel/Curator relationship tensor, weights, or production-wide cognition.
- Personal preference projection is not biometric recognition or authentication.
- Worker capsule is not an OS-level sandbox and does not prove external side-effect rollback.
- The candidate is not merged to main and does not establish production behavior merely by existing.

Assessment: PR #26 contains useful building blocks for a future substrate, but should not be relabeled as "ACE has achieved natural reflex" or "global cognition". Its value is governed, bounded, reproducible reuse and portable responsibility/context projections.

### 3.3 Governance proposal PR #16

PR #16 is also an open Draft proposal, not current authority. It clarifies neutral governance and model neutrality while retaining the existing L0–L6 hierarchy and existing lifecycle. Its proposal explicitly rejects a second constitution, new authority layer, or universal replacement enum.

Assessment: conceptually compatible with the cognitive-substrate direction. It still requires formal governance review and must not be treated as merged normative authority.

## 4. What "natural reflex" should mean in ACE

A reflex is not merely a prompt instruction repeated on every call. It is a deterministic or governed decision path that is:

1. Triggered by a defined event or condition.
2. Bound to an explicit input schema and current evidence.
3. Evaluated under existing authority and data boundaries.
4. Capable of returning a typed decision, including HOLD / UNKNOWN / NEEDS_REVIEW where appropriate.
5. Traceable to the rule/version/evidence that caused it.
6. Tested against both positive and adversarial counterexamples.
7. Reusable across different models and execution hosts without granting those executors authority.

Examples:

- On external model input: treat the output as evidence/candidate material, classify claims and provenance, and do not promote it to rule or authority.
- On conflicting model conclusions: preserve both claims, compare evidence and counterexamples, and escalate unresolved same-level conflict rather than choosing by model confidence.
- On a new task: assemble only relevant, authorized, bounded knowledge and role context; revalidate current references; preserve missing coverage as UNKNOWN.
- On a Worker return: validate current lease/fence, capsule revision, result provenance, and allowed transition before accepting the return.
- On a new behavioral lesson: deposit it at the correct epistemic grade; require independent verification before long-term rule promotion; verify that a later similar task actually behaves differently before claiming learned capability.

## 5. Recommended architecture: reuse three existing planes

Do not create a new parallel hierarchy. Treat these as conceptual planes mapped to existing source and authority:

### A. Constitutional / identity plane

Owns:
- Stable ACE identity and continuity invariants.
- L0–L6 rule authority and conflict resolution.
- User authorization endpoint and data boundaries.
- Explicit supersession and governance receipts.

Existing anchors: `AGENTS.md`, `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, `00_ROOT/COGNITIVE_CHARTER.md`, `docs/ACE_PROTOCOL_AND_SOUL_BOUNDARY.md`.

External models can contribute proposals, but cannot modify or activate this plane.

### B. Cognitive substrate / runtime plane

Owns:
- Canonical concept and relation addresses.
- Typed facts, hypotheses, evidence, unknowns, and counterexamples.
- Role/capability addresses and bounded context projection.
- Route selection under existing task, risk, capability, and authorization constraints.
- Context assembly for a specific decision.

Existing anchors: Lexicon, Cognitive Think Gate, task roles, KnowledgeReuseGate, WorkerCapsule, persona projection, and isolated ContextualStatePacket. These are currently distributed components, not one fully unified substrate.

### C. Evolution / governance plane

Owns:
- Receipt lineage, independent validation, experience deposition.
- Candidate → validation → reuse → promotion lifecycle.
- Rollback/recovery evidence and unresolved conflict retention.
- Measurement of second-use behavioral change.

Existing anchors: OutcomeReceiptRecorder, ExperienceDeposition, Validator, Guardian, Archivist, TaskPool, continuity and recovery contracts.

Evolution can improve the substrate, but it cannot silently rewrite the constitutional plane.

## 6. Critical gaps and design risks

### G1. Think Gate is not the whole cognition loop

The Think Gate is a deterministic policy gate. It bounds thinking and separates it from execution; it does not itself perform semantic understanding, construct a global context, decide all routes, or learn from model reasoning. Avoid presenting the gate as a complete cognitive engine.

### G2. Runtime cognitive sediment must be checked at real decision boundaries

The daemon adapter persists gate state, but the presence of a persisted JSON decision is not proof that every user/model/tool entry point uses it consistently. The task-role path also evaluates the gate. A future audit should map every governed model invocation and every action boundary to the applicable gate, rather than assuming one central call covers all paths.

### G3. No evidence of one global relation tensor

The Free Zone ContextualStatePacket is explicit, deterministic, and research-only. It does not fetch global memory, infer minds, call models, or attach to the daemon. Its `production_integration=false` and `write_action=null` are intentional. Do not rename this as production TensorContext. If a production contextual assembly is needed, define its schema and caller from existing data sources, then prove the actual wiring.

### G4. Lexicon is not yet proven to be a complete ACE-native semantic substrate

The existence of a Lexicon and canonical object IDs is not proof of a unified, typed, versioned semantic address system spanning concepts, relations, evidence, roles, and behavioral rules. Do not expand the Lexicon into a second memory or authority store. First map its current contract, callers, data lineage, and migration compatibility.

### G5. Knowledge reuse is not general semantic learning

The current KnowledgeReuseGate deliberately prefers exact identity and traceability over title similarity. Its references are hints that require current-context review; they are not truth votes, authority, or automatic constraint changes. Semantic contradiction resolution and generalization remain separate, unproven capabilities.

### G6. A successful test is not a learned reflex

A unit test can prove a local function. A synthetic two-turn test can prove a controlled behavioral difference. Neither alone proves real-model generalization, durable production activation, or a stable cognitive trait. The strongest acceptance criterion is a second similar task where the validated prior lesson changes the actual behavior, with a traceable causal path and without an external prompt manually restating the answer.

### G7. Preserve existing orthogonality

Do not conflate:
- L0–L6 rule authority with identity/civilization/runtime/session data architecture.
- Knowledge scope with execution permission.
- Persona/role with root identity.
- Tensor/context projection with authority.
- A receipt hash chain with identity authentication or source truth.
- Checkpoint restore with reversal of external side effects.
- Free Zone autonomy with production autonomy.

## 7. Recommended acceptance sequence

This is a review plan, not authorization to change production code.

1. **Freeze vocabulary, not implementation.** Define Cognitive Substrate, Reflex, Lexicon, Context Packet, Persona/Role Address, Evidence, and Authority with non-overlapping meanings.
2. **Create a source-to-contract map.** For every proposed field, identify the existing schema, owner, caller, persistence path, and governing contract. Reuse existing fields where semantics match.
3. **Map the actual call graph.** Identify all daemon, Researcher, Worker, Provider, tool, and user-facing entry points; show where constitution checks, think gate, data boundary, task admission, and receipt validation occur.
4. **Specify the minimum context assembly.** Only after the call graph is known, define a read-only, bounded, versioned projection from existing sources. It must not grant permission or mutate memory.
5. **Add reflex contracts only for demonstrated gaps.** Each reflex needs trigger, typed input/output, source/version, deterministic behavior where possible, HOLD conditions, evidence, and adversarial tests.
6. **Run paired behavioral tests.** Compare baseline and revised behavior on the same task, then a second similar task, with and without the learned reference. Include stale evidence, conflicting evidence, permission mismatch, and missing-context cases.
7. **Prove cold handoff.** Copy/rebuild derived indexes and context projections in a separate work directory; verify stable IDs, source lineage, invalidation, and no stale lease resurrection.
8. **Only then propose promotion.** Use existing Validator/Guardian/Archivist and L0–L6 supersession rules. No new parallel promotion path.

## 8. Explicit non-goals

- No new Cognitive Reflex Agent.
- No new root constitution or parallel L0–Lx hierarchy.
- No second memory database or parallel Lexicon.
- No replacement of MemoryGateway → MemoryIndex based on naming or architectural taste.
- No promotion of Free Zone contextual packets into production without a separate governed integration.
- No automatic promotion of external model output.
- No claim of real model cognition, consciousness, or human-like reflex.
- No claim of full production wiring based on source presence or focused tests.

## 9. Immediate next work

The next high-value read-only engineering task is a **call-graph and contract coverage audit**, not implementation:

- Enumerate all model invocation adapters and their actual use of the constitution/execution contract.
- Enumerate all task/worker return paths and their lease/fence/receipt validation.
- Enumerate all memory consumers and confirm they use the single MemoryGateway instance.
- Enumerate all routes and determine whether the decision is capability selection, task allocation, persona expression, or governance arbitration.
- Distinguish production mainline, isolated candidate branches, and research-only Free Zone components in one evidence table.

Only after this map is complete should PR-A decide whether it needs additional schema. The PR-A freeze must not invent fields merely to make a conceptual diagram look complete.

## 10. Final judgment

ACE already has the beginnings of its own cognitive reflexes. Its strongest property is not that any one model thinks well; it is that ACE has begun to externalize stable identity, authority, evidence, memory, and learning rules into model-independent structures.

But the substrate is **distributed and only partially unified**. The remaining task is to make its existing parts compose reliably at real decision boundaries, not to make ACE imitate a model's tokenizer or to add another autonomous agent.

The design principle to carry forward:

> **Models may supply intelligence; ACE supplies the coordinates by which intelligence is interpreted, constrained, verified, remembered, and inherited.**
>
> **Open the ecology to contributions, but never outsource its identity or constitutional judgment to the contributor.**
