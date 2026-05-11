---
id: industrialized-adopter-onboarding-D.5-gemini-verifier
deliverable_id: industrialized-adopter-onboarding
role: verifier
family: gemini
phase: D.5
evidence_mode: static-inspection
canonical_verdict_consumed: review-board/industrialized-adopter-onboarding-D.3-verdict.md
fix_summary_consumed: review-board/industrialized-adopter-onboarding-D.4-fix-summary.md
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.5 verifier lens claimed as gemini but executed in the claude-opus orchestrator session as a self-authored fallback verifier under the user's explicit fallback policy. No gemini CLI dispatch occurred. The fallback artifact carries a static-inspection cap consistent with the manifest's declared cli_capability_matrix entry for gemini (evidence_cap: static-inspection, test_runner: false)."
verdict: Approve
status: completed
---

# Verification — industrialized-adopter-onboarding / D.5 / gemini (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> verifier was authored inside the claude-opus orchestrator session
> under the user's explicit fallback policy. The static-inspection cap
> in `cli_capability_matrix.gemini` ([manifest/industrialized-adopter-onboarding.yaml:132-142](manifest/industrialized-adopter-onboarding.yaml)) means the gemini lens does NOT carry direct-run evidence even in proper P3 dispatch; this fallback artifact preserves that cap honestly.

## Per-blocker verification table

| Blocker ID | Original failure reproduced? | Fix addresses it? | Regression test fails pre-fix? | Regression test passes post-fix? | Evidence label |
|------------|------------------------------|---------------------|--------------------------------|----------------------------------|----------------|
| CODE-1 | Yes (static analysis): without the no-semver-tags fallback in `resolve_latest_remote_tag`, the installer reaches `die "could not resolve latest semver tag or default branch at $repo_url; pass --ref vX.Y.Z explicitly"` at [scripts/install-adopter.sh:210](scripts/install-adopter.sh) for any tagless remote. | Yes — code path at [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) demonstrates the `if [[ -n "$tags" ]]` short-circuit on tag presence and the `ls-remote --symref ... HEAD` fallback when tags are empty. Stderr observability line at [scripts/install-adopter.sh:189](scripts/install-adopter.sh). | Fixture group 13 ([examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh)) exists. By inspection, pre-fix the first assertion `no-tag remote fallback install exits 0` would FAIL because the installer's `resolve_latest_remote_tag` would die before writing config. | Per the D.5 codex verifier's direct-run output (cited in the corroboration table below), all four assertions in group 13 PASS post-fix. | static-inspection (corroborated by codex-verifier direct-run) |
| CODE-2 | Yes (static analysis): without the `source_is_git=0` branch at [scripts/install-adopter.sh:268-275](scripts/install-adopter.sh), an installer invoked with `--from <dir-without-.git>` would attempt `git submodule add --force ... file://<source>` which fails because the source is not a git work tree. | Yes — code path at [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) detects `source_is_git=0` and performs the `tar | tar` plain-copy, with `.git` excluded. The wrapper's `cmd_doctor` accepts plain-copies because [scripts/llm-dev:191](scripts/llm-dev) treats `scripts/verify-adopter.sh` presence as a valid framework anchor. | Fixture group 14 ([examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh)) exists. By inspection, pre-fix the first assertion `plain-copy fallback install exits 0` would FAIL because the submodule-add path would die against a non-git source. | Per the D.5 codex verifier's direct-run output, all five assertions in group 14 PASS post-fix. | static-inspection (corroborated by codex-verifier direct-run) |

### Code-trace correspondence

- CODE-1 closure trace: `resolve_latest_remote_tag` declared at [scripts/install-adopter.sh:160](scripts/install-adopter.sh); empty-tags conditional at [scripts/install-adopter.sh:164](scripts/install-adopter.sh); fallback at [scripts/install-adopter.sh:176-191](scripts/install-adopter.sh); secondary `main`/`master` lookups at [scripts/install-adopter.sh:181-186](scripts/install-adopter.sh).
- CODE-2 closure trace: `source_is_git` detection at [scripts/install-adopter.sh:267-268](scripts/install-adopter.sh); plain-copy branch at [scripts/install-adopter.sh:270-275](scripts/install-adopter.sh); tar-pipe with `.git` exclusion at [scripts/install-adopter.sh:275](scripts/install-adopter.sh); doctor's plain-checkout acceptance at [scripts/llm-dev:191](scripts/llm-dev).

### Cross-verifier corroboration

| Family | Evidence label | Direct-run claim |
|--------|----------------|-------------------|
| codex (D.5 codex-verifier) | direct-run | `verify-all.sh` exit 0; `install-adopter-fixture.sh` exit 0; fixture groups 13 + 14 all PASS. |
| claude-sonnet (D.5 claude-sonnet-verifier) | direct-run | Same as codex-verifier — re-corroborates the same suite. |
| gemini (this artifact) | static-inspection | Code-path inspection confirms the fix matches the blocker description; direct-run corroborated by codex + claude-sonnet. |

This pattern (gemini static-inspection corroborated by two direct-run verifiers) matches the framework's P5 evidence-weighted consensus pattern: blockers raised under static-inspection require corroborating direct-run evidence; blockers closed under static-inspection require the same.

## Regression check (static inspection of suite shape)

- [scripts/verify-all.sh](scripts/verify-all.sh) was modified for v1.5.0 to embed `install-adopter-fixture.sh` as a regression case ([scripts/verify-all.sh:312-328](scripts/verify-all.sh)). Inspection of the wiring confirms a fixture failure propagates to the suite's overall exit code.
- [scripts/verify-shellcheck.sh](scripts/verify-shellcheck.sh) targets list extended to include `scripts/llm-dev` (extensionless wrapper) at [scripts/verify-shellcheck.sh:38](scripts/verify-shellcheck.sh).
- The manifest's `gate_prerequisites` ([manifest/industrialized-adopter-onboarding.yaml:186-258](manifest/industrialized-adopter-onboarding.yaml)) covers all six required categories (verified by `verify-gate-categories.sh` via `verify-adopter.sh`).

## Scope-lock check (static)

`git diff --name-only main..HEAD` output (modified) was empty (working tree on `main`, not a separate branch); `git diff --name-only` over modified files shows only the documented in-scope files. No files under `templates/`, `review-board/_invalidated/`, `.github/`, `examples/lifecycle-claim-fixtures/`. Ontos scratch (`.mcp.json`, `.ontos.toml`, root `AGENTS.md`, `Ontos_Context_Map.md`) is in `?? ` (untracked) state and was not modified by D.4.

## Watch-item re-attestation

CLEAN (static). Wrapper resolves framework path through `abs_path` over a config-supplied relative `framework_path`; the example config example file holds no absolute paths; fixture group 15 enforces the invariant on generated outputs.

## Verdict

**Approve.** Static inspection of both fix paths confirms closure; direct-run corroboration from the codex and claude-sonnet verifiers covers the test_runner cap that gemini does not hold.
