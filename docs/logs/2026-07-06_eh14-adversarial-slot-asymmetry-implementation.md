---
id: log_20260706_eh14-adversarial-slot-asymmetry-implementation
type: log
status: active
event_type: chore
source: codex
branch: v2/eh14-advslot
created: 2026-07-06
---

# eh14-adversarial-slot-asymmetry-implementation

## Summary

Goal: implement EH-14 adversarial-slot asymmetry from `origin/main` on
`v2/eh14-advslot`, dogfood it through strict-P3 review, address PR review
feedback, and prepare PR #180 for merge without changing historical artifacts,
Templates 03/04/06, strict-P3 semantics, evidence labels, receipt schemas, or
`scripts/dispatch-family-review.sh`.

## Changes Made

- Reworked Template 05 to version `1.1.0` with operational-preflight,
  diff/artifact, and spec/reference inputs only; removed `AUTHOR_RISK_LEVEL`;
  kept `EVIDENCE_CAP`; added the substantive-outcome ban, falsification stance,
  four generic hunt-list classes, and repro-required-per-finding.
- Added the EH-14 fixture and registered it in `scripts/verify-all.sh`; the
  clean adversarial sample passes `verify-blind-review.sh --max-residual-bytes 0`
  with zero non-whitespace undeclared residue and fixture assertions confirm
  canonical substantive phrases are withheld.
- Added `manifest/eh14-advslot.yaml` plus strict-P3 board artifacts and receipts
  for B.1, D.2, D.5, D.6, including the requested claude adversarial dogfood
  seat and GLM attested OpenCode route.
- Updated the EH-14 tracker row to `implemented -- board pending`.
- Hardened `G-blocker-closure` across PR review rounds: exact blocker-section
  structure, leading-whitespace blocker row detection, malformed/duplicate
  heading rejection, downgraded-section misplaced row detection, and
  post-downgraded should-fix smuggle detection.

## Key Decisions

- Kept EH-14 forward-only and expressed the asymmetry in Template 05 rendered
  bytes plus declared `prompt_inputs[]`, not wrapper behavior or historical
  receipt migration.
- Treated ambiguous preflight facts as substantive for Template 05 and withheld
  outcome claims such as "the suite passed", "guard discharged", and "prior
  reviewer approved".
- Left Templates 03/04 substantive intake and Template 06 P5
  preserve/downgrade rules unchanged, with fixture assertions pinning that
  boundary.
- Chose gate hardening over PR-comment replies/resolution; GitHub comments were
  not modified by the agent.

## Alternatives Considered

- Editing dispatch wrapper behavior was rejected because EH-14 scopes the
  contract to Template 05 prompt bytes and declared inputs.
- Broad Template 06 changes were rejected to preserve strict-P3 and P5 semantics.
- A weaker blocker gate that only scanned the preserved section was rejected
  after review feedback demonstrated hidden-row cases across headings and later
  sections.

## Impacts

- Adversarial reviewers now receive operational mechanics, diff/artifact bytes,
  and governing specs without author-provided substantive success claims.
- The EH-14 fixture now guards the zero-residual blind-review assertion and the
  key negative sanitization examples.
- The blocker-closure gate is stricter for EH-14's board manifest and surfaces
  preserved-blocker-shaped rows that are misplaced under downgraded or later
  should-fix sections.

## Testing

- `git diff --check`
- `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py`
- Direct PR-comment repros for indented rows, post-close rows, and
  post-downgraded should-fix smuggles
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml`
- `bash scripts/verify-family-dispatch.sh --require-complete` for B.1, D.2,
  and D.5 bundles
- `bash scripts/verify-lifecycle.sh manifest/eh14-advslot.yaml --mode strict-p3`
  reporting `strict_p3_review_complete`
- `bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifest/eh14-advslot.yaml review-board/eh14-advslot-final-approval.md`
- `XDG_DATA_HOME="$(mktemp -d)" env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh`
