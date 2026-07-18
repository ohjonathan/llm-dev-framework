---
id: i122-timeout-B.1-codex-peer-r1
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 1)

The frozen range `70db7bfc60df292c8dabdcc7e5b6d59604ceb25d..c4e07790280dc2ea4e543e5b6b9e3b128c0ff337` was inspected directly. The tracked review surface matched the target commit.

## Blocker-grade findings

- Blocker B1 — The watchdog does not reliably kill the whole process group, and its diagnostic can be clobbered. At `scripts/_lib/process_timeout.py:67`, `terminate_group` returns as soon as the group leader exits after SIGTERM, so it never reaches the SIGKILL at `scripts/_lib/process_timeout.py:71` even if other group members remain. The append at `scripts/_lib/process_timeout.py:110` is not durable because surviving descendants retain the original stderr descriptor. A direct reproduction spawned a same-group descendant that ignored SIGTERM: the runner returned 124, the descendant marker appeared, and its later 512-byte stderr write completely removed the `process-timeout` diagnostic. The fixture at `examples/dispatch-timeout-fixture.sh:114` tests only a TERM-sensitive grandchild and therefore misses this failure. A descendant can additionally escape a process-group kill by creating a new session, so capture finalization must also prevent escaped inherited descriptors from mutating the final diagnostic.

- Blocker B2 — Reporting confuses a provider’s native exit 124 with a watchdog timeout. `scripts/_lib/process_timeout.py:94` returns the child’s unmodified exit status, while `scripts/dispatch-family-review.sh:5329` sets `timed_out: true` solely when that status equals 124. A direct run of `/bin/sh -c 'exit 124'` under a five-second watchdog completed immediately and produced no timeout diagnostic, yet returned 124; the result builder would falsely report it as timed out. The runner needs an out-of-band timeout signal or structured result rather than exit-code inference.

- Blocker B3 — A trailing `--timeout` without a duration silently disables the watchdog. The parser assigns an empty value at `scripts/dispatch-family-review.sh:309`, and validation is skipped because `scripts/dispatch-family-review.sh:1396` treats that empty value as if the option were omitted. This must exit 64 rather than allowing an unexpectedly unbounded provider execution.

## Confirmed behavior

- Non-empty malformed durations are normalized or rejected before CLI resolution and provider probes.
- The four direct-exec families route through `run_dispatch_command`; their prior cwd and stdin behavior is preserved in the no-timeout branch. OpenCode remains on its existing supervisor.
- Timeout result fields are additive and absent when no timeout value is supplied.
- The diff does not change RP-3 duration semantics, run-event schemas or transitions, AGY timeout classification, or issue #123 wall-clock telemetry.
- `examples/dispatch-timeout-fixture.sh` passed.
- `bash scripts/verify-all.sh` passed, with the expected shellcheck and opt-in NeuralWatt live-probe skips.

The passing fixture does not discharge B1 because its grandchild accepts SIGTERM, nor B2 because it never exercises a naturally returned exit 124.

```
Request changes
