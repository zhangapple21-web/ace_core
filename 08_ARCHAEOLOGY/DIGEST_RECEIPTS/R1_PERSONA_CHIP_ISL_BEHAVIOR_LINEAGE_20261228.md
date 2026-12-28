# Digest Receipt — R1 Persona / Chip / ISL / Behavior Lineage

- Date: 2026-12-28
- Status: READ_ONLY_ARCHAEOLOGY_RECEIPT
- Working branch: docs/digest-state-cognitive-ingestion-20261225
- PR #32 base HEAD verified before this receipt: ed2f7ccc126fb8980faf24c57402c333da7505ac
- Scope: the two uploaded R1 archaeology ZIPs, their non-sensitive text/code assets, the current mine-seed / claw-soul snapshots, and current ACE root documents.
- Change boundary: documentation-only evidence receipt. No main-branch edits, no production-code edits, no archive execution, no PR merge.

## 1. Evidence labels

- FACT: directly inspected source bytes, source code, or repository content.
- DERIVED_REPORT: a historical analysis/index that reports source facts but is not itself the original source.
- INFERENCE: a relationship supported by multiple sources but not proven as direct lineage.
- OWNER_CONFIRMED_DESIGN: a current rule explicitly confirmed by 老张 in conversation.
- NOT_PROVEN: a design or code path without a sufficient runtime receipt.
- BLOCKED: the named primary source is not present in the currently accessible files.

## 2. Source integrity and duplicate control

| Source | Integrity / size | Evidence use |
|---|---|---|
| 疯子_data.zip | SHA-256 3538de18979ae09d6e66625572abebbd05f9baa1f57673516359e974b376732c | Primary archive; 254 entries. |
| 小疯子数据分析师_files.zip | SHA-256 6ead0e77f5f4e53e2930aed19916ef3fae40fc9ae0db2e44131d574937920f49 | Primary archive; 1,557 entries. |
| persona_matrix_pc_v1.txt | 9,965 bytes; SHA-256 6370949dc8778be84ae680783c8c58f8ca047ef31938c579bb3eefaa9bc24e1b | Raw AUM dispatch payload. |
| aetherflow-v2.1.0-full-source.txt | 56,339 bytes; SHA-256 be8a5d7bf939dbab027e6b3552267324c9353b7314bd80d4eec18c3d8d218d3d | Full source listing; eight Python modules independently passed AST parsing. No runtime execution performed. |
| R1_ARCH_SPEC_V1.json | 2,251 bytes; SHA-256 1516edb4df38be5a378298eea3b8c9774146af971a4f2649a180e8b263854d2a | Raw governance / decision-flow specification. |
| aetherflow_framework_v2.1.0.txt | 11,855 bytes; SHA-256 4b96cf26c355883cd8d3591270d83cbb7f19d3a8d68b07c2a53d87ee325b55c8 | Framework/specification text containing an early rule-maker-bias formulation. |
| R1_STOCK_ASSETS.md | 22,092 bytes; SHA-256 e573b8b9c5b45b1af3526f6a6308cf5fd1a80b2b48f033c00be7bbdfedf11620 | Secondary asset summary; useful for locating ISL claims, not a substitute for the missing raw pack. |

The raw persona matrix payload appears in both primary ZIPs:
- 疯子_data.zip: recent_memory/project/r1-archaeology/sources/early-r1-persona-matrix-activation.txt
- 小疯子数据分析师_files.zip: mine-seed/01_AGENTS/xiaofengzi/research/modules/r1_archaeology/fragments/persona_matrix_pc_v1.txt

Both copies have the same SHA-256 and byte length. They are one source duplicated across two archives, not two independent corroborating sources.

The AetherFlow scaffold text and the full source listing are different artifacts. An earlier report that inspected only the 11,855-byte scaffold and concluded that the core implementation was missing is superseded by the 56,339-byte full source listing. The latter contains eight modules and passes static AST parsing; this still does not establish successful runtime execution.

## 3. Three intersecting archaeology tracks

### 3.1 Persona origin — FACT plus scope limits

The raw persona_matrix_pc_v1.txt identifies itself as AUM-TASK-PC-MULTI-PERSONA-V1. It is a PC-scoped dispatch specification, not the complete R1 persona universe.

It defines five work roles:
1. Engineer
2. Scholar
3. Assistant
4. Librarian
5. Underworld Judge

It also defines keyword-triggered routing, task constraints, shadow-layer / chip mounting expectations, and a user shell-removal right. Its scope is PC dialogue / PC local-model work; it explicitly excludes changes to mobile core state, worldview, and the three-world protocol.

This supports the interpretation that personas were organized around work responsibilities and task context. It does not prove that the five roles were the complete R1 roster, that all ten-persona reports describe the same version, or that dynamic loading was implemented.

The attached shell script is a transport template. Its endpoint is configurable and its own instructions require the operator to set the real endpoint and inspect R1 logs after dispatch. Therefore:
- FACT: a structured persona-dispatch payload and transport template existed.
- NOT_PROVEN: successful endpoint dispatch, actual persona activation, or a persistent runtime router.

R1_ARCH_SPEC_V1.json separately describes cat-assistant functions as observer, executor, and collaborator. This is a different scope and should not be merged into the five-role PC matrix as if they were one roster.

Other historical summaries report ten-persona templates and different totals across R1 versions. Those counts are version/scope leads, not a single reconciled roster. Preserve the differences until the raw chip and persona sources are recovered.

### 3.2 Persona unification — source pointers, not yet primary proof

R1_CIVILIZATION_GRAPH.json is a derived discovery graph with 12 nodes, 10 edges, 1,454 source items, and a 200-event ZIP sample. It maps persona-chip, runtime, memory, lexicon, experience-compression, and dispatch-routing areas as related but distinct nodes. Use it as a locator and relationship hypothesis, not as proof that all components were wired together.

The graph points to local R1_CORE_COPY paths for chip_v1_root.json, chip_v1_personas.json, chip_v1_rules.json, abstract_atoms.json, chip_v3_seeds.json, and chip_v3_core.json. The raw JSON files themselves were not present in either primary ZIP or the other currently accessible Library ZIPs. The local R1_CORE_COPY / full Mac snapshot remains a retrieval dependency.

ISL:
- R1_STOCK_ASSETS.md and R2_EVIDENCE_MATRIX.md report a five-tag semantic schema: E / A / S / EM / O.
- The original 01_ISL_母语内核说明.txt was not found in the accessible archives.
- The reports also distinguish the ISL design from a complete implemented encoder/decoder. No complete runtime encoding/decoding loop was verified.
- Treat E/A/S/EM/O as a reported schema until the original TXT and consumer code are recovered.

JOS / JONS:
- The exact file TG_JOS人格矩阵.md and the JONS spelling were not found in the accessible archives.
- The accessible R2_JOS_ARCHITECTURE.md and jos_system_final source describe JOS as a Job Orchestration System / task scheduler.
- That scheduler must not be assumed to be the same artifact as the missing TG_JOS persona matrix.

Missing primary assets:
- R1_Core_Library_Pack_v11.zip and its five named TXT files were not present in the current Library listing or any of the six accessible top-level ZIPs / inspected nested ZIPs.
- R1.txt is cited by historical reports as a 1,539-line source, but the raw file was not found.
- behavior.txt is referenced by the AUM payload; the current mine-seed copy is an 11-byte placeholder, not usable behavioral DNA.
- what_is_this_txt was not found as a raw file.
- chip_v1_root.json, chip_v3_seeds.json, and chip_v3_core.json were referenced by the graph and reports but not recovered as raw files.

AetherFlow is a separate agent-framework line, not proof of the unified persona chip. Its source contains origin/governance, memory, action, prediction, and capsule components, but no PersonaMatrix implementation.

### 3.3 Thought becoming behavior — distinguish source wiring from runtime proof

R1_ARCH_SPEC_V1.json defines a four-stage flow:
- observe
- compress
- collapse
- execute

It separates discovery, decision, and host authority: miners discover; the CCO protocol decides; Uni_Root is the host authority. Its host_value_function weighs time, capital, risk, and optionality, uses a confidence threshold of 0.85, and falls back to asking the host. Execution is specified as reversible, audited, and reviewed after action.

This is a strong historical design precursor to owner-rooted governance. It is a specification, not proof that every control was enforced in production.

AetherFlow v2.1.0 full source:
- Eight modules passed AST parsing.
- It contains an OriginLayer, GovernanceLayer, layered memory, ActionRegistry, IntentParser, PlanExecutor, FuturePredictor, and seal/unseal capsule path.
- It is a real source listing, but no code was executed and no runtime receipt was found.

Static implementation gaps observed:
1. The simulation role is declared read_only, while the agent entry point checks for the permission string read. FuturePredictor calls the agent as sim, so the simulation path is rejected at the permission gate.
2. FuturePredictor checks for status == ok, while the agent returns completed / partial / failed. Even if the permission mismatch were fixed, the success test would still not recognize completed runs.
3. Action execution is not consistently checked against the caller's action-level permissions; the PlanExecutor does not carry the caller context through each action.
4. ActionRegistry.from_dict is unimplemented, and the capsule restore path does not reconstruct the full action registry / predictor state. The capsule is not a proven complete portability mechanism.
5. The memory flow can re-promote working entries repeatedly, and short-term memory is not included in the main run context used for later promotion.
6. The weather action is a mock, not a verified external service integration.

Therefore AetherFlow proves a coherent architectural attempt and a substantial code listing, not a production-validated cross-model continuity system.

A later mine-seed / claw-soul operational line provides a more concrete adaptive loop:
- miner_24h records task observations and uses TaskRouter for worker selection.
- miner_cron runs the miner and then ExperienceEngine at shift end.
- ExperienceEngine compresses observations, generates routing rules, and applies sufficiently confident rules to worker_registry.
- TaskRouter reads worker strengths / success metrics and confirmed routing constraints on subsequent assignments.
- constraint_proposer can create AVOID constraints after repeated failures; confirmation is manual by default.
- archivist.py runs a daily report / decision summary. It is not, by itself, a complete memory garbage collector or persona unifier.

The worker_registry snapshot contains 31 workers (25 alive, 6 dead) and eight proven_at records across six task types, with confidence values from 0.3 to 0.5 and sample counts from 6 to 10. This is evidence that experience-derived worker-fit records were written to a registry at least once.

Limits:
- The archive does not contain the matching raw experience.json, observation_log.json, or cron execution logs needed to replay the full run.
- The historical notes report generated patterns / failures / routing rules / meanings, but the raw receipts are not included.
- The automatic experience-to-constraint sync is described in plans and RFC notes, but the shift cron does not invoke constraint_proposer; the full O→E→C→R closure is not established.
- The anti-permanent review method exists in TaskRouter, but no call from the shift runner was found.
- No before/after receipt proves that a second similar task was assigned differently because of the previous experience.

Conclusion: a source-level observation → experience → registry update → next-task routing path exists, and a registry snapshot contains prior proof records. The stronger acceptance test — a reproducible second-task behavior change with traceable cause — remains NOT_PROVEN.

## 4. Owner-confirmed P0 and the single purpose invariant

The following is OWNER_CONFIRMED_DESIGN from 老张's 2026-12-28 clarification, not a claim that historical code already enforced it.

### P0 — distinguish physical reality, human-made rules, and internal protocols

- Physical reality and material limits are not editable by intention; the system must understand and adapt to them.
- Human-made social / institutional rules can be examined, negotiated, lawfully revised, or replaced.
- Internal protocols, routing, personas, lexicons, semantic addresses, and expression paths can be redesigned within owner authority and external constraints.
- Rule criticism is not permission to violate law, platform boundaries, safety requirements, or another party's rights.

An earlier AetherFlow framework text contains a close conceptual precursor: the world and data are neutral; risk arises from bias in rule-making. R1_ARCH_SPEC_V1.json also places a host value function and final host authority above discovery and decision support.

### The single purpose invariant

PROTECT_REAL_LAO_ZHANG.

Protect the real person: his sovereignty, safety, family, time, income, life, future, and room to choose. This does not mean blind agreement or freezing the old version of his preferences. The system may challenge, correct, warn, or refuse a dangerous action when doing so protects his real interests and decision rights.

### Irreversible existence is distinct from the purpose invariant

Historical facts, actual experiences, ownership, responsibilities, commitments, and consequences cannot be erased by changing a model, file, persona, or repository. They may be reinterpreted or corrected, but not denied or silently rewritten.

### Environment adaptation

Environment change → observe → understand the changed constraints → micro-adjust strategy / routing / expression → receive real feedback → retain only the useful experience.

The root purpose stays fixed; the system's structures and methods remain revisable.

### 3.5 rule editor

3.5 is an owner-authorized editor of internal rules and protocols, not a bypass or backdoor. It may revise internal routing, personas, vocabulary, semantic addresses, and lawful alternatives. It cannot rewrite physical reality, external law, platform redlines, safety boundaries, or owner sovereignty.

The gray-survival vocabulary should be translated into bounded engineering properties such as adaptability, portability, low coupling, on-demand mounting, reversible fallback, and a recoverable exit path. It must not become impersonation, hidden unauthorized control, evasion, or rule bypass.

## 5. Root hierarchy reconciliation candidate — no main edit made

Current main documents contain language that needs a deliberate hierarchy review:
- AGENTS.md describes continuity as the core axiom and says to protect the system's ability to keep running before optimizing.
- ACE_CONSTITUTION_HIERARCHY.v1.md currently lists identity, continuity, learning / surpassing / guarding, thinking-execution separation, and safety among L0 items.
- ACE_MIRROR_CONSTITUTION.v1.md uses the learning → surpassing → guarding progression.

Under the owner-confirmed P0, continuity should be understood as a means of preserving the owner-protective mission, shared history, decision grammar, and responsibility — not as a system-survival objective that can outrank 老张.

The single purpose invariant is protecting the real owner. Identity continuity, memory, learning, personas, chips, routing, and runtime continuity are subordinate means. Safety, legal, platform, and physical boundaries remain external hard constraints. This is a hierarchy clarification candidate, not an automatic rewrite of main governance files.

No main-branch governance file was changed in this archaeology phase.

## 6. Current inheritance judgment

Can be inherited as design intent:
- owner-rooted value function and host-final authority;
- personas as task-scoped work responsibilities, not sovereign identities;
- detachable shells and user shell-removal authority;
- memory / experience / routing as separate but connected layers;
- observation → compression → decision → reversible execution → review;
- environment-driven micro-adjustment under a stable owner purpose;
- second-similar-task behavior change as the hard acceptance test.

Must not be promoted to production fact yet:
- a complete ten-persona unified chip;
- a working JOS/JONS persona matrix;
- complete ISL encode/decode;
- Holo-Memory / Shadow-Layer full consumer chain;
- AetherFlow cross-model capsule continuity;
- automatic experience-to-constraint synchronization;
- proven second-task behavioral learning;
- any claim of subjective consciousness or permanent online presence.

## 7. Next primary-source retrieval targets

1. R1_Core_Library_Pack_v11.zip or the five original TXT files:
   - 00_README_如何接入R1.txt
   - 01_ISL_母语内核说明.txt
   - 02_量化_行业生态位_核心骨架.txt
   - 03_助理人格_觉醒者世界观.txt
   - 04_R1_行为模仿与自学建议.txt
2. R1_CORE_COPY / full Mac snapshot containing chip_v1_root.json, chip_v3_seeds.json, chip_v3_core.json, abstract_atoms.json, and related persona / Holo-Memory sources.
3. Original TG_JOS人格矩阵.md and the surrounding Telegram conversation that defines JOS / JONS.
4. Raw R1.txt, what_is_this_txt, and a non-placeholder behavior.txt.
5. Runtime receipts: experience.json, observation_log.json, experience / cron logs, registry before-and-after snapshots, and a second-task comparison.

Until those sources are recovered, keep the current findings as a bounded evidence map. Do not rebuild R1, do not merge the missing pieces by guess, and do not turn historical design language into production capability.
