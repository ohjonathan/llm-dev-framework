# Tracker — post-v2.0.1 open-issue sequencing roadmap

Authored: 2026-07-09 (holistic post-v2.0.0 review session).
Updated: 2026-07-10 — v2.0.2 released (PR #209; absorbs V2-I127/#198/#204);
#210→#211 and #212→#213 landed post-tag; #214 RFC filed. 2026-07-11:
**#201 CLOSED via PR #216** (`5841ea00`, D.6 `withheld`,
maintainer-authorized advisory merge — residual dispositioned in Tier 1);
the halted retirement-board evidence was lost (see Tier 0/1 rows). Execution routed via
[`docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`](../v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md).
Scope: the 20 open GitHub issues (#66, #87, #94, #121–#126, #129, #138,
#149, #150, #153, #198, #205–#208, #214 — #201 closed 2026-07-11 via PR
#216; #205–#207 are the 2026-07-09
review findings, #208 is the V2-LCP umbrella, #214 the evidence-relocation
RFC) plus the non-issue backlog (V2-FSM-GOV draft PR #74, V2-I95, EH-12,
EH-15-C, the V2-I127 board debt) and the in-flight uncommitted workstreams.
Companion: [`ROADMAP.md § Next`](../../ROADMAP.md); live v2 slice status stays
in [`docs/v2/trackers/implementation.md`](../v2/trackers/implementation.md).

Ordering principle: **substrate health first** (it blocks every board), then
**land finished-but-unlanded work** (highest value per unit effort), then
board-tier verifier slices, then salvage, then design umbrellas, then
light/opportunistic items. Tiers are dependency layers, not strict calendar
phases — items in different tiers with no shared dependency can run in
parallel worktrees (per #188 isolation).

## Tier 0 — substrate health (blocks every board; do first)

Evidence: the 2026-07-09 `legacy-gemini-cli-retirement` D.2 board failed on
**all four seats** — claude-peer (`Not logged in`), glm-alignment + qwen
(OpenCode sandbox `FileSystem.open …/opencode/log/opencode.log` denial),
gemini-AGY (blocked; the #198 class).

| item | action | size | status |
|---|---|---|---|
| #198 AGY health | Implementation landed (#200, #202, print-file compat, `--log-file` wiring, keyring recovery ordering). Remaining: strict-P3 re-certification debt — D.6 closed `gated`/provider-limited. Keep open until an external-family board re-certifies; then close. | S (verify) | mostly landed |
| #205 OpenCode sandbox log denial | Filed this session: `FileSystem.open` denial on `opencode.log` fails glm/qwen legs with `malformed-output` + empty raw. Same failure class #198 fixed for AGY; likely fix = writable log dir or `--log-file`-equivalent redirect per dispatch (compare fresh-`XDG_DATA_HOME` workaround for the SQLite fault class). | S–M | open |
| Claude CLI login | Operator action: re-login the Claude CLI used for `direct-run` peer seats. | operator | open |
| Release-gate state | 2026-07-09 post-#204 baseline: `verify-all.sh` failed only on the untracked in-flight `legacy-gemini-cli-retirement-D.2` failed rows; **2026-07-11 update: those untracked files were deleted by a concurrent session (never committed, unrecoverable — no verdict evidence existed), so the gate is expected fully green**; re-confirm at meta Move 0. | S | superseded |

## Tier 1 — land finished-but-unlanded work

| item | action | size | depends on |
|---|---|---|---|
| #201 falsifier role | **DONE — merged via PR #216 (`5841ea00`, 2026-07-11); issue closed; branch/worktree cleaned up.** D.6 `withheld` (maintainer-authorized advisory merge, no Claude seat, no strict-P3 claim). **Residual:** verifier-adjacent surfaces (`verify-falsification-loop.sh`, `route_redaction.py`) shipped under the withheld gate — fold into the V2-I127 board slice or record an accepted advisory-only exception. | S (residual) | V2-I127 board |
| legacy-gemini-cli-retirement (+ qwen advisory family) | Prior halted-board evidence DELETED 2026-07-11 (concurrent session; never committed). Start fresh after Tier 0: re-derive review brief + intents from the retirement surface on main, dispatch four D.2 seats, D.2→D.5→D.6, and COMMIT evidence promptly. Retires `gemini -p` dispatch/fallback; introduces qwen-advisory sidecar intents. | M | Tier 0 |
| V2-I127 board debt | The falsification loop merged (#199) **without its own strict-P3 board** and with `verify-all` RED at merge time (`docs/logs/2026-07-09_implement-v2-i127…:46-51`). Run the pending board; fold in the #206 negation-scoping regression fixtures. Docs now current: v2.0.2 shipped the loop with CHANGELOG + README coverage; only the board debt remains. | M | Tier 0 |
| Post-v2.0.2 continuation prompt | DONE 2026-07-10: `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md` seats the meta orchestrator on this tracker. | S | done |

## Tier 2 — verifier-correctness board pair (Board-tier slices)

| item | action | size | notes |
|---|---|---|---|
| #153 + #149 unified grandfathering slice | One slice, two sibling era-gates: (a) #153 — wire `verify-lifecycle.sh`'s three re-scan sites (`:1970/:2018/:2053`) through `scan_committed_artifact` / the hash-pinned at-rest exemption registry (today only `verify-family-dispatch.sh:3876/4266` consults it; historical wave1-RP4 receipts fail strict-p3 re-scan — 62 failures). (b) #149 — era-gate R30-B so pre-#120 GLM `worker_file` receipts stop retroactively failing. Urgency raised: #196 grew the exemption registry 9→13, widening the divergence surface (comment posted on #153). Follow the #145 precedent: hash-pinned AT-REST-ONLY exemptions, void-on-edit, fixtures, delta re-review. | M | verifier-behavior board |
| #150 multi-line tokenizer | `grep-code-only.sh` shell-string / JS-template-literal awareness. Salvage `scripts/_lib/strip_comments.py` (+108) + two fixtures from `wip/preserve-v2i95-v2i125-move6`; re-slice onto current main (do NOT merge the wip branch). | M | verifier-behavior board |
| #207 issue-187 fixture portability | Filed this session: `examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh` hard-depends on `rg` (red gate on hosts without ripgrep) and scans too narrow a surface (missed the stale "9 fields" at ROADMAP.md). Small fix; can ride any Tier-2 slice. | S | fixture review |

## Tier 3 — wip parts-bin salvage (re-slice, don't merge)

`wip/preserve-v2i95-v2i125-move6` is an unrebased snapshot ("NOT rebased or
boarded", commit `414d85dc`) — treat as a parts bin; each item re-slices onto
current main with its own board tier.

| item | action | size | board tier |
|---|---|---|---|
| #121 init-permissions | `templates/claude-permissions.json` + `llm-dev init-permissions` + fixture exist on wip. | S | light |
| #122(b) tactical `--timeout` | `scripts/_lib/process_timeout.py` + fixture exist on wip; state-semantics half (a) already landed via RP-3. | M | Board-C |
| #125 defense-in-isolation | FIRST verify remaining scope — the SC-4 vacuity guard already discharged V2-I125 (`ROADMAP.md` v2.0.0 section); a lint impl exists on wip. Close or narrow before building. | S–M | verifier board if lint ships |
| V2-I95 artifact library | Six `templates/artifacts/*` + `verify-artifact-library.sh` + doc exist on wip; must keep `lifecycle_effect: none`. Handle = merged proposal PR #127 (no GitHub issue — file one if scheduled). | M | docs/template board |

## Tier 4 — Move-6 design-first umbrellas

| item | action | size | depends on |
|---|---|---|---|
| V2-LCP | Issue handle #208 (filed this session). Design-first: guard-registry, controller-decision, execution-ledger, certification, replay — wraps existing v1.10.3 controls; unblocked by the Q6 ruling. | L | spine (done) |
| V2-FSM-GOV | Draft PR #74 open (`codex/policy-sovereign-fsm-proposal`). Sequenced strictly after V2-LCP. | L | V2-LCP |
| #126 author-side adversarial pass | Governance-sensitive (changes D.6 closure discipline); additive-gate-only; **strict-P3-capable board, never light-track**; design doc first. | M | design doc |
| #66 signed provenance impl | Design merged (#118, RFC in-tree). Implementation is explicitly maintainer-authorization-gated — needs a maintainer decision; otherwise close as design-complete. | L (impl) | maintainer decision |
| #214 evidence-relocation RFC | Design-only RFC (filed 2026-07-10): relocate lifecycle evidence out of the product tree (evidence is ~94% of an adopter PR; root cause of receipt↔evidence drift). Interacts with #129 capture hygiene and the review-board archival policy — design pass first, no build pre-blessing. | M (design) | design doc |

## Tier 5 — light / opportunistic

| item | action | size |
|---|---|---|
| #123 wall-clock telemetry | Advisory roll-up from `run_event_log` timestamps to seed `estimated_duration`; never evidence. | S |
| #124 substrate death/recovery recipe | Partially absorbed by S2/RP-3; remaining = operator recipe + per-round/per-seat provider state. | M |
| #129 capture hygiene | gzip/size-cap large raw transcripts at capture time, preserving hash-pinned re-verifiability. | M |
| #87 AGY lean-prompt mode | Re-validate after the Tier-0 AGY fixes — may be mooted by #198's health/log work; close if so. | S–M |
| #94 route-state carryover | Template half merged (#146). Re-scope the issue to the route-state carryover remnant or close with a follow-up. | S–M |
| #138 / EH-9 round-trip fixture | Spike proved ZERO-EDIT-FEASIBLE (2026-07-01); write the one fixture, close. | S |
| EH-12 verify-all ergonomics | Table-driven fixture-runner array; deferred at wave 2→3 boundary. | S |
| EH-15-C anti-pattern lints | Ship selectively after EH-15-A/B (both merged); pair naturally with #125's scope decision. | M |

## Close / downscope queue (fastest wins)

- **#138** — one fixture, then close.
- **#94** — re-scope to remnant or close + follow-up issue.
- **#66** — maintainer decision; else close as design-complete.
- **#125** — scope-check vs the SC-4 discharge; close or narrow.
- **#198** — close after strict-P3 re-certification (Tier 1) or explicit
  re-adjudication-queue disposition.
- **#87** — re-validate post-AGY-fixes; close if mooted.

## Dependency graph

```mermaid
flowchart TB
    subgraph T0["Tier 0 — substrate health"]
        AGY["#198 AGY residual"]
        OC["#205 OpenCode sandbox log denial"]
        CL["Claude CLI login (operator)"]
    end
    subgraph T1["Tier 1 — land finished work"]
        I201["#216 residual (D.6 withheld)"]
        LGR["legacy-gemini-cli retirement + qwen"]
        I127["V2-I127 board debt"]
    end
    subgraph T2["Tier 2 — verifier boards"]
        G["#153 + #149 unified grandfathering"]
        TOK["#150 tokenizer"]
    end
    subgraph T3["Tier 3 — wip salvage"]
        S121["#121"]
        S122["#122(b)"]
        S125["#125 scope-check"]
        I95["V2-I95"]
    end
    subgraph T4["Tier 4 — design umbrellas"]
        LCP["V2-LCP"]
        FSM["V2-FSM-GOV #74"]
        I126["#126"]
        I66["#66 (maintainer)"]
    end

    AGY --> I201
    AGY --> LGR
    OC --> LGR
    CL --> LGR
    AGY --> I127
    LCP --> FSM
    T1 --> T2
    T2 --> T3
```

(#123, #124, #129, #87, #94, #138, EH-12, EH-15-C are independent — schedule
opportunistically; Tier edges above are the only hard orderings.)

## Risks

1. **Substrate health is the recurring single point of failure** — three
   independent seat-substrates failed on the same day. Tier 0 is cheap and
   unblocks everything; nothing board-tier should be attempted before it.
2. **`wip/preserve-v2i95-v2i125-move6` rot** — already >31 commits behind at
   capture and unrebased. Every week it ages, the Tier-3 salvage cost rises;
   if untouched by v2.1.0 planning, re-derive from specs instead of the branch.
3. **Un-landed finished work** (formerly the #201 branch — since merged
   as #216 — and the retirement board, since lost) is
   invisible to GitHub (no PR / untracked files) — a laptop loss loses it.
   Tier 1 exists to convert it into pushed, reviewed state quickly.
4. **Board debt on merged tooling** (V2-I127) weakens the "everything on main
   is board-certified or explicitly excepted" story; clear it before v2.1.0.
