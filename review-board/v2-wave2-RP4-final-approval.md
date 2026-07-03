---
id: v2-wave2-rp4-final-approval
deliverable_id: v2-wave2-rp4
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/v2-wave2-RP4.yaml
---

# Final-Approval Gate — v2-wave2-rp4 (V2-RP-4 cache/run-state secret hygiene, strict-P3)

Strict-P3 D.6 closure for **V2-RP-4** — extending `route_redaction` secret-hygiene from the
route PROFILE (landed Wave 1) to the capability CACHE (Board D) and RUN-STATE snapshots
(Board A), hardening the `#api_key:` comment-key residual (no-space + zero-width / default-ignorable
obfuscation), folding the EH-3 `route_redaction` depth-audit pins, and closing the #109 `cli-probe`
GNU-timeout orphan-pipe residual via a `setsid` process-group kill.

**strict-P3 certified.** Every required `(phase, role, family)` tuple across **B.1 + D.2 + D.5**
(review families **codex** / **gemini** / **glm**; author family `anthropic` excluded from every
reviewer slot) is backed by a wrapper-attested execution receipt in
`review-board/v2-wave2-RP4-receipts.yaml`, and `scripts/verify-lifecycle.sh manifest/v2-wave2-RP4.yaml
--mode strict-p3` exits 0 with `status=strict_p3_review_complete`. The canonical D.3 verdict
(`review-board/v2-wave2-RP4-D.2-verdict.md`) preserves **no blocker** and returns **Approve**; the
two C1-spine files (`route_trust.py`, `run_state_store.py`) are byte-unchanged vs `origin/main`.

The v1.8.0 one-of certification line is: **strict-P3 certified**.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | T2 hygiene fixtures pass — cache/run-state comment-key (no-space + zero-width/default-ignorable) hygiene fixture exits 0. | PASSED | test-pass | `python3 examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py` |
| 2 | T2 EH-3 depth-audit regression fixture exits 0 (entropy / decode-suppression / URL-query / endpoint-origin / adversarial false-negatives). | PASSED | test-pass | `python3 examples/v2-wave2-rp4-eh3-depth-audit-fixture.py` |
| 3 | T2 cli-probe bounded-completion fixture exits 0 (orphan-pipe reaped by whole-group TERM→grace→KILL under both host + setsid-fallback supervisors). | PASSED | test-pass | `python3 examples/v2-wave2-rp4-cli-probe-bounded-completion-fixture.py` |
| 4 | T2 D.2 splice + URL-fragment regression fixture exits 0 (D2-CODEX-001 default-ignorable splice + D2-CODEX-002 benign-URL-fragment, both scanners). | PASSED | test-pass | `python3 examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py` |
| 5 | C1 integrity gates g1-g3 still PASS — hygiene did not weaken run-state integrity. | PASSED | command-exit-0 | `bash scripts/verify-run-state.sh` |
| 6 | Scope-lock intact: `route_trust.py` + `run_state_store.py` byte-unchanged vs origin/main (no writer this wave / C1 spine off-limits). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/run_state_store.py \| wc -l` (== 0) |
| 7 | Cardinality: no-space + zero-width comment-key variants covered by the hygiene fixture. | PASSED | command-exit-0 | `python3 examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py >/dev/null 2>&1 && echo ok` |
| 8 | Cardinality: D2-CODEX-001/002 default-ignorable-splice + URL-fragment regressions pinned. | PASSED | command-exit-0 | `python3 examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py >/dev/null 2>&1 && echo ok` |
| 9 | Cardinality: cli-probe GNU-timeout fallback carries a setsid process-group kill (`_PROBE_HAS_SETSID` marker present). | PASSED | count-gte | `grep -cE '_PROBE_HAS_SETSID' scripts/cli-probe.sh` (>= 1) |
| 10 | Cardinality: `route_trust.py` byte-unchanged (no writer this wave). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/route_trust.py \| wc -l` (== 0) |
| 11 | Cardinality: `run_state_store.py` byte-unchanged (C1 spine off-limits). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/run_state_store.py \| wc -l` (== 0) |
| 12 | Verdict-presence: canonical D.3 verdict present (`author-direct-with-external-lens`; Preserved blockers: None; Approve). | PASSED | file-exists | `test -f review-board/v2-wave2-RP4-D.2-verdict.md` |
| 13 | Verdict-presence: three D.5 verifier artifacts present (codex + gemini + glm), ≥1 carrying `direct-run` evidence (codex direct-run; glm attested-third-party direct-run). | PASSED | count-gte | `ls review-board/v2-wave2-RP4-D.5-codex-verifier.md review-board/v2-wave2-RP4-D.5-gemini-verifier.md review-board/v2-wave2-RP4-D.5-glm-verifier.md \| wc -l` (>= 3) |
| 14 | Blocker-closure: canonical verdict carries no OPEN / preserved blocker line (D2-CODEX-RP4-002 is a should-fix residual, NOT a preserved blocker). | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/v2-wave2-RP4-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` (no match) |
| 15 | Branch hygiene: working tree clean; branch ahead of origin/main by 18 commits (behind 12 reflects the sibling `model-routing` merges into origin/main — reconciled at merge, not at the session gate). | PASSED | count-gte | `git rev-list --count origin/main..HEAD` (>= 1; observed 18) |
| 16 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` has a wrapper-attested execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/v2-wave2-RP4.yaml --mode strict-p3` |

## Board provenance

Nine review verdicts (B.1 ×3 + D.2 ×3 + D.5 ×3) wrapper-attested in
`review-board/v2-wave2-RP4-receipts.yaml`. B.1 board: codex (peer) / gemini (alignment) / glm
(adversarial) all **Approve**. D.2 board: gemini (alignment) + glm (peer) **Approve**; codex
(adversarial) **Request changes** across four rounds — 5 of its 6 findings were fixed + regression-pinned
in-wave and not re-raised; the sole open round-4 finding (D2-CODEX-RP4-002) is adjudicated as an
accepted should-fix residual (see below). D.5 board: codex (`direct-run`) + gemini
(`static-inspection`, no-shell family) + glm (`attested-third-party`, `direct-run`) all **Approve**.
glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` sidecars.
Author family `anthropic` is excluded from every reviewer slot.

## Failure diagnosis

No row is `FAILED`. All 16 prerequisites are `Result=PASSED` with an allowed evidence class, and the
strict-P3 lifecycle delegation (`verify-lifecycle.sh --mode strict-p3`) exits 0 with
`status=strict_p3_review_complete`.

**Accepted should-fix residual — D2-CODEX-RP4-002 (explicitly NOT an open blocker).** codex's round-4
D.2 lens flags a *visible* combining-mark splice (`#apíkey:`, which renders with a visible accent) that
evades the key normalizer: an ordinary (non-`Cf`) combining mark splits the key before `PROFILE_KV_RE`
captures it. This is adjudicated in the canonical D.3 verdict as an **accepted should-fix residual**, a
tracked follow-up, **not a merge blocker**, on three grounds: (a) it is *visible*, human-detectable
homoglyph/obfuscation — not the invisible zero-width / default-ignorable smuggling class the wave
charter targets (that invisible class WAS fixed: D2-CODEX-001/003); (b) the fix (normalizing/stripping
all combining marks or widening the frozen key-capture char class) is broad, regression-prone, and does
not close the unbounded visible-obfuscation space; (c) codex's documented non-convergence on open-ended
security surfaces, per board protocol adjudicated by the consolidator with operator sign-off. The two
non-author families (gemini alignment, glm peer) reviewed the fixed code and both **Approve**; the glm
B.1 adversarial lens independently classified this same class as informational / out-of-named-scope
(F1). Recorded as a tracked follow-up; the `Preserved blockers` section of the canonical verdict is
**None**.

## Gate outcome

PASSED — all 16 prerequisites `Result=PASSED` with Evidence class ∈ the allowed set, and the
strict-P3 lifecycle receipt check exits 0 with `status=strict_p3_review_complete`.

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean release operations happened.
The session author and orchestrator are forbidden from committing beyond the in-worktree session
commit, tagging, pushing, opening / merging PRs, creating GitHub releases, or closing issues unless the
user has explicitly authorized those actions for this deliverable. No such authorization is recorded for
V2-RP-4; every release-side operation below is DEFERRED to the maintainer.

| Action          | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit`    | yes                    | no                       | in-worktree commit on `v2/w2-rp4-hygiene` (D.5 GLM board landing + this D.6 gate) |
| `git tag`       | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| `git push`      | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| GitHub release  | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| Issue closure   | no                     | yes                      | deferred — no user authorization for V2-RP-4 |

## Recommended next action for orchestrator

PASSED. Merge per P8 using a **fresh non-local clone** (not this worktree), `--no-ff`, and push from
the fresh clone. Because `origin/main` advanced by 12 commits under the sibling `model-routing` (PR #141)
workstream after this branch was cut, the merge — not this session gate — is where the behind-12 delta is
reconciled. Do NOT auto-merge; hold for maintainer authorization. Track D2-CODEX-RP4-002 as a should-fix
follow-up.
