---
phase: B.1
role: peer
family: codex
deliverable_id: wave-1-dispatch-controls
status: completed
---

# B.1 Peer Review — wave-1-dispatch-controls (#228, #246)

P1 — The circuit-breaker budget is neither on the provider dispatch path nor durable across its declared tuple boundary (`scripts/verify-circuit-breaker.sh:264-268`, `scripts/dispatch-family-review.sh:3876-3879`). `rg -n 'verify-circuit-breaker|CB-STATE|circuit_breaker' scripts/dispatch-family-review.sh` returns no integration, while the wrapper invokes the provider at line 3878. Thus an exhausted manifest does not prevent that call. Independently, I ran the production verifier on five unresolved rounds whose semantically identical blocker was renamed and assigned successively to phases B.1, B.2, D.2, D.5, and E.1. It returned 0 and printed `next dispatch permitted` for every one-round tuple because `phase` is part of the counter key. Repeating or extending the phase sequence repeats the reset. This does not deliver the claimed pre-spend, treadmill-wide bound.

P1 — The human override is renewable, forgeable, and effectively unbounded (`scripts/verify-circuit-breaker.sh:134-168`). Attribution is only a non-empty free-form string, `grants_additional_cycles` has no upper bound, and the verifier never persists consumption. I supplied `authorized_by: I-am-not-an-operator`, `grants_additional_cycles: 1000000`, and `consumed: false` against three unresolved rounds. Two consecutive production-verifier executions both returned 0 and both granted the full 1,000,000-cycle extension. Changing a previously consumed mapping back to `false`, copying it to another manifest/phase, or simply rerunning an unconsumed mapping renews it. The bundled consumed fixture proves only that the verifier trusts an already-correct boolean; it does not prove one-time consumption or authentic attribution.

P1 — The concurrency “proof” trusts the same self-declared timestamps it is meant to verify (`scripts/verify-dispatch-wave.sh:227-239`, `scripts/verify-dispatch-wave.sh:270-315`). I created a ledger for two seats described as actually sequential, assigned both arbitrary future intervals with an overlap, and ran `bash scripts/verify-dispatch-wave.sh --ledger <ledger>`. It returned 0 with `CONCURRENT proven`. Receipt reconciliation does not repair this because it only compares the ledger timestamps with equally writable receipt timestamps (`scripts/verify-dispatch-wave.sh:341-390`). There is no parent process evidence, monotonic-clock capture, signature, or independently controlled append operation, so a sequential wave can still assert overlap it never had.

P2 — Auto batch IDs distinguish ordinary separate wrapper processes, but not the four operational states by construction (`scripts/dispatch-family-review.sh:283-294`, `scripts/dispatch-family-review.sh:6109-6118`). The official fixture confirmed two sequential invocations receive different PID/random/time nonces and that a shared environment override forces a collision. Genuine siblings share an ID only if an external parent supplies one; retry and legacy semantics exist only as later ledger labels. Consequently the implementation prevents the old accidental collision in the normal case, but it does not itself construct or authenticate a wave.

P2 — Item 6 is a real design failure under mandatory per-seat worktree isolation. Adopter-root discovery stops at each worktree's `.git` marker (`scripts/_lib/adopter_root.py:141-147`); artifact and result paths are then realpath-confined to that root (`scripts/dispatch-family-review.sh:1310-1324`, `scripts/dispatch-family-review.sh:2280-2297`). This lane adds a verifier and per-invocation nonce, but no parent-owned dispatcher or cross-worktree ledger transport. A ledger/result owned by one seat is outside every sibling seat's adopter boundary, while each result must remain under its local artifact root. Therefore the claimed parent-owned operation is deliverable only in a shared worktree (or through an unimplemented trusted external coordinator/import protocol), not in the required isolated-seat configuration.

Both targeted fixtures passed unchanged. Mutation testing was non-vacuous: disabling the cycle-budget or consumed-override branches made the circuit fixture fail; disabling overlap, collision, seat, parent-window, or both receipt-membership branches made the corresponding dispatch assertions fail. These load-bearing fixture checks do not mitigate the trust and integration gaps above. This is advisory/provider-limited evidence only; certification remains held.

## Verdict
Request changes
