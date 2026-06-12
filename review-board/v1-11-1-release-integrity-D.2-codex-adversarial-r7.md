---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.2 Adversarial Closure Check Round 7 - v1-11-1-release-integrity

## Closure Evidence

Read the Round 6 structural-convergence section of `review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and inspected the latest `scripts/llm-dev` commit:

- `787465f` (`v1.11.1 R2 D.4 round 6: retire the banner leak class structurally`) adds pointy-bracket destination scanning, escaped-bracket reference-definition labels, indented reference-title continuation skipping, and the raw-line `conflicting-version-token` rule.
- `bash examples/live-docs-version-fixture.sh` passed all 21 assertions.
- `bash scripts/verify-all.sh` passed end-to-end.

Round-6 reproductions all now fail:

- `ADV-R6-1 pointy-bracket destination` -> `rc=1`, `stale-version-banner: README.md:1`.
- `ADV-R6-2 reference-definition title continuation` -> `rc=1`, `stale-version-banner: README.md:3`.
- `ADV-R6-3 escaped-bracket reference label` -> `rc=1`, `stale-version-banner: README.md:2`.

Structural-rule probe held. This README first line uses a reference-style link label to smuggle the current version while the visible title still shows stale `v3.0.0`:

`# Fixture Framework - v3.0.0 [docs][v3.1.0]`

With `[v3.1.0]: https://example.invalid/current` below it, `verify-live-docs` returned `rc=1` with:

`conflicting-version-token: README.md:1: # Fixture Framework - v3.0.0 [docs][v3.1.0]  [token(s) v3.0.0 conflict with v3.1.0 per CHANGELOG.md]`

Positive and consequence controls also held:

- Plain current title `# Fixture Framework - v3.1.0` -> `rc=0`, `verify-live-docs: PASS`.
- Current title with trailing badge -> `rc=0`, `verify-live-docs: PASS`.
- Legitimate dual-version line `# Fixture Framework - v3.1.0 (formerly v3.0.0)` -> `rc=1`, `conflicting-version-token: README.md:1`.

The stale-title hidden-current class is closed by the structural rule.

## New Findings

### ADV-R7-1 - should-fix - `scripts/llm-dev:1742`

Versionless-title masking still has a concrete false-pass through reference-style link labels. `_visible_text()` strips inline `](...)` spans and raw HTML, but does not strip the second label in a full reference-style link. In rendered Markdown, `[docs][v3.1.0]` displays only `docs` when the reference exists; the label `v3.1.0` is syntax, not visible title text.

Reproduction README:

```markdown
# Fixture Framework [docs][v3.1.0]

[v3.1.0]: https://example.invalid/current

body.
```

Direct evidence:

- Expected: `rc=1`, because the first rendered title line names no version-shaped token.
- Actual: `rc=0`, `verify-live-docs: PASS`.

This does not reopen the stale-title drift class: adding a stale visible token to the same vector is caught by `conflicting-version-token`, as shown above. Per the recorded scope statement, this is should-fix at most because no stale version claim is being masked; the visible title is versionless.

## Verdict

Request changes

Round 6's stale-title closure is structurally sound and the required suites pass, but ADV-R7-1 is still a concrete false-pass against the stated banner contract that the first rendered line names the current version. The severity is scope-capped to should-fix, not blocker.
