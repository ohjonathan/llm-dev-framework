---
id: issue-5-lifecycle-receipts-D.5-codex-verifier-r5
deliverable_id: issue-5-lifecycle-receipts
phase: D.5
role: verifier
family: codex
status: completed
evidence_labels_used: [direct-run]
---

# Verifier review (round 5) — issue-5-lifecycle-receipts D.5 (codex)

## Summary
Request Changes. The verifier-side fixes in `7fea034` and `26b2654` are directionally safe: variant families are model-bound, P14 now compares provider stems for literal model pins, `--family-as` does not widen the binary allowlist, and existing no-`--family-as` dispatches are not rejected by the new path. However, the required direct-run closure checks do not pass in the provided workspace, so the strict-closure state is not merge-ready from this evidence run.

## Findings
- HEAD was `26b2654c7c2ce72610a8687d57b47161d99c5daa`; recent commits were `26b2654` then `7fea034`, matching the requested final SHA/fix range.
- `scripts/verify-family-dispatch.sh` `same_family_model` now treats `claude-opus`, `claude-sonnet`, and `claude-haiku` as variant families and only accepts the matching bare suffix or `claude-<variant>*` model prefix. This closes the variant-label drift without allowing `claude-opus` to be backed by `sonnet`, or `claude-sonnet` to be backed by `opus`.
- The P14 literal model-pin check now compares `provider_segment(family)` to `provider_segment(authoring_session_family)`, so same-provider variant selection is allowed while cross-provider literal pinning remains rejected.
- `scripts/dispatch-family-review.sh --help` exposes `--family-as`. Direct validation probes returned exit 64 for `--family claude-sonnet`, `--family-as claude-sonnet --model auto`, `--family-as claude-sonnet --model opus`, and `--family-as gemini` with `--family claude`, confirming the binary allowlist, literal-model requirement, variant suffix binding, and no cross-provider relabeling.
- `verify-lifecycle.sh` still enforces author-family exclusion on the full family string (`fam in author_families`) while using provider stems only for same-provider adversarial checks. That preserves the intended `claude-opus` author versus `claude-sonnet` reviewer distinction without making provider-equal adversarial passes implicit.
- `.gitattributes` exempts `review-board/.raw/*`, `review-board/.prompts/*`, `review-board/*.md`, and `review-board/*.yaml` from whitespace checks, matching the 26b2654 whitespace caveat fix for evidence artifacts.
- Required command `bash scripts/verify-all.sh` exited 1. All earlier blocks shown in output passed, but `verify-all` failed at `verify-lifecycle.sh production strict-P3 (issue-5 deliverable)` with `expected=0 got=1`.
- Required command `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` exited 1 with `status=review_pending`. The diagnostic was `dispatch-verify-failed` for receipt `('D.5', 'verifier', 'codex')` and `verify-family-dispatch` reported pending round-5 D.5 dispatches with no matching result entry.

## Verdict
Request Changes

## Blockers
- **ID:** R5-codex-1 — Strict-P3 direct verification is not green: `bash scripts/verify-all.sh` fails its production strict-P3 block, and `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` exits 1 with `review_pending` because the current D.5 round-5 dispatch bundle has pending verifier entries without matching completed result entries. A strict-closure merge cannot be approved until the required direct-run commands exit 0.

## Should-fix
None.
