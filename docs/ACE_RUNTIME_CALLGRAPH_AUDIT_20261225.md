# ACE Runtime Call-Graph & Reflex Coverage Audit — 2026-12-25

Status: SOURCE-BASED REVIEW; no daemon started; no tests executed in this audit.
Target: `ace_core@main` (`05b4de434e01c3c90e3fe0d186167ae3b66c6294`)
Audit branch: `review/cognitive-reflex-audit-20261225`
Companion: `docs/ACE_COGNITIVE_REFLEX_AUDIT_20261225.md`

## 1. Executive conclusion

ACE has several real reflex-like mechanisms, and some are connected to the daemon's task lifecycle. However, there is not yet one unified, model-independent cognitive substrate controlling every model invocation and action boundary.

The most accurate status is:

- **Constitutional identity / authority:** structurally defined and guarded by existing L0–L6 contracts; not delegated to providers.
- **Task-bound thinking gate:** wired in the model-execution path for eligible Researcher/Validator work.
- **Daemon-cycle thinking record:** separately evaluated and persisted after the continuation gate.
- **Model routing:** one MinerPool-owned ModelRouter is reused by discovery and execution, with task profiles, capabilities, provider availability/health and bounded execution context.
- **Memory:** one production MemoryGateway facade over MemoryIndex; audited shared-consumer wiring exists.
- **Experience deposition:** connected after archive; epistemic downgrade/verification receipt gates exist.
- **Knowledge reuse:** connected before research, but disabled by default and dry-run by default; no claim of active global learned reflex.
- **Worker return:** bounded capsule uses existing TaskPool/execution-discipline state and fenced claim data; it is not a scheduler or OS sandbox.
- **Cross-entrypoint coverage:** not proven complete. Free Zone and other special model-call paths need their own mapping against the same identity/data/authority contracts.

Thus ACE is more than a prompt wrapper, but less than a fully unified cognitive substrate. It has a set of working, governed reflex components with incomplete global composition and uneven activation.

## 2. Call graph: main task lifecycle

Observed source path in `ace_daemon.py`:

```text
daemon cycle
  ├─ continuation boundary (_check_continue_gate)
  ├─ daemon cognitive record (_check_cognitive_think)
  ├─ Observer / Discovery → TaskPool
  ├─ Researcher.pick_up_task → TaskPool.claim_task
  ├─ _run_knowledge_reuse_stage(task)       [currently disabled/dry-run by default]
  ├─ Researcher.research_task(task)
  │    └─ _record_model_execution(...)
  │         ├─ task profile / local-only checks
  │         ├─ evaluate_cognitive_think_gate(prior task traces)
  │         ├─ MinerPool / router → provider chat
  │         ├─ quality gate + output contract gate
  │         └─ model_execution trace persisted on task
  ├─ Validator.validate_task(task)
  ├─ Guardian.judge(task)
  ├─ Archivist.archive_task(task)
  ├─ OutcomeReceiptRecorder.stage(task)      [PENDING unless separately verified]
  ├─ ExperienceDeposition.deposit_from_task(...)
  └─ LearningReturnBridge.materialize(...)
```

The source order matters: knowledge reuse is called before research; validation and Guardian judgment precede archive; outcome receipt staging and experience deposition happen after archive. A model response is therefore not itself the long-term knowledge promotion event.

## 3. Coverage matrix

| Concern | Actual owner / call site | Mainline evidence | Status / limitation |
|---|---|---|---|
| Root authority | L0–L6 constitution hierarchy + AGENTS | `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, `core/constitution_hierarchy.py`, `AGENTS.md` | Existing normative hierarchy; preserve, do not create parallel authority levels. |
| Daemon continuation | `_check_continue_gate` → `evaluate_daemon_boundary` | `ace_daemon.py`, `core/runtime_continue_gate.py` | Runs at daemon boundaries; this is a continuation/handoff gate, not semantic cognition. |
| Daemon cognitive record | `_check_cognitive_think` → `evaluate_daemon_cognitive_think` | `ace_daemon.py`, `core/runtime_cognitive_think.py` | Persists a cycle-scoped decision. It reads `cognitive_*` fields from daemon state/config; it does not itself assemble the active task's full semantic context or call a model. |
| Per-task think gate | `_record_model_execution` → `evaluate_cognitive_think_gate` | `core/task_roles.py`, `core/cognitive_think_gate.py` | Actual gate before the model call for eligible model-backed task roles. Uses prior task traces and task execution envelope. It is separate from the daemon-cycle snapshot. |
| Model route | `MinerPool.router` / `ModelRouter.resolve_route` | `core/miner_pool/miner_pool.py`, `core/miner_pool/model_router.py`, `core/task_roles.py` | Existing single routing authority shared with discovery. Routes task/capability to available providers under profiles/health/constraints; not evidence of the proposed five top-level ACE route classes. |
| Model output admissibility | role output contract + quality gate + data boundary | `core/task_roles.py`, execution contract modules | Checks structure/role/profile/data egress. Does not independently establish truth of the content. |
| Model trace | `task.outputs.model_execution` | `core/task_roles.py` | Records provider/model, route, attempts, usage, latency, response hash, quality/output gates and feedback. Trace completeness is not independent verification. |
| Production memory | `AceDaemon.memory_gateway = MemoryGateway(MemoryIndex(...))` | `ace_daemon.py`, `core/memory_gateway.py`, `ops/run_memory_gateway_caller_audit.py` | One facade/backend, consumers share the same object in a bounded local audit. MemoryKernel remains staged, not a second production store. |
| Knowledge reuse | `_run_knowledge_reuse_stage` → `KnowledgeReuseGate.plan/attach` | `ace_daemon.py`, `core/knowledge_reuse.py`, `SOURCE_OF_TRUTH.md` | Wired before research but defaults are `enabled=false`, `mode=dry-run`; no default active injection. Canary/full requires explicit progression. |
| Experience deposit | `_deposit_archived_experience` → `ExperienceDeposition.deposit_from_task` | `ace_daemon.py`, `core/experience_deposition.py` | Connected after archive; long-term `axiom/constraint` downgrade unless a VERIFIED outcome receipt meets thresholds. |
| Outcome verification | `OutcomeReceiptRecorder.stage/verify` | `core/outcome_receipt.py` | Stage is pending. `verify()` requires result/verification refs, at least two evidence refs and groups, and verifier string; code validates supplied fields but does not authenticate evidence sources or verifier identity. VERIFIED is therefore a structural receipt status, not cryptographic source authentication. |
| Worker return | `render_task_capsule` / `submit_task_capsule_result` via existing TaskPool | `core/worker_capsule.py`, `core/task.py` | Bounded projection/return with claim/fencing data; not a scheduler, reviewer, validator, or OS-level sandbox. Does not authorize external side effects. |
| Free Zone | dedicated daemon shifts / roundtable / reflection relay | `ace_daemon.py`, `core/free_zone_*` | Explicitly sandbox-scoped and non-promotional by contract. Must not be described as production global TensorContext or production-wide cognition. |

## 4. Findings that change the design decision

### F1. There are two cognitive-think paths, not one shared cognitive state

The daemon invokes `_check_cognitive_think` after its continuation boundary and writes `runtime/cognitive_think_runtime_state.json`. Separately, `core/task_roles.py::_record_model_execution` evaluates the same gate immediately before eligible model calls using that task's prior model traces and execution envelope.

These are complementary, but not yet one shared context/decision graph. The daemon-level record reads daemon `cognitive_*` state fields; the per-task gate reads task-level history. The next design step should specify whether these are intentionally two scopes (cycle cognition vs task cognition) and define their relationship, rather than flattening them into a single global "think state".

### F2. The think gate is an executable policy guard, not the cognitive substrate itself

The gate can bound thinking, require sediment for future-behavior-changing judgments, and keep thinking from granting execution. It does not provide concept resolution, relation assembly, global memory retrieval, route selection, or semantic truth arbitration by itself.

Do not rename the gate as a complete cognition engine.

### F3. The most important "reflex activation" is currently not on by default

KnowledgeReuseGate is wired before research, but its defaults are explicitly `enabled=false` and `mode=dry-run`. Historical governance evidence records that the effective runtime setting was disabled and the stage returned DISABLED/NO_RUN. Therefore ACE has a reuse mechanism and call site, but cannot be said to automatically use archived experience in ordinary task execution unless a valid canary/full configuration is actually present and verified.

This is a major distinction between **mechanism exists** and **reflex is active**.

### F4. Model routing already has a single control-plane owner

AceDaemon reuses `MinerPool.router` as `self.model_router` for discovery, while task execution flows through MinerPool's own router. The routing system has task profiles, capability mapping, provider availability, watchdog health, complexity and bounded execution context. Do not add a second route registry or replace this with the proposed five route categories without proving a missing decision class.

The five candidate categories may be useful as a higher-level intent taxonomy, but they must not be confused with the existing task→capability→provider route.

### F5. The knowledge promotion chain is stronger than a simple "model learned it" story

The archive path stages an outcome receipt, then deposits experience. The deposition code maps experience types to epistemic status and downgrades unverified long-term proposals. A verified receipt requires multiple independent evidence groups/refs.

However, `OutcomeReceiptRecorder.verify()` trusts the caller-supplied verifier label, references, and evidence-group count; it checks presence/count, not provenance authenticity. This does not invalidate its value as a workflow contract, but the audit must not overstate it as cryptographic or independently authenticated verification.

### F6. Model invocation coverage is not yet exhaustive

The primary Researcher/Validator task path is visible in `_record_model_execution`. The daemon also has dedicated Free Zone model paths (model shift, roundtable, external review, etc.) and may have other specialized provider adapters. The current audit has not proven every such path shares the exact same identity, data-boundary, think-gate, and execution authorization checks.

This remains **UNKNOWN / requires exhaustive call-site enumeration**, not an assertion that those paths are unguarded.

### F7. Worker Capsule is a transport/contract boundary, not a sandbox

The capsule projects bounded task state and returns worker output through TaskPool. It does not isolate the worker process or filesystem at OS level. It explicitly forbids unauthorized external side effects and delegates verification to the existing Validator/Guardian path.

Do not conflate portable worker handoff with sandbox enforcement.

## 5. What ACE can accurately claim today

- It has model-independent constitutional and authority contracts.
- It has a daemon-cycle cognitive decision record and a per-task model-call think gate.
- It has a unified task→capability→provider routing owner.
- It has a single production memory facade over MemoryIndex.
- It has governed experience deposition and an explicit verification/promotion boundary.
- It has a bounded knowledge-reuse mechanism, but the default configuration is disabled/dry-run.
- It has bounded Worker Capsule return through TaskPool with fencing data.

It cannot yet claim, based on this source audit alone:

- A globally unified cognitive substrate that every model/tool/action path consumes.
- A production-wide TensorContext or global relation tensor.
- Always-on automatic experience reuse.
- Cryptographically authenticated independent evidence merely because a receipt status is VERIFIED.
- Complete model invocation coverage across every special runtime path.
- A validated second-task behavioral change from a learned reflex.
- OS-level sandboxing or rollback of arbitrary external side effects.

## 6. Next implementation order (no implementation authorized by this audit)

1. **Call-site inventory:** enumerate all model/provider invocation sites in `core/`, `ace_daemon.py`, and specialized domains; classify each as production task path, sandbox path, health probe, or tooling.
2. **Contract coverage table:** for each call site, map identity, data boundary, authority, think gate, task/lease, output contract, receipt and persistence.
3. **Two-scope cognitive contract:** explicitly define daemon-cycle cognition vs task-call cognition; decide which state is shared and which is task-local.
4. **Lexicon/semantic map:** inspect Lexicon schema and callers; map concepts, aliases, typed relations, evidence references, and versioning without making Lexicon a second memory/authority store.
5. **Knowledge-reuse canary acceptance:** only if the user authorizes activation, run the existing dry-run → canary path with one nominated task and a real traceable artifact; do not turn on full mode by default.
6. **Second-use test:** establish baseline and prove a later similar task changes behavior because of a validated prior lesson, without manually restating the lesson in the prompt.
7. **Only then PR-A schema freeze:** reuse existing contracts and add only demonstrated missing fields.

## 7. Source pointers

- `ace_daemon.py`: daemon cycle, continuation and cognitive boundary, Researcher→Validator→Guardian→Archivist sequence, knowledge reuse, archive receipt, experience deposition.
- `core/runtime_cognitive_think.py`: daemon-cycle cognitive record adapter.
- `core/cognitive_think_gate.py`: deterministic thinking/execution policy.
- `core/task_roles.py`: per-task model execution, think gate, routing context, quality and output contract gates.
- `core/miner_pool/model_router.py` and `core/miner_pool/miner_pool.py`: shared route owner and provider execution.
- `core/knowledge_reuse.py`: disabled/dry-run by default governed reuse.
- `core/outcome_receipt.py` and `core/experience_deposition.py`: outcome receipt and epistemic promotion.
- `core/memory_gateway.py`, `core/memory_index.py`, `ops/run_memory_gateway_caller_audit.py`: single memory facade and caller audit.
- `core/worker_capsule.py`, `core/task.py`: bounded worker return through TaskPool.

> **Final judgment:** ACE has the beginnings of an autonomous reflex architecture in actual code. The next step is not a new agent or a new vocabulary database. It is a complete coverage map and the careful activation/verification of the existing reflex paths, with ACE's identity and authority kept independent of every model that enters the ecology.
