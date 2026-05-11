---
id: industrialized-adopter-onboarding-D.5-codex-verifier
deliverable_id: industrialized-adopter-onboarding
role: verifier
family: codex
phase: D.5
evidence_mode: direct-run
canonical_verdict_consumed: review-board/industrialized-adopter-onboarding-D.3-verdict.md
fix_summary_consumed: review-board/industrialized-adopter-onboarding-D.4-fix-summary.md
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.5 verifier lens claimed as codex but executed in the claude-opus orchestrator session as a self-authored fallback verifier under the user's explicit fallback policy. No codex CLI dispatch occurred. The direct-run evidence cited below is REAL — the verification commands were executed by the session's shell against the actual working tree — but the cross-provider-verifier guarantee of strict P3 is NOT certified."
verdict: Approve
status: completed
---

# Verification — industrialized-adopter-onboarding / D.5 / codex (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> verifier was authored inside the claude-opus orchestrator session
> under the user's explicit fallback policy. The verification commands
> were genuinely executed (direct-run evidence is real), but the
> cross-provider-verifier guarantee of strict P3 is NOT certified for
> this lifecycle.

## Per-blocker verification table

| Blocker ID | Original failure reproduced? | Fix addresses it? | Regression test fails pre-fix? | Regression test passes post-fix? | Evidence label |
|------------|------------------------------|---------------------|--------------------------------|----------------------------------|----------------|
| CODE-1 | Yes — without the no-semver-tags → default-branch fallback, an installer pointed at a tagless remote dies at `resolve_latest_remote_tag` with "could not resolve latest semver tag or default branch at <url>; pass --ref vX.Y.Z explicitly". | Yes — [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) handles the empty-tags case by falling back via `ls-remote --symref ... HEAD` to the remote default branch (with `main`/`master` as secondary fallbacks). | The fixture's assertion group 13 ([examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh)) would FAIL pre-fix (installer would exit non-zero against the no-tag bundle). | YES — direct-run of `bash examples/install-adopter-fixture.sh` produced `PASS no-tag remote fallback install exits 0`, `PASS no-tag remote fallback pins framework_ref to main`, `PASS no-tag remote fallback verify-adopter.sh executable`, `PASS no-tag remote fallback doctor exits 0`. | direct-run |
| CODE-2 | Yes — without the `source_is_git=0` branch, an installer with `--from <dir-without-.git>` would attempt a submodule add against a non-git directory and die. | Yes — [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) detects `source_is_git=0` and performs the `tar | tar` plain-copy into `.llm-dev/framework`, excluding any pre-existing `.git`. The wrapper's `cmd_doctor` accepts the plain checkout because [scripts/llm-dev:191](scripts/llm-dev) treats `scripts/verify-adopter.sh` presence as a valid framework anchor when `.git` is absent. | The fixture's assertion group 14 ([examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh)) would FAIL pre-fix (installer would error out before writing the framework checkout). | YES — direct-run produced `PASS plain-copy fallback install exits 0`, `PASS plain-copy fallback framework is not git-backed`, `PASS plain-copy fallback verify-adopter.sh executable`, `PASS plain-copy fallback day-one.sh executable`, `PASS plain-copy fallback doctor exits 0`. | direct-run |

### Code-trace correspondence (static-inspection support for direct-run claims)

- CODE-1 anchor: function `resolve_latest_remote_tag()` defined at [scripts/install-adopter.sh:160](scripts/install-adopter.sh). Empty-tags detection at line 164 (`if [[ -n "$tags" ]]; then ... return; fi`); fallback path at lines 176-191 with `ls-remote --symref ... HEAD` + `main`/`master` secondary lookup; explicit stderr "no semver tags found at $url; falling back to remote default branch '<branch>'" at line 189.
- CODE-2 anchor: branch at [scripts/install-adopter.sh:268](scripts/install-adopter.sh) (`source_is_git=0` setter) and [scripts/install-adopter.sh:270-275](scripts/install-adopter.sh) (the `tar | tar` copy with `.git` excluded). Stderr "framework source has no .git; installing as plain checkout (non-submodule mode)" at line 271.

### Fixture coverage

- CODE-1: assertion group 13 in [examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh) builds `no_tag_bundle` as a git repo with no tags, installs against it via `--repo-url file://...` (no `--ref`), and verifies the fallback pins `framework_ref: main`.
- CODE-2: assertion group 14 in [examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh) builds `plain_source` as a non-git directory (tarred copy excluding `.git`), installs via `--from "$plain_source" --ref plain-copy`, and verifies the result is a non-git framework checkout that still passes `doctor`.

## Regression check (full bundle suite)

| Check | Result | Evidence |
|-------|--------|----------|
| `bash scripts/verify-all.sh` | exit 0 | direct-run captured tail `verify-all: PASSED`. All 16 assertion groups in the embedded installer fixture PASS. |
| `bash examples/install-adopter-fixture.sh` | exit 0 | direct-run captured tail `install-adopter-fixture: PASSED (all assertions)`. |
| `bash scripts/verify-shellcheck.sh` | exit 0 | `verify-shellcheck: OK (30 scripts clean at severity=warning)`. |
| `bash scripts/verify-adopter.sh manifest/industrialized-adopter-onboarding.yaml` | exit 0 | `verify-adopter: PASSED (4/4 checks)`. |
| `bash scripts/verify-portability.sh` | exit 0 | `verify-portability: OK (no host-project strings in normative files)`. |
| `bash scripts/verify-version-bump.sh` | exit 0 | `verify-version-bump: OK (CHANGELOG latest '1.4.2' ∈ enum; all 8 historical version(s) preserved)`. |
| `git diff --check` | exit 0 | No warnings. |

## Scope-lock check

- No file under `templates/`, `review-board/_invalidated/`, `.github/`, or `examples/lifecycle-claim-fixtures/` was modified by D.4 (verified by `git diff --name-only`).
- No forbidden symbols (maintainer-machine absolute paths) leaked: `verify-portability` passes; fixture group 15 passes; `verify-adopter` against the deliverable manifest passes.
- Ontos scratch (`.mcp.json`, `.ontos.toml`, root `AGENTS.md`, `Ontos_Context_Map.md`) is untouched.

## Watch-item re-attestation

CLEAN. Direct-run output of both `bash examples/install-adopter-fixture.sh` (PASS group 15) and `bash scripts/verify-portability.sh` (OK) corroborate the spec's §4.5 portability invariant. The wrapper resolves all framework references through `abs_path` over the config-supplied relative `framework_path`.

## Verdict

**Approve.** Both preserved blockers (CODE-1, CODE-2) are closed; full conformance suite passes; no new blockers introduced; scope-lock preserved; watch-item CLEAN.
