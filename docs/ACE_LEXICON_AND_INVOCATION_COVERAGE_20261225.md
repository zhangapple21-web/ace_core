# ACE Lexicon & Model-Invocation Coverage Inventory — 2026-12-25

Status: source inventory, not runtime telemetry. No provider calls made; no tests executed.
Target: `ace_core@main` (`05b4de434e01c3c90e3fe0d186167ae3b66c6294`)
Audit branch: `review/cognitive-reflex-audit-20261225`

## 1. Executive finding

Two design conclusions follow from the source inventory:

1. The current Lexicon is a useful ACE-native concept catalogue and classification primitive, but it is not yet a complete semantic substrate comparable to a model tokenizer plus typed semantic representation. Its schema is name-keyed, lightly structured, and mostly lexical/keyword-scored.
2. The main MinerPool path is not the only callable model path. Several special-purpose paths intentionally reuse MinerPool with sandbox or task contracts; some legacy/standalone paths instantiate provider clients or SurvivalLoopEngine directly. They must be classified by lifecycle and authority before anyone claims "every model enters through one cognitive gate".

This is a coverage map, not proof that every callable path is currently active in production.

## 2. Lexicon source assessment

Source: `core/lexicon.py`.

### Existing capabilities

- A JSON-backed concept catalogue with `concepts` and `categories`.
- Each concept has name, definition, category, related concepts, examples, source, first-seen time and importance.
- Concepts are append-only through `add_concept`; an existing name is not overwritten.
- `classify()` and `search()` can find concepts using name, definition, examples and related terms.
- Bootstrap concepts explicitly preserve R1/ACE vocabulary such as Body/Soul, Structure, Continuity, ACE, Ecological Niche and Deposition Chain.

### Current schema limitations

- The file declares a storage version string `0.1.0`, but no migration/version negotiation mechanism was identified in the inspected implementation.
- The dictionary key is the concept's human-readable name. No immutable concept ID is assigned by the current `Lexicon` implementation.
- Relations are string arrays (`related`, `opposite` in some seed records); no typed edge schema, directionality contract, relation provenance, temporal validity, or contradiction representation is defined here.
- Aliases/synonyms are not a first-class field in the inspected schema.
- `source` is a descriptive string, not a resolvable evidence reference or authenticated provenance record.
- `classify()` uses substring and token matching with a simple score; it does not perform semantic inference, disambiguation, or evidence arbitration.
- The Lexicon's own append-only rule protects existing names from overwrite through this method, but does not by itself provide governance approval, correction/supersession semantics, or an auditable promotion lifecycle.

### Correct architectural conclusion

Do not replace or discard Lexicon. It already carries important R1 language and ACE identity vocabulary. But do not describe it as a complete typed semantic ontology or as a token vocabulary equivalent to a model tokenizer.

The safe evolution is additive and contract-first:
- preserve current name-based lookup and JSON compatibility;
- introduce stable concept addresses only through a migration-compatible design;
- define typed relation records separately from concept records;
- link claims and relations to existing evidence/experience IDs rather than copying evidence into Lexicon;
- keep epistemic status and rule authority in their existing owners, not in Lexicon;
- use Validator/Governor and existing promotion rules for changes that affect normative behavior.

## 3. Model invocation and model-adjacent path inventory

| Path | Call surface | Caller / observed role | Classification | Cognitive substrate coverage conclusion |
|---|---|---|---|---|
| Main task execution | `llm_router.chat()` | `core/task_roles.py::_record_model_execution` for eligible Researcher/Validator tasks | Main production task path | Per-task Think Gate, task profile, bounded task context, data boundary, quality/output contract gates and task trace are present. |
| Provider routing | `MinerPool.chat()` / `ModelRouter.resolve_route()` | MinerPool; daemon reuses its router for discovery | Shared routing control plane | This is the existing task→capability→provider owner; preserve it. |
| Provider health probe | `self.miner_pool.chat()` | daemon health checks with fixed small prompt | Operational probe | Uses shared pool/routing; not a cognitive task and should not be counted as one. |
| Free Zone model research | `FreeZoneModelResearch.run()` → `miner_pool.chat()` | FreeZoneModelShift and explicit CLI runner | Research-only sandbox | Bounded seed, constrained output, sandbox receipt and no promotion contract. Must remain distinct from production task cognition. |
| Free Zone roundtable | `pool.chat()` | daemon's dedicated evening roundtable | Research-only sandbox | Pinned free seats and bounded transcript; no TaskPool producer, no promotion path. |
| Free Zone external review | `pool.chat()` | daemon external reviewer for blocked evidence gaps | Research-only sandbox | Pinned reviewers and candidate review artifacts; existing bridge/steward decides whether evidence is admissible. |
| Governed external mining | `miner_pool.chat()` | `GovernedExternalMiner`, initialized by daemon | Governed external research/admission | Model output is structured candidate input; ordinary TaskPool and existing Researcher→Validator→Guardian path continues. Need verify exact scheduler activation separately. |
| Autonomous adjudication | `pool.chat()` | `core/autonomous_adjudication.py` | Specialized adjudication candidate path | Uses MinerPool, but its exact activation and authority relationship to normal Guardian/Validator must be mapped before calling it a canonical governance path. |
| TG Companion | `_chat_pool.chat()` | standalone Telegram adapter | User-facing text-only bridge | File contract explicitly says it cannot invoke daemon, TaskPool, shell, config or trading actions. It is not the ACE control plane. |
| SurvivalLoopEngine | `SurvivalLoopEngine.chat()` | legacy integration fallback; provider registry/fitness/verifier also instantiate it for provider metadata | Legacy/compatibility provider path | Own fixed provider order, separate from MinerPool router. Uses execution-contract/data-boundary helpers in the engine; its actual live production invocation is not proven by this source search. |
| Minimal Assistant | direct `OpenAICompatibleProvider.chat()` | standalone helper/CLI | Standalone assistant path | Direct provider client rather than MinerPool. Its use as an ACE daemon execution path was not found; keep it out of claims about canonical ACE cognition unless a caller is proven. |
| Autonomous Kernel | `llm_engine.chat()` | `core/autonomous/kernel.py` | Specialized/legacy autonomous path | A callable direct engine path exists; active instantiation/callers and governance integration remain unproven in this pass. |

## 4. Design consequences

### C1. "One router" is not the same as "one cognition boundary"

MinerPool is the shared route owner for the main task and several special paths. But a shared provider router does not automatically imply shared identity assembly, task authority, think gate, output validation, or learning promotion.

The substrate contract should therefore be applied at the correct boundary:
- route selection belongs to MinerPool/ModelRouter;
- production task admission and authority belong to TaskPool + existing execution/constitution contracts;
- sandbox experiments belong to FreeResearchSandbox and their dedicated adapters;
- user-facing bridges must remain unable to mutate ACE state;
- provider health probes are operational telemetry, not reasoning episodes.

### C2. Do not force every call through one identical gate

A provider health probe should not require the same epistemic sediment as a research task. A Free Zone hypothesis session should not gain production write authority. A TG reply should not inherit daemon permissions. A Validator task should have a different output contract from a creative sandbox seat.

The target is shared invariant enforcement with context-specific contracts, not one universal prompt or one giant gate.

### C3. Need an invocation registry, not a new model router

A future audit artifact should register each invocation surface with:
- stable call-site ID and source path;
- owning lifecycle and execution domain;
- task type / route / provider surface;
- identity/context source;
- data-boundary enforcement point;
- authority/permission source;
- think-gate applicability and scope;
- output contract / validation owner;
- receipt and persistence destination;
- promotion path (or explicit no-promotion declaration);
- evidence status: source-confirmed, runtime-tested, or unknown.

This registry should describe and test existing paths, not create a parallel router or permission system.

## 5. Highest-priority open questions

1. Which special model-call sites are reachable from the canonical daemon in normal production cycles, and under what config gates?
2. Does `core/autonomous_adjudication.py` feed only sandbox candidate records, or can it alter any task disposition directly?
3. Is `core/autonomous/kernel.py` instantiated by any canonical runtime path, or is it a dormant/legacy candidate?
4. Is `core/minimal_assistant.py` strictly a standalone helper? Prove all import/callers before classifying it as harmless sidecar.
5. Does every MinerPool request carry an explicit data-boundary classification and governance role? Verify the exact egress gate in `MinerPool.chat` and provider adapter.
6. Is there a stable, versioned concept address and typed relation layer elsewhere in the repository that complements Lexicon? This audit only establishes what `core/lexicon.py` itself provides.

## 6. Recommended next actions

- Finish repository-wide caller enumeration for each special call site (imports, constructors, scheduled methods, CLI entry points).
- Inspect the MinerPool egress and provider adapter contracts in full, including failure and refusal behavior.
- Add a machine-checkable invocation registry only after the owner and activation of every path is known.
- Define Lexicon vNext as a compatibility-preserving schema proposal, not an immediate rewrite.
- Keep all new relation/context projections read-only at first; they must not grant authority or silently mutate memory.
- Run a second-similar-task behavioral test only after a real, verified knowledge-reuse canary is authorized and recorded.

## 7. Final judgment

ACE's current Lexicon is an important inherited language scaffold, not yet the complete semantic substrate. Its model invocation landscape is also heterogeneous by design: the main task path, sandbox research, user-facing bridges, operational probes, and legacy adapters have different jobs and permissions.

The right unifying layer is not "all models use one prompt". It is a model-independent, typed invocation contract that preserves ACE identity and authority while allowing each execution domain to keep its correct scope.

> **A shared ACE identity does not require identical behavior at every call site. It requires every call site to respect the same constitutional invariants, the right local permissions, and an auditable return path.**
