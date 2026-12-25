# DIGEST_STATE — External Structure Digestion & Cognitive Inheritance Protocol

- Protocol ID: `ace.digest_state.v1`
- Status: `CANDIDATE / DESIGN BASELINE`
- Authority: subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`
- Scope: external systems, open-source projects, methods, corpora, historical R1/R2 assets, failed experiments, and transferable experience
- Implementation status: **not yet proven as one end-to-end production pipeline**
- Core rule: **extract structure; do not copy authority or packaging**

## 1. Purpose

R1's relevant inheritance pattern is not bulk code copying or accumulation of documents. It is the ability to absorb external structures, isolate transferable mechanisms and invariants, preserve counterexamples and provenance, then test whether the distilled structure changes later work.

ACE should inherit this *absorb → distill → address → validate → reuse → feed back* method. External systems are sources, not authorities. Their project names, model names, branding, architecture shells, and claims do not become ACE rules merely because they were imported.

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
