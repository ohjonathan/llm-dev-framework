---
id: v2-wave0-l4-receipt-resolution-binding-spec
type: atom
status: active
date: 2026-06-22
inputs:
  - docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md
  - manifest/lifecycle-receipt-inventory.schema.yaml
  - manifest/run-state.schema.yaml
---

# v2 Wave 0 — L4 receipt ↔ run-state binding (W0-L4)

This is the **L4 contract**: how a lifecycle receipt
(`manifest/lifecycle-receipt-inventory.schema.yaml`) binds to v2 run-state
(`run-state-v1`). It is authored against the frozen W0-T0 homes / FK rules in
`docs/v2/specs/v2-wave0-schema-homes-and-fk-reconciliation-spec.md` (the "FK
spec"), especially §7 (content-addressed binding) and §7.1 (the `run_id`
naming-collision rule). `wt-c1-state` is the sole writer of the receipt
inventory.

The entire L4 change is **additive and optional** — it adds reference fields,
not a new receipt category, not a `schema_version` bump, not a new `required`
entry.

## 1. The additive `route_resolution_sha256` binding

The canonical, content-addressed binding between a receipt and v2 run-state is
the **`route_resolution_sha256`** field (FK spec §7):

- It is the content hash (`^sha256:[0-9a-f]{64}$`) of the immutable L1
  `run-state-v1` `route_resolution` record (which uses the same field as its
  content address / PK).
- It is added as an OPTIONAL receipt property, modeled exactly on the existing
  optional route/endpoint metadata fields (`endpoint_origin_hash`,
  `route_attestation_profile_id`): a freestanding optional property, NOT added
  to any `required` list and NOT a `dependencies` trigger.
- It binds the resolution metadata with the **same hash discipline** as the
  existing `prompt_sha256` / `input_artifact_sha256` /
  `output_artifact_sha256` / `stderr_sha256` hashes — a receipt names the
  resolution by content, not by a freeform string.

This is the receipt inventory's primary FK into v2 run-state (FK spec §8):
`route_resolution_sha256` → the content-addressed `route_resolution` record in
`run-state-v1` (L1).

### 1.1 Canonical preimage (B3 — single source of truth in L1 §4.1)

A receipt binds to run-state **by content**, so both sides MUST agree on how
`route_resolution_sha256` is computed. The canonical preimage is normatively
defined in **L1 spec §4.1 "`route_resolution_sha256` canonical preimage"** and
is authoritative; this section restates it only to make L4 self-contained:

- The hash is `"sha256:" + lowercasehex(SHA-256(preimage))` where the preimage
  is the **RFC 8785 JCS** canonical serialization of the L1 `route_resolution`
  object with `route_resolution_sha256` itself EXCLUDED.
- All object keys (including the nested `execution_policy` and
  `capability_record_ref`) are sorted lexicographically by Unicode code point;
  UTF-8; no insignificant whitespace; no trailing newline; no BOM.
- Absent OPTIONAL fields are omitted from the preimage, never serialized as
  `null`.

The receipt does NOT recompute this hash — it copies the L1 record's content
address verbatim. Where this section and L1 §4.1 disagree, **L1 §4.1 wins**.

### 1.2 Dangling-hash policy

A receipt may carry a well-formed `route_resolution_sha256` whose matching L1
`route_resolution` row is not resolvable at receipt-validation time (the L1
store may be absent, out-of-band, or written by a different process). Because
the binding is content-addressed (not a live FK), the policy is:

- **Schema layer:** a syntactically valid `route_resolution_sha256`
  (`^sha256:[0-9a-f]{64}$`) is ACCEPTED. A dangling hash is NEVER a hard schema
  failure — the schema cannot and does not reach into the L1 store.
- **Verifier layer (Wave-1, when an L1 store is available):** an unresolvable
  hash is a **WARNING**, not a hard fail — it is reported (e.g.
  `route-resolution-binding-dangling`) and does not block the receipt. A
  receipt is never restamped to drop or rewrite the binding (SC-7).
- **Tamper invariant:** a dangling or even forged `route_resolution_sha256`
  changes NO strict-P3 verdict — strict-P3 eligibility derives from the
  route-trust / receipts axis, never from run-state (the no-restamp tamper
  fixture proves this).

A NEW receipt SHOULD only carry a `route_resolution_sha256` it can resolve;
the warning path exists for out-of-band / store-unavailable validation, not as
a license to mint unbacked bindings.

## 2. The additive coverage-manifest reference

L4 (alongside the W0-L2 coverage work) also adds an OPTIONAL
`coverage_manifest_path` (+ optional `coverage_manifest_sha256`) receipt
property pointing at the L2 `coverage-manifest-v1` schema's instances
(`manifest/coverage-manifest.schema.yaml`). This is an additive reference
only; the inventory does not own or edit the coverage-manifest body. Same
backward-compatibility discipline as §1.

**Co-dependence (should-fix).** A draft-07 `dependencies` rule makes
`coverage_manifest_sha256` REQUIRE `coverage_manifest_path` — a content hash
is meaningless without the path it hashes. Both fields remain OPTIONAL overall;
only the co-dependence is enforced when the hash is present. Legacy receipts
carry neither field and validate unchanged (SC-7); no `schema_version` bump.

## 3. SC-7 grandfathering charter

Every change here is governed by the **SC-7 grandfathering** rule:

- **No `schema_version` bump.** The inventory `schema_version` enum stays
  `[1, 2, 3, 4]`. A version bump would break grandfathering — older receipts
  and older verifiers fail closed on an unknown `schema_version`.
- **No new `required` field.** The new fields are optional everywhere.
- **Every existing receipt validates UNCHANGED.** Existing receipts carry
  none of these new fields and remain valid. (Verified: all positive
  lifecycle-receipt fixtures still validate against the edited inventory; the
  only failing fixtures are the pre-existing negative ones, failing for their
  intended reasons.)
- **Never restamped, never re-tiered.** A historical receipt is never rewritten
  to add `route_resolution_sha256` (or any other field) and never has its
  trust tier changed.

The inventory's header history block carries a dated (2026-06-22) entry
documenting both additions as backward-compatible.

## 4. The `run_id` naming-collision rule (FK spec §7.1)

The legacy receipt-inventory `run_id` and the v2 run-state `run_id` share a
NAME but are NOT the same thing, and the receipt↔run-state binding does NOT go
through `run_id`:

- **Different semantic level.** The v2 run-state `run_id` is a lifecycle-run id
  (top of the L1 FK spine). The legacy receipt `run_id` is a
  dispatch/receipt-level id.
- **Different format.** The v2 run-state `run_id` is token-shaped
  (`^[a-z][a-z0-9._-]*$`). The legacy receipt `run_id` is grandfathered
  FREEFORM, conventionally `<phase>-r<round>-<family>-<role>-<ISO8601>` — it
  contains uppercase letters and colons, so it does NOT match the v2 token
  pattern.
- **Bound only by content hash.** A receipt binds to v2 run-state via
  `route_resolution_sha256` (content hash), NEVER by `run_id` string equality.
  Consumers MUST NOT assume the two `run_id`s are equal by string.

Therefore L4:

- **Does NOT re-key, require, or restamp the legacy `run_id`.** It stays a
  distinct, grandfathered freeform field, unchanged.
- **MAY** additionally add OPTIONAL token-shaped `dispatch_id` /
  `attempt_id` / `route_resolution_id` reference fields to the receipt (the
  legacy inventory already carries an optional freeform `dispatch_id`; any new
  v2 token-shaped FK refs are additive and optional, and the canonical,
  authoritative binding remains `route_resolution_sha256`).

## 5. What this contract does NOT do

- It does NOT bump `schema_version` or add a new `required` field.
- It does NOT restamp or re-tier any historical receipt.
- It does NOT add an `evidence_trust_tier` (the inventory's existing optional
  tier field is untouched) and changes NO `route_trust.py` behavior.
- It does NOT edit the run-state schema body (that is the L1 contract) or the
  coverage-manifest body (other worktree).
