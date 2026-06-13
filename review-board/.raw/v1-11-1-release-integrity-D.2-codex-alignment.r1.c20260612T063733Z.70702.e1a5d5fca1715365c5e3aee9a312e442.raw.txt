---
phase: "D.2"
role: "alignment"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# v1.11.1 Release Integrity Alignment Review

## Findings

- ALIGN-1 [should-fix] scripts/llm-dev:1498 — `policy["current_version"]` is derived eagerly before any policy file is merged, so policy-file override precedence is not fully preserved as required by docs/specs/v1.11.1-release-integrity-spec.md:40. Direct probe: in a temp repo with `README.md` first line naming `v9.9.9`, an underivable `CHANGELOG.md`, and `.llm-dev/live-docs-policy.yaml` containing `current_version: "9.9.9"`, `(cd "$tmp" && bash scripts/llm-dev verify-live-docs)` exited `1` with `cannot derive current_version (declare one in a live-docs policy file to override)`. That means the documented override escape hatch cannot actually override an underivable CHANGELOG; the fixture only proves override after derivation already succeeds.

## Verdict

Request changes

The commit stays within manifest scope (`git show 01ec4fd --name-only` produced 11 changed paths, extras `[]`), the B1/B2 fixtures pass, `scripts/llm-dev verify-live-docs` passes, `bash scripts/verify-version-bump.sh` passes locally, and `bash scripts/verify-all.sh` passes end-to-end. The tag grandfather list and newest-entry exemption are explicitly documented and bounded to the exact list / first released heading. The pre-fix evidence file contains the expected stale README banner catch.

The remaining alignment gap is the broken `current_version` policy override path above.
