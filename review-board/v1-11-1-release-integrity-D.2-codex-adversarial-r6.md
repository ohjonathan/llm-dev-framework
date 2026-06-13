---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.2 Adversarial Closure Check Round 6 - v1-11-1-release-integrity

## ADV-R5-1 / ADV-R5-2 Closure

Read the Round 5 section of `review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and the latest `scripts/llm-dev` commit:

- `76b084f` (`v1.11.1 R2 D.4 round 5: close ADV-R5-1/R5-2 CommonMark-semantics gaps`) adds backslash-escape handling in `_strip_link_spans()` and comment-to-`-->` handling in `_strip_html_tags()`.
- `bash examples/live-docs-version-fixture.sh` passed all 17 assertions, including case 7h and case 7i.
- `bash scripts/verify-all.sh` passed.

Direct closure harness evidence:

- `ADV-R5-1 escaped-paren destination` -> expected stale-banner failure, got `rc=1`.
- `ADV-R5-2 embedded-gt inline HTML comment` -> expected stale-banner failure, got `rc=1`.
- `positive control: plain current title` -> expected pass, got `rc=0`.
- `positive control: current title with trailing CI badge` -> expected pass, got `rc=0`.

ADV-R5-1 and ADV-R5-2 are closed.

## New In-Scope Findings

### ADV-R6-1 - Pointy-bracket inline destination with `)` still leaks hidden destination text

`_strip_link_spans()` tracks parentheses and quotes, but it does not track CommonMark pointy-bracket destinations. A literal `)` inside `<...>` closes the scanner's `](...)` span early, leaving the rest of the hidden destination in the visible approximation.

Reproduction README line:

`# Fixture Framework - v3.0.0 [docs](<https://example.invalid/a) v3.1.0>)`

Direct evidence:

- Expected: stale banner hit (`rc=1`), because `v3.1.0` is only in the inline link destination.
- Actual: `verify-live-docs: PASS` (`rc=0`).

This is inside the recorded approximation: inline link/image destinations are explicitly stripped. A control without `)` inside the pointy destination failed closed with `rc=1`.

### ADV-R6-2 - Multi-line link-reference definition title can become the "visible" banner

`_first_visible_line()` skips the first `[label]: ...` line, but not the optional indented title continuation of the same link-reference definition. That continuation renders as part of the reference definition, not visible page text, yet it can satisfy the current-version matcher before the stale title is reached.

Reproduction README:

```markdown
[ref]: https://example.invalid
  "v3.1.0"
# Fixture Framework - v3.0.0
```

Direct evidence:

- Expected: stale banner hit (`rc=1`), because `v3.1.0` is only in a link-reference definition.
- Actual: `verify-live-docs: PASS` (`rc=0`).

This is inside the recorded approximation: link-reference definitions are explicitly non-rendered content in scope.

### ADV-R6-3 - Escaped `]` in a link-reference label bypasses the skip regex

The link-reference skip uses `^\[[^\]]*\]:`, so a CommonMark-style escaped right bracket in the label prevents the definition from being recognized. The hidden destination can then satisfy the banner matcher.

Reproduction README:

```markdown
[foo\]bar]: https://example.invalid/v3.1.0
# Fixture Framework - v3.0.0
```

Direct evidence:

- Expected: stale banner hit (`rc=1`), because `v3.1.0` is only in a link-reference destination.
- Actual: `verify-live-docs: PASS` (`rc=0`).

This remains within the recorded link-reference-definition approximation and does not depend on autolinks, entities, setext handling, or nested reference resolution.

Additional raw-HTML/comment probes held: quoted-attribute hidden current version failed with `rc=1`, and an unterminated inline HTML comment failed closed with `rc=1`.

## Verdict

Request changes

Round 5's exact regressions are closed and the full suite is green, but the banner approximation still has in-scope hidden-content evasions in inline link destinations and link-reference definitions. These allow a stale visible title to pass with the exact current version only in non-rendered Markdown syntax.
