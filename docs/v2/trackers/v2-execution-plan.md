---
id: v2-execution-plan
deliverable_id: llm-dev-v2
type: tracker
status: active
date: 2026-06-22
depends_on:
  - v2-implementation-tracker
  - v2-master-proposal
  - v2-route-planner-tracker
---

# v2 Implementation Path — Optimized Parallel Execution Plan

Synthesis of four analyses (Critical-Path, Team-Topology, Quality-Gating, Risk-Adversarial),
hardened against three adversarial lenses (dependency-correctness, invariant-safety,
execution-realism), and re-grounded against verified repo state. Anchored to
`docs/v2/trackers/implementation.md`, `docs/v2/v2-proposal.md` (§2/§5/§6/§9/§11/§13/§14),
`docs/v2/trackers/route-planner.md`.

> **Post-Wave-1 reconciliation (2026-07-01; see
> `docs/v2/v2-addendum-1-post-wave-1.md`).** Waves 0–1 are EXECUTED: Wave 0
> contracts frozen and board-certified (W0-L1/L4/L2 re-adjudicated ≥3-family
> 2026-06-27 via PR #120; W0-L3 Concur 3/3), Wave 1 **merged to `main` via PR
> #118 (`e2e57e05`)**. Wave 2 is ready to launch on
> `docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md`. Sections §2 (Wave-0
> contract table), the §3 Wave-0/1/2 tables, and §7 (kickoff sequence) are
> **historical planning record** — the implementation tracker's wave sections
> are the live status. The Wave-3/Wave-4 sections below remain operative and
> now carry the addendum's gates: **deferred specs S1–S3 freeze before their
> Wave-3 consuming boards convene, S4–S5 before Wave 4 (S5 is a BLOCKING
> input to Board E/C4)**; EH-1/EH-2 board ratification is an RP-3 entry
> criterion; backlog issues #121–#126 are registered on the implementation
> tracker and are NOT pickable by any wave orchestrator without their named
> gates (#126 = strict-P3-capable board, design-first).

**Verified repo facts this plan rests on (re-checked, not assumed):**
- `scripts/verify-all.sh` is **1735 lines, 73 `:::` sections**; the `checks=()` array (L59-83)
  holds only **24 entries**. The other ~49 sections are **bespoke multi-line body blocks** — e.g.
  the model-routing S1/S2/S3 fixture-provenance loops are 40–240-line blocks appended into the
  script body, not array inserts.
- `scripts/_lib/route_trust.py`: `STRICT_P3_ELIGIBLE_TRUST_TIERS` frozenset at **L25**;
  `derive_route_trust_tier` at **L90** — no capability/resolution input path.
- `scripts/verify-route-profile.py` L99-101: reserved tokens `route_resolution`,
  `route_resolution_id`, `run_event_log` already present (vocabulary half-frozen).
- `scripts/verify-d6-gate.sh`: `--strict-p3` plumbing present; **zero** `coverage_complete`/
  `reviewed_tree` — C2 is greenfield **at the script/schema level** (no live SQLite engine
  required to add the additive gate).
- `scripts/dispatch-family-review.sh`: takes **exactly one** `--family` and **one** `--lens
  <intent.role>` per call; valid families `codex|gemini|claude|gpt|glm|qwen`; valid lens roles are
  tokens like `adversarial|peer|alignment|verifier` — **not** `invariant`.
- Proposal §2.1/§13: SC-3 identical-verdict is scoped to **`strict_p3_core` alone**; overall D.6
  is *expected* to diverge on the coverage-drift fixture. §11.2 = family is sole cardinality axis.

**Conflicts adjudicated up front:**
1. **"Freeze-and-fan-out" vs. "C1 is a barrier, not a lane."** Reconciled: Wave 0 *is* the
   contract-freeze barrier; no consumer worktree branches until its Wave-0 contract clears a
   strict-P3 board. The compression is real; the gate is non-negotiable.
2. **C2 child-of-C1 vs. sibling.** Resolved in favor of **sibling**, and the Wave-2 gate is
   removed. The verified `verify-d6-gate.sh` change is script-level and needs only the frozen
   W0-L1+W0-L2 schemas, not the live engine. C2 moves to **Wave 1**, with one carved exception:
   any C2 code that reads the *live* store defers to a Wave-3 follow-up.
3. **Round count.** Spine `C1-impl → C3 → C4` is irreducibly 3 build rounds. The win is breadth
   (C2/RP-2/RP-3/RP-4/I94 off the spine), not fewer spine rounds.
4. **Board count.** 6 batched strict-P3 boards by shared invariant surface, in an `A → {B,C,D,F}
   → E` chain (3 board-rounds deep; **Board F** = the I91 verifier-behavior board, runs in the
   middle rank and is **off the spine**), with re-rounds explicitly priced.

---

## 1. TL;DR

- **Compressed critical path = Wave 0 (1 board-gated contract round) + 3 build rounds on the
  irreducible spine `C1-impl → C3 → C4`, gated by a 3-deep board chain `A → {B,C,D} → E`.** C2,
  RP-1b, RP-2, RP-3, RP-4, and I90/I91/I92/I94/I66 run in parallel lanes folded into the same
  calendar time.
- **Honest wall-clock range: ~30–55+ hours of agent-driven work, with a hard caveat that one
  spine board re-round (likely on A, C, or E) pushes the spine alone toward the multi-day
  baseline.** The dominant costs — board turnaround (each board = lenses × non-author families
  separate dispatches) and the **single serialized `verify-all.sh` merge queue** — are modeled
  explicitly in §4. Authoring is *not* the bottleneck.
- **The win is breadth, not fewer spine rounds.** The spine always serializes (live CAS/ordering
  in C3; full-corpus shadow-equivalence in C4). Compression comes from (a) front-loading the
  independent lane during C1's design, and (b) the W0-L2 lever that makes **C2 a sibling of C1**.
- **Quality is held by construction:** 6 batched strict-P3 boards (author-family excluded,
  cross-provider 3-lens), mandatory negative fixtures that must fail-closed *before* any board
  certifies (mapped to SC-1..SC-9 in §5), and one-owner-per-hotspot discipline on
  `verify-all.sh` / `route_trust.py` / `route_redaction.py` / the SQLite schema.
- **C1 is a board-reviewed design-freeze barrier, not a parallel lane.** Its contract
  (identifiers, CAS predicate, append-only ordering, immutable content-addressed
  `route_resolution`, two-ledger no-cross-write wall, read-only emitter interface) is frozen and
  board-cleared before any of the 7 downstream consumers branch.
- **C5 stays deferred** behind a strict-P3 board sign-off on SC-4 shadow-equivalence — never
  behind a merely-green C4 test.

---

## 2. Wave 0 — Freeze the Contracts (the gated barrier)

Five freezable contracts. **Two corrections from the first draft:**
- **W0-L3 (capability schema) is a full strict-P3 board** (folded into Board D), not "schema
  review + 1 reviewer." Its no-`evidence_trust_tier` / no-write-path-to-receipt-inventory wall
  *is* the structural enforcement of §11.6 + §11.5.
- **W0-L4 (receipt binding) is pinned to Board A with an explicit receipt-interpretation
  charter** including the SC-7 grandfathering walk.

**Schema-consumer vs. engine-consumer split (the freeze lever's scope):**

| Class | Items | Can build pre-engine? |
|---|---|---|
| **Schema-consumers** | C2 (gate logic), RP-2 (cache shape), RP-1b (validation), I94 (template), RP-4 (profile-hygiene half) | **Yes** — against frozen schemas, no live store |
| **Engine-semantics-consumers** | C3, C4, RP-4 (run-state-hygiene half), RP-2 (cache *write path*) | **No** — require C1-impl merged; the freeze does not free them |

| Contract slice | Freezes | Unblocks | File home | Review tier |
|---|---|---|---|---|
| **W0-L1 — run-state core schema** | `run_id`/`dispatch_id`/`attempt_id`/`route_resolution_id`/`route_resolution_sha256` (types, format, FK rules); CAS predicate for attempt + `route_resolution` writes; append-only `run_event_log` monotonic ordering; immutable content-addressed `route_resolution` fields; **two-ledger no-cross-write wall** (`run_event_log` ⊥ `evidence_receipts`, neither carries `evidence_trust_tier`); read-only shadow-emitter interface | C1-impl, C3, RP-3, RP-2(cache), RP-4(run-state), C4, I94(route-state) | NEW `manifest/run-state.schema.yaml` + SQLite DDL | **Board A** |
| **W0-L2 — coverage-state schema** | `reviewed_tree_digest`/`review_scope_digest`/`base_tree_digest`/`pathspec_version`; coverage-manifest *home*, reconciled against W0-L1 | **C2 in full (Wave 1, sibling of C1)** | NEW coverage-manifest schema referenced by `lifecycle-receipt-inventory.schema.yaml` (additive, grandfathered) | **Board B** |
| **W0-L3 — capability-record schemas** | compositional `model/protocol/adapter/runner/sandbox_capabilities` + `policy_caps` → `effective_route_capabilities`; hard wall: **no `evidence_trust_tier` field, no write path to receipt inventory** | RP-2 cache shape, RP-3 prompt input | NEW capability-record schema (home reconciled w/ L1) | **Board D (full strict-P3)** |
| **W0-L4 — receipt↔resolution binding** | `route_resolution_sha256` dispatch-manifest field (additive, backward-compatible) | RP-3, C1 receipt part, SC-8 | `manifest/lifecycle-receipt-inventory.schema.yaml` (additive) | **Board A — charter includes receipt-binding + SC-7 grandfathering walk** |
| **W0-L5 — `.framework-version` lock format** | repo-root lock-file format + per-slice check contract | C3's #93 closure | NEW format spec | schema/fixture review |

**Wave-0 reconciliation protocol** (three agents authoring mutually-constraining schemas in
isolated trees is a divergence trap):
1. **A single schema-architecture owner authors all home/FK decisions first**, serially, in one
   tree (~half a contract round): the run-state home, the coverage-manifest home, the
   capability-record home, plus the L1↔L2↔L3 FK/reconciliation rules.
2. **Then fan out** to W0-T1/T2/T3 for the detailed schema bodies against those frozen homes.
3. **Mandatory cross-schema reconciliation checkpoint** before Boards A/B/D. No board convenes
   until the three schemas pass a joint consistency check (no contradicting home, no orphan FK).

**Why this is the de-risking barrier:** C1's contract is consumed by 7 work items; freezing it
wrong fans one design error into 7 divergent rebases. Wave 0 ships a *frozen contract doc +
schema + verify-all suite registration*, board-cleared, before any consumer worktree is cut.

**Highest-leverage single move:** freeze **W0-L2** and reconcile it against W0-L1. That severs
C2 from the spine.

---

## 3. Wave-by-Wave Execution

One team = one Claude Code subagent + ultracode in its own git worktree. **Worktree rule:** one
active slice/session = one dedicated worktree; the shared/root checkout is control-plane only
while parallel slices are live. Any two slices writing the same file in the same wave must be
isolated, and a missing slice worktree routes to `git worktree add`, not root-checkout reuse.
Before board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle
verification, run `git status --short --branch` in the slice worktree and confirm the expected
branch/head. **Contract-owner rule:** every shared-mutation hotspot has exactly one writer per
wave; all others consume read-only and stub against the published interface.

**Integration-rule (corrected):** runtime/state/fixture slices add **multi-line body blocks**
(40–240 lines, like the model-routing S1/S2/S3 loops) directly into `verify-all.sh`'s body, plus
possibly a one-line `checks=()` entry for a pure script. Therefore:
- The integration owner **hand-merges** these body blocks per wave (not mechanical concatenation).
- Each slice delivers: its standalone `verify-*.sh`, *and* the verify-all body block (or array
  entry) as a separate patch, *and* its negative fixtures.
- Budget explicit **integration-owner time per wave** (§4).

### Wave 0 — Contract Freeze (3 worktrees + 1 architecture pre-step, then boards)

| Step | Slice | Worktree / branch | Shared-file owner | Review tier |
|---|---|---|---|---|
| **W0-T0 (serial pre-step)** | home/FK architecture for L1+L2+L3 | `wt-schema-arch` (merged into the three trees) | architecture owner | feeds Boards A/B/D |
| W0-T1 | W0-L1 run-state + L4 receipt-binding + L5 version-lock | `wt-c1-state` / `v2/c1-durable-state` | **owner** of `manifest/run-state.schema.yaml` + SQLite DDL + additive `lifecycle-receipt-inventory.schema.yaml` field | Board A |
| W0-T2 | W0-L2 coverage schema | `wt-c2-coverage` / `v2/c2-coverage` | owner of coverage-manifest schema | Board B |
| W0-T3 | W0-L3 capability schema | `wt-rp2-capability` / `v2/rp2-capability` | owner of capability-record schema | Board D |

**Gate:** L1/L2/L4 must clear **Board A / Board B**, and L3 must clear **Board D**, before Wave 1
consumers branch. (L4 and L5 are folded into `wt-c1-state` so the L1↔L4 receipt-binding
reconciliation rides one charter; L5 may split into its own worktree if Wave-0 wall-clock is
critical, but L4 stays with L1.)

### Wave 1 — Build against frozen contracts (8 teams concurrent)

| Team | Slice | Worktree / branch | Contract owner / shared file | Review tier |
|---|---|---|---|---|
| T1 | **V2-C1 impl** (SQLite engine: CAS, ordering, atomicity, append-only `run_event_log`, immutable `route_resolution`, shadow scaffolding) | `wt-c1-state` | sole writer of SQLite DDL + `run-state.schema.yaml` | **Board A** |
| **T2** | **V2-C2** D.6 coverage binding (#86): additive `coverage_complete` gate against frozen W0-L1+W0-L2; **never touches the live engine** | `wt-c2-coverage` | sole writer of `scripts/verify-d6-gate.sh` (additive only) | **Board B** |
| T3 | **V2-RP-1b** setup UX + non-interactive installer → `.llm-dev/routes.yaml` | `wt-rp1b-setup` / `v2/rp1b-setup` | `scripts/install-adopter.sh` setup path; route-profile fixtures | light + **pre-committed scope assertion** |
| T4 | **V2-I92** stdin detachment (`</dev/null` external-CLI branches) | `wt-i92-stdin` / `v2/i92-stdin` | `scripts/dispatch-family-review.sh` | **Board C** (dispatch behavior) |
| T5 | **V2-I91** AST/comment-aware parser on `grep-code-only.sh` | `wt-i91-parser` / `v2/i91-parser` | `scripts/grep-code-only.sh` + `verify-grep-gates.sh` | **Board F** (verifier behavior) |
| T6 | **V2-I90** `retro_shaped` class **+** **V2-I66** docs RFC (sequential, disjoint files) | `wt-i90-i66` / `v2/i90-retro` | `scripts/_lib/verdict_shape.py` (I90); `docs/v2/` (I66) | I90 = light + reviewer **with a fail-closed smuggling negative fixture**; I66 = docs |
| T7′ | **V2-RP-2 W0-L3 conformance** (RE-SCOPED — probe half shipped in PR #113). Adapt `scripts/model-capability-assess.py` (which emits a non-conformant flat shape) to emit/validate the frozen W0-L3 `capability-record.schema.yaml`; add a harness→W0-L3 conformance check to `verify-capability.sh`; Board D re-asserts SC-2/SC-9 on live output. **No cache write path** — Wave 2. (D1: W0-L3 is canonical.) | `wt-rp2-capability` (reused) | `model-capability-assess.py` adapter + `verify-capability.sh` | **Board D** |
| T8 | **V2-RP-4 profile-hygiene** (route-profile secret-hygiene half; depends only on RP-1a, done; cache/run-state hygiene waits for Wave 2) | `wt-rp4-hygiene` / `v2/rp4-hygiene` | route-profile redaction fixtures (`scripts/_lib/route_redaction.py`) | **Board D** (profile redaction / secret-hygiene) |

**Review-tier corrections:**
- **I91** changes verifier behavior → its own verifier-behavior board scope. Mandatory negative
  fixture proves a comment/prose string can **never suppress a genuine code-only gate hit**.
- **I90** changes accepted artifact shapes → "light + reviewer" track **must** include a
  fail-closed fixture proving `retro_shaped` cannot smuggle a verdict-bearing artifact past the
  `## Verdict` requirement on a non-retro class.
- **RP-1b** gets a **pre-committed scope assertion**: a fixture/grep proving it emits/validates
  `routes.yaml` only and performs zero dispatch-time resolution. If that assertion fails, the
  slice is reassigned to **Board C before merge**.

**Split discipline:** RP-2 / RP-4 / I94 are *split*, not deferred whole — and their early halves
are **explicitly scheduled, not merely "eligible."** RP-2 probe logic (T7) and RP-4
profile-hygiene (T8) are first-class Wave-1 teams above; I94's template-only half runs in Wave 2
(T3 there), where it has no Wave-1 dependency pressure. The **engine-consuming halves** — RP-2
cache write path, RP-4 cache/run-state hygiene, I94 route-state carryover — wait for C1-impl / RP-3
in Wave 2/3. **Nothing downstream may assume a half "landed W1" unless it is an explicit Wave-1
team above** (the gap that previously left Wave 2's "RP-4 profile-hygiene landed W1" unbacked).

### Wave 2 — Capability + cache write-path beside the spine (3 teams concurrent)
Begins once **C1-impl is merged** (engine real). C2 is **not** here — it ran in Wave 1.

| Team | Slice | Worktree / branch | Contract owner / shared file | Review tier |
|---|---|---|---|---|
| T1 | **V2-RP-2** capability harness — cache **write path** against C1-impl (probe logic + role recs + evidence caps/expiry landed in W1 as T7) | `wt-rp2-capability` | capability-cache fixtures; reads C1 contract | **Board D** |
| T2 | **V2-RP-4** cache/run-state secret hygiene (profile-hygiene half landed W1) | `wt-rp4-hygiene` / `v2/rp4-hygiene` | **sole writer of `scripts/_lib/route_redaction.py`** (`route_trust.py` has **NO writer** — no Wave-2 slice modifies the trust predicate; see the owner table) | **Board A** (run-state) / **Board D** (cache) |
| T3 | **V2-I94 template** (sibling-object hardening register + Phase-C section) | `wt-i94-template` / `v2/i94-template` | handoff templates + `check-handoff.sh` | light (template) |

### Wave 3 — Resolver + state-bug closures (3 teams concurrent + spec pre-step)
Begins after C1-impl fully merged. **Gates (updated post-Wave-1 reconciliation):**
- **Spec pre-step (serial, before any Wave-3 board convenes; authored by
  per-deliverable spec-author sessions routed by the wave Orchestrator — the Meta
  Orchestrator only verifies freeze, per M-NA2):** author + freeze **S1**
  (`v2-wave3-run-state-recovery-and-retrieval-spec.md` — crash/partial-state semantics +
  the receipt→attempt-chain retrieval contract; Board-A/C3 charter input), **S2**
  (`v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` — Q9 failure
  policies, #122 watchdog state semantics, #124 died/recovered recipe on the v1.8
  provider-limited substrate, the full certifying-fallback operator-approval flow;
  Board-C charter input, frozen before RP-3's B.1), and **S3**
  (`v2-wave3-execution-risk-policy-schema-spec.md` — the addendum §4.1 home ruling's
  schema body + §11.9 invariant walk). Authoring a consuming slice without its frozen
  spec is a `spec-defect` halt (implementation-tracker deferred-spec register).
- **RP-3 may not branch until `RP-1b` merged AND `C1-impl` merged AND `RP-2` merged.** RP-3
  consumes real RP-2 outputs, so RP-2 completion is on RP-3's path.
- **RP-3 entry criteria additionally include EH-1/EH-2 board-ratified** (the route_trust /
  route_attestation pins, `docs/trackers/engineering-health.md`) — the resolver builds
  against pinned, board-ratified trust semantics, not unpinned ones.
- **Wave 3 start is gated on RP-4's run-state-hygiene PR being merged**, so no Wave-2 run-state
  writer overlaps C3's start. `wt-c1-state` is **strictly serial** across C1-impl → C3 → C4.

| Team | Slice | Worktree / branch | Contract owner / shared file | Review tier |
|---|---|---|---|---|
| T1 | **V2-C3** state bug closures #88/#89/#93 (prior-round rebind, in-flight registry, `.framework-version` lock) — reads+writes the **live store**; consumes frozen **S1**; carries one **EH-10** extraction if it touches `verify-lifecycle.sh` + the `run_state_store.py` share of **EH-8** if touched | `wt-c1-state` (serial spine reuse) | run-state registry; `.framework-version` | **Board C** |
| T2 | **V2-RP-3** route-resolution FSM (deterministic resolver + dispatch-attempt machine — **3 separate mechanisms, not one merged FSM**, §6.5); builds against real RP-2 outputs; consumes frozen **S2 + S3**; **acceptance includes the one-directionality negative fixture** (lifecycle layer has NO write path to `route_resolutions` — attempted write → rejected); folds in the `route_attestation.py`/`adopter_root.py` share of **EH-8** and one **EH-10** extraction if it touches `dispatch-family-review.sh` | `wt-rp3-fsm` / `v2/rp3-fsm` | resolver verifier (new) | **Board C** |
| T3 | **V2-I94 route-state carryover** | `wt-i94-template` | consumes `route_resolution` | **Board C** |
| T4 (optional, off-spine) | **V2-I122 tactical half** — first-class `--timeout` process-group kill in `dispatch-family-review.sh` (`estimated_duration` state semantics ride S2/RP-3, NOT this slice) | own worktree | `dispatch-family-review.sh` (single writer for the flag) | **Board C** (dispatch behavior) |

**Also eligible during Wave 3 (independent, light):** `V2-I121` (permission allowlist),
`V2-I123` (telemetry roll-up, advisory-only), `V2-I125` (defense-in-isolation convention;
verifier-behavior tier if a lint ships), EH-9's small round-trip fixture, and EH-12 at the
Wave-2→3 boundary. **`V2-I126` stays design-first behind a strict-P3-capable board — no
wave orchestrator may pick it up as a point-fix.**

### Wave 4 — Shadow equivalence (1 team, serialized capstone + spec pre-step)

**Spec pre-step (before C4 branches; per-deliverable spec-author sessions, not the
Meta Orchestrator — M-NA2):** author + freeze **S4**
(`v2-wave4-vsm-transition-table-spec.md` — the formal state×event→state table over the
§6.4 ten-state vocabulary, guard predicates, re-entrance rules, halt-reason vocabulary;
also the required input to the **Q6 ownership ruling**, which must land before any
V2-LCP / FSM-runtime work opens) and **S5**
(`v2-wave4-sc4-shadow-equivalence-protocol-spec.md` — the definition of SC-4's "==",
the fixture-corpus composition, and divergence classification). **S5 is a BLOCKING
input to Board E: C4 cannot convene without S5 frozen, or the acceptance gate is
unfalsifiable** (Wave 1 shipped only the read-only `shadow_projection()` interface — no
comparison harness exists yet).

| Team | Slice | Worktree | Review tier |
|---|---|---|---|
| T1 | **V2-C4** shadow == reconstruction equivalence on fixture corpus per the frozen **S5 protocol**; reconstruction stays authoritative until pass | `wt-c1-state` | **Board E (spec-mandated by SC-4; S5 = blocking charter input)** |

**C5 deferred** — needs C4 + strict-P3 board approval on the scheduling-authority flip. Do not
pre-bless at Board E.

### Shared-file contract-owner table (all waves)
| Hotspot | Sole writer | Integration rule |
|---|---|---|
| `manifest/run-state.schema.yaml` + SQLite DDL | C1 team (`wt-c1-state`) | published as Wave-0 merge; consumers pin to merged commit |
| `scripts/verify-all.sh` (24-entry `checks=()` array **+** bespoke body blocks) | **rotating integration owner at merge time** — no feature branch edits it directly | each slice delivers its `verify-*.sh` + its array entry **or multi-line body block** as a patch + its negatives; owner **hand-merges** per wave, runs `verify-all.sh` once per merge in a single queue |
| `scripts/_lib/route_trust.py` | **NO writer** (Wave 2) | the chokepoint `STRICT_P3_ELIGIBLE_TRUST_TIERS` (L25) is a hard **prohibition**, not an ownership — no Wave-2 slice modifies the trust predicate (per `wave-1-build.md` + proposal §5.2/§11.6); **no consumer may add a path letting capability/route_resolution raise the tier** |
| `scripts/_lib/route_redaction.py` | RP-4 only | secret-redaction at write time |
| `scripts/verify-d6-gate.sh` | C2 only (Wave 1) | `coverage_complete` ANDed on top; `strict_p3_core` accept/reject path untouched |
| `manifest/route-profile.schema.yaml` | **frozen (PR #103)** — no writer | RP-1b validates against it; never edits it |

---

## 4. Critical Path & Time Model

**Irreducible sequential spine:**
```
RP-1a (done) → [Wave 0: C1 contract freeze + Board A] → C1-impl → C3 → C4
                                                          (Board A)  (Board C)  (Board E)
```
- `C1-impl → C3`: irreducible. #88/#89/#93 read+write the live store; C3's negative fixtures
  exercise live CAS/ordering — a frozen schema is not enough, the engine must exist.
- `{C1,C2,C3} → C4`: irreducible. C4 proves shadow == reconstruction over the *full* corpus.
- `C4 → C5`: irreducible by invariant + board sign-off. Deferred.

**Round accounting:**
| Plan | Rounds | Notes |
|---|---|---|
| Tracker sequential ("multiple days") | C1→C2→C3→C4 serial + periphery after | spine carries coverage + resolver work |
| Naive parallel | 3 build rounds | C1 a fat serial bottleneck blocking RP-3, pushing C2 a round late |
| **This plan** | **Wave 0 (thin) + 3 build rounds**; **3 board-rounds deep** | C2 (Wave-1 sibling) + RP-2/RP-3/RP-4/I94 pulled off spine |

**Cost model — the three under-priced resources, now explicit:**

**(a) Serialized `verify-all.sh` merge gate.** Clean run ≈ **195s single-threaded**; under
concurrency CLI contention slows it (call it **4–6 min effective**). With 14 slices, several
splitting into 2 PRs ≈ **18+ merges**, each needing at least one green pass plus re-runs after
hotspot conflict resolution. Floor: **~2–3.5h** of pure merge-gate wall-clock. The merge queue is
a **single serial resource** — concurrent teams do **not** get N× verify throughput.

**(b) Board turnaround.** There are **6 batched boards (A–F)**. Each = **(lenses × non-author
families) separate cross-provider dispatches**. With Claude authoring most state-core work, Claude
is excluded → non-author providers `codex`/`gpt` (both `openai`), `gemini` (`google`), and **`glm`
via the attested neuralwatt-opencode S6a route** (`neuralwatt`, strict-P3-eligible when wired; Qwen/
Kimi stay advisory). With Claude authoring, reaching 3 distinct eligible providers = `openai` +
`google` + `neuralwatt(GLM)`, so the attested GLM route is load-bearing for certification. A 3-lens
board over 2–3 non-author families ≈ **4–9 subagent dispatches**, each producing an artifact to
adjudicate, plus the mechanical `verify-lifecycle.sh --mode strict-p3` cardinality check, plus a
likely re-round on spine boards (A/C/E). **Board F (I91 verifier-behavior)** runs in the middle
rank parallel with B/C/D and is **off the spine**, so it adds board *work* but not board *depth*.
**Spine boards must run full 3-lens — no 2-family shortcut** (a 2-family board honestly certifies
`strict_p3_certified:false`).

**(c) Wave-0 reconciliation iteration.** The 3-schema home/FK reconciliation (§2) costs a serial
pre-step (~half a round) + a checkpoint; budget it rather than discovering contradictions at the
board.

**Honest wall-clock:**
| Component | Estimate |
|---|---|
| Wave-0 arch pre-step + 3 parallel schemas + reconciliation checkpoint | ~3–5h |
| 3 build rounds (authoring, parallelized) | ~9–15h |
| Serialized merge-gate floor (18+ verify-all passes + re-runs) | ~2–3.5h |
| Board turnaround (6 boards A–F, 3 deep), **zero re-rounds** | ~12–22h |
| **Subtotal (best case, no re-rounds)** | **~30–45h** |
| **+ one spine board re-round (A, C, or E)** | **+8–15h → 40–55+h** |

**Bottom line:** the compression vs. the tracker's "multiple days" is real and worth it — but it
is driven by **board batching + one-owner-per-hotspot + the C2 sibling lever**, not by authoring
speed. Plan for ~30–55h and treat board latency + the single merge queue as the governing
constraints.

**Portability caveat:** GNU `timeout` is **not** available on this macOS shell — any agent harness
assuming coreutils `timeout` will hang. Teams run **targeted** checks locally and defer full
`verify-all.sh` to the merge queue.

**What parallelism buys:** peak **8 concurrent teams in Wave 1** (C1-impl, C2, RP-1b, I92, I91,
I90/I66, RP-2-probe, RP-4-profile-hygiene). The independent lane + the scheduled schema-consumer
halves run *during* C1's build. The decisive re-classification is **C2 child→sibling**.

---

## 5. Quality Gates

**6 batched strict-P3 boards, by shared invariant surface, author-family excluded, cross-provider
3-lens via `scripts/dispatch-family-review.sh` + `scripts/emit-strict-p3-commands.sh`, cardinality
certified mechanically by `verify-lifecycle.sh --mode strict-p3`:**

| Board | Covers | Coherent risk | §11 invariants walked |
|---|---|---|---|
| **A — State Core** | W0-L1, W0-L4, V2-C1, RP-4(run-state) | Store soundness: CAS/ordering, append-only, immutable `route_resolution`, no secrets in state, two-ledger wall, receipt-binding (L4) + SC-7 grandfathering, **no historical-receipt restamping** | §11.5; no-restamping stop condition; §11.9 (secondary lens) |
| **B — Coverage Closure** | W0-L2, V2-C2 | Does `coverage_complete` ADD strictness without ever relaxing `strict_p3_core`? | §11.1, §11.3 |
| **C — Dispatch Behavior** | V2-RP-3, V2-I92, V2-C3, V2-I94(route-state), **V2-I122(tactical `--timeout`), V2-I124 (via frozen S2)** | Dispatch run/retry/fallback: P14-at-dispatch, no silent fallback, 3 separate mechanisms, **family cardinality unchanged**; the **S2 certifying-fallback operator-approval flow** (operator_decision event + revised board-plan + re-derived trust; visibility alone never keeps certification) | §11.1, §11.2, §11.4, §11.7 |
| **D — Capability Firewall** | **W0-L3**, V2-RP-2 | Capability score NEVER promotes trust; identity looked-up-not-parsed | §11.6 |
| **E — Shadow Equivalence** | V2-C4 | shadow == reconstructed on corpus before any flip (SC-4) **per the frozen S5 protocol (blocking charter input — no S5, no board)**; forged state ≠ consensus | §11.1, O9 |
| **F — Verifier Behavior** | V2-I91 | comment/prose can NEVER suppress a genuine code-only gate hit | §11.1, §11.3 |

**Board ordering:** `A → {B, C, D, F parallel} → E` = **3 board-rounds deep**. Board F is **off the
spine** — it gates only I91, not the `C1→C3→C4` chain, so it joins the middle rank without adding
depth. Spine boards (A/C/E) hold for full 3-lens.

**Light track (no board, parallel from day one):** RP-1b (with pre-committed zero-resolution
scope assertion), I94(template), I66, I90 (light + reviewer + smuggling negative fixture).

**Mandatory adversarial verification — negatives must exist and fail-closed BEFORE the board
certifies:**

| SC / invariant | Adversarial claim falsified | Negative fixture | Board |
|---|---|---|---|
| **SC-2** + §11.6 | max capability score promoted a self-asserted-router route to strict-P3 | `cap-maximal-self-asserted-router.*` → resolver yields non-strict; schema has no `evidence_trust_tier` field | D |
| **SC-9** + §5.6 | trust derivation parsed provider from a catalog id string (`zai-org/GLM-5.1-FP8`) | catalog id whose string implies first-party but registry says third-party → `derive_route_trust_tier` returns `self-asserted-router` (reads registry, not id; `route_trust.py:90`) | D |
| **SC-3** + Falsifier-B + §11.1 | (a) D.6 certified a tree whose governed code changed since review; (b) `coverage_complete` flipped a `strict_p3_core` verdict | (a) coverage-drift fixture → `verify-d6-gate.sh --strict-p3` exits non-zero; (b) v1-vs-v2 `strict_p3_core` set byte-identical over corpus. **Assert identity on `strict_p3_core` ALONE — overall D.6 is EXPECTED to diverge on the drift fixture** (§2.1/§13) | B |
| **SC-7** + no-restamping | adding coverage context restamped/invalidated an existing receipt | every existing receipt validates **unchanged** after coverage schema version added (grandfathered) | A + B |
| **SC-8** + §11.2/§11.5 | advisory open-model route produced strict-P3 evidence; connector minted a family slot | 1 run, 3 roles → 3 NeuralWatt models via 1 OpenCode connector; each its own `route_resolution_id`; zero strict-P3 receipts; family cardinality unchanged | C (+ D cross-check) |
| **SC-4** + §6.6/O8/O9 | shadow diverged from reconstruction; forged state manufactured consensus | full-corpus equivalence harness; tampered `run_event_log`/state object alters no `strict_p3_core` verdict | E |
| **§11.1/§11.4 (P14, no silent fallback)** | certifying fallback crossed family boundary with only a log; AI-authored cross-family pin slipped through | certifying cross-family fallback without operator-approval+board-plan-revision → rejected; AI-authored cross-family pin → rejected, operator pin → accepted (the full flow = frozen S2) | C |
| **resolver→lifecycle one-directionality (D6 wall, addendum §10)** | lifecycle-layer code wrote/mutated a `route_resolution` (the last convention-only wall) | attempted lifecycle-layer write to `route_resolutions` → rejected (same fail-closed discipline as the two-ledger wall fixtures) | C |
| **no raw secrets in state** | secret / secret-bearing endpoint stored in profile/cache/run-state | redaction negatives for cache + run-state snapshots (mind the OpenCode long-path high-entropy gotcha) | A (run-state) + D (cache) |
| **#88/#89 (C3)** | round-2 still needs `--artifact-path` re-cited; closure self-collides with in-flight entry | round-2 auto-binds (no `exit 64`); guard still fires on genuine drift; in-flight registry ≠ completed inventory | C |
| **I91 (verifier behavior)** | a comment/prose string suppressed a genuine code-only gate hit | prose containing a gate-trigger token inside a comment → gate still fires on the real code hit | F |
| **I90 (artifact class)** | `retro_shaped` smuggled a verdict-bearing artifact past `## Verdict` on a non-retro class | non-retro artifact tagged `retro_shaped` to skip `## Verdict` → rejected | light + reviewer |

**Per-slice baseline (every slice, no exceptions):**
```
git diff --check
bash scripts/verify-frontmatter.sh
bash scripts/verify-portability.sh
<targeted fixture/verifier check for the touched contract>   # run locally
bash scripts/verify-all.sh   # run serially in the merge queue, NOT concurrently per-team
```
Runtime/verifier/state slices (C1, C2, C3, C4, RP-2, RP-3, RP-4, I90, I91, I92) additionally ship
forgery + historical-compatibility + "configuration is not evidence" negatives, each registered in
`verify-all.sh` via the integration owner's hand-merged per-wave pass.

---

## 6. Guardrails

**C1 wrong-contract de-risking (central risk):** C1's contract is consumed by **7 work items**
(C2, C3, C4, C5, RP-2-cache, RP-3, I94-route-state). A wrong freeze fans into 7 divergent rebases.
C1 ships a **frozen contract doc + schema + verify-all entry**, board-cleared (Board A), **before
any consumer worktree branches.** Wave 0 *is* this barrier; the §2 reconciliation protocol prevents
the three schemas from diverging in isolation.

**Forced splits (mandatory):**
- **V2-I94** → template-only (Wave 1) / route-state carryover (Wave 3, behind RP-3+C1).
- **V2-RP-4** → profile-hygiene (Wave 1) / cache+run-state-hygiene (Wave 2, behind RP-2+C1;
  run-state half must merge before Wave 3 starts).
- **V2-RP-2** → probe logic (Wave 1, against L3) / cache write path (Wave 2, against C1-impl).

**Explicit dependency gates:**
- **RP-3 may not branch until RP-1b merged AND C1-impl merged AND RP-2 merged.**
- **Wave 3 may not start until RP-4's run-state-hygiene PR is merged** (single-writer guarantee on
  run-state files across the Wave-2/Wave-3 boundary).

**Stop-condition tripwires (mapped to the slice where the temptation lives):**
| Stop condition | Slice | Failure mode to block |
|---|---|---|
| never flip scheduling authority before shadow-equivalence proven | C5 | flipping on a green test instead of Board E sign-off on SC-4 — **C5 stays deferred** |
| capability scores never promote trust | RP-2, RP-3 | resolver reading a capability score into eligibility — wall structural in `route_trust.py`; SC-2/SC-9 fixtures mandatory; W0-L3 wall board-certified at freeze (Board D) |
| never restamp/reclassify historical receipts | C2, C1/Board A | back-stamping existing receipts; rewriting `route_resolution`/`run_event_log` to restamp — SC-7 grandfathering + Board A tamper fixture mandatory |
| never count serving_provider/execution_cli/wire_protocol toward strict-P3 cardinality; never parse provider from model-id | RP-1b, RP-2/RP-3 | parsing `zai-org` as provider/family — first-hyphen rule is **family tokens only**, never catalog ids; SC-9 guard |
| never store raw secrets / secret-bearing endpoints | RP-1b, RP-4, C1 | secret landing in routes.yaml or run-state snapshot — redaction at write time |
| never change `strict_p3_core` accept/reject meaning | C2, RP-3 | Falsifier-B identical-`strict_p3_core` run mandatory (assert on core alone, not overall D.6) |

**Scope-creep tripwires past §10 non-goals:**
- **C1** ships **schema + read-only emitter scaffolding only** — no transition executor, no
  scheduler loop, no wire protocol (`import fsm` forbidden; SC-6 greps for it).
- **RP-3** keeps the **three mechanisms separate** (deterministic resolver ≠ dispatch-attempt
  machine ≠ lifecycle machine, §6.5). A single "route FSM" is a §10 violation.
- **C2** must not cross into authenticity (rung 3 = #66, design-only); "while binding the tree,
  also sign it" breaks P9-verbatim.

**Branch hygiene:** verify `git merge-base HEAD origin/main` before every push/PR — concurrent
sessions reposition branches. Coverage binds to *tree* not SHA precisely because SHA equality is
unreliable here. Treat `verify-all.sh` slowness under concurrency as CLI contention, not failure.

---

## 7. Kickoff Sequence (HISTORICAL — Wave 0 executed 2026-06-23; retained as record)

**Step 1 — Run the Wave-0 schema-architecture pre-step (serial, ~half a round).** One owner
authors the run-state home, coverage-manifest home, and capability-record home + the L1↔L2↔L3
FK/reconciliation rules in `wt-schema-arch`. This is the single most dangerous hidden coupling and
must not be left to three isolated agents.

```bash
# from repo root, main up to date
git worktree add ../wt-schema-arch -b v2/schema-arch origin/main
# author: run-state home, coverage-manifest home, capability home, cross-schema FK rules
# COMMIT the frozen home/FK decisions on v2/schema-arch — the three contract worktrees branch FROM
# this commit, so it MUST exist before Step 2 (branching from origin/main would skip it and
# reintroduce the exact cross-schema divergence Wave 0 exists to prevent).
git -C ../wt-schema-arch add -A
git -C ../wt-schema-arch commit -m "v2 Wave 0: schema homes + L1/L2/L3 FK reconciliation rules"
```

**Step 2 — Fan out the 3 contract-freeze worktrees, branching FROM `v2/schema-arch` (NOT
`origin/main`)** so each inherits the frozen homes/FK rules:

```bash
git worktree add ../wt-c1-state       -b v2/c1-durable-state  v2/schema-arch   # W0-L1 + L4 + L5
git worktree add ../wt-c2-coverage    -b v2/c2-coverage       v2/schema-arch   # W0-L2
git worktree add ../wt-rp2-capability -b v2/rp2-capability    v2/schema-arch   # W0-L3
```
- **wt-c1-state** authors `manifest/run-state.schema.yaml` + SQLite DDL + immutable
  `route_resolution` record + `route_resolution_sha256` additive field on
  `lifecycle-receipt-inventory.schema.yaml` + `.framework-version` format. Deliverable = **frozen
  contract doc**, not engine code.
- **wt-c2-coverage** authors the coverage-state schema against the frozen home from Step 1.
- **wt-rp2-capability** authors the capability-record schema with the no-`evidence_trust_tier`-
  field wall.

**Step 3 — Cross-schema reconciliation checkpoint, then run Boards A, B, D.** Author each board's
deliverable manifest (`model_assignments` per `(phase, role, family)`) plus its dispatch-intent
file, then let `emit-strict-p3-commands.sh <manifest-path>` print the canonical dispatch + verify
block — that script exists precisely so handoffs don't drift on argument order, and **its manifest
argument is required** (it exits 64 without one). Two hard rules the wrapper enforces:

- `--lens` is the **plain role token** and must equal the intent entry's `role` *exactly*
  (`dispatch-family-review.sh` does `if intent.role != --lens: fail`). Real roles:
  `peer | alignment | adversarial | verifier`. A dotted form like `d6-board.adversarial` fails the
  cross-check.
- **Board identity** ("Board A / W0-L1") lives in the manifest, the `--dispatch-id`, and the
  `--artifact-path` filename — **never** in `--lens`.

Claude is author-excluded for these state-core schemas, so dispatch to `codex` + `gemini` + the
**attested `glm` route** (neuralwatt-opencode S6a) to reach 3 distinct eligible providers. The GLM
route must be wired (`opencode` CLI + `NEURALWATT_*` creds) and matched to its profile; `gpt` shares
`openai` with `codex` (no extra diversity) and Qwen/Kimi are advisory (uncountable). If GLM is not
operational, the board is provider-limited (`strict_p3_certified:false`).

```bash
# Emit the canonical, drift-free command block for a board from its manifest (manifest arg REQUIRED):
bash scripts/emit-strict-p3-commands.sh <board-a-manifest-path>

# Each emitted dispatch carries the FULL required flag set and a PLAIN --lens token (= intent.role);
# board identity is in --dispatch-id / --artifact-path / the intent file, not in --lens:
bash scripts/dispatch-family-review.sh \
  --family codex --lens adversarial --model auto \
  --prompt-file <prompt-path> \
  --dispatch-id wave0-L1-codex-adversarial \
  --artifact-path review-board/v2-wave0-L1-B.1-codex-adversarial.md \
  --intent-file <dispatch-intent.yaml> --result-file <dispatch-result.yaml>

# Then the mechanical cardinality/strict-P3 check (manifest arg REQUIRED):
bash scripts/verify-lifecycle.sh <board-a-manifest-path> --mode strict-p3
```
*(One role per dispatch; `--lens` is a bare token. Repeat per (family × role) until the board
reaches ≥3 distinct non-author families.)*

**Step 4 — Only after L1/L2/L4 clear Boards A/B and L3 clears Board D and the Wave-0 contracts
merge to `main`**, start Wave 1. C1-impl continues in `wt-c1-state` and **C2 in `wt-c2-coverage`**
(both already carry the `v2/schema-arch` base); RP-2 probe logic (T7) reuses `wt-rp2-capability`
from Step 2. The remaining teams branch from the post-Wave-0 `origin/main` (which now carries the
merged frozen schemas):

```bash
git worktree add ../wt-rp1b-setup  -b v2/rp1b-setup   origin/main   # T3
git worktree add ../wt-i92-stdin   -b v2/i92-stdin    origin/main   # T4
git worktree add ../wt-i91-parser  -b v2/i91-parser   origin/main   # T5
git worktree add ../wt-i90-i66     -b v2/i90-retro    origin/main   # T6
git worktree add ../wt-rp4-hygiene -b v2/rp4-hygiene  origin/main   # T8 (profile-hygiene half)
# T1 wt-c1-state, T2 wt-c2-coverage, T7 wt-rp2-capability already exist from Wave 0.
```

**Agent-team shape (every team):** one Claude Code subagent + ultracode in an isolated worktree;
the root checkout remains control-plane only while the wave is parallel. Each team runs
**targeted** local checks (frontmatter, portability, the touched verifier, negative fixtures)
— **not** full `verify-all.sh` per change (195s + macOS lacks `timeout`); delivers its
`verify-*.sh` + verify-all body-block patch (multi-line, not a one-line insert) + negatives to the
**integration owner**, who hand-merges per wave and runs `verify-all.sh` once per merge in the
single serial queue.

**The literal first command:** `git worktree add ../wt-schema-arch -b v2/schema-arch origin/main`,
then author the L1/L2/L3 home/FK reconciliation. That reconciled, board-cleared contract — frozen
before anything consumes it — is the gate the entire compressed path hangs on.
