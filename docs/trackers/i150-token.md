# Tracker — i150-token (issues #150 + #207)

Slice charter: `docs/v2/handoffs/2026-07-14_i150-token-kickoff.md` (frozen
Meta input). Mode label: **framework lifecycle**. Implementation-orchestrator
family: **claude** (this dedicated fresh session; preserved session
`4e751947-34a9-4c77-9b9a-50365fb4cfc4`, resumed 2026-07-16 after the
maintainer confirmed the account usage reset had occurred and explicitly
instructed this preserved session to continue).

## Route and base record

| Fact | Value |
|---|---|
| Dedicated worktree | `/Users/jonathanoh/Developer/workspaces/wt-i150-token` |
| Branch | `codex/i150-token` |
| Original routed base | `origin/main@5bdace4daf36ddb510cca20c65209dafc80f41fd` (kickoff-only route commit `dbdee055`) |
| Re-anchor (maintainer-directed, 2026-07-16) | branch reset to `origin/main@8e3b9e645a54039b1c4003f7b2925641d3ca8f0a` after first-hand verification: kickoff blob `01ac73ae` byte-identical in origin/main; all 4 governed implementation blobs and all 4 read-only verifier/registration blobs byte-identical between the two bases; PRs #225/#226 advanced control/design docs only |
| **Effective changed-path base** | `8e3b9e645a54039b1c4003f7b2925641d3ca8f0a` |
| Counted board roster | codex (OpenAI Codex CLI), gemini (AGY), glm (attested OpenCode/NeuralWatt, literal `glm-5.2`, profile `neuralwatt-opencode-glm-5-2-v1`) |
| Author family (never counted) | claude |

## Review-seat preview (Template 00, recorded before Phase A)

`scripts/llm-dev review-seats manifests/i150-token.yaml` (direct-run,
2026-07-16):

| phase | required seats | assigned |
|---|---|---|
| B.1 | peer + alignment + adversarial | codex:peer, gemini:alignment, glm:adversarial |
| B.3 | meta-consolidator | claude:meta-consolidator (self_review declared; non-counted) |
| D.2 | peer + alignment + adversarial | codex:adversarial, gemini:peer, glm:alignment |
| D.3 | meta-consolidator | claude:meta-consolidator (self_review declared; non-counted) |
| D.5 | ≥3 verifier families | codex:verifier, gemini:verifier (evidence_cap static-inspection → advisory-only at the D.6 participation count), glm:verifier |

user_facing: false → no Product seat. Total reviewer/verifier worker
sessions: 11. The D.5 gemini seat still produces a required strict-P3
receipt; D.6 verifier participation is carried by the codex and glm
direct-run verifiers (Template 15 evidence rule).

## Phase rows

| phase | owner | status | artifact | evidence | timestamp |
|---|---|---|---|---|---|
| 0 | orchestrator | complete | `manifests/i150-token.yaml` + this tracker | direct-run: `verify-schema.sh --manifest` OK; `llm-dev verify` 4/4; `verify-grep-gates.sh --manifest` OK (4 gates); `grep-forbidden-symbols.sh --manifest` OK; `llm-dev review-seats` table above; branch re-anchor ancestry check `git merge-base --is-ancestor origin/main HEAD` pass | 2026-07-16 |
| A | spec-author:claude | complete (v1.2 replacement; v1.0 board-falsified by round 1, v1.1 `2d4675be` pre-dispatch-falsified by the maintainer's consolidated audit with NO round-2 seat run — both preserved immutably) | `docs/specs/i150-token-spec.md` v1.2 | direct-run: v1.0 witnesses W1–W4 stand (reproduced first-hand and independently by the round-1 codex seat); every v1.2 repro shape host-parser verified (node --check ×4, bash -n ×8, python compile ×2); recalculated matrix 30 e2e / 32 pins / 12 self-tests / 5 mutations; spec pattern-family scan clean; shipped issue-187 fixture rc=0 post-authoring; ac-impl-detail scans §2.1 (nonzero) clean; watch-item grep count ≥1; kickoff moved to manifest forbidden_paths; frozen round-2 target = the commit carrying this row (SHA in the regenerated B.1.r2 intent and B.1 r2 row) | 2026-07-16 |
| B.1 | orchestrator (dispatcher) | **halted (round 1 incomplete, 2/3 countable)** | `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`; verdict copies `…-B.1-codex-peer.r1.md` (Request changes, watch-item BREACHED, 2 blockers + 1 major) and `…-B.1-gemini-alignment.r1.md` (Approve, CLEAN); full wave evidence under `review-board/i150-token/` | direct-run: preflights green (cli-probe 5/5; codex logged in; NeuralWatt vars present; GLM mutex free; GLM id+prompt secret-scan clean); frozen target `9195a1bd` in intent; glm seat failed `malformed-output` (zero-byte stdout after its two permitted reads; no receipt; no S6a); `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches` (captured at `review-board/i150-token/B.1-r1-require-complete.txt`) | 2026-07-16 |
| B.3 | meta-consolidator:claude (self_review) | not authored (consolidation halt: missing family verdict) | failed-gate adjudication stands in as the round record | see B.1 row | 2026-07-16 |
| C | implementation-author:claude | pending | 4 governed paths | — | — |
| D.2 | orchestrator (dispatcher) | pending | `docs/reviews/i150-token-D.2-*.md` | — | — |
| D.3 | meta-consolidator:claude (self_review) | pending | `docs/reviews/i150-token-D.3-canonical-verdict.md` | — | — |
| D.4 | fix-author:claude | pending (conditional) | `docs/reviews/i150-token-D.4-fix-summary.md` | — | — |
| D.5 | orchestrator (dispatcher) | pending | `docs/reviews/i150-token-D.5-*-verifier.md` | — | — |
| post-board falsification | orchestrator | pending | `review-board/i150-token/post-board-falsification-*.md` | — | — |
| D.6 | final-approval (mechanical) | pending | `docs/reviews/i150-token-final-approval.md` | — | — |
| E | orchestrator | pending | retro + log + Ontos archive + draft PR | — | — |

## Working notes (append-only)

- 2026-07-16 (Phase 0): Branch reconciled from the blocked 2026-07-14 route
  to current `origin/main@8e3b9e64` (see Route and base record). The frozen
  kickoff was not modified; its historical route language (base `5bdace4d`)
  stays as written, and every new lifecycle record uses the effective
  changed-path base `8e3b9e64`. Local Ontos infrastructure (`.ontos.toml`,
  `AGENTS.md`, `Ontos_Context_Map.md`) is session-local, covered by the
  shared checkout's `info/exclude`, and never staged.
- Substrate risk carried from the Move-2/Move-3 ledgers: codex quota was
  recorded exhausted until ~2026-07-19 on 2026-07-13, but codex completed a
  countable grandfather seat on 2026-07-14; the mandatory B.1 read-only
  readiness preflights decide, and a failed preflight is a stop (kickoff §6),
  not a dispatch.
- 2026-07-16 (B.1 halt): all preflights passed and the one authorized fresh
  coordinated three-family wave dispatched concurrently against frozen
  target `9195a1bd`. codex completed (Request changes; independently
  reproduced all four witnesses; two dangerous-direction contract blockers —
  the nested-template residual vs the watch item, and phantom quote-state
  seeding via single-quote semantics divergence with the frozen helper —
  plus the live `manifests/` inventory omission). gemini/AGY completed
  (Approve, CLEAN). The attested GLM seat ran 9.5 min, performed its two
  permitted reads, then ended with ZERO stdout bytes → wrapper class
  `malformed-output`, no artifact/receipt/S6a; route mechanics (mutex,
  fresh-XDG, literal model, capture, redaction) all healthy. Wave therefore
  mechanically incomplete (2/3): kickoff §5/§6 forbid same-round retry,
  self-authorized round 2, substitution, and fallback → slice halted for a
  maintainer ruling with all evidence preserved and committed. Exact status:
  `verify-family-dispatch: FAILED — 1 violation(s) across 3 dispatches`;
  `i150-token: halted; strict P3 not certified; #150 and #207 remain open;
  maintainer decision required`. Note for the future authorized round: the
  two codex blockers require a Phase-A spec revision (and a re-frozen
  target) regardless of the GLM seat outcome.
- 2026-07-16 (halt closeout, per the maintainer's interrupt instruction):
  final full `bash scripts/verify-all.sh` on the halted branch **PASSED**
  (exit 0; sole skip is the opt-in NeuralWatt live probe, a normal opt-in
  skip). Per explicit maintainer instruction the branch is **not pushed and
  no PR is opened** after the failed B.1 wave; the clean local branch is
  preserved as the evidence carrier, and the slice stops here awaiting
  maintainer authority.
- 2026-07-16 (new maintainer authority — continuous through D.5): the
  maintainer directed this preserved session to continue from clean HEAD
  `349e8fbd`: revise the Phase-A spec to v1.1 for all three preserved codex
  findings; incorporate the maintainer's independent pre-board audit
  (count/seed region split; sticky `ambiguous_open` counting state for
  unsupported JS interpolation AND embedded shell substitution inside open
  dq/backtick regions; shell single-quote alignment constrained to
  BASH_LIKE with the codex repro tracing states F,F,T,T; proven close-tail
  handling generalized to Python triple strings; A2/A4/A8 clarified as
  next-line-after-closer with same-closing-line matches documented as
  conservative overcount; both `manifest` and `manifests` swept with a
  dedicated stale-manifests self-test; ambiguity-poisoning and
  quote-alignment mutations; all dependent counts RECALCULATED rather than
  held — 21 end-to-end / 21 pins / 11 self-tests / 4 mutations); commit and
  freeze a new target; run one fresh whole B.1 round 2 on unchanged routes
  (codex peer, gemini/AGY alignment, attested literal glm-5.2 adversarial);
  and only if B.1 round 2 is complete and B.3 permits, continue C → D.2 →
  D.3 → in-scope D.4 with fresh affected review → one fresh D.5 wave, then
  STOP at D.5 (pass or fail) with evidence and tracker committed. Prior
  attempts stay immutable; new attempts are new immutable rows. Hard-halt
  conditions: incomplete/non-countable board, remaining B.1 blocker,
  route-integrity failure, scope escape, unresolved test failure, governed
  drift. Explicitly HELD: post-board falsification, D.6, Phase E, git push,
  PR, merge, issue closure, tag, release, Move 4+, and ALL GitHub contact.
  #150/#207 stay open; strict P3 is NOT claimable (D.6 + falsification
  held).
- 2026-07-16 (pre-dispatch falsification of v1.1 and consolidated
  replacement audit): before any round-2 seat ran, the maintainer's
  read-only audits falsified the v1.1 target `2d4675be` (A18's
  three-backtick line 1 left a flat non-sticky scanner open, so A18 and
  the ambiguity mutation were vacuous; incoming-state recording protected
  only LATER lines, leaving a trigger's own physical line strippable; the
  R5 parameter-expansion residual knowingly retained a dangerous
  direction contrary to the watch item), then delivered the consolidated
  18-item replacement audit at `/tmp/i150-phasea-replacement-audit.md`
  (read in full; every item incorporated). `2d4675be` and the draft
  round-2 intent/prompts written against it are preserved immutably as
  pre-dispatch history; spec v1.2 is the replacement contract with
  honestly recalculated counts (30 e2e / 32 pins / 12 self-tests / 5
  mutations — not a mechanical hold of prior numbers), trigger-line
  force-count semantics, ANSI-C modeling, heredoc queue/exactness/sticky
  fallback, unavailable-state force-count, a count/seed proof on a
  carried delimiter, one-sided-divergence and count-as-seed mutations,
  `manifest`+`manifests`+active-v2-specs inventory, portable PASS+SKIP
  self-test cardinality, a mechanically forbidden kickoff, and
  exact-count family guards. All round-2 intents/prompts are regenerated
  against the v1.2 replacement target only.
