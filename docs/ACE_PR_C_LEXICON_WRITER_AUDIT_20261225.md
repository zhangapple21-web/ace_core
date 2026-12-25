# ACE PR-C — Lexicon Writer Inventory Addendum
Date: 2026-12-25
Audit base: `main` at `05b4de434e01c3c90e3fe0d186167ae3b66c6294`
Parent audit: `docs/ACE_PR_C_PRODUCTION_CALL_GRAPH_AUDIT_20261225.md`, §9.23
Status: READ_ONLY_SOURCE_AUDIT / REVIEW_REQUIRED
Scope: Lexicon writers, their production reachability, and reader-side epistemic handling. No production code, runtime data, or main branch changed.

## 1. Executive result

The bounded default-branch search found four direct `Lexicon.add_concept()` writer modules:

1. `core/task_roles.py` — Guardian principle-labelled writes (covered in parent audit §9.23; highest authority-boundary risk).
2. `core/concept_miner.py` — recurrence/score-based term extraction from EcoLayer content.
3. `core/disk_scanner.py` — structural JSON-key vocabulary extraction during local disk scans.
4. `core/web_scout.py` — legacy external-repository concept writer, behind an explicit opt-in and currently API-incompatible with the canonical Lexicon method.

This is a bounded source search, not a proof that no dynamic/reflection-based writer exists. No fifth direct writer was found in the inspected search results.

The central distinction is important: Guardian can write principle-labelled concepts that appear authoritative; ConceptMiner and DiskScanner mostly discover vocabulary/structure. All three successful direct writers nevertheless persist into the same Lexicon schema, which has no candidate/verified epistemic field. The shared readers therefore cannot distinguish a discovered term from an independently validated principle unless some separate convention is carried outside the Lexicon record.

## 2. Writer inventory

### 2.1 Guardian — principle-labelled semantic write

See parent audit §9.23. The daemon invokes Guardian before the later Outcome Receipt staging block. Guardian can write categories `核心原则` / `治理原则` with source `guardian:<task_id>` and a `[Guardian-axiom]` / `[Guardian-constraint]` definition prefix. The Lexicon schema does not encode that this is merely a proposal.

Disposition: `SOURCE_VERIFIED_SEMANTIC_WRITE_GAP`. This remains the highest-priority authority-boundary issue.

### 2.2 ConceptMiner — EcoLayer-derived term writer

**Sources:** `core/concept_miner.py`, `ace_daemon.py`.

- `AceDaemon.__init__` constructs `ConceptMiner(self.lexicon)`; the component is part of the daemon object graph.
- The daemon's EcoLayer mining action calls `_mine_concepts_from_eco()`; that method extracts text chunks from the Eco result and calls `self.concept_miner.batch_mine(..., source=f"eco:{layer}", max_total_concepts=DAILY_BUDGET["concept_extraction_budget"])`.
- `batch_mine()` joins the entries and calls `mine_concepts()` with `min_occurrence=2` and `auto_add=True`.
- `mine_concepts()` writes a term when `auto_add` is true and the candidate score is at least 55. The record uses a guessed category/definition, related-term matches, source `concept_miner:<source>`, and the candidate score as importance.
- No Outcome Receipt, independent verifier, counterexample resolution, or second-similar-task behavior receipt is checked in this writer path.

**Meaning:** this is a real, daemon-reachable vocabulary-growth path when an EcoLayer source is discovered and mined. It is not a verified-knowledge promotion path. Recurrence and a heuristic score are discovery signals, not independent evidence of truth.

**Disposition:** `SOURCE_VERIFIED_TERM_DISCOVERY_WRITER`; epistemic status is absent from the stored Lexicon record. Do not disable ordinary term extraction merely because Guardian has a separate principle-write defect; repair the shared status/reader contract without collapsing vocabulary discovery into fact promotion.

### 2.3 DiskScanner — local structural JSON-key writer

**Sources:** `core/disk_scanner.py`, `ace_daemon.py`.

- The daemon constructs `DiskScanner(self.identity, self.lexicon, self.memory_gateway)`.
- The daemon's scan-target selection includes a bounded `disk_scan` action, capped by `DAILY_BUDGET["disk_scan_paths"]`; the action calls `self.disk_scanner.scan_path(..., max_depth=3, max_files=150, ...)`.
- For eligible local files, `scan_path()` reads content for indexing. For JSON inputs, `_analyze_json_file()` inspects top-level keys, filters generic terms, and proposes keys matching simple naming patterns.
- The scanner writes each new structural key through `Lexicon.add_concept()` with category `考古发现`, source `disk_scanner:json`, and importance 60.
- The same scan also writes a summary to the existing MemoryGateway. It is not a write into the long-term Experience `axiom/constraint` tiers.
- The code's declared intent is read-only with respect to source files; the side effects are in the Lexicon and memory index.

**Meaning:** this is a real daemon-reachable writer when an authorized scan target contains an eligible JSON file. A JSON key can be a schema term, implementation field, or arbitrary data label; its presence alone does not establish a semantic concept or principle.

**Disposition:** `SOURCE_VERIFIED_STRUCTURAL_VOCABULARY_WRITER`; no independent validation gate is present, but the writer's purpose is structural discovery. Preserve the scanner's useful indexing function while making the source/epistemic class visible to consumers.

### 2.4 Legacy WebScout — disabled-by-default external writer with an API mismatch

**Sources:** `ace_daemon.py`, `core/web_scout.py`, `core/lexicon.py`.

- The daemon sets `legacy_web_scout_enabled` from `runtime.allow_legacy_web_scout`, defaulting to `False`. Construction of the legacy `WebScout` is conditional on that flag; its `scout()` call is also guarded by the initialized instance and the local-findings branch.
- The daemon separately constructs `GovernedExternalMiner` for the newer external-learning path. That is a distinct component and must not be confused with the legacy `core.web_scout.WebScout`.
- The legacy scout's `_deposit_concepts()` calls `self.lexicon.add_concept(name=..., category=..., description=..., tags=..., metadata=...)`.
- The canonical `Lexicon.add_concept()` signature requires `definition` and accepts `related`, `examples`, `source`, and `importance`; it does not accept `description`, `tags`, or `metadata`.
- The legacy scout catches all exceptions around that call and silently continues. With the canonical Lexicon implementation inspected at this audit base, this call raises a signature `TypeError`; the legacy path therefore cannot successfully add concepts through this call as written.
- The legacy scout can still attempt its separate MemoryGateway deposit and TaskPool research-task creation after the concept writer catches the exception. Those are distinct effects and do not prove successful Lexicon insertion.

**Meaning:** do not claim that legacy WebScout is actively writing concepts. Its configuration default is off, live configuration was not inspected, and its concept writer is source-level incompatible. Conversely, do not claim the newer `GovernedExternalMiner` is this same WebScout class.

**Disposition:** `LEGACY_OPT_IN_DISABLED_BY_DEFAULT / LEXICON_WRITER_API_INCOMPATIBLE`. Do not repair or enable this legacy path as part of the current audit; first determine whether the operator still wants it. Keep the newer governed external path separate.

## 3. Lexicon record and consumer contract

**Source:** `core/lexicon.py`, `core/base_worker.py`, `core/task_roles.py`, `core/memory_index.py`.

The current `Lexicon.add_concept()` stores only:
- `name`
- `definition`
- `category`
- `related`
- `examples`
- `source`
- `first_seen`
- `importance`

It is append-only by name: an existing name returns `False`; the record is not updated in place. The schema has no `epistemic_status`, `candidate_state`, `receipt_id`, `source_task_id`, or verification lineage field.

The inspected readers consume concepts without an epistemic filter:
- `BaseWorker` / `ResearchWorker` call `get_concept()` and expose matched concept names in task outputs.
- Task-role logic reads concept definitions/relations for task classification and routing hints.
- `MemoryIndex.add()` calls `Lexicon.classify()` for every inserted memory and stores the top five matched concepts as `related_concepts`; discovered/unverified vocabulary can therefore influence later memory associations.
- `DiskScanner.scan_path()` also calls `Lexicon.classify()` to derive file categories and tags.
- `MemoryIndex` uses `get_concept()` when constructing concept-graph nodes.
- `LocalArchaeologist._is_structure_known()` uses `get_concept()` for exact matches, then attempts a bounded `Lexicon.search(..., limit=3)` lookup. The canonical `Lexicon.search()` accepts only `keyword`, so the `limit` argument raises `TypeError`; the broad exception handler silently skips that search fallback and proceeds to MemoryIndex title matching. This is a source-verified reader API mismatch, not evidence that the daemon crashes.
- `Lexicon.classify()`, `search()`, and `list_concepts()` return records based on match/category/importance, not verification state.

Because the schema has no epistemic state, readers cannot enforce a rule they cannot observe. A source prefix such as `guardian:` or `concept_miner:` is provenance text, not a typed authorization contract. The missing status is not confined to one display path: it can flow into memory associations, file classification, task hints, and structure-absorption decisions.

## 4. Risk ranking

| Writer | Production reachability | Current admission signal | Main risk |
|---|---|---|---|
| Guardian | Daemon lifecycle | Evidence-count heuristics + protocol packet checks | Principle-labelled proposal becomes shared semantic vocabulary before receipt-backed admission |
| ConceptMiner | EcoLayer mining action | Occurrence threshold + heuristic score | Repeated terms may be mistaken downstream for settled concepts |
| DiskScanner | Bounded daemon scan action | JSON key shape + novelty against existing vocabulary | Data/schema keys may be overinterpreted as concepts |
| Legacy WebScout | Explicit opt-in; default false | External novelty/relevance filter | Currently cannot add Lexicon concepts due call signature mismatch; other side effects remain distinct |

## 5. Minimal repair boundary

Do not add a second Lexicon, parallel concept registry, receipt system, or promotion pipeline.

1. Preserve the existing Lexicon as the canonical semantic vocabulary substrate.
2. Decide and document whether Lexicon is vocabulary-only or also a projection of authoritative principles. Category labels such as `核心原则` must not silently imply verified epistemic status.
3. Reuse existing source/provenance and Outcome Receipt contracts. Where a concept is only discovered, preserve it as a candidate/discovered vocabulary item rather than an authoritative rule.
4. If the existing Lexicon schema is extended, make the status explicit and ensure every relevant reader either filters by status or carries that status into the task context. A field added only at write time but ignored by readers is not a repair.
5. Keep Guardian's principle promotion behind the existing receipt-backed admission path. Do not let the Guardian proposal path write an authoritative principle before that gate.
6. Keep ConceptMiner and DiskScanner discovery functional, but classify their output as discovered/unverified vocabulary unless separately validated.
7. Leave legacy WebScout disabled unless an operator explicitly chooses to revive it. If revived, repair its call contract and add a test; do not conflate it with GovernedExternalMiner.

## 6. Suggested acceptance tests

- A Guardian `axiom` / `constraint` proposal without a current VERIFIED receipt cannot appear as an authoritative Lexicon principle.
- ConceptMiner can still extract a candidate term, but its stored/read status remains discovered/unverified until the existing validation route admits it.
- DiskScanner can still index JSON structure and record a discovered key without presenting that key as a verified principle.
- BaseWorker, TaskRoles, MemoryIndex graph construction, classify/search/list, and all other readers preserve or enforce epistemic status consistently.
- Same-name append-only behavior does not silently freeze an unverified candidate forever; any promotion/update semantics must be explicit, auditable, and backward compatible.
- Legacy WebScout's current API mismatch is covered by a regression test; default-off behavior remains unchanged.
- No new writer or reader bypass is introduced, and normal TaskPool → Validator → Guardian lifecycle remains intact.

## 7. Evidence limits

- Source inspected at the stated `main` SHA; no live daemon/config/runtime host was accessed.
- `allow_legacy_web_scout` live value is UNVERIFIED; only the code default is verified.
- The daemon's presence and source-level call sites establish wiring/reachability, not that a particular scan or EcoLayer action ran successfully on the user's current host.
- The bounded search found four direct writer modules; dynamic writes and external runtime scripts are outside this bounded pass.
- No code, Lexicon data, host runtime files, or main branch were modified.

**Disposition:** `SOURCE_VERIFIED_WRITER_INVENTORY_COMPLETE_FOR_BOUNDED_SEARCH`. Guardian remains the highest-priority authority boundary; ConceptMiner and DiskScanner are legitimate discovery writers that need an epistemic reader contract; legacy WebScout is default-off and source-level incompatible at the Lexicon call.


## 8. Canonical Lexicon startup recovery — fail-open data-loss hazard

A further source-level review found a distinct mutation path inside the canonical `Lexicon` constructor itself. This is not a fifth external writer module; it is a startup/bootstrap path that can overwrite the canonical store.

**Source:** `core/lexicon.py`, `ace_daemon.py`.

The sequence is explicit:

1. `AceDaemon.__init__()` constructs `Lexicon(self.data_dir, self.identity)` during daemon startup.
2. `Lexicon.__init__()` initializes empty in-memory maps and calls `_load()`.
3. `_load()` checks whether `lexicon.json` exists, attempts JSON parsing and assigns `concepts/categories`; any exception is swallowed by a broad `except Exception: pass`.
4. After `_load()`, the constructor checks only `if not self._concepts`; it does not distinguish a genuinely new store from an existing unreadable, malformed, missing-key, or valid-but-empty store.
5. `_bootstrap_seed_concepts()` replaces the in-memory maps with the fixed seed set and calls `_save()`.
6. `_save()` opens the canonical `lexicon.json` with mode `w`, truncating and replacing its contents.

**Impact:** if an existing canonical Lexicon file is unreadable/corrupt, has no `concepts` key, or contains an empty concepts mapping, ordinary daemon startup can silently replace the file with the bootstrap seed vocabulary. There is no backup, quarantine, recovery receipt, or explicit operator confirmation in this path. This is a startup-time data-loss hazard, not a hypothetical external call site.

A genuinely absent file may reasonably need initial bootstrap. The defect is that the implementation treats *absence*, *valid empty state*, and *failed load of an existing canonical store* as the same condition.

**Evidence limits:** this is a deterministic source-level control-flow finding. No live host file was read, no corruption was injected, and no overwrite was executed. The bounded search did not find a dedicated test covering corrupt-existing-Lexicon preservation or fail-closed startup.

**Disposition:** `SOURCE_VERIFIED_CANONICAL_STORE_BOOTSTRAP_OVERWRITE_RISK` — higher priority than ordinary vocabulary writer status because it can replace an existing canonical store during initialization.

### Minimal safe repair boundary (not implemented)

- Distinguish `MISSING`, `VALID_EMPTY`, `VALID_NONEMPTY`, and `LOAD_ERROR` explicitly.
- Permit automatic seed bootstrap only for a confirmed first-run missing store, or an explicitly authorized empty-store initialization path.
- For an existing file that cannot be parsed or validated, fail closed: preserve bytes, surface a structured degraded state, and require a separately governed recovery action.
- Never silently rewrite the canonical store after a load exception.
- Add tests proving malformed JSON, unreadable files, missing `concepts`, and empty concepts do not overwrite an existing file; separately test first-run bootstrap.
- Reuse existing backup/recovery governance; do not create another Lexicon or parallel recovery registry.

## 9. Bounded whole-store mutation cross-check

The following nearby components were checked to avoid misclassifying every Lexicon path reference as a writer:

- `KnowledgeRevision` reads Lexicon for total counts but its revision executor only updates Experience and Evolution records. It has no Lexicon mutation branch. Bounded search found no production constructor/call site for `KnowledgeRevision`; it is not a current Lexicon writer.
- `Governor.evaluate()` reads canonical Lexicon data during novelty/dedup checks and writes its own governance decision record. The inspected implementation does not write the Lexicon store.
- `ConceptHealthMonitor`, `CivilizationStatus`, and `EntropyMonitor` read Lexicon data to produce reports/metrics; they do not mutate the canonical Lexicon.
- `SimilarityEngine` reads Lexicon concepts for similarity analysis; it does not write the canonical store.
- `ArchaeologyExporter.export_lexicon()` writes a snapshot under the configured mine-seed export target, not the canonical runtime Lexicon path. This is an export side effect, not a canonical writer.
- `MengpoAutoTrigger` and `MengpoRuntime` remain the two separately audited dormant/unwired direct-store deletion implementations.

This cross-check is source/search bounded. It does not prove the absence of dynamically loaded scripts or external host processes.
