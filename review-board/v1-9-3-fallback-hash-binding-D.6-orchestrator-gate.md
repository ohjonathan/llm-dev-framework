---
id: v1-9-3-fallback-hash-binding-D.6-orchestrator-gate
deliverable_id: v1-9-3-fallback-hash-binding
phase: D.6
type: final-approval-gate
status: completed
date: 2026-05-23
mode_label: framework lifecycle
certification_statement: provider_limited_fallback_complete
supersedes: v1-9-1-provider-limited-fallback-verifier-repair (PR #31, draft, certification withdrawn)
---

# D.6 Final-Approval Gate — v1.9.3 Fallback Hash-Binding & Coverage

## Certification statement

**`provider_limited_fallback_complete`.** Strict-P3 is NOT certified for this slice. Author family is claude (operator); D.5 verifier is claude (same family); codex / gemini / gpt verifier dispatch were not exercised. The v1.9.0 / v1.9.1 `recommendation_only` precedent applies. Re-adjudication queue item documented in [manifest/v1.9.3-fallback-hash-binding.yaml#self_review_caveats](../manifest/v1.9.3-fallback-hash-binding.yaml).

This slice **supersedes** [v1.9.1 PR #31](https://github.com/ohjonathan/llm-dev-framework/pull/31). The v1.9.1 D.6 certification was withdrawn on 2026-05-23 after adopter review surfaced P1 (fallback hash-binding gap) and P2 (verify-all coverage gap). v1.9.3 closes both, plus the additional D.2 codex peer / adversarial F1 missing-field bypass that the v1.9.1 D.5 verifier would also have missed under the same coverage gap.

## Scope of certification (what `provider_limited_fallback_complete` covers in this slice)

The certification is bounded by what the manifest's `gate_prerequisites` actually verify — the fixture matrix, scope guards, cardinality, verdict-presence, and whitespace/branch hygiene listed in the gate table below. It explicitly does NOT claim that this slice's own lifecycle artifacts (D.2 codex verdicts, D.3 / D.4 / D.5 / D.6 verdicts, retro) are recorded in a lifecycle receipt inventory.

**`bash scripts/verify-lifecycle.sh manifest/v1.9.3-fallback-hash-binding.yaml --mode provider-limited-fallback` exits non-zero with `status=review_pending`.** That is by design and consistent with framework-slice precedent: neither v1.9.0 nor v1.9.2 (model-family restrictions) carries its own `lifecycle_receipt_inventory_path`, and v1.9.1 PR #31 did not either. Framework slices verify themselves through the manifest's gate prerequisites + the canonical fixture matrix, not through receipt-inventoried self-dispatch.

The framework-slice self-receipting gap (a slice that runs its own D.2/D.5 review-board dispatches AND records them in a lifecycle_receipt_inventory the verifier can ingest) is a recognized hole in framework discipline. It is queued as a **v1.9.4 candidate** (alongside F3-PEER + F2-ADV from this slice's D.2 review) — adding a framework-slice-self-receipts convention would let the verifier discharge `review_pending` on its own manifest. v1.9.3 does not close it; calling that out here is the honest version of the certification.

## Supersession of v1.9.1 PR #31

| v1.9.1 element | v1.9.3 disposition |
|---|---|
| Receipt-category routing rule | Carried forward unchanged. |
| Dispatch-method consistency check | Carried forward unchanged. |
| 5 v1.9.1 fixtures (1 positive + 4 negatives) | Carried forward unchanged; now exercised end-to-end in `verify-all.sh` (P2 fix). |
| Routing-but-no-binding fallback branch | **Replaced** by routing-AND-binding branch with hash + path + status cross-checks. |
| Missing `verify-all.sh` coverage | **Replaced** by new `v1_9x_fallback_fixtures` loop without `--skip-dispatch-verification`. |
| D.6 certification (`provider_limited_fallback_complete`) | **Withdrawn** in [PR #31 supersession comment](https://github.com/ohjonathan/llm-dev-framework/pull/31#issuecomment-4524133403); v1.9.3 re-certifies after closing P1 + P2 + D.2 follow-ups. |

## Gate table

| Prerequisite | Category | Evidence class | Command | Result |
| --- | --- | --- | --- | --- |
| v1.8 fallback fixture regenerates and full bundle conformance passes (G-test-1) | test | command-exit-0 | `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py && bash scripts/verify-all.sh` | **PASSED** |
| Positive fallback fixture passes provider-limited-fallback mode (G-test-2) | test | command-exit-0 | `bash scripts/verify-lifecycle.sh examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml --mode provider-limited-fallback` | **PASSED** (exit 0, `provider_limited_fallback_complete`) |
| v1.9.3 mutated dispatch-result fixture rejected with `dispatch-artifact-*` (G-test-3) | test | command-exit-0 | grep dispatch-artifact-{hash,path}-mismatch in `manifest-v18-fallback-dispatch-artifact-mismatch.yaml` run output | **PASSED** (2 matches; both diagnostics fire) |
| `verify-all.sh` exercises the v1.9.x fallback loop without `--skip-dispatch-verification` (G-test-4) | test | command-exit-0 | grep 'v1.9.x fallback fixtures' in `verify-all.sh` output | **PASSED** (1 match — the loop runs) |
| **v1.9.3 D.4 missing-artifact-sha fixture rejected with `dispatch-entry-not-found` (G-test-5)** | test | command-exit-0 | grep `dispatch-entry-not-found.*artifact_sha256 is missing` in fixture run | **PASSED** (1 match — D.4 fix lands) |
| `verify-family-dispatch.sh` remains strict for external-cli, no fallback awareness (G-scope-1) | scope | command-exit-0 | `grep -c 'provider-limited-fallback\|operator-judged-fallback' scripts/verify-family-dispatch.sh` returns `0` | **PASSED** (G-scope-1 invariant from v1.9.1 preserved) |
| 7 v1.9.x fallback fixtures present (G-cardinality-1) | cardinality | command-exit-0 | `ls examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml examples/v1_8-fallback-fixtures/manifest-v18-fallback-*.yaml \| wc -l` returns `7` | **PASSED** |
| Spec atom exists (G-verdict-1) | verdict-presence | command-exit-0 | `test -f docs/specs/v1.9.3-fallback-hash-binding-spec.md` | **PASSED** |
| D.5 verifier verdict exists (G-verdict-2) | verdict-presence | command-exit-0 | `test -f review-board/v1-9-3-fallback-hash-binding-D.5-claude-verifier.md` | **PASSED** |
| No whitespace errors (G-blocker-1) | blocker-closure | command-exit-0 | `git diff --check` | **PASSED** |
| Repository is a git worktree (G-branch-1) | branch | command-exit-0 | `git rev-parse --is-inside-work-tree` returns `true` | **PASSED** |
| v1.9.3 supersession of v1.9.1 PR #31 is documented (G-supersession-1) | supersession | command-exit-0 | grep `supersedes\|v1.9.1 PR #31` in this gate file | **PASSED** (this file references PR #31 throughout) |

## D.2 blockers — closure ledger

| D.2 finding | Severity | Closure phase | Evidence |
|---|---|---|---|
| F1-PEER (missing-field silent bypass) | blocker | D.4 + D.5 reproduce | vector (d) EXIT flipped 0→1 with `dispatch-entry-not-found`; pinned by `manifest-v18-fallback-missing-artifact-sha.yaml` fixture |
| F1-ADV (same root) | blocker | D.4 + D.5 reproduce | same as F1-PEER |
| F1-ALIGN (stale grep) | blocker | D.4 | manifest `cardinality_assertion` now matches `FALLBACK_STATUSES\|hash-binding for` |
| F2-ALIGN (doc typo) | blocker | D.4 | rename `v1.9.x_fallback_fixtures` → `v1_9x_fallback_fixtures` in 4 docs |

## D.2 should-fixes — deferred

| Finding | Severity | Disposition |
|---|---|---|
| F2-PEER (non-string YAML AttributeError) | should-fix | closed organically by F1 fix's `isinstance(..., str)` gates |
| F3-PEER (lookup-order inconsistency between expected and covering loops) | should-fix | DEFERRED to v1.9.4 (retro item) |
| F2-ADV (extra-entry ordering precedence) | should-fix | DEFERRED to v1.9.4 (retro item) — same refactor as F3-PEER |

## Reproduce-pre-fix evidence (the discipline the v1.9.1 D.5 verifier missed)

Vector (d): `artifact_sha256` removed from D.5 dispatch result.

```
PRE-FIX (v1.9.1 verifier at 4d5e49a): EXIT=0, status=provider_limited_fallback_complete (BUG)
POST-FIX (v1.9.3 D.4 HEAD):           EXIT=1, dispatch-entry-not-found fires (FIX)
```

See [D.5 verifier verdict § "Reproduce-pre-fix (vector (d))"](v1-9-3-fallback-hash-binding-D.5-claude-verifier.md) for the literal commands and full output.

## Release-action split table

| Action | Performed in session? | Deferred to maintainer? | Notes |
| --- | --- | --- | --- |
| `git commit` (Phase 0/A + C + D.2+D.3+D.4 + D.5+D.6+E) | Yes (orchestrator) | No | Phases committed incrementally on `slice/v1.9.3-fallback-hash-binding`. |
| `git tag v1.9.3` | No | Yes | Maintainer to tag after merge to main. |
| `git push origin slice/v1.9.3-fallback-hash-binding` | Yes (orchestrator) | No (orchestrator pushed for PR) | Branch was pushed for PR review. |
| Open v1.9.3 PR | Yes (or maintainer) | Optional | Maintainer authority. |
| Close v1.9.1 PR #31 with link to v1.9.3 PR | No | Yes | Maintainer to close after v1.9.3 PR opens; reference this D.6 gate file in the close comment. |
| GitHub release v1.9.3 | No | Yes | Maintainer to draft release notes from `CHANGELOG.md` v1.9.3 section. |
| Close GitHub issue #28 | No | Yes | Maintainer to close after merge with a comment linking to this D.6 gate file. |
| Re-affirm deferral of #26, #27 | Yes | No | Recorded in [CHANGELOG.md v1.9.3 section](../CHANGELOG.md) + [ROADMAP.md v1.9.3 section](../ROADMAP.md). |

## Self-review caveat (P13 declaration)

Author family = claude. D.5 verifier family = claude. Single-family overlap declared in `manifest/v1.9.3-fallback-hash-binding.yaml#self_review_caveats[1]`. Cross-family rigor came from codex D.2 review (peer + alignment + adversarial lenses), with the codex-adversarial reproduction operator-executed because the host classifier blocked `codex exec --dangerously-bypass-approvals-and-sandbox` — caveat declared in the [D.2 codex adversarial verdict](v1-9-3-fallback-hash-binding-D.2-codex-adversarial.md). Re-adjudication queue item:

- **id**: `ra-v193-claude-self-d5-verifier`
- **artifact_under_judgment**: `review-board/v1-9-3-fallback-hash-binding-D.5-claude-verifier.md`
- **status**: pending — re-run D.5 with gemini or gpt verifier when those harnesses are available.

## Verdict

**Approve for v1.9.3 release tag** with the certification statement above. Maintainer to commit (already done), tag, push, close v1.9.1 PR #31 with link to v1.9.3 PR, draft GitHub release, and close issue #28 with a comment linking to this D.6 gate file.

The v1.9.1 D.6 certification is **withdrawn and superseded** by this gate.
