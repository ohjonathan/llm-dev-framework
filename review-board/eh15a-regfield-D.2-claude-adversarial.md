---
phase: D.2
role: adversarial
family: claude
deliverable_id: eh15a-regfield
status: completed
evidence_labels_used: []
---

# Adversarial Review - eh15a-regfield / D.2 / claude

## Attack surfaces

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Shell syntax of all three scripts | yes | `bash -n scripts/verify-d6-gate.sh scripts/verify-all.sh scripts/verify-fix-summary-regressions.sh` | rc=0, clean |
| D.4 verifier positive/negative controls | yes | ran pass / absent-unrun / non-code-code-touch fixtures | 0 / 1 / 1 as required; correct failure messages |
| D.6 strict-P3 conjunct controls | yes | ran pass / absent-unrun / missing-regression-row via `--strict-p3 --skip-dispatch-verification` | 0 / 1 / 1; each fails for the intended reason |
| v2.0.0+ manifest bypasses row | yes | missing-regression-row fixture with pass manifest | rejected: "requires a Gate-table row whose Prerequisite is 'D.4 regression coverage verified'" |
| Row cites a different manifest/fix-summary | yes | read `verify-d6-gate.sh` REGRESSION_ROW block (`row_manifest != manifest_path` / `row_fix_summary != expected_fix_summary`) + independent direct invocation of verifier against `$effective_manifest` | spoof-resistant; row is attestation, real check is direct run |
| Reproduction-column eval | yes | read gate (`shlex.split` only, no exec; `bash "$regression_script" --manifest "$effective_manifest"`) | Reproduction cell never executed; verifier run against CLI manifest, not the row's command |
| Absent / unregistered fixture passes | yes | absent-unrun control + `verify_all_mentions` textual check | absent fixture fails closed on both existence and suite-mention |
| Non-code row hides code changes | yes | non-code-code-touch fixture; `git diff-tree` on cited SHA | rejected when cited commit touches `.py`/non-prose paths |
| Content-based vs merge-base | yes | read verifier: content-first glob + section-presence skip; no `origin/main`/merge-base scoping | content-based, confirmed (closes B3) |
| Scope / forbidden surfaces | yes | `git diff --stat origin/main`; manifest `forbidden_paths` | only allowed paths touched; `strict_p3_core`, receipt/manifest schemas untouched |
| EH-15 B/C overclaim | yes | tracker diff | row says "A implemented — board pending; B/C remain proposed"; no overclaim |
| Full credential-free suite | yes | `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` | `verify-all: PASSED` (rc=0); EH-15-A fixture loops execute and pass |

## Findings

### Blocking

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|

None. Every certification, escape-hatch, fixture, and scope attack I attempted failed closed as designed. The B.1 should-fixes are genuine boundaries but do not rise to blockers for this Tier-A slice (see below).

### Should-fix

- **B1-SF-1 (not upgraded; acceptable Tier-A residual).** The verifier enforces "≥1 Regression Coverage data row" and validates rows that are present, but does not prove that *every* finding or *every* code-touching D.4 commit is represented. A fix author can omit a finding from the table entirely and ship code with no fixture. Confirmed by reading `validate_summary` (iterates present rows only; no cross-check against the per-blocker/commit tables). This is completeness enforcement, which the proposal §5 places above Tier A ("name a present fixture the suite runs"). Recommend leaving as reviewer-discipline boundary for A; fold completeness into B, or add a follow-up lint that reconciles Regression Coverage finding IDs against the Per-blocker fix table.
- **B1-SF-2 (not upgraded; acceptable Tier-A residual).** The non-code contradiction check only inspects commits whose `## Commits` "Blocker addressed" cell contains the finding id (substring match). A code change parked in a commit whose label omits the finding id — or a finding with no commit row at all beyond one benign match — escapes the code-touch rejection. Confirmed in `commit_rows`/`validate_summary` (`finding in blocker` gating). The escape hatch is therefore a review-memory gate, not tamper-proof; the D.5 board is the backstop. Acceptable for A; consider widening the contradiction check to all D.4-round commits (not just row-labeled ones) in B.

### Minor

- **B1-MN-1 restated.** "Suite-exercised" is `verify_all_mentions` — a substring match against `scripts/verify-all.sh` text, not execution tracing. The shipped `eh15a-registered-regression-fixture.sh` *is* actually executed (verify-all.sh:1622), but a future row could cite a fixture that appears only inside a comment. Tighten later if abused.
- Substring finding-id matching (`finding in blocker`, `finding in ...`) can collide loosely (e.g. `B1` inside `B12`). No exploit found in the shipped fixtures; note for future hardening.

## Verdict

Approve

The implementation is content-based, stays inside the manifest's allowed paths, leaves `strict_p3_core` and the receipt/manifest schemas untouched, and does not overclaim EH-15 B/C. All positive fixtures pass and all negative controls (absent/unrun D.4, code-touching non-code, absent/unrun D.6, missing regression row) fail closed for the correct reasons; the D.6 conjunct cannot certify a v2.0.0+ fix-summary manifest without an exercised regression row, the row cannot redirect the real check to a different manifest/fix-summary, and the Reproduction column is never evaluated. B1-SF-1 and B1-SF-2 are real completeness/labeling boundaries but are correctly scoped out of Tier A and belong to sub-parts B/C; they are not blockers. Clear to proceed to D.5/D.6.
