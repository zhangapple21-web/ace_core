# ACE AI Navigation Index v1

> Status: repository navigation aid; documentation-only.
> Baseline inspected: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294` (2026-12-25).
> This file is **not** a new constitution, lexicon, memory store, runtime, registry, or permission layer.
> Existing authoritative files and production code remain the sources of truth.

## 1. Purpose

Help a newly connected AI or engineer understand the existing ACE repository without reading every file or confusing design language with production behavior.

Use this index to find the right source. Always open the referenced file at the checked-out commit before relying on its contents. If this index and an authoritative source disagree, the authoritative source wins and the discrepancy should be recorded.

## 2. Semantic orientation

The owner-provided distinction for interpreting ACE is:

- **ACE is the ecology**: it provides the environment, common rules, governance, continuity and validation conditions.
- **R1 is a group**: a cognitive group/tradition that can inhabit and interact with an ecology. A group can learn, use, apply, challenge, conflict with, or violate rules; it is not identical to the ecology that hosts it.
- They are different levels and are not competing systems. R1 archaeology is a source of historical experience and design insight, not an instruction to copy R1 wholesale or to replace ACE's independent path.

This is a semantic orientation supplied by the owner. This navigation file does not silently promote it into the L0-L6 constitution registry. Where existing normative documents use different terminology, preserve the discrepancy and seek the existing governance/owner review path rather than silently rewriting either side.

## 3. Authority and evidence: read in this order

| Order | Source | What it governs | Reading rule |
|---|---|---|---|
| 1 | `AGENTS.md` | Operating manual, work boundaries, repository stewardship | Read first; it explicitly points to the hierarchy below. |
| 2 | `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md` | Sole L0-L6 authority registry and conflict rules | Current normative authority map. Same-level conflict is `NEEDS_REVIEW`; do not silently choose. |
| 3 | `core/constitution_hierarchy.py` | Runtime implementation of the constitution hierarchy | Check implementation and its tests before claiming enforcement. |
| 4 | `00_ROOT/ACE_MIRROR_CONSTITUTION.v1.md`, `00_ROOT/COGNITIVE_CHARTER.md`, `00_ROOT/ARCHITECTURE.md` | Root governance and cognitive/architecture descriptions | Normative sources according to the hierarchy, but check dates and known semantic drift. |
| 5 | `04_PROTOCOLS/PROTOCOL_INDEX.md` and the cited protocol | Protocol definitions and lineage | An index entry is not proof of production wiring. Follow its implementation pointer and consumer. |
| 6 | `SOURCE_OF_TRUTH.md`, `CURRENT_STATE.md`, `recovery/REPOSITORY_MAP.md` | Dated state, runtime ownership and recovery notes | Treat as snapshots with dates, not timeless facts. Verify refs and current call sites. |
| 7 | `docs/`, `08_ARCHAEOLOGY/`, `00_ROOT/PRINCIPLES.md` | Design rationale, archaeology, historical material | Distinguish historical reference from current authority and implementation. |
| 8 | PR branches, issue text, task/window text, model output | Proposed changes and working evidence | Candidate material only until reviewed and admitted through the repository's existing process. |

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

## 10. Known entry-point drift recorded on 2026-12-25

The previous `README.md` was titled `ACE Runtime v0.1` and advertised commands that the current CLI explicitly rejects. The recovery guide also pins the older `core/daemon-lifecycle-resilience-20260912` ref while `main` is the current default branch and is five commits ahead.

This pull request refreshes the repository's first-read navigation and preserves the old README text as an explicitly historical snapshot. It does **not** resolve the recovery-ref choice, rewrite root governance, claim the local machine is running, or claim that the Lexicon is already a complete encyclopedia.
