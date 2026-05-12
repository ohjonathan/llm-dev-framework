---
id: issue-5-lifecycle-receipts-B.1-gemini-adversarial
deliverable_id: issue-5-lifecycle-receipts
phase: B.1
role: adversarial
family: gemini
status: completed
evidence_labels_used: [static-inspection]
---

# Review — issue-5-lifecycle-receipts B.1 (gemini)

## Summary
This review assesses the strict-P3 lifecycle receipt verification introduced in `verify-lifecycle.sh` and related schema components. While the design attempts to harden the D.6 closure gate by linking it to hash-bound execution receipts, several critical verification boundaries can be bypassed. The current implementation allows unauthorized CI leakage of test flags, permits cross-deliverable replay via missing frontmatter checks, fails to cryptographically bind receipts to dispatch results (a TOCTOU vulnerability), and improperly limits the author-family exclusion to only a single author. These gaps must be closed to safely support strict-P3 lifecycle attestation.

## Findings
- **`--skip-dispatch-verification` Leakage:** The `--skip-dispatch-verification` flag is processed as a standard argument and emits only a stderr warning. Because it does not enforce an environmental restriction (such as checking `CI` or a specific test harness variable), an adversary or a misconfigured adopter workflow can bypass the core dispatch-bundle validation entirely.
- **Cross-Deliverable Replay (deliverable_id gap):** While the script validates that the receipt's `deliverable_id` matches the manifest, it never verifies the `deliverable_id` inside the output artifact's frontmatter. An adversary can reuse a valid artifact from a prior deliverable and update the receipt's ID to bypass review constraints.
- **Hash-Recomputation Severance (TOCTOU):** The receipt's `output_artifact_sha256` is validated against the on-disk file but is never cross-validated against the `artifact_sha256` recorded in the `dispatch_result.yaml`. An adversary can thus pair a doctored artifact and matching doctored hash with an unrelated but technically valid dispatch result, completely severing the attestation chain.
- **Frontmatter Verification Bypass:** The frontmatter checking logic uses weak conditionals (e.g., `if fm_phase and fm_phase != phase:`). If an artifact completely omits `phase`, `role`, or `family` from its frontmatter, the script silently skips validation. This permits renaming loosely-frontmattered artifacts on disk to spoof expected output paths.
- **Multi-Author Exclusion Gap:** The author extraction logic terminates upon finding the first family assigned a `spec-author` or `author` role. In deliverables with multiple co-authoring families, subsequent authors are not captured in the exclusion list and can therefore improperly act as independent reviewers for their own deliverable.

## Blockers
- **ID:** SPEC-ADV-1
  - **Description:** `--skip-dispatch-verification` must be gated by a strict test-harness environment variable to prevent leakage and unauthorized bypass in CI environments.
- **ID:** SPEC-ADV-2
  - **Description:** Artifact frontmatter `deliverable_id` must be explicitly verified against `manifest.id` to prevent the replay of artifacts from other deliverables.
- **ID:** SPEC-ADV-3
  - **Description:** Receipt `output_artifact_sha256` and path must be strictly cross-checked against the corresponding `artifact_sha256` and path within the `dispatch_result.yaml` to prevent TOCTOU and severance vulnerabilities.
- **ID:** SPEC-ADV-4
  - **Description:** Frontmatter validation for `phase`, `role`, and `family` must be enforced explicitly (e.g., `if fm_phase != phase:`) rather than tolerating missing fields that enable renamed-on-disk bypasses.
- **ID:** SPEC-ADV-5
  - **Description:** Author family extraction must aggregate a complete list of all authoring families, and the review exclusion check must apply to the entire set to enforce P3 correctly.

## Should-fix
- Provide a standardized error message format for all bypass detections to facilitate adopter debugging.
- Expand test fixtures to explicitly cover doctored receipts and test multi-author exclusion constraints.

## Verdict
Reject
