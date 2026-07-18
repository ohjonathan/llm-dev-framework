---
id: i122-timeout-B.1-codex-peer-r3
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 3)

One blocker remains.

The OpenCode/GLM `--timeout` path is bounded, but it does not report `timed_out` in a dispatch result. I reproduced this through the full dispatcher with a fake OpenCode command whose version probe completed and whose provider run wedged. With a one-second timeout, the wrapper exited promptly with code 1 and the capture-stability diagnostic, but created no dispatch-result file.

The deadline is detected and `dispatch_timed_out` is set in `scripts/dispatch-family-review.sh` around lines 2640–2646. However, the timed-out capture is then classified as unstable, and `opencode_fail_closed_if_unstable` exits before result serialization. Consequently, the requested truthful `timed_out` field cannot be persisted. Fixture case F invokes `opencode_capture.py` directly, so it does not exercise this failing wrapper path.

B1, B2, B3, B4, and P1a passed the timeout fixture and inspection. The direct-family no-timeout branches preserve their prior command arguments and stream redirections, timeout result fields are conditional additions, and the named frozen semantic areas were not changed.

## Verdict

Request changes
