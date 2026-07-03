---
id: v2-wave2-rp4-final-approval
deliverable_id: v2-wave2-rp4
role: final-approval
status: passed
deliverable_manifest_path: ../manifest/v2-wave2-RP4.yaml
regenerated: 2026-07-03
supersedes: pre-G1 final-approval (predated the G1 delta round)
---

# Final-Approval Gate — v2-wave2-rp4 (V2-RP-4 cache/run-state secret hygiene, strict-P3)

Strict-P3 D.6 closure for **V2-RP-4** — extending `route_redaction` secret-hygiene from the
route PROFILE (landed Wave 1) to the capability CACHE (Board D) and RUN-STATE snapshots
(Board A), hardening the `#api_key:` comment-key residual (no-space + zero-width / default-ignorable
obfuscation), folding the EH-3 `route_redaction` depth-audit pins, and closing the #109 `cli-probe`
GNU-timeout orphan-pipe residual via a `setsid` process-group kill.

**This artifact is REGENERATED for the G1 delta round** (Meta-Orchestrator adjudication + re-review,
2026-07-03). The prior final-approval predated the G1 fix and described the D.5 board as all-Approve,
which contradicted the committed codex D.5 verifier. This version records the G1 fix, the round-2
delta board, and the **honest** D.5 outcome (gemini + glm Approve; codex **Request changes** on a
mid-review *sequencing* note, adjudicated **resolved** in the D.3 verdict). See
[§ G1 delta round](#g1-delta-round-meta-adjudicated) below.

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
| 5 | **G1** at-rest exemption fixture fail-closes: identical secret content at a NON-exempt path flags; an exempted path with EDITED content flags (void-on-edit); the capture-time path ignores the registry. | PASSED | test-pass | `python3 examples/v2-wave2-rp4-at-rest-exemption-fixture.py` |
| 6 | **G1** at-rest exemption registry is a CLOSED SET — exactly 9 `(path, sha256)` pairs; fails-closed on any add / remove / hash-change (EH-6 drift-pin). | PASSED | command-exit-0 | `python3 examples/v2-wave2-rp4-at-rest-registry-closed-set-fixture.py >/dev/null 2>&1 && echo ok` |
| 7 | C1 integrity gates g1-g3 still PASS — hygiene did not weaken run-state integrity. | PASSED | command-exit-0 | `bash scripts/verify-run-state.sh` |
| 8 | Scope-lock intact: `route_trust.py` + `run_state_store.py` byte-unchanged vs origin/main (no writer this wave / C1 spine off-limits). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/run_state_store.py \| wc -l` (== 0) |
| 9 | Cardinality: no-space + zero-width comment-key variants covered by the hygiene fixture. | PASSED | command-exit-0 | `python3 examples/v2-wave2-rp4-cache-run-state-hygiene-fixture.py >/dev/null 2>&1 && echo ok` |
| 10 | Cardinality: D2-CODEX-001/002 default-ignorable-splice + URL-fragment regressions pinned. | PASSED | command-exit-0 | `python3 examples/v2-wave2-rp4-d2-splice-urlfrag-fixture.py >/dev/null 2>&1 && echo ok` |
| 11 | Cardinality: at-rest exemption registry pins one entry per pre-fix-flagged historical file (9 `- path:` entries). | PASSED | count-eq | `grep -c '^- path:' manifest/redaction-at-rest-exemptions.yaml` (== 9) |
| 12 | Cardinality: cli-probe GNU-timeout fallback carries a setsid process-group kill (`_PROBE_HAS_SETSID` marker present). | PASSED | count-gte | `grep -cE '_PROBE_HAS_SETSID' scripts/cli-probe.sh` (>= 1) |
| 13 | Cardinality: `route_trust.py` byte-unchanged (no writer this wave). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/route_trust.py \| wc -l` (== 0) |
| 14 | Cardinality: `run_state_store.py` byte-unchanged (C1 spine off-limits). | PASSED | count-eq | `git diff origin/main..HEAD -- scripts/_lib/run_state_store.py \| wc -l` (== 0) |
| 15 | Verdict-presence: canonical D.3 verdict present (`author-direct-with-external-lens`; Preserved blockers: None; Approve; carries the **G1 delta re-review** section). | PASSED | file-exists | `test -f review-board/v2-wave2-RP4-D.2-verdict.md` |
| 16 | Verdict-presence: three D.5 verifier artifacts present (codex + gemini + glm), ≥1 carrying `direct-run` evidence (codex direct-run; glm attested-third-party direct-run). | PASSED | count-gte | `ls review-board/v2-wave2-RP4-D.5-codex-verifier.md review-board/v2-wave2-RP4-D.5-gemini-verifier.md review-board/v2-wave2-RP4-D.5-glm-verifier.md \| wc -l` (>= 3) |
| 17 | Blocker-closure: canonical verdict carries no OPEN / preserved blocker line (D2-CODEX-RP4-002 is a should-fix residual; Finding B is FIXED via the G1 at-rest exemption — neither is a preserved blocker). | PASSED | grep-empty | `awk '/^## Preserved blockers/,/^## Verdict/' review-board/v2-wave2-RP4-D.2-verdict.md \| grep -E '^- \*\*ID:\*\*'` (no match) |
| 18 | Branch hygiene: working tree clean; branch ahead of origin/main by ≥1 commit (the behind-N delta reflects sibling `model-routing` merges into origin/main, reconciled at merge, not at the session gate). | PASSED | count-gte | `git rev-list --count origin/main..HEAD` (>= 1) |
| 19 | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` has a wrapper-attested execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `bash scripts/verify-lifecycle.sh manifest/v2-wave2-RP4.yaml --mode strict-p3` |

## Board provenance

Nine PRIMARY review verdicts (B.1 ×3 + D.2 ×3 + D.5 ×3) wrapper-attested in
`review-board/v2-wave2-RP4-receipts.yaml`, plus a **G1 delta re-review** (D.2 ×3 + D.5 ×3) after the
D.4 fix. Author family `anthropic` is excluded from every reviewer slot.

- **B.1 board (design-vs-charters):** codex (peer) / gemini (alignment) / glm (adversarial) all
  **Approve**.
- **D.2 board (code correctness):** gemini (alignment) + glm (peer) **Approve**; codex (adversarial)
  **Request changes** across four rounds — 5 of its 6 findings were fixed + regression-pinned in-wave
  and not re-raised; the sole open round-4 finding (D2-CODEX-RP4-002) is adjudicated an accepted
  should-fix residual (see below).
- **D.5 board (verify):** gemini (`static-inspection`, no-shell family) + glm
  (`attested-third-party`, `direct-run`) **Approve**; codex (`direct-run`) **Request changes** — but
  its sole "Not satisfied" row is a *mid-D.5 sequencing* observation ("lifecycle stayed pending
  because the D.5 verifier receipts are still absent"), NOT a G1 code finding. Every substantive check
  it ran was Satisfied. **Adjudicated resolved** in the D.3 verdict (footnotes ²/³): once all three
  D.5 receipts landed, `verify-lifecycle.sh --mode strict-p3` = `strict_p3_review_complete` (exit 0,
  re-confirmed). It is **not** a merge blocker.

glm receipts carry `evidence_trust_tier: attested-third-party` (`route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`) with committed `.route-attestation/*.live-probe.yaml` sidecars.

<a id="g1-delta-round-meta-adjudicated"></a>
## G1 delta round (Meta-adjudicated)

**G1 (the merge-gating defect).** T2's hardened KV-literal / comment-key scanner
(`route_redaction.scan_text_for_secrets`) is correct at capture time, but on the **integration tree**
the committed-artifact RE-SCAN in `verify-family-dispatch.sh` retroactively FAILED on **four**
historical GLM bundles — `eh-1-route-trust-pins-D.2-glm-peer` (merged via PR #142, on origin/main) +
the Wave-1 trio `v2-wave1-RP4` **B.1 / D.2 / D.5** — whose *illustrative fake secrets*
(`#api_key: <lit>`, `token: <lit>`, `api-key: <lit>`) in historical review prose / stderr sidecars
validated clean before the hardening. That breached runbook **§8** ("existing receipts validate
unchanged") and **§11** (grandfathered historical receipts); editing those receipts is a **§2 hard
stop**.

**The fix (in-slice; `route_redaction.py` is T2's sole-writer).** A hash-pinned, **at-rest-only**
exemption: `manifest/redaction-at-rest-exemptions.yaml` pins each of the **9** flagged files by exact
`(path, sha256)`, consulted by exactly ONE new function, `route_redaction.scan_committed_artifact`,
wired into `verify-family-dispatch`'s two committed-file re-scan sites and **nowhere else**.
Capture-time scanning (`dispatch-family-review`) and the cache / run-state persist path
(`run_state_store.scan_json_blob`, `capability_cache`) call `scan_text_for_secrets` directly and never
reach the registry — a new secret is caught exactly as before. **Void on edit** (raw-byte
`sha256_file` gate at the call sites + the registry key). `scan_text_for_secrets` is byte-unchanged.
The **closed-set pin** (row 6) freezes the allowlist at exactly 9 entries so no future exemption lands
without a reviewed fixture diff. **§8/§11 restored, no historical receipt modified.**

**Delta board outcome.** D.2 delta (code) — codex + gemini + glm all **Approve** (at-rest-only scope,
void-on-edit, exact 9-entry pinning, `scan_text_for_secrets` byte-unchanged, no receipt-inventory
edits). D.5 delta (verify) — gemini + glm **Approve**; codex **Request changes** on the mid-D.5
sequencing note above, **adjudicated resolved** in the D.3 verdict → `strict_p3_review_complete`.

**Finding B disposition.** Previously carried as an "accepted exemption / tooling follow-up" — now
**FIXED in-slice** via the G1 at-rest exemption. The 3 negative fixtures prove at-rest-only +
void-on-edit + capture-time-ignores-registry; the closed-set fixture freezes the allowlist.

**Meta re-review round 2 (2026-07-03).** Cleared the G1 fix as sound end-to-end; required (no new
board) the closed-set registry pin (row 6), THIS regenerated artifact (Major 2), a void-on-edit
docstring de-overclaim (docstring-only), the rp2 SKIP→`skipped` fix in `verify-all.sh`, and a D.4
addendum on the delta round's receipt-inventory practice. All landed this round. Details in
`review-board/v2-wave2-RP4-D.4-fix-summary.md` § Addendum.

## Failure diagnosis

No row is `FAILED`. All 19 prerequisites are `Result=PASSED` with an allowed evidence class, and the
strict-P3 lifecycle delegation (`verify-lifecycle.sh --mode strict-p3`) exits 0 with
`status=strict_p3_review_complete`.

**Accepted should-fix residual — D2-CODEX-RP4-002 (explicitly NOT an open blocker).** codex's round-4
D.2 lens flags a *visible* combining-mark splice (`#apíkey:`, which renders with a visible accent)
that evades the key normalizer. Adjudicated in the canonical D.3 verdict as an **accepted should-fix
residual**, a tracked follow-up, **not a merge blocker**, on three grounds: (a) it is *visible*,
human-detectable homoglyph/obfuscation — not the invisible zero-width / default-ignorable smuggling
class the wave charter targets (that invisible class WAS fixed: D2-CODEX-001/003); (b) the fix is
broad, regression-prone, and does not close the unbounded visible-obfuscation space; (c) codex's
documented non-convergence on open-ended security surfaces, adjudicated by the consolidator with
operator sign-off. The two non-author families (gemini alignment, glm peer) reviewed the fixed code
and both **Approve**; the glm B.1 adversarial lens independently classified this same class as
informational / out-of-named-scope (F1). Recorded as a tracked follow-up; the `Preserved blockers`
section of the canonical verdict is **None**.

## Gate outcome

PASSED — all 19 prerequisites `Result=PASSED` with Evidence class ∈ the allowed set, and the
strict-P3 lifecycle receipt check exits 0 with `status=strict_p3_review_complete`.

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean release operations happened.
The session author and orchestrator are forbidden from committing beyond the in-worktree session
commit, tagging, pushing, opening / merging PRs, creating GitHub releases, or closing issues unless the
user has explicitly authorized those actions for this deliverable. No such authorization is recorded for
V2-RP-4; every release-side operation below is DEFERRED to the maintainer.

| Action          | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit`    | yes                    | no                       | in-worktree commits on `v2/w2-rp4-hygiene` (D.5 board landing + G1 D.4 fix + round-2 + this D.6 gate) |
| `git tag`       | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| `git push`      | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| GitHub release  | no                     | yes                      | deferred — no user authorization for V2-RP-4 |
| Issue closure   | no                     | yes                      | deferred — no user authorization for V2-RP-4 |

## Recommended next action for orchestrator

PASSED. Merge per P8 using a **fresh non-local clone** (not this worktree), `--no-ff`, and push from
the fresh clone. Because `origin/main` advanced under the sibling `model-routing` workstream after
this branch was cut, the merge — not this session gate — is where the behind-N delta is reconciled.
Do NOT auto-merge; hold for maintainer authorization. Track D2-CODEX-RP4-002 as a should-fix
follow-up.
