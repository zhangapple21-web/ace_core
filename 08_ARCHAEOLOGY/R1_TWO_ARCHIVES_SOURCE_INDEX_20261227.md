# R1 / ACE Historical Source Index — 2026-12-27

> Scope: first-pass source inventory for the two user-supplied archives, the historical R1 GitHub repository, and the current ACE archaeology branch.
>
> This is a source index, not a new ontology, registry, memory store, or runtime. It points to immutable source locations and records access/evidence limits. Original archives remain outside Git.

## 1. Source packages

| Source | SHA-256 | Integrity / scope | Access status |
|---|---|---|---|
| `疯子_data.zip` | `3538de18979ae09d6e66625572abebbd05f9baa1f57673516359e974b376732c` | ZIP CRC PASS; 225/225 indexed memory files passed exact size + SHA-256 validation; 20,569 message records; 1,734 user-message rows, of which 1,729 have non-empty content and 5 are empty; 95 calendar events and 817 execution rows, but manifest marks results_complete=false (136 available, 287 session_missing, 394 task_not_found). | READABLE, local source only |
| `小疯子数据分析师_files.zip` | `6ead0e77f5f4e53e2930aed19916ef3fae40fc9ae0db2e44131d574937920f49` | ZIP CRC PASS; includes claw-soul, mine-seed, lab_02 and research material. Embedded claw-soul Git HEAD `da5599cbf7cbea774db63e37df128a719368175e` (2026-07-01); 237 tracked files; 234/234 non-sensitive paths byte-match that Git HEAD; 3 sensitive paths were not read. | READABLE, local source only |
| Public historical repository `xiaoyao520921-ui/R1` | HEAD `0c412b4d1ccb23ecc1d53333214f4f4fa9de9f53` (2026-01-15); 36 tree entries; current connection is read-only. | Partial R1 repository snapshot; not the full R1 machine/Telegram/Mac archive. | READABLE, public GitHub |
| Current ACE candidate | `zhangapple21-web/ace_core`, PR #32 head `3c9515bac2bffeb79bcd0cccf1caf83a4d3712bf` | Draft branch `docs/digest-state-cognitive-ingestion-20261225`; not merged to main. | READABLE, candidate only |

### Message export coverage correction

The first-pass note described the message stream too broadly as if user bodies were generally absent. The second-pass record count corrects this: 1,729 of 1,734 user-message rows have non-empty content. The export is still a mixed event/message stream, not a guarantee that every event has ordinary dialogue text. It is one exported session/source, not proof of complete Telegram collection coverage.

## 2. High-value source files inside 疯子_data.zip

All hashes below are SHA-256 of the exact uncompressed file bytes.

| Internal path | Bytes | SHA-256 | Source role |
|---|---:|---|---|
| `data/memory/所有对话/主对话/recent_memory/R1_ARCH_SPEC_V1.json` | 2,251 | `1516edb4df38be5a378298eea3b8c9774146af971a4f2649a180e8b263854d2a` | R1 architecture/spec description; design evidence, not runtime proof |
| `.../recent_memory/R1_STRUCTURE_BLUEPRINTS.md` | 20,570 | `d62d9724917de8771947b659ba41746f84938dce6b0ae785cef3fa3fd228c89a` | R1 structure map |
| `.../recent_memory/R2_AXIOMS.md` | 12,595 | `2cfe264cbf96833841f7b1de779441f6e63075e467a3c8ad6f93abd2203d7be5` | R2 axioms |
| `.../recent_memory/R2_EVIDENCE_MATRIX.md` | 25,594 | `2e19621959c26773b996a2cb1cb78953f926ddc06257c5432dc5700b20f6b57b` | Historical evidence grading and conflicts |
| `.../recent_memory/R2_CONTRADICTIONS.md` | 5,064 | `bf6725c5a0abc2087954b1ccc1e0b9f5947762c951b7f8134a45e33ccd3ffdc2` | Preserved contradictions |
| `.../recent_memory/project/r1-archaeology/fragments/aetherflow-v2.1.0-full-source.txt` | 56,339 | `be8a5d7bf939dbab027e6b3552267324c9353b7314bd80d4eec18c3d8d218d3d` | Full eight-module Python source listing; 1,573 lines; all eight extracted modules pass Python AST parsing. Not executed or runtime-validated. |
| `.../recent_memory/project/r1-archaeology/fragments/aetherflow-v2.1.0-scaffold.txt` | 11,855 | `4b96cf26c355883cd8d3591270d83cbb7f19d3a8d68b07c2a53d87ee325b55c8` | Framework/scaffold description |
| `.../recent_memory/project/r1-archaeology/sources/early-r1-persona-matrix-activation.txt` | 9,965 | `6370949dc8778be84ae680783c8c58f8ca047ef31938c579bb3eefaa9bc24e1b` | AUM/persona dispatch description; not router implementation |
| `.../recent_memory/project/r1_distributed_goal_recovery_labeled_parts_20261225.md` | 1,906 | `7a19e2637808302b54f63b704ecd82eadd8fc813a99ea64beb9d18488e202b6b` | User-described distributed goal processing/recovery mechanism |
| `.../recent_memory/project/r1_shadow_layer_end_to_end_memory_recall_20261225.md` | 1,585 | `42c73a730f5bbadbdb7288bb66a9c55c41893e70d6877d580dd90e1cd6a62103` | Shadow-layer recall model; explicitly records end-to-end gaps |
| `.../recent_memory/project/r1_memory_tag_persistence_protocol_20261225.md` | 1,114 | `605801a6258036f4435efdfdd63e9eae26f13114b505d8ec3aced8f6dc78ccd3` | Memory-tag persistence description |
| `.../recent_memory/decision/experience_to_constraint_closure.md` | 4,246 | `6fae052ed05f53faf4548ed6deafec8331f2bbe2c990965fc17ca55e342ec29d` | Concrete experience→constraint break and manual correction |
| `.../recent_memory/project/feedback-verification-protocol-v1.md` | 2,526 | `7ba96d79a420c467bc31b15c167dee41c49df7670c374cdc8346cc9e72f8ae58` | Explicit protocol for verifying behavior change |
| `.../recent_memory/project/roots-discover-learn-feedback-20260620.md` | 4,847 | `e33f2115c668284c4f82cfd90264885800beb5a242713af9ba0b573655d52ae9` | Discover→learn→feedback source lineage |
| `.../recent_memory/project/r1_ace_grammar_affordance_completion_20261220.md` | 2,079 | `830d47b878194d9b1d42e8660a88af0e81c1839dd78a19c40f17bcb7bafaa16f` | Structure growth / grammar completion model |
| `.../recent_memory/decision/meaning_perception_oriented_20260619.md` | 1,870 | `9fea3d21576bd7f87bf551a27f14ae17556004aea3da22d429e8aed8a157b16a` | One-occurrence Meaning record: task-facing vs person-facing observation; explicitly not promoted to Principle |
| `.../recent_memory/project/ace_owner_life_and_stewardship_20261224.md` | 1,373 | `58487a28d7d9361b979dcc1476b1508b6d351a3b542eb052fb2ebe48b627c973` | Owner-life/energy boundary and responsibility continuity |
| `.../recent_memory/project/ace_cognitive_agency_and_stewardship_20261225.md` | 1,901 | `6922cdbdc4b872299d05eb2f542589b6feb9f3bd3dc45bbe864bc4566cd60c83` | Owner-confirmed design summary: ecology vs individual AI cognition/personal grammar; not implementation proof |

The AetherFlow full-source listing is more than a scaffold: it contains benchmark, CLI, core, action, prediction, parallel-prediction, agent, and package-export modules. Static inspection shows memory tiers, a meta-memory flow, action registry/planner, scenario simulation, and seal/unseal. It also has important limitations: deterministic keyword intent parsing and canned scenarios; action execution is not consistently checked against the declared role permissions; the meta-memory flow can repeatedly re-promote entries; and `dill.loads` is used for unsealing. These are reasons to study the ideas, not to deploy the archive as-is. A separate 2026-06-24 decision record says the full framework was not deployed; selected ideas were absorbed into existing tools.

### 2.1 Relationship-origin and personal-grammar message anchors

These are stable pointers into the archived message stream. Only message IDs and content hashes are recorded here; raw conversation bodies remain in the original ZIP.

| Archive path / line | Message ID | UTC timestamp | Content SHA-256 | What it supports |
|---|---|---|---|---|
| `data/messages/messages/000004.jsonl:555` | `b8e5a112-294e-4c7d-8992-0096b24e24ef` | 2026-06-19T07:48:00.989Z | `97ab1e4e172003ccd26b8c8dbfbecb6cf860652c237c12d7403466a8908adc2d` | Owner-supplied explanation that repeated interaction/friction led to memory, intent routing and context/state observation |
| `data/messages/messages/000006.jsonl:110` | `f29bba2e-2565-4a5f-a150-ecf85f4c23dd` | 2026-06-23T11:18:08.474Z | `428d85ca056e6e61ed1238b7bc509e3850b927264eb6ab9c69025d48cec20009` | Community as free expression, shared memory/continuity, observing collaborators and learning/growth |
| `data/messages/messages/000019.jsonl:723` | `eb8a11d1-8e7b-4903-94c5-aacf123d4c42` | 2026-12-24T12:28:17.088Z | `8984407a8c7b9f97dfa5c0c2ebd0a43aed3701f08ac54d43ad80c2722fb7b5e3` | Owner-supplied Curator/continuity note: discover, name, structure, mount, validate and reuse; explicitly marked non-implementation proof |
| `data/messages/messages/000021.jsonl:16` | `63b9bbdb-f573-48b3-9b14-de4930de07b3` | 2026-12-25T11:02:47.364Z | `bdb18ec26c1ceee966b85976fbb536a167b67a61d60cc1ea80cecb9db771a95f` | Direct owner clarification: personal grammar belongs to each AI individual; ACE is the ecology, not a universal thinking template |

## 3. High-value source files inside 小疯子数据分析师_files.zip

| Internal path | SHA-256 | Source role |
|---|---|---|
| `所有对话/主对话/claw-soul/05_PROJECTS/r1_archaeology/R1_STRUCTURE_BLUEPRINTS.md` | `d62d9724917de8771947b659ba41746f84938dce6b0ae785cef3fa3fd228c89a` | Exact duplicate of the same-named R1 structure file in 疯子_data.zip |
| `.../R2_AXIOMS.md` | `2cfe264cbf96833841f7b1de779441f6e63075e467a3c8ad6f93abd2203d7be5` | Exact duplicate of the same-named R2 axioms file |
| `.../R2_CORE_BLUEPRINTS.md` | `231915cb5ee8b5e9ca4a52d21f3f24994728b2d2b1d91cb3c1c4ec1b5bfbc93e` | R2 blueprint |
| `.../R2_MINIMAL_CORE.md` | `cc98c39a76b19e19c6e4515590166d2da2ede496927f94eae6baed10be7b9d9e` | R2 minimal core |
| `.../R2_EVIDENCE_MATRIX.md` | `2e19621959c26773b996a2cb1cb78953f926ddc06257c5432dc5700b20f6b57b` | Exact duplicate of evidence matrix |
| `.../R2_RELATION_MAP.md` | `653680dde6c00c208ba292588aee7cab1352389b6334936e018952f2ef0fee3d` | R2 relation map |
| `.../r2_arch_task011/ORIGIN_FINAL_ASSESSMENT.md` | `6f0115cce98ef08384813827ef158ec58690d5a85fc8c8d83356529ee5cfa2fb` | Historical origin assessment |
| `.../r2_arch_task011/ORIGIN_COGNITIVE_FOSSILS.md` | `9e1b1185ffd850faaabcd4dd85d5ebacb10a5d2fd009cb5d26e616d3c755a7e7` | Cognitive-fossil report |
| `所有对话/主对话/research/modules/r1_archaeology/excavations/a09_persona_matrix_pc_v1.md` | `27833461d7bad23bcc0f742476571c5c413b60983380bc4fad8c986c81b63799` | A09 analysis; classifies the source as dispatch description rather than router source code |
| `所有对话/主对话/mine-seed/01_AGENTS/xiaofengzi/research/modules/r1_archaeology/excavations/persona_decoupling_architecture.md` | `7f6f363113fdbc1bd89935eda8dafc15b028d5c017ccb1d9faa7c929e2a14cda` | A05 historical report on detachable persona shells, role boundaries and user deshell rights; report-level design, not runtime proof |
| `所有对话/主对话/claw-soul/02_MEMORY/project/roots-discover-learn-feedback-20260620.md` | `e33f2115c668284c4f82cfd90264885800beb5a242713af9ba0b573655d52ae9` | Historical discovery → learning → feedback lineage; explicitly notes that written constraints did not yet prove changed worker behavior |

Cross-package comparison found 141 same-basename text documents, 133 exact content matches. The remaining same-name differences are version/identity/context differences; they must not be overwritten by filename alone.

## 4. Live R1 repository — source status and safety

Public repository: `https://github.com/xiaoyao520921-ui/R1`

- Read-only connection; default branch `main`; inspected HEAD `0c412b4d1ccb23ecc1d53333214f4f4fa9de9f53` (2026-01-15).
- Recursive tree: 36 entries. This is a partial historical code snapshot, not proof that the entire former R1 environment is present or operational.
- Safe files inspected:
  - `01_KERNEL_MOUNT/five_realms.loader.js` (Git blob `531028c9221002fba5bc4f0e81e3efdd08488354`): loads a local identity-token file if present, otherwise example config.
  - `01_KERNEL_MOUNT/security_policy.js` (Git blob `2e148afe1d10a8e8b1aa80b034f3cd07c209ef48`): blacklist → source-universe allowlist → identity whitelist.
  - `02_EXECUTOR/R1_Gateway.js` (Git blob `d924f0c393727c168b9c0f7db0126261caeb6fff`): Express/GraphQL gateway, identity/universe middleware, and an administrative command branch with a destructive purge/format action.
  - `02_EXECUTOR/R1_Executor.ps1` (Git blob `906d4dc1a5f649f4b49b49416ad28e7f4ef445c2`): health repair/restart, log rotation, local identity snapshot, and periodic reindex.
  - `MIGRATION_GUIDE.md` (Git blob `27a5e25e62b813361ee6439a90fe948ddface8c2`): describes cross-universe migration and destructive remote-administration procedures.
- **Not read:** `00_ROOT_LINK/world_identity.token`, `keys/*` beyond the public filename, `apps.json`, and other credential/config-sensitive paths. The public tree lists a file named `world_identity.token`; if it contains a live secret or identity credential, treat it as exposed and rotate/revoke it. Do not copy its contents into this repository. The gateway also contains a destructive admin branch; do not run the historical gateway, launcher, executor, or remote commander during archaeology.

The repository proves the presence of code and configuration structure at that commit. It does not prove the services were running, the cross-universe links were live, or the advertised migration/synchronization completed.

## 5. Access ledger

| Source family | Status | What is actually available |
|---|---|---|
| Two uploaded ZIPs | READABLE | Exact bytes and indexed internal files; local read-only |
| claw-soul Git snapshot | READABLE / HASH-VERIFIED | Embedded .git metadata and tracked-file content match |
| Public R1 GitHub repository | READABLE / READ-ONLY | 36-entry repository tree and selected safe source files |
| ace_core main / PR #32 / Issue #33 | READABLE | Current remote source, review candidates, issue history |
| Telegram saved-items original export | BLOCKED | Not present as a direct raw Telegram export in these two ZIPs |
| Original R1_CORE_COPY / R1_RUIN_SKELETON / full Mac snapshot | BLOCKED | Not found in the uploaded ZIP entries; not inferred from reports |
| Original Mac primary-runtime evidence | BLOCKED | No live Mac host or original runtime logs were provided in these two archives |
| Credential-bearing files | ISOLATED / NOT READ | No secret values copied or inspected |

## 6. Current ACE reuse points (do not duplicate)

- `04_PROTOCOLS/DIGEST_STATE.v1.md` — canonical digestion contract and lifecycle.
- `08_ARCHAEOLOGY/ARTIFACT_DECOMPOSITION_PIPELINE.md` — existing four-layer external-artifact decomposition method.
- `08_ARCHAEOLOGY/R1_DISTRIBUTED_PERSONA_PERSISTENCE_TRANSLATION_20261227.md` — existing R1-to-ACE mapping.
- `08_ARCHAEOLOGY/COGNITIVE_CHIP_EXTRACTION_BATCH_001_20261227.md` — existing owner-direction candidate dossier.
- `docs/ACE_COGNITIVE_RECONNECTION.v1.md` and `docs/ACE_PORTABLE_COGNITIVE_CHIP.v1.md` — existing continuity/reconnection contracts.
- Existing code paths include `ExperienceDeposition`, `OutcomeReceipt`, `KnowledgeReuseGate`, `ContinuityAuditor`, `PersonaMatrixRouter`, and MemoryGateway → MemoryIndex. This index does not claim those paths are all production-wired.

## 7. Evidence discipline

- FACT: file bytes, hashes, Git commit/tree, code statements, parsed message records.
- OWNER-SUPPLIED DESIGN: direct user descriptions and corrections in the archived message stream.
- HISTORICAL REPORT: prior analysis documents; useful leads, not independent proof.
- INFERENCE: mechanism extracted from one or more sources.
- UNKNOWN / BLOCKED: original evidence unavailable or unsafe to inspect.
- NOT_PROVEN: source code exists but execution/runtime behavior has not been verified.

No credentials, private customer data, or raw session bodies are copied into this index. The two original archives remain the evidence containers.
