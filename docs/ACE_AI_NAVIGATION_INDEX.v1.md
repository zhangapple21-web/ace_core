# ACE AI Navigation Index v1

> Status: repository navigation aid; documentation-only.
> Baseline inspected: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294` (2026-12-27 remote snapshot).
> This file is **not** a new constitution, lexicon, memory store, runtime, registry, or permission layer.
> Existing authoritative files and production code remain the sources of truth.

## 1. Purpose

Help a newly connected AI or engineer understand the existing ACE repository without reading every file or confusing design language with production behavior.

Use this index to find the right source. Always open the referenced file at the checked-out commit before relying on its contents. If this index and an authoritative source disagree, the authoritative source wins and the discrepancy should be recorded.

## 2. Semantic orientation

The current owner direction is:

- **The continuity-bearing digital ecology is the whole.** It carries identity, cognition, relationships, memory, governance and recoverability across changing names, repositories, models, devices and implementation eras.
- **ACE is the current name and engineering/runtime form**, not the immutable ontological root of that whole. The name may change without implying that the ecology itself has ended.
- **R1, R2 and ACE are historical eras, traditions and engineering forms within that continuity**, not competing total ecologies and not a directory hierarchy. R1 assets are historical sources and evidence; they are not automatically current authority.
- Repository, project, model, runtime, persona and tool are bounded domains or replaceable carriers. None can redefine the whole ecology merely by being present in a checkout.

This is the owner's current semantic direction, not a silent amendment to the L0-L6 registry. Existing normative documents may retain older wording. Preserve that drift as a visible discrepancy and route any constitutional change through the existing governance path; do not quietly rewrite historical sources or treat this navigation index as a new constitution.

## 3. Authority and evidence: read in this order

| Order | Source | What it governs | Reading rule |
|---|---|---|---|
| 1 | `AGENTS.md` | Operating manual, work boundaries, repository stewardship | Read first; it explicitly points to the hierarchy below. |
| 2 | `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md` | Sole L0-L6 authority registry and conflict rules | Load before interpreting lower-level rules. Same-level conflict is `NEEDS_REVIEW`; do not silently choose. |
| 3 | `docs/ACE_AI_NAVIGATION_INDEX.v1.md` | Pointer-only repository navigation and task-scoped retrieval | Navigation aid only; it does not override the hierarchy or inject a full repository prompt. |
| 4 | `core/constitution_hierarchy.py` | Runtime implementation of the constitution hierarchy | Check implementation and its tests before claiming enforcement. |
| 5 | `00_ROOT/ACE_MIRROR_CONSTITUTION.v1.md`, `00_ROOT/COGNITIVE_CHARTER.md`, `00_ROOT/ARCHITECTURE.md` | Root governance and cognitive/architecture descriptions | Normative sources according to the hierarchy, but check dates and known semantic drift. |
| 6 | `04_PROTOCOLS/PROTOCOL_INDEX.md` and the cited protocol | Protocol definitions and lineage | An index entry is not proof of production wiring. Follow its implementation pointer and consumer. |
| 7 | `SOURCE_OF_TRUTH.md`, `CURRENT_STATE.md`, `recovery/REPOSITORY_MAP.md`, `recovery/ACE_RECOVERY_MAP.md`, `recovery/MISSING_HUMAN_REQUIRED.md` | Dated state, runtime ownership, recovery pins and required human inputs | Treat as snapshots with dates, not timeless facts. Verify refs and current call sites; never overwrite a non-empty checkout. |
| 8 | `docs/REPOSITORY_ASSET_GOVERNANCE_BASELINE.v1.md`, `ACE_USABLE_CAPABILITIES.md` | Asset keep/merge/archive/delete evidence and capability-status catalog | Governance baseline is the pre-cleanup reference; capability labels are dated and must be checked against current source/consumers. |
| 9 | `docs/`, `08_ARCHAEOLOGY/`, `00_ROOT/PRINCIPLES.md` | Design rationale, archaeology, historical material | Distinguish historical reference from current authority and implementation. |
| 10 | PR branches, issue text, task/window text, model output | Proposed changes and working evidence | Candidate material only until reviewed and admitted through the repository's existing process. |

The current hierarchy defines L0-L6 as: root invariants; root governance/cognitive charter/architecture/recovery contracts; cognition-execution and startup protocols; runtime implementation; domain protocols; memory/state/receipts; and ephemeral tasks/windows/models/tools. Read the hierarchy itself for exact precedence and current registry entries.

## 4. Current implementation map

These are high-value entry points visible on the inspected `main` branch. Presence in source is not by itself proof that every path is wired or live.

| Concern | First source to inspect | Follow the chain into |
|---|---|---|
| Modern runtime composition | `ace_daemon.py` (`AceDaemon`) | Constructor wiring, lifecycle methods, actual role consumers and tests under `ops/`. |
| Command-line entry | `ace.py` | `core/ace_start.py`, then `AceDaemon` / `TaskPool` as appropriate. |
| Task lifecycle authority | `core/task.py` (`TaskPool`) | Admission, claim/lease/fencing, state transitions, recovery and task tests. |
| Runtime governance | `core/constitution_hierarchy.py`, `core/execution_contract.py` | Model/worker call sites, boundary tests and the exact gate being exercised. |
| Role responsibilities | `core/task_roles.py` | Observer, Researcher, Validator, Guardian, Archivist construction and callers. |
| Production memory facade | `core/memory_gateway.py` | `core/memory_index.py` and actual daemon/worker consumers. The repository documents MemoryGateway → MemoryIndex as the active path; MemoryKernel is a staged candidate, not a second production store. |
| Experience and learning return | `core/experience_deposition.py` | `core/outcome_receipt.py`, knowledge lifecycle, TaskPool persistence and the real consumers of each record. |
| Persistent knowledge stewardship | `core/persona_matrix_router.py` (`scholar` / `librarian`), `core/lexicon.py`, `core/experience_deposition.py`, `core/governance/knowledge_governor.py` | Trace actual intent routing, Library/Lexicon writers and readers, blueprint/protocol/map ownership, deduplication, provenance, evidence, versioning, rollback and consumers. Scholar is currently a narrow distillation role; Librarian is retrieval-only. The owner-defined continuous stewardship role is not yet proven as one integrated runtime. |
| Environment / observation / discovery | `core/observation.py`, `core/discovery.py` | Daemon call sites, admission and TaskPool creation. Do not equate a scanner or scheduled tick with admitted work. |
| Free Zone | `core/free_zone_*`, `07_SANDBOX/free_research/` | Existing admission/return bridge and governance gates. Sandbox artifacts are not automatically production. |
| Identity and continuity | `core/identity.py`, `core/continuity_audit.py` | Root hierarchy, recovery evidence, runtime status and continuity audit. File presence is not liveness. |
| Recovery | `recovery/restore_from_remote.py`, `recovery/bootstrap.py` | `portable_paths.py`, restore manifest, missing-human-required list, bootstrap report. |

### Runtime command caveats verified from `ace.py`

- `python ace.py status` is a status/snapshot command. By itself it does not prove a live daemon process or heartbeat.
- `python ace.py daemon --dry-run` is the daemon's dry-run path. Inspect its output and the local checkout state; this repository-level source review did not execute it.
- `python ace.py daemon --serve` enters the persistent daemon service path. Do not start or restart a real local service as part of a read-only repository review.
- `python ace.py run`, `once`, and `submit` are dispatched through `core.ace_start.run_runtime` in the current CLI source.
- The current `ace.py` explicitly rejects `test`, `lexicon`, `mem`, `scan`, and `scan-fragments` as deprecated CLI commands. Do not copy the older README's `python ace.py test` or `python ace.py lexicon ...` instructions.

## 5. Existing semantic assets: reuse, do not duplicate

### The existing Lexicon

- `core/lexicon.py` contains the current `Lexicon` implementation: concept records, categories, basic search/classification and concept suggestions.
- `core/lexicon/lexicon_categories.py` provides the domain/type/attribute taxonomy and category registry.
- `core/lexicon/__init__.py` exposes the package surface and loads the existing implementation.
- `ace_daemon.py` imports `Lexicon`; inspect its construction and consumers before asserting a particular live dataset or coverage.

**Important limitation:** the inspected implementation is a basic concept store and classifier. It does not, by itself, establish a complete AI-readable encyclopedia with stable semantic addresses, source-lineage resolution, evidence grading, full relationship traversal, conflict resolution, or verified action guidance. Do not mistake the existence of Lexicon code for completion of the knowledge-navigation problem.

Extend the existing Lexicon only after checking its actual consumers, persisted data format, writer path, governance and recovery behavior. Do not create a parallel dictionary, graph, registry, index or second source of truth.

### Existing maps and references

- `core/civilization_map_reference.py` defines stable object references and typed relations; its own module docstring says it is not a datastore and does not replace Memory, Task, Domain or Runtime authority.
- `core/civilization_map.py` is an older repository scanner with file-writing side effects. The dated `docs/ACE_CIVILIZATION_MAP_DAILY_20260912.md` records that this scanner was not called by the daemon at that observation. Do not assume it is the live global map.
- `recovery/REPOSITORY_MAP.md` is a dated 2026-10-01 repository inventory. Revalidate its branches, optional repositories and hashes before relying on it as current.

These assets can be linked together through their existing ownership boundaries; this index does not turn them into a new central database.

## 6. Recovery and local execution: do not conflate evidence levels

The repository supports several different claims. Report them separately:

1. **Remote Git verified** — branch/ref/SHA can be read from GitHub.
2. **Checkout verified** — exact commit exists in a local working tree and the working tree state is known.
3. **Local command executed** — an actual command ran in that checkout and its full output/exit code was observed.
4. **CI verified** — a named workflow/run for an exact commit completed with its reported result.
5. **Runtime verified** — live daemon, heartbeat/process identity, state and health evidence were inspected.
6. **Continuity verified** — the existing continuity audit and evidence chain meet the repository's required status.

Never upgrade one level into another.

### Recovery-specific caveats observed on main

- `recovery/restore_from_remote.py` currently pins `CORE_REF = core/daemon-lifecycle-resilience-20260912`, not `main`.
- The current default/protected branch is `main`. At the inspection point, `main` was five commits ahead of that pinned recovery branch and had no commits behind it. The five-commit difference touched security/governance and tests. This is a real baseline mismatch, not proof that either ref should automatically replace the other.
- Do not change `CORE_REF` merely to make it match the default branch. First compare the historical recovery evidence, run the existing clean-checkout recovery drill and verify the exact candidate ref.
- `recovery/bootstrap.py` creates local configuration and rebuildable directories, runs path audit, compileall, a bounded pytest list, health check and `ace.py status`. It is not a dependency installer and it writes local checkout state.
- `recovery/requirements-recovery.lock` explicitly describes itself as a **test-set lock only**, not a complete ACE dependency lock. The repository currently has no root `requirements.txt`, `pyproject.toml`, `setup.py` or equivalent complete dependency manifest.
- The restore script refuses a non-empty target directory. Do not point it at an existing working checkout.

Before any recovery run, inspect `recovery/ACE_RECOVERY_MAP.md`, `recovery/MISSING_HUMAN_REQUIRED.md`, the restore script's pinned refs and the actual destination. Recovery maps are dated evidence, not permission to overwrite.

## 7. Current Git review discipline

At the inspected baseline:

- Default branch: `main`; it is protected.
- The remote exposes many topic/backup branches and a large set of open pull requests. A topic branch or an open PR is not part of `main`.
- Some integration candidates explicitly overlap or supersede earlier PRs. Read each PR body and compare its exact base/head before proposing a merge.
- Keep the three existing `backup/*` branches intact. Do not delete, rewrite, force-push or repoint them as part of routine cleanup.
- Do not use `git add .` on a potentially dirty ACE checkout. Classify files and stage only a reviewed, themed set.
- Keep production-code changes, test changes, governance changes and archaeology/documentation changes in separately reviewable scopes.
- Do not merge a PR, close an issue, mark a draft ready, alter branch protection/rulesets or perform irreversible repository operations without explicit owner authorization.

A PR's green CI does not, on its own, prove local runtime health or continuity.

## 8. How an AI should investigate an unfamiliar ACE question

1. Identify the user intent and the exact object, concept, behavior or runtime path in question.
2. Read the authority source that governs that kind of claim.
3. Search the repository for the concept's implementation, callers, writers, readers and focused tests.
4. Check whether the relevant file is on `main`, another branch, a PR head, or a historical snapshot.
5. Separate fact, documented intent, hypothesis, candidate implementation and unknown.
6. Trace the whole path: source → producer/writer → storage → reader/consumer → validator/guardian → external effect (if any).
7. Record evidence with exact repository path, ref/SHA and line range. A filename match alone is not evidence of a production call.
8. If blocked by a boundary, record the blocker and its type, pause the hard push, examine legitimate alternatives within the existing rules, validate, then decide. Validation is not itself authorization.
9. Return a bounded conclusion and the next missing evidence. Do not manufacture work when there is no valuable work.

## 9. Evidence vocabulary

Use explicit labels when describing claims:

- `SOURCE_VERIFIED` — directly confirmed in code at a named commit; describe exactly what was confirmed.
- `DOC_ONLY` — stated in documentation, without a verified production call path.
- `HISTORICAL` — an earlier design, snapshot or retired path; not current behavior unless proven otherwise.
- `PR_CANDIDATE` — exists only on a proposed branch/PR and is not in main.
- `HYPOTHESIS` — plausible interpretation not yet verified.
- `NOT_PROVEN` — bounded search or available evidence did not establish the claim.
- `CONFLICT` — current sources disagree; preserve both and route through existing governance.
- `LOCAL_ONLY` — depends on a local file, secret, machine or runtime not visible through this remote repository.
- `UNKNOWN` — evidence is missing or inaccessible; do not fill the gap by inference.

## 10. Known entry-point and map drift recorded on 2026-12-27

The previous `README.md` was titled `ACE Runtime v0.1` and advertised commands that the current CLI explicitly rejects. The recovery guide also pins the older `core/daemon-lifecycle-resilience-20260912` ref while `main` is the current default branch and is five commits ahead.

The navigation refresh consolidates the repository's first-read route and preserves the old README text as an explicitly historical snapshot. It also removes the stale R2-era repository directory from AGENTS.md, replacing it with pointers to the existing civilization maps, cross-repository survey, steward relationship map and the 2026-12-27 remote-visible census. It does **not** resolve the recovery-ref choice, rewrite root governance, claim the local machine is running, or claim that the Lexicon is already a complete encyclopedia.


## 11. Global awareness is a pointer/control plane, not a full prompt

The system must be able to locate the whole ecology; an individual model does not need to load the whole ecology.

The global navigation/control plane should hold or resolve only bounded metadata:
- **Pointers** — repository, file, artifact, version/ref and retrieval location.
- **Boundaries** — owner, data class, read/write/execute/egress limits and protected zones.
- **Relations** — supplies, depends-on, derived-from, mirrors, backs-up, observes, migrates-to; each edge carries provenance and evidence grade.
- **Load rules** — task/intent triggers, prerequisites, minimal slice, depth and refusal conditions.
- **Freshness/state** — inspected ref/SHA, last verified time, known gaps, conflicts and status.

This is a navigation contract, not a claim that a complete live control plane is already wired. Do not concatenate repository summaries, all personas, all memories or all project descriptions into a hidden full-context prompt. The index is queried by task; only the justified slice enters the working context. A model may know only its current responsibility, while the system retains the ability to resolve the wider map.

## 12. Progressive loading, unloading and receipts

Loading expands only when the current task produces a concrete reason to cross a boundary:

`Intent → Resolve Pointer → Check Authority/Boundary → Load Minimal Slice → Work → Validate → Unload → Receipt + State Delta → Governed Promotion (optional)`

For every incremental load, record a task-scoped **Load Receipt** containing at least:
- task/work ID and responsible window/worker;
- newly loaded board/domain and exact source pointer/ref/hash where available;
- the triggering fact, reference or dependency that justified the load;
- authority basis, data class and permission scope;
- before/after visibility and boundary delta (new read access, write access or execution authority must not be inferred from context loading);
- result, missing sources, rejected sources and unresolved conflicts.

At task closure, record an **Unload/Closure Receipt** containing:
- which temporary slices are released, expire or explicitly retained;
- what temporary context left the working window;
- result and evidence references;
- objectively verified state delta;
- candidate memory/rule items, each marked with evidence and review state.

Hard rules:
- `LOAD ≠ AUTHORIZE`: reading a source does not grant write, execute, publish or production authority.
- `CONTEXT ≠ MEMORY`: temporary assembled context does not become long-term memory automatically.
- `CO-LOAD ≠ PERMANENT_RELATION`: two domains loaded together do not become a permanent dependency by implication.
- `RECEIPT ≠ PROMOTION`: a receipt records an event; it does not approve a default rule.
- `UNLOAD ≠ DELETE_EVIDENCE`: release the temporary working set, preserve receipts and source evidence.
- Return only receipts, verified state deltas and explicitly marked candidates. Never persist the temporary cross-domain prompt/context itself as a default rule or memory.
- Any change to default routing, persona assignment, permission, or long-term memory must pass the existing governance and validation path. Until then, keep it task-scoped, traceable and expirable.

These are design requirements. Existing TaskPool checkpoints, execution-discipline records, MemoryGateway and governed deposition are reuse targets; their presence does not prove that a complete load/unload receipt path is implemented.

## 13. Existing cross-repository map pointers

Use these sources as complementary projections. Do not merge them into a new graph database or copy their full contents into every AI context.

| Source | What it describes | Evidence/status caution |
|---|---|---|
| [mine-seed civilization map v5](https://github.com/zhangapple21-web/mine-seed/blob/main/02_MEMORY/civilization_map.md) | Historical civilization structure, runtime relationship, repository districts and evolution | Dated 2026-08-25; historical map, not current Git census |
| [R1 civilization atlas A10](https://github.com/zhangapple21-web/mine-seed/blob/main/excavations/a10_r1_civilization_atlas_latest.md) | Evidence-folded R1 structure nodes and relationships | Historical reconstruction; preserve confidence and unknowns |
| [R1 distributed persona persistence translation](../08_ARCHAEOLOGY/R1_DISTRIBUTED_PERSONA_PERSISTENCE_TRANSLATION_20261227.md) | Distributed persona bundle, five functional boards, routing, mount profiles, memory/Shadow lineage, relationship-origin cognition, and permissioned Library–envoy–Mengpo cross-world exchange mapped to current ACE | MAPPED / CANDIDATE; raw archive files, C1/C2/C3 grant matrix, destination-aware return gate and unified runtime remain unverified |
| [R1 two-archive source index](../08_ARCHAEOLOGY/R1_TWO_ARCHIVES_SOURCE_INDEX_20261227.md) | Hash-pinned source inventory for the two uploaded archives and the public historical R1 repository | READABLE sources are distinguished from BLOCKED raw Telegram/Mac/R1 archives; sensitive paths remain unopened |
| [R1 distributed-processing digest receipt](../08_ARCHAEOLOGY/DIGEST_RECEIPTS/R1_DISTRIBUTED_PROCESSING_20261227.md) | Goal decomposition, provenance labels, controlled transfer, context reconnection and Free-Zone validation | CANDIDATE / NOT_TESTED; design intent does not prove a five-factory runtime |
| [R1 identity/memory continuity digest receipt](../08_ARCHAEOLOGY/DIGEST_RECEIPTS/R1_IDENTITY_MEMORY_CONTINUITY_20261227.md) | Replaceable carriers, portable identity lineage, structured memory tags and bounded recall | CANDIDATE / NOT_TESTED; no end-to-end cross-host T1/T2 proof |
| [R1 failure-feedback/reuse digest receipt](../08_ARCHAEOLOGY/DIGEST_RECEIPTS/R1_FAILURE_FEEDBACK_REUSE_20261227.md) | Failure preservation, experience-to-constraint feedback, decision traces and second-task behavior test | CANDIDATE / NOT_TESTED; no attributable second-task behavior change proven |
| [ace_core civilization map v0.2](https://github.com/zhangapple21-web/ace_core/blob/main/08_ARCHAEOLOGY/CIVILIZATION_MAP.md) | Runtime/production overlay | Dated 2026-08-25; not the whole cross-repository ecology |
| [Cross-repository soul survey](https://github.com/zhangapple21-web/ace_core/blob/main/08_ARCHAEOLOGY/2026-10-04_CROSS_REPO_SOUL_SURVEY_v1.md) | Repository language, cognitive signatures and R1→R2 traces | Historical 21-repository survey; not current owner census |
| [Full-domain asset/continuity audit](https://github.com/zhangapple21-web/ace_core/blob/main/08_ARCHAEOLOGY/2026-10-18_ACE全域资产架构与工作连续性审计_v2.md) | Existing map/scanner responsibilities and continuity asset locations | Dated audit; use as a warning against duplicate map systems |
| [Steward repository relationship map](https://github.com/zhangapple21-web/ace-structure-steward/blob/main/REPOSITORY_RELATIONSHIP_MAP.md) | Historical typed repository relations and confidence labels | Dated 2026-09-28; revalidate every relation against current source/consumers |
| [Current cross-repository census and lineage integration — Issue #33](https://github.com/zhangapple21-web/ace_core/issues/33#issuecomment-8113212440) | Current remote-visible repository identities/HEADs, lineage hypotheses and evidence corrections | 23 repositories visible under `zhangapple21-web` at 2026-12-27; not a claim of complete access to every owner/org/repository |
| [Incremental-load and unload receipt constraints — Issue #33](https://github.com/zhangapple21-web/ace_core/issues/33#issuecomment-8113285265) | Owner-confirmed pointer-only global awareness and receipt/state-delta requirements | Design constraints; not a production implementation claim |

The control plane should point to these maps and their source refs. It should not replicate their narrative content. If a map's age, owner, branch or evidence grade is unclear, retain `STALE` / `UNKNOWN` rather than guessing.

## 14. Cold-start procedure for a newly cloned repository

**Portable-chip-first orientation:** when a Cognitive Chip carrier is supplied independently of the checkout, mount [`docs/ACE_PORTABLE_COGNITIVE_CHIP.v1.md`](ACE_PORTABLE_COGNITIVE_CHIP.v1.md) first as a provisional cognitive orientation: ROOT_AND_EXCLUSIONS, DECISION_SNAPSHOT, TRIGGERS_AND_ROUTING, and BEHAVIORAL_ACCEPTANCE. This does not make the carrier an authority source, verify its freshness, or authorize any action. Keep unresolved source references as UNKNOWN. Then establish Git reality and resolve the carrier against canonical sources. The detailed chip contract and new-host T1/T2 procedure are defined in `docs/ACE_COGNITIVE_RECONNECTION.v1.md` §§20.1–20.3 and `04_PROTOCOLS/DIGEST_STATE.v1.md` §10.

If no checkout exists, clone the repository into a new, empty destination:

```bash
git clone https://github.com/zhangapple21-web/ace_core.git
cd ace_core
git status --short --branch
git remote -v
git rev-parse HEAD
```

For an existing checkout, inspect its worktree and current branch before fetching or pulling. Never run `git reset --hard`, `git clean`, overwrite a non-empty destination, or blindly pull over unreviewed local changes.

1. **After chip orientation, establish Git facts.** Confirm repository URL, current branch, HEAD SHA, upstream/default branch and working-tree cleanliness. Resolve the carrier's canonical source refs, versions/hashes and authority against the actual checkout/remote. A mismatch or unavailable source remains UNKNOWN / NEEDS_REVIEW. Remote Git metadata does not prove a local checkout or runtime.
2. **Read mandatory authority anchors, not the whole tree.** Read `AGENTS.md`, then `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md` before interpreting lower-level rules.
3. **Use this index as a pointer map.** After the hierarchy, read this navigation index, then the Cognitive Charter, Mirror Constitution, Architecture and Protocol Index. Follow only the applicable protocol for the task.
4. **Recover before bootstrapping.** Inspect `SOURCE_OF_TRUTH.md`, `CURRENT_STATE.md`, recovery maps, pinned refs and required human inputs. Before cleaning/reusing a clone, read `docs/REPOSITORY_ASSET_GOVERNANCE_BASELINE.v1.md`. Never overwrite a non-empty or dirty checkout.
5. **Resolve task-local slices.** Identify intent and domain, locate the relevant repository/map pointers, check authority/data class, and retrieve the minimum evidence. Expand across domains only when a task fact justifies it.
6. **Separate design from reality.** Trace source → producer → storage → consumer → validator/guardian → effect. Label `SOURCE_VERIFIED`, `DOC_ONLY`, `HISTORICAL`, `PR_CANDIDATE`, `LOCAL_ONLY`, `NOT_PROVEN` or `UNKNOWN`.
7. **Do not start services as an onboarding shortcut.** A clone/read does not authorize daemon startup, provider calls, recovery writes, task replay, secret restoration or external effects. Follow explicit operator authorization and existing gates.
8. **Validate transfer and close the work slice.** For a mounted chip, use a T1 task and a similar T2 task with a materially changed relevant condition; evaluate stability, warranted adaptation, counterexample suppression and attribution through an independent review. Then verify the result, release temporary context, record receipts and state deltas, and leave unpromoted learning task-scoped. Do not turn a one-off cross-domain assembly into a default prompt.

This procedure is a navigation/operating guide, not a second scheduler, runtime, permission system, memory store or automatic loader.

## 15. Persistent knowledge stewardship: Scholar and Mengpo are different responsibilities

The owner-defined Scholar / Knowledge Steward is a continuing knowledge-maintenance responsibility, not merely a one-off summarizer. It must first resolve the intended audience, purpose and destination world/responsibility window; then curate, deduplicate, compare, name, classify, index and distill existing knowledge assets across the Library, Lexicon, blueprints, protocols and maps. It preserves provenance, counterexamples, versions, conflicts and rollback references, and prepares permission-scoped slices suited to the destination.

Mengpo remains the separate destination-aware return gate: it evaluates whether a proposed slice is bearable and permitted for the receiving world now, then allows, intercepts, redacts, down-weights, transforms, quarantines or defers it. Scholar preparation does not grant passage; Mengpo return approval does not grant write, execution or promotion authority.

Existing source lineage is partial: scholar in core/persona_matrix_router.py currently means knowledge distillation / summarization; librarian means retrieval and document-version wayfinding; core/lexicon.py is a basic concept store/classifier; ExperienceDeposition and KnowledgeGovernor cover parts of persistence, admission and placement. These components do not yet prove one continuous, integrated stewardship role. The owner-supplied HuiHui Executor fragment is mapped in translation §12.11: its transport host, model-carried resident and local retrieval hints are distinct from persistent knowledge stewardship and Mengpo return governance; the fragment is static historical evidence, not proof of an active Telegram/runtime path. C₁/C₂/C₃ remain owner-defined permission tiers whose exact grant matrix is UNKNOWN; do not infer them from Lexicon's domain/type/attribute taxonomy or other data classes.

Do not create parallel stores, indexes, registries, schedulers or runtime roles. Trace and, if later authorized, extend the existing canonical paths and consumers. This section is a navigation/translation note, not a new authority source or production implementation claim.
