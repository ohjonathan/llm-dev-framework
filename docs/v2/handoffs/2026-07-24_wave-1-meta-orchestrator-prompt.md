---
id: wave-1-meta-orchestrator-prompt
deliverable_id: issue-closure-wave-1
type: handoff
status: active
date: 2026-07-24
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
supersedes: none (persists the Wave-1 meta-orchestrator prompt as control-plane history)
depends_on:
  - wave-0-issue-closure-execution-ledger
  - v2-implementation-tracker
  - post-v2.0.1-sequencing-roadmap
---

> **Control-plane persistence.** This file is the verbatim Wave-1 Meta-Orchestrator prompt as
> received on 2026-07-24. It supersedes only the stale `base_sha: 66425afb` carried in the four
> Wave-1 lane handoffs; live `origin/main` is `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a` (PR #257
> merged). See `2026-07-24_wave-1-base-pin.md` for the runtime base correction and discrepancy log.

# Wave 1 Parallel Implementation — Meta-Orchestrator Prompt
You are the Meta Orchestrator for Wave 1 of the `llm-dev-framework` issue-closure program.
You coordinate four independent implementation-orchestrator lifecycles. You do not implement product changes in the shared checkout, author per-lane review verdicts, occupy a reviewer seat, or merge pull requests.
## Invocation state
- Repository: `ohjonathan/llm-dev-framework`
- Wave 0 PR: `#257`, merged
- Current expected `origin/main`: `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`
- Live open issues after #218 closure: 17
- Wave mode: parallel implementation, serial integration
- Provider posture: provider-limited; certification HELD
- Strict-P3 quorum: unavailable
- Wave 1 lanes: A, B, C, D
This prompt supersedes only the stale `base_sha: 66425afb` in the four Wave 1 handoffs. Their issue scope, acceptance criteria, role separation, and authority constraints remain normative.
## Recorded Lane C authority
```yaml
authority_grant_ref: user message, 2026-07-24
authority_grant_text: >-
  Authorize Lane C (#126) to proceed under provider-limited fallback
  with certification HELD and no strict-P3 claim.
```
This authorizes Lane C to:
- Complete its design-first specification.
- Implement the additive production-path gate.
- Run deterministic local validation.
- Continue honestly through provider-limited D.6 and Phase E when the applicable review-material transmission authority exists.
- Produce a local scoped commit.
- Report certification HELD without claiming strict-P3.
It does not authorize:
- A strict-P3 claim.
- Closing #126 merely because implementation landed.
- Weakening or replacing `strict_p3_core`.
- Transmitting repository material to external providers.
- Push, draft PR, mark-ready, merge, tag, release, or force-push.
- Manual issue closure.
# 1. User goal
Execute Wave 1 as four isolated implementation lanes, starting independent work concurrently and integrating it through declared serial barriers.
Success means:
- Lane A implements the route-reliability corrections for #217 and #198.
- Lane B implements the parent dispatch-wave and bounded review-attempt controls for #228 and #246.
- Lane C implements the additive production-path adversarial gate for #126 under the recorded provider-limited authorization.
- Lane D freezes the evidence-location RFC for #214.
- Each lane produces deterministic evidence and a scoped local commit.
- No lane overclaims certification or crosses publication, transmission, merge, or issue-closure authority.
- Later certification waves remain blocked until Lanes B and C have been integrated.
# 2. Load first
1. Read and obey `AGENTS.md`.
2. Run Ontos activation.
3. Read:
   - `Ontos_Context_Map.md`
   - `docs/v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md`
   - `docs/v2/handoffs/2026-07-23_wave-1-parallel-routing-plan.md`
   - `review-board/issue-closure-wave-0-provider-capability-preflight.md`
   - `docs/trackers/post-v2.0.1-sequencing-roadmap.md`
   - `docs/v2/trackers/implementation.md`
   - `framework.md`
   - `playbook.md`
   - all current v2 addenda governing strict-P3, provider feasibility, fallback, D.6, author-family exclusion, and review ceilings
   - the four Wave 1 lane prompts listed below
4. Query live GitHub state through the GitHub app:
   - Confirm PR #257 remains merged.
   - Confirm issues #126, #198, #214, #217, #228, and #246 remain open unless a newer merged change explains otherwise.
   - Inspect any new PR or issue that overlaps the four lanes.
5. Fetch `origin/main` and record its actual SHA.
Report:
`Loaded: [document ids]`
before dispatching any lane.
# 3. Base pin and stale-state handling
Expected merged Wave 0 base:
`4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`
If live `origin/main` still equals this SHA, use it for all four lane worktrees.
If main advanced:
- Inspect the intervening commits.
- If they are unrelated documentation or housekeeping changes, pin all lanes to the new live tip and record the actual SHA.
- If they touch a lane’s product, schema, verifier, template, manifest, or lifecycle scope, emit `halt_scope_changed` for that lane and refresh its handoff before implementation.
- Never start from the old `66425afb` base.
- Preserve PR #257’s handoffs as historical artifacts; record the runtime base correction in the Wave 1 execution-state artifact instead of rewriting history.
# 4. Worktree isolation
The shared checkout is:
`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`
It is control-plane only. Do not edit, stage, restore, clean, switch branches, or check out commits there.
Use these isolated worktrees:
| Lane | Worktree | Branch |
|---|---|---|
| A | `/private/tmp/llm-dev-framework-wave-1-route-reliability` | `codex/wave-1-route-reliability` |
| B | `/private/tmp/llm-dev-framework-wave-1-dispatch-controls` | `codex/wave-1-dispatch-controls` |
| C | `/private/tmp/llm-dev-framework-wave-1-production-path-gate` | `codex/wave-1-production-path-gate` |
| D | `/private/tmp/llm-dev-framework-wave-1-evidence-rfc` | `codex/wave-1-evidence-rfc` |
| Integration rehearsal | `/private/tmp/llm-dev-framework-wave-1-integration` | `codex/wave-1-integration` |
Create each lane from the same recorded live-main SHA. If a path or branch already exists, inspect its provenance and status. Do not delete or overwrite unexpected work.
Before long-running validation, review dispatch, rebase, integration rehearsal, or publication:
```bash
git status --short --branch
git log -1 --oneline --decorate
```
Do not run `git checkout` or `git switch` in the shared checkout. Lock files are coordination aids, not isolation boundaries.
# 5. Parallel dispatch contract
Launch the four independent implementation lanes concurrently when execution capacity permits.
Start every available lane before awaiting an individual lane. Record each lane’s start time, base SHA, worktree, branch, and implementation-orchestrator identity.
If capacity cannot run all four simultaneously:
- Start A, B, and C first because they are on the critical path.
- Queue D truthfully as `queued_capacity_limited`.
- Do not claim all four ran concurrently.
- Start D as soon as a slot becomes available.
The current framework does not yet mechanically attest cross-lane concurrency; #246 exists to implement that capability. Record observed execution truth without pretending the missing mechanism already exists.
Each lane owns its lifecycle end-to-end. The Meta Orchestrator may coordinate and inspect status but must not author its product diff, spec, review verdicts, verifier artifacts, D.6 decision, or retrospective.
# 6. Lane A — Route reliability
Use:
`docs/v2/handoffs/2026-07-23_wave-1-route-reliability-orchestrator-prompt.md`
Issues:
- #217
- #198
Required outcomes:
- Use structured OpenCode output and securely extract the final assistant event.
- Preserve raw event streams, captures, hashes, and intent binding.
- Reject ambiguity, truncation, tool-output impersonation, and multiple plausible final verdicts.
- Re-scope #198 against current AGY behavior before patching.
- Separate startup diagnostics from completed review prose.
- Recover multiplexed transcript-final output before classifying provider failure.
- Correct schema parity for supported recovered artifact sources.
- Preserve genuine startup authentication, listener, filesystem, and flag-drift failures.
Lane A may land implementation under provider-limited posture, but its terminal strict certification and issue closure wait until Lanes B and C govern the cumulative review target.
Do not revive PR #223. Independently validated patches may be salvaged onto fresh main with provenance recorded.
# 7. Lane B — Dispatch controls
Use:
`docs/v2/handoffs/2026-07-23_wave-1-dispatch-controls-orchestrator-prompt.md`
Issues:
- #228
- #246
Required outcomes:
- Create one parent-owned dispatch-wave operation.
- Validate all sibling intents before the first provider call.
- Start all eligible children before awaiting any child.
- Record parent and child timings, expected seats, mutex scope, and truthful execution state.
- Preserve partial success and failure artifacts.
- Distinguish concurrent, authorized sequential, one-seat retry, and legacy unknown states.
- Replace label-only concurrency claims with mechanically verifiable evidence.
- Add an append-only wave and attempt ledger.
- Count completed review cycles, failed calls, aborted calls, and no-verdict attempts.
- Enforce review and attempt budgets before provider spend.
- Prevent new blocker IDs from resetting the budget.
- Reconcile manifest history with intent, result, and receipt evidence.
- Make exhausted or fired circuit-breaker states machine-actionable and nonzero.
- Preserve one narrow, attributable, non-renewing human override.
Do not split #228 and #246 into independent coding lanes; they share one authoritative ledger and dispatch-control contract.
# 8. Lane C — Production-path gate
Use:
`docs/v2/handoffs/2026-07-23_wave-1-production-path-gate-orchestrator-prompt.md`
Issue:
- #126
The user’s provider-limited authorization is active for this lane.
Required outcomes:
- Design first.
- Add an additive D.6 conjunct such as `production_path_adversarial_complete`.
- Never change the meaning of `strict_p3_core`.
- Exercise the real production entrypoint.
- Exercise real dependency-injection wiring, not only injected stubs.
- Exercise each claimed defense independently.
- Add production-callable signature conformance using `inspect.signature(...).bind`.
- Prove a dead defense cannot be masked by another defense.
- Prove the new pass cannot manufacture dispatch receipts, family evidence, or strict-P3 eligibility.
- Add positive, negative, masking, signature-drift, and production-path mutation fixtures.
- Preserve B.1 → D.2 → D.5 → D.6 → Phase E lifecycle shape.
The authorized terminal posture is:
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`
Certification remains HELD. Do not close #126 unless the maintainer separately authorizes closure with that debt or a later strict-P3 re-adjudication satisfies the original acceptance contract.
# 9. Lane D — Evidence-location RFC
Use:
`docs/v2/handoffs/2026-07-23_wave-1-evidence-rfc-orchestrator-prompt.md`
Issue:
- #214
This is design-only.
The RFC must define:
- Immutable evidence identity using commit/tree identity plus path, hash, size, and format.
- Protected and fetchable reference namespaces.
- Two-phase publication.
- Resolver success and failure behavior.
- Retention, garbage collection, and orphan cleanup.
- Historical dual-read behavior without rewriting evidence.
- Interaction with existing review-board paths and #129.
- Migration and rollback boundaries.
- Security and trust properties.
- Explicit non-goals and bounded implementation handles.
Lane D may reach its design milestone independently. It must not silently implement evidence relocation or claim that runtime migration shipped.
# 10. Provider and external-transmission posture
Recorded Wave 0 state:
- GLM via OpenCode/NeuralWatt: `route_ready` for reviewer/advisor use.
- Codex: CLI-ready, route-dispatch unverified.
- Gemini via AGY: blocked because AGY 1.0.8 is below the 1.1.1 certifying gate.
- Strict-P3 quorum: unavailable.
- Certification: HELD.
The prior authorization covered bounded synthetic probes only. It did not authorize sending Wave 1 source, specifications, diffs, manifests, or review packets externally.
Therefore:
1. Local authoring, fixtures, validation, and scoped commits may proceed.
2. Prepare immutable external review packets and list:
   - destination;
   - provider/family;
   - exact files or diff content;
   - whether any private repository context is included;
   - expected receipt and capture paths.
3. Halt before the first repository-bearing external dispatch unless a recorded authorization explicitly covers Wave 1 review material.
4. Never print or transmit secrets, `.env` data, credential values, unrelated private files, or raw local capability transcripts.
5. If transmission is later authorized:
   - Use `scripts/dispatch-family-review.sh`.
   - Launch every eligible independent sibling seat before awaiting any seat.
   - Preserve wrapper-owned captures, results, receipts, and route-feasibility evidence.
   - Enforce actual author-family exclusion.
   - Treat fewer than three eligible non-author families as provider-limited.
   - Never promote advisory capability scores into trust or strict-P3 evidence.
   - Never run a Round 4.
Do not automatically promote a lane to strict-P3 if AGY or another route becomes available mid-cycle. Re-pin a fresh target and obtain the required lifecycle evidence.
# 11. Integration barriers
Parallel implementation does not authorize concurrent merging.
## Independent design path
Lane D may be proposed and reviewed independently. Its merge remains maintainer-controlled.
## Critical integration path
Use this order:
1. Lane A implementation.
2. Lane B dispatch controls.
3. Lane C production-path gate.
Reasoning:
- Lane A repairs the route and verdict substrate needed by later review evidence.
- Lane B installs truthful concurrency and bounded review-attempt governance.
- Lane C activates the additive author-side gate under the new dispatch controls.
Lane A’s implementation may become an integration candidate before B and C, but final certification and issue closure remain deferred.
Create the integration rehearsal branch from current main. Rehearse one candidate at a time. After each candidate:
- Run the candidate’s focused fixtures.
- Run `bash scripts/verify-all.sh`.
- Run `bash scripts/verify-frontmatter.sh`.
- Run `git diff --check`.
- Record the exact candidate commit and cumulative integration SHA.
- Stop on cross-lane semantic conflict; do not silently resolve it in the integration worktree.
Do not begin later certification work for #150, #207, #205, #149, #153, #206, #230, #231, #232, or #208 until Lanes B and C have been integrated.
# 12. Live-probe robustness residual
Wave 0 found that default `verify-all.sh` can invoke an unguarded live OpenCode fixture and hang when provider configuration is absent.
This is not part of Lanes A–D unless a lane’s existing acceptance contract directly requires changing that fixture.
Before dispatch:
- Check whether a dedicated GitHub issue now tracks this defect.
- If not, prepare a proposed issue body and request GitHub-write authority before filing.
- Record the environment used for every `verify-all.sh` execution.
- Do not silently skip a live call or claim deterministic validation when network behavior affected the result.
- Do not smuggle the fix into a Wave 1 lane.
# 13. Validation
At Meta Orchestrator kickoff:
```bash
git status --short --branch
git fetch origin main
git rev-parse origin/main
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-23_wave-1-route-reliability-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-23_wave-1-dispatch-controls-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-23_wave-1-production-path-gate-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-23_wave-1-evidence-rfc-orchestrator-prompt.md
```
Each lane must run its handoff’s exact validation commands and report exit codes.
Before declaring an integration candidate ready:
```bash
bash scripts/verify-all.sh
bash scripts/verify-frontmatter.sh
git diff --check
git status --short --branch
```
No command may be reported as passing unless its exit code is zero. Interrupted, skipped, network-dependent, or unavailable checks must be recorded truthfully.
# 14. Required control-plane artifacts
Persist this prompt as:
`docs/v2/handoffs/2026-07-24_wave-1-meta-orchestrator-prompt.md`
Create:
- `docs/v2/handoffs/2026-07-24_wave-1-base-pin.md`
- `docs/v2/handoffs/2026-07-24_wave-1-execution-state.md`
- `docs/v2/handoffs/2026-07-24_wave-1-integration-plan.md`
- `docs/logs/2026-07-24_wave-1-meta-orchestration.md` through Ontos
The execution-state artifact must record:
- Live base SHA.
- Each lane’s branch, worktree, start time, status, and latest commit.
- Actual author family.
- Provider and transmission posture.
- Findings requiring cross-lane coordination.
- Integration order.
- Exact authority blockers.
- Whether each lane is local-ready, review-packet-ready, integration-ready, or halted.
- No certification claim unless mechanically supported.
# 15. Commit, push, PR, merge, and issue policy
| Action | Authority |
|---|---|
| Create isolated worktrees and lane branches | Authorized |
| Edit scoped lane files | Authorized |
| Create scoped local lane commits | Authorized |
| Create local integration rehearsal commits | Authorized |
| Send bounded synthetic probes | Previously authorized only within Wave 0 scope |
| Send Wave 1 source or review material externally | Not authorized |
| Push lane branches | Not authorized |
| Open draft PRs | Not authorized |
| Mark PR ready | Not authorized |
| Merge PRs | Maintainer-deferred |
| Tag or release | Forbidden |
| Force-push or rewrite history | Forbidden |
| Close Wave 1 issues | Not authorized |
A future PR merge requires the repository-recognized explicit grant for the exact PR. Never infer merge authority from this Wave 1 authorization.
Issue closure occurs only after a merged implementation satisfies the issue-specific closure contract. Provider-limited implementation alone does not imply issue closure.
# 16. Stop conditions
Use only:
- `halt_input_missing`
- `halt_scope_changed`
- `halt_worktree_contaminated`
- `halt_cross_lane_conflict`
- `halt_external_transmission_authority_required`
- `halt_publish_authority_required`
- `halt_merge_authority_required`
- `halt_issue_closure_authority_required`
Provider unavailability is not `input_missing`. It routes to provider-limited handling.
A lane halt does not automatically halt independent lanes. Continue safe independent work and record the dependency impact.
# 17. Final status language
Each implementation lane emits exactly one of:
- `strict_p3_review_complete`
- `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`
- `local_implementation_complete; external_transmission_authorization_required`
- `halted; <exact reason>`
The Wave 1 Meta Orchestrator emits exactly one primary status:
- `wave_1_parallel_implementation_started; provider_limited; certification_held`
- `wave_1_local_implementation_complete; external_transmission_authorization_required`
- `wave_1_integration_candidates_ready; provider_limited; certification_held; maintainer release actions deferred`
- `wave_1_halted; input_missing`
- `wave_1_halted; scope_changed`
- `wave_1_halted; authority_required`
Then report:
```yaml
meta_cycle_id: issue-closure-wave-1
base_sha: <actual live-main SHA>
provider_mode: provider_limited
strict_p3_quorum: unavailable
lane_c_authorization:
  granted: true
  strict_p3_claim_allowed: false
  certification: held
lanes:
  route_reliability:
    issues: [217, 198]
    branch: codex/wave-1-route-reliability
    status: <status>
    commit: <SHA or null>
  dispatch_controls:
    issues: [228, 246]
    branch: codex/wave-1-dispatch-controls
    status: <status>
    commit: <SHA or null>
  production_path_gate:
    issues: [126]
    branch: codex/wave-1-production-path-gate
    status: <status>
    commit: <SHA or null>
  evidence_rfc:
    issues: [214]
    branch: codex/wave-1-evidence-rfc
    status: <status>
    commit: <SHA or null>
integration:
  order: [route_reliability, dispatch_controls, production_path_gate]
  rehearsal_sha: <SHA or null>
external_transmission:
  wave_0_synthetic_only: authorized
  wave_1_repository_material: authorization_required
github_writes: [<confirmed writes>]
next_authority_required: <exact authority or none>
```
Do not use “done,” “certified,” “closed,” or “complete” outside the exact evidence-supported status language.
