---
id: log_20260718_merge-pr-235-i122-timeout
type: log
status: complete
event_type: feature
source: claude
branch: claude/i122-timeout
created: 2026-07-18
---

# merge-pr-235-i122-timeout

## Context

Move 4 ("isolated salvage"), row 2 — `i122-timeout` (#122). Re-derived on fresh
`origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d` (PR #234 merge `c68bcc41`
an ancestor); the preserved parts bin `wip/preserve-v2i95-v2i125-move6@414d85dc`
was reference input only and was never merged. The slice ships the tactical
dispatch-watchdog half of #122: `scripts/_lib/process_timeout.py` (a macOS-safe
process-group timeout primitive) and a wrapper-owned `--timeout` in
`scripts/dispatch-family-review.sh`, with a deterministic fixture.

## Goal

Record the maintainer's merge authorization and the merge outcome for PR #235,
and reconcile the backlog disposition register.

## Decision

The maintainer authorized merge on 2026-07-17 under an explicit **two-family
concurrence** condition: *"Not upgrading AGY. Approved to move forward, as long as
Codex and GLM concur."* Both certifying seats concurred on the fixed head
`4561202e7319e7c8c00a24701f0611219d4a8d93` (Codex `Approve`, GLM `Concur`), and
the maintainer directed the squash-merge. PR #235 was squash-merged into `main`
as `88cdf97f4ec399c275c79b4f291432463b590838` (GitHub `mergedAt`
2026-07-18T05:40:10Z UTC; base `70db7bfc`).

**This is a maintainer-authorized two-family concurrence merge, NOT strict-P3
three-family certification.** `strict_p3_certified` is false; gemini/AGY was
intentionally excluded (the maintainer declined the AGY 1.1.1 upgrade); the
canonical lifecycle verifier does **not** emit `strict_p3_review_complete`. This
mirrors the i150/i205 maintainer-override precedents. The authorization covers the
merge only — it does **not** authorize closing #122, tagging, or releasing.
**#122 remains OPEN** (closure maintainer-deferred).

## Rationale

Strict-P3 (three non-author families) was infeasible on this machine: gemini/AGY
was 1.0.8 (< the required 1.1.1) and the maintainer declined to upgrade it. With
gemini out, the maintainer set a two-family (Codex + attested GLM) concurrence
bar. Across the rounds the board acted as a genuine adversarial mechanism — it
found and drove fixes for **seven reproduced defects** before concurrence.

## Key Decisions

- **No route substitution, no evidence upgrade, no fabrication.** gemini's absence
  is recorded, not papered over; the merge is labeled a two-family concurrence,
  not a strict-P3 certification.
- The Round-3 ceiling was reached; the maintainer explicitly authorized **one
  exceptional re-review** of the post-fix head to obtain clean, countable
  Codex+GLM verdicts (receipts appended at round 4).
- Seven defects, all found by review and fixed (fix-author = claude): **B1**
  group-SIGKILL skipped on early leader exit (+ diagnostic clobber); **B2**
  `timed_out` inferred from exit 124; **B3** empty `--timeout` silently disabled
  the watchdog; **B4** wall-clock grace deadline; **P1a** signalling the helper
  orphaned its isolated child; **P1b** `--timeout` ignored by the OpenCode/glm
  route (then, R3) the timed-out OpenCode capture failed closed without persisting
  a `timed_out` result. Fixes: unconditional post-grace group SIGKILL; out-of-band
  timeout marker; `exit 64` on empty `--timeout`; `time.monotonic()`; HUP/INT/TERM
  child-group reaping; deadline wired into the capture supervisor; truthful
  timed_out result persisted before failing closed.
- Documented limitation (not a blocker): a `setsid`-escaped descendant cannot be
  reached by `os.killpg`; the marker-based `timed_out` stays truthful. Noted for a
  future hardening slice.

## Impacts

- Backlog register row #122: `in_progress` → `merged` (this session).
- Issue #122 remains **OPEN**; closure is a maintainer decision (deferred). No
  tag/release.
- Scope held to the tactical half: RP-3 timeout-state semantics, `run_event_log`,
  the AGY `--print-timeout` classification, and #123 wall-clock telemetry were not
  touched.
- Move 6 remains unauthorized; full Move-4 reconciliation occurs at Move-4
  completion (after `i95-artifacts` and the #125 ruling reach terminal
  dispositions).

## Testing

Local `bash scripts/verify-all.sh`: **PASSED** at the merged head (skips:
`verify-shellcheck.sh` — shellcheck unavailable; `model-routing-neuralwatt-opencode-live-probe.py`
— opt-in live probe). Focused: `examples/dispatch-timeout-fixture.sh` cases A–G
PASS; `process_timeout.py` unit checks (helper-signal reaping; monotonic grace;
natural-124 not flagged); affected no-`--timeout` passthrough fixtures
byte-compatible. `git diff --check origin/main...HEAD` clean.
