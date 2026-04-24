---
id: two-phase-commit-lifecycle-pattern
type: atom
status: complete
version: 1.0
date: 2026-04-23
inputs:
  - docs/retros/d12-approval-flow-retro.md
  - docs/retros/d11-scheduler-runtime-retro.md
  - docs/retros/phase-2-build-retro.md
---

# Two-Phase Commit — Lifecycle-Service Pattern

## Purpose

Canonical pattern for services that mutate D8-owned state AND emit
D4 events AND create D10 notifications (or any analogous three-tier
dependency where transactional correctness + post-commit side
effects compose).

A naive single-transaction implementation couples all three
writes to one database transaction. Under concurrent load this
either (a) holds locks during slow side-effects, or (b) loses
events / notifications when the transaction aborts for
correctness-unrelated reasons. Both fail the durability contract
the D4 event taxonomy requires.

The two-phase commit pattern separates **transactional lifecycle
state** (Phase 1 — row + event, atomically) from **post-commit
side effects** (Phase 2 — notification, external calls, derived
writes). Phase 1 is a hard durability boundary; Phase 2 is
best-effort with retry.

This atom is the canonical v1.4 reference for the pattern. Every
future D8-mutating service SHOULD cite this atom as its baseline
implementation shape, OR document variance in its Phase A spec
with evidence that the simpler shape is insufficient.

## The pattern

### Phase 1 — Transactional lifecycle state

Inside a single database transaction:

1. Read current lifecycle row under a row-level lock or CAS
   (compare-and-swap) predicate that encodes the caller's
   expected state.
2. Verify the caller's expected state matches the on-disk state.
   If not, abort the transaction + return the actual state to
   the caller. Do NOT advance to Phase 2.
3. Mutate the lifecycle row to the new state.
4. Append the D4 event row (same transaction). The event's
   `happened_at` timestamp is the transactional commit time;
   the event is durable iff the lifecycle row mutation is
   durable.
5. Commit.

The D8 durability contract holds at the Phase 1 commit boundary:
either both writes (row + event) land, or neither does. No
partial state is observable externally.

### Phase 2 — Post-commit side effects

After the Phase 1 transaction commits successfully:

1. Create downstream notifications (D10 / external surfaces).
2. Fire any webhook, email, Telegram push, or external API call
   derived from the new state.
3. Log any non-lifecycle audit rows that depend on the state
   transition.

Phase 2 is OUTSIDE the Phase 1 transaction. Failures here do
NOT roll back Phase 1. If a notification fails to create, the
lifecycle state remains correct — the notification can be
re-derived on retry or replayed from the D4 event stream.

### Retry semantics

Phase 1 retry: the CAS predicate means a retry reads the
current state, compares to expected, and either (a) completes
the mutation if still applicable, or (b) returns actual state
to the caller (someone else won the race). Never double-writes.

Phase 2 retry: at-least-once delivery is acceptable for most
side effects. Callers that require exactly-once (e.g., an
external API that double-charges) must implement their own
idempotency key; the two-phase commit pattern does not claim
exactly-once Phase 2 semantics.

## Canonical reference — D12 DefaultApprovalService

D12 shipped the reference implementation during JohnnyOS Phase
2. See `docs/retros/d12-approval-flow-retro.md` for the full
evidence trail. Key file paths:

- Service implementation: `src/johnny_os/approval/service.py`
  `DefaultApprovalService.approve()` + `.reject()` + `.timeout()`.
- Phase 1 durability: BEGIN IMMEDIATE + row CAS +
  `approval_requests.status` mutation + `events` row write +
  COMMIT.
- Phase 2 side-effects: `_create_notification()` post-commit,
  outside the transactional boundary.

Codex advisory direct-run verification (D12 retro): "`transaction(conn)
→ BEGIN IMMEDIATE → reread → competing writer blocks` repro,
1.285s concurrent-write test confirming CAS correctness
end-to-end." The test exercises the exact race the pattern
prevents.

## Variant — D11 sentinel-ULID scheduler

D11 showed the pattern at a different scale. The scheduler runtime
mutates `job_runs.status` (D8-owned) + emits `SchedulerTick` /
`JobRunCompleted` events (D4 taxonomy) + does not create D10
notifications directly. D11's variant: sentinel-ULID derivation
via D8's `to_persistence_id()` + per-SchedulerLoop-instance cache
+ single-transaction row + event write. Phase 2 side-effects are
minimal (log output, metrics counter increment) so the pattern
collapses to near-zero.

D11's single-round D.4 closure on a D8-consuming service validates
that the pattern scales down to "mostly-Phase 1" services too.

## When to cite this atom vs document variance

**Cite this atom as baseline when:**

- The service mutates one or more D8-owned tables.
- The mutation MUST emit a D4 event.
- The mutation MAY create D10 notifications or external
  side effects.
- Concurrent callers exist (scheduler, multiple CLI sessions,
  Telegram + CLI both pointing at the same approval flow).

**Document variance when:**

- The service is read-only (no D8 mutation; no two-phase
  commit needed — trivially Phase 1 without the side effects
  split).
- The service mutates non-D8 state (e.g., cache, ephemeral
  queue) where D4 event emission is not required.
- The service requires cross-row transactional boundaries (a
  two-row CAS that the standard pattern does not cover —
  document the extended shape explicitly).
- The service requires exactly-once Phase 2 delivery — document
  the idempotency-key mechanism in the spec.

## Spec-author obligations (v1.4+ M10)

Phase A spec-authors of any D8-mutating service MUST:

1. Cite this atom in the spec's Architecture section as the
   baseline implementation pattern.
2. State Phase 1 / Phase 2 boundaries explicitly in the spec:
   which state mutations are inside the Phase 1 transaction,
   which side effects are Phase 2.
3. Document any variance from the canonical pattern (see
   "When to cite this atom vs document variance" above) with
   evidence why the canonical pattern is insufficient.
4. Specify Phase 2 retry semantics (at-least-once OK,
   exactly-once requires idempotency key).

Phase C implementation-authors verify against the spec's
declared Phase 1 / Phase 2 boundaries. Deviations are surfaced
at B.1 / D.2 review rounds as alignment findings.

## Why this matters

Without a named pattern + reference implementation:

- Each future D8-mutating service re-invents correctness.
- Some implementations will collapse Phase 2 into Phase 1
  (notification create in the same transaction as row mutation).
  Under concurrent load this either serializes throughput or
  loses notifications on transaction abort.
- Others will separate Phase 2 but not bound the retry window,
  creating at-most-once Phase 2 delivery under network failures.
- Cross-service concurrent races (approval flow + scheduler
  both mutating the same row) will be debugged ad-hoc rather
  than prevented by design.

The pattern names the minimum-safe shape + the D12 reference
implementation + the D11 variant. Future deliverables get a
concrete thing to cite instead of re-deriving from first
principles.

## Evidence

- `docs/retros/phase-2-build-retro.md` §5 M10 — aggregate retro
  classification (must-ship; structural-coherence gap with broad
  future applicability).
- `docs/retros/d12-approval-flow-retro.md` — reference-
  implementation shipping evidence + codex advisory direct-run
  validation (1.285s CAS concurrent-write repro).
- `docs/retros/d11-scheduler-runtime-retro.md` — variant
  evidence; single-round D.4 closure on a D8-consuming service.
- `frameworks/llm-dev-v1/framework.md` § P17 — framework
  doctrine statement (v1.4+ M10 landing).
- `frameworks/llm-dev-v1/templates/01-worker-session-contract.md`
  § Direct-read preflight (v1.4+ M6, F-pass Phase 4 commit 4.1)
  — cites this atom for spec-author direct-read obligations on
  D8-mutating services.

## Non-goals for this atom

- Not a general distributed-transaction protocol (2PC / saga /
  outbox — those are orders of magnitude more complex and scope
  differently).
- Not a replacement for database-level transaction semantics —
  the pattern composes ON TOP of the underlying transaction
  primitive.
- Not a specification for any specific service — services cite
  this atom + state their own Phase 1 / Phase 2 boundaries.

v1.4 Phase 4 commit 4.3 (M10) introduced this atom.
