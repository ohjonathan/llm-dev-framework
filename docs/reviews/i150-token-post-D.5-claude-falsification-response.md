---
id: i150-token-post-d5-claude-falsification-response
type: review
status: complete
deliverable_id: i150-token
phase: post-D.5-advisory-response
source: claude
certification: held
created: 2026-07-17
---

# i150-token post-D.5 Claude falsification response

## Source and disposition

Claude's advisory falsification comment on PR #229 reproduced five scanner
failures and compared each with `main`. The review is evidence, not a
certifying seat, and does not alter the exhausted round-4 board plan.

| Finding | Diff classification | Disposition |
|---|---|---|
| B1: column-zero `#` inside an open multiline SQL string is dropped | introduced by this slice | **accepted and corrected** |
| B2: `--` inside an open multiline SQL string is dropped | pre-existing; same missing-state root as B1 | **corrected with B1** within the bounded SQL-client surface |
| A: local `grep -E` can disagree with `git grep -E` for GNU escapes | pre-existing | recorded; not changed in this bounded correction |
| C: `#` after `$(...)` is misclassified in shell | pre-existing | recorded; outside the bounded SQL correction |
| D: `#` after `(` is misclassified in YAML plain scalars | pre-existing | recorded; outside the bounded SQL correction |

## Correction

`_SQL_LIKE.multiline_quotes` now carries the SQL single-quote delimiter.
`precompute_line_states` therefore marks a physical line beginning inside an
open SQL string as force-counted before `_classify_sql_client_line` or the
ordinary `--` / `/* ... */` stripper can reduce it. Existing executable
client-command lines still contribute an empty seed region, and top-level
SQLite `#` client comments still classify as comments.

The shared scanner conservatively treats a backslash before a quote as
escaped. For SQL modes where that is not the active escape rule, this can
keep string state open longer and overcount later comment-shaped text; it
cannot close the state early and suppress a genuine match. That is the
watch-item-safe direction.

Two end-to-end regressions and two direct pins are labeled `[post-D.5]`.
They are deliberately outside the frozen A1-A49 / P1-P49 matrix so the
historical Phase-C and D evidence is not rewritten or upgraded.

## Lifecycle effect

The immutable Phase-C target remains
`0bc87a5d253b9f2a01c9e872f75b31ef2b8fe658`; its D.2 and D.5 records apply
only to that target. This post-D.5 correction creates a newer uncertified PR
head. No B or D round is reopened, no new seat is dispatched, no prior
verdict is carried forward, and no evidence is upgraded. D.6 remains held,
strict P3 remains uncertified, and issues #150 and #207 remain open.

## Validation

- the full comment-aware end-to-end fixture passes, including both new SQL
  string-body regressions;
- the direct invariant fixture passes, including carried-state and
  force-count pins;
- `git diff --check` passes.
