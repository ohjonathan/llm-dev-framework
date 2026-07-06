---
id: eh15a-regfield-D.4-fix-summary
deliverable_id: eh15a-regfield
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: /Users/jonathanoh/.codex/attachments/62e7c402-f0d6-41e4-9edf-4f096f63f164/goal-objective.md
template_version: 1.1.0
status: completed
---

# Fix Summary - eh15a-regfield / D.4

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| B1 | Replaced invented fixture-id semantics with repo-relative fixture references registered in the `scripts/verify-all.sh` EH-15-A regression fixture registry; added an EH-15-A-owned fixture. | `examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh`; EH-15-A fixture registry in `scripts/verify-all.sh` | `scripts/verify-fix-summary-regressions.sh`; `scripts/verify-all.sh` | direct-run |
| B2 | Bound the regression verifier into `verify-d6-gate.sh --strict-p3` for v2.0.0+ manifests with `artifacts.fix_summary`; the final approval Gate table must carry the anti-spoofed row and the wrapper invokes the verifier directly. | `examples/fix-summary-regression-fixtures/pass-D.6-final-approval.md`; `examples/fix-summary-regression-fixtures/absent-unrun-D.6-final-approval.md`; `examples/fix-summary-regression-fixtures/missing-regression-row-D.6-final-approval.md` | `scripts/verify-d6-gate.sh`; `examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml` | direct-run |
| B3 | Removed merge-base scoping; the verifier is content-based and skips historical summaries unless the EH-15-A section is present or a v2.0.0+ manifest requires it. | `examples/fix-summary-regression-fixtures/pass-D.4-fix-summary.md` | `scripts/verify-fix-summary-regressions.sh` | direct-run |
| S1 | Added a contradiction check: non-code escape-hatch rows must match a `## Commits` row and are rejected when that commit touches code/config paths. | `examples/fix-summary-regression-fixtures/non-code-code-touch-D.4-fix-summary.md` | `scripts/verify-fix-summary-regressions.sh` | direct-run |
| S2 | Renamed the new section to `Regression Coverage (EH-15-A)` and matched it precisely to avoid colliding with the existing `Regression count` section. | `examples/fix-summary-regression-fixtures/pass-D.4-fix-summary.md` | `templates/14-fix-summary.md`; `scripts/verify-fix-summary-regressions.sh` | direct-run |
| S3 | Updated only EH-15 sub-part A in the tracker row; B and C remain proposed. | `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` | `docs/trackers/engineering-health.md` | direct-run |
| PR-R1 | Hardened the fixture-exercised check against present-path spoofing: a code row can no longer pass by naming the verifier script or any path that merely appears elsewhere in `verify-all.sh`. | `examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.4-fix-summary.md`; `examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.6-final-approval.md` | `scripts/verify-fix-summary-regressions.sh`; `scripts/verify-all.sh` | direct-run |
| PR-R2 | Hardened the registry against markdown/input conflation: code rows may cite only runnable registry entries, while registered markdown fixtures remain verifier/D.6 inputs only. | `examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.4-fix-summary.md`; `examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.6-final-approval.md` | `scripts/verify-fix-summary-regressions.sh`; `scripts/verify-all.sh` | direct-run |

## Test-anchor additions (v1.4+ S4)

| Test file:line | Test name | Closes blocker | Satisfies spec anchor | Evidence |
|----------------|-----------|----------------|-----------------------|----------|
| examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh | registered runnable fixture suite | B1, B2, B3, S1, S2, S3, PR-R1, PR-R2 | EH-15-A Tier A fixtures must exist and be exercised | direct-run |
| examples/fix-summary-regression-fixtures/pass-D.4-fix-summary.md | passing D.4 fixture | B1, B3, S2 | EH-15-A Regression Coverage happy path | direct-run |
| examples/fix-summary-regression-fixtures/absent-unrun-D.4-fix-summary.md | absent/unrun fixture negative | B1 | absent or unregistered fixtures fail closed | direct-run |
| examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.4-fix-summary.md | present-but-unregistered spoof negative | PR-R1 | verifier-script/generic-path spoof fails closed | direct-run |
| examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.4-fix-summary.md | registered-markdown spoof negative | PR-R2 | registered markdown fixture cannot satisfy code-row Regression | direct-run |
| examples/fix-summary-regression-fixtures/non-code-code-touch-D.4-fix-summary.md | non-code contradiction negative | S1 | code-vs-prose escape hatch boundary | direct-run |
| examples/fix-summary-regression-fixtures/pass-D.6-final-approval.md | D.6 row positive | B2 | certification-bound strict-P3 conjunct | direct-run |
| examples/fix-summary-regression-fixtures/absent-unrun-D.6-final-approval.md | D.6 absent/unrun negative | B2 | must-fail negative control | direct-run |
| examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.6-final-approval.md | D.6 present-but-unregistered spoof negative | PR-R1 | certification-bound spoof control | direct-run |
| examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.6-final-approval.md | D.6 registered-markdown spoof negative | PR-R2 | certification-bound markdown/input conflation control | direct-run |
| examples/fix-summary-regression-fixtures/missing-regression-row-D.6-final-approval.md | D.6 missing-row negative | B2 | anti-spoof row reference | direct-run |

## Regression Coverage (EH-15-A)

| Finding ID | Change class | Regression |
|------------|--------------|------------|
| B1 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| B2 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| B3 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| S1 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| S2 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| S3 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| PR-R1 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |
| PR-R2 | code | examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh |

## Should-fix disposition

| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| S1 | addressed | Contradiction check implemented. |
| S2 | addressed | Distinct section header implemented. |
| S3 | addressed | Tracker row narrowed to sub-part A. |
| PR-R1 | addressed | Present-path/generic-script spoof closed by registry-backed exercised-fixture recognition. |
| PR-R2 | addressed | Registered markdown/input spoof closed by requiring runnable registry entries for code rows. |

## Spec deviations declared

None.

## Scope-lock proof

- Forbidden paths unchanged: `strict_p3_core`, trust-tier/evidence machinery, receipt schemas, historical receipts, and templates other than 14 were not touched.
- Cardinality assertions: schema/trust receipt surfaces remain outside the branch diff.
- No-touch boundary: no frozen contract or historical receipt edits.

## Regression count (v1.4+ S4)

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 3 |
| Preserved blockers REMAINING (re-deferred or not addressed) | 0 |
| New tests added | 13 fixture artifacts plus verify-all registry loop |
| Lines changed (git diff --shortstat summary) | See branch diff |
| Commits in this D.4 round | 1 planned final implementation commit |
| New blockers INTRODUCED by this D.4 round (surfaced at D.5 r2) | 0 pending board |

## Smoke checks after fix

| Check | Result | Evidence |
|-------|--------|----------|
| Shell syntax | PASSED | `bash -n scripts/verify-d6-gate.sh scripts/verify-all.sh scripts/verify-fix-summary-regressions.sh` |
| Frontmatter | PASSED | `bash scripts/verify-frontmatter.sh` |
| Portability | PASSED | `bash scripts/verify-portability.sh` |
| Diff whitespace | PASSED | `git diff --check` |
| EH-15-A focused fixtures | PASSED | positive and negative controls returned expected exits |
| Verify-all | PASSED | `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` |

## Smoke-check re-baseline (v1.3+)

- [x] At least one fix changes artifact shape. Manifest smoke checks and `verify-all.sh` registrations were diffed against the post-fix artifact shape and updated to include the EH-15-A verifier and fixture loop.

## Commits

| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| pending-final-commit | B1, B2, B3, S1, S2, S3, PR-R1, PR-R2 | feat(v2): enforce EH-15-A fix-summary regression coverage |
