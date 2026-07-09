---
id: issue-191-attested-route-deliverable-id-redaction-spec
type: spec
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: A
role: spec-author
family: codex
status: completed
---

# Issue 191 Attested Route Deliverable ID Redaction Spec

## Overview

Issue #191 fixes a strict-P3 false positive in attested-route redaction scans. A deliverable's own long slug, specifically `company-os-phase4-s1-gate-clock-integrity`, can look high entropy when it appears as a required lifecycle identity value in receipt `deliverable_id` fields and required artifact frontmatter. The scanner is correct to inspect attested-route records and artifacts, but the deliverable identity is not secret material when it exactly matches the active manifest identity.

The deliverable adds a manifest-bound identity allowlist to the redaction scan path. The allowlist suppresses only the high-entropy diagnostic for the exact active manifest deliverable id token. Secret-shaped content, unrelated high-entropy tokens, and high-entropy tokens adjacent to the deliverable id must continue to fail.

## Problem

`scripts/verify-lifecycle.sh` derives the canonical deliverable identity from `manifest.id`, then requires the same value in inventory receipts and artifact frontmatter. On attested-route or otherwise scanned lower-trust routes, it also calls `validate_record_redaction` for receipt and dispatch-result records and `scan_text_for_secrets` for artifact, transcript, and stderr text.

`scripts/_lib/route_redaction.py` currently has targeted high-entropy suppressions for framework identifier fields such as `dispatch_id`, `dispatch_batch_id`, `capture_id`, and `run_id`; path fields; digest fields; and model identifier fields. It does not have a manifest-bound suppression for `deliverable_id` or frontmatter `id` / `deliverable_id` text. Adding `deliverable_id` to the existing global suppressed-field set would be too broad because an arbitrary high-entropy value in a `deliverable_id` field would then be excused even when it is not the active manifest identity.

## Goals

1. Suppress the exact known manifest deliverable identity token in record and free-text redaction scans.
2. Preserve high-entropy and secret detection for every other token, including tokens adjacent to the deliverable identity.
3. Preserve existing dispatch id, capture id, model identifier, path, SHA, endpoint-origin, and at-rest exemption behavior.
4. Prove a strict-P3 lifecycle fixture whose manifest id is `company-os-phase4-s1-gate-clock-integrity` reaches `strict_p3_review_complete`.
5. Keep the redaction helper defaults fail-closed for callers that do not pass a manifest identity.

## Non-Goals

- Do not raise or relax the global entropy thresholds.
- Do not suppress arbitrary hyphenated slugs.
- Do not add `deliverable_id` or `id` to a global high-entropy suppressed-field list.
- Do not trust receipt, dispatch-result, inventory, artifact frontmatter, transcript, or stderr content as the source of an allowed identity token.
- Do not change route trust eligibility, endpoint-origin audit rules, model-family checks, path/SHA exemptions, or the committed-artifact at-rest exemption registry.
- Do not change manifest or lifecycle receipt schemas.

## Design

### Manifest Identity Source

The only allowed identity token is derived from the active manifest that the verifier is already validating. For current manifests this is `manifest.id`. If a future manifest shape also contains a string `deliverable_id`, it may be included only when it exactly matches `manifest.id`; a differing value must not expand the allowlist.

The allowlist is case-sensitive and exact. It is not pattern-based. It must not be inferred from:

- `inventory.deliverable_id`
- receipt `deliverable_id`
- dispatch-result fields
- artifact frontmatter
- artifact body text
- transcript or stderr text

Those surfaces are scanned consumers of the known identity, not authorities for it.

### Redaction Helper Contract

`scripts/_lib/route_redaction.py` should expose the identity allowance as an optional parameter on the public scan entry points used by verifiers:

- `scan_text_for_secrets(..., allowed_high_entropy_tokens=None)`
- `validate_record_redaction(..., allowed_high_entropy_tokens=None)`
- `scan_committed_artifact(..., allowed_high_entropy_tokens=None)`

The exact parameter name may differ, but the behavior must be the same:

- `None` or an empty collection preserves current behavior.
- Each allowed value must be a non-empty string.
- A high-entropy candidate token is skipped only when the candidate token exactly equals an allowed value.
- The allowance suppresses only high-entropy findings. It must not suppress bearer tokens, `sk-` tokens, GitHub/GitLab/Slack/OAuth/AWS/JWT shapes, secret-bearing URLs, secret-key literal findings, or endpoint-origin findings.
- The allowance must not work by deleting substrings from the text before scanning. Token-level exact comparison is required so `company-os-phase4-s1-gate-clock-integrityXYZ` and `company-os-phase4-s1-gate-clock-integrity AbCdEfGhIjKlMnOpQrStUvWxYz0123456789` still fail when the suffix or adjacent token is high entropy.

`validate_record_redaction` should pass the same allowance into its scalar text scan path. It must not broaden `_record_field_claims_identifier_shape` to include all `deliverable_id` or `id` fields.

`scan_committed_artifact` should keep its existing at-rest exemption behavior first. When no at-rest exemption matches, it should delegate to `scan_text_for_secrets` with the same allowed identity tokens supplied by the verifier.

### Verifier Threading

`scripts/verify-lifecycle.sh` should build the known identity set immediately after it validates `manifest.id`. It should pass that set to:

- receipt record scans via `validate_record_redaction`
- matching dispatch-result record scans via `validate_record_redaction`
- receipt output artifact scans via `scan_text_for_secrets`
- receipt transcript scans via `scan_text_for_secrets`
- receipt stderr scans via `scan_text_for_secrets`

When `verify-lifecycle.sh` shells out to `scripts/verify-family-dispatch.sh`, it should pass the active manifest path through `--manifest` so the dispatch verifier uses the same source of truth.

`scripts/verify-family-dispatch.sh` already accepts `--manifest` for manifest-backed checks. When present and readable, it should derive the same exact identity token set from that manifest and pass it to:

- dispatch-result record scans via `validate_record_redaction`
- committed artifact rescans via `scan_committed_artifact`
- committed prompt, stdin, raw output, and stderr sidecar rescans via `scan_committed_artifact`

When `--manifest` is absent or unreadable, existing behavior should remain unchanged: no deliverable identity token is allowlisted.

## Fixture Requirements

`examples/model-routing-redaction-fixture.py` must add focused positive and negative cases:

- `known-deliverable-id-text-pass`: a text scan containing frontmatter or prose with the exact allowed token `company-os-phase4-s1-gate-clock-integrity` returns clean when the token is supplied as a known manifest identity.
- `known-deliverable-id-record-pass`: an attested-route record whose `deliverable_id` is exactly the allowed token returns clean.
- `known-deliverable-id-still-catches-secret`: the same allowed token beside a real high-entropy token or secret-shaped token still fails.
- `unknown-deliverable-id-still-fails`: a similarly long slug that is not in the active manifest identity set still fails when it crosses the entropy heuristic.

Existing fixture cases for `dispatch_id`, `dispatch_batch_id`, path/SHA evidence, model identifiers, endpoint-origin checks, and secret-shaped values must continue to pass unchanged.

The lifecycle fixture set must add `examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml`. That fixture should exercise the strict-P3 path with:

- `id: company-os-phase4-s1-gate-clock-integrity`
- a matching receipt inventory `deliverable_id`
- receipt records carrying that `deliverable_id`
- required artifact frontmatter carrying that `deliverable_id`
- at least one scanned attested-route receipt/result path so the regression is real, not hidden by a first-party route scan skip

## Acceptance Criteria

1. `python3 examples/model-routing-redaction-fixture.py` exits 0 and emits the named issue #191 positive and negative cases.
2. `scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml` exits 0 and prints `status=strict_p3_review_complete`.
3. A record or text containing only the exact active manifest identity token is not reported as high entropy.
4. A record or text containing any other high-entropy token, including a token adjacent to the active manifest identity, is still reported.
5. A different long deliverable-like slug is not suppressed unless it is the active manifest identity.
6. Existing dispatch id, capture id, model identifier, path, SHA, endpoint-origin, secret-key, URL, and at-rest exemption tests keep their current behavior.
7. The changed-path scope gate passes for `manifests/issue-191-attested-route-deliverable-id-redaction.yaml`.

## Regression Commands

```bash
python3 examples/model-routing-redaction-fixture.py
scripts/llm-dev verify-lifecycle --mode strict-p3 examples/lifecycle-receipt-fixtures/manifest-issue-191-long-deliverable-id.yaml
bash scripts/verify-changed-path-scope.sh --manifest manifests/issue-191-attested-route-deliverable-id-redaction.yaml --base main
```

## Risks

The main risk is accidentally turning a manifest identity exemption into a generic slug exemption. The implementation should avoid that by passing explicit manifest-derived tokens into the scanner and by keeping the default scanner behavior unchanged.

The second risk is suppressing secrets in the same scalar as the deliverable id. Token-level exact matching and the existing secret-shape passes mitigate that: secret-shaped values are scanned before high-entropy suppression, and adjacent high-entropy tokens remain separate candidates that must fail.
