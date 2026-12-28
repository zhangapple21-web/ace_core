# DIGEST_RECEIPT — R1 Distributed Processing & Goal Recovery

- unit_id: R1-DISTRIBUTED-PROCESSING-001
- schema: DIGEST_STATE canonical-unit contract
- source_date: 2026-12-27 archaeology; owner description 2026-12-25
- status: CANDIDATE
- transfer_status: NOT_TESTED
- root_alignment: ALIGNED_PENDING_VALIDATION
- ace_mapping: PARTIAL
- evidence_grade: OWNER_SUPPLIED_DESIGN + SOURCE_REFERENCED_CODE + INFERENCE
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

### Primary owner-source anchors

1. User message, 2026-12-25T13:34:07Z:
   - message_id: 4b3dbe9e-9544-4355-b586-9f74c6cc174e
   - content SHA-256: a8984bbfc7e6d9334d14da2d98cba7695be1fdb61b184f46ebea859aa29a1340
   - meaning: asks to reinterpret the five processing factories, free-zone decoupling, whitelist courier, curator penalty/guard, and experimentation.
2. User message, 2026-12-25T13:44:34Z:
   - message_id: cd45b290-48e9-4bc1-bdd9-7b85c0628c26
   - content SHA-256: 865e0f1a431c9e89c80f672785ca6c8941472af8526dea2f96acd910b2b78a38
   - meaning: describes a goal being decomposed into labeled parts, processed separately, carried by an allowlisted courier, recognized by the curator, reconnected to its original context, then explored and validated in the Free Zone.
3. Historical reconstruction note:
   - archive path: 疯子_data.zip / data/memory/所有对话/主对话/recent_memory/project/r1_distributed_goal_recovery_labeled_parts_20261225.md
   - file SHA-256: 7a19e2637808302b54f63b704ecd82eadd8fc813a99ea64beb9d18488e202b6b
   - note itself records this as owner-described design intent, not proof of a deployed five-factory runtime.

### Related historical implementation evidence

4. Public R1 repo, commit 0c412b4d1ccb23ecc1d53333214f4f4fa9de9f53:
   - five_realms.loader.js, blob 531028c9221002fba5bc4f0e81e3efdd08488354
   - security_policy.js, blob 2e148afe1d10a8e8b1aa80b034f3cd07c209ef48
   - R1_Gateway.js, blob d924f0c393727c168b9c0f7db0126261caeb6fff
   - evidence: configuration loading and a blacklist/source-universe/identity-whitelist admission gate exist in source. These files do not implement the described distributed five-factory decomposition and courier/curator recovery loop.
5. AetherFlow source listing:
   - archive path: 疯子_data.zip / data/memory/所有对话/主对话/recent_memory/project/r1-archaeology/fragments/aetherflow-v2.1.0-full-source.txt
   - SHA-256: be8a5d7bf939dbab027e6b3552267324c9353b7314bd80d4eec18c3d8d218d3d
   - contains intent parsing, action registry, plan execution and memory modules; it is a separate framework artifact and not proof of the five-factory mechanism.

## 2. Raw semantics

A real-world intention may be valuable but not immediately executable in the current mainline. The system should not discard the intention or force premature execution. It decomposes the intention into smaller parts; each part retains source, purpose, relation, status, scope, permission and trigger metadata. Specialized processing may happen separately. A controlled courier transfers eligible parts across a boundary. A curator reconnects them to the original intention/context. The Free Zone tests the reconstructed candidate. Only a validated candidate may be proposed for return to the reality/mainline path.

## 3. Mechanism candidate

`GOAL → DECOMPOSE → LABEL → PARALLEL_PROCESS → ALLOWLISTED_TRANSFER → CONTEXT_RECONNECTION → SANDBOX_VALIDATE → GOVERNED_RETURN`

This is a goal-continuity and evidence-carrying decomposition pattern, not a requirement to implement exactly five workers or five physical services.

## 4. Invariants

- Original intent must survive decomposition; parts cannot become orphaned fragments.
- Every part retains provenance, relation-to-goal, scope, state, and trigger conditions.
- Cross-boundary transfer is allowlisted and purpose-limited.
- Reconnection uses source/relationship labels, not filename similarity alone.
- Free-Zone results are candidates; exploration never grants real-world execution authority.
- The whole can be reconstructed from related parts without pretending that isolated parts contain the whole.

## 5. Constraints and counterexamples

- “Five factories” is a historical design label/count, not a proven universal number or an ACE architecture requirement.
- The R1 repo's five_realms loader is a config loader, not evidence of five processing factories.
- The security policy proves a source-universe and identity gate in code, but not the complete courier workflow.
- AetherFlow's action planner is a different, simplified task-execution mechanism; do not conflate it with distributed cognitive smelting.
- If provenance or original-goal linkage is lost, do not reconstruct by guess.
- If the receiving boundary cannot verify identity, scope, or data class, reject or quarantine the transfer.
- If the Free-Zone result conflicts with root intent or evidence, preserve the conflict; do not auto-return it to mainline.

## 6. Root alignment

- ALIGNED: preserve intention, provenance, boundaries, controlled exploration, and validation before reuse.
- PENDING: exact number and role of processing nodes; actual historical trigger semantics; exact curator/courier implementation.
- REJECTED AS ASSUMPTION: five processing factories must become five ACE runtime services.

## 7. Current ACE mapping

| Existing ACE asset | Mapping | Evidence limit |
|---|---|---|
| 08_ARCHAEOLOGY/ARTIFACT_DECOMPOSITION_PIPELINE.md | Existing manual four-layer decomposition of external artifacts | Documented v1 manual flow; no claim of automatic distributed workers |
| 04_PROTOCOLS/DIGEST_STATE.v1.md §§2–5 | Decompose, decouple, root-align, canonicalize, address, verify, behavioral inheritance | Protocol status is candidate/design baseline, not one proven end-to-end production pipeline |
| core/semantic_seed.py | Candidate representation / provenance boundary | PENDING, sandbox-report-only, no production promotion |
| core/ruin_smelter.py | Failure/repetition classification and bounded reopen logic | Not a five-factory pipeline |
| core/skill_generator.py | Candidate extraction of reusable execution patterns | A generated skill is not validated merely by clustering |
| Free Zone | Isolated exploration/validation | Exploration does not authorize return to mainline |

Overall: [部分继承] at the documented/candidate level; [证据不足] for a fully wired distributed decomposition/courier/curator runtime.

## 8. Validation method

T1:
- Select one safe, non-sensitive real objective that cannot be completed immediately.
- Decompose it into at least three independently processable parts.
- Record source, goal relation, status, scope, permission, and trigger for each part.
- Transfer one part across a controlled boundary; reject an unallowlisted or scope-mismatched part.
- Reconnect the accepted parts to the original objective and run a sandbox validation.
- Confirm no candidate obtains production authority merely by returning.

T2:
- Repeat with a different domain and a changed condition (for example, a different project board or a changed data classification).
- Check whether the same provenance/label/transfer rules are applied without copying the first task's specific parts.
- Measure whether the system recovers the original goal with less manual reconstruction and no boundary regression.

Negative controls:
- Remove the goal link from a part.
- Use a stale or mismatched source label.
- Attempt transfer from an unallowlisted source.
- Attempt to treat a Free-Zone result as production authorization.

## 9. Reuse test and status

- validation_method: planned T1/T2 with negative controls; not executed in this session.
- reuse_test: no second comparable ACE task has yet demonstrated attributable behavior change from this unit.
- status: CANDIDATE
- transfer_status: NOT_TESTED
- promotion: NOT_REQUESTED
- rollback: quarantine the candidate and preserve original source links if provenance, root alignment, or transfer scope fails.

