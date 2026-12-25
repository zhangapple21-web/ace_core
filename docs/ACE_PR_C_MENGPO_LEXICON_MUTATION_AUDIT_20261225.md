# ACE PR-C — Mengpo / Lexicon Mutation Boundary Addendum
Date: 2026-12-25
Audit base: main at 05b4de434e01c3c90e3fe0d186167ae3b66c6294
Related audit: ACE_PR_C_LEXICON_WRITER_AUDIT_20261225.md
Status: READ_ONLY_SOURCE_AUDIT / DELETION_AUTHORITY_NOT_GRANTED
Scope: Direct Lexicon-file mutation and Mengpo implementation reachability. No production code, runtime data, or main branch changed.

## 1. Executive finding

The statement "Lexicon.add_concept() is append-only" is accurate for that method, but it must not be generalized to "the Lexicon file has no removal path."

The repository contains two distinct direct-store mutation implementations:

1. MengpoAutoTrigger (core/governance/mengpo_auto.py) can back up, archive, remove concepts from the Lexicon JSON, and rewrite the categories. It has **zero production call sites**; ops/test_mengpo_never_runs.py::test_the_auto_trigger_has_no_call_sites explicitly pins that fact.
2. MengpoRuntime (core/governance/mengpo_runtime.py) implements a newer substitution-gated, transactional removal path for Lexicon and legacy Experience records. It is also **deliberately unwired from AceDaemon**; ops/test_mengpo_never_runs.py::test_mengpo_runtime_stays_unwired_until_rollback_gate_is_accepted asserts the daemon has no import or name reference to it.

The current daemon's _run_memory_governance_probe() invokes the older MengpoMemoryDecay.forget() only as a liveness/archive probe. The accompanying test proves that it writes a Graveyard tombstone while leaving the source body untouched and affected_items empty. Daemon result metadata explicitly says production_integration: False and probe_only: True.

Therefore:
- Current production source does not establish an automatic Lexicon deletion path.
- A dormant destructive implementation exists and must be treated as unapproved, not as a live feature.
- The newer runtime's isolated tests do not grant it daemon deletion authority.
- Lexicon's append-only API contract and whole-store mutation boundary are separate questions.

## 2. Legacy MengpoAutoTrigger — direct file rewrite, not wired

**Source:** core/governance/mengpo_auto.py, ops/test_mengpo_never_runs.py.

The class has a complete trigger/cleanup design:
- trigger thresholds based on new-concept count, pollution rate, daily low-activity hour, and high-pollution count;
- backup-first behavior;
- a Graveyard archive for selected concepts;
- direct construction of a filtered clean_concepts mapping;
- reconstruction of category lists;
- rewrite of the canonical Lexicon JSON through _save_lexicon().

This is not merely a tombstone writer: if invoked, run_cleanup() removes selected concepts from the JSON store after backup/archive.

However, the repository test searches Python source for constructor/import invocations and asserts that no MengpoAutoTrigger call site exists. The component is defined but not wired into the daemon or another production caller.

**Disposition:** DORMANT_DIRECT_LEXICON_MUTATOR / NO_PRODUCTION_CALL_SITE. Do not call it or wire it as a quick fix. Its heuristic pollution scoring is not equivalent to source-backed substitution, independently approved forgetting, or an owner-authorized deletion decision.

## 3. MengpoRuntime — newer transactional deletion candidate, deliberately unwired

**Source:** core/governance/mengpo_runtime.py, ops/test_mengpo_runtime.py, ops/test_mengpo_runtime_rollback_gate.py, ops/test_mengpo_never_runs.py.

The newer runtime has materially stronger mechanics:
- bounded run and daily caps plus cooldown;
- canonical workspace path checks;
- strict input/store shape checks and identity uniqueness;
- exact payload comparison against current canonical records;
- substitution assessment (superseding artifact, structured MemoryLine, or later absorbed artifact);
- a transaction journal and exclusive cross-thread/process lock;
- atomic writes and before-image recovery;
- reversible Graveyard records carrying the original payload.

Its implementation can remove a Lexicon or Experience record when the candidate passes its substitution/pollution assessment. This is a real deletion-capable implementation, not merely a tombstone.

But the current source/test boundary is explicit:
- The daemon has no MengpoRuntime import or name reference.
- The static AST test asserts that the runtime remains outside the daemon until the rollback/governance gate is accepted.
- The test module's own contract says there is no authorized canonical-store deletion owner and that independent recovery, governance, and daemon-evidence review remain outstanding.

The runtime tests establish isolated behavior and rollback properties for their fixtures. They do not establish operator authorization, production call reachability, real host data compatibility, or independent governance acceptance.

**Disposition:** TRANSACTIONAL_DELETION_CANDIDATE / DELIBERATELY_UNWIRED / AUTHORITY_NOT_GRANTED. Preserve the implementation and its tests as an asset; do not wire it into the daemon or grant it access to production stores as part of this audit.

## 4. Current daemon probe — tombstone/liveness only

**Source:** ace_daemon.py::_run_memory_governance_probe, core/governance/mengpo.py, ops/test_mengpo_never_runs.py.

The daemon constructs a stable ForgettingCandidate(id="cycle-probe", artifact="ACE_CYCLE_GOVERNANCE_PROBE", artifact_type="research_probe", ...) and calls MengpoMemoryDecay.forget() against the governance Graveyard/decision paths.

The test test_forget_writes_a_tombstone_but_leaves_the_body proves:
- a tombstone is written;
- the record action is forget;
- affected_items is empty;
- the source artifact remains in its store.

The daemon's returned probe metadata states production_integration: False and probe_only: True. This is an archive-path liveness check, not production memory deletion or autonomous forgetting.

**Disposition:** PROBE_ONLY_TOMBSTONE. Do not report this as successful removal or as evidence that the production Lexicon is being pruned.

## 5. Authority and integration boundary

No new deletion path should be introduced while resolving the Lexicon epistemic-status issue.

Before any future production forgetting integration, the existing governance must explicitly answer:
1. Who is the authorized deletion owner/steward for canonical Lexicon and Experience stores?
2. What exact source-backed substitution evidence is sufficient, and who independently verifies it?
3. How are core identity, root principles, protected MemoryLines, provenance, and dependent references preserved?
4. What is the rollback authority and how is a failed/partial transaction recovered on the actual host?
5. What is the operator's explicit authorization scope, including which store classes may be mutated?
6. How does the runtime prove it is operating on the current canonical store rather than a stale copy or fixture?

Until those gates are accepted, the only safe classification is:
- MengpoAutoTrigger: dormant legacy mutator, no production caller;
- MengpoRuntime: stronger deletion candidate, deliberately unwired;
- MengpoMemoryDecay: current daemon probe, tombstone-only;
- Lexicon.add_concept(): append-only by name at the method boundary.

## 6. Evidence limits

- All findings are source/test-level at the stated main SHA.
- No actual host Lexicon, Experience store, Graveyard, or daemon process was inspected.
- No live deletion/cleanup was executed.
- Isolated tests are evidence only for the exact fixture behavior they exercise.
- No code, runtime artifact, store file, or main branch was modified.

**Disposition:** SOURCE_VERIFIED_MENGPO_AUTHORITY_BOUNDARY. The deletion-capable assets are preserved but remain unapproved for production integration.
