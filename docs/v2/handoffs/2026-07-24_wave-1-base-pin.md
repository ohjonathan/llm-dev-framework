---
id: wave-1-base-pin
deliverable_id: issue-closure-wave-1
type: reference
status: active
date: 2026-07-24
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
depends_on:
  - wave-1-meta-orchestrator-prompt
  - wave-0-issue-closure-execution-ledger
---

# Wave 1 — Base Pin & Runtime Correction Log (2026-07-24)

## Base pin decision

All four lane worktrees and the integration rehearsal worktree are pinned to:

```
4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
```

This is live `origin/main` (verified read-only this session via `gh api` and local `git rev-parse`),
and it equals the meta-prompt's *expected merged Wave-0 base*. It **supersedes** the stale
`base_sha: 66425afb32bf6f2e3290c342add691429e478477` carried in all four Wave-1 lane handoffs and the
routing plan. The four lane handoffs (PR #257) are preserved as historical artifacts; this file records
the runtime correction rather than rewriting them (per meta-prompt §3).

**No `halt_scope_changed`.** Live main equals the exact expected SHA. The `66425af → 4e3330cc8` delta is
precisely PR #257 (the expected merged Wave-0 base: inventory reconciliation, #218 closeout, provider
preflight, four Wave-1 handoffs). It is baseline-consistent with the lanes — it even carries the
corrected `examples/model-routing-redaction-fixture.py` that Lane A validates against (#218 fix).

## Live-state verification (read-only)

| Fact | Value | Source |
|---|---|---|
| Live `origin/main` | `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a` | `gh api repos/ohjonathan/llm-dev-framework/commits/main` |
| Local `HEAD` / `origin/main` | same SHA | `git rev-parse HEAD` / `origin/main` |
| PR #257 | MERGED (merge commit == base SHA, 2026-07-24T15:41:09Z) | `gh pr view 257` |
| #126, #198, #214, #217, #228, #246 | all OPEN | `gh issue view` |
| Open-issue count | 17 | `gh issue list` |
| Overlap PR #223 (`codex/i198-remediation`) | OPEN — do NOT revive; salvage-with-provenance only | `gh pr list` |
| Overlap PR #220 | relates to downstream #205; out of Wave-1 write scope | `gh pr list` |

## Provider & transmission posture

- GLM via OpenCode/NeuralWatt: `route_ready` (reviewer/advisor use only; advisory scores it a failure
  as builder/falsifier — route-readiness ≠ role capability).
- Codex: CLI-ready, route-dispatch unverified.
- Gemini via AGY: `blocked` (`version_incompatible`; observed 1.0.8 < 1.1.1 certifying gate).
- Route-ready non-author families = **1** → strict-P3 quorum (≥3) **NOT met** → provider-limited path,
  **certification HELD**.
- External transmission: Wave-0 authorized *bounded synthetic probes only*. Wave-1 source / specs /
  diffs / manifests / review packets are **not** authorized for external transmission.

## Runtime discrepancies found → resolutions

1. **Shared-checkout path is wrong.** Meta-prompt §4 and all four lane handoffs name
   `/Users/jonathanoh/Developer/workspaces/llm-dev-framework` as the control-plane checkout — it does
   **not exist** on this machine (verified `ls`). The real control-plane checkout is
   `/Users/Jonathan_Oh/Developer/llm-dev-framework` (capital-J/underscore, no `workspaces/` segment).
   **Resolution:** treat the real cwd as control-plane-only (no product edits); create lane worktrees at
   the absolute `/private/tmp/llm-dev-framework-wave-1-*` paths (those are machine-independent and
   correct). Any lane that literally `cd`s to the handoff-named shared path must use the real path.
2. **Stale `base_sha` (66425af).** Superseded to `4e3330cc8` (above).
3. **§12 live-probe premise is stale for the current tree.** The OpenCode live probe
   (`examples/model-routing-neuralwatt-opencode-live-probe.py`, reached at `scripts/verify-all.sh:1031-1042`)
   is triple-guarded — env-gate `LLM_DEV_VERIFY_LIVE_PROBES=1`, credential self-skip, and 30s/180s
   timeouts — so it does **not** hang on absent provider config. Residual asymmetry: the CCR probe
   (`examples/model-routing-claude-code-router-live-probe.py`, `scripts/verify-all.sh:1238-1242`) is
   invoked without a verify-all-level env gate but still self-skips (`LLM_DEV_CCR_LIVE_PROBE=1`) and is
   20s time-bounded. **No GitHub issue tracks this**; closest artifact is the #196 design note
   (`docs/logs/2026-07-08_issue-196-verify-all-release-gate.md:19`). **Resolution:** recorded here; not
   smuggled into any lane; surfaced to maintainer as a one-line optional follow-up. GitHub-write
   authority for filing was **not** requested/granted this session. Every `verify-all.sh` run records
   its environment; probes remain skipped (`LLM_DEV_VERIFY_LIVE_PROBES` unset).
4. **Integration worktree.** Meta-prompt §4/§11 declares a rehearsal worktree
   (`/private/tmp/llm-dev-framework-wave-1-integration`, branch `codex/wave-1-integration`) omitted by
   the routing plan. **Resolution:** meta-prompt is authoritative — created for serial rehearsal.
5. **"Issue closed" acceptance.** Each lane handoff lists closing its issue as acceptance; the
   meta-prompt overrides — issue closure is maintainer-deferred and not authorized in Wave 1.
   **Resolution:** meta authority controls; lanes reach local/provider-limited completion, closure
   deferred.

6. **`/private/tmp` worktrees were reaped by the OS mid-cycle (environment event, not work loss).** After all
   four lanes had committed and the A+B rehearsal was validated, all five
   `/private/tmp/llm-dev-framework-wave-1-*` worktree directories were deleted externally (macOS tmp
   reaping is the probable cause; no `git worktree remove` or `rm` was issued by the orchestration). The
   deletion is also the probable cause of a Lane-C agent stall — its working directory vanished
   underneath it. **No committed work was lost**: every commit and branch lives in the shared `.git`
   and was verified intact after the event (A `3989499`, B `63b3ea3`, C `152f7af`, D `bcf3bbe`,
   integration `bf7d773`). The only casualty was Lane C's *uncommitted, unvalidated* in-flight
   verify-all union edit. **Resolution:** `git worktree prune` cleared the stale administrative entries
   (branches/commits untouched, re-verified after prune) and the integration worktree was recreated at a
   **durable** path — `/Users/Jonathan_Oh/Developer/wt-wave-1-integration` — matching the existing
   `~/Developer/wt-*` convention. This is a recorded deviation from the meta-prompt §4 `/private/tmp`
   worktree paths, made because that location is demonstrably not durable on this machine. Lane
   worktrees were not recreated: integration merges operate on branch refs and do not require them.

## Cross-lane coordination findings (integration-time)

- `scripts/dispatch-family-review.sh` is edited by **both Lane A** (F36 `raw_transcript_promoted`
  promotion, ~L5804/6375) **and Lane B** (`dispatch_batch_id` auto-derivation, ~L6064). Worktree
  isolation prevents concurrent-edit corruption during authoring; serial integration A→B resolves the
  textual overlap (B rebases onto A's integrated tip).
- `scripts/verify-all.sh` fixture-registration block is appended by Lanes A, B, and C (append-only, low
  conflict, same file) — resolve in integration order.
- Lanes B (#228/#246) and C (#126) **gate all downstream certification waves** (#150, #207, #205, #149,
  #153, #206, #230, #231, #232, #208; #208 also blocks PR #74). Do not begin that certification work
  until B and C are integrated.
