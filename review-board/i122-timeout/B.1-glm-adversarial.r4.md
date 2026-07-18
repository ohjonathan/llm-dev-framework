---
id: i122-timeout-B.1-glm-adversarial-r4
deliverable_id: i122-timeout
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 GLM Adversarial Review (exceptional re-review)

Re-attacked the watchdog by in-repo static inspection of `scripts/_lib/process_timeout.py`,
`scripts/_lib/opencode_capture.py`, `scripts/dispatch-family-review.sh`, and
`examples/dispatch-timeout-fixture.sh` at `4561202` (base `70db7bf`). All evidence below is
static-inspection. The mktemp-based fixture cannot run in this sandbox, so its Cases A-G are
treated as documented coverage, not reproduced behavior.

## B1 — group-kill escape

The direct-exec watchdog (`terminate_group` in `process_timeout.py`) resolves `os.getpgid(proc.pid)`
for the child's own session (`start_new_session=True`), sends `os.killpg(pgid, SIGTERM)`, waits a
bounded grace on `proc.poll()`, then issues `os.killpg(pgid, signal.SIGKILL)` **unconditionally** —
not gated on the leader still being alive — so a SIGTERM-ignoring descendant or one that outlived the
leader is still reaped. No residual hole. The OpenCode capture supervisor's fail-closed path
(`run_supervised` else-branch) reclaims the group with TERM and a *conditional* SIGKILL keyed on the
leader being reaped, then relies on the bounded `drain_deadline` escalation loop to TERM+KILL a
surviving group. That escapement is a pre-existing i205 property (documented residual risk for a
detached descendant retaining an XDG path), not a regression introduced by the timeout wiring, and on
a deadline the capture never reaches `capture-stable`, so the wrapper fails closed truthfully rather
than persisting partial capture bytes. Non-blocking.

## B2 — exit-124 vs marker

`run_dispatch_command` keys `dispatch_timed_out=1` on the out-of-band marker file existence
(`[[ -f "$timeout_marker" ]]`), never on `exit_code == 124`. The marker lives at a path the child
never receives a descriptor to, is removed up front, and is written only in the `finally` when
`timed_out` is true. Result serialization emits `timed_out: true` only when `dispatch_timed_out_arg
== "1"`. A provider that natively exits 124 does not set the marker and is not falsely reported as
timed out. Solid.

## B3 — --timeout validation bypass

The arg handler sets `timeout_seen=1` before consuming the value, and the post-parse gate rejects a
supplied-but-empty value (`--timeout ''` or a trailing `--timeout`) with exit 64. The normalization
regex `([0-9]+(?:\.[0-9]+)?)([smh]?)` rejects non-numeric or negative input and any value resolving
to `<= 0`, also exiting 64. Validation runs before any provider execution (and before the version
probe), so a bad flag fails fast. No bypass path found. Solid.

## B4 — monotonic grace

Both watchdogs use `time.monotonic()` for their grace/deadline arithmetic: `terminate_group`'s grace
deadline and `run_supervised`'s capture deadline and drain loop. No `time.time()` wall-clock boundary
remains in either kill path, so an NTP step cannot prolong the grace past its bound. Solid.

## P1a — diagnostic clobber

The human diagnostic is appended to the stderr path only in `finally`, *after* `stderr_fh` (the
child's write handle) is closed and *after* the group has been SIGTERM'd then SIGKILL'd, through a
fresh `"a"` handle. No live group member can race the write. The authoritative signal is the marker,
at a path no child descriptor ever reaches; a surviving/escaped descendant that clobbered stderr
cannot erase the marker. Solid (the "tamper-resistant" label is slightly generous against a hostile
same-UID process that could probe the derived path, but that matches the stated same-UID threat
model and is non-blocking).

## P1b — opencode deadline wiring

`opencode_supervised_capture` appends `--timeout "$dispatch_timeout_seconds"` to the supervisor args
when and only when `--timeout` was supplied, and resets `dispatch_timed_out=0` per attempt. On a
deadline the supervisor appends the diagnostic `"capture pipes did not reach EOF before the
deadline"` (the only diagnostic containing that substring, so the wrapper's substring match is
precise with no false-positive source), `pipes_eof` stays false, `capture-stable` is false, and
`dispatch_timed_out=1` is recorded. The same `--timeout` also bounds the `--version` probe; this is
an arguably-superior design (the flag bounds all execution) but mildly surprising for operators who
expect the probe to be exempt. Non-blocking.

## R3 fix — truthful timed_out row

`opencode_fail_closed_if_unstable` persists a minimal result row (exit 124, `timed_out: true`,
`dispatch_timeout_seconds`) only inside `[[ "${dispatch_timed_out:-0}" == "1" ... ]]`, then still
exits 1. Because `dispatch_timed_out=1` obtains only when the supervisor's deadline diagnostic fired
(which forces `pipes_eof=false`, hence `capture-stable=false`, hence
`opencode_capture_failed=1`), the row is confined to a genuine OpenCode deadline and never to a
non-timeout instability or a clean capture. The `exit 1` halts before the normal serializer, so no
double-write or conflicting row results. No capture-derived bytes are persisted — only the deadline
fact, the honest exit status, and the bounded timeout duration. `capture_id` is assigned (line 1349)
before the probe (line 2755) and before primary/fallback attempts, so the row's provenance keys are
populated. Correct and properly confined.

## Passthrough + scope

With no `--timeout`, `dispatch_timeout_seconds` is empty, so `run_dispatch_command` takes the
byte-for-byte prior redirection (`"$@" >"$stdout_path" 2>"$stderr_path" <"$stdin_arg"`, with the
optional cwd subshell), `dispatch_timed_out` stays 0, and result serialization's `if
dispatch_timeout_seconds_arg:` block is skipped — legacy result shapes stay byte-compatible. RP-3
receipts are untouched: the receipt Python's argv does not receive `dispatch_timeout_seconds` or
`dispatch_timed_out`, so no timeout key leaks into the inventory. `run_event_log` and AGY
classification logic are not perturbed by this change. No scope creep observed.

## Summary of nits (all non-blocking)

The marker is written even when `terminate_group` returns `None` (child exited in the microscopic
race window between `TimeoutExpired` and `getpgid`), so the "only on a deadline kill" comment is
technically imprecise — no kill signal was sent in that window — though the deadline was genuinely
exceeded and the recorded `timed_out` is truthful. The R3 row's tempfile write uses
`tempfile.mkstemp` + `os.replace` rather than the O_NOFOLLOW/O_EXCL discipline of the main result
writer, on a same-trust-level path. The OpenCode capture supervisor's fail-closed SIGKILL is
conditional on the leader being reaped, differing from the unconditional SIGKILL in
`process_timeout.py`, but the bounded drain escalation closes the gap and the documented residual
risk is unchanged. None of these block merge.

## Verdict

Concur
