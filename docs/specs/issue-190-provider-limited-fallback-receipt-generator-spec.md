---
id: issue-190-provider-limited-fallback-receipt-generator-spec
type: spec
status: active
deliverable_id: issue-190-provider-limited-fallback-receipt-generator
phase: A
---

# Issue 190 Provider-Limited Fallback Receipt Generator Spec

## Overview

Issue #190 closes an operator tooling gap in the provider-limited fallback path. The framework already lets a manifest declare blocked review families and already validates provider-limited fallback receipt self-consistency. The missing piece is a supported command that generates the required `provider_limited_fallback` lifecycle receipt without asking an adopter to hand-author hash-bearing YAML.

The deliverable adds:

- `scripts/llm-dev record-fallback-receipt`, an operator command that appends one fallback receipt for one blocked seat.
- fixture coverage proving the generated receipt clears `verify-lifecycle --mode provider-limited-fallback`.
- negative fixtures proving the generator refuses unauthorized blockages and that verifier hash/path self-consistency protections remain intact.
- docs that name the generator as the supported path, replacing hand-authored fallback receipts.

## Problem

`scripts/verify-lifecycle.sh --mode provider-limited-fallback` requires a non-canonical receipt for a blocked seat. The receipt must carry `provider_limited_fallback: true`, `strict_p3_candidate: false`, and a `fallback_disclosure` block whose evidence file exists and matches its declared digest. Today no command emits that receipt. Operators must manually compute and transcribe hashes, which recreates the manual receipt-authorship failure class that `dispatch-family-review.sh --append-receipt` removed for successful strict-P3 dispatches.

The verifier is correct to require the receipt. The defect is the missing generator affordance.

## Goals

1. Add a supported generator for provider-limited fallback receipts.
2. Preserve the existing verifier contract and all strict-P3 protections.
3. Recompute blockage evidence hashes from disk instead of trusting user-provided sha values.
4. Require manifest authorization through `harness_blocked_families[]` or `harness_blocked_providers[]`.
5. Require a failed-dispatch binding so a genuine failed attempt is reflected in the generated fallback bundle.
6. Provide positive and negative fixtures that run without private adopter code.

## Non-Goals

- Do not change `scripts/verify-lifecycle.sh` behavior. In this slice, the generator binds the receipt to manifest-declared blockage evidence at creation time; the existing verifier validates the receipt's evidence path/sha self-consistency and blocked-family reference, but it does not cross-check receipt evidence equality against the manifest blockage entry.
- Do not change receipt or manifest schemas.
- Do not make provider-limited fallback count toward strict-P3.
- Do not generate `operator_judged` or `mechanical_stub` receipts in this slice.
- Do not inspect or extract provider credentials.

## Scope

Owned implementation and fixture paths:

- `scripts/llm-dev`
- `examples/v1_8-fallback-fixtures/`

Owned documentation paths:

- `docs/specs/v1.8-provider-limited-fallback-spec.md`
- `README.md`
- `playbook.md`
- `CHANGELOG.md`

Read-only contracts:

- `scripts/verify-lifecycle.sh`
- `scripts/dispatch-family-review.sh`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `manifest/deliverable-manifest.schema.yaml`

## Proposed UX

Primary command:

```bash
scripts/llm-dev record-fallback-receipt \
  --manifest <manifest.yaml> \
  --inventory <receipt-inventory.yaml> \
  --phase <B.1|B.2|D.2|D.5> \
  --role <peer|alignment|adversarial|verifier> \
  --family <blocked-family> \
  --from-failed-dispatch <dispatch-result.yaml> \
  --dispatch-id <id> \
  [--round <n>] \
  [--re-adjudication-ref <queue-id>]
```

Behavior:

1. Load the manifest and locate a blockage entry covering the requested `(family, phase)`.
2. Prefer `harness_blocked_families[]`; fall back to `harness_blocked_providers[]` when the provider entry covers the family.
3. Resolve `blockage_evidence_path` relative to the manifest directory first, then the repo root.
4. Recompute the evidence sha256 and require it to match the manifest declaration.
5. Read the supplied dispatch result and require exactly one matching failed `external-cli` row for `--dispatch-id`.
6. Require that failed row's artifact path/hash to match the manifest blockage evidence.
7. Validate the inventory using schema-version 2 or higher before writing generated artifacts.
8. Write a generator-owned dispatch-intent/result bundle under the inventory directory.
9. Refuse duplicate `(phase, role, family, round)` receipts unless the operator uses a later round.

## Receipt Semantics

Every generated receipt must set:

- `provider_limited_fallback: true`
- `strict_p3_candidate: false`
- `exit_code: 0` for the fallback completion receipt, paired with a preserved failed `external-cli` attempt row from the supplied dispatch result.
- `fallback_disclosure.blocked_family_ref` to the blocked family or provider reference that authorized the receipt.
- `fallback_disclosure.blocked_evidence_path` to the manifest evidence path.
- `fallback_disclosure.blocked_evidence_sha256` to the recomputed evidence sha.

The command must read the named result row and bind the generated fallback bundle to that failed attempt:

- require the result row family, phase, role, and dispatch id to match the requested seat.
- require `dispatch_method: external-cli`, `status: failed`, and non-zero `exit_code`.
- require the failed row's artifact path/hash to match `blockage_evidence_path` and `blockage_evidence_sha256`.
- preserve the failed row's status, exit code, prompt hash, artifact path/hash, raw transcript, stderr fields, and timestamps in the generated dispatch result.
- keep `provider_limited_fallback: true` and `strict_p3_candidate: false` regardless of the failed row.
- write a generator-owned fallback result bundle that preserves the failed attempt row and adds the accepted `provider-limited-fallback-complete` row matched by the receipt. The receipt must not point directly at a raw `status: failed` row because the current verifier's fallback matcher accepts only completed/fallback-complete rows.

## Error Handling

The command fails closed when:

- no manifest blockage covers the requested family and phase.
- the blockage evidence file is missing.
- the recomputed blockage evidence hash differs from the manifest hash.
- the inventory deliverable id conflicts with the manifest id.
- a same-round fallback receipt already exists for the requested tuple.
- `--from-failed-dispatch` / `--dispatch-id` is missing.
- the supplied dispatch result has no matching dispatch row.
- the matching dispatch row is not `status: failed`, is exit-zero, is non-`external-cli`, or is not hash-bound to the manifest blockage evidence at generation time.
- a caller supplies any strict-P3 option or asks for `strict_p3_candidate: true`.
- a caller attempts to request strict-P3 behavior from this command.

The command must print actionable messages that point operators back to the manifest blockage entry or verifier diagnostic being repaired.

## Test Plan

Positive fixture:

- Copy a v1.8 fallback fixture manifest into a generator-specific fixture.
- Start with an inventory missing the blocked codex fallback receipt.
- Run `scripts/llm-dev record-fallback-receipt` with a pre-existing failed dispatch result row.
- Run `scripts/llm-dev verify-lifecycle --mode provider-limited-fallback`.
- Expect `status=provider_limited_fallback_complete`.

Negative fixtures:

- `missing-blockage`: command refuses when no `harness_blocked_families[]` or provider entry covers the requested family/phase.
- `strict-request`: command refuses any strict-P3/strict-candidate request.
- `tampered-evidence`: command refuses when manifest evidence sha does not match bytes on disk.
- `mutated-generated-receipt`: after generating a receipt, mutate `fallback_disclosure.blocked_evidence_sha256` to a valid-looking digest that no longer matches the referenced file and verify `verify-lifecycle` rejects it.
- `completed-dispatch`: command refuses a matching dispatch row that completed with exit code 0.
- `exit-zero-failed-status`: command refuses a matching dispatch row with `status: failed` but `exit_code: 0`.
- `nonfailed-status`: command refuses a matching dispatch row whose status is not exactly `failed`, even when `exit_code` is non-zero.
- `provider-scoped-no-affected`: command accepts a provider-scoped blockage with no `affected_families[]` when the provider equivalence class covers the requested family.
- `inventory-mismatch-no-artifacts`: command refuses an inventory deliverable-id mismatch before writing generated fallback artifacts.

Regression checks:

- Existing v1.8 fallback fixtures still pass.
- Existing strict-P3 receipt fixtures still pass.
- `scripts/verify-all.sh` passes.

## Lifecycle Risks

- A generator could accidentally become a strict-P3 receipt path. Mitigation: hard-code `strict_p3_candidate: false`, expose no strict flag, and document that the command is fallback-only.
- A generator could trust manifest hashes blindly. Mitigation: recompute evidence bytes from disk before writing.
- Provider-scoped blockages could be under-resolved. Mitigation: support both family-scoped and provider-scoped entries using the same coverage logic documented by the v1.8 verifier.
- Zero-attempt fallback receipts could look like successful dispatches. Mitigation: require a supplied failed `external-cli` dispatch row whose artifact path/hash matches the manifest blockage evidence, then preserve that failed row beside the generated fallback-complete row.

## Acceptance Criteria

1. A generated fallback receipt clears `fallback-receipt-missing` for the targeted blocked seat without firing `zero-attempt-provider-limited-fallback`.
2. A fully covered fixture exits with `status=provider_limited_fallback_complete`.
3. The generator refuses to run without manifest-declared blockage authorization.
4. The generator exposes no strict mode and rejects strict-candidate requests.
5. The generator refuses stale or tampered blockage evidence.
6. A hand-mutated generated receipt whose evidence digest no longer matches the referenced file remains rejected by `verify-lifecycle`.
7. Docs describe `record-fallback-receipt` as the supported way to record blocked-family fallback receipts.
8. No strict-P3 verifier, dispatcher, or schema protections are weakened.
