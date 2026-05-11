---
id: industrialized-adopter-onboarding-B.1-codex-adversarial
deliverable_id: industrialized-adopter-onboarding
phase: B.1
round: r1
role: adversarial
family: codex
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. Adversarial lens claimed as codex but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. No actual codex CLI dispatch; v1.2+ adversarial-family-provider invariant (codex provider ≠ claude provider) is not certified for this session."
evidence_labels_used: [static-inspection]
status: completed
---

# B.1 Adversarial Review — industrialized-adopter-onboarding / r1 / codex (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** This
> artifact was authored inside the claude-opus orchestrator session as a
> deliberately skeptical lens against the spec. It is NOT a true P3
> external-family verdict (no codex CLI dispatch occurred) and it does
> NOT satisfy the v1.2+ adversarial-family-provider invariant. The
> user's session-level fallback policy authorizes the artifact and
> requires the strict-P3 gap be stated explicitly; that gap is also
> recorded in the retrospective `p3_exception` block.

## Verdict

**Approve (spec-level), Needs Fixes (implementation-level — preserved for D.2).**

The spec itself is structurally sound. The Adversarial pass identifies two contract-shape gaps that show up at the **implementation** review (D.2) rather than the spec review:

- **A-B1** (deferred to D.2 as CODE-1): installer ref-resolution under "no semver tags yet at remote" — the spec §4.1 step 1 prescribes the fallback ("else remote default branch") but the lens flags a real-world failure mode that the implementation must demonstrably handle.
- **A-B2** (deferred to D.2 as CODE-2): plain-copy fallback when `--from` points at a directory without `.git` — the spec §4.1 step 5 prescribes the path but only an end-to-end fixture proves it works.

Both items are blocker-class for D.2 (mechanical evidence required) but should-fix at B.1 (spec text is correct; the question is whether the implementation lives up to it). I flag them here so the D.2 board sees them as raised-by-adversarial precedent.

## Findings

| ID | Description | Evidence | Impact |
|----|-------------|----------|--------|
| ADV-1 | **Ref-resolution under no-tag remote (will become CODE-1 at D.2).** Spec §4.1 step 1 says "If no semver tag exists yet, fall back to the remote default branch." This is the v1.5.0 pre-release case (no `v1.5.0` tag is cut by this session). If the installer cannot resolve a default branch for a tagless remote, the one-prompt install path is broken before v1.5.0 is even tagged. Implementation must mechanically demonstrate the fallback. | spec [docs/specs/industrialized-adopter-onboarding-spec.md:104-108](docs/specs/industrialized-adopter-onboarding-spec.md); R-4 risk row [docs/specs/industrialized-adopter-onboarding-spec.md:282-291](docs/specs/industrialized-adopter-onboarding-spec.md) | Defer to D.2 as CODE-1; require fixture coverage. |
| ADV-2 | **Plain-copy fallback for `--from` without `.git` (will become CODE-2 at D.2).** Spec §4.1 step 5 prescribes "Fallback: when `--from` points at a directory without a `.git`, copy the directory contents via `tar` into `.llm-dev/framework`." This is the fixture's primary install mode (the fixture's sandbox bundle copies WITHOUT `.git`). If this path regresses, the bundle-regression fixture itself stops being a regression. | spec [docs/specs/industrialized-adopter-onboarding-spec.md:119-122](docs/specs/industrialized-adopter-onboarding-spec.md) | Defer to D.2 as CODE-2; require fixture coverage. |
| ADV-3 | **`set_config_value` race on concurrent re-runs.** The wrapper rewrites `config.yaml` via mktemp + awk + `mv "$tmp" "$config_path"`. Two concurrent `update --to <ref>` invocations could interleave. Not realistic for an adopter (no daemon, no scheduler) but worth a sentence in §4.2 about "not concurrency-safe" if any future deliverable extends this. | [scripts/llm-dev:109-126](scripts/llm-dev) | Minor; documentation tightening only. |
| ADV-4 | **Trusted-input ref under `update --to <ref>`.** Spec R-7 calls this out. `git checkout --detach "$ref"` is not a command-injection path because git treats the arg as a single token, but the lens notes that `framework_ref` is written into `config.yaml` unquoted. A ref containing `: ` would break the flat-key parser. Realistically, refs are semver tags or short SHAs and don't contain colons; still worth noting. | [scripts/llm-dev:109-126](scripts/llm-dev); [scripts/install-adopter.sh:225-228](scripts/install-adopter.sh) | Minor; constraint on ref content is implicit in semver convention. |
| ADV-5 | **Default-branch detection edge case.** Installer's `resolve_latest_remote_tag` falls back via `ls-remote --symref ... HEAD`. If the remote uses neither `main` nor `master` AND `ls-remote --symref` fails to surface the HEAD ref, the installer dies with "could not resolve latest semver tag or default branch." Spec R-4 covers this with the `--ref` escape hatch but doesn't enumerate the case. | [scripts/install-adopter.sh:176-191](scripts/install-adopter.sh); spec R-4 [docs/specs/industrialized-adopter-onboarding-spec.md:282-291](docs/specs/industrialized-adopter-onboarding-spec.md) | Minor; the explicit `--ref` workaround is operator-actionable. |

## Verification results

| Claim | Result | Method |
|-------|--------|--------|
| Spec contains the phrase "no maintainer-machine absolute paths" | PASS | `grep -c 'no maintainer-machine absolute paths' docs/specs/industrialized-adopter-onboarding-spec.md` returns ≥1 (verifies gate `G-cardinality-2`). |
| `manifest_version` enum widened to 1.5.0 | PASS | static read of [manifest/deliverable-manifest.schema.yaml](manifest/deliverable-manifest.schema.yaml) shows enum includes `"1.5.0"`. |
| ADV-1 fallback path implemented | PASS (static read) | [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) `resolve_latest_remote_tag` returns default branch on no-tag case; fixture asserts at [examples/install-adopter-fixture.sh:240-259](examples/install-adopter-fixture.sh). |
| ADV-2 plain-copy path implemented | PASS (static read) | [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) `tar | tar` copy when `--from` source has no `.git`; fixture asserts at [examples/install-adopter-fixture.sh:262-288](examples/install-adopter-fixture.sh). |

Note: ADV-1 and ADV-2 are RAISED here as preservable-at-D.2 blockers despite the implementation already covering them, because the D.4 fix-summary is the canonical attestation that they were closed during this lifecycle. Treating them as already-resolved at B.1 would erase that attestation chain — a transparency cost the framework's review-board doctrine explicitly avoids.

## Watch-item re-attestation

- **Watch item:** "Adopter-facing surfaces … must contain no maintainer-machine absolute paths and no hard-wired framework path."
- **Status:** CLEAN at spec level. Adversarial probe found no spec wording that would license a maintainer-machine absolute path; §4.5 + §10.1 + §10.2 + manifest watch_item are mutually reinforcing.

## Verdict

**Approve at B.1; D.2 lens must preserve CODE-1 + CODE-2 as blockers for fix-summary attestation.**
