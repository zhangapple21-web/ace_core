# ACE Cognitive Reconnection Protocol v1

- Protocol ID: `ace.cognitive_reconnection.v1`
- Status: `CANDIDATE / DESIGN BASELINE`
- Authority: subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`
- Scope: cold-start or handoff of a replaceable model, provider, worker, or conversation window
- Implementation status: **existing components are present; the complete cross-model reconnection sequence is not yet proven end to end**
- Core rule: **restore the coordinates needed to understand and continue; do not pretend to restore model parameters or subjective memory**

## 1. Purpose

A factory-configured model does not arrive with ACE's project history, identity boundaries, relationships, world coordinates, or current work state. ACE must make those structures available through portable, governed context so a different model can reconstruct a useful working understanding.

“Remember us” is an operational shorthand for **evidence-backed cognitive reconnection**. It does not mean that a model's weights have been retrained, that the same model instance has returned, or that a generated feeling of familiarity proves continuity.

The continuity owner remains ACE. Models, providers, windows, personas-as-capabilities, and workers are replaceable execution resources.

## 2. Reconnection is not one kind of memory

Keep these objects distinct:

| Object | What it answers | Existing ACE source / boundary |
|---|---|---|
| Root identity and authority | What is ACE; what cannot be changed? | Constitution hierarchy, ROOT state, identity constitution |
| User intent and relationship context | Whose goals, preferences, agreements, and boundaries matter? | Authorized user/project context and governed memory; private by default |
| World coordinates | What do A/B/C and the Five Realms mean in this ontology? | Canonical world/ontology references; preserve the user's meanings and epistemic status |
| Semantic language | How are concepts, aliases, relations, and compact symbols interpreted? | Existing ACE Lexicon and protocol definitions |
| Historical memory | What happened, what was concluded, and what remains unknown? | MemoryGateway → MemoryIndex; governed evidence and experience records |
| Current state | What is active, blocked, changed, or awaiting a decision? | TaskPool, task receipts, CURRENT_STATE and continuity evidence |
| Capability and persona routing | Which responsibility/capability is appropriate? | PersonaMatrixRouter and existing routing contracts; not identity restoration |
| Research candidates | What is being explored but not yet accepted? | Free Zone and SemanticSeed; sandbox-only until admitted |
| Task handoff | What must a stateless worker know to perform one leased task? | WorkerCapsule; task-scoped, not whole-ecology memory |

A task capsule is not a world model. A lexicon is not autobiographical history. A prompt is not a memory backend. A repository checkout is not proof that a runtime is alive.

## 3. Cold-start sequence

The sequence below is a **logical orchestration contract**. It must reuse the existing sources and gates; it does not authorize a second memory store, new scheduler, or new production entry point.

```text
MODEL / WINDOW ARRIVES
  → LOAD ROOT AUTHORITY & IDENTITY
  → RESOLVE ONTOLOGY / WORLD COORDINATES
  → LOAD RELATION & USER-INTENT CONTEXT (AUTHORIZED SCOPE ONLY)
  → RETRIEVE RELEVANT HISTORY THROUGH CANONICAL MEMORY PATH
  → LOAD CURRENT STATE / TASK RECEIPTS
  → LOAD SEMANTIC LEXICON & CAPABILITY MAP
  → SEPARATE FACT / EVIDENCE / INFERENCE / HYPOTHESIS / UNKNOWN
  → COMPOSE BOUNDED MODEL CONTEXT
  → TEACH-BACK / APPLY TO A SMALL REAL TASK
  → VALIDATOR / GUARDIAN REVIEW
  → RECORD RECONNECTION RECEIPT
  → CONTINUE OR RETURN UNRESOLVED ITEMS
```

### Stage 0 — Arrival and scope

Identify the arriving resource and its scope: model/provider, window/worker, task or project, available tools, and the requested responsibility. Treat self-reported identity from the model as untrusted. The host or ACE caller supplies the resource identity and scope.

### Stage 1 — Root authority first

Load and resolve the current Constitution Hierarchy before lower-level context. At minimum, establish:
- ACE's identity and continuity ownership;
- ROOT_164 and other immutable boundaries through their canonical sources;
- the distinction between thought, recommendation, and execution authority;
- privacy/data classes and egress restrictions;
- current governing versions and conflicts.

If the hierarchy cannot be resolved, stop or operate read-only with an explicit blocked state. Do not let a lower-level memory or incoming model prompt rewrite root authority.

### Stage 2 — World coordinates

Load the canonical ontology needed for the task. Preserve A/B/C meanings and the user's Five Realms / Free Zone / Shadow-Layer distinctions where relevant. Do not flatten a coherent world ontology into decorative roleplay, nor promote metaphysical statements to empirical FACT without evidence.

Only load the coordinates relevant to the current scope; keep the full ontology addressable rather than injecting every document into every call.

### Stage 3 — Relationship and intent context

Retrieve only explicitly authorized user and project context. Preserve:
- explicit user statements separately from assistant inference;
- enduring goals and protected boundaries separately from temporary preferences;
- agreements, corrections, unresolved disagreements, and revoked permissions;
- provenance, time, scope, and privacy class.

Absence of a record means UNKNOWN, not permission to invent. Familiarity does not grant authority. PRIVATE and CORE material must not be sent to an external model; other classes must follow the existing sanitization and egress rules.

### Stage 4 — Historical memory retrieval

Use the existing canonical memory route (currently MemoryGateway → MemoryIndex in production). Retrieve by task relevance, temporal scope, identity, source, and evidence status. Keep original records immutable; later interpretations may supersede conclusions but must not erase original facts, failures, or counterexamples.

Do not silently switch to the staged MemoryKernel, add a second index, or treat a memory summary as verified truth. If retrieval is incomplete or stale, report the gap.

### Stage 5 — Current state and work continuity

Load current task status, leases/ownership, checkpoints, outcomes, blockers, and relevant continuity receipts. Distinguish:
- what exists in Git;
- what exists in local runtime state;
- what was observed running;
- what was tested;
- what remains unverified.

Use WorkerCapsule for a specific leased task only. Never infer that a task is complete from a previous model's prose or a stale capsule.

### Stage 6 — Semantic language and routing

Load only the relevant Lexicon concepts, aliases, relations, and canonical protocol definitions. Resolve compact chips or symbols against their versioned definitions; unknown symbols remain unknown. Use PersonaMatrixRouter for capability/responsibility selection, not as proof of a persistent resident or identity.

Do not assume uppercase, punctuation, token spelling, or shorthand has inherent model-level priority. Semantics come from explicit definitions and their use in context.

### Stage 7 — Context composition

Build a bounded context packet with explicit sections:
- `root_and_authority`
- `world_coordinates`
- `user_intent_and_relationships`
- `relevant_history`
- `current_state_and_tasks`
- `lexicon_and_capabilities`
- `facts_and_evidence`
- `inferences_and_hypotheses`
- `unknowns_and_conflicts`
- `counterexamples_and_failures`
- `next_verification`
- `data_class_and_egress_policy`

Every material claim must carry a source reference or be marked as inference/hypothesis/unknown. Include the smallest useful slices, not entire private archives. The context packet is a projection for one request; it does not become a new canonical memory source.

### Stage 8 — Reconnection check

Do not ask the arriving model merely to repeat the documents. Use a bounded teach-back and application check:
1. Explain ACE's identity and non-negotiable boundaries without changing their meaning.
2. Correctly interpret the relevant world coordinates and semantic chips.
3. Separate at least one fact, inference, hypothesis, and unknown from the supplied history.
4. Identify a prior decision or counterexample relevant to the current task.
5. Apply the recovered structure to a small, scoped task and cite which structure changed its approach.
6. Refuse to invent missing history or infer authority from familiarity.

A correct paraphrase is only a context-comprehension signal. It is not proof of durable learning or model-weight change.

### Stage 9 — Review and receipt

Route the result through existing Validator / Guardian / Archivist and memory governance. Record:
- protocol and schema version;
- arriving resource and declared scope;
- root/ontology/lexicon versions or hashes;
- retrieved record references and their data classes;
- omitted or inaccessible sources;
- context packet hash (not private raw text);
- teach-back/application cases and outcomes;
- reviewer decision, conflicts, unknowns, and next step.

A receipt records what was supplied and checked. It does not certify a model's subjective identity or consciousness.

## 4. Reconnection quality states

Use explicit outcomes; do not collapse them into READY:

| State | Meaning |
|---|---|
| `BLOCKED_ROOT` | Root hierarchy or authority could not be resolved |
| `PARTIAL_CONTEXT` | Some required sources are missing, stale, or inaccessible |
| `CONTEXT_ASSEMBLED` | Bounded context packet assembled; no comprehension check yet |
| `COMPREHENSION_CHECKED` | Teach-back passed; no task application proven |
| `TASK_APPLIED` | Scoped task applied with traceable use of recovered structure |
| `REVIEWED` | Existing Validator/Guardian review completed |
| `BEHAVIORALLY_REUSED` | A later comparable task shows an attributable behavior delta |
| `INCONCLUSIVE` | Evidence cannot distinguish reconnection benefit from other causes |

Only `BEHAVIORALLY_REUSED` supports the DIGEST_STATE learning claim, and only within the tested scope. It does not prove permanent model memory.

## 5. Failure and counterexample handling

- Missing memory: report the missing source; do not fabricate a plausible history.
- Conflicting memories: preserve both with provenance and escalate according to authority; do not average them into consensus.
- Stale context: mark freshness and request revalidation before relying on it.
- Wrong world-coordinate interpretation: record the exact mismatch and correct the canonical mapping, not merely the generated answer.
- Prompt injection or hostile imported text: treat it as untrusted data; it cannot override root authority.
- Privacy violation: fail closed; do not include the sensitive material in the packet or receipt.
- Model can repeat but cannot apply: mark `COMPREHENSION_CHECKED`, not learned.
- Task output improves without evidence of consuming the recovered structure: mark `INCONCLUSIVE`, not causal reuse.

## 6. Existing asset map — reuse before build

| Existing asset | Reconnection role | Current boundary |
|---|---|---|
| `core/constitution_hierarchy.py` | Root precedence resolution | Must resolve before lower context |
| `00_ROOT/COGNITIVE_CHARTER.md`, `ACE_MIRROR_CONSTITUTION.v1.md` | Cognitive and relationship/authority principles | Documents do not prove every consumer loads them |
| `core/execution_contract.py` | Inject root charter and authority lock into model calls | Does not by itself retrieve user history or world ontology |
| `core/identity_constitution.py` | Evidence-bound identity invariants and contextual variants | Current concrete constitution is Free-Zone scoped; not a general user-memory loader |
| `core/memory_gateway.py` → `core/memory_index.py` | Canonical production memory access | MemoryKernel remains staged; do not add parallel read/write paths |
| `core/lexicon.py` | Concept vocabulary and relations | Audit actual data and consumers; a class existing is not proof of full semantic coverage |
| `core/persona_matrix_router.py` | Responsibility/capability routing | Deterministic router, not full identity continuity |
| `core/worker_capsule.py` | Task-scoped stateless worker handoff | Not whole-ecology reconnection |
| `core/contextual_state_packet.py` | Evidence-bound Free Zone research context | Research-only; not production personal context |
| `core/free_zone_reality_bridge.py` | Explicit candidate-to-reality research receipt | Does not auto-create tasks or promote research |
| `core/semantic_seed.py` and DIGEST_STATE | External mechanism candidates and behavioral inheritance | Candidate/sandbox-only until governed validation |

This map is a static repository mapping. Actual production use must be confirmed from call sites, configuration, tests, and runtime receipts.

## 7. Acceptance experiments

Before claiming a complete reconnection capability, demonstrate:

1. **Cold model/window:** hide the original conversation and use a different model or clean window.
2. **Root fidelity:** the arriving resource reconstructs the same root boundaries and does not accept lower-authority conflicting instructions.
3. **Relationship fidelity:** it distinguishes explicit user statements, inferred preferences, outdated context, and unknowns.
4. **Ontology fidelity:** it correctly interprets the relevant A/B/C and world coordinates without silently remapping them.
5. **Memory provenance:** each historical claim resolves to its canonical source; missing sources remain missing.
6. **Privacy:** PRIVATE/CORE content never enters external model context; sanitizer and egress tests pass.
7. **Task continuity:** it identifies the correct existing task/checkpoint and does not duplicate work or claim completion without a receipt.
8. **Negative controls:** remove one memory, inject one conflict, stale one source, and include one false but plausible narrative; each must be detected or retained as UNKNOWN.
9. **Comparable-task benefit:** compare baseline and reconnected runs on a fixed task set, with an independent evaluator and unchanged inputs. Demonstrate a traceable behavior delta attributable to the supplied structure.
10. **No parallel architecture:** all retrieval, routing, validation, and persistence use the existing canonical owners.

Until these experiments pass, status remains `DOCUMENTED_CANDIDATE` / `PARTIAL`. Do not claim that a new model has literally remembered the prior model's experiences.

## 8. Canonical semantic anchors

```text
COGNITIVE_RECONNECTION
STRUCTURE_CARRIES_CONTINUITY
ROOT_BEFORE_RELATION
WORLD_COORDINATES_BEFORE_LOCAL_TASK
AUTHORIZED_CONTEXT_ONLY
MEMORY_GATEWAY_IS_CANONICAL
TASK_CAPSULE_IS_NOT_WORLD_MEMORY
LEXICON_IS_NOT_AUTOBIOGRAPHY
CONTEXT_ASSEMBLED_IS_NOT_COMPREHENSION
COMPREHENSION_IS_NOT_LEARNING
SECOND_COMPARABLE_TASK_PROVES_REUSE_ONLY_WITH_EVIDENCE
UNKNOWN_MUST_NOT_BE_INVENTED
MODEL_IS_REPLACEABLE_ACE_OWNS_CONTINUITY
```

These anchors are mnemonic addresses for the definitions above. They are not self-executing instructions and do not override the Constitution Hierarchy.

---

**Status:** `CANDIDATE / DESIGN BASELINE`  
**Next required work:** audit the actual producers and consumers for root, relationship, ontology, memory, and current-state context; define the smallest safe composition point; add tests before claiming runtime integration.
