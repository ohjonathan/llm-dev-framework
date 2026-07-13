# Tracker — post-v2.0.1 open-issue sequencing roadmap

Authored: 2026-07-09 (holistic post-v2.0.0 review session).
Updated: 2026-07-10 — v2.0.2 released (PR #209; absorbs V2-I127/#198/#204);
#210→#211 and #212→#213 landed post-tag; #214 RFC filed. 2026-07-11:
**#201 CLOSED via PR #216** (`5841ea00`, D.6 `withheld`,
maintainer-authorized advisory merge — residual dispositioned in Tier 1);
the halted retirement-board evidence was lost (see Tier 0/1 rows). Execution routed via
[`docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`](../v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md).
2026-07-12: PR #219 merged as `3849a742` under the maintainer-directed
advisory path; tracker reconciliation landed at `8666971d`. The maintainer
then imposed the strict sequential-execution ruling recorded below.
Scope: the 20 open GitHub issues (#66, #87, #94, #121–#126, #129, #138,
#149, #150, #153, #198, #205–#208, #214 — #201 closed 2026-07-11 via PR
#216; #205–#207 are the 2026-07-09
review findings, #208 is the V2-LCP umbrella, #214 the evidence-relocation
RFC) plus the non-issue backlog (V2-FSM-GOV draft PR #74, V2-I95, EH-12,
EH-15-C, the V2-I127 board debt) and the in-flight uncommitted workstreams.
Companion: [`ROADMAP.md § Next`](../../ROADMAP.md); live v2 slice status stays
in [`docs/v2/trackers/implementation.md`](../v2/trackers/implementation.md).

Ordering principle: **Moves 0–6 execute strictly in order, and exactly one
slice may be active at a time for the remainder of this cycle.** No rows run in
parallel, including rows in the same move; no cross-move work, concurrent
boards, or parallel design lane is permitted. Every implementation/review
slice uses an isolated worktree under
`/Users/jonathanoh/Developer/workspaces/wt-<deliverable_id>` and completes the
full Phase 0–E artifact lifecycle. The meta-orchestrator authors and lints one
kickoff, routes one fresh implementation session, adjudicates its evidence,
and presents its merge/closure decision before authoring the next kickoff.
Shared verifiers, schemas, `scripts/llm-dev`, and `scripts/verify-all.sh`
therefore remain single-owner surfaces by construction. The meta-orchestrator
does not implement slice code in the control checkout.

## Strict sequential-execution ruling (maintainer, 2026-07-12)

This ruling supersedes every parallel-eligibility statement in this tracker,
the meta-orchestrator prompt, and earlier planning records. The remaining
cycle order is:

1. `i205-sboxfs` completion;
2. `gem-retire`;
3. `i127-board`;
4. `i198-readj`;
5. Move 3 in table order (`grandfather`, then `i150-token`);
6. Moves 4, 5, and 6 in their table order, one slice at a time; and
7. meta closeout only after the last Move-6 merge/decision.

A board may dispatch its own seats as one coordinated wave, but only one
board and one slice may be in flight. A later kickoff is forbidden until the
current slice has been adjudicated and its maintainer merge/closure decision
has been returned. Merge, issue closure, tag, and release remain separately
maintainer-deferred.

## Backlog disposition register

State vocabulary: `pending`, `in_progress`, `awaiting_merge`, `merged`,
`closed`, `maintainer_deferred`, `superseded`, `blocked`.

| Item | Move / deliverable | Starting state | Required terminal condition | Evidence / decision | State |
|---|---|---|---|---|---|
| #205 | 1 / `i205-sboxfs` | open | Merge with `strict_p3_review_complete`; close | **Merged 2026-07-12: PR #219 `3849a742`, maintainer-directed advisory merge (#216 precedent). Completion terminal 2026-07-13: Round 11 was wrapper-complete but only 2/3 countable.** Gemini's first mandatory schema check exited 1 before a sandbox-bypass rerun exited 0; its artifact omitted the failure and falsely retained `[direct-run]`. The appended Gemini receipt also fails the closed artifact-source enum. The final-round hard stop therefore applies: no D.3, no R12, no strict-P3 status, and issue remains open. | maintainer_deferred |
| #201 | historical | merged | Closed via PR #216 | PR #216 `5841ea00`; D.6 `withheld`; issue closed | closed |
| PR #216 residual | 2 / `i127-board` | D.6 withheld | Covered by strict-P3 board | Folded into V2-I127 by the post-v2.0.2 execution ruling | pending |
| PR #219 completion | 2 / `i205-sboxfs` (completion) | D.2/D.5/falsification/D.6 withheld | D.2 re-run with direct-run seats + D.5 + post-board falsification + strict D.6 → `strict_p3_review_complete`; then close #205 | **TERMINAL FOR THIS CYCLE under the final Round-11 amendment.** Frozen target `3849a742`; B.1 r8 remains certified. Round 11 ran once as one coordinated wave; wrapper status was 3 completed / 0 pending, but first-hand adjudication found only 2/3 countable. Codex and GLM count. Gemini does not: its first required schema run exited 1, a bypass rerun exited 0, and the final artifact omitted the failure while claiming `[direct-run]`; its `agy_transcript_final` receipt also fails the schema enum. No D.3/D.4/D.5/falsification/D.6, no evidence-only Round 12, and no strict-P3 status. #205 remains open and is `maintainer_deferred`. Evidence is committed on draft PR #220 (`codex/i205-sboxfs-completion`); no merge authority. | maintainer_deferred |
| Legacy Gemini retirement | 2 / `gem-retire` | evidence lost | Fresh committed B.1/D.2/D.5 evidence and D.6 | Prior uncommitted evidence is not reusable | pending |
| V2-I127 debt | 2 / `i127-board` | implementation merged | Strict-P3 board debt cleared | PR #199 `a2832fb3`; released in v2.0.2 | pending |
| #206 | 2 / `i127-board` | open | Hardening merged; close | — | pending |
| #198 | 2 / `i198-readj` | historical gate provider-limited | Strict-P3 re-adjudication; close or record specific disposition | Preserve PR #200's historical gated record | pending |
| #149 | 3 / `grandfather` | open | Full verifier board merged; close | — | pending |
| #153 | 3 / `grandfather` | open | Full verifier board merged; close | — | pending |
| #150 | 3 / `i150-token` | open | Full verifier board merged; close | — | pending |
| #207 | 3 / `i150-token` | open | Portability/surface fixture merged; close | Folded into the tokenizer slice | pending |
| #121 | 4 / `i121-perms` | open | Light lifecycle merged; close | — | pending |
| #122 | 4 / `i122-timeout` | tactical half open | Board-C slice merged; close | RP-3 state-semantics half remains shipped | pending |
| V2-I95 | 4 / `i95-artifacts` | proposal only | Issue filed; docs/template board merged; issue closed | — | pending |
| #125 | 4 ruling → 6 / `i125-eh15c` | open | Narrowed scope implemented; close | Scope is raw-connect lint plus general defense-in-isolation convention | pending |
| #208 | 5 / `lcp-spec` | open | Specification frozen/merged; implementation recorded deferred | No build authorized in this cycle | pending |
| PR #74 | 5 / `fsm-gov` | stale draft | Old PR closed superseded; fresh-main replacement proposal merged | Replacement follows frozen LCP contract | pending |
| #126 | 5 / `i126-advr` | open | Strict-P3 slice merged; close | Additive D.6 prerequisite; `strict_p3_core` unchanged | pending |
| #66 | 5 / decision record | design complete | `maintainer_deferred`; remain open; §P9 unchanged | Execution-plan authority selects deferral | pending |
| #214 | 5 / `i214-rfc` | open | RFC merged; close design-complete | #129 remains orthogonal | pending |
| #94 | 6 / `i94-route` | template half merged | Board-C carryover slice merged; close | — | pending |
| #138 | 6 / `eh9-eh12` | open | Lifecycle fixture merged; close | — | pending |
| EH-12 | 6 / `eh9-eh12` | open | Table-driven runner merged; mark complete | Shares one sequential slice with #138 | pending |
| #123 | 6 / `i123-tele` | open | Advisory telemetry merged; close | — | pending |
| #124 | 6 / `i124-fb` | state semantics shipped | Board-C residual merged; close | Operator recipe and per-phase/round/seat state remain | pending |
| #129 | 6 / `i129-capture` | open | Receipt/verifier board merged; close | Orthogonal to #214's relocation RFC | pending |
| #87 | 6 / `i87-lean` | open | Board-C prompt-mode slice merged; close | Explicit implementation target | pending |
| EH-15-C | 6 / `i125-eh15c` | open | Selected low-false-positive lints merged; mark complete | Shares one verifier slice with #125 | pending |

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
though #205 stays open — its closure rides the completion row below. The
later strict sequential ruling fixes the row order to `i205-sboxfs`
completion → `gem-retire` → `i127-board` → `i198-readj`; no later row may
start before the current row's maintainer decision.

2026-07-13 completion outcome: the one authorized D.2 Round-11 wave reached
three wrapper completions but only two countable seats. Gemini's immutable AGY
record contradicts its final `[direct-run]` artifact, and its appended receipt
uses an artifact-source value absent from the receipt schema. The maintainer's
hard stop is therefore consumed: #205 is `maintainer_deferred` and open, no
evidence-only Round 12 or downstream lifecycle phase may run, and the active
sequential row advances to `gem-retire`.

| deliverable | decision-complete action |
|---|---|
| `i205-sboxfs` (completion) | Complete the merged Move-1 deliverable's withheld lifecycle: D.2 re-run with direct-run seats (bounded commit-scoped commands — no static-inspection claims-packets), D.5, post-board falsification (2.1.0 stamp already in place), strict D.6 to `strict_p3_review_complete`; then propose #205 closure. |
| `gem-retire` | Re-derive the deleted evidence from zero. Count Claude, Gemini/AGY, and GLM; Qwen is advisory. Use a separate Codex-family lifecycle operator and commit evidence promptly. |
| `i127-board` | Fold PR #216's verifier-adjacent residual into V2-I127. Replace fixed-window negation with clause-local evaluation, including em-dash and semicolon boundaries, add positive/negative fixtures, and board every falsification-loop/emitter/D.6/`route_redaction.py` surface. Clear V2-I127 debt and close #206 only on full strict-P3. |
| `i198-readj` | Start only after a real Gemini/AGY leg above succeeds. Re-adjudicate PR #200's shipped surface with fresh Claude + Gemini/AGY + GLM, preserve the historical gated record, and close #198 only on `strict_p3_review_complete`; otherwise record a specific disposition. |

## Move 3 — verifier correctness

Strict sequence: `grandfather` first, then `i150-token`.

| deliverable | decision-complete action |
|---|---|
| `grandfather` | Route all three `verify-lifecycle.sh` committed-file rescans through `scan_committed_artifact`; add a separate hash-pinned closed-set registry for pre-#120 GLM `worker_file` rows. Prove registered historical bytes pass, edited/unregistered bytes fail, and post-cutoff rows fail. Full verifier board; close #149 and #153. |
| `i150-token` | Re-derive only tokenizer/fixture parts from the WIP branch. Track multiline shell and JavaScript-template state across lines; fold #207 into the same slice with an `rg`/`grep` fallback and README/ROADMAP/active-doc coverage excluding historical logs. Full verifier board; close #150 and #207. |

## Move 4 — isolated salvage

`wip/preserve-v2i95-v2i125-move6` at `414d85dc` is a parts bin only; every
slice is re-derived on fresh `origin/main` and never merges that branch.

| deliverable | decision-complete action |
|---|---|
| `i121-perms` | Salvage the permission template and add idempotent `scripts/llm-dev init-permissions`; merge only framework command allow-rules, preserve user rules, and exclude release/destructive commands. Light lifecycle. |
| `i122-timeout` | Salvage `process_timeout.py`; add wrapper-owned `--timeout` process-group TERM→KILL handling and portable fixtures. Do not reopen shipped RP-3 timeout state semantics. Board C. |
| `i95-artifacts` | File the missing issue; salvage six artifact templates, index, and verifier. Require `lifecycle_effect: none`; do not alter templates 00–24 or receipt semantics. Docs/template board. |
| #125 scope ruling | The SC-4 vacuity fixture proves one application, not full discharge. Narrow #125 to the mechanical raw-`sqlite3.connect` guard and general defense-in-isolation convention; implement with EH-15-C in Move 6. |

## Move 5 — design and governance freeze

| deliverable | decision-complete action |
|---|---|
| `lcp-spec` | Freeze guard-registry, controller-decision, execution-ledger, certification, concurrency, and replay boundaries under #208 after non-author adversarial proposal review. No build is authorized; record implementation as maintainer-deferred. |
| `fsm-gov` | Do not revive PR #74's branch. Propose a fresh-main replacement after LCP freeze with default-deny adjacency, fail-closed bootstrap, scoped Stage-1 ask, canonical names, and real non-author review; propose PR #74 closure as superseded. |
| `i126-advr` | Freeze the forward-only author-adversarial artifact/additive D.6 prerequisite, then implement production-entrypoint, real-wiring, signature, and isolation checks without changing `strict_p3_core`. Full strict-P3; fallback forbidden. |
| #66 | Record explicit maintainer deferral; keep open, preserve the completed design and §P9, and do not invent a CI path. |
| `i214-rfc` | Proposal-review the evidence-relocation RFC only. Specify evidence refs, content-addressed manifest, resolver failures, migration, and archival interaction. Close #214 as design-complete after merge; #129 is orthogonal. |

## Move 6 — remaining implementation

Rows run strictly in the table order below; none may overlap.

| deliverable | decision-complete action |
|---|---|
| `i94-route` | Carry optional `route_resolution_sha256` from intent through result and receipt, validate shape, and warn on unresolved stores per W0-L4. Do not equate legacy receipt `run_id` with v2 IDs. Board C; close #94. |
| `eh9-eh12` | Add the first-party CLI→receipt→lifecycle fixture and convert Python fixture registration in `verify-all.sh` to an ordered table-driven runner, still sequential. Lifecycle board; close #138 and complete EH-12. |
| `i123-tele` | Add advisory `dispatch-telemetry` over existing timestamps, grouped by phase/role/family with count, median, p90, max, and separate failed/wedged counts. No evidence/trust fields. |
| `i124-fb` | Add the operator recipe and derive provider state per phase/round/seat. Preserve last-good as explicitly not covering HEAD; record failure/recovery transitions; forbid a slice-wide boolean. Board C. |
| `i129-capture` | Add opt-in deterministic head/tail truncation, explicit marker/byte counts, then optional gzip. Hash final committed bytes and record metadata without changing historical receipts. Full receipt/verifier board. |
| `i87-lean` | Implement `prompt_mode: auto\|full\|agentic-lean`; auto selects lean for Gemini/AGY static-inspection seats, allows override, and records `prompt_mode_applied`. Board C. |
| `i125-eh15c` | Salvage/harden raw-connect lint, add defense-isolation guidance/fixtures, and promote only crisp low-false-positive patterns. Full verifier board; close #125 and complete EH-15-C. |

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

The Move edges and the per-table row order are hard ordering gates. The
2026-07-12 maintainer ruling permits no row concurrency.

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
