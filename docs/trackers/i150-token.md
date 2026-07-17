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
| A (v1.6) | spec-author:claude | **v1.6 candidate PRE-FREEZE FALSIFIED — NOT frozen and NOT committed as a review target; preserved only as a halted candidate in this halt-package commit** | `docs/specs/i150-token-spec.md` v1.6 (+ `manifests/i150-token.yaml`); halt record `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md` | direct-run: the candidate closes its IN-SCOPE criticals — B-C1 via (a2) Python-triple-aware count+seed scanning, B-C2 via (a3) count-full/seed-empty shebang handling across BASH/PY/HASH plus explicitly shebang-aware JS (YAML inert) — with matrix 38 e2e / 38 pins / 12 self-tests / 6 mutations (A34/A35 B-C1; A36 LIVE shipped Python; A37/A38 prospective Bash/JS regressions) and a §6.4 EXECUTABLE mutation contract scored on exactly two assertions per mutation — every named PRIMARY failed and every named NON-DEPENDENT CONTROL stayed green (no "all else green" rule, no predicted total failure vector; additional dependent collateral is expected, recorded verbatim in Phase-C evidence, UNSCORED and not enumerated): M-A primaries A1/A3/A5/P1 plus required overlap A37/P37, controls A7/A17/A23/A25/P23; M-B primaries A7/P2 plus required overlap A38/P38, control A1; M-C primaries A18/A21/A22/A24/A28+P13/P17/P18/P22/P27, controls A1/A7; M-D primaries A19/P19/P14, controls A1/A7/P16; M-E primaries A30/P21+A36/P36+A37/P37+A38/P38, controls A34/A35/P34/P35; M-F primaries A34/A35/P34/P35, controls A30/P21+A36/P36+A37/P37+A38/P38 (M-E/M-F disjoint only in primaries); B-M1/B-M2 carried unfixed. BUT an independent Phase-A audit reproduced TWO further CRITICAL classes OUTSIDE scope — C/C++ preprocessing header-name (`clang -fsyntax-only -std=c11` rc=0; shipped code-only rc=1 hit lost; legacy rc=0; incoming in_block trace [False, True, True]) and SQL client/dialect (`sqlite3` rc=0 printing both; shipped code-only rc=1 hit lost; legacy rc=0; incoming in_block trace [False, True]). Both are PRE-EXISTING shipped defects, not v1.6 regressions, but they falsify the absolute watch_item and the no-knowing-dangerous-residual claim; §5 Q14 is OPEN and BLOCKING and A.5 self-review is FAILED/HELD. No generic ambiguity fallback closes them without breaking preserved C/SQL multiline block behavior; fixes need excluded grammar → scope halt for maintainer authority. Gates green (schema/conformance/grep-gates/forbidden-symbols/scope/ac-impl-detail/diff-check/issue-187/YAML/pattern-clean). No implementation byte, no provider contact, and no target/freeze commit before this halt-package commit | 2026-07-17 |
| B.1 | orchestrator (dispatcher) | **halted (round 1 incomplete, 2/3 countable)** | `docs/reviews/i150-token-B.1-r1-failed-gate-adjudication.md`; verdict copies `…-B.1-codex-peer.r1.md` (Request changes, watch-item BREACHED, 2 blockers + 1 major) and `…-B.1-gemini-alignment.r1.md` (Approve, CLEAN); full wave evidence under `review-board/i150-token/` | direct-run: preflights green (cli-probe 5/5; codex logged in; NeuralWatt vars present; GLM mutex free; GLM id+prompt secret-scan clean); frozen target `9195a1bd` in intent; glm seat failed `malformed-output` (zero-byte stdout after its two permitted reads; no receipt; no S6a); `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches` (captured at `review-board/i150-token/B.1-r1-require-complete.txt`) | 2026-07-16 |
| B.1 r4 (authority/prep) | orchestrator (dispatcher) | **NOT OPENED — no packet, no attempt, no dispatch; blocked by the Phase-A scope halt** | (none — no r4 intent or prompts exist) | direct-run: round 4 is AUTHORIZED (`7557989a`, critical-only, ceiling round) but its Phase-A prerequisite is pre-freeze falsified, so no round-4 target exists to bind a packet to. Round-3 truth stands unchanged — one dispatched attempt batch, mechanically INCOMPLETE at 2/3 countable (codex/peer **Reject** on executed critical B-C1 plus two minors; gemini/AGY **Approve**; attested GLM **failed** `malformed-output`, exit 0, zero stdout, no artifact/receipt/S6a, uncountable); no complete board and no canonical verdict exist for round 3; v1.5 target `6fa28e02` FALSIFIED by the countable codex B-C1 (orchestrator-reproduced) plus the incomplete board, not by whole-board rejection. **GLM was NOT retried.** Routes/roles/providers/trust unchanged; all prior evidence immutable | 2026-07-17 |
| A (Q14-B scope authority) | maintainer → spec-author:claude | **AUTHORITY RECORDED — Q14 RESOLVED by maintainer selection of path B (expand scope). The Phase-A scope halt committed at `acad1a45` is LIFTED, narrowly: the preserved Claude author session may revise the contract for bounded C/C++ preprocessing header-name handling and bounded SQL-client directive/dialect handling. No contract revision, target freeze, packet, dispatch, provider contact, implementation byte, or review exists yet — this row records authority only** | (none — no v1.7 contract, no target, no r4 intent or prompts exist) | direct-run: the allowance is an EXPLICIT grammar/scope allowance CONFINED to the existing four governed implementation paths and their existing fixture surfaces. It does NOT authorize an AST/parser dependency, broad unrelated language grammar, raw-SQLite backlog work, new schema/runtime/provider/receipt behavior, or any new implementation path unless separately authorized. The bounded contract MUST cover both reproduced dangerous-direction classes (C/C++ preprocessing header-name; SQL client/dialect directive) AND preserve normal multiline C/SQL block-comment behavior. The round-4 authority at `7557989a` remains CONTROLLING and unamended: round 4 is the absolute B/D review ceiling, critical-only blocking, same counted roster and routes (codex peer; gemini alignment through AGY; attested NeuralWatt/OpenCode literal `glm-5.2` adversarial), no cross-round stitching. Sequence: freeze a new Phase-A target → prepare and dispatch ONE fresh whole B.1 round-4 wave (the standing instruction to retry the SAME GLM route becomes eligible ONLY in that fresh coordinated wave) → on a COMPLETE board with no critical blocker, drive continuously through B.3, C, D.2, D.3, critical-only D.4 if required, and one fresh D.5 wave, then HALT at D.5. Incomplete board, route-integrity failure, scope escape, unresolved critical, or governed drift remain HARD HALTS. This row supersedes the halt framing of the two rows above ONLY as to Q14 disposition; their recorded evidence, reproductions, and v1.6 falsification stand unchanged and immutable. NO provider contact, packet, implementation, or review occurred in this authority-recording step | 2026-07-17 |
| A (v1.7) | spec-author:claude | **AUTHORED and PREPARED FOR FREEZE — Ontos `status: ready`, `original_status: frozen-for-B.1-round-4`. NOT yet a review target: the target is the SUBSEQUENT commit that will carry v1.7's final audited bytes, and no SHA is stated, invented, or placeholdered** | `docs/specs/i150-token-spec.md` v1.7 (+ `manifests/i150-token.yaml` eq:49 x2 + 4 new exact-label guards binding all 22 new labels) | direct-run under the Q14-B authority at `9fb05e9e`: §5 **Q14 RESOLVED** (path B); the `acad1a45` scope halt is retained as truthful HISTORY only and no longer blocks. Bounded design: **(a4)** C/C++ preprocessing header-name shielding on a NEW `_CPP_LIKE` config (`.c .h .cc .cpp .hpp` ONLY; `.go/.java/.rs` stay on non-header-name `_C_LIKE`), recognizing exactly `#include`/`#include_next`/`#embed` direct operands and `__has_include`/`__has_include_next`/`__has_embed` expression operands via the `#`, `%:`, or legacy `??=` introducer; `/*` and `//` inert inside a recognized `<...>`; bytes retained in BOTH channels; ordinary scanning resumes after the closing `>`; unterminated operands fail toward counting via AMBIGUOUS_OPEN; no shielding when `in_block` is True; no AST/parser. **(a5)** SQL client-line classification on `.sql` ONLY, column-zero ONLY, and ONLY when entering with `in_block` False: SQLite dot commands, psql backslash meta-commands, and the ASCII-case-insensitive MySQL `delimiter` keyword return count_region=FULL LINE / seed_region=EMPTY / block_open=False; column-zero SQLite `#` client comments return EMPTY/EMPTY/False; ordinary `--` and `/* */` preserved. FIRST-HAND HOST EVIDENCE (Apple clang 21.0.0, sqlite3 3.51.0): a39 `#if __has_include(<stddef.h/*>)` clang -std=c11 rc=0 / shipped code-only rc=1 HIT LOST; a40 `<x//octokit>` rc=0 / shipped rc=1; a41 `%:` rc=0 / shipped rc=1; a42 `??=` rc=0 under -std=c11 (trigraphs ON by default; warns `trigraph converted`) but rc=1 under -std=gnu11 (`trigraph ignored`) — LEGACY trigraph mode, pinned exactly; a43 `#if 0` + `#include <x//octokit>` rc=0 / shipped rc=1 (the `/*` variant is host-INVALID: clang rc=1 `unterminated conditional directive`, because header-names are NOT formed in skipped groups — recorded in spec §0.1.1 and disclosed as a conservative OVERCOUNT divergence, never a suppression); a44 C PRESERVATION CONTROL clang rc=0 / shipped ALREADY PASSES rc=0 emitting only line 5; a45 `.print /*` sqlite3 rc=0 printing `/*` and `octokit` / shipped rc=1 HIT LOST; a48 `# octokit /*` sqlite3 rc=0 printing ONLY `octokit` (proving the `#` line is a comment) / shipped rc=0 emitting ONLY line 1 (counts the comment AND loses the SELECT); a49 SQL PRESERVATION CONTROL sqlite3 rc=0 / shipped ALREADY PASSES rc=0 emitting only line 4. **A46/A47 are STATIC contract shapes — psql is installed but cannot run here (no server; `FATAL: database "jonathanoh" does not exist`) and mysql is ABSENT; no psql/mysql execution is claimed** (their SHIPPED behavior IS executed: both rc=1, hit lost). Matrix recalculated to **49 E2E (A1-A49) / 49 pins (P1-P49) / 12 self-tests (S1-S12) / 8 mutations (M-A-M-H)**; A1-A38/P1-P38 and M-A-M-F preserved intact; **M-G** (disable ONLY (a4)) primaries A39-A43/P39-P43, controls A44/P44 + A45-A49/P45-P49; **M-H** (disable ONLY (a5)) primaries A45-A48/P45-P48, controls A49/P49 + A39-A44/P39-P44; primary/control oracle retained with NO global all-else-green claim and collateral recorded unscored. **B-M1/B-M2 remain CARRIED noncritical — not fixed.** A.5 self-review is an honest author-family PASS scoped by five recorded limits (Phase-C obligations unproven; B-M1/B-M2 carried; A46/A47 static; (a4) skipped-group overcount disclosed; target commit does not yet exist). Round 4 remains the ABSOLUTE B/D ceiling, critical-only blocking, routes/roles/trust unchanged, no cross-round stitching. **No product byte changed** (all 8 governed/read-only blobs byte-identical to `8e3b9e64`); no packet, dispatch, or provider contact | 2026-07-17 |
| B.1 r4 (prep) | orchestrator (dispatcher) | **PACKET FROZEN FOR DISPATCH — no provider contacted and no seat attempted yet; fresh whole round-4 wave is bound only to v1.7 target `5e95a59875f44b074d4a1abc9df6cc7030e6814e`** | `review-board/i150-token/B.1.r4-dispatch-intent.yaml`; `review-board/i150-token/prompts/B.1-codex-peer.r4.prompt.md`; `…/B.1-gemini-alignment.r4.prompt.md`; `…/B.1-glm-adversarial.r4.prompt.md` | direct-run packet audit: exactly three pending seats with unchanged families/roles/routes/trust; `fallback_models: []`; critical-only round-4 ceiling; no cross-round carryover/stitching/evidence upgrade; same-route GLM retry framed as a fresh-round attempt only. Codex is commit-scoped/direct-run; Gemini is AGY/static-only with five complete target documents embedded; GLM is EH-14 two-file/direct-run on attested NeuralWatt/OpenCode literal `glm-5.2`. All five Gemini packets extract byte-for-byte equal to `git show 5e95a598:<path>` and marker blob ids equal `git rev-parse 5e95a598:<path>` (spec, kickoff, manifest, scope-halt adjudication, tracker). Intent/Codex/GLM secret scans are CLEAN; Gemini has one high-entropy scanner finding confined entirely to byte-exact immutable embedded target text, identical in class to the prior r2/r3 static-packet condition and non-gating under the frozen kickoff's GLM-scoped production scan. YAML safe-load and `git diff --check` pass. Dispatch remains gated on immediate route/readiness preflight and one coordinated persistent wave; no result, verdict, receipt, S6a, or provider contact exists in this prep row | 2026-07-17 |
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
| B.1 r4 | orchestrator (dispatcher) | **TERMINAL HARD HALT — round 4 INCOMPLETE, 2/3 countable, AND two executed criticals; the absolute B/D review ceiling is now reached** | `docs/reviews/i150-token-B.1-r4-failed-gate-adjudication.md`; verdicts `review-board/i150-token/B.1-codex-peer.r4.md` and `…/B.1-gemini-alignment.r4.md`; immutable wave evidence under `review-board/i150-token/` | batch `i150-token-B.1-round-4-20260717T055033Z`, one coordinated wave against frozen v1.7 target `5e95a59875f44b074d4a1abc9df6cc7030e6814e`. Codex/peer completed direct-run (`gpt-5.6-sol`, 05:51:31→06:01:48Z) **Reject** on TWO independently reproduced criticals: **B4-CX-01** — all P39–P49 exact-label guard needles in the manifest contain a DUPLICATED `PASS [i150] [i150] P…` prefix while §11 labels + the unchanged `check()` helper emit `PASS [i150] P…` (65 needles compared: 54 match, exactly 11 mismatch), so the frozen acceptance gates are MECHANICALLY UNSATISFIABLE by a conforming implementation; **B4-CX-02** — M-G disables ONLY `_scan_cpp_header_name` yet names P39 (routing), P40 (negative non-recognition), and P42 (`in_block` guard) as MUST-fail primaries the mutation cannot affect, so the mutation oracle is UNSATISFIABLE (confirmed by direct import of the target tokenizer). Majors B4-MJ-01..03 and minors B4-MN-01..02 are CARRIED under critical-only authority, not fixed. Gemini/AGY completed static-inspection (05:51:01→05:51:39Z) **Approve**, CLEAN, no blocker — but no cross-seat majority or stitching can cure an incomplete board or an executed critical, and its static cap does not reach gate satisfiability. Attested GLM **failed** `malformed-output` (05:51:01→05:58:10Z, literal `glm-5.2` via NeuralWatt/OpenCode, profile `neuralwatt-opencode-glm-5-2-v1`, exit 0, ZERO-byte stdout `e3b0c442…`, no artifact, no receipt, no S6a) — uncountable; **no GLM artifact exists**. **DISCLOSED:** the FIRST Codex wrapper invocation at 05:51:00 failed copying its own prompt (`Operation not permitted`) BEFORE any capture id, prompt file, provider call, result row, or receipt existed, and was immediately relaunched under the SAME batch with the required filesystem permission while Gemini/GLM were live — classified **pre-dispatch staging, NOT a seat retry** (no provider attempt or evidence existed; exactly one Codex r4 capture `c20260717T055131Z` and one attempt exist), together with the resulting **30-second start skew** (Codex 05:51:31 vs Gemini/GLM 05:51:01; no bearing on either outcome). Exactly **six lifecycle receipts** slice-wide (r1, r3, r4 × Codex+Gemini); **only Codex+Gemini for r4**. `verify-family-dispatch --require-complete` exit 1 — `FAILED — 1 violation(s) across 3 dispatches`, 2 completed / 1 pending (captured at `review-board/i150-token/B.1-r4-require-complete.txt`, independently re-run). NO same-round retry/substitution/fallback/round 5. Target v1.7 FALSIFIED; **no product byte changed** | 2026-07-17 |
| B.3 r4 | meta-consolidator:claude (self_review) | **not authored — NO canonical B.3 verdict exists, because B.1 r4 is incomplete** | `docs/reviews/i150-token-B.1-r4-failed-gate-adjudication.md` (terminal failed-gate record ONLY; not a canonical B.3 verdict) | incomplete board (2/3 countable) plus two executed criticals; no implementation, fix, certification, merge, or issue-closure authority; strict P3 NOT certified and NOT claimed | 2026-07-17 |
| C / D.2 / D.3 / D.4 / D.5 (r4) | orchestrator / claude | **not reached — closed by the B.1 r4 terminal halt; D.5 NOT reached** | none | absolute round ceiling reached at B.1 r4; both criticals are contract-level (correcting either CHANGES the frozen contract) and no authority to revise and convene exists; the 4 governed implementation paths remain byte-identical to base `8e3b9e64` | 2026-07-17 |
| post-board falsification / D.6 / E (r4) | orchestrator | **HELD — unchanged by round 4** | none | maintainer-held; no completed board; no push/PR/GitHub contact, merge, issue closure, tag, release, or Move 4+; #150/#207 remain OPEN. **Terminal condition: HALT awaiting new maintainer authority** — any future movement requires an explicit scope/round/board-plan revision and a NEW target, not silent edits | 2026-07-17 |
| PR #229 post-D.5 advisory response | implementation-author:codex | **B1 ACCEPTED AND CORRECTED; B2 SAME-ROOT PRE-EXISTING DEFECT CORRECTED; A/C/D RECORDED OUT OF SCOPE; certification remains HELD** | `docs/reviews/i150-token-post-D.5-claude-falsification-response.md`; `scripts/_lib/strip_comments.py`; two `[post-D.5]` E2E regressions and two direct pins | Claude's advisory comment reproduced B1 as a PR regression: column-zero `#` inside an open multiline SQL string was classified as a client comment and suppressed. Carrying SQL single-quote state force-counts string-body `#` and `--` lines before client/comment classification. The frozen 49/49 target and its evidence remain immutable at `0bc87a5d`; the corrected PR head is newer and uncertified. No B/D round, substitution, fallback, or evidence upgrade; D.6 remains held; #150/#207 remain open | 2026-07-17 |
| PR #229 maintainer merge override | maintainer | **MERGED VIA MAINTAINER OVERRIDE; strict P3 HELD — NOT CERTIFIED** | PR #229 squash merge; `docs/logs/2026-07-17_land-pr-229-maintainer-merge-override.md` | Maintainer explicitly overrode the certification hold after advisory falsification cleared with no live in-scope blocker and the governed gates passed again: 49/49 E2E, 49/49 pins, both post-D.5 SQL regressions, and `verify-grep-gates` 8/8. The route/quorum record remains unchanged and unupgraded: B.1 r4 incomplete, D.2 0/3 countable, D.5 verifier board not dispatched, round 4 exhausted. This is a merge authorization, not a board result or strict-P3 certification. No new board, round 5, evidence upgrade, invented target SHA, or historical rewrite. A/C/D are deferred to separate follow-up issues and do not reopen #229 | 2026-07-17 |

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

- 2026-07-17 (Phase-A v1.6 critical-only repair — AUTHORING, uncommitted;
  prepared for freeze): under the committed round-4 critical-only authority
  (`7557989a`), this session performed the critical-only Phase-A repair. It
  edited ONLY `docs/specs/i150-token-spec.md` and
  `manifests/i150-token.yaml` (plus these append-only records); no
  implementation byte, no provider contact, no dispatch, no commit.
  - **Round-3 truth (unchanged, restated exactly).** Round 3 was ONE
    dispatched attempt batch and a mechanically **INCOMPLETE board: 2/3
    countable**. codex/peer completed → **Reject** on executed critical
    **B-C1** (plus two minor findings, B-M1/B-M2); gemini/AGY alignment
    completed → **Approve** (watch-item CLEAN); attested GLM adversarial
    **failed** — `malformed-output`, exit 0 with zero stdout bytes, no
    verdict artifact, no receipt, no S6a — and is **uncountable**. **No
    complete board and no canonical verdict exist for round 3.** The v1.5
    target `6fa28e02` is therefore FALSIFIED by the countable codex seat's
    executed B-C1 (independently reproduced first-hand by this
    orchestrator) together with the incomplete board — not by any
    whole-board rejection.
  - **B-C1 provenance** is preserved board evidence (codex r3 verdict +
    `review-board/i150-token/B.1-r3-blocker-reproduction.txt` +
    `docs/reviews/i150-token-B.1-r3-failed-gate-adjudication.md`).
    **B-C2 provenance is INTERNAL**: an independent pre-freeze audit of the
    uncommitted draft, orchestrator-reproduced first-hand. **B-C2 is not a
    board result** and no seat has seen the v1.6 contract.
  - **Corrections.** (a2) Python-triple-aware count+seed scanning: for
    `_PY_LIKE` entered from code context, triples are recognized ahead of
    ordinary quotes, comment/quote leaders are inert inside an open triple,
    only a parity-valid (odd-backslash-ignored) matching delimiter closes,
    the scan continues in code context after close, and valid triple content
    is retained in BOTH channels — so `detect_open_triple(seed_region, …)`
    is faithful. (a3) shebang correction: for a recognized `#!` directive
    reached from non-block/code context, `count_region` = the FULL original
    content, `seed_region` = `""`, `block_open` = False — directives are
    countable but never a source of triple/quote/heredoc state, generically
    across shebang-aware routes (YAML-like is inert). The helper signature
    and both text channels are unchanged; there are now **two named
    count-vs-seed divergences** (the unterminated-block tail and the shebang
    directive) and no "sole divergence" claim remains.
  - **Coverage.** A34/P34 (B-C1 four-line), A35/P35 (B-C1 same-line token loss),
    A36/P36 (B-C2 Python — LIVE shipped poisoning, trace `[F,T,F,F]`),
    A37/P37 (B-C2 Bash — shipped-fail W1 control; shipped Bash carries no
    quote state at all, so A37 is a PROSPECTIVE witness against the
    regression v1.6's new carried shell quotes would introduce without
    (a3)), and A38/P38 (B-C2 Node/JS — shipped-fail W2 control and
    prospective witness; `_JS_LIKE` now sets `shebang_aware: True`
    explicitly rather than inheriting `_C_LIKE`'s False). Totals are
    **38 E2E / 38 pins / 12 self-tests / 6 mutations** (A1–A38 / P1–P38 /
    S1–S12 / M-A–M-F). §6.4 carries an EXECUTABLE mutation contract: each
    mutation is scored on exactly two assertions — every named PRIMARY
    TARGET failed, and every named NON-DEPENDENT CONTROL stayed green. There
    is no global "all else green" rule and no predicted total failure
    vector; collateral from shared-feature mutations is expected, recorded
    verbatim in Phase-C evidence, and UNSCORED. Scored sets: **M-A** primaries
    A1/A3/A5/P1 with required overlap A37/P37 also failing, controls
    A7/A17/A23/A25/P23; **M-B** primaries A7/P2 with required overlap
    A38/P38 also failing, control A1; **M-C** primaries
    A18/A21/A22/A24/A28 + P13/P17/P18/P22/P27, controls A1/A7; **M-D**
    primaries A19/P19/P14, controls A1/A7/P16; **M-E expanded** primaries
    A30/P21 + A36/P36 + A37/P37 + A38/P38, controls A34/A35/P34/P35;
    **M-F stays narrow** (revert (a2) only) primaries A34/A35/P34/P35,
    controls A30/P21 + A36/P36 + A37/P37 + A38/P38. The M-A/M-B overlaps
    are disclosed and REQUIRED rather than denied — each removes the carried
    state those cases depend on — and no total collateral is predicted. **Only M-E and M-F carry the disjointness
    claim, and only of their primaries**: M-E attacks which text reaches
    seeding, M-F attacks how the one scan lexes Python triples.
  - **B-M1 and B-M2 are CARRIED, not fixed** — no claim otherwise is
    recorded anywhere.
  - Routes, roles, providers, and trust tiers are UNCHANGED (codex peer,
    gemini through AGY, attested NeuralWatt/OpenCode `glm-5.2` adversarial);
    all earlier evidence — rounds 1/2/3, adjudications, reproductions,
    receipts, prompts, and the falsified targets v1.1–v1.5 — remains
    immutable.
  - **B.1 round-4 packet preparation remains a SUBSEQUENT step** after the
    v1.6 target commit exists; that commit's exact SHA will be recorded in
    the later round-4 prep row (no SHA is invented or placeholdered here).
  - All existing holds remain: post-board falsification, D.6, Phase E, Ontos
    session-end, push/PR/GitHub, merge, issue closure, tag, release, and
    Move 4+. Issues #150/#207 stay open; strict P3 is not claimed.

- 2026-07-17 (PRE-FREEZE AUTHORITY/SCOPE HALT — supersedes the note above
  within this same uncommitted diff): the out-of-scope Rust/BOM expansion
  (`_RUST_LIKE`, A39/P39, the BOM predicate widening, M-G, and all Rust
  host/reference claims) has been REMOVED from the candidate; the in-scope
  matrix is restored to **38 E2E / 38 pins / 12 self-tests / 6 mutations
  (A34–A38 / P34–P38, M-A–M-F)**, with (a3) covering the existing
  shebang-aware BASH/PY/HASH routes plus explicitly shebang-aware JS. An
  independent Phase-A audit then reproduced TWO CRITICAL but OUT-OF-SCOPE
  classes at the frozen target — C/C++ preprocessing header-name
  (`#if __has_include(<stddef.h/*>)`; clang rc=0; shipped code-only rc=1
  with the hit lost; legacy rc=0; incoming in_block trace [False, True, True]; also `//`
  inside angle header names and the `%:` introducer) and SQL client/dialect
  (`.print /*` + `SELECT 'octokit';`; sqlite3 rc=0 printing both; shipped
  code-only rc=1 with the hit lost; legacy rc=0; incoming in_block trace [False, True]; psql backslash and
  MySQL DELIMITER families reinforce it). Both are
  PRE-EXISTING shipped defects rather than v1.6 regressions, but they
  falsify the absolute watch_item and the no-knowing-dangerous-residual
  claim, and no generic ambiguity fallback can close them without breaking
  preserved C/SQL multiline block behavior. Their fixes need grammar the
  kickoff excludes. Therefore **v1.6 is marked PRE-FREEZE FALSIFIED / NOT A REVIEW TARGET**,
  §5 Q14 is OPEN and BLOCKING, A.5 self-review is FAILED/HELD (both the
  "implementable without follow-up questions" and "every open question has a
  recommendation" rows are NO/HELD), and §6.4 now carries an EXECUTABLE
  mutation contract (each mutation scored on exactly two assertions — every
  named primary target failed and every named non-dependent control stayed
  green; no global "all else green" rule, no predicted total failure vector,
  and collateral from shared-feature mutations recorded in Phase-C evidence
  but unscored), the slice HALTS at Phase A, and the durable record is
  `docs/reviews/i150-token-A-r4-scope-halt-adjudication.md`. **No B.1 round-4 packet, attempt, or provider contact occurred; GLM was
  NOT retried — because no lifecycle-eligible target or packet exists to
  retry it against, not because a retry is ruled out; the maintainer's
  standing instruction to retry the same frozen GLM route stays recorded
  and is blocked only until a future B.1 round-4 wave is lifecycle-eligible;
  v1.6 is NOT frozen and NOT committed as a review target —
  it is preserved only as a halted candidate in this halt-package commit,
  and no target/freeze commit exists or may be created for it; no
  authority is inferred and no scope self-expanded.** Maintainer disposition is
  required. Two NON-EXHAUSTIVE resume paths are identified: (A) explicitly
  narrow the invariant / backlog these pre-existing defects, or (B)
  explicitly expand scope with new implementation authority for bounded
  C/C++ and SQL-client ambiguity handling. These do NOT constrain maintainer
  authority — defer, terminate, recharter, or any other disposition remain
  authorized. Default is HALT (default-deny): absent an explicit recorded
  disposition, no transition occurs, and no recommendation here binds. B-M1/B-M2 remain carried. All holds remain (post-board
  falsification, D.6, Phase E, Ontos session-end, push/PR/GitHub, merge,
  issue closure, tag, release, Move 4+); #150/#207 stay open; strict P3 is
  not claimed.

- 2026-07-17 (NEW maintainer authority — Q14 RESOLVED, PATH B: bounded scope
  expansion; supersedes the PRE-FREEZE AUTHORITY/SCOPE HALT recorded above and
  committed at `acad1a45`): the maintainer explicitly authorized **Q14-B —
  expand implementation scope for bounded C/C++ header-name and SQL-client
  handling**. Exact lifecycle truth:
  1. **Q14 is RESOLVED** by maintainer selection of path B. It is no longer an
     open blocking question; the default-deny halt on Q14 is discharged.
  2. The Phase-A scope halt at `acad1a45` is **LIFTED ONLY** so far as to let
     the preserved Claude author session revise the contract for **bounded
     C/C++ preprocessing header-name handling** and **bounded SQL-client
     directive/dialect handling**. Nothing else about the halt is disturbed.
  3. This is an **explicit grammar/scope allowance WITHIN the existing four
     governed implementation paths and their existing fixture surfaces**. It
     does NOT authorize an AST/parser dependency, broad unrelated language
     grammar, raw-SQLite backlog work, new schema/runtime/provider/receipt
     behavior, or any new implementation path unless separately authorized.
  4. The bounded contract **MUST cover both reproduced dangerous-direction
     classes** (C/C++ preprocessing header-name; SQL client/dialect directive)
     **AND preserve normal multiline C/SQL block comments**.
  5. The round-4 authority at `7557989a` **remains CONTROLLING**: round 4 is
     the ABSOLUTE ceiling for any B or D review; critical-only blocking;
     unchanged counted roster and routes (codex peer; gemini alignment through
     AGY; attested NeuralWatt/OpenCode literal `glm-5.2` adversarial); NO
     cross-round stitching.
  6. Once a **new Phase-A target is frozen**, prepare and dispatch **ONE fresh
     whole B.1 round-4 wave**. The standing instruction to retry the **SAME GLM
     route** becomes ELIGIBLE ONLY in that fresh coordinated wave — it is not
     eligible before a frozen target exists.
  7. On a **COMPLETE B.1 with no critical blocker**, drive CONTINUOUSLY through
     B.3, C, D.2, D.3, critical-only D.4 if required, and ONE fresh D.5 wave,
     then **HALT at D.5**.
  8. Incomplete board, route-integrity failure, scope escape, unresolved
     critical, or governed drift **remain HARD HALTS**.
  9. **Still HELD:** post-board falsification, D.6, Phase E / Ontos
     session-end, push/PR/GitHub contact, merge, issue closure, tag, release,
     and Move 4+. Issues #150/#207 remain OPEN; strict P3 is NOT claimed and
     NOT claimable in this envelope.
  10. **NO provider contact, packet, implementation, or review occurred in this
      authority-recording step.** No contract revision and no target freeze
      exist yet; v1.6 remains pre-freeze falsified and NOT a review target, and
      all prior evidence (rounds 1/2/3, adjudications, reproductions, receipts,
      prompts, and the falsified targets v1.1–v1.6) remains immutable.

- 2026-07-17 (Phase-A v1.7 AUTHORED under Q14-B `9fb05e9e` — prepared for
  freeze; uncommitted): the spec is revised to **v1.7** with Ontos
  `status: ready` and `original_status: frozen-for-B.1-round-4`. §5 **Q14 is
  RESOLVED** by the maintainer's Q14-B selection at `9fb05e9e`; the scope
  halt at `acad1a45` and its adjudication are retained as **truthful history
  only** and no longer block. Every active PRE-FREEZE-FALSIFIED / Q14-open /
  no-target / self-review-FAILED statement is removed from live prose and
  preserved in the §0 revision record. **No target SHA exists or is
  invented**: v1.7 becomes a review target only once the SUBSEQUENT commit
  carrying its final audited bytes exists, and B.1 round-4 packet prep
  follows that commit. Bounded Q14-B design added as §4.1.2**(a4)** (C/C++
  preprocessing header-names, `_CPP_LIKE` = `.c .h .cc .cpp .hpp` only) and
  §4.1.2**(a5)** (SQL client lines, `.sql` only, column-zero only,
  `in_block` False only); both are recognition-only bounded helpers inside
  the existing single scan and the existing four governed paths — no
  AST/parser, no broad grammar, no raw-SQLite work, no new implementation
  path. Matrix recalculated to **49/49/12/8** (A39–A49, P39–P49, M-G, M-H
  added; A1–A38/P1–P38 and M-A–M-F intact). Manifest: both cardinality
  assertions `eq:49`, plus four new exact-label guards binding all 22 new
  labels exactly once (verified NON-VACUOUS — they fail today because Phase C
  has not run). **B-M1/B-M2 remain carried noncritical findings, not fixed.**
  Round 4 remains the absolute B/D ceiling with critical-only blocking,
  unchanged routes/roles/trust, and no cross-round stitching. All host
  evidence was reproduced first-hand (Apple clang 21.0.0, sqlite3 3.51.0)
  and is recorded in the phase row above; **A46/A47 are static contract
  shapes — psql cannot run here and mysql is absent, so no psql/mysql
  execution is claimed**. Three findings CONSTRAIN the design and are
  recorded in spec §0.1.1: (1) header-names are not formed inside skipped
  `#if 0` groups (`#if 0` + `#include <a/*>` → clang rc=1
  `unterminated conditional directive`), so (a4) shields regardless of
  conditional liveness and its skipped-group divergence is a disclosed
  OVERCOUNT — watch-item-safe, never a suppression — and A43 therefore uses
  a `//` operand; (2) trigraphs are ON by default under strict-ISO
  `-std=c11` and OFF under `-std=gnu11`, so A42 is pinned to legacy trigraph
  mode exactly; (3) psql/mysql are not executable here. **No product byte
  changed, no packet was built, no seat was dispatched, no provider was
  contacted, and nothing is staged or committed.**

- 2026-07-17 (B.1 round-4 TERMINAL HALT; adjudicated in
  `docs/reviews/i150-token-B.1-r4-failed-gate-adjudication.md`): the one
  authorized fresh whole three-family wave (batch
  `i150-token-B.1-round-4-20260717T055033Z`) against frozen v1.7 target
  `5e95a598` is **mechanically INCOMPLETE at 2/3 countable** and, independently,
  carries **two executed criticals**. Round 4 is the **absolute B/D ceiling**,
  so neither defect has an authorized review-round recovery. Codex/peer
  **Reject** (direct-run, reproduced from a `git archive` of the target, not
  taken on the contract's word): **B4-CX-01** the frozen P39–P49 acceptance
  gates are unsatisfiable by a conforming implementation (duplicated
  `[i150] [i150]` guard prefix vs the §11 label + `check()` helper contract; 11
  of 65 needles mismatch); **B4-CX-02** the M-G mutation oracle is unsatisfiable
  (P39/P40/P42 are named MUST-fail primaries that the helper-only mutation
  cannot affect). Majors B4-MJ-01..03 and minors B4-MN-01..02 are **carried, not
  fixed**, under the critical-only authority at `7557989a`. Gemini/AGY
  **Approve** static-inspection, CLEAN — preserved intact, but **no cross-seat
  majority or stitching can cure an incomplete board or an executed critical**,
  and a static alignment approval does not reach gate satisfiability. Attested
  GLM **failed** `malformed-output` (exit 0, zero-byte stdout, no artifact, no
  receipt, no S6a) → uncountable; **no GLM artifact exists** and none may be
  hand-promoted. **There is NO canonical B.3 verdict** because B.1 is
  incomplete. **Disclosed in full, not concealed:** the first Codex wrapper
  invocation at 05:51:00 failed staging its own prompt (`Operation not
  permitted`) **before** any capture id, prompt file, provider call, result row,
  or receipt existed, and was relaunched under the SAME batch with the required
  filesystem permission while Gemini/GLM were live — this is **pre-dispatch
  staging, NOT a seat retry** (a retry presupposes a provider attempt that
  produced evidence; none existed), and the resulting **30-second start skew**
  (Codex 05:51:31 vs Gemini/GLM 05:51:01) is likewise disclosed. Exactly **six
  lifecycle receipts** exist slice-wide (r1/r3/r4 × Codex+Gemini), **only
  Codex+Gemini for r4**; no GLM receipt at any round. Independent
  `--require-complete` re-run **exits 1** (2 completed / 1 failed;
  `FAILED — 1 violation(s) across 3 dispatches`) with no evidence byte altered.
  **v1.7 is FALSIFIED**; Phase C and all D phases are closed; **D.5 was NOT
  reached**; the implementation remains unchanged (all 8 governed/read-only
  blobs byte-identical to `8e3b9e64`). **No same-round retry, substitution,
  fallback, evidence upgrade, cross-round stitching, or round 5.** Strict P3 is
  **not certified, not claimed, and not claimable** here. Post-board
  falsification, D.6, Phase E / Ontos session-end, push/PR/GitHub contact,
  merge, issue closure, tag, release, and Move 4+ remain **HELD**; #150/#207
  remain OPEN. **Terminal condition: HALT awaiting new maintainer authority** —
  any future movement requires an explicit scope/round/board-plan revision and a
  NEW target, not silent edits. Nothing is staged or committed.

- 2026-07-17 (NEW maintainer TRANSITION authority — address the round-4 Codex
  findings, then run Phase C and Phase D straight through to D.5; supersedes
  ONLY the terminal-halt DISPOSITION recorded above, never its evidence):
  1. **The failed/incomplete B.1 round 4 and its findings remain immutable
     historical truth.** The round-4 board stays mechanically INCOMPLETE — two
     completed countable seats (codex/peer, gemini/alignment through AGY) and
     one failed uncountable seat (attested GLM adversarial) — and the codex peer
     verdict stays **Reject** on two independently reproduced criticals against
     the frozen target `5e95a598`. Nothing in
     `docs/reviews/i150-token-B.1-r4-failed-gate-adjudication.md`,
     `review-board/i150-token/B.1-*.r4.*`, or any prior round is altered,
     re-scored, upgraded, or re-interpreted by this authority.
  2. **All seven Codex findings are AUTHORIZED for correction in a NEW v1.8
     contract**: **B4-CX-01** and **B4-CX-02** (critical), **B4-MJ-01**,
     **B4-MJ-02**, **B4-MJ-03** (major), **B4-MN-01**, **B4-MN-02** (minor).
  3. **No new B.1 and no B.3 occur.** There is no cross-round stitching and no
     evidence upgrade: the round-4 board remains incomplete, no canonical B.1
     verdict exists for round 4, and v1.8 will NOT be board-reviewed at B.1.
     After a validated v1.8 freeze, **Phase C opens directly**.
  4. **D.2, D.3, critical-only D.4 if required, and D.5 are AUTHORIZED at round
     4**, which remains the **absolute ceiling** for every B or D review.
     **There is no round 5**, no same-round retry, and no substitution.
  5. The maintainer **pre-authorizes continuing implementation and verification
     through D.5**, with **certification explicitly HELD if board or quorum
     feasibility is incomplete**. Recorded truth: the B.1 round-4 quorum is
     incomplete and — because no new B.1 is authorized — **cannot be completed
     for this slice**. **Strict P3 is therefore NOT claimed and will not be
     claimed unless it is genuinely satisfied**; reaching D.5 is not
     certification.
  6. Existing **codex / gemini(AGY) / attested NeuralWatt-OpenCode `glm-5.2`**
     route and transmission authority remains unchanged. **No silent
     substitution, no family/provider/model/trust-tier change, and no fallback**
     is authorized; any such need is a hard halt, not a workaround.
  7. **STOP AT D.5.** Post-board falsification, D.6, Phase E / Ontos
     session-end, push, PR, GitHub contact, merge, issue closure, tag, release,
     and Move 4+ all remain **HELD**. #150/#207 remain OPEN.
  8. **Recording this authority performed no product, contract, or provider
     action**: no byte of implementation or contract changed, no v1.8 exists
     yet, no packet was built, no seat was dispatched, and no provider was
     contacted. Nothing is staged or committed.

- 2026-07-17 (Phase-A v1.8 CORRECTION authored locally under transition
  authority `a4c0e716`; prepared for target freeze): all seven Codex
  round-4 findings are addressed without altering the immutable failed-board
  record. **B4-CX-01:** all eleven P39-P49 manifest needles now use the
  satisfiable `PASS [i150] P…` form. **B4-CX-02:** M-G primaries are limited
  to helper-dependent A39-A43/P41/P43; routing, negative recognition, block
  authority, resume, and SQL rows are explicit controls. **B4-MJ-01:** the
  contract names exactly three count/seed divergences and M-E covers the SQL
  executable-client consumer effects. **B4-MJ-02:** `_PY_LIKE`, `_C_LIKE`,
  and `_SQL_LIKE.multiline_quotes` have separate §11 anchors.
  **B4-MJ-03:** `_scan_cpp_header_name` has an exact introducer index and
  tagged closed/ambiguous/None caller protocol. **B4-MN-01:** E2E failures
  identify exit, missing-required, and present-forbidden dimensions.
  **B4-MN-02:** `shasum -a 256` is required for mutation restoration. Matrix
  remains **49/49/12/8** and the four governed implementation paths are
  unchanged. Manifest schema and all four adopter conformance checks pass;
  YAML safe-load and `git diff --check` pass; duplicate P39-P49 prefix count
  is zero. The external author handoff was unavailable, so the local
  lifecycle orchestrator applied the bounded reviewer-directed corrections;
  no external repository content was sent in that failed handoff. No new
  B.1/B.3, packet, dispatch, provider contact, or product change occurred.
  The SUBSEQUENT commit carrying these audited bytes is the Phase-C target;
  certification remains held and D round 4 remains the ceiling.
