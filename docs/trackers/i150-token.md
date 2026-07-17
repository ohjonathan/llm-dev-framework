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
| A | spec-author:claude | complete (v1.5 replacement; v1.0 board-falsified by round 1; v1.1 `2d4675be`, v1.2 `a0f2e2c1`, v1.3 `9b68dba4`, and v1.4 `d6c8558c` each pre-dispatch-falsified with NO round-2 seat run — all preserved immutably) | `docs/specs/i150-token-spec.md` v1.5 | direct-run: v1.0 witnesses W1–W4 stand (reproduced first-hand and independently by the round-1 codex seat); every repro shape host-parser verified; the corrected A24, new A31 (escaped-triple parity), and new A32 (heredoc queue) additionally reproduced at the SHIPPED entry point (parser rc=0, code-only rc=1, legacy control shows each hit) before freezing; recalculated matrix 33 e2e / 33 pins / 12 self-tests / 5 mutations (A33/P33 opener-line triple parity added at v1.4; its shipped rc=1 reproduced before freezing); per-label exact-once guards (A33 label bound); row-level §11 enumeration; spec pattern-family scan clean; shipped issue-187 fixture rc=0 post-authoring; ac-impl-detail scans §2.1 (nonzero) clean; watch-item grep ≥1; kickoff in manifest forbidden_paths; stale v1.1-era prep files removed from the tree (history preserves them); frozen round-2 target = the commit carrying this row; board prep follows AS A SUBSEQUENT STEP in a distinct B.1 r2 row | 2026-07-16 |
| B.1 | orchestrator (dispatcher) | **halted (round 1 incomplete, 2/3 countable)** | `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`; verdict copies `…-B.1-codex-peer.r1.md` (Request changes, watch-item BREACHED, 2 blockers + 1 major) and `…-B.1-gemini-alignment.r1.md` (Approve, CLEAN); full wave evidence under `review-board/i150-token/` | direct-run: preflights green (cli-probe 5/5; codex logged in; NeuralWatt vars present; GLM mutex free; GLM id+prompt secret-scan clean); frozen target `9195a1bd` in intent; glm seat failed `malformed-output` (zero-byte stdout after its two permitted reads; no receipt; no S6a); `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches` (captured at `review-board/i150-token/B.1-r1-require-complete.txt`) | 2026-07-16 |
| B.3 | meta-consolidator:claude (self_review) | not authored (consolidation halt: missing family verdict) | failed-gate adjudication stands in as the round record | see B.1 row | 2026-07-16 |
| B.1 r2 (prep) | orchestrator (dispatcher) | **HALTED — round 2 INCOMPLETE, 0/3 countable (orchestrator process-lifetime kill). All audits had CLEARED and every required preflight was green; the one authorized wave WAS dispatched concurrently (round 2, same frozen target), then the hosting tool killed all three background wrapper tasks at the dispatching turn's exit before any seat completed. No result file, no round-2 receipt, no verdict, no S6a. Same-round retry forbidden; B.3/C/D.2/D.3/D.4/D.5 closed for this attempt; maintainer authority required for any future new round. Adjudication: docs/reviews/i150-token-B.1-r2-orchestrator-kill-adjudication.md** | fresh whole packet bound ONLY to the v1.5 replacement target `6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`: `review-board/i150-token/B.1.r2-dispatch-intent.yaml` (route/trust/model fields unchanged) + corrected `review-board/i150-token/prompts/B.1-codex-peer.r2.prompt.md`, `…/B.1-gemini-alignment.r2.prompt.md` (self-contained commit-bound static packet), `…/B.1-glm-adversarial.r2.prompt.md` | direct-run, exact chronology: the FIRST prompt correction removed the authored gemini summary in favor of a target-bound `git show` read plan — the second independent audit found that plan INFEASIBLE under the frozen gemini capability row (`shell:false`, `git:false`, static-inspection only; the AGY wrapper transmits only the canonical prompt bytes), so its "ALL corrected / full canonical scaffold" claim was PREMATURE. The SECOND correction (this commit) replaces the read plan with a self-contained static packet embedding the COMPLETE EXACT bytes of the spec, kickoff, and manifest at the target between delimited markers carrying per-path blob ids — mechanically re-proven byte-identical to `git show` (sha256) with marker blob ids matching the target — and no shell/git/tool requirement remains; the invalid halted-status alternative was removed (F35 requires a completed status; an unreadable packet yields a completed artifact with a bare `Request changes`/`Reject` and the stated limitation); the GLM watch-item instruction no longer states the invariant (the reviewer must locate, quote, and adjudicate the manifest's `watch_item` value itself) and the GLM issues scaffold carries the canonical `### Blocking (Critical)` seven-column table plus `### Should-fix (Major)` / `### Minor`. SCAN TRUTH (current packet, per the kickoff's scan scope): the REQUIRED production scans — the exact GLM board/dispatch id and the full final GLM prompt bytes — are CLEAN (and must be rerun immediately before actual transmission); OPTIONAL supplemental scans were also run: codex prompt CLEAN; the full gemini prompt returned ONE high-entropy finding localized entirely to the byte-exact frozen embedded input bytes (spec §11 anchor identifiers; the kickoff's own worktree-path and base-SHA assignment lines; a long manifest assertion name) — adjudicated a benign false-positive and NON-GATING under the frozen kickoff scope (lines 434-454 scope the outbound-prompt scan to GLM; lines 411-419 add no all-family requirement); the scanner is UNCHANGED, no allowance/suppression was added, and the embedded bytes remain exact. `git diff --check` is CLEAN after removing one trailing blank line at gemini-prompt EOF (outside the embedded bytes; extraction equality re-proven afterward). Dispatch remains gated on the standing audit protocol. | 2026-07-16 |
| B.1 r3 | orchestrator (dispatcher) | **TERMINAL HARD HALT — round 3 incomplete, 2/3 countable; absolute review-round ceiling reached** | `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`; Codex/Gemini verdicts and immutable wave evidence under `review-board/i150-token/` | batch `i150-token-B.1-round-3-20260717T025145Z`; all attempts launched within one second under a persistent foreground supervisor. Codex completed/direct-run and **Reject** with reproduced critical B-C1/watch-item BREACHED; Gemini/AGY completed/static and **Approve**, CLEAN; GLM failed `malformed-output` after one `glm-5.2` attempt (zero-byte stdout; no artifact/receipt/S6a). Exactly 2 r3 receipts. `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches`; no retry/substitution/fallback/round 4. | 2026-07-17 |
| B.3 r3 | meta-consolidator:claude (self_review) | not authored (terminal failed-gate adjudication only; not a canonical B.3 verdict) | `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md` | incomplete board plus live blocker; no implementation authority | 2026-07-17 |
| C | implementation-author:claude | **not reached — closed by B.1 r3 terminal halt** | 4 governed paths remain byte-identical to the effective base | round ceiling reached; Codex B-C1 requires a new Phase-A contract | 2026-07-17 |
| D.2 | orchestrator (dispatcher) | **not reached — closed by B.1 r3 terminal halt** | none | Phase C never opened | 2026-07-17 |
| D.3 | meta-consolidator:claude (self_review) | **not reached — closed by B.1 r3 terminal halt** | none | D.2 never opened | 2026-07-17 |
| D.4 | fix-author:claude | **not reached — closed by B.1 r3 terminal halt** | none | no implementation or certifying board | 2026-07-17 |
| D.5 | orchestrator (dispatcher) | **not reached — terminal stop occurred at B.1 r3** | none | absolute round ceiling; no certifying wave dispatched | 2026-07-17 |
| post-board falsification | orchestrator | held / not run | none | maintainer-held; no completed board | 2026-07-17 |
| D.6 | final-approval (mechanical) | held / not run | none | maintainer-held; strict P3 not certified | 2026-07-17 |
| E | orchestrator | held / not run | no retro or Ontos session-end | maintainer-held; no push/PR/GitHub action | 2026-07-17 |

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
  exact-count family guards. [Corrected 2026-07-16, v1.4 blocker 2: v1.2
  INTENDED round-2 regeneration but its tree still carried the stale
  v1.1-bound intent plus the v1.1-bound codex and gemini prompts and
  lacked the GLM prompt entirely; this was found before any dispatch and
  the stale files were removed by v1.3. Git history preserves the
  original false present-tense claim at `a0f2e2c1`.]
- 2026-07-16 (pre-dispatch falsification of v1.2 → v1.3 replacement): four
  independent read-only audits falsified `a0f2e2c1` before any round-2
  seat ran. Reproduced blockers, all corrected in v1.3: (1) A24 was
  VACUOUS — its flat-toggle state was open at the slash-comment hit, so
  the shipped entry point already returned rc=0 and the M-C kill claim
  was false; replaced with a Node-valid inner-template-open one-liner
  whose shipped rc=1 was reproduced before freezing, with P22/M-C
  re-bound. (2) Triple-close parity (P24) had no E2E witness — new A31
  (escaped triple delimiter; shipped rc=1 reproduced). (3) The heredoc
  queue (P26) had no E2E witness — new A32 (`cat <<A <<B`; shipped rc=1
  reproduced). (4) Counts recalculated everywhere: 32/32/12/5. (5) Guards
  rebuilt to bind EACH label exactly once (duplicate-label satisfaction
  eliminated). (6) §6.3 restored to a self-contained S1–S12 table with
  the active-v2 exclusions named in S5. (7) M-C retargeted to the shared
  sticky-trigger predicate (consulted by both quote scanners AND the
  heredoc fallback); M-D re-anchored to the scan-helper comment-stripper
  single-quote branch (the public wrapper is projection-only); P21
  reworded as A30's direct pin. (8) Truthfulness: the stale v1.1-era
  round-2 intent + codex/gemini prompts still live in `a0f2e2c1`'s tree
  are REMOVED in the v1.3 commit (immutable in history); board prep is
  now explicitly a SUBSEQUENT step bound to the v1.3 SHA with its own
  distinct tracker row. (9–13) Revision chain recorded; full validation
  battery re-run; §11 expanded to row-level (every A/P/S/M value and
  every inventory row has its own anchor); diagrams label every host
  dependency (bash, python3, authoring-time node, git/git-grep,
  filesystem, grep, optional rg, sha256) and show the mutation flow.
- 2026-07-16 (pre-dispatch falsification of v1.3 → v1.4 replacement):
  three independent read-only audits falsified `9b68dba4` before any
  round-2 seat ran, with exactly two reproduced blockers (everything else
  was clear): (1) DANGEROUS opener-line triple-parity gap — v1.3 made
  only the carried-line scanner parity-aware while code-context seeding
  still called the parity-blind opener helper, so a valid opener line
  holding an escaped triple delimiter ended CLOSED and the next genuine
  body line was dropped (reproduced: py-compile rc=0, shipped code-only
  rc=1, legacy control shows the hit). v1.4 unifies the odd/even
  consecutive-backslash rule across BOTH triple scanners, adds E2E A33
  (the exact three-line shape) and pin P33, re-counts to 33/33/12/5, and
  binds A33's exact label into the parity guard. (2) The tracker/log
  v1.2-era notes still made the false present-tense regeneration claim
  that audit item 8 was meant to remove; both sentences now state
  accurately that v1.2 carried stale v1.1-bound intent/codex/gemini
  prompts and lacked the GLM prompt, found before dispatch and removed by
  v1.3 (original preserved in history). The untracked v1.3-bound round-2
  intent was removed BEFORE this commit; the fresh round-2 packet is
  generated only after the v1.4 SHA exists, in a distinct board-prep
  commit, and no seat dispatches until the independent target+packet
  audit completes.
- 2026-07-16 (pre-dispatch falsification of v1.4 → v1.5 replacement):
  three independent read-only audits falsified `d6c8558c` before any
  round-2 seat ran, on exactly two PROPAGATION defects (nothing else
  survived): the active §3/§3.1 text still named v1.3 as the pending-prep
  and review-target revision, and the §10.1 validation-flow diagram still
  carried the superseded thirty-two-case/thirty-two-pin labels. v1.5
  corrects both in place (the §3 bullet and §3.1 paragraph now bind to
  the v1.5 revision and state that no pre-v1.5 round-2 preparation
  artifact remains in the target tree; the diagram now reads 33 cases
  incl. A33 and 33 pins incl. P33), retains the 33/33/12/5 matrix
  unchanged, and removes the four uncommitted v1.4-bound prep files
  before the commit. The fresh round-2 packet is generated only after
  the v1.5 SHA exists, in a distinct board-prep commit, and no seat
  dispatches until the independent target+packet audit clears.
- 2026-07-16 (B.1 round-2 HARD HALT — orchestrator kill): with every audit
  clear and all required preflights green (feasibility, cli-probe, codex
  auth, AGY health, NeuralWatt presence, atomic mkdir lock
  acquire/release, target/spec/kickoff/manifest binding, clean tree,
  ancestry, 0/3-pending intent validation, no pre-existing r2 outputs,
  REQUIRED GLM id+prompt scans clean), the one authorized fresh whole
  coordinated round-2 wave launched all three wrappers within ~6 seconds
  (capture ids at 23:21:44/47/50 UTC; GLM inside the atomic mkdir-lock
  subshell with an EXIT trap). The dispatching turn then ended with the
  wrappers backgrounded, and the hosting tool KILLED all three background
  tasks at turn exit — an orchestrator process-lifetime failure, not a
  provider, verdict, batch-id, spec, or route event. Outcome: 0/3
  countable; `B.1.r2-dispatch-result.yaml` never written; zero round-2
  receipt rows (both round-1 rows preserved untouched); no verdict; no
  attestation. The GLM wrapper's own latch refused persistence (latched
  signal TERM; nothing classified/sanitized/persisted). Wrapper partials
  preserved exactly and committed (three complete canonical prompt
  snapshots; codex/gemini zero-byte stdout snapshots; codex 68,440-byte
  partial stderr; gemini 29,886-byte partial AGY log + 36-byte stderr;
  GLM none — pre-capture refusal). `verify-family-dispatch
  --require-complete` exit 1, `FAILED — 3 violation(s) across 3
  dispatches`, captured at `review-board/i150-token/B.1-r2-require-complete.txt`.
  The stale `/tmp/llm-dev-glm-dispatch.lock` directory (kill residue; no
  owner) was recorded, then removed as operational cleanup and confirmed
  absent — cleanup, not retry or route recovery. No same-round retry, no
  substitution, no fallback, no evidence carryover; strict P3 not
  certified; #150/#207 remain open; any future round requires fresh
  maintainer authority.
- 2026-07-17 (NEW post-halt maintainer authority — B.1 ROUND 3, ceiling):
  after the immutable round-2 orchestrator-kill hard halt, the maintainer
  explicitly authorized ONE new B.1 round 3 and continuous execution to
  D.5, with round 3 the ABSOLUTE CEILING for every B or D review. Frozen
  v1.5 target `6fa28e02` unchanged; board plan/routes unchanged (codex
  peer, gemini/AGY alignment, attested glm-5.2 adversarial); all round-1
  and round-2 evidence preserved exactly. This session prepares the fresh
  round-3 packet (r3 intent + three r3 prompts, r3-only artifact/result
  paths so nothing overwrites prior attempts) and validates it; the OUTER
  orchestrator launches the three wrappers under a persistent FOREGROUND
  supervisor so no turn boundary can kill them. Held: falsification, D.6,
  Phase E, Ontos session-end, push/PR/GitHub, substitution of any
  family/provider/model/trust tier.
- 2026-07-17 (B.1 ROUND 3 TERMINAL HARD HALT): after all packet audits,
  whole-lifecycle feasibility checks, route-specific readiness checks, and
  required secret scans cleared, the maintainer explicitly approved
  transmitting the exact packet to OpenAI Codex, Google/AGY Gemini, and
  NeuralWatt/OpenCode GLM. One persistent foreground supervisor launched
  all three immutable attempts within one second under shared batch
  `i150-token-B.1-round-3-20260717T025145Z`; no wrapper was orphaned
  and all locks were released. Codex completed/direct-run on
  `gpt-5.6-sol` and returned **Reject**: critical B-C1 proves
  shipped-compatible `count_region` text can make a closed same-line
  triple string look open, seed phantom triple state, consume the next
  genuine opener, and suppress the later genuine body hit. The orchestrator
  independently reproduced the valid four-line file, shipped emission of
  line 3, full-line CLOSED versus retained-region OPEN state, and specified
  seed trace `[False, True, False, False]`; capture:
  `review-board/i150-token/B.1-r3-blocker-reproduction.txt`.
  Gemini/AGY completed/static and returned **Approve**, CLEAN. GLM made one
  literal `glm-5.2` NeuralWatt attempt, read only the permitted
  spec/manifest, detected no 429, used no fallback, exited provider-side 0,
  but emitted ZERO stdout bytes and no verdict; the wrapper truthfully
  recorded `malformed-output`, no artifact/receipt/S6a. Exactly two r3
  receipts exist. `verify-family-dispatch --require-complete` exited 1:
  `FAILED — 1 violation(s) across 3 dispatches` (captured at
  `review-board/i150-token/B.1-r3-require-complete.txt`). Round 3 is
  the absolute ceiling: no retry, substitution, fallback, evidence upgrade,
  carryover, or round 4; B.3 was not authored; C/D.2/D.3/D.4/D.5 were not
  opened and D.5 was not reached. Exact terminal status:
  `i150-token: halted at B.1 round 3; 2/3 countable; Codex Reject with
  reproduced B-C1; GLM malformed-output; round ceiling reached; D.5 not
  reached; strict P3 not certified; #150 and #207 remain open; maintainer
  authority required.`
  Closeout validation: schema, manifest conformance 4/4, grep gates,
  forbidden-symbol scan, review-seat check, 62-path scope check, and the
  non-raw staged whitespace check all passed. Full
  `bash scripts/verify-all.sh` **PASSED**; the sole skip was the
  operator-opt-in NeuralWatt live probe. Whole-index whitespace findings
  are confined to the immutable, hash-bound Codex raw stderr capture and
  were not normalized.
- 2026-07-17 (NEW maintainer authority — ROUND 4 + critical-only blocking):
  the maintainer explicitly amended the prior round-3 ceiling and authorized
  a fresh B.1 round 4, with round 4 now the ABSOLUTE CEILING for any B or D
  review phase. Critical findings remain blocking and must be repaired before
  advancement; should-fix/major and minor findings are preserved and carried
  without stopping the lifecycle unless their executed evidence establishes
  critical impact. B-C1 is critical, so the preserved Claude author session
  must revise the Phase-A contract, freeze a new target, and then convene one
  fresh whole B.1 round-4 wave. The counted roster, roles, providers, model,
  and trust plan remain unchanged: Codex peer, Gemini/AGY alignment, and the
  same NeuralWatt/OpenCode literal `glm-5.2` adversarial route. No
  cross-round stitching; all three seats receive new immutable attempts,
  result rows, and route resolutions. If B.1 is complete and contains no
  critical blocker, continuous authority resumes through B.3, C, D.2, D.3,
  critical-only D.4 as needed, and one fresh D.5 wave, then HALT at D.5.
  Incomplete boards, route-integrity failure, scope escape, unresolved
  critical findings, or governed drift still hard-halt. Post-board
  falsification, D.6, Phase E, Ontos session-end, push/PR/GitHub, merge,
  issue closure, tag, release, and Move 4+ remain held.
