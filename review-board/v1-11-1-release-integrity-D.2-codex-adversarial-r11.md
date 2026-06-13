---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# D.2 Adversarial Round 11 - v1-11-1-release-integrity

## Closure Evidence

Loaded: `[ontos_context_map, v1.11.1-release-integrity-spec, v1-11-1-release-integrity, v1-11-1-release-integrity-D.4-fix-summary, scripts/llm-dev@a88b12c]`.

Latest commit touching `scripts/llm-dev` is `a88b12cce9462872a0e4632ef1a23b87849ebd18` (`v1.11.1 R2 D.4 round 10: restore the raw-line conflicting-token invariant`). Code inspection confirms the three-layer contract: `_first_visible_line()` returns `(line_no, stripped_line, raw_line)`; selection skips to the first line with rendered text; matching uses `_visible_text(first_line)`; the conflicting-token rule scans `first_raw_line` at the same `first_line_no`.

Direct synthetic rerun evidence:

```text
positive plain current title | rc=0 | verify-live-docs: PASS
positive current title with trailing badge | rc=0 | verify-live-docs: PASS
recorded consequence dual-version line | rc=1 | conflicting-version-token: README.md:1: # Fixture Framework - v3.1.0 (formerly v3.0.0)  [token(s) v3.0.0 conflict with v3.1.0 per CHANGELOG.md]
R10 comment-embedded conflicting token | rc=1 | conflicting-version-token: README.md:1: # Fixture Framework - v3.1.0 <!-- v3.0.0 -->  [token(s) v3.0.0 conflict with v3.1.0 per CHANGELOG.md]
R10 script-embedded conflicting token | rc=1 | conflicting-version-token: README.md:1: # Fixture Framework - v3.1.0 <script>/* v3.0.0 */</script>  [token(s) v3.0.0 conflict with v3.1.0 per CHANGELOG.md]
R9 script-line shield spot-check | rc=1 | stale-version-banner: README.md:2: # Fixture Framework - v3.0.0  [expected v3.1.0 per CHANGELOG.md]
structural hidden-syntax stale-title footnote label | rc=1 | conflicting-version-token: README.md:1: # Fixture Framework - v3.0.0 [^v3.1.0]  [token(s) v3.0.0 conflict with v3.1.0 per CHANGELOG.md]
queued-hardening versionless footnote label | rc=0 | verify-live-docs: PASS
```

Suite evidence:

```text
bash examples/live-docs-version-fixture.sh -> live-docs-version-fixture: PASS (31 assertions)
bash scripts/verify-all.sh -> verify-all: PASSED
```

The round-10 closure holds: both comment-embedded and script-embedded stale tokens beside a current visible title now fail as `conflicting-version-token`. The round-9 script-line shield closure still holds: script content above a stale title is not selectable as the banner line, and the stale title is checked at line 2. The structural stale-title rule holds against a fresh hidden-syntax probe: a footnote-label smuggle of the current version cannot save a stale visible title because the raw same-line stale token trips `conflicting-version-token`.

## New Findings

### queued-hardening - Versionless footnote-label smuggling remains in the queued class

Severity: queued-hardening, non-verdict-affecting per the queue ruling.

Reproduction:

```markdown
# Fixture Framework [^v3.1.0]

[^v3.1.0]: hidden current-version footnote label.
```

Observed result:

```text
rc=0 | verify-live-docs: PASS
```

This is the versionless-title class explicitly queued to the v1.12.0 shared visible-text module. Adding a stale visible version to the same vector is caught by `conflicting-version-token`, as shown above, so this does not reopen the stale-title drift class.

No `ADV-R11-n` verdict-affecting findings found.

## Verdict

Approve

Round-10 closure, the same-line three-layer contract, positive controls, and the recorded dual-version strictness consequence all hold. The only new probe is a versionless-class hardening item governed by the queue ruling, so it does not affect this verdict.
