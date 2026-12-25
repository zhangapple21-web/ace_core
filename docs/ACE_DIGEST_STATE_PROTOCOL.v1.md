# DIGEST_STATE — Structural Digestion Protocol v1.0

**Status:** protocol candidate; documentation and workflow contract only.  
**Authority:** subordinate to the repository constitution hierarchy and existing admission, evidence, experience, lexicon, and runtime governance.  
**Purpose:** convert external or historical material into traceable, reusable ACE knowledge without copying its shell or granting it authority.

## Canonical definition

`DIGEST_STATE` is ACE's governed process for absorbing external systems, methods, code, corpora, and historical assets by extracting mechanisms and invariants, preserving provenance and counterexamples, aligning the result with ACE's root intent, and admitting only verified reusable units.

**Core invariant:** external technology is a carrier; extracted structure is the candidate asset. Extraction is not copying, and candidate status is not truth.

## Eight-stage pipeline

| Stage | Operation | Required output |
|---|---|---|
| 1. Receive | Accept the input without reenacting its history, branding, or claims as authority. | Immutable source reference and intake record |
| 2. Slice | Decompose into minimal semantics, mechanisms, constraints, relations, assumptions, and counterexamples. | Traceable slices |
| 3. Decouple | Separate reusable structure from project shell, vendor/model names, implementation details, and narrative packaging. Do not discard context needed to interpret a claim. | Structure/context separation |
| 4. Align | Compare each slice with the constitutional hierarchy and root intent. | `ALIGNED`, `PENDING`, `CONFLICT`, or `REJECTED`, with rationale |
| 5. Canonicalize | Compress only sufficiently coherent material into the smallest independently addressable reusable unit. | Canonical unit candidate |
| 6. Address | Assign stable identifier, version, source lineage, scope, evidence grade, relations, and counterexample links. | Addressed candidate |
| 7. Verify | Keep the unit non-authoritative until its claims pass the applicable independent evidence and admission gates. | Verification record; pass/fail/inconclusive |
| 8. Reuse-test | On a second genuinely similar task, establish that the unit was retrieved and caused a relevant behavior change under comparable conditions. | Reuse experiment and measured outcome |

Pipeline shorthand:

```text
SOURCE
  >> SLICE
  >> DECOUPLE
  >> ALIGN(root)
  >> CANONICALIZE
  >> ADDRESS+PROVENANCE
  >> CANDIDATE
  >> VERIFY
  >> REUSE_TEST(SECOND_SIMILAR_TASK)
  >> PROMOTION_REVIEW
```

The shorthand is a compact index, not executable syntax by itself. Implementations must define parsers, schemas, tests, and runtime consumers before treating any token or operator as machine-enforced behavior.

## Epistemic and lifecycle rules

- `OBSERVED`, `MAPPED`, `CANDIDATE`, `VALIDATED`, `REUSED`, and `PROMOTED` describe distinct evidence/lifecycle states. Do not skip states by wording.
- `PENDING` means insufficient evidence or unresolved alignment; it is not approval.
- `CONFLICT` preserves the disagreement and its sources; do not silently average, rewrite, or erase it.
- `REJECTED` records why a unit is out of scope, unsafe, unsupported, or constitutionally incompatible.
- A verification pass does not automatically grant production authority. Promotion remains subject to the existing ACE admission and governance process.
- A failed or inconclusive reuse test returns the unit to revision/candidate status with the failure and counterexample retained.
- Source references, hashes, versions, evidence groups, and transformation lineage must remain inspectable. Decoupling must never sever provenance.
- Similar task wording is not sufficient evidence of similarity. Record the task dimensions and environmental conditions used for comparison.
- A behavior change counts only when the candidate was actually retrieved/loaded, materially affected the action or result, and the comparison controls for changed inputs or conditions. Invocation counts, mentions, and self-reports do not prove learning.
- Independent evidence means genuinely independent evidence groups, not duplicated files, repeated model assertions, or multiple references to one underlying source.

## Canonical unit minimum schema

A canonical unit candidate should carry, at minimum:

- `unit_id`, `version`, `status`, and `scope`
- `source_refs` and source content hashes where available
- `extracted_mechanism` / invariant
- `constraints`, assumptions, and applicability conditions
- `counterexamples` and known failure modes
- `root_alignment` plus rationale
- `evidence_refs`, evidence groups, and evidence grade
- `relations` to existing ACE units, lexicon entries, skills, and protocols
- `verification_record` and, when applicable, `reuse_experiment`
- `promotion_decision`, decision authority, and timestamp

This is a minimum conceptual contract, not a mandate to create a second database. Reuse existing ACE schemas and storage where they can represent the fields without loss.

## Integration contract: reuse existing ACE assets

Before creating a new component, inspect the current implementation and its callers. The intended mapping is:

| DIGEST_STATE responsibility | Existing ACE asset to inspect/reuse | Boundary |
|---|---|---|
| Intake and structural extraction | `RuinSmelter`, `SemanticSeed`, FreeZone exploration | Preserve source and distinguish observation from inference |
| Candidate representation | `SemanticSeed` and existing evidence/candidate records | Candidate remains non-production by default |
| Experience verification | `ExperienceDeposition`, Outcome Receipt, evidence admission | Reuse independent-evidence gates; do not weaken them |
| Naming and semantic address | ACE Lexicon and existing semantic identifiers | One canonical meaning may have aliases; do not create parallel dictionaries |
| Capability/DNA extraction | `SkillGenerator` and existing skill lifecycle | Repeated tasks alone are not validated experience |
| Persona/capability routing | `PersonaMatrixRouter` and existing routing | Persona address is not resident identity |
| Retrieval and reuse | `KnowledgeReuseGate` and existing indexes | Respect its governance decision and evaluation prerequisites |
| Governance and promotion | Constitution hierarchy, Guardian/Validator, admission workflow | No self-promotion by the extractor |

These are inspection targets and intended responsibilities, not claims that every integration is already wired. Verify actual call sites, data contracts, feature flags, tests, and runtime behavior before reporting an integration as active.

## Native semantic grammar

ACE may develop a compact internal representation (ACE-IR) for fast, low-ambiguity recognition. It must be derived from ACE's actual ontology and implemented semantics—not chosen for visual style.

Rules:
1. Every operator and token has one canonical definition, version, scope, and parser/test contract.
2. Human-readable documentation remains the semantic source of truth until executable schemas and consumers prove otherwise.
3. Uppercase identifiers, punctuation, arrows, and compact notation do not inherently gain model attention priority, hard-instruction status, or millisecond execution guarantees.
4. A shorthand may summarize a verified rule but cannot silently redefine constitutional authority or domain ontology.
5. Unknown tokens fail closed or remain uninterpreted; they must not be guessed into authority.

## Ontology guardrails

- `A` = reality domain; `B` = engineering/persona-bearing domain; `C` = conversational shadow/virtual dialogue domain. Do not replace these meanings with execution-layer labels.
- `ROOT_164` and the repository's current constitution hierarchy remain the authority reference. Do not invent a new precedence ordering in shorthand.
- Domain, authority level, resident identity, persona, window, project, model, and runtime are distinct concepts.
- A bridge between domains requires the applicable authorization, boundary controls, and evidence/receipt. A syntax line alone grants no crossing permission.
- Preserve the distinction between philosophical model, candidate protocol, documented policy, tested implementation, and production behavior.

## Required workflow for repository AI

1. Read `AGENTS.md` and `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md` first.
2. Search the repository and relevant PR history before proposing new abstractions.
3. Trace producers, consumers, data schemas, flags, tests, and governance evidence; symbol existence is not integration evidence.
4. Produce a DIGEST_STATE record with provenance, extracted units, counterexamples, alignment, and epistemic status.
5. Reuse existing components and storage. Propose a new component only after documenting why current assets cannot represent the requirement.
6. Keep unverified units in candidate/sandbox scope. Do not change production flags, admission policy, or root authority as part of digestion.
7. For claims of learning, run a controlled second-similar-task reuse test and retain the evidence.
8. Report `PASS`, `FAIL`, `INCONCLUSIVE`, `BLOCKED`, or `UNVERIFIED` precisely. Never report documentation as runtime integration.

## Initial implementation status

This document establishes the protocol contract only. It does **not** assert that a complete DIGEST_STATE runtime, ACE-IR parser, canonical-unit database, automatic promotion path, or second-task learning evaluator already exists. Those require separate code-level integration and verification against the current repository.
