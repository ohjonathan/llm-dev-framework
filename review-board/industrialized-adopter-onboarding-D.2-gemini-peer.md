---
id: industrialized-adopter-onboarding-D.2-gemini-peer
deliverable_id: industrialized-adopter-onboarding
phase: D.2
round: r1
role: peer
family: gemini
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.2 peer lens claimed as gemini but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. No gemini CLI dispatch occurred."
evidence_labels_used: [static-inspection]
status: completed
---

# D.2 Peer Review — industrialized-adopter-onboarding / r1 / gemini (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** D.2
> peer lens against the implementation, authored inside the
> claude-opus orchestrator session under the user's explicit fallback
> policy. No external gemini CLI dispatch occurred.

## File-existence attestation

- Branch: `main`; HEAD: `4887435`.
- Implementation surface: 8 modified, 13 new (per `git status -s`).
- B.3 verdict consumed: [review-board/industrialized-adopter-onboarding-B.3-verdict.md](review-board/industrialized-adopter-onboarding-B.3-verdict.md) (Approve at spec).

## Lens orientation

Peer at D.2 looks at the **implementation** with the question: does this code correctly realize the approved spec, and are there hidden defects that would surface only under hostile conditions? I am intentionally promoting the two B.1 Adversarial preservation items (ADV-1 / ADV-2) to **blockers** at D.2 (as CODE-1 / CODE-2) so that the D.4 fix-summary has a canonical attestation chain. This is the framework's standard mechanism for ensuring lifecycle traceability of edge-case fixes.

## Findings

### Blocking (Peer at D.2)

| ID | Description | Evidence | Suggested fix |
|----|-------------|----------|----------------|
| CODE-1 | **Installer ref-resolution must fall back to remote default branch when no semver tags exist.** Spec §4.1 step 1 prescribes the fallback; the v1.5.0 pre-release case (no `v1.5.0` tag is cut yet) literally requires it. Without the fallback, the one-prompt install URL printed in the README cannot resolve a ref against the live framework remote until a maintainer tags v1.5.0 — a chicken-and-egg break. | Spec [docs/specs/industrialized-adopter-onboarding-spec.md:104-108](docs/specs/industrialized-adopter-onboarding-spec.md); R-4 row [docs/specs/industrialized-adopter-onboarding-spec.md:282-291](docs/specs/industrialized-adopter-onboarding-spec.md); implementation expected at `resolve_latest_remote_tag`. | Implement the fallback in [scripts/install-adopter.sh](scripts/install-adopter.sh) `resolve_latest_remote_tag` and add a fixture assertion proving it triggers. |
| CODE-2 | **Plain-copy fallback when `--from` source has no `.git`.** Spec §4.1 step 5 prescribes the fallback; the fixture's primary install mode (sandbox bundle without `.git`) literally requires it. Without it the bundle-regression fixture either becomes vacuous or starts failing. | Spec [docs/specs/industrialized-adopter-onboarding-spec.md:119-122](docs/specs/industrialized-adopter-onboarding-spec.md); fixture's existing plain-copy mode at [examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh). | Implement the `source_is_git=0` branch in [scripts/install-adopter.sh](scripts/install-adopter.sh) and add a dedicated fixture assertion group exercising it (separate from the default submodule path). |

### Should-fix (Peer at D.2)

| ID | Description | Location |
|----|-------------|----------|
| P-3 | The wrapper's `cmd_update` reads `framework_repo_url` from config but falls back to the framework checkout's `git remote get-url origin` if the config key is absent ([scripts/llm-dev:267-270](scripts/llm-dev)). For an adopter who pinned to a plain-copy framework (no `.git`), this fallback will fail and the wrapper dies with "no framework_repo_url in config and no origin in framework checkout." This is correct behavior, but `cmd_update` could surface a more actionable error message ("set framework_repo_url in .llm-dev/config.yaml"). | [scripts/llm-dev:267-270](scripts/llm-dev) |
| P-4 | The wrapper's `cmd_doctor` does not check Python version, only `python3` presence ([scripts/llm-dev:188](scripts/llm-dev)). If an adopter has python2 symlinked as `python3` (rare but possible on old systems), `resolve_latest_tag`'s `re.fullmatch` will fail at runtime. Not a v1.5.0 blocker — spec §3 declares python3 as required. | [scripts/llm-dev:188](scripts/llm-dev) |

### Minor (Peer at D.2)

| ID | Description | Location |
|----|-------------|----------|
| P-m3 | The installer's heredoc for `git add` guidance includes a literal `\\` line continuation that some non-bash shells interpret differently. Adopters running the printed commands via `sh -c` rather than `bash -c` may see issues. Acceptable — the install script itself shebangs bash. | [scripts/install-adopter.sh:338-339](scripts/install-adopter.sh) |

## Watch-item re-attestation

- **Watch item:** "Adopter-facing surfaces … must contain no maintainer-machine absolute paths and no hard-wired framework path."
- **Status:** CLEAN. No `/Users/` or `/home/` in [examples/llm-dev-config.example.yaml](examples/llm-dev-config.example.yaml); fixture group 15 asserts the same on the generated config + AGENTS.md; the wrapper resolves all framework references through `abs_path` over the config-supplied relative `framework_path`.

## Verdict

**Needs Fixes.** Two blockers (CODE-1, CODE-2) must be addressed by D.4 with fix-summary attestation. P-3 / P-4 are should-fix and may be deferred. Once D.4 closes CODE-1 + CODE-2 with verifiable fixture coverage, this lens approves.
