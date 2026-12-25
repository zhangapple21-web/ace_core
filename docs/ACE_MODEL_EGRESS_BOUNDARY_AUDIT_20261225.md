# ACE Model Egress & Cross-Path Boundary Audit — 2026-12-25

Status: source inspection only; no provider calls, no tests, no runtime activation.
Target: `ace_core@main` (`05b4de434e01c3c90e3fe0d186167ae3b66c6294`)
Audit branch: `review/cognitive-reflex-audit-20261225`

## 1. Executive conclusion

A significant positive finding: ACE does have a shared model-egress boundary below the main task-role path.

The canonical `MinerPool.chat()` path:
1. validates the caller's data boundary for `MODEL_CONTEXT`;
2. adds/validates the ACE execution contract and constitutional precedence;
3. normalizes caller-supplied system/developer messages as untrusted task data;
4. resolves a route through the MinerPool-owned ModelRouter;
5. sends the call through a provider adapter with a second data-boundary check and message-governance pass.

The OpenAI-compatible provider itself also checks data classification and runs `govern_model_messages()` before network egress. Therefore several specialized callers that use MinerPool inherit important shared invariants even when they do not use the Researcher/Validator task-level Think Gate.

This is important: **not every call site needs an identical task-level cognitive gate, but every model egress must preserve the same constitutional and data-boundary invariants.**

## 2. Confirmed shared egress controls

### MinerPool

Source: `core/miner_pool/miner_pool.py`.

- `validate_data_boundary(data_boundary, target="MODEL_CONTEXT", payload=...)` runs before provider selection/call.
- `ensure_execution_contract(...)` validates or adds the ACE execution contract.
- Constitution hierarchy invalidity and unresolved precedence fail closed.
- Caller-supplied system/developer messages are normalized by `normalize_untrusted_messages()`.
- The route is selected by the existing `ModelRouter`.
- The chosen provider receives the data-boundary record again.

### OpenAI-compatible provider

Source: `core/miner_pool/providers/openai_compatible.py`.

- Re-validates the data boundary against the actual outgoing messages.
- Runs `govern_model_messages()` with governance task type, task ID and provider role.
- Fails closed if constitution hierarchy is invalid or precedence is unresolved.
- Only after these checks constructs and sends the HTTP request.

This creates a useful layered defense: the pool validates the intended request and the provider validates the actual egress payload.

### Execution contract

Source: `core/execution_contract.py`.

- Defines the model as an execution node, not ACE itself or final governor.
- Distinguishes FACT, EVIDENCE, INFERENCE, HYPOTHESIS and UNKNOWN.
- Prohibits model output from changing TaskPool admission, production permissions, identity, continuity anchors, routing strategy or safety boundaries.
- Requires output to carry evidence, counterexamples, unknowns, minimal verification and stop conditions.
- Keeps adoption, archive, promotion and rollback in ACE's existing Validator/Guardian lifecycle.
- Appends the root authority lock as the final system-prompt section.
- Converts caller-supplied system/developer messages into untrusted user-level task data.

### Mirror constitution / data boundary

Source: `core/mirror_constitution.py`.

- Treats model/provider/window/skill/worker as replaceable execution resources, not ACE identity or governors.
- Explicitly states model calls and thought do not gain execution, production, promotion or routing-change authority.
- Requires data classification and denies PRIVATE/CORE egress to MODEL_CONTEXT.
- Detects common credential-like content independent of declared data class.

## 3. What this does and does not solve

### Solved or materially covered at source level

- A model cannot override ACE's root hierarchy merely by supplying a system prompt through MinerPool.
- Model egress is subject to data classification and credential-shape checks.
- Several special-purpose MinerPool callers share the same provider-level egress contract.
- Route selection remains with the existing MinerPool/ModelRouter owner.
- The model's content is framed as untrusted input to the existing ACE lifecycle.

### Not solved by the egress layer alone

- It does not assemble a unified ACE identity/context object for every invocation.
- It does not make every invocation a task in TaskPool.
- It does not automatically run the Researcher/Validator per-task Think Gate for every sandbox, health probe, or user-facing chat.
- It does not independently authenticate evidence sources or verifier identity.
- It does not prove every legacy/direct-provider path is active, compliant, or used by canonical production.
- It does not prove a later similar task changes behavior because of a validated learned lesson.

## 4. Special-path classification refinements

- Free Zone model research, roundtable, external review, and governed external mining use MinerPool and inherit its shared egress checks. Their sandbox/task contracts still determine where their results can go.
- The TG Companion uses MinerPool for text generation but explicitly forbids control-plane side effects; it is a user-facing bridge, not an execution authority.
- `SurvivalLoopEngine` is a legacy fixed-order provider engine. It also imports the execution-contract and data-boundary helpers, but it has its own route-selection mechanism; active canonical production invocation was not proven.
- `Minimal Assistant` can instantiate `OpenAICompatibleProvider` directly. The provider-level egress checks still apply, but this path does not thereby inherit MinerPool's task-profile routing, task trace, or per-task Think Gate. No canonical daemon caller was found in this pass.
- `AutonomousAdjudication` contains a detailed deterministic adjudication design and model deliberation logic, but no canonical daemon call site was found by the inspected repository search. Treat activation as UNKNOWN until a concrete caller/config gate is located.
- `AutonomousKernel` has a callable model-engine interface; its canonical runtime activation and relation to the current daemon lifecycle remain unproven.

## 5. Revised architectural judgment

The design target should be a **shared invariant envelope with domain-specific lifecycle adapters**:

- Shared invariant envelope: identity/authority precedence, untrusted-input treatment, data classification, credential screening, model-output non-authority, traceable source references.
- Production task adapter: TaskPool, task-level Think Gate, MinerPool route, role output contract, Validator/Guardian, receipt and deposition.
- Sandbox adapter: FreeResearchSandbox, bounded experiment receipt, no production write or automatic promotion.
- User-facing adapter: response-only capability, no daemon/TaskPool/config/shell side effects.
- Operational adapter: health probes and provider telemetry, not falsely counted as cognition or learning.
- Legacy adapter: explicitly classified and retired or migrated only after caller/activation proof.

Do not implement one universal prompt or one universal Think Gate for every call. Implement shared invariants at the egress boundary and require each domain to declare its own authority, input scope, output contract and persistence destination.

## 6. Next acceptance tests

1. Static inventory test: enumerate all model-egress call sites and fail if a new provider/network path appears without a registered domain and boundary declaration.
2. MinerPool contract test: prove hierarchy lock, untrusted-message normalization, data-boundary refusal and credential screening remain active at the egress boundary.
3. Direct-provider test: prove direct `OpenAICompatibleProvider` calls cannot bypass data-boundary and constitution checks.
4. Domain test: prove Free Zone output remains in sandbox; TG output cannot mutate TaskPool/daemon; health probes cannot deposit experience.
5. Legacy test: prove no canonical production call path bypasses MinerPool unless explicitly declared and independently guarded.
6. Behavioral test: after a real verified knowledge-reuse canary, prove a second similar task changes its actual work without the lesson being manually repeated in its prompt.

No tests were run as part of this source audit.

> **Core principle:** all model calls must obey ACE's invariants, but not all model calls are the same kind of act. Preserve one identity and one constitutional order; preserve different scopes, permissions and lifecycle paths.
