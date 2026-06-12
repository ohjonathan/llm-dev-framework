---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---

# D.2 Adversarial Closure Check Round 9 — v1-11-1-release-integrity

## Closure Evidence

Loaded: `ontos_context_map`, `v1.11.1-release-integrity-spec`, `v1-11-1-release-integrity`, `review-board/v1-11-1-release-integrity-D.4-fix-summary.md`, latest `scripts/llm-dev` commit `a2b6db7`.

Read the Round 8 queue ruling in `review-board/v1-11-1-release-integrity-D.4-fix-summary.md`. The latest `scripts/llm-dev` change strips whole image spans before link/html stripping via `_strip_image_spans`, `_consume_bracket`, and `_consume_paren_span`.

Re-run evidence against a synthetic fixture with `current_version=v3.1.0`:

- Round-8 reproduction now fails:
  - `# Fixture Framework ![v3.1.0](https://example.invalid/badge.svg)`
  - exit `1`
  - diagnostic: `stale-version-banner: README.md:1`
- Positive control with trailing image badge passes:
  - `# Fixture Framework — v3.1.0 ![build](https://example.invalid/badge.svg)`
  - exit `0`
  - diagnostic: `verify-live-docs: PASS`
- Same-line structural stale-title closure holds for a hidden-current vector:
  - `# Fixture Framework — v3.0.0 <script>v3.1.0</script>`
  - exit `1`
  - diagnostic: `conflicting-version-token: README.md:1`
- Plain current title passes:
  - `# Fixture Framework — v3.1.0`
  - exit `0`
- Legitimate dual-version line fails by design:
  - `# Fixture Framework — v3.1.0 (formerly v3.0.0)`
  - exit `1`
  - diagnostic: `conflicting-version-token: README.md:1`

Required suite evidence:

- `bash examples/live-docs-version-fixture.sh`: PASS, 25 assertions.
- `bash scripts/verify-all.sh`: PASS.

## Findings

ADV-R9-1 — blocker — HTML `script` block before a stale visible title bypasses the banner check.

Reproduction:

```markdown
<script>/* v3.1.0 */</script>
# Fixture Framework — v3.0.0
```

Observed:

```text
RC: 0
verify-live-docs: PASS
```

Why this is outside the queued versionless class: this is not merely a versionless title accepting hidden current-version text. The rendered README still has a stale visible title on the next line, but `_first_visible_line` treats the raw `<script>...</script>` line as the banner line. `_visible_text` strips the tags and leaves the script body token `v3.1.0`, so the check passes. The round-6 raw-line conflicting-token rule cannot fire because the stale token is on the actual rendered title line, not on the checker-selected raw banner line.

This reopens the stale-title drift class through first-visible-line selection rather than through same-line hidden syntax leakage.

queued-hardening — should-fix queued per ruling — versionless title can still pass via hidden script content.

Reproduction:

```markdown
# Fixture Framework <script>v3.1.0</script>
```

Observed:

```text
RC: 0
verify-live-docs: PASS
```

This is the versionless-title class and is therefore queued to the v1.12.0 shared visible-text module under the recorded Round 8 ruling. It does not affect this round’s verdict.

## Verdict

Request changes

Round-8 image ALT closure holds, and the same-line structural conflicting-token rule holds. However, ADV-R9-1 is a new stale-title bypass outside the queued versionless class: a hidden HTML script block can be selected as the banner line and mask a stale visible title on the next rendered line.
