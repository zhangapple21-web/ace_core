# ACE Reality Feedback Boundary v0.1

Date: 2026-12-25  
Status: `FROZEN_FOR_IMPLEMENTATION`  
Scope: Feedback boundaries among ACE runtime reality, R2 engineering revision, and R1/user sovereign review.

## 1. Core principle

ACE runtime evidence may test a design, but runtime outcomes do not automatically rewrite philosophical meaning.

```text
ACE runtime observation
  -> classify landing failure / structural contradiction / unacceptable cost-risk / evidence-assumption conflict
  -> package facts, evidence, counterexamples, cost, risk, and boundaries
  -> R2 reviews and proposes computable concept / relation / protocol / state-machine revisions
  -> refer to R1 / user when sovereign meaning may be affected
  -> only an explicit R1 / user decision may change philosophical meaning
```

Engineering feedback is evidence, not a sovereign verdict.

## 2. Authority boundary

| Actor | May do | Must not do |
|---|---|---|
| ACE Runtime | Record runtime facts, failures, counterexamples, costs, risks, and boundaries | Convert engineering failure directly into a philosophical conclusion |
| R2 | Revise computable concepts, relations, protocols, state machines, and validation plans | Automatically change R1 meaning, purpose, or sovereignty boundaries |
| R1 / user | Decide whether philosophical premises, meaning, and direction change | Be forced by system-generated runtime conclusions |
| External model / Worker | Supply observations, evidence, and revision proposals | Directly write Kernel, philosophical rules, or MemoryIndex |

## 3. Feedback classification

The first fixed categories are:

- `IDEA_NOT_LANDING`: an idea cannot be implemented under the stated real-world constraints;
- `STRUCTURAL_CONTRADICTION`: concepts, relations, protocols, or state machines contradict one another;
- `UNACCEPTABLE_COST`: cost, risk, complexity, or carrying capacity is unacceptable;
- `EVIDENCE_ASSUMPTION_CONFLICT`: runtime evidence conflicts with an existing assumption.

These are engineering classifications, not judgments about philosophical meaning.

## 4. R2 revision gate

Every R2 proposal must include:

- feedback source and Receipt references;
- reviewable facts and an evidence summary;
- at least one counterexample or failure sample;
- cost, risk, and applicability boundaries;
- affected concepts, relations, protocols, or state machines;
- compatibility impact, validation plan, and recovery reference;
- an explicit assessment of whether R1/user meaning review may be implicated.

If any required material is absent, the proposal remains `HOLD` and cannot enter `VALIDATED`.

## 5. R1 / user sovereign review gate

A proposal must enter `R1_REFERRAL` if it may change any of:

- ACE purpose or identity;
- ownership of `ROOT_164` or user sovereignty;
- core philosophical meaning;
- final criteria for irreversible actions;
- the fundamental definition of what is worth preserving, inheriting, or calling meaningful.

The result must be recorded separately as `sovereign_review`. It cannot be replaced by an R2 status, model output, or automatic promotion.

## 6. Forbidden paths

```text
runtime failure -> automatic R1 philosophy rewrite
R2 proposal -> automatic ACE purpose change
high engineering cost -> automatic declaration that an idea is false
single model opinion -> direct Kernel write
```

The only permitted direction is:

```text
reality evidence -> R2 engineering candidate -> validation / arbitration
                 -> R1 / user judgment when sovereign review is implicated
```

## 7. Canonical feedback state machine

```text
REALITY_OBSERVED
  -> FEEDBACK_MAPPED
  -> R2_REVISION_PROPOSED
  -> VALIDATING
  -> ACCEPTED | REJECTED | HOLD
  -> R1_REFERRAL (only when meaning, purpose, sovereignty, ROOT_164,
                  or preservation criteria may be affected)
  -> SOVEREIGN_DECIDED
```

`R1_REFERRAL` is a conditional referral branch, not a mandatory stage for every engineering proposal. `SOVEREIGN_DECIDED` means only that R1/user has made an explicit decision. It does not authorize production mutation; a separate governed change submission and validation remain required.

## 8. Evidence and record requirements

Three separate records are required:

1. `reality_feedback`: observed facts, category, evidence, counterexamples, cost/risk, boundaries, and source Receipt references.
2. `r2_revision_proposal`: proposed computable changes, affected layers, evidence sufficiency, compatibility, validation, recovery, and referral assessment.
3. `sovereign_review`: explicit referral basis, decision-maker, decision, rationale, and decision timestamp.

The machine-readable contract is `04_PROTOCOLS/ACE_REALITY_FEEDBACK_SCHEMA_v0.1.json`.

## 9. Frozen implementation boundary

- Runtime may report; it may not rewrite philosophical meaning.
- R2 may revise computable structure; it may not mutate sovereign meaning.
- R1/user retains authority over meaning, purpose, identity, ROOT_164, irreversible-action criteria, and preservation criteria.
- External models, Workers, Validators, and automatic promotion cannot bypass these boundaries.
- A sovereign decision is not a production write grant.

Current boundary markers:

```text
REALITY_FEEDBACK_BOUNDARY_DEFINED
ENGINEERING_CAN_REPORT_NOT_REWRITE
R2_CAN_REVISE_COMPUTABLE_STRUCTURE
R1_USER_RETAIN_MEANING_SOVEREIGNTY
AUTOMATIC_PHILOSOPHY_MUTATION_DENIED
```
