---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---

# D.2 Adversarial Closure Check Round 10 - v1-11-1-release-integrity

## Closure Evidence

Loaded: `ontos_context_map`, `v1.11.1-release-integrity-spec`, `v1-11-1-release-integrity`, `review-board/v1-11-1-release-integrity-D.4-fix-summary.md`, latest `scripts/llm-dev` commit `87762daa65aae45f8efb4a3e3776b78234350ea8`.

Read the Round 9 selection-semantics restructure in `review-board/v1-11-1-release-integrity-D.4-fix-summary.md`. The latest `scripts/llm-dev` change adds `_strip_blocks()` and selects the first line whose rendered-text approximation is non-empty.

Direct re-run evidence against a synthetic fixture with `current_version=v3.1.0`:

- Round-9 single-line script shield now fails:
  - input: `<script>/* v3.1.0 */</script>` followed by `# Fixture Framework - v3.0.0`
  - exit `1`
  - diagnostic: `stale-version-banner: README.md:2`
- Round-9 queued script-content versionless vector now fails:
  - input: `# Fixture Framework <script>v3.1.0</script>`
  - exit `1`
  - diagnostic: `stale-version-banner: README.md:1`
- Multi-line script and style bodies are skipped for line selection:
  - script body exit `1`, diagnostic `stale-version-banner: README.md:4`
  - style body exit `1`, diagnostic `stale-version-banner: README.md:4`
- Image-only first line yields to a current title beneath it:
  - input: `![logo](...)` followed by `# Fixture Framework - v3.1.0`
  - exit `0`
  - diagnostic: `verify-live-docs: PASS`
- Same-line stale-title structural closure holds for a hidden-current footnote-label probe:
  - input: `# Fixture Framework - v3.0.0 [^v3.1.0]`
  - exit `1`
  - diagnostic: `conflicting-version-token: README.md:1`

Positive controls:

- Plain current title `# Fixture Framework - v3.1.0`: exit `0`, `verify-live-docs: PASS`.
- Current title with trailing badge: exit `0`, `verify-live-docs: PASS`.
- Legitimate dual-version line `# Fixture Framework - v3.1.0 (formerly v3.0.0)` now fails by design: exit `1`, `conflicting-version-token: README.md:1`.

Required suite evidence:

- `bash examples/live-docs-version-fixture.sh`: PASS, 29 assertions.
- `bash scripts/verify-all.sh`: PASS.

## Findings

ADV-R10-1 - blocker - The conflicting-token rule is not actually scanning the RAW banner line after the round-9 block-stripping restructure.

Reproduction:

```markdown
# Fixture Framework - v3.1.0 <!-- formerly v3.0.0 -->
```

Observed:

```text
RC: 0
verify-live-docs: PASS
```

Expected per the stated structural rule: exit `1` with `conflicting-version-token: README.md:1`, because a non-current `v3.0.0` token exists on the raw banner line.

Cause: `_first_visible_line()` iterates `_strip_blocks(text).splitlines()` and returns the block-stripped line (`scripts/llm-dev:1851-1866`). The later conflicting-token check scans `first_line` (`scripts/llm-dev:1908-1914`), so version tokens inside HTML comments or script/style blocks have already been removed. This contradicts the in-code comment and the round-10 scope rule that any version-shaped token on the RAW banner line must fail when it differs from the current version.

This is outside the queued versionless class: the visible title is current, and the failure is the raw-line structural invariant itself. It does not reopen the round-9 stale-title script shield, but it means one of the two verdict-governing structural closures does not hold.

## Verdict

Request changes

The round-9 closures hold, rendered-text line selection holds, positive controls pass, and both required suites are green. However, ADV-R10-1 shows the same-line conflicting-token rule is no longer raw-line complete after `_strip_blocks()`, so the structural closure required by this round is not satisfied.
