---
id: industrialized-adopter-onboarding-D.4-fix-summary
deliverable_id: industrialized-adopter-onboarding
role: fix-author
family: claude-opus
phase: D.4
canonical_verdict_consumed: review-board/industrialized-adopter-onboarding-D.3-verdict.md
status: completed
---

# Fix Summary — industrialized-adopter-onboarding / D.4

> **Not a provider-limited fallback.** D.4 is author-side fix work,
> not a review. The author family is claude-opus (this session). The
> D.3 verdict it consumes was authored as a fallback artifact under
> the session's `provider_limited_fallback: true` policy; that caveat
> is preserved end-to-end in the D.3 frontmatter, the retrospective
> `p3_exception`, and the D.6 prose. D.4's fixes themselves are
> mechanical and verifiable.

## Canonical 5-section structure (v1.4+ S4 freeze)

This artifact carries the five canonical reporting sections: Per-blocker fix table, Test-anchor additions, Watch-item re-attestation, Scope-lock proof, Regression count. Supplementary sections (Should-fix disposition, Smoke checks) follow the framework's v1.3-carry-forward shape.

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|------------|-----|-----------------|-----------|----------|
| CODE-1 | Installer `resolve_latest_remote_tag` now detects empty `ls-remote --tags` output and falls back to the remote default branch via `ls-remote --symref ... HEAD`, with `main` and `master` as secondary fallbacks. A stderr line ("no semver tags found at $url; falling back to remote default branch '<branch>'") makes the fallback observable. | New fixture assertion group at [examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh): builds a second sandbox bundle without semver tags (`no_tag_bundle`), runs the installer against `file://$no_tag_bundle` without `--ref`, asserts (a) install exits 0, (b) generated config pins `framework_ref: main`, (c) `verify-adopter.sh` is executable in the fallback checkout, (d) `doctor` exits 0. | [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) (`resolve_latest_remote_tag` body); [scripts/install-adopter.sh:205-212](scripts/install-adopter.sh) (caller branch invoking the function). | direct-run |
| CODE-2 | Installer detects `--from <dir>` where the source lacks `.git` (`source_is_git=0`) and performs a `tar | tar` copy of the source contents into `.llm-dev/framework`, explicitly excluding any pre-existing `.git`. A stderr line ("framework source has no .git; installing as plain checkout (non-submodule mode)") makes the branch observable. The `doctor` check accepts plain checkouts by treating `scripts/verify-adopter.sh` presence as a valid framework anchor when `.git` is absent. | New fixture assertion group at [examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh): builds a `plain_source` directory (sandbox bundle copy without `.git`), runs installer with `--from "$plain_source" --ref plain-copy`, asserts (a) install exits 0, (b) `.llm-dev/framework/.git` does NOT exist, (c) `scripts/verify-adopter.sh` and `examples/day-one.sh` are executable in the plain checkout, (d) `doctor` exits 0 against the plain checkout. | [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) (`source_is_git=0` branch + `tar | tar` copy); [scripts/llm-dev:191](scripts/llm-dev) (`cmd_doctor` accepts plain checkouts via `verify-adopter.sh` presence test). | direct-run |

## Test-anchor additions (v1.4+ S4)

Tests added or extended during this D.4 round. Each row ties a new fixture assertion to the preserved blocker it closes plus the spec §11 contract-enumeration anchor it satisfies.

| Test file:line | Test name | Closes blocker | Satisfies spec §11 anchor | Evidence |
|----------------|-----------|----------------|----------------------------|----------|
| [examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh) (fixture assertion group 13: "no-tag remote fallback") | `no-tag remote fallback install exits 0` + 3 supporting assertions | CODE-1 | Spec §11 row "no-semver remote fallback → fixture assertion group 13" | direct-run via `bash examples/install-adopter-fixture.sh` |
| [examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh) (fixture assertion group 14: "plain-copy fallback") | `plain-copy fallback install exits 0` + 4 supporting assertions | CODE-2 | Spec §11 row "plain-copy fallback → fixture assertion group 14" | direct-run via `bash examples/install-adopter-fixture.sh` |

Both groups are wired into [scripts/verify-all.sh](scripts/verify-all.sh) via the standard fixture-loop invocation (the conformance suite runs `install-adopter-fixture.sh` and fails if any assertion in the 16-group suite fails).

## Watch-item re-attestation (v1.4+ S4)

| Watch item | Status | Evidence |
|------------|--------|----------|
| "Adopter-facing surfaces (installer, wrapper, config example, AGENTS managed block, README one-prompt section) must contain no maintainer-machine absolute paths and no hard-wired framework path." | **CLEAN** | (a) Fixture group 15 ([examples/install-adopter-fixture.sh:293-298](examples/install-adopter-fixture.sh)) asserts no `/Users/` or `/home/` in generated config + AGENTS.md and passes per the verify-all run captured below. (b) `verify-portability: OK (no host-project strings in normative files)` direct-run output. (c) [examples/llm-dev-config.example.yaml](examples/llm-dev-config.example.yaml) contains only repo-relative paths. (d) Wrapper resolves all framework references through `abs_path` over the config-supplied relative `framework_path` at [scripts/llm-dev:91-101](scripts/llm-dev). |

## Should-fix disposition

| ID | Disposition | Rationale |
|----|-------------|-----------|
| P-3 (D.2 Peer) | deferred | More actionable error message for missing `framework_repo_url` — not required for CODE-1/CODE-2 closure. v1.5.x doc tightening. |
| P-4 (D.2 Peer) | deferred | python3 version check in `doctor` — spec §3 declares python3 as dependency; not required for v1.5.0. |
| A-2 (D.2 Alignment) | deferred | framework.md `manifest_dir` fallback documentation — informational tightening. |
| ADV-D2-1, ADV-D2-2, ADV-D2-3 (D.2 Adversarial) | deferred / accepted | Documented behavior in spec/wrapper-header; not required for v1.5.0 contract. |

All should-fix items were explicitly excluded from this D.4 round per the D.3 verdict's session contract ("Do not address should-fix or minor items unless strictly required to close CODE-1 or CODE-2").

## Spec deviations declared

None. Both fixes implement the approved spec §4.1 contract verbatim:
- CODE-1 closes the spec §4.1 step 1 "fall back to the remote default branch" bullet.
- CODE-2 closes the spec §4.1 step 5 "plain-copy when `--from` source lacks `.git`" bullet.

No spec text was edited in this D.4 round. No doctrine prose was edited. No template was edited.

## Scope-lock proof

- **Forbidden paths unchanged.** D.4 touches only `scripts/install-adopter.sh`, `examples/install-adopter-fixture.sh`, and adds new review-board / lifecycle artifacts. No file under `templates/`, `review-board/_invalidated/`, `.github/`, or `examples/lifecycle-claim-fixtures/` was modified (verified by `git diff --name-only` on the working tree).
- **Forbidden symbols absent.** No `framework_path: /Users/` or `/home/` (or `manifest_dir: /Users/` / `/home/`) in any committed surface. Verified by `verify-portability.sh` (exit 0) and fixture group 15 (PASS).
- **Cardinality assertions satisfied.** All four cardinality assertions in [manifest/industrialized-adopter-onboarding.yaml:48-60](manifest/industrialized-adopter-onboarding.yaml) hold: `manifest_version` enum contains `"1.5.0"`; `scripts/llm-dev` present + executable; `scripts/install-adopter.sh` present + executable; `examples/install-adopter-fixture.sh` present + executable.
- **Ontos scratch untouched.** `.mcp.json`, `.ontos.toml`, `AGENTS.md` (root, the maintainer-machine Ontos draft, not the adopter-side fixture-generated AGENTS.md), and `Ontos_Context_Map.md` remain untracked and unmodified by this D.4 round.
- **`git diff --check`:** exit 0; no whitespace or carriage-return warnings.

## Regression count (v1.4+ S4)

| Counter | Value |
|---------|-------|
| Preserved blockers CLOSED this round | 2 (CODE-1, CODE-2) |
| Preserved blockers REMAINING | 0 |
| New tests added | 2 fixture assertion groups (groups 13 + 14), totaling 8 PASS rows in the standalone fixture and embedded in `verify-all.sh` |
| Lines changed | ~50 net new in `scripts/install-adopter.sh` (no-tag fallback + plain-copy branch + observability stderr); ~60 net new in `examples/install-adopter-fixture.sh` (assertion groups 13 + 14 + cleanup hooks) |
| Commits in this D.4 round | 0 (per session contract — orchestrator-staged for maintainer commit) |
| New blockers INTRODUCED by D.4 | 0 |

## Smoke checks after fix

Captured live in this D.4 session, immediately before authoring this artifact:

| Check | Result | Evidence |
|-------|--------|----------|
| `bash scripts/verify-all.sh` | exit 0 | tail: `verify-all: PASSED`. Includes the 16-group install-adopter-fixture (all PASS) plus the full bundle conformance suite. |
| `bash examples/install-adopter-fixture.sh` | exit 0 | tail: `install-adopter-fixture: PASSED (all assertions)`. All 16 assertion groups PASS, including the new groups 13 (no-tag fallback) and 14 (plain-copy fallback). |
| `bash scripts/verify-shellcheck.sh` | exit 0 | output: `verify-shellcheck: OK (30 scripts clean at severity=warning)`. Covers all `.sh` files in `scripts/` and `examples/`, plus the extensionless `scripts/llm-dev` wrapper. |
| `bash scripts/verify-adopter.sh manifest/industrialized-adopter-onboarding.yaml` | exit 0 | tail: `verify-adopter: PASSED (4/4 checks against manifest/industrialized-adopter-onboarding.yaml)`. Schema, P3, gate-categories, artifact-paths all pass. |
| `bash scripts/verify-portability.sh` | exit 0 | output: `verify-portability: OK (no host-project strings in normative files)`. |
| `bash scripts/verify-version-bump.sh` | exit 0 | output: `verify-version-bump: OK (CHANGELOG latest '1.4.2' ∈ enum [...]; all 8 historical version(s) preserved)`. Note: v1.5.0 is in the enum but not yet flipped to Released status in CHANGELOG, so the script reports v1.4.2 as the latest Released version — which is correct behavior pre-flip. After D.6 / release-doc flip, this check continues to pass because the enum is additive. |
| `git diff --check` | exit 0 | No whitespace, CRLF, or trailing-whitespace warnings. |

## Smoke-check re-baseline (v1.3+)

- [x] No fix in this summary changes the shape of an artifact that a manifest `smoke_checks[*].command` regex consumes. The fixture's new assertion groups are additive within the existing fixture's overall PASS/FAIL contract.
- [ ] At least one fix changes artifact shape (not applicable).

## Commits

| SHA | Blocker addressed | Message |
|-----|-------------------|---------|

(Empty — per session contract: "Do not commit unless explicitly asked by the user." The D.4 changes are part of the existing uncommitted working tree on `main`; the maintainer will stage and commit after D.6 / Phase E. The D.4 fixes themselves were already in the working tree from pre-session iteration; this artifact is the canonical attestation that they close CODE-1 and CODE-2.)
