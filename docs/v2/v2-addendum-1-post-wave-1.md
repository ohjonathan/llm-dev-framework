---
id: v2-addendum-1-post-wave-1
type: spec
role: framework-scope-amendment
bundle: llm-dev-v2
status: proposed
strict_p3_certified: false
date: 2026-07-01
depends_on:
  - v2-master-proposal
  - v2-implementation-tracker
  - v2-execution-plan
  - v2-wave1-closure-report
canonical_sources:
  - docs/v2/v2-proposal.md
  - docs/v2/trackers/implementation.md
  - docs/v2/handoffs/2026-06-27_wave-1-closure-report.md
---

# v2 Addendum 1 — Post-Wave-1 Reconciliation

> **Status banner.** This is an **amendment record**, not a re-proposal. It carries
> `strict_p3_certified: false` and claims no certification. It amends
> `docs/v2/v2-proposal.md` **by addendum, never by rewriting certified text**: the
> proposal body stays byte-stable (one banner line excepted), every §11 preserved
> invariant holds verbatim, and anything recorded here that would later change
> verifier, gate, or dispatch behavior gets its own review board at the tier the
> tracker's Review Gates require. This addendum records three kinds of content and
> keeps them labeled: **facts** (what shipped, board-backed), **assignments** (which
> wave/spec owns an open question), and exactly two **proposed rulings** adopted on
> this PR's review (Section 4). Nothing else here pre-empts a board.

## 1. Why this addendum exists

Wave 0 froze the five state contracts (board-certified; W0-L1/L4/L2 re-adjudicated
as a real ≥3-family board on 2026-06-27, W0-L3 Concur 3/3). Wave 1 built against
them and **merged to `main` via PR #118 (`e2e57e05`, 2026-06-27)**. A post-merge
pressure test of the proposal against the shipped tree surfaced a set of gaps that
are cheap to name now and expensive to discover mid-Wave-3: unassigned open
questions, an undefined SC-4 comparison protocol, an execution-risk axis with no
schema home, a certifying-fallback flow stated as an invariant but never specified,
no v1→v2 coexistence story for adopters, and six new GitHub issues (#121–#126)
opened after the proposal that the backlog does not map. This addendum closes the
naming gap; the engineering lands in its owning wave.

## 2. Fact record — what actually shipped (vs. what remains conceptual)

- **Shipped and merged (PR #118):** the C1 SQLite run-state store with runtime
  integrity gates (immutability/CAS/blob-wall/secret — verify-run-state g1–g3), the
  C2 `coverage_complete` D.6 gate, the T7′ W0-L3 capability-record binding, RP-4
  profile-hygiene, I91 comment-aware gates, I92 stdin detachment, I90
  `retro_shaped`, RP-1b setup, the I66 design-only RFC.
- **Shipped as interface only:** the shadow emitter. Wave 1 shipped
  `shadow_projection()` in `scripts/_lib/run_state_store.py` — a **read-only
  projection** mirroring the `shadow_emitter_event` interface shape (L1 spec §5).
  **No comparison harness, no fixture corpus, no equivalence definition shipped.**
  SC-4's "shadow == reconstructed" is therefore still an undefined predicate
  (Section 6).
- **Still conceptual (no code):** the route resolver as a deterministic function
  (RP-3), the dispatch-attempt state machine transitions, the lifecycle VSM, the
  capability cache write-path (Wave 2), C3 state-bug closures, C4 equivalence.

## 3. Open-question dispositions (§15 of the proposal)

| Q | Disposition | Kind |
|---|---|---|
| **Q7** (coverage: tree vs commit) | Already RESOLVED in the proposal — tree/governed-path diff. Restated for completeness. | fact |
| **Q8** (where do capability records live) | **RESOLVED — fact-capture.** The records are **manifest-adjacent**: `manifest/capability-record.schema.yaml` is the board-certified W0-L3 home (Board D Concur 3/3). Consequence: onboarding an open model's *record schema* is a repo change; probe *outputs* remain operator-local (`.llm-dev/capability-runs/`, gitignored). No new decision is being made here — the boards already made it. | fact |
| **Q6** (who owns the VSM workflow definition — llm-dev or fsm) | **Assigned:** ruled before any V2-LCP / Wave-4 FSM work opens; the S4 VSM transition-table spec (Section 8) is the required input to that ruling. Not decided here. | assignment |
| **Q9** (which dispatch-attempt failure policies ship first) | **Assigned:** the Wave-3 RP-3 charter, informed by the #122 (watchdog/timeout) and #124 (substrate died/recovered) evidence now on file, via the S2 spec (Section 8). Not decided here. | assignment |
| **Q10** (capability-profile expiry vs the evidence-class ceiling) | **Split.** The *cache-side* semantics (fingerprint/TTL invalidation of a stored record) are decided at the **Wave-2 T1 B.1 design board** — already in that slice's charter ("honor fingerprint/expiry"); the decision is recorded to the tracker's Wave-2 rows when made. The *resolver-side* behavior (does an expired profile tighten the ceiling to a conservative default or make the route unselectable) is **RP-3 / Wave 3** via S2. | assignment |

## 4. Two proposed rulings (adopted on this PR's review, revisable by any later board)

**4.1 Execution-risk policy home (proposal §5.7, invariant §11.9).** The proposal
names execution risk as a separate axis but gives it no schema home. Proposed
ruling: the per-route execution-risk policy lives as a **per-route block in
`.llm-dev/routes.yaml`**, validated by the RP-1a route-profile schema
(`manifest/route-profile.schema.yaml`) — it is operator configuration, exactly like
the rest of the route profile. The **resolved snapshot** of that policy is already
carried per attempt in the frozen `route_resolutions.execution_policy` blob (L1
spec §4: `workspace_access`, `network_access`, `shell_permissions`,
`secret_path_access`, `sandbox_policy`) — a run record, never re-read from mutable
YAML. The S3 spec (Section 8) authors the schema body; nothing changes before it
is reviewed. This ruling adds no new axis — it names the home of an axis the
frozen contracts already carry.

**4.2 Amendment convention.** v2 proposal changes land as numbered addendum docs
(`docs/v2/v2-addendum-N-*.md`) plus tracker rows; the certified proposal body is
never edited beyond a status-banner pointer. This document is the convention's
first instance.

## 5. Certifying-fallback approval flow (invariant §11.1 — required elements)

The proposal requires that a fallback crossing a family, provider, or trust
boundary on a *certifying* dispatch takes "operator approval and a board-plan
revision," and that visibility in `run_event_log` alone **never keeps
certification**. The flow itself is unspecified. At ideas altitude, a conformant
flow has three required elements, each already expressible in shipped vocabulary:

1. **An `operator_decision` event** in `run_event_log` (L1 §3 event vocabulary)
   carrying the structured approval payload — recorded *before* the replacement
   attempt is submitted, on the same `dispatch_id` spine.
2. **A revised board-plan artifact** — the manifest's `model_assignments` (or the
   board manifest for the affected phase) is re-issued to name the new
   family/route, so `verify-p3.sh` / `verify-lifecycle.sh` adjudicate the board
   that actually ran, not the board that was planned.
3. **Re-derived trust on the new attempt** — the replacement attempt's
   `route_resolution` derives its `evidence_trust_tier` from its own lineage
   (`scripts/_lib/route_trust.py`); nothing carries over from the failed route.

The full flow (ordering, halt semantics, what happens to receipts already banked
in the round, interaction with the v1.8 provider-limited fallback mode) is the
**S2 spec** (Section 8), reviewed at Board-C tier before RP-3's B.1 convenes.
Related: #124 (substrate dies/recovers mid-lifecycle) is the live evidence case
for this flow and is registered against S2 (Section 7).

## 6. SC-4 shadow-equivalence: the comparison protocol is undefined (naming it now)

SC-4 gates the only authority flip v2 contemplates, yet "shadow == reconstructed"
has no defined "==". Three candidate readings, none yet chosen:

- **byte-equal** — the emitter's serialized projection equals the
  reconstruction's, byte for byte. Strongest, brittlest (field ordering,
  timestamp precision).
- **field-equal over a canonical projection** — equality of a JCS/RFC-8785
  canonical serialization of a *named field subset* (consistent with the
  `route_resolution_sha256` preimage discipline of L1 §4.1). The likely
  candidate, but the field subset is the actual decision.
- **verdict-equal** — the two projections induce identical `strict_p3_core`
  accept/reject verdicts over the fixture corpus (the Falsifier-B test from
  proposal §2.1). Necessary but not sufficient for a *scheduling* authority flip,
  since scheduling consumes more state than the gate predicate does.

The protocol decision — the definition of "==", the fixture-corpus composition,
and the divergence-classification rules (which mismatches are blockers vs.
recorded deltas) — is the **S5 spec** (Section 8), and it is a **blocking input
to the C4 board**: C4 cannot convene without S5 frozen, or the acceptance gate is
unfalsifiable. This ordering requirement is the addendum's single hardest
sequencing claim, and it is deliberate: an equivalence gate with an undefined
equivalence is exactly the kind of implicit state v2 exists to eliminate.

## 7. New-issue map — #121–#126 registered into the v2 backlog

Six issues opened after the proposal (2026-06-27/29). The tracker adds a row per
issue (execution-handle rule: docs canonical, issues link back). Dispositions:

| Issue | v2 mechanism | Disposition | Wave / tier |
|---|---|---|---|
| **#121** permission-allowlist template + `llm-dev init-permissions` | none (adopter tooling; no state object) | independent point-fix, Lane C | any wave; light |
| **#122** dispatch watchdog: `estimated_duration` + first-class `--timeout` | the *state semantics* (a timeout is `attempt_failed(reason=timeout)` in `run_event_log`; `estimated_duration` is dispatch metadata) belong to the dispatch-attempt machine → RP-3 charter via S2 | **split**: state semantics fold into S2/RP-3; the *tactical kill* (`--timeout` process-group kill in `dispatch-family-review.sh`) is dispatch behavior → its own Board-C-tier slice | Wave 3; Board C |
| **#123** per-dispatch wall-clock telemetry seeding `estimated_duration` | `run_event_log` timestamps already carry the raw data; a roll-up is advisory-only, **never evidence** | independent light slice | any wave; light |
| **#124** provider-limited fallback when a substrate dies/recovers mid-lifecycle | resolver failure policy + certifying-fallback flow (Section 5); canonical substrate `docs/specs/v1.8-provider-limited-fallback-spec.md` | folds into **S2** + RP-3 | Wave 3; Board C |
| **#125** defense-in-isolation test convention (guard against silently-no-op'd controls) | generalizes the negative-fixture discipline (proposal §13) into a convention; it is also the honest guard for the C1 raw-`sqlite3.connect` residual — the residual stays deferred on the spine, and #125's convention is what proves the enforcement layer actually fires | independent framework-quality slice; **to discharge the guard role it MUST ship at least the mechanical raw-connect lint — docs-only does not discharge it** | verifier-behavior tier (lint mandatory) |
| **#126** author-side adversarial production-path pass before D.6 | changes D.6 closure expectations; MUST be framed as an **additive gate only** (like `coverage_complete`: may add strictness, never relaxes `strict_p3_core`) | **governance-sensitive — flagged.** Requires a **strict-P3-capable board**, design-first; never ships through the light track | Wave 3+; strict-P3-capable board |

## 8. Deferred-spec register (S1–S5)

Pre-registered as tracker rows now; authored at their owning wave. Each spec must
freeze **before** the board that consumes it convenes.

| Spec | Covers | Authored | Consuming board |
|---|---|---|---|
| **S1** `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` | crash/partial-state semantics (a run that dies mid-write; forced cancel; what `verify-all.sh` asserts over a partial-state store) + the **receipt→attempt-chain retrieval contract**: given a receipt's `route_resolution_sha256`, reconstruct the ordered attempt/fallback sequence under the parent dispatch from `run_event_log` — read-only, no engine change | Wave-3 kickoff, before C3 branches | Board A (C3) |
| **S2** `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` | which failure policies ship first (Q9); watchdog timeout transitions (#122 state half); substrate died/recovered recipe (#124, building on v1.8 provider-limited mode); the full Section-5 certifying-fallback flow | Wave-3 kickoff, before RP-3 B.1 | Board C (RP-3) |
| **S3** `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` | the schema body for the Section-4.1 home ruling; the §11.9 invariant walk (evidence trust never grants execution privilege and vice versa) | Wave 3 (RP-3 consumes it) | schema review + Board-C invariant walk |
| **S4** `docs/v2/specs/v2-wave4-vsm-transition-table-spec.md` | the formal state×event→state table over the §6.4 ten-state vocabulary; guard predicates (strict-P3 as a gate condition only); re-entrance rules; halt-reason vocabulary. Input to the Q6 ownership ruling and V2-LCP | before Wave-4 / LCP work opens | docs+schema review; C4/LCP consume |
| **S5** `docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md` | the Section-6 protocol: definition of "==", fixture-corpus composition, divergence classification | before C4 branches | **blocking input to the C4 board** |

## 9. v1→v2 coexistence (migration)

The load-bearing decision is already frozen (L1 spec §2 / FK spec §7.1): the v2
`run_id` space is **disjoint** from the legacy freeform receipt-inventory
`run_id`s, with no back-migration and no restamping (SC-7). What was missing is
the adopter-facing statement of what that means in practice. That is now
`docs/v2/specs/v2-v1-to-v2-run-id-migration-spec.md`: legacy receipts stay valid
and queryable by their own ids forever; upgrading is "install the store and start
minting"; verifiers assert **coexistence, never equivalence**, of the two id
spaces.

## 10. RP-3 scope-lock hardening (one-directional interface, enforced not assumed)

The resolver→lifecycle interface is one-directional by diagram (proposal D6) and
by prose; nothing enforces it. The RP-3 tracker row now carries the requirement:
**RP-3 acceptance includes a negative fixture proving the lifecycle layer has no
write path to `route_resolutions`** (attempted write → rejected; same
fail-closed discipline as the two-ledger wall fixtures). This converts the last
convention-only wall in the v2 architecture into a tested one.

## 11. Residual register (Wave-1 → owners)

One place; owners as scoped by the Wave-2 runbook (§1 residual cleanup):

| Residual | Owner | Status |
|---|---|---|
| RP-4 `#api_key:` no-space comment-key + zero-width variant | Wave-2 T2 (RP-4) | scoped, Wave 2 |
| `cli-probe.sh` GNU-timeout process-group-blind fallback | Wave-2 T2 or micro-fix | scoped, Wave 2 |
| I91 multi-line shell-string / JS-template-literal tokenization | I91 follow-up, verifier-behavior review | scoped, Wave 2 |
| C1 raw `sqlite3.connect()` bypasses engine-layer scan | **deferred hardening** — `wt-c1-state` spine is off-limits until C3; #125's defense-in-isolation convention is the guard; any clean non-spine mitigation routes through the Meta Orchestrator | deferred, documented |

## 12. What this addendum does NOT do

- It does not edit the proposal body, any frozen contract, any historical
  receipt, or any verifier.
- It does not decide Q6, Q9, the S2–S5 contents, or the SC-4 "==" — it assigns
  them owners and freeze-before-consume ordering.
- It does not add Wave-2 scope: #121–#126 are registered backlog, and the Wave-2
  runbook now names picking any of them up a `scope-violation` halt.
- It does not change what strict-P3 means. Every §11 invariant of the proposal
  holds verbatim, including §11.9 (execution risk ≠ evidence trust) — this
  addendum only gives that axis a home.
