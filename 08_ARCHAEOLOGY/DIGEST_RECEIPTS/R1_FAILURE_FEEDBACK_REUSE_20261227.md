# DIGEST_RECEIPT — R1 Failure Feedback & Experience Reuse

- unit_id: R1-FAILURE-FEEDBACK-001
- schema: DIGEST_STATE canonical-unit contract
- source_date: 2026-12-27 archaeology; source records 2026-06-13 through 2026-12-25
- status: CANDIDATE
- transfer_status: NOT_TESTED
- root_alignment: ALIGNED
- ace_mapping: PARTIAL
- evidence_grade: HISTORICAL_FAILURE_RECORD + OWNER_CONFIRMED_GOVERNANCE_DIRECTION + SOURCE_REFERENCED_CODE
- authority: subordinate to Constitution Hierarchy and DIGEST_STATE
- source_ref: §1 Source references
- source_hash: §1 Source references (SHA-256 / Git blob SHA explicitly typed)
- raw_semantics: §2
- mechanism: §3
- invariants: §4
- constraints: §5
- counterexamples: §5
- root_alignment: §6
- ace_mapping: §7
- validation_method: §8
- reuse_test: §9

## 1. Source references

### Primary failure / correction evidence

1. Historical experience-to-constraint record:
   - archive path: 疯子_data.zip / data/memory/所有对话/主对话/recent_memory/decision/experience_to_constraint_closure.md
   - SHA-256: 6fae052ed05f53faf4548ed6deafec8331f2bbe2c990965fc17ca55e342ec29d
   - records a concrete break: a worker had repeated failures; an archivist/registry marked it AVOID/dead; the scheduler still routed work to it; a human manually changed status to dead. The document explicitly says experience had not become an enforced scheduler constraint.
2. Feedback verification protocol:
   - archive path: 疯子_data.zip / data/memory/所有对话/主对话/recent_memory/project/feedback-verification-protocol-v1.md
   - SHA-256: 7ba96d79a420c467bc31b15c167dee41c49df7670c374cdc8346cc9e72f8ae58
   - requires decision traces, model-difference seeds, and periodic checks that active constraints actually change worker selection. It states that writing rules is not proof of behavioral feedback.
3. Discover/learn/feedback source lineage:
   - archive path: 疯子_data.zip / data/memory/所有对话/主对话/recent_memory/project/roots-discover-learn-feedback-20260620.md
   - SHA-256: e33f2115c668284c4f82cfd90264885800beb5a242713af9ba0b573655d52ae9
   - records the Observe→Compress→Dispatch→Execute→Reflect→Observe loop and identifies the feedback/echo link as not yet proven.
4. Owner governance anchor, 2026-12-25T02:12:17Z:
   - message_id: 7703f03f-65aa-4a99-9897-09a2d379e3ca
   - content SHA-256: cc0602fb13741323cb49a82247696209e185f94e0f76ed7eb39a25a89e3f6744
   - says reality findings (non-landing, contradiction, unacceptable cost/risk, evidence/assumption conflict) feed R2 revision; engineering supplies evidence, counterexamples, costs and boundaries, and cannot rewrite higher philosophical authority.
5. R1 executor source:
   - public repo HEAD 0c412b4d1ccb23ecc1d53333214f4f4fa9de9f53
   - R1_Executor.ps1 blob 906d4dc1a5f649f4b49b49416ad28e7f4ef445c2
   - shows health check/restart, log rotation, identity snapshot and reindex pulse. It does not show an experience-to-policy or second-task behavioral learning path.

### Related AetherFlow source

6. AetherFlow full source listing:
   - SHA-256: be8a5d7bf939dbab027e6b3552267324c9353b7314bd80d4eec18c3d8d218d3d
   - MetaMemoryManager.flow promotes entries by importance/access count; no demonstrated causal link from a recorded failure to a changed future action policy.
   - FuturePredictor uses three hard-coded scenario templates; prediction is not a learned experience constraint.
   - Static source inspection only; no runtime execution.

## 2. Raw semantics

A system must not stop at logging a failure or writing an experience summary. It should preserve the observation, derive a scoped experience, retain counterexamples, translate the experience into an applicable constraint or decision rule through governance, and verify that a later comparable task actually changes behavior. A rule written to an archive but ignored by the scheduler is a failed feedback loop, not successful learning.

## 3. Mechanism candidate

`OBSERVATION → EXPERIENCE → SCOPED_CONSTRAINT_CANDIDATE → ROUTING/DECISION_CONSUMPTION → OUTCOME_TRACE → EFFECTIVENESS_REVIEW → REVISION`

The loop is only complete when a later task's decision trace shows the candidate was consumed and its effect is independently attributable.

## 4. Invariants

- Preserve failures and counterexamples; do not rewrite them as success narratives.
- Experience must retain source, task identity, conditions, scope, confidence/evidence and expiry/review criteria.
- Constraint creation is not automatic authority; it must pass the existing governance/validation path.
- The decision consumer must be observable: show which rule was considered, selected, suppressed or overridden and why.
- Success and failure both update the evidence base; a constraint may be narrowed, expired or revoked.
- A later comparable task must show a behavior delta before claiming learning or reuse.
- Environmental changes and unrelated model variance must be separated from the effect of the candidate rule.

## 5. Constraints and counterexamples

- A stored AVOID marker that does not affect routing is an explicit historical counterexample.
- A manual status change may prevent immediate repeated failure, but it does not prove automated experience-to-constraint closure.
- A green unit test or generated report does not prove the production scheduler consumed the constraint.
- A prediction branch or simulated future is not a real-world outcome.
- A new rule that overgeneralizes one failure can block valid tasks; retain scope and changed-condition tests.
- Do not infer that AetherFlow's memory promotion by importance/access count implements the same feedback loop.
- Do not infer that R1's health-restart loop learns from failures; it is operational repair, not cognitive policy revision.

## 6. Root alignment

- ALIGNED: reality evidence and counterexamples may revise operational models; philosophical/root authority remains protected.
- ALIGNED: experience is not learned until it changes a later comparable decision and survives independent review.
- PENDING: which R1 modules originally carried success_cases/failed_cases and how those cases affected routing; the current public R1 snapshot does not show the full mechanism.
- REJECTED: treating archive presence, repeated retrieval, a self-authored summary, or a simulation score as proof of learning.

## 7. Current ACE mapping

| Existing ACE asset | Mapping | Evidence limit |
|---|---|---|
| core/experience_deposition.py | Stores structured experience and applies verification/downgrade rules | Source exists; current candidate audit does not prove every producer/consumer path is live |
| core/outcome_receipt.py | Outcome and independent evidence record | Recording a receipt is not itself behavior change |
| Validator / Guardian | Independent verification and governed acceptance | Must inspect actual call sites/receipts for the target task |
| core/knowledge_reuse.py (PR #26 candidate) | Conservative candidate retrieval/reuse gate | Default disabled/dry-run; no claim of production reuse |
| 04_PROTOCOLS/DIGEST_STATE.v1.md §§2–4 | Explicit lifecycle and second-comparable-task learning gate | Candidate protocol; no single end-to-end production proof |
| Existing TaskPool / routing constraints | Potential decision consumers | This receipt does not assert a new consumer or modify runtime routing |

Overall: [部分继承] at the experience, receipt, validation and candidate-reuse design level; [证据不足] for production feedback causing attributable second-task behavior change.

## 8. Validation method

T1:
- Choose one safe, bounded task with a known failure/counterexample.
- Record the initial decision path and baseline outcome.
- Deposit the experience through the existing authorized path.
- Verify that the candidate constraint is visible to the intended consumer, including its scope and expiry.
- Capture the next decision trace showing whether the constraint was considered and applied.

T2:
- Run a similar task with one material condition changed.
- Verify that the system reuses the relevant experience when applicable, suppresses it when the changed condition invalidates it, and records the outcome.
- Compare T1/T2 decision traces and have an independent reviewer assess attribution.

Negative controls:
- Candidate stored but not attached to the consumer.
- Same failure signature but different task scope.
- Stale/expired constraint.
- New evidence contradicting the prior rule.
- Successful simulation without real task execution.

## 9. Reuse test and status

- validation_method: planned T1/T2 with decision traces, consumer evidence and independent review; not executed in this session.
- reuse_test: no second comparable ACE task has yet demonstrated attributable behavior change from this unit.
- status: CANDIDATE
- transfer_status: NOT_TESTED
- promotion: NOT_REQUESTED
- rollback: withdraw or narrow the candidate constraint through existing governance; preserve the original failure and supersession history.

