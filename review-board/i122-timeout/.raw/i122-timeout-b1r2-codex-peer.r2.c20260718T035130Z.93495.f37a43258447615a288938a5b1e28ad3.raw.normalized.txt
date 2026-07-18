---
id: i122-timeout-B.1-codex-peer-r2
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 2)

The frozen target commit `e1a458569d95c5750bae556de0e9a8953a2155b8` was reviewed and executed in an isolated checkout.

## Round-1 blocker verification

- B1 is fixed. The SIGTERM-ignoring-descendant reproduction passed: the descendant did not survive, `timed_out` was true, `process-timeout` remained in stderr, and the attempted `CLOBBER` write was absent. The unconditional group SIGKILL is at `scripts/_lib/process_timeout.py:82`, followed by leader reaping and diagnostic append.

- B2 is fixed. A provider that natively exited 124 under a 30-second timeout produced exit code 124 without a `.timedout` marker and without a `timed_out` result field. Marker-derived state is read at `scripts/dispatch-family-review.sh:3313` and emitted at `scripts/dispatch-family-review.sh:5362`.

- B3 is fixed. Both trailing `--timeout` and `--timeout ''` exited 64, produced the duration diagnostic, and did not execute the provider body. The supplied-versus-omitted distinction is enforced at `scripts/dispatch-family-review.sh:1409`.

## Fresh blocker

- Blocker B4 — The post-SIGTERM grace is not reliably bounded because `scripts/_lib/process_timeout.py:78` uses adjustable wall time rather than a monotonic clock. A controlled direct run supplied a 100-second backward clock step during a two-second grace; `terminate_group` polled the still-running leader 102 times before reaching SIGKILL. A real backward clock adjustment can therefore prolong a SIGTERM-ignoring process group beyond the promised bounded grace, delaying both reaping and the durable diagnostic. Use `time.monotonic()` for the deadline and loop comparison.

## Other confirmations

The no-timeout branches preserve the prior cwd, stdin, stdout, stderr, and argv behavior for codex, Gemini through AGY, claude, and gpt. Timeout result fields remain additive and absent when the flag is omitted. The target diff leaves RP-3 semantics, run-event state, AGY `--print-timeout` failure classification, and issue #123 telemetry unchanged.

`examples/dispatch-timeout-fixture.sh` passed all cases. `bash scripts/verify-all.sh` passed, with only its reported shellcheck and opt-in live-probe skips.

```
Request changes
