---
id: v2-wave-3-spec-prestep-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-03
authored_by: meta-orchestrator (claude-fable)
depends_on:
  - v2-addendum-1-post-wave-1
  - v2-implementation-tracker
  - v2-execution-plan
  - v2-continuation-meta-orchestrator-prompt
---

# v2 Wave 3 — Spec Pre-Step (S1/S2/S3 Spec-Author Session Kickoffs)

> **Move 3 of the continuation prompt.** The Meta Orchestrator ROUTES deferred-spec authoring to
> per-deliverable spec-author sessions and never authors the specs itself (M-NA2). **Entry state
> (verified 2026-07-03, `main` @ `1285dfe3`):** Wave 2 fully merged + closed (#144/#145/#146/#147,
> closeout #151); EH-1 AND EH-2 board-ratified (#133/#134 closed) — the `V2-RP-3` entry criterion
> is satisfied; RP-2 merged (RP-3 data dependency); RP-4 merged (C3 spine-reopen condition).
> **What still gates Wave 3 is THIS pre-step:** per the deferred-spec register
> (`docs/v2/trackers/implementation.md` §"Deferred-spec register" / addendum §8), **S1 must freeze
> before C3 branches, and S2 + S3 must freeze before RP-3's B.1 convenes.** Convening a consuming
> board on an unfrozen spec is a `spec-defect` halt. The Meta Orchestrator holds that gate.

## Shared rules (all three sessions)

- **Role:** you are a **per-deliverable spec author** (Phase A), composing with
  `templates/12-spec-author.md` (tokens: `DELIVERABLE_ID`, `FAMILY`, `ARTIFACT_OUTPUT_PATHS`) over
  `templates/01-worker-session-contract.md`. You author ONE spec document. You are not the Meta
  Orchestrator and not the Wave-3 Orchestrator.
- **Output paths are fixed by the register** (do not rename): the spec file under `docs/v2/specs/`
  named below, plus YOUR OWN row of the deferred-spec register table in
  `docs/v2/trackers/implementation.md` (update ONLY your S-row — the three sessions run in
  parallel and each owns exactly one row; touching a sibling row is a `scope-violation`).
- **Docs-only PR:** a spec SPECIFIES; it does not implement. No engine/verifier/script changes, no
  schema-file or fixture changes, no edits to frozen contracts or `.llm-dev/` config. The
  implementing Wave-3 slice ships the code against your frozen spec.
- **Review → freeze:** author per Template 12 → cross-provider docs/schema review (the repo's
  established ≥2-non-author-family PR review round; fix confirmed findings) → your register row
  flips `Authored: <status>` → **frozen on the PR's user-authorized merge**. Never auto-merge;
  never mark your row frozen before the merge lands.
- **Walls every spec must preserve verbatim** (`docs/v2/v2-proposal.md` §11 + §13; stop and
  surface rather than specify around them): receipts are the only evidence ledger; route
  profiles / capability records / run-state never become receipt evidence and never raise
  `evidence_trust_tier`; family is the sole strict-P3 cardinality axis; historical receipts are
  never restamped; `strict_p3_core` accept/reject meaning never changes; scheduling authority
  does not flip (C5 is deferred — do not pre-bless it).
- **Worktrees:** fresh from `origin/main` (`git worktree add ../wt-<spec> -b v2/w3-<spec>
  origin/main`), assert `git merge-base --is-ancestor origin/main HEAD`.
- Validation per PR: `git diff --check`, `bash scripts/verify-frontmatter.sh`,
  `bash scripts/verify-portability.sh`.

## How to start (three fresh sessions; parallel-safe — disjoint files)

Open a new session in this repo per spec, activate Ontos per `AGENTS.md`, paste the matching
prompt below.

### Session S1 — run-state recovery + retrieval spec (freezes → C3 may branch)

> You are the **per-deliverable spec author for S1**,
> `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` (deliverable_id
> `v2-wave3-s1-recovery-retrieval-spec`) — Phase A, Template 12, docs-only. Read FIRST:
> `docs/v2/handoffs/2026-07-03_wave-3-spec-prestep-kickoff.md` (shared rules + walls);
> `docs/v2/v2-addendum-1-post-wave-1.md` §8 (your register row); the merged C1 store
> (`scripts/_lib/run_state_store.py`, `manifest/run-state.schema.yaml` + DDL, integrity gates
> g1–g3); `manifest/lifecycle-receipt-inventory.schema.yaml` (W0-L4 `route_resolution_sha256`
> binding). SPECIFY: (1) crash / partial-state semantics — what a valid store looks like after an
> interrupted run, which states are recoverable vs terminal; (2) forced-cancel semantics (operator
> kill) — the event vocabulary + final states it must write, append-only discipline preserved;
> (3) the `verify-all` posture over a partial-state store — what verifiers may legitimately
> report, never a silent green; (4) the **receipt→attempt-chain retrieval contract** — read-only:
> given a receipt (+ its `route_resolution_sha256`), how the full dispatch-attempt chain is
> retrieved from `run_event_log`; no engine change, no new write path. SCOPE EDGE you must state
> explicitly: the Wave-2 capability cache is a SEPARATE standalone content-addressed file store
> (B.1-ratified deviation — see the tracker's Wave-2 T1 row); declare whether S1 covers its
> recovery semantics or names it out-of-scope (recommended: out-of-scope, one paragraph saying
> why). Your spec is the **Board-A input for C3** (#88/#89/#93 closures build against it). Update
> ONLY the S1 register row. Surface the PR for merge authorization — freeze happens at merge.

### Session S2 — dispatch-failure policy + certifying-fallback spec (freezes → RP-3 B.1 may convene)

> You are the **per-deliverable spec author for S2**,
> `docs/v2/specs/v2-wave3-dispatch-failure-policy-and-certifying-fallback-spec.md`
> (deliverable_id `v2-wave3-s2-dispatch-failure-spec`) — Phase A, Template 12, docs-only. Read
> FIRST: `docs/v2/handoffs/2026-07-03_wave-3-spec-prestep-kickoff.md`;
> `docs/v2/v2-addendum-1-post-wave-1.md` **§5 (the three REQUIRED certifying-fallback elements —
> your spec may add strictness but MUST preserve all three: pre-submission `operator_decision`
> event on the same `dispatch_id` spine; re-issued board-plan artifact so verify-p3/verify-lifecycle
> adjudicate the board that actually ran; re-derived trust on the replacement attempt from its own
> lineage)** and §3 (Q9/Q10 assignments); issues **#122** (watchdog: `estimated_duration` dispatch
> metadata; timeout → `attempt_failed(reason=timeout)` in `run_event_log` — the STATE semantics
> are yours; the tactical `--timeout` kill is a separate Wave-3 slice) and **#124** (substrate
> died/recovered mid-lifecycle); `docs/specs/v1.8-provider-limited-fallback-spec.md` (canonical
> substrate). SPECIFY: (1) **Q9** — which dispatch-attempt failure policies ship first, as
> `run_event_log` state semantics over the L1 event vocabulary; (2) the watchdog state model
> (#122a); (3) the died/recovered recipe (#124) and its interaction with v1.8 provider-limited
> mode; (4) the **FULL certifying-fallback flow**: ordering, halt semantics, what happens to
> receipts already banked in the round, and the operator-approval payload — `run_event_log`
> visibility alone NEVER keeps certification (§11.1); (5) **resolver-side Q10**: whether an
> expired/fingerprint-drifted capability profile tightens the recommendation ceiling to a
> conservative default or makes the route unselectable — must compose with the Wave-2 cache-side
> ruling (read-time invalidation, append-only, supersession — tracker Wave-2 T1 row). Your spec
> is the **Board-C input for RP-3**. Update ONLY the S2 register row. Surface the PR for merge
> authorization — freeze happens at merge.

### Session S3 — execution-risk policy schema spec (freezes → RP-3 B.1 may convene)

> You are the **per-deliverable spec author for S3**,
> `docs/v2/specs/v2-wave3-execution-risk-policy-schema-spec.md` (deliverable_id
> `v2-wave3-s3-execution-risk-spec`) — Phase A, Template 12, docs-only. Read FIRST:
> `docs/v2/handoffs/2026-07-03_wave-3-spec-prestep-kickoff.md`;
> `docs/v2/v2-addendum-1-post-wave-1.md` **§4.1 (the adopted home ruling you are giving a body
> to)**; `manifest/route-profile.schema.yaml` (RP-1a — your block must validate under it);
> the frozen L1 `route_resolutions.execution_policy` snapshot vocabulary (`workspace_access`,
> `network_access`, `shell_permissions`, `secret_path_access`, `sandbox_policy` — run-state DDL /
> W0-L1 spec §4). SPECIFY: (1) the **per-route execution-risk block in `.llm-dev/routes.yaml`** —
> field vocabulary, types, defaults, and its alignment with the frozen snapshot fields (operator
> config in mutable YAML; the per-attempt snapshot in `route_resolutions.execution_policy` is a
> run record NEVER re-read from YAML); (2) validation semantics for the RP-1a schema extension
> (specified here, implemented by the Wave-3 slice — your PR changes NO schema file); (3) the
> **§11.9 invariant walk**: demonstrate field-by-field that execution risk never feeds
> `evidence_trust_tier` and evidence trust never widens execution privilege — the walk is the
> review artifact your consuming Board-C invariant check will replay. Your spec gets docs/schema
> review + the Board-C invariant walk at RP-3's board. Update ONLY the S3 register row. Surface
> the PR for merge authorization — freeze happens at merge.

## Freeze gate (Meta Orchestrator holds this)

| Spec | Freeze deadline | Consuming board |
|---|---|---|
| S1 | before C3 branches (`wt-c1-state` reopen) | Board A (C3) |
| S2 | before RP-3's B.1 convenes | Board C (RP-3) |
| S3 | before RP-3's B.1 convenes | schema review + Board-C invariant walk |

After all three freeze, the Meta Orchestrator authors the **Wave-3 orchestrator prompt** (M-A2),
folding the accumulated follow-up register: **#149** (era-gate R30-B), **#150** (I91 multi-line
residual), **#153** (verify-lifecycle at-rest exemption hook), the **adopter-registry governance
decision** (put to the user before the exemption pattern is reused), plus the exec-plan Wave-3
scope-locks (RP-3 one-directionality negative fixture; EH-8/EH-10 fold-ins; `wt-c1-state` serial).

## Stop conditions (each session — surface, don't improvise)

Any provision that would change `strict_p3_core` accept/reject meaning or weaken a §11 invariant
(§11.1 fallback elements, §11.9 execution/evidence separation, two-ledger wall, grandfathering);
any evidence path for route/capability/run-state data; any pre-blessing of the C5 authority flip;
any code/schema/fixture change smuggled into a spec PR; sibling register-row edits; the circuit
breaker (3 halts, same `(deliverable, phase, role, family)` tuple). Never auto-merge.
