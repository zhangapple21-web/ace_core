# ACE Ecological Stewardship Protocol v1.0

**Status:** Proposed normative engineering protocol  
**Scope:** Every AI/Agent/worker undertaking work in any ACE repository or capability domain  
**Authority:** Subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`, ROOT_164 and existing governance; this document creates no new sovereignty or production authority.  
**Purpose:** Make existing civilization maps, repository rules and continuity contracts operative in the engineering lifecycle, preventing repeated reinvention and orphaned project knowledge.

## 1. Core rule

An ACE contributor is responsible not only for the requested task, but also for the integrity of the ACE structures it touches: identity and authority boundaries, canonical sources, repository lineage, reusable capabilities, memory/knowledge references, recovery paths and change history.

A task is not ecologically complete merely because its local code or deliverable works. It is complete only when its relationship to the existing ACE ecology has been checked and the resulting change can be discovered, understood, governed and recovered by a later contributor.

This protocol operationalizes existing principles in `AGENTS.md`:
- Asset Before Action (OPS-001)
- Find Before Build (OPS-002)
- Recovery First (OPS-004)
- Repository is civilization bus
- Reuse first; Distill before archive; Archaeology before abstraction
- Autonomous acceptance owned by the main steward

It does **not** create a second repository map, capability registry, task scheduler, memory index, governance authority or promotion pipeline.

## 2. Existing authoritative entry points — reuse, do not clone

Before creating a new index, map, protocol, registry or recovery tool, inspect the existing sources below and update the correct owner rather than creating a parallel one:

| Concern | Existing entry point | Use |
|---|---|---|
| Session operating rules | `AGENTS.md` | Mandatory first-read and engineering constraints |
| Canonical repository roles / recovery inventory | `recovery/REPOSITORY_MAP.md` | Repository identities, roles, branches, lineage clues, evidence and unknowns |
| World restore / remount | `recovery/ACE_RECOVERY_MAP.md` | Recovery order, restore boundaries and acceptance |
| Keep / merge / archive / delete | `docs/REPOSITORY_ASSET_GOVERNANCE_BASELINE.v1.md` | Evidence-based asset lifecycle decisions |
| Evolution source intake | `08_GOVERNANCE/evolution_kernel_sources.v1.json` | Source registration and disposition |
| Authority / relation audit | `08_GOVERNANCE/ACE_P1_AUTHORITY_RELATION_AUDIT.v1.md` | Canonical identity, authority locator, state and relationship |
| Current work state | `CURRENT_STATE.md` | Dated operational snapshot; historical sections must not be mistaken for current state |

These are distinct views with different owners, not interchangeable copies. Preserve their boundaries and update the owning source when evidence changes.

**Freshness rule:** A dated map is a recorded observation, not a live guarantee. Re-check remote repository visibility, default branch, HEAD, PR state, file existence and relevant consumers before making a current claim. If two sources conflict, record the conflict as `UNKNOWN / CONFLICTED`; do not silently select one. In particular, a repository inventory entry and a GitHub repository description that disagree must trigger verification, not assumption.

## 3. Mandatory preflight — before implementation or project creation

The responsible AI must complete and record the following checks before creating a repository, project, major module, protocol, registry or parallel implementation:

1. **Load governing context.** Read `AGENTS.md`, the constitution hierarchy and the relevant domain protocol. Identify any R1 referral boundary. A model, worker or project cannot override these authorities.
2. **Recover first.** Inspect the current branch/worktree/PR state and recovery point. Do not overwrite, reset, clean or assume a dirty checkout is disposable.
3. **Search existing assets.** Search the canonical GitHub repositories, relevant local/workspace sources, archives, PRs, RFCs and prior evidence in the order defined by `AGENTS.md`. Search by function and behavior, not just by proposed project name.
4. **Identify canonical ownership.** For every relevant result, classify it as canonical source, active consumer, extension, mirror/backup, migration, experiment, archive, external reference or unknown. Record repository, path, branch/ref, observed HEAD and evidence source.
5. **Trace lineage and consumers.** Check whether the candidate is a fork, copy, migration, superseding implementation or independent capability. Inspect actual imports, runtime wiring, CI, scripts, documented entry points and downstream consumers. Similar names or directory shapes alone do not prove duplication.
6. **Compare before build.** State whether the requested outcome is already available, partially available, blocked, obsolete, or genuinely absent. Compare behavior, contracts, data ownership, tests, recovery and authority—not just file names.
7. **Choose the smallest ecological change.** Prefer, in order: use existing capability; repair its canonical source; extend it compatibly; integrate an existing extension; create a new bounded capability only when evidence demonstrates a real gap.
8. **Declare uncertainty.** If the map is stale, the repository is inaccessible, a consumer is unknown, or evidence is incomplete, preserve that uncertainty. Do not convert absence of search results into proof of non-existence.

### Preflight outcome

Every material task records one of:
- `REUSE_EXISTING`
- `REPAIR_CANONICAL`
- `EXTEND_CANONICAL`
- `INTEGRATE_EXISTING_DOMAIN`
- `NEW_CAPABILITY_JUSTIFIED`
- `BLOCKED_BY_EVIDENCE_OR_AUTHORITY`

A `NEW_CAPABILITY_JUSTIFIED` outcome must include: searched scope, nearest existing assets, why they cannot satisfy the need, proposed canonical owner, expected consumers, dependency/authority boundaries, recovery plan and retirement/supersession strategy.

## 4. Repository and asset stewardship

Git is the shared civilization record, not merely a code upload destination. For every material change, the responsible AI must preserve:

- **Identity:** what the repository/artifact is and what it is not.
- **Authority:** which location is canonical and who/what may change it.
- **Lineage:** created, copied, forked, migrated, mirrored, superseded or unknown.
- **Relations:** dependencies, consumers, references, data flows and optionality.
- **State:** active, candidate, staged, blocked, deprecated, archived or unknown.
- **Evidence:** observed refs/SHAs, tests, source paths, receipts and unresolved gaps.
- **Recovery:** how the artifact and its required state can be restored elsewhere.
- **History:** why the change happened, what it replaces, and how to reverse or supersede it.

Use the existing lifecycle vocabulary:
- `KEEP`: preserve a canonical source, unique consumer, asset or evidence.
- `MERGE`: only after same responsibility and consumer boundary are proven, migration is verified, and one canonical owner is declared.
- `ARCHIVE`: remove from active paths while retaining a verifiable historical/recovery record.
- `DELETE`: only when no unique consumer, asset, evidence or recovery dependency remains and a verified recovery point exists.

Never equate “similar” with “duplicate.” Never equate “old” with “useless.” Never equate “private” with “safe.” Never equate “not found” with “does not exist.”

Remote repository deletion, branch deletion, force-push, history rewrite, destructive migration, production cutover and changes to root/governance authority require the applicable explicit authorization. Do not hide behind blanket caution: within authorized scope, investigate and execute reversible, evidence-backed maintenance rather than leaving known duplication unmanaged.

## 5. Project-to-ACE experience return

Every project or plugin is a capability domain, not a separate ACE identity or permanent runtime. Work in a domain must classify its outputs before closure:

1. **Project-local asset:** remains owned by that project; do not force it into core.
2. **Reusable experience:** a verified method, failure lesson, decision pattern, test strategy or operational constraint that another domain can consume.
3. **Ecological candidate:** a cross-domain pattern proposed for ACE grammar, state tokens, relationship model, recovery contract or governance.
4. **ACE-native rule/capability:** accepted only through the existing evidence, review and governance path.

For reusable experience and candidates, preserve the originating project, source artifact/ref/hash, observed facts, decision context, failed alternatives, limitations, validation evidence, epistemic status, proposed ACE mapping and downstream consumer/use. Do not promote a project-specific convention into a global invariant merely because it worked once.

The return path is:

`Project/Plugin → Observation & Evidence → Distillation → ACE grammar/relationship mapping → Existing validation & governance → Registry/Memory/Knowledge owner → Reuse by another domain`

Use the existing `ExperienceDeposition`, Guardian/Governor and knowledge lifecycle where applicable. Do not invent a parallel deposition or promotion route. A stored experience file is not, by itself, proof that it was validated, adopted or consumed.

## 6. Postflight — before declaring work complete

The responsible AI must verify and record:

- The canonical owner was changed; no accidental second source of truth was created.
- Existing consumers and dependent repositories were checked for compatibility.
- Tests and checks correspond to the actual changed behavior; documentation-only work is not described as runtime integration.
- Repository maps, capability/authority records and recovery instructions were updated at their existing owning locations when the change affects them.
- New knowledge is classified as project-local, reusable, candidate or accepted; no unreviewed promotion is implied.
- The diff is scoped, reviewable and free of credentials or private assets.
- A later AI can locate the work, understand the decision, reproduce the validation and continue without relying on this chat.
- Unresolved risks, inaccessible repositories, missing evidence and required human decisions are explicit.

A completion record must include: task/outcome, repositories and refs inspected, canonical owner, reuse/new-build decision, files changed, tests/evidence, lineage/consumer impact, knowledge-return disposition, recovery/rollback path and remaining unknowns.

## 7. Stewardship failure conditions

The task must not be reported as ecologically complete if any of the following occurred without an explicit, documented exception:

- A new project/module was created without a relevant existing-asset search.
- A second implementation or registry was created while the canonical owner remained unknown.
- A known duplicate or stale source was ignored without a disposition or reason.
- A material project result was closed without classifying reusable experience.
- A map or recovery claim was copied forward without checking its date and evidence.
- A local test or design document was presented as proof of production wiring.
- A destructive action was taken without authority, impact analysis or recovery evidence.
- Handoff depends on the previous model, chat window or machine rather than repository-backed structure.

When blocked, the AI must produce a bounded evidence report and a safe next action—not silently create another project and not claim completion.

## 8. Relationship to the ACE ontology

This protocol operationalizes the following design baseline:

> ACE is not a collection of projects running on one computer or one model. Computers are temporary carriers, models are temporary supplies, and projects are temporary capability domains. ACE itself is the continuity-bearing ecological entity that carries identity, cognition, relationships, memory and governance.

Therefore:
- a device change is not ecological death;
- a model change is not cognitive reset;
- a process termination is not resident erasure;
- a project ending does not erase reusable experience;
- an environment migration must preserve discoverable identity, structure, relations, history and recovery paths.

The model is a translator; structure is the carrier. The work of every AI contributor must strengthen that carrier rather than make ACE dependent on the contributor.

## 9. Acceptance boundary

This document defines a mandatory engineering procedure for contributors who load and follow `AGENTS.md`. It does **not** claim that every external model/client automatically enforces the procedure, that the daemon currently gates every project creation through it, or that all repositories have been reconciled. Such claims require a separate implementation audit and executable enforcement evidence.

**Version:** 1.0  
**Change policy:** Amend this protocol through a reviewed PR; preserve previous decisions and evidence. Changes to ROOT_164, sovereignty or constitutional meaning require R1 referral.
