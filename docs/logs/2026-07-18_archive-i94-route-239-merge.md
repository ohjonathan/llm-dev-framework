---
id: log_20260718_archive-i94-route-239-merge
type: log
status: complete
event_type: chore
source: claude
branch: main
created: '2026-07-18'
---

# archive-i94-route-239-merge

## Summary

Move 6 slice 1 of 7, **`i94-route`**, merged to `main` on **2026-07-18** via squash
commit `662b7566` (base `1186e116`, PR **#239**). This is the **route-state carryover**
half of #94 — the W0-L4 optional, content-addressed `route_resolution_sha256` binding
carried from dispatch intent → dispatch result → lifecycle receipt, with a read-only
verifier resolution check. The Wave-2 template-only half (PR #146 `0c40e0c0`) was **not**
reopened. This log is the Ontos session-log half of the standard merge archival; it records
the merge and the post-merge governance state.

Merged by **explicit maintainer authority with certification HELD**: Board-C strict-P3 was
**not** achieved (0 rounds consumed) because the mandatory pre-board feasibility gate found
the Gemini/AGY certifying seat infeasible on the review host (`agy 1.0.8` < required
`1.1.1+`; direct Gemini retired; no legal substitution), so a 3-family board could not be
assembled. No family/provider/tier/board was substituted and no advisory evidence was
upgraded (evidence: `review-board/i94-route/B.1-feasibility-halt.md`). The slice therefore
landed as **implementation-verified, certification-held** — no route/capability score was
treated as certification evidence.

## Changes Made

PR #239 landed (squash `662b7566`):

- `scripts/dispatch-family-review.sh` — presence-aware intake + fail-closed shape validation
  of `route_resolution_sha256` **before** provider invocation (present-but-falsey rejected;
  absent = legacy); verbatim propagation into the main result writer, the timeout/failure
  writer, and the receipt writer (`sha256:` prefix preserved).
- `scripts/verify-family-dispatch.sh` — explicit-key-presence intent/result/receipt
  consistency + complete-propagation enforcement; a genuinely read-only W0-L4 resolution
  warning via an optional `--run-state-store` using a stdlib `sqlite3` **immutable**
  (`immutable=1`) `SELECT` (no `RunStateStore`), creating no `-wal`/`-shm`/`-journal`
  sidecar even for a WAL store, with a `-wal`/`-shm`/`-journal` pre-existing-sidecar guard
  checked beside both the lexical and symlink-resolved paths (stale-read bypasses closed).
- `scripts/verify-all.sh` — registers the new fixture.
- `examples/i94-route-fixture.sh` — deterministic, provider-free fixture: **45 assertions
  across [P1]–[P19]**, including a verifier-caught (non-vacuous) mutation test and
  read-only store proofs under DELETE-journal, WAL, hot `-journal`, and symlink cases.
- `manifests/i94-route.yaml` (slice manifest incl. sibling-object hardening register +
  Phase-C refinement), `docs/specs/i94-route-spec.md`, `docs/trackers/i94-route.md`,
  `docs/logs/2026-07-18_i94-route.md`, `review-board/i94-route/`, and tracker reconciliation
  in `docs/trackers/post-v2.0.1-sequencing-roadmap.md` + `docs/v2/trackers/implementation.md`.

Landed after three maintainer-review correction rounds (presence-aware validation; complete
propagation + verifier-caught mutation; genuinely read-only store, incl. WAL/`-journal`/
symlink stale-read guards). Aggregate `scripts/verify-all.sh` PASSED on a clean run.

## Status / next

- `main` at squash `662b7566`; local `main` fast-forwarded; PR #239 **MERGED**, remote
  branch `claude/i94-route` deleted, worktree `../wt-i94-route` removed.
- **#94 is CLOSED as completed** (2026-07-18, under explicit maintainer authority via the docs
  closeout). History: on merge #94 was briefly auto-closed by a GitHub closing-keyword
  false-positive (the PR body's "do not close #94" caveat matched the `close #94` substring;
  GitHub ignores negation), reopened immediately, then — once the maintainer authorized closure
  (superseding the earlier temporary hold) — closed as completed. Closeout comment:
  <https://github.com/ohjonathan/llm-dev-framework/issues/94#issuecomment-5014004248>. See
  [`2026-07-18_i94-route-94-closeout.md`](2026-07-18_i94-route-94-closeout.md).
- Board-C **held at 0 rounds** (not certified). Re-running the board requires AGY ≥1.1.1
  (and/or a wired OpenCode attested GLM route) on the review host.
- **No later Move-6 slice (`eh9-eh12` onward) has begun.** Frozen W0-L4 schemas/templates,
  Wave-2 #94 artifacts, and the frozen run-state `_lib` were untouched; no historical
  receipt/review evidence edited; legacy `run_id` never equated with v2 run-state identity.
