---
phase: D.2
role: peer
family: glm
deliverable_id: v2-c4-shadoweq
status: completed
---

# C4 Peer Review - D.2 Code

## Findings

Comparator module read in full (865 lines); corpus module read in full (nine fixture rows, one builder per row). The orchestrator-preflight facts were confirmed against the actual code, not assumed.

1. Selected-field subset — confirmed exactly. The four required keys (run_id, sequence, event_type, emitted_at) and the three optional keys (dispatch_id, attempt_id, route_resolution_id) are the only admitted projection keys. A non-selected key is rejected; a null optional is rejected; absent optionals are omitted by the side-neutral project helper and never serialized as null.

2. Canonical projection equality — confirmed. Both sides are normalized to the same object shape; the array is ordered by (run_id, sequence), then serialized with sort_keys, compact separators, no ASCII escaping, UTF-8 bytes. `equal` is byte-equality of the two preimages; `passed` additionally requires no blocker fired (blocker overrides a bare equal=True).

3. Section 4.5 non-vacuity, the load-bearing check — confirmed both ways:

   a. Independent goldens. Each matching fixture's reconstruction side is a hand-typed literal list authored directly in the projection vocabulary: it emits `emitted_at` (never the source key `occurred_at`), and stamps sequence and run_id by hand. The corpus comment explicitly disclaims any shared events-to-projection transform. The store-seed events carry only `occurred_at` and are replayed through the gated writer; the golden is retyped against the expected projection, so a real projection bug (dropped field, renamed key, off-by-one sequence, mangled timestamp) diverges from the golden and blocks. Same-source and before-equals-after controls are explicitly flagged as non-discharging by two checks: a same-source echo and a before-equals-after identical-input loop both trivially pass, but are rejected because the comparator demonstrably CAN fail over the same shadow (a one-field mutation blocks).

   b. Known-divergent pair fails. The live negative-control row differs from the store's true projection in exactly one selected field — the route-resolution id on the route-resolved event — with every other field held harmless. The pairwise field comparator produces a selected-field-mismatch blocker naming that field, and the blocker set makes `passed` false. The suite asserts the sole blocker names that field, confirming the block is attributable to exactly that mutation, not a blanket fail. Two further anchors cover the attempt-id field and sequence, each blocking and naming its differing field.

4. Optional-presence rule — confirmed. Present-on-one-side-only yields an optional-presence-mismatch blocker naming the absent optional. A hypothetical shadow-side drop of the route-resolution id on an otherwise-passing fixture is shown to block (closing the silent-drop coverage hole) and to name that optional.

5. Section 4.2 recovery disposition produced by the harness — confirmed. The recovery class is out of the projection; the comparator itself maps terminal-unrecoverable to a blocker (attribute field recovery_class) and derives the partial flag from recoverable-open / interrupted-attempt classes. A byte-equal terminal-unrecoverable store is blocked despite equal bytes; a partial store reports partial=True and is fail-safe against a caller passing partial=False (the recovery-derived partial overrides). Omitting recovery_states (None), an empty map over real runs, or a map missing a compared run raises (fail-closed); an empty map is accepted only for a comparison that names no runs.

6. Section 4.4 read-only report wall — confirmed. The report object carries only: label, equal, divergences, partial, recovery_states, scheduling_authority, notes. There is no evidence, trust-tier, receipt, or C5-approval field on the assembled dict or the markdown render. The scheduling-authority statement is fixed non-claiming text: reconstruction remains authoritative until C4 passes Board E AND a separate C5 is approved; the report explicitly disclaims being a C5 approval. The comparator imports the recovery classifier read-only; it never appends an event, mutates route_resolutions, writes a receipt, or raises any trust tier. A wall check asserts the store's shadow projection, the run_event_log, and the reconstruction input are byte-identical before and after a comparison.

7. No frozen module touched — confirmed. The comparator is a fresh library module that imports the store and the recovery classifier read-only and produces no write path; the corpus seeds stores via the gated public writer and projects read-only. No trustworthy-store, recovery, schema, or trust-contract file is written or mutated by the comparator or the corpus. No concern touching a frozen module surfaced (any such concern would be a STOP/escalate, not a patch request, and none arose).

## Verdict

Approve
