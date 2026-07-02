---
id: v2-implementation-tracker
deliverable_id: llm-dev-v2
type: tracker
status: active
date: 2026-06-22
depends_on:
  - v2-master-proposal
  - v2-artifact-library-proposal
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

v2 implementation has started, but only on the route-profile configuration
surface.

Completed:

- `V2-RP-1a` / `RPUX-1a`: `.llm-dev/routes.yaml` route-profile contract,
  schema, semantic verifier, fixtures, and v2 docs.
- `V2-RP-2` / `RPUX-2`: advisory Neuralwatt/OpenCode capability harness,
  fixture coverage, redacted report output, and operator-local raw run storage.

Not started:

- durable run-state store;
- route resolver;
- durable capability cache / route-resolver consumption of capability output;
- D.6 reviewed-tree coverage binding;
- FSM shadow migration;
- v2 independent point-fixes for #90, #91, #92, #94;
- V2 Artifact Library adapter/user-surface slice (`V2-I95`);
- signed-provenance RFC follow-up for #66;
- loop-control-plane / FSM runtime guard registry, controller-decision,
  and replay integration (`V2-LCP`);
- policy-sovereign FSM governance tiers (`V2-FSM-GOV`, PR #74) — see the
  FSM-proposals note below.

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
(shadow-equivalence / replay). Both are post-spine backlog, so **consolidating
them into one canonical FSM narrative is intentionally deferred until the spine
is built (through Wave 4)** — do not open an FSM-consolidation workstream before
then. Neither proposal weakens strict-P3, D.5/D.6, or merge authority.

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
| Proposal PR | `V2-I95` Artifact Library proposal. No GitHub issue exists yet; this docs-only proposal PR is the execution handle until a dedicated issue is filed. | `docs/v2/artifact-library-proposal.md`; this tracker |
| Pending issue | `V2-LCP` Loop Engineering Control Plane / FSM Runtime umbrella registration (FSM **runtime** layer; complements `V2-FSM-GOV`/#74). | `docs/v2/loop-engineering-control-plane-proposal.md`; this tracker |
| PR #74 (draft) | `V2-FSM-GOV` policy-sovereign FSM governance proposal (FSM **governance** layer; complements `V2-LCP`). | draft [PR #74](https://github.com/ohjonathan/llm-dev-framework/pull/74) (proposal doc `docs/proposals/policy-sovereign-fsm-governance-proposal.md` lands on merge — not yet on `main`); this tracker |
| PR #103 | `V2-RP-1a` route-profile contract already completed before this rule. | `docs/v2/trackers/route-planner.md`; `docs/v2/route-planner-proposal.md` |
| PR #113 | `V2-RP-2` advisory capability harness already completed before this rule; Wave-1 T7' still binds it to W0-L3. | D1 below + `V2-RP-2` row; W0-L3 canonical schema `manifest/capability-record.schema.yaml` |
| #66 | `V2-I66` signed-provenance RFC and threat model. | `V2-I66` row; `docs/r28-r29-signed-provenance-design.md` |
| #86 | `V2-C2` reviewed-tree coverage binding. | `V2-C2` row; `docs/v2/v2-proposal.md` §§7.1, 7.3, 9 |
| #87 | Route/capability lean-prompt follow-up. | `V2-RP-2` / route-planner rows; `docs/v2/v2-proposal.md` §§5, 7.2 |
| #88, #89, #93 | `V2-C3` state bug closures. | `V2-C3` row; `docs/v2/v2-proposal.md` §7.1 |
| #90 | `V2-I90` retro-shaped artifact class. | `V2-I90` row; `docs/v2/v2-proposal.md` §§7.4, 14 |
| #91 | `V2-I91` comment-aware/code-aware grep parser. | `V2-I91` row; `docs/v2/v2-proposal.md` §§7.2, 14 |
| #92 | `V2-I92` stdin detachment. | `V2-I92` row; `docs/v2/v2-proposal.md` §§7.5, 14 |
| #94 | `V2-I94` handoff-template state. | `V2-I94` row; `docs/v2/v2-proposal.md` §§7.4, 14 |
| #107, #108, #109 | Wave-1 Phase-U provider/verification unblocks. | `docs/v2/orchestrator-prompts/wave-1-build.md` §3 Phase U; Wave-1 carry-forward gate rows below |

## Slice Table

| Slice | Scope | Depends on | Can run with | Status |
| --- | --- | --- | --- | --- |
| `V2-RP-1a` | Route profile contract for `.llm-dev/routes.yaml`: schema, semantic verifier, fixtures, docs. | v1 model-routing S1-S6/S6a | Complete before dependent route-planner work | complete |
| `V2-RP-1b` | First-run setup questions and non-interactive installer/profile inputs that populate or validate `.llm-dev/routes.yaml`. | `V2-RP-1a` | `V2-C1`, `V2-I90`, `V2-I91`, `V2-I92`, docs-only `V2-I66` | open |
| `V2-RP-2` | Capability assessment harness for concrete route tuples such as GLM/Qwen/Kimi via OpenCode/Neuralwatt; role recommendations with evidence caps and expiry. | `V2-RP-1a`; preferably `V2-RP-1b` | `V2-C1`, `V2-C2`, `V2-I90`, `V2-I91`, `V2-I92` | harness shipped (#113) but emits a **flat shape that does NOT conform to the frozen W0-L3 `capability-record.schema.yaml`** (schema fork — see D1 below). Cache/resolver consumption deferred to Wave 2. Wave-1 **T7′** binds it to W0-L3. |
| `V2-RP-3` | Route-resolution FSM: deterministic resolver plus dispatch-attempt state machine interface, separate from A/B/C/D/E lifecycle. | `V2-RP-1b`, `V2-C1`; uses `V2-RP-2` outputs when present | `V2-C2`, `V2-C3`, template-only part of `V2-I94` | open |
| `V2-RP-4` | Profile, capability-cache, and run-state secret hygiene beyond the RPUX-1a route-profile checks. | `V2-RP-1a`; cache/run-state portions depend on `V2-RP-2` and `V2-C1` | `V2-RP-1b`, `V2-RP-2`, `V2-C1` | open |
| `V2-C1` | Durable state core: SQLite store, run identifiers, append-only `run_event_log`, CAS/ordering semantics, immutable `route_resolution` records, and shadow emitter scaffolding. | v2 master proposal; `V2-RP-1a` for route profile snapshot shape | `V2-RP-1b`, `V2-RP-2`, `V2-I90`, `V2-I91`, `V2-I92` | open |
| `V2-C2` | D.6 coverage binding for #86: reviewed tree/scope digest, governed-code pathspec diff, additive `coverage_complete` gate that never relaxes `strict_p3_core`. | `V2-C1` or a reviewed compatibility design for where coverage manifests live | `V2-RP-2`, `V2-RP-3`, `V2-I90`, `V2-I91`, `V2-I92` | open |
| `V2-C3` | State bug closures for #88/#89/#93: prior-round artifact rebinding, in-flight dispatch registry, and repo-root `.framework-version` lock. | `V2-C1` | `V2-C2`, `V2-RP-3`, template-only part of `V2-I94` | open |
| `V2-C4` | Shadow reconstruction equivalence: prove shadow state equals artifact reconstruction on the fixture corpus; reconstruction remains authoritative for scheduling until this passes. | `V2-C1`, `V2-C2`, `V2-C3` | Independent point-fixes only | open |
| `V2-C5` | Optional authority flip for scheduling only; certification remains receipt/verifier-based. | `V2-C4` plus strict-P3-capable board approval | None recommended | deferred |
| `V2-LCP` | Loop Engineering Control Plane / FSM Runtime umbrella (FSM **runtime** layer): define guard-registry, controller-decision, execution-ledger, certification, concurrency, and replay integration across the V2 state model; wrap existing v1.10.3 controls rather than reimplementing them. Complements `V2-FSM-GOV`. | `V2-C1`, `V2-C2`, `V2-C3`; v1.10.3 PR160 primitives | `V2-RP-3`, `V2-I90`, `V2-I91`, `V2-I94` | proposal registered; issue handle pending; consolidation with `V2-FSM-GOV` deferred until spine built |
| `V2-FSM-GOV` | Policy-sovereign FSM governance (FSM **governance** layer, PR #74 draft): T0-T4 adaptive governance tiers, minimum-tier/downgrade discipline, process-vs-evidence sovereignty boundary, and replay/simulation before policy sovereignty. Complements `V2-LCP`. | `V2-C1`-`V2-C4` spine; `V2-LCP` | `V2-LCP` | proposal drafted (PR #74); registered, consolidation deferred |
| `V2-I95` | Artifact Library: non-gating adapter/user-surface library for reusable artifact accelerators, starting with the GitHub boundary six (PR description, PR review comment, review response matrix, issue intake, issue closeout, changelog entry). | None; independent docs/template slice. Must preserve templates `00`-`24` lifecycle semantics and `lifecycle_effect: none`. | `V2-I94` template-only work, `V2-I90`, `V2-I91`, docs-only `V2-I66` | proposal registered; implementation open |
| `V2-I90` | #90 retro artifact shape: first-class `retro_shaped` artifact class without `## Verdict` requirement. | None; independent point-fix | `V2-RP-1b`, `V2-RP-2`, `V2-C1`, `V2-I91`, `V2-I92` | open |
| `V2-I91` | #91 structural/code-aware parser for grep gates so comments and prose do not trip code-only checks. | None; independent point-fix | `V2-RP-1b`, `V2-RP-2`, `V2-C1`, `V2-I90`, `V2-I92` | open |
| `V2-I92` | #92 stdin detachment: uniformly detach stdin on external-CLI branches that do not deliver prompts through stdin. | None; tactical point-fix | Most slices; keep separate because it touches dispatch behavior | open |
| `V2-I94` | #94 handoff-template state: sibling-object hardening register plus Phase-C refinement section. Template-only part is independent; route-resolution carryover depends on `V2-RP-3`/`V2-C1`. | Split: none for template-only; `V2-RP-3` and `V2-C1` for route-state carryover | `V2-RP-3`, `V2-C3` | open |
| `V2-I66` | #66 signed-provenance RFC and threat model. Design-only for v2.0; no crypto/verifier implementation and Section P9 remains unchanged. | Prefer `V2-C2` coverage design first, because authenticity is rung 3 after coverage rung 2 | Docs-only can run with `V2-RP-1b`; implementation deferred | design-open |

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

## Wave 0 — Contract Freeze (in progress; started 2026-06-22)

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
| `V2-C1` run-state store | — | A (B.1+D.2+D.5, 3-family) | **strict-P3 certified** (`strict_p3_review_complete` + D.6 gate OK) | pending merge |
| `V2-C2` coverage gate | #86 | B (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | pending merge |
| `V2-RP-2` W0-L3 conformance (T7′) | #113 | D (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | pending merge |
| `V2-RP-4` route-profile hygiene (T8) | #108 | D (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | pending merge |
| `V2-I91` comment-aware gate | #91 | F (B.1+D.2+D.5, 3-family) | **strict-P3 certified** | pending merge |
| `V2-I92` stdin detachment | #92 | C (Phase U, pre-I92 wrapper) | merged at quiescence + smoke OK | in integration |
| `V2-RP-1b` first-run setup | — | light track | D.6 gate OK (non-strict) | in integration |
| `V2-I90` retro_shaped class | #90 | light track | D.6 gate OK (non-strict) | in integration |
| `V2-I66` signed-provenance RFC | #66 | light/docs | D.6 gate OK (design-only) | in integration |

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
- **Merge:** surfaced for user authorization; never auto-merged.

## Dependency Lanes

### Lane A: Route Planner

```text
V2-RP-1a complete
  -> V2-RP-1b setup UX
       -> V2-RP-2 capability assessment
            -> V2-RP-3 route-resolution FSM
  -> V2-RP-4 secret hygiene runs across RP-1b/RP-2/RP-3
```

`V2-RP-1b` is the next smallest route-planner slice. It is still
configuration/setup work only; it should not implement runtime route resolution.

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
