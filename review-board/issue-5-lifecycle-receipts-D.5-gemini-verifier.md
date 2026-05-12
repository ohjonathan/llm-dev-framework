---
id: issue-5-lifecycle-receipts-D.5-gemini-verifier
deliverable_id: issue-5-lifecycle-receipts
phase: D.5
role: verifier
family: gemini
status: completed
evidence_labels_used: [static-inspection]
---

# Review — issue-5-lifecycle-receipts D.5 (gemini)

## Summary

The implementation of the strict-P3 lifecycle receipt mechanism is structurally sound and adheres well to the design constraints. The schema changes are backwards-compatible, the CLI scripts follow established framework conventions for help text and exit codes, and the doctrine correctly manages expectations by clearly identifying local receipts as unsigned and consistency-bound rather than tamper-proof. However, the `verify-all.sh` fixture harness is missing coverage for two specific failure modes (frontmatter mismatch and same-provider adversarial dispatches) that are explicitly claimed as tested in the script's comments.

## Findings

- **Schema additivity:** Confirmed. The changes to `manifest/deliverable-manifest.schema.yaml` are purely additive. The version enum has been widened to include `"1.6.0"`, and the newly introduced `lifecycle_receipt_inventory_path` field is optional, ensuring that existing v1.0–v1.5 manifests will validate without any changes.
- **Script conventions:** Confirmed. The new `scripts/verify-lifecycle.sh` script properly supports `-h` and `--help` flags, printing usage instructions correctly. Its exit codes align with framework standards: 0 for success (or warning-only fallback), 1 for validation failures, 2 for missing python dependencies, and 64 for usage errors. `scripts/verify-d6-gate.sh` is hardened safely and does not execute the reproduction cell via shell.
- **Doctrine updates:** Confirmed. `README.md`, `framework.md`, `playbook.md`, and Template 07 accurately describe the boundaries. They explicitly warn that `verify-adopter.sh` checks "manifest conformance only" and assert that "Local receipts are consistency-bound (sha256 ties execution to bytes) but unsigned", effectively deferring HMAC/GitHub attestation to future CI hardening.
- **Fixture coverage:** Incomplete. While `verify-all.sh` asserts that "frontmatter match" and "adversarial-provider distinction" are exercised end-to-end by the `lifecycle_receipt_fixtures` loop, no fixtures correspond to these checks (e.g., missing `manifest-frontmatter-mismatch.yaml` or `manifest-same-provider-adversarial.yaml`). The implementation correctly parses these failure modes (`frontmatter-mismatch` and `same-provider-adversarial`), but they must be proven via fixtures.

## Verdict

Request Changes

## Blockers

- **ID:** VERIFY-G-1: Missing fixture for `frontmatter-mismatch`. The test suite must include a fixture that intentionally fails the frontmatter role/family/phase/status checks inside `verify-lifecycle.sh` to prove the rejection logic works, as claimed in `verify-all.sh`.
- **ID:** VERIFY-G-2: Missing fixture for `same-provider-adversarial`. The test suite must include a fixture that verifies the verifier rejects an adversarial role dispatch whose provider matches the author's provider unless a valid waiver exists.

## Should-fix

- None at this time. The rest of the implementation is robust.
