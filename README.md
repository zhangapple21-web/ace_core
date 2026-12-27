# ACE Core — Continuity Runtime & Governance

> This repository carries the current ACE runtime and its governed engineering assets within a longer-lived digital ecology. The ecology is the continuity-bearing whole; the name ACE, its runtime, repositories, models, providers and devices are replaceable forms or carriers—not the immutable root of that whole.

## Start here

**Mandatory first read for an AI / engineer:** [Operating manual](AGENTS.md). It defines the startup order and authority boundary.

Next, load the [Constitution hierarchy](00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md) before interpreting any lower-level rule. Then use the [ACE AI Navigation Index](docs/ACE_AI_NAVIGATION_INDEX.v1.md) as a pointer map—not as another authority or a full-context prompt.

Read in this order:

1. [Operating manual](AGENTS.md) — mandatory work discipline, stewardship and entry rules.
2. [Constitution hierarchy](00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md) — the single L0–L6 authority registry; resolve it before lower-level interpretation.
3. [AI Navigation Index](docs/ACE_AI_NAVIGATION_INDEX.v1.md) — pointers to the minimum relevant sources; do not bulk-load the repository.
4. [Cognitive charter](00_ROOT/COGNITIVE_CHARTER.md) and [Mirror Constitution](00_ROOT/ACE_MIRROR_CONSTITUTION.v1.md) — cognitive continuity and non-transferable boundaries.
5. [Architecture](00_ROOT/ARCHITECTURE.md) — current runtime/ecology boundaries and data flow; note dated or conflicting claims.
6. [Protocol index](04_PROTOCOLS/PROTOCOL_INDEX.md) — applicable protocol lineage and implementation pointers.
7. [Source of truth](SOURCE_OF_TRUTH.md) and [current state](CURRENT_STATE.md) — dated operational claims; revalidate against code and current refs.
8. [Recovery map](recovery/ACE_RECOVERY_MAP.md) and [repository map](recovery/REPOSITORY_MAP.md) — dated recovery/asset guidance; check pinned refs before use.

The index is a navigation aid, not a new authority, dictionary, registry, runtime or memory store. If it conflicts with a registered normative source or actual implementation, preserve the discrepancy and follow the existing governance path.

## Runtime entry points

- CLI: `ace.py`
- Modern daemon composition: `ace_daemon.py` (`AceDaemon`)
- Runtime orchestration: `core/ace_start.py`
- Task lifecycle authority: `core/task.py` (`TaskPool`)
- Active production memory facade: `core/memory_gateway.py` → `core/memory_index.py`
- Root hierarchy implementation: `core/constitution_hierarchy.py`

Common commands from a prepared checkout:

```bash
# Read the current TaskPool/runtime snapshot; this alone does not prove daemon liveness.
python ace.py status

# Inspect the daemon decision path without requesting persistent service.
python ace.py daemon --dry-run

# Start the persistent daemon only when the operator has explicitly authorized it.
python ace.py daemon --serve
```

The current CLI rejects the legacy `test`, `lexicon`, `mem`, `scan`, and `scan-fragments` commands. Do not use old v0.1 command examples as current instructions. Follow the Navigation Index for the actual tests, recovery flow and command caveats.

## Important distinctions

- Source present ≠ production path wired.
- Protocol documented ≠ runtime enforcement proven.
- PR branch ≠ merged mainline.
- Remote Git verified ≠ local checkout tested.
- `status` output ≠ live daemon proof.
- Health check ≠ continuity proof.
- Candidate knowledge ≠ validated rule or execution authority.

Preserve evidence grades such as `SOURCE_VERIFIED`, `DOC_ONLY`, `HISTORICAL`, `PR_CANDIDATE`, `NOT_PROVEN`, `LOCAL_ONLY` and `UNKNOWN`. Do not upgrade claims without the corresponding source, caller, test, runtime or receipt evidence.

## Recovery

The recovery tooling is under `recovery/`. Before using it, inspect:

- `recovery/ACE_RECOVERY_MAP.md`
- `recovery/REPOSITORY_MAP.md`
- `recovery/MISSING_HUMAN_REQUIRED.md`
- `recovery/restore_from_remote.py`
- `recovery/bootstrap.py`

**Important:** the currently inspected restore script pins `core/daemon-lifecycle-resilience-20260912`, while GitHub's default/protected branch is `main`. The two refs differ by five commits. This mismatch must be resolved by a verified recovery drill; do not silently switch the pin or restore over an existing checkout. The recovery dependency lock is a bounded test-set lock, not a complete system dependency manifest.

## Historical material

The previous v0.1 root README is preserved at [08_ARCHAEOLOGY/README_RUNTIME_V0_1_HISTORICAL_20260906.md](08_ARCHAEOLOGY/README_RUNTIME_V0_1_HISTORICAL_20260906.md). It remains historical evidence; its old directory diagram and CLI examples are not current operating guidance.
