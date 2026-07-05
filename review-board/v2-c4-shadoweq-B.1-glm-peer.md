---
phase: B.1
role: peer
family: glm
deliverable_id: v2-c4-shadoweq
status: completed
---

# C4 Peer Review - B.1 Design

## Findings

**Section 4.1 (equality decision).** The comparator module implements field-equal over a canonical projection. The canonical-bytes function sorts each side's array by `(run_id, sequence)` then serializes via JCS (sorted keys, compact separators, no BOM, no trailing newline); equality holds iff the two byte strings are identical. The required-fields tuple is exactly run_id, sequence, event_type, emitted_at; the optional triple is dispatch_id, attempt_id, route_resolution_id. Absent optionals are omitted, never null-serialized: the shape validator raises on a null optional. The optional-presence rule (present on either side must be present with the same value on both) is enforced in the event-pair comparator. Byte-equal and verdict-equal-as-sufficient are both explicitly rejected in the module header and the spec rationale.

**Section 4.2 (corpus).** All nine spec rows are present as fixture builders. All four frozen S1 recovery classes appear across the corpus (the recovery-coverage test asserts each S1 enum value, with mid-cancel folding into recoverable-open, not a fifth enum). The retry-chain and fallback-chain spine fixtures carry dispatch_id + attempt_id on their chain-participating events. A known-divergent pair is present as a live negative control differing in exactly one selected field (route_resolution_id), with all non-selected metadata held harmless. At least one partial store is present (the dedicated partial-store row plus the mid-cancel and recoverable-open rows), and the report-coverage test confirms a partial store cannot look identical to a complete one.

**Section 4.3 (divergence classification).** Every divergence is blocker or recorded-delta. The unclassified constant fails closed to blocker in the divergence constructor. Defense-in-depth: a byte-divergence with no classified field blocker still appends a fail-closed blocker, so no comparator gap can pass a divergent pair. The recorded-delta helper raises if a selected field is passed (a selected-field difference is always a blocker, never a delta). Extra caller-supplied deltas may be recorded-delta only; a blocker cannot be caller-injected. A duplicate ordering slot fails closed to a blocker report (not a traceback).

**Section 4.4 (harness contract).** The report object deliberately omits any evidence, trust-tier, receipt, or C5-approval field. The fixed scheduling-authority statement names reconstruction authoritative until C4 pass AND separate C5 approval, and explicitly disclaims being a C5 approval. The end-to-end entry imports the recovery classifier read-only (a pure read over the store's public surface, no write path). The wall test proves both the shadow projection and the event log are unchanged after comparison. No evidence path is opened; no trust surface is exposed.

**Section 4.5 (vacuity guard).** Two known-divergent negative pairs are proven: one differing only in sequence, one (the live corpus fixture) differing only in route_resolution_id; both must block and name the differing field, which the tests assert. A same-source control is proven non-discharging: the comparator demonstrably fails a real one-field divergence over the same shadow, so a same-source pass proves nothing. A before-equals-after control is likewise proven non-discharging via a one-field mutation that fails. A direct anchor proves the comparator can fail a hand-built divergent pair. The reconstruction goldens are hand-authored literals, not derived from the store-seed by a shared transform, so a real projection bug diverges from the golden rather than mirroring it on both sides.

**No C5 pre-blessing, no evidence path, no scheduling flip.** The design is a faithful implementation of the frozen S5 protocol, not a rewrite.

## Verdict

Approve
