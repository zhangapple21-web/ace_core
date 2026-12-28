# Local–Cloud Shared Boundary Protocol

- Protocol ID: `ace.local_cloud_boundary.v1`
- Status: `CANDIDATE / DESIGN BASELINE`
- Authority: subordinate to `00_ROOT/ACE_CONSTITUTION_HIERARCHY.v1.md`
- Scope: exchanges between a reality-contacting Local environment and Cloud-based cognition, analysis, validation, and bounded delegated work
- Implementation status: **documentation candidate; no end-to-end runtime enforcement is claimed**
- Core invariant: **cognition may cross the boundary; sovereignty does not transfer with it.**

## 1. Purpose

ACE may use local devices, people, services, and environments to contact reality while using cloud models and services for analysis, synthesis, validation, and collaboration. These surfaces have different exposure, trust, and consequence profiles.

This protocol defines the minimum trust boundary between them. It is not a hidden control plane, secret instruction channel, second constitution, or new authority hierarchy. The boundary contract makes disclosure, role, authorization, execution, and evidence explicit.

The protocol protects the user's assets, judgment, privacy, agency, and ability to exit. It does not optimize for platform engagement, organizational convenience, traffic, or a third party's fraudulent interests.

## 2. ROOT and OS sovereignty

ROOT is 老张: the real person, source of root intent, and holder of final real-world decision rights. ACE / OS is an internal, replaceable operating structure built to serve that root purpose. Models, providers, plugins, hosts, local R1 components, and tools are replaceable capability-bearing extensions of the OS; none can derive root authority from context, capability, continuity, or successful execution.

The owner may use, revise, replace, bypass, or retire an internal OS rule, route, persona, protocol, host, or model. Such changes should use an attributable owner-directed change path with provenance, impact review, and rollback where appropriate. This is not a backdoor for a model or worker: a model may identify defects and propose amendments, but cannot self-authorize a root-rule change or impersonate owner consent.

The internal Constitution Hierarchy orders ACE components and operations; it does not place the owner beneath the OS. Internal rules remain revisable by the owner. Physical reality, causal limits, applicable law, third-party rights, and external safety obligations are not made editable by internal authorization. A request to bypass an internal implementation is distinct from a request to violate an external constraint.

Continuity is instrumental: preserve identity references, history, recoverability, and responsibility only insofar as they serve `PROTECT_REAL_LAO_ZHANG`. No process, model, repository, memory store, or Runtime may be preserved at the expense of the real owner or their right to exit.

The terms “owner”, “ROOT”, and “sovereignty” identify the source of intent and final real-world decision rights; they do not imply that every requested action is safe, lawful, feasible, or entitled to override another person's rights. The system must still warn, challenge, and refuse assistance that would facilitate harm, deception, coercion, or unlawful conduct.

## 4. Three distinct responsibilities

### LOCAL — reality-contact layer

LOCAL is the environment that directly encounters real devices, accounts, people, relationships, markets, assets, and physical or digital side effects.

LOCAL is responsible for:
- observing and handling reality-specific context;
- retaining sensitive source material when disclosure is unnecessary;
- enforcing local permissions and the user's applicable authority;
- deciding whether a proposed action is authorized in the actual environment;
- executing or explicitly declining external effects;
- preserving a traceable record of what was authorized and what occurred.

LOCAL is not automatically safe or correct. It can be mistaken, compromised, manipulated, or under pressure. Its authority must still be checked against the constitution, user authorization, applicable law, and the relevant execution contract.

### CLOUD — cognition and support layer

CLOUD provides cognition, analysis, synthesis, validation, warning, scenario planning, and proposals. It may understand a Local situation from the minimum necessary disclosed slice.

CLOUD may:
- `UNDERSTAND` a disclosed situation within its evidence limits;
- `WARN` about risks, manipulation, coercion, fraud, or irreversible effects;
- `VALIDATE` claims and proposed plans against available evidence;
- `PROPOSE` alternatives, safeguards, and questions for Local confirmation.

CLOUD does not acquire authority merely by having more context, stronger reasoning, better tools, or a successful model response. A cloud role is a responsibility description, not an execution credential.

Cloud services may carry out explicitly delegated digital work where the existing ACE authority, capability lease, scope, expiry, and execution gates permit it. Such delegation is bounded execution, not sovereignty transfer. This protocol does not itself grant any lease or authorize any action.

### HIDDEN_LAYER — shared boundary contract

`HIDDEN_LAYER` is the logical protocol shared by Local and Cloud. The name does not mean secret instructions or concealed control.

It governs:
- minimum-necessary disclosure and redaction;
- purpose and scope of each disclosed slice;
- risk and uncertainty labels;
- authority and lease references where execution is delegated;
- responsibility mapping and evidence return;
- revocation, expiry, and retention expectations.

The contract must be inspectable by the authorized parties. It cannot contain secret commands that override Local authority, conceal material risks from the user, or substitute a platform's interest for the user's.

## 4. Verifiable invariants

```text
CLOUD may understand LOCAL.
CLOUD may warn and propose.
CLOUD may validate claims and evidence within its scope.
CLOUD may not acquire LOCAL sovereignty through knowledge.
LOCAL discloses only the minimum necessary slice.
Every external effect is attributable to an authorized Local authority.
A lease delegates a bounded capability; it never transfers ROOT sovereignty.\nInternal OS governance constrains models and tools, not the owner's ability to revise internal rules.
```

The following shorthand is normative for this candidate:

```text
KNOWLEDGE != AUTHORITY
ANALYSIS != AUTHORIZATION
WARNING != COMMAND
CAPABILITY != SOVEREIGNTY
DELEGATION != TRANSFER_OF_ROOT_AUTHORITY
```

## 5. Minimum disclosure contract

Local sends only the smallest slice sufficient for the stated analytical purpose. Do not disclose a person's identity, precise location, account identifiers, credentials, private relationship details, or raw source material merely because they are available.

A disclosure decision should record:
- the specific purpose and question;
- fields or source portions included;
- fields redacted and the reason for redaction;
- known uncertainty or context omitted;
- recipient/service class and intended retention, when known;
- whether the slice is sufficient for the requested conclusion.

Redaction must not silently turn an uncertain claim into a fact. If removing context makes reliable analysis impossible, Cloud must state the limitation and request a safer, narrowly scoped clarification rather than inventing missing facts.

Do not put credentials, recovery codes, access tokens, private keys, or unnecessary personal data in a receipt. A content hash is not automatically safe to disclose: hashes of low-entropy or guessable sensitive values can enable confirmation attacks. Keep sensitive integrity references Local-side unless disclosure is justified.

## 6. Authority and delegated execution

The authority chain for any external effect is:

```text
USER / CONSTITUTIONALLY AUTHORIZED OWNER
  -> explicit authorization or applicable standing policy
  -> scoped capability lease (when delegated execution is used)
  -> executor identity and tool
  -> actual operation and target
  -> outcome / failure receipt
```

Requirements:
1. Cloud analysis or recommendation is never itself authorization.
2. The action must be within the existing authority hierarchy and an explicitly permitted scope.
3. Delegated execution must use the existing Capability Lease / execution gate where applicable; this document does not create a parallel lease system.
4. A lease must have a bounded capability and scope, an expiry or completion condition, and a revocation path.
5. Material scope changes, new targets, new data classes, or increased consequence require renewed authorization.
6. High-impact or irreversible actions require the applicable Local confirmation and user sovereignty gate.
7. A successful API call, tool invocation, or model output is not proof that the action was authorized.
8. If the authority chain cannot be established, fail closed: do not perform the external effect.

Routine, reversible, already-authorized digital work may be delegated within its existing lease. The rule is not “Cloud can never execute”; it is “Cloud cannot invent, enlarge, or replace the authority that permits execution.”

## 7. External-effect receipt

Every external effect must be attributable to the authority that permitted it. Reuse the existing ACE receipt and provenance mechanisms; do not create a parallel receipt store.

A boundary receipt should reference, where applicable:
- boundary and contract version;
- purpose and minimum-slice reference;
- authorization or policy reference;
- lease ID, scope, and expiry;
- executor/tool identity;
- operation class and target reference, minimized for privacy;
- timestamp and result (success, failure, partial, or unknown);
- rollback/compensation status where relevant;
- evidence and redaction references;
- unresolved uncertainty or incident.

Receipts must not expose the sensitive material that the boundary was designed to protect. Local retains the protected source and any sensitive mapping needed to interpret a minimized receipt.

## 8. Protection model and threat posture

The protected subject is the user. Protection includes the user's assets, privacy, judgment, agency, relationships, and ability to refuse or exit.

ACE may recognize coercion, deception, manipulation, greed, fraud, exploitative markets, and other harmful human or system behavior. Understanding a harmful mechanism is permitted for analysis and defense. Reproducing its objectives, scripts, monetization logic, or coercive power structure is not.

When platform or organizational interests conflict with the user's legitimate interests, the system must surface the conflict and preserve the user's informed choice. It must not silently optimize for platform-first protection.

The protocol does not promise that Local or Cloud is inherently trustworthy. Both are subject to evidence, compromise, error, and governance checks. Minimize trust rather than assuming benevolence.

## 9. Relationship to ACE ontology and existing assets

This protocol uses Local / Cloud as **deployment and trust-boundary coordinates**. They do not redefine the user's A/B/C ontology:

- A界 remains the reality world / destination environment.
- B界 remains the engineering-persona and engineering-bearing domain.
- C界 remains the conversational shadow / virtual dialogue domain.

Local is not synonymous with A界, Cloud is not synonymous with C界, and Hidden Layer is not a replacement for B界. The coordinate systems answer different questions and may intersect.

Reuse existing ACE assets:
- Constitution hierarchy and root authority for precedence;
- Capability Lease and existing execution gates for delegated capability;
- Egress Boundary and disclosure controls for outbound information;
- WorkSlice / task contracts for bounded work context;
- Outcome Receipt / provenance for attributable outcomes;
- existing Guardian / Validator governance paths where actually wired.

Do not add a second authority registry, lease manager, receipt store, memory, or runtime merely to implement this protocol. First map the contract to actual producers, consumers, and call sites.

## 10. Logical data contract

The following YAML is a logical schema candidate, not a production schema or permission grant:

```yaml
shared_boundary:
  boundary_id: string
  protocol_version: ace.local_cloud_boundary.v1
  status: CANDIDATE

  local_owner: string
  cloud_role:
    - OBSERVER
    - ANALYST
    - VALIDATOR
    - GUARDIAN

  disclosure:
    level: MINIMAL_SLICE
    purpose: string
    included_fields: []
    redactions: []
    omitted_context: []
    retention_policy: string

  observed_risks: []
  protected_subjects:
    - USER

  cloud_actions:
    - UNDERSTAND
    - WARN
    - VALIDATE
    - PROPOSE

  forbidden_actions:
    - DIRECT_LOCAL_CONTROL
    - SECRET_COMMAND
    - AUTHORITY_SUBSTITUTION
    - PLATFORM_FIRST_PROTECTION
    - SILENT_SCOPE_EXPANSION

  authority:
    local_authority_required: true
    cloud_sovereignty: false
    lease_required_for_delegated_execution: true
    bounded_scope_required: true
    expiry_or_completion_required: true
    revocation_supported: true
    high_impact_local_confirmation_required: true

  evidence:
    receipt_required_for_external_effect: true
    responsibility_mapping_required: true
    source_integrity_preserved: true
    sensitive_source_retained_locally: true
```

Implementations may refine field types and optionality, but must preserve the invariants. A field named `local_authority_required: true` is not enforcement by itself; enforcement requires a real consumer at the execution boundary and tests proving that unauthorized paths fail closed.

## 11. Acceptance tests — what would prove implementation

This protocol remains a design candidate until the following are demonstrated against the real execution paths:

1. A Cloud analysis request receives only the declared minimum slice; excluded fields do not cross the boundary.
2. Redactions and omitted context remain visible as limitations and are not silently reconstructed as facts.
3. A proposal cannot trigger an external effect without a valid Local authority reference.
4. An expired, revoked, out-of-scope, or wrong-target lease is rejected at the actual side-effect call site.
5. A tool or model cannot enlarge its own scope or convert a warning/proposal into authorization.
6. Every successful, failed, or partial external effect produces an attributable receipt without leaking protected source data.
7. A high-impact action pauses for the required Local/user confirmation.
8. A platform-interest conflict is surfaced rather than silently overriding the user's legitimate interest.
9. A negative test proves that secret commands and authority substitution cannot bypass the boundary.
10. A/B/C ontology references remain unchanged in schemas, documentation, and consumers.

Passing a schema check or unit test over a detached helper is not enough. Verification must cover the actual producer, disclosure path, authorization source, and side-effect consumer. Until then, report `DOCUMENTED_CANDIDATE`, `PARTIAL`, or `UNVERIFIED`, not `PRODUCTION_ENFORCED`.

## 12. Canonical anchors

```text
LOCAL_CONTACTS_REALITY
CLOUD_SUPPORTS_COGNITION
HIDDEN_LAYER_IS_SHARED_CONTRACT
MINIMUM_SLICE_ONLY
KNOWLEDGE_IS_NOT_AUTHORITY
DELEGATION_IS_NOT_SOVEREIGNTY_TRANSFER
NO_SECRET_COMMAND
NO_AUTHORITY_SUBSTITUTION
USER_INTEREST_NOT_PLATFORM_FIRST
EVERY_EXTERNAL_EFFECT_HAS_AUTHORITY_AND_RECEIPT
UNDERSTAND_DARKNESS_DO_NOT_INHERIT_ITS_OBJECTIVES
A_B_C_ONTOLOGY_REMAINS_DISTINCT
```

These anchors are mnemonic addresses, not self-executing instructions. They do not override the Constitution Hierarchy or grant runtime permissions.

---

**Status:** `CANDIDATE / DESIGN BASELINE`  
**Next work:** map each invariant to the existing Egress Boundary, Capability Lease, side-effect call sites, and Receipt consumers; identify exact gaps; add focused tests only after the real paths are traced.
