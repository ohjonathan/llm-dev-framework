---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# v1.11.1 Release Integrity Adversarial Closure Check R4

## ADV-R3-1 Closure

Status: Closed for the two round-3 reproductions.

Latest `scripts/llm-dev` commit reviewed: `2e209fd v1.11.1 R2 D.4 round 3: close ADV-R3-1 hidden-Markdown banner evasions`.

Direct re-run evidence against an isolated temp repo with CHANGELOG current `v3.1.0`:

```text
CASE ADV-R3-1-link-destination-mask
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:1: # Fixture Framework - v3.0.0 [](https://example.invalid/releases/v3.1.0)  [expected v3.1.0 per CHANGELOG.md]
---
CASE ADV-R3-1-reference-comment-mask
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:2: # Fixture Framework - v3.0.0  [expected v3.1.0 per CHANGELOG.md]
---
CASE positive-control-visible-current-with-ci-badge
RC 0
verify-live-docs: PASS
```

Required gates:

```text
bash examples/live-docs-version-fixture.sh
RC 0
13 PASS assertions
live-docs-version-fixture: PASS
---
bash scripts/verify-all.sh
RC 0
verify-all: PASSED
```

## New Findings

**ADV-R4-1 — should-fix — `scripts/llm-dev:1663`**

`_visible_text()` strips inline Markdown destinations/titles with `\]\([^)]*\)`, so it stops at the first `)` and can leave a hidden link title behind. A stale visible title can still pass when the current version appears only in the inline link title after a destination containing balanced parentheses. This is in scope because inline link/image destinations+titles are explicitly named as stripped syntax.

Direct probe:

```text
CASE probe-inline-link-title-after-paren-in-destination
README.md: # Fixture Framework - v3.0.0 [docs](https://example.invalid/a_(old) "v3.1.0")
RC 0
verify-live-docs: PASS
```

The image form has the same behavior:

```text
CASE probe-inline-image-title-after-paren-in-destination
README.md: # Fixture Framework - v3.0.0 ![CI](https://example.invalid/badge_(old).svg "v3.1.0")
RC 0
verify-live-docs: PASS
```

**ADV-R4-2 — should-fix — `scripts/llm-dev:1664`**

`_visible_text()` strips raw HTML tags with `<[^>]*>`, which stops at a `>` inside a quoted attribute value. That leaves hidden attribute text in the string searched by `banner_rx`. A stale visible title can therefore pass with the current version present only inside a raw HTML attribute. This is in scope because raw HTML tags are explicitly named as stripped syntax.

Direct probe:

```text
CASE ADV-R4-probe-raw-html-quoted-gt-attribute-mask
README.md: # Fixture Framework - v3.0.0 <span title="> v3.1.0"></span>
RC 0
verify-live-docs: PASS
```

A simpler trailing HTML-comment mask did fail closed (`RC 1`), so this finding is limited to quoted-attribute raw HTML tag parsing, not the already-closed comment case.

## Verdict

Request changes

ADV-R3-1’s two recorded reproductions are closed and both required gates pass, but ADV-R4-1 and ADV-R4-2 are new in-scope hidden-syntax false passes under the recorded rendered-text approximation contract.
