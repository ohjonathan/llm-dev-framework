---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# v1.11.1 Release Integrity Adversarial Closure Check R3

## ADV-R2-1 Closure

Status: Closed.

The latest `scripts/llm-dev` change is `1a87118 v1.11.1 R2 D.4 round 2: close ADV-R2-1 dotted-token banner prefix evasion`, and `git show 1a87118 -- scripts/llm-dev` confirms the final banner regex is now:

```text
(?<![0-9A-Za-z.\-])v<cur>(?![0-9A-Za-z.\-])
```

Direct re-run evidence against an isolated temp repo with CHANGELOG current `v3.1.0`:

```text
CASE ADV-R2-1 dotted-longer-token-vcur-dot-one
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:1: # Fixture Framework — v3.1.0.1  [expected v3.1.0 per CHANGELOG.md]
```

Round-1/round-2 closure spot checks still hold:

```text
CASE HTML-comment-mask-stale-visible-title
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:2: # Fixture Framework — v3.0.0  [expected v3.1.0 per CHANGELOG.md]
---
CASE prerelease-suffix-substring
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:1: # Fixture Framework — v3.1.0-beta  [expected v3.1.0 per CHANGELOG.md]
---
CASE D3-2-policy-override-underivable-changelog
RC 0
verify-live-docs: PASS
---
CASE D3-3-symlink-banner-escape
RC 1
verify-live-docs: FAIL
  stale-version-banner: symlink-outside.md:0: banner path escapes the repo (rejected)
---
CASE D3-4-old-style-heading-counts
RC 1
verify-version-bump: FAIL tag-parity — the following released CHANGELOG version(s) have no git tag: v2.1.7
```

Required gates passed:

```text
bash examples/live-docs-version-fixture.sh
RC 0
10 PASS assertions
live-docs-version-fixture: PASS
---
bash scripts/verify-all.sh
RC 0
verify-all: PASSED
```

## New Findings

**ADV-R3-1 — should-fix — `scripts/llm-dev:1647`**

The final boundary regex still searches raw Markdown, so a stale visible README title can pass by placing `v<current>` inside non-displayed Markdown syntax on the first visible line. This is not the accepted non-title-line note: the displayed title text remains stale, and the exact current version is only present in a hidden link destination or Markdown comment-like reference.

Direct probe against an isolated temp repo with CHANGELOG current `v3.1.0`:

```text
CASE markdown-empty-link-target-hides-current-version
README_FIRST_LINE # Fixture Framework — v3.0.0 [](https://example.invalid/releases/v3.1.0)
RC 0
verify-live-docs: PASS
---
CASE markdown-reference-comment-hides-current-version-above-stale-title
README_FIRST_LINE [//]: # (v3.1.0)
RC 0
verify-live-docs: PASS
---
CASE control-visible-stale-title-no-hidden-current-version
README_FIRST_LINE # Fixture Framework — v3.0.0
RC 1
verify-live-docs: FAIL
  stale-version-banner: README.md:1: # Fixture Framework — v3.0.0  [expected v3.1.0 per CHANGELOG.md]
```

The minimal closure direction is to test the rendered/visible Markdown text for the banner line, or narrowly reject/strip Markdown link destinations and Markdown-reference comment forms before applying the version regex.

## Verdict

Request changes

ADV-R2-1 is closed and the required fixtures pass, but ADV-R3-1 is a direct false-pass in the same README-title drift guard: the first displayed title can remain stale while hidden Markdown syntax satisfies the raw regex.
