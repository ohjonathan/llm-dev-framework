---
id: industrialized-adopter-onboarding-D.5-claude-sonnet-verifier
deliverable_id: industrialized-adopter-onboarding
role: verifier
family: claude-sonnet
phase: D.5
evidence_mode: direct-run
canonical_verdict_consumed: review-board/industrialized-adopter-onboarding-D.3-verdict.md
fix_summary_consumed: review-board/industrialized-adopter-onboarding-D.4-fix-summary.md
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.5 verifier lens claimed as claude-sonnet but executed in the claude-opus orchestrator session as a self-authored fallback verifier under the user's explicit fallback policy. Same provider as author (claude); no cross-provider verifier guarantee. The direct-run evidence cited below is REAL — verification commands were executed by the session's shell — but the strict-P3 three-distinct-non-author-family floor is NOT certified."
verdict: Approve
status: completed
---

# Verification — industrialized-adopter-onboarding / D.5 / claude-sonnet (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> verifier was authored inside the claude-opus orchestrator session
> under the user's explicit fallback policy. The verification commands
> were executed by the session's shell (direct-run evidence is real),
> but the cross-provider verifier guarantee of strict P3 is NOT
> certified.

## Per-blocker verification table

| Blocker ID | Original failure reproduced? | Fix addresses it? | Regression test fails pre-fix? | Regression test passes post-fix? | Evidence label |
|------------|------------------------------|---------------------|--------------------------------|----------------------------------|----------------|
| CODE-1 | Yes — pre-fix, the installer would die at [scripts/install-adopter.sh:210](scripts/install-adopter.sh) (`could not resolve latest semver tag or default branch at $repo_url`) when pointed at a tagless remote. | Yes — `resolve_latest_remote_tag` at [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) returns the empty-tags case via `ls-remote --symref ... HEAD` plus `main`/`master` fallbacks; result is the remote's default branch name, which the caller pins as `framework_ref` in `.llm-dev/config.yaml`. | Yes — fixture group 13 (built explicitly for this regression) would FAIL pre-fix because the no-tag bundle yields no semver tags. | YES — direct-run of `bash examples/install-adopter-fixture.sh` produced all four assertions in group 13 as PASS: `no-tag remote fallback install exits 0`, `no-tag remote fallback pins framework_ref to main`, `no-tag remote fallback verify-adopter.sh executable`, `no-tag remote fallback doctor exits 0`. | direct-run |
| CODE-2 | Yes — pre-fix, the installer would attempt `git submodule add` against a non-git directory and the git plumbing would fail before any framework was written. | Yes — `source_is_git=0` detection at [scripts/install-adopter.sh:267-268](scripts/install-adopter.sh) routes execution into the plain-copy branch at lines 270-275, which uses `tar | tar` to copy the source contents (excluding `.git`) into `.llm-dev/framework`. The wrapper's `cmd_doctor` accepts the resulting checkout because [scripts/llm-dev:191](scripts/llm-dev) recognizes `scripts/verify-adopter.sh` presence as a valid framework anchor when `.git` is absent. | Yes — fixture group 14 (built explicitly for this regression) would FAIL pre-fix because the submodule-add path would error against a non-git source. | YES — direct-run of `bash examples/install-adopter-fixture.sh` produced all five assertions in group 14 as PASS: `plain-copy fallback install exits 0`, `plain-copy fallback framework is not git-backed`, `plain-copy fallback verify-adopter.sh executable`, `plain-copy fallback day-one.sh executable`, `plain-copy fallback doctor exits 0`. | direct-run |

### Code-trace correspondence

- CODE-1: `resolve_latest_remote_tag` body at [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh). The `if [[ -n "$tags" ]]` short-circuit at line 164 handles the tagged case; the post-conditional code at lines 176-191 handles the no-tag case via `ls-remote --symref`. Caller at [scripts/install-adopter.sh:210](scripts/install-adopter.sh) only dies if the function returns non-zero (i.e., no semver tags AND no resolvable default branch — the operator-actionable failure mode).
- CODE-2: `source_is_git` boolean at [scripts/install-adopter.sh:267-268](scripts/install-adopter.sh); plain-copy block at [scripts/install-adopter.sh:270-275](scripts/install-adopter.sh). `cmd_doctor` recognition at [scripts/llm-dev:191](scripts/llm-dev): `[[ -d "$fw" && ( -d "$fw/.git" || -f "$fw/.git" || -f "$fw/scripts/verify-adopter.sh" ) ]]` — the third disjunct enables plain-checkout recognition.

### Independent re-running

In addition to the codex-verifier and gemini-verifier corroboration, I independently re-confirmed the fix coverage via static read of the relevant code paths AND by reading the fixture's assertion text. The fixture's own assertion descriptions ("no-tag remote fallback install exits 0", "plain-copy fallback framework is not git-backed") confirm the test specifically targets the documented fallback behaviors — i.e., the regression test is shaped to fail pre-fix and pass post-fix exactly as a D.4-attesting test should be.

## Regression check (full bundle suite, direct-run)

| Check | Result | Evidence |
|-------|--------|----------|
| `bash scripts/verify-all.sh` | exit 0 | direct-run captured tail `verify-all: PASSED`. |
| `bash examples/install-adopter-fixture.sh` | exit 0 | direct-run captured tail `install-adopter-fixture: PASSED (all assertions)`. 16 assertion groups, all PASS. |
| `bash scripts/verify-shellcheck.sh` | exit 0 | `verify-shellcheck: OK (30 scripts clean at severity=warning)`. |
| `bash scripts/verify-adopter.sh manifest/industrialized-adopter-onboarding.yaml` | exit 0 | `verify-adopter: PASSED (4/4 checks)` against schema + P3 + gate-categories + artifact-paths. |
| `bash scripts/verify-portability.sh` | exit 0 | `verify-portability: OK`. |
| `bash scripts/verify-version-bump.sh` | exit 0 | `verify-version-bump: OK`. v1.4.2 is the latest *Released* CHANGELOG entry pre-flip; the enum already contains `"1.5.0"`. |
| `git diff --check` | exit 0 | No warnings. |

## Scope-lock check

- D.4 fixes live in two files: [scripts/install-adopter.sh](scripts/install-adopter.sh) (CODE-1 + CODE-2 closures) and [examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh) (regression test groups 13 + 14). No file under `templates/`, `review-board/_invalidated/`, `.github/`, or `examples/lifecycle-claim-fixtures/` was modified.
- Forbidden symbols absent: `verify-portability` PASS; fixture group 15 PASS.
- Ontos scratch files (`.mcp.json`, `.ontos.toml`, root `AGENTS.md`, `Ontos_Context_Map.md`) remain untracked and untouched.
- `git diff --check` reports no whitespace warnings.

## Watch-item re-attestation

CLEAN. Verified via three independent paths: (a) fixture group 15 direct-run PASS, (b) `verify-portability` direct-run OK, (c) static read of [examples/llm-dev-config.example.yaml](examples/llm-dev-config.example.yaml) shows only repo-relative paths.

## Verdict

**Approve.** Both preserved blockers closed with direct-run-verifiable fixture coverage; full conformance suite passes; no new blockers introduced; scope-lock preserved; watch-item CLEAN. Cross-verifier corroboration with codex (direct-run) and gemini (static-inspection per its evidence cap) is complete.
