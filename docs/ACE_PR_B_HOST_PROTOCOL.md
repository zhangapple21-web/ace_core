# ACE PR-B — Host-Side Pure Protocol

Date: 2026-12-25
Status: IMPLEMENTATION CANDIDATE
Base: `main@05b4de434e01c3c90e3fe0d186167ae3b66c6294`

## Purpose

Implement the first host-side protocol primitives from the PR-A design direction without connecting them to the production daemon or granting execution authority.

This slice is deliberately limited to:

1. deterministic JSON canonicalization and SHA-256 digests;
2. Slice envelope, content hash, identity, version and reference validation;
3. deterministic TensorContext assembly from caller-supplied records;
4. RouteDecision shape, full assembled-context envelope binding, Slice-set and expiry validation.

## Existing ACE boundaries preserved

- The module is isolated from AceDaemon, TaskPool, MinerPool, MemoryGateway, MemoryIndex, provider clients and filesystem state.
- The caller supplies the Slice catalog. The module does not retrieve, mutate, persist, or promote Slice records.
- TensorContext is a descriptive, task-bounded context projection. `capability_view` is descriptive only; it does not grant capabilities.
- A RouteDecision is a proposal/selection record. `PASS` is not an authorization, Lease, execution result, or provider dispatch.
- No external action, model call, task creation, memory write, or daemon startup is performed.

## Validation rules

- Unknown fields are rejected for the protocol envelopes implemented here.
- IDs and references must be non-empty canonical strings; duplicate reference lists are rejected.
- Slice types use the PR-A canonical names: `KnowledgeSlice`, `PersonaSlice`, `EvidenceSlice`, and `WorkSlice`.
- Slice versions must be positive integers (booleans are not accepted as integers).
- Canonical JSON rejects non-string object keys and non-finite numbers rather than silently coercing them.
- Slice hashes are computed over canonical JSON with the envelope's own `hash` field omitted.
- Selected Slice references must resolve to the supplied catalog and match ID, version and digest.
- TensorContext input is copied and normalized; its state digest is deterministic.
- Route selected/suppressed Slice IDs must be disjoint and contained in the assembled context.
- `capability_view` entries are restricted to selected Slice references with `grant_source: NONE`; unknown fields and grant-like sources are rejected.
- Route expiry must be timezone-aware and strictly later than the validation clock.
- Route validation rechecks the complete TensorContext envelope (required/unknown fields, nested records, Slice reference shape and duplicate IDs) before checking its digest; a caller cannot make a malformed context acceptable merely by recomputing the digest.

## Deliberate non-goals

This PR does not implement:

- Capability Gateway, Lease issuance/revocation, L0-L4 or L0-L6 authority decisions;
- Receipt persistence, signature/attestation, Checkpoint or Recovery;
- Kernel mutation, MemoryGateway/MemoryIndex integration, promotion or learned reflex;
- production AceDaemon wiring, provider routing, model invocation, hardware identity or OS sandboxing;
- a claim that the uploaded PR-A candidate schema has been integrated into the canonical repository or that production `ace_core` integration is proven.

The existing ACE L0-L6 constitution hierarchy remains the authority registry. PR-B must not create a competing L0-L4 hierarchy.

## Tests

`ops/test_ace_host_protocol.py` covers valid Slice references, hash mismatch, invalid types/versions, boolean-version confusion, deterministic context assembly, missing/duplicate Slice references, malformed nested work records, Route PASS non-authority, invalid route classes/decisions, context-bound Slice selection, timezone and expiry, context digest tampering, malformed or unknown fields in re-hashed forged contexts, and naive validation clocks.

The GitHub Actions workflow runs the repository's portable verification script and then the focused PR-B pytest file. A green result proves only this bounded host protocol slice and the existing portable checks—not production integration or real model behavior.

## Acceptance boundary

PR-B may be called host-protocol-tested only after the focused tests and portable CI pass on the committed branch. Production integration remains `NOT_PROVEN` until a later adapter PR is independently reviewed and tested against the real runtime.
