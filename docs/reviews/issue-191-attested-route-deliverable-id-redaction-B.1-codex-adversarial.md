---
id: issue-191-attested-route-deliverable-id-redaction-B.1-codex-adversarial
deliverable_id: issue-191-attested-route-deliverable-id-redaction
phase: B.1
role: adversarial
family: codex
status: completed
---

# Phase B.1 Adversarial Review

## Verdict

Conditionally acceptable. The Phase A spec is sound on the core safety contract: the exemption is manifest-derived, exact, case-sensitive, token-scoped, and limited to high-entropy findings. No blocker found, but the lifecycle gates should be tightened so the most adversarial negative cases cannot be skipped.

## Findings

- **blocker**: None.

- **should-fix**: The manifest/cardinality evidence does not make every named redaction fixture case unskippable. The spec requires four focused fixture cases, including `known-deliverable-id-record-pass` and `unknown-deliverable-id-still-fails`, but the manifest cardinality assertions grep only `known-deliverable-id-text-pass` and `known-deliverable-id-still-catches-secret`. The gate prerequisite runs the full fixture, but it does not independently assert that all named issue #191 cases were emitted.

- **should-fix**: Add an explicit fail-closed dispatch-verifier regression for absent `--manifest`, and clarify that unreadable explicit `--manifest` preserves the current hard error. The spec correctly requires no identity token to be allowlisted without a readable active manifest, but the acceptance commands only exercise the positive lifecycle path that will pass `--manifest` through after implementation.

- **nit**: The helper contract should explicitly preserve token identity until the high-entropy candidate comparison is made. Current record scalar scanning can filter generic `"high-entropy token"` diagnostics after `scan_text_for_secrets`; implementing the allowance at that diagnostic-filter layer would not prove exact-token equality.

## Required Changes

- Add manifest cardinality assertions, fixture labels, or an equivalent gate for `known-deliverable-id-record-pass` and `unknown-deliverable-id-still-fails`.
- Add one dispatch-verifier negative regression showing `company-os-phase4-s1-gate-clock-integrity` is still reported when `verify-family-dispatch.sh` runs without `--manifest`.
- In B.3/C guidance, require exact-token allowance at high-entropy candidate evaluation time, not by substring deletion or generic diagnostic filtering.

## Evidence

- The spec forbids global field/slug suppression and disallows deriving the token from receipt, dispatch, frontmatter, transcript, or stderr surfaces (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:35`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:46`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:48`).
- The spec requires token-level exact comparison and secret-shape preservation (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:69`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:71`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:72`, `docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:73`).
- The spec names four focused fixture cases (`docs/specs/issue-191-attested-route-deliverable-id-redaction-spec.md:101`), while the manifest cardinality assertions pin only two labels (`manifests/issue-191-attested-route-deliverable-id-redaction.yaml:53`).
- `verify-family-dispatch.sh` already treats unreadable explicit `--manifest` as an error (`scripts/verify-family-dispatch.sh:130`) and otherwise loads optional manifest data only when a path is present (`scripts/verify-family-dispatch.sh:184`, `scripts/verify-family-dispatch.sh:192`).
- Current scanner behavior confirms the target slug is a real regression: `scan_text_for_secrets("company-os-phase4-s1-gate-clock-integrity", "probe")` reports an unredacted high-entropy token, `_looks_like_benign_file_token(...)` is `False`, and entropy is about `4.04`.
- Current scan sites that must be threaded include lifecycle receipt records, artifacts, transcripts, stderr, and dispatch-result records (`scripts/verify-lifecycle.sh:1826`, `scripts/verify-lifecycle.sh:1965`, `scripts/verify-lifecycle.sh:2009`, `scripts/verify-lifecycle.sh:2040`, `scripts/verify-lifecycle.sh:2214`) plus dispatch verifier records, committed artifacts, and committed sidecars (`scripts/verify-family-dispatch.sh:2967`, `scripts/verify-family-dispatch.sh:3805`, `scripts/verify-family-dispatch.sh:4191`).
