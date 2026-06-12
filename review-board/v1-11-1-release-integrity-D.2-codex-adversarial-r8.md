---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.2 Adversarial Closure Check Round 8 - v1-11-1-release-integrity

## Closure Evidence

Read the Round 7 (ADV-R7-1) section of `review-board/v1-11-1-release-integrity-D.4-fix-summary.md` and inspected the latest `scripts/llm-dev` commit:

- `aabd0ca` (`v1.11.1 R2 D.4 round 7: strip reference-link labels from visible text`) changes `_visible_text()` to strip the second label of full reference-style links while preserving shortcut-reference text.

Direct re-run evidence against a temp fixture repo with CHANGELOG current `v3.1.0`:

- Round-7 repro `# Fixture Framework [docs][v3.1.0]` with `[v3.1.0]: ...` -> `rc=1`, `stale-version-banner: README.md:1`.
- Round-7 positive control `# Fixture Framework - v3.1.0 [docs][ref]` with `[ref]: ...` -> `rc=0`, `verify-live-docs: PASS`.
- Structural hidden-syntax probe `# Fixture Framework - v3.0.0 ![v3.1.0](https://example.invalid/badge.svg)` -> `rc=1`, `conflicting-version-token: README.md:1`, with `v3.0.0` named as the conflicting token.
- Plain current title `# Fixture Framework - v3.1.0` -> `rc=0`, `verify-live-docs: PASS`.
- Current title with trailing badge -> `rc=0`, `verify-live-docs: PASS`.
- Dual-version consequence `# Fixture Framework - v3.1.0 (formerly v3.0.0)` -> `rc=1`, `conflicting-version-token: README.md:1`.

Required gates passed:

- `bash examples/live-docs-version-fixture.sh` passed all 23 assertions and ended `live-docs-version-fixture: PASS`.
- `bash scripts/verify-all.sh` exited `0` and ended `verify-all: PASSED`.

The stale-title hidden-current class remains closed: when a stale three-component version is present on the raw banner line, the raw-token rule prevents a pass.

## New Findings

### ADV-R8-1 - should-fix - `scripts/llm-dev:1742`

Versionless-title masking still has a concrete false-pass through Markdown image alt text. `_visible_text()` strips inline image destinations and titles, but it leaves the image alt text in the approximated visible line. In normal rendered Markdown, the image alt is not visible title text when the image renders.

Reproduction README:

```markdown
# Fixture Framework ![v3.1.0](https://example.invalid/badge.svg)

body.
```

Direct evidence:

- Expected: `rc=1`, because the visible title names no version-shaped token.
- Actual: `rc=0`, `verify-live-docs: PASS`.

This does not reopen the stale-title drift class: adding a stale visible token to the same vector is caught by `conflicting-version-token`, as shown in the structural probe above. Per the recorded scope statement, this is should-fix at most because no stale version claim is being masked; the title is versionless.

## Verdict

Request changes

The structural stale-title closure holds and both required suites pass, but ADV-R8-1 is another concrete versionless-title false-pass in the same remaining surface class as ADV-R7-1. Its severity is scope-capped to should-fix, not blocker.
