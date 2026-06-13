---
phase: "D.2"
role: "adversarial"
family: "codex"
deliverable_id: "v1-11-1-release-integrity"
status: "completed"
---
# v1.11.1 Release Integrity Adversarial Review

## Findings

**ADV-1 — should-fix — `scripts/llm-dev:1633`**

The README banner check accepts any substring occurrence of `v<current>` in the first nonblank line, so a hidden/current comment or prerelease-looking wrong banner can satisfy the guard while the visible title remains stale.

Evidence run against an isolated temp bundle with `CHANGELOG.md` current `v1.11.0`:

```text
CASE html-comment-current-then-stale-title rc=0
verify-live-docs: PASS
---
CASE prerelease-substring rc=0
verify-live-docs: PASS
---
CASE visible-stale-title rc=1
verify-live-docs: FAIL
  stale-version-banner: README.md:1: # LLM Development Framework — v1.10.3  [expected v1.11.0 per CHANGELOG.md]
```

The first passing case used line 1 `<!-- current v1.11.0 -->` and line 2 `# LLM Development Framework — v1.10.3`. This preserves the exact stale visible README-title drift class while passing the checker.

**ADV-2 — should-fix — `scripts/llm-dev:1487`**

`verify-live-docs` derives `current_version` from the first matching release heading, without validating CHANGELOG order or selecting the semver-newest release. An out-of-order CHANGELOG lets a stale README pass.

Evidence:

```text
CASE out-of-order-newest-not-first rc=0
verify-live-docs: PASS
```

That probe used `CHANGELOG.md` with `v1.10.3` first and `v1.11.0` later, plus README line 1 `# LLM Development Framework — v1.10.3`. If the intended invariant is "README matches latest released CHANGELOG entry", this is a bypass.

**ADV-3 — should-fix — `scripts/verify-version-bump.sh:146`**

The tag-parity parser ignores plausible release-heading variants, so older untagged releases can disappear from the parity set. The same regex is duplicated at `scripts/verify-version-bump.sh:80` and `scripts/verify-version-bump.sh:117`.

Evidence from isolated git temp bundles:

```text
CASE canonical-older-untagged-fails rc=1
verify-version-bump: FAIL tag-parity — the following released CHANGELOG version(s) have no git tag: v9.8.0
---
CASE en-dash-older-untagged-bypass rc=0
verify-version-bump: OK tag-parity (1 older released version(s) tagged; newest exempt; 0 pre-discipline release(s) grandfathered)
---
CASE capital-released-parenthetical-bypass rc=0
verify-version-bump: OK tag-parity (1 older released version(s) tagged; newest exempt; 0 pre-discipline release(s) grandfathered)
```

The bypass cases used `## v9.8.0 – Older ... (released ...)` with an en dash, and `## v9.8.0 — Older ... (Released ...)` with capitalized parenthetical `Released`. Both looked release-like but were not counted.

**ADV-4 — nit — `scripts/verify-version-bump.sh:198`**

The grandfather exemption is keyed only by version string, so a new colliding CHANGELOG heading for a grandfathered version is reachable and passes untagged.

Evidence:

```text
CASE grandfather-version-collision-bypass rc=0
verify-version-bump: OK tag-parity (1 older released version(s) tagged; newest exempt; 1 pre-discipline release(s) grandfathered)
```

The probe added a new `## v1.9.2 — New colliding entry after freeze (released 2026-06-11)` under a newer release. Since `v1.9.2` is in the frozen list, the checker grandfathered it without distinguishing the historical entry from the new colliding one.

## Verdict

Request changes

The shipped happy-path gates are green: `bash scripts/verify-all.sh`, `bash examples/install-adopter-fixture.sh`, `bash examples/live-docs-version-fixture.sh`, `bash examples/tag-parity-fixture.sh`, `bash scripts/verify-version-bump.sh`, and `scripts/llm-dev verify-live-docs` all passed. A5 real-key resolution also passed in a temp adopter: `doctor_rc=0`, `new_rc=0`, and `manifest_dir` created `custom-manifests/a5-probe.yaml`.

The adversarial malformed-input probes still found bypasses in the banner and CHANGELOG parsers that directly affect B1/B2 integrity.
