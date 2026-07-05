---
id: v2-wave4-s5-sc4-shadow-equivalence-spec
deliverable_id: v2-wave4-s5-sc4-shadow-equivalence-spec
role: spec-author
family: openai
version: 1.0
status: active
depends_on:
  - v2-wave-4-spec-prestep-kickoff
  - v2-addendum-1-post-wave-1
  - v2-master-proposal
  - v2-wave0-l1-run-state-contract-spec
  - v2-wave3-s1-recovery-retrieval-spec
  - v2-wave3-s2-dispatch-failure-spec
  - v2-implementation-tracker
---

# Spec v1.0 - v2-wave4-s5-sc4-shadow-equivalence-spec

## 1. Overview

**What this delivers.** This is the Board-E blocking input for **C4**, the
SC-4 shadow-equivalence board. It defines the comparison protocol behind
`shadow == reconstructed` before any C4 branch may treat that phrase as a
falsifiable gate. The protocol freezes:

1. the exact reading of `==`;
2. the required fixture-corpus composition;
3. blocker vs recorded-delta divergence classes;
4. the read-only comparison-harness contract; and
5. the V2-I125 vacuity guard for known-divergent negative controls.

**Target version.** No schema version, contract version, engine version, or
verifier version changes. This is a docs-only protocol spec consumed by the
future C4 implementation slice.

**Theme.** Falsifiable scheduling-state equivalence without creating a new
evidence path. Reconstruction remains authoritative until C4 passes and C5 is
separately approved.

**Risk level.** **High.** SC-4 is the only equivalence gate v2 contemplates
before any later scheduling-authority flip. A loose comparator would make Board
E unfalsifiable; an overbroad comparator could block on meaningless formatting
differences; and a vacuous comparator could repeat the RP-3 Falsifier-B failure
class. The mitigation is a named canonical projection, fail-closed divergence
rules, and mandatory known-divergent negative fixtures.

## 2. Scope

**In scope (this spec SPECIFIES; the C4 slice implements):**

- [x] The SC-4 `==` decision: **field-equal over a canonical projection**.
- [x] The exact compared field subset from the frozen `shadow_emitter_event`
      shape: `run_id`, `sequence`, `event_type`, `emitted_at`, plus optional
      `dispatch_id`, `attempt_id`, and `route_resolution_id` when present.
- [x] Canonicalization and injectivity rules: RFC 8785 / JCS for the JSON
      projection and length-prefixing for any non-JSON auxiliary preimage.
- [x] Required fixture-corpus coverage across all frozen S1 recovery classes,
      retry/fallback chains carrying the S1/S2 writer-side spine rule, at least
      one partial store, and known-divergent negative pairs.
- [x] Divergence classification: blocker, recorded-delta, and fail-closed
      default for anything unclassified.
- [x] Harness authority boundaries: read-only over both projections; output is
      never receipt evidence, never a trust-tier source, and never a scheduling
      authority flip.
- [x] V2-I125 non-vacuity guard: same-source, before-equals-after, or locally
      re-derived controls do not discharge SC-4.

**Out of scope (with rationale):**

- [ ] **C4 implementation code.** This PR creates no comparator, harness, test
      fixture, schema, verifier hook, or engine path. The C4 slice implements
      against this frozen protocol.
- [ ] **Any edit to `manifest/run-state.schema.yaml`.** The S1 correction round
      already pinned `run_id` and `emitted_at` into `shadow_emitter_event`; this
      spec consumes that shape unchanged.
- [ ] **Any change to `shadow_projection(run_id)`.** The helper already emits
      the frozen projection shape; this spec reuses it as the shadow input.
- [ ] **Any change to artifact reconstruction.** Reconstruction remains the
      authoritative scheduling source until C4 passes and C5 is separately
      approved.
- [ ] **Any change to `strict_p3_core` or receipt evidence.** Verdict equality
      remains necessary for the v2 invariant, but it is not sufficient for
      scheduling-state equivalence. Receipts and verifiers remain the only
      certification path.
- [ ] **C5 scheduling-authority flip.** C5 is deferred behind C4 plus a separate
      strict-P3-capable approval. This spec does not approve or pre-bless C5.
- [ ] **S4 VSM transition semantics.** The formal lifecycle state table belongs
      to S4. S5 compares emitted/reconstructed operational projections only.

## 3. Dependencies

**Prerequisites consumed unchanged:**

| Prerequisite | Where | Why S5 needs it |
|---|---|---|
| Wave-4 spec pre-step | `docs/v2/handoffs/2026-07-04_wave-4-spec-prestep-kickoff.md` | Establishes S5 as the blocking Board-E input and forbids code/schema/fixture changes in this PR. |
| Addendum Section 6 | `docs/v2/v2-addendum-1-post-wave-1.md` | Names the three candidate `==` readings and says S5 must choose one. |
| L1 content-address discipline | `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md` Section 4.1 | Provides the JCS/RFC-8785 canonicalization and no-raw-delimiting discipline S5 reuses. |
| Shadow projection shape | `manifest/run-state.schema.yaml` `shadow_emitter_event`; `scripts/_lib/run_state_store.py` `shadow_projection(run_id)` | Defines the public shadow-side field shape, including `run_id` and `emitted_at`. |
| S1 recovery classes | `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` Section 4.1 | Supplies the required corpus partitions and partial-store semantics. |
| S1/S2 spine rule | S1 Section 4.4; S2 Section 4.1 and Section 6 | Requires chain-participating `retry_scheduled` / `fallback_selected` events to carry `dispatch_id` + `attempt_id`. |
| Proposal Falsifier-B | `docs/v2/v2-proposal.md` Section 2.1 | Keeps `strict_p3_core` meaning unchanged while state holding changes. |
| V2-I125 convention | `docs/v2/trackers/implementation.md` V2-I125 | Requires controls to prove they fire in isolation, not by a no-op comparison. |

**Blockers and mitigations:** none. The required shape and predecessor specs are
merged. If a future C4 implementer cannot construct the reconstructed projection
without changing the compared field subset, that is a spec-defect halt rather
than an implementation choice.

## 4. Technical Design

> **Docs-only note.** This PR creates this spec and edits only the S5 register
> row. Every implementation action below is owned by the future C4 slice.

### 4.1 Component A - SC-4 equality decision

**Decision.** SC-4 `==` means **field-equal over a canonical projection**.

For each run in the fixture corpus, the C4 harness obtains two projections:

- the shadow projection, emitted through the frozen read-only
  `shadow_projection(run_id)` shape; and
- the reconstructed projection, produced from artifact reconstruction and then
  normalized into the same event-object shape.

The comparator orders each side as an array sorted by `(run_id, sequence)` and
compares the RFC 8785 / JCS canonical UTF-8 bytes of that array. Equality holds
only when those canonical bytes are identical.

`run_id` is included in the sort key even when the harness invokes the
comparator per run. That keeps the canonical preimage stable if Board E later
batches multiple runs into one comparison report, and it makes accidental
mixed-run contamination explicit instead of relying on a per-run caller
assumption.

**Compared field subset per event.**

| Field | Required? | Comparison rule |
|---|---|---|
| `run_id` | required | Must match exactly; run identity is part of scheduling state. |
| `sequence` | required | Must match exactly as an integer; ordering is not inferred from array position alone. |
| `event_type` | required | Must match exactly; operational transition identity is scheduling state. |
| `emitted_at` | required | Must match exactly; it mirrors source `occurred_at` in the frozen shape. |
| `dispatch_id` | optional | If present on either side, it must be present with the same value on both sides. |
| `attempt_id` | optional | If present on either side, it must be present with the same value on both sides. |
| `route_resolution_id` | optional | If present on either side, it must be present with the same value on both sides. |

**Canonicalization and injectivity.**

- Each projection object contains only the compared fields above.
- Optional fields absent from the source are omitted from the object; they are
  never serialized as `null`.
- The projection preimage is the exact UTF-8 bytes of the JCS serialization,
  with sorted object keys, no insignificant whitespace, no BOM, and no trailing
  newline.
- The array order is canonical before serialization: `(run_id, sequence)`.
- Raw delimiter concatenation is forbidden. If the C4 implementation introduces
  any auxiliary non-JSON preimage for diagnostics or fixture IDs, every
  variable-length field in that auxiliary preimage must be length-prefixed.
  JCS is preferred.

**Rationale against the other readings.**

- **Not byte-equal.** Byte equality over raw serialized outputs is stronger than
  needed and too brittle. It can fail on object key order, whitespace, report
  labels, timestamp formatting wrappers, or diagnostics that are not scheduling
  state. SC-4 needs semantic state equivalence over the frozen projection, not
  renderer equivalence.
- **Not verdict-equal as sufficient.** Identical `strict_p3_core` verdicts are
  necessary to preserve the v2 invariant, but scheduling consumes more state
  than the strict-P3 gate predicate. Two runs can both reject or both accept
  while disagreeing about attempt order, fallback path, dispatch spine, or
  route resolution identity. Verdict-equal alone therefore cannot gate any
  scheduling-authority flip.

### 4.2 Component B - fixture-corpus composition

The C4 fixture corpus must be small enough to inspect manually and broad enough
to falsify the comparison protocol. It must include at least one fixture in
each row below.

| Fixture class | Required coverage | Expected comparator disposition |
|---|---|---|
| `clean-terminal` | A complete run whose final event is `run_completed`, `run_aborted`, or run-scoped `cancelled`, with every attempt terminal in the S1 sense. | Matching projections pass; selected-field divergence blocks. |
| `recoverable-open` | A structurally valid partial store with no run-terminal event and no in-flight attempt. | Matching partial projections pass as partial-state equivalence; no silent complete-run claim is allowed. |
| `recoverable-open-mid-cancel` | The S1 mid-cancel crash window: attempt-scoped `cancelled` exists, run-terminal event is missing. | Matching projections pass as `recoverable-open`; quarantine classification would block. |
| `recoverable-interrupted-attempt` | An attempt has started or submitted without an attempt-terminal event and no run-terminal event exists. | Matching projections pass as interrupted partial equivalence; mutation or restamp inference blocks. |
| `terminal-unrecoverable` | Structural corruption or the S1 enumerated internal inconsistency. | Harness must classify the case as blocker; it cannot be recorded-delta. |
| `retry-chain-spine` | A retry path with chain-participating `retry_scheduled` events carrying `dispatch_id` + `attempt_id`. | Missing or mismatched spine fields block. |
| `fallback-chain-spine` | A fallback path with chain-participating `fallback_selected` events carrying `dispatch_id` + `attempt_id`. | Missing or mismatched spine fields block. |
| `partial-store` | At least one structurally valid but operationally incomplete store. | The report must name it as partial; it cannot look identical to a complete store. |
| `known-divergent-pair` | A pair differing in one selected field, with all non-selected metadata held harmless. | Comparator must fail. |

The corpus may combine rows where doing so remains readable. For example, the
mid-cancel fixture can also satisfy the partial-store requirement. It may not
combine away a negative control: at least one known-divergent pair must remain
obvious to a reviewer.

### 4.3 Component C - divergence classification

The C4 harness emits a comparison report with exactly one disposition for every
observed divergence.

| Class | Meaning | Examples | Effect |
|---|---|---|---|
| `blocker` | The divergence affects selected scheduling-state fields, protocol validity, corpus coverage, or test non-vacuity. | Selected-field mismatch; missing or extra event; invalid projection shape; spine-rule mismatch; recovery-class coverage gap; comparator passes a known-divergent pair; same-source/no-op control. | Board E cannot pass SC-4. |
| `recorded-delta` | The divergence is outside the selected projection and does not affect scheduling-state equivalence. | Harness runtime; file path; fixture label; raw JSON key order that canonicalizes identically; diagnostic prose; duration; reviewer note. | May be recorded in the report without blocking. |
| `unclassified` | Any divergence not explicitly classified by this spec or by a future approved S5 amendment. | Anything novel. | **FAIL-CLOSED** as blocker. |

Recorded deltas must never include selected-field differences. If a reviewer
cannot decide whether a divergence is selected-field state or report metadata,
the default is blocker.

### 4.4 Component D - comparison-harness contract

The C4 harness is an observer, not a writer and not an evidence producer.

- It reads both projections without mutating either source.
- It must not append to `run_event_log`, mutate `route_resolutions`, rewrite
  receipts, create receipt evidence, or alter trust derivation.
- Its output is a comparison report only. The report is never an SC-2 evidence
  receipt, never an `evidence_trust_tier` source, and never a trust-tier
  promotion.
- Reconstruction remains authoritative for scheduling until **both** conditions
  are true: C4 passes Board E under this protocol, and C5 is separately approved
  by the required strict-P3-capable process.
- A green C4 harness report is not a C5 approval. S5 and C4 prove a precondition
  only.

The harness may cite `strict_p3_core` verdict equality as an invariant check,
but that check is subordinate to field equality. A verdict-equal result with a
selected-field mismatch is still a blocker.

### 4.5 Component E - V2-I125 vacuity guard

The comparator must prove it can fail. The C4 slice must include negative
fixtures where the two sides are intentionally divergent in exactly one selected
field and the comparator exits non-green.

The following do **not** discharge SC-4:

- deriving shadow and reconstructed projections from the same source;
- running before and after over identical inputs and asserting equality;
- locally reimplementing the unit under test and comparing that local result
  to itself;
- proving only deterministic output over one projection; or
- proving only `strict_p3_core` verdict equality.

At least one known-divergent pair must be easy for a reviewer to inspect. The
report must name the selected field that differs and show that the comparator
classified the divergence as a blocker.

## 5. Open Questions

| # | Question | Options | Recommendation | Status |
|---|---|---|---|---|
| OQ-1 | Which `==` reading governs SC-4? | (a) byte-equal; (b) field-equal over canonical projection; (c) verdict-equal | **(b)**. It is strict enough for scheduling-state equivalence and stable under harmless serialization differences. | Resolved here. |
| OQ-2 | Which fields are compared? | (a) only event type/order; (b) the full `shadow_emitter_event` selected fields; (c) receipt/verdict fields too | **(b)**: `run_id`, `sequence`, `event_type`, `emitted_at`, optional `dispatch_id`, `attempt_id`, `route_resolution_id`. Receipt/verdict fields are separate evidence surfaces. | Resolved here. |
| OQ-3 | Can verdict-equal alone pass SC-4? | (a) yes; (b) no | **(b)**. It is necessary for the invariant but insufficient for scheduling because scheduling consumes event identity, order, and spine state. | Resolved here. |
| OQ-4 | What happens to an unclassified divergence? | (a) recorded-delta by default; (b) fail-closed blocker | **(b)**. An undefined comparator gap would make Board E unfalsifiable. | Resolved here. |
| OQ-5 | Does this spec approve C5? | (a) yes if C4 passes; (b) no, C5 remains separate | **(b)**. C4 is a precondition; C5 requires separate approval. | Resolved here. |

No open question requires maintainer authority beyond this spec's charter. If a
future C4 implementer wants a different compared field subset, that must return
to S5 amendment review before Board E relies on it.

## 6. Test Strategy

This docs-only PR ships no test files. The C4 implementation slice must ship
the following tests or equivalent reviewer-runnable fixtures.

**Unit-level comparator tests.**

- Same selected fields with different raw JSON key order pass after JCS
  canonicalization.
- A difference in each selected field fails when introduced one at a time.
- An optional field omitted on one side and present on the other fails.
- A non-selected diagnostic difference is recorded as recorded-delta, not as
  blocker.
- Any unclassified divergence fails closed.

**Corpus tests.**

- The corpus includes `clean-terminal`.
- The corpus includes `recoverable-open`.
- The corpus includes the mid-cancel `recoverable-open` window.
- The corpus includes `recoverable-interrupted-attempt`.
- The corpus includes `terminal-unrecoverable`.
- The corpus includes retry and fallback chain fixtures carrying the shared
  `dispatch_id` + `attempt_id` spine.
- The corpus includes at least one partial store.

**Negative non-vacuity tests.**

- A known-divergent pair differing only in `sequence` fails.
- A known-divergent pair differing only in `route_resolution_id` fails.
- A same-source comparator control is rejected as non-discharging.
- A before-equals-after identical-input control is rejected as non-discharging.

**Manual reviewer checks.**

- Inspect the comparison report and confirm every divergence is classified as
  blocker or recorded-delta.
- Confirm no report field claims receipt evidence, trust-tier promotion, or C5
  approval.
- Confirm reconstruction remains named as scheduling-authoritative until C4 and
  separate C5 approval both exist.

## 7. Migration / Compatibility

- **No breaking change.** No existing receipt, schema, run-state row, or
  artifact reconstruction output is restamped or rewritten by this spec.
- **Backward compatibility.** Existing C1/C3 stores remain readable. The C4
  harness consumes their read-only projections.
- **No deprecation.** Byte-equal and verdict-equal are rejected as SC-4's
  governing equality readings, but existing strict-P3 verification remains
  unchanged.
- **Rollback.** If Board E finds the protocol insufficient, rollback is a docs
  amendment to this spec and the S5 register row before C4 reconvenes. No data
  migration is involved.

## 8. Risk Assessment

| Risk | Impact | Mitigation |
|---|---|---|
| Comparator too weak | Scheduling authority could later flip on non-equivalent state. | Exact selected fields, spine-rule blockers, and fail-closed default. |
| Comparator too brittle | Board E could block on harmless serialization/report differences. | JCS canonicalization and recorded-delta class for non-selected metadata. |
| Vacuous negative control | C4 could repeat the RP-3 Falsifier-B no-op anti-pattern. | Required known-divergent pairs and same-source/no-op rejection. |
| Evidence wall breach | Harness output could be mistaken for receipt evidence or trust. | Explicit SC-2 wall: report only, never evidence, never trust-tier source. |
| Premature C5 implication | A green C4 could be read as scheduling-authority approval. | C5 is named out of scope and requires separate approval. |

Monitoring is board-level: Board E reviewers must verify corpus coverage,
negative-control non-vacuity, and no evidence/trust wording before accepting
C4.

## 9. Exclusion List

This spec does **not**:

- edit `manifest/run-state.schema.yaml`;
- edit `scripts/_lib/run_state_store.py`;
- create or edit comparator code;
- create or edit fixture files;
- change artifact reconstruction logic;
- change `strict_p3_core` accept/reject meaning;
- create a receipt evidence path for shadow/run-state data;
- raise or derive `evidence_trust_tier`;
- mark C4 passed;
- approve or pre-bless C5;
- edit S4 or any sibling register row; or
- manually edit `Ontos_Context_Map.md` or `AGENTS.md`.

Any implementation that needs one of those actions must stop and route through
the owning slice or governance path.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
EXTERNAL/FROZEN INPUTS
  [artifact reconstruction]        [run-state store]
            |                            |
            | read-only                  | read-only shadow_projection(run_id)
            v                            v
  [reconstructed projection]       [shadow projection]
            |                            |
            +------------+---------------+
                         |
                         v
              [C4 comparison harness]
                         |
                         v
              [comparison report only]

Boundaries:
- The harness writes to neither input.
- The report is not a receipt and is not trust evidence.
- Scheduling remains reconstruction-authoritative until C4 pass + separate C5.
```

### 10.2 Sequence Diagram

```text
Reviewer/C4 harness
    |
    | enumerate fixture corpus
    v
For each fixture/run:
    |
    | read shadow projection (selected fields only)
    | read reconstructed projection (same selected fields)
    v
Normalize:
    |
    | omit absent optional fields
    | sort by run_id, sequence
    | serialize with JCS/RFC-8785
    v
Compare canonical bytes:
    |
    +-- equal ----------------------------+
    |                                     |
    | require corpus coverage             v
    | require known-divergent negatives  recorded pass for that fixture
    |
    +-- divergent ------------------------+
                                          |
                                          v
                            classify divergence
                                          |
                      +-------------------+-------------------+
                      |                                       |
                      v                                       v
                   blocker                              recorded-delta
                      |                                       |
                      v                                       v
              Board E cannot pass                 report, no authority change
```

## 11. Contract enumeration checklist

| Enum table (section ref) | Enum value | Implementation anchor | Anchor type |
|---|---|---|---|
| Section 4.1 equality readings | `byte-equal` | Rejected by S5; no C4 pass path may use it as governing equality; see Section 9 exclusion. | deferred |
| Section 4.1 equality readings | `field-equal over canonical projection` | C4 comparator over JCS canonical selected-field arrays. | test |
| Section 4.1 equality readings | `verdict-equal` | Necessary invariant check only; not governing equality. | test |
| Section 4.1 compared fields | `run_id` | Frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `sequence` | Frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `event_type` | Frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `emitted_at` | Frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `dispatch_id` | Optional frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `attempt_id` | Optional frozen `shadow_emitter_event` field. | schema-field |
| Section 4.1 compared fields | `route_resolution_id` | Optional frozen `shadow_emitter_event` field. | schema-field |
| Section 4.2 fixture class | `clean-terminal` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `recoverable-open` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `recoverable-open-mid-cancel` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `recoverable-interrupted-attempt` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `terminal-unrecoverable` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `retry-chain-spine` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `fallback-chain-spine` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `partial-store` | C4 corpus fixture. | test |
| Section 4.2 fixture class | `known-divergent-pair` | C4 negative fixture. | test |
| Section 4.3 divergence class | `blocker` | C4 report disposition. | test |
| Section 4.3 divergence class | `recorded-delta` | C4 report disposition. | test |
| Section 4.3 divergence class | `unclassified` | C4 fail-closed disposition. | test |
| Section 5 open-question result | OQ-1 field-equal decision | Resolved here in S5 protocol body; no separate code anchor in this docs-only PR. | deferred |
| Section 5 open-question result | OQ-2 compared field subset | Resolved here in S5 protocol body; no separate code anchor in this docs-only PR. | deferred |
| Section 5 open-question result | OQ-3 verdict-equal insufficient | Resolved here in S5 protocol body; no separate code anchor in this docs-only PR. | deferred |
| Section 5 open-question result | OQ-4 fail-closed default | Resolved here in S5 protocol body; no separate code anchor in this docs-only PR. | deferred |
| Section 5 open-question result | OQ-5 C5 deferred | Resolved here in S5 protocol body; no separate code anchor in this docs-only PR. | deferred |

Rows marked `deferred` are not open questions hidden in the checklist. In this
docs-only spec, `deferred` means the row has no code anchor in this PR: some
rows are resolved-here doctrine, some are explicit exclusions, and some are
future C4 or governance work. The implementation-anchor text names which case
applies, and none authorizes a schema or engine edit inside S5.

## 12. Helper-divergence disclosure

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---|---|---|---|---|
| `scripts/_lib/run_state_store.py::shadow_projection(run_id)` | Read-only list of objects matching `shadow_emitter_event`, ordered by source sequence. | Shadow-side comparator input for SC-4. | **Reuse unchanged** | The helper already emits the exact public field shape S5 compares, including `run_id` and `emitted_at`; changing it would reopen a frozen C1/C3 surface. |

No additional helper family is imported or wrapped by this spec. The future C4
slice may add a harness, but any helper extension or divergence it introduces
must be documented in that slice's own implementation review.

## A.5 Self-Review Summary

- No TBD or placeholder content: PASS. All open questions have recommendations
  and statuses.
- Implementable by a new engineer: PASS. The equality decision, fields,
  canonicalization, corpus, divergence classes, and harness wall are explicit.
- Diagrams present and aligned: PASS. The component and sequence diagrams name
  the same projection, harness, report, and authority boundaries as the prose.
- File paths checked: PASS. Referenced existing paths were read before authoring;
  this PR creates only this spec and edits only the S5 register row.
- Risk assessment honest: PASS. The spec rates the protocol high-risk because
  SC-4 gates a future scheduling-authority precondition.
