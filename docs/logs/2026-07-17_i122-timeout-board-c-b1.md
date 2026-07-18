---
id: log_20260717_i122-timeout-board-c-b1
type: log
status: complete
event_type: review
source: claude
branch: claude/i122-timeout
created: 2026-07-17
---

# i122-timeout-board-c-b1

## Context

Board C (dispatch behavior), strict-P3 phase B.1 round 1, for `i122-timeout`
(#122). Maintainer authorized the first external transmission; the review
target was PR #235 head `c4e07790280dc2ea4e543e5b6b9e3b128c0ff337`. The counted
roster is the three non-author families: codex (peer), gemini via AGY
(alignment), attested GLM via OpenCode/NeuralWatt (adversarial). Claude is the
author family and holds no counted seat.

## Goal

Dispatch a fresh coordinated three-seat B.1 wave against the implemented diff and
drive the permitted lifecycle. Record the true outcome; never fabricate,
substitute a route, or upgrade incomplete evidence.

## Decision

**B.1 round 1 is INFEASIBLE on this machine — strict-P3 is HELD / NOT certified.**
Two of the three certifying routes are unavailable here, so no 3/3 countable wave
(and therefore no valid path to D.2/D.5) is reachable. The advisory codex review
that did complete surfaced three reproduced blocker-grade defects, which the
author has FIXED (see the implementation log and the follow-up commit).

## Rationale

All three seats were dispatched (each bounded by the new `--timeout` watchdog,
dogfooding #122). Immutable per-seat outcomes:

- **gemini / AGY (alignment):** halted at the AGY-version preflight —
  `agy-version-incompatible`: receipt-bearing `--print @<file>` dispatch requires
  AGY 1.1.1+, but the installed `agy` is **1.0.8**; the retired direct-Gemini
  fallback is not a route. No provider call was made; no result row written.
- **glm / OpenCode+NeuralWatt (adversarial):** `status: failed`, exit 1,
  `opencode_dispatch_failure_class: malformed-output` — the attested GLM route
  requires `NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY`, which are **absent** on
  this machine (no `.llm-dev/neuralwatt.env`, env var, or keychain entry).
- **codex (peer):** the CLI ran (`Logged in using ChatGPT`) and emitted a
  well-formed `Request changes` review, but its stdout was duplicated, so F35
  verdict extraction failed and the seat recorded `status: failed` — it does not
  count. Its content is preserved as advisory evidence in
  `review-board/i122-timeout/B.1-codex-peer.advisory.md`.

Net: **0/3 countable.** This matches the environment's established pattern (the
i150/i198/grandfather precedents all ended `maintainer_deferred` on the same
class of route infeasibility).

## Key Decisions

- **No route substitution, no evidence upgrade, no fabrication.** The wave is
  recorded incomplete/infeasible; strict-P3 completion is not claimed.
- The maintainer chose to provision GLM creds for a full 3/3 wave; the creds did
  not materialize in this session, and AGY 1.0.8 independently blocks the gemini
  seat. Both are machine-level prerequisites the maintainer controls.
- **The advisory codex findings are reproduced, in-scope, blocker-grade, so they
  were prioritized and fixed** (fix-author = claude, the D.4 role), rather than
  shipping known-defective code behind an infeasible board:
  - **B1** — `process_timeout.terminate_group` returned as soon as the group
    LEADER exited after SIGTERM, so it never SIGKILLed surviving group members; a
    SIGTERM-ignoring descendant survived AND clobbered the stderr diagnostic. Fix:
    the grace wait no longer returns early — SIGKILL is sent to the whole group
    unconditionally after the bounded grace, reaping any survivor; the diagnostic
    is written only after the group is killed + leader reaped.
  - **B2** — `timed_out` was inferred purely from `exit_code == 124`, so a
    provider that natively exits 124 was falsely reported as timed out. Fix: an
    out-of-band marker file (`--marker`, a path the child never holds a descriptor
    to) is written ONLY on a real deadline kill; `timed_out` keys on the marker.
  - **B3** — a trailing/empty `--timeout` silently disabled the watchdog. Fix: a
    supplied-but-empty `--timeout` now fails fast with `exit 64` before any
    provider execution.
- The fixture was strengthened to prove all three fixes non-vacuously (a
  SIGTERM-ignoring descendant, a natural exit 124, and the trailing-flag case) —
  addressing codex's observation that the original fixture tested only a
  TERM-sensitive grandchild.

## Impacts

- Board-C B.1: **infeasible / HELD**; strict-P3 NOT certified; 1 round consumed.
- Certification requires a maintainer-provisioned re-run on a machine with: AGY
  ≥ 1.1.1, `NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` for the attested GLM route,
  and codex authenticated — pinned to the post-fix head.
- Known limitation (documented, out of the reproduced finding): a descendant that
  escapes its process group via `setsid` cannot be reached by `os.killpg`; the
  marker-based `timed_out` signal remains truthful in that case, but such an
  escaped descendant is not killed. Providers do not do this; noted for a future
  hardening slice.
- Round-3 ceiling not reached; no Round 2/3 attempted (infeasible base).

## Testing

`process_timeout.py` unit checks: a wedged leader with a SIGTERM-ignoring
descendant is SIGKILLed (no survival, diagnostic intact, marker present); a
natural exit 124 does NOT create the marker (not flagged timed_out). The
strengthened `examples/dispatch-timeout-fixture.sh` passes all four cases
(A TERM-sensitive kill, B TERM-ignoring kill, C natural-124-not-timeout, D
trailing-`--timeout`-exit-64). Repository `verify-all` re-run after the fixes.

## Round 2 (2026-07-17) — re-review of the fixes; still HELD

The maintainer provisioned the NeuralWatt/GLM credentials and authorized a
Round-2 wave against the post-fix head `e1a458569d95c5750bae556de0e9a8953a2155b8`
(codex peer + gemini alignment + glm adversarial). Outcome — **again 0/3
countable; strict-P3 remains HELD / not certified**:

- **glm / OpenCode+NeuralWatt:** the attested route now **connects** (creds
  live) — opencode checked out the target commit, ran the fixture, and began
  mutation non-vacuity testing. It ended with `opencode_dispatch_failure_class:
  local-cli-error` and no verdict artifact — a local opencode substrate fault
  (the external-directory/mutation tool-permission class, matching the i150
  precedent), which per i205 suppresses retry. The credential blocker is
  resolved; an opencode-substrate blocker remains.
- **gemini / AGY:** still halted at the version preflight — AGY is still 1.0.8
  (< required 1.1.1). Unchanged.
- **codex:** ran a full direct-run re-review but its stdout was again duplicated,
  so F35 extraction failed (uncountable). Its advisory content **verified all
  three Round-1 fixes hold** (B1 group-SIGKILL + intact diagnostic; B2 marker-not-
  124 `timed_out`; B3 empty-`--timeout` exit 64, each reproduced) and found one
  new reproduced blocker:
  - **B4** — `process_timeout.terminate_group` used `time.time()` (wall clock)
    for the grace deadline; a backward clock step prolongs the bounded grace
    (reproduced: 102 polls during a 2 s grace under a −100 s step). **Fixed** by
    switching the deadline + loop to `time.monotonic()`.

An initial Round-2 dispatch of codex/glm rc-64'd at the `prompt-artifact-path-drift`
preflight (round-2+ prompts must cite the `--artifact-path`) — a kickoff-prompt
error corrected before any provider call, then re-dispatched; no evidence lost.

Net after Round 2: four reproduced blockers (B1–B4) found across the two rounds
and **all fixed**; the GLM route is validated as reachable; but certification is
still **infeasible on this machine** (gemini/AGY version + glm/opencode substrate),
so **strict-P3 is HELD**. Rounds consumed: 2 of the Round-3 ceiling. No Round 3
was attempted — it could not change the 3/3 infeasibility (two routes remain
structurally down), and the mandate forbids cycling a foregone-infeasible board.

## Maintainer review (post-Round-2) — 2 functional + 1 hygiene finding, all fixed

The maintainer reviewed the PR directly (the strict board being infeasible) and
raised three blocker-grade gaps; all are fixed on the follow-up commit:

- **P1 / P1a — signalling the helper orphaned its child.** `process_timeout.py`
  ran the child in its own session but handled no signals to ITSELF; a TERM to
  the helper left the isolated child running (reproduced). Fix: HUP/INT/TERM
  handlers that terminate + reap the child's process group, then exit 128+signum.
  Fixture Case E proves it (helper TERM → child reaped, no orphan, no false
  timeout marker).
- **P1 / P1b — `--timeout` ignored by the GLM/Qwen route.** The OpenCode capture
  supervisor kept its 3600s default while the result still recorded the requested
  `dispatch_timeout_seconds` (misleading). Fix: the requested deadline is wired
  into the supervisor (`--timeout`), and a supervisor deadline is detected and
  reported as a truthful `timed_out`. Fixture Case F proves the supervisor
  enforces the requested `--timeout` (not 3600s) and records the deadline.
- **P2 — `git diff --check` failed on committed board whitespace.** The prior
  "clean" claim was the working-tree diff, not `origin/main...HEAD`; the
  `.gitattributes` whitespace exemption for review-board evidence was anchored at
  the top level and did not reach the per-deliverable `review-board/i122-timeout/`
  subdirectory. Fix: recursive `review-board/**/...` exemptions;
  `git diff --check origin/main...HEAD` is now clean.

These were maintainer-review findings, not countable board-seat verdicts; strict-P3
remains HELD. The remaining Round 3 should run only after AGY ≥ 1.1.1 and a working
OpenCode/GLM substrate make all three routes viable.

## Round 3 (terminal) + maintainer two-family ruling — 2026-07-17

The maintainer ruled: **do not upgrade AGY; move forward provided BOTH Codex and
GLM concur.** This is an EXPLICIT two-family maintainer-authorized concurrence
gate, NOT strict-P3 (three non-author families) — `strict_p3_certified` stays
false. A Round-3 two-seat wave (codex peer + glm adversarial) ran against
`2ac5344`, with two prompt fixes: the verdict word must be a BARE `## Verdict`
line (the R1/R2 codex fence made it shape_invalid), and GLM must inspect in-repo
only (opencode auto-rejects external-dir `/tmp`/`mktemp`, which had caused its
`local-cli-error`).

- **GLM (adversarial):** produced a thorough in-repo review verifying B1–B4 +
  P1a/P1b resolved, no scope creep, 2 non-blocking nits — verdict **`Approve with
  nits`** (a concurrence). Formally flagged `shape_invalid` (the non-canonical
  word "Approve with nits" is outside the accepted vocab `Approve|Concur|Request
  changes|Reject`) and a content-triggered `local-cli-error`.
- **Codex (peer):** clean, countable verdict this time (bare-verdict fix worked);
  verified B1–B4 + P1a hold, but returned **`Request changes`** on one new
  reproduced blocker:
  - **R3-blocker** — the GLM/OpenCode `--timeout` *bounds* the wedged child
    (P1b's deadline works), but a timed-out capture is classified *unstable*, so
    `opencode_fail_closed_if_unstable` exits BEFORE result serialization → NO
    dispatch-result file → the truthful `timed_out` is never persisted. Codex
    reproduced it end-to-end; fixture Case F had tested `opencode_capture.py`
    directly and missed the wrapper path. **Fixed:** `opencode_fail_closed_if_unstable`
    now persists a truthful result row (exit 124, `timed_out: true`,
    `dispatch_timeout_seconds`) before failing closed; fixture **Case G** exercises
    the full wrapper path and proves it.

So the maintainer's "both concur" was NOT met at Round 3 (codex `Request changes`;
GLM concur-with-caveats). Per the maintainer's decision, the blocker was fixed and
**one exceptional re-review** (beyond the normal Round-3 ceiling, on maintainer
authority) was authorized against the post-fix head. strict-P3 remains HELD
throughout; no `strict_p3_review_complete` is claimed.

## Exceptional re-review (maintainer-authorized) — 2026-07-17: BOTH CONCUR

Against the post-fix head `4561202e7319e7c8c00a24701f0611219d4a8d93`, the maintainer-authorized
exceptional two-seat re-review produced two clean, countable, concurring verdicts:

- **Codex (peer): `Approve`** (`status: completed`, receipt appended). Confirmed the Round-3 blocker
  is resolved — reproduced Case G at the target commit: a timed-out OpenCode/glm dispatch now
  persists a failed result with `timed_out: true`, `exit_code: 124`, `dispatch_timeout_seconds: 1.0`,
  wrapper exit 1. Re-confirmed B1–B4 + P1a + P1b hold and scope is unchanged.
- **GLM (adversarial): `Concur`** (`status: completed`, receipt appended). Canonical-vocab verdict;
  in-repo static inspection substantiated no residual in-scope blocker.

**Maintainer condition met:** both Codex and GLM concur. This is a **two-family maintainer-authorized
concurrence**, explicitly NOT strict-P3 three-family certification (gemini/AGY intentionally absent
per the maintainer's no-AGY-upgrade ruling); `strict_p3_certified` stays false and no
`strict_p3_review_complete` is emitted. The canonical strict-P3 verifier is NOT claimed to pass.
Merge remains a distinct maintainer action (merge-authority boundary).
