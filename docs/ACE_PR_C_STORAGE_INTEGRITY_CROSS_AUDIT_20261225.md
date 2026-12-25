# ACE PR-C — Cross-Store Integrity & Receipt Boundary Audit
Date: 2026-12-25
Status: READ_ONLY_AUDIT / REVIEW_REQUIRED
Audit base: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294`
Scope: source-level review of selected persistent stores and receipt lifecycle. No runtime execution, live-host reads, corruption injection, data mutation, or production wiring.

## 1. Executive findings

1. **MemoryIndex's previously documented silent-empty overwrite near miss is fixed on the audited main revision.** The current loader raises `MemoryIndexIntegrityError` for unreadable or malformed canonical index data; writes use a same-directory fsynced temporary file plus atomic replace, and failed append persistence rolls back the in-memory append. The existing `memory_index_fail_closed_review_20260928.json` records 6,979 entries in the rehearsal baseline, no observed production data loss, 34 focused tests passed, and no production integration/authorization for the rehearsal.
2. **FragmentIndex retains the same class of silent-empty fallback and is production-instantiated.** Its loader catches every exception and resets the in-memory index to `{}`. Its next successful `mark_seen()` or `mark_archaeologized()` writes that reduced map through a temporary file and replaces the canonical index. The daemon constructs this store and the production FileScanner calls those writer methods. A corrupt or unreadable existing fragment index can therefore be replaced by a partial index on the next write. This is a source-level overwrite risk; no live corruption or actual data loss was observed.
3. **ExperienceDeposition has mixed durability properties.** Individual experience records are written through a same-directory temporary file, fsync, and atomic replace. The shared `09_KNOWLEDGE/index.json`, however, is read without recovery handling and written directly with mode `w` by `_save_index()`. A malformed index fails closed by raising during lookup (availability/discoverability risk); a process interruption during an index rewrite can leave a truncated index. The per-tier experience files remain separate records and are scanned as a fallback only after `_load_index()` succeeds. No automatic verified restore or index rebuild path was established in this bounded review.
4. **TaskPool's primary task records are more strongly protected than its derived index.** Task records use a fsynced temporary file and atomic replace. Startup recovery rebuilds `task_index.json` from status-directory task records. The index loader itself returns an empty structure on parse/read failure, but constructor recovery rebuilds the derived index before ordinary use. This is not equivalent to losing canonical task records. The rebuild writes the derived index directly and skips malformed individual task files; those files are not deleted by this index rebuild.
5. **OutcomeReceiptRecorder.verify() is a receipt-construction primitive, not an independently governed verifier service.** It attaches a `VERIFIED` object to the in-memory task; it does not persist the task itself. Its caller supplies the verifier name, refs, and independent-group count. The method does not require a non-empty verifier identity, deduplicate evidence refs, bind the verified receipt to the task's current result hash, or authenticate that the named verifier is authorized. The verified receipt schema emitted here has no `result_sha256` field. Bounded source search found test/fixture calls but no direct daemon production call to `outcome_receipt_recorder.verify()`; this does not rule out an external/manual workflow outside the searched repository paths.
6. **The consumer-side ExperienceDeposition gate checks receipt status plus minimum counts, not verifier identity or result binding.** It checks `status == VERIFIED`, at least two groups, and at least two non-empty refs. It then copies verifier/time/result/verification refs into the experience verification metadata. It does not independently require a non-empty verifier, compare receipt.task_id to the current task, or verify a result hash. This is a contract-strength gap, not proof that an invalid receipt has entered canonical production knowledge. The gap is consumer-specific: `PolicyCardStore.project()` separately rejects a receipt whose `task_id` differs from the task, and `ops/test_policy_feedback.py::test_rejects_receipt_bound_to_a_different_task` covers that policy-card consumer. Do not generalize the ExperienceDeposition finding to every receipt consumer.

## 2. Store-by-store findings

### 2.1 MemoryIndex — fixed near miss, verified by repository evidence

Current source:
- `core/memory_index.py::MemoryIndex._load()` raises `MemoryIndexIntegrityError` on read/parse/shape/entry errors.
- `_save()` writes to a same-directory temporary file, flushes/fsyncs, then calls `os.replace()`.
- `add()` removes the in-memory append if persistence fails.

Historical receipt:
- `08_GOVERNANCE/evidence/memory_index_fail_closed_review_20260928.json`
- `status = FIXED_AND_TESTED_NEAR_MISS`
- `review_type = NEAR_MISS_NO_CONFIRMED_PRODUCTION_DATA_LOSS`
- rehearsal baseline: 6,979 entries; production source unchanged; no observed production data loss.
- focused tests: 34 passed; self-healing regression: 2 passed.
- receipt explicitly says production integration was false and execution was not authorized.

Assessment: do not re-open this as an unfixed defect or repeat its repair. Treat the historical review as an existing governance receipt. Its stated remaining requirement is a verified restore point after externally corrupted startup; no automatic stale-backup restore is authorized.

### 2.2 FragmentIndex — active silent-empty overwrite risk

Current source:
- `core/fragment_index.py::FragmentIndex._load()` checks file existence, then catches any exception from open/JSON parsing and assigns `self.index = {}`.
- `_save()` writes the current map to `fragment_index.tmp`, then replaces `fragment_index.json`; it does not fsync the temporary file.
- `mark_seen()` and `mark_archaeologized()` call `_save()`.
- `ace_daemon.py` constructs `FragmentIndex(self.base_dir / "02_FRAGMENT_INDEX")` and injects it into the production `FileScanner`.
- `core/file_scanner.py` calls `mark_seen()` for observed-unadmitted, duplicate, churn-cooloff, and pending-scan files, and `mark_archaeologized()` after task creation.
- Existing `ops/test_task_quality_governance.py` covers normal discovery, duplicate handling, and changed-file re-entry; the bounded search did not locate a dedicated corrupt-existing-index preservation test.

Failure path:
1. Existing `fragment_index.json` becomes unreadable or malformed.
2. Constructor silently starts with an empty in-memory map.
3. A later production scan marks any file.
4. `_save()` replaces the canonical index with only the new in-memory entries.
5. Prior fingerprint/status/task-id metadata is lost from the index.

Impact boundary:
- The affected data is the fragment fingerprint/status index, not the original source files or TaskPool task records.
- Loss of prior `task_id`, status, and fingerprint metadata can cause rediscovery, duplicate archaeology attempts, or loss of suppression/cool-off bookkeeping.
- This is a potential overwrite, not observed production data loss. No live host file was inspected or modified.

Minimal repair direction (not implemented):
- Distinguish MISSING / VALID_EMPTY / VALID_NONEMPTY / LOAD_ERROR.
- Only a confirmed missing file may initialize an empty index.
- Existing-file load failure must preserve the original bytes and fail closed or expose an explicit degraded state; no ordinary scan write may replace it.
- Use same-directory fsynced temporary write + atomic replace.
- Add corrupt JSON, invalid top-level shape, and valid-empty preservation tests.
- Reuse the existing store-integrity approach; do not introduce a second fragment index or a parallel recovery service.

Status: `SOURCE_VERIFIED_FRAGMENT_INDEX_SILENT_EMPTY_OVERWRITE_RISK`.

### 2.3 ExperienceDeposition — canonical records vs. shared index

Current source:
- `core/experience_deposition.py::_load_index()` directly parses `09_KNOWLEDGE/index.json`; parse/read errors propagate.
- `_save_index()` opens the index in `w` mode and serializes directly.
- Individual experience records use a separate temporary-file write, flush/fsync, and atomic replace.
- `_find_existing()` loads the shared index before scanning the experience tier directory for a matching source task/type.
- `_persist_lane_only()` also loads the shared index before locating the record.

Assessment:
- A corrupt index does not silently become an empty index; it causes lookup/deposition to fail rather than proceed with an invented empty state.
- Direct index rewrite remains vulnerable to interruption/torn-write corruption.
- Experience JSON records are separate canonical payloads and are not automatically erased by index corruption. However, the normal fallback scan is unreachable if `_load_index()` itself raises.
- The bounded review did not establish an operator-safe index rebuild/restore workflow.

Minimal repair direction (not implemented):
- Preserve fail-closed behavior on existing-index parse/shape errors.
- Make index writes atomic and fsynced, matching the established per-experience record writer and MemoryIndex pattern.
- Add a read-only index reconstruction/validation tool that derives entries from canonical tier files, emits a diff/report, and requires explicit governed replacement. Do not silently rebuild at daemon startup and do not create a second knowledge index.

Status: `SOURCE_VERIFIED_EXPERIENCE_INDEX_TORN_WRITE_AND_RECOVERY_GAP`.

### 2.4 TaskPool — primary task payloads vs. derived task index

Current source:
- `core/task.py::TaskPool._write_task_atomic()` writes task payloads through a unique same-directory temporary file, flushes/fsyncs, then atomically replaces the task file.
- Constructor calls `recover_incomplete_transitions()`; after removing incomplete transition temp files and reconciling duplicate status-directory copies, it calls `_rebuild_index()`.
- `_rebuild_index()` derives `task_index.json` from task files under status directories.
- `_load_index()` returns an empty structure on read/parse failure, and `_update_index()` writes the derived index directly.

Assessment:
- The derived index can be lost/rebuilt without treating task payloads as lost; status-directory task JSON files remain the primary lifecycle records.
- Rebuild skips unreadable/malformed task files rather than deleting them. Their omission from the derived index remains a visibility/reconciliation concern, not a confirmed deletion.
- Direct writes to the derived index can still leave it malformed after interruption, but startup rebuild is an existing recovery path.

Status: `SOURCE_VERIFIED_DERIVED_INDEX_REBUILD_PATH`.

## 3. Outcome Receipt — verifier and persistence boundary

Current source:
- `OutcomeReceiptRecorder.stage(task)` attaches a pending receipt to `task.outputs`; it does not persist the task.
- `OutcomeReceiptRecorder.verify(...)` attaches a verified receipt to `task.outputs`; it does not persist the task.
- Verified receipt fields include task id, timestamp, caller-supplied verifier string, result/verification refs, evidence refs, independent-group count, and `production_integration=false`.
- The verified receipt emitted by this method does not include a result hash.
- The method checks that result/verification refs are non-empty and that at least two evidence refs and two groups are supplied. It does not validate verifier identity or source independence itself.
- `ExperienceDeposition._verification_state()` checks the VERIFIED status and minimum counts. It does not authenticate verifier identity or bind the receipt to the current task result.
- A separate consumer, `PolicyCardStore.project()`, rejects a receipt bound to a different task; its focused regression test is present. That guard does not change the weaker checks in `ExperienceDeposition` or authenticate the verifier.
- Bounded search found test/fixture calls to `verify()`, including `ops/test_outcome_receipt.py` and `ops/test_policy_feedback.py`; no direct production call to `self.outcome_receipt_recorder.verify()` was found in the searched daemon/source paths.

Required distinctions:
- **Primitive exists:** yes.
- **Production daemon invokes it:** not established; bounded source search found no direct call.
- **Receipt is persisted:** only if a caller subsequently persists the mutated task through the existing TaskPool lifecycle; `verify()` itself does not persist.
- **Verifier identity is trusted:** not established by the primitive.
- **Evidence independence is true in the world:** not established by a caller-supplied integer or list.
- **Current result is cryptographically bound:** not by the verified receipt emitted here.

Minimal repair direction (not implemented):
- Do not create another receipt protocol or verifier registry.
- Reuse the existing Outcome Receipt contract and define a governed external/manual verifier workflow, including verifier identity/authorization, evidence custody, independence assessment, current task/result binding, and TaskPool persistence.
- Strengthen the existing receipt schema/consumer in place, with backward-compatible handling for legacy receipts.
- Keep all unverified or unverifiable receipts non-promotional; do not infer a real verifier from a non-empty label.

Status: `SOURCE_VERIFIED_RECEIPT_PRIMITIVE_WITHOUT_PROVEN_PRODUCTION_VERIFIER`.

### 3.1 Receipt validation is consumer-specific, not one shared validator

A bounded cross-check found different acceptance rules in existing consumers:

| Consumer | Checks observed | Checks not established in that consumer |
|---|---|---|
| `ExperienceDeposition._verification_state()` | VERIFIED status; at least 2 groups; at least 2 non-empty refs | Task-id match, non-empty verifier, verified timestamp, distinct refs, result hash |
| `knowledge_reuse._verified_receipt()` | VERIFIED status; task-id match; non-empty verifier and timestamp; result/verification refs; at least 2 distinct refs; at least 2 groups | Verifier authentication/authorization; current result hash binding |
| `PolicyCardStore._eligible_receipt()` + `project()` | VERIFIED status; at least 2 distinct refs; at least 2 groups; result/verification refs; task-id match | Non-empty verifier; non-empty verified timestamp; verifier authentication; current result hash binding |
| `DailyGrowthLedger._verified_outcome_receipt()` | VERIFIED status; task-id match; verified timestamp starts with requested day; at least 2 refs; at least 2 groups; result/verification refs | Non-empty verifier; distinct refs; verifier authentication; current result hash binding |

This is not a reason to replace every consumer with a new registry. It is evidence that the same receipt object is interpreted under several local contracts. The canonical contract should be strengthened in place, then existing consumers should converge on a shared validation helper or explicitly document their stricter/narrower purpose. Any change must preserve the existing distinction between execution telemetry and verified reusable outcomes.

## 4. Cross-store classification

| Store | Canonical payload | Load failure behavior | Write durability | Recovery evidence | Assessment |
|---|---|---|---|---|---|
| MemoryIndex | `memory_index.json` | Fail closed with integrity error | fsynced temp + atomic replace | Existing near-miss review and focused tests | Fixed; preserve current guard |
| FragmentIndex | `fragment_index.json` | Silent empty fallback | temp + replace, no fsync | No dedicated corrupt-store test found in bounded search | Active overwrite risk |
| ExperienceDeposition | Tier `EXP-*.json` + shared index | Index parse error propagates | Experience payload atomic; index direct `w` write | No index restore/rebuild workflow established | Torn-index/availability gap |
| TaskPool | Status-directory task JSON; index derived | Derived index empty fallback, then startup rebuild | Task payload fsynced temp + atomic replace; index direct write | Constructor recovery rebuilds index | Primary records protected; derived-index gap |

## 5. Scope, confidence, and non-actions

- Source revision reviewed: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294`.
- The audit is source-level and bounded to the files and call paths listed above.
- No live runtime directories, private user data, production files, or active daemon process were accessed.
- No corruption was injected; no file was overwritten, repaired, restored, or deleted.
- No runtime code, tests, production configuration, main branch, PR state, permissions, or rulesets were modified.
- Search absence is bounded evidence, not proof that no external/manual verifier exists.
- This document proposes no new storage substrate, second receipt system, second TaskPool, or automatic recovery authority.

## 6. Follow-up order

1. Add fail-closed loading and corruption-preservation coverage to FragmentIndex.
2. Make the existing ExperienceDeposition index write atomic and define an explicit, reviewable reconstruction path.
3. Close the existing Outcome Receipt verifier identity/result-binding/persistence contract without adding a parallel protocol.
4. Retain MemoryIndex's existing fail-closed repair and TaskPool's existing canonical-vs-derived distinction; avoid duplicate fixes.
## 7. Follow-up source-path confirmation (2026-12-25)

### 7.1 FragmentIndex risk is on the active daemon path

The production reachability check confirms the risk is not limited to an offline helper:

- AceDaemon constructs FragmentIndex at 02_FRAGMENT_INDEX and passes it to FileScanner.
- The daemon's scan stage calls scan_and_create(..., allow_task_creation=True).
- After a discovered file is admitted, FileScanner calls mark_archaeologized(); other handled paths call mark_seen().
- Both mutation methods call _save(). _save() writes the in-memory map to a temporary file and replaces the canonical fragment_index.json.
- _load() catches every exception and substitutes {}. It does not preserve a distinct LOAD_ERROR state.

Therefore, after an existing index fails to parse, the next scan cycle that handles at least one eligible new/changed path can replace the old index with a map containing only the paths observed after the failed load. If no path is handled, the replacement is deferred; the source does not prove an overwrite occurs on every startup.

The temporary-file replacement reduces the chance of a torn final write, but it does not protect against replacing a valid historical index with a logically incomplete in-memory map. This affects scan history, fingerprints, status and task associations; it does not itself delete source files or TaskPool payloads.

Test coverage cross-check:
- The inspected scanner tests instantiate FragmentIndex for workspace-boundary, path-limit and source-identity behavior.
- The bounded test search did not locate a dedicated test that corrupts an existing fragment_index.json, asserts the original bytes are preserved, and verifies that subsequent writes fail closed. This is a bounded search result, not a claim that no such test exists anywhere in every branch.

Status remains SOURCE_VERIFIED_FRAGMENT_INDEX_SILENT_EMPTY_OVERWRITE_RISK, with production reachability now confirmed.

### 7.2 Experience index failure is fail-closed but recovery is blocked

The more precise failure sequence is:

1. _persist_experience() writes the canonical EXP-*.json record through a temporary file, flush/fsync and atomic replace.
2. It then calls _index_experience(), which loads index.json, mutates the index map and calls _save_index().
3. _save_index() opens the shared index directly in w mode; an interrupted write can leave it truncated or malformed.
4. _find_existing() calls _load_index() before its tier-directory fallback scan. A malformed index raises before the fallback can discover an otherwise intact canonical experience record.

This is an availability/reconciliation gap, not evidence that the canonical experience payload was deleted. The directory scan is a real fallback only when the shared index can first be parsed. No automatic startup repair should be inferred.

### 7.3 Verified receipt persistence and result binding remain caller obligations

The daemon archive path calls stage(task) and then task_pool.update_task(task), so the pending receipt mutation is persisted through the existing TaskPool writer in that path. The verify() primitive itself only mutates task.outputs; it performs no TaskPool write.

The verified receipt currently contains task_id, result_ref, verification_ref, evidence refs and a caller-supplied verifier label, but it does not include the result hash that stage() records for the pending snapshot. It also does not compare result_ref or any supplied digest against the task's current result. A future verifier workflow must therefore bind the verified receipt to the current task result and persist the updated task explicitly; neither property is supplied by verify() alone.

No verifier integration or runtime code was added by this follow-up.


## 4. Follow-up source inventory — FragmentIndex reachability and verifier call sites

Date: 2026-12-25 (follow-up to the initial cross-store pass)

### 4.1 FragmentIndex production reachability

The daemon source at audit base `05b4de434e01c3c90e3fe0d186167ae3b66c6294` establishes the following chain:

```text
AceDaemon.__init__
  -> FragmentIndex(base_dir / "02_FRAGMENT_INDEX")
  -> FileScanner(task_pool, fragment_index, scan_roots=[base_dir.parent])

AceDaemon cycle
  -> file_scanner.scan_and_create(
       max_new=2,
       allow_task_creation=True
     )

FileScanner.scan_and_create
  -> mark_seen(...)             # observed / duplicate / cool-off / pending
  -> mark_archaeologized(...)   # after TaskPool task creation
  -> FragmentIndex._save()
```

This closes an important ambiguity: the daemon does not use the scanner's observation-only mode in this call site. It explicitly enables bounded read-only material task creation (`max_new=2`); the resulting tasks still proceed through the existing Researcher / Validator / Guardian lifecycle. The index persistence risk is therefore reachable from the daemon's normal cycle, not merely from an offline maintenance script.

Additional constructor references found in the bounded repository search include `ops/backfill_topics.py`, `ops/diagnose_semantic_incidents.py`, and test fixtures. The latter do not reduce the daemon reachability finding.

Existing scanner tests cover workspace boundaries, observation-only behavior, path limits, churn cool-off, source identity, and normal discovery/re-entry. The bounded search did not locate a dedicated test asserting that a corrupt or invalid-shape existing `fragment_index.json` is preserved byte-for-byte and blocks ordinary writes. This is a search result, not a proof that no such test exists anywhere outside the indexed search scope.

### 4.2 OutcomeReceiptRecorder.verify call-site inventory

The bounded code search for `OutcomeReceiptRecorder.verify`, `OutcomeReceiptRecorder().verify`, and `outcome_receipt_recorder.verify` found no direct daemon production call. The concrete `OutcomeReceiptRecorder().verify(...)` references returned by the repository index are test fixtures/helpers in:

- `ops/test_policy_feedback.py`
- `ops/test_knowledge_epistemic_gate.py`
- `ops/test_knowledge_reuse_daemon_stage.py`
- `ops/test_knowledge_governance_reuse_merge.py`

The `OutcomeReceiptRecorder.verify()` implementation itself attaches a receipt to the supplied in-memory task object; it does not persist that task. Persistence, when required by a caller, must occur through the existing TaskPool lifecycle. Its current method contract validates non-empty result and verification refs plus minimum evidence-ref/group counts, but accepts caller-supplied verifier identity and independence count without authenticating either.

The repository's `SOURCE_OF_TRUTH.md` describes `OutcomeReceiptRecorder.verify()` as the sole VERIFIED receipt issuer. That is a declared contract. The source inventory above establishes a callable primitive and test use, but does not establish a production verifier service, authenticated human workflow, scheduled verifier, or daemon integration.

### 4.3 Evidence boundary and next question

Keep these states distinct:

| State | Current evidence |
|---|---|
| Receipt constructor exists | SOURCE_VERIFIED |
| Test fixtures can construct VERIFIED receipts | TEST_FIXTURE_VERIFIED |
| A production caller invokes `verify()` | NOT_FOUND in bounded daemon/repository search |
| A governed human/external verifier workflow exists | NOT_PROVEN |
| Verifier identity and evidence independence are authenticated | NOT_PROVEN |
| Verified receipt is durably persisted through TaskPool | Caller-dependent; no general verifier workflow established |

Next audit should inspect only documented operator/manual verification entry points and their authorization/evidence custody. Do not invent a verifier service, infer one from the existence of the primitive, or wire a new production verifier as part of this audit.


## 5. Follow-up — receipt consumer contract divergence

This pass inspected the current implementations of `OutcomeReceiptRecorder`, `ExperienceDeposition`, `PolicyCardStore`, `KnowledgeReuseGate`, and `DailyGrowthLedger`, plus the focused epistemic-gate tests. The result is more specific than a repository-wide statement that "receipt consumers are weak": the consumers enforce different subsets of the same receipt contract.

### 5.1 Issuer primitive

`OutcomeReceiptRecorder.verify()` currently:
- requires non-empty `result_ref` and `verification_ref`;
- requires at least two non-empty evidence refs and at least two caller-supplied independent groups;
- stores the caller-supplied verifier after string normalization, but does not require it to be non-empty or authenticate it;
- does not deduplicate `evidence_refs`;
- attaches the receipt to the supplied in-memory task object and does not persist it;
- emits no `result_sha256` in the VERIFIED receipt (the PENDING stage receipt does record a result hash).

Therefore, the existence of the method is not equivalent to an authenticated verification service. The minimum counts are syntactic checks on caller-supplied assertions, not proof that evidence sources are actually independent.

### 5.2 Consumer matrix

| Consumer | VERIFIED status | Task binding | Verifier / time | Distinct evidence refs + groups | Result / verification refs | Additional constraint |
|---|---|---|---|---|---|---|
| `ExperienceDeposition._verification_state` | Yes | **No** | Copies fields; does not require non-empty | Requires at least 2 refs and 2 groups; does not deduplicate | Copies values; does not require non-empty | Long-term `axiom` / `constraint` downgrade depends on this check |
| `PolicyCardStore._eligible_receipt` + `project` | Yes | **Yes** | Not required by eligibility | Deduplicates refs; requires 2 distinct and 2 groups | Requires both non-empty | Task-bound projection |
| `KnowledgeReuseGate._verified_receipt` | Yes | **Yes** | Requires non-empty verifier and timestamp | Requires 2 distinct refs and 2 groups | Requires both non-empty | Further checks guardian eligibility and traceable archived artifact |
| `DailyGrowthLedger._verified_outcome_receipt` | Yes | **Yes** | Requires verified timestamp to match report day; verifier not checked here | Requires 2 non-empty refs and 2 groups; does not deduplicate | Requires both non-empty | Day-scoped reporting; not an admission writer |
| `OutcomeReceiptRecorder.verify` (issuer) | Creates it | Uses supplied task id | Does not authenticate or require non-empty verifier | Requires 2 non-empty refs; does not deduplicate | Requires both non-empty | Caller-supplied independent group count; no durable persistence |

### 5.3 Existing test coverage and remaining gap

The existing `ops/test_knowledge_epistemic_gate.py::test_single_source_verification_is_not_enough` proves that ExperienceDeposition downgrades a one-group/one-ref receipt to `pattern`. It does not test:
- a VERIFIED receipt whose `task_id` belongs to a different task;
- an empty verifier or missing verification timestamp;
- duplicate evidence refs counted as two;
- malformed `independent_evidence_groups` values;
- a VERIFIED receipt whose result reference points to a different/currently changed task result.

The current tests for PolicyCardStore and KnowledgeReuseGate cover some of these conditions in their own consumer paths. Their protections must not be projected onto ExperienceDeposition by assumption.

### 5.4 Narrow conclusion

The current source supports the following bounded finding:

`ExperienceDeposition` is the weakest identified long-term knowledge consumer because it accepts a VERIFIED receipt without checking task binding, verifier identity, timestamp, or non-empty result/verification refs. The issuer also does not authenticate the verifier or bind VERIFIED to a result hash. Other consumers enforce stronger, but non-identical, subsets.

This is a contract-consistency and evidence-binding gap. It does not prove that forged or mismatched receipts have entered production knowledge. No live data was read or modified, and no production code was changed in this audit.


## 6. Focused test inventory — confirmed coverage boundaries

A direct read of the relevant `ops/` test files confirms:

| Area | Existing focused coverage | Missing in inspected test files |
|---|---|---|
| FragmentIndex / FileScanner | Normal discovery and re-entry; duplicate ordering; own-index exclusion; persistent incident suppression/recovery; workspace boundary; observation-only mode; path length and unreadable subtree handling; churn cool-off | No test in the inspected scanner/index test files that seeds an existing corrupt or invalid-shape `fragment_index.json`, asserts original bytes remain unchanged, and asserts subsequent writes are blocked |
| MemoryIndex | `ops/test_memory_index_recovery.py` explicitly tests corrupt-index fail-closed preservation, failed atomic save, concurrent adds, and self-healing constraints | No need to duplicate this repair for FragmentIndex; reuse its established fail-closed test pattern |
| ExperienceDeposition | Idempotence, deterministic IDs, legacy reuse, record round-trip, archived failure accounting, lane attribution; `ops/test_knowledge_epistemic_gate.py` covers downgrade without receipt, verified path, and one-group/one-ref rejection | The inspected epistemic-gate tests do not cover cross-task receipt binding, empty verifier/time, duplicate refs, malformed group counts, or changed-result binding |
| OutcomeReceiptRecorder | Pending stage is not VERIFIED; issuer accepts a fixture with two refs/groups and attaches receipt to task | No inspected issuer test covers empty verifier, duplicate refs, forged group count, changed result after verification, or durable TaskPool persistence |

This inventory is deliberately scoped to the named source and test files read in this pass. It does not claim that no equivalent coverage exists in every test harness or external validation environment.

### 6.1 Minimal regression tests to request (no implementation in this PR)

1. FragmentIndex corrupt JSON: write sentinel bytes to an existing canonical file; instantiate; assert load reports a degraded/error state, original bytes are unchanged, and `mark_seen` / `mark_archaeologized` cannot replace it.
2. FragmentIndex invalid shape: repeat for valid JSON with a non-object top-level value and malformed record shapes.
3. ExperienceDeposition cross-task receipt: task A carries a VERIFIED receipt whose `task_id` is task B; requesting an `axiom` / `constraint` deposit must not preserve long-term grade.
4. ExperienceDeposition duplicate refs: two identical evidence refs must count as one distinct source, not two.
5. Issuer contract: empty verifier and duplicate refs must be rejected or explicitly represented as non-authoritative; VERIFIED result binding must be stable against task result mutation.
6. Persistence contract: test the existing TaskPool lifecycle explicitly if a verifier workflow is introduced; the receipt primitive alone is in-memory.

These are test requests for a future, separately authorized repair. PR #30 remains a read-only audit document change.
