---
id: i122-timeout-B.1-glm-adversarial-r3
deliverable_id: i122-timeout
phase: B.1
role: adversarial
family: glm
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 GLM Adversarial Review (Round 3)

Inspected statically only at the target commit `2ac53441`. I did not execute the `mktemp`-based fixtures — they would fail as `local-cli-error` under this in-repo-only sandbox — so every claim below is `static-inspection` of `scripts/_lib/process_timeout.py`, the `run_dispatch_command` and `opencode_supervised_capture` paths in `scripts/dispatch-family-review.sh`, `scripts/_lib/opencode_capture.py`, and `examples/dispatch-timeout-fixture.sh`, cross-checked with `git diff` against the PR base `70db7bfc`.

Process-group kill (B1). `terminate_group` sends SIGTERM, waits a bounded grace via a monotonic loop, then sends SIGKILL unconditionally after the grace — not only when the leader is still alive — so a SIGTERM-ignoring descendant that outlived the leader within the group is still reaped (process_timeout.py:63-79). The diagnostic is appended only in the `finally` block after the group is killed and the leader reaped, through a fresh handle (process_timeout.py:117-129). A grandchild that escapes the group via its own `setsid` is not reached by `os.killpg`, but this is inherent to process-group killing and is honestly scoped in the board log (docs/logs/2026-07-17_i122-timeout-board-c-b1.md:93-97) and the module docstring ("surviving/escaped descendant may clobber it", process_timeout.py:18). The authoritative `timed_out` signal is the marker file at a path the child never receives a descriptor to, so even an escaped descendant cannot corrupt it; only the best-effort stderr diagnostic could be clobbered, which is documented. No residual hole substantiated.

Timeout signal (B2). `timed_out` keys on the marker file, written only on a genuine `subprocess.TimeoutExpired`, never on exit code 124 (process_timeout.py:101-104). Stale markers are double-cleared — the helper unlinks at start (process_timeout.py:112-116) and the wrapper `rm -f`s before invoke (dispatch-family-review.sh:3317) — so a prior run's marker cannot be read as this run's timeout. The marker path `${stderr_path}.timedout` is derived consistently and is always supplied on the watchdog path, so there is no empty-marker fallback that could misreport. Natural exit 124 does not create the marker and is not falsely flagged (fixture Case C substantiates the design). No false-positive or false-negative path substantiated in normal operation.

Validation (B3). A trailing or empty `--timeout` is rejected with exit 64 via the `timeout_seen` flag plus an empty-check before any provider execution (dispatch-family-review.sh:1409-1412). The duration regex `([0-9]+(?:\.[0-9]+)?)([smh]?)` requires digits, rejects signs, exponents, and bare words, and a `<= 0` guard rejects zero (dispatch-family-review.sh:1419-1427); `inf` and `nan` cannot match. No `--timeout` value bypasses into unbounded execution — the only unbounded path is omitting the flag, which preserves prior behavior by design.

Monotonic grace (B4). The grace deadline and the loop both use `time.monotonic()` (process_timeout.py:74-76). The main deadline uses `subprocess.wait(timeout=...)`, which Python implements monotonically. The OpenCode supervisor's deadline and drain loop also use `time.monotonic()` (opencode_capture.py:585, 592, 648, 650, 654). No wall-clock path remains in either route.

Helper signals (P1a). HUP/INT/TERM handlers are installed before the child is spawned and invoke `terminate_group` — TERM, bounded grace, unconditional KILL — plus `proc.wait`, then exit 128+signum (process_timeout.py:90-108, 134-136). The handler is idempotent: if the child is already gone, `os.getpgid` raises `ProcessLookupError` and the helper exits without a double-kill. The child runs in its own session, so a signal to the helper is not inherited by the child, which is why the explicit reap is required and correct; fixture Case E substantiates it. No orphan path substantiated.

OpenCode deadline (P1b). The requested `--timeout` is wired into the supervisor argv only when `dispatch_timeout_seconds` is set, and the supervisor applies it as a monotonic deadline instead of its 3600s default (dispatch-family-review.sh:2614-2616; opencode_capture.py:585). `timed_out` is set only when the supervisor's diagnostics contain "before the deadline", which is the sole diagnostic appended on a genuine deadline (dispatch-family-review.sh:2644-2647; opencode_capture.py:596), so a generic capture failure or a latched signal is not misreported as a timeout. The status file is tamper-resistant because the child is spawned with `stdout=w_out, stderr=w_err, close_fds=True` and never holds a descriptor to the supervisor's status output.

Passthrough and scope. With no `--timeout`, `run_dispatch_command` reduces to the prior redirection for all four direct-exec families — codex, gemini via AGY, claude, gpt — byte-identically (the redirection position moves, but bash applies redirections position-independently; stdin, stdout, stderr, and the `(cd ... && ...)` subshell for gemini are unchanged), verified by `git diff` against the PR base. The GLM/Qwen path is unchanged and still routes through `opencode_supervised_capture` (dispatch-family-review.sh:3489). The result writer emits `dispatch_timeout_seconds` and `timed_out` only when the timeout was set, so legacy result shapes without `--timeout` stay byte-compatible. No perturbation of RP-3 semantics, run_event_log, the AGY credential-class logic, the model_restrictions snapshot, the failure-class enum, the receipt append, or the shape gate was substantiated — the dispatch changes are confined to arg parsing, validation, watchdog routing, the OpenCode timeout wiring, and the two conditional result keys.

Nits (non-blocking, recorded for a future hardening slice). First, the OpenCode route's `timed_out` detection substring-matches the literal "before the deadline" against the supervisor's diagnostics, coupling dispatch-family-review.sh:2645 to opencode_capture.py:596 by an implicit string contract; a future rewording of that diagnostic would silently turn a genuine OpenCode timeout into a false negative, so a structured status field would be more robust than a substring probe. Second, the process_timeout.py docstring's "reaping any descendant" phrasing could be over-read as covering a `setsid`-escaping grandchild, although line 18 and the board log do scope the limitation honestly.

## Verdict

Approve with nits
