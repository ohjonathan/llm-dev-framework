---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.2 Adversarial Closure Check Round 5 - v1-11-1-release-integrity

## ADV-R4-1 / ADV-R4-2 Closure

Read the Round 4 section of `review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and the latest `scripts/llm-dev` commit:

- `9d35528` (`v1.11.1 R2 D.4 round 4: close ADV-R4-1/R4-2 strip-scanner parser gaps`) replaces the two regexes with `_strip_link_spans()` and `_strip_html_tags()`.
- `bash examples/live-docs-version-fixture.sh` passed all 15 assertions, including case 7f and case 7g.
- `bash scripts/verify-all.sh` passed end-to-end.

Direct closure harness evidence:

- `R4-1 reproduction: quoted link title after balanced parens should fail` -> `rc=1`.
- `R4-2 reproduction: > inside quoted HTML attr should fail` -> `rc=1`.
- `positive control: plain current title should pass` -> `rc=0`.
- `positive control: current title with trailing CI badge should pass` -> `rc=0`.
- Fail-closed controls also held: unbalanced link span -> `rc=1`; unclosed HTML tag -> `rc=1`.

ADV-R4-1 and ADV-R4-2 are closed.

## New In-Scope Findings

### ADV-R5-1 - Escaped close-paren in an inline link destination leaks hidden title text

`_strip_link_spans()` tracks paren depth and quoted strings, but it does not account for backslash-escaped `)` inside an inline link destination. The scanner treats the escaped close-paren as the end of the `](...)` span, leaving the following hidden link title in the visible approximation.

Reproduction README line:

`# Fixture Framework - v3.0.0 [docs](https://example.invalid/a\) "v3.1.0")`

Direct evidence:

- Expected: stale banner hit (`rc=1`), because `v3.1.0` is only in the inline link destination/title span.
- Actual: `verify-live-docs: PASS` (`rc=0`).

This is inside the recorded approximation: inline link destinations+titles are explicitly stripped. It is not nested reference resolution, entity handling, autolink handling, or another accepted hardening-note class.

### ADV-R5-2 - `>` inside an inline HTML comment leaks hidden comment text

The HTML-comment skipping in `_first_visible_line()` correctly handles comment-only leading lines, and `_strip_html_tags()` strips basic raw HTML spans. But for a visible stale title followed by an inline HTML comment, `_first_visible_line()` returns the whole stripped line. `_strip_html_tags()` then treats the comment as a generic `<...>` span and stops at the first `>`, even though an HTML comment closes at `-->`. Hidden comment content after that `>` leaks into the matcher.

Reproduction README line:

`# Fixture Framework - v3.0.0 <!-- > v3.1.0 -->`

Direct evidence:

- Expected: stale banner hit (`rc=1`), because `v3.1.0` is only inside an HTML comment.
- Actual: `verify-live-docs: PASS` (`rc=0`).

This is inside the recorded approximation: HTML comments are explicitly non-rendered content in scope.

## Verdict

Request changes

Round 4's exact reproductions are closed and the suite is green, but the two new probes are still in-scope hidden-content evasions of the same banner matcher. Both allow a stale visible title to pass by placing the current version only in non-rendered content that the approximation claims to strip.
