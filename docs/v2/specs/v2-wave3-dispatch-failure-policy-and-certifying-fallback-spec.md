---
id: v2-wave3-s2-dispatch-failure-spec
deliverable_id: v2-wave3-s2-dispatch-failure-spec
role: spec-author
family: anthropic
version: 1.0
status: active
---

# Spec v1.0 — v2-wave3-s2-dispatch-failure-spec

## 1. Overview

**What this delivers.** This is the Board-C input for RP-3 (the route-resolution
FSM). It specifies, at ideas-to-design altitude and **docs-only**, the
dispatch-attempt **failure policy** and the **certifying-fallback approval flow**
that RP-3's implementing slice will build. Concretely it freezes:

1. **Q9** — which dispatch-attempt failure policies ship FIRST, expressed as
   `run_event_log` state semantics over the already-frozen L1 event vocabulary
   (no new event types, no new code invented here).
2. **The watchdog state model** (#122 state half) — `estimated_duration` as
   advisory, operator-local dispatch-intent input (NOT a run-state schema field;
   see §4.2) and a timeout as an `attempt_failed(reason=timeout)`
   transition. The tactical `--timeout` process-group kill in
   `dispatch-family-review.sh` is a SEPARATE Wave-3 slice and is declared OUT of
   scope here (§2, §9).
3. **The died/recovered recipe** (#124) — a substrate that dies or recovers
   mid-lifecycle, and its interaction with the v1.8 provider-limited fallback
   mode.
4. **The full certifying-fallback flow** — ordering, halt semantics, the fate of
   receipts already banked earlier in the round, and the operator-approval
   payload — preserving all THREE required elements of addendum §5 (this spec may
   ADD strictness; it removes none).
5. **The resolver-side Q10 decision** — whether an expired / fingerprint-drifted
   capability profile TIGHTENS the recommendation ceiling to a conservative
   default or makes the route UNSELECTABLE, composed with the frozen Wave-2 T1
   cache-side ruling (read-time invalidation, append-only, freshness by
   supersession).

**Target version.** v2 Wave 3, RP-3 slice. This spec ships no version bump of its
own; it is a design contract consumed by the RP-3 implementing slice.

**Theme.** Honest failure-state representation over the two-ledger contract:
every dispatch failure and every fallback is an **operational** transition in
`run_event_log`; none of it ever becomes receipt evidence or raises
`evidence_trust_tier`.

**Risk level.** HIGH. This spec touches the certifying-fallback flow — the single
place v2 lets a certifying dispatch cross a family/provider/trust boundary — and
the invariant (§11.1) that `run_event_log` visibility ALONE never keeps
certification. A design defect here is a strict-P3 soundness hole. It is
mitigated by: adding-strictness-only over addendum §5, an explicit halt-first
posture, and deferral of every code-touching mechanism to the implementing slice.

## 2. Scope

**In scope (this spec SPECIFIES; the RP-3 slice implements):**

- [x] **Q9 first-shipping failure policies** as `run_event_log` state semantics
      over the frozen event vocabulary (`attempt_started`, `attempt_failed`,
      `retry_scheduled`, `fallback_selected`, `operator_decision`, `paused`,
      `cancelled`, `run_aborted`).
- [x] The **watchdog state model** (#122 state half): `estimated_duration` as
      advisory, operator-local dispatch-intent input (NOT a run-state schema
      field — §4.2); a timeout as an `attempt_failed` transition carrying
      `reason=timeout`.
- [x] The **#124 died/recovered recipe**: state semantics for a substrate that
      dies or recovers mid-lifecycle, and the entry/exit conditions for v1.8
      provider-limited fallback mode.
- [x] The **full certifying-fallback flow**: ordering of the three addendum §5
      elements, halt semantics, the fate of receipts already banked earlier in
      the round, and the shape of the operator-approval payload carried by an
      `operator_decision` event.
- [x] The **invariant restatement (§11.1)** that `run_event_log` visibility alone
      NEVER keeps certification.
- [x] The **resolver-side Q10 decision** and its composition with the Wave-2 T1
      cache-side ruling.
- [x] Acceptance criteria as observable behavior; the negative fixtures the
      implementing slice must ship (§6).

**Out of scope (with rationale):**

- [ ] **The tactical `--timeout` process-group kill in
      `dispatch-family-review.sh`.** Addendum §7 splits #122: the STATE semantics
      are this spec; the process-group kill is dispatch *behavior* in a separate
      Board-C-tier Wave-3 slice. Naming a `--timeout` kill mechanism here would be
      an implementation prescription across a slice boundary. → §9, anchor
      `(deferred)`.
- [ ] **Any new `event_type`, schema field, or DDL change.** The L1 event
      vocabulary and `run-state.schema.yaml` are FROZEN (W0-L1, board-certified).
      This spec consumes them verbatim; it invents no new operational event. Any
      new event type would reopen a frozen contract → HALT (none needed; the
      frozen vocabulary is sufficient, see §4).
- [ ] **The execution-risk policy schema body.** That is the S3 spec
      (`v2-wave3-execution-risk-policy-schema-spec`). This spec references the
      §11.9 execution-risk⟂evidence-trust wall but does not author the schema.
- [ ] **The cache-side Q10 semantics** (fingerprint/TTL invalidation of a stored
      record). Those were DECIDED at the Wave-2 T1 B.1 board and are frozen
      (tracker T1 row: read-time invalidation, append-only, no delete/restamp).
      This spec authors ONLY the resolver-side half and must COMPOSE with the
      cache-side ruling, never re-decide it.
- [ ] **The receipt→attempt-chain retrieval contract** and crash/partial-state
      recovery. Those are the S1 spec (`v2-wave3-s1-recovery-retrieval-spec`).
- [ ] **The C5 scheduling-authority flip.** Deferred; not pre-blessed here.
- [ ] **Any change to `strict_p3_core` accept/reject meaning**, any restamping of
      historical receipts, any counting of serving_provider / execution_cli /
      wire_protocol toward strict-P3 cardinality.

Zero boundary ambiguity: this spec's PR diff is exactly this file plus its own
row in the Deferred-spec register. The implementing RP-3 slice ships the code.

## 3. Dependencies

**Prerequisites (must be frozen before this spec's provisions are actionable):**

- **W0-L1 run-state contract** (`docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md`
  + `manifest/run-state.schema.yaml`): the frozen event vocabulary, the FK spine
  `run_id ⊃ dispatch_id ⊃ attempt_id ⊃ route_resolution_id`, the two-ledger wall,
  and the `operator_decision` structured payload shape. **Board-certified,
  re-adjudicated 2026-06-27.**
- **v2 Addendum 1 §5** (the three required certifying-fallback elements), §3
  (Q9/Q10 assignments), §7 (#122/#124 dispositions). Amendment record; this spec
  is its assigned owner for the S2 content.
- **v1.8 provider-limited fallback spec** (`docs/specs/v1.8-provider-limited-fallback-spec.md`):
  the canonical provider-limited substrate this spec's #124 recipe builds on.
  `status: active`.
- **Wave-2 T1 cache-side Q10 ruling** (tracker `implementation.md`, T1 row, PR
  #144 merged `bff842f7`): read-time invalidation, append-only, no
  delete/restamp; miss on `now ≥ body.expiry` OR registry-fingerprint drift;
  freshness by supersession. **Frozen; this spec composes with it.**
- **`scripts/_lib/route_trust.py`** (the trust-derivation home referenced by
  addendum §5 element (c)). Existing; not modified by this spec.

**Blockers + mitigations:**

- *Blocker:* if the resolver-side Q10 decision here were read to CONTRADICT the
  Wave-2 cache-side ruling, the two would be incoherent. *Mitigation:* §4.5 pins
  the composition explicitly — cache-side decides whether a record is fresh;
  resolver-side decides what the resolver DOES when a lookup returns
  stale/absent. They are orthogonal layers, not competing decisions.
- *Blocker:* the certifying-fallback flow could be mis-implemented to let
  `run_event_log` visibility substitute for the operator-approval flow.
  *Mitigation:* §4.4 + §11.1 restate the invariant and §6 mandates a negative
  fixture proving visibility-alone fails certification.

## 4. Technical Design

> **Docs-only note.** Every "component" below is a design obligation on the
> **implementing RP-3 slice** (and, where noted, the separate `--timeout` slice).
> This spec's own PR CREATES only this file. All CREATE/MODIFY items are what the
> *implementing slice* will do against this frozen spec; they are DEFERRED.

### 4.1 Component: Dispatch-attempt failure-state semantics (Q9)

**Purpose.** Define, over the frozen L1 event vocabulary, which failure policies
ship FIRST and how each is expressed as a `run_event_log` state transition. No
new event types; the vocabulary already carries everything Q9 needs.

**Files (implementing slice, DEFERRED).**
- MODIFY (Wave-3 RP-3 slice): the run-state engine's attempt-lifecycle writer so
  that a failed attempt appends `attempt_failed` with a `reason`, and any
  follow-on is one of `retry_scheduled` / `fallback_selected` / `run_aborted`.
- CREATE (Wave-3 RP-3 slice): negative fixtures under the RP-3 fixture corpus
  (§6).
- This spec's PR: CREATE this spec file only.

**Approach.** Every attempt is **terminal** (L1 §2: no `retrying` state; a retry
mints a NEW `attempt_id` with a NEW immutable `route_resolution_id`). The
first-shipping failure policies are the smallest closed set that lets the
resolver represent a real blocked dispatch honestly:

| Policy (ships first) | `run_event_log` expression | Follow-on |
|---|---|---|
| **hard-fail** (substrate returned non-recoverable error) | `attempt_failed` with `reason` describing the error class | `run_aborted` (no further attempt) OR operator halt |
| **timeout** (watchdog, §4.2) | `attempt_failed` with `reason=timeout` | `retry_scheduled` (same family, new attempt) OR `fallback_selected` |
| **retry-same-family** | `retry_scheduled`, then a NEW `attempt_started` on a NEW `attempt_id` under the SAME `dispatch_id` | terminal per new attempt |
| **fallback-within-boundary** (same family/provider/tier) | `fallback_selected`, then a NEW `attempt_started` on a NEW `attempt_id` | terminal per new attempt |
| **certifying-fallback** (crosses family/provider/tier on a certifying dispatch) | `operator_decision` (§4.4) BEFORE the replacement `attempt_started` | governed by §4.4 flow |

**Constraints.**
- No follow-on transition may mutate a prior attempt or its `route_resolution`
  (write-once, L1 §4).
- `attempt_failed` MUST name `dispatch_id` + `attempt_id` (frozen schema `allOf`,
  L1 §3.1).
- The `reason` field is free text (frozen schema: "never a tier or
  certification"); it never carries an `evidence_trust_tier`.
- **Concurrency envelope:** `single-operator-crash-safe`. This spec assumes one
  operator driving one run's dispatch attempts; it makes NO multi-writer
  mutual-exclusion claim over `run_event_log` (that is the append-only
  sequence-allocator's job, L1 §4, and out of this spec's scope). Crash-recovery
  of a partial attempt is the S1 spec.

**Writer-side dispatch-chain spine rule** (SHARED normative rule — the S1 §4.4
receipt→attempt-chain retrieval depends on this exact writer-side requirement;
stated here identically). This is a **stricter writer-side requirement on the
implementing Wave-3 slice — NOT a change to the frozen run-state schema**: any
`retry_scheduled` or `fallback_selected` event that participates in a
dispatch-attempt chain MUST be written with both `dispatch_id` AND `attempt_id`
populated. The frozen event matrix (`run-state.schema.yaml`) PERMITS these two
events without `dispatch_id`; this rule closes that gap on the WRITER path so the
S1 receipt→attempt-chain retrieval reconstructs the complete, correctly-scoped
chain. A chain-participating `retry_scheduled` / `fallback_selected` event
lacking `dispatch_id` is **out-of-contract for the implementing slice**, which
MUST ship a negative fixture (a matrix-valid `fallback_selected` written WITHOUT
`dispatch_id` is rejected/flagged by the writer-side check, never silently
admitted). The §4.1 dispatch-attempt machine emits `retry_scheduled` /
`fallback_selected` **on-spine** per this rule: every such event it emits in a
chain carries both `dispatch_id` and `attempt_id`. (This is a writer-side
tightening only — it does not re-open, restamp, or re-tier the frozen event
matrix, and it adds no new event type or schema field.)

### 4.2 Component: Watchdog state model (#122 state half)

**Purpose.** Define the timeout STATE transition (`attempt_failed(reason=timeout)`)
and pin WHERE `estimated_duration` lives — WITHOUT specifying the process-kill
mechanism and WITHOUT writing any run-state schema field.

> **Metadata-home resolution (review blocker, §4.2/§9 reconciliation).** The
> frozen `dispatch` object (`manifest/run-state.schema.yaml`, `dispatch` definition)
> is `additionalProperties: false` and carries ONLY `dispatch_id`, `run_id`,
> `created_at`, and an optional display-only `intent` string — there is NO frozen
> field for a duration, and §9 forbids adding one. Therefore `estimated_duration`
> is **NOT** recorded as a structured run-state field. It is **advisory,
> operator-local dispatch-intent input** consumed by the watchdog at dispatch
> time — the same posture addendum §7 #123 assigns to per-dispatch wall-clock
> telemetry ("a roll-up is advisory-only, **never evidence**; independent light
> slice, any wave"). The field-creation authority, IF a persisted home is ever
> wanted, belongs to that independent #123 light slice or an L1 amendment that
> owns `run-state.schema.yaml` — **NOT** this docs-only spec and **NOT** the RP-3
> slice. This spec obligates the RP-3 slice only to CONSUME an advisory
> `estimated_duration` input to arm the watchdog and to emit the timeout STATE
> transition; it obligates NO structured-metadata write.

**Files (implementing slice, DEFERRED).**
- MODIFY (Wave-3 RP-3 slice): the watchdog path so it READS an advisory,
  operator-local `estimated_duration` dispatch-intent input (config/CLI/intent
  input, NOT a run-state field) and, on overrun, emits the `attempt_failed`
  transition below. No run-state schema field is written or added.
- OUT of this spec AND the RP-3 slice: any persisted `estimated_duration` field.
  A durable home (if ever wanted) is the addendum §7 #123 independent light slice
  or an L1 `run-state.schema.yaml` amendment — the schema-owning authority, never
  this docs-only spec (§9).
- The `--timeout` process-group kill in `dispatch-family-review.sh` is a
  **SEPARATE Wave-3 slice** (§9, `(deferred)`), NOT this component.

**Approach.**
- `estimated_duration` is **advisory, operator-local dispatch-intent input** — an
  expected wall-clock budget supplied at dispatch time and consumed by the
  watchdog. It is NOT a run-state schema field, NOT evidence, NOT a tier, and it
  never flows into `evidence_trust_tier` (addendum §7 #123: the wall-clock
  telemetry seeding `estimated_duration` is "advisory-only, never evidence").
- A **timeout** is the watchdog observing that an in-flight attempt exceeded its
  advisory budget. The STATE transition is: the attempt moves to `attempt_failed`
  with `reason=timeout` in `run_event_log` (frozen vocabulary). From there the
  follow-on is the §4.1 table (retry / fallback / abort / operator halt). The
  budget being advisory and operator-local, only the RESULTING `attempt_failed`
  event touches the frozen run-state ledger; the budget itself never does.
- The **mechanism** that actually kills the process group and the flag that
  arms it (`--timeout` in `dispatch-family-review.sh`) is explicitly OUT of scope
  (addendum §7 split; §9 here). This spec asserts only the observable state that
  results.

**Constraints.**
- `estimated_duration` is advisory operator-local input only, never a run-state
  schema field; a run whose attempt overruns its estimate but still succeeds
  records `attempt_succeeded`, never a failure — the estimate is not a gate.
- The timeout transition is indistinguishable in `run_event_log` schema shape
  from any other `attempt_failed` except by its `reason` string; the `reason`
  vocabulary value `timeout` is the public contract cited by §6 fixtures.
- **Concurrency envelope:** `single-operator-crash-safe`; the advisory
  `estimated_duration` input is operator-local (`no-shared-state`) — it is not a
  concurrently-written ledger value.

### 4.3 Component: Died/recovered recipe (#124) × v1.8 provider-limited mode

**Purpose.** Specify the state semantics when a substrate **dies** (becomes
unavailable mid-lifecycle) or **recovers** (comes back), and how that composes
with v1.8 provider-limited fallback mode.

**Files (implementing slice, DEFERRED).**
- MODIFY (Wave-3 RP-3 slice): resolver failure-policy path (state semantics only).
- No change to `verify-lifecycle.sh` or the v1.8 schema is authored here; the
  v1.8 substrate is CONSUMED as-is.

**Approach.**
- **Substrate dies mid-lifecycle.** The in-flight attempt terminates as
  `attempt_failed` (`reason` names the death, e.g. `substrate-unavailable`). The
  resolver then chooses a follow-on per §4.1. If the ONLY honest continuation is a
  reviewer of a different family/provider than the plan named, and the dispatch is
  certifying, the §4.4 certifying-fallback flow is REQUIRED before any replacement
  attempt is submitted.
- **v1.8 provider-limited mode is the honest terminal recipe** when a
  family/provider is blocked and cannot be replaced within-boundary. The
  lifecycle records the block through the v1.8 substrate
  (`harness_blocked_families[]` / `harness_blocked_providers[]` with hash-bound
  `blockage_evidence`, `fallback_evidence_mode = provider_limited_fallback`), and
  the run is NOT claimed as strict-P3 (v1.8 watch item: "must never be claimed as
  strict P3"). This spec adds NO new v1.8 mode and NO new receipt category.
- **Substrate recovers.** Recovery does NOT retroactively change any banked
  receipt or any terminal attempt. A recovered substrate is simply available for
  the NEXT attempt (a new `attempt_id`) or for a v1.8 `re_adjudication_queue`
  rerun when the blockage clears (v1.8 §4.4 re-adjudication is the existing
  mechanism; this spec does not extend it). Historical receipts are never
  restamped or re-tiered.

**Constraints.**
- The interaction with v1.8 is **consume-only**: no schema field, no verifier
  branch, no fixture of v1.8 is modified. v1.8 provider-limited fallback and the
  v2 certifying-fallback flow are distinct: v1.8 records an HONEST BLOCKED
  outcome (no certification claimed); the §4.4 flow is what a **certifying**
  dispatch must do to legitimately cross a boundary and RETAIN a certification
  claim.
- The `run_event_log` operational record of a died/recovered substrate NEVER
  becomes receipt evidence (two-ledger wall).

### 4.4 Component: The full certifying-fallback flow

**Purpose.** Specify the ordering, halt semantics, banked-receipt fate, and
operator-approval payload for a fallback that crosses a family, provider, or
trust boundary on a **certifying** dispatch — preserving all THREE addendum §5
elements VERBATIM in obligation (adding strictness only).

**The three required elements (addendum §5 — preserved, may be tightened, never
removed).**

1. **Pre-submission `operator_decision` event.** An `operator_decision` event
   (frozen L1 event type) carrying the structured approval payload, recorded in
   `run_event_log` on the SAME `dispatch_id` spine, **BEFORE** the replacement
   `attempt_started`/`attempt_submitted`. The schema `allOf` already REQUIRES the
   `operator_decision` payload when `event_type == operator_decision`; that
   payload's required fields are `decided_by` + `decision` (frozen schema), with
   optional `rationale`.
2. **Re-issued board-plan artifact.** The affected-phase board manifest's
   `model_assignments` (the same field `verify-p3.sh` / `verify-lifecycle.sh`
   already read to adjudicate a board's family composition) is RE-ISSUED in place
   to name the new family/route, so the verifiers adjudicate the board that
   ACTUALLY ran, not the one planned. **Concrete positive path:** the verifier
   reads `model_assignments` from the re-issued affected-phase board manifest (the
   same path it would read for the original plan — the swap is an in-place re-issue
   of that manifest, not a second competing artifact), and the re-issue is tied to
   its governing approval by the `operator_decision` event recorded on the SAME
   `dispatch_id` spine (element 1): the operator re-issues the plan only after (in
   `sequence` order) that `operator_decision`, so the audit trail on the shared
   `dispatch_id` links the re-issued family composition to the decision that
   authorized it. **P14 ownership (added strictness).** The new cross-family route
   named in the re-issued `model_assignments` is an **operator-owned pin**: an
   AI-orchestrator MAY draft the re-issued plan, but the cross-family selection is
   OWNED by the operator, and its authority derives from the operator's approval
   recorded in the `operator_decision` payload (element 1, `decided_by` +
   `decision`) — NOT from the orchestrator authoring it. A cross-family pin that is
   AI/orchestrator-authored WITHOUT a governing operator `operator_decision` is a
   P14 violation (framework.md P14: no orchestrator, of any family, may pin another
   family's model; operator-owned pins are distinguishable from AI-authored literal
   pins) and MUST NOT keep certification. This is a docs/manifest artifact — the
   operator owns and approves the cross-family selection (an AI-orchestrator may
   draft it), NOT a run-state write; the tie to the authorizing decision is the
   shared `dispatch_id` + `sequence` ordering, not any run-state field the verifier
   mutates. This positive mechanism is exercised by the §6 integration test and is
   the exact inverse of the `certifying-fallback-plan-not-reissued` negative
   fixture.
3. **Re-derived trust on the replacement attempt.** The replacement attempt's
   `route_resolution` derives its `evidence_trust_tier` from its OWN lineage via
   `scripts/_lib/route_trust.py`; NOTHING carries over from the failed route. (The
   tier itself lives on the receipt side, verifier-derived — never written by
   run-state; two-ledger wall.)

**Ordering (the flow, start to finish).**

```
failed/blocked certifying attempt  →  attempt_failed(reason)
        │
        ▼
   [ HALT — resolver stops; does NOT auto-submit a cross-boundary replacement ]
        │  operator convenes
        ▼
(1) operator_decision  ────────────  recorded BEFORE any replacement attempt
        │                             (payload: decided_by, decision, rationale)
        ▼
(2) board-plan re-issued  ─────────  model_assignments names the NEW family/route
        │
        ▼
   new attempt_started (NEW attempt_id, same dispatch_id)
        │
        ▼
   route_resolved  ───────────────── NEW route_resolution; (3) trust re-derived
        │                             from its OWN lineage (route_trust.py)
        ▼
   attempt_submitted → attempt_succeeded/_failed
```

**Halt semantics.** On a certifying attempt's failure that would require crossing
a family/provider/tier boundary, the resolver **HALTS** rather than auto-selecting
a cross-boundary replacement. The halt is released ONLY by a recorded
`operator_decision` (element 1). An automated `fallback_selected` MUST NOT cross a
certifying boundary without that decision. **Added strictness (this spec):** the
`operator_decision` MUST precede the replacement `attempt_started` in `sequence`
order (not merely exist somewhere in the log) — the append-only monotonic
`sequence` makes "before" verifiable, and a replacement attempt whose
`attempt_started` sequence precedes its governing `operator_decision` sequence is
a flow violation.

**Fate of receipts already banked earlier in the round.** Receipts banked by
EARLIER, successful attempts in the same round are **untouched**: they are not
restamped, not re-tiered, not invalidated by a LATER attempt's boundary-crossing
fallback (historical-receipts-never-restamped wall). The certifying-fallback flow
governs the NEW attempt only. The re-issued board plan (element 2) makes the
round's ACTUAL family composition auditable so `verify-p3` adjudicates the real
board; it does not retroactively rewrite already-banked evidence.

**Operator-approval payload.** Carried by the `operator_decision` event's
`operator_decision` object (frozen schema): `decided_by` (operator identity,
required), `decision` (the operational decision taken, e.g.
`approve-cross-family-fallback`, required), `rationale` (optional free text). It
carries NO `evidence_trust_tier` (frozen schema GUARDRAIL: an operator decision is
an operational record, never strict-P3 evidence).

**The §11.1 invariant, restated.** Visibility of the fallback in `run_event_log`
ALONE never keeps certification. The operational log recording that a fallback
happened is NECESSARY but NOT SUFFICIENT; certification is retained ONLY when all
three elements are present AND the downstream `verify-p3` / `verify-lifecycle`
board (run under the unchanged P3 / `strict_p3_core` requirements — ≥3
non-author families, framework.md:18) adjudicates the re-issued plan and the
re-derived trust. A run that shows `fallback_selected` / a cross-boundary
`attempt_succeeded` in `run_event_log` but lacks the `operator_decision` +
re-issued plan is NOT certified.

**Constraints.**
- No cross-write between `run_event_log` and `evidence_receipts` (two-ledger
  wall). The `operator_decision` lives in `run_event_log`; the trust tier lives on
  the receipt, verifier-derived. Neither writes the other.
- Family is the sole strict-P3 cardinality axis: the re-issued plan names the new
  FAMILY; the flow never counts serving_provider / execution_cli / wire_protocol,
  and never parses provider from a model-id.

### 4.5 Component: Resolver-side Q10 (expired / fingerprint-drifted profile)

**Purpose.** Decide what the RESOLVER does when a capability profile is expired or
fingerprint-drifted — and COMPOSE that with the frozen Wave-2 cache-side ruling.

**Files (implementing slice, DEFERRED).**
- MODIFY (Wave-3 RP-3 slice): the resolver's recommendation-ceiling logic.
- No change to the cache write-path or its schema (that is Wave-2 T1, frozen).

**The composition (two orthogonal layers).**

| Layer | Owner | Decision (frozen where noted) |
|---|---|---|
| **Cache-side** | Wave-2 T1 (FROZEN, PR #144) | A stored record is a MISS on `now ≥ body.expiry` OR registry-fingerprint drift. Invalidation is **read-time**, the store is **append-only**, there is **no delete / no restamp**; freshness is by **supersession** (a newer record supersedes an older one). |
| **Resolver-side** | THIS spec (Q10 resolver half) | When a lookup returns stale/absent (a cache MISS) or a drifted profile, the resolver **TIGHTENS the recommendation ceiling to a conservative default** rather than making the route outright UNSELECTABLE. |

**Recommendation (resolver-side Q10).** An expired / fingerprint-drifted profile
**TIGHTENS the recommendation ceiling to a conservative default**; it does NOT, by
itself, make the route unselectable.

*Rationale.* The capability score is advisory input config, never a trust tier
(L1 §4: "the capability score NEVER flows into a trust tier"). A stale profile
therefore cannot legitimately BLOCK a route on evidence grounds — doing so would
smuggle capability data into a selectability gate it has no authority over.
Tightening the ceiling to a conservative default is the honest response: the
resolver still can select the route, but recommends it no higher than the
conservative floor until a fresh profile supersedes the stale one. This composes
cleanly with the cache-side ruling: the cache reports the MISS (read-time,
append-only), and the resolver's conservative-ceiling behavior is what CONSUMES
that miss. **Unselectable is reserved for a genuine hard block** (e.g. the route's
family/provider is harness-blocked → v1.8 provider-limited mode, §4.3), which is a
DIFFERENT condition than a stale profile.

**Constraints.**
- The resolver reads the cache; it never WRITES the cache from the resolver path
  (append-only write-path is Wave-2 T1's, not re-opened here).
- Freshness is by supersession: when a fresh profile is minted, the resolver's
  next lookup sees the superseding record and the ceiling relaxes automatically —
  no delete, no restamp of the stale record.
- The conservative-default ceiling is a RECOMMENDATION ceiling, not an
  `evidence_trust_tier` clamp; it never touches receipt trust.

## 5. Open Questions

| # | Question | Options | Recommendation | Status |
|---|---|---|---|---|
| OQ-1 | Q9: which failure policies ship FIRST? | (a) the five-policy closed set in §4.1; (b) a larger set incl. exponential-backoff retry scheduling; (c) hard-fail + certifying-fallback only | **(a)** — the §4.1 five-policy set is the smallest closed set that represents a real blocked certifying dispatch honestly. Backoff scheduling is a later refinement (advisory timing, not a state-semantics gap). | Recommended; ratify at RP-3 B.1 |
| OQ-2 | Resolver-side Q10: tighten ceiling vs make unselectable? | (a) tighten recommendation ceiling to conservative default; (b) make the route unselectable | **(a)** — a stale profile is advisory data, not an evidence block; making a route unselectable on stale advisory data would give capability data selectability authority it does not have (L1 §4 wall). Unselectable stays reserved for genuine hard blocks (§4.3). | Recommended; ratify at RP-3 B.1 |
| OQ-3 | Does the §4.4 "operator_decision precedes replacement attempt" ordering need to be a verifier-enforced sequence check, or a documented convention? | (a) verifier-enforced (`sequence` ordering asserted by verify-lifecycle/verify-p3); (b) documented convention only | **(a)** — the append-only monotonic `sequence` makes "before" mechanically checkable; a convention-only wall is exactly what v2 exists to eliminate. Named as an acceptance criterion (§6) and RP-3 slice obligation, NOT authored as verifier code here (docs-only). | Recommended; verifier body deferred to RP-3 slice |
| OQ-4 | Does the #124 recovered-substrate path need a NEW `run_event_log` event, or does the existing vocabulary suffice? | (a) reuse existing (`attempt_started` on a new attempt / v1.8 re-adjudication rerun); (b) add a `substrate_recovered` event | **(a)** — recovery is not itself an attempt transition; it is just availability for the NEXT attempt. Adding an event type would reopen a FROZEN contract (halt condition). Existing vocabulary suffices. | Resolved — reuse existing |
| OQ-5 | Where does `estimated_duration` (#122 watchdog input) live, given the frozen `dispatch` object is `additionalProperties:false` with no duration field and §9 forbids adding one? | (a) advisory, operator-local dispatch-intent input consumed at dispatch time — NO run-state field written (RP-3 slice); (b) a persisted run-state field — requires the addendum §7 #123 independent light slice or an L1 `run-state.schema.yaml` amendment (schema-owning authority, NOT this docs-only spec, NOT RP-3) | **(a)** — the watchdog only needs to READ the budget to arm itself and emit `attempt_failed(reason=timeout)`; no persisted structured field is required to represent the failure honestly. This matches #123's "advisory-only, never evidence" posture and keeps this spec inside §9 (no schema/DDL touch). If a durable home is later wanted, field-creation is routed to the #123 light slice / an L1 amendment (option b) — explicitly NOT this spec and NOT RP-3. | Resolved — (a); durable-home authority routed to #123/L1 if ever needed |

All open questions carry a recommendation. OQ-1/OQ-2 are the two RP-3 B.1
ratification points; OQ-4/OQ-5 are resolved in favor of the frozen contracts
(no contract reopen; OQ-5 keeps `estimated_duration` off the frozen schema and
routes any future durable home to the #123 light slice / an L1 amendment).

## 6. Test Strategy

The implementing RP-3 slice must ship the following. This spec NAMES them; it does
not author fixture bytes (docs-only).

**Unit (state-semantics level).**
- A timeout produces `attempt_failed` with `reason=timeout` (not a bespoke event).
- A certifying-boundary fallback HALTS and does not auto-submit a replacement
  before an `operator_decision` exists.
- A resolver lookup returning a stale/drifted profile tightens the recommendation
  ceiling to the conservative default and does NOT mark the route unselectable.
- A chain-participating `retry_scheduled` / `fallback_selected` written WITHOUT
  `dispatch_id` is rejected/flagged by the writer-side dispatch-chain spine check
  (§4.1 spine rule), never silently admitted.
- An `operator_decision` recorded on a DIFFERENT `dispatch_id` than the
  replacement attempt does NOT release the certifying-fallback halt and does NOT
  retain certification (the decision must sit on the SAME `dispatch_id` spine,
  §4.4 element 1).

**Integration (over the run-state store + v1.8 substrate).**
- The full §4.4 flow: `attempt_failed` → `operator_decision` → re-issued plan →
  new `attempt_started` → `route_resolved` (trust re-derived) → success, and
  `verify-p3` adjudicates the re-issued board.
- A died-substrate lifecycle terminating honestly in v1.8 provider-limited mode
  (consume-only; the v1.8 fixtures themselves are untouched).

**Manual / reviewer-verifiable.**
- Reviewer can confirm from `run_event_log` alone that a certifying fallback's
  `operator_decision.sequence` precedes the replacement `attempt_started.sequence`.

**Negative fixtures the implementing slice MUST ship (named here):**

| Fixture | Asserts | Expected outcome |
|---|---|---|
| `certifying-fallback-no-operator-decision` | a cross-boundary certifying fallback with NO `operator_decision` before the replacement attempt | FAILS certification — `run_event_log` visibility alone never keeps certification (§11.1) |
| `certifying-fallback-decision-after-attempt` | an `operator_decision` whose `sequence` is AFTER the replacement `attempt_started.sequence` | FAILS — decision must precede the attempt (§4.4 added strictness) |
| `certifying-fallback-decision-wrong-dispatch-id` | an `operator_decision` recorded on a DIFFERENT `dispatch_id` than the replacement attempt's (wrong spine) — visible in the log but not on the attempt's own `dispatch_id` chain | FAILS — certification NOT retained; the decision must sit on the SAME `dispatch_id` spine as the replacement attempt (§4.4 element 1), and a decision on a different dispatch does not release the halt |
| `certifying-fallback-plan-not-reissued` | operator_decision present but board plan NOT re-issued to the new family | FAILS — `verify-p3` adjudicates the planned (wrong) board |
| `certifying-fallback-ai-authored-pin-no-decision` | the re-issued `model_assignments` names a new cross-family route but there is NO governing operator `operator_decision` (an AI/orchestrator-authored cross-family pin) | FAILS — P14 violation; a cross-family pin is operator-owned and its authority is the `operator_decision` payload, never orchestrator authorship (§4.4 element 2, framework.md P14) |
| `certifying-fallback-trust-carryover` | replacement attempt's trust NOT re-derived (carried over from the failed route) | FAILS — trust must derive from the new attempt's own lineage |
| `stale-profile-unselectable-regression` | resolver marking a route unselectable purely because its profile is stale/drifted | FAILS — must tighten ceiling, not block (Q10 resolver-side) |
| `timeout-bespoke-event-regression` | a timeout recorded as a NEW/bespoke event rather than `attempt_failed(reason=timeout)` | FAILS — timeout reuses the frozen vocabulary |
| `chain-fallback-missing-dispatch-id` | a matrix-valid `fallback_selected` (or `retry_scheduled`) participating in a dispatch-attempt chain but written WITHOUT `dispatch_id` | FAILS — rejected/flagged by the writer-side dispatch-chain spine check (§4.1 spine rule); never silently admitted, so the S1 chain retrieval stays complete and correctly-scoped |

## 7. Migration / Compatibility

- **No breaking changes.** This spec introduces no new event type, no schema
  field, no receipt category. It composes over frozen contracts (W0-L1, v1.8,
  Wave-2 T1).
- **v1.8 backward compatibility preserved.** The #124 recipe CONSUMES v1.8
  provider-limited mode unchanged; every v1.8 manifest / receipt / fixture
  validates exactly as before.
- **Deprecation:** none.
- **Rollback:** because this spec adds no code, "rollback" is not shipping the
  RP-3 slice built against it; nothing to revert in the contract layer. The
  frozen contracts are unaffected by this spec's presence or absence.

## 8. Risk Assessment

**Level: HIGH** (certifying-fallback flow + a strict-P3 soundness invariant).

| Risk | Mitigation | Monitoring |
|---|---|---|
| A certifying fallback silently retains certification without operator approval | §4.4 HALT-first + the `certifying-fallback-no-operator-decision` and `-decision-after-attempt` negative fixtures | `verify-p3` / `verify-lifecycle` over the re-issued plan; the negative fixtures in `verify-all` |
| Trust from a failed route carried onto the replacement attempt | Element 3 (re-derive via `route_trust.py`) + `certifying-fallback-trust-carryover` fixture | receipt-side trust derivation is verifier-owned; fixture pins the regression |
| Stale capability data given selectability authority it lacks | Q10 resolver-side = tighten ceiling, NOT unselectable; `stale-profile-unselectable-regression` fixture | resolver recommendation-ceiling behavior; composition with the frozen cache-side ruling |
| The `--timeout` kill mechanism creeping into this spec's scope | Explicit OUT-of-scope (§2, §9) with `(deferred)` anchor to the separate slice | diff review: this spec's PR is one file + one register row |
| A new event type sneaking in to model died/recovered | OQ-4 resolved to reuse frozen vocabulary; adding an event is a HALT condition | frozen `run-state.schema.yaml` enum is byte-stable; any diff to it is out of this spec's authority |
| Banked receipts re-tiered by a later fallback | §4.4 banked-receipt fate = untouched; historical-receipts-never-restamped wall | wall attestation; no restamp path exists in the two-ledger contract |

**Adversarial note.** The sharpest attack on this spec is: "the fallback is
visible in `run_event_log`, therefore the round is honest, therefore certified."
§4.4 + §11.1 answer it directly — visibility is necessary, never sufficient; the
operator-approval flow + re-issued plan + re-derived trust are what keep
certification, adjudicated by a downstream board under the unchanged P3 /
`strict_p3_core` requirements (≥3 non-author families, framework.md:18).

## 9. Exclusion List

This spec does NOT:

- Author the `--timeout` process-group kill in `dispatch-family-review.sh` — that
  is a SEPARATE Board-C-tier Wave-3 slice (addendum §7 #122 split). Anchor:
  `(deferred)` → this section.
- Add, rename, or remove any `run_event_log` `event_type`, any
  `run-state.schema.yaml` field, or any DDL constraint. The L1 vocabulary is
  frozen and sufficient.
- Author the execution-risk policy schema body (that is S3) or walk the §11.9
  invariant beyond restating it.
- Re-decide the Wave-2 T1 cache-side Q10 semantics (read-time invalidation,
  append-only, no delete/restamp) — it is frozen; this spec composes with it.
- Author the receipt→attempt-chain retrieval contract or crash/partial-state
  recovery (that is S1).
- Modify any v1.8 schema, verifier branch, fixture, or recovery class — v1.8 is
  consumed as-is.
- Change `strict_p3_core` accept/reject meaning; restamp or re-tier any historical
  receipt; count serving_provider / execution_cli / wire_protocol toward
  strict-P3 cardinality; parse provider from a model-id; or pre-bless C5
  scheduling authority.
- Write any `evidence_trust_tier` into `run_event_log` or create any
  cross-ledger write path.

**Files NOT to touch (by the implementing slice or this spec):**
`manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, the strict-P3
enforcement surface — `scripts/_lib/route_trust.py` (trust/`strict_p3_core`
derivation semantics) and `scripts/verify-p3.sh` / `scripts/verify-lifecycle.sh`
(meaning) — the v1.8 schema/verifier/fixtures, and any historical receipt
inventory. (There is no `scripts/_lib/strict_p3_core*` file; strict-P3
acceptance is enforced by `route_trust.py` semantics adjudicated through
`verify-p3` / `verify-lifecycle`.)

## 10. Diagrams

### 10.1 Architecture / Component diagram

Every component below is named in prose (§4.1–§4.5). External dependencies
(frozen contracts consumed, not modified) are drawn with `=====` borders;
internal design components (this spec's obligations on the RP-3 slice) with
`-----` borders.

```
                       v2-wave3-s2 DISPATCH-FAILURE + CERTIFYING-FALLBACK SPEC
                       (docs-only; obligations on the RP-3 implementing slice)

  ┌───────────────────────────── INTERNAL (this spec specifies) ─────────────────────────────┐
  │                                                                                           │
  │  §4.1 Failure-state      §4.2 Watchdog        §4.3 Died/recovered     §4.5 Resolver-side  │
  │  semantics (Q9)          state model          recipe (#124)           Q10 (ceiling)       │
  │       │                    │                    │                       │                 │
  │       └──────────┬─────────┴──────────┬─────────┘                       │                 │
  │                  ▼                     ▼                                 ▼                 │
  │            §4.4 Certifying-fallback flow  ◄──── recommendation ceiling / selectability     │
  │            (operator_decision → re-issued plan → re-derived trust)                        │
  │                  │                                                                        │
  └──────────────────┼────────────────────────────────────────────────────────────────────────┘
                     │ writes operational transitions to
                     ▼
      ╔═══════════════════════════╗        ╔═══════════════════════════╗
      ║  run_event_log (L1, W0-L1)║        ║  route_trust.py (frozen)  ║
      ║  frozen event vocabulary  ║        ║  derives evidence_trust_  ║
      ║  attempt_failed/          ║        ║  tier from the attempt's  ║
      ║  operator_decision/       ║        ║  OWN lineage (element 3)  ║
      ║  fallback_selected/ ...   ║        ╚═══════════════════════════╝
      ╚═════════════╤═════════════╝                     │
                    │  ⊥ TWO-LEDGER WALL (no cross-write)│  tier lives on
                    │                                    ▼  the receipt only
      ╔═════════════╧═════════════╗        ╔═══════════════════════════╗
      ║  evidence_receipts        ║        ║  Wave-2 T1 capability     ║
      ║  (separate ledger;        ║        ║  cache (FROZEN, PR #144): ║
      ║  carries the tier,        ║        ║  read-time invalidation,  ║
      ║  verifier-derived)        ║        ║  append-only, supersession║
      ╚═══════════════════════════╝        ╚═══════════════════════════╝

      ╔═══════════════════════════╗
      ║  v1.8 provider-limited    ║  ◄── §4.3 consumes as-is (honest blocked terminal)
      ║  fallback mode (frozen)   ║
      ╚═══════════════════════════╝

  Legend:  ─── internal (specified here)     ═══ external / frozen (consumed, not modified)
           ⊥  structural wall (no cross-write path)
```

### 10.2 State machine — dispatch attempt with failure + certifying-fallback paths

Error/failure paths shown (not just happy path): timeout, hard-fail, and the
certifying-boundary HALT are all drawn.

```
                         ┌──────────────────┐
              (new attempt_id, same dispatch_id)
                         ▼                  │
   attempt_started ─── route_resolved ─── attempt_submitted
        │                                      │
        │                                      ├──► attempt_succeeded ──► (bank receipt; round continues)
        │                                      │
        │                                      ├──► attempt_failed(reason=hard-fail) ──┐
        │                                      │                                       │
        └──(watchdog overrun)──► attempt_failed(reason=timeout) ──────────────────────┤
                                                                                        │
                                                        ┌───────────────────────────────┘
                                                        ▼
                                          ┌── within-boundary? (same family/provider/tier)
                                          │        │ yes
                                          │        ▼
                                          │   retry_scheduled / fallback_selected
                                          │        │  (loop to a NEW attempt_started)
                                          │        └───────────────► (top)
                                          │
                                          │ no  (crosses family/provider/tier on a CERTIFYING dispatch)
                                          ▼
                                   ┌─────────────────┐
                                   │   HALT          │  resolver does NOT auto-submit
                                   │ (await operator)│  a cross-boundary replacement
                                   └────────┬────────┘
                                            ▼
                              operator_decision  (sequence S1)
                                            │   payload: decided_by, decision, rationale
                                            ▼
                              board-plan re-issued (model_assignments → new family)
                                            ▼
                              new attempt_started (sequence S2 > S1)  ── trust re-derived
                                            │                            (route_trust.py)
                                            ▼
                                   route_resolved → submitted → succeeded/_failed
                                            │
                                            ▼
                    verify-p3 / verify-lifecycle adjudicate the RE-ISSUED board
                    (visibility in run_event_log ALONE never keeps certification — §11.1)

   Terminal-honest branch (substrate dies, no within-boundary replacement, block real):
        attempt_failed(reason=substrate-unavailable) ──► v1.8 provider_limited_fallback
        (NOT strict-P3; honest blocked outcome; §4.3)
```

Diagram/prose reconciliation: every node here (`attempt_started`,
`route_resolved`, `attempt_submitted`, `attempt_succeeded`, `attempt_failed`,
`retry_scheduled`, `fallback_selected`, `operator_decision`, the HALT, the
re-issued plan, the v1.8 terminal) is named in §4.1–§4.4; every §4 component
appears in 10.1. External/frozen nodes are ═══-bordered; internal design is
───-bordered.

## 11. Contract enumeration checklist

For every §-level enum table in this spec, an implementation anchor. Anchors that
are out-of-scope point to §9 with `(deferred)`; anchors on frozen surfaces name
the frozen schema/lib; anchors on this spec's design obligations name the RP-3
slice via `(deferred)`.

| § | Enum value | Anchor kind | Anchor |
|---|---|---|---|
| §4.1 | `attempt_failed` (policy: hard-fail) | schema-field | frozen `run-state.schema.yaml` `event_type` enum (W0-L1) |
| §4.1 | `attempt_failed` reason=`timeout` (policy: timeout) | schema-field + reason-vocab | frozen `event_type=attempt_failed` + free-text `reason` (public value `timeout`) |
| §4.1 | `retry_scheduled` (policy: retry-same-family) | schema-field | frozen `run-state.schema.yaml` `event_type` enum |
| §4.1 | `fallback_selected` (policy: fallback-within-boundary) | schema-field | frozen `run-state.schema.yaml` `event_type` enum |
| §4.1 | `operator_decision` (policy: certifying-fallback) | schema-field | frozen `run-state.schema.yaml` `event_type` + `operator_decision` payload |
| §4.1 | `run_aborted` (policy: hard-fail terminal / no further attempt) | schema-field | frozen `run-state.schema.yaml` `event_type` enum (W0-L1) |
| §4.2 | `estimated_duration` (advisory watchdog input) | deferred | advisory operator-local dispatch-intent input READ by the RP-3 watchdog (§4.2); NO run-state field written; any durable home routed to the addendum §7 #123 light slice / an L1 `run-state.schema.yaml` amendment (OQ-5) — never this spec |
| §4.2 | `reason=timeout` transition | test | negative fixture `timeout-bespoke-event-regression` (§6) |
| §4.3 | `reason=substrate-unavailable` (died) | schema-field + reason-vocab | frozen `attempt_failed` + free-text `reason` |
| §4.3 | v1.8 `provider_limited_fallback` mode (recovered→blocked terminal) | schema-field | frozen v1.8 `fallback_evidence_mode` enum (consume-only) |
| §4.4 | element 1: `operator_decision` payload (`decided_by`,`decision`,`rationale`) | schema-field | frozen `run-state.schema.yaml` `operator_decision` object |
| §4.4 | element 2: re-issued board plan (`model_assignments`) | deferred | in-place re-issue of the affected-phase board manifest's `model_assignments` (the field `verify-p3.sh` / `verify-lifecycle.sh` already read, unchanged); the cross-family route is an **operator-owned pin** (AI-orchestrator may draft; operator approval in the `operator_decision` payload owns it — P14-consistent, framework.md P14); tied to its governing `operator_decision` by the shared `dispatch_id` + `sequence` ordering (§4.4 element 2); no run-state write |
| §4.4 | element 3: re-derived `evidence_trust_tier` | function | frozen `scripts/_lib/route_trust.py` (consume-only) |
| §4.4 | ordering: decision `sequence` precedes replacement `attempt_started` `sequence` | test | acceptance criterion + `certifying-fallback-decision-after-attempt` fixture (§6); verifier body `(deferred)` to RP-3 slice (OQ-3) |
| §4.5 | resolver-side Q10: conservative-default ceiling | deferred | RP-3 slice recommendation-ceiling logic (§9) |
| §4.5 | cache-side: read-time invalidation / append-only / supersession | schema-field | FROZEN Wave-2 T1 (tracker T1 row, PR #144) — consume-only |
| §5 | OQ-1 … OQ-5 | deferred | RP-3 B.1 ratification (OQ-1/OQ-2/OQ-3); OQ-4 resolved (reuse frozen vocab); OQ-5 resolved (advisory operator-local `estimated_duration`; durable home routed to #123/L1) |
| §4.1 | writer-side dispatch-chain spine rule (`retry_scheduled` / `fallback_selected` MUST carry `dispatch_id`+`attempt_id` when chain-participating) | test + deferred | SHARED normative rule (S1 §4.4 depends on it); writer-side check + negative fixture `chain-fallback-missing-dispatch-id` (§6); writer-side enforcement body `(deferred)` to the RP-3 slice — NOT a frozen-schema change |
| §6 | nine negative fixtures | test | RP-3 slice fixture corpus + `verify-all` wiring (§9 `(deferred)`) |

No enum value in this spec lacks an anchor. Every out-of-scope item resolves to a
§9 `(deferred)` anchor or a frozen consume-only surface.

## 12. Helper-divergence disclosure

This spec proposes CONSUMING one existing helper family without introducing it:

| Helper | Extend / Diverge | Rationale |
|---|---|---|
| `scripts/_lib/route_trust.py` (evidence_trust_tier derivation) | **Extend (consume unchanged)** | Addendum §5 element 3 requires the replacement attempt's trust be derived from its OWN lineage via this existing helper. This spec adds NO behavior to `route_trust.py`; it names it as the trust-derivation home the RP-3 slice invokes per-attempt. No divergence: the helper's contract (verifier-derived, never trusted for promotion, never written by run-state) is preserved verbatim. |

No other external helper is wrapped. The v1.8 verifier, the Wave-2 cache
write-path, and `verify-p3.sh` are REFERENCED (consumed as-is) but not wrapped or
extended by this spec, so they need no divergence row.

---

## A.5 Self-review

- **No TBD / placeholder.** [evidence] Every section 1–12 is populated; every open
  question (OQ-1..OQ-5) has an explicit recommendation and status; no "TODO" or
  "TBD" token remains.
- **A dev unfamiliar with the project could implement from this.** [evidence] §4
  names each component's purpose, the frozen contracts it consumes (with exact
  event types / schema fields / lib paths), the CREATE/MODIFY obligations on the
  RP-3 slice, and the concurrency envelope (`single-operator-crash-safe`). §6
  names the exact negative fixtures. **No unimplementable obligation:**
  `estimated_duration` is resolved (§4.2 / OQ-5) as advisory operator-local
  dispatch-intent input the watchdog READS — it is NOT recorded as a run-state
  schema field (the frozen `dispatch` object is `additionalProperties:false` with
  no duration field, and §9 forbids adding one), so §4.2 imposes no obligation
  that §9 prohibits; any durable home is routed to the addendum §7 #123 light
  slice / an L1 amendment, never this spec. §4.4 element 2 names the concrete
  positive path (in-place re-issue of the affected-phase board manifest's
  `model_assignments`, tied to its `operator_decision` by shared `dispatch_id` +
  `sequence`) so the certifying-fallback happy path is as testable as its negative
  fixture.
- **Both diagrams present + pass criteria.** [evidence] §10.1 architecture
  (external ═══ vs internal ───, data-flow arrows, every component in prose) and
  §10.2 state machine (timeout / hard-fail / certifying-boundary HALT error paths
  shown, not just happy path). Prose↔diagram reconciliation stated after 10.2.
- **Every open question has a recommendation.** [evidence] §5 table — all five
  carry a recommendation; OQ-4 and OQ-5 resolved, OQ-1/2/3
  recommended-pending-ratify.
- **Every referenced file path exists (or is flagged CREATE).** [evidence]
  `manifest/run-state.schema.yaml`, `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md`,
  `docs/specs/v1.8-provider-limited-fallback-spec.md`, `docs/v2/v2-addendum-1-post-wave-1.md`,
  `scripts/_lib/route_trust.py`, `scripts/verify-p3.sh`, `scripts/verify-lifecycle.sh`,
  and the tracker T1 row all EXIST (read during authoring). The strict-P3
  enforcement surface is named by its REAL files — `route_trust.py` semantics
  adjudicated through `verify-p3` / `verify-lifecycle` (there is no
  `scripts/_lib/strict_p3_core*` file; §9 corrected). The only CREATE is this spec
  file itself; all RP-3 slice files are explicitly flagged DEFERRED/CREATE-by-slice.
- **Quorum / P3 floor stated correctly.** [evidence] Both downstream-board
  citations (§4.4 §11.1 restatement, §8 adversarial note) cite the UNCHANGED P3 /
  `strict_p3_core` requirement — ≥3 non-author families (framework.md:18) — never
  "≥2". This spec does not change `strict_p3_core` accept/reject meaning; it cites
  the frozen floor.
- **P14 preserved on the cross-family pin.** [evidence] §4.4 element 2 (+ its §11
  anchor and the `certifying-fallback-ai-authored-pin-no-decision` fixture) states
  the re-issued `model_assignments` cross-family route is an OPERATOR-OWNED pin: an
  AI-orchestrator may DRAFT the plan, but the cross-family selection's authority is
  the operator's approval in the `operator_decision` payload, not orchestrator
  authorship — consistent with framework.md P14 (no orchestrator, any family, pins
  another family's model; operator-owned pins are distinguishable from AI-authored
  literal pins).
- **Writer-side dispatch-chain spine rule stated (SHARED with S1).** [evidence]
  §4.1 states, with substance identical to S1's §4.4, that any chain-participating
  `retry_scheduled` / `fallback_selected` MUST carry `dispatch_id`+`attempt_id`
  (writer-side tightening only, NOT a frozen-schema change); the §4.1 machine emits
  them on-spine; the `chain-fallback-missing-dispatch-id` negative fixture (§6) and
  the §11 anchor row back it. Plus the wrong-spine
  `certifying-fallback-decision-wrong-dispatch-id` fixture (§6) proves an
  `operator_decision` on a DIFFERENT `dispatch_id` does not retain certification.
- **Honest risk assessment defensible under adversarial review.** [evidence] §8
  names the sharpest attack (visibility-implies-certified) and answers it via
  §4.4 + §11.1; the HIGH level is not softened; every risk has a mitigation AND a
  monitoring line.
