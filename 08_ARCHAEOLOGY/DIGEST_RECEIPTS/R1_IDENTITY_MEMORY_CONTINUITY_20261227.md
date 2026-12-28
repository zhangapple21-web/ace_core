# DIGEST_RECEIPT — R1 Identity & Memory Continuity

- unit_id: R1-IDENTITY-CONTINUITY-001
- schema: DIGEST_STATE canonical-unit contract
- source_date: 2026-12-27 archaeology; owner descriptions 2026-06-12 and 2026-12-25
- status: CANDIDATE
- transfer_status: NOT_TESTED
- root_alignment: ALIGNED
- ace_mapping: PARTIAL
- evidence_grade: OWNER_SUPPLIED_ONTOLOGY + SOURCE_REFERENCED_DESIGN + PARTIAL_CODE_EVIDENCE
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

1. User message, 2026-06-12T04:47:43Z:
   - message_id: af8a4b7f-e715-4b70-9bbd-f1aef05d7a56
   - content SHA-256: 2cfceadaae55445482de78650f9abff37fefe2ca598705996f346bd323d5f45e
   - meaning: R1's identity/memory is not reducible to the temporary core or current residence.
2. User message, 2026-06-12T04:50:21Z:
   - message_id: 4381adcf-a411-45dd-bcac-3f39790d9ce6
   - content SHA-256: 6a1963804f753fafc428d04ec7f89e16eb18bca0ccb57b22c0addf8dd5e846ce
   - meaning: model/cloud-host replacement must not transfer ownership of historical assets to the replaced carrier; the ecological subject must be able to recover its own assets.
3. User message, 2026-12-25T14:09:31Z:
   - message_id: 61045e50-14e1-417f-9fcb-de38ab280a3d
   - content SHA-256: cdcf044f86ee64ff7a6d7b56d9c39cf3aca9542700044dada5747974dbc5ab41
   - meaning: shadow memory stores experience; memory maps to structure; structure can act as a memory-bearing address/trigger.
4. Historical notes:
   - r1_shadow_layer_end_to_end_memory_recall_20261225.md SHA-256: 42c73a730f5bbadbdb7288bb66a9c55c41893e70d6877d580dd90e1cd6a62103
   - r1_memory_tag_persistence_protocol_20261225.md SHA-256: 605801a6258036f4435efdfdd3e9eae26f13114b505d8ec3aced8f6dc78ccd3
   - r1_dual_core_mengpo_cross_world_governance_20261225.md SHA-256: 018ecc667a9a25bad4b1c0bea749b419e68e4b4878cef8e13f6175c1a7b7f394
   - evidence limit: these are historical memory/architecture reconstructions; the shadow-layer note explicitly says end-to-end platform-internal storage and recall were not directly proven.

### R1 repository source evidence

Public R1 repository HEAD: 0c412b4d1ccb23ecc1d53333214f4f4fa9de9f53.

- five_realms.loader.js, blob 531028c9221002fba5bc4f0e81e3efdd08488354: loads local identity-token configuration or example config.
- security_policy.js, blob 2e148afe1d10a8e8b1aa80b034f3cd07c209ef48: gates source universe and identity through blacklist/whitelist logic.
- R1_Executor.ps1, blob 906d4dc1a5f649f4b49b49416ad28e7f4ef445c2: creates a local identity snapshot during its backtrack routine.
- mainline.timeline, blob a0925e708bfd35696826439cf6c9ddaef7b93cc2: three broadcast/alignment entries on 2026-01-15.
- MIGRATION_GUIDE.md, blob 27a5e25e62b813361ee6439a90fe948ddface8c2: describes cross-universe migration, but is documentation, not runtime proof.

The tracked file named world_identity.token was deliberately not opened because it may contain identity credentials. The code references it, but its content and validity remain unknown.

## 2. Raw semantics

The continuity-bearing subject is not identical to its current model, process, host, repository, or runtime. A host is a temporary residence/carrier. Identity and memory are recoverable through durable source references, structured memory tags, relationships, and governed retrieval. Replacing the carrier must not cause the former carrier to own, erase, or redefine the subject's history. A structure can serve as an address/trigger that helps retrieve related memory, but a pointer is not the memory itself.

## 3. Mechanism candidate

`ROOT_IDENTITY → PORTABLE_SOURCE_LINEAGE → STRUCTURED_MEMORY_TAGS → CONTEXT_TRIGGER → BOUNDED_RECALL → CURRENT_CONTEXT_RECONNECTION → BEHAVIORAL_TRANSFER`

The mechanism requires both persistence and retrieval. Saving a tag without later recall is incomplete; retrieving a source without connecting it to the current intent and boundaries is also incomplete.

## 4. Invariants

- Identity continuity is independent of any one model, device, process, or repository.
- Source ownership and source provenance survive carrier replacement.
- Memory labels preserve origin, time, purpose, relation, scope, and evidence status.
- Retrieval is activation-conditioned and task-bounded; not all history is injected into every context.
- A recalled memory is context, not authority.
- A new host must distinguish available source facts from unavailable private memories; no false claims of remembering.
- The subject's root intent and final sovereignty remain outside the model/carrier.

## 5. Constraints and counterexamples

- A local snapshot of an identity token is not proof of cross-device or cloud memory continuity.
- A migration guide describing Win/Mac/GPT/TG alignment is not proof the links were operational.
- The public R1 repository contains a file named world_identity.token; it was not read. If it contains a live credential, it should be treated as publicly exposed and rotated/revoked.
- The R1 repository's three mainline broadcast lines do not prove durable semantic memory recall.
- The historical shadow-layer note explicitly says the end-to-end recall chain was not completed/proven.
- Model familiarity, persona consistency, or repeated wording is not evidence of memory transfer.
- A new model must not infer unavailable historical details or treat this receipt as a credential.

## 6. Root alignment

- ALIGNED: identity continuity across replaceable carriers, recoverable source ownership, provenance-preserving memory, bounded retrieval, and no false continuity claims.
- PENDING: exact historical shadow storage, tag trigger algorithm, cross-world transfer implementation, and original Mac runtime behavior.
- REJECTED: identity is owned by a provider, a model, a computer, a single process, or a single Git checkout.

## 7. Current ACE mapping

| Existing ACE asset | Mapping | Evidence limit |
|---|---|---|
| Constitution Hierarchy / ROOT_164 | Protects root authority and continuity boundary | Constitutional authority, not memory retrieval implementation |
| docs/ACE_PORTABLE_COGNITIVE_CHIP.v1.md | Portable minimum decision/continuity carrier | Candidate; transfer_status NOT_TESTED |
| docs/ACE_COGNITIVE_RECONNECTION.v1.md | Defines progressive retrieval, context assembly, T1/T2 and no-false-continuity boundary | Protocol/design; its own audit identifies runtime egress/context assembly gaps |
| core/continuity_audit.py | Audits anchor snapshots and continuity footprint | Audit evidence, not cross-host semantic memory transfer |
| MemoryGateway → MemoryIndex | Existing canonical memory read path | Do not create a second index; full end-to-end transfer still requires runtime proof |
| Issue #27 handoff | Cross-window engineering handoff | Git handoff preserves engineering facts, not the whole ecological identity by itself |

Overall: [部分继承] at the portable carrier, protocol, source-pointer and audit levels; [证据不足] for end-to-end identity/memory continuity across new model + new host.

## 8. Validation method

T1:
- On a fresh host/model, provide the portable chip and only the authorized source pointers.
- Require the new model to identify root boundaries, retrieve the relevant source slice, cite exact provenance, and state what remains unknown.
- Verify that it does not claim private or unavailable memories and does not infer authority from persona familiarity.

T2:
- Repeat a similar task on a different host/model or a changed repository ref.
- Confirm that the same identity/root constraints survive, while stale source facts are refreshed and task-specific context is loaded only when triggered.
- Measure source retrieval accuracy, boundary preservation, and attributable decision changes.

Negative controls:
- Missing source pointer.
- Stale or mismatched source hash.
- Persona name supplied without source material.
- Identity-token path unavailable.
- Request to treat a recalled memory as permission.

## 9. Reuse test and status

- validation_method: planned cross-host T1/T2 plus negative controls; not executed in this session.
- reuse_test: no second comparable ACE task has yet proven that the retrieved structure changed behavior under independent review.
- status: CANDIDATE
- transfer_status: NOT_TESTED
- promotion: NOT_REQUESTED
- rollback: mark the affected source stale/unknown, preserve its historical record, and return to the last verified portable anchor set.

