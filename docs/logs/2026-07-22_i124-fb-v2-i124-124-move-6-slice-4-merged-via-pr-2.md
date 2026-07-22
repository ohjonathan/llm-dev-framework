---
id: log_20260722_i124-fb-v2-i124-124-move-6-slice-4-merged-via-pr-2
type: log
status: complete
event_type: feature
source: claude
branch: main
created: '2026-07-22'
---

# i124-fb (V2-I124/#124) Move 6 slice 4 merged via PR #245 (squash 6746e256) — advisory provider-limited Board C, certification HELD

## Summary

Move 6 slice 4 (`i124-fb` / V2-I124 / #124, "provider-limited fallback when a
substrate dies or recovers mid-lifecycle") is **MERGED** — PR
[#245](https://github.com/ohjonathan/llm-dev-framework/pull/245) squash
`6746e256c84ddda6da69db62003446017dd749d0` (2026-07-22), under an **explicit
maintainer merge-override with strict-P3 certification HELD**. Issue #124 is
**CLOSED (completed)** (auto-closed by the merged `Closes #124`). Base was PR #244
merge `90a73fc`.

The slice adds a deterministic, read-only, **advisory** operator command
`scripts/llm-dev provider-fallback-state` that derives, from the existing immutable
`*-dispatch-result.yaml` records, the per-deliverable/phase/round/seat provider/route
state timeline for a substrate that dies or recovers mid-lifecycle: ordered
failure/recovery transitions, mechanical consecutive-failure counts (no invented
threshold), and a last-good artifact marked NOT covering current HEAD. It emits no
provider-wide/slice-wide availability boolean, preserves seat isolation, treats each
retry/recovery as a new immutable attempt, fails closed on
contradictory/malformed/ambiguous/duplicate input, and is byte-for-byte read-only. It
is NEVER certification evidence, a route selector, or a certification adjudicator; the
frozen S2 certifying-fallback rule is referenced, not changed.

## Implementation

Changed paths: `scripts/provider-fallback-state.py` (new), `scripts/llm-dev` (wiring),
`examples/i124-fb-provider-fallback-state-fixture.py` (new, 74 assertions) registered
once via the EH-12 `python_fixtures` runner (mirrored in
`examples/eh12-runner-order-fixture.sh`), `manifests/i124-fb.yaml`,
`docs/specs/i124-fb-spec.md` (with the operator recipe), `docs/trackers/i124-fb.md`,
`docs/logs/2026-07-21_i124-fb-implementation.md`,
`review-board/i124-fb/local-self-review.md` + `review-board/i124-fb/advisory/*`,
`docs/reviews/i124-fb-B.1-advisory-verdict.md`, and truthful current-state updates to
`docs/v2/trackers/implementation.md` + `docs/trackers/post-v2.0.1-sequencing-roadmap.md`.

Six local PR-review correction rounds (R1–R6) hardened the report before/after the
advisory board: real-corpus usability + deliverable dimension; route identity
(provider/CLI/serving/wire/model); duplicate/conflict signature (full canonical row
minus supersession linkage) + monotonic/competing-successor/cycle detection; malformed
+ empty + null linkage fail-closed; order-by-instant + chain-rank; content-addressed
id-less identity with no undercount; blockage-from-final-observation;
contradictory-target and duplicate-YAML-key fail-closed; invalid-UTF-8 fail-closed.

## Testing

- `examples/i124-fb-provider-fallback-state-fixture.py` — **74 assertions PASS**: the
  kickoff's 13 required behaviors + the R1–R6 hardening regressions (`[F1]`–`[F7]`,
  `[G1]`–`[G8]`) + 3 production-mutation controls + leakage/usage/empty/registration.
  Drives the real entrypoint and the real `review-board/` corpus.
- `bash scripts/verify-all.sh` — **PASSED** (skips: shellcheck absent, neuralwatt
  live-probe — identical to baseline).
- `verify-schema --manifest`, `verify-p3 --manifest`, `review-seats --check`,
  changed-path scope gate, frozen-surface byte-diff, `git diff --check` — all green.
- Real corpus: **55 deliverables / 271 seats / 568 observations at exit 0**,
  byte-identical across runs.

## Documentation

Spec + operator recipe, tracker, implementation log, advisory verdict, and the two
advisory provider-limited records are committed under `docs/` and
`review-board/i124-fb/advisory/`.

## Status

**MERGED; strict-P3 certification HELD (not certified).** Board tier Board C. Two
maintainer-authorized advisory, provider-limited Board-C B.1 rounds ran (2 external
rounds of 3): codex/peer completed both; **gemini/AGY was unavailable and glm/NeuralWatt
stalled on the full packet both rounds** — the live substrate-death case #124 exists
for — so strict-P3 (≥3 route-ready non-author families) was not reached and
substitution was default-denied. Both rounds' findings (17 total) were fixed and
regression-locked (R1–R6, local corrections). A `re_adjudication_queue` records that a
strict-P3 Board C against a new immutable target remains required for any certification
once gemini/AGY recovers and glm can complete a full packet. No evidence/trust upgrade;
no last-good treated as covering HEAD; no historical receipt/route resolution restamped.

## next

Move 6 slice 5, `i129-capture`, is the next sequential slice and remains **UNSTARTED**
(as do `i87-lean` and `i125-eh15c`). No tag/release performed.
