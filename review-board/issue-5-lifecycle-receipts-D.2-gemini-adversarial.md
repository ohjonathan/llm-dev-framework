---
id: issue-5-lifecycle-receipts-D.2-gemini-adversarial
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: adversarial
family: gemini
status: completed
evidence_labels_used: [static-inspection]
---

# Review — issue-5-lifecycle-receipts D.2 (gemini)

## Summary
The strict-P3 lifecycle receipt implementation provides a necessary foundational layer for tracking multi-family reviewer dispatch and artifact binding. However, significant vulnerabilities in path resolution, manifest validation delegation, test-flag isolation, and field-level validation allow a hostile orchestrator to trivially forge "strict-P3 complete" closure without running real reviews.

## Findings
Static inspection of `scripts/verify-lifecycle.sh` and `scripts/verify-d6-gate.sh` reveals several structural bypasses. The D.6 gate delegates directly to the lifecycle script using an attacker-controlled manifest path without first enforcing manifest schema completeness. The lifecycle script itself permits absolute path escapes for inventories, allows critical testing flags to run in production CI, and fails to rigorously validate the format of expected cryptographic hashes and timestamps.

## Verdict
Reject

## Blockers
- **ID:** CODE-ADV-1
  **Manifest Bypass via `deliverable_manifest_path`:** `verify-d6-gate.sh` allows the `deliverable_manifest_path` frontmatter to dictate the manifest verified by `verify-lifecycle.sh`. Because `verify-d6-gate.sh` does not run `verify-p3.sh` first, an attacker can supply a hollow manifest that omits mandatory B.1 and D.2 phases. `verify-lifecycle.sh` ignores missing phases by design, resulting in an empty expected receipt list and an unearned `strict_p3_review_complete` exit 0.
- **ID:** CODE-ADV-2
  **Absolute Path Escape for Inventory:** `resolve_relative()` in `verify-lifecycle.sh` explicitly returns absolute paths without jailing them to the repository root (`if p.is_absolute(): return p`). A malicious orchestrator can set `lifecycle_receipt_inventory_path: /tmp/fake.yaml` to source receipts from outside the workspace.
- **ID:** CODE-ADV-3
  **Production Abuse of `--skip-dispatch-verification`:** `verify-lifecycle.sh` exposes the `--skip-dispatch-verification` flag globally and only emits a stderr warning when used. An orchestrator can silently modify an adopter's CI YAML to invoke the script directly with this flag, completely bypassing dispatch attestation while maintaining a 0 exit code. The flag must be guarded by an environment variable (e.g., `LLM_DEV_TEST_FIXTURE`) that is actively rejected in standard environments.
- **ID:** CODE-ADV-4
  **Trivial Values in Cryptographic Fields:** `verify-lifecycle.sh` validates fields like `prompt_sha256` and `input_artifact_sha256` using only `is_hollow()`. This permits trivial strings (e.g., `"fake"`, `"xyz"`) to pass as valid hashes. Only `output_artifact_sha256` is regex-validated and computed. All `_sha256` fields must be strictly validated against a `^[0-9a-f]{64}$` regex.

## Should-fix
- **Path Jailing:** `resolve_relative()` should refuse absolute paths and enforce that all resolved relative paths are strictly descendants of `manifest_root()` or the repository root.
- **Strict `is_file()` Checks:** Paths like `transcript_or_log_path` can currently point to any existing file in the repository (e.g., `README.md`). While preventing this entirely is hard, validating the extension or checking for minimum content characteristics could reduce trivial spoofing.
