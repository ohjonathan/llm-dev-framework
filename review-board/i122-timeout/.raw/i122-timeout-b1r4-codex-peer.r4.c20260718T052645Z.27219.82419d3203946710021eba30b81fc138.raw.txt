---
id: i122-timeout-B.1-codex-peer-r4
deliverable_id: i122-timeout
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (exceptional re-review)

The Round-3 blocker is resolved. Case G on the exact target persisted a failed result with `timed_out: true`, `exit_code: 124`, and `dispatch_timeout_seconds: 1.0`; the wrapper exited 1.

Cases A–F also passed, confirming B1–B4 and P1b. Direct HUP, INT, and TERM probes reaped each helper child group without false timeout markers. The no-`--timeout` path remained byte-identical to the prior cwd/stdin/stdout/stderr behavior, and the post-fix diff did not alter those branches or the named frozen semantic surfaces.

## Verdict

Approve
