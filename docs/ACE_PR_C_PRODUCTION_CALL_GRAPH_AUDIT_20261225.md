# ACE PR-C — Production Call Graph & Contract Audit
Date: 2026-12-25
Status: READ_ONLY_AUDIT / REVIEW_REQUIRED
Audit base: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294`
Scope: source-level call graph and contract mapping only. No production wiring, runtime execution, data mutation, or authority change.

## 1. Executive findings

1. **The daemon's visible model path is MinerPool, not SurvivalLoopEngine.** `AceDaemon._init_task_lifecycle()` constructs one `MinerPool` and injects it as `llm_router` into `Researcher` and `Validator`; `InquiryPipeline` also receives that same pool as its model engine. The `SurvivalLoopEngine` is a separate implementation and is returned by the compatibility helper `create_miner_pool()` in `core/miner_pool/integration.py`. Its existence is not proof that the daemon has switched to it.
2. **The cognitive-think gate is a daemon-boundary state evaluator, not a universal model-call admission gateway.** `evaluate_daemon_cognitive_think()` derives a decision from daemon state/config and persists a runtime-state record. The function's own contract says it does not call models or grant production authority. The source audit has not established that every model egress path is gated by this evaluator.
3. **TaskPool is the task lifecycle authority.** It owns durable task creation, atomic persistence, status transitions, audit/transition recovery, claims, leases, stale-lease reclamation, and task terminal operations. The daemon also constructs a separate Free Zone TaskPool; Free Zone isolation therefore needs to be understood through pool identity plus admission metadata, not by assuming a single global pool.
4. **MemoryGateway is the active daemon memory facade over MemoryIndex.** The daemon constructs `MemoryGateway(MemoryIndex(...))`; the gateway deliberately exposes a narrow legacy-compatible API and does not expose staged MemoryKernel migration methods. The memory-kernel design document records that production cutover remains NOT RUN.
5. **Knowledge acceptance is not yet demonstrated as one unified path.** Guardian has a task-level judgment path that can add a Lexicon concept after its own decision; DailyLearning separately calls KnowledgeGovernor.evaluate() and records an adoption outcome. The audit must not collapse these into a single authority without proving their call graph and invariants.
6. **Lexicon is an existing append-only concept store, not a replaceable blank interface.** `add_concept()` refuses an existing name, records definition/category/relations/examples/source/importance, and persists. It does not itself provide a stable immutable concept ID or a version-migration contract in the inspected method.
7. **No production integration is proven by this audit.** GitHub source and test artifacts establish repository-level implementation and declared wiring; they do not prove the current machine's live process, configuration, credentials, provider reachability, or successful real model execution.

## 2. Evidence grading

| Grade | Meaning | Use in this audit |
|---|---|---|
| S1 — Source verified | Direct implementation inspected at the audited commit | A class, method, constructor, or call site exists in the repository snapshot |
| S2 — Test/receipt evidence | Test or machine-readable receipt inspected/referenced | Supports only the exact isolated behavior tested |
| D — Documentation claim | Architecture/operations document states a behavior | Useful as a declared contract, not a substitute for source or live evidence |
| U — Unproven | Requires live runtime, configuration, credentials, or broader call-site tracing | Must remain NOT_PROVEN |

The audit is static and read-only. Search results are discovery aids; conclusions below are based on fetched source at the stated audit base.

## 3. Component and contract map

### 3.1 Daemon composition and task lifecycle

**Source:** `ace_daemon.py`, `core/task.py`, `core/task_roles.py`.

- `AceDaemon.__init__` constructs the canonical `MemoryGateway(MemoryIndex(...))`, the `Lexicon`, and a `Governor`; then initializes miners, export/sync, and task lifecycle.
- `_init_task_lifecycle()` constructs:
  - main `TaskPool(base_dir / "task_pool")`;
  - isolated `TaskPool(base_dir / "task_pool_freezone")`;
  - `ExperienceDeposition`;
  - `Observer`, `Researcher`, `Validator`, `Archivist`, and `Guardian`.
- The inspected source routes `FreeZoneReflectionRelay` to the main task pool because the separate Free Zone pool was not served by the normal Researcher/Validator/Archivist lifecycle. Free Zone boundaries are also carried in admission metadata. This is a concrete warning against equating “separate pool” with “fully served lifecycle”.
- `TaskPool.create_task()` validates data boundary and admission, deduplicates matching active intent, and persists a task. Its API includes atomic task writes, transition ledger handling, status transition recovery, claims, lease renewal/reclamation, block/unblock, fail, and dependency checks.
- Task status changes are mediated by TaskPool methods; direct edits to serialized task state are not an acceptable integration contract.

**Contract implication:** PR-B Route Decision may describe a route proposal, but it must not become a parallel task scheduler, task-state authority, or lease issuer. Any future adapter must call the existing TaskPool lifecycle and preserve its claim/lease/fencing semantics.

### 3.2 Model routing and model egress

**Primary daemon path — S1:**
- `AceDaemon._init_task_lifecycle()` constructs `MinerPool(coze_assets_path=..., state_dir=...)`.
- The same object is passed to `Researcher(..., llm_router=self.miner_pool)` and `Validator(..., llm_router=self.miner_pool)`.
- `InquiryPipeline(..., llm_engine=self.miner_pool, max_rounds=3)` uses that pool for bounded inquiry.
- Additional source call sites include `FreeZoneModelResearch` and `GovernedExternalMiner`, which call `miner_pool.chat()` when their dependencies are supplied.

**Separate engine path — S1:**
- `core/survival_loop/engine.py` defines `SurvivalLoopEngine.chat()`; it performs data-boundary validation, applies an execution contract, normalizes untrusted messages, iterates its provider order, and returns a structured success/failure result.
- `core/miner_pool/integration.py:create_miner_pool()` is a compatibility factory that returns `SurvivalLoopEngine` when available. `enhance_roles()` can wrap Researcher/Validator/Archivist with LLM-enabled adapters.
- These are real source paths, but they are not the same as the daemon's directly inspected `MinerPool` construction path. Do not infer that the daemon uses both or that the SurvivalLoopEngine has replaced MinerPool.

**Unresolved egress map — U:**
- Repository search found multiple direct `.chat()` call sites and role adapters. This pass has not exhaustively enumerated every provider/client construction or proved that every external model call passes through one common gateway.
- The next source pass must enumerate all provider SDK/client instantiations, direct HTTP calls, subprocess model invocations, and `chat()/complete()/generate()` call sites, then classify each as daemon-live, optional, compatibility, test-only, or unreachable.
- The PR-B statement “Route PASS is not authorization” remains mandatory. Model selection, successful model output, and provider fallback must never be treated as execution permission or a knowledge-adoption decision.

### 3.3 Cognitive-think gate

**Source:** `core/runtime_cognitive_think.py`, `core/cognitive_think_gate.py`, `ace_daemon.py`.

- `evaluate_daemon_cognitive_think()` reads cognitive fields from daemon state/config, calls `evaluate_cognitive_think_gate()`, annotates the result with scope/run/continue status, and persists `runtime/cognitive_think_runtime_state.json`.
- Its module contract explicitly states: it does not call models and does not grant production authority.
- `AceDaemon._check_cognitive_think()` is the inspected daemon adapter call site.
- This is evidence for a persisted daemon-level think/judgment/execute record, not evidence that every task, model egress, tool call, or worker dispatch is routed through the same gate.

**Contract implication:** Keep cognitive evaluation separate from execution authorization. Do not rename it into a universal Capability Gateway or infer that its persisted decision grants a Lease.

### 3.4 Memory

**Source:** `ace_daemon.py`, `core/memory_gateway.py`, `core/memory_index.py`.

- The daemon creates exactly one inspected gateway instance over `MemoryIndex`; its legacy `memory_index` attribute is an identity alias to that gateway.
- The gateway validates the backend method contract and exposes `add/search/get_by_concept/get_recent/get_stats/get_concept_graph`. It does not expose the staged MemoryKernel's `search_governed` or `import_records`.
- The daemon injects the gateway into its active readers/writers, including scanner and task roles. Optional parser/scanner paths are conditional on discovered assets/configuration.
- `docs/ACE_MEMORY_KERNEL.v1.md` describes MemoryKernel as a staged candidate and states that production cutover is NOT RUN. The document also references an isolated caller-unification audit receipt; that receipt is not a live production health check or independent governance approval.

**Contract implication:** Do not add a second memory index, alternate write path, or implicit MemoryKernel fallback. PR-B Slice references may point to governed evidence, but must not become a new memory store.

### 3.5 Lexicon and concept evolution

**Source:** `core/lexicon.py`, `core/task_roles.py`.

- `Lexicon.add_concept()` is append-only by concept name: an existing name returns false; otherwise the method writes a concept record with definition, category, related names, examples, source, first-seen timestamp, and importance.
- The inspected `Guardian.judge()` path can classify a positive decision and call `lexicon.add_concept()` for a derived concept name if absent.
- The inspected method does not establish globally stable concept IDs, typed relation schemas, explicit semantic versioning, or migration compatibility. Those are valid PR-D investigation topics, not assumptions about current behavior.

**Contract implication:** Preserve Lexicon as the current concept substrate. A future adapter should add compatibility metadata or a migration layer around existing concepts; it must not silently replace the store or treat display names as immutable IDs.

### 3.6 Validation, Guardian, Governor, and deposition

**Source:** `core/task_roles.py`, `core/governance/knowledge_governor.py`, `core/daily_learning.py`, `core/experience_deposition.py`.

- Researcher gathers task evidence and updates the task through TaskPool.
- Validator evaluates evidence/counterexamples and writes validation notes/status through TaskPool. Its output is task validation evidence, not automatically knowledge adoption.
- Guardian performs a separate judgment and may update task state, Lexicon, and ExperienceDeposition depending on the decision.
- `Governor.govern()` composes `evaluate()` and placement decisions. Its documented code path admits, rejects, or defers knowledge; placement occurs only on PASS.
- `DailyLearningLoop` calls `knowledge_governor.evaluate()`, records evidence/source-independence/cross-validation, and writes a task result that explicitly says Validator and Guardian task decisions do not equal knowledge adoption.
- `ExperienceDeposition.deposit_from_task()` is a distinct experience persistence path. An experience record is not automatically an accepted capability.

**Unresolved authority question — U:** The inspected sources show multiple related but non-identical outputs (task validation, Guardian judgment, Lexicon concept insertion, Governor admission/placement, experience deposition). A complete call-site and policy review is still required before asserting a single promotion authority across every learning path. PR-C records this as an integration boundary, not as a defect finding.

## 4. Call graph (source-verified subset)

```text
AceDaemon
  ├─ Lexicon
  ├─ MemoryGateway ──> MemoryIndex
  ├─ Governor (KnowledgeGovernor)
  └─ _init_task_lifecycle()
      ├─ TaskPool (main)
      ├─ TaskPool (Free Zone; separate directory)
      ├─ MinerPool
      │   ├─ ModelRouter
      │   ├─ ProviderWatchdog
      │   └─ provider implementations
      ├─ Researcher ──> TaskPool / MemoryGateway / MinerPool
      ├─ Validator  ──> TaskPool / MemoryGateway / MinerPool
      ├─ InquiryPipeline ──> Researcher / Validator / MinerPool
      ├─ Archivist ──> TaskPool / MemoryGateway / Lexicon
      └─ Guardian ──> TaskPool / MemoryGateway / Lexicon / ExperienceDeposition

Separate/conditional source paths:
  core/miner_pool/integration.create_miner_pool()
      └─ SurvivalLoopEngine (not proven as AceDaemon's active model path)

  DailyLearningLoop
      ├─ TaskPool
      ├─ EvidenceRegistry / lifecycle
      └─ KnowledgeGovernor.evaluate()

  runtime cognitive adapter
      └─ evaluate_cognitive_think_gate() -> persisted runtime state
```

This diagram is deliberately a partial graph. It does not claim every daemon stage, every external caller, or every model egress route has been enumerated.

## 5. Contract mapping to PR-B / PR-A

| Existing authority | PR-B / PR-A integration rule |
|---|---|
| TaskPool owns task state, claims, leases, and recovery | Route Decision is a proposal only; no second scheduler or lease issuer |
| MinerPool is the daemon's inspected model interface | Route adapter may select/describe; it cannot bypass model data-boundary and execution-contract checks |
| CognitiveThinkGate records cognitive judgment boundary | It does not grant capability or replace per-action authorization |
| MemoryGateway → MemoryIndex is the inspected active memory path | No parallel memory gateway/index or implicit MemoryKernel cutover |
| Lexicon is the current concept store | Compatibility-first evolution; do not replace or assume names are stable IDs |
| Validator and Guardian produce distinct workflow evidence/judgments | Neither model output nor Validator PASS alone means adoption |
| KnowledgeGovernor handles its own admission/placement flow | Do not assume it governs every Guardian/Lexicon/experience path until call sites are proven |
| ExperienceDeposition records experience | Experience is not equivalent to accepted capability |
| ROOT_164 / L0-L6 authority hierarchy remains external to these runtime conveniences | No new authority ladder; any meaning/sovereignty boundary escalates to R1/user |

## 6. Gaps and next audit work

1. **Exhaustive model egress inventory:** all provider constructors, SDK imports, raw HTTP, subprocess/CLI calls, and model-generation call sites; classify each by runtime reachability.
2. **ThinkGate coverage:** enumerate all callers of `evaluate_cognitive_think_gate`, daemon adapter entry points, and action paths that do not traverse them. Do not conflate cognitive recording with capability authorization.
3. **Task lifecycle reachability:** trace daemon loop scheduling and worker invocation to show which pools are serviced, which task statuses are consumed, and which maintenance scripts are offline/manual.
4. **Promotion authority reconciliation:** enumerate all callers of Guardian, KnowledgeGovernor, Lexicon.add_concept, ExperienceDeposition, and any capability promotion API. Determine whether each is a separate domain-specific gate or an unintended parallel adoption route.
5. **Lexicon compatibility contract:** inspect all readers/writers, schema evolution, migration and identity assumptions before designing stable concept IDs or typed relations.
6. **Runtime evidence:** obtain a current operator-approved, read-only runtime receipt showing daemon identity/config fingerprint, active pool/gateway object identity, and model-call receipts. No credentials or PRIVATE payloads should be exported.

## 7. Evidence and non-claims

- Source inspection: **PASS for the specific methods and call sites listed above** at the audited commit.
- Exhaustive whole-repository call graph: **NOT COMPLETE**.
- Tests: source-level tests exist for several individual contracts, but this audit did not run the repository test suite.
- Live daemon/process status: **NOT CHECKED**.
- Provider credentials/reachability/real heterogeneous model behavior: **NOT PROVEN**.
- Production integration of PR-B Route Decision: **NOT PROVEN**.
- Production MemoryKernel cutover: **NOT RUN**, per the referenced design/audit material.
- Kernel, ROOT_164, sovereignty, production configuration, and runtime data: **NOT MODIFIED**.

## 8. Review checklist

- [ ] Independent reviewer verifies the source paths and call sites against the current main head.
- [ ] Exhaustive model egress inventory is completed.
- [ ] ThinkGate-vs-authorization boundary is checked against the existing L0-L6 hierarchy.
- [ ] TaskPool and Free Zone lifecycle reachability are confirmed.
- [ ] All knowledge promotion/adoption paths are reconciled.
- [ ] No claim of production wiring or runtime success is made without a separate live receipt.

**Disposition:** Keep PR-C as a read-only audit candidate. Do not use this document as authorization to wire PR-B into production or to alter Kernel, memory, task, routing, or governance authority.
