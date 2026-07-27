---
id: wave-1-dispatch-controls-final-approval
deliverable_id: wave-1-dispatch-controls
phase: D.6
role: final-approval
family: claude
status: passed
deliverable_manifest_path: manifests/wave-1-dispatch-controls.yaml
reviewed_head: 39b68a0c254c13d1ab3019f6ee30c418cea7a9e6
lane_head: 68b41d53e8e91059868f680b0f114a7d09befd11
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
---

# D.6 Final-Approval Gate — wave-1-dispatch-controls (#228, #246)

**Certification statement (v1.8.0 one-of, per templates/07-final-approval-gate.md):**

> **provider-limited fallback complete (v1.8.0); strict-P3 NOT certified**

This is the single certification line for this deliverable. It is chosen
because `manifests/wave-1-dispatch-controls.yaml` declares
`fallback_evidence_mode: provider_limited_fallback` and
`bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml
--mode provider-limited-fallback` exits 0 with
`status=provider_limited_fallback_complete`. No strict-P3 certification
language appears anywhere in this artifact, and none may be derived from it.

## Fallback disclosure (v1.8.0, Issue #10)

- **strict-P3 gap preserved.** Only two distinct non-author families
  (`codex`, `glm`) ever occupied review seats. The `gemini`/AGY family was
  version-gated at 1.0.8 against a required `>= 1.1.1` certifying gate in
  every round, under the standing maintainer no-AGY-upgrade ruling of
  2026-07-17 (reaffirmed 07-18, hardened 07-23, never reversed), and no
  valid `>= 1.1.1` build exists locally. The strict-P3
  `>= 3`-distinct-non-author-family quorum was therefore structurally
  infeasible, not merely unmet. Board outcome is **HELD**.
- **Why that matters more than usual for this deliverable.** This lane ships
  the controls that bound and attest FUTURE review cycles. Both terminal
  seats explicitly scoped their rulings on the residual trust boundaries to
  "this lane's advisory posture" and stated the same boundaries are
  **BLOCKERS under a strict-P3 certifying gate**. The terminal verdicts are
  therefore not portable to a certifying context, and this gate does not make
  them so.
- **Caveat preserved by reference, not restated.**
  `manifests/wave-1-dispatch-controls.yaml` →
  `provider_limited_review_exception.caveat_text`. That field is the
  canonical caveat and is unmodified by this gate. In short: this is
  provider-limited fallback evidence of *product correctness only*; it must
  not be described as strict-P3 complete, as external-family review complete,
  as provider diversity satisfied, or as framework lifecycle complete.
- **Authorization cited by reference.**
  `provider_limited_review_exception.authorization_ref` — maintainer
  authorization 2026-07-25 for external transmission of Wave-1 review
  material to codex/OpenAI and glm/NeuralWatt for an ADVISORY board with
  certification HELD, executed under the standing maintainer 2-family ruling
  of 2026-07-17.
- **Round history.** B.1 @ `31a5417` (2 of 3 countable, both seats `Request
  changes`), D.2 @ `45acba3` (2 of 3, `Request changes` / `Concur` — a
  SEVERITY SPLIT resolved against the concurring seat), D.5 @ `39b68a0`
  (2 of 3, terminal, `Approve` / `Concur`, zero findings). Three rounds
  consumed against a hard ceiling of three; there was no Round 4. Each
  reviewed SHA is the lane commit merged onto the post-board Lane A head
  `55d6cf5`; the lane-side commits are `63b3ea3`, `b1aa367`, `68b41d5` and
  all three remain unmodified ancestors of the lane head (row 27).
- **Reviewer-overrule record preserved.** glm rated the ungated
  `CB-GATE=not-enforced` default **P2**; codex rated it **P1** and
  demonstrated an executable bypass through Lane B's own `run_auto_dispatch`
  fixture; the Meta Orchestrator sided with codex and required the fix; at
  D.5 glm **conceded** ("my D.2 call was too lenient… P1 was the correct
  severity and the meta-orchestrator was right to require the fix"); and the
  corrected fail-closed gate then **required `--circuit-breaker-manifest` for
  the D.5 dispatch itself**, so the fix constrained the orchestrator
  dispatching it. Recorded in
  `D.2-provider-limited-record.yaml` (`severity_split`),
  `D.5-provider-limited-record.yaml` (`reviewer_overrule_record`),
  `route-readiness.yaml` and `D.4-fix-summary.md`.
- **Re-adjudication queue.** Two items, both `status: pending` —
  `ra-gemini-agy-version-gate` (priority `blocking`) and
  `ra-246-parent-owned-wave-open` (priority `high`).
- **Issue disposition.** **#228 is closable after merge** — the pre-spend
  bound is fail-closed and mandatory and both terminal seats probed for a
  bypass and found none. **#246 REMAINS OPEN** — parent-owned dispatch-wave
  construction is unimplemented because the repo-boundary /
  per-seat-isolation constraint prevents this lane from truthfully satisfying
  it; steps i–iv stay UNIMPLEMENTED. Row 26 mechanically asserts that no
  artifact of this deliverable carries a GitHub closing keyword bound to
  issue 246.

## Gate table

The manifest declares no top-level `watch_item:`, so no row 0 watch-item row
is present (v1.4+ behavior preserved). Rows 1–8 are the manifest's eight
`gate_prerequisites` verbatim in id order; rows 9–30 are the additional
D.6-side prerequisites this fallback lifecycle requires. Rows 31–34 were added
by the POST-BOARD CORRECTION pass of 2026-07-26 and record the four findings a
MAINTAINER-RUN FALSIFICATION REVIEW returned against this artifact's own
reviewed head `6b9dceb`. Rows 35–39 were added by the **ROUND-2 POST-BOARD
CORRECTION** pass of the same day: the maintainer re-ran the falsification
review against head `d1cc7bd` — the head that carried rows 31–34 — and returned
**Request changes / do not merge** with three P1 findings still open, every one
of them reproduced with this repo's own provider-free fake CLI. Those three are
rows 35–37, their non-vacuity proof is row 38, and row 39 records the manifest
self-consistency defect the same pass surfaced.
**NO ROUND 4 WAS RUN, IN EITHER PASS**: these are maintainer findings
discharged by the implementation orchestrator, not a fourth review round, and
the round ceiling of 3 (row 23) is unchanged. Certification remains **HELD**
and strict-P3 is still not claimed. Every row was
executed locally with `LLM_DEV_VERIFY_LIVE_PROBES` unset. No
`static-inspection` and no `not-run` evidence appears in this table.

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | G-test-1 (test) — the #228 bounded-breaker fixture passes at the reviewed head: an exhausted history blocks the dispatch with `CB-GATE=blocked` and no provider marker, a manifestless review dispatch is refused with exit 64 / `CB-GATE=no-governing-manifest` with NEITHER the local-probe marker nor the provider marker and no receipt written, and the byte-identical governed control reaches both. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 2 | G-test-2 (test) — the #246 dispatch-wave fixture passes at the reviewed head: a concurrent claim requires `--receipts` plus per-child `capture_id` plus receipt backing, false concurrency and non-advancing/zero-duration child windows are refused, and batch-id collision, seat mismatch and parent-window violations all fire. | PASSED | test-pass | `bash examples/dispatch-wave-fixture.sh` |
| 3 | G-test-3 (test) — the full self-conformance suite passes at the reviewed head with live probes gated off (`LLM_DEV_VERIFY_LIVE_PROBES` unset). | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 4 | G-scope-1 (scope) — the cumulative delta touches exactly 48 files and no forbidden path — no run-state, receipt-schema, trust-tier, route-attestation, certification, lifecycle-verifier or schema-version change. | PASSED | count-eq | `test "$(git diff --name-only 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a 68b41d53e8e91059868f680b0f114a7d09befd11 \| wc -l \| tr -d ' ')" = 48` |
| 5 | G-cardinality-1 (cardinality) — the lifecycle receipt inventory carries exactly the six executed seats, one per `(phase, role, family)` tuple declared in `model_assignments`. | PASSED | count-eq | `test "$(grep -c '^  - run_id:' review-board/wave-1-dispatch-controls/lifecycle-receipts.yaml)" = 6` |
| 6 | G-verdict-presence-1 (verdict-presence) — the board-outcome record exists and states HELD, and the terminal D.5 verdict artifact is present and F35 verdict-shaped. | PASSED | command-exit-0 | `grep -q 'board_outcome: HELD' review-board/wave-1-dispatch-controls/route-readiness.yaml && bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-dispatch-controls/D.5-codex-verifier.md` |
| 7 | G-blocker-closure-1 (blocker-closure) — every board finding is discharged at the terminal head: the 15 B.1 findings closed or explicitly re-scoped in fix pass 1, the single D.2 P1 closed fail-closed in fix pass 2, and BOTH terminal D.5 seats recording zero findings. | PASSED | count-gte | `test "$(grep -c 'findings: \[\]' review-board/wave-1-dispatch-controls/D.5-provider-limited-record.yaml)" -ge 2` |
| 8 | G-branch-1 (branch) — the provider-limited fallback lifecycle verifier exits 0 with status `provider_limited_fallback_complete` (NOT `review_pending`, NOT `strict_p3_review_complete`), and template frontmatter remains consistent. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml --mode provider-limited-fallback && bash scripts/verify-frontmatter.sh` |
| 9 | Provider-limited lifecycle status token present — the verifier's own stdout carries the literal `status=provider_limited_fallback_complete`, so the fallback outcome is read from verifier output rather than asserted by this gate. | PASSED | grep-match | `bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml --mode provider-limited-fallback > "${TMPDIR:-/tmp}/vl-lb.log" 2>&1 && grep -qF 'status=provider_limited_fallback_complete' "${TMPDIR:-/tmp}/vl-lb.log"` |
| 10 | Strict-P3 mode mechanically refuses this manifest — the hold on certification is enforced by the verifier, not merely asserted in prose. `--mode strict-p3` exits non-zero and emits `status=manifest_valid`, never `strict_p3_review_complete`. | PASSED | command-exit-nonzero | `! bash scripts/verify-lifecycle.sh manifests/wave-1-dispatch-controls.yaml --mode strict-p3` |
| 11 | No receipt claims strict-P3 candidacy — every receipt is categorised `strict_p3_candidate: false` / `provider_limited_fallback: true`, so no receipt can be mistaken for certifying evidence. | PASSED | grep-empty | `! grep -q 'strict_p3_candidate: true' review-board/wave-1-dispatch-controls/lifecycle-receipts.yaml` |
| 12 | B.1 codex/peer wrapper dispatch bundle is complete — intent/result entry with matching provider/CLI/model, existing artifact, and hash agreement. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-dispatch-controls/B.1-dispatch-intent.yaml --result review-board/wave-1-dispatch-controls/B.1-dispatch-result.yaml` |
| 13 | D.2 codex/adversarial wrapper dispatch bundle is complete — this is the bundle carrying the P1 that forced the D.5 fix. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-dispatch-controls/D.2-dispatch-intent.yaml --result review-board/wave-1-dispatch-controls/D.2-dispatch-result.yaml` |
| 14 | D.2 glm/alignment wrapper dispatch bundle is complete. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-dispatch-controls/D.2-glm-dispatch-intent.yaml --result review-board/wave-1-dispatch-controls/D.2-glm-dispatch-result.yaml` |
| 15 | D.5 codex/verifier wrapper dispatch bundle is complete — the terminal `Approve` seat. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-dispatch-controls/D.5-dispatch-intent.yaml --result review-board/wave-1-dispatch-controls/D.5-dispatch-result.yaml` |
| 16 | D.5 glm/verifier wrapper dispatch bundle is complete — the terminal `Concur` seat that conceded its D.2 severity call. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-dispatch-controls/D.5-glm-dispatch-intent.yaml --result review-board/wave-1-dispatch-controls/D.5-glm-dispatch-result.yaml` |
| 17 | gemini/AGY blockage evidence is hash-bound — the on-disk evidence file recomputes to the `blockage_evidence_sha256` declared in `harness_blocked_families[0]`. | PASSED | command-exit-0 | `test "$(shasum -a 256 review-board/wave-1-dispatch-controls/blockage-evidence/gemini-agy-version-gated.txt \| cut -d' ' -f1)" = "508b89ebadd6c8b22034ef8f23f36b60791458e3dd0546a22930e8e70915b438"` |
| 18 | All three reviewed inputs are hash-bound — the per-round Lane B delta each seat actually read (`git diff 55d6cf5 <target>`) recomputes to the `input_artifact_sha256` its receipts declare. | PASSED | command-exit-0 | `test "$(shasum -a 256 review-board/wave-1-dispatch-controls/reviewed-input-31a5417.diff \| cut -d' ' -f1)" = "61e411402b521a69a1407afe0c5953e87c7e04cc71a71f35509d1d7ed0e1e33d" && test "$(shasum -a 256 review-board/wave-1-dispatch-controls/reviewed-input-45acba3.diff \| cut -d' ' -f1)" = "a2ad06a1aea688ccb78bc9224a9ec2019a0ba23018c3e129a5c5fa0014f9cafe" && test "$(shasum -a 256 review-board/wave-1-dispatch-controls/reviewed-input-39b68a0.diff \| cut -d' ' -f1)" = "a4fe6db4faecc45e839b05886031d43bc68dedec3bcdbb45b983eb253ee2eff6"` |
| 19 | Re-adjudication queue is structurally valid and non-empty — two items, each with an artifact under judgment, a blocked-family ref, an owner, a rerun trigger and an expected rerun command. | PASSED | command-exit-0 | `bash scripts/verify-re-adjudication.sh manifests/wave-1-dispatch-controls.yaml` |
| 20 | Merge authority is `recommendation_only` — this gate confers no authority to push, open or merge a PR, tag, release, close #228, or alter the OPEN state of #246. | PASSED | command-exit-0 | `bash scripts/verify-merge-authority.sh --manifest manifests/wave-1-dispatch-controls.yaml` |
| 21 | The deliverable manifest validates against the frozen deliverable-manifest schema at `manifest_version: "2.1.0"`. | PASSED | command-exit-0 | `bash scripts/verify-schema.sh --manifest manifests/wave-1-dispatch-controls.yaml` |
| 22 | All six gate-prerequisite categories are covered by the manifest (test, scope, cardinality, verdict-presence, blocker-closure, branch). | PASSED | command-exit-0 | `bash scripts/verify-gate-categories.sh --manifest manifests/wave-1-dispatch-controls.yaml` |
| 23 | Round ceiling honored — the terminal dispatch record states `round_4_run: false` against `round_ceiling: 3` with `rounds_consumed: 3`. There is never a Round 4. | PASSED | grep-match | `grep -q 'round_4_run: false' review-board/wave-1-dispatch-controls/D.5-provider-limited-record.yaml` |
| 24 | Per-seat isolation is fully accounted for — the normalization record names exactly six seat worktrees, one per executed seat, so no seat's evidence is unattributed. | PASSED | count-eq | `test "$(grep -c 'seat_worktree:' review-board/wave-1-dispatch-controls/per-seat-normalization.yaml)" = 6` |
| 25 | The post-board advisory falsification artifacts are structurally valid, carry `lifecycle_effect: none` / `evidence_effect: none` / `strict_p3_evidence: false`, contain no authority claim, and the adjudication is `status: closed`. | PASSED | command-exit-0 | `bash scripts/verify-falsification-loop.sh --manifest manifests/wave-1-dispatch-controls.yaml --stage post_board` |
| 26 | #246 is not closed anywhere — no artifact of this deliverable carries a GitHub closing keyword (`close`/`closes`/`closed`/`fix`/`fixes`/`fixed`/`resolve`/`resolves`/`resolved`) bound to `#246`. | PASSED | grep-empty | `! grep -rqiE '\b(clos(e\|es\|ed)\|fix(es\|ed)?\|resolv(e\|es\|ed))[[:space:]]+#246\b' review-board/wave-1-dispatch-controls manifests/wave-1-dispatch-controls.yaml` |
| 27 | Lane ancestry preserved across the Lane A integration — ALL SEVEN prior lane SHAs (`63b3ea3` B.1 target, `b1aa367` D.2 target, `68b41d5` D.5 target, `bc3cc07`, `6b9dceb`, `d1cc7bd`, `58fb0a2`) are still ancestors of HEAD, so every round's reviewed bytes remain reachable. Lane B was brought onto the new `origin/main` (`a34be9e`, Lane A / PR #258) with **`git merge`, never a rebase**, and no commit was amended or force-updated; `a34be9e` is therefore also an ancestor. | PASSED | command-exit-0 | `for s in 63b3ea3 b1aa367 68b41d5 bc3cc07 6b9dceb d1cc7bd 58fb0a2 a34be9e; do git merge-base --is-ancestor $s HEAD || exit 1; done` |
| 28 | The D.4 fix summary exists at the manifest's declared `artifacts.fix_summary` path and reconciles every board finding to a disposition. | PASSED | file-exists | `test -f review-board/wave-1-dispatch-controls/D.4-fix-summary.md` |
| 29 | The Phase E retrospective exists at the manifest's declared `artifacts.retro` path. | PASSED | file-exists | `test -f docs/retros/wave-1-dispatch-controls-retro.md` |
| 30 | Branch hygiene — no trailing whitespace and no conflict markers **in the committed base-to-head range**, not merely in the working tree. The maintainer's falsification pass established (P2-B) that the previous bare `git diff --check` was VACUOUS: it passes trivially on any clean checkout and had never inspected a single committed byte. The ranged form initially exited **2** on the archival `reviewed-input-*.diff` captures; those bytes are hash-bound (row 18) and were NOT rewritten — a narrow recursive `review-board/**/*.diff -whitespace` exemption was added to `.gitattributes` instead, extending the identical precedent already in that file for `.raw/` transcripts and `.prompts/`. Non-vacuity re-verified after the exemption: deliberate trailing whitespace introduced into `scripts/verify-dispatch-wave.sh` still exits 2, and `git check-attr whitespace` reports `unset` only for the `.diff` captures while `scripts/` and `README.md` stay `unspecified`. **ROUND-3 UPDATE:** merging Lane A (`a34be9e`) conflicted in `.gitattributes`, because both lanes had independently added this same exemption (Lane A's P2-A, Lane B's P2-B). The conflict was resolved by PRESERVING BOTH SIDES rather than picking one: the two lanes had written the SAME four pattern lines, so the union of required patterns is exactly those four, and both rationale blocks are kept verbatim and labelled by lane. Verified afterwards that BOTH lanes' exemptions still take effect and that the ranged check now passes against the NEW base as well. | PASSED | command-exit-0 | `git diff --check origin/main..HEAD && git diff --check 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..HEAD && git diff --check && git check-attr whitespace -- review-board/wave-1-route-reliability/reviewed-input-3989499.diff review-board/wave-1-dispatch-controls/reviewed-input-31a5417.diff | grep -cv 'whitespace: unset' | grep -qx 0` |
| 31 | POST-BOARD P1-A — the #228 governing manifest is IDENTITY-BOUND and HISTORY-BOUND. Four must-fire cases each refuse with a typed `CB-BIND=` token at wrapper exit 3 and prove **no provider call and no local execution of the binary** via the dual-marker technique, plus no receipt written: a mismatched-id manifest (`manifest-identity-mismatch`), an anonymous id-less manifest (`manifest-identity-absent`), a history-less manifest at round 2 (`history-absent`), and a manifest under-reporting receipt-proven history (`history-divergence`). The 16a case additionally asserts that the decoy is itself within budget (exit 0) while the deliverable's real history independently reports exhausted (exit 3), so the refusal is provably the BINDING and not the budget. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 32 | POST-BOARD P1-B — the #246 wave verifier reconciles receipts ONE-TO-ONE. Duplicate child capture ids (`wave-duplicate-child-capture`), duplicate receipt capture ids (`wave-duplicate-receipt-capture`), a ledger/receipt seat disagreement on role or family (`wave-receipt-seat-mismatch`) and a seat/receipt count mismatch (`wave-receipt-cardinality`) all refuse at exit 3, and the two-seats-one-receipt wave the maintainer reproduced is asserted to be reported neither `receipts reconciled` nor `truthful`. | PASSED | test-pass | `bash examples/dispatch-wave-fixture.sh` |
| 33 | POST-BOARD P2-A — the governed review-budget report is EMITTED on the pass path, not discarded. The gate prints a machine-readable `CB-BUDGET` line (cycles used/limit, attempts used/limit, unresolved blockers, deliverable-wide treadmill counters, recorded rounds, state, next action) plus a `CB-REPORT` line (deliverable, phase, role, family, round, **target SHA**, manifest), and echoes the verifier's full successful output. The report is MANDATORY: if the verifier emits no `CB-BUDGET` line the wrapper refuses rather than dispatching unreported. | PASSED | grep-match | `bash examples/circuit-breaker-bound-fixture.sh 2>&1 \| grep -qF 'budget report states the seat'` |
| 34 | Every post-board guard is NON-VACUOUS by neutering. Each branch was disabled in a scratch copy, the corresponding fixture case was confirmed to FAIL, and the branch was restored: P1-A `manifest-identity-mismatch` → exit 0; `manifest-identity-absent`+`mismatch` as a unit → exit 0 (neutering `absent` alone leaves exit 3 with the WRONG token, which the token assertion catches — the cooperating-branch trap this lane hit once before); `history-absent` → exit 0; `history-divergence` → the provider marker APPEARS. P1-B child-uniqueness+cardinality → exit 0 `receipts reconciled (1 receipt(s))`, receipt-uniqueness+cardinality → exit 0, role/family agreement → exit 0. P2-A `CB-BUDGET` emission → the wrapper refuses with `CB-BUDGET=unavailable` and 17 fixture assertions fail. | PASSED | command-exit-0 | `bash examples/circuit-breaker-bound-fixture.sh && bash examples/dispatch-wave-fixture.sh` |
| 35 | ROUND-2 POST-BOARD P1-A — the #228 budget is bound to CANONICAL DURABLE HISTORY, not to a per-invocation output path, and the ROUND DECLARATION is checked against it. The maintainer reproduced the surviving defect against `d1cc7bd`: the SAME deliverable and the SAME B.1/peer/claude seat dispatched THREE times with `--round 1`, naming a FRESH NONEXISTENT receipt inventory each time and editing nothing, all three exiting 0 with `CB-BIND=bound` / `CB-GATE=passed`, running the provider and writing a receipt. Durable history is now the deduplicated union of the manifest-declared canonical inventory, a DERIVED append-only spend ledger written PRE-SPEND at a path no flag can name, the caller-named `--append-receipt` inventory and the caller-named `--result-file` attempt ledger; a declared round must EXCEED the completed rounds that history records for the seat or the gate refuses with `CB-BIND=round-misdeclared` at exit 3. Fixture case 17 replays the maintainer's three dispatches: run 1 dispatches, runs 2 and 3 refuse on the token with BOTH markers absent and no receipt, and a fourth run partitioning the RESULT ledger as well is refused too. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 36 | ROUND-2 POST-BOARD P1-B — FAILED, ABORTED and NO-VERDICT attempts consume the attempt budget. The maintainer ran three same-seat malformed-artifact dispatches that each passed the pre-spend gate reporting `attempts_used=0` and each ran the provider, because a failed invocation writes no receipt and a success-only inventory cannot enforce an attempt budget. The wrapper now writes an append-only attempt claim to the canonical spend ledger on the last line BEFORE the first `invoke_cli_attempt`, and hands the reconciled count to the breaker as `--durable-attempts`, which folds it in as a floor and refuses with `CB-STATE=exhausted scope=durable-attempts reason=attempt-budget source=canonical-durable-history`. Fixture case 18: with `attempt_budget: 2`, attempts 1 and 2 reach the provider and write no receipt, and attempt 3 is refused at exit 3 with `CB-GATE=blocked` and BOTH markers absent — before the provider is reached. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 37 | ROUND-2 POST-BOARD P1-C — "exact" receipt reconciliation no longer treats a MISSING seat/timing field as agreement. `scripts/verify-dispatch-wave.sh` compared `role`, `family`, `started_at` and `ended_at` only when BOTH sides were present, so the maintainer reduced ONE matched receipt of a proven-concurrent three-capture wave to its batch and capture ids and the verifier exited 0 with `CONCURRENT proven`, `receipts reconciled (3 receipt(s))` and `OK`. Every MATCHED receipt must now carry all four as non-empty and (for timestamps) parseable values before they are compared, and the comparison is unconditional. SIX must-refuse fixtures fire at exit 3: the four fields dropped ONE AT A TIME (`wave-receipt-field-absent`, so a partial regression restoring three of four is still caught), all four at once (the maintainer's shape), and present-but-unparseable (`wave-receipt-field-unparseable`). The laundered `receipts reconciled` / `truthful` claims are asserted GONE. | PASSED | test-pass | `bash examples/dispatch-wave-fixture.sh` |
| 38 | Every ROUND-2 guard is NON-VACUOUS by neutering, asserted on the refusal TOKEN and not merely on a nonzero exit. P1-A round floor disabled → case 17 returns to exit 0 for runs 2 and 3, the provider marker APPEARS and receipts are written for the reset rounds (10 assertions fail); restored → 0 failures. P1-B durable-attempt bound disabled in BOTH branches (the per-tuple floor and the independent gate-mode check) → the third failed attempt reaches the provider (3 assertions fail); restored → 0 failures. P1-C completeness requirement plus the two restored both-present guards → all six field fixtures return to exit 0 and the stub wave is again reported `receipts reconciled` (7 assertions fail); restored → 0 failures. PARTIAL-REGRESSION proof: dropping ONLY `role` from the completeness tuple fails EXACTLY ONE case (`receipt-field-absent-role-fires`, on the missing diagnostic), which is why the four fields are tested individually rather than only together. | PASSED | command-exit-0 | `bash examples/circuit-breaker-bound-fixture.sh && bash examples/dispatch-wave-fixture.sh` |
| 39 | ROUND-2 POST-BOARD, manifest self-consistency — `manifests/wave-1-dispatch-controls.yaml` declared NO `review_rounds` while its own `lifecycle_receipt_inventory_path` holds six receipts. Latent before, LOAD-BEARING after row 35, because the binding now reconciles the manifest-declared canonical inventory: all six seats were confirmed to trip the under-report guard (`CB-BIND=history-divergence`) had this manifest ever governed a dispatch. Fixed TRUTHFULLY rather than by relaxing the guard — three phase-only entries recording the three rounds the board actually ran (B.1 r1 with the seven open P1s, D.2 r2 with `codex-D2-P1`, D.5 r3 CONVERGED with zero findings), which is exactly the history in ROUND HISTORY and `D.4-fix-summary.md`. The breaker reads the result as 1/3 cycles per phase-only tuple, D.5 CONVERGED and `treadmill clear`; the under-report simulation now reports NO violations. | PASSED | command-exit-0 | `bash scripts/verify-circuit-breaker.sh manifests/wave-1-dispatch-controls.yaml && bash scripts/verify-schema.sh --manifest manifests/wave-1-dispatch-controls.yaml` |

| 40 | ROUND-3 POST-BOARD P1-1 — the CANONICAL LEDGER IDENTITY no longer depends on any caller-selected path. Round 2 anchored the spend ledger at `<dirname(--intent-file)>/<deliverable_id>-cb-spend-ledger.yaml` and argued that was canonical because moving it required moving the whole dispatch bundle; it did not. Copying the IDENTICAL, still-valid intent into another in-repository directory and dispatching the same deliverable/seat/round through the copy edits nothing, forges nothing, still passes B1/B2 (which compare the manifest `id` against `intent.deliverable_id` — neither mentions a path), creates a SECOND ledger, and resets the budget. The anchor is now `<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`, derived by `cb_spend_ledger.canonical_ledger_path(repo_root, deliverable_id)` — a signature with no parameter an evidence path can reach — under the repository's existing repo-controlled state root, symlink-rejecting at every component (F26, not a leaf-only check), realpath-contained, `O_NOFOLLOW` on every read and write, with the deliverable id validated as one safe path token and the ledger's identity (`deliverable_id` REQUIRED, plus a self-recorded `canonical_path` that must equal where it was read from) verified before it is trusted. Fixture case 19: the relocated copy is refused at exit 3 with BOTH markers absent, no receipt, and NO second ledger anywhere in the repo — while case 19d proves the same relocated-copy invocation dispatches normally on a fresh repo, so the refusal is the budget and not the relocation. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 41 | ROUND-3 POST-BOARD P1-2 — GATE EVALUATION AND CLAIM CREATION ARE ONE TRANSACTION. Round 2 read the ledger, computed history, ran the budget gate, and only ~2300 lines later acquired a lock and appended the claim, so the lock guarded the write and not the decision and two concurrent same-seat callers both cleared `attempt_budget: 1` and both spent. The canonical ledger lock is now acquired inside the identity binding BEFORE any authoritative history is read (recording the WRAPPER's pid, not the python child's, so the stale-owner reaper cannot free it mid-transaction), held across the re-read, the recompute, the round floor and `verify-circuit-breaker.sh --durable-attempts`, released with an EXIT trap and exit 3 if exhausted — before the provider AND before the local capability probe — and otherwise still held while the pre-spend claim is appended and durably written (`O_EXCL｜O_NOFOLLOW` tmp, `fsync`, `os.replace`, directory `fsync`), then released before the provider executes. Fixture case 20 runs a barrier-synchronized two-invocation race THREE times over fresh repos: exactly ONE pre-spend claim, at most one provider marker (with a non-vacuity check that the winner DID reach the provider), and exactly one loser exiting 3 on `CB-GATE=blocked` / `CB-BIND=round-misdeclared` before its own provider marker could appear. Case 20e is the control: under `attempt_budget: 2` the same concurrent pair records BOTH claims, so the single-claim assertions are the transaction serializing admissible callers and not the harness failing to run two dispatches at once. **SUPERSEDED BY ROW 45 — the ORDERING claim in this row stands, but the LOCK it named did not hold: the round-4 maintainer pass forced the stale-replacement interleaving and both contenders returned successfully from `acquire()`, after which one unlinked the other live lock. The PID-file protocol has been replaced by a kernel `flock`; the row is retained rather than edited so the falsified claim stays visible.** | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 42 | ROUND-3 POST-BOARD P1-2 (finalization half) — CONCURRENT OUTCOME FINALIZATION NO LONGER LOSES A WRITE. Round 2's finalizer read the ledger, mutated it in memory and replaced the file with NO lock, so two concurrent finalizers each wrote back their own view of the base document and the second silently DISCARDED the first's outcome stamp — a permissive loss, because an `outcome: completed` row is what stops a seat re-declaring a round it already completed. `finalize_outcome()` now takes the same canonical lock, RE-READS the latest document under it, updates ONLY the row whose `capture_id` matches, and atomically replaces the file. **The LOCK named here was replaced in round 4 (row 45) after its own fixtures lost a finalization outcome; the finalizer now holds a kernel `flock` and stamps BOTH separated surfaces (row 46).** Fixture case 21 drives the PRODUCTION finalizer twice concurrently behind the same deterministic barrier against a ledger padded with 200 filler claims (which widens the read-modify-write window so an unlocked finalizer loses a stamp reliably rather than occasionally): all 202 rows survive, both finalized claims are present, and BOTH outcomes are recorded. Case 21e additionally proves the append-only discipline holds under the lock — a replayed `failed` finalize on an already-stamped row returns `finalize-already-stamped` and the `completed` outcome is intact, so a retry cannot relabel a completed round. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 43 | Every ROUND-3 guard is NON-VACUOUS by neutering, and each restoration is verified by sha256 BYTE-IDENTITY rather than by eye. P1-1: the anchor reverted to a function of the intent directory → case 19b returns to **exit 0**, the relocated copy DISPATCHES, the provider marker and the local-probe marker both APPEAR, a receipt is written and a SECOND ledger is created next to the relocated intent (8 assertions fail); restored → 0 failures. P1-2 transaction: the `acquire` removed from the binding so the decision is unprotected → race iterations 1 and 3 record TWO pre-spend claims and TWO provider markers against `attempt_budget: 1` with both invocations exiting 0, while iteration 2 happens to serialize — which is exactly why the case runs the race THREE times, since one iteration could pass by luck and three cannot; restored → 0 failures. P1-2 finalization: the lock removed from `finalize_outcome` → case 21d reports `alpha_outcome=None beta_outcome=completed`, one stamp discarded, plus a tmp-file `FileExistsError` collision between the unlocked writers (4 assertions fail); restored → 0 failures. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 44 | ROUND-3 CROSS-LANE INTEGRATION — Lane A's suites pass on the COMBINED tree. #258 and #259 both modify `scripts/dispatch-family-review.sh`, which auto-merged; the only conflict in the whole merge was `.gitattributes` (row 30). Lane A's three route/AGY fixtures were re-run after the merge and after the round-3 corrections. This row also covers the self-test idempotence consequence R3-P1-1 surfaced: three fixtures dispatch a SYNTHETIC deliverable against the real adopter root and had been relying on the old per-intent-directory ledger for accidental per-case isolation, so they now clear their own scratch ledger via `_fixture_lib.reset_fixture_cb_ledger` — verified by running each of the three TWICE in a row (0/0 each). The directory is deliberately NOT gitignored, because a real deliverable's ledger is committable durable evidence that must survive a fresh clone. | PASSED | test-pass | `python3 examples/verdict-shape-predicate-fixture.py && python3 examples/f36-wrapper-integration-fixture.py && python3 examples/v1_10_0-agy-substrate-fixture.py && python3 examples/model-routing-strict-p3-attestation-fixture.py && python3 examples/model-routing-opencode-fixture.py` |
| 45 | ROUND-4 POST-BOARD R4-P1-1 — THE TRANSACTION LOCK CANNOT ADMIT TWO OWNERS, because it is no longer a pathname plus a PID token. Round 3 created `<ledger>.lock` `O_EXCL`, wrote the owner pid AFTERWARDS, reaped a lock whose recorded pid was provably gone, and released by `unlink`; the maintainer forced the stale-replacement interleaving and BOTH contenders returned successfully from `acquire()`, after which contender 1 deleted contender 2 live lock — reproduced in this lane own suites as exit 1 on the focused fixture, exit 1 on `verify-all`, cases 20/2 and 20/3 entering `write_durable` concurrently with `.tmp` collisions, and one focused run losing a finalization outcome. The lock is now a kernel-backed `fcntl.flock(LOCK_EX)` on a descriptor the BASH WRAPPER holds (`exec 9>>` on `<enforcement root>/.enforcement.lock`, flocked by an inheriting python child, so the lock lives on the shared open file description and survives that child exiting). NOTHING UNLINKS THE RENDEZVOUS ON ANY PATH — not acquisition, not stale recovery (which no longer exists), not release — so all three thefts are unreachable rather than mitigated; staleness is the kernel job, so no pid is consulted for any decision and the recorded pid is diagnostics only; `fstat(fd)` is compared against `lstat(path)` on `st_dev`/`st_ino` so a descriptor that does not refer to the file at the canonical pathname is refused; and release is `exec 9>&-` or shell death, so no exit path can leak a held lock or a stale lockfile and no EXIT trap is needed. Fixture case 22 arranges all three interleavings DETERMINISTICALLY and is non-vacuous by construction: each is first run against a faithful transcription of the round-3 algorithm embedded in the fixture, which MUST be fooled, before the production primitive MUST refuse with the inode unchanged; `T3-lock-is-releasable` prevents "refuses" being satisfied by a lock nobody can take. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 46 | ROUND-4 POST-BOARD R4-P1-2 — SHARED ENFORCEMENT STATE IS SEPARATED FROM THE COMMITTABLE EVIDENCE MIRROR, so two protocol-compliant detached worktrees at one SHA share one budget. Round 3 anchored the only ledger at `<adopter root>/.llm-dev/circuit-breaker/<id>.yaml`, and because the mandatory per-seat isolation protocol makes every worktree its own adopter root, the maintainer got ONE attempt in worktree A and ZERO in worktree B at the same commit. Enforcement now lives at `<git common dir>/llm-dev-circuit-breaker/<id>.yaml` — `git rev-parse --git-common-dir` is identical in every worktree of a repository — accepted only when `git rev-parse --show-toplevel` proves the adopter root IS a worktree top, with NO caller flag and NO environment override; the evidence mirror stays in-tree and committable; the budget is the UNION of both surfaces plus receipts plus the result ledger, so neither being empty can lower the count and no caller can choose the emptier surface; and `load_verified` REQUIRES `ledger_role` to name the surface it was read from. Fixture case 23 builds TWO REAL `git worktree add --detach` worktrees at one SHA with `attempt_budget: 1` and admits EXACTLY ONE provider call across both: 23b refuses B on the round floor (it reads a completed round written by another worktree) and 23c — the leg that isolates the attempt budget by making A FAIL so no completed round exists — refuses B on `reason=attempt-budget scope=durable-attempts`, both with B provider and local-probe markers absent and no receipt. Case 23e is the control: the byte-identical failing pair at `attempt_budget: 2` sees BOTH worktrees reach the provider and both claims land in ONE shared file. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 47 | ROUND-4 POST-BOARD R4-P1-3 — A ZERO-PROVIDER REFUSAL CONSUMES NO BUDGET. Round 3 placed the claim above pure CLI resolution and above every later usage check and disclosed the consequence as fail-closed; charging attempt budget for a refusal that reached no provider and no capability probe is a denial-of-budget surface, so that trade is reversed. Every side-effect-free validation and executable-resolution check now runs BEFORE the transaction (usage checks, the governing-manifest requirement, manifest readability, CLI binary resolution, provider-stem and allowlist guards, the intent cross-check, fallback-chain extraction, prompt-mode resolution and binding, `--model auto` resolution, the wrapper-owned runtime roots) and the atomic gate-and-claim runs immediately before the FIRST provider binary execution — the AGY `--help`/`auth status` preflight was moved down with it, because that preflight executes the provider binary. Fixture case 24 at `attempt_budget: 1` repeats three refusal classes THREE TIMES EACH — missing binary (exit 2), non-allowlisted provider stem (exit 1), and a later artifact-path refusal caught by the intent cross-check (exit 1) — and asserts after every one of the nine that NO ledger exists at all and no provider marker appeared; then 24d shows the following VALID dispatch still reaching the provider and consuming EXACTLY ONE attempt, and 24e shows the next valid dispatch refused, so the budget was enforced rather than merely unspent. | PASSED | test-pass | `bash examples/circuit-breaker-bound-fixture.sh` |
| 48 | ROUND-4 REPEAT-RUN EVIDENCE for the concurrency fix — a single pass is not evidence for a concurrency claim, and the round-3 notes themselves recorded a race iteration passing by luck. Cases 20 and 21 were extracted VERBATIM into a focused harness and run 12 times: 12/12 runs green with 0 failures, comprising 36 independent barrier-synchronized two-invocation races (12 runs x `race_iters=3`) carrying 108 race assertions, 12 `20e` non-vacuity controls, and 12 concurrent-finalization runs carrying 84 assertions. No `.tmp` collision and no lost outcome stamp occurred in any run. The reproduction command below runs the full fixture, which contains both cases; the 12x tally is recorded in D.4 section 9d. | PASSED | test-pass | `for i in 1 2 3 4 5 6 7 8 9 10; do bash examples/circuit-breaker-bound-fixture.sh \|\| exit 1; done` |
| 49 | ROUND-4 MECHANICAL GATE ITEMS — and shellcheck, now a REAL gate, proves they were not cosmetic. The assigned-and-never-read `here` in `scripts/verify-dispatch-wave.sh` is removed and the race fixture scalar `gov` is renamed `gov_manifest` so it no longer collides with the `local -a gov` array of the same name in `run_gated`. shellcheck was absent for rounds 1-3, so `verify-shellcheck.sh` soft-skipped at exit 2 and these two defects survived three review rounds unseen; with shellcheck 0.11.0 installed the verifier exits 0 here at `102 scripts clean at severity=warning`, and exits 1 at head `cedf47a` with exactly three warning-level findings — SC2034 at `verify-dispatch-wave.sh:155` and SC2128 + SC2178 at `circuit-breaker-bound-fixture.sh:1016,1034` — i.e. precisely these two items and nothing else. No pre-existing warning outside this lane was touched. | PASSED | command-exit-0 | `bash scripts/verify-shellcheck.sh` |

## Category coverage

| Category | Rows |
|----------|------|
| test | 1, 2, 3, 31, 32, 34, 35, 36, 37, 38, 45, 46, 47, 48 |
| scope | 4 |
| cardinality | 5, 11, 23, 24 |
| verdict-presence | 6, 12, 13, 14, 15, 16 |
| blocker-closure | 7 |
| branch | 8, 30 |
| post-board correction (2026-07-26, maintainer falsification; NO Round 4) | 30, 31, 32, 33, 34 |
| round-4 post-board correction (2026-07-26, maintainer instruction; NO Round 4 review round) | 45, 46, 47, 48, 49 |
| fallback disclosure (v1.8.0) | 9, 10, 17, 18, 19, 20 |
| manifest / artifact integrity | 21, 22, 25, 26, 27, 28, 29 |

The manifest declares no `cardinality_assertions[]` block; rows 11, 23 and
24 are D.6-side cardinality prerequisites counted directly from the receipt
inventory, the terminal dispatch record and the per-seat normalization
record.

## Rows deliberately NOT present

- **No strict-P3 receipts row.** The canonical row that
  `verify-d6-gate.sh --strict-p3` matches by exact Prerequisite text
  (v1.6+, issue #5) is absent by design. This lifecycle runs in
  provider-limited fallback mode and cannot carry that row honestly, so it
  is omitted rather than written with borrowed evidence. Consequently this
  artifact must be validated with
  `bash scripts/verify-d6-gate.sh review-board/wave-1-dispatch-controls/final-approval.md`
  and **not** with `--strict-p3`.
- **No `Advisory falsification blockers resolved` row.** Row 25 verifies the
  V2-I127 artifacts structurally, but the canonical strict-P3 row of that
  name is a *certification* prerequisite and is not claimed. The pass behind
  row 25 was run by the orchestrator itself with **no provider dispatch and
  no external family**; it adds a third set of hands, not a third family, and
  is explicitly not counted toward quorum. See
  `review-board/wave-1-dispatch-controls/post-board-falsification-adjudication.md`.
- **No B.1 glm/adversarial dispatch-bundle row.**
  `verify-family-dispatch.sh --require-complete` FAILS on that bundle
  (exit 1) with
  `route-redaction: secret-redaction: unredacted high-entropy token in
  wave-1-dispatch-controls-b1-glm-adv artifact`. It is a **secret-scanner
  false positive**, not a provenance defect: the flagged token is the benign
  fixture filename `authorized-sequential-missing-caveat.yaml`, quoted in the
  reviewer's own prose on line 177 of `B.1-glm-adversarial.md` — a hyphenated
  slug 40 characters long, over `HIGH_ENTROPY_TOKEN_RE`'s 32-character
  threshold in `scripts/_lib/route_redaction.py`. No secret is present and
  the named file exists in the repo. The bundle is *not* laundered into a
  PASSED row; the failure is disclosed here, in
  `post-board-falsification-adjudication.md`
  (`b1-glm-bundle-redaction-false-positive`), and in the retrospective. It
  does not affect the lifecycle verifier, which routes
  `provider_limited_fallback` receipts through the in-process
  fallback-provenance check rather than through
  `verify-family-dispatch.sh`, and which exits 0. **The reviewer's artifact
  was deliberately NOT edited to quiet the scanner** — doing so would mutate
  wrapper-attested bytes and break every hash binding in the receipt
  inventory.
- **No EH-15-A D.4 regression-coverage row.**
  `verify-d6-gate.sh` requires that row only under `--strict-p3`, which this
  deliverable cannot run. The D.4 fix summary deliberately carries no
  `## Regression Coverage (EH-15-A)` section: both fixture drivers are
  registered in `scripts/verify-all.sh`'s general fixture surface but not in
  the `eh15a_regression_fixtures` array that
  `verify-fix-summary-regressions.sh` consults, and registering them would
  mean editing a script that is itself part of this lane's reviewed delta,
  after the terminal round, with no review of that edit. Stated consequence:
  `bash scripts/verify-fix-summary-regressions.sh --manifest
  manifests/wave-1-dispatch-controls.yaml` is expected to FAIL and must not
  be run as a gate for this deliverable; the no-argument content-first scan
  that `verify-all.sh` performs correctly skips the summary. Recorded in
  `D.4-fix-summary.md` §7 and in the retro's `upgrade_path` item 6.
- **No self-receipting rows (G-self-receipt-1..5).** The receipt inventory is
  `schema_version: 2` and declares no `orchestrator_artifacts[]`, so the
  v1.9.5 framework-slice self-receipting rows do not apply.

## Verifier output notes (non-fatal)

`verify-lifecycle.sh --mode provider-limited-fallback` emits three advisory
info lines and still exits 0:

```
↳ F37-info: phase='B.1' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat
↳ F37-info: phase='D.2' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat
↳ F37-info: phase='D.5' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat
```

All three are advisory under strict-P3 for v1.7.0+ and none changes the exit
status. They are honest, and for this deliverable they are pointed: **all
three rounds provably overlapped**, but the overlap had to be established by
hand-comparing wrapper-owned timestamps —

- B.1: codex `02:40:59Z–02:45:57Z`, glm `02:41:08Z–02:46:39Z` (overlap 4m49s)
- D.2: codex `03:39:19Z–03:43:48Z`, glm `03:39:29Z–03:45:26Z` (overlap 4m19s)
- D.5: codex `04:40:17Z–04:44:52Z`, glm `04:40:26Z–04:44:02Z` (glm nested
  inside codex, overlap 3m36s)

— because no receipt carries a `dispatch_batch_id` and no parent-authored
wave ledger exists. Under mandatory per-seat worktree isolation each receipt
lives inside its own seat's adopter root, and the cross-worktree transport a
parent would need is exactly what #246 leaves UNIMPLEMENTED. **This board is
a live instance of the gap this deliverable documents.** It is recorded, not
patched: see `re_adjudication_queue[ra-246-parent-owned-wave-open]` and the
retrospective. Note also that the closeout brief for this lane asserted that
B.1's seats did not overlap; the wrapper evidence contradicts that and the
wrapper evidence is what this gate follows (`correction_to_orchestrator_brief`
in `B.1-provider-limited-record.yaml`).

**Row 3 run history and flake disclosure (every run, not only the green ones).**
`bash scripts/verify-all.sh` was run four times on this host during D.6 — three
exited 0 with `verify-all: PASSED (skipped: verify-shellcheck.sh
model-routing-neuralwatt-opencode-live-probe.py)` and one exited non-zero — plus
one further run on the round-4 corrected head, recorded as run 5.

| Run | Tree state | Result | Host load (1-min) |
|---|---|---|---|
| 1 | closeout artifacts present, untracked | PASSED, exit 0 | moderate |
| 2 | all closeout artifacts present, untracked | PASSED, exit 0 | moderate |
| 3 | **committed** (`bc3cc07`) | **FAILED, `verify-all: FAILED: dispatch-timeout-fixture.sh`** | ~29.8 |
| 4 | **committed** (`bc3cc07`) | PASSED, exit 0 | ~11.7 |
| 5 | **committed, round-4 head** (`e0be3d8`) — first run in which `verify-shellcheck.sh` actually LINTS rather than soft-skipping | **PASSED, exit 0**, `verify-all: PASSED (skipped: model-routing-neuralwatt-opencode-live-probe.py)` — one skip, not two; 0 failing assertions across the suite | ~9 |

Run 3's single failing assertion was `dispatch-timeout-fixture.sh` case E
(`FAIL E helper-signal: rc=1 (want 143) survivor=YES marker=no`), caused by
`PermissionError: [Errno 1] Operation not permitted` raised from
`os.killpg(pgid, signal.SIGKILL)` in
`scripts/_lib/process_timeout.py:86`, reached through the
`_forward_signal_and_die` path at `:107`. That is a process-group ownership
race in the signal-forwarding path that only appears when the host is
saturated: the load average was ~29.8 from concurrent sibling sessions. It is
the known flake class this host exhibits (`r27-version-signature-fixture.py`
probe deadlines and `dispatch-timeout-fixture.sh` case A/E process-group reap
timing).

Evidence that it is a flake and not a regression from this deliverable: the
same fixture was then re-run **standalone twice on the same committed tree**
and exited 0 both times (`bash examples/dispatch-timeout-fixture.sh` →
`dispatch-timeout-fixture: PASS`), and full run 4 on the same committed tree
exited 0 once the load dropped. This deliverable's delta also cannot reach
that fixture: `68b41d5` and its ancestors touch
`examples/dispatch-timeout-fixture.sh` only to add the governing
`--circuit-breaker-manifest` flag to its review dispatches, and case E does not
dispatch a review — it signals the timeout helper directly. Nothing in the
closeout commit `bc3cc07` touches `scripts/` at all.

Row 3 therefore reports PASSED on the strength of runs 1, 2 and 4 (including a
full green run on the exact committed tree), with run 3 disclosed here rather
than filtered out. A maintainer re-running `verify-all.sh` on a busy host
should expect this class of timing failure and re-run the named fixture
standalone before treating it as a real regression.

**Skips, and the one that stopped being a skip in round 4.** Runs 1-4 above both
skipped `verify-shellcheck.sh` (shellcheck was not installed) and
`model-routing-neuralwatt-opencode-live-probe.py` (opt-in, `LLM_DEV_VERIFY_LIVE_PROBES`
unset), and both were disclosed rather than counted as passes. **`shellcheck` 0.11.0
was installed on this host during the round-4 corrections**, so `verify-shellcheck.sh`
is no longer skipped by the harness and is reported at its real exit code — **0**,
`102 scripts clean at severity=warning` (row 49). That also retro-explains a real
gap: `verify-all.sh` counts exit 2 as *skipped* rather than *failed*, so a linter
sitting in a permanent soft-skip caught nothing for three rounds — and the two
warning-level findings it would have raised (row 49) survived all three. The
NeuralWatt live probe remains an opt-in skip and is still not claimed as coverage.

## Failure diagnosis

No row is `FAILED`. Nothing to diagnose and no loop-back is triggered.

For completeness, the loop-back map that *would* apply: `test` failure → D.4
fix pass; `scope` failure → D.4 fix pass; `verdict-presence` failure →
re-dispatch the missing reviewer / verifier; `blocker-closure` failure →
reopen the finding at D.2; `branch` failure → branch hygiene pass;
fallback-disclosure failure → repair the manifest's
`harness_blocked_families[]` / `re_adjudication_queue[]` evidence.

## Gate outcome

**PASSED** — all 34 rows carry `Result = PASSED` with an evidence class in
the allowed set, and every row's Reproduction was executed locally before
this artifact was written. Rows 31–34 were executed after the post-board
correction pass of 2026-07-26; row 30 was re-executed in its new ranged form,
which is the row the maintainer proved vacuous in its previous shape.

`bash scripts/verify-d6-gate.sh review-board/wave-1-dispatch-controls/final-approval.md`
exits 0.

PASSED here means the lifecycle/session-side gate passed under the
certification statement at the top of this file. It does not upgrade the
evidence mode, does not certify strict-P3, and does not confer merge
authority.

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean
release operations happened. The session author and orchestrator are
forbidden from committing, tagging, pushing, opening / merging PRs, creating
GitHub releases, or closing issues unless the user has explicitly authorized
those actions for this deliverable.

| Action | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit` | yes | no | Local commits only on `codex/wave-1-dispatch-controls`: `63b3ea3`, `b1aa367`, `68b41d5` (implementation + two D.4 fix passes), plus the additive closeout commit that adds this file. Authorized by the Lane B closeout orchestrator prompt. No commit amends or rebases any of the three reviewed lane commits (row 27). |
| `git tag` | no | yes | Not authorized; no tag exists for this deliverable. |
| `git push` | no | yes | Explicitly forbidden by the Lane B closeout prompt; the branch is local-only. |
| GitHub release | no | yes | Not authorized; no release drafted. |
| Issue closure | no | yes | #228 remains OPEN and is closable only after merge. #246 remains OPEN and must stay open; row 26 asserts no closing keyword is bound to it anywhere in this deliverable. |
| External / provider dispatch | no | yes | No provider was dispatched during this closeout. The board's six dispatches predate it; the post-board falsification pass was run locally with no provider call. |

## Merge-authority action grammar (v1.9.0+)

`merge_authority.mode: recommendation_only` (row 20). This artifact is a
recommendation only: no authority to mark a PR ready, merge, push, tag,
release, or close issues. The advisory board's terminal concurrence (codex
`Approve`, glm `Concur` at D.5) is a recommendation, not a certification and
not an authorization. A future merge requires the repository-recognized
explicit grant naming the exact PR.

## Honest provenance

The lifecycle receipts in
`review-board/wave-1-dispatch-controls/lifecycle-receipts.yaml` are
consistency-bound and locally generated: sha256 ties each recorded execution
to specific bytes, but the receipts themselves are unsigned. They are not
tamper-proof. HMAC-signed receipts and GitHub-attestation envelopes remain
the CI hardening path and are future work. That limitation is not incidental
for this deliverable — it is the same missing signing substrate that leaves
`no-tamper-evidence-over-review_rounds`,
`unsigned-free-form-override-attribution` and
`no-signed-or-anchored-time-source` open, and the post-board falsification
pass reproduced the concrete consequence: a one-field edit to
`review_rounds` flips `verify-circuit-breaker.sh` from exit 3 to exit 0.

Six dispatch bundles exist for three rounds because every seat ran in its own
detached worktree under the 2026-07-25 per-seat isolation directive. The
codex bundles carry the canonical `<phase>-dispatch-{intent,result}.yaml`
names recorded by the normalization pass; the glm bundles are name-qualified
`<phase>-glm-dispatch-{intent,result}.yaml` because per-seat isolation
produced same-named files that would otherwise have collided. No bytes were
altered in transport and every hash is recomputed at the canonical location.

The glm seats carry `evidence_cap: static-inspection` with
`evidence_trust_tier: attested-third-party` (route attestation profile
`neuralwatt-opencode-glm-5-2-v1`); the codex seats carry `evidence_cap:
direct-run`. No seat's cap was rounded up, even though the static-inspection
glm seats did in fact execute verifiers and defeat attempts inside their own
worktrees at D.2 and D.5. The gate rows above are the orchestrator's own
direct-run evidence and do not inherit any seat's evidence cap.

## Recommended next action for orchestrator

1. Treat the deliverable as review-complete under the fallback evidence mode
   only. Certification stays **HELD**.
2. Surface the HELD outcome and this gate to the maintainer for a decision on
   merge. Merge, if authorized, follows P8: fresh non-local clone (not a
   worktree), `--no-ff`, push from the fresh clone.
3. Keep **#228** OPEN until the implementation is merged, then close it
   against its own closure criteria. Keep **#246** OPEN indefinitely on this
   lane's evidence; record the parent-owned-wave residual on the tracker
   rather than closing it.
4. Leave both `re_adjudication_queue[]` items pending. Upgrading this
   evidence toward strict-P3 requires a genuine AGY `>= 1.1.1` build (not the
   local #198-buggy 1.1.0), a freshly re-pinned target, a replayed Gemini seat
   across B.1 / D.2 / D.5, **and** closure of the five disclosed residuals —
   see `docs/retros/wave-1-dispatch-controls-retro.md` → `upgrade_path`, whose
   items 4–6 are specific to this deliverable rather than generic
   provider-limitation boilerplate.
5. Pick up the four library/verifier defects this closeout filed and nobody
   owns yet: the route-redaction entropy false positive, the
   falsification-authority substring false positive, the EH-15-A registry
   coupling, and the receipt-schema assumption of one dispatch bundle per
   phase.
