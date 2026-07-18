---
id: log_20260717_i122-timeout-implementation
type: log
status: complete
event_type: feature
source: claude
branch: claude/i122-timeout
created: 2026-07-17
---

# i122-timeout-implementation

## Context

Move 4 ("isolated salvage"), row 2 — `i122-timeout` (#122). Started from fresh
`origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d` (PR #234 merge
`c68bcc41f053df3352a37173bc5de1ebb9a25d88` confirmed an ancestor) in a dedicated
worktree on branch `claude/i122-timeout`. The preserved parts bin
`wip/preserve-v2i95-v2i125-move6@414d85dc` was reference-only (never merged,
rebased, or cherry-picked); the change was re-derived minimally against current
`origin/main`.

Issue #122 records a real incident: a `codex exec` child wedged on a model/network
call and the orchestrator passively waited ~6 hours on a completion notification
that could not fire. There was no wrapper timeout, and macOS has no GNU
`timeout(1)`, so nothing bounded the wait.

## Goal

Implement **only** the tactical dispatch-watchdog half of #122 (proposal item 2):
a first-class, wrapper-owned `--timeout` for `scripts/dispatch-family-review.sh`
that process-group-kills a wedged provider CLI on the deadline, as a framework
primitive that does not rely on a missing `timeout(1)`. Deliver to a draft PR and
prepare Board C; do not merge, close #122, or claim certification.

## Decision

Delivered as **draft PR #235** at head
`48490376794277346f0b8731122e8a733c37ef64`. Not merged; not certified; #122
remains OPEN. External Board-C transmission is gated on separate maintainer
authorization.

## Rationale

macOS ships no GNU `timeout(1)`, so the bound is implemented in-framework via a
`Popen` + `os.killpg` primitive. The exec sites were consolidated behind a shared
helper so the watchdog is a no-op passthrough when `--timeout` is absent,
preserving existing dispatch behavior byte-for-byte.

## Key Decisions

- **New primitive `scripts/_lib/process_timeout.py`:** launches the command in its
  own session (`start_new_session=True`); on the deadline it SIGTERMs the whole
  process group, waits a bounded 2 s grace, then SIGKILLs any survivor; returns
  the conventional timeout status **124**. The timeout diagnostic is appended to
  the captured stderr through a fresh handle **after** the group is reaped, so a
  signalled child cannot clobber it. Pure POSIX (macOS + Linux), no `timeout(1)`.
- **`--timeout` is wrapper-owned and family-general** via a shared
  `run_dispatch_command <cwd> <stdin> <stdout> <stderr> -- cmd...` helper covering
  the **direct-exec families (codex, gemini, claude, gpt)** — the paths that
  previously had no deadline (the codex-wedge gap). The OpenCode/glm path keeps its
  own process-group supervisor (`opencode_supervised_capture`); threading a
  deadline into it would be process-management redesign, which is out of scope.
- **Duration validation** (`s`/`m`/`h` suffix or bare seconds) runs before any
  provider execution; invalid input fails fast with `exit 64`.
- **Truthful reporting:** the dispatch-result row records `exit_code: 124`,
  `timed_out: true`, and `dispatch_timeout_seconds`, emitted **only** when
  `--timeout` is set, so legacy result shapes stay byte-compatible. This is the
  dispatch-result artifact, not `run_event_log`.
- **Scope discipline:** did **not** reopen or redesign RP-3 `estimated_duration`/
  timeout-state semantics (already shipped), orchestrator self-monitoring,
  `run_event_log`, AGY `--print-timeout`/`is_agy_timeout` classification, or the
  separate **#123** wall-clock telemetry (`duration_seconds` deliberately not
  emitted). Family/provider/trust-tier/evidence-class/board composition unchanged.

## Impacts

- Backlog register row #122: `pending` → `in_progress` (this session). Draft PR
  #235 open; not merged, not certified; **#122 remains OPEN**.
- Two fixtures affected by the exec refactor were updated to preserve their
  invariants (not weakened): `v1_7_1-gemini-workspace-fixture.py` now pins
  Gemini's adopter-root cwd anchoring via `run_dispatch_command "$repo_root"`
  (others use an empty cwd); `i92-stdin-detachment-fixture.sh` PART B recognizes
  `run_dispatch_command` as a stdin-safe wrapper, keeping the #92 invariant.
- Pre-existing, out of scope: `examples/i92-stdin-detachment-fixture.sh` is
  unregistered (not run by `verify-all`) and already fails on `origin/main` on two
  `opencode_supervised_capture` PART-B lines; this change leaves that pre-existing
  status unchanged and adds no new #92-guard failures.
- Move 6 remains unauthorized; #234/#121 bookkeeping (issue #121 still OPEN,
  closure maintainer-deferred) is unaffected.

## Testing

Local `bash scripts/verify-all.sh`: **PASSED** (environment skips only:
`verify-shellcheck.sh` — shellcheck unavailable; `model-routing-neuralwatt-opencode-live-probe.py`
— opt-in live probe — the same accepted skips as PR #234). Focused gates:
`python3 -m py_compile scripts/_lib/process_timeout.py` OK; `bash -n` clean on the
changed shell files; `examples/dispatch-timeout-fixture.sh` PASS (process-group
kill with no orphaned grandchild, `exit_code 124` + `timed_out` +
`dispatch_timeout_seconds == 1.0`, surviving `process-timeout` diagnostic);
affected no-`--timeout` passthrough fixtures byte-compatible
(`f36-wrapper-integration`, `redispatch-evidence-repair`, `m5-fallback-chain`,
`gpt-codex-code-mode-host`, `gemini-wrapper-maintenance`,
`model-routing-claude-code-router`, `r27-version-signature`) all PASS;
`v1_7_1-gemini-workspace-fixture.py` PASS after its update. `git diff --check`
clean.
