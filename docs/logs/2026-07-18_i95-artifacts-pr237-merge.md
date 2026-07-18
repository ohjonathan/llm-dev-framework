---
id: log_20260718_i95-artifacts-pr237-merge
type: log
status: complete
event_type: chore
source: claude
branch: main
created: 2026-07-18
---

# i95-artifacts (#237) merge — control history + Ontos session log

## Summary

`V2-I95` / `i95-artifacts` merged to `main` on **2026-07-18T16:37:04Z UTC** via
PR [#237](https://github.com/ohjonathan/llm-dev-framework/pull/237), squash commit
`4371d63a660b87494739b04291bc9e69d704b036` (base `origin/main@1bee505bdf6bded473bef170bc893c6d652a64bb`).
This is a **maintainer-authorized docs/template merge**, **NOT strict-P3
certification** (`strict_p3_certified` false; no B.1/D.2/D.5/D.6 or strict-P3
receipts). Issue [#236](https://github.com/ohjonathan/llm-dev-framework/issues/236)
**remains OPEN** (closure maintainer-deferred).

## What landed

The non-gating Artifact Library first tranche (`lifecycle_effect: none`): six
GitHub-boundary accelerators under `templates/artifacts/` (`pr-description`,
`pr-review-comment`, `review-response-matrix`, `issue-intake`,
`issue-closeout-comment`, `changelog-entry`); the canonical index/usage contract
`docs/v2/artifact-library.md`; the fail-closed verifier
`scripts/verify-artifact-library.sh` (registered in `scripts/verify-all.sh` with a
`--selftest` mutation battery); one discoverability link; and the additive
maintainer-authorized `#122`/PR #235 final-source-head note. Lifecycle templates
`00`–`24`, receipts, verdict/dispatch/D.6/certification, and release authority
were unchanged.

## Review (advisory, docs/template board — not strict-P3)

Two of three permitted rounds, maintainer-authorized composition **codex + glm**
(Gemini/AGY excluded — AGY 1.0.8 < 1.1.1). R1 (codex) found two reproduced
verifier fail-closed blockers (optional `evidence_effect`/`strict_p3_evidence`;
under-enforced boundary-six `must_not_claim`); both fixed. R2 (codex + glm) both
clean, each independently mutation-verifying the fixes; three non-blocking notes
(index enumeration fixed; unknown-key/closed-schema recorded as a follow-up; a
scope observation acknowledged). Reviewed-content head `7c14e31`. Evidence:
[implementation log](2026-07-18_v2-i95-artifact-library-implementation.md),
[review log](2026-07-18_v2-i95-artifact-library-docs-review.md).

## Verification at merge

`verify-all` PASSED at the reviewed head (honest skips: `verify-shellcheck.sh`
[shellcheck absent], opt-in NeuralWatt probe); the artifact-library positive check
+ `--selftest` pass; templates `00`–`24` and manifest schemas untouched;
`git diff --check` clean; Ontos `usable_with_warnings` with no new validation
errors from the changed docs.

## Open follow-ups / next decisions

- `#236` closure is a separate maintainer action (not taken here).
- Optional hardening (non-blocking review note): close the metadata schema
  (reject unknown frontmatter keys) in `scripts/verify-artifact-library.sh` — left
  open per the proposal's "minimum" framing.
