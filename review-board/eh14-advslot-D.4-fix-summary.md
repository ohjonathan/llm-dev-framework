---
id: eh14-advslot-D.4-fix-summary
deliverable_id: eh14-advslot
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: review-board/eh14-advslot-D.2-verdict.md
template_version: 1.1.0
status: completed
---

# Fix Summary - eh14-advslot / D.4

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| None | No D.2 preserved blockers were recorded. | N/A | N/A | D.2 canonical verdict |

## Should-fix disposition

| Finding ID | Disposition | Rationale |
|------------|-------------|-----------|
| B1-SF-G-blocker-closure | addressed | `G-blocker-closure` now detects canonical bullet rows, `- ID:` rows, and table-shaped preserved-blocker rows; the EH-14 fixture exercises canonical, table, missing-file, missing-heading, and empty-section cases. |
| D2-SF-G-verdict-presence | addressed | `G-verdict-presence` now counts the exact D.2 roster artifacts only: claude adversarial, gemini alignment, and glm peer. The EH-14 fixture proves non-roster D.2 markdown files do not pad the count. |
| D2-SF-mutable-tree | deferred-to-release-hygiene | Reviewers flagged that the board currently certifies a working tree rather than a committed tree-ish. This D.4 artifact does not merge, tag, or claim release completion. Final approval must report the chosen commit/stage disposition honestly. |
| D2-SF-no-machine-classifier | accepted-by-spec | EH-14 explicitly encodes the asymmetry in Template 05 rendered bytes and declared `prompt_inputs[]`, not wrapper behavior. The fixture now labels the strip/render check as fixture-local illustration. |

## Test-anchor additions

| Test file | Test name | Closes finding | Satisfies spec anchor | Evidence |
|-----------|-----------|----------------|-----------------------|----------|
| examples/eh14-adversarial-slot-asymmetry-fixture.py | `G-verdict-presence ignores non-roster D.2 md files` | D2-SF-G-verdict-presence | EH-14 board gate hardening | direct-run |
| examples/eh14-adversarial-slot-asymmetry-fixture.py | `G-verdict-presence counts exactly the three D.2 roster artifacts` | D2-SF-G-verdict-presence | EH-14 board gate hardening | direct-run |
| examples/eh14-adversarial-slot-asymmetry-fixture.py | `G-blocker-closure detects a table-shaped preserved blocker row` | B1-SF-G-blocker-closure | EH-14 blocker-closure fail-closed guard | direct-run |
| examples/eh14-adversarial-slot-asymmetry-fixture.py | `clean adversarial prompt passes blind review with --max-residual-bytes 0` | EH-14 zero-residue assertion | Spec §6 fixture requirement | direct-run |

## Spec deviations declared

None.

## Scope-lock proof

- `scripts/dispatch-family-review.sh` untouched.
- Templates 03/04/06 untouched.
- No strict-P3 semantics, evidence-label, receipt-schema, trust-tier, or historical artifact edits.
- Template 05 alone carries version `1.1.0`; historical receipts remain untouched.

## Regression count

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 0 |
| Preserved blockers REMAINING (re-deferred or not addressed) | 0 |
| Should-fix guard hardenings addressed | 2 |
| New fixture assertions added | 4 |

## Smoke checks after fix

| Check | Result | Evidence |
|-------|--------|----------|
| EH-14 fixture | PASSED | `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py` |
| Frontmatter | PASSED | `bash scripts/verify-frontmatter.sh` |
| Manifest schema | PASSED | `check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml manifest/eh14-advslot.yaml` |
| Strict-P3 manifest | PASSED | `bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml` |
| B.1 dispatch bundle | PASSED | `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-B.1-dispatch-intent.yaml --result review-board/eh14-advslot-B.1-dispatch-result.yaml` |
| D.2 dispatch bundle | PASSED | `bash scripts/verify-family-dispatch.sh --require-complete --manifest manifest/eh14-advslot.yaml --intent review-board/eh14-advslot-D.2-dispatch-intent.yaml --result review-board/eh14-advslot-D.2-dispatch-result.yaml` |

## Commits

| SHA | Finding addressed | Message |
|-----|-------------------|---------|
| pending-final-commit-or-maintainer-stage | D2-SF-mutable-tree | EH-14 implementation branch remains unmerged and untagged in this session. |
