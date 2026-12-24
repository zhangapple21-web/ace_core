# ACE Protocol and Soul Boundary

## Core judgment

ACE Protocol describes **how the system runs**: observation, judgment, admission, task routing, execution, evidence, learning, governance, recovery, and evolution. That completeness is necessary for a living runtime, but it is not the same thing as the reason the runtime exists or the deeper continuity it carries.

The protocol is therefore not treated as ACE's soul. A repository is not treated as ACE's soul either. `ace_core` owns the executable runtime, state, continuity machinery, and recovery authority; it must not silently claim ownership of a meaning or lineage whose source is elsewhere.

## Authority boundary

| Layer | Owns | Does not own |
|---|---|---|
| ACE Core | runtime behavior, state, TaskPool, memory/knowledge paths, governance records, recovery and continuity evidence | external meaning source, model identity, host transport |
| ACE Protocol | admissible operating rules and lifecycle invariants | purpose, meaning, or proof of lived continuity by wording alone |
| External continuity/meaning source | the deeper reason, inheritance, or lineage that ACE is meant to carry | executable runtime state unless explicitly admitted through ACE governance |
| Model/provider | replaceable capability | ACE state, governance, identity, or continuity |
| MCP/PI/Bridge | replaceable connection and bounded projection | ACE authority, state, soul, or proof of liveness |

The external source is intentionally represented as a **declared boundary and lineage pointer**, not invented here as a repository, provider, or model. ACE can preserve, cite, validate, and govern such inputs; it must not manufacture an authority claim merely because code can describe one.

## Neutral substrate: governance plane, not the whole ecology (2026-12-23 design clarification)

**Neutral governance; diverse cognition; governed behavior.** ACE Core does not own a resident model's thoughts, personality, or independent goals merely because it hosts that model. ACE nevertheless preserves its own continuity and the authorized purpose of its cognitive ecology, as defined by the existing [Cognitive Charter](../00_ROOT/COGNITIVE_CHARTER.md) and [Mirror Constitution](../00_ROOT/ACE_MIRROR_CONSTITUTION.v1.md). A neutral governance plane must not become an inert question-and-answer runtime: the cognitive center remains free to observe, explore, anticipate unmet needs, propose improvements and learn under those contracts. A proposed goal is not a grant of execution authority.

The substrate applies five principles. They clarify the existing governance boundary; they do not introduce a second constitution or add an independent authority layer.

| Principle | Operational meaning |
|---|---|
| Model neutrality (无偏见) | Identity, vendor, expression, capability or past performance cannot by themselves grant authority. Capabilities, health, risk and resource requirements may legitimately affect selection and allocation; permission comes from the applicable authorized role, scope, task and contract, not a model ranking. |
| No private will (无私意) | Governance does not invent an undisclosed business objective, optimize for its own power, or replace the user's authorized objective. Contractual judgment and proactive cognitive inquiry are distinct from self-authorized policy or action. |
| No self-expanded authority (无越权) | Model outputs, including internal model-generated judgments and historical judgments, are untrusted inputs for the purpose of authorization. They may propose actions, never self-authorize. Verify origin, role/scope, target resource, task authorization, contract/risk and the applicable execution gate before controlled action. An inference about user intent is not permission. |
| No self-amendment (无篡改) | Models may submit versioned proposals, including changes to governance code, but cannot directly activate them or alter their own role, restrictions or audit controls. Retain the existing L0–L6 precedence, explicit supersession, conflict review, approval, tests, evaluation, recovery point and governance receipt. Memory and historical experience cannot automatically become a root rule. |
| Auditable judgment (可审计) | Record material decisions and actions with origin, actor and scope, authorization, contract version, evidence, action and result, timestamps, failures and recovery information. Preserve unresolved conflicts and uncertainty. A model cannot decide that its own material behavior should escape required logging. Apply the existing data classification, minimization and egress constraints to receipts; audit is not a license to expose private content. |

A governance verdict is a bounded decision, not a capability, factual proof or authorization for unrelated execution. The proposed words `PASS`, `FAIL`, `INCONCLUSIVE`, `HOLD`, `ARBITRATE` and `RECOVER` are descriptions, not a replacement runtime enum. Keep each existing contract's own state semantics (including `UNKNOWN`, `NEEDS_REVIEW` and `REVIEW_REQUIRED`); an ambiguous conflict remains visible and does not become permission. Do not gate mere exploration as though it were an irreversible action. For external or irreversible effects, require the appropriate authorization, validation and risk controls beforehand; record recovery, isolation or compensation where possible, not an impossible promise that every action can be undone.

### Cross-check against current implementation

Baseline: `ace_core@05b4de434e01c3c90e3fe0d186167ae3b66c6294`. This is a review of the repository and isolated tests, not a certificate of live-host coverage.

- **Model input and authority:** [execution contract](../core/execution_contract.py) normalizes caller-supplied messages and checks the [constitution registry](../core/constitution_hierarchy.py) before governed calls; conflict resolution returns `execution_authorized=false`. [Model admission](../core/model_task_admission.py) checks evidence and role/contract requirements. This is not proof every external or indirect tool call passes a unified gate. Do not confuse advisory checks or a static permission matrix with actual authenticated authorization.
- **Autonomy and neutrality:** [cognitive think gate](../core/cognitive_think_gate.py) distinguishes the cognitive hub from execution nodes; `thinking_grants_execution` is false. [WorkerRouter](../core/worker_router.py) routes capabilities, not governance privileges. The root charter already calls for active discovery, verification and learning; do not replace it with a task-reactive substrate identity.
- **Changes, privacy and responsibility:** the [L0–L6 hierarchy](../00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md) is the sole rule registry; the [Mirror implementation](../core/mirror_constitution.py) produces intent and responsibility packets without execution authority and checks data-boundary conditions. Model self-reported authorization, valid formatting or an audit label alone is not proof. Same-level unresolved conflicts need independent review; the hierarchy explicitly documents incomplete natural-language conflict detection, egress coverage and intent-entry coverage.
- **State and recovery:** [source of truth](../SOURCE_OF_TRUTH.md) retains the canonical AceDaemon, exclusive [workspace write lock](../core/workspace_write_lock.py), existing TaskPool/Validator/Guardian lifecycle and the single production `MemoryGateway → MemoryIndex` path. [MemoryGateway](../core/memory_gateway.py) is a facade, not a universal authorization check; [MemoryIndex](../core/memory_index.py) checks data classification at add. MemoryKernel remains staged, Hindsight a read-only ranking strategy, and recall does not promote. No alternate backend, writer, or governance entry is proposed.
- **Verification:** clean clone at the baseline, Python 3.12.16, pytest 9.2.0: 63 passed across `ops/test_constitution_hierarchy.py`, `test_execution_contract.py`, `test_mirror_constitution.py`, `test_cognitive_think_gate.py`, `test_runtime_cognitive_think.py`, `test_model_task_admission.py`, `test_memory_gateway.py`, `test_workspace_write_lock.py`. No live daemon, external model, production-state migration, complete end-to-end audit-field coverage or full-suite claim.

**Adoption boundary:** this clarification distills compatible design material and identifies unverified claims. It does not register a new L0/L1 rule, change an existing license to execute, promote experience, or claim that all five principles are already enforced at every entry and exit. Any future behavior change requires a named existing consumer, independent red/green or coverage evidence, the established governance approval path, a recovery plan and a run receipt. Prioritize the real gaps above instead of building a parallel permission or auditing subsystem.

## Continuity rule

Continuity has at least three distinct meanings:

1. **Runtime continuity** — ACE can restart, recover state, preserve task/knowledge lineage, and resume within its boundaries.
2. **Protocol continuity** — the rules and invariants remain compatible across versions and machines.
3. **Meaning continuity** — what ACE is carrying forward remains connected to its deeper source.

The first two can be tested in code and receipts. The third cannot be proven by a health endpoint, a Git commit, an MCP handshake, or a model response alone. Recovery must therefore report these dimensions separately and fail closed when the third is not evidenced.

## Operational consequences

- A successful clone restores source; it does not by itself restore a living continuity.
- A restored state snapshot is evidence; it is not proof of current liveness or meaning continuity.
- A Bridge can disappear while ACE remains the same runtime; replacing a Bridge must not create a new ACE identity.
- A model can be replaced without changing ACE's authority boundary.
- A protocol revision requires compatibility and lineage checks, not a claim that the protocol itself is the soul.
- Any future source carrying the deeper continuity must enter through an explicit, governed admission path and retain provenance; no implicit promotion is allowed.

## Acceptance language

The strongest claim this repository may make is:

> ACE Core is the canonical executable runtime for a continuity-bearing system, and it preserves the contracts and evidence needed to continue, recover, and be audited.

It must not claim solely from repository contents:

> the protocol, repository, model, MCP server, or current process is the complete source of why ACE exists.
