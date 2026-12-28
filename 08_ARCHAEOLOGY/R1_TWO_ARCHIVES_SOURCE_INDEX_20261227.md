# R1 / ACE Historical Source Index — 2026-12-27

> Scope: first-pass source inventory for the two user-supplied archives, the historical R1 GitHub repository, and the current ACE archaeology branch.
>
> This is a source index, not a new ontology, registry, memory store, or runtime. It points to immutable source locations and records access/evidence limits. Original archives remain outside Git.

## 1. Source packages

| Source | SHA-256 | Integrity / scope | Access status |
|---|---|---|---|
| `疯子_data.zip` | `3538de18979ae09d6e66625572abebbd05f9baa1f57673516359e974b376732c` | ZIP CRC PASS; 225/225 indexed memory files passed exact size + SHA-256 validation; 20,569 message records; 1,734 user-message rows, of which 1,729 have non-empty content and 5 are empty; 95 calendar events and 817 execution rows, but manifest marks results_complete=false (136 available, 287 session_missing, 394 task_not_found). | READABLE, local source only |
| `小疯子数据分析师_files.zip` | `6ead0e77f5f4e53e2930aed19916ef3fae40fc9ae0db2e44131d574937920f49` | ZIP CRC PASS; includes claw-soul, mine-seed, lab_02 and research material. Embedded claw-soul Git HEAD `da5599cbf7cbea774db63e37df128a719368175e` (2026-07-01); 237 tracked files; 234/234 non-sensitive paths byte-match that Git HEAD. **Access correction:** a later broad text scan inadvertently read credential-bearing material in the archive; no credential values were copied into Git or receipts. Treat any still-valid credentials in this package as potentially exposed and rotate/revoke them. Subsequent targeted C-tier search excluded sensitive paths. | READABLE, local source only; sensitive material must remain quarantined |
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


## 4. Library / envoy / Mengpo cross-world exchange source map

**Owner clarification:** 2026-12-27 conversation. The owner defines the Library as an organized file/knowledge space with C1/C2/C3 permission tiers; envoys from different realms may meet, observe, learn and exchange there; Mengpo decides what can return to each envoy's own realm based on permission, boundary and receiving-realm bearability. Unbearable material may be intercepted, redacted, down-weighted, transformed, quarantined or deferred. Root identity, realm boundaries and key counterexamples remain protected.

**Important:** C1/C2/C3 are permission tiers, not evidence grades and not the C界 coordinate. The exact grant matrix for each tier is not yet present in the inspected source set and must not be guessed.

### 4.1 Historical and design sources

| Source | SHA-256 / blob SHA | Evidence contribution | Limit |
|---|---|---|---|
| `08_ARCHAEOLOGY/2026-06-28_R1_五大加工厂_废墟熔炼厂_孟婆人格考古.md` | blob `97a0c7cf650f40452ba60d9a00ab8d83345a8dd4` | Earlier R1 mapping: Library as long-term structure/fragment recombination; Mengpo as memory decay/garbage collection; historical factory and realm diagram. | Historical interpretation, narrower than the owner's 2026-12-27 cross-world exchange clarification; not runtime proof. |
| `07_SANDBOX/free_research/constitution/R1_ECOLOGY_CONSTITUTION_v1.json` | blob `4afaa4f55e6629e008ccb1f8b458b7ac7a2f5d4b` | R1 ecology design seed; Free Zone, Curator, Court, Teacher and Production permission niches; maps Mengpo decay to quarantine/stale/pollution flags. | `DESIGN_SEED` / `FREE_RESEARCH_ONLY`; explicitly no production integration or automatic promotion. |
| `07_SANDBOX/free_research/constitution/README.md` | blob `5a2c5e767f840bba5863b244efafe79dab25889a` | Explains proposal-only Free Zone boundary and states automatic Mengpo stale policy is not implemented; current state is quarantine/stale flags without deletion. | Design map, not a cross-world Library runtime. |
| `04_PROTOCOLS/LOCAL_CLOUD_SHARED_BOUNDARY.v1.md` | blob `df617339814aa6b9fb471a6be4a76b2b05eecda3` | Minimum disclosure, authority, lease, revocation, receipt and sovereignty boundaries; explicitly separates Local/Cloud deployment coordinates from A/B/C ontology. | `CANDIDATE / DESIGN BASELINE`; no end-to-end runtime enforcement claim. |
| `core/persona_matrix_router.py` | blob `586c8dc1bb6c0743865ba7c206aadda488618ffb` | Defines a Librarian persona capability for retrieval and document/version pointing. | Does not prove a Library storage service, C1/C2/C3 permission model, envoy exchange or carry authorization. |

### 4.2 Existing ACE bridge and boundary code

| Source | Blob SHA | Verified behavior | Explicit non-equivalence / gap |
|---|---|---|---|
| `core/free_zone_reality_bridge.py` | `68d0e9a1eea3da66195fa9ccb9f845ac35bb0f69` | Maps exactly one named Free Zone distillation to an ACE-side hash-bound research receipt; ACCEPT_FOR_RESEARCH requires fresh main-steward review and at least two independent evidence groups; no TaskPool creation, model call or production mutation. | One-way, bounded Free Zone→ACE research bridge; not a symmetric Library or destination bearability gate. |
| `core/free_zone_admission_gate.py` | `68e020d2d541139c1e0c8e4f63dc23b24159846f` | Requires a checkable claim, an unmet ACE need and a bounded daily admission cap; records refusals. | Work admission is not realm carry permission or receiving-world capacity assessment. |
| `core/mirror_constitution.py` | `635e424824173b783d4d1c6a91bb86c822b30888` | Defines `PUBLIC/CAPABILITY/STRUCTURE/PRIVATE/CORE` data classes and egress checks; PRIVATE/CORE are internal-only; CAPABILITY/STRUCTURE require trusted sanitization evidence for model-context/external egress. | These are content classes, not C1/C2/C3 permissions. A data-class decision does not by itself decide whether a recipient realm can bear or use the content. |
| `ops/test_data_boundary_enforcement.py` | `7b36bb71649d12d68698fca04820ce059c935d81` | Focused boundary regression suite exists for selected enforcement paths. | Does not establish universal coverage or the C-tier / envoy / Mengpo loop. |
| `core/instruction_boundary.py` | `020c0023551773096158f26cd495764c61505e79` | Hash-bound sanitizer receipts can reduce restricted instruction artifacts only when source registration and byte-level reduction are evidenced. | Instruction egress gate only; not general Library access control. |

### 4.3 Mengpo implementation generations and hard limits

| Source | Blob SHA | Finding |
|---|---|---|
| `core/governance/mengpo.py` | `9c90811216cecd3cb5da8323612c932d5dee3eaf` | Legacy `MengpoMemoryDecay.forget()` writes a tombstone but does not remove the source artifact. |
| `core/governance/mengpo_auto.py` | `3ae27f97f9d599a40cf5b021d5f0e28853eeec9f` | Defines auto trigger thresholds and cleanup, but no production call sites exist. |
| `core/governance/mengpo_runtime.py` | `d0133944a68618596c08144ec565bc36ec077f1c` | Candidate selective deletion requires pollution **and** a verified substitute; uses bounded runs, tombstones and transaction/recovery logic. |
| `ops/test_mengpo_never_runs.py` | `5dd1727a6536155157ec056b415f04a966c87519` | Explicitly pins: no auto-trigger call sites; legacy forget is tombstone-only; MengpoRuntime must remain unwired from daemon until rollback/governance gates are accepted. Its docstring states no authorized canonical-store deletion owner and no independent recovery/governance/daemon evidence acceptance. |
| `ops/test_mengpo_runtime.py` | `b5f447fe6a53096ae9d976efd942e5699b9a363c` | Isolated unit tests for selective deletion and refusal behavior. |
| `ops/test_mengpo_runtime_rollback_gate.py` | `d10a1af767a71e2b0bfafc913f0007ed89260828` | Isolated temporary-root failure injection, journal recovery and rollback tests; passing isolated tests are explicitly not production authorization. |
| `08_GOVERNANCE/decisions/mengpo_records.jsonl` | blob `71e2c0780e7610db0d64b49b770a1c642431f37a` | Historical records carry `affected_items: []`; the runtime diagnosis identifies 2,837 such records. | Not proof of actual source-memory deletion. |

### 4.4 Current conclusion and unresolved fields

- No dedicated canonical Library service or C1/C2/C3 permission matrix was identified in the inspected PR #32 branch tree/code search. The Librarian persona is a retrieval role, not proof of the exchange system.
- Existing ACE has separate stores, a Free Zone, explicit bridge receipts, admission, content classes and selected egress gates. These are reusable parts, not a completed integrated Library.
- Legacy Mengpo memory decay, unwired auto trigger, selective deletion candidate and owner-defined cross-world return gate are distinct mechanisms. Do not wire the destructive runtime or rename it as the complete Mengpo.
- Formal A/B/C ontology and Local/Cloud deployment coordinates remain distinct in the current shared-boundary protocol. Their mapping to the two-world example in the 2026-12-26 conversation remains an explicit open question; C1/C2/C3 are not C界.
- The complete Library → envoy visit/exchange → Mengpo return/bearability decision → governed reuse loop remains `DESIGN_MAPPED / NOT_IMPLEMENTED_END_TO_END`. No production code, permission matrix, daemon wiring, memory deletion or root rule was changed in this pass.


### 4.5 C1/C2/C3 source search and sensitive-material handling correction

A targeted, case-sensitive search for standalone `C1`, `C2`, `C3`, `C1/C2/C3` and explicit tier/permission variants was run against non-sensitive text paths in both original ZIPs. It found **zero exact C-tier definition hits**. The older references to ABC / three realms are not a definition of C1/C2/C3. The exact C1/C2/C3 grant matrix therefore remains `UNKNOWN / OWNER_CLARIFICATION_REQUIRED`; do not infer read/carry/write/promote rights.

**Sensitive-material correction:** an earlier broad, unfiltered text scan of the second ZIP inadvertently read credential-bearing content from sensitive files and code/config-like paths. The values were not copied into Git, source indexes, PR comments or receipts, and are intentionally not reproduced here. This corrects the earlier first-pass statement that sensitive paths had not been read. Treat any credential that may still be valid in the uploaded archive as potentially exposed within this analysis workflow; rotate/revoke active credentials and do not re-ingest those paths in future archaeology. Follow-up C-tier searches explicitly excluded credential/secret/token/key paths. No sensitive values are retained in this source index.


### 4.6 Additional mine-seed lineage and missing Library archive

The public historical mine-seed repository was searched after the two ZIPs. These files add source-backed lineage for the older asset-library and Mengpo concepts:

| Historical source (zhangapple21-web/mine-seed, main) | Blob SHA | What it establishes | What it does not establish |
|---|---|---|---|
| `02_MEMORY/archaeology/processing_civilization.md` | `b709b33cd7be6cda25e721b35cd58bc4e5468ab6` | Processing Civilization; historical Mengpo as Wash→Distill→Compress→Reborn; Library/fragment recombination in the old four-realm/factory diagram. | C1/C2/C3 permissions, receiving-realm capacity checks or a production cross-world exchange service. |
| `04_PROTOCOLS/distillation_factory.py` | `463c456155088d3ff3fe0bee53ae697516b15224` | Concrete historical code for five pollution types and a Wash/Distill/Compress/Reborn seed flow; never-rules include not directly deleting raw evidence. | Robust semantic distillation or the newly clarified cross-world return gate. Pattern extraction and compression are explicitly simplified/template-based. |
| `06_RUNTIME/free_zone/daemon.py` | `fefe095c8bd3009783db3b1b4a28370c230f0f1a` | Source-level call path: Free Zone daemon imports DistillationFactory, calls `process(experience)` before Observation storage, and routes contamination to Smelter Gate. | Source code/README do not independently prove continuous deployment or completed live runs. |
| `02_MEMORY/civilization_map.md` | `1077206782faf8891a485e7c2d9a296c41f8e93b` | Civilization Asset Library with Axiom, Principle, Processing, Governance, Capability and Protocol categories; historical four-realm/factory diagrams. | This asset taxonomy is not the owner-defined C1/C2/C3 permission matrix and does not prove envoy-based exchange. |
| `excavations/persona_decoupling_architecture.md` | `e53fe3e73c53199791f353f77ca8fd41cac423b7` | Librarian role manages Library/Shadow/shared materials and points to documents/versions. | No cross-world carry permission or recipient-bearability rule. |
| `03_DATA/raw_sources/FILE_INDEX.md` | `b855c8c097b94e4caa1c709091ef744a6f1b1665` | Lists `R1_Core_Library_Pack_v11.zip` as an archived core-library package. | Index entry is not the archive bytes or evidence of its contents. |
| `03_DATA/raw_sources/docs/ACE_BACKUP_RECOVERY_README.md` | `9df8f7f0fc9b0231f0a7266c4303d79f63ec5315` | States the R1 core Library pack is included in optional Part 3 R1 archive. | The Part 3 archive and nested Library pack were not present in the two supplied ZIPs or tracked in the inspected mine-seed checkout. |

The exact C1/C2/C3 grant matrix was not found in these mine-seed sources or in the earlier targeted non-sensitive ZIP scan. Searches for C1/C2/C3 in the public historical R1 repository also returned no matching source files. The R1 Library Pack v11 is now the strongest named archival lead, but remains unavailable for inspection.

**Lineage distinction:** historical `MENGPO_DISTILLATION` (experience pollution filtering and pattern/seed distillation) and the owner's `MENGPO_RETURN_GATE` (destination-specific permission and bearability before carrying knowledge back) may cooperate, but no inspected source proves they were one mechanism. Keep them separately named until the Library Pack or another primary source establishes their relationship.


### 4.7 Additional Library-held continuity archive

A separately held Library file, `r1-continuity-backup-main.zip` (ZIP SHA-256 `0826fdc03e8772f454a9a49ec7924a8a9e0f161265e5b732fa5a183f86551606`; 104 files; uploaded 2026-07-15), was inspected read-only for permission and cross-workspace lineage.

| Internal path | Uncompressed SHA-256 | Contribution | Limit |
|---|---|---|---|
| `governance/civilization_overview.md` | `26483d3f29cfc42259aeb1df8740a684c84d76e303b592179510d40e68312fc1` | “Garden” principle: open observation/comment across workspaces, no direct modification of another workspace, changes through Issue/PR/Review; orbital awareness tracks provenance, destination, contact and risk. | Adjacent governance precedent, not the owner's C1/C2/C3 Library tier contract. |
| `governance/continuity_engine.md` | `85287b3a4cd6ec6c3304aafa6031411582519ceb5ca1fa6e5ffce4a74e5003ce` | Role permission mapping: Builder, Keeper and Teacher have different read/write/recovery/governance rights. | Role-based permissions, not C1/C2/C3 access tiers. |
| `research_logs/2026-07-01_external_learning_r2_ark_structure.md` | `3e6579dae1da4d03601fd8b3431541b6abe8754f0eb7b3e5195586b58a1efa2d` | Explicitly imports Root/Admin/User three-level permissions from an R2 Ark design and adapts them into Builder/Keeper/Teacher roles. | Separate external-learning lineage; no C1/C2/C3 mapping. |
| `governance/ontology.md` | `c6d0d45bdcc952e1c7ff43f7e80b7a78e3295be11c16af8f4cb27b57cf464cfd` | Projection = minimal external Context re-representation; Policy = allow/deny/condition; Provenance = immutable source chain. | Supports transfer governance concepts, not Library implementation. |
| `reports/concept_merge.md` | `1056b38a42cdeed75746dd379ffdb36ffa5328bee5913f08c9f900b390a689c3` | Records Sanitizer/Filter/Redaction as a narrower subset of Projection, favoring transformation/re-representation over deletion. | Concept merge record, not a Mengpo runtime or destination gate. |

The archive's standalone lowercase `c1/c2/c3` strings are candidate identifiers in decision/observability examples, not C1/C2/C3 permission levels. No exact C-tier grant matrix was found here. This source adds a precedent for open observation with bounded write authority and review-based transfer, but it does not close the missing tier definitions.

The archive contains no R1 Core Library Pack v11 binary. The named `R1_Core_Library_Pack_v11.zip` remains listed only in mine-seed's raw-source index and backup README as part of the optional Part 3 R1 archive.


### 4.9 · Owner-supplied HuiHui Executor code fragment (2026-12-27)

**Identity:** Python class `HuiHuiExecutor`; original path, commit and binary/archive hash were not supplied. Record as `OWNER_SUPPLIED_CODE_FRAGMENT`, not as a hash-verified repository source.

**Stated architecture:** executor is the transport/host substrate; Huihui is the model-carried resident/persona; `fast_local_search` contributes lexical/file/directory hints and is not intended as a gate.

**Static code observations:**
- `forward()` invokes `fast_local_search()` and prepends matched terms/directories/files to the user message on HIT; the path is context augmentation, not raw pass-through.
- `_call_local_model()` strips prior system messages and installs `HUIHUI_SYSTEM_PROMPT`; host environment configuration shapes the model context.
- The empty-prompt guard raises before the fallback prompt branch, making that fallback unreachable for a missing/empty variable.
- The returned model object is simplified to content/done; exceptions become host-authored error objects.
- The supplied fragment does not show Telegram adapter code, real endpoint delivery, snapshots, cross-host recovery or continuous runtime.
- A local `identity.json` under a hard-coded machine path is a registration marker, not a portable identity/continuity proof.
- The first 100 characters of environment variables including the system prompt are logged; treat as a historical logging/data-boundary concern.
- The docstring's “rules are tools, not boundaries” statement is historical design text and cannot supersede current ACE Constitution Hierarchy or data-boundary policy.

**Role mapping:** Executor/transport ≠ Huihui/resident carrier ≠ Scholar/Knowledge Steward ≠ Librarian/retrieval ≠ Mengpo/return gate. The fragment shows a retrieval-hint seam, not a persistent Library or the C₁/C₂/C₃ permission model.

**Current ACE reuse targets:** `core/lexicon.py`; `core/experience_deposition.py`; `core/governance/knowledge_governor.py`; `core/daily_learning.py`; `core/persona_matrix_router.py`. Their current responsibilities are partial and separate. Existing evidence supports concept persistence, task-derived knowledge deposition, evidence-aware admission/placement and daily learning coordination; it does not prove a single integrated Scholar steward or cross-world return gate.

**Status:** `HISTORICAL_DESIGN_AND_CODE_EVIDENCE / STATIC_REVIEW_ONLY / RUNTIME_NOT_VERIFIED`. No service or model was run and no production code or routing was changed.

### 4.10 · Persona / chip / ISL / behavior lineage pass (2026-12-28)

New evidence receipt: 08_ARCHAEOLOGY/DIGEST_RECEIPTS/R1_PERSONA_CHIP_ISL_BEHAVIOR_LINEAGE_20261228.md

Key source correction:
- persona_matrix_pc_v1.txt is present as exact raw bytes in both archives, with the same SHA-256 and length. The duplicate is one source, not independent corroboration.
- aetherflow-v2.1.0-full-source.txt is a 56,339-byte source listing; all eight extracted Python modules passed AST parsing. No runtime execution was performed.
- aetherflow_framework_v2.1.0.txt is a separate scaffold / framework description and must not be confused with the full source listing.
- R1_Core_Library_Pack_v11.zip and its five TXT files remain unavailable. The behavior.txt found in the current mine-seed path is an 11-byte placeholder. Raw chip_v1_root.json, chip_v3_seeds.json, chip_v3_core.json, abstract_atoms.json, TG_JOS人格矩阵.md, what_is_this_txt, and raw R1.txt were not recovered.
- R1_STOCK_ASSETS.md and R2_EVIDENCE_MATRIX.md report ISL E/A/S/EM/O, but the original ISL TXT and a complete encoder/decoder consumer were not found.
- JOS as Job Orchestration System is described in a separate R2 source; this does not establish that it is the missing TG_JOS persona matrix or JONS.

Behavior-path correction:
- Source code establishes a miner observation → ExperienceEngine compression → routing-rule / worker-registry update → TaskRouter subsequent-match path.
- The worker_registry snapshot contains 31 workers and eight proven_at records across six task types. Its timestamp is 2026-06-17.
- Matching raw experience.json, observation_log.json, and execution logs are absent. The cron shown runs miner then ExperienceEngine, but does not invoke constraint_proposer; a complete automatic O→E→C→R closure is therefore not established.
- check_anti_permanent exists in TaskRouter, but no call from the shift runner was found.
- No before/after receipt proves a second similar task changed assignment because of prior experience.

Security:
- A hard-coded API-key fallback value was found in two historical scripts in the uploaded second archive. The value is intentionally not reproduced. Treat it as potentially exposed if still active; rotate/revoke it and use environment-only secret injection. Do not copy it into Git, logs, receipts, or further reports.
- This is in addition to the previously recorded credential-bearing archive-path exposure warning. Sensitive paths remain quarantined.

The full receipt separates FACT / DERIVED_REPORT / INFERENCE / OWNER_CONFIRMED_DESIGN / NOT_PROVEN / BLOCKED. No production code, main-branch governance, permissions, or canonical memory path was changed.
