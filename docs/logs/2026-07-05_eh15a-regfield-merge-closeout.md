---
id: log_20260705_eh15a-regfield-merge-closeout
type: log
status: active
event_type: fix
source: codex
branch: v2/eh15a-regfield
created: 2026-07-05
---

# eh15a-regfield merge closeout

## Summary

Closed EH-15-A (`eh15a-regfield`) for PR #179. The slice adds Template 14
Regression Coverage, enforces registered runnable regression fixtures for D.4
code fixes, binds the check into strict-P3 D.6 certification, and carries
standalone plus certification-bound negative controls for absent/unrun,
present-but-unregistered, registered-markdown, and non-code/code-touch spoof
classes.

## Root Cause

The review-hardening proposal required D.4 fix summaries to preserve regression
memory, but Template 14 had no required regression field and strict-P3 D.6 had
no fail-closed check that code fixes named an existing suite-exercised runnable
fixture. PR review found two follow-up holes: substring-based exercise detection
and registry conflation between runnable fixtures and markdown verifier inputs.

## Fix Applied

Implemented EH-15-A Tier A only:

- Added `## Regression Coverage (EH-15-A)` to Template 14.
- Added `scripts/verify-fix-summary-regressions.sh`.
- Added a strict-P3 `verify-d6-gate.sh` conjunct for v2.0.0+ manifests with
  `artifacts.fix_summary`.
- Added an EH-15-A registry in `scripts/verify-all.sh`; code rows may cite only
  runnable registry entries (`kind=shell`), while markdown fixtures remain
  verifier/D.6 inputs only.
- Added positive and must-fail fixtures, including V2-I125-style neuter proofs
  for the D.6 controls.
- Updated the EH tracker row only for subpart A; B/C remain proposed.

## Testing

Passed:

- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh15a-regfield.yaml review-board/eh15a-regfield-final-approval.md`
- `bash scripts/verify-lifecycle.sh manifest/eh15a-regfield.yaml --mode strict-p3 --final-approval review-board/eh15a-regfield-final-approval.md`
- `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh`
- `bash -n scripts/verify-fix-summary-regressions.sh scripts/verify-all.sh scripts/verify-d6-gate.sh examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `git diff --check`
