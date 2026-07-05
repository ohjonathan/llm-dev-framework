---
phase: D.2
role: peer
family: glm
deliverable_id: v2-c4-shadoweq
status: completed
---

# C4 Peer Review - D.2 Code

## Findings

### 1. Comparator matches frozen S5 §4.1 reading
The selected field subset in the comparator module is exactly the four required (`run_id`, `sequence`, `event_type`, `emitted_at`) plus three optional (`dispatch_id`, `attempt_id`, `route_resolution_id`). Absent optionals are omitted by the projection helper, never null-serialized; the normalizer raises the module's error class on a null optional and on a leaked source key (`occurred_at`). Canonical bytes use `sort_keys=True`, compact separators, `ensure_ascii=False` (the JCS / RFC-8785 idiom), over an array pre-sorted by a typed `(run_id, sequence)` tuple (not a delimiter-joined string — §4.1 injectivity intact). The pairwise optional rule "present on one side only blocks, present on both must agree" is enforced in the event-pair comparator for every optional.

### 2. §4.5 non-vacuity (load-bearing) — independent goldens + provable fail
**Independent authorship.** Each of the nine `reconstruction_input` lists is a hand-typed literal in the projection vocabulary: it emits `emitted_at` (never `occurred_at`), carries optionals only where they should appear, and is NOT produced by any shared events-to-projection transform. The clean-terminal golden includes `route_resolution_id` on the route-resolved event at seq 2, so a silent drop in `shadow_projection` would block that passing fixture. The terminal-unrecoverable golden is hand-typed to match the corrupt projection byte-for-byte, so the block is attributable to the recovery class, not a field mismatch.

**Known-divergent pair provably fails.** The dedicated fixture differs from the store's true projection in exactly one selected field — `route_resolution_id` on the route-resolved event is `rr-DIVERGENT` instead of `rr0`; every other field held harmless. The vacuity test asserts `report.passed is False`, `names_field(route_resolution_id) is True`, and the sole blocker set is exactly `{route_resolution_id}`. The comparator provably fails the known-divergent pair and names the field.

**Non-discharging controls rejected.** The same-source control derives both sides from the shadow via `normalize_shadow`, observes the trivial pass, then injects a one-field mutation and asserts the comparator blocks it — so the same-source pass is rejected as non-discharging (it would only discharge if the comparator could never fail). The before-equals-after control compares a projection to itself, then mutates `emitted_at` on one event and asserts the comparator blocks — rejecting the no-op as non-discharging. An anchor pair (two hand-built single-event projections differing in `attempt_id`) is also shown to block and name `attempt_id`.

### 3. §4.4 read-only report wall
`ComparisonReport` slots are `(label, equal, divergences, partial, recovery_states, scheduling_authority, notes)` — deliberately no `evidence_trust_tier`, no `receipt`, no `trust`, no `c5_approved` surface. `as_dict()` and `to_markdown()` emit only those surfaces. The fixed authority statement names reconstruction as scheduling-authoritative and conditions its flip on BOTH a C4 pass AND a separate C5 approval, explicitly disclaiming being a C5 approval — a precondition check only. The wall test asserts the store's shadow projection and event log are byte-unchanged after the comparison runs (read-only over both sources). A forbidden-token scan over every fixture's report confirms no evidence/trust/C5 word appears in the serialized surface.

### 4. Fail-closed guards and recovery-class disposition
- `compare_projections` raises on `recovery_states=None` (a forgetful caller cannot pass a corrupt/partial store). An explicit empty mapping is permitted.
- `recovery_class_blocker` returns a blocker if and only if the class is terminal-unrecoverable or unrecognized; the three clean/recoverable classes do not fire it. The harness-derived blocker therefore discriminates, and a byte-equal terminal-unrecoverable store is forced to `passed=False` via a `recovery_class` blocker (never a recorded-delta).
- `partial` is derived from the recovery class: an explicit `partial=False` cannot mask a recovery-derived partial store as complete (fail-safe against an under-claiming caller).
- A duplicate ordering slot is caught and turned into a `duplicate-ordering-slot` BLOCKER report (not a traceback). Any unclassified byte divergence with no selected-field blocker fails closed to a blocker.

### 5. Frozen modules untouched (no STOP/escalate trigger)
`git diff --stat` between the harness commit and HEAD over the store, recovery, and schema modules plus the manifest schema returned EMPTY. The harness commit changed only five C4 files: the comparator library, the corpus module, the README, the test suite, and the verify script. Post-harness commits only touch review-board scaffolding (manifest, intents, prompts, receipts) — no engine file, no schema, no frozen C4 module. The working-tree modifications are limited to `.prompts/` and the receipts YAML under review-board.

### 6. Credential-free verify exit 0
Ran the credential-free verify entry: `RESULT: PASS (all checks green)`, exit 0, with a pure-python run over local fixtures (no provider shell). The orchestrator-preflight fact is reproduced here against the actual code.

## Verdict

Approve
