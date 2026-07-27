---
id: wave-1-integration-plan
deliverable_id: issue-closure-wave-1
type: handoff
status: active
date: 2026-07-24
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
depends_on:
  - wave-1-meta-orchestrator-prompt
  - wave-1-base-pin
---

# Wave 1 — Integration Plan (2026-07-24)

Parallel implementation does **not** authorize concurrent merging. Merge/certification happen only at
declared serial barriers; all merges remain maintainer-deferred. This plan governs **local integration
rehearsal only** (no push, no PR, no merge to `main`).

## Two paths

- **Independent design path — Lane D (#214).** Design-only RFC. May be proposed and reviewed
  independently; its merge is maintainer-controlled. **Not** part of the A→B→C critical chain.
- **Critical integration path — Lanes A → B → C.**

## Critical integration order (rationale)

1. **Lane A** (route reliability, #217/#198) — repairs the route + verdict substrate later review
   evidence depends on.
2. **Lane B** (dispatch controls, #228/#246) — installs truthful concurrency + bounded review-attempt
   governance.
3. **Lane C** (production-path gate, #126) — activates the additive author-side D.6 gate under the new
   dispatch controls.

Lane A may become an integration candidate before B and C, but final certification and issue closure
remain deferred until B and C are integrated.

## Rehearsal procedure (integration worktree `codex/wave-1-integration`, cut from `4e3330cc8`)

Rehearse **one candidate at a time**, in order. After each candidate merge:

```bash
git status --short --branch
git log -1 --oneline --decorate
# candidate's focused fixtures (per lane handoff)
bash scripts/verify-all.sh            # env recorded; LLM_DEV_VERIFY_LIVE_PROBES unset (probes skip)
bash scripts/verify-frontmatter.sh
git diff --check
```

Record for each candidate: exact candidate commit + cumulative integration SHA + the environment of the
`verify-all.sh` run. No command counted as passing unless exit code == 0. Interrupted / skipped /
network-affected checks recorded truthfully.

**Stop at `halt_cross_lane_conflict`** on any cross-lane semantic conflict — do not silently resolve it
in the integration worktree.

## Known integration hotspots (from reconnaissance)

- `scripts/dispatch-family-review.sh` — edited by **A** (F36 `raw_transcript_promoted`, ~L5804/6375)
  and **B** (`dispatch_batch_id` auto-derivation, ~L6064). Different regions → expect textual overlap
  only; A integrates first, B rebases onto A's integrated tip.
- `scripts/verify-all.sh` — fixture-registration block appended by A, B, C (append-only).

## Downstream gate

Do **not** begin certification work for #150, #207, #205, #149, #153, #206, #230, #231, #232, #208
(nor PR #74, blocked by #208) until Lanes B and C have been integrated.

## Authority ceiling for this plan

Local rehearsal commits are authorized. Push, draft PR, mark-ready, merge, tag, release, force-push, and
issue closure are **not** authorized here (see meta-prompt §15). A future PR merge requires the
repository-recognized explicit grant for the exact PR.
