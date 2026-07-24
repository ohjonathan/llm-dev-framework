---
id: v2-implementation-tracker
deliverable_id: llm-dev-v2
type: tracker
status: active
date: 2026-06-22
depends_on:
  - v2-master-proposal
  - v2-addendum-1-post-wave-1
  - v2-artifact-library-proposal
  - v2-goal-mode-integration-proposal
  - v2-loop-engineering-control-plane-proposal
  - v2-route-planner-proposal
  - v2-route-planner-tracker
  - model-routing-and-tooling-abstraction-tracker
---

# v2 Implementation Tracker

Proposal: `docs/v2/v2-proposal.md`
Artifact Library proposal: `docs/v2/artifact-library-proposal.md`
Loop-control RFC: `docs/v2/loop-engineering-control-plane-proposal.md`

This tracker turns the v2 master proposal into implementation slices. It sits
above the route-planner tracker and keeps two things explicit:

- what is already complete;
- which slices can run concurrently without collapsing v2's state, evidence,
  route, and strict-P3 boundaries.

## Status Summary

Updated 2026-07-23: `origin/main` is `66425afb` (**v2.0.3** tagged; release-prep PR #256).
**Move 6 is COMPLETE (7 of 7 slices merged, all certification HELD).** The current authoritative
open-issue register is the
[Wave-0 issue-closure execution ledger](../handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md)
— **18** open issues (75 total / 57 closed) at the 2026-07-23 reconciliation baseline; after this
cycle's #218 closure the live state is **17 open / 58 closed / 75 total**. The earlier 11-issue
framing is superseded. (Note: "issue-closure Wave 0" is a distinct program from the v2
contract-freeze wave documented in the "Wave 0 — Contract Freeze" section below — do not conflate
them.) The V2-I127 board debt must clear before any v2.1.0 tag.

Updated 2026-07-11: `main` and `origin/main` are `35e97bb3`; v2.0.2 is
`14ae340f`. V2-I96 merged through PR #177 (`c74398a6`), V2-I127 merged through
PR #199 (`a2832fb3`) and shipped in v2.0.2, and #201 closed through PR #216
(`5841ea00`). PR #216's D.6 status remains `withheld`; its verifier-adjacent
residual is assigned to the V2-I127 strict-P3 board in post-v2.0.2 Move 2.

Historical wave-closeout summary (updated 2026-07-05; Wave 4 merged;
**SPINE BUILT**): Wave 0 (contract freeze) is
board-certified (W0-L1/L4/L2 re-adjudicated as a real ≥3-family board 2026-06-27;
W0-L3 Concur 3/3; W0-L5 light review). **Wave 1 MERGED** via PR #118 (`e2e57e05`,
2026-06-27). **Wave 2** (capability cache write-path + hygiene) **MERGED**
2026-07-03 (#144/#145/#146/#147). **Wave 3** (resolver FSM + state-bug closures)
**MERGED** 2026-07-04 (C3 #160 `9d2e99ab`; RP-3 #161 `0b26c464`; tracker #162
`09436120`). **Wave 4** (shadow-equivalence capstone, V2-C4) **MERGED** 2026-07-05
(Wave-4 prompt + Q6 ownership ruling #167 `878e88b2`; C4 #168 `23ed1636`); `main` @
`28f95127`. **The spine is built: C1 (#118) + C3 (#160) + C4 (#168) — Move 6
(post-spine backlog, design-first) now opens** (V2-LCP additionally unblocked by
the Q6 ruling). C5 stays deferred (never pre-blessed).

Completed (on `main`):

- `V2-RP-1a` / `RPUX-1a`: `.llm-dev/routes.yaml` route-profile contract,
  schema, semantic verifier, fixtures, and v2 docs (PR #103).
- `V2-C1`: durable run-state store (SQLite, runtime integrity gates g1–g3,
  immutable `route_resolution` records, read-only `shadow_projection()`
  interface; the SC-4 comparison harness is `V2-C4` (frozen S5, now merged #168)).
- `V2-C2`: D.6 `coverage_complete` gate + reviewed-tree coverage binding.
- `V2-RP-2` — **T7′ half only**: the shipped harness (#113) is bound to the
  frozen W0-L3 `capability-record.schema.yaml`. The durable **cache write-path
  half shipped in Wave 2** (#144), and route-resolver consumption shipped via RP-3 (Wave 3, #161).
- `V2-RP-4` — **profile-hygiene half only** (T8). The **cache/run-state
  hygiene half shipped in Wave 2** (#145).
- `V2-I90` retro_shaped class, `V2-I91` comment-aware gates (multi-line
  tokenization residual → issue #150), `V2-I92` stdin detachment, `V2-RP-1b`
  first-run setup, `V2-I66` signed-provenance RFC (design-only, unchanged P9).
- `V2-I96` Goal-Mode Integration (PR #177 `c74398a6`).
- `V2-I127` Advisory Falsification Review Loop implementation (PR #199
  `a2832fb3`, released in v2.0.2); its strict-P3 board debt remains outstanding.

Completed since the 2026-07-01 snapshot (see the per-wave sections + Slice Table):
`V2-RP-3` route-resolution FSM (Wave 3, #161 `0b26c464`), `V2-C3` state-bug closures
(Wave 3, #160 `9d2e99ab`), **`V2-C4` shadow-reconstruction equivalence (Wave 4,
#168 `23ed1636` — spine built)**, the `V2-RP-2` cache write-path + `V2-RP-4`
cache/run-state hygiene halves + `V2-I94` template-only (Wave 2, #144/#145/#146),
deferred specs **S1–S5 frozen** (#156/#157/#158/#166/#165), and the **Move-4
salvage** slices `V2-I121`/#234 (permission allowlist), `V2-I122`/#235 (tactical
`--timeout` kill), and `V2-I95`/#237 (non-gating Artifact Library) merged
2026-07-18, the **Move-6** light slice `V2-I123`/#243 (advisory
`dispatch-telemetry` roll-up; #123 CLOSED/COMPLETED) merged 2026-07-20, and the
**Move-6** Board-C slice `V2-I124`/#245 (advisory per-seat provider/route state
timeline; #124 CLOSED/COMPLETED; maintainer merge-override, certification HELD)
merged 2026-07-22. The remaining Move-6 slices then merged: `V2-I129`/#248 (opt-in
capture hygiene; #129 CLOSED/COMPLETED) 2026-07-22, `V2-I87`/#250 (substrate-aware
lean-prompt mode; #87 CLOSED/COMPLETED) 2026-07-23, and `V2-I125`/#253 (raw-sqlite
guard + defense-in-isolation convention + EH-15-C; #125 CLOSED/COMPLETED; EH-15-C
complete) 2026-07-23 — all advisory / provider-limited with **certification HELD**.
**Move 6 is COMPLETE (seven of seven); no Move-6 slice is strict-P3 certified**
(quorum never reached — AGY 1.0.8 < certifying 1.1.1 + intermittent GLM route
failures). Cycle closeout: `docs/v2/retros/move-6-backlog-close-retrospective.md` +
`docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md`.

Outstanding post-v2.0.2 work (sequenced by the canonical Moves 0–6 tracker):

- V2-I127 strict-P3 board debt plus the folded PR #216 verifier residual;
- loop-control-plane / FSM runtime guard registry, controller-decision, and replay
  integration (`V2-LCP`) — **additionally unblocked by the Q6 ownership ruling**
  (llm-dev owns the canonical VSM; addendum-2);
- policy-sovereign FSM governance tiers (`V2-FSM-GOV`, PR #74);
- `V2-I126` author-side adversarial pass (strict-P3-capable board); `V2-I66`
  signed-provenance implementation (design done, post-spine);
- light backlog: the era-gated verifier follow-ups (#149 R30-B, #153
  verify-lifecycle at-rest hook, #150 I91 multi-line) — `V2-I125` is **complete**
  (Move 6 slice 7, PR #253; mechanical raw-connect lint shipped; EH-15-C complete);
- `V2-C5` authority flip — **deferred** (needs C4 (done) + a separate
  strict-P3-capable board sign-off; never pre-blessed).

## FSM Proposals — Registered, Consolidation Deferred

Two FSM-related proposals are registered as **post-spine** backlog and are
complementary layers of one thesis, not competitors:

- `V2-LCP` (`docs/v2/loop-engineering-control-plane-proposal.md`) — the FSM
  **runtime**: guard registry, controller decisions, execution ledger, replay.
- `V2-FSM-GOV` / [PR #74](https://github.com/ohjonathan/llm-dev-framework/pull/74)
  — the FSM **governance**: T0-T4 autonomy tiers, process-vs-evidence
  sovereignty, downgrade discipline. (Proposal doc
  `docs/proposals/policy-sovereign-fsm-governance-proposal.md` lands on #74's
  merge; it is not yet on `main`.)

`V2-LCP` depends on the `C1`-`C3` state core; `V2-FSM-GOV` additionally on `C4`
(shadow-equivalence / replay). Both are post-spine backlog. **The spine is now built (Wave 4 merged 2026-07-05), so
consolidating them into one canonical FSM narrative is now Move-6 eligible** (it was
intentionally deferred until the spine was built through Wave 4). Neither proposal weakens strict-P3, D.5/D.6, or merge authority.

## Preserved Invariants

- v2 changes how state is held, not what strict-P3 means.
- `family` remains the sole lineage/cardinality axis.
- `serving_provider`, `execution_cli`, and `wire_protocol` do not add
  strict-P3 cardinality.
- `evidence_trust_tier` is verifier-derived or clamped.
- Receipts remain the evidence ledger; route profiles, route resolutions,
  capability scores, and run-state records are not consensus evidence.
- Historical receipts are grandfathered and are not restamped, upgraded, or
  downgraded.
- Route/capability state may affect scheduling and recommendations, but cannot
  promote a self-asserted route to strict-P3.
- P14 remains intact: AI-authored cross-family model pins are rejected.
- SQLite is the planned authoritative run-state/event store; mutable YAML is
  operator configuration only.

## Execution Handles

v2 follows the rule: **docs remain canonical; GitHub issues are execution
handles.** The proposal, tracker, manifests, review artifacts, and receipt
inventory define scope and certification truth. A GitHub issue gives agents a
small operational packet for one implementation slice, blocker, or framework
defect, and MUST link back to the canonical doc/tracker row it summarizes.

Before dispatching a slice or blocker, the orchestrator records one of:

- a GitHub issue URL / number;
- a PR URL for work that completed before this rule was introduced;
- an explicit tracker note that no issue is needed because the work is
  docs-only, already represented by a parent issue, or intentionally deferred.

If an issue and this tracker disagree, this tracker wins and the issue is
updated. Closing an issue is a release/action claim: it requires the relevant
review, D.6 gate where applicable, validation evidence, and tracker update to
be complete.

| Handle | Applies to | Canonical home |
| --- | --- | --- |
| Proposal PR / issue [#236](https://github.com/ohjonathan/llm-dev-framework/issues/236) | `V2-I95` Artifact Library. The docs-only proposal PR registered the slice; issue #236 was the implementation execution handle for the GitHub-boundary six; **merged via PR #237 (squash `4371d63a660b87494739b04291bc9e69d704b036`); #236 CLOSED (completed) 2026-07-18 (Move 4 closeout)**. | `docs/v2/artifact-library-proposal.md`, `docs/v2/artifact-library.md`; this tracker |
| PR #177 | `V2-I96` Goal-Mode Integration: generated goal cards for human-orchestrator-owned goal-mode launches; complete at `c74398a6`. | `docs/v2/goal-mode-integration-proposal.md`; this tracker |
| PR #199 | `V2-I127` Advisory Falsification Review Loop implementation; merged at `a2832fb3` and released in v2.0.2. Strict-P3 board debt remains and absorbs PR #216's verifier residual. | `docs/v2/specs/v2-i127-advisory-falsification-review-loop-spec.md`; this tracker |
| Issue #208 | `V2-LCP` Loop Engineering Control Plane / FSM Runtime umbrella registration (FSM **runtime** layer; complements `V2-FSM-GOV`/#74). | `docs/v2/loop-engineering-control-plane-proposal.md`; this tracker |
| PR #74 (draft) | `V2-FSM-GOV` policy-sovereign FSM governance proposal (FSM **governance** layer; complements `V2-LCP`). | draft [PR #74](https://github.com/ohjonathan/llm-dev-framework/pull/74) (proposal doc `docs/proposals/policy-sovereign-fsm-governance-proposal.md` lands on merge — not yet on `main`); this tracker |
| PR #103 | `V2-RP-1a` route-profile contract already completed before this rule. | `docs/v2/trackers/route-planner.md`; `docs/v2/route-planner-proposal.md` |
| PR #113 | `V2-RP-2` advisory capability harness already completed before this rule; Wave-1 T7' still binds it to W0-L3. | D1 below + `V2-RP-2` row; W0-L3 canonical schema `manifest/capability-record.schema.yaml` |
| #201 / PR #216 | Advisory falsifier capability benchmark merged and issue closed at `5841ea00`. D.6 remains honestly `withheld`; the verifier-adjacent residual is assigned to the V2-I127 strict-P3 board rather than treated as open route-planner implementation. | `docs/v2/specs/issue-201-falsifier-capability-spec.md`; `manifest/issue-201-falsifier-capability.yaml`; `review-board/issue-201-falsifier-capability-D.6-final-approval.md`; RPUX-2 |
| #66 | `V2-I66` signed-provenance RFC and threat model. | `V2-I66` row; `docs/r28-r29-signed-provenance-design.md` |
| #86 | `V2-C2` reviewed-tree coverage binding. | `V2-C2` row; `docs/v2/v2-proposal.md` §§7.1, 7.3, 9 |
| #87 | Route/capability lean-prompt follow-up. **Move 6 `i87-lean`: MERGED 2026-07-23 via PR #250 (squash `ee0aab1`); #87 CLOSED/COMPLETED. Board C ADVISORY lifecycle B.1→D.2→D.5 (3/3 rounds), maintainer merge authority, cert HELD.** | `V2-RP-2` / route-planner rows; `docs/v2/v2-proposal.md` §§5, 7.2 |
| #88, #89, #93 | `V2-C3` state bug closures. | `V2-C3` row; `docs/v2/v2-proposal.md` §7.1 |
| #90 | `V2-I90` retro-shaped artifact class. | `V2-I90` row; `docs/v2/v2-proposal.md` §§7.4, 14 |
| #91 | `V2-I91` comment-aware/code-aware grep parser. | `V2-I91` row; `docs/v2/v2-proposal.md` §§7.2, 14 |
| #92 | `V2-I92` stdin detachment. | `V2-I92` row; `docs/v2/v2-proposal.md` §§7.5, 14 |
| #94 | `V2-I94` handoff-template state. | `V2-I94` row; `docs/v2/v2-proposal.md` §§7.4, 14 |
| #107, #108, #109 | Wave-1 Phase-U provider/verification unblocks. | `docs/v2/orchestrator-prompts/wave-1-build.md` §3 Phase U; Wave-1 carry-forward gate rows below |
| #121 | `V2-I121` permission-allowlist template + `llm-dev init-permissions`. | `V2-I121` row; `docs/v2/v2-addendum-1-post-wave-1.md` §7 |
| #122 | `V2-I122` dispatch watchdog — split: state semantics → S2/RP-3; tactical `--timeout` kill → Board-C slice (**landed in Move 4**, PR #235 `88cdf97`; #122 closed). | `V2-I122` row; addendum §7; S2 register row |
| #123 | `V2-I123` per-dispatch wall-clock telemetry roll-up (advisory-only, never evidence). | `V2-I123` row; addendum §7 |
| #124 | `V2-I124` mid-lifecycle substrate died/recovered fallback — folds into S2 + RP-3. | `V2-I124` row; addendum §5/§7; `docs/specs/v1.8-provider-limited-fallback-spec.md` |
| #125 | `V2-I125` defense-in-isolation test convention; guard for the C1 raw-connect residual. | `V2-I125` row; addendum §7/§11 |
| #126 | `V2-I126` author-side adversarial production-path pass before D.6 — **strict-P3-capable board required; additive-gate-only framing; never light-track.** | `V2-I126` row; addendum §7 |

## Slice Table

| Slice | Scope | Depends on | Can run with | Status |
| --- | --- | --- | --- | --- |
| `V2-RP-1a` | Route profile contract for `.llm-dev/routes.yaml`: schema, semantic verifier, fixtures, docs. | v1 model-routing S1-S6/S6a | Complete before dependent route-planner work | complete |
| `V2-RP-1b` | First-run setup questions and non-interactive installer/profile inputs that populate or validate `.llm-dev/routes.yaml`. | `V2-RP-1a` | `V2-C1`, `V2-I90`, `V2-I91`, `V2-I92`, docs-only `V2-I66` | **complete** — Wave 1 light track, merged PR #118 (`e2e57e05`) |
| `V2-RP-2` | Capability assessment harness for concrete route tuples such as GLM/Qwen/Kimi via OpenCode/Neuralwatt; role recommendations with evidence caps and expiry. | `V2-RP-1a`; preferably `V2-RP-1b` | `V2-C1`, `V2-C2`, `V2-I90`, `V2-I91`, `V2-I92` | **T7′ half complete** — harness (#113) bound to the frozen W0-L3 schema, strict-P3 certified (Board D), merged PR #118. The schema fork (D1 below) is resolved. **Cache write-path half complete** (Wave 2 T1, #144 `bff842f7`); **resolver consumption complete** via `V2-RP-3` (Wave 3, #161). |
| `V2-RP-3` | Route-resolution FSM: deterministic resolver plus dispatch-attempt state machine interface, separate from A/B/C/D/E lifecycle. **Acceptance includes a negative fixture proving the resolver→lifecycle interface is one-directional by verifier, not convention: lifecycle-layer code has no write path to `route_resolutions` (attempted write → rejected).** Charter consumes deferred specs S1–S3 (frozen before RP-3's B.1 convenes). **Entry criteria: EH-1/EH-2 route-trust + route-attestation pins board-ratified** (`docs/trackers/engineering-health.md`); folds in the `route_attestation.py`/`adopter_root.py` share of **EH-8** (exceptions-not-exits) and one **EH-10** extraction if the slice touches `dispatch-family-review.sh`. | `V2-RP-1b`, `V2-C1`; uses `V2-RP-2` outputs when present | `V2-C2`, `V2-C3`, template-only part of `V2-I94` | **complete** — strict-P3 certified (Board C, `strict_p3_review_complete`, D.6 exit 0; two D.4 rounds, three separate mechanisms), merged PR #161 `0b26c464` (2026-07-04). See Wave 3 section. |
| `V2-RP-4` | Profile, capability-cache, and run-state secret hygiene beyond the RPUX-1a route-profile checks. | `V2-RP-1a`; cache/run-state portions depend on `V2-RP-2` and `V2-C1` | `V2-RP-1b`, `V2-RP-2`, `V2-C1` | **profile-hygiene half complete** (T8, strict-P3 certified Board D, merged PR #118; `#api_key:` comment-key residual → Wave 2). **Cache/run-state hygiene half complete** (Wave 2 T2, #145 `32dd94eb`). |
| `V2-C1` | Durable state core: SQLite store, run identifiers, append-only `run_event_log`, CAS/ordering semantics, immutable `route_resolution` records, and shadow emitter scaffolding. | v2 master proposal; `V2-RP-1a` for route profile snapshot shape | `V2-RP-1b`, `V2-RP-2`, `V2-I90`, `V2-I91`, `V2-I92` | **complete** — strict-P3 certified (Board A), merged PR #118. Shadow emitter shipped as the read-only `shadow_projection()` interface only (the SC-4 comparison harness is `V2-C4`, frozen S5, now merged #168). Raw-`sqlite3.connect` bypass = documented deferred hardening (addendum §11). |
| `V2-C2` | D.6 coverage binding for #86: reviewed tree/scope digest, governed-code pathspec diff, additive `coverage_complete` gate that never relaxes `strict_p3_core`. | `V2-C1` or a reviewed compatibility design for where coverage manifests live | `V2-RP-2`, `V2-RP-3`, `V2-I90`, `V2-I91`, `V2-I92` | **complete** — strict-P3 certified (Board B), merged PR #118 (`manifest/coverage-manifest.schema.yaml` + D.6 gate wiring). |
| `V2-C3` | State bug closures for #88/#89/#93: prior-round artifact rebinding, in-flight dispatch registry, and repo-root `.framework-version` lock. Folds in one **EH-10** extraction if the slice touches `verify-lifecycle.sh` (`docs/trackers/engineering-health.md`). | `V2-C1` | `V2-C2`, `V2-RP-3`, template-only part of `V2-I94` | **complete** — strict-P3 certified (Board C, `strict_p3_review_complete`, D.6 exit 0; one D.4 round + a post-D.6 pre-merge fix; recovery classifier + posture wired into the C1 spine; g1–g3 intact), merged PR #160 `9d2e99ab` (2026-07-04). See Wave 3 section. |
| `V2-C4` | Shadow reconstruction equivalence: prove shadow state equals artifact reconstruction on the fixture corpus; reconstruction remains authoritative for scheduling until this passes. | `V2-C1`, `V2-C2`, `V2-C3` | Independent point-fixes only | Board E strict-P3 certified 2026-07-05 — B.1+D.2+D.5 3-family unanimous Approve (codex + gemini-AGY + attested-glm; anthropic excluded), `strict_p3_review_complete`, D.6 gate exit 0, all §5 negatives fail-closed incl. the V2-I125 vacuity guard, SC-2 wall intact, reconstruction still authoritative (no C5 flip). Harness `scripts/_lib/shadow_equivalence.py` + 9-row corpus; board `v2-c4-shadoweq`. **PR #168 cross-provider review found one P1 the board missed** — a `recovery_states={}` fail-closed bypass in `compare_projections` (byte-equal terminal-unrecoverable could pass; partial could look complete) — fixed in a D.4 round (per-run recovery coverage enforced; D.4 fix-summary), plus reviewer nits (verify_all claim precision, RFC-8785 NFC note). **Re-certified 2026-07-05: D.2+D.5 re-run 3-family on the fixed tree (9/9 Approve; B.1 stood), `strict_p3_review_complete`, D.6 gate exit 0.** **MERGED PR #168 `23ed1636` (2026-07-05) — SPINE BUILT (C1+C3+C4); Move 6 opens. See Wave 4 section.** |
| `V2-C5` | Optional authority flip for scheduling only; certification remains receipt/verifier-based. | `V2-C4` plus strict-P3-capable board approval | None recommended | deferred |
| `V2-LCP` | Loop Engineering Control Plane / FSM Runtime umbrella (FSM **runtime** layer): define guard-registry, controller-decision, execution-ledger, certification, concurrency, and replay integration across the V2 state model; wrap existing v1.10.3 controls rather than reimplementing them. Complements `V2-FSM-GOV`. | `V2-C1`, `V2-C2`, `V2-C3`; v1.10.3 PR160 primitives | `V2-RP-3`, `V2-I90`, `V2-I91`, `V2-I94` | Issue #208; design-first post-v2.0.2 Move 5. Freeze the contract after non-author review; no build is authorized in this cycle. |
| `V2-FSM-GOV` | Policy-sovereign FSM governance (FSM **governance** layer, PR #74 draft): T0-T4 adaptive governance tiers, minimum-tier/downgrade discipline, process-vs-evidence sovereignty boundary, and replay/simulation before policy sovereignty. Complements `V2-LCP`. | `V2-C1`-`V2-C4` spine; `V2-LCP` | `V2-LCP` | proposal drafted (PR #74); registered; **Move 6 eligible (spine built; still gated on `V2-LCP`)** |
| `V2-I95` | Artifact Library: non-gating adapter/user-surface library for reusable artifact accelerators, starting with the GitHub boundary six (PR description, PR review comment, review response matrix, issue intake, issue closeout, changelog entry). | None; independent docs/template slice. Must preserve templates `00`-`24` lifecycle semantics and `lifecycle_effect: none`. | `V2-I94` template-only work, `V2-I90`, `V2-I91`, docs-only `V2-I66` | implementation drafted 2026-07-18 on `claude/i95-artifacts` (issue #236): six GitHub-boundary accelerators + `docs/v2/artifact-library.md` index + `scripts/verify-artifact-library.sh` (registered in `verify-all`), `lifecycle_effect: none` mechanically enforced; templates `00`-`24`/receipts/lifecycle/certification/release unchanged. MERGED 2026-07-18 via PR #237 squash `4371d63a660b87494739b04291bc9e69d704b036` after a 2-round Codex+GLM advisory review (no blocker) — maintainer-authorized docs/template merge, NOT strict-P3 certification; #236 CLOSED (completed) 2026-07-18 (Move 4 closeout) |
| `V2-I96` | Goal-Mode Integration: non-gating adapter/user-surface goal cards for human-orchestrator-owned `/goal` launches in Codex, Claude Code, AGY, or another goal-capable runtime. Cards summarize objective, context, boundaries, done criteria, and halt/surface rules while declaring `lifecycle_effect: none` and `evidence_effect: none`. | None; independent docs/tooling slice. Must preserve templates `00`-`24`, strict-P3 evidence semantics, worker-session contracts, receipts, and D.6 gates. | `V2-I95`, `V2-I94` template-only work, docs-only `V2-I66` | **complete** — merged through PR #177 `c74398a6`; boundary review is recorded in `review-board/v2i96-goalcard-boundary-review.md` |
| `V2-I127` | Advisory Falsification Review Loop: official non-certifying bootstrap/post-board falsification requests, implementation-orchestrator adjudication, same-session/fresh-session rerun rules, and additive D.6 blocker-resolved gate for v2.1.0+. Falsification remains outside strict-P3 evidence, D.5 verification, family cardinality, merge authority, and release authority. | EH-14/EH-15; V2-I95 boundary precedent | `V2-I95`, `V2-I126`, `V2-LCP` | **implementation complete** — merged through PR #199 `a2832fb3` and released in v2.0.2. Strict-P3 board debt plus PR #216's D.6-withheld verifier residual remain for post-v2.0.2 Move 2. |
| `V2-I90` | #90 retro artifact shape: first-class `retro_shaped` artifact class without `## Verdict` requirement. | None; independent point-fix | `V2-RP-1b`, `V2-RP-2`, `V2-C1`, `V2-I91`, `V2-I92` | **complete** — Wave 1 light track, merged PR #118 |
| `V2-I91` | #91 structural/code-aware parser for grep gates so comments and prose do not trip code-only checks. | None; independent point-fix | `V2-RP-1b`, `V2-RP-2`, `V2-C1`, `V2-I90`, `V2-I92` | **complete** — strict-P3 certified (Board F), merged PR #118. Multi-line shell-string / JS-template-literal tokenization residual is issue #150 in post-v2.0.2 Move 3. |
| `V2-I92` | #92 stdin detachment: uniformly detach stdin on external-CLI branches that do not deliver prompts through stdin. | None; tactical point-fix | Most slices; keep separate because it touches dispatch behavior | **complete** — merged at Phase-U quiescence + post-merge smoke, merged PR #118 |
| `V2-I94` | #94 handoff-template state: sibling-object hardening register plus Phase-C refinement section. Template-only part is independent; route-resolution carryover depends on `V2-RP-3`/`V2-C1`. | Split: none for template-only; `V2-RP-3` and `V2-C1` for route-state carryover | `V2-RP-3`, `V2-C3` | **template-only part complete** (Wave 2 T3, merged PR #146 `0c40e0c0`); route-state carryover = **Move 6 slice `i94-route` MERGED (2026-07-18, PR #239 squash `662b7566`)** — additive/optional `route_resolution_sha256` wired intent→result→receipt (both result writers) + prefix-preserving receipt copy + verifier intent/result/receipt consistency + read-only W0-L4 resolution warning (`--run-state-store`); no effect on `strict_p3_core`/trust/certification; legacy vs v2 `run_id` never equated. Merged under explicit maintainer authority with Board-C certification **HELD** (0 rounds, not certified); **#94 CLOSED as completed**; template-only #146 NOT reopened |
| `V2-I66` | #66 signed-provenance RFC and threat model. Design-only for v2.0; no crypto/verifier implementation and Section P9 remains unchanged. | Prefer `V2-C2` coverage design first, because authenticity is rung 3 after coverage rung 2 | Docs-only can run with `V2-RP-1b`; implementation deferred | **design complete** — Wave 1 light track, merged PR #118; implementation deferred (post-spine) |
| `V2-I121` | #121 permission-allowlist template + `llm-dev init-permissions` so lifecycle commands bypass the fail-closed auto-mode safety classifier. Adopter-surface tooling; no state object. | None; independent point-fix (Lane C) | Most slices | **MERGED via PR #234 (Move 4, 2026-07-18)**; light lifecycle, not strict-P3 certified; #121 closed |
| `V2-I122` | #122 dispatch watchdog — **split**: (a) state semantics (`estimated_duration` dispatch metadata; timeout → `attempt_failed(reason=timeout)` in `run_event_log`) → S2/`V2-RP-3` charter; (b) tactical `--timeout` process-group kill in `dispatch-family-review.sh` → its own Board-C-tier slice. | (a) `V2-C1`, S2; (b) none | `V2-C3` | tactical `--timeout` half **MERGED via PR #235 (Move 4, 2026-07-18)** under maintainer-authorized two-family concurrence (not strict-P3); the state-semantics half remains in S2/`V2-RP-3`; #122 closed |
| `V2-I123` | #123 per-dispatch wall-clock telemetry roll-up seeding `estimated_duration`. `run_event_log` timestamps already carry the raw data; the roll-up is advisory-only, **never evidence**. | `V2-C1` (merged) | Most slices | **COMPLETE — Move 6 slice 3 `i123-tele` MERGED via PR #243 (squash `a5bb81f8`, 2026-07-20)** under explicit maintainer merge authority; **#123 CLOSED/COMPLETED**. Read-only `scripts/llm-dev dispatch-telemetry` grouped by phase/role/executed-family (count, median, p90, max, advisory p90 seed, separate failed/wedged) + 47-assertion deterministic fixture. **Light slice — no strict-P3 board dispatched, 0 external review rounds (two local PR-review corrections R1/R2, not lifecycle-board rounds), not strict-P3 certified; telemetry never evidence.** |
| `V2-I124` | #124 provider-limited fallback when a substrate dies or recovers mid-lifecycle. Folds into S2 + `V2-RP-3`; canonical substrate `docs/specs/v1.8-provider-limited-fallback-spec.md`; resolves part of open questions Q2/Q9. | S2, `V2-RP-3` | `V2-C3` | RP-3 state semantics complete. **COMPLETE — Move 6 slice 4 `i124-fb` MERGED via PR #245 (squash `6746e256`, 2026-07-22; final source head `f577264e`)** under an **explicit maintainer merge-override with strict-P3 certification HELD** (not certified); **#124 CLOSED/COMPLETED**. Read-only `scripts/llm-dev provider-fallback-state` per-deliverable/seat provider/route state timeline (last-good-not-covering-HEAD, mechanical consecutive-failure counts, per-seat blocked/recovered transitions, no slice-wide boolean) + 74-assertion deterministic fixture. **Board C; two maintainer-authorized advisory, provider-limited B.1 rounds (2 of 3 external; round 2 = maintainer-approved limited 2-family; codex completed both, gemini/AGY + glm/NeuralWatt route-blocked; no strict-P3 board completed; 1 round remained at merge, strict-P3 re-adjudication queued).** Local PR-review / advisory-finding corrections R1–R6 (NOT lifecycle-board rounds); derived state never evidence. |
| `V2-I125` | #125 defense-in-isolation test convention: prove each security control fires in isolation (guards against silently-no-op'd controls). Generalizes the negative-fixture discipline; the honest guard for the C1 raw-`sqlite3.connect` residual. The SC-4 vacuity fixture discharged one application, not the general issue. **Guard-role discharge requirement: the remaining slice MUST ship the mechanical raw-`sqlite3.connect` lint plus the general defense-in-isolation convention; a docs-only convention does not discharge the guard role.** | None; independent framework-quality slice | Most slices | **2026-07-23: IMPLEMENTED in the Move 6 slice 7 `i125-eh15c` draft PR (`Closes #125`)** — the mechanical raw-`sqlite3.connect` lint (`scripts/verify-defense-in-isolation.sh` + AST scanner `scripts/_lib/raw_sqlite_scan.py`, registered in `verify-all.sh`) plus the general defense-in-isolation convention + non-vacuous fixtures; EH-15-C promotes the raw-connect guard and rejects the swallowed-capability-probe. Advisory, provider-limited board ran the full lifecycle B.1→D.2→D.5 (3 of 3 rounds, ceiling; codex/OpenAI + glm/NeuralWatt converged Approve/Approve at D.5, gemini/AGY version-gated at 1.0.8 → strict-P3 ≥3-family quorum never reached, **certification HELD**); + one maintainer PR-review P1–P5 correction pass (local, NOT a lifecycle round). **MERGED via PR #253 (squash `67c4d37`); #125 CLOSED/COMPLETED; Move 6 COMPLETE (7 of 7); EH-15-C complete.** |
| `V2-I126` | #126 author-side adversarial production-path pass before D.6. **Governance-sensitive: changes D.6 closure expectations. Additive-gate-only framing (like `coverage_complete` — may add strictness, never relaxes `strict_p3_core`); requires a strict-P3-capable review board; design-first; never light-track.** | Design doc first; `V2-C2` precedent | None recommended | open (**Move 6+** / post-spine; strict-P3-capable board) |
| `V2-I129` | #129 capture hygiene: opt-in, default-off deterministic head/tail truncation + gzip of raw lifecycle transcript/stderr captures, finalized & SHA-256-hashed (committed bytes as stored) BEFORE the dispatch result / receipt row is written; additive `transcript_or_log_sha256` + closed `capture_hygiene` receipt metadata + additive `verify-lifecycle`/`verify-family-dispatch` checks (bounded, zip-bomb-guarded gunzip feeding the redaction scan). Orthogonal to #214 (no evidence relocation/retention/deletion). | None; additive point-feature on the dispatch/capture path | Most slices | **COMPLETE — Move 6 slice 5 `i129-capture` MERGED via PR #248 (squash `a67f42a`, 2026-07-22; final source head `9e710adf615264710a69689239d596bf863f1604`)** under an **explicit maintainer merge-override with strict-P3 certification HELD** (not certified); **#129 CLOSED/COMPLETED** (auto-closed by the merged `Closes #129`). Default-off byte-for-byte compatible; every historical receipt/artifact unchanged; **no schema-version bump**. Full receipt/verifier **Board C**; maintainer-authorized **ADVISORY, provider-limited board RAN — B.1 → D.2 → D.5 (3 external rounds, ceiling reached, no Round 4)**: only gemini/AGY (advisory, 1.0.8) completed, codex route-degraded every round, glm/NeuralWatt creds-absent → **strict-P3 quorum never reached, certification HELD / not claimed** (the canonical verifier never emitted `strict_p3_review_complete`). All advisory findings + **two** maintainer PR-review falsification passes (R1: 4 P1 + 3 P2; R2: 3 residual) fixed on the branch (local PR-review corrections, NOT lifecycle-board rounds; the 3-round ceiling stood). The merge does not upgrade advisory evidence. |

### D1 — Capability-record reconciliation (schema fork; operator decision 2026-06-26)

Two capability-record shapes shipped to `main` from the two work tracks and **do not match**:

- **W0-L3 (canonical):** the frozen `manifest/capability-record.schema.yaml` — compositional
  `effective_route_capabilities` keyed by `route_key`, **Board D Concur 3/3** (the only fully-cleared
  Wave-0 contract), structural firewall (no `evidence_trust_tier`, `additionalProperties:false`).
- **Harness (non-conformant):** `scripts/model-capability-assess.py` (PR #113, merged 2026-06-24)
  emits a **flat shape** (`schema_version:1` / `recommendations` / `probes` / `trust_wall`) with **zero
  references to the W0-L3 vocabulary**. `verify-capability.sh` validates only the schema file; nothing
  asserts the harness output conforms to the board-cleared record.

**Decision: W0-L3 is canonical.** Re-opening it would discard the only clean board verdict. The fix is
an **adapter** so the harness emits W0-L3 records (the flat `recommendations[]` becomes a derived
view), plus a harness→W0-L3 conformance check, plus Board-D re-assertion of SC-2/SC-9 on **live**
output. This is Wave-1 **T7′** (re-scoped from "author probes" — the probes already shipped in #113).
The shared invariant spine did **not** fork (family-sole-cardinality, capability-never-promotes-trust,
no-secrets) — only the record artifact + sequencing diverged (RPUX-2 even shipped before RPUX-1b).

**Adjacent:** RPUX-2a (`docs/v2/trackers/rpux-2-orchestrator-bakeoff-and-route-control.md`, proposed)
is **not** a Wave-1 slice — it is a post-RP-3 route-control item (≈ V2-RP-5) that overlaps the RP-3
resolver FSM and must be reconciled against the §6.5 "three separate mechanisms / no merged FSM" rule
before acceptance.

## Wave 0 — Contract Freeze (complete; certified 2026-06-27)

> **Disambiguation:** this "Wave 0" is the **v2 contract-freeze** wave (the gated barrier that froze
> the five v2 state contracts, certified 2026-06-27). It is **not** the later **issue-closure
> Wave 0** (2026-07-23) whose scope is inventory reconciliation + #218 closure + Wave-1 handoffs; see
> the [Wave-0 issue-closure execution ledger](../handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md).

**Mode label:** `framework lifecycle`. The per-wave Orchestrator owns these rows; workers author the
deliverables (P1). Canonical runbook: `docs/v2/orchestrator-prompts/wave-0-contract-freeze.md`.

Wave 0 freezes the five v2 state contracts as board-cleared schemas before any of the 7 downstream
consumers branch. **Schemas + contract docs + fixtures + `verify-all.sh` registration ONLY** — no
engine code, no runtime, no downstream consumer files.

**Scope-lock allowlist (MAY write):** `manifest/run-state.schema.yaml` (new),
`manifest/coverage-manifest.schema.yaml` (new), `manifest/capability-record.schema.yaml` (new),
`manifest/lifecycle-receipt-inventory.schema.yaml` (additive only — sole writer `wt-c1-state`), the
SQLite DDL file, the `.framework-version` lock-format spec, new `scripts/verify-<contract>.sh`
(+ `scripts/_lib/` helpers + `verify-all.sh` registration, hand-merged by the orchestrator), Wave-0
contract docs under `docs/v2/`, fixtures under `examples/`, board lifecycle files
(`manifest/v2-wave0-*.yaml`, dispatch-intent/result, NEW receipt-inventory instances),
`review-board/v2-wave0-*` artifacts, and these Wave-0 tracker rows.
**MUST NOT write (halt `scope-violation`):** any engine/runtime code; any downstream consumer file;
`scripts/_lib/route_trust.py` accept/reject logic or anything changing `strict_p3_core`; any
historical receipt (no restamping / re-tiering / back-stamping).

**Boards:** strict-P3, author-family anthropic excluded; eligible non-author roster `codex (openai)`
+ `gemini (google)` + **attested GLM (`neuralwatt-opencode-glm-5-2-v1` → `attested-third-party`)** = 3
distinct eligible providers (GLM live-probe verified 2026-06-22). NOT provider-limited fallback.

| Contract | Scope | Owner worktree | Board | Status |
| --- | --- | --- | --- | --- |
| `W0-T0` | Schema homes (run-state / coverage-manifest / capability-record) + L1↔L2↔L3 FK reconciliation rules; serial pre-step the 3 contract worktrees branch FROM. | `wt-schema-arch` (`v2/schema-arch`) | feeds A/B/D | frozen |
| `W0-L1` | `manifest/run-state.schema.yaml` body + SQLite DDL: FK spine, CAS predicate, append-only `run_event_log`, immutable content-addressed `route_resolution`, two-ledger no-cross-write wall, read-only shadow-emitter interface. | `wt-c1-state` (`v2/c1-durable-state`) | A | **strict_p3_certified: true** — re-adjudicated 2026-06-27 (board `v2-wave0-l1-readj`: codex + gemini-via-AGY + attested-GLM, B.1+D.2+D.5, author=anthropic excluded; all 9 verdicts Approve, no preserved blocker). Supersedes the Wave-0 codex-only recommendation-only basis. Contract byte-unchanged. |
| `W0-L4` | Additive `route_resolution_sha256` field on `lifecycle-receipt-inventory.schema.yaml` (backward-compatible; existing receipts grandfathered). Sole writer `wt-c1-state`. | `wt-c1-state` | A | **strict_p3_certified: true** — re-adjudicated 2026-06-27 as a rider on board `v2-wave0-l1-readj` (the `route_resolution_sha256` field is in board scope, reviewed by all 3 families). Supersedes the Wave-0 recommendation-only basis. Field byte-unchanged. |
| `W0-L5` | `.framework-version` repo-root lock-format spec + per-slice check contract. | `wt-c1-state` | schema/fixture review | frozen (light review; no dedicated board) |
| `W0-L2` | `manifest/coverage-manifest.schema.yaml` body (tree-binding) + the additive coverage reference on the inventory (applied by `wt-c1-state`, not L2). | `wt-c2-coverage` (`v2/c2-coverage`) | B | **strict_p3_certified: true** — re-adjudicated 2026-06-27 (board `v2-wave0-l2-readj`: codex + gemini-via-AGY + attested-GLM, B.1+D.2+D.5, author=anthropic excluded; all 9 verdicts Approve, no preserved blocker). Supersedes the Wave-0 codex-only recommendation-only basis. Contract byte-unchanged. |
| `W0-L3` | `manifest/capability-record.schema.yaml` body; hard wall — no `evidence_trust_tier`, no receipt-inventory write path. | `wt-rp2-capability` (`v2/rp2-capability`) | D | Concur 3/3 (clean) |

**Freeze-gate verdict (2026-06-23) — RECOMMENDATION-ONLY.** Frozen tree: `v2/wave0-integration`
@ PR #106 head (base `origin/main` 5b97135e; 9879ec04 / 67902bb6 were historical intermediate
freeze points; held for a user-requested 3rd L1 round + a ChatGPT-P1 L2 digest-injectivity fix).
Green on the **deterministic subset** (verify-schema / verify-frontmatter / verify-run-state /
verify-coverage / verify-capability + per-bundle verify-family-dispatch --require-complete); the
FULL `verify-all.sh` is unrunnable-to-completion here (F-D: cli-probe agy-auth hang) and the
live-agent probes skip/fail without creds — **full-suite green is NOT claimed**. The §5 negatives are
present; **six fail-closed live** (SC-2 / SC-3b / SC-7 / SC-9 + no-restamp tamper + no-secrets-in-state).
**SC-3a is shape/exit-only** (drift-enforcement is Wave-1, no-op proxy today) — present but NOT among
the live fail-closed six. SC-7 grandfathering proven (existing receipts validate unchanged, no
restamping); reconciliation checkpoint passed.

Boards ran **codex-anchored recommendation-only** (`strict_p3_certified: false`,
`merge_authority: recommendation_only`): gemini-direct auth is dead and the attested-GLM route is
blocked by framework defects (redaction long-path/SHA false-positive + I92 hang), leaving codex as
the only reliable review family — so the strict-P3 ≥3-family floor was not met. Two D.4 fix rounds
addressed the board blockers. **Board D (W0-L3): Concur 3/3.** Board B (W0-L2): peer Concur; the
adversarial/verifier residuals do not relax `strict_p3_core` (Wave-1 must derive `coverage_complete`,
never trust the boolean). Board A (W0-L1/L4): a user-requested **round-3** closed 3 more DDL items (NOT NULL text PKs, event-type CHECK matrix, STRICT integer typing) — peer-confirmed/prescribed + deterministically verified; round-3 adversarial/verifier + further boards are environmentally blocked (all external review CLIs unusable: codex saturated, gemini auth-dead, attested-GLM redaction/I92). Remaining residuals are the Wave-0/Wave-1 enforcement boundary
(declarative DDL ≠ full runtime enforcement) — documented as Wave-1 write-path requirements.

Full detail + the §9 Meta-Orchestrator report + the surfaced framework defects (F-A gemini auth, F-B
AGY I92 hang, F-C redaction false-positive) are in `review-board/v2-wave0-freeze-gate-report.md`.
**MERGED to `main` via PR #106 (2026-06-23, recommendation-only)** after an independent
Meta-Orchestrator review (10-agent workflow) re-verified every wall live: contract *shapes* sound,
no confirmed defects; the merge decision rested only on the out-of-scope strict-P3 board gap (#107)
and the integrity IOU below. Framework defects filed: **#107** (F-A/F-B gemini+AGY), **#108** (F-C
redaction false-positive), **#109** (F-D cli-probe agy-auth hang → verify-all unrunnable).

### Wave-1 carry-forward gates (hard — from the Wave-0 recommendation-only freeze)

The frozen DDL *declares* immutability/append-only/content-addressing but **defers runtime
enforcement to Wave 1** (review confirmed live: a stable-PK content tamper and UPDATE/DELETE on both
ledgers were accepted; zero triggers). These MUST clear before **any Wave-1 contract freezes** — see
`docs/v2/orchestrator-prompts/wave-1-build.md` Board A:

1. **L1 immutability + content-address** — C1-impl ships `BEFORE UPDATE/DELETE` triggers on
   `route_resolutions` + a write-time `route_resolution_sha256 == sha256(JCS/RFC-8785(preimage))`
   check (the frozen artifact checks only hash *shape* + UNIQUE-collision, never the binding).
2. **`run_event_log` append-only** — `BEFORE UPDATE/DELETE` triggers + validate every insert vs
   `run-state.schema.yaml` before persist.
3. **JSON-text-blob scan** (named by the DDL itself) — parse `route_resolutions.execution_policy` /
   `route_resolutions.capability_record_ref` / `run_event_log.operator_decision`; reject embedded
   `evidence_trust_tier`/strict-P3 keys + run the secret scanner before persist.
4. **Strict-P3 re-adjudication of W0-L1/L2** — ✅ **CLEARED 2026-06-27.** Real ≥3-family boards
   `v2-wave0-l1-readj` (W0-L1 + W0-L4) and `v2-wave0-l2-readj` (W0-L2) ran codex (openai) +
   gemini-via-AGY (google) + attested-GLM (`glm`/neuralwatt) across B.1+D.2+D.5, author=anthropic
   excluded. All 18 verdicts Approve, no preserved blocker (no contract re-open). Both boards reach
   `verify-lifecycle.sh --mode strict-p3` = `status=strict_p3_review_complete` and
   `verify-d6-gate.sh --strict-p3` exit 0; glm receipts carry `attested-third-party` + committed
   live-probe sidecars; frozen contracts byte-unchanged. The W0 codex-only recommendation-only basis
   is superseded. (W0-L3 already cleared Concur 3/3; W0-L5 light-review.)

## Wave 1 — Build Closure (2026-06-27)

Eight slices built against the W0-frozen contracts on `v2/wave-1-integration` (PR
#118). Cross-provider boards: codex (adversarial) + gemini-via-AGY (alignment) +
attested-glm (peer/verifier); author family `anthropic` excluded. Full §9 closure
report: `docs/v2/handoffs/2026-06-27_wave-1-closure-report.md`.

| Slice | Issue | Board | Closure | Merge SHA |
|---|---|---|---|---|
| `V2-C1` run-state store | — | A (B.1+D.2+D.5, 3-family) | **strict-P3 certified** (`strict_p3_review_complete` + D.6 gate OK) | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-C2` coverage gate | #86 | B (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-RP-2` W0-L3 conformance (T7′) | #113 | D (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-RP-4` route-profile hygiene (T8) | #108 | D (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-I91` comment-aware gate | #91 | F (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-I92` stdin detachment | #92 | C (Phase U, pre-I92 wrapper) | merged at quiescence + smoke OK | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-RP-1b` first-run setup | — | light track | D.6 gate OK (non-strict) | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-I90` retro_shaped class | #90 | light track | D.6 gate OK (non-strict) | **merged `e2e57e05` (PR #118, 2026-06-27)** |
| `V2-I66` signed-provenance RFC | #66 | light/docs | D.6 gate OK (design-only) | **merged `e2e57e05` (PR #118, 2026-06-27)** |

- **D.6:** all 8 clear D.6 (`verify-d6-gate.sh`; strict-P3 variant for the 5 boarded slices).
- **verify-all:** green on the deterministic subset (sole non-green = the operator-local
  `model-routing-neuralwatt-opencode-live-probe.py`, a live network probe returning a transient
  upstream `server-5xx`; skips in credential-free CI).
- **W0-L1/L2 strict-P3 re-adjudication (done-criterion #7):** ✅ **DONE 2026-06-27** — boards
  `v2-wave0-l1-readj` (W0-L1 + W0-L4) and `v2-wave0-l2-readj` (W0-L2) ran a real 3-family board
  (codex + gemini-via-AGY + attested-GLM, author=anthropic excluded; all 18 verdicts Approve),
  both reaching `strict_p3_review_complete` + `verify-d6-gate --strict-p3` exit 0. The attested-glm
  endpoint was healthy (the earlier `server-5xx` was a local OpenCode-DB misdiagnosis); live-probe
  PASS. Frozen contracts byte-unchanged. **Wave-2 prerequisite cleared.**
- **Merge:** surfaced for user authorization; **authorized and merged 2026-06-27
  as PR #118 (`e2e57e05`)** — never auto-merged.

## Wave 2 — Capability Cache Write-Path + Hygiene (COMPLETE — merged 2026-07-03)

Canonical runbook: `docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md`. The
per-wave Orchestrator records verdicts + merge SHAs in these rows (runbook §8
done-criteria). All three teams are **COMPLETE**; verdicts + PR refs are recorded
below. The slice PRs were **merged 2026-07-03** in the order #144 & #146 → #145 →
#147 (this tracker) last, on user authorization (never auto-merged).
Hard prerequisites (runbook §0) — Wave-1 merge and the W0-L1/L2 re-adjudication —
were **cleared**; GLM health + fresh worktrees were verified at launch. **Backlog
issues #121–#126 are registered above and were NOT Wave-2 scope** (picking any up
is a `scope-violation` halt).

| Team | Slice | Scope | Board | Verdict | Merge SHA |
|---|---|---|---|---|---|
| T1 | `V2-RP-2` cache write-path | Persist W0-L3-conformant records into the C1 store via the supported API; fingerprint/expiry honored (the **Q10 cache-side expiry decision is made at T1's B.1 board and recorded here**); cache read-back for recommendations; SC-2/SC-9 re-asserted on the durable cache. **B.1-ratified persistence deviation:** the durable cache is a standalone content-addressed file store under `.llm-dev/capability-cache/` + an append-only index (reusing the C1 content-address / secret-scan / no-raw-connect discipline), **NOT** the C1 SQLite store — the frozen `capability_record_ref` stays the advisory L1→L3 bridge; adjudicated at B.1 by all three families (codex ADJ-1 Pass, gemini Point 1, glm Ratify). Validation folds in **EH-4** (`docs/trackers/engineering-health.md`): `run_state_store.py` gate-edge pins (JCS preimage edges, CAS sequence conflicts, event-type-matrix negatives) + the raw-connect closure pin, and the `run_state_store.py` I/O-hardening share of **EH-8**. | D (B.1+D.2+D.5) | **Approve** — strict-P3 CERTIFIED (machine status `strict_p3_review_complete`; B.1+D.2+D.5, 3-family; D.6 PASSED). **Q10 decision: read-time invalidation, append-only, no delete/restamp** (miss on now≥body.expiry OR registry-fingerprint drift; freshness by supersession). codex B.1 found RP2-B1-01 (restamp bypass) + RP2-B1-CX-01 (missing W0-L3 shape gate) → both fixed with regressions → codex re-review Approve. | PR #144 — **merged `bff842f7`** (2026-07-03) |
| T2 | `V2-RP-4` cache/run-state hygiene | Extend redaction/secret-hygiene to the capability cache and run-state snapshots; no raw secrets or secret-bearing endpoints persisted; C1 integrity gates unweakened. Validation folds in **EH-3** (`docs/trackers/engineering-health.md`): `route_redaction.py` depth-audit gap pins (entropy scoring, decode branches, URL-query scanning, endpoint-origin logic, adversarial false negatives). | A + D (B.1+D.2+D.5) | **Approve** — strict-P3 CERTIFIED (machine status `strict_p3_review_complete`; Boards A+D, B.1+D.2+D.5; D.6 PASSED). codex D.2 found 5 findings (D2-CODEX-001/002/003/004 + RP4-001) → all fixed with regressions. D2-CODEX-RP4-002 (visible combining-mark splice) = accepted should-fix (cross-family + operator sign-off). **Finding B — Meta-adjudicated merge-gating G1, now FIXED in-slice (D.4 round):** T2's hardened KV scanner had retroactively failed `verify-family-dispatch` on **four** historical GLM bundles — `eh-1-route-trust-pins-D.2-glm-peer` (PR #142) + `v2-wave1-RP4` B.1/D.2/D.5 — breaching runbook §8 ("existing receipts validate unchanged") / §11. Fix: a hash-pinned, **at-rest-only** redaction exemption (`manifest/redaction-at-rest-exemptions.yaml` + `route_redaction.scan_committed_artifact`, consulted ONLY by verify-family-dispatch's committed-file re-scan — never at capture-time or by the cache/run-state persist path; void-on-edit; 9 exact `(path,sha256)` entries), with 3 negative fixtures. §8/§11 restored, **no historical receipt modified**. Delta re-review: **D.2 = 3-family Approve**; **D.5 = gemini + glm Approve + codex Request-changes** on a mid-review *sequencing* note (D.5 verifier receipts not yet all present), **adjudicated resolved** in the D.3 verdict once all receipts landed → `strict_p3_review_complete`. **Meta re-review round 2 (2026-07-03):** added a closed-set drift-pin on the exemption registry (exactly 9 `(path,sha256)`; EH-6 discipline), regenerated the D.6 final-approval to state the D.5 outcome honestly, de-overclaimed the void-on-edit docstring, and fixed the rp2 SKIP branch to record into `skipped`. **12** Wave-2 fixtures now registered in verify-all (6 rp4 incl. the closed-set pin + 6 rp2 SKIP-until-#144). | PR #145 — **merged `32dd94eb`** (2026-07-03) |
| T3 | `V2-I94` template-only | Handoff template: sibling-object hardening register + Phase-C refinement section; `check-handoff.sh` enforcement. Route-state carryover = **Move 6** backlog. | light | **Approve** — light review + D.6 PASSED. #94 sibling-object-hardening register + Phase-C refinement section in templates/02; check-handoff.sh Check E enforcement; 9 placeholder tokens registered in tokens.md (Category 15). | PR #146 — **merged `0c40e0c0`** (2026-07-03) |

Residual rows (Wave-1 should-fixes; fold into the owning slice, each with its
negative fixture):

| Residual | Owner | Verdict | Merge SHA |
|---|---|---|---|
| RP-4 `#api_key:` no-space comment-key + zero-width variant | T2 | **done (T2, PR #145)** | PR #145 |
| `cli-probe.sh` GNU-timeout process-group-blind fallback | T2 or micro-fix (`cli-probe.sh` scope-add owner) | **done (T2, PR #145 — setsid command-as-PGID-leader + watchdog)** | PR #145 |
| I91 multi-line shell-string / JS-template-literal tokenization | I91 follow-up (verifier-behavior review) | **deferred (tracked follow-up)** — rationale: a gate-token inside a multi-line shell string / JS template literal in `scripts/grep-code-only.sh` no longer suppresses a real code-only hit; it is orthogonal to the cache/hygiene charter, is verifier-behavior (Board-F-style, its own `wt-i91-parser` slice), and needs its own negative fixture, so it was scoped OUT of Wave 2 to keep the wave focused. **Tracking: issue #150** (`V2-I91 residual: multi-line shell-string / JS-template-literal tokenization in grep-code-only.sh`) — standalone verifier-behavior slice (`wt-i91-parser`, Board-F-style, own negative fixture) opened/scheduled at Wave-3 planning; NOT part of PRs #144–#147. | [#150](https://github.com/ohjonathan/llm-dev-framework/issues/150) (follow-up) |
| C1 raw-`sqlite3.connect` bypass | **deferred hardening** — spine off-limits until C3; guarded by the `V2-I125` convention; any clean non-spine mitigation routes through the Meta Orchestrator | **deferred (documented; #125 guard; route via Meta Orchestrator)** | — |

**verify-all posture (post-G1):** on the integration tree (`origin/main` + the
`--no-ff` slice merge), credential-free `verify-all.sh`'s **SOLE** non-green is the
operator-local **neuralwatt live-probe** (`local-cli-error`; needs a fresh
`XDG_DATA_HOME`) — not a slice defect. Everything else is green:
- **Finding B is FIXED** (the G1 hash-pinned at-rest exemption): all four historical
  GLM bundles (`eh-1-…` + `v2-wave1-RP4` B.1/D.2/D.5) re-validate clean through
  `verify-family-dispatch`; no route-redaction violations remain. It is no longer a
  red. No historical receipt was modified (§8/§11 held; the registry pins them
  read-only by content sha256, void-on-edit).
- The **12** Wave-2 fixtures are now registered in `verify-all.sh` (runbook §6):
  6 T2 `rp4-*` (incl. the round-2 **at-rest closed-set drift-pin** — exactly 9
  `(path,sha256)`, fails-closed on add/remove/hash-change) + 6 T1 `rp2-*`. The 6
  `rp2-*` fixtures SKIP-as-absent until RP-2 (#144) merges — and the SKIP branch
  now **records into the `skipped` array** (round-2 fix), so `verify-all` reports
  them honestly instead of silently green.
- **Pre-existing directory-sweep R30-B backlog (issue #149) — NOT Wave-2, invisible
  to `verify-all`.** The directory-wide `verify-family-dispatch.sh --require-complete`
  sweep returns rc=1 on **clean `origin/main` (a212945a)** and identically on this
  branch — pre-existing **R30-B (`artifact_source=worker_file`) / pending** bundles
  (per #149: pre-#120 GLM receipts appended before R30-B existed). Observed set is
  broader than the single named example: `v2-wave1` C1/C2/I91/RP2/RP4 glm bundles,
  legacy `llm-dev-v1.3.0/v1.4.0`, `framework-integrity-remediation`, `d8-runtime-state`
  (pending). **Zero `route-redaction` violations** in that sweep — the G1 redaction
  grandfathering is fully effective; these are the *R30-B* dimension, not redaction.
  Invisible to `verify-all` (its vfd leg runs the script's self-fixtures, not a
  directory sweep). **RP-4's own strict-P3 certification is unaffected:** its three
  bundles (B.1/D.2/D.5) each verify OK, `verify-lifecycle --mode strict-p3` =
  `strict_p3_review_complete`, and `verify-d6-gate --strict-p3` exits 0. Fix routed
  to #149 as a standalone slice (era-gate R30-B per §11), NOT folded into Wave 2.
- **RETRACTED:** the earlier "`s6a-wrapper-peer` / `model-routing-strict-p3-attestation-fixture`
  pre-existing on `origin/main` (issue #143)" observation. Meta re-review found that
  fixture passes rc=0 standalone on BOTH `origin/main` and the integration tree, and
  the #143 defect (over-acceptance) cannot mechanically cause a validation FAILURE.
  The earlier red was an **unreproduced single-environment observation** (three
  sessions were dispatching concurrently at the time), not an attributable leg.

## Wave 3 — Resolver + State Bug Closures (strict-P3 certified — MERGED 2026-07-04)

Canonical runbook: `docs/v2/orchestrator-prompts/wave-3-resolver-state.md`. The
per-wave Orchestrator records verdicts + merge SHAs in these rows. Both slices were
**strict-P3 CERTIFIED** on their branches and **merged on maintainer authorization**
(never auto-merged). Each consumed its frozen deferred spec(s)
before its B.1 board convened (C3 ← S1; RP-3 ← S2+S3). Board C = 3-family
(codex/gemini/glm, **anthropic excluded** as author family), B.1+D.2+D.5.
**Merged on maintainer authorization 2026-07-04: C3 `9d2e99ab` (PR #160), RP-3 `0b26c464` (PR #161); tracker = this PR #162.**

| Team | Slice | Scope | Board | Verdict | Merge SHA |
|---|---|---|---|---|---|
| C3 | `V2-C3` state bug closures (#88/#89/#93), spine `wt-c1-state` | Prior-round artifact rebinding, in-flight dispatch registry, repo-root `.framework-version` lock; recovery classifier + posture wired into the C1 spine. Consumed frozen **S1**. | C (B.1+D.2+D.5, 3-family) | **strict-P3 CERTIFIED** (machine status `strict_p3_review_complete`; `verify-lifecycle --mode strict-p3` = `strict_p3_review_complete`; D.6 gate PASSED — `verify-d6-gate --strict-p3` exit 0). One **D.4 round** closed two blockers: **D2-1** (recovery classifier under-detected 4 structural-corruption classes vs S1 §4.1.1) + **D2-2** (posture silent-green) → fixed `e4cc0dad`; the spine-rule was wired into `append_event` (closing B.1 should-fix **B1-1**). **B.1 blocker B1-2** — posture created + false-greened a *missing* store (S1 §4.3 silent-green + read-only violation, surfaced by cross-provider PR review) — fixed `edb1e3c8`: fail-closed exit 1, no file creation, fixture #8 pins it; the D.6 `G-blocker` gate was **widened to scan B.1+D.2** (it had only scanned D.2, which let B1-2 slip). Both B.1 blockers now RESOLVED (`preserved_blocker_ids: []`). C1 g1–g3 intact. | Branch `v2/w3-c3` tip `0d1ba7de`; **PR #160 MERGED `9d2e99ab`** (2026-07-04) |
| RP-3 | `V2-RP-3` route-resolution FSM, `wt-rp3-fsm` | Deterministic resolver + dispatch-attempt state machine; two-ledger wall + one-directional resolver→`route_resolutions` interface (lifecycle-layer has no write path). Consumed frozen **S2+S3**. | C (B.1+D.2+D.5, 3-family) | **strict-P3 CERTIFIED** (machine status `strict_p3_review_complete`; D.6 gate PASSED). **Two D.4 rounds** closed **4** wall blockers via three separate mechanisms: **D5-BLK-01** (nested `evidence_trust_tier` in `execution_policy` — recursive wall) + **D5-BLK-02** (derived-trust certifying halt) at `a45096c5`; **CF** (approval-only certifying-fallback release) + **CP** (exact five-key mint shape) at `0b85cdea`. Two-ledger wall + resolver→`route_resolutions` one-directionality preserved. Post-review cleanup: B1-BLK-01 re-adjudicated (= D5-BLK-02) + D.6 gate widened to B.1+D.2; the mandatory **Falsifier-B** fixture hardened from a vacuous `before==after` control into a live one (real `strict_p3_core` derivation + resolver-in-between + widen/narrow mutant proofs) + native SC-9 added (fixture-only, `9698f833`; D.5 re-verified 3-family). | Branch `v2/w3-rp3-fsm` tip `335075df`; **PR #161 MERGED `0b26c464`** (2026-07-04) |

## Wave 4 — Shadow-Equivalence Capstone (V2-C4) — strict-P3 certified — MERGED 2026-07-05 — SPINE BUILT

Canonical runbook: `docs/v2/orchestrator-prompts/wave-4-shadow-equivalence.md`. Single-team serial
spine slice on `wt-c1-state`. Consumed frozen **S5** (blocking Board-E input) with **S4** frozen
alongside. Board E = 3-family (codex/gemini-via-AGY/attested-glm, **anthropic excluded** as author
family), B.1+D.2+D.5. **Merged on maintainer authorization 2026-07-05: #167 (Wave-4 orchestrator
prompt + Q6 ownership ruling, addendum-2) `878e88b2` → #168 (C4) `23ed1636`; `main` @ `28f95127`.**
**On C4 merge the spine is built: C1 (#118) + C3 (#160) + C4 (#168)** — Move 6 (post-spine backlog,
design-first) opens. Closure report `docs/v2/handoffs/2026-07-05_wave-4-closure-report.md`; retro
`docs/v2/retros/v2-wave-4-retrospective.md`.

| Team | Slice | Scope | Board | Verdict | Merge SHA |
|---|---|---|---|---|---|
| C4 | `V2-C4` shadow-reconstruction equivalence, spine `wt-c1-state` | SC-4 comparison harness proving the emitter's read-only `shadow_projection(run_id)` **==** an artifact reconstruction over a fixture corpus, bound to frozen **S5**; hand-authored independent golden projections; SC-2 report wall (never receipt evidence / never raises `evidence_trust_tier`); reconstruction stays scheduling-authoritative — **C5 not flipped/pre-blessed**. | E (B.1+D.2+D.5, 3-family) | **strict-P3 CERTIFIED** (machine status `strict_p3_review_complete`; `verify-d6-gate --strict-p3` exit 0). Board E **unanimous 9/9 Approve**, no board blocker, no D.4 round at the board. **Post-D.6, pre-merge cross-provider PR review** caught one **P1** the board missed — a `recovery_states={}` fail-closed bypass in `compare_projections` (byte-equal terminal-unrecoverable could pass; partial could look complete) — closed **before merge** via per-run recovery coverage (now RAISES), fixture/harness only `70849326`; **D.2+D.5 re-run 3-family**, re-certified `2a10172d` (B.1 stood; ancestry proves pre-merge). **Vacuity guard discharged** (V2-I125 — the known-divergent control is a hand-authored independent literal; neutering the comparator fails the suite AND the verifier). Frozen contracts byte-unchanged. | Branch `v2/w4-c4-shadow-equivalence`; **PR #168 MERGED `23ed1636`** (2026-07-05) |

**Q6 ownership ruling — RULED** (addendum-2 `v2-addendum-2-q6-vsm-ownership-ruling`, #167 `878e88b2`):
llm-dev owns the canonical VSM workflow definition (S4 is canonical); the fsm engine is a runtime
that consumes it; strict-P3 gate evaluation stays in llm-dev. S4 (#166 `2508efc7`) is its required
input. **Unblocks `V2-LCP`** in Move 6.

## #153 charter — verify-lifecycle at-rest exemption hook + adopter-registry doctrine

Follow-up to Wave-2 G1 (GitHub issue #153, OPEN). The Wave-2 fix hooked the hash-pinned at-rest
exemption into `verify-family-dispatch`'s committed-artifact re-scan but NOT into
`verify-lifecycle --mode strict-p3`'s re-scan sites, so the historical wave1-RP4 receipts still
fail through the lifecycle path (~62 route-redaction violations); grandfathering is incomplete on
the lifecycle path. **Not a Wave-3 build slice** — its own era-gated slice.

**Adopter-registry governance ruling (user-decided 2026-07-03 via meta escalation; revisable by a
later board per the addendum amendment convention).** The at-rest exemption doctrine **generalizes
per-repo, with the closed-set pin made MANDATORY** — #153 owns implementing it in one design pass:

1. **Per-repo ownership.** Any repo — framework or downstream adopter — MAY own its own root-scoped
   `manifest/redaction-at-rest-exemptions.yaml`. In vendored/`--adopter-root` mode the adopter
   root's registry governs. **#153's `verify-lifecycle` hook MUST adopt the SAME root-resolution
   semantics as `verify-family-dispatch`'s** — one registry governs both arbiters per repo.
2. **Non-negotiables (verbatim to adopter registries):** AT-REST-ONLY (never at capture time, never
   the cache/run-state persist path), one entry per file, exact `(path, sha256)` pinning,
   void-on-edit, a human-readable reason per entry.
3. **Mandatory closed-set pin.** A non-empty registry REQUIRES a repo-local closed-set drift-pin
   fixture in that repo's verification chain (exact entry set + count; fails on any
   add/remove/hash-change — the **EH-6** discipline). The framework's 9-entry
   `v2-wave2-rp4-at-rest-registry-closed-set-fixture` is the exemplar and becomes the shipped
   template. An unpinned registry is the confirmed abuse vector (silent pre-exemption of a future
   secret-bearing receipt) — the pin is what makes it fail-closed, so it is not optional.
4. **Enforcement:** the framework verifier that consults a registry SHOULD flag a non-empty registry
   lacking a detectable closed-set pin. WARN vs FAIL is decided at the #153 board with rationale
   (fail-closed posture preferred).
5. **Home:** one #153 design pass owns the `verify-lifecycle` hook, the root-resolution semantics,
   the adopter-guide doctrine docs, and the fixture template — not a separate slice. Cross-ref
   `docs/v2/orchestrator-prompts/wave-3-resolver-state.md` (Meta-cycle carry-forward) and the EH-6
   row (`docs/trackers/engineering-health.md`).

## Deferred-spec register (S1–S5)

Pre-registered per `docs/v2/v2-addendum-1-post-wave-1.md` §8. Each spec must
freeze **before** the board that consumes it convenes; authoring a consuming
slice without its frozen spec is a `spec-defect` halt.

| Spec | Covers | Authored | Consuming board |
|---|---|---|---|
| S1 `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` | crash/partial-state + forced-cancel semantics; `verify-all` posture over a partial-state store; receipt→attempt-chain retrieval contract | authored 2026-07-03 · PR #156 `3eea8a63` · **frozen (merged)** — Board-A input, before C3 branches | Board A (C3) |
| S2 `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md` | Q9 failure policies; #122 watchdog state semantics; #124 died/recovered recipe (v1.8 provider-limited substrate); the full certifying-fallback operator-approval flow (addendum §5) | authored 2026-07-03 · PR #157 `3775c621` · **frozen (merged)** — Board-C input, before RP-3 B.1 | Board C (RP-3) |
| S3 `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` | execution-risk policy schema body for the addendum §4.1 home ruling; §11.9 invariant walk | authored 2026-07-03 · PR #158 `2de940fe` · **frozen (merged)** — RP-3 consumes (schema review + Board-C invariant walk) | schema review + Board-C invariant walk |
| S4 `docs/v2/specs/v2-wave4-vsm-transition-table-spec.md` | formal state×event→state table over the ten-state vocabulary; guard predicates; re-entrance rules; halt-reason vocabulary; input to the Q6 ownership ruling | authored 2026-07-05 · PR #166 `2508efc7` · **frozen (merged)** — Q6 ruling landed (addendum-2, #167) — before Wave-4 / LCP work opens | docs+schema review; C4/LCP consume |
| S5 `docs/v2/specs/v2-wave4-sc4-shadow-equivalence-protocol-spec.md` | SC-4 "==" definition; fixture-corpus composition; divergence classification (addendum §6) | authored 2026-07-05 · PR #165 `60ab9bdd` · **frozen (merged)** — consumed by C4/Board E (#168, MERGED) — before C4 branches | **blocking input to Board E / C4** |

## Dependency Lanes

### Lane A: Route Planner

```text
V2-RP-1a complete
  -> V2-RP-1b setup UX
       -> V2-RP-2 capability assessment
            -> V2-RP-3 route-resolution FSM
  -> V2-RP-4 secret hygiene runs across RP-1b/RP-2/RP-3
```

`V2-RP-1b` was the smallest route-planner slice and shipped in Wave 1 (PR #118
`e2e57e05`); the full Lane-A chain (`V2-RP-1b` → `V2-RP-2` → `V2-RP-3`) is now merged. It was
configuration/setup only and did not implement runtime route resolution (that is `V2-RP-3`).

### Lane B: Durable State And Coverage

```text
V2-C1 durable state core
  -> V2-C2 coverage binding
  -> V2-C3 state bug closures
       -> V2-C4 shadow equivalence
            -> V2-C5 scheduling authority flip (deferred)
```

This lane is the high-risk v2 core. It should be mostly sequential because the
later slices depend on the state store's semantics and fixture corpus.

### Lane C: Independent Point-Fixes

```text
V2-I92 stdin detachment
V2-I91 structural parser
V2-I90 retro artifact shape
V2-I94 template-only handoff extension
V2-I95 Artifact Library adapter templates
V2-I66 design-only RFC
```

These can run in parallel with Lane A and early Lane B if each PR keeps a narrow
scope. `V2-I94` should be split: the template-only extension can proceed early,
but any route-resolution carryover must wait for `V2-RP-3` and `V2-C1`.

## Recommended Next Batches

> **Superseded note (2026-07-01).** Batches 1–2 below are historical planning
> guidance and are largely complete via Waves 0–1 (PR #118); the wave structure
> above + `docs/v2/trackers/v2-execution-plan.md` are the operative sequencing.
> Batch 3 (resolver + shadow migration) shipped across Waves 3-4 (RP-3 #161; C4 #168); C5 deferred.

### Batch 1: Low-Coupling Work

Can run concurrently:

- `V2-RP-1b` first-run setup UX and non-interactive inputs.
- `V2-I92` stdin detachment.
- `V2-I91` structural parser design/implementation.
- `V2-I90` retro artifact shape.
- `V2-I95` Artifact Library proposal-to-library implementation.
- docs-only `V2-I66` signed-provenance RFC refinement.

Do not bundle these into one PR. They are parallel because they touch different
contracts, not because they are one unit.

### Batch 2: Core State Foundation

Run mostly sequentially:

- `V2-C1` durable state core and shadow emitter scaffolding.
- `V2-C2` coverage binding.
- `V2-C3` state bug closures.

`V2-RP-2` capability assessment can begin while `V2-C1` is underway, but its
cache/run-state integration should wait for the state-store contract.

### Batch 3: Resolver And Shadow Migration

Run after the state core is stable:

- `V2-RP-3` route-resolution FSM.
- `V2-C4` shadow reconstruction equivalence.
- route-state portion of `V2-I94`.
- `V2-C5` scheduling authority flip, only after strict-P3-capable approval.

## Already Done

| Item | Evidence |
| --- | --- |
| `V2-RP-1a` route-profile contract | PR #103; `manifest/route-profile.schema.yaml`; `scripts/verify-route-profile.sh`; `scripts/verify-route-profile.py`; `examples/route-profile-fixture.py`; `docs/v2/trackers/route-planner.md` marks `RPUX-1a` complete. |
| v1 model-routing substrate required by v2 | `docs/trackers/model-routing-and-tooling-abstraction.md` marks S1-S6/S6a complete, including OpenCode, Neuralwatt/GLM dogfood, Claude Code Router exploration, and the named GLM/Neuralwatt/OpenCode attestation profile. |

## Review Gates

- Route-profile/setup-only slices may use docs/schema/fixture review, but any
  runtime dispatch or verifier behavior change needs the appropriate lifecycle
  review board.
- Any change to strict-P3 cardinality, route trust, D.6 closure, receipt
  interpretation, or scheduling authority needs a strict-P3-capable review
  board.
- Independent point-fixes should declare whether they are v2-core, route
  planner, or isolated defect remediation. Avoid laundering a point-fix through
  the durable-state thesis.

## Validation Expectations

Every slice should run:

- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- targeted fixture/verifier checks for touched contracts
- `bash scripts/verify-all.sh`

Runtime/verifier/state slices should additionally include negative fixtures for
forgery, historical compatibility, and "configuration is not evidence" where
applicable.

## Stop Conditions

Stop implementation and return to proposal/review if any slice:

- changes `strict_p3_core` accept/reject meaning;
- lets route profiles, capability scores, or run state become receipt evidence;
- restamps or reclassifies historical receipts;
- counts `serving_provider`, `execution_cli`, or `wire_protocol` toward
  strict-P3 cardinality;
- treats connector/provider/model-id string parsing as trusted lineage identity;
- stores raw secrets or secret-bearing endpoints in route profiles, capability
  caches, or run-state snapshots;
- flips scheduling authority before shadow reconstruction equivalence is proven.
