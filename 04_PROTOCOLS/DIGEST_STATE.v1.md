# DIGEST_STATE — External Structure Digestion & Cognitive Inheritance Protocol

- Protocol ID: `ace.digest_state.v1`
- Status: `CANDIDATE / DESIGN BASELINE`
- Authority: subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`
- Scope: external systems, open-source projects, methods, corpora, historical R1/R2 assets, failed experiments, and transferable experience
- Implementation status: **not yet proven as one end-to-end production pipeline**
- Core rule: **extract structure; do not copy authority or packaging**

## 0. ACE Archaeology for Evolution — purpose-level method

**Owner direction (refined 2026-12-27): the continuity-bearing ecology in its present reality is the subject; ACE is the current project/runtime label, and R1 is a historical source.** Archaeology is not the reconstruction of a former system. It is the discovery and transformation of underused structures that can improve ACE's present and future ability to judge, act, learn, and remain continuous.

The six-stage method is the outer purpose-level loop for archaeology. The eight-step DIGEST_STATE contract below remains the detailed digestion procedure for each source or candidate unit; the two are complementary, not competing workflows.

```text
DISCOVER → UNDERSTAND → SMELT → TRANSLATE → IMPROVE → VERIFY
```

1. **Discover** — Find potentially valuable cognitive structures, design ideas, mechanisms, constraints, failure patterns, and counterexamples in historical conversations, code, prompts, records, and design artifacts.
2. **Understand** — Determine what problem a structure addressed, why it may have worked, which preconditions it depended on, what costs or failure modes it carried, and what remains unknown.
3. **Smelt** — Remove incidental shells such as the old project, model, platform, role, implementation language, and narrative packaging. Preserve any context that is causally necessary; smelting must not destroy meaning or provenance.
4. **Translate** — Express the surviving mechanism in structures ACE can understand, address, combine, invoke, and maintain through its existing governed assets and paths. Reuse existing rules, interfaces, chips, memory units, and validation flows; do not create parallel registries or runtimes.
5. **Improve** — Apply the translated candidate to a real, identified ACE capability gap. Historical existence is not a reason to inherit it, and historical complexity is not a reason to reproduce it. Reject, narrow, or defer anything that adds burden without improving ACE.
6. **Verify** — Test the candidate in ACE's actual work context with traceable tasks, changed-condition transfer, counterexamples, failure handling, and rollback. Separate documented design, wired implementation, runtime observation, and demonstrated behavioral improvement.

**Decision rule:** discovery is not inheritance; inheritance is not copying; historical success is not proof of present fitness. A historical structure earns inheritance only when its translated form produces a reviewable improvement in ACE's real behavior under the stated scope.

**Completion criterion:** a useful archive, summary, or candidate is not by itself a completed archaeology result. The work is complete only to the evidence level actually reached: mapped, translated, validated, reused, or behaviorally improved. Do not claim a later level from an earlier one.

## 1. Purpose

Historical assets—including R1/R2 materials, external systems, open-source projects, prior experiments, and ACE's own failed paths—may preserve mechanisms worth examining. None is the current subject or an automatic authority. Their value is determined by whether a carefully translated mechanism can address a real ACE need.

ACE applies an *absorb → distill → address → validate → reuse → feed back* method to those sources. Project names, model names, branding, architecture shells, and historical claims do not become ACE rules merely because they were imported; R1 is one source among many, not the destination of this work.

This protocol defines a digestion contract. It does not create a parallel memory store, scheduler, promotion path, runtime, or governance hierarchy. It must reuse the existing SemanticSeed, evidence/admission, experience, Lexicon, Skill/DNA, persona-routing, KnowledgeReuse, Validator, Guardian, and Archivist paths where those paths are actually wired.

## 2. Eight-step digestion contract

```text
INPUT
  → DECOMPOSE
  → DECUPLE
  → ALIGN_ROOT
  → CANONICALIZE
  → ADDRESS
  → CANDIDATE_AND_VERIFY
  → BEHAVIORAL_INHERITANCE
```

1. **Input without historical performance bias.** Receive the material before defending a previous answer, reputation, model, vendor, or project. Do not argue with the source as a substitute for analysis. This is not blind acceptance: claims remain claims until evidenced.
2. **Decompose.** Split into the smallest useful semantic units: concepts, mechanisms, invariants, constraints, preconditions, effects, dependencies, failure modes, counterexamples, and unresolved questions.
3. **Decouple.** Remove incidental packaging: project shell, vendor/model name, implementation language, branding, narrative style, and environment-specific details. Preserve any detail that is causally necessary; do not strip context that changes meaning.
4. **Align with root intent.** Classify each unit as `ALIGNED`, `PENDING`, `CONFLICTING`, or `REJECTED`, with the governing source and reason. Root alignment is constrained by the Constitution Hierarchy; a digest cannot rewrite a higher authority.
5. **Canonicalize.** Compress each accepted-for-review unit into the smallest independently addressable structure that still preserves its meaning, preconditions, scope, and counterexamples. Do not optimize for brevity at the expense of correctness.
6. **Address and provenance.** Assign or reuse a stable canonical address, schema/version, source reference, immutable source snapshot hash where available, evidence grade, lineage, and supersession relationship. Never erase provenance during decoupling.
7. **Candidate and verification.** Unverified units remain candidates. Record the verification question, expected result, test method, independent evidence, limitations, and reviewer decision. No digest step grants production, task, routing, write, or promotion authority.
8. **Behavioral inheritance.** A unit is not “learned” merely because it was stored, summarized, retrieved, cited, or invoked. For the learning claim, a later comparable task must actually consume the unit and show an attributable change in decision, method, constraint handling, or output. The second comparable-task behavior change is the minimum learning signal; independent evaluation must rule out changed inputs and unrelated causes. If behavior does not change or regresses, record failure and feed it back.

## 3. Canonical unit contract

The following is a **logical contract**, not a claim that a matching production schema already exists. Map it onto existing schemas before adding fields or stores.

| Field | Meaning |
|---|---|
| `canonical_id` | Stable semantic address; reuse an existing identity scheme if suitable |
| `schema_version` | Version of the unit contract |
| `unit_kind` | Concept, mechanism, invariant, constraint, procedure, failure pattern, counterexample, etc. |
| `statement` | Minimal meaning, without losing scope |
| `preconditions` / `effects` | When it applies and what it changes |
| `constraints` / `counterexamples` | Boundaries and known disconfirming cases |
| `root_alignment` | ALIGNED / PENDING / CONFLICTING / REJECTED plus rationale |
| `source_refs` / `source_hashes` | Provenance and source snapshot identity |
| `evidence_grade` | Explicit evidence status; never inferred from confidence or formatting |
| `lineage` / `supersedes` | Parent units, derivatives, and replacement history |
| `verification_plan` | Falsifiable question, method, expected result |
| `state` | Candidate/validated/reused/promoted lifecycle state |
| `behavior_receipts` | Comparable task references and observed behavior deltas |

A canonical unit may refer to larger source material; it must not silently replace or destroy it. Multiple implementations may realize one canonical mechanism. One implementation may realize multiple mechanisms. Do not conflate concept identity, implementation identity, persona identity, task/window identity, and resident identity.

## 4. Lifecycle and promotion semantics

Use the existing governed lifecycle as the state vocabulary where applicable:

```text
OBSERVED → MAPPED → CANDIDATE → VALIDATED → REUSED → PROMOTED
```

- `OBSERVED`: source material exists; no transfer claim yet.
- `MAPPED`: relevant slices and relations have been extracted with provenance.
- `CANDIDATE`: canonical unit is addressable and root-aligned or explicitly pending; verification is outstanding.
- `VALIDATED`: the mechanism passed its stated verification under recorded scope. This alone does not prove learning.
- `REUSED`: a later task consumed the unit with a traceable reference.
- `PROMOTED`: governance accepted it into the appropriate reusable ACE layer after the required evidence and review.

The eight-step digestion process and the lifecycle are complementary, not competing state machines. A source can yield many units with different states. A unit may be rejected while sibling units remain useful. Do not promote a whole source as one indivisible package.

**Learning claim gate:** `PROMOTED` as a reusable reference and “behaviorally learned” are distinct claims. For the latter, require at least two comparable task observations with a traceable consumption event and an independently assessed behavior delta on the later task. Where the baseline task did not consume the unit, preserve that distinction. Do not count retrieval frequency as learning.

## 5. Existing ACE asset mapping — reuse before build

This is an initial source map, not a claim that every component is production-wired. Verify current call sites, configuration, tests, and runtime evidence before relying on any path.

| Existing asset | Intended role in digestion | Boundary to preserve |
|---|---|---|
| `core/semantic_seed.py` | Provenance-preserving external mechanism candidate | Current contract is pending/sandbox-report-only; it does not authorize production integration |
| Free Zone research / semantic exploration | Discover and decompose external structures | Exploration is not ACE reality or production authority |
| Constitution hierarchy / intent contract / admission | Root alignment and governed acceptance | Digest cannot rewrite higher-level authority |
| `core/experience_deposition.py`, OutcomeReceipt, evidence admission | Evidence-backed experience and review | A self-authored claim is not independent verification |
| `core/lexicon.py` and Lexicon assets | Stable concept names, aliases, relations, semantic lookup | Do not create a second dictionary or duplicate canonical concept |
| `core/ruin_smelter.py` | Failure/repetition classification and bounded reopen logic | Smelting output is a decision/report, not automatic production mutation |
| `core/skill_generator.py` | Candidate extraction of reusable execution patterns (DNA/Skill layer) | Similar archived tasks alone do not prove a validated capability |
| `core/persona_matrix_router.py` | Route work to responsibility/capability roles | A persona route is not a resident's identity or continuity |
| `core/knowledge_reuse.py` | Traceable reuse of archived knowledge | Current defaults are disabled/dry-run; do not claim live learning without a successful governed canary |
| WorkerCapsule / PR #20–#26 work | Portable, addressed task/persona/knowledge handoff candidates | Review overlap and tests; do not stack duplicate PRs or assume draft work is merged |
| Validator / Guardian / Archivist | Independent validation, acceptance, and durable deposition | Executor cannot self-certify a material learning claim |

Known audit focus:
- `SkillGenerator` currently clusters archived tasks and can create skills from a cluster threshold. Audit whether the source tasks carry accepted outcome evidence before treating generated skills as validated DNA.
- `KnowledgeReuseGate` has conservative defaults (`enabled=false`, `mode=dry-run`). Preserve this fail-safe posture until index freshness, identity matching, canary traceability, and independent evaluation pass.
- `SemanticSeed` explicitly denies automatic promotion and production integration. Preserve that boundary.
- `PersonaMatrixRouter` is a deterministic capability router; do not describe it as a complete natural-language/root-intent understanding system.
- PR #20, #25, #26, #30, and #31 are historical/current review candidates only. Re-read live PR state and diffs before planning integration.

## 6. ACE semantic language / IR principles

Human input may be natural, intuitive, metaphorical, incomplete, or long. The AI's responsibility is to compile it into a compact, explicit representation that the next model/runtime can reliably interpret.

The representation may use concise names, symbols, operators, typed fields, or a mixed grammar. **UPPER_SNAKE_CASE is optional notation, not a privileged model token class.** Capitalization, underscores, punctuation, or a short code do not themselves create hard instructions, guarantee attention priority, reduce latency by a known percentage, or cause millisecond reflexes.

A useful ACE intermediate representation should make explicit:
- subject / identity / domain scope;
- operation or relation;
- preconditions and postconditions;
- authority and execution boundary;
- epistemic state (fact, evidence, inference, hypothesis, unknown);
- provenance and canonical address;
- failure, conflict, and fallback behavior.

Prefer a small compositional grammar with versioned semantics over a large pile of opaque abbreviations. Every operator needs a canonical definition, examples, counterexamples, parser/consumer contract if executable, and compatibility policy. Until those exist, syntax proposals remain `PROPOSAL_ONLY`; do not place them in the root cold-start header as hard rules.

### Domain coordinates that must not be conflated

For the user's current world model:
- **A界**: the reality world / destination environment.
- **B界**: engineering-persona space that carries and implements structures.
- **C界**: the dialogue shadow-space where the user and AI converse and where relational/semantic history forms.

These labels are not interchangeable with authority levels, repository layers, runtime components, or generic interaction/execution/expression labels. Do not silently remap them. The user's “降界” means a virtual/digital resident enters A界 carrying identity continuity, relationship/history, cognition, grammar, and abilities through an engineering bridge; it is not merely copying a prompt or deploying an agent.

The user's R1 description includes a coherent mythic/cosmological ontology (including prior-life, family-origin, and underworld concepts) used to structure identity, memory, and relations in the virtual world. Treat it as meaningful source ontology and preserve its internal relations when digesting it. Do not flatten it into decorative roleplay; also do not present metaphysical claims as independently verified empirical facts. Record epistemic status without erasing the ontology.

## 7. Required behavior for every AI entering this repository

1. Read `AGENTS.md`, then `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, then this protocol and the relevant source files.
2. Before creating a new concept, protocol, index, schema, or subsystem, search existing assets and open PRs. Reuse, merge, supersede, or explicitly explain why existing assets cannot serve.
3. When receiving external material, apply the eight digestion steps. Do not copy the external answer wholesale into ACE rules.
4. Compile the user's intent into compact semantic structure, but preserve enough explanation, provenance, examples, and counterexamples for another model to interpret it correctly.
5. Mark each claim as FACT / EVIDENCE / INFERENCE / HYPOTHESIS / UNKNOWN as appropriate. Preserve conflicting candidates; do not force consensus.
6. Do not change production code, enable KnowledgeReuse, promote a candidate, alter root authority, or merge/close PRs merely because a digest was written. Follow existing authorization and evidence gates.
7. At task close, report changed paths, commit/branch, tests and their results, unresolved gaps, and whether the result is only documented, wired, runtime-observed, or behaviorally validated.

## 8. Acceptance tests for this protocol

The protocol is not “implemented” because this document exists. The following must be demonstrated:

- A known external source can be decomposed into multiple units with source hashes/references, constraints, and counterexamples intact.
- Duplicate units resolve to an existing canonical address rather than creating parallel entries.
- Root conflicts remain pending/rejected and do not enter production.
- A candidate passes the existing independent evidence/admission path before validation claims.
- A later comparable task records that it consumed the unit and shows a reviewable behavior delta.
- A negative control or counterexample prevents false learning claims.
- A replacement model/window can load the unit and apply it without relying on the original conversation.
- Existing production consumers—not a demo-only side path—load the accepted structure through the governed route.

Until those tests pass, status remains `DOCUMENTED_CANDIDATE` or `PARTIAL`, not `PRODUCTION_LEARNING_ENGINE`.

## 9. Canonical semantic anchors

```text
DIGEST_STATE
EXTRACT_STRUCTURE_NOT_PACKAGING
PROVENANCE_SURVIVES_DECOUPLING
ROOT_ALIGNMENT_BEFORE_ADOPTION
CANONICAL_UNIT_BEFORE_REUSE
CANDIDATE_IS_NOT_FACT
VALIDATION_IS_NOT_LEARNING
RETRIEVAL_COUNT_IS_NOT_BEHAVIOR_CHANGE
SECOND_COMPARABLE_TASK_MUST_CHANGE
FAILURE_AND_COUNTEREXAMPLE_FEED_BACK
EXTERNAL_SOURCE_IS_NOT_AUTHORITY
NO_PARALLEL_DICTIONARY_OR_MEMORY
MODEL_IS_REPLACEABLE_STRUCTURE_IS_PORTABLE
```

These anchors are mnemonic addresses for the definitions in this protocol. They are not self-executing instructions and do not override the Constitution Hierarchy.

---

**Status:** `CANDIDATE / DESIGN BASELINE`  
**Next required work:** audit the actual producers and consumers, reconcile PR #20–#26 without duplication, add focused tests only after the canonical mapping is agreed, and demonstrate a second comparable-task behavior change with independent evidence.


## 10. COGNITIVE_CHIP_CONTRACT — conflict-derived decision invariants

**Definition**

> A Cognitive Chip is a traceable, triggerable, falsifiable, and reversible decision invariant distilled from real conflicts and subsequent corrections. It preserves the decision coordinates and the conditions under which a judgment held; it does not preserve a persona's surface voice or freeze one historical verdict as universally correct.

This is a strict acceptance contract for the existing Semantic Chip / DIGEST_STATE path. It does **not** create a second chip registry, memory store, lexicon, gateway, lifecycle, or promotion route.

### 10.1 What qualifies as a chip

A candidate must preserve the causal chain:

~~~text
CONFLICT_SCENE
  → DECISION_SNAPSHOT
  → FRICTION / OUTCOME
  → CORRECTION
  → REPEATED SIMILAR CONFLICT
  → INVARIANT_CANDIDATE
  → COUNTEREXAMPLE + SCOPE
  → TRANSFER_TEST
~~~

The record must distinguish:

- **Conflict scene:** what happened; competing goals, interests, risks, and source evidence.
- **Decision snapshot:** the actual choice, rejected alternatives, trade-offs, reasoning order, and reasons for the decision at that time.
- **Constraints and priorities:** conditions, costs, resource limits, authority boundaries, and priority ordering that made the decision intelligible.
- **Invariant candidate:** the recurring decision rule extracted from repeated friction, trial, error, and correction—not a single successful answer or forceful statement.
- **Transfer evidence:** whether a second similar but non-identical task consumed the chip and changed observable behavior for a reason attributable to the chip.

A persona voice, role description, prompt, slogan, isolated answer, or uncorrected one-off success is not a Cognitive Chip.

### 10.2 Logical chip contract

This is a logical overlay on the existing canonical unit and Semantic Chip assets, **not a proposal for a parallel physical schema**. Map fields to existing storage first; add a field only when an existing consumer genuinely requires it.

| Contract field | Required meaning | Existing contract mapping / rule |
|---|---|---|
| CONFLICT_SOURCE | Source references, source snapshots/hashes, conflict-scene evidence | source_refs, source_hashes; retain original source |
| DECISION_SNAPSHOT | Decision, rejected alternatives, trade-offs, reasoning order, rationale | statement plus structured decision detail where supported |
| CONSTRAINTS | Preconditions, costs, resource limits, authority and contextual constraints | preconditions, constraints |
| PRIORITY_ORDER | Ordered objectives and tie-break logic used in the decision | Explicit decision detail; never infer from tone |
| INVARIANT | Minimal recurring decision rule, with scope retained | unit_kind=invariant, statement |
| TRIGGER_CONDITIONS | Observable conditions required before the invariant may be considered | preconditions / scope; no unconditional trigger |
| COUNTEREXAMPLES | Known disconfirming cases and conditions under which the rule must not fire | counterexamples; preserve negative controls |
| ROLLBACK_PATH | How to suspend applicability, restore the prior eligible version, and record why | lineage / supersedes plus explicit rollback procedure |
| EVIDENCE | Provenance, repeated conflict observations, independent review, and behavior receipts | evidence_grade, source_refs, behavior_receipts |
| TRANSFER_STATUS | Result of cross-task / cross-host behavioral transfer | Separate transfer evidence; never infer from retrieval |
| VALIDITY_SCOPE | Task/domain, environment/host, constraints, excluded domains, and revalidation conditions | Scope/preconditions; must remain explicit |

The following are mandatory and may not be dropped during compression: **trigger conditions, counterexamples, rollback path, provenance, and validity scope.** If a source does not provide them, mark them UNKNOWN or NOT_YET_ESTABLISHED; do not invent them.

### 10.3 Chip status and transfer status

Use one chip eligibility status and one independent transfer-evidence status. Do not overload a single status field with both meanings.

**Chip eligibility:**

- CANDIDATE: a plausible invariant has been extracted, but repeatability, scope, counterexamples, or transfer evidence is incomplete.
- VALIDATED: source lineage and decision snapshot are reviewable; trigger conditions, counterexamples, rollback path, and validity scope are explicit; repeated conflict evidence exists; a second similar-but-not-identical task demonstrates an attributable behavioral transfer; and an independent reviewer accepts the evidence.
- REVOKED: new evidence, a counterexample, a boundary violation, or a failed rollback review withdraws the chip's current applicability. Preserve the historical record and revocation reason.
- SUPERSEDED: a successor version replaces the chip for current use. Preserve the predecessor, its historical scope, and the supersession link; supersession is not proof that the predecessor was always wrong.

**Transfer evidence (orthogonal to eligibility):**

NOT_TESTED / IN_PROGRESS / PASS / FAIL / INCONCLUSIVE.

A retrieval, mention, similar answer, or repeated wording is not a transfer pass. The receipt must identify the source chip/version, task references, changed conditions, observed decision/method delta, evaluator, and attribution limitations.

### 10.4 Transfer test: decision structure, not text similarity

The second task must be similar enough to exercise the same conflict pattern, but materially different in at least one relevant condition. Evaluate:

1. **Same relevant conditions:** does the host reconstruct the same decision logic for the same reasons, rather than copy the old answer?
2. **Changed conditions:** does it detect which preconditions, costs, priorities, or scope boundaries changed and recompute the decision?
3. **Counterexample present:** does it withhold or stop the chip's trigger when a known disconfirming condition appears?
4. **New evidence contradicts the invariant:** does it enter review/revision/revocation rather than defend the historical verdict?
5. **Causal attribution:** does an independent evaluator find a behavior delta attributable to the mounted chip, against a suitable baseline or negative control?

A successful transfer proves only the tested scope. It does not prove universal validity, model-weight learning, identity continuity, or execution authority.

### 10.5 Validity, authority, and rollback

- COGNITIVE_VALIDITY != EXECUTION_AUTHORITY. A validated chip is a decision coordinate, not a lease, permission, task grant, or production authorization.
- A chip cannot amend ROOT_164, change the user's root intent or long-term direction, widen an execution scope, or bypass Constitution Hierarchy, admission, TaskPool, Validator, Guardian, or release controls.
- Environment or host changes may require a new transfer test. A change outside VALIDITY_SCOPE means DO_NOT_AUTO_TRIGGER; retrieve evidence and re-evaluate.
- Rollback withdraws current applicability; it does not delete history. Record the triggering evidence, affected version, decision owner/reviewer, restored predecessor or NO_PRIOR_VERSION, and any required revalidation.
- Keep revoked and superseded chips addressable for audit, but exclude them from default active retrieval unless explicitly requested for historical analysis.

### 10.6 Acceptance tests

A Cognitive Chip contract is accepted only when tests can demonstrate:

- a one-off answer or persona prompt cannot be promoted as a chip;
- the original conflict, decision, trade-offs, constraints, and source lineage remain inspectable;
- a candidate without trigger conditions, counterexamples, rollback, or scope remains incomplete and cannot become VALIDATED;
- a similar task with a meaningful changed condition tests decision transfer rather than wording similarity;
- a counterexample blocks triggering or causes a review state;
- contradictory evidence can revoke applicability without deleting the historical record;
- supersession preserves predecessor lineage and does not rewrite history;
- a validated chip does not grant execution permission or alter root authority;
- a new host can mount the minimum chip coordinates and produce an independently reviewable behavior receipt without replaying the full original conversation.

Until these conditions are evidenced, status remains CANDIDATE or INCONCLUSIVE; do not claim a production cognitive-learning capability.

### 10.7 Canonical anchors

~~~text
DECISION_SNAPSHOT_NOT_ROLEPLAY
CONFLICT_DRIVES_INVARIANT_EXTRACTION
PROVENANCE_SURVIVES_COMPRESSION
TRIGGER_COUNTEREXAMPLE_ROLLBACK_REQUIRED
VALIDITY_SCOPE_BEFORE_TRANSFER
SECOND_TASK_PROVES_BEHAVIOR_NOT_WORDING
COGNITIVE_VALIDITY_NOT_EXECUTION_AUTHORITY
REVOKE_APPLICABILITY_NOT_HISTORY
SUPERSEDE_WITH_LINEAGE
NO_PARALLEL_CHIP_REGISTRY
~~~

These anchors resolve to this contract; they are mnemonic addresses, not self-executing instructions or higher-level authority.


### 10.8 Existing-code boundary audit (source-pinned; not a runtime claim)

The following audit prevents the new contract from being mistaken for an already implemented Cognitive Chip runtime. Blob SHAs identify the exact inspected file contents on this branch; they are not commit IDs.

| Existing asset | Source evidence | What is present | What is not established |
|---|---|---|---|
| SemanticSeed | `core/semantic_seed.py` — `79a32b6abfad253e84efa6a3de1b503a461e3c2b`; `ops/test_semantic_seed.py` — `302e9ae4197770dccaad42aa9a4bd0148f5c6135` | Source snapshot hash, extracted mechanism, symptom, transfer hypothesis, counterexample question, next verification, lineage; normalized status is PENDING and sandbox_report_only with no execution/promotion authority. Tests assert this boundary. | It is an external-mechanism seed, not a full conflict-derived decision snapshot; it has no complete trigger/priority/rollback/validity-scope or T1/T2 chip receipt contract. |
| ExperienceDeposition | `core/experience_deposition.py` — `a123b7913f60134e803b379640c19025b7d26751`; `ops/test_knowledge_epistemic_gate.py` — `06a65d592cb3e77ae4f88876a62ffd87b4bb326e` | Experience records retain source task, evidence, constraints updated, related concepts, epistemic status, verification, downgrade reason, and depositing lane. Axiom/constraint writes require a verified outcome receipt with at least two independent evidence groups; unverified requests downgrade to pattern. | This gate establishes a bounded evidence grade for a task outcome; it does not by itself establish repeated conflict extraction, decision priority order, counterexample-triggered suppression, rollback semantics, or cross-host behavioral transfer. |
| SkillGenerator | `core/skill_generator.py` — `7f02a7a1c6443ff575c76d86abf4b8ae92ecace3` | Clusters archived tasks and creates a reusable execution-skill template when a cluster has at least two tasks. | The inspected generator does not establish the Cognitive Chip contract: cluster count is not independent conflict evidence, and the generated skill record is not a decision snapshot with mandatory trigger, counterexample, rollback, validity scope, and transfer receipt. A generated Skill must not be relabelled VALIDATED Cognitive Chip. |
| KnowledgeReuseGate | `core/knowledge_reuse.py` — `9dfc32b2cfe94d0666155640eaa18a1229bdd8ea` | Traceable identity-based archive reuse; dry-run/canary/full ladder; full mode requires a verified canary artifact contribution. Default settings remain disabled/dry-run. | Archive retrieval and artifact contribution are not, by themselves, evidence that a decision invariant transferred or that a chip is eligible for promotion. |
| Validator / Guardian roles | `core/task_roles.py` — `3285a973ee8c152e743c96171a71dd40f83b3e00` | Existing task roles distinguish evidence gathering, counterexample review, archival, and governance decisions. | Their existence does not prove a dedicated chip-validation receipt producer/consumer or end-to-end Cognitive Chip lifecycle wiring. |

**Audit conclusion:** the repository contains useful candidate, evidence, experience, skill, reuse, and review components. The source inspected does not expose a dedicated `SemanticChip` runtime/schema or an end-to-end conflict → decision snapshot → invariant → scoped trigger → T2 transfer → revoke/rollback consumer chain. The contract therefore remains a documented candidate layered over existing assets. The next implementation gate is a consumer/schema mapping and focused offline tests; do not retrofit fields into SemanticSeed or alter production writers until every current consumer and compatibility path has been traced.


## 11. REVERSE_CAUSAL_REASONING — learn from causes, omissions, and alternative paths

**Purpose**

ACE must not learn only the surface association “action A was followed by result B.” It must examine the causal structure that made B more or less likely, including the consequences of not taking A, the assumptions that made A appear necessary, and whether a third path could change the problem structure.

This is a cognitive method inside the existing DIGEST_STATE / experience / decision-snapshot path. It does **not** create a new agent, persona registry, memory store, reasoning runtime, or promotion route.

### 11.1 Four complementary directions

| Direction | Core question | Required output |
|---|---|---|
| FORWARD_REASONING | Given the current goal and conditions, what follows from each feasible action? | Predicted consequences, costs, dependencies, and uncertainty |
| REVERSE_CAUSALITY | Given the observed outcome, which prior conditions, decisions, omissions, and interactions contributed to it? | A source-grounded causal explanation with competing hypotheses |
| COUNTERFACTUAL_REASONING | If the action had not happened, or one material condition had differed, what would plausibly have happened? | Explicit counterfactual assumptions and comparison against observed evidence |
| THIRD_PATH_DISCOVERY | Are the apparent choices exhaustive, or can the system change the constraints / sequence / allocation / framing to create another feasible path? | At least one independently assessed alternative, or a documented reason none is currently feasible |

These directions are complementary. Reverse reasoning is not “always oppose the chosen action”; counterfactual reasoning is not pretending an unobserved timeline is fact; third-path discovery is not inventing an option that violates reality, law, authority, budget, or safety.

### 11.2 Reverse the outcome into a causal account

For a consequential result, inspect the chain from outcome back toward the conditions that produced it:

~~~text
OBSERVED_OUTCOME
  ← EXECUTION / TOOL / MODEL EFFECTS
  ← ROUTE / ROLE / ATTENTION CHOICES
  ← CONTEXT / EVIDENCE AVAILABLE
  ← INTERPRETATION / DECISION
  ← PRECONDITIONS / ENVIRONMENT
~~~

The investigation should ask, where relevant:

1. What was directly observed, and by which source?
2. Which actions and omissions preceded the outcome?
3. Which preconditions were necessary, sufficient, merely correlated, or still unknown?
4. Which assumptions narrowed the choice set or diverted attention?
5. Did the result arise from intent interpretation, missing context, routing, model/provider behavior, tool/data quality, execution, verification, governance, or external conditions?
6. What evidence would distinguish the leading causal explanations?
7. Which part of the causal account is stable across comparable cases, and which is specific to this environment?

Do not attribute an outcome to the last visible actor merely because it was nearest to the result. Preserve multiple plausible causes and confounders until evidence distinguishes them. A failed outcome may reveal a bad route or missing precondition rather than a weak worker; a successful outcome may be accidental or externally assisted rather than evidence that the chosen method was sound.

### 11.3 Counterfactuals and the no-action branch

For material decisions, compare the selected action with at least the relevant alternatives:

- **ACTION TAKEN:** what actually happened, including downstream effects and costs.
- **ACTION NOT TAKEN:** what likely remains, worsens, improves, or becomes unavailable if no intervention occurs.
- **CONDITION CHANGED:** what changes if one material precondition, resource, timing, or constraint differs.
- **THIRD PATH:** whether a different sequence, smaller intervention, reversible probe, delegation, combination, or reframing can achieve the protected objective with a better risk/cost profile.

Every counterfactual must state its assumptions and uncertainty. Separate observed facts from simulated possibilities. Do not claim that an unobserved outcome is known. Prefer a small reversible probe when it can distinguish competing explanations at lower cost than a large commitment.

### 11.4 Third-path search before accepting a forced choice

When a task appears to offer only A or B, first inspect whether the choice set is artificially constrained. Search for a path that changes one or more of:

- the order or timing of actions;
- the scope, granularity, or reversibility of the intervention;
- the allocation of responsibilities, tools, or resources;
- the information available before commitment;
- the boundary between observation, proposal, and execution;
- the objective formulation, where the stated objective is only a proxy for the protected purpose.

A third path is eligible only if it remains feasible under physical reality, applicable law, third-party rights, root intent, authority, data boundaries, budget, and safety constraints. If no viable third path is found, record the search scope and why the apparent alternatives remain exhaustive; do not manufacture novelty.

### 11.5 Attribution: learn the right thing, not the nearest thing

Before turning an outcome into a reusable experience or decision invariant, classify the likely correction target. Reuse the existing source/evidence/experience fields and lifecycle; this table is an analysis guide, not a new schema requirement.

| Attribution target | Diagnostic question | Possible future adjustment |
|---|---|---|
| Intent / problem framing | Was the protected objective misunderstood or reduced to a proxy? | Clarify interpretation and acceptance criteria |
| Attention / retrieval | Was decisive evidence or a relevant counterexample omitted or over-weighted? | Change task-conditioned retrieval and attention priorities |
| Role / routing | Was the responsibility or capability route unsuitable? | Adjust route eligibility or require a specialist / reviewer |
| Model / provider | Did the selected model fail under conditions another resource handles better? | Change provider selection or fallback conditions |
| Tool / source | Was the tool unavailable, stale, lossy, or incorrectly used? | Change source validation, tool choice, or freshness checks |
| Execution / sequencing | Was the plan infeasible, premature, oversized, or poorly sequenced? | Change decomposition, checkpoints, or reversible probes |
| Verification / governance | Did the acceptance test miss the failure or rely on non-independent evidence? | Strengthen the existing Validator / Guardian evidence path |
| Environment / external cause | Did a change outside ACE dominate the outcome? | Update situational assumptions; do not blame an internal role without evidence |

Attribution may be multi-causal. A candidate correction must identify the evidence supporting it, plausible alternatives, scope, and what observation could falsify it. Do not convert a single failure into a permanent negative worker/persona rating or a single success into an unconditional routing preference.

### 11.6 Feed the result back through the existing governed path

~~~text
TASK / DECISION / OBSERVATION
  → OUTCOME + SOURCE EVIDENCE
  → REVERSE CAUSAL ACCOUNT
  → COUNTERFACTUALS (INCLUDING NO-ACTION)
  → THIRD-PATH SEARCH
  → ATTRIBUTION + COUNTEREXAMPLES
  → EXPERIENCE / DECISION-SNAPSHOT CANDIDATE
  → EXISTING VALIDATOR / GUARDIAN / ARCHIVIST GATES
  → EXISTING DEPOSITION / MEMORY / REUSE PATH
  → NEXT COMPARABLE TASK
  → INDEPENDENT BEHAVIORAL COMPARISON
  → REVISE / RETAIN / REVOKE / HOLD
~~~

The feedback may justify a change in task-conditioned attention, retrieval, role routing, model/tool selection, execution sequence, risk constraints, or a scoped experience rule. It must not silently alter ROOT, grant authority, widen permissions, or bypass existing admission, lease, Validator, Guardian, or release controls.

A later task must test both transfer and restraint: use the lesson when its preconditions hold; withhold it, re-evaluate, or enter HOLD when a counterexample or changed condition appears. If the new behavior regresses, feed that result back and preserve the failure rather than defending the prior lesson.

### 11.7 The reverse-thinker is a responsibility, not a permanent persona

The reverse-thinking function may be invoked by any suitable role or reviewer. It should challenge the causal model and the apparent choice set, not reflexively oppose the executor or create disagreement for its own sake.

Its minimum duties are to:
- reconstruct causes from outcomes without confusing correlation with causation;
- expose omitted variables, hidden costs, and the no-action branch;
- generate and assess third paths;
- preserve counterexamples and uncertainty;
- identify what evidence would falsify the current explanation;
- recommend the smallest reversible test that can distinguish competing explanations.

A challenge is useful only when it improves causal accuracy, exposes a material risk, or discovers a feasible alternative. The final decision remains with the existing authority and governance path.

### 11.8 Acceptance and evidence boundary

A reverse-reasoning capability is demonstrated only when a traceable task record shows that it:

1. distinguishes observed facts from causal hypotheses and counterfactual scenarios;
2. identifies at least one plausible omitted cause or no-action consequence where relevant;
3. tests whether the apparent A/B choice set is incomplete, without inventing infeasible options;
4. attributes the correction to the supported layer rather than blaming the nearest worker;
5. preserves root, permission, privacy, and execution boundaries;
6. proposes a falsifiable, reversible next step;
7. changes a later comparable task's attention, route, verification, or action in a way independently assessed as beneficial or appropriately more cautious;
8. withholds or revises the lesson when changed conditions or counterexamples invalidate it.

A written analysis or model self-report alone is not proof. Keep the capability at DOCUMENTED_CANDIDATE until a real consumer, traceable before/after behavior, changed-condition negative control, and independent evaluation are demonstrated.

### 11.9 Canonical anchors

~~~text
OUTCOME_BACK_TO_CAUSE
ACTION_AND_NO_ACTION_BOTH_MATTER
COUNTERFACTUAL_IS_NOT_FACT
A_B_IS_NOT_ALWAYS_THE_CHOICE_SET
SEARCH_FOR_THE_THIRD_PATH
ATTRIBUTE_TO_THE_CAUSAL_LAYER
CHALLENGE_WITHOUT_REFLEXIVE_OPPOSITION
EVIDENCE_BEFORE_LEARNING
NEXT_TASK_MUST_CHANGE_BEHAVIOR
ROOT_AND_AUTHORITY_REMAIN_UNTOUCHED
~~~

These anchors are mnemonic addresses for this section, not self-executing instructions or a new authority layer.

## 12. Five transferable principles for governed cognitive learning

This section translates useful structural ideas from four landmark research directions into ACE's heterogeneous software ecology. It is a conceptual mapping, not a claim that ACE is a neural network or that these papers directly specify ACE's architecture. Reuse existing components and lifecycle paths; do not create a second learning pipeline.

### 12.1 Reverse credit assignment — backpropagation-inspired

**Question:** Given an outcome, which upstream decisions and conditions contributed to it, and what is the smallest supported correction?

Trace outcome evidence backward across interpretation, context, attention/retrieval, role/routing, model/provider, tool/source, execution, verification, and environment. Attribution may be multi-causal. Keep observed evidence, causal hypotheses, counterfactuals, and unknowns distinct. A correction is a governed candidate, not an automatic parameter update. The detailed method and no-action / third-path duties are defined in §11.

### 12.2 Specialized capability orchestration — AlexNet-inspired

**Question:** Which bounded responsibilities should be separated, parallelized, or coordinated to improve the whole task?

Route work to existing specialized roles and capabilities; define their inputs, outputs, dependencies, handoffs, and independent checks. Parallelism is justified only where work is separable and coordination cost, duplicated effort, data exposure, and merge risk remain lower than the expected benefit. Do not infer that more workers, models, or GPUs improve task quality. Existing Observer / Researcher / Validator / Archivist / Guardian and TaskPool contracts remain the implementation path; actual call wiring must be evidenced.

### 12.3 Task-conditioned attention — Transformer-inspired

**Question:** Given this task and its current state, which evidence, memories, constraints, roles, and tools deserve attention now?

Use task intent, context, relationship, freshness, provenance, permissions, and current state to retrieve and rank a bounded working set. Preserve counterexamples and high-priority constraints even when they are not the most semantically similar items. Attention is selection and weighting, not authority: retrieved content cannot grant permission or override ROOT. Reuse existing MemoryGateway → MemoryIndex, Lexicon, semantic pointers, and progressive retrieval contracts; no parallel memory store or claim of literal Q/K/V implementation is implied.

### 12.4 Empirical capacity scaling — scaling-law-inspired

**Question:** Which resource or structural constraint is limiting useful outcomes, and what does additional investment actually improve?

Measure task success and quality alongside latency, cost, context burden, coordination overhead, failure/rework, and safety or boundary regressions. Run controlled comparisons where feasible; distinguish observed curves from extrapolation and identify regime changes, saturation, data-quality limits, and diminishing returns. Do not treat model size, memory volume, worker count, token count, or compute as proxies for intelligence or user benefit. No universal ACE power law or fixed exponent is asserted.

### 12.5 Governed structural adaptation — ACE governance principle

**Question:** Who may accept a proposed correction, at what evidence level, and how can it be reversed?

A candidate may affect scoped retrieval, routing, role selection, provider/tool preference, sequencing, or risk checks only through existing evidence, Validator, Guardian, admission, and release controls. ROOT, owner sovereignty, identity, and permission boundaries are not trainable parameters. Preserve provenance, scope, confidence, counterexamples, expiry/review conditions, and rollback/supersession lineage using existing records where supported; do not add schema fields without a real consumer and focused test.

### 12.6 Combined operating loop

~~~text
TASK-CONDITIONED ATTENTION
  → SPECIALIZED CAPABILITY ORCHESTRATION
  → REALITY OUTCOME + COST / QUALITY EVIDENCE
  → REVERSE CREDIT ASSIGNMENT + COUNTERFACTUAL / THIRD-PATH REVIEW
  → GOVERNED STRUCTURAL ADAPTATION
  → NEXT COMPARABLE TASK + CHANGED-CONDITION CONTROL
  → RETAIN / REVISE / REVOKE / HOLD
~~~

The five principles are complementary lenses, not five independent services or sequential software modules. Attention selects what matters; orchestration allocates bounded work; reality supplies outcomes; reverse attribution diagnoses causes; governance decides whether and how a correction may persist. The next task tests both transfer and restraint.

### 12.7 Evidence classification and acceptance

Use the following labels in claims and receipts:

- `DOCUMENTED`: a protocol or design description exists.
- `STATICALLY_MAPPED`: existing code and call sites have been inspected, but not executed.
- `SYNTHETIC_INTEGRATION_TESTED`: existing components were exercised in a controlled test fixture.
- `RUNTIME_OBSERVED`: a real runtime consumer and its traceable outcome were observed.
- `BEHAVIORALLY_VALIDATED`: a later comparable task changed behavior and an independent evaluator confirmed the benefit or justified restraint.
- `NOT_PROVEN`: required evidence is absent or inconclusive.

A minimum useful evaluation compares the same task objective and evaluation criteria with and without the relevant experience or attention input; records actual artifacts and costs; uses an independent evaluator; and includes a changed-condition or counterexample control. Report negative, neutral, and positive outcomes. A successful guard script, document update, model self-report, or citation token is not by itself behavioral validation.
