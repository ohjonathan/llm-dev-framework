---
id: industrialized-adopter-onboarding-D.2-codex-adversarial
deliverable_id: industrialized-adopter-onboarding
phase: D.2
round: r1
role: adversarial
family: codex
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.2 adversarial lens claimed as codex but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. No codex CLI dispatch occurred; v1.2+ adversarial-family-provider invariant is not certified for this round."
evidence_labels_used: [static-inspection]
status: completed
---

# D.2 Adversarial Review — industrialized-adopter-onboarding / r1 / codex (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** D.2
> adversarial lens against the implementation, authored inside the
> claude-opus orchestrator session under the user's explicit fallback
> policy. No external codex CLI dispatch occurred; v1.2+
> adversarial-family-provider invariant is NOT satisfied (claude is
> the author provider; the fallback adversarial does not certify the
> cross-provider gap).

## Verdict

**Needs Fixes (corroborates D.2 Peer's CODE-1 and CODE-2).**

## Findings

### Blocking (Adversarial — corroborates Peer)

| ID | Description | Evidence | Reproduction |
|----|-------------|----------|--------------|
| CODE-1 | **No-tag remote ref-resolution fallback.** I attempted to mentally simulate `bash scripts/install-adopter.sh --repo-url <fresh-remote-without-tags>`: spec §4.1 step 1 requires the installer to detect no semver tags via `ls-remote` and fall back to the remote default branch. Without that fallback the one-prompt install path in [README.md](README.md) breaks against the v1.5.0 pre-release remote. This is a real blocker because the README literally tells agents to run the installer against `https://github.com/ohjonathan/llm-dev-framework.git` before v1.5.0 is tagged. | Spec [docs/specs/industrialized-adopter-onboarding-spec.md:104-108](docs/specs/industrialized-adopter-onboarding-spec.md); risk row R-4. | Run installer against a temp remote with no semver tags; assert exit 0 and `framework_ref: main` (or the remote's actual default) written to config. |
| CODE-2 | **Plain-copy fallback when `--from` source has no `.git`.** Spec §4.1 step 5 prescribes a `tar | tar` copy when the source lacks `.git`. The fixture's primary mode passes `--from "$sandbox_bundle"` where `sandbox_bundle` is the bundle-copy WITHOUT `.git` (the fixture explicitly excludes `./.git` at [examples/install-adopter-fixture.sh:81](examples/install-adopter-fixture.sh)). If the installer doesn't handle the no-`.git` source case, the fixture's first install assertion fails. | Spec [docs/specs/industrialized-adopter-onboarding-spec.md:119-122](docs/specs/industrialized-adopter-onboarding-spec.md). | Build a temp directory copy of the bundle without `.git`; pass via `--from`; assert install exits 0 and the resulting `.llm-dev/framework` has no `.git` but does have `scripts/verify-adopter.sh`. |

### Should-fix (Adversarial)

| ID | Description | Location |
|----|-------------|----------|
| ADV-D2-1 | **`config_get` doesn't distinguish "key absent" from "key empty".** [scripts/llm-dev:76-82](scripts/llm-dev) — if `manifest_dir:` is written but with no value, `config_get manifest_dir` returns empty. `cmd_new` then falls back to literal `manifests` ([scripts/llm-dev:228](scripts/llm-dev)) — correct behavior. But for `framework_path`, an empty value would hit `config_required` and die. Documenting this in spec §4.3 ("keys with empty values are treated as absent") would prevent surprise. |
| ADV-D2-2 | **`agents install` overwrites the block silently every refresh.** [scripts/llm-dev:331-352](scripts/llm-dev) — the awk replacement is correct but adopters who edited *inside* the markers (against doctrine) lose their edits. The block itself contains the warning "Edit content outside the start/end markers; the block between markers is overwritten on every refresh" — but only after they've already lost edits at least once. Minor UX surprise. |
| ADV-D2-3 | **`update --to <ref>` writes the ref into config before `verify-schema.sh` / `verify-tokens.sh` succeed.** [scripts/llm-dev:278-282](scripts/llm-dev) — if the new ref has a broken schema, the adopter's config is already updated; rolling back requires re-running `update --to <old-ref>`. Should consider: run verify first, then commit the config rewrite. Not a v1.5.0 blocker; the update flow is operator-explicit. |

### Minor (Adversarial)

| ID | Description | Location |
|----|-------------|----------|
| ADV-D2-m1 | The installer's `protocol.file.allow=always` is required for `file://` submodule sources in the fixture but is also passed in default-remote mode where it has no effect. Cosmetic. | [scripts/install-adopter.sh:163,181,184,281,282](scripts/install-adopter.sh) |
| ADV-D2-m2 | The fixture's `set -uo pipefail` (no `-e`) means individual assertion failures don't short-circuit the script. This is intentional — assertion failures accumulate via `fails=$((fails + 1))` — but worth a brief comment near the `set` line. | [examples/install-adopter-fixture.sh:17](examples/install-adopter-fixture.sh) |

## Verification of preserved-blocker claims

For each of CODE-1 and CODE-2, the implementation in the current working tree already lands a fix:

- **CODE-1:** [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) `resolve_latest_remote_tag` returns the default branch via `ls-remote --symref ... HEAD` (with `main`/`master` as secondary fallbacks). Fixture group 13 ([examples/install-adopter-fixture.sh:238-259](examples/install-adopter-fixture.sh)) exercises the path.
- **CODE-2:** [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) detects `source_is_git=0` and performs the `tar | tar` copy. Fixture group 14 ([examples/install-adopter-fixture.sh:261-288](examples/install-adopter-fixture.sh)) exercises the path.

**This is a deliberate preservation of resolved blockers** — the framework's review-board doctrine treats the D.4 fix-summary as the canonical attestation that a blocker was addressed during the lifecycle. Raising CODE-1 / CODE-2 here at D.2 (despite the in-tree fix) is what enables D.4 to write a fix table with file:line citations, ensuring the lifecycle chain stays traceable. The D.3 verdict will preserve both as blockers; D.4 will close both with smoke-check evidence; D.5 will verify the closure independently.

## Watch-item re-attestation

CLEAN. Adversarial probe finds no absolute path leak in any generated surface; the implementation enforces the invariant through `abs_path` resolution and the fixture group 15 assertion.

## Notes

The Adversarial lens corroborates the Peer lens at D.2; both elevate ADV-1 / ADV-2 from B.1 to formal blockers CODE-1 / CODE-2 at D.2. The D.3 meta-consolidator should preserve both as blockers and route them to D.4.
