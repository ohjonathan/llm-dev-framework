---
id: v1-9-1-provider-limited-fallback-verifier-repair-D.6-orchestrator-gate
deliverable_id: v1-9-1-provider-limited-fallback-verifier-repair
phase: D.6
type: final-approval-gate
status: completed
date: 2026-05-23
mode_label: framework lifecycle
certification_statement: provider_limited_fallback_complete
---

# D.6 Final-Approval Gate — v1.9.1 Provider-Limited Fallback Verifier Repair

## Certification statement

**`provider_limited_fallback_complete`.** Strict-P3 is NOT certified for this slice. Author family is claude (operator); D.5 verifier is claude (same family); codex / gemini / gpt verifier dispatch were not exercised. The v1.9.0 `recommendation_only` precedent applies. Re-adjudication queue item documented in [manifest/v1.9.1-provider-limited-fallback-verifier-repair.yaml](../manifest/v1.9.1-provider-limited-fallback-verifier-repair.yaml#self_review_caveats).

## Gate table

| Prerequisite | Category | Evidence class | Command | Result |
| --- | --- | --- | --- | --- |
| v1.8 fallback fixture regenerates and full bundle conformance passes. | test | command-exit-0 | `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py && bash scripts/verify-all.sh` | PASSED |
| Positive fallback fixture exits 0 with `provider_limited_fallback_complete`. | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` | PASSED |
| Strict-P3 mode refuses fallback evidence. | test | command-exit-nonzero | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode strict-p3 \|\| echo REFUSED` | PASSED |
| `verify-family-dispatch.sh` remains strict for external-cli (no fallback awareness added). | scope | command-exit-0 | `grep -c 'provider-limited-fallback\|operator-judged-fallback' scripts/verify-family-dispatch.sh` returns `0` | PASSED |
| Five v1.9.1 fixtures present (1 positive + 4 negatives). | cardinality | command-exit-0 | `ls examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml examples/v1_8-fallback-fixtures/manifest-v18-fallback-*.yaml \| wc -l` returns `5` | PASSED |
| Spec atom exists at `docs/specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md`. | verdict-presence | command-exit-0 | `test -f docs/specs/v1.9.1-provider-limited-fallback-verifier-repair-spec.md` | PASSED |
| D.3 canonical verdict exists. | verdict-presence | command-exit-0 | `test -f review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.3-verdict.md` | PASSED |
| D.4 fix summary exists. | verdict-presence | command-exit-0 | `test -f review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.4-fix-summary.md` | PASSED |
| D.5 verifier verdict exists. | verdict-presence | command-exit-0 | `test -f review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.5-claude-verifier.md` | PASSED |
| Retro exists. | verdict-presence | command-exit-0 | `test -f docs/retros/v1-9-1-provider-limited-fallback-verifier-repair-retro.md` | PASSED |
| All D.2 blockers (F1, F2) closed by D.4 with direct-run reproduce-pre-fix / regression-post-fix evidence. | blocker-closure | direct-run | See D.5 verifier verdict, per-blocker section. | PASSED |
| No whitespace errors. | blocker-closure | command-exit-0 | `git diff --check` | PASSED |
| Repository is a git worktree. | branch | command-exit-0 | `git rev-parse --is-inside-work-tree` | PASSED |

## Release-action split table

| Action | Performed in session? | Deferred to maintainer? | Notes |
| --- | --- | --- | --- |
| `git commit` (D.4 fixes + docs + lifecycle artifacts) | No | Yes | Maintainer to commit the slice; the working tree is clean apart from this slice's changes. |
| `git tag v1.9.1` | No | Yes | Maintainer to tag after merge to main. |
| `git push` (branch + tag) | No | Yes | Maintainer to push. |
| GitHub release | No | Yes | Maintainer to draft release notes from `CHANGELOG.md` v1.9.1 section. |
| Close GitHub issue #28 | No | Yes | Maintainer to close after merge with a comment linking to this D.6 gate file. |
| Re-affirm deferral of #26, #27 | Yes | No | Recorded in [CHANGELOG.md v1.9.1 section](../CHANGELOG.md) + [ROADMAP.md v1.9.1 section](../ROADMAP.md). |

## Self-review caveat (P13 declaration)

Author family = claude. D.5 verifier family = claude. Single-family overlap declared in `manifest/v1.9.1-provider-limited-fallback-verifier-repair.yaml#self_review_caveats[0]`. Cross-family rigor came from codex D.2 review (peer + alignment + adversarial lenses). Re-adjudication queue item:

- **id**: `ra-v191-claude-self-d5-verifier`
- **artifact_under_judgment**: `review-board/v1-9-1-provider-limited-fallback-verifier-repair-D.5-claude-verifier.md`
- **status**: pending — re-run D.5 with gemini or gpt verifier when those harnesses are available.

## Verdict

**Approve for v1.9.1 release tag** with the certification statement above. Maintainer to commit, tag, push, and close #28.
