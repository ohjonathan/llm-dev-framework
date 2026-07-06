---
phase: B.1
role: adversarial
family: claude
deliverable_id: eh15a-regfield
status: completed
evidence_labels_used: []
---

# Adversarial Review - eh15a-regfield / B.1 / claude

## Attack surfaces

| Attack surface | In scope? | Evidence attempted | Result |
| --- | --- | --- | --- |
| Code fix certifies without naming an existing suite-exercised fixture | Yes | `bash scripts/verify-fix-summary-regressions.sh .../absent-unrun-D.4-fix-summary.md` → rc=1 (`fixture ... does not exist` + `not visibly exercised`) | Cited `code` rows are enforced (exist + mentioned in verify-all.sh). Bypass only via row *omission* (see SF-1) — completeness of the table is not enforced. |
| Prose-only finding abuses non-code escape hatch after touching code | Yes | Built a summary marking `SMUGGLE` non-code, real code-touching SHA present but its `Blocker addressed` cell not carrying the finding id → rc=0 | Contradiction check inspects only commits *labeled* with the finding id; an unlabeled code commit evades (SF-2). The labeled-commit case is caught (`non-code-code-touch` control rc=1). |
| D.6 conjunct is certification-bound, not just verify-all-bound | Yes | D.6 `absent-unrun` and `missing-row` controls under `verify-d6-gate.sh --strict-p3` → both rc=1 | Bound. Conjunct runs before lifecycle delegation, re-executes `verify-fix-summary-regressions.sh --manifest` under `set -e`, and requires the Gate-table row. |
| Gate-table row spoofs another manifest / fix-summary / repro command | Yes | Code read `verify-d6-gate.sh` REGRESSION_ROW (lines 1181–1382) | Not spoofable: row `--manifest`/fix-summary arg is resolved-path-compared to the effective manifest, and the gate runs the verifier itself against `effective_manifest` — the row's command is never executed. |
| Forward-only is content-based, not branch-history-based | Yes | Read `verify-fix-summary-regressions.sh` (require = manifest_version ≥ 2.0.0 AND section present; no-path scan skips summaries lacking the section) | Content-based (version + `## Regression Coverage (EH-15-A)` presence). No git-history dependency. |
| Both mandatory controls present (pass + must-fail absent/unrun) | Yes | Ran all four smoke checks + read `verify-all.sh` 1621–1676 | Present and registered: pass-D.4/rc0, absent-unrun-D.4/rc1, pass-D.6/rc0, absent-unrun-D.6/rc1, plus non-code-code-touch and missing-row extras. |
| Scope limited to Tier A only | Yes | `git diff --name-only origin/main..HEAD -- strict_p3_core.py schemas` → 0; working-tree changeset filtered against allowed_paths → nothing outside scope | Contained. Only the 8 allowed paths + fixtures + review-board artifacts touched; `strict_p3_core`, receipt/manifest schemas, and templates other than 14 untouched. |

## Findings

### Blocking

| ID | Description | Evidence | Reproduction | Suggested action |
|----|-------------|----------|--------------|------------------|

None.

### Should-fix

- **SF-1 — Table completeness is not enforced, so a code fix can certify by omitting its row.** The verifier validates only the rows that are present (and requires ≥1 data row), but never cross-checks the `## Regression Coverage` rows against the `## Commits` / per-blocker tables. A code fix whose finding is simply absent from the Regression Coverage table faces no fixture requirement. Evidence: `scripts/verify-fix-summary-regressions.sh` `validate_summary()` iterates `rows` only; no closure over commits/blockers. This matches the documented contract (per-present-row validation) but leaves the "every code fix cites a fixture" intent enforceable only by the reviewing board. Suggested: at minimum document the residual trust boundary; ideally require every `## Commits` row that touches a code path to have a matching `code` Regression Coverage row.

- **SF-2 — Non-code contradiction check is scoped to labeled commits, so code can be smuggled into an unlabeled commit.** `matching = [(sha, blocker) ... if finding in blocker]` (line 327) inspects only commits whose `Blocker addressed` cell contains the finding id. Placing the actual code change in a separately-labeled commit lets a `non-code` row with `no fixture — documented` pass despite code being touched. Reproduction: a D.4 summary with `| SMUGGLE | non-code | no fixture — documented |`, a docs-only commit labeled `SMUGGLE`, and code-touching SHA `70849326…` labeled `unrelated cleanup` → `verify-fix-summary-regressions.sh` exits 0. The documented guarantee is "the row's *cited* commit," so this is a residual limitation, not a contract break. Suggested: document the boundary, or contradiction-check every commit in the D.4 round rather than only the finding-labeled ones.

### Minor

- **MN-1 — "visibly exercised by verify-all.sh" is implemented as a substring/basename mention, not proof of invocation.** `verify_all_mentions()` (lines 187–194) passes on any textual occurrence of the ref (or, for `scripts/…`, its basename) anywhere in `verify-all.sh` — including a comment or an unrelated string. A cited fixture that is merely mentioned but not run would satisfy the check. Acceptable as a Tier-A heuristic; worth a comment noting the check is textual-mention, not execution.

- **MN-2 — Cardinality assertions are vacuous while the slice is uncommitted.** All scope assertions use `git diff --name-only origin/main..HEAD`; the EH-15-A work currently lives entirely in the working tree (HEAD == origin/main == `5f6d091c`), so they read 0 regardless of content. They become meaningful only once the branch carries commits. Verified scope for this review directly against the working tree instead (contained). No action needed beyond ensuring the D.4/D.6 run occurs on a committed branch.

## Verdict

Approve

Adversarial pass found no blocker. The four stated Tier-A guarantees hold and are proven by must-fire controls: cited code rows require an existing, suite-mentioned fixture; the non-code escape hatch rejects a labeled code-touching commit; the D.6 conjunct is certification-bound and re-runs the verifier independently (row not spoofable); forward-only is content-based; and scope is contained to Tier A (strict_p3_core, receipt/manifest schemas, and non-14 templates untouched). The two should-fix items (SF-1, SF-2) are completeness gaps outside the documented contract — deliberate-evasion residual trust boundaries a reviewing board is expected to catch — not certification blockers.
