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


## 9. Deep audit addendum — egress, ThinkGate reachability, and knowledge writers

This addendum extends the initial source pass. It is still static analysis at the same `main` base SHA; no live runtime was inspected.

### 9.1 Model egress inventory — verified subset

| Path | Source evidence | Classification | Boundary |
|---|---|---|---|
| Daemon Researcher / Validator | `_record_model_execution()` in `core/task_roles.py` calls `evaluate_cognitive_think_gate()` before `llm_router.chat()`; daemon injects its `MinerPool` | Active daemon task-role path (S1) | ThinkGate is evaluated for this task-role model attempt; MinerPool still owns route/provider selection and model-side boundary checks |
| Daemon InquiryPipeline | Daemon injects the same `MinerPool` as `llm_engine`; inquiry code calls the engine's chat adapter | Active daemon wiring (S1) | Not shown to traverse the task-role `_record_model_execution()` gate on every inquiry call |
| Daemon daily provider health | `AceDaemon._refresh_shenwen_daily_health()` calls `self.miner_pool.chat()` directly | Daemon method exists (S1); schedule/reachability not independently established | Operational probe, not a Researcher/Validator task; still a model egress |
| Free Zone reviewer/social room | Both call `pool.chat()` when supplied with a pool | Conditional source paths (S1) | Separate call sites; runtime invocation and gate coverage not proven |
| MinerPool provider layer | `MinerPool.chat()` selects route/provider then calls `provider.chat()` with governed messages and data-boundary context | Primary model gateway implementation (S1) | This is the strongest common model egress boundary found for MinerPool-backed traffic |
| OpenCode CLI | `OpenCodeCLIProvider.chat()` validates model mapping, data boundary, governed messages and instruction set, then invokes `OpenCodeWorker.run()`; worker starts the CLI through `subprocess.Popen` | Provider/worker implementation (S1) | A real process boundary; not a direct SDK call. Receipt and workspace checks are in the worker |
| Legacy `core.llm.client.LLMRouter` | `LLMRouter.call()` performs `requests.post()` after data-boundary and message governance; module-level `chat()` lazily creates this router | Callable legacy egress implementation (S1) | Repository search found no non-test production caller of this module-level API in this pass. Treat as an exposed legacy path, not as proven active daemon traffic |
| ProviderWatchdog probe | Direct `requests.get/post` to provider `/models` and `/chat/completions` | Health-probe path (S1) | A direct provider HTTP request used for probing; do not confuse it with task execution or the MinerPool provider call path |

**Finding:** “All model traffic passes through one gateway” is too strong. The daemon's principal Researcher/Validator path is MinerPool-backed, but the source also exposes inquiry, operational health, conditional Free Zone, OpenCode worker, and legacy LLMRouter paths with different caller contracts. Some paths may converge downstream; the call graph has not yet proven universal convergence.

**Search limitations:** GitHub code search returned concrete matches for `requests.post`, `def chat(`, `evaluate_cognitive_think_gate`, `add_concept(`, and `subprocess.Popen(`. Search is not a formal whole-repository static analyzer; absence of a result is not proof of absence. A local AST/import/call-graph pass is still required for an exhaustive inventory.

### 9.2 Cognitive ThinkGate coverage — more precise result

- The task-role model helper `_record_model_execution()` calls `evaluate_cognitive_think_gate()` before the injected router call. Researcher and Validator use this helper in their inspected methods. This is stronger evidence than the initial daemon-only finding.
- `AceDaemon.run_once()` separately calls the daemon cycle continue gate and `_check_cognitive_think()` before progressing the cycle.
- However, other model calls are not all expressed through `_record_model_execution()`: the daemon's daily health probe calls MinerPool directly, InquiryPipeline calls its engine directly, and conditional Free Zone paths call `pool.chat()`.
- The gate's own contract says it does not call models and does not grant production authority. The task-role helper passes `execution_requested=False` and `existing_execution_authorized=False`; it is a thinking-loop guard, not the execution authorization system.
- Therefore the evidence supports **task-role think-loop control plus daemon-cycle cognitive recording**, not a universal admission check for every model call or action.

### 9.3 Knowledge writers — expanded inventory

Direct `Lexicon.add_concept()` call sites found in this pass:

| Writer | Source | Observed behavior | Governance status |
|---|---|---|---|
| Guardian | `core/task_roles.py::Guardian.judge` | After its own evidence/counterexample and task-protocol checks, writes an axiom/constraint concept into Lexicon | Domain-specific Guardian judgment; no call to KnowledgeGovernor is visible in this method |
| ConceptMiner | `core/concept_miner.py` | With `auto_add=True` and score threshold met, writes extracted concepts | Direct concept ingestion; not shown to pass KnowledgeGovernor |
| WebScout | `core/web_scout.py::_deposit_concepts` | Writes concepts derived from external discoveries | Direct concept ingestion; not shown to pass KnowledgeGovernor |
| DiskScanner | `core/disk_scanner.py` | Writes concepts inferred from scanned JSON structure | Direct concept ingestion; not shown to pass KnowledgeGovernor |

These writes are **Lexicon concept insertion**, not necessarily long-term `09_KNOWLEDGE` experience promotion. They must not be conflated.

The `ExperienceDeposition.deposit()` path is separately guarded: for `axiom` and `constraint`, it checks `verified_outcome_receipt.status == VERIFIED`, at least two independent evidence groups, and at least two evidence references; otherwise it downgrades to `pattern` and records a downgrade reason. `OutcomeReceiptRecorder.verify()` requires concrete result and verification references plus independent evidence groups.

**Important cross-substrate distinction:** Guardian's inspected `judge()` method can add an axiom/constraint concept to Lexicon after its own evidence and protocol checks. The `ExperienceDeposition` write gate applies to `09_KNOWLEDGE` experience records. The source inspected here does not show the ExperienceDeposition verified-outcome receipt gate being called by Lexicon.add_concept. Thus the verified receipt guarantee for `09_KNOWLEDGE` must not be generalized to every Lexicon concept writer.

### 9.4 KnowledgeGovernor's actual scope

- `KnowledgeGovernor.evaluate()` checks required fields, novelty, evidence quality, confidence, duplication risk, maturity and references, then records an admission decision.
- `KnowledgeGovernor.govern()` composes evaluate + placement. It does not itself prove that all Lexicon writers invoke it.
- `DailyLearningLoop` calls `knowledge_governor.evaluate()`, and only on its own `outcome == adopt` branch proceeds to claim the task, advance lifecycle stages, move task to review/approved, call Guardian, archive, and deposit an observation.
- This is a separate learning pipeline with explicit Governor evaluation. It is not evidence that Guardian, ConceptMiner, WebScout, or DiskScanner concept insertion is governed by the same admission record.

**Reconciliation required:** There are at least two different adoption surfaces: (a) Lexicon concept insertion, with multiple direct writers and writer-specific conditions; (b) `09_KNOWLEDGE` experience deposition, with a verified-outcome receipt downgrade gate for long-term types. KnowledgeGovernor is explicitly used by DailyLearningLoop but is not a universal front door for either surface in the inspected call sites.

### 9.5 Corrected authority statement

The initial audit's phrase “Guardian is a distinct workflow judgment that may update task state, Lexicon, and ExperienceDeposition” should be read precisely:
- Guardian directly writes a Lexicon concept for its promoted axiom/constraint verdict.
- The daemon's later depositing lane and `ExperienceDeposition` handle a separate experience record.
- The long-term type receipt gate is enforced inside `ExperienceDeposition.deposit()`, not by the Guardian verdict alone.
- These are related workflow stages, but they are not one atomic promotion transaction and should not be modeled as a single gate without further evidence.

## 10. New review blockers before PR-D

1. **Lexicon write policy:** Decide whether the four direct writers are intentionally separate ingestion lanes or whether some must route through an existing governance gate. Do not change them until their intended policy and legacy corpus semantics are reviewed.
2. **Receipt scope:** Confirm whether verified-outcome receipts are intended to govern only `09_KNOWLEDGE` long-term records or also promoted Lexicon concepts. This is a policy question; do not silently extend the rule in code.
3. **Model egress consolidation:** Classify each MinerPool, inquiry, health-probe, Free Zone, OpenCode, and legacy LLMRouter path as active, conditional, diagnostic, or obsolete using runtime receipts/config evidence.
4. **ThinkGate coverage:** Preserve its narrow cognitive-loop role. If universal action authorization is needed, map the existing L0-L6 / capability authorization system instead of overloading ThinkGate.
5. **DailyLearning semantics:** Keep its explicit Governor → TaskPool → Guardian → Archivist → ExperienceDeposition sequence distinct from other learning and Lexicon ingestion paths.

**Disposition update:** The source pass has found multiple model egress surfaces and multiple direct Lexicon writers. This is not yet a defect verdict: some are intentionally scoped, conditional, or diagnostic. PR-D remains blocked on policy reconciliation and exhaustive caller/reachability evidence.


### 9.6 Guardian → Lexicon → receipt staging → ExperienceDeposition — temporal ordering

The daemon's main lifecycle makes the separation more consequential than a simple difference in storage format:

1. _run_task_lifecycle_unlocked() loads approved tasks and calls Guardian.judge(task) when guardian_decision is empty.
2. Inside Guardian.judge(), an axiom/constraint verdict can immediately call Lexicon.add_concept() after Guardian's evidence-count, counterexample, historical-lesson, and task-protocol checks. This Lexicon write happens before the daemon's later archive/deposition block.
3. The daemon then calls Archivist.archive_task(task), calls OutcomeReceiptRecorder.stage(task), persists the task, and invokes _deposit_archived_experience(task, result).
4. OutcomeReceiptRecorder.stage() creates a PENDING receipt under task.outputs["outcome_receipt"]; it is not a VERIFIED receipt.
5. ExperienceDeposition._verification_state() specifically reads task.outputs["verified_outcome_receipt"]. If that field is absent or not VERIFIED, deposit() downgrades requested axiom/constraint to pattern.

**Directly supported consequence:** the same task can therefore produce a Guardian-labelled axiom/constraint Lexicon concept, while its separate 09_KNOWLEDGE experience record is downgraded to pattern because the verified receipt is not yet present. The source does not show the Lexicon concept being retracted, relabelled, or transactionally coupled to the later experience downgrade. This is a cross-substrate epistemic divergence risk, not proof that a particular live task has already diverged.

The receipt lifecycle also matters: stage() records pending evidence requirements after archive; verify() is a separate method that attaches verified_outcome_receipt only when concrete result and verification references, at least two evidence refs, and at least two independent evidence groups are supplied. The source pass did not establish that every staged task later receives verification, nor that a later verified receipt triggers a Lexicon reconciliation.

**Policy boundary:** do not assume that 09_KNOWLEDGE's verified-receipt gate automatically governs Lexicon. The repository currently implements two different thresholds and two different write times. A future policy decision must explicitly choose among (a) Lexicon as a provisional concept index with a visibly provisional epistemic status, (b) delaying long-term Lexicon classification until the receipt gate passes, or (c) keeping both representations but adding a governed reconciliation/lineage contract. No option is selected by this audit.

### 9.7 Writer inventory and test-scope correction

A repository-wide add_concept( search on the audit base returned the Lexicon method definition and four direct call sites: Guardian, ConceptMiner, WebScout, and DiskScanner. This is a source-search inventory, not a formal AST proof.

Do not read ops/test_knowledge_writers_are_named.py as a test that governs those four Lexicon writers. Its own module docstring and assertions concern attribution (depositing_lane) for records/artifacts written into the shared 09_KNOWLEDGE substrate (including capability cards, skills, mission rounds, and daemon-side deposition lanes). It does not assert that Guardian/ConceptMiner/WebScout/DiskScanner pass through KnowledgeGovernor or the verified-outcome receipt gate. The test is useful evidence for 09_KNOWLEDGE writer provenance, not evidence of a universal Lexicon admission policy.

**Updated finding:** the main daemon lifecycle explicitly orders Guardian judgment and possible Lexicon insertion before Archivist receipt staging and ExperienceDeposition. The prior distinction between the two stores is therefore not merely conceptual: the code permits different epistemic outcomes for the same task unless a later reconciliation path exists. No such reconciliation was established in this pass.


### 9.8 Writer reachability and opt-in boundaries

- **Guardian:** directly called by the daemon's approved-task stage when guardian_decision is empty. Its Lexicon insertion is therefore part of an explicit main lifecycle path, subject to the task's approval and Guardian branch conditions.
- **ConceptMiner:** constructed by AceDaemon. The daemon exposes extract_new_concepts(), which reads recent MemoryGateway entries and calls ConceptMiner.batch_mine(); batch_mine() calls mine_concepts(auto_add=True). The daemon also has an eco-mining helper that calls batch_mine(). These are concrete daemon call paths, although this source audit did not inspect a live cycle receipt proving execution in the current runtime.
- **WebScout:** the daemon explicitly documents this legacy entrypoint as outside the governed DailyLearning contract and requires the separate runtime.allow_legacy_web_scout opt-in. Its scout() method calls _deposit_concepts() before task creation. This is a conditional/exceptional writer, not an always-on default path.
- **DiskScanner:** AceDaemon constructs DiskScanner with the shared Lexicon and exposes execute_disk_scan(), which calls scan_path(auto_index=True); the JSON analysis branch can call Lexicon.add_concept(). The code search found the daemon method, but did not establish the scheduler/config route that invokes it in the live runtime. Classify as a wired method path with invocation reachability still to be proven, not as confirmed periodic production traffic.

These distinctions matter: a source-level writer inventory is not the same as an active production writer inventory. The audit now records both the insertion site and the strongest observed caller evidence, without inferring runtime frequency from constructor presence or a method definition.

### 9.9 L0-L6 hierarchy is rule authority, not an execution-permission ladder

The current normative hierarchy defines:

- L0: root invariants and identity/continuity/safety boundaries.
- L1: root governance, cognitive charter, architecture and recovery contracts.
- L2: cognitive/execution protocols.
- L3: runtime implementation.
- L4: domain workflow protocols.
- L5: memory, experience, governance receipts and current state.
- L6: task text, windows, Skills, plugins, Providers, models and Workers.

The hierarchy orders **which rule source prevails**, not which actor receives an execution privilege. Its conflict resolver is deliberately non-executing: `resolve_conflict()` returns `execution_authorized: false` for resolved, unresolved and reference-only outcomes. `validate_hierarchy_registry()` also returns `execution_authorized: false`; `assert_hierarchy_registry_ready()` is a fail-closed precondition, not a grant.

The runtime implementation has a concrete model-context integrity role. `ensure_execution_contract()` validates the hierarchy registry and root precedence before building the prompt; `build_execution_system_prompt()` places the root authority lock last; `normalize_untrusted_messages()` downgrades caller-supplied system/developer messages to task data. Tests assert the hierarchy marker is present and that a corrupt registry prevents the tested model request from leaving. This protects rule ordering and prompt integrity. It does **not** decide whether a particular file, API, deployment, or external side effect is authorized.

### 9.10 Capability-related components are several different contracts, not one universal authorization gateway

| Component | What the inspected source actually does | What it does not establish |
|---|---|---|
| `core/miner_pool/task_profiles.py` | Maps task types to preferred/fallback models, traits, token limits, timeout and strategy; consumed as model-routing profile data | No resource-level grant, TaskPool lease, or external-action authorization |
| `core/worker_router.py` | Selects enabled workers by declared capability labels and ranks model fallback order using verification/success/evidence/latency metadata | No policy evaluation, scope/subject/object authorization, lease issuance, or universal task routing |
| `core/capability_contract.py` | Declares task quality dials (autonomy/evidence rigour/blast radius), bans and evidence-backed preflight; its module contract explicitly says it has no scheduler/router/prompt and never executes | A signed preflight is not sufficient to promote work or authorize an external side effect |
| `core/model_task_admission.py` | Classifies model-work candidates as reasoning/strategic/execution or local-only based on evidence and required contract fields | The returned `eligible` flag is task-classification/admission evidence, not a capability token or permission grant |
| `core/task.py::TaskPool` | Owns durable task creation/transitions and claim/lease semantics; `claim_task()` establishes task ownership under its lease/fencing rules | A task lease is not, by itself, authorization for arbitrary external resources or side effects |
| Action-specific executors | Apply their own bounded checks (for example, delivery instruction gate, OpenCode read/edit permissions, resolved required-path containment and output verification) | These checks are scoped to that executor and must not be generalized to every Worker or every action |

#### Reachability and scope observations

1. **WorkerRouter is not the general MinerPool router.** The inspected daemon constructs it lazily through `_delivery_worker_runner()` → `_ensure_worker_router(worker)`. The registry is populated from the OpenCode CLI worker's model table, with static `structured_readonly` and `document` labels. The inspected production call is `_deliver_with_reduced_instructions()` → `self.worker_router.run("structured_readonly", ...)`. This is a delivery-specific worker fallback path, not evidence that all Researcher/Validator/Inquiry work uses WorkerRouter.
2. **The delivery path has a narrower action boundary than its capability label alone expresses.** It stages the worker in a temporary workspace, grants repository read while denying repository edit in the generated OpenCode permission configuration, resolves the requested output path against the repository root, copies back only the declared artifact, and records delivery/verification metadata. This is concrete executor-level containment; it does not establish a repository-wide ACL.
3. **CapabilityContract reachability is narrow.** Repository search found `contract_for_task("free_exploration")` in `core/free_zone_social_room.py`, plus tests. The contract module says it is consumed by Free Zone stages and verify tooling, and explicitly states that contract satisfaction is necessary for good work but never sufficient to promote it. It is not a universal production admission gateway.
4. **Task profiles are routing hints and resource bounds.** They express preferred/fallback model lists, traits, temperature/token/time limits and strategy. The selected profile does not carry a verified lease or an authorization decision.
5. **ModelTaskAdmission is a classification gate.** Strategic/execution candidates require additional structured fields (including impact/alternatives or approved parent, authorization scope, rollback and execution verification). The evaluator checks that those fields exist and returns eligibility/classification. The field `authorization_scope` is therefore a required declaration in the candidate contract, not proof that a separate policy engine evaluated the requested scope.
6. **TaskPool remains the task lifecycle authority.** Its claim/lease/fencing semantics are the task-ownership control. Do not reinterpret WorkerRouter selection, task profile choice, capability contract preflight, or a model-task `eligible=true` result as a substitute for `TaskPool.claim_task()` or for action-specific authorization.

#### Evidence boundary and current conclusion

The source supports a **layered set of controls**: root-rule precedence and prompt integrity; task/model admission classification; task lifecycle claim/lease; worker/model selection; and action-specific execution containment. The inspected source does not establish one universal Capability Authorization Gateway that centrally evaluates every capability, principal, resource, scope, lease and side effect across all model/worker paths.

This is a bounded source-audit conclusion, not proof that no such mechanism exists anywhere in every repository or external runtime. Search results and inspected callers are not a formal whole-repository AST proof. The next audit must inventory each side-effecting executor and its authorization source, then test the actual caller path; it must not create a new authorization layer merely to make the diagram look unified.

### 9.11 Capability census and authority-catalog interpretation

The existing capability census explicitly separates implementation existence, tests, historical execution and current production evidence. Its status vocabulary distinguishes `PRODUCTION_ACTIVE`, `TESTED_NOT_WIRED`, `IMPLEMENTED_UNVERIFIED`, `HISTORICAL_RUNTIME`, `DESIGN_ONLY`, `BLOCKED` and `DISABLED`; it warns that file existence, passing tests, historical runs and an `ACTIVE` label are not interchangeable.

The P1 authority-relation audit separately records capability cards under `09_KNOWLEDGE/capability_cards/` as a candidate projection (`RESEARCH_READY_NOT_PROMOTED`), not as production capability authority or a provider route. This confirms that capability identity/description, runtime implementation, current availability, route selection and authorization must remain separately evidenced.

**PR-C disposition:** no unified capability authorization surface is proven by this source pass. Keep PR-B integration blocked pending per-executor authorization mapping and the policy questions already listed in §10. No production code, permission model, capability registry or route was changed by this audit.



### 9.12 Repository synchronization and publication side-effect audit

This pass separated three sync implementations that must not be drawn as one curator-controlled path.

| Lane | Observed wiring | Actual write/push boundary | Current source conclusion |
|---|---|---|---|
| `CoreSyncer` (ace-core motherplate) | `AceDaemon.run_once()` calls `self.core_syncer.sync()` when `runtime.allow_repository_sync` is true and the instance exists | Builds a fixed motherplate allowlist (`AGENTS.md`, `README.md`, `ace_daemon.py`, plus `.py` under `core/` and `ops/`, `.md` under `docs/` and `00_ROOT/`); rejects pre-existing staged files, checks data boundary and credential-like patterns, enforces file-count/debounce/head checks, then stages, commits and pushes | A real daemon-reachable automatic push lane exists behind an explicit runtime opt-in; it does not call RepositoryCurator for a per-pack decision |
| `RepositoryCurator → SyncManager` | Curator `wakeup()` can generate a signed plan and call `execute_plan()`; daemon cycle calls only `observe_ecosystem()`, not `wakeup()` | SyncManager defaults `dry_run=True`, `push_enabled=False`; additionally requires `curator_secret` and a valid signed plan | The daemon constructs SyncManager without a secret or non-default flags, so this instance is fail-closed/non-pushing; the explicit curator execution route is not proven daemon-reachable |
| Legacy `RepoSyncer` (mine-seed) | Constructed when `allow_repository_sync` is true and mine-seed is found | `RepoSyncer.sync(..., push=True)` defaults to add/commit/push without a curator signature or AuthorityContract check | The daemon's `export_artifacts_and_sync()` explicitly defers direct `syncer.sync()` and marks sync as `deferred_to_curator`; no active call to `self.syncer.sync()` was found in the inspected daemon source. The object is constructed but the sync method's daemon reachability is not established |

#### 9.12.1 CoreSyncer details and limits

- `AceDaemon.__init__` reads `runtime.allow_repository_sync`, defaulting to `false`; `ace_config.example.json` also sets it to false.
- When enabled, `_init_export_sync()` constructs CoreSyncer for the ace-core checkout, targeting `origin/main`.
- The daemon's end-of-cycle path calls `CoreSyncer.sync()` directly after the curator observation stage. The curator stage itself only calls `observe_ecosystem(trigger="daemon_cycle")` and explicitly reports that repository decisions are reserved for an explicit curator entry.
- CoreSyncer defaults its data class to `PRIVATE`; the daemon passes `ACE_CORE_SYNC_DATA_CLASS`, also defaulting to `PRIVATE`. `validate_data_boundary(target="EXTERNAL")` rejects PRIVATE. An operator must explicitly set the data class to PUBLIC before this lane can pass the data-class gate; the code also screens common credential-like patterns, but that regex is not comprehensive DLP or per-file human review.
- If the gate passes, `sync()` pushes the allowlisted manifest automatically. There is no per-run curator signature, per-file approval receipt, or AuthorityContract permission check in this call chain. This is a source-level control gap relative to a strict reading of "Curator alone decides every repository publication"; it may instead be an intentionally separate motherplate-maintenance lane. The intended policy must be clarified before changing it.
- The allowlist is deliberately narrow and does not include `CURRENT_STATE.md`, `02_MEMORY/`, or `research/`. Do not widen it as part of this audit.

#### 9.12.2 Curator lane is not the same as the daemon's sync lane

The source contains an apparent architectural mismatch between the Curator documentation ("only authority to decide sync") and current daemon wiring:
1. The daemon constructs RepositoryCurator and a SyncManager.
2. The periodic cycle calls the Curator's observation method only; it does not call `wakeup()`.
3. The periodic cycle separately calls CoreSyncer, which can commit/push under the runtime opt-in and its own data-boundary/allowlist gates.
4. SyncManager is constructed with defaults (`dry_run=True`, `push_enabled=False`) and no `curator_secret`; `execute_plan()` refuses when the secret is missing.

Do not collapse this into "Curator controls all Git pushes". The evidence supports a distinct motherplate CoreSyncer path and an unactivated Curator/SyncManager path. The legacy RepoSyncer is only instantiated and its direct sync call is explicitly deferred in the inspected daemon.

#### 9.12.3 Policy questions (not resolved by this audit)

- Is CoreSyncer intended to be a narrowly autonomous motherplate maintenance lane, distinct from curator-governed knowledge publication, or must every remote write be authorized by a curator decision?
- If it is a separate lane, is the single `allow_repository_sync` opt-in plus PUBLIC data classification sufficient, or should a per-run approval/receipt be required?
- Should the old RepositoryCurator docstring/role description be narrowed to knowledge curation rather than all repository synchronization?
- Should the legacy RepoSyncer be retired, made explicitly non-pushing by default, or remain dormant until a separate migration decision?

No code or runtime setting was changed. No daemon, repository sync, commit, or push was executed by this audit.



### 9.13 AuthorityContract inventory: two definitions, neither proven as the live universal gate

A further source search found two similarly named but separate authority implementations:

| Definition | Shape | Observed reachability |
|---|---|---|
| `core/contracts/authority_contract.py::AuthorityContract` | Abstract interface with `check_permission()`, `get_permissions()`, `list_roles()`, and `require_permission()`; `PermissionMatrix` supplies a default role/action map | Repository search found no concrete subclass, instantiation, or production caller of `require_permission()` / `check_permission()` outside this module. The structural-integrity snapshot also records `PermissionMatrix` as having no tests. |
| `core/governance/contracts.py::AuthorityContract` | Concrete file-backed role/action check; `ContractManager` sequences Evidence → Authority → Curator → Repository → Publication contracts | `ContractManager.execute_contracts()` calls this authority check internally, but repository search found no construction or external call of `ContractManager` / `execute_contracts()` outside its defining module. |

The two types share a name but are not the same contract and do not form a connected implementation. The concrete governance version's authority matrix is also not the same as the `PermissionMatrix` in `core/contracts/authority_contract.py`.

**Updated conclusion:** the repository contains authority-contract designs and a standalone governance contract pipeline, but this source pass does not establish either as the active authorization gate for daemon side effects. In particular, neither was found on the CoreSyncer daemon push call chain. Treat role matrices, contract classes, and persisted contract records as design/implementation artifacts until a real caller and action-enforcement point are demonstrated.

This is a bounded search conclusion, not a formal AST proof. No permissions, role matrices, contract callers, or runtime settings were changed.


### 9.14 Cross-repository lineage and the historical environment behind today's split paths

This section adds historical context to the current call-graph findings. It does not promote another repository into the current runtime or infer a dependency from repository names alone.

#### 9.14.1 The original split was deliberate, not an accidental duplicate

The committed `MEMORY.md` and 2026-06-28 archaeology report record an explicit 2026-06-27 decision:

- `mine-seed` held archaeology outputs, lexicon, memory, reports, data, principles and protocols.
- `ace_core` held Python runtime source and executable modules.
- The repositories were intentionally independent because archaeology/data assets and source code had different evolution rates.
- The original `ace_core` checkout was `ace_runtime/`; the 2026-06-28 report records the initial runtime environment under a Windows Telegram Desktop download/workspace path.
- The initial repository policy excluded most JSON/ZIP/Markdown archaeology output and runtime state from the code repository. The historical `MEMORY.md` explicitly placed Markdown reports in mine-seed and code in ace_core.

The same historical memory describes two distinct synchronization intentions:
1. `CoreSyncer` ran at the end of the daemon cycle, with a 60-minute debounce, and pushed changed Python source.
2. A separate `mine-seed sync` followed as an independent lane for civilization/knowledge artifacts.

The 2026-06-28 archaeology report explains the CoreSyncer lane as a practical way to avoid frequent small pushes and keep the code repository history clean. It also describes Repository Curator as the intended single entry for knowledge/artifact publication.

**Historical explanation for the current mismatch:** CoreSyncer and Curator were not necessarily two competing implementations created at the same time for the same artifact class. The earlier design separated *runtime source-code synchronization* from *knowledge/archive publication*. Later Curator documentation generalized its role to "the only Git entry", while a CoreSyncer daemon call remained in the runtime. The current source therefore contains a legacy boundary/wording collision: the old code-maintenance lane and the later curator-governed artifact lane are distinct in origin, but their authority descriptions overlap today.

This is a stronger explanation than calling the direct CoreSyncer path an arbitrary bypass. It still leaves a present-day policy question: whether code-maintenance pushes remain a separate governed lane or must now be routed through the same curator decision/receipt model.

#### 9.14.2 Cross-repository responsibilities, as evidenced by repository maps and current recovery contracts

| Repository | Historical / current declared role | Relationship to ace_core | Do not infer |
|---|---|---|---|
| `R1` | Minimal philosophical source/identity surface | Upstream conceptual source; R1 artifacts are preserved separately in archaeology | Not a runtime dependency |
| `r1-archaeology` | R1 source fragments and provenance-oriented analysis | Historical evidence input | Not a live protocol provider |
| `mine-seed` | R1-ROOT-164 seed, principles, protocols, civilization memory and historical runtime artifacts | Foundation/reference and historical artifact lane; optional in current restore | Not the current daemon or TaskPool owner |
| `ace_core` | Current modern runtime, daemon, TaskPool, worker execution, memory and governance code | Canonical production runtime | Not a universal owner of every cross-repo artifact |
| `ace-task-queue` | Separate task wall, collaboration cards, queue protocol and lifecycle evidence | Human/multi-window coordination transport | Not the production TaskPool; current recovery map explicitly calls it an independent queue experiment, not TaskPool source of truth |
| `ace-knowledge-forge` | Knowledge DAG, discovery, experiments, hypotheses, rejected/verified records, R1 structure transformations | Knowledge research/archaeology source | Not a second daemon or live MemoryIndex |
| `ace-capability-registry` | Capability inventory, verification, routing-health evidence and role contracts | Evidence/candidate source for capability reuse | Not proof that its registry is loaded as the production authorization gate |
| `ace-skill-vault` | Registered reusable Skill source of truth; versioned skill content, provenance and validation | Supplies registered capability artifacts to host environments | Registration is not automatic runtime loading or action authorization |
| `ace-structure-steward` | Repository source-of-truth map, lineage, audit, freeze/archive decisions and governance evidence | Observes and audits ace_core and sibling repositories | Does not own the daemon or authorize its runtime side effects merely by documenting policy |
| `ace-salvage` | Evidence-preserving recovery from the 2026-09-10 Git objects incident and later runtime-root asset preservation | Backup/evidence recovery lane | Not a production source tree |
| `ace-host-adapter-lab` | Experimental read-only host/MCP adapter | Projects bounded read views of ace_core | Explicitly not admitted to production; host labels are not authenticated identities or permissions |
| `aum-protocol` | Cross-repository / cross-civilization Mission collaboration protocol | Shared protocol reference | Not a daemon scheduler or task-state authority |
| `ace-video-kingdom` | Independent video production domain with its own control plane and production gates | Domain consumer/dispatch integration | Not part of ace_core's runtime kernel |

The 2026-09-30 recovery map states that ace_core is the only core runtime and that capability/knowledge/governance repositories are optional extensions, not core startup prerequisites. It separately identifies ace-video-kingdom as a domain runtime and not a replacement for ace_core.

#### 9.14.3 Why today's architecture has several similar-looking systems

The evidence supports a layered historical explanation:

1. **R1 / mine-seed period — preserve the civilization's semantic assets.** Principles, lexicon, archaeology, protocols and memory were treated as long-lived assets. Runtime code was separated so it could evolve faster.
2. **Early ACE Runtime — make the ideas executable.** The system moved from script-driven tools toward task-first lifecycle, daemon, workers, MinerPool and a five-role closure. The 2026-06-28 report explicitly identifies this transition.
3. **Specialized repository period — split stewardship by artifact domain.** Task cards, knowledge research, capability evidence, registered Skills, repository governance and salvage each received separate repositories/windows. These repositories preserve their own records and review processes; they are not all runtime modules.
4. **Consolidation period — keep one production lifecycle while retaining external evidence stores.** Current recovery contracts designate AceDaemon + TaskPool in ace_core as the only modern runtime lifecycle. Old schedulers, awareness loops, roundtables and mine-seed heartbeat loops are historical evidence or semantic sources, not alternate production loops.
5. **Current audit period — distinguish declared authority from actual call reachability.** The fact that a repository or contract exists does not prove a production caller. The fact that a production caller exists does not prove it uses the sibling repository's policy.

This history makes several current observations understandable:
- The old mine-seed and ace_core duplicate module names reflect a period of semantic/code separation and later selective absorption, not necessarily two intended live owners.
- The standalone task queue is a collaboration bus for windows and evidence; the production TaskPool is embedded in ace_core because task state, leases and fencing must have one runtime authority.
- Capability Registry and Skill Vault are different lifecycle stages: capability discovery/verification versus registered reusable Skill content. Neither automatically grants execution rights.
- Knowledge Forge stores research and rejected/verified knowledge history; ExperienceDeposition is a runtime ingestion path. They should not be merged solely because both contain "knowledge".
- Structure Steward is an external governance/audit plane. It can identify drift and policy conflicts without being a runtime permission enforcement point.

#### 9.14.4 Environment evidence and limits

The June 2026 artifacts explicitly show Windows paths (`C:\Users\USER\Downloads\Telegram Desktop\ace_runtime`, `C:\tmp\mine-seed`, and the original `ace_runtime/` checkout). Later September governance artifacts describe Windows C:/D: workspaces, multiple Qoder/TRAE/Codex windows, and shared working trees. The October host-adapter lab also documents Windows subprocess/stdio behavior.

These records support the conclusion that the historical production/runtime and multi-window execution environment was Windows-centered, with multiple host/agent windows sharing or coordinating over local repositories and explicit task cards. They do **not**, by themselves, establish every earlier Mac/TRAE orchestration detail or prove which host process was alive during every later run. Host-specific orchestration and machine-local execution should remain separate evidence dimensions.

The current cross-repository map is a dated recovery/governance snapshot, not a complete live dependency graph. The repository's own 2026-10-01 map says its 19-repository inventory does not represent all cross-repository dependencies; the 2026-10-04 survey explicitly labels itself evidence input and leaves several repositories unscanned. Accordingly, the table above is a role/authority map with bounded confidence, not a formal build DAG.

#### 9.14.5 Implications for PR-D and the next audit pass

Before proposing a unified authorization or sync architecture, the next pass should:
- trace whether the current runtime reads any registry, queue, knowledge or skill artifact from sibling repositories at startup or during a task;
- distinguish human/window task transport from daemon TaskPool state;
- distinguish code synchronization, knowledge publication, Skill registration and evidence backup as separate write classes;
- map each write class to its own approver, receipt, destination and recovery path;
- preserve one production lifecycle owner and avoid starting historical second schedulers;
- avoid copying a second registry/knowledge/queue runtime into ace_core merely to make repository boundaries look uniform.

No sibling repository was modified, no checkout was cloned, no runtime was started, and no synchronization was performed by this audit.


#### 9.15 Expanded ACE domain inventory: video, private media, continuity and state repositories

The user clarified that ACE's repository ecology also includes the previously built short-video domain and additional private repositories. The prior §9.14 role map was therefore incomplete. This section adds only evidence-backed roles and explicitly separates domain ownership, asset storage, recovery state and credentials. It does not imply that every repository is a live runtime dependency.

##### 9.15.1 Video Kingdom is an ACE domain, not an unrelated side project and not the ACE kernel

The current `ace-video-kingdom` README describes it as an independent research kingdom in ACE's Free Zone and explicitly says it is the video capability domain, not ACE itself. Its `docs/ACE_CONTINUITY_KERNEL.v1.md` makes the relationship more precise:

- ACE continuity is the cross-domain identity, memory, evidence, boundary, judgment and recovery layer.
- Video Kingdom is one capability/application domain; other domains must share the continuity contract without contaminating one another's project state.
- Virtual performance belongs to Video Kingdom's Free Zone as a presentation/experiment layer, not to the ACE kernel.
- Provider output is a candidate performance and cannot directly rewrite ACE identity, L0 constraints, long-term memory or root-level judgment.
- Only results that pass source, review, tests and acceptance can return to ACE as reusable capability.

The video domain has its own explicit public entry `tools/video_kingdom_entry.py`, its own `production_control`, shot/episode contracts, admission gates, idempotency, provider polling and media receipts. `docs/MEDIA_SKILL_ROUTING.md` describes the image/video adapters as internal execution adapters behind that entry, not alternative public task entry points. This is a genuine domain control plane, not merely a folder of prompts.

The ace_core recovery map independently names:
- `ace_core` as the canonical cognitive/runtime source;
- `ace-video-kingdom` as the D-drive video capability domain, with its own control plane, model/capability routing, production gates, rules, tests and entry;
- video restore as explicit opt-in through `--with-video`, with a separate `ACE_VIDEO_KINGDOM_ROOT` path;
- optional assets and private media as separate recovery inputs.

This establishes a deliberate two-domain topology: one ACE continuity/runtime authority plus a specialized video production domain. It does **not** establish that the video domain is imported into the ace_core daemon as a mandatory startup dependency.

##### 9.15.2 Video repository and asset separation

| Repository | Visibility | Evidence-backed role | Consumer / authority finding | Audit status |
|---|---|---|---|---|
| `ace-video-kingdom` | Public | Canonical video-domain code, entry, production control, gates, tests and receipts | Explicit optional restore; domain owns video production contracts and provider adapters | ACTIVE DOMAIN; separate from core kernel |
| `ace-video-assets` | Public | Public transport surface for explicitly authorized reference stills and selected dialogue tracks; manifest + SHA-256 required; excludes credentials, project archives, logs and private production files | README says former unnamed repository's Episode 006 continuity anchors migrated here; existing consumers should use this repository instead of `-` | ACTIVE ASSET REFERENCE; not a production contract |
| `ace-video-corpus` | Private | Backup mirror of `D:\视频创作\ace-video-kingdom\research\persona_dna_library\`; README reports 5,791 files / ~51.7 MB, including script snapshots, evolution waves, pass/reject receipts, DNA variants and research sources | The canonical `persona_dna_library.sha256` manifest remains in `ace-video-kingdom`; corpus README says do not hand-edit the mirror and explicitly excludes production-chain receipts/QC | PRIVATE CREATIVE-CORPUS MIRROR; manifest-governed |
| `ace-video-history-backup` | Private | Repository exists; its current README content and blob SHA match the `ace-video-kingdom` README fetched in this audit | No current ace_core reference or distinct runtime consumer was found in bounded search; README identity alone does not prove a full-repository mirror or backup completeness | HISTORICAL/BACKUP ROLE UNPROVEN; inspect tree/history before assigning authority |

Important distinction: `ace-video-corpus` is not the same thing as the production video domain. It stores the private creative corpus while the main domain repo carries the hash manifest and production control. `ace-video-assets` is a deliberately public, narrowly scoped reference-asset transport surface. `ace-video-history-backup` remains unresolved rather than being silently merged into either category.

##### 9.15.3 Private continuity, state and credential repositories

| Repository | Visibility | Evidence-backed role | Read/write or recovery relationship | Audit status |
|---|---|---|---|---|
| `ace-civilization-backup` | Private | Historical recovery artifacts identify it as the private persistent-state snapshot for `task_pool`, `09_KNOWLEDGE` and `06_RUNTIME/ace`, with a `STATE_MANIFEST.json` and per-file byte/SHA verification | `ace_core/recovery/state_snapshot.py` names this repository as `STATE_URL`; `restore_from_remote.py` exposes explicit state restoration. Historical 2026-10-01 evidence reports 1,674 allowlisted files hash-verified. It is state recovery, not source code or credentials | WIRED RECOVERY PATH; historical restore evidence, current contents still need revalidation |
| `mine-seed-credentials` | Private | README identifies it as a private credentials backup containing environment/configuration and secret-reference material | No evidence that the daemon imports this repository at runtime; restore is a controlled human/security operation. This audit did not read secret files or credential values | PRIVATE CREDENTIAL VAULT; no runtime dependency proven |
| `claw-soul` | Private | README describes a dual-agent continuity backup: identity, memory, rules, project/research material and executable scripts for two agent workspaces | README says it complements `coze-assets`; it is an agent-continuity package, not the ace_core TaskPool/Daemon state authority. Credential directories were not inspected | PRIVATE AGENT-CONTINUITY ASSET; no core runtime dependency proven |
| `ace-salvage` | Private | Incident evidence and hash-preserved recovery copies, including later runtime-root asset preservation | Evidence/backup lane; not a production source tree | HISTORICAL RECOVERY / EVIDENCE |
| `r1-continuity-backup` | Private | R1 continuity archive backup | Historical continuity source; not the current ACE runtime state authority | HISTORICAL / OPTIONAL |
| `R1_continuity_archive` | Public | R1 continuity and archaeology archive | Optional historical source, not a live ACE memory index | HISTORICAL / OPTIONAL |

**State repository discrepancy requiring caution:** the 2026-10-04 cross-repo survey contains an entry describing `ace-civilization-backup` as an empty placeholder, while the recovery map and restore artifacts describe a populated private state repository with a verified manifest and 1,674 files. These observations may refer to different dates or repository snapshots, but the current evidence does not resolve the contradiction. Do not treat the historical PASS as proof of today's remote HEAD or current restore completeness. Re-check private repository metadata, manifest and current HEAD before any future restore.

##### 9.15.4 External repository referenced but not present in the installed-owner inventory

The current `ace_core/recovery/restore_from_remote.py` optional repository list references `ACEE0011/coze-assets`. The current installed-repository inventory returned 23 repositories under `zhangapple21-web` and did not return `coze-assets` under that owner. The linked external repository was not independently verified in this pass. `claw-soul` README describes `coze-assets` as its complementary mine/configuration side, while `claw-soul` holds agent identity/continuity. Therefore:

- record `ACEE0011/coze-assets` as an external referenced repository, not as a verified installed dependency;
- do not infer its contents or visibility from the restore-script URL;
- verify its access, owner, current HEAD, privacy and exact role before claiming it is recoverable or loaded.

The recovery script's inclusion of a repository in an optional clone list proves a declared recovery target, not that the daemon imports it during normal operation.

##### 9.15.5 Authority and dependency conclusions

1. **ACE has multiple domain surfaces.** `ace_core` is the canonical cognitive/runtime kernel; `ace-video-kingdom` is a first-class ACE capability domain with its own control plane and receipts. The video domain is neither external to ACE nor part of the core kernel.
2. **Video data has at least three distinct custody classes:** public reference media (`ace-video-assets`), private creative corpus (`ace-video-corpus`) and production/control/evidence artifacts (`ace-video-kingdom`). The private history-backup repository remains unclassified pending tree/history inspection.
3. **State recovery is not source-code authority.** `ace-civilization-backup` is referenced by executable recovery code for explicit state restoration, but this does not make it a second runtime or an authority to mutate live state outside the recovery protocol.
4. **Credentials and agent continuity are separate security domains.** `mine-seed-credentials` and `claw-soul` must not be treated as ordinary optional code repositories. Their private content must not be copied into public maps, code, receipts or audit output.
5. **Optional clone does not equal runtime dependency.** The restore script's optional repository list, a path scan, or a README statement is not sufficient proof of live runtime consumption. Runtime import/read/write paths still require separate tracing.
6. **Inventory is now at least 23 repositories under `zhangapple21-web` in the installed GitHub inventory, plus the external `ACEE0011/coze-assets` reference in recovery code.** This is an installation-scoped inventory, not proof that no other private repositories exist under other owners or outside the current GitHub installation.
7. No private credential values were read. No sibling repository was modified, no runtime was started, no media provider was called, and no restore/synchronization operation was performed in this audit.

##### 9.15.6 Follow-up evidence required before PR-D

- Inspect `ace-video-history-backup` tree and commit ancestry to determine whether it is a full mirror, historical snapshot, or a differently scoped archive.
- Revalidate `ace-civilization-backup` current private HEAD and manifest against the historical restore receipt; resolve the empty-placeholder versus populated-state discrepancy.
- Trace whether the video production control plane emits any governed learning packet into ace_core, and whether any such packet is consumed by a real runtime caller rather than merely stored in `08_GOVERNANCE/video_learning_bridge/`.
- Trace actual media reads from `ace-video-assets` and the local/private corpus; distinguish manifest verification, public URL fetch, local path lookup and human-only restore.
- Verify `ACEE0011/coze-assets` access and lineage separately; do not assume it is in the same installed repository scope.
- Keep video production, core cognitive execution, private state restoration, creative corpus storage and credentials custody as separate authority rows in the final cross-repository matrix.


### 9.16 Skill generation is a separate, currently weaker admission surface

**Source:** `ace_daemon.py`, `core/task_roles.py::Archivist.archive_task`, `core/task.py::TaskPool.list_tasks`, `core/skill_generator.py`, `core/task_creator.py`, `core/outcome_receipt.py`, `core/experience_deposition.py`.

Observed call order in the daemon's approved-task archival lane:

1. `Archivist.archive_task(task)` moves the approved task to `archived` and persists the transition.
2. `OutcomeReceiptRecorder.stage(task)` is called. For a task without a pre-existing VERIFIED receipt, this creates `PENDING_EXTERNAL_VERIFICATION`; it does not independently verify the outcome.
3. The task is updated and passed to `ExperienceDeposition.deposit_from_task()`.
4. The same task is passed to `SkillGenerator.generate_skill_from_task()`.

The ExperienceDeposition path checks `verified_outcome_receipt.status == VERIFIED`, at least two independent evidence groups and at least two evidence references before allowing `axiom`/`constraint` records. Otherwise it downgrades them to `pattern`. That gate is not automatically inherited by SkillGenerator.

The inspected `generate_skill_from_task()` implementation:
- reads up to 100 archived tasks;
- selects similar tasks using tag overlap (at least two common tags, or same creator plus one common tag);
- creates a skill when the similar-task list has at least two entries;
- does not inspect `verified_outcome_receipt`, receipt-to-current-result binding, independent evidence groups, or counterexamples before writing the skill JSON and registering it in the skill manifest.

Because the daemon archives the current task before invoking this method, the current task can itself be one of the archived entries counted in the cluster. Therefore the threshold is not necessarily two *prior* verified examples; one other similar archived task may be enough. This is task recurrence, not proof of independently verified learning.

The generated skill template does set `validation_required: true` and `guardian_review: true`. This is a useful downstream safeguard, but it does not establish a receipt-based admission gate for creating/registering the skill template itself. `TaskCreator.create_tasks_from_candidates()` later calls `find_matching_skill()`, applies a matched template to new task parameters, and records skill usage. The skill store is therefore a real downstream consumer, not a documentation-only artifact.

**Finding:** SOURCE_VERIFIED_GAP. Repeated archived task similarity can currently cause a reusable skill template to be written without an explicit verified-outcome receipt requirement. This does not prove that every generated skill is wrong or that downstream validation is bypassed; it proves that skill-template admission is weaker than the existing long-term Experience admission contract.

**Safe next design boundary (not implemented here):**
- Keep generated material as a candidate until its source examples have current, task-bound VERIFIED receipts.
- Verify each receipt against its source task and current result; do not count duplicate references or repeated copies as independent evidence.
- Preserve source task IDs, result hashes/refs, verifier refs, evidence groups and counterexamples in the candidate provenance.
- Keep downstream Validator/Guardian review; receipt admission must not silently grant execution authority or bypass normal task validation.
- Add a second-similar-task behavior test before calling the capability learned. Skill generation, registration, matching and actual task improvement are separate states.

The bounded GitHub code search found the production method definition and daemon call site but did not surface a dedicated SkillGenerator test caller. Test coverage for the receipt-admission boundary is therefore **NOT_ESTABLISHED**, not claimed absent.

### 9.17 Knowledge-reuse gate: source wiring exists; current activation evidence does not

**Source:** `ace_config.json`, `core/knowledge_reuse.py::DEFAULTS`, `ace_daemon.py::_run_knowledge_reuse_stage`, `ops/build_knowledge_join_index.py`, `08_GOVERNANCE/evidence/knowledge_reuse_enablement_decision_20261018.json`.

- The daemon constructs one `KnowledgeReuseGate` using `runtime.knowledge_reuse` settings and calls its stage before Researcher work.
- The checked-in `ace_config.json` and `ace_config.example.json` do not contain a `runtime.knowledge_reuse` block. The code defaults remain `enabled=false`, `mode=dry-run`, and `index_max_age_days=7`. With the absent setting, the stage plans a DISABLED result and does not attach evidence.
- The join-index builder exists as an offline utility. Its own module contract says no production daemon path currently refreshes the index. The daemon source inspected here has no import or call to `build_knowledge_join_index.py`.
- `09_KNOWLEDGE/join_index.v1.json` was not present in the tracked `main` tree at this audit base. This does not prove that a machine-local ignored/runtime copy is absent; its live freshness and coverage remain UNVERIFIED.
- The 2026-10-18 governance decision explicitly withheld enablement because the index was stale/incomplete and the required independent labelled A/B query set had zero examples. No newer source evidence in this pass establishes that those gates have since been met.

**Disposition:** Keep KnowledgeReuseGate disabled. The existence of a daemon call site is not proof of effective reuse; the current checked-in configuration and code defaults do not enable attachment. Reassess only after a governed index refresh path, current coverage evidence, the required labelled A/B set, and an observed canary benefit receipt exist.


### 9.18 SemanticSeed, PersonaMatrixRouter and RuinSmelter: actual reachability is narrower than their names suggest

**Source:** `core/semantic_seed.py`, `core/free_zone_model_shift.py`, `core/free_zone_autonomy.py`, `ops/run_free_zone_model_research.py`, `core/persona_matrix_router.py`, `core/observation_to_task.py`, `core/ruin_smelter.py`, `core/task_roles.py`, `core/memory_index.py`, `ops/test_semantic_seed.py`.

#### SemanticSeed — real candidate intake, sandbox-bounded

- `normalize_semantic_seed()` validates a versioned seed, source snapshot SHA-256 and required semantic fields, then forcibly normalizes it to `PENDING`, `sandbox_report_only`, `independent_evidence_status=NOT_ASSESSED`, and no TaskPool authority, automatic model call, production integration or automatic promotion.
- Current consumers include FreeZone autonomy and FreeZone model-shift research. The daemon has dedicated FreeZone autonomy/model-shift stages; the model-shift path can call the existing MinerPool through `FreeZoneModelResearch`, but records the result and distillation inside `07_SANDBOX/free_research` with `production_integration=false`.
- `ops/test_semantic_seed.py` asserts the pending/no-authority contract and verifies the tested FreeZone seed path does not create a TaskPool or Experience store.
- This is a real, bounded candidate-ingestion and sandbox-research path. It is **not** yet a canonical production DIGEST_STATE pipeline, a verified Experience producer, or an automatic promotion path.

#### PersonaMatrixRouter — production metadata routing, not yet a complete persona execution fabric

- The daemon constructs `ObservationToTaskConverter` with the production TaskPool.
- Its `persona_hint_for()` calls `semantic_route()` first, falls back to keyword `route()`, and returns a persona/capability/method hint. Observation conversion writes `persona:<id>` and `capability:<id>` tags and stores the hint in task outputs.
- This proves that the R1 persona matrix influences task metadata on the observation-to-task path.
- The inspected path does not prove that each persona is a separately loaded resident with its own persistent identity, memory capsule, independent worker runtime or model route. `route_to_capability()` exists as a helper, but a bounded code search did not surface a production caller outside the router/test surface.
- Therefore the accurate current status is **PERSONA_HINT_CONNECTED**, not **PERSONA_RUNTIME_COMPLETE**. Do not equate a persona tag with a resident identity or an executed specialist.

#### RuinSmelter — active failure/rework mechanism, not the whole R1 digestion engine

- `Validator` calls `core.ruin_smelter.fuse(task)` when the unchanged-review threshold is reached, then records a compact `ruin_fuse` decision and state lineage in task outputs. The existing Validator/TaskPool path still owns the terminal disposition and state transition.
- `MemoryIndex` calls `should_retrieve()` to suppress expired temporary errors while preserving audit records. Its import/use is wrapped in a broad exception handler, so a failure to load this helper falls back to returning the entry rather than blocking retrieval.
- `memory_envelope_compat()` exists, but a bounded search did not surface a production consumer in this pass.
- The current `RuinSmelter` implementation classifies non-convergence, checks whether evidence/method/hypothesis materially changed, and returns circuit-break/research/arbitration/fix-path advice. It is a useful operational failure-return mechanism.
- It should **not** be treated as equivalent to the broader R1/ACE DIGEST_STATE process of absorbing external systems, slicing semantics, extracting invariants, preserving provenance, mounting reusable knowledge and proving second-task behavior. That broader mechanism is still a cross-component contract to be verified.

**Integration status summary:**

| Component | Proven current role | Not proven by this source pass |
|---|---|---|
| SemanticSeed | Versioned, provenance-bearing pending candidates consumed in FreeZone/sandbox research | Production DIGEST_STATE promotion or direct long-term learning |
| PersonaMatrixRouter | Semantic/keyword persona hint attached to observation-derived Task metadata | Independent resident identity, memory capsule or specialist model execution |
| RuinSmelter | Validator non-convergence classification and memory-retention helper | General-purpose external-knowledge digestion and reuse pipeline |

These distinctions should guide the next integration pass: connect existing assets through their current owners and evidence gates; do not create a second semantic seed store, persona registry, failure engine or digestion runtime.


### 9.19 Verified Outcome Receipt has a consumer-side gate, but no production issuance caller was found

**Source:** `core/outcome_receipt.py`, `ace_daemon.py`, `core/experience_deposition.py`, `core/policy_feedback.py`, `core/daily_growth.py`, `ops/test_outcome_receipt.py`; comparison candidate `integrate/continuity-persona-20261223` (PR #26).

Observed facts on `main`:

- `AceDaemon` constructs one `OutcomeReceiptRecorder`.
- In the archive lane, the daemon calls `stage(task)`; this creates `PENDING_EXTERNAL_VERIFICATION` unless an already VERIFIED receipt is present. The daemon then persists the task and continues to ExperienceDeposition and SkillGenerator.
- `OutcomeReceiptRecorder.verify()` is a callable primitive that accepts caller-supplied `result_ref`, `verification_ref`, `evidence_refs`, `independent_evidence_groups`, and `verifier`. Its checks validate required fields/counts; they do not authenticate the verifier or establish that the cited sources are genuinely independent.
- A bounded repository code search found no production call to `outcome_receipt_recorder.verify()` or `OutcomeReceiptRecorder.verify()`. The daemon caller is the staging path; the visible verification calls are test fixtures. `PolicyFeedback` and `DailyGrowth` read/consume verified receipts rather than creating them.
- `ExperienceDeposition` has a consumer-side check for VERIFIED status, at least two evidence groups and at least two references before long-term `axiom`/`constraint` admission. This protects the store from unverified records, but it does not create the missing independent verification event.

PR #26 adds stronger current-result binding through `OutcomeReceiptRecorder.current_verified_receipt(task)` and checks the receipt's task ID and result SHA-256 before treating an automatic result as verified. This is a meaningful integrity improvement in that candidate branch. However, its daemon archival path still calls `stage(task)`; the inspected PR #26 daemon does not add a production caller for `verify()`. The stronger receipt validator therefore does not, by itself, supply the external verifier.

**Disposition:** The receipt contract and downstream admission gate exist; the trusted verifier/receipt-issuance path remains **EXTERNAL_DEPENDENCY / NOT_WIRED_IN_REPOSITORY**. Do not describe the current daemon as autonomously independently verifying archived outcomes. Do not let the same task producer self-certify its own independence merely by filling in a count.

**Next audit question:** Identify the already-authorized independent verification actor/interface, its evidence custody, and how it binds a result snapshot to the task. If no such actor/interface exists, this is a governance and runtime integration decision—not permission to invent a second Guardian, Validator, verifier service, or promotion pipeline.


### 9.20 SkillGenerator has two production writers and one ungated reuse reader

**Source:** `core/skill_generator.py`, `ace_daemon.py`, `core/task_creator.py`, `ops/test_knowledge_writers_are_named.py`, tracked `main` tree.

The previous section traced only the task-archive entry point. A second production entry point exists:

1. **Archive lifecycle:** after `Archivist.archive_task()`, `OutcomeReceiptRecorder.stage()` and ExperienceDeposition, the daemon calls `SkillGenerator.generate_skill_from_task(task)`. This path queries up to 100 archived tasks and creates a skill when at least two tag/creator-similar tasks are found. The just-archived current task can be one of the two.
2. **Skill-registration cycle stage:** `AceDaemon` separately loads up to 100 archived tasks and calls `SkillGenerator.analyze_archived_tasks(archived_tasks)`. That method clusters tasks by tag patterns, and every cluster with `task_count >= 2` can be written to `SKILL-*.json` and registered in `manifest.json`. It has no Outcome Receipt admission check either.

The downstream reader is also ungated at the skill-provenance boundary:

- `TaskCreator.create_tasks_from_candidates()` calls `find_matching_skill()`, applies the matched template to task parameters, marks the task `skill_based`, and records usage.
- `find_matching_skill()` scans manifest entries and scores tag/title/creator overlap. It does not require source-task IDs to resolve, current result-bound VERIFIED receipts, an admission state, or a successful second-task behavior receipt.
- The generated template's `validation_required=true` and `guardian_review=true` fields are descriptive configuration. The matching reader does not inspect them as an admission check. The new task still enters the ordinary TaskPool lifecycle; this audit does **not** claim the template bypasses Validator.

The existing `ops/test_knowledge_writers_are_named.py` tests that `analyze_archived_tasks()` writes a `depositing_lane` field. Its fixture tasks do not carry verified receipts, so the test proves writer attribution, not evidence-qualified skill admission. No dedicated SkillGenerator admission/reuse test was found in the bounded default-branch search.

The tracked `main` tree contains no `09_KNOWLEDGE/skills/` artifacts. The actual runtime skills directory is supplied from `self.base_dir`; its contents, manifest, age and active usage are therefore **UNVERIFIED** from repository evidence. Do not infer that all existing runtime skills are bad, or silently delete/quarantine them based on this source-only audit.

**Finding:** SOURCE_VERIFIED_GAP across both production writers and the reuse reader. The risk is broader than the archive hook: both skill-generation entry points can create reusable templates from recurrence alone, and the reader has no provenance/admission filter for old or newly generated entries.

**Safe repair boundary (not implemented in this audit PR):**

- Reuse the existing Outcome Receipt contract and, where the integration base is PR #26, its result-bound `current_verified_receipt(task)`; do not invent another receipt schema or verifier.
- Require at least two distinct source tasks with current, task-bound VERIFIED receipts before a template can become an evidence-qualified candidate. Do not count the task currently being archived as a second prior example; do not count duplicate task IDs, duplicate refs, or copied/reposted sources as independent evidence.
- Preserve source task IDs, receipt IDs, result hashes, evidence groups, counterexamples and the skill-template hash in provenance.
- Keep template extraction separate from learning/promotion. A candidate template may be evaluated in a bounded shadow/canary lane; only a later similar task with a measured, independently verified behavior improvement can establish learned/active status.
- Make `find_matching_skill()` check the explicit admission/activation state and provenance before reuse. Legacy artifacts with no such proof should remain untouched and be treated as UNVERIFIED until individually reviewed; no blanket destructive migration.
- Preserve ordinary Validator/Guardian review on every task created from a skill. A skill's admission does not grant execution authority.

#### Clarification to §9.19: tested closure versus live verifier

`SOURCE_OF_TRUTH.md` records a historical non-mock TaskPool/Validator/Guardian/Archivist/ExperienceDeposition closure in which an unverified proposal was downgraded and a later receipt-qualified proposal reached a long-term tier. This confirms that the existing write-side gate has been exercised end-to-end. The repository tests also call `OutcomeReceiptRecorder.verify()` directly with fixture proof. Neither fact identifies a continuously running production caller that obtains and independently validates those sources before calling `verify()`. The external reviewer explicitly writes sandbox-only candidate reviews and does not mutate TaskPool. A manual or external verifier outside this repository may exist, but its identity, authorization, evidence custody and production connection remain **UNVERIFIED**.


### 9.21 Production SkillGenerator call-site inventory and runtime artifact visibility

A second call-site pass confirms the two writer paths are both wired from `AceDaemon`:

- The normal lifecycle invokes `generate_skill_from_task(task)` after the task is archived and the pending receipt is staged.
- The separate `skill_registration` cycle stage invokes `analyze_archived_tasks()` over up to 100 archived tasks whenever the cycle is not dry-run.
- `SkillGenerator` is constructed with the daemon's real `TaskPool` and injected into `TaskCreator`; the match/read path is therefore part of the normal runtime, not an isolated utility.

The existing skill-writer attribution test deliberately constructs two unreceipted archived tasks and asserts that a skill file is produced with `depositing_lane=skill-generator`. This is currently a provenance-attribution test only. It does not assert that unverified examples are admitted correctly; it exposes the absence of a skill-admission assertion.

The `09_KNOWLEDGE/skills` directory is not tracked in the current Git tree. Its runtime manifest and skill artifacts must be inspected on the actual host before any legacy skill can be classified as active, stale, verified or safe to retire. This audit therefore records the runtime inventory as **BLOCKED / UNVERIFIED**, not empty.

**Required acceptance tests for a future bounded repair:**

1. Two unverified archived tasks do not create a reusable skill through either writer path.
2. One verified + one unverified task does not meet the two-source admission threshold.
3. Two distinct task IDs with current result-bound VERIFIED receipts can create only a candidate, with both receipts and result hashes preserved.
4. The task currently being archived cannot count as a prior independent example.
5. Duplicate source refs, duplicate task IDs, copied reposts and one source split into multiple URLs do not inflate independent evidence.
6. A candidate cannot be returned by `find_matching_skill()` until its activation/behavior receipt is satisfied.
7. A legacy manifest entry without provenance is not silently activated; its file remains unchanged and is reported as legacy/unverified.
8. Every task created from a skill still passes the ordinary TaskPool → Validator → Guardian lifecycle.
9. A second similar task must show a measurable improvement against a declared baseline and an independently checked outcome before the capability is called learned.

No production code, runtime skill artifact or manifest was changed by this audit.


### 9.22 Skill use is counted, but outcome improvement is not fed back

**Source:** `core/skill_generator.py::record_usage`, `core/task_creator.py::create_tasks_from_candidates`, bounded default-branch search for `used_skill` and `skill_based`.

The current consumption path records only:

- `used_skill` and `skill_type` in the newly created task's outputs;
- a `skill_based` tag;
- `usage_count` and `last_used_at` in the skill artifact and manifest.

A bounded repository search found no production consumer of `used_skill` that later joins the task's verified result, compares it with a no-skill baseline, or writes an outcome/behavior-improvement receipt back to the skill. `record_usage()` is a usage counter, not an outcome evaluator.

This means current evidence can establish **template generated → template matched → template applied → task created**. It cannot establish **template improved task performance**, and certainly cannot establish the DIGEST_STATE second-similar-task behavior-change condition.

**Disposition:** Skill usage telemetry exists; verified skill efficacy feedback is **NOT ESTABLISHED**. Any future activation/promotion design must add the measurement and return path to the existing skill record/manifest or its existing canonical learning substrate, not count uses as learning.


### 9.23 Guardian writes principle-labelled Lexicon concepts before the Outcome Receipt stage

**Source:** `ace_daemon.py`, `core/task_roles.py::Guardian.judge`, `core/delivery_protocols.py::protocol_errors`, `core/lexicon.py::Lexicon.add_concept`, `core/base_worker.py`, `core/memory_index.py`, `SOURCE_OF_TRUTH.md`.

The daemon's current lifecycle order is:

1. Validator processes approved work.
2. Guardian reviews approved tasks with no prior `guardian_decision`.
3. Guardian may set `verdict=axiom` when `len(task.evidence) >= 5` and there are no recorded counterexamples; or `verdict=constraint` for high/critical tasks with at least three evidence entries and no recorded counterexamples.
4. After protocol checks, a promoted decision directly calls `Lexicon.add_concept()` with category `核心原则` or `治理原则`, source `guardian:<task_id>`, importance 80/65 and a definition prefixed `[Guardian-axiom]` / `[Guardian-constraint]`.
5. Only in the later archival block does the daemon call `OutcomeReceiptRecorder.stage(task)`, which normally creates `PENDING_EXTERNAL_VERIFICATION`, then calls ExperienceDeposition.

The current `protocol_errors()` checks protocol packet validity, evidence packet completeness and responsibility packet validity. It does not require a current VERIFIED Outcome Receipt. Therefore the Guardian-to-Lexicon write can occur before the later receipt staging and without the ExperienceDeposition write-side downgrade.

`Lexicon.add_concept()` is append-only and persists immediately. Its record schema contains name, definition, category, related terms, examples, source, first-seen time and importance; it has no epistemic status, receipt binding, candidate/verified lifecycle or update path. A same-name concept returns `False` instead of being replaced. The Lexicon is subsequently read by BaseWorker, TaskRoles and MemoryIndex, so these principle-labelled entries are semantically visible to later work.

**Boundary:** This is not the same storage operation as writing an `axiom/` or `constraint/` Experience record, and this audit does not claim that every Lexicon concept is a factual assertion. The issue is narrower and source-verifiable: a Guardian proposal labelled as a core/governance principle can enter the shared semantic vocabulary before the receipt-backed Experience gate has established it as a verified long-term rule. The vocabulary record itself cannot tell downstream readers that it was only a proposal.

This conflicts with the stated `SOURCE_OF_TRUTH.md` rule that `Guardian.judge()` is a proposal and the write point is the receipt-backed gate, unless Lexicon principle entries are explicitly defined as non-authoritative candidates. No such epistemic distinction exists in the current Lexicon schema.

**Other Lexicon writers are not automatically equivalent to this risk:** ConceptMiner extracts recurring terms, DiskScanner extracts structural JSON keys, and the legacy WebScout is behind a separate explicit opt-in. Those paths still need provenance/quality review, but term discovery is not itself the same as promoting a long-term rule. Guardian's `核心原则` / `治理原则` write is the immediate authority-boundary concern.

**Safe repair boundary (not implemented here):**

- Decide whether Lexicon is strictly a semantic vocabulary or is also allowed to hold authoritative principles. Do not let category names silently imply epistemic status.
- If it is vocabulary-only, Guardian should not write an axiom/constraint proposal as an ordinary canonical concept before the existing receipt-backed admission succeeds; preserve it as a task-linked candidate using an existing candidate substrate.
- If principle candidates must be visible to routing, make their candidate/unverified status and source task explicit to every reader; do not make them indistinguishable from settled principles.
- After independent verification, reuse the existing Experience/receipt path and then project an approved semantic concept through one governed writer. Avoid adding a second receipt system or a parallel Lexicon.
- Add a regression test proving that a Guardian axiom/constraint proposal without a current VERIFIED receipt cannot become an authoritative Lexicon principle, while ordinary term extraction and structural vocabulary discovery remain functional.

**Disposition:** SOURCE_VERIFIED_SEMANTIC_WRITE_GAP. Main remains unchanged; no Lexicon or runtime artifact was modified by this audit.


## 9.24 Legacy KnowledgeRevision — dormant direct mutation of a noncanonical experience file

**Sources:** `core/governance/knowledge_revision.py`, `core/governance/__init__.py`, `core/experience_deposition.py`.

A bounded follow-up found a second dormant knowledge mutation implementation adjacent to the Lexicon/Mengpo boundary:

- `KnowledgeRevision` is exported from `core.governance`, but bounded repository search found no constructor call or `check_and_revise()` production call site. Exportability is not runtime reachability.
- Its `check_and_revise(today_discoveries)` accepts caller-supplied discovery dictionaries, fuzzy-matches them against legacy `experiences.json` and `evolution.json`, and may directly rewrite matched records.
- Matching is based on title containment, token-set overlap greater than 0.3, or a simple positive/negative keyword conflict heuristic; at most five affected records are selected per discovery.
- For an `update`, it appends the new conclusion, adds a reference, updates the timestamp, and may raise confidence to the discovery's confidence. For `supersede`, it sets status to `SUPERSEDED`.
- The executor writes `09_KNOWLEDGE/experiences.json` or `09_KNOWLEDGE/evolution.json` directly with mode `w`. It does not write Lexicon despite retaining a Lexicon path for count statistics.
- It does not inspect Outcome Receipt, verifier identity, independent evidence groups, or the canonical ExperienceDeposition verification contract before rewriting.
- Current `ExperienceDeposition` instead persists typed records under `09_KNOWLEDGE/<type>/EXP-*.json` and maintains `09_KNOWLEDGE/index.json`; its long-term `axiom/constraint` promotion is tied to the verified receipt contract. `KnowledgeRevision` does not operate on that canonical index-and-record path.

**Disposition:** `DORMANT_LEGACY_EXPERIENCE_MUTATOR / NONCANONICAL_STORE / NO_PRODUCTION_CALL_SITE`.

This is not evidence that canonical Experience records are currently being revised without receipts. It is evidence that a dormant legacy module still contains a direct writer against a legacy aggregate file and could create divergence if revived without reconciliation.

**Repair boundary (not implemented):**
1. Keep it unwired until its intended role and legacy-store status are decided.
2. Do not point it at canonical ExperienceDeposition records without a governed revision protocol.
3. If revived, require source-task/result-bound verified receipts, preserve before/after payloads and provenance, and use an explicit revision transaction rather than fuzzy matching plus direct overwrite.
4. Add a test proving the current daemon does not invoke it and that canonical Experience records remain untouched by legacy revision code.

**Evidence limits:** source-level only. No live `experiences.json`, `evolution.json`, canonical Experience record, or daemon process was inspected or modified.
