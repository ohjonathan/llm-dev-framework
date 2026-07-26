---
id: log_20260725_wave-1-dispatch-controls-closeout
type: log
status: active
event_type: feature
source: cli
branch: codex/wave-1-dispatch-controls
created: '2026-07-25'
---

# wave-1-dispatch-controls-closeout

## Summary

Local lifecycle closeout for **Wave 1 Lane B — Dispatch Controls (#228, #246)**
after its external advisory board completed. No external round was rerun and no
provider was dispatched; the board's three rounds were already spent against a
hard ceiling of three.

Board outcome, encoded truthfully across all closeout artifacts:

| Round | Reviewed SHA (cumulative) | Lane commit | codex | glm | Findings |
|---|---|---|---|---|---|
| B.1 | `31a5417` | `63b3ea3` | Request changes | Request changes | 15 — budget not on the dispatch path; parent-owned wave not delivered |
| D.2 | `45acba3` | `b1aa367` | Request changes | Concur | 1 — ungated `CB-GATE=not-enforced`, **severity split** |
| D.5 | `39b68a0` | `68b41d5` | **Approve** | **Concur** | **0 open** |

Terminal state: `provider_limited_fallback_complete`; strict-P3 **NOT**
certified; certification **HELD**; maintainer release actions deferred.
**#228 is closable after merge. #246 REMAINS OPEN.**

The reviewer-overrule record is the most load-bearing part of the evidence and
is preserved verbatim in the manifest, the D.2/D.5 dispatch records,
`route-readiness.yaml`, the D.4 fix summary and the D.6 gate: glm rated the
ungated gate **P2**; codex rated it **P1** and demonstrated an executable
bypass through Lane B's own `run_auto_dispatch` fixture; the Meta Orchestrator
sided with codex and required the fix; at D.5 glm **conceded** ("my D.2 call
was too lenient… P1 was the correct severity and the meta-orchestrator was
right to require the fix"); and the corrected fail-closed gate then **required
`--circuit-breaker-manifest` for the D.5 dispatch itself** — the fix
constrained the orchestrator dispatching it.

## Implementation

Additive artifacts only. `63b3ea3`, `b1aa367` and `68b41d5` were preserved as
unmodified ancestors (no amend, no rebase, no force-update, no `--no-verify`).

- `manifests/wave-1-dispatch-controls.yaml` — v2.1.0 provider-limited fallback
  deliverable manifest: 6 declared seats, `harness_blocked_families[gemini]`
  with hash-bound evidence, the 7-key `provider_limited_review_exception`
  (`strict_p3_certified: false`), two `re_adjudication_queue[]` items, an
  `advisory_falsification.post_board` block, 8 gate prerequisites covering all
  six categories, and `merge_authority.mode: recommendation_only`.
- `review-board/wave-1-dispatch-controls/lifecycle-receipts.yaml` — 6 receipts,
  all `provider_limited_fallback: true` / `strict_p3_candidate: false`, each
  with a `fallback_disclosure` naming the gemini blockage.
- `review-board/wave-1-dispatch-controls/blockage-evidence/gemini-agy-version-gated.txt`
  — hash-bound (`508b89eb…5438`): AGY 1.0.8 against the 1.1.1 certifying gate
  under the standing maintainer no-upgrade ruling of 2026-07-17.
- `review-board/wave-1-dispatch-controls/route-readiness.yaml` and
  `B.1/D.2/D.5-provider-limited-record.yaml` — board-level outcome plus
  per-round dispatch records including the D.2 `severity_split` block.
- `review-board/wave-1-dispatch-controls/D.4-fix-summary.md` — reconciles all
  16 findings from all six seats across two D.4 fix passes to one of FIXED /
  FIXED WITH STATED LIMIT / RETRACTED BY THE FILER / RE-SCOPED AND LEFT OPEN /
  ACKNOWLEDGED NOT FIXED.
- `review-board/wave-1-dispatch-controls/post-board-falsification-{request,adjudication}.md`
  — post-board falsification record, run locally with **no external round**.
- `review-board/wave-1-dispatch-controls/final-approval.md` — D.6 gate, 30
  rows, all PASSED, exactly one certification line.
- `docs/retros/wave-1-dispatch-controls-retro.md` — Phase E retro with the
  v1.8.0 fallback block, both queue items and a 7-item `upgrade_path`.
- `review-board/wave-1-dispatch-controls/reviewed-input-{31a5417,45acba3,39b68a0}.diff`
  — the per-round Lane B delta each seat actually read, hash-bound to the
  receipts' `input_artifact_sha256`.
- `review-board/wave-1-dispatch-controls/{B.1,D.2,D.5}-glm-dispatch-{intent,result}.yaml`
  — the glm seats' wrapper bundles, normalized under name-qualified paths
  because per-seat isolation had every seat write identical basenames in its
  own worktree. Without them the three glm receipts could not be verified.
- `docs/trackers/post-v2.0.1-sequencing-roadmap.md` — #228 marked *closable
  after merge*, #246 marked *open (residual recorded)* with the full residual.

## Testing

All commands run with `LLM_DEV_VERIFY_LIVE_PROBES` unset.

| Command | Exit |
|---|---|
| `bash examples/circuit-breaker-bound-fixture.sh` | 0 |
| `bash examples/dispatch-wave-fixture.sh` | 0 |
| `bash scripts/verify-frontmatter.sh` | 0 |
| `bash scripts/verify-schema.sh --manifest manifests/wave-1-dispatch-controls.yaml` | 0 |
| `bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml --mode provider-limited-fallback` | 0 — `status=provider_limited_fallback_complete` |
| `bash scripts/verify-lifecycle.sh … --mode strict-p3` | 1 — `status=manifest_valid` (the refusal is mechanical) |
| `bash scripts/verify-d6-gate.sh review-board/wave-1-dispatch-controls/final-approval.md` | 0 — 30 rows validated |
| `bash scripts/verify-falsification-loop.sh --manifest … --stage post_board` | 0 |
| `verify-re-adjudication.sh` / `verify-merge-authority.sh` / `verify-gate-categories.sh` | 0 / 0 / 0 |
| `git diff --check` | 0 |
| `bash scripts/verify-all.sh` | 3 of 4 runs exit 0 — PASSED (skips: shellcheck unavailable, opt-in NeuralWatt probe). Run 3, on the committed tree at host load ~29.8, exited non-zero on `dispatch-timeout-fixture.sh` case E (`os.killpg` `PermissionError` in the signal-forwarding path — the known load-sensitive flake). The fixture then passed standalone twice on the same committed tree, and full run 4 on that tree exited 0 at load ~11.7. All four runs are disclosed in the D.6 gate's row-3 flake disclosure, not just the green ones. |

Post-board falsification pass: 12 local probes, no provider dispatch. Ten
tamper attempts against this deliverable's own closeout evidence all failed
closed with specific named diagnostics (`hash-mismatch`,
`dispatch-artifact-hash-mismatch`, `fallback-disclosure-hash-mismatch`,
`blocked-family-evidence-missing`, `missing-receipt`, `multi-category`, and the
literal-false guard on `strict_p3_certified`). Two findings: the disclosed
fabricated-convergence defeat was **reproduced** (a one-field edit flips
`verify-circuit-breaker.sh` from exit 3 to exit 0), and a **new**
secret-scanner false positive was found — the B.1 glm bundle fails
`verify-family-dispatch.sh` because a benign 40-character hyphenated fixture
filename quoted in the reviewer's prose trips `HIGH_ENTROPY_TOKEN_RE`. Both are
recorded; neither is patched, since both would require editing shared libraries
outside this deliverable's scope after the terminal round.

One probe self-caught: the first `strict_p3_certified` mutation silently did
not apply (wrong indentation in the `sed` pattern) and would have reported the
opposite of the truth. Every later probe was checked for its own non-vacuity.

## Documentation

- Retro: `docs/retros/wave-1-dispatch-controls-retro.md`
- D.6 gate: `review-board/wave-1-dispatch-controls/final-approval.md`
- Tracker: `docs/trackers/post-v2.0.1-sequencing-roadmap.md` (backlog
  disposition register, #228 and #246 rows)

Two corrections to inherited context are recorded rather than absorbed: the
closeout brief asserted B.1's seats did not overlap (the wrapper timestamps
show all three rounds overlapped — that fact belongs to Lane A's B.1), and the
review packet's pre-dispatch `transmission_status: not-sent` / codex
`route_ready: false` posture is superseded by the six wrapper-owned dispatch
bundles.

Four library/verifier defects are filed by this closeout and owned by nobody
yet: the route-redaction entropy false positive, the falsification-authority
substring false positive (it rejected a repo filename while the adjudication
was documenting the first), the EH-15-A regression-registry coupling that a
lane touching `verify-all.sh` cannot satisfy without an unreviewed
post-terminal edit, and the receipt schema's assumption of one dispatch bundle
per phase.

Not performed and maintainer-deferred: push, PR, merge, tag, release, any
GitHub write, closure of #228, and any change to the OPEN state of #246.
