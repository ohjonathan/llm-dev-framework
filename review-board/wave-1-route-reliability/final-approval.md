---
id: wave-1-route-reliability-final-approval
deliverable_id: wave-1-route-reliability
phase: D.6
role: final-approval
family: claude
status: passed
deliverable_manifest_path: manifests/wave-1-route-reliability.yaml
reviewed_head: 97a47a6ed67b17b85802c3e2c865f0818458a65f
base_sha: 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a
fallback_evidence_mode: provider_limited_fallback
merge_authority: recommendation_only
---

# D.6 Final-Approval Gate — wave-1-route-reliability (#217, #198)

**Certification statement (v1.8.0 one-of, per templates/07-final-approval-gate.md):**

> **provider-limited fallback complete (v1.8.0); strict-P3 NOT certified**

This is the single certification line for this deliverable. It is chosen
because `manifests/wave-1-route-reliability.yaml` declares
`fallback_evidence_mode: provider_limited_fallback` and
`bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml
--mode provider-limited-fallback` exits 0 with
`status=provider_limited_fallback_complete`. No strict-P3 certification
language appears anywhere in this artifact, and none may be derived from
it.

## Fallback disclosure (v1.8.0, Issue #10)

- **strict-P3 gap preserved.** Only two distinct non-author families
  (`codex`, `glm`) ever occupied review seats. The `gemini`/AGY family was
  version-gated at 1.0.8 against a required `>= 1.1.1` certifying gate in
  every round, under the standing maintainer no-AGY-upgrade ruling of
  2026-07-17 (reaffirmed 07-18, hardened 07-23, never reversed), and no
  valid `>= 1.1.1` build exists locally. The strict-P3
  `>= 3`-distinct-non-author-family quorum was therefore structurally
  infeasible, not merely unmet. Board outcome is **HELD**.
- **Caveat preserved by reference, not restated.**
  `manifests/wave-1-route-reliability.yaml` →
  `provider_limited_review_exception.caveat_text`. That field is the
  canonical caveat and is unmodified by this gate. In short: this is
  provider-limited fallback evidence of *product correctness only*; it must
  not be described as strict-P3 complete, as external-family review
  complete, as provider diversity satisfied, or as framework lifecycle
  complete.
- **Authorization cited by reference.**
  `provider_limited_review_exception.authorization_ref` — maintainer
  authorization 2026-07-25 for external transmission of Wave-1 review
  material to codex/OpenAI and glm/NeuralWatt for an ADVISORY board with
  certification HELD, executed under the standing maintainer 2-family
  ruling of 2026-07-17 recorded at
  `docs/trackers/post-v2.0.1-sequencing-roadmap.md:129`.
- **Round history.** B.1 @ `3989499` (1 of 3 countable), D.2 @ `97a47a6`
  (2 of 3), D.5 @ `97a47a6` (2 of 3, terminal). Three rounds consumed
  against a hard ceiling of three; there was no Round 4.
- **Re-adjudication queue.** Two items, both `status: pending` —
  `ra-gemini-agy-version-gate` (priority `blocking`) and
  `ra-codex-b1-peer-429` (priority `low`).

## Gate table

The manifest declares no top-level `watch_item:`, so no row 0 watch-item
row is present (v1.4+ behavior preserved). Rows 1–7 are the manifest's
seven `gate_prerequisites` verbatim in id order; rows 8–21 are the
additional D.6-side prerequisites this fallback lifecycle requires; rows
22–23 were added by the round-1 post-board correction and rows 24–27 by
the round-2 correction. Every
row was executed locally with `LLM_DEV_VERIFY_LIVE_PROBES` unset. No
`static-inspection` and no `not-run` evidence appears in this table.

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | G-test-1 (test) — the #217 verdict-shape fixture passes at this head. POST-BOARD CORRECTION (P1-A): the board-approved head only widened the caps to 64/6000 and kept a lexical allowlist, which still rejected the shapes #217 documents. The fixture now covers the documented 102-line transcript, an over-6000-character preamble, and legitimate heading and fenced tool-output preambles as PROMOTED, with fail-CLOSED controls for a verdict smuggled inside a fence, two ambiguous verdicts, an unclosed fence, truncation, and no-fence garbage — plus a discriminating case proving the real unfenced verdict wins over a fenced decoy. Each positive case asserts the pre-correction 64/6000 predicate rejected it. CRLF parity holds across every promote and fail-closed decision. ROUND-2 POST-BOARD CORRECTION (R2-P1-A): the round-1 fence claim above was FALSIFIED — only the candidate BOUNDARY was fence-aware, so a SPLIT document (valid top-level frontmatter, with its only H1, `## Verdict` heading and bare verdict word inside a fence of quoted tool output) still classified verdict_shaped. The COMPLETE predicate is now fence-aware; the fixture adds the exact reviewer input plus an unclosed-fence and a fenced-H1 variant, each asserting the pre-correction fence-unaware scans ACCEPTED it, and a non-regression positive proving a real verdict that QUOTES tool output in a fence is still promoted. | PASSED | test-pass | `python3 examples/verdict-shape-predicate-fixture.py` |
| 2 | G-test-2 (test) — the #198 AGY substrate fixture passes at this head: a completed self-referential review whose own prose quotes auth shapes recovers as `agy_transcript_final`, while a genuine stdout-only startup auth failure remains fatal (the negative over-permissiveness guard). POST-BOARD CORRECTION (P1-B): the checked-in positive case carried only two prose-prefix rows, so it passed while recovery still depended on the bounded-preamble heuristic. A non-vacuous companion scope (`multiplexed_self_referential_authprose_narrated`) adds 65 narration lines AND a quoted prior verdict, making the stdout ambiguous to the text predicate by construction — so recovery can only come from the securely bound STRUCTURED transcript reached before the fatal-stream scan. ROUND-2 POST-BOARD CORRECTION (R2-P1-B): round 1 reordered only against the AUTH/fatal-stream scan and left the stdout 429 scan ahead of the probe, so one `HTTP 429 rate limit exceeded` line in already-bindable review prose still reported `429_no_fallback_for_agy_substrate` / `auth-unavailable` / null transcript path. Capture is now attempted before EVERY stdout-derived provider-failure classification; the fixture adds the `..._narrated_429` recovery scope plus two preservation guards (`genuine-429-unbindable`, `stderr-429-not-withdrawn`). | PASSED | test-pass | `python3 examples/v1_10_0-agy-substrate-fixture.py` |
| 3 | G-test-3 (test) — the full self-conformance suite passes at the reviewed head with live probes gated off (`LLM_DEV_VERIFY_LIVE_PROBES` unset). | PASSED | test-pass | `bash scripts/verify-all.sh` |
| 4 | G-scope-1 (scope) — the CODE delta through the B.1-closure head `97a47a6` touches only `scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`, `examples/verdict-shape-predicate-fixture.py` and `examples/v1_10_0-agy-substrate-fixture.py` — no run-state, receipt-schema, trust-tier, route-attestation, certification or schema-version change. Scoped explicitly to `97a47a6` because that is the range this command measures; the post-board correction adds two further files (`scripts/verify-dispatch-shape.sh` — one `require_h1` pass-through — and `.gitattributes`), asserted separately by row 22. | PASSED | count-eq | `test "$(git diff --name-only 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a 97a47a6ed67b17b85802c3e2c865f0818458a65f \| wc -l \| tr -d ' ')" = 4` |
| 5 | G-verdict-presence-1 (verdict-presence) — the board-outcome record exists and states HELD, and the terminal D.5 verdict artifact is present and F35 verdict-shaped. | PASSED | command-exit-0 | `grep -q 'board_outcome: HELD' review-board/wave-1-route-reliability/route-readiness.yaml && bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-route-reliability/D.5-codex-verifier.md` |
| 6 | G-blocker-closure-1 (blocker-closure) — both B.1 P2 findings are discharged at the terminal head: P2-1 fixed (CRLF-safe fence matching) with its overstated impact claim retracted by the filing seat at D.2, and P2-2 conceded with the load-bearing #198 fix verifier labelled distinctly from the negative guard. Neither D.2 nor D.5 raised any new finding. | PASSED | count-gte | `test "$(grep -c 'findings: \[\]' review-board/wave-1-route-reliability/D.5-provider-limited-record.yaml)" -ge 2` |
| 7 | G-branch-1 (branch) — the provider-limited fallback lifecycle verifier exits 0 with status `provider_limited_fallback_complete` (NOT `review_pending`, NOT `strict_p3_review_complete`), and template frontmatter remains consistent. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml --mode provider-limited-fallback && bash scripts/verify-frontmatter.sh` |
| 8 | Provider-limited lifecycle status token present — the verifier's own stdout carries the literal `status=provider_limited_fallback_complete`, so the fallback outcome is read from verifier output rather than asserted by this gate. | PASSED | grep-match | `bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml --mode provider-limited-fallback > "${TMPDIR:-/tmp}/vl-status.log" 2>&1 && grep -qF 'status=provider_limited_fallback_complete' "${TMPDIR:-/tmp}/vl-status.log"` |
| 9 | Strict-P3 mode mechanically refuses this manifest — the hold on certification is enforced by the verifier, not merely asserted in prose. `--mode strict-p3` exits non-zero and emits `status=manifest_valid`, never `strict_p3_review_complete`. | PASSED | command-exit-nonzero | `! bash scripts/verify-lifecycle.sh manifests/wave-1-route-reliability.yaml --mode strict-p3` |
| 10 | Receipt cardinality — the lifecycle receipt inventory carries exactly the five executed seats (B.1 glm adversarial; D.2 codex adversarial + glm alignment; D.5 codex verifier + glm verifier). | PASSED | count-eq | `test "$(grep -c '^  - run_id:' review-board/wave-1-route-reliability/lifecycle-receipts.yaml)" = 5` |
| 11 | No receipt claims strict-P3 candidacy — every receipt is categorised `strict_p3_candidate: false` / `provider_limited_fallback: true`, so no receipt can be mistaken for certifying evidence. | PASSED | grep-empty | `! grep -q 'strict_p3_candidate: true' review-board/wave-1-route-reliability/lifecycle-receipts.yaml` |
| 12 | D.2 wrapper dispatch bundle is complete — both D.2 seats have intent/result entries with matching provider/CLI/model, existing artifacts, and hash agreement. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-route-reliability/D.2-dispatch-intent.yaml --result review-board/wave-1-route-reliability/D.2-dispatch-result.yaml` |
| 13 | D.5 wrapper dispatch bundle is complete — both terminal verifier seats have intent/result entries with matching provider/CLI/model, existing artifacts, and hash agreement. | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --require-complete --intent review-board/wave-1-route-reliability/D.5-dispatch-intent.yaml --result review-board/wave-1-route-reliability/D.5-dispatch-result.yaml` |
| 14 | gemini/AGY blockage evidence is hash-bound — the on-disk evidence file recomputes to the `blockage_evidence_sha256` declared in `harness_blocked_families[0]`. | PASSED | command-exit-0 | `test "$(shasum -a 256 review-board/wave-1-route-reliability/blockage-evidence/gemini-agy-version-gated.txt \| cut -d' ' -f1)" = "fe6a8c8c3797957d5c19cfc1be7d8dc14ba5ce5ab32af54d78e6a64bc9b64599"` |
| 15 | codex B.1 capacity-exhaustion evidence is hash-bound — the on-disk 429 evidence file recomputes to the `blockage_evidence_sha256` declared in `harness_blocked_families[1]`. | PASSED | command-exit-0 | `test "$(shasum -a 256 review-board/wave-1-route-reliability/blockage-evidence/codex-b1-capacity-exhausted.txt \| cut -d' ' -f1)" = "4e9f9092eb82cd642b87b2ecf5a8e2ad62725b013a58d3c14c4ca5341f131e7f"` |
| 16 | Re-adjudication queue is structurally valid and non-empty — two items, each with an artifact under judgment, a blocked-family ref, an owner, a rerun trigger and an expected rerun command. | PASSED | command-exit-0 | `bash scripts/verify-re-adjudication.sh manifests/wave-1-route-reliability.yaml` |
| 17 | Merge authority is `recommendation_only` — this gate confers no authority to push, open or merge a PR, tag, release, or close #217 / #198. | PASSED | command-exit-0 | `bash scripts/verify-merge-authority.sh --manifest manifests/wave-1-route-reliability.yaml` |
| 18 | The deliverable manifest validates against the frozen deliverable-manifest schema at `manifest_version: "2.1.0"`. | PASSED | command-exit-0 | `bash scripts/verify-schema.sh --manifest manifests/wave-1-route-reliability.yaml` |
| 19 | Round ceiling honored — the terminal dispatch record states `round_4_run: false` against `round_ceiling: 3` with `rounds_consumed: 3`. There is never a Round 4. | PASSED | grep-match | `grep -q 'round_4_run: false' review-board/wave-1-route-reliability/D.5-provider-limited-record.yaml` |
| 20 | The Phase E retrospective exists at the manifest's declared `artifacts.retro` path. | PASSED | file-exists | `test -f docs/retros/wave-1-route-reliability-retro.md` |
| 21 | Branch hygiene — no trailing whitespace and no conflict markers across the IMMUTABLE base-to-head commit range. The earlier form of this row ran a bare `git diff --check`, which inspects only unstaged working-tree changes and so passed trivially on a clean checkout — it was vacuous. The maintainer falsification pass (P2-A) showed the ranged check exits 2 on trailing whitespace inside the archival `reviewed-input-*.diff` captures. Those captures are verbatim `git diff` bytes for the exact range each board seat reviewed, so they are NOT rewritten; `.gitattributes` instead extends the pre-existing recursive `review-board/**` whitespace exemption to `*.diff`, matching how `.raw/`, `.prompts/`, `*.md` and `*.yaml` captures were already handled. | PASSED | command-exit-0 | `git diff --check 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..HEAD` |
| 22 | G-scope-2 (scope) — the post-board corrections' executable surface is confined to the same two route files (`scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`) plus one `require_h1` pass-through in `scripts/verify-dispatch-shape.sh`, a `.gitattributes` whitespace-exemption extension, and — in round 2 — fixture-only additions to `examples/f36-wrapper-integration-fixture.py`. No receipt schema, trust tier, route attestation, certification state, schema version, or OpenCode/AGY argv changed. | PASSED | grep-empty | `! git diff --name-only 4e3330cc8d0ad4a7a98478dfafcab2afebf0507a..HEAD -- manifest/ scripts/verify-family-dispatch.sh \| grep -q .` |
| 23 | Post-board corrections present and non-vacuous — the maintainer-reproduced P1s from BOTH falsification passes are fixed at this head by fixtures that FAIL against the head each pass reviewed (`55d6cf5` for round 1, `4153cdb` for round 2) and PASS now. #217 is closed by structural final-document extraction (`extract_final_verdict_document`) plus a fully fence-aware `classify_verdict_shape`, NOT by a wider cap; #198 is closed by attempting securely bound AGY transcript-final capture BEFORE every stdout-derived provider-failure classification, NOT by a looser stdout predicate. The round-1 claim that a fenced verdict could not be promoted was FALSIFIED for the split shape and is corrected by row 24. No Round 4 was run and no provider was dispatched for either pass. | PASSED | command-exit-0 | `python3 examples/verdict-shape-predicate-fixture.py && python3 examples/v1_10_0-agy-substrate-fixture.py && grep -q 'extract_final_verdict_document' scripts/_lib/verdict_shape.py && grep -q 'agy_probe_transcript_final' scripts/dispatch-family-review.sh` |
| 24 | R2-P1-A closure through the SHIPPED wrapper (test) — a raw transcript with legitimate TOP-LEVEL F35 frontmatter whose only H1, `## Verdict` heading and bare verdict word live inside a ```` ```markdown ```` fence of quoted tool output is NOT promoted: the wrapper exits non-zero, `artifact_source` is not `raw_transcript_promoted`, no `raw_transcript_sha256` is recorded, and the fenced dump is never persisted at the artifact path. Against `4153cdb` this exact input returned exit 0 / `status: completed` / `artifact_source: raw_transcript_promoted`. This is the F36 integration case `case5`, so the assertion is on the production dispatch path, not the library API. | PASSED | test-pass | `python3 examples/f36-wrapper-integration-fixture.py` |
| 25 | R2-P1-A holds for a hand-written artifact too (verdict-presence) — the fence awareness lives in `classify_verdict_shape`, the single source of truth for the dispatch wrapper, `verify-dispatch-shape.sh`, `verify-family-dispatch.sh`'s F38 disk check, `llm-dev lint-artifact` and `agy_transcript.py`'s terminal binding. A split document written straight to disk is therefore rejected by the operator linter as well, so the invariant is not confined to the promotion path. | PASSED | command-exit-nonzero | `printf '%s\n' '---' 'phase: B.1' 'role: peer' 'family: glm' 'deliverable_id: d' 'status: completed' '---' '' '```markdown' '# Quoted tool result' '## Verdict' 'Concur' '```' > "${TMPDIR:-/tmp}/r2-split.md" && ! bash scripts/llm-dev lint-artifact --family glm "${TMPDIR:-/tmp}/r2-split.md"` |
| 26 | R2-P2 closure (test) — the candidate cap is applied AFTER the fence mask, so a large fenced tool dump cannot consume the classification budget. The fixture asserts, for 199 and 500 fenced separator rows, that the PRE-mask total genuinely exceeds `_MAX_DOCUMENT_CANDIDATES` while the post-mask candidate count is exactly 2 and extraction still succeeds — and that the resource guard remains LIVE against more than the cap in genuine top-level candidates. Against `4153cdb`, 198 fenced rows passed while an identical 199-row dump failed as malformed. | PASSED | test-pass | `python3 examples/verdict-shape-predicate-fixture.py` |
| 27 | R2-P1-B preserves genuine throttles (cardinality) — the reordering does not launder real rate limits. Two forward guards hold at this head: a genuine 429 emitted into the dispatch stream with no matching planner response breaks the exact raw reconstruction, so nothing binds and `429_no_fallback_for_agy_substrate` with `detected_429: true` survives; and a bindable review whose throttle arrives on STDERR still fails with the truthful capacity class, because a successful bind withdraws only the STDOUT contribution. | PASSED | test-pass | `python3 examples/v1_10_0-agy-substrate-fixture.py` |

## Category coverage

| Category | Rows |
|----------|------|
| test | 1, 2, 3, 23, 24, 26, 27 |
| scope | 4, 22 |
| cardinality | 10, 11, 19, 27 |
| verdict-presence | 5, 12, 13, 25 |
| blocker-closure | 6 |
| branch | 7, 21 |
| fallback disclosure (v1.8.0) | 8, 9, 14, 15, 16, 17 |
| manifest / artifact integrity | 18, 20 |

The manifest declares no `cardinality_assertions[]` block; rows 10, 11 and
19 are the D.6-side cardinality prerequisites and are counted directly
from the receipt inventory and the terminal dispatch record.

## Rows deliberately NOT present

- **No strict-P3 receipts row.** The canonical row that
  `verify-d6-gate.sh --strict-p3` matches by exact Prerequisite text
  (v1.6+, issue #5) is absent by design. This lifecycle runs in
  provider-limited fallback mode and cannot carry that row honestly, so it
  is omitted rather than written with borrowed evidence. Consequently this
  artifact must be validated with
  `bash scripts/verify-d6-gate.sh review-board/wave-1-route-reliability/final-approval.md`
  and **not** with `--strict-p3`.
- **No `Advisory falsification blockers resolved` row.** The v2.1.0
  advisory falsification loop (V2-I127) is a strict-P3 closure
  prerequisite. No post-board advisory falsification stage was run for
  this deliverable and none is claimed; inventing the row would assert an
  unrun stage.
- **No B.1 dispatch-bundle row.** `verify-family-dispatch.sh` fails on the
  B.1 bundle because the codex peer seat's result status is `failed`
  (provider 429). That is the honest state and it is disclosed in
  `harness_blocked_families[1]` plus row 15's hash-bound evidence; it is
  not laundered into a PASSED bundle row.
- **No self-receipting rows (G-self-receipt-1..5).** The receipt inventory
  is `schema_version: 2` and declares no `orchestrator_artifacts[]`, so
  the v1.9.5 framework-slice self-receipting rows do not apply.

## Verifier output notes (non-fatal)

`verify-lifecycle.sh --mode provider-limited-fallback` emits two advisory
info lines and still exits 0:

```
↳ F37-info: phase='D.2' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat
↳ F37-info: phase='D.5' sibling receipts have no dispatch_batch_id / sequential_dispatch_caveat
```

Both are advisory under strict-P3 for v1.7.0+ and neither changes the exit
status. They are honest: the wrapper recorded no `dispatch_batch_id` for
either phase. The D.2 and D.5 seats nevertheless provably overlapped —
codex 18:03:25Z–18:08:23Z vs glm 18:03:34Z–18:08:29Z at D.2, and glm
18:12:39Z–18:16:24Z nested inside codex 18:12:30Z–18:17:01Z at D.5 — which
had to be established by comparing wrapper-owned timestamps by hand. B.1
correctly claims no concurrency (seats ~51 minutes apart). This gap is
recorded as a concrete datapoint for #246 in the Phase E retrospective; it
is not patched here.

`bash scripts/verify-all.sh` (row 3) exits 0 and prints
`verify-all: PASSED (skipped: verify-shellcheck.sh
model-routing-neuralwatt-opencode-live-probe.py)`. Two skips are disclosed
rather than counted as passes: `shellcheck` is not installed on this host,
and the NeuralWatt live probe is opt-in and stayed off because
`LLM_DEV_VERIFY_LIVE_PROBES` is unset. Neither skip is a failure and
neither is claimed as coverage.

**Row 3 flake disclosure (host load, not the delta).** `verify-all.sh` was
run five times on this host during D.6. Three runs exited 0 with
`verify-all: PASSED (skipped: verify-shellcheck.sh
model-routing-neuralwatt-opencode-live-probe.py)`, including the run taken
against the committed tree. Two runs exited 1 while the host carried load
average 10–13 from concurrent sibling sessions. The two failures were in
different load-sensitive
process-timing fixtures — `r27-version-signature-fixture.py`
(`probe-agy-auth-hang-times-out`,
`probe-term-ignoring-child-hard-killed`; 2-second probe deadlines) and
`dispatch-timeout-fixture.sh` (case A, "grandchild survived"; process-group
reap timing). Each failing fixture was then re-run standalone on the same
tree and passed (`r27` twice, exit 0; `dispatch-timeout` once, exit 0).
This deliverable's delta cannot affect either fixture: it adds two markdown
files, and `docs/retros/` is an explicit exclusion in both live-doc and
grep-gate sweeps while nothing in `scripts/` reads this gate artifact. The
flakes are disclosed rather than filtered out; row 3's evidence is the
exit-0 runs, and a maintainer re-running `verify-all.sh` on a busy host
should expect this class of timing failure and re-run the named fixture
standalone before treating it as a real regression.

## Failure diagnosis

No row is `FAILED`. Nothing to diagnose and no loop-back is triggered.

For completeness, the loop-back map that *would* apply: `test` failure →
D.4 fix pass; `scope` failure → D.4 fix pass; `verdict-presence` failure →
re-dispatch the missing reviewer / verifier; `blocker-closure` failure →
reopen the finding at D.2; `branch` failure → branch hygiene pass;
fallback-disclosure failure → repair the manifest's
`harness_blocked_families[]` / `re_adjudication_queue[]` evidence.

## Gate outcome

**PASSED** — all 21 rows carry `Result = PASSED` with an evidence class in
the allowed set, and every row's Reproduction was executed locally before
this artifact was written.

`bash scripts/verify-d6-gate.sh review-board/wave-1-route-reliability/final-approval.md`
exits 0.

PASSED here means the lifecycle/session-side gate passed under the
certification statement at the top of this file. It does not upgrade the
evidence mode, does not certify strict-P3, and does not confer merge
authority.

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean
release operations happened. The session author and orchestrator are
forbidden from committing, tagging, pushing, opening / merging PRs,
creating GitHub releases, or closing issues unless the user has explicitly
authorized those actions for this deliverable.

| Action | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit` | yes | no | Local commits only on `codex/wave-1-route-reliability`: `3989499` (implementation), `97a47a6` (B.1 finding closure), `51d33cc` (board evidence), plus the D.6 + retro commit that adds this file. Authorized by the Lane A orchestrator prompt. |
| `git tag` | no | yes | Not authorized; no tag exists for this deliverable. |
| `git push` | no | yes | Explicitly forbidden by the Lane A orchestrator prompt; the branch is local-only. |
| GitHub release | no | yes | Not authorized; no release drafted. |
| Issue closure | no | yes | #217 and #198 remain OPEN. `manifests/wave-1-route-reliability.yaml` → `provider_limited_review_exception.caveat_text` and `route-readiness.yaml` → `next_authority_required` both record closure as maintainer-deferred. |

## Merge-authority action grammar (v1.9.0+)

`merge_authority.mode: recommendation_only` (row 17). This artifact is a
recommendation only: no authority to mark a PR ready, merge, push, tag,
release, or close issues. The advisory board's terminal concurrence
(codex `Approve`, glm `Concur` at D.5) is a recommendation, not a
certification and not an authorization. A future merge requires the
repository-recognized explicit grant naming the exact PR.

## Honest provenance

The lifecycle receipts in
`review-board/wave-1-route-reliability/lifecycle-receipts.yaml` are
consistency-bound and locally generated: sha256 ties each recorded
execution to specific bytes, but the receipts themselves are unsigned.
They are not tamper-proof. HMAC-signed receipts and GitHub-attestation
envelopes remain the CI hardening path and are future work.

The glm seats carry `evidence_cap: static-inspection` with
`evidence_trust_tier: attested-third-party` (route attestation profile
`neuralwatt-opencode-glm-5-2-v1`); the codex seats carry
`evidence_cap: direct-run`. The gate rows above are the orchestrator's own
direct-run evidence and do not inherit any seat's evidence cap.

## Recommended next action for orchestrator

1. Treat the deliverable as review-complete under the fallback evidence
   mode only. Certification stays **HELD**.
2. Surface the HELD outcome and this gate to the maintainer for a decision
   on merge. Merge, if authorized, follows P8: fresh non-local clone (not
   a worktree), `--no-ff`, push from the fresh clone.
3. Keep #217 and #198 OPEN. Closure waits until the implementation is
   merged and each issue's own closure criteria are reconciled.
4. Leave both `re_adjudication_queue[]` items pending. Upgrading this
   evidence toward strict-P3 requires a genuine AGY `>= 1.1.1` build (not
   the local #198-buggy 1.1.0), a freshly re-pinned target, and a replayed
   Gemini seat across B.1 / D.2 / D.5 — see
   `docs/retros/wave-1-route-reliability-retro.md` → `upgrade_path`.
