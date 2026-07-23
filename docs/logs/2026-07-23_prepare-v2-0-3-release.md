---
id: log_20260723_prepare-v2-0-3-release
type: log
status: complete
event_type: chore
source: cli
branch: codex/v2-0-3-release-prep
created: '2026-07-23'
---

# prepare-v2-0-3-release

## Goal

Prepare a reviewable `v2.0.3` patch-release candidate from immutable
`origin/main` commit `0fa1a85f`, without editing the user's divergent control
checkout and without tagging, publishing, merging, closing issues, changing
certification state, or starting implementation from the next cycle.

## Key Decisions

- Selected **v2.0.3**, not v2.1.0. The completed post-v2.0.2 backlog-close
  cycle is additive patch material, while the frozen continuation plan says
  V2-I127 board debt must clear before a v2.1.0 tag.
- Worked in the isolated `codex/v2-0-3-release-prep` worktree rooted at
  `origin/main`, preserving all unrelated local changes in the control
  checkout.
- Kept lifecycle history explicit: every Move 6 slice merged under maintainer
  authority with certification **HELD**; this release candidate does not claim
  strict-P3 certification.
- Added `"2.0.3"` to the additive manifest-version enum while retaining all
  prior values and the already-reserved `"2.1.0"` contract.
- Used the repository's required released-heading PR-window convention in
  `CHANGELOG.md`; the same entry explicitly says the tag and GitHub release are
  still pending. `verify-version-bump.sh --allow-untagged-newest` is the
  repository's mechanical guard for this exact pre-tag state.
- Treated the installed ShellCheck gate as real release readiness. Two
  previously captured timeout return codes are now asserted, and one dead
  i94-route fixture assignment was removed. Production scripts and behavior
  are unchanged.
- Completed a read-only next-cycle Move 0 route preflight: bounded Codex and
  AGY probes succeeded, AGY is 1.1.5, and the repository's attested GLM live
  probe passed. No review packet was transmitted and no lifecycle round was
  consumed.

## Alternatives Considered

- **Prepare v2.1.0 now** — rejected because the continuation contract explicitly
  gates that minor tag on V2-I127 board-debt clearance.
- **Tag current main directly** — rejected because release surfaces, version
  acceptance, and the full verifier suite first need a reviewable change set.
- **Edit the dirty control checkout** — rejected to avoid disturbing
  user-owned, divergent work.
- **Suppress the ShellCheck findings** — rejected where a direct assertion or
  dead-code removal made the fixtures more truthful.

## Impacts

- `CHANGELOG.md`, `README.md`, and `ROADMAP.md` describe the v2.0.3 release
  candidate and its HELD-certification history.
- `manifest/deliverable-manifest.schema.yaml` accepts the new patch version
  additively.
- Two test fixtures are ShellCheck-clean with no production-path change.
- No tag, GitHub release, merge, issue transition, evidence upgrade,
  certification claim, external review dispatch, or next-cycle build occurred.

## Testing

- `bash scripts/verify-all.sh` — **PASSED**. The only suite skip was the
  opt-in NeuralWatt live probe; that probe was then run separately and passed
  for the GLM family.
- `bash scripts/verify-shellcheck.sh` — **OK (99 scripts clean at
  severity=warning)**.
- `bash examples/dispatch-timeout-fixture.sh` and
  `bash examples/i94-route-fixture.sh` — **PASS**.
- `bash scripts/verify-schema.sh` — **PASS**.
- `bash scripts/verify-version-bump.sh --allow-untagged-newest` — **PASS** for
  v2.0.3 while correctly allowing the not-yet-published newest version.
- `scripts/llm-dev verify-live-docs` and `git diff --check` — **PASS/clean**.
- Bounded route preflight: Codex **OK**; AGY 1.1.5 **OK**; attested
  NeuralWatt/OpenCode GLM live probe **PASS**. These are route-readiness
  observations, not certification evidence.
