---
id: v2-wave3-s1-recovery-retrieval-spec
deliverable_id: v2-wave3-s1-recovery-retrieval-spec
role: spec-author
family: anthropic
version: 1.0
status: draft-for-review
---

# Spec v1.0 — v2-wave3-s1-recovery-retrieval-spec

## 1. Overview

**What this delivers.** This is the Board-A input contract for **C3** (the
run-state recovery/retrieval slice; issue closures **#88 / #89 / #93** build
against it). It specifies four things, all *behavioral*, all layered on the
**already-frozen** W0-L1 run-state store and its Wave-1 engine
(`scripts/_lib/run_state_store.py`, `manifest/run-state.schema.yaml`,
`manifest/run-state.ddl.sql`, `manifest/run-state.triggers.sql`):

1. **Crash / partial-state semantics** — what a *valid* store looks like after
   a run that died mid-write, which per-run states are **recoverable** vs
   **terminal**, and the recovery rule for each.
2. **Forced-cancel semantics** (operator kill) — the exact `run_event_log`
   event vocabulary a cancel writes, the final states it must land, with
   append-only discipline preserved (no deletes, no restamps).
3. **`verify-all` posture over a partial-state store** — what verifiers may
   *legitimately* report over an incomplete store, and the rule that a partial
   store **never yields a silent green**.
4. **Receipt → attempt-chain retrieval contract** — **READ-ONLY**: given a
   receipt plus its `route_resolution_sha256`, how the full ordered
   dispatch-attempt / fallback chain under the parent dispatch is retrieved from
   `run_event_log`.

**Target version.** No new schema/contract version. This spec adds **no**
column, **no** event type, **no** write path, and **no** trigger. It defines a
*recovery classifier* and a *read-only retrieval* that sit on top of the frozen
v1.13-era run-state store. The implementing C3 slice adopts the store's existing
`schema_version = 1`.

**Theme.** Durable-state correctness: making a crash-interrupted store
*honestly readable* — recoverable where the append-only ledger already tells the
truth, terminal where it does not — without ever re-writing, re-stamping, or
back-filling history.

**Risk level.** **Medium.** The retrieval and recovery-classifier logic is
read-only and additive, but it is *state-integrity-adjacent*: an over-eager
"recovery" that mutated or back-filled the ledger, or a retrieval that
mis-orders the attempt chain, would corrupt the evidence the whole framework
rests on. The design is fail-closed and non-mutating by construction (§8).

## 2. Scope

### In scope

- [x] **Crash / partial-state classification.** A precise definition of a
  *valid partial store*: a store whose committed rows satisfy every frozen
  structural invariant (FK spine, `STRICT` typing, `UNIQUE(run_id, sequence)`
  gap-free ordering, `next_sequence == count(events for run)`) but whose latest
  run has **not** reached a run-terminal event.
- [x] **Per-run recovery-state classifier.** A read-only function of the
  committed `run_event_log` (attempt terminality is read from the attempt-scoped
  terminal **events** — `attempt_succeeded` / `attempt_failed` / attempt-scoped
  `cancelled` — never from a post-insert mutation of `attempts.terminal_status`,
  which the frozen engine sets once at `add_attempt` INSERT and can never change;
  see §4.1) that assigns each run exactly one recovery state: `clean-terminal`,
  `recoverable-open`, `recoverable-interrupted-attempt`, or
  `terminal-unrecoverable`, with the recovery rule for each.
- [x] **Forced-cancel (operator kill) semantics.** The exact ordered
  `run_event_log` events a cancel appends — the attempt-scoped `cancelled`
  **event** that expresses the attempt's terminal outcome, and exactly one
  run-terminal `cancelled` / `run_aborted` event — and the append-only discipline
  it preserves (no attempt-row mutation; terminality lives in the event ledger,
  see §4.2).
- [x] **`verify-all` posture over a partial-state store.** A named verifier
  behavior (`verify-run-state.sh` extension) that distinguishes *structurally
  valid but operationally incomplete* from *structurally corrupt*, and the rule
  that an incomplete store is **reported**, never silently passed.
- [x] **Receipt → attempt-chain retrieval contract (read-only).** Given a
  receipt's `route_resolution_sha256`, the deterministic, ordered reconstruction
  of the dispatch-attempt / fallback / retry chain under the parent
  `dispatch_id` from `run_event_log`.

### Out of scope (with rationale)

- [ ] **The Wave-2 capability-cache store recovery.** The Wave-2 T1 capability
  cache is a **SEPARATE standalone content-addressed FILE store** under
  `.llm-dev/capability-cache/` + an append-only index (the B.1-ratified
  persistence deviation; `docs/v2/trackers/implementation.md` T1 row), **NOT**
  the C1 SQLite run-state store this spec governs. Its recovery is **out of
  scope** here — see §2.1 for the one-paragraph rationale.
- [ ] **Any engine / store write-path change.** This spec adds no writer, no
  new gated method, no new event type, no trigger, no column. Forced-cancel is
  specified purely as a *sequence of existing appends*; recovery and retrieval
  are read-only. (No frozen contract is edited — that is a §11-wall matter, §9.)
- [ ] **Dispatch failure policy, watchdog timeout semantics, certifying
  fallback.** Those are **S2** (`v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec`).
  This spec *retrieves and classifies* fallback/retry events that S2's policy
  emits; it does not decide *when* they are emitted.
- [ ] **Execution-risk policy schema.** That is **S3**. `execution_policy` is
  read here only as an opaque already-validated blob on a resolution.
- [ ] **The formal VSM state×event→state transition table.** That is **S4**
  (Wave 4). This spec's recovery classifier is a *coarse recovery partition* of
  the existing committed ledger, not the formal transition machine.
- [ ] **Restamping, back-filling, or repairing history.** Recovery **never**
  writes into `run_event_log` / `route_resolutions` to "fix" a partial store.
  Any forward progress after recovery is a *new* append under the existing CAS
  discipline, authored by the runtime, not by this recovery step.

### 2.1 Scope edge — the Wave-2 capability cache is OUT OF SCOPE

The Wave-2 T1 capability cache is a **standalone content-addressed file store**
(`.llm-dev/capability-cache/` + an append-only index), B.1-ratified as a
persistence deviation *specifically because it is NOT the C1 SQLite store* — the
frozen `capability_record_ref` remains the only advisory L1→L3 bridge, and the
cache never becomes run-state. Its recovery discipline is therefore **already
self-contained and different in kind**: it is content-addressed files with
read-time invalidation (Q10: miss on `now ≥ body.expiry` OR registry-fingerprint
drift; append-only, no delete/restamp), so a crash mid-write leaves either a
complete content-addressed file (addressable, valid) or an incomplete one
(un-addressable, ignored on the next read) — there is no partial-*transaction*
recovery question the way the SQLite `run_event_log` sequence has. Folding the
cache into this spec would (a) conflate two stores the B.1 board deliberately
separated and (b) import a recovery model (read-time invalidation) that is
inapplicable to the append-only operational ledger. S1 therefore names the
capability-cache store **out of scope** and defers to its own T1-ratified
recovery discipline.

## 3. Dependencies

**Prerequisites (all already merged / frozen — this spec consumes, does not
author them):**

| Prerequisite | Where | Why S1 needs it |
|---|---|---|
| W0-L1 run-state contract | `docs/v2/specs/v2-wave0-l1-run-state-contract-spec.md`; `manifest/run-state.schema.yaml`; `manifest/run-state.ddl.sql` | The object model, FK spine, append-only ordering, event-type matrix, and the two-ledger wall the recovery classifier and retrieval read over. |
| C1 run-state engine (merged) | `scripts/_lib/run_state_store.py`; `manifest/run-state.triggers.sql` | The gated read API — the public `events(run_id)` and `shadow_projection(run_id)` methods and the store's already-bound read-only SELECT accessor `_ro` (`run_state_store.py` binds `self._ro`, used for the by-hash `route_resolutions` lookup in §4.4) — plus the `attempts_no_update` immutability trigger and the CAS trigger that guarantees `next_sequence == count(committed events)` — the recovery anchor. |
| W0-L4 receipt↔resolution binding | `docs/v2/specs/v2-wave0-l4-receipt-resolution-binding-spec.md`; `manifest/lifecycle-receipt-inventory.schema.yaml` | The receipt's `route_resolution_sha256` field — the retrieval contract's *entry key* — and the dangling-hash / no-restamp policy the retrieval must honor. |
| Deferred-spec register row (S1) | `docs/v2/trackers/implementation.md` "Deferred-spec register (S1–S5)"; `docs/v2/v2-addendum-1-post-wave-1.md` §8 | S1's charter and freeze-before-consume ordering (freeze before C3 branches). |

**Blockers + mitigations:**

- **Blocker:** the frozen store's raw-`sqlite3.connect()` residual (Wave-1
  residual register; addendum §7 #125). **Mitigation:** irrelevant to S1 — this
  spec adds *no* write path and reaches the store only through its existing
  read-only surface; it neither depends on nor mitigates that residual.
- **Blocker:** S2's fallback/retry emission is not yet frozen. **Mitigation:**
  S1 defines retrieval over the *existing frozen* fallback/retry event types
  (`retry_scheduled`, `fallback_selected`) whose vocabulary is already in the
  schema; it does not require S2's policy to be settled to specify how those
  events are *read back* in order.

## 4. Technical Design

> **Docs-only note.** This spec SPECIFIES behavior; it implements nothing. The
> "files" below describe what the **implementing C3 slice** will CREATE/MODIFY
> against this frozen spec. **This PR's own diff creates only this spec file plus
> its one register-row edit** — implementation is deferred to the C3 slice.

The design has four components. Concurrency/locking envelope for the whole
component set: **`single-operator-crash-safe`** — the run-state store is a
single-connection, single-writer engine (one closured `sqlite3` connection per
`RunStateStore`); recovery and retrieval are *read-only* over a store no writer
is concurrently mutating. This spec makes **no multi-writer mutual-exclusion
claim** and does not widen crash-safety into a concurrent-writer guarantee.

### 4.1 Component: partial-state validity + recovery classifier (read-only)

**Purpose.** Given a run-state store, decide for each run whether it is
recoverable and how, using only committed rows — never mutating anything.

**Files (implementing C3 slice).**
- CREATE: `scripts/_lib/run_state_recovery.py` (read-only classifier module;
  imports `run_state_store` READ-ONLY for its existing read API).
- MODIFY: none of the frozen contract files. (No schema/DDL/trigger/engine
  edit — see §9.)

**Approach.**

1. **Valid-partial predicate.** A store is a *valid partial store* iff every
   committed row already satisfies the frozen structural invariants — FK spine
   intact, `STRICT` typing, `UNIQUE(run_id, sequence)` gap-free with
   `next_sequence == count(events for that run)`, event-type required-field
   matrix satisfied — AND at least one run has **not** reached a run-terminal
   event. Structural corruption (a gap, an FK break, a missing matrix field) is
   **not** "partial"; it is **corrupt** and classified `terminal-unrecoverable`
   (§4.3 reports it; recovery never "repairs" it).

2. **Recovery anchor.** Because the CAS trigger advances `runs.next_sequence`
   in the *same* transaction as each event INSERT, and each gated write commits
   atomically, the store's committed prefix is always a *consistent* prefix of
   the intended history: a crash truncates at a transaction boundary, never
   mid-row. `next_sequence` is therefore the authoritative "how far did this run
   get" cursor.

3. **Per-run recovery state.** The classifier reads a run's ordered events
   (via the engine's existing read API) and assigns exactly one recovery state
   (the enum in §4.1.1). The last event's `event_type` and the
   **presence/absence of per-attempt terminal events** in `run_event_log`
   (`attempt_succeeded` / `attempt_failed` / attempt-scoped `cancelled`) drive
   the decision. Attempt terminality is read **from the event ledger, not from
   `attempts.terminal_status`**: the frozen engine sets `terminal_status` exactly
   once, at `add_attempt` INSERT (`run_state_store.py` `add_attempt`, INSERT-only,
   default `None`), and the frozen `attempts_no_update` trigger
   (`run-state.triggers.sql`, "GLM-004" — a direct
   `UPDATE attempts SET terminal_status=…` `RAISE(ABORT)`s) makes it **immutable
   after insert**. An attempt inserted `None` therefore stays `None` for its whole
   life; its terminal outcome is expressed **solely** by an attempt-scoped
   terminal event. (An attempt whose outcome was known at insert time MAY carry a
   non-null `terminal_status`, but the classifier does not depend on that: the
   authoritative terminality signal is always the event.)

**Constraints.**
- Read-only: the classifier obtains data only through the store's existing
  read surface; it holds no writable handle.
- Deterministic: the same committed store always yields the same classification.
- Fail-closed: an ambiguous or structurally-broken run is classified toward the
  **more terminal** state, never optimistically "recovered".

#### 4.1.1 Recovery-state enum (per run)

| Recovery state | Committed-ledger condition | Recoverable? | Recovery rule |
|---|---|---|---|
| `clean-terminal` | Last event is a run-terminal event (`run_completed`, `run_aborted`, or a run-scoped `cancelled`); every attempt under the run has an attempt-scoped terminal **event** (`attempt_succeeded` / `attempt_failed` / attempt-scoped `cancelled`) in `run_event_log`. | n/a (already done) | No action. The run is complete; readers consume it as-is. |
| `recoverable-open` | No run-terminal event yet, and no attempt is mid-flight (every started attempt reached `attempt_succeeded` / `attempt_failed`, or none started since the last dispatch). | **Yes** | The runtime MAY resume by *appending new events* under the existing CAS discipline (next `sequence == next_sequence`). Recovery itself writes nothing. |
| `recoverable-interrupted-attempt` | An attempt has `attempt_started` (and possibly `attempt_submitted`) but **no** `attempt_succeeded` / `attempt_failed` / `cancelled`, and no run-terminal event. | **Yes** | The interrupted attempt is treated as **non-terminal-unknown**: the runtime MUST NOT restamp it. Forward progress mints a **NEW** `attempt_id` (retry/fallback) per the frozen "every resubmission is a new attempt" rule; the interrupted attempt remains a permanent, un-restamped record. |
| `terminal-unrecoverable` | Structural corruption detected (sequence gap, FK break, matrix-field missing, `next_sequence` mismatch) OR a run-terminal event is present but attempts are internally inconsistent with it. | **No** | The run is **quarantined for operator inspection**, not auto-repaired. `verify-all` reports it (§4.3). Recovery writes nothing. |

**Observable acceptance criteria (§4.1):**
- Over a store where the newest run's last event is `attempt_submitted` (no
  success/failure), classification is `recoverable-interrupted-attempt` and no
  row in the store is added, updated, or deleted by the classifier.
- Over a store whose newest run ends at `run_completed`, classification is
  `clean-terminal`.
- Over a store with a deliberate `sequence` gap, classification is
  `terminal-unrecoverable` and the classifier reports the gap rather than
  papering over it.
- Re-running the classifier over the same committed store yields byte-identical
  output (determinism), and the store's row count / content is unchanged after
  classification (read-only proof).

### 4.2 Component: forced-cancel (operator kill) semantics

**Purpose.** Define exactly what an operator-initiated kill records, using only
existing event types and existing gated appends — no new write path.

**Files (implementing C3 slice).**
- MODIFY (behavioral, in the C3 dispatch/lifecycle runtime that owns the kill
  path): emit the cancel event sequence below through the store's existing
  `append_event` gated API.
- CREATE: negative + positive fixtures (see §6). No frozen-contract edit.

**Approach — the cancel append sequence.** A forced cancel is a *forward
append*, never a rewrite. In order:

1. **(Optional, if the kill is an operator decision needing a record)** append
   `operator_decision` carrying the structured `operator_decision` payload
   (`decided_by`, `decision = "force-cancel"`, optional `rationale`). This is
   the existing operator-decision event; its blob is Gate-3 scanned and carries
   **no** trust tier (two-ledger wall).
2. For each **in-flight** attempt (an attempt with `attempt_started` /
   `attempt_submitted` but no terminal event), append an attempt-scoped
   `cancelled` **event** naming that attempt's `dispatch_id` + `attempt_id`. This
   `cancelled` event **is** the attempt's terminal outcome — it is recorded in
   `run_event_log`, **not** by mutating the attempt row. The engine sets
   `attempts.terminal_status` only at `add_attempt` INSERT and the frozen
   `attempts_no_update` trigger (`run-state.triggers.sql`, "GLM-004")
   `RAISE(ABORT)`s any post-insert change, so an in-flight attempt inserted with
   `terminal_status = None` **keeps** `None`; there is no engine method that
   restamps it to `cancelled`, and this spec adds none. A **new** attempt row is
   *not* minted for a cancel — cancel is the terminal outcome of the existing
   in-flight attempt, expressed by the attempt-scoped `cancelled` event, not by a
   resubmission or a row mutation.
3. Append a **run-terminal** event: `cancelled` at run scope (operator kill of
   the run) or `run_aborted` (kill that abandons the run without an orderly
   cancel). Exactly one run-terminal event closes the run.

**Append-only discipline preserved.** No step deletes or updates a prior event
or attempt row. The attempt's terminal outcome is recorded **as an
attempt-scoped `cancelled` event appended to `run_event_log`** — the frozen
engine never restamps `attempts.terminal_status` after INSERT, and the frozen
triggers (`run-state.triggers.sql`: `attempts_no_update` / `attempts_no_delete`,
`run_event_log` no-DELETE, `dispatches_no_update` / `dispatches_no_delete`)
`RAISE(ABORT)` on any `UPDATE`/`DELETE` of `attempts`, `run_event_log`, or
`route_resolutions`. Cancel therefore touches the attempt table not at all; it is
purely a forward append to the event ledger. The cancel sequence claims the next
monotonic `sequence` values under CAS; a concurrent appender losing CAS is the
existing fail-closed path.

**Constraints.**
- Uses only the frozen event-type enum values (`operator_decision`,
  `cancelled`, `run_aborted`) — this spec adds **no** event type.
- `cancelled` at run scope and `cancelled` at attempt scope are the **same**
  event type distinguished by whether the attempt spine
  (`dispatch_id` + `attempt_id`) is present — consistent with the frozen §3.1
  matrix (attempt-scoped events require `dispatch_id` + `attempt_id`; a bare
  run-scoped `cancelled` carries only the base required set).
- Concurrency/locking envelope: **`single-operator-crash-safe`** — the cancel is
  a serial append sequence by the single writer; if the process is killed
  *between* steps, the store is left in a valid partial state whose recovery
  state (§4.1) is `recoverable-interrupted-attempt` or `recoverable-open` and
  can be re-driven forward. No multi-writer guarantee.

**Observable acceptance criteria (§4.2):**
- A forced cancel of a run with one in-flight attempt appends, in order, an
  attempt-scoped `cancelled` event (the attempt's terminal outcome is recorded in
  `run_event_log`; the attempt row is not touched, and `terminal_status` remains
  whatever was set at INSERT) and exactly one run-terminal event (`cancelled` or
  `run_aborted`); no prior event or attempt row is deleted or modified.
- Attempting to cancel by *deleting* the in-flight attempt or by *updating* an
  attempt row (e.g. restamping `terminal_status` to `cancelled`) is rejected by
  the frozen append-only triggers (`attempts_no_update` / `attempts_no_delete`);
  the negative fixture proves the wall still fires.
- After a completed forced cancel, the run classifies `clean-terminal` (§4.1).

### 4.3 Component: `verify-all` posture over a partial-state store

**Purpose.** Ensure `verify-all` over an incomplete store reports the truth —
never a silent green, never a false red for a *legitimately* partial store.

**Files (implementing C3 slice).**
- MODIFY: `scripts/verify-run-state.sh` (the existing run-state verifier) to add
  a **partial-state posture** check that consumes the §4.1 classifier. (This
  spec does NOT edit the verifier — the C3 slice does, against this frozen spec.)
- `scripts/verify-all.sh` continues to invoke `verify-run-state.sh`; no change
  to its aggregation contract.

**Approach — the three verdicts.** Over any store, `verify-run-state.sh`
resolves to exactly one posture:

| Posture | Condition | Exit disposition |
|---|---|---|
| **PASS (complete)** | Store is structurally valid AND every run is `clean-terminal`. | Green. |
| **REPORTED-PARTIAL** | Store is structurally valid but at least one run is `recoverable-open` / `recoverable-interrupted-attempt` (a legitimately incomplete store). | **Not silently green** — emits an explicit partial-state report line naming the run(s) and their recovery state; disposition is a distinct *reported-incomplete* signal, not an unqualified PASS. |
| **FAIL (corrupt)** | Store is structurally corrupt OR any run is `terminal-unrecoverable`. | Red / non-zero. |

**Invocation contract (how the posture check receives a store and enumerates
runs).** The *existing* `verify-run-state.sh` today validates only fixed
artifacts — it parses `manifest/run-state.schema.yaml`, loads
`manifest/run-state.ddl.sql` + `run-state.triggers.sql` into `sqlite3 :memory:`,
and runs a fixed set of Board-A python fixtures; **it takes no live-store path
argument and has no per-run iteration surface.** The C3 slice's partial-state
posture check therefore adds its own entry point: it runs the §4.1 classifier
over a **dedicated posture fixture-store the C3 slice ships** (the recommended
default — a committed set of small SQLite stores under `examples/`, one per
posture: complete, partial, corrupt) enumerated by opening each fixture store
read-only and iterating its runs via the engine's existing `events(run_id)` read
API over the run set (the runs the store's committed `runs` rows name). Whether
the check *additionally* accepts an operator-supplied store-path argument (so an
operator can point it at a real interrupted store) is the reporting-channel
detail deferred to Board A as **Q4** (§5); the frozen-fixture path above satisfies
the no-silent-green acceptance criteria without requiring any argument surface the
current verifier lacks. Either way the check is **read-only** — it opens the
store(s) through the existing read surface and writes nothing.

**The no-silent-green rule.** A partial store **never** resolves to an
unqualified PASS. The verifier must surface the partial runs explicitly; a
consumer reading the verifier output can always distinguish "complete and
verified" from "structurally valid but operationally incomplete". This is the
central invariant of §4.3: *incompleteness is reported, corruption fails, only
completeness passes.*

**Constraints.**
- The partial-state posture is **derived from the committed store only**; the
  verifier writes nothing (read-only, consistent with the two-ledger wall — a
  verifier never mutates run-state or receipts).
- The verifier reports at run granularity so an operator can act per run.

**Observable acceptance criteria (§4.3):**
- Running the run-state verifier over a structurally valid store with one
  `recoverable-interrupted-attempt` run yields a **REPORTED-PARTIAL** posture
  that names the run and its recovery state — not an unqualified green.
- Running it over a store with a `sequence` gap yields **FAIL**.
- Running it over a fully `clean-terminal` store yields **PASS**.
- A partial store can never produce the same verifier disposition as a complete
  one (no-silent-green).

### 4.4 Component: receipt → attempt-chain retrieval contract (read-only)

**Purpose.** Given a receipt and its `route_resolution_sha256`, deterministically
reconstruct the ordered dispatch-attempt / fallback / retry chain under the
parent dispatch — read-only, no engine change, no new write path.

**Files (implementing C3 slice).**
- CREATE: `scripts/_lib/run_state_retrieval.py` (read-only retrieval helper;
  imports `run_state_store` READ-ONLY for its existing read API).
- MODIFY: none of the frozen contract files.

**Approach — the retrieval walk.** The entry key is the receipt's
`route_resolution_sha256` (the L4 content-addressed binding; the receipt copies
it verbatim and never recomputes it):

1. **Resolve the resolution.** Look up the `route_resolutions` row whose
   `route_resolution_sha256` (the row's content-addressed PK) equals the
   receipt's value. **Read path:** the store exposes no public
   read-a-resolution-by-hash method, so this is a single ordered `SELECT` over
   `route_resolutions` issued through the store's **existing bound read-only SELECT
   accessor** (`RunStateStore._ro` — the narrow, closure-scoped read primitive the
   engine already binds for exactly this kind of read; see §12). The C3 slice adds
   **no** new public store method: it consumes `_ro` as-is. If the row is
   **absent**, the binding is **dangling** — honor the L4 dangling-hash policy:
   retrieval returns an explicit *unresolved* result (a WARNING-class empty
   chain), never a hard failure, and **never** restamps or rewrites the receipt
   (SC-7). A dangling or even forged hash changes **no** strict-P3 verdict (§8; L4
   §1.2 tamper invariant).
2. **Find the parent dispatch.** From the resolved row read its spine tuple
   `(run_id, dispatch_id, attempt_id)` (the denormalized FK spine every
   `route_resolutions` row carries). The parent dispatch is `dispatch_id`
   within `run_id`.
3. **Retrieve the ordered chain.** Read the run's events via the **public
   `events(run_id)`** read method (which returns every `run_event_log` row for the
   run **already ordered by `sequence`**), then **filter to `dispatch_id` in
   Python**. `events(run_id)` filters by `run_id` only, so the `(run_id,
   dispatch_id)` narrowing is a Python predicate over the already-ordered result —
   **not** a new store query method. (Equivalently the C3 slice MAY issue one
   `(run_id, dispatch_id)`-filtered ordered `SELECT` through the same `_ro`
   accessor used in step 1; both are read-only and add no public method. The
   `events(run_id)` + Python-filter path is the recommended default because it
   leans on a public method and keeps the filter obvious.) The chain is every
   attempt-scoped and dispatch-scoped event under that dispatch:
   `dispatch_created`, then per attempt `attempt_started` → `route_resolved` →
   `attempt_submitted` → `attempt_succeeded` / `attempt_failed`, interleaved with
   `retry_scheduled` / `fallback_selected` transitions. Sequence order **is** the
   authoritative chain order — no reconstruction heuristic is needed or permitted.
4. **Return.** An ordered list of `(sequence, event_type, dispatch_id,
   attempt_id, route_resolution_id)` projections — the same read-only projection
   *shape* the existing `shadow_projection` emits. Retrieval builds this shape in
   its own module from the `events(run_id)` rows it filtered in step 3 (it does
   **not** need to call `shadow_projection`, which is per-run and unfiltered);
   reusing the shape keeps the return contract identical to the store's shadow
   projection. The result is the ordered attempt/fallback chain; the caller sees
   exactly which attempts fell back to which, in order.

**Constraints.**
- **Read-only, no new write path, no new store method.** Retrieval never
  appends, never mutates, and holds no writable handle. It reaches the store only
  through the store's **existing** read surface — the public `events(run_id)`
  method (Python-filtered by `dispatch_id`) plus the store's already-bound
  read-only SELECT accessor (`_ro`) for the by-hash `route_resolutions` lookup. It
  adds **no** new public read method to `run_state_store.py` (adding one would be
  a store engine change and is out of scope — §9).
- **Route profiles / run-state never become receipt evidence.** Retrieval reads
  run-state to *answer a query about* a receipt; it does not promote run-state
  into the evidence ledger, and it raises no `evidence_trust_tier` (§8; §11
  walls).
- **Ordering authority is `sequence`.** The gap-free monotonic `sequence` is the
  sole chain order; retrieval does not infer order from timestamps or ids.
- Concurrency/locking envelope: **`no-shared-state`** — retrieval is a pure
  read over a committed store; it shares no mutable state with any writer.

**Observable acceptance criteria (§4.4):**
- Given a receipt whose `route_resolution_sha256` resolves to a resolution under
  a dispatch with three attempts (two `attempt_failed` + one `attempt_succeeded`,
  interleaved with `fallback_selected`), retrieval returns those events in
  `sequence` order, showing the fallback chain, with no store mutation.
- Given a receipt with a well-formed but unresolvable `route_resolution_sha256`,
  retrieval returns an explicit *unresolved / dangling* result (WARNING-class),
  not a hard error, and the receipt is not modified (no-restamp).
- Retrieval over the same committed store is deterministic and read-only
  (row count unchanged).
- A receipt binds to the chain **only** by `route_resolution_sha256` content,
  never by `run_id` string equality (L4 §4 naming-collision rule).

## 5. Open Questions

| # | Question | Options | Recommendation | Status |
|---|---|---|---|---|
| Q1 | Should `verify-all`'s REPORTED-PARTIAL posture use a **distinct exit code** or a same-exit annotated report? | (a) distinct non-PASS/non-FAIL exit code; (b) PASS-with-explicit-report line; (c) fail. | **(b)** annotated report at run granularity: a legitimately partial store is not a build failure, but it must be *loud* — the no-silent-green rule (§4.3) is satisfied by an explicit report line, and a distinct exit code risks breaking existing `verify-all` aggregation contracts. C3 board confirms the exact reporting channel. | Recommended; resolve at Board A (C3). |
| Q2 | On `recoverable-interrupted-attempt`, does the runtime resume the **same dispatch** with a new attempt, or open a new dispatch? | (a) new attempt under same `dispatch_id`; (b) new `dispatch_id`. | **(a)** — the frozen model is "a dispatch may spawn multiple attempts; every resubmission mints a NEW `attempt_id`". Resuming under the same `dispatch_id` with a new `attempt_id` is the contract-native path; a new dispatch would lose the fallback-chain linkage retrieval (§4.4) depends on. The *policy* of when to retry vs. abandon is **S2**, not S1. | Recommended; S1 fixes the *shape* (same dispatch, new attempt), S2 owns the *policy*. |
| Q3 | Should retrieval expose **cross-dispatch** fallback (a fallback that spawned a new dispatch), or only within-dispatch? | (a) within parent `dispatch_id` only; (b) follow cross-dispatch fallback edges. | **(a)** for S1 — the charter is "the chain under the **parent dispatch**". Cross-dispatch fallback linkage (if S2 introduces it) is a follow-on retrieval extension, not S1's scope. Keeps the read deterministic and bounded. | Recommended; revisit if S2 defines cross-dispatch fallback. |
| Q4 | How does the §4.3 posture check **receive the store(s) under test**, given the existing `verify-run-state.sh` takes no store-path argument and iterates no runs? | (a) C3 ships dedicated per-posture fixture-stores under `examples/` and the check iterates their runs read-only (no new argument surface); (b) the check *additionally* accepts an operator-supplied `--store <path>` argument to point at a real interrupted store; (c) both. | **(a)** as the mandatory path that satisfies the no-silent-green acceptance criteria without touching the current verifier's argument contract; **(c)** is the recommended eventual shape (add the optional operator store-path on top of the fixture path) but the operator-path detail is Board A's reporting-channel call. Either way the check is read-only and adds no store engine change. | Recommended; resolve at Board A (C3) alongside Q1. |

All open questions carry a recommendation; all are resolvable before Phase B
closes (Board A / S2 coordination), none require changing a frozen contract or a
§11 wall.

## 6. Test Strategy

Reviewers verify coverage against these; the **implementing C3 slice ships the
fixtures** (this spec ships none — docs-only).

**Unit (recovery classifier, §4.1):**
- Positive: `clean-terminal`, `recoverable-open`,
  `recoverable-interrupted-attempt` each classified correctly from a
  purpose-built committed store.
- Determinism: same store → same classification twice.
- Read-only: assert store row count/content unchanged after classification.

**Unit (retrieval, §4.4):**
- Positive: a dispatch with a multi-attempt fallback chain returns events in
  `sequence` order.
- Content-binding: retrieval keys on `route_resolution_sha256`, not `run_id`.

**Integration (`verify-all` posture, §4.3):**
- Complete store → PASS; partial store → REPORTED-PARTIAL (names the run);
  corrupt store → FAIL.

**Manual:**
- Operator runs the retrieval helper against a real interrupted store and reads
  the ordered attempt chain for a known receipt.

**Negative fixtures the implementing slice MUST ship:**
1. **`sequence`-gap store** → classifier `terminal-unrecoverable`; verifier FAIL
   (proves a gap is never silently recovered).
2. **Silent-green guard** → a structurally valid but operationally *incomplete*
   store MUST NOT produce an unqualified PASS (proves the no-silent-green rule).
3. **Restamp-attempt guard** → attempting to "recover" by UPDATE/DELETE of an
   attempt or event is rejected by the frozen append-only triggers (proves
   recovery never rewrites history).
4. **Dangling-hash retrieval** → a receipt with an unresolvable
   `route_resolution_sha256` yields a WARNING-class unresolved result, no hard
   failure, receipt unmodified (proves L4 dangling-hash + no-restamp).
5. **Tamper-invariant guard** → a forged `route_resolution_sha256` on a receipt
   changes **no** strict-P3 verdict (proves run-state never feeds strict-P3).

## 7. Migration / Compatibility

- **Breaking changes:** none. No schema/DDL/trigger/engine edit; no new column,
  event type, or write path; no `schema_version` bump. The store continues at
  `schema_version = 1`.
- **Backward compatibility:** every existing valid store — complete or
  legitimately partial — reads unchanged. The classifier/retrieval are additive
  read-only helpers; existing receipts and their `route_resolution_sha256`
  bindings are untouched (no-restamp, SC-7).
- **Deprecation:** none.
- **Rollback:** trivial — the C3 slice's new read-only modules can be removed
  with no state migration, because they never wrote to the store. Reverting
  leaves every prior store byte-identical.

## 8. Risk Assessment

**Level: Medium.** Read-only + additive, but state-integrity-adjacent.

| Risk | Mitigation | Monitoring |
|---|---|---|
| A "recovery" that mutates / back-fills the ledger to look complete (silent corruption of the evidence substrate). | Recovery is **read-only by construction** — the classifier holds no writable handle; forward progress is a *new* append by the runtime under existing CAS, never a restamp. The frozen append-only triggers forbid `UPDATE`/`DELETE`. Negative fixture #3. | `verify-run-state.sh` FAILs any store with a gap / FK break; restamp-guard fixture. |
| A partial store passing `verify-all` silently (a died-mid-write run mistaken for complete). | The no-silent-green rule (§4.3): a partial store is REPORTED-PARTIAL, never an unqualified PASS. Negative fixture #2. | Verifier posture check in CI; silent-green guard fixture. |
| Retrieval mis-ordering the attempt/fallback chain (wrong causal story). | `sequence` — the frozen gap-free monotonic key — is the **sole** ordering authority; no timestamp/id heuristic. | Retrieval ordering unit test on a known multi-attempt chain. |
| A forged / dangling `route_resolution_sha256` on a receipt influencing a strict-P3 verdict via retrieval. | **Retrieval reads run-state to answer a query, never to promote it to evidence** — run-state never becomes receipt evidence and never raises `evidence_trust_tier` (§11 wall). L4 tamper invariant: a forged hash changes no strict-P3 verdict. Negative fixture #5. | Tamper-invariant guard fixture; strict-P3 verdict unchanged under forged hash. |
| Conflating the Wave-2 capability-cache store's recovery with run-state recovery. | Explicit §2.1 out-of-scope: the cache is a separate content-addressed file store with its own T1-ratified read-time-invalidation discipline. | Scope statement reviewed at Board A. |
| Widening `single-operator-crash-safe` into a multi-writer guarantee. | The concurrency envelope is stated per component (§4) and never claims mutual exclusion; the engine is single-connection single-writer. | Reviewer checks the stated envelope against any concurrency claim. |

**Adversarial note.** The sharpest attack on this spec is "recovery quietly
repairs a broken store." The defense is structural, not procedural: recovery has
**no** write path, the frozen triggers block mutation, and a corrupt store FAILs
`verify-all`. There is no code path in this design by which recovery writes.

## 9. Exclusion List

**This spec does NOT:**
- Author or edit **any** engine/verifier/script/schema/DDL/trigger/fixture/
  frozen-contract/`.llm-dev` file. Its own PR diff is **exactly** this spec file
  (new) + the one S1 register-row edit.
- Add any new `run_event_log` event type, `route_resolution` field, table,
  column, or `schema_version`. Forced-cancel is specified purely as a sequence of
  **existing** appends (`operator_decision`, `cancelled`, `run_aborted`).
- Introduce any write path. Recovery, retrieval, and the verifier posture are
  **read-only**. Forward progress after recovery is a *new* runtime append, not a
  recovery action.
- Restamp, re-tier, back-fill, or repair any historical event, resolution, or
  receipt. A `terminal-unrecoverable` store is quarantined for operator
  inspection, never auto-repaired.
- Change `strict_p3_core` accept/reject meaning, raise `evidence_trust_tier`, or
  make run-state a strict-P3 promotion surface.
- Pre-bless C5 scheduling authority, or decide S2 (failure policy / certifying
  fallback), S3 (execution-risk schema), or S4 (formal VSM transition table).
- Cover the Wave-2 capability-cache store's recovery (§2.1).

**Files NOT to touch (the implementing C3 slice must also respect these as
frozen contracts):** `manifest/run-state.schema.yaml`,
`manifest/run-state.ddl.sql`, `manifest/run-state.triggers.sql`,
`manifest/lifecycle-receipt-inventory.schema.yaml`, `scripts/_lib/route_trust.py`,
`scripts/_lib/route_redaction.py`, and the `run_state_store.py` gated write
methods (consumed READ-ONLY only).

**Approaches NOT to take:** timestamp-based chain ordering (use `sequence`);
"repair on read"; treating an interrupted attempt as restampable; treating a
dangling receipt hash as a hard failure; inferring provider/family from a
model-id string.

## 10. Diagrams

### 10.1 Architecture / component diagram

```mermaid
graph TD
    subgraph Frozen["FROZEN run-state store (C1 / W0-L1) — read-only to S1"]
        RSS["run_state_store.py<br/>(gated read API: events / shadow_projection)"]
        REL["run_event_log<br/>(append-only, sequence-ordered)"]
        RR["route_resolutions<br/>(content-addressed by route_resolution_sha256)"]
        TRG["append-only triggers<br/>(UPDATE/DELETE forbidden)"]
    end

    subgraph External["EXTERNAL (separate object — read-only entry key)"]
        RCPT["lifecycle receipt<br/>route_resolution_sha256"]
    end

    subgraph S1["S1 read-only components (implemented by C3 slice)"]
        CLS["recovery classifier (4.1)<br/>run -> recovery-state"]
        CAN["forced-cancel semantics (4.2)<br/>ordered existing appends"]
        VAP["verify-all posture (4.3)<br/>PASS / REPORTED-PARTIAL / FAIL"]
        RET["receipt->attempt-chain retrieval (4.4)<br/>ordered by sequence"]
    end

    RCPT -. "content hash (entry key)" .-> RET
    RSS -->|read| CLS
    RSS -->|read| RET
    REL -->|read| CLS
    RR -->|read| RET
    CLS -->|classification| VAP
    CAN -->|"append via existing gated API (NOT a new write path)"| RSS
    TRG -. "block any mutating recovery" .-> CLS
```

Every S1 component (classifier, forced-cancel, verify-all posture, retrieval) is
named in prose (§4.1–§4.4). Frozen store components (`run_state_store.py`,
`run_event_log`, `route_resolutions`, append-only triggers) and the **external**
receipt object are visually distinct (separate subgraphs; the receipt and the
frozen store are dashed/entry-key edges vs. solid internal read edges). The only
edge *into* the store is forced-cancel's **existing gated append** (dashed-note:
not a new write path); every other S1 edge is a read.

### 10.2 State machine — per-run recovery classification (error/interrupt paths shown)

```mermaid
stateDiagram-v2
    [*] --> Scan: open committed store (read-only)

    Scan --> Corrupt: structural break<br/>(sequence gap / FK / matrix / next_sequence mismatch)
    Scan --> Classify: structurally valid

    Corrupt --> TerminalUnrecoverable
    TerminalUnrecoverable --> Quarantine: verify-all FAIL<br/>(operator inspection — NO auto-repair)
    Quarantine --> [*]

    Classify --> CleanTerminal: last event is run-terminal<br/>(run_completed / run_aborted / cancelled)
    Classify --> RecoverableOpen: no run-terminal,<br/>no attempt mid-flight
    Classify --> RecoverableInterruptedAttempt: attempt_started/submitted<br/>with NO terminal attempt event

    CleanTerminal --> [*]: verify-all PASS

    RecoverableOpen --> ForwardAppend: runtime resumes<br/>(NEW append under CAS)
    RecoverableInterruptedAttempt --> ForwardAppend: NEW attempt_id (no restamp)<br/>interrupted attempt kept as-is

    ForwardAppend --> ReportedPartial: verify-all REPORTED-PARTIAL<br/>(never a silent green)
    ReportedPartial --> [*]
```

The error/interrupt paths are explicit: the **Corrupt → TerminalUnrecoverable →
Quarantine** branch (structural break → FAIL, no repair) and the
**RecoverableInterruptedAttempt** branch (a died-mid-attempt run → new
`attempt_id`, no restamp). The happy path (`clean-terminal → PASS`) is only one
of the modeled outcomes; the partial path always resolves to REPORTED-PARTIAL,
never a silent green. Every state named here maps to a §4.1.1 recovery-state row
or a §4.3 posture named in prose.

## 11. Contract enumeration checklist

Every §-level enum table below asserts an implementation anchor. Enum values
that are **frozen public contract** anchor to their existing shipped surface;
values this spec *introduces* anchor to the deferred C3 slice (with a §9 link);
retrieval/verifier behaviors anchor to the read-only module or verifier the C3
slice ships.

| § | Enum / table | Value(s) | Anchor kind | Anchor |
|---|---|---|---|---|
| 4.1.1 | Recovery-state enum | `clean-terminal` | `deferred` | C3 classifier `run_state_recovery.py` (§4.1; §9) |
| 4.1.1 | Recovery-state enum | `recoverable-open` | `deferred` | C3 classifier `run_state_recovery.py` (§4.1; §9) |
| 4.1.1 | Recovery-state enum | `recoverable-interrupted-attempt` | `deferred` | C3 classifier `run_state_recovery.py` (§4.1; §9) |
| 4.1.1 | Recovery-state enum | `terminal-unrecoverable` | `deferred` | C3 classifier `run_state_recovery.py` (§4.1; §9) |
| 4.2 | Cancel event vocabulary | `operator_decision` | `schema-field` | frozen `run_event.event_type` enum (`run-state.schema.yaml`); DDL `run_event_log.event_type` CHECK |
| 4.2 | Cancel event vocabulary | `cancelled` | `schema-field` | frozen `run_event.event_type` enum; DDL CHECK |
| 4.2 | Cancel event vocabulary | `run_aborted` | `schema-field` | frozen `run_event.event_type` enum; DDL CHECK |
| 4.2 | Attempt terminal outcome (recorded as an event) | attempt-scoped `cancelled` | `schema-field` | frozen `run_event.event_type` enum; DDL CHECK. (The attempt's terminal outcome is the attempt-scoped `cancelled` **event**, not a post-insert change to `attempts.terminal_status`, which is INSERT-only per `attempts_no_update` — `run-state.triggers.sql`.) |
| 4.2 | Attempt terminal status column (INSERT-only) | `succeeded` / `failed` / `cancelled` | `schema-field` | frozen `attempts.terminal_status` enum (DDL + schema); set once at `add_attempt` INSERT, immutable thereafter (`attempts_no_update`, `run-state.triggers.sql`). Not restamped by recovery or cancel. |
| 4.2 | Cancel append surface | (the append itself) | `method` | frozen `RunStateStore.append_event` (consumed, not modified) |
| 4.3 | `verify-all` posture enum | `PASS` | `deferred` | C3 verifier extension in `verify-run-state.sh` (§4.3; §9) |
| 4.3 | `verify-all` posture enum | `REPORTED-PARTIAL` | `deferred` | C3 verifier extension in `verify-run-state.sh` (§4.3; §9) |
| 4.3 | `verify-all` posture enum | `FAIL` | `deferred` | C3 verifier extension in `verify-run-state.sh` (§4.3; §9) |
| 4.4 | Retrieval entry key | `route_resolution_sha256` | `schema-field` | frozen L4 receipt binding + `route_resolutions` PK (`run-state.schema.yaml`; L4 §1) |
| 4.4 | Retrieval read surface — event chain | `events(run_id)` (Python-filtered by `dispatch_id`) | `method` | frozen public `RunStateStore.events` (consumed read-only; §4.4 step 3). No new store method. |
| 4.4 | Retrieval read surface — `route_resolutions` by-hash lookup | `_ro` (bound read-only SELECT accessor) | `method` | frozen `RunStateStore._ro` — the store already binds this narrow read primitive (`run_state_store.py`: `self._ro = _ro`); consumed as-is for the by-hash resolution read (§4.4 step 1). No new store method. |
| 4.4 | Retrieval return shape | `(sequence, event_type, dispatch_id, attempt_id, route_resolution_id)` | `deferred` | Built in C3 `run_state_retrieval.py` (§4.4 step 4); mirrors the frozen `shadow_projection` shape without calling it. |
| 4.4 | Chain event types read | `dispatch_created`, `attempt_started`, `route_resolved`, `attempt_submitted`, `attempt_succeeded`, `attempt_failed`, `retry_scheduled`, `fallback_selected` | `schema-field` | frozen `run_event.event_type` enum; DDL CHECK |
| 4.4 | Dangling-hash disposition | unresolved / WARNING-class | `deferred` | C3 retrieval `run_state_retrieval.py` honoring L4 §1.2 (§4.4; §9) |
| 6 | Negative fixtures | #1–#5 | `test` (`deferred`) | C3 slice ships fixtures (§6; §9) |

No enum value in this spec lacks an anchor. Every value this spec *introduces*
(recovery states, verify-all postures, dangling disposition, fixtures) is
anchored `(deferred)` to the C3 slice with a §9 exclusion-list link; every value
that is **existing public contract** (event types, terminal status, the
retrieval entry key, the consumed read/append methods) anchors to its frozen
shipped surface.

## 12. Helper-divergence disclosure

This spec's implementing slice consumes existing helper families **read-only**;
it does **not** wrap-and-diverge from any of them.

| Helper family | Extend / Diverge | Rationale |
|---|---|---|
| `RunStateStore` read API — public `events(run_id)` / `shadow_projection(run_id)` + the already-bound read-only SELECT accessor `_ro` — `scripts/_lib/run_state_store.py` | **Extend** | The classifier and retrieval call the store's existing read surface unchanged: recovery/verifier posture read via `events(run_id)`; retrieval reads the event chain via `events(run_id)` (Python-filtered by `dispatch_id`) and the by-hash `route_resolutions` row via the store's already-bound `_ro` accessor (`self._ro = _ro`). **No new public read method is added** to `run_state_store.py`; no method is overridden or re-implemented. The recovery/retrieval logic lives in *new* read-only modules that consume the store. (Adding a public read accessor would be a store engine change and is explicitly out of scope — §9.) |
| `RunStateStore.append_event` (gated write) — `run_state_store.py` | **Extend** | Forced-cancel emits its ordered events through the existing gated append with no change to the method; it adds no new write surface. |
| `verify-run-state.sh` — `scripts/` | **Extend** | The C3 slice adds a partial-state posture check that *consumes* the §4.1 classifier; it does not fork or re-implement the verifier's existing checks. |

No helper is diverged (re-implemented / forked). All consumption is additive and
read-only (append_event consumed as-is), so the Extend default holds for every
row.

---

## A.5 Self-review

- **No TBD/placeholder.** Confirmed — every section is concrete; all three open
  questions (§5) carry a recommendation; no "TBD" or "[fill in]" remains.
- **A dev unfamiliar with the project could implement from this.** Confirmed —
  §4 names the exact files the C3 slice creates/modifies, the recovery-state
  enum (§4.1.1), the cancel append sequence (§4.2), the three verifier postures
  (§4.3) with the §4.3 invocation contract (fixture-store + read-only run
  enumeration), and the retrieval walk (§4.4) as ordered steps against named
  frozen surfaces — including the concrete read path (public `events(run_id)`
  Python-filtered by `dispatch_id`; `_ro` for the by-hash `route_resolutions`
  lookup; no new store method); §6 names the fixtures.
- **Terminality model faithful to the frozen engine.** Confirmed (post-review
  fix) — attempt terminality is expressed **solely** by attempt-scoped terminal
  **events** in `run_event_log` (`attempt_succeeded` / `attempt_failed` /
  attempt-scoped `cancelled`), never by a post-insert mutation of
  `attempts.terminal_status`. The engine sets `terminal_status` once at
  `add_attempt` INSERT and the frozen `attempts_no_update` trigger
  (`run-state.triggers.sql`, "GLM-004") `RAISE(ABORT)`s any later change; §4.1 /
  §4.1.1 / §4.2 and the §11 checklist all state this, so a C3 engineer never
  attempts the forbidden `UPDATE attempts SET terminal_status=…`.
- **Both diagrams present + pass criteria + mmdc-validated.** Confirmed — §10.1
  component diagram (every S1 component in prose §4.1–§4.4; frozen store +
  external receipt visually distinct subgraphs; the sole write edge annotated as
  the existing gated append, all others read) and §10.2 recovery state machine
  (error/interrupt paths — Corrupt→Quarantine and InterruptedAttempt→new-attempt
  — explicit, not just the happy path). Both blocks were rendered with
  `@mermaid-js/mermaid-cli` (mermaid 11.16.0): they parse and render clean. A
  transition-label render defect (a `;` inside a stateDiagram-v2 transition label
  aborts the parser) was found and fixed — the `;` in the Quarantine edge label
  was replaced with an em dash; `<br/>` in transition labels renders correctly.
  Diagram/prose reconciled.
- **Every open question has a recommendation.** Confirmed — Q1/Q2/Q3/Q4 each
  carry a recommendation + status (§5); Q4 (added post-review) pins the §4.3
  verifier invocation contract as a Board-A resolution.
- **Every referenced file path exists (or is flagged CREATE).** Confirmed —
  consumed inputs (`run_state_store.py` — incl. the bound `events` /
  `shadow_projection` / `_ro` read surface and `add_attempt`'s INSERT-only
  `terminal_status`; `run-state.schema.yaml`; `run-state.ddl.sql`;
  `run-state.triggers.sql` — incl. `attempts_no_update`;
  `lifecycle-receipt-inventory.schema.yaml`; the two W0 specs; `implementation.md`;
  the addendum) all exist and were read; the existing MODIFY target
  `scripts/verify-run-state.sh` exists and was read (its no-store-path-arg posture
  is why §4.3 specifies the fixture-store invocation contract + Q4); the new
  modules (`run_state_recovery.py`, `run_state_retrieval.py`) and the verifier
  extension are flagged as C3-slice CREATE/MODIFY (this spec creates only this
  file).
- **Honest risk assessment defensible under adversarial review.** Confirmed —
  §8 names the sharpest attack ("recovery quietly repairs a broken store") and
  answers it structurally (no write path; frozen triggers block mutation; corrupt
  store FAILs), plus the forged-hash / strict-P3 wall and the concurrency-envelope
  risk. Risk level Medium is defended, not downplayed.
