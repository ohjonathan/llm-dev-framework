# Tracker — post-v2.0.1 open-issue sequencing roadmap

> **2026-07-23 — Issue-closure Wave 0 supersession.** The current authoritative open-issue
> register is the [Wave-0 issue-closure execution ledger](../v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md).
> The 2026-07-23 reconciliation baseline was **18 open** (75 total / 57 closed) at
> `origin/main@66425afb` (v2.0.3 tagged); after the Wave-0 #218 closure the live state is
> **17 open / 58 closed / 75 total**. The earlier "11 open issues" framing in this preamble and in the Move-6 closure report
> is **stale** — it omitted `#217, #218, #228, #230, #231, #232, #246`. See the ledger for the full
> register, closure criteria, and the approved four-lane Wave-1 program. (#218 closed in Wave 0.)

Authored: 2026-07-09 (holistic post-v2.0.0 review session).
Updated: 2026-07-10 — v2.0.2 released (PR #209; absorbs V2-I127/#198/#204);
#210→#211 and #212→#213 landed post-tag; #214 RFC filed. 2026-07-11:
**#201 CLOSED via PR #216** (`5841ea00`, D.6 `withheld`,
maintainer-authorized advisory merge — residual dispositioned in Tier 1);
the halted retirement-board evidence was lost (see Tier 0/1 rows). Execution routed via
[`docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`](../v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md).
2026-07-17: **`i150-token` (#150/#207) MERGED as PR #229** (`12b89388`, squash)
under an **explicit maintainer merge override** — governed fixtures passed and
advisory falsification cleared, but **strict P3 remained HELD / NOT certified**
(B.1 r4 incomplete 2/3; D.2 0/3 countable; D.5 board not dispatched; round-4
ceiling). A/C/D deferred to #230/#231/#232; #150/#207 stay open. **Move 5
(design/governance freeze) was closed by maintainer disposition** — every
Move-5 item (#208, PR #74, #126, #66, #214) remains open/deferred, none
implemented, merged, certified, or closed. See the #150/#207 register rows, the
Move-3 execution-ledger entry, and the Move-5 disposition note below; evidence
in [`docs/trackers/i150-token.md`](i150-token.md),
[`docs/logs/2026-07-17_land-pr-229-maintainer-merge-override.md`](../logs/2026-07-17_land-pr-229-maintainer-merge-override.md),
and [`docs/logs/2026-07-17_address-pr-229-claude-sql-falsification.md`](../logs/2026-07-17_address-pr-229-claude-sql-falsification.md).
2026-07-18: **Move 4 (isolated salvage) is complete.** All three implementation
deliverables are merged and their issues **CLOSED (completed)** — `i121-perms`/#121
(PR #234 `c68bcc41`, light lifecycle), `i122-timeout`/#122 (PR #235 `88cdf97`,
maintainer-authorized two-family concurrence), and `i95-artifacts`/V2-I95/#236
(PR #237 `4371d63`, two-round Codex+GLM docs/template review) — **none strict-P3
certified**. The #125 Move-4 scope ruling is recorded (narrow to the mechanical
raw-`sqlite3.connect` guard + defense-in-isolation convention; docs-only
insufficient; implementation deferred to Move 6 `i125-eh15c` + EH-15-C); **#125
stays OPEN**. Move 5 remains closed **only** by its existing maintainer disposition
(no Move-5 deliverable relabeled complete). **Move 6 is maintainer-authorized
(2026-07-18) and OPEN**, and its first slice `i94-route` is **MERGED and complete at the
implementation-slice level** — PR #239 squash `662b7566`, merged under explicit maintainer
authority with Board-C certification **HELD** (0 rounds, not certified). Issue
[#94](https://github.com/ohjonathan/llm-dev-framework/issues/94) is **CLOSED as completed**
(both halves landed: template via PR #146, route-state carryover via PR #239). Slice 2 of 7,
`eh9-eh12`, is **MERGED and complete at the implementation-slice level** — PR #241 squash
`664998a6`, merged 2026-07-19 under an **explicit maintainer squash-merge override**; issue
#138 is **CLOSED as completed** and **EH-12 is complete**. Certification remained **HELD** — the
provider-limited lifecycle verifier remained **INCOMPLETE** (exit 1, 11 issues), no strict-P3 or
D.5 completion was claimed, and positive reviewer artifacts remained advisory/non-certifying; no
historical evidence was upgraded or altered. **Seven of seven Move 6 slices are complete — Move 6 is COMPLETE.** Slice 3,
`i123-tele` (V2-I123 / #123), is **MERGED** — PR [#243](https://github.com/ohjonathan/llm-dev-framework/pull/243)
squash `a5bb81f8` (2026-07-20), under **explicit maintainer merge authority**. The read-only, advisory
`scripts/llm-dev dispatch-telemetry` roll-up + 47-assertion deterministic fixture landed after two
maintainer-directed **local PR-review corrections** (R1, R2 — NOT external lifecycle-board rounds). It
was a **light slice — no strict-P3 board dispatched, 0 external review rounds, not certified, telemetry
never evidence**; **issue #123 is CLOSED/COMPLETED** (auto-closed by the merged PR). Slice 4,
**`i124-fb`** (V2-I124 / #124), is now **MERGED** — PR [#245](https://github.com/ohjonathan/llm-dev-framework/pull/245) squash `6746e256` (2026-07-22; final source head `f577264e`), under an **explicit maintainer merge-override with strict-P3 certification HELD** (not certified). The read-only, advisory `scripts/llm-dev provider-fallback-state` per-seat provider/route state timeline + 74-assertion deterministic fixture landed after local PR-review / advisory-finding corrections (R1–R6) and **two maintainer-authorized advisory, provider-limited B.1 rounds (2 of 3 external; round 2 = maintainer-approved limited 2-family; codex completed both, gemini/AGY + glm/NeuralWatt route-blocked, no strict-P3 board completed; 1 round remained at merge)**; **issue #124 is CLOSED/COMPLETED** (auto-closed by the merged PR). Slice 5, **`i129-capture`** (V2-I129 / #129, opt-in capture hygiene), is now **MERGED** — PR [#248](https://github.com/ohjonathan/llm-dev-framework/pull/248) squash `a67f42a` (2026-07-22; final source head `9e710adf615264710a69689239d596bf863f1604`), under an **explicit maintainer merge-override with strict-P3 certification HELD** (not certified). Opt-in, default-off capture hygiene (deterministic head/tail truncation + gzip, finalized & hashed before the receipt append) landed after a maintainer-authorized **ADVISORY, provider-limited board — B.1 → D.2 → D.5, 3 external rounds (ceiling reached, no Round 4); only gemini/AGY (advisory, AGY 1.0.8) completed, codex route-degraded every round, glm/NeuralWatt route-blocked (credentials absent), so strict-P3's ≥3-family quorum was never reached → certification HELD / not claimed** (no `strict_p3_review_complete`) — followed by two maintainer PR-review falsification correction rounds (local PR-review corrections, NOT lifecycle-board rounds; the 3-round ceiling stood). **Issue #129 is CLOSED/COMPLETED** (auto-closed by the merged `Closes #129`). Slice 6, **`i87-lean`** (V2-I87 / #87, `prompt_mode: auto|full|agentic-lean` substrate-aware lean-prompt), is now **MERGED** — PR [#250](https://github.com/ohjonathan/llm-dev-framework/pull/250) squash `ee0aab1` (2026-07-23; final source head `86969fd`; base `cc13ee8`), under an **explicit maintainer merge authority with strict-P3 certification HELD** (not certified). Route-derived lean prompt for Gemini/AGY static-inspection seats (versioned deterministic renderer + inert template delimiters + dispatch full-shape stamp binding, advisory-only recording) landed after a maintainer-authorized **ADVISORY, provider-limited board — B.1 → D.2 → D.5, 3 external rounds (ceiling reached, no Round 4); only codex (advisory) completed each round, glm/NeuralWatt route-blocked (`auth-401-403`), gemini/AGY 1.0.8 < certifying gate 1.1.1, so strict-P3's ≥3-family quorum was never reached → certification HELD / not claimed** (no `strict_p3_review_complete`) — followed by one maintainer PR-review falsification correction pass (P1a/P1b/P2; local PR-review corrections, NOT lifecycle-board rounds; the 3-round ceiling stood). **Issue #87 is CLOSED/COMPLETED** (auto-closed by the merged `Closes #87`). The final slice, **`i125-eh15c`** (V2-I125 / #125, paired with EH-15-C), is now **MERGED** — PR [#253](https://github.com/ohjonathan/llm-dev-framework/pull/253) squash `67c4d37693ae61839a09e10c030bd81fed5b936a` (2026-07-23), under **explicit maintainer merge authority with strict-P3 certification HELD** (not certified). The mechanical raw-`sqlite3.connect` guard + defense-in-isolation convention/fixtures + EH-15-C promotion (raw-connect guard PROMOTED, swallowed-capability-probe REJECTED) landed after a maintainer-authorized **ADVISORY, provider-limited board — B.1 → D.2 → D.5, 3 external rounds (ceiling reached, no Round 4); codex/OpenAI + glm/NeuralWatt converged Approve/Approve at D.5, gemini/AGY version-gated at 1.0.8 < 1.1.1 → strict-P3 quorum never reached → certification HELD / not claimed** (no `strict_p3_review_complete`) — followed by one maintainer PR-review falsification correction pass (P1–P5; local corrections, NOT lifecycle-board rounds; the 3-round ceiling stood). **Issue #125 is CLOSED/COMPLETED** (auto-closed by the merged `Closes #125`). **This completes Move 6 — seven of seven — and EH-15-C.** See
the Move-4 closeout note below,
[`docs/logs/2026-07-18_close-move-4.md`](../logs/2026-07-18_close-move-4.md),
[`docs/logs/2026-07-18_i94-route.md`](../logs/2026-07-18_i94-route.md),
[`docs/logs/2026-07-18_i94-route-94-closeout.md`](../logs/2026-07-18_i94-route-94-closeout.md), and
[`docs/logs/2026-07-19_close-eh9-eh12-move6-slice2.md`](../logs/2026-07-19_close-eh9-eh12-move6-slice2.md),
[`docs/logs/2026-07-19_archive-i123-tele-move6-slice3-pr243-merge.md`](../logs/2026-07-19_archive-i123-tele-move6-slice3-pr243-merge.md), and
[`docs/logs/2026-07-19_close-i123-tele-move6-slice3.md`](../logs/2026-07-19_close-i123-tele-move6-slice3.md),
[`docs/logs/2026-07-22_i124-fb-v2-i124-124-move-6-slice-4-merged-via-pr-2.md`](../logs/2026-07-22_i124-fb-v2-i124-124-move-6-slice-4-merged-via-pr-2.md), and
[`docs/logs/2026-07-22_close-i124-fb-move6-slice4.md`](../logs/2026-07-22_close-i124-fb-move6-slice4.md),
[`docs/logs/2026-07-22_archive-i129-capture-move-6-slice-5-248-merge.md`](../logs/2026-07-22_archive-i129-capture-move-6-slice-5-248-merge.md), and
[`docs/logs/2026-07-22_close-i129-capture-move-6-slice-5-248-docs-only-co.md`](../logs/2026-07-22_close-i129-capture-move-6-slice-5-248-docs-only-co.md).
Scope: **18 open GitHub issues** (this cycle's original framing counted **11** and is now
superseded — the authoritative register is the
[Wave-0 issue-closure ledger](../v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md);
the 11-issue count omitted #217, #218, #228, #230, #231, #232, #246; #218 is closed in Wave 0, leaving **17 live open / 58 closed**).
The original cycle's 11-issue set was (#66, #126,
#149, #150, #153, #198, #205–#208, #214 — #201 closed 2026-07-11 via PR
#216, #121/#122 closed 2026-07-18 via PRs #234/#235 (Move 4), #94 closed 2026-07-18 as completed via PR #239 (Move 6 slice 1), #138 closed 2026-07-19 as completed via PR #241 (Move 6 slice 2), #123 closed 2026-07-20 as completed via PR #243 (Move 6 slice 3), #124 closed 2026-07-22 as completed via PR #245 (Move 6 slice 4), #129 closed 2026-07-22 as completed via PR #248 (Move 6 slice 5), #87 closed 2026-07-23 as completed via PR #250 (Move 6 slice 6), and #125 closed 2026-07-23 as completed via PR #253 (Move 6 slice 7 — final; source head `ecd477eb`, squash `67c4d376`); #205–#207 are the 2026-07-09
review findings, #208 is the V2-LCP umbrella, #214 the evidence-relocation
RFC) plus the non-issue backlog (V2-FSM-GOV draft PR #74,
EH-15-C, the V2-I127 board debt) and the in-flight uncommitted workstreams.
Companion: [`ROADMAP.md § Next`](../../ROADMAP.md); live v2 slice status stays
in [`docs/v2/trackers/implementation.md`](../v2/trackers/implementation.md).

Ordering principle: **Moves 0–6 execute strictly in order.** Every
implementation/review slice uses an isolated worktree under
`/Users/jonathanoh/Developer/workspaces/wt-<deliverable_id>` and completes the
full Phase 0–E artifact lifecycle. The meta-orchestrator authors and lints one
kickoff at a time, routes fresh sessions, adjudicates evidence, and presents
merge/closure decisions without implementing slice code in the control
checkout.

### Strict sequential cycle ruling (maintainer, 2026-07-12)

For the remainder of this cycle, execute **exactly one slice at a time**. This
ruling supersedes every earlier row-level parallel-eligibility statement:
there is no cross-move parallelism, no concurrent review boards, and no
parallel design lane. Author and lint one kickoff, route it to one fresh
implementation session in its dedicated worktree, adjudicate it, and present
its merge decision before starting the next slice. Seats belonging to that
single slice's one coordinated review wave may run together; no second board
or slice may overlap it.

The binding order is: `i205-sboxfs` completion, `gem-retire`, `i127-board`,
`i198-readj`, then **`i198-remediation`** (maintainer-inserted 2026-07-13,
ahead of Move 3), then Moves 3, 4, 5, and 6 in tracker row order. Within Move 3,
the meta-orchestrator may choose `grandfather` or `i150-token` first; once
chosen, that slice still runs alone through its merge decision. All merge,
tag, release, and issue-closure decisions remain maintainer-deferred.

## Backlog disposition register

State vocabulary: `pending`, `in_progress`, `awaiting_merge`, `merged`,
`closed`, `maintainer_deferred`, `superseded`, `blocked`.

| Item | Move / deliverable | Starting state | Required terminal condition | Evidence / decision | State |
|---|---|---|---|---|---|
| #205 | 1 / `i205-sboxfs` | open | Merge with `strict_p3_review_complete`; close | **Merged 2026-07-12: PR #219 `3849a742`, maintainer-directed advisory merge (#216 precedent)** — B.1 r8 certified 3-family; D.2 r7 mechanically valid but 0/3 countable (all seats static-inspection); D.5/falsification/D.6 withheld; verify-all green at merge; issue stays open. Terminal condition NOT yet met — completion routed to Move 2 `i205-sboxfs (completion)` | merged |
| #201 | historical | merged | Closed via PR #216 | PR #216 `5841ea00`; D.6 `withheld`; issue closed | closed |
| PR #216 residual | 2 / `i127-board` | D.6 withheld | Covered by strict-P3 board | **Maintainer-deferred 2026-07-13:** B.1 Round 1 against `c23741dd9aef8b76b8809ed89a5175fabd56f038` produced 2/3 countable seats. Gemini/AGY and attested GLM were mechanically valid and both returned `Request changes`; Codex/GPT failed with exit 1 because its authenticated account is quota-exhausted until 2026-07-19. The board independently exposed a materially unsound Phase-A design, so Phase C did not open. Evidence HEAD `29132a6233b641ed97256128126ef32bfa8bacb8`; draft PR #221 remains open; final `verify-all` passed. The maintainer authorized no further i127 retry or fallback in this cycle and advancement to `i198-readj`. Strict P3 is not certified and the residual remains open. | maintainer_deferred |
| PR #219 completion | 2 / `i205-sboxfs` (completion) | D.2/D.5/falsification/D.6 withheld | D.2 re-run with direct-run seats + D.5 + post-board falsification + strict D.6 → `strict_p3_review_complete`; then close #205 | **Terminal maintainer deferral 2026-07-13:** the one authorized D.2 Round-11 wave against `3849a742477177e721eac0971a94c9e8f36f821f` produced 2/3 countable seats; Gemini/AGY was mechanically incomplete. No retry, fallback, D.5, post-board falsification, or D.6 followed. Evidence commit `c295ea0832585a9f85b66c46a44987bbe1901ff8`; draft PR #220; #205 remains open. Exact machine status: `maintainer_deferred`; `strict_p3_review_complete` was not emitted; sequential control advanced to `gem-retire`. | maintainer_deferred |
| Legacy Gemini retirement | 2 / `gem-retire` | evidence lost | Fresh committed B.1/D.2/D.5 evidence and D.6 | **Terminal maintainer deferral 2026-07-13:** Round 1 remains preserved as failed evidence. The one authorized B.1 Round-2 wave against `6a96fdee19dd6d47d62bfc315e40d99a03669af1` produced 0/3 countable seats: Claude and Gemini/AGY ended without promotable outputs; the GLM mutex prelude exited 73 before wrapper/provider execution. No retry, fallback, substitution, or later phase followed. Closure commit `aa0ff4bc66db5ee4dba3911f972055aa089d9d4d`; final `verify-all` passed. Machine status: `gem-retire: maintainer_deferred; strict P3 not certified; Round-2 evidence preserved; no further retry; advance to i127-board` | maintainer_deferred |
| V2-I127 debt | 2 / `i127-board` | implementation merged | Strict-P3 board debt cleared | Draft PR #221 preserves the non-certifying B.1 evidence at `29132a62`; strict P3 is not certified, D.2/D.5/falsification/D.6 did not open, and the maintainer explicitly deferred further work in this cycle. Debt remains uncleared. | maintainer_deferred |
| #206 | 2 / `i127-board` | open | Hardening merged; close | B.1 falsified the first Phase-A design before implementation. No product code changed. The maintainer explicitly deferred further i127 work in this cycle; #206 remains open. | maintainer_deferred |
| #198 | 2 / `i198-readj` | historical gate provider-limited | Strict-P3 re-adjudication; close or record specific disposition | **Re-adjudication blocked; record merged 2026-07-13:** B.1 Round 1 preserved at `f8aded67`; terminal evidence head `a8df25d27c1f42d47969beffe4000982524682ab`; PR #222 merged via merge commit `5bdace4daf36ddb510cca20c65209dafc80f41fd`. Claude was the sole mechanically countable seat; Gemini/AGY failed and exposed a shipped input-provenance/specification-completeness gap: completed review prose containing the issue terms `auth unavailable` / `auth-unavailable` was admitted as startup-diagnostic input and drove `agy_dispatch_fatal_class: auth-unavailable` despite empty stderr, ordered log recovery, and a completed response stream. The numbered precedence and matched-pattern remediation rules remain correct. GLM completed/approved but strict verification rejected `artifact_source: worker_file` under R30-B. The wave also preserved a nonexistent full target-SHA citation as a separate new-lifecycle defect. No Round 2, Phase C, D.2, D.5, falsification, D.6, product fix, or fallback followed. Post-merge `verify-all` passed; strict P3 is not certified; #198 was verified open after merge pending a remediation scope amendment. Exact status: `i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required` | blocked |
| i198 shipped blocker | remediation / `i198-remediation` | shipped-surface blocker preserved (PR #222) | Fix the AGY classifier input-provenance gap + reject nonexistent full-SHA citations; certifying verifier board OR authorized advisory merge; then #198 closeable | **Maintainer-deferred 2026-07-13.** Draft PR #223 is open from `codex/i198-remediation@45b7fdde2ce5fef82c42c28607dea66b15e6b0bb`, based directly on `origin/main@5bdace4daf36ddb510cca20c65209dafc80f41fd`. The fix excludes only wrapper-proven `completed-response` stdout from startup-auth matching, preserves fail-closed/default input eligibility and all auth patterns, and adds non-vacuous production-entry fixtures for genuine stdout-only startup auth failure and completed self-referential review prose. The forward verifier now rejects cited target SHAs unless the exact 40-hex commit exists in the adopter repository; legacy omission remains valid and historical bytes remain untouched. Meta found the first stdout-only fixture was log-supported and therefore vacuous; the same Claude implementation session corrected it in `ff20eb90`, proved the signal is stdout-only, and mutation-tested the production boundary. Kickoff lint, focused fixtures, syntax/compile/schema/scope checks, `git diff --check`, and final `verify-all` all passed; 11 changed paths are in scope. **Board run 2026-07-13 (maintainer selected the held strict path after Codex availability returned):** the one B.1 wave produced two completed seats — Gemini/AGY `Approve`, Codex `Request changes` — while GLM failed `rate-limit-429` (no artifact/receipt/S6a), so the strict verifier exits 1. Codex and the non-counted external Claude B.3 independently identified, and Claude reproduced, a SECOND distinct product blocker on the supported multiplexed `agy_transcript_final` recovery channel: completed terminal review prose containing auth vocabulary is classified *before* transcript recovery, rewriting exit 0→1 and preventing recovery — the landed input-provenance fix covers the classifier but NOT this channel. B.3 also returned `Request changes` but is non-canonical (F34 rejected its omitted `self_review: true` declaration/caveat; retrofitting would restamp evidence, so it is preserved as diagnostic). Repairing only the B.3 paperwork has no path to green — the reproduced product blocker stands. **Maintainer ruling: no retry/fallback; keep draft PR #223 (`45b7fdde`) and #198 open; remediation scope now expands to also cover the multiplexed transcript-final recovery channel in any future attempt; advance sequentially to `grandfather`.** Exact status: `i198-remediation: maintainer_deferred; review-blocked B.1 and diagnostic B.3 preserved unchanged; multiplexed transcript-final blocker added to future remediation scope; no further retry/fallback this cycle; D.2/D.5/falsification/D.6 withheld; strict P3 not certified; draft PR #223 and #198 remain open; advance to grandfather` | maintainer_deferred |
| #149 | 3 / `grandfather` | open | Full verifier board merged; close | **Maintainer-deferred 2026-07-14.** The branch remains unmerged at `codex/grandfather@eccad01b8da0029de11e92878bcaf64d1ded410f` with all failed evidence preserved. After the first Round-3 wave failed, the maintainer authorized exactly one same-target recovery against rev-15 target `f2b4556b0d30b3fae922da686e799b1140daf2e5`. The recovery produced two countable seats: Codex `Request changes` with three blocker-grade spec findings and Gemini/AGY `Approve`. Attested GLM ended without an artifact or receipt after an OpenCode external-directory tool-permission refusal; its result recorded `status: failed`. `verify-family-dispatch --require-complete` reported `FAILED — 1 violation(s) across 3 dispatches`; the ledger control reported `S6_incomplete_wave_is_hard_failure` because exactly two Round-3 rows were appended instead of three. No further retry/fallback, B.3, Phase C, D.2, D.5, post-board falsification, or D.6 followed. Strict P3 is not certified; #149 remains open. Exact status: `grandfather: maintainer_deferred; B.1 Round-3 recovery incomplete (2/3); evidence preserved at eccad01b; no further retry or fallback; strict_p3_review_complete not emitted; #149/#153 remain open; advance to i150-token`. | maintainer_deferred |
| #153 | 3 / `grandfather` | open | Full verifier board merged; close | Same terminal `grandfather` disposition as #149. The three lifecycle re-scan changes never opened for implementation; historical bytes remain untouched; #153 remains open. | maintainer_deferred |
| #150 | 3 / `i150-token` | open | Full verifier board merged; close | **MERGED via PR #229 maintainer override on 2026-07-17** (squash merge `12b89388b64d3e4e691e3c8aaf394b64b8f2f1df`; base `8e3b9e64`). The required *full verifier board* terminal condition was **not** achieved — this is a merge authorization, not a board result or certification. Strict P3 remains **HELD / NOT certified**: B.1 r4 incomplete (2/3 countable), D.2 0/3 countable, the D.5 verifier board was infeasible and **not dispatched**, and round 4 is the absolute ceiling; no evidence, target, board, or receipt was upgraded or fabricated. Governed fixtures passed at the merged head: 49/49 `[i150]` E2E + 2 post-D.5 SQL regressions, 49/49 invariant pins + 2 post-D.5, `verify-grep-gates` 8/8. The advisory falsification re-review was **CLEARED** — no live in-scope reproduced blocker (advisory only; certifies nothing). A/C/D scope items are deferred to follow-up issues **#231** (re-test engine parity), **#232** (shell `)#` after command substitution), and **#230** (YAML `#` boundaries), which do not reopen #229. **#150 remains OPEN.** Evidence: [`docs/trackers/i150-token.md`](i150-token.md); [`docs/logs/2026-07-17_land-pr-229-maintainer-merge-override.md`](../logs/2026-07-17_land-pr-229-maintainer-merge-override.md); [`docs/logs/2026-07-17_address-pr-229-claude-sql-falsification.md`](../logs/2026-07-17_address-pr-229-claude-sql-falsification.md). (The prior D.5-round-4 halt at Phase-C target `0bc87a5d` is preserved as immutable history in the i150-token tracker, logs, and reviews; the merged head is newer and carries the post-D.5 SQL correction.) | merged |
| #207 | 3 / `i150-token` | open | Portability/surface fixture merged; close | Folded into PR #229 and **merged via the same maintainer override** on 2026-07-17 (`12b89388`). The issue-187 portable fixture ships at the merged head; strict P3 remains held / not certified as recorded for #150 above. **#207 remains OPEN.** | merged |
| #121 | 4 / `i121-perms` | open | Light lifecycle merged; close | **Merged 2026-07-18T00:55Z UTC via PR #234 (squash `c68bcc41f053df3352a37173bc5de1ebb9a25d88`; base `93db56b`).** Light track — **no strict-P3 board, no external transmission, no D.6 board**; not a certification. Two maintainer review findings resolved before approval: [P1] `.claude` symlink-escape containment; [P2] matcher documented-semantics + exact operator-facing verify-script enumeration (no `verify-*.sh` glob). `verify-all` PASSED (skips: shellcheck unavailable, opt-in NeuralWatt probe); fixtures A1–A11 + 26-rule/37-case match audit. Log: [`docs/logs/2026-07-17_merge-pr-234-i121-perms.md`](../logs/2026-07-17_merge-pr-234-i121-perms.md). **#121 CLOSED (completed) 2026-07-18** — Move 4 closeout; closed after its merged light-lifecycle implementation, no strict-P3 certification claimed. | merged |
| #122 | 4 / `i122-timeout` | tactical half open | Board-C slice merged; close | **Implementation drafted 2026-07-17; NOT merged, NOT certified.** Draft PR [#235](https://github.com/ohjonathan/llm-dev-framework/pull/235) from `claude/i122-timeout@48490376794277346f0b8731122e8a733c37ef64`, based on `origin/main@70db7bfc60df292c8dabdcc7e5b6d59604ceb25d` (PR #234 merge `c68bcc41` is an ancestor). Tactical dispatch-watchdog half only: salvaged `scripts/_lib/process_timeout.py` (macOS-safe `Popen` + `os.killpg`, TERM→bounded-grace→KILL, returns 124) and added a wrapper-owned `--timeout` to `dispatch-family-review.sh` via a shared `run_dispatch_command` helper over the direct-exec families (codex/gemini/claude/gpt; OpenCode/glm keeps its own supervisor); truthful `exit_code 124`/`timed_out`/`dispatch_timeout_seconds` reporting; deterministic `examples/dispatch-timeout-fixture.sh`. **RP-3 timeout-state semantics remain shipped and untouched**; #123 wall-clock telemetry excluded. `verify-all` PASSED (skips: shellcheck unavailable, opt-in NeuralWatt probe). Board C (dispatch behavior) B.1 **rounds 1–2 attempted 2026-07-17 (maintainer-authorized) → INFEASIBLE / strict-P3 HELD, not certified** (0/3 countable both rounds). R1: gemini/AGY blocked (AGY 1.0.8 < required 1.1.1), GLM blocked (NeuralWatt creds absent), codex duplicated-stdout failed F35 extraction (advisory). R2 (after creds provisioned, on post-fix head): GLM route now **connects** but ends `local-cli-error` (opencode substrate/tool-permission, non-retryable per i205); gemini still AGY 1.0.8; codex again F35-extraction-failed but its advisory verified R1 fixes hold and found one more blocker. The advisory codex reviews found **4 reproduced blocker-grade defects across the two rounds, all FIXED**: B1 early-return skipped the group SIGKILL (surviving SIGTERM-ignoring descendant + clobbered diagnostic); B2 `timed_out` inferred from exit 124 (misreports a native 124); B3 trailing/empty `--timeout` silently disabled the watchdog; B4 wall-clock grace deadline (backward clock step prolongs the grace) — fixed via unconditional group SIGKILL, out-of-band timeout marker, `exit 64` on empty `--timeout`, and `time.monotonic()`; fixture strengthened to prove each. Maintainer PR review then found + fixed two more functional gaps — P1a (signalling the helper orphaned its isolated child → HUP/INT/TERM reap the child group) and P1b (`--timeout` ignored by the GLM/OpenCode route → deadline wired into the capture supervisor + truthful `timed_out`) — plus P2 (`git diff --check origin/main...HEAD` flagged committed board whitespace → recursive `review-board/**` `.gitattributes` exemption); fixture cases E/F added. Author family Claude excluded; certifying seats Codex / Gemini-via-AGY / attested GLM; hard Round-3 ceiling (**2 rounds consumed**; Round 3 not attempted — could not change the 3/3 infeasibility). Certification requires a maintainer-provisioned re-run (AGY ≥ 1.1.1 + a working opencode/GLM substrate + a countable codex verdict) pinned to the post-fix head. **Maintainer 2-family ruling (2026-07-17): no AGY upgrade; move forward if Codex + GLM concur.** Round 3 (terminal) was codex `Request changes` (one reproduced blocker — GLM/opencode `--timeout` bounded the child but never persisted a `timed_out` result: the timed-out capture failed closed before serialization) + GLM `Approve with nits`. Blocker FIXED (`opencode_fail_closed_if_unstable` now persists exit 124 + `timed_out: true` + `dispatch_timeout_seconds` before failing closed; fixture Case G proves the full-wrapper path). Maintainer authorized **one exceptional re-review** (beyond the Round-3 ceiling) against post-fix head `4561202e7319e7c8c00a24701f0611219d4a8d93`: **both concur — codex `Approve` (confirmed the fix reproduces Case G), GLM `Concur`** (both `completed`, countable, receipts appended). **Maintainer 2-family concurrence condition MET** — this is a maintainer-authorized two-family concurrence, **NOT strict-P3 three-family certification** (`strict_p3_certified` false; gemini/AGY intentionally absent); the canonical verifier does not emit `strict_p3_review_complete`. **MERGED 2026-07-18T05:40:10Z UTC via PR #235 (squash `88cdf97f4ec399c275c79b4f291432463b590838`; base `70db7bfc`; reviewed code head `4561202`; final source head `ae68acd007acd4f46f6ae6cc3ba0fbbb42a3fb1c` — the `claude/i122-timeout` branch tip that carried the maintainer-authorized exceptional-re-review two-family concurrence, a distinct milestone from the reviewed code head, recorded additively with V2-I95 #236 and altering no prior evidence).** This is a **maintainer-authorized two-family concurrence merge (Codex `Approve` + GLM `Concur`), NOT strict-P3 three-family certification** — `strict_p3_certified` is false, gemini/AGY was intentionally excluded (maintainer no-AGY-upgrade ruling), and the canonical verifier did **not** emit `strict_p3_review_complete` (mirrors the i150/i205 maintainer-override precedents). `verify-all` PASSED at the merged head. Logs: [`docs/logs/2026-07-17_i122-timeout-implementation.md`](../logs/2026-07-17_i122-timeout-implementation.md), [`docs/logs/2026-07-17_i122-timeout-board-c-b1.md`](../logs/2026-07-17_i122-timeout-board-c-b1.md), [`docs/logs/2026-07-18_merge-pr-235-i122-timeout.md`](../logs/2026-07-18_merge-pr-235-i122-timeout.md). **#122 CLOSED (completed) 2026-07-18** — Move 4 closeout; closed after its merged tactical dispatch-watchdog implementation under maintainer-authorized two-family concurrence, strict-P3 uncertified. RP-3 timeout-state semantics were not reopened; closing #122 does not close or implement #123. | merged |
| V2-I95 | 4 / `i95-artifacts` | merged | Issue filed; docs/template board passes; issue closed | Issue [#236](https://github.com/ohjonathan/llm-dev-framework/issues/236) filed 2026-07-18; implementation drafted on `claude/i95-artifacts` from `origin/main@1bee505bdf6bded473bef170bc893c6d652a64bb` (PR #235 squash `88cdf97` an ancestor; parts-bin `414d85dc` reference-only). Ships the six GitHub-boundary accelerators, `docs/v2/artifact-library.md` (index + usage contract), and `scripts/verify-artifact-library.sh` (registered in `verify-all`; `--selftest` mutation battery). `lifecycle_effect: none` mechanically enforced across the combined 10-template library; the four V2-I127 falsification accelerators, lifecycle templates `00`–`24`, receipts, verdict/dispatch/D.6/certification, and release authority all unchanged (the only governed-gate edit is the `verify-all` registration). `verify-all` PASSED (skips: shellcheck unavailable, opt-in NeuralWatt probe). Draft PR [#237](https://github.com/ohjonathan/llm-dev-framework/pull/237); reviewed-content head `7c14e31` (the R2 target — verifier and templates are unchanged since, so later commits are post-review docs/evidence/tracker bookkeeping only and the final PR head is the current branch tip). Docs/template review complete (2 of 3 rounds): codex R1 found two verifier fail-closed blockers, both fixed; R2 codex + glm both clean, each independently mutation-verifying the fixes — no blocker outstanding (non-blocking notes recorded as follow-ups). **MERGED 2026-07-18T16:37:04Z UTC via PR #237 (squash `4371d63a660b87494739b04291bc9e69d704b036`; base `1bee505`) — maintainer-authorized docs/template merge after the 2-round Codex+GLM advisory review, NOT strict-P3 certification (`strict_p3_certified` false). #236 CLOSED (completed) 2026-07-18 — Move 4 closeout.** Logs: [implementation](../logs/2026-07-18_v2-i95-artifact-library-implementation.md), [review](../logs/2026-07-18_v2-i95-artifact-library-docs-review.md), [merge](../logs/2026-07-18_i95-artifacts-pr237-merge.md). | merged |
| #125 | 4 ruling → 6 / `i125-eh15c` | open | Narrowed scope implemented; close | **Move-4 scope ruling RECORDED 2026-07-18** ([ruling](https://github.com/ohjonathan/llm-dev-framework/issues/125#issuecomment-5012177995)): the SC-4 vacuity fixture discharged one application only, not the general issue; remaining scope narrowed to (1) the mechanical raw-`sqlite3.connect` guard and (2) the general defense-in-isolation convention/fixtures (docs-only is insufficient). Implementation deferred to Move 6 `i125-eh15c` paired with EH-15-C; requires its own full verifier board. **#125 stays OPEN**; the ruling authorizes no code/verifier/runtime/schema/merge/tag/release work now. **2026-07-23: MERGED via PR #253 (squash `67c4d37`) — AST raw-`sqlite3.connect` guard + defense-in-isolation convention/fixtures; advisory board B.1→D.2→D.5 (3 rounds, ceiling; codex+glm Approve/Approve at D.5; gemini/AGY version-gated → certification HELD, quorum infeasible) + one PR-review P1–P5 correction pass; #125 CLOSED/COMPLETED.** | merged (PR #253 `67c4d37`); cert HELD; #125 CLOSED |
| #208 | 5 / `lcp-spec` | open | Specification frozen/merged; implementation recorded deferred | **Move 5 closed by maintainer disposition 2026-07-17.** The LCP specification was **not** frozen or merged and no build was authorized; the terminal condition is unmet. Scope amended by [v2 Addendum 3](../v2/v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility.md). #208 (V2-LCP umbrella) **remains OPEN** — design-first, implementation deferred; no Move-6 build is authorized by the closure. | maintainer_deferred |
| PR #74 | 5 / `fsm-gov` | stale draft | Old PR closed superseded; fresh-main replacement proposal merged | **Move 5 closed by maintainer disposition 2026-07-17.** Neither step of the terminal condition occurred: PR #74 was **not** closed-as-superseded and no fresh-main replacement was authored or merged. Draft **PR #74 remains OPEN** (stale). Any future replacement would follow the frozen LCP contract and define transition authority without selecting routes or adjudicating certification. | maintainer_deferred |
| #126 | 5 / `i126-advr` | open | Strict-P3 slice merged; close | **Move 5 closed by maintainer disposition 2026-07-17.** No strict-P3 slice was implemented or merged; the terminal condition is unmet. #126 **remains OPEN** — additive D.6 prerequisite, `strict_p3_core` unchanged, strict-P3-capable board still required. | maintainer_deferred |
| #66 | 5 / decision record | design complete | `maintainer_deferred`; remain open; §P9 unchanged | **Move 5 closed by maintainer disposition 2026-07-17**, matching this row's planned action: explicit maintainer deferral. Design is complete, §P9 is unchanged, and no CI/crypto path was invented. #66 **remains OPEN** (deferred). | maintainer_deferred |
| #214 | 5 / `i214-rfc` | open | RFC merged; close design-complete | **Move 5 closed by maintainer disposition 2026-07-17.** The evidence-relocation RFC was **not** merged; the terminal condition is unmet. #214 **remains OPEN** (design-only); #129 remains orthogonal. | maintainer_deferred |
| #94 | 6 / `i94-route` | template half merged (PR #146) | route-state carryover merged (PR #239 squash `662b7566`); #94 CLOSED completed | — | done — cert HELD (0 rounds) |
| #138 | 6 / `eh9-eh12` | lifecycle fixture merged (PR #241 squash `664998a6`); #138 CLOSED completed | Lifecycle fixture merged; #138 CLOSED completed | `examples/eh9-first-party-round-trip-fixture.py`; verify-lifecycle provider-limited-fallback accept round-trip + negative control + guard; ZERO-EDIT | merged — cert HELD (provider-limited INCOMPLETE) |
| EH-12 | 6 / `eh9-eh12` | table-driven runner merged (PR #241 squash `664998a6`); complete | Table-driven runner merged; EH-12 complete | Shares one sequential slice with #138; `python_fixtures=()` runner + `examples/eh12-runner-order-fixture.sh` | done — complete; cert HELD |
| #123 | 6 / `i123-tele` | MERGED (PR #243 squash `a5bb81f8`, 2026-07-20); #123 CLOSED completed | Advisory telemetry merged; close | `scripts/dispatch-telemetry.py` + `llm-dev` wiring; `examples/i123-dispatch-telemetry-fixture.py` (47 assertions) registered via EH-12 | done — light/advisory, 0 external rounds, not strict-P3 certified; #123 CLOSED |
| #124 | 6 / `i124-fb` | MERGED (PR #245 squash `6746e256`, 2026-07-22); #124 CLOSED completed | Board-C residual merged; close | Operator recipe + per-phase/round/seat state; read-only `scripts/llm-dev provider-fallback-state` + 74-assertion fixture; two advisory provider-limited B.1 rounds (2 of 3; codex completed both, gemini/AGY+glm route-blocked; no strict-P3 board; 1 round remained at merge) | done — Board-C maintainer merge-override, certification HELD (not strict-P3 certified); #124 CLOSED |
| #129 | 6 / `i129-capture` | **CLOSED/COMPLETED — MERGED via PR #248** (squash `a67f42a`, source head `9e710ad`); advisory board ran (3 rounds), strict-P3 HELD | done — receipt/verifier board slice merged; #129 closed | Orthogonal to #214's relocation RFC. Opt-in, default-off capture hygiene (deterministic head/tail truncation + gzip, finalized & hashed before the receipt append) + additive `transcript_or_log_sha256`/`capture_hygiene` receipt metadata + additive `verify-lifecycle`/`verify-family-dispatch` checks; default-off byte-for-byte compatible; every historical receipt/artifact unchanged; no schema-version bump. Full receipt/verifier Board C — maintainer-authorized ADVISORY, provider-limited board ran **B.1 → D.2 → D.5 (3 external rounds, ceiling)**; only gemini/AGY (advisory, 1.0.8) completed, codex route-degraded every round, glm/NeuralWatt creds-absent → **strict-P3 quorum never reached, HELD / not claimed** (no `strict_p3_review_complete`). All advisory findings + two maintainer PR-review falsification passes (R1: 4 P1 + 3 P2; R2: 3 residual) fixed on the branch (local corrections, NOT lifecycle-board rounds). **MERGED 2026-07-22 under explicit maintainer merge authority, certification HELD; #129 CLOSED/COMPLETED** (auto-closed by `Closes #129`). | **MERGED — cert HELD; #129 closed** |
| #87 | 6 / `i87-lean` | closed | Board-C prompt-mode slice merged; close | Explicit implementation target | **MERGED 2026-07-23 — PR #250 squash `ee0aab1`; #87 CLOSED/COMPLETED.** Board C ADVISORY lifecycle B.1→D.2→D.5 ran (3 of 3 rounds, ceiling; codex arc RequestChanges→RequestChanges→Approve; glm auth-401-403, gemini AGY-1.0.8 → quorum never reached) + 1 falsification correction pass (P1a/P1b/P2); maintainer merge authority, cert HELD (not certified) |
| EH-15-C | 6 / `i125-eh15c` | open | Selected low-false-positive lints merged; mark complete | Shares one verifier slice with #125. **2026-07-23: implemented in the `i125-eh15c` draft PR — the crisp raw-`sqlite3.connect` guard is PROMOTED to a global `verify-*` lint; the fuzzy swallowed-capability-probe is REJECTED (semantic guessing / ubiquitous benign idioms), left as a per-deliverable fixture + convention. MERGED in PR #253 (squash `67c4d37`); EH-15-C COMPLETE.** | complete (PR #253 `67c4d37`); cert HELD |
| #218 | Wave 0 / `issue-closure-wave-0` | open | Redaction fix verified on main; close | **CLOSED (completed) in Wave 0.** Fix landed at commit `dc11fb5d` via PR #216 (`route_redaction.py` `RECORD_HIGH_ENTROPY_SUPPRESSED_FIELDS` gains `superseded_by_run_id`/`supersedes_run_ids` + fixture cases); `examples/model-routing-redaction-fixture.py` passes (suppresses both run-lineage fields, still rejects `sk-live-*`); evidence closeout comment posted. | closed |
| #217 | Wave 1 / route-reliability (Lane A) | open | Verdict-extraction fix merged; close | Registered by the [Wave-0 ledger](../v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md). Companion to #218; widen `strip_bounded_leading_preamble` caps so genuine opencode/GLM verdicts are not dropped as `malformed-output`. Paired with #198. | pending |
| #228 | Wave 1 / dispatch-controls (Lane B) | open | Treadmill-convergence guard merged; close | Registered by the Wave-0 ledger. Bound the unbounded new-blocker review treadmill so diminishing-value iterations cannot be represented as convergence. Paired with #246. Governs later certification waves. **2026-07-26 — CLOSABLE AFTER MERGE; NOT merged, NOT closed, strict-P3 NOT certified.** Lane B implemented at `codex/wave-1-dispatch-controls` head `68b41d53e8e91059868f680b0f114a7d09befd11` (lane commits `63b3ea3` → `b1aa367` → `68b41d5`, base `4e3330cc`). ADVISORY provider-limited board B.1 → D.2 → D.5, **3 of 3 rounds against a hard ceiling of 3, no Round 4**, on cumulative targets `31a5417` / `45acba3` / `39b68a0` (each lane commit merged onto post-board Lane A head `55d6cf5`). Two route-ready non-author families only (codex, glm); gemini/AGY version-gated at 1.0.8 below the 1.1.1 certifying gate under the standing maintainer no-upgrade ruling of 2026-07-17, so the ≥3-family quorum was **structurally infeasible** — board outcome **HELD**. Round arc: B.1 both seats `Request changes` (the #228 budget was not on the provider dispatch path at all — zero breaker references in the wrapper); D.2 **severity split** on an ungated `CB-GATE=not-enforced` default — codex **P1** with an executable bypass reproduced through Lane B's own `run_auto_dispatch` fixture, glm **P2** acceptable residual, **meta-orchestrator sided with codex and required the fix**; D.5 terminal codex `Approve` + glm `Concur`, **0 open findings**, with glm conceding on the record that *"my D.2 call was too lenient… P1 was the correct severity and the meta-orchestrator was right to require the fix"*. The corrected fail-closed gate then **required `--circuit-breaker-manifest` for the D.5 dispatch itself**. Basis for closability: a review dispatch (any invocation declaring `--phase` or `--append-receipt`) must now name a readable governing breaker manifest or the wrapper exits 64 `CB-GATE=no-governing-manifest` **before any local binary execution and before any provider call**; both terminal seats probed five edge cases for a bypass and found none. Local lifecycle CLOSED OUT 2026-07-26: `manifests/wave-1-dispatch-controls.yaml`; `bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml --mode provider-limited-fallback` exits 0 with `status=provider_limited_fallback_complete`; `--mode strict-p3` mechanically refuses (exit 1); D.6 gate PASSED (30 rows, 0 non-PASSED, exactly one certification line `provider-limited fallback complete (v1.8.0); strict-P3 NOT certified`); `verify-all` PASSED first run (skips: shellcheck unavailable, opt-in NeuralWatt probe). **Five residuals are conceded, not fixed, and BOTH terminal seats classed them blockers under a strict-P3 certifying gate:** no tamper-evidence over `review_rounds` (the post-board falsification pass reproduced the one-field defeat, exit 3 → exit 0), no signed/anchored time source, unsigned free-form override attribution, the manifest-integrity boundary (naming a history-less manifest still clears the gate — codex: "a recorded pre-certification blocker, not an approval of strict-P3"; glm: "a visible, attributable lie" vs silent omission), and a parent window wider than reality. The terminal verdicts are therefore **not portable to a certifying context**. Evidence: `review-board/wave-1-dispatch-controls/` (6 per-seat dispatch bundles under per-seat worktree isolation, `lifecycle-receipts.yaml`, `route-readiness.yaml`, three `*-provider-limited-record.yaml`, `D.4-fix-summary.md`, hash-bound `blockage-evidence/`, post-board falsification request/adjudication, `final-approval.md`), retro `docs/retros/wave-1-dispatch-controls-retro.md`. Merge, push, PR, tag/release and the actual closure of #228 are all **maintainer-deferred** (`merge_authority.mode: recommendation_only`). | closable after merge |
| #246 | Wave 1 / dispatch-controls (Lane B) | **open — STAYS OPEN** | Parent-owned wave still unimplemented; do NOT close on Lane B | Registered by the Wave-0 ledger. Unique `dispatch_batch_id` per concurrent wave + mechanically-truthful overlap proof (follow-up to #16/F37). Paired with #228. Governs later certification waves. **2026-07-26 — REMAINS OPEN after the Lane B board. #246 MUST NOT be closed on this lane, and no Lane B artifact carries a GitHub closing keyword bound to it (mechanically asserted by D.6 gate row 26).** What Lane B DID ship: a collision-proof per-invocation wave nonce on the auto `dispatch_batch_id`; `scripts/verify-dispatch-wave.sh` as a parent-callable primitive whose `concurrent` claim now REQUIRES `--receipts` plus a per-child `capture_id` plus receipt backing under the wave's batch id, with the parent envelope re-checked against receipt-DERIVED timestamps, and with false concurrency, zero-duration and byte-identical child windows refused (`wave-nonadvancing-clock`); cross-wave batch-id uniqueness; and `LLM_DEV_WAVE_NONCE_OVERRIDE` gated behind `--test-mode` (exit 64, no receipt, without it). **RESIDUAL — the reason it stays open:** parent-owned dispatch-wave construction remains **UNIMPLEMENTED** because the repo-boundary / per-seat-isolation constraint prevents this lane from truthfully satisfying it. Adopter-root discovery stops at each worktree's own `.git` and the wrapper realpath-confines artifact/result paths to that root, so no seat can read a sibling seat's evidence — and per-seat worktree isolation is mandatory as of the 2026-07-25 maintainer directive, which forbids the shared worktree such a design would need. **Steps i–iv of the specified mechanism stay UNIMPLEMENTED** (per-seat normalized intent digests; a parent living outside every seat root that reads them by path; one hash-bound parent ledger; a pre-flight before the first provider call); only step v — the verifier as a post-facto primitive — exists. The D.2 refinement (two-phase batch-id binding: seat digest carries NO batch id, parent allocates it, each child attests it into its receipt, with target-commit / worktree-identity / freshness bound) is a **requirement for the open implementation, not shipped behavior**. **Lane B's own board is a live instance of the gap.** All three rounds provably overlapped (B.1 4m49s, D.2 4m19s, D.5 3m36s with glm nested inside codex) but no receipt carries a `dispatch_batch_id` and no parent ledger exists, so the overlap had to be established by hand-comparing wrapper-owned timestamps — exactly the label-only method #246 exists to remove. `verify-lifecycle.sh` emitted `F37-info` for all three phases. Both D.2 seats and both D.5 seats independently confirmed the requirement is honestly carried and cannot be misread as closed. Tracked as evidence debt in `manifests/wave-1-dispatch-controls.yaml` → `re_adjudication_queue[ra-246-parent-owned-wave-open]` (priority `high`, status `pending`), with rerun trigger "steps i–iv implemented, OR a maintainer ruling that per-seat isolation is relaxed". | open (residual recorded) |
| #230 | later wave / scanner cluster | open | YAML `#`-boundary slice merged; close | Registered by the Wave-0 ledger (previously only narrative under #150). PR #229 A/C/D deferral: separate YAML/TOML/INI hash-comment boundaries from shell; `(#token` YAML-scalar regression. | pending |
| #231 | later wave / scanner cluster | open | Engine-parity slice merged; close | Registered by the Wave-0 ledger. PR #229 deferral: make code-region re-test engine-equivalent to `git grep` for GNU escapes; host-dependent regression. | pending |
| #232 | later wave / scanner cluster | open | Command-substitution boundary slice merged; close | Registered by the Wave-0 ledger. PR #229 deferral: preserve shell word content after `$(...)`/`$((...))` before `#`; `)#token` regression. | pending |

> **2026-07-23 (Wave 0 reclassification):** #126 (row above, Move-5 `i126-advr`) and #214 (Move-5
> `i214-rfc`) are re-scoped as **Wave-1 Lane C (production-path gate)** and **Wave-1 Lane D
> (evidence-location RFC)** respectively; their existing rows stand as history and the
> [Wave-0 ledger](../v2/handoffs/2026-07-23_wave-0-issue-closure-execution-ledger.md) is
> authoritative for their current placement.

The evidence cell must ultimately contain the merge SHA or decision record,
literal lifecycle status, D.6 result, and issue/PR terminal state.

## Move 0 — meta preflight (complete 2026-07-11)

`main`, `origin/main`, and the control checkout were all `35e97bb3`; v2.0.2
resolved to `14ae340f`, and both ancestry checks passed. `verify-all.sh` passed,
`cli-probe.sh` passed with all 5/5 capability probes, Claude reported
`loggedIn=true` with first-party auth, and the locked fresh-XDG live GLM probe
passed as `glm-5.2 (worker_file) + S6a sidecar`. `ontos map --sync-agents`
surfaced a pre-existing malformed-YAML warning in a historical #191 review and
activation continued as `usable_with_warnings`; task-critical documents were
read directly. Preserve the unrelated untracked `.llm-dev/config.yaml` and the
two `2026-07-11_review-pr-215-*.md` logs.

## Move 1 — `i205-sboxfs`

Fix #205 from a fresh Claude implementation-author session. Add
`sandbox-filesystem-denied`, classify the OpenCode log-path denial before
generic HTTP/output failures, and give every OpenCode dispatch wrapper-owned
XDG data/state paths whose receipt/result metadata is redacted. Require focused
fixtures, a live GLM regression, Codex + Gemini/AGY + attested-GLM review, exact
`strict_p3_review_complete`, and strict D.6 before a merge decision.

**Outcome (2026-07-12).** Merged as PR #219 `3849a742` under the
maintainer-directed advisory path (#216 precedent) — B.1 r8 genuinely
3-family certified; D.2 ran 7 rounds and r7 was mechanically valid but
non-countable (all three seats static-inspection over a claims packet);
D.5/post-board falsification/D.6 withheld; full `verify-all` green at the
merge (live NeuralWatt probe skipped, opt-in). Substrate bootstrap achieved:
GLM/Qwen seats now dispatch from fixed code on `main`. Issue #205 remains
open; the lifecycle completion is the `i205-sboxfs (completion)` row in
Move 2. Ontos archive:
`docs/logs/2026-07-12_merge-pr-219-advisory-authorization.md`.

## Move 2 — evidence restart and strict-P3 debt

Maintainer ruling 2026-07-12: Move 2 is UNBLOCKED on PR #219's merge even
though #205 stays open — its closure rides the completion row below. Its rows
run one at a time in the binding order recorded above.

| deliverable | decision-complete action |
|---|---|
| `i205-sboxfs` (completion) | Complete the merged Move-1 deliverable's withheld lifecycle: D.2 re-run with direct-run seats (bounded commit-scoped commands — no static-inspection claims-packets), D.5, post-board falsification (2.1.0 stamp already in place), strict D.6 to `strict_p3_review_complete`; then propose #205 closure. |
| `gem-retire` | Re-derive the deleted evidence from zero. Count Claude, Gemini/AGY, and GLM; Qwen is advisory. Use a separate Codex-family lifecycle operator and commit evidence promptly. |
| `i127-board` | Fold PR #216's verifier-adjacent residual into V2-I127. Replace fixed-window negation with clause-local evaluation, including em-dash and semicolon boundaries, add positive/negative fixtures, and board every falsification-loop/emitter/D.6/`route_redaction.py` surface. Clear V2-I127 debt and close #206 only on full strict-P3. |
| `i198-readj` | Start only after a real Gemini/AGY leg above succeeds. Re-adjudicate PR #200's shipped surface with fresh Claude + Gemini/AGY + GLM, preserve the historical gated record, and close #198 only on `strict_p3_review_complete`; otherwise record a specific disposition. |

### Move-2 execution ledger (2026-07-13)

- `i205-sboxfs (completion)` is terminal `maintainer_deferred`. Its single
  authorized Round-11 wave produced 2/3 countable seats, so #205 stays open
  and D.5, post-board falsification, and D.6 remain withheld.
- `gem-retire` is terminal `maintainer_deferred`. Round 1 is unchanged; its
  single authorized B.1 Round-2 wave produced 0/3 countable seats. The final
  local `verify-all.sh` run passed, but strict P3 is not certified because the
  board was mechanically incomplete.
- `i127-board` is terminal `maintainer_deferred` for this cycle by explicit
  maintainer authorization. Draft PR #221, V2-I127, #206, and the PR #216
  residual remain open; no further i127 retry or fallback is authorized.
  B.1 Round 1 produced 2/3 countable seats: a real Gemini/AGY leg and an
  attested-GLM leg both returned `Request changes`, while Codex/GPT failed on
  authenticated quota exhaustion. The two counted seats exposed and the
  lifecycle operator reproduced three material Phase-A defects: unbounded
  negation can mask a later positive claim across an unrecognized connective,
  the proposed dash view can sever `not` from its governed verb, and CLEAN
  controls can pass vacuously. Phase C did not open. Draft PR #221 preserves
  the evidence at `29132a6233b641ed97256128126ef32bfa8bacb8`; final
  `verify-all` passed. Exact status:
  `i127-board: maintainer_deferred; strict P3 not certified; evidence preserved; no further retry or fallback in this cycle; advance to i198-readj`.
- The real Gemini/AGY precondition for `i198-readj` is satisfied. Sequential
  control advances to `i198-readj` under the maintainer's explicit ruling.
- `i198-readj` reached the specific terminal disposition
  `re_adjudication_blocked`. B.1 Round 1 is preserved at `f8aded67`; terminal
  evidence head is `a8df25d27c1f42d47969beffe4000982524682ab`.
  Under the maintainer's exact ready-and-merge authorization, PR #222 merged
  via merge commit `5bdace4daf36ddb510cca20c65209dafc80f41fd`.
  The lifecycle operator independently reproduced a shipped input-provenance
  and specification-completeness gap: ordinary completed review prose
  containing the classifier's own auth vocabulary is admitted as startup
  diagnostics and drives `auth-unavailable`, despite empty stderr, ordered log
  recovery, and a completed response stream. The numbered precedence and
  matched-pattern remediation rules remain correct; the unspecified diagnostic
  input boundary still blocks #198 closure within the charter's documentation
  and fixture accuracy/completeness scope. No Round 2 or later lifecycle phase
  opened, strict P3 is not certified, and #198 remains open. Exact status:
  `i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required`.
- PR #222's merge disposition is complete and #198 was verified open. The
  maintainer's 2026-07-13 insertion advances the strict-sequential gate to
  `i198-remediation`, ahead of Move 3; `grandfather` has not started.
- The `i198-readj` required remediation scope amendment was **implemented,
  boarded, and maintainer-deferred 2026-07-13** (draft PR #223 `45b7fdde`;
  kickoff control commit `095fa50e`; route `codex/i198-remediation`). The
  input-provenance classifier fix + exact-target-SHA guard landed as scoped and
  passed focused tests + `verify-all`. The maintainer selected the held strict
  path once Codex returned; the one B.1 wave was non-certifying (GLM
  `rate-limit-429` → verifier exit 1; Codex `Request changes`; Gemini/AGY
  `Approve`). Codex and a non-counted external Claude B.3 independently found —
  and Claude reproduced — a **second, distinct product blocker on the
  multiplexed `agy_transcript_final` recovery channel** that the landed fix does
  not cover; the B.3 consolidation was F34-invalid (missing `self_review`
  declaration) and preserved as diagnostic rather than restamped. Because
  repairing only the B.3 paperwork cannot reach green while the reproduced
  product blocker stands, the maintainer deferred the slice: no retry/fallback,
  PR #223 and #198 stay open, and the remediation scope now **expands to cover
  the transcript-final recovery channel** in a future attempt. Status:
  `maintainer_deferred`. Sequential control advanced to Move 3 `grandfather`,
  routed alone at `codex/grandfather@c0726e3d` from `origin/main@5bdace4d`.
- **Cross-cutting Move-2 substrate finding (binding on what runs next).**
  Move 2 emitted zero strict-P3 certifications: `i198-readj` blocked on a real
  shipped defect, the other three (`i205-sboxfs` completion, `gem-retire`,
  `i127-board`) reached `maintainer_deferred` on seat failures, not on Claude.
  Those Move-2 failures were wave-specific: Codex/GPT and Gemini/AGY supplied
  the two completed seats on `i198-remediation` and the two countable seats on
  `grandfather`, while GLM was the recurring failed seat in both later waves.
  The binding constraint on further strict-P3 certification is substrate
  health, not sequencing order.

## Move 3 — verifier correctness

| deliverable | decision-complete action |
|---|---|
| `grandfather` | Route all three `verify-lifecycle.sh` committed-file rescans through `scan_committed_artifact`; add a separate hash-pinned closed-set registry for pre-#120 GLM `worker_file` rows. Prove registered historical bytes pass, edited/unregistered bytes fail, and post-cutoff rows fail. Full verifier board; close #149 and #153. |
| `i150-token` | Re-derive only tokenizer/fixture parts from the WIP branch. Track multiline shell and JavaScript-template state across lines; fold #207 into the same slice with an `rg`/`grep` fallback and README/ROADMAP/active-doc coverage excluding historical logs. Full verifier board; close #150 and #207. |

### Move-3 execution ledger (2026-07-14; updated 2026-07-17)

- `grandfather` is terminal `maintainer_deferred` by explicit maintainer
  authorization. Its one authorized same-target Round-3 recovery produced two
  countable seats and one failed GLM result, so the receipt-ledger transition
  checker hard-stopped on a two-row suffix. The unmerged branch and every
  captured byte remain preserved at `eccad01b`; B.3 and all implementation /
  certification phases remain withheld; #149 and #153 stay open.
- No additional grandfather retry or fallback is authorized. Strict sequential
  control advances to `i150-token`, which must run alone through its merge
  decision before Move 4 begins.
- `i150-token` kickoff control commit `c55802ab` was linted and frozen after
  three green audits, then routed alone to
  `/Users/jonathanoh/Developer/workspaces/wt-i150-token` on
  `codex/i150-token@dbdee055` from exact `origin/main@5bdace4d`. Fresh
  Claude session `4e751947-34a9-4c77-9b9a-50365fb4cfc4` is preserved
  `blocked`: both Opus and the same-session Fable switch hit the account-wide
  weekly limit before Ontos/Phase 0 or any edit. The clean kickoff-only
  worktree remains resumable. No provider substitution, usage-credit
  activation, implementation, board, fallback, push, PR, merge, closure, tag,
  release, or Move-4 advancement is authorized. Sequential control remains at
  i150-token pending a maintainer decision or the recorded reset.
- **2026-07-16→17 (resumption, D.5-round-4 halt, then maintainer merge
  override).** After the recorded reset, the `i150-token` slice resumed on a
  fresh route and ran the full Phase-A/B/C/D lifecycle. It reached a **terminal
  halt at D.5 round 4**: B.1 r4 incomplete (2/3 countable — Codex `Reject` on
  two reproduced criticals, Gemini/AGY `Approve`, attested GLM
  `malformed-output`), D.2 0/3 countable, and the D.5 verifier board infeasible
  and **not dispatched** at the absolute round-4 ceiling; strict P3 held / not
  certified. An **advisory** post-D.5 falsification review reproduced one
  PR-introduced SQL regression (B1) plus its same-root B2; both were corrected
  at the branch head and a re-review **CLEARED** with no live in-scope
  reproduced blocker (advisory — certifies nothing). On **2026-07-17 the
  maintainer merged PR #229 via an explicit merge override** (squash
  `12b89388b64d3e4e691e3c8aaf394b64b8f2f1df`) after the governed fixtures
  passed (49/49 E2E + 2 post-D.5, 49/49 pins + 2 post-D.5, `verify-grep-gates`
  8/8). This is a merge authorization only — **not** a board result or
  strict-P3 certification; the incomplete B.1/D.2 route/quorum record is
  unchanged and unupgraded, and no target, board, receipt, or authorization was
  fabricated. #150/#207 remain OPEN; A/C/D scope deferred to #231/#232/#230.
  Sequential control did **not** advance into an implementation move: **Move 5
  (design/governance freeze) was subsequently closed by maintainer
  disposition** (see the Move-5 disposition note below), and no Move-6
  (`i94-route`) work is authorized or started. Evidence:
  [`docs/trackers/i150-token.md`](i150-token.md);
  [`docs/logs/2026-07-17_land-pr-229-maintainer-merge-override.md`](../logs/2026-07-17_land-pr-229-maintainer-merge-override.md);
  [`docs/logs/2026-07-17_address-pr-229-claude-sql-falsification.md`](../logs/2026-07-17_address-pr-229-claude-sql-falsification.md).

## Move 4 — isolated salvage

`wip/preserve-v2i95-v2i125-move6` at `414d85dc` is a parts bin only; every
slice is re-derived on fresh `origin/main` and never merges that branch.

| deliverable | decision-complete action |
|---|---|
| `i121-perms` | Salvage the permission template and add idempotent `scripts/llm-dev init-permissions`; merge only framework command allow-rules, preserve user rules, and exclude release/destructive commands. Light lifecycle. |
| `i122-timeout` | Salvage `process_timeout.py`; add wrapper-owned `--timeout` process-group TERM→KILL handling and portable fixtures. Do not reopen shipped RP-3 timeout state semantics. Board C. |
| `i95-artifacts` | File the missing issue; salvage six artifact templates, index, and verifier. Require `lifecycle_effect: none`; do not alter templates 00–24 or receipt semantics. Docs/template board. |
| #125 scope ruling | The SC-4 vacuity fixture proves one application, not full discharge. Narrow #125 to the mechanical raw-`sqlite3.connect` guard and general defense-in-isolation convention; implement with EH-15-C in Move 6. |

### Move-4 closeout (2026-07-18)

**Move 4 (isolated salvage) is complete.** This is a control-history closeout —
not a lifecycle board and not a certification. No closeout action changed
historical review artifacts, receipts, board results, or certification state.

- **`i121-perms` / #121** — CLOSED (completed). Merged via PR #234 (squash
  `c68bcc41f053df3352a37173bc5de1ebb9a25d88`), light-lifecycle track; no strict-P3
  certification.
- **`i122-timeout` / #122** — CLOSED (completed). Merged via PR #235 (squash
  `88cdf97f4ec399c275c79b4f291432463b590838`) under maintainer-authorized
  two-family concurrence (Codex + GLM), **NOT** strict-P3 three-family
  certification. Shipped RP-3 timeout-state semantics were not reopened; advisory
  wall-clock telemetry stays with **#123** (untouched by #122; #123 later MERGED
  via PR #243 as Move 6 slice 3 — **CLOSED/COMPLETED**).
- **`i95-artifacts` / V2-I95 / #236** — CLOSED (completed). Merged via PR #237
  (final source head `91d9b6395adff71fe1b73dfdcc27f6cee2242522`; squash
  `4371d63a660b87494739b04291bc9e69d704b036`; 2026-07-18T16:37:04Z) after a
  two-round Codex+GLM docs/template review; `lifecycle_effect: none` mechanically
  enforced; templates `00`–`24`, receipts, certification, and release authority
  unchanged; **NOT** strict-P3 certification.
- **#125 scope ruling** — RECORDED; **#125 stays OPEN**. Implementation deferred
  to Move 6 `i125-eh15c` (paired with EH-15-C), which requires its own full
  verifier board.

Move 5 remains closed **only** by its existing maintainer disposition (below); no
Move-5 deliverable is relabeled complete. **Move 6 is maintainer-authorized
(2026-07-18) and OPEN**; its first slice `i94-route` is **MERGED** (PR #239 squash
`662b7566`) and issue #94 is **CLOSED as completed** — Board-C certification HELD (0 rounds).
Closeout logs:
[`docs/logs/2026-07-18_close-move-4.md`](../logs/2026-07-18_close-move-4.md);
i94-route: [`docs/logs/2026-07-18_i94-route.md`](../logs/2026-07-18_i94-route.md),
[`docs/logs/2026-07-18_i94-route-94-closeout.md`](../logs/2026-07-18_i94-route-94-closeout.md).

## Move 5 — design and governance freeze

| deliverable | decision-complete action |
|---|---|
| `lcp-spec` | Freeze guard-registry, controller-decision, execution-ledger, certification, concurrency, and replay boundaries under #208 after non-author adversarial proposal review, including the degraded-route continuity and whole-lifecycle feasibility requirements in [v2 Addendum 3](../v2/v2-addendum-3-degraded-route-continuity-and-lifecycle-quorum-feasibility.md). No build is authorized; record implementation as maintainer-deferred. |
| `fsm-gov` | Do not revive PR #74's branch. After LCP freeze, propose a fresh-main replacement with default-deny adjacency, fail-closed bootstrap, scoped Stage-1 ask, canonical names, and real non-author review. It must define governance tiers and transition authority for retry, substitution, certification-held continuation, and halt; the FSM does not select routes or adjudicate certification. Propose PR #74 closure as superseded. |
| `i126-advr` | Freeze the forward-only author-adversarial artifact/additive D.6 prerequisite, then implement production-entrypoint, real-wiring, signature, and isolation checks without changing `strict_p3_core`. Full strict-P3; fallback forbidden. |
| #66 | Record explicit maintainer deferral; keep open, preserve the completed design and §P9, and do not invent a CI path. |
| `i214-rfc` | Proposal-review the evidence-relocation RFC only. Specify evidence refs, content-addressed manifest, resolver failures, migration, and archival interaction. Close #214 as design-complete after merge; #129 is orthogonal. |

### Move-5 disposition (2026-07-17)

**Move 5 (design and governance freeze) is closed by maintainer disposition.**
This is a maintainer sequencing decision recorded in the control history; it is
**not** completion of the Move-5 deliverables and asserts no board result or
certification. Every Move-5 item remains open on GitHub. Four deliverables did
not reach their planned terminal conditions; #66 reached its planned terminal
condition through explicit maintainer deferral:

- **#208 (`lcp-spec`)** — OPEN. LCP contract not frozen or merged; no build
  authorized. Design-first; implementation deferred.
- **PR #74 (`fsm-gov`)** — OPEN (stale draft). Not closed-as-superseded; no
  fresh-main replacement authored or merged.
- **#126 (`i126-advr`)** — OPEN. No strict-P3 slice implemented or merged.
- **#66 (decision record)** — OPEN. Explicit maintainer deferral (as planned);
  design complete; §P9 unchanged.
- **#214 (`i214-rfc`)** — OPEN. Evidence-relocation RFC not merged.

The action table above is retained as the historical Move-5 plan. This closure
does **not** authorize or begin Move 6 (`i94-route` or any other Move-6
deliverable); those rows remain `pending`. **(Update 2026-07-18: Move 6 was
subsequently maintainer-authorized as a SEPARATE action from this Move-5 closure,
beginning with `i94-route` — now MERGED (PR #239 squash `662b7566`) with issue #94 CLOSED
as completed and Board-C certification HELD (0 rounds); see the Move 6 section and
[`docs/logs/2026-07-18_i94-route.md`](../logs/2026-07-18_i94-route.md).)** The closure was recorded out of strict order: as of this 2026-07-17
disposition the strict-sequential ruling had Moves execute 0→6 and Move 4 had
not yet run, so this is an explicit maintainer disposition of Move 5 only — it
asserts no board result or certification and did not assert that Move 4 had
completed. **(Update: Move 4 has since completed on 2026-07-18 — see the Move-4
closeout note above and the register rows.)**

## Move 6 — remaining implementation

**Status (2026-07-23): Move 6 is COMPLETE — seven of seven slices merged; EH-12 and EH-15-C complete; every slice merged under explicit maintainer merge authority with strict-P3 certification HELD (no Move 6 slice is strict-P3 certified — quorum never reached).** This also closes the post-v2.0.2 backlog-close cycle. Cycle closeout (2026-07-23): Phase-E retrospective [`move-6-backlog-close-retrospective.md`](../../docs/v2/retros/move-6-backlog-close-retrospective.md), closure report + 11-issue audit [`2026-07-23_move-6-cycle-closure-report.md`](../../docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md), and the superseding continuation prompt [`2026-07-23_post-move-6-meta-orchestrator-prompt.md`](../../docs/v2/handoffs/2026-07-23_post-move-6-meta-orchestrator-prompt.md) (freezes the next cycle's order, authority, and three-round review ceiling; **no next-cycle build is authorized by this closeout**). The dated status entries below are the retained mid-move execution record.

**Status (2026-07-18):** Move 6 is maintainer-authorized and OPEN. Slice 1 of 7,
`i94-route`, is **MERGED and complete at the implementation-slice level** — PR #239 squash
`662b7566`, merged under explicit maintainer authority with Board-C certification **HELD**
(0 rounds consumed, no certification emitted; the strict-P3 board was not run — the Gemini/AGY
seat was infeasible on the review host). Issue
[#94](https://github.com/ohjonathan/llm-dev-framework/issues/94) is **CLOSED as completed**.
Slice 2 of 7, `eh9-eh12`, is **MERGED and complete at the implementation-slice level** —
PR #241 squash `664998a6`, merged 2026-07-19 under an **explicit maintainer squash-merge
override**; issue [#138](https://github.com/ohjonathan/llm-dev-framework/issues/138) is
**CLOSED as completed** and **EH-12 is complete**. The combined slice's controlling review
tier was a **lifecycle board** (driven by EH-12), not strict-P3 certification: the
provider-limited lifecycle verifier remained **INCOMPLETE** (exit 1, 11 issues), certification
remained **HELD**, no strict-P3 or D.5 completion was claimed, and positive reviewer artifacts
remained advisory/non-certifying; no historical evidence was upgraded or altered. **Six of
seven Move 6 slices are complete.** Slice 3, `i123-tele` (slice 3 of 7), is **MERGED** — PR #243
squash `a5bb81f8` (2026-07-20) under explicit maintainer merge authority (read-only advisory
`dispatch-telemetry` roll-up + 47-assertion fixture); a **light slice — no strict-P3 board
dispatched, 0 external review rounds, not certified, telemetry never evidence**; **#123 CLOSED/COMPLETED**
(auto-closed by the merged PR). Two maintainer-directed **local PR-review corrections** (R1, R2) were
applied — NOT external lifecycle-board rounds. Slice 4, **`i124-fb`** (V2-I124 / #124), is now
**MERGED** — PR #245 squash `6746e256` (2026-07-22; final source head `f577264e`) under an
**explicit maintainer merge-override with strict-P3 certification HELD** (not certified); the
read-only advisory `provider-fallback-state` per-seat state timeline + 74-assertion fixture shipped
after **two advisory provider-limited B.1 rounds (2 of 3 external; codex completed both, gemini/AGY
+ glm/NeuralWatt route-blocked, no strict-P3 board completed; 1 round remained at merge)** and local
corrections R1–R6; **#124 CLOSED/COMPLETED** (auto-closed by the merged PR). Slice 5,
**`i129-capture`** (V2-I129 / #129), is now **MERGED** — PR #248 squash `a67f42a` (2026-07-22;
final source head `9e710adf615264710a69689239d596bf863f1604`) under an **explicit maintainer
merge-override with strict-P3 certification HELD** (not certified). It carried opt-in,
default-off capture hygiene (deterministic head/tail truncation + gzip, finalized & hashed before the
receipt append; additive `transcript_or_log_sha256`/`capture_hygiene` receipt metadata + verifier
checks; default-off byte-for-byte compatible; every historical receipt/artifact unchanged; no
schema-version bump). As a **full receipt/verifier Board C** slice, the maintainer
**authorized external transmission and an ADVISORY, provider-limited board RAN — B.1 → fixes → D.2 →
fixes → D.5, 3 external rounds (ceiling reached, no Round 4)**. Only ONE route-ready non-author family
(gemini/AGY, advisory, AGY 1.0.8) completed; codex was route-degraded on review workloads every round
and glm/NeuralWatt was route-blocked (credentials absent), so strict-P3's ≥3-family quorum was **never
reached → certification HELD / not claimed** (the canonical verifier never emitted `strict_p3_review_complete`).
Every advisory finding, plus **two** later maintainer PR-review falsification passes (R1: 4 P1 + 3 P2 at
`9e53603`; R2: 3 residual findings at `ea1c3f3`), was fixed on the branch as **local PR-review
corrections — NOT a Round 4** (the 3-round ceiling stood); the merge is maintainer-authorized and does
not upgrade advisory evidence. **Issue #129 is CLOSED/COMPLETED** (auto-closed by the merged `Closes #129`).
Slice 6, **`i87-lean`**, is now **MERGED** (PR #250 squash `ee0aab1`, 2026-07-23; maintainer merge authority, certification HELD; ADVISORY Board-C lifecycle B.1→D.2→D.5, 3/3 rounds, quorum never reached; **#87 CLOSED/COMPLETED**). The final slice, **`i125-eh15c`**, is now **MERGED** (PR #253 squash `67c4d37`, 2026-07-23; maintainer merge authority, certification HELD; ADVISORY lifecycle B.1→D.2→D.5, 3/3 rounds, codex+glm Approve/Approve at D.5, gemini/AGY 1.0.8-gated → quorum never reached; + one PR-review P1–P5 correction pass; **#125 CLOSED/COMPLETED**). **Move 6 is now seven of seven complete — Move 6 COMPLETE — and EH-15-C is complete.**

Rows run one at a time in tracker order under the strict sequential ruling.

| deliverable | decision-complete action |
|---|---|
| `i94-route` | Carry optional `route_resolution_sha256` from intent through result and receipt, validate shape, and warn on unresolved stores per W0-L4. Do not equate legacy receipt `run_id` with v2 IDs. Board C; close #94. _(2026-07-18: MERGED — PR #239 squash `662b7566`; #94 CLOSED completed; Board-C cert HELD, 0 rounds, not certified.)_ |
| `eh9-eh12` | Add the first-party CLI→receipt→lifecycle fixture and convert Python fixture registration in `verify-all.sh` to an ordered table-driven runner, still sequential. Lifecycle board; close #138 and complete EH-12. _(2026-07-19: MERGED — PR #241 squash `664998a6`; #138 CLOSED completed; EH-12 complete; explicit maintainer squash-merge override; certification HELD, provider-limited lifecycle verification INCOMPLETE, not strict-P3.)_ |
| `i123-tele` | Add advisory `dispatch-telemetry` over existing timestamps, grouped by phase/role/family with count, median, p90, max, and separate failed/wedged counts. No evidence/trust fields. _(2026-07-20: MERGED — PR #243 squash `a5bb81f8`; #123 CLOSED completed. Light slice: no strict-P3 board dispatched, 0 external review rounds (two local PR-review corrections R1/R2, NOT lifecycle-board rounds), not certified, telemetry never evidence.)_ |
| `i124-fb` | Add the operator recipe and derive provider state per phase/round/seat. Preserve last-good as explicitly not covering HEAD; record failure/recovery transitions; forbid a slice-wide boolean. Board C. _(2026-07-22: MERGED — PR #245 squash `6746e256` (final source head `f577264e`); #124 CLOSED completed; Board-C maintainer merge-override, certification HELD (not strict-P3 certified). Read-only `scripts/llm-dev provider-fallback-state` (per-deliverable/seat, usable on the real corpus) + 74-assertion fixture; two ADVISORY provider-limited B.1 rounds (2 of 3 external; round 2 = maintainer-approved limited 2-family; codex completed both, gemini/AGY+glm route-blocked, no strict-P3 board completed; 1 round remained at merge); local PR-review / advisory-finding corrections R1–R6, NOT lifecycle-board rounds; `i129-capture` and all later slices UNSTARTED.)_ |
| `i129-capture` | Add opt-in deterministic head/tail truncation, explicit marker/byte counts, then optional gzip. Hash final committed bytes and record metadata without changing historical receipts. Full receipt/verifier board. _(2026-07-22: MERGED — PR #248 squash `a67f42a` (final source head `9e710adf615264710a69689239d596bf863f1604`); #129 CLOSED completed; Board-C maintainer merge authority, certification HELD (not strict-P3 certified). Opt-in, default-off capture hygiene + additive `transcript_or_log_sha256`/`capture_hygiene` receipt metadata + verifier gunzip-before-scan; ADVISORY provider-limited board B.1→D.2→D.5 (3 of 3 external, ceiling; only gemini/AGY completed, quorum never reached, no `strict_p3_review_complete`); two local PR-review falsification corrections R1/R2, NOT lifecycle-board rounds; `i87-lean` was next and subsequently MERGED via PR #250 on 2026-07-23 with #87 CLOSED/COMPLETED; `i125-eh15c` remains the final UNSTARTED slice.)_ |
| `i87-lean` | Implement `prompt_mode: auto\|full\|agentic-lean`; auto selects lean for Gemini/AGY static-inspection seats, allows override, and records `prompt_mode_applied`. Board C. _(2026-07-23: MERGED — PR #250 squash `ee0aab1`; #87 CLOSED/COMPLETED; maintainer merge authority, certification HELD (not strict-P3 certified). Route-derived lean prompt for Gemini/AGY static-inspection seats; ADVISORY, provider-limited Board-C lifecycle B.1→D.2→D.5 (3 of 3 external rounds, ceiling reached, no Round 4; codex advisory-only each round, glm/NeuralWatt route-blocked `auth-401-403`, gemini/AGY 1.0.8 < certifying gate 1.1.1 → strict-P3 quorum never reached, no `strict_p3_review_complete`); one local PR-review falsification correction pass (P1a/P1b/P2), NOT a lifecycle-board round; `i125-eh15c` is the final UNSTARTED slice.)_ |
| `i125-eh15c` | Salvage/harden raw-connect lint, add defense-isolation guidance/fixtures, and promote only crisp low-false-positive patterns. Full verifier board; close #125 and complete EH-15-C. _(2026-07-23: MERGED — PR #253 squash `67c4d37`; #125 CLOSED/COMPLETED; maintainer merge authority, certification HELD (not strict-P3 certified). Deterministic AST raw-`sqlite3.connect` guard (`scripts/_lib/raw_sqlite_scan.py` + `scripts/verify-defense-in-isolation.sh`, registered in `verify-all.sh`) over `*.py` + shell-embedded Python, exact-path count-bound fail-closed allowlist (`manifest/raw-sqlite-connect-allowlist.tsv`); defense-in-isolation convention + non-vacuous fixture; one new EH-15-B corpus guard class. EH-15-C: raw-connect guard PROMOTED, swallowed-capability-probe REJECTED. ADVISORY board ran B.1→D.2→D.5 (3 rounds, ceiling; codex arc RequestChanges→RequestChanges→Approve, glm no-verdict→Approve→Approve, gemini/AGY 1.0.8-gated → strict-P3 quorum never reached, certification HELD); all findings fixed + D.5-verified; + one maintainer PR-review P1–P5 correction pass (local, NOT a lifecycle round). **Move 6 COMPLETE (seven of seven); EH-15-C complete.**)_ |

## Close/downscope decisions

The backlog disposition register is the sole close/downscope queue. Its rows
encode the authorized decision for every item; no opportunistic closure or
scope substitution is permitted.

## Dependency graph

```mermaid
flowchart LR
    M0["Move 0 — preflight"] --> M1["Move 1 — #205"]
    M1 --> M2["Move 2 — retirement + I127 + #198"]
    M2 --> M3["Move 3 — grandfathering + tokenizer"]
    M3 --> M4["Move 4 — salvage"]
    M4 --> M5["Move 5 — design/governance"]
    M5 --> M6["Move 6 — remaining implementation"]
    LCP["#208 LCP freeze"] --> FSM["fresh-main FSM governance proposal"]
```

The Move edges and the per-slice order are hard gates. No slice or board may
overlap another during this cycle.

## Risks

1. **Substrate health is the recurring single point of failure** — three
   independent seat-substrates failed on the same day. Move 0 reconfirmed the
   current substrate; no later move may bypass a newly red preflight.
2. **`wip/preserve-v2i95-v2i125-move6` rot** — already >31 commits behind at
   capture and unrebased. Every week it ages, the Move-4 salvage cost rises;
   if untouched by v2.1.0 planning, re-derive from specs instead of the branch.
3. **Un-landed finished work** (formerly the #201 branch — since merged
   as #216 — and the retirement board, since lost) is
   invisible to GitHub (no PR / untracked files) — a laptop loss loses it.
   Move 2 exists to convert the restarted evidence into pushed, reviewed state
   promptly.
4. **Board debt on merged tooling** (V2-I127) weakens the "everything on main
   is board-certified or explicitly excepted" story; clear it before v2.1.0.
