---
id: wave-1-parallel-routing-plan
deliverable_id: issue-closure-wave-0
type: handoff
status: active
date: 2026-07-23
base_sha: 66425afb32bf6f2e3290c342add691429e478477
depends_on:
  - wave-0-issue-closure-execution-ledger
  - v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility
---

# Wave 1 — Parallel Routing Plan

Routing map for the four isolated Wave-1 lanes emitted by issue-closure Wave 0. The Meta
Orchestrator consumes this plan plus the
[Wave-0 execution ledger](2026-07-23_wave-0-issue-closure-execution-ledger.md) and dispatches the
lanes once the applicable authorization gates are satisfied. **Wave 0 does not launch these lanes.**

## Base and isolation

All lanes branch from the fresh live `origin/main` = `66425afb32bf6f2e3290c342add691429e478477`
(v2.0.3). Each lane runs in its own dedicated worktree and asserts
`git merge-base --is-ancestor origin/main HEAD` at start so it builds against the merged cumulative
contract set, not a stale branch.

| Lane | Issues | deliverable_id | Dedicated worktree | Branch | Handoff |
|---|---|---|---|---|---|
| **A — Route reliability** | #217, #198 | `wave-1-route-reliability` | `/private/tmp/llm-dev-framework-wave-1-route-reliability` | `codex/wave-1-route-reliability` | [prompt](2026-07-23_wave-1-route-reliability-orchestrator-prompt.md) |
| **B — Dispatch controls** | #228, #246 | `wave-1-dispatch-controls` | `/private/tmp/llm-dev-framework-wave-1-dispatch-controls` | `codex/wave-1-dispatch-controls` | [prompt](2026-07-23_wave-1-dispatch-controls-orchestrator-prompt.md) |
| **C — Production-path gate** | #126 | `wave-1-production-path-gate` | `/private/tmp/llm-dev-framework-wave-1-production-path-gate` | `codex/wave-1-production-path-gate` | [prompt](2026-07-23_wave-1-production-path-gate-orchestrator-prompt.md) |
| **D — Evidence-location RFC** | #214 | `wave-1-evidence-rfc` | `/private/tmp/llm-dev-framework-wave-1-evidence-rfc` | `codex/wave-1-evidence-rfc` | [prompt](2026-07-23_wave-1-evidence-rfc-orchestrator-prompt.md) |

## Parallel-implementation, serial-integration model

- **Parallel implementation is allowed.** Lanes A–D may author and implement concurrently in their
  isolated worktrees; there is no requirement to serialize the *authoring*.
- **Merge and certification occur only at declared barriers.** Integration merges run
  one-at-a-time through `scripts/verify-all.sh` as the single serialized merge gate, and each lane's
  certification is asserted only at its declared D.6/freeze barrier. No auto-merge; merge/tag/release
  remain maintainer-deferred.
- **Downstream boards review pinned cumulative commits.** Every certifying board round reviews a
  fresh immutable reviewed SHA cut after substantive corrections; a reused downstream worktree must
  carry the full merged contract set (`git merge-base --is-ancestor origin/main HEAD`). There is
  never a Round 4 (3-round ceiling; maintainer PR-review falsification passes are not lifecycle
  rounds).

## Cross-lane dependencies

- **Lane B (#228 / #246) and Lane C (#126) govern later certification waves.** The bounded review
  treadmill + mechanically-truthful concurrency (Lane B) and the additive author-side production-path
  gate (Lane C) are the machinery under which the later certification and grandfathering boards must
  run. The certification of the cert-incomplete issues (#150, #207, #205) and the strict-P3 boards
  for the implementation-required issues (#149, #153, #230, #231, #232, #206, #208) are therefore
  sequenced **after** Lanes B and C merge.
- **Lane A (#217 / #198)** hardens route health so later fallback boards produce trustworthy
  evidence; it is a prerequisite for reliable provider-limited certification but does not block
  Lanes B/C/D authoring.
- **Lane D (#214)** is design-only and orthogonal; it can proceed and land independently.

## Authorization gates

- **External transmission** (bounded synthetic probes, no secrets) was authorized 2026-07-24 and the
  probes ran (see the
  [provider preflight](../../../review-board/issue-closure-wave-0-provider-capability-preflight.md)):
  **GLM `route_ready`, codex CLI-ready/route-unverified, AGY `blocked` (version_incompatible)**.
  Fewer than three eligible non-author families are route-ready, so **strict-P3 quorum is not met**
  and the lanes run on the provider-limited fallback path with certification HELD until a certifying
  AGY (≥1.1.1) or a third eligible route becomes available.
- **Strict-P3 quorum** requires ≥ 3 distinct route-ready non-author families; AGY at 1.0.8 is below
  the 1.1.1 certifying gate and is a known readiness risk. Where quorum is not met, lanes take the
  provider-limited fallback path (`provider_limited_fallback_complete; …`) with certification HELD.
- **#126 is governance-sensitive** (additive-gate-only, never light-track) and holds pending a
  maintainer decision on any provider-limited outcome.

## Not in scope for Wave 1

The later certification waves (#150, #205, #207, #149, #153, #230, #231, #232, #206, #208, #66) are
tracked in the [Wave-0 ledger](2026-07-23_wave-0-issue-closure-execution-ledger.md) and are not
launched by this plan. Stale PRs #74/#220/#221/#223 are not revived.
