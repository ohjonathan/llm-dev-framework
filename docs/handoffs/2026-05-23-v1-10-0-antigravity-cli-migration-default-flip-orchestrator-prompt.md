---
id: v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
depends_on:
  - v1.10.0-agy-default-flip-readiness-spec
  - v1.10.0-agy-google-dispatch-spec
---

# v1.10.0 AGY Default Flip Implementation Orchestrator Prompt

Use this prompt only after the architecture, schema/probe, dispatch/verifier,
and runtime overlay slices have landed on `main`. This is the only slice allowed
to flip the Google-family default to AGY.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` after all earlier AGY implementation slices have landed.
3. Create branch `codex/v1-10-0-agy-default-flip`.
4. Inspect local dirt and stage only files belonging to this slice.

## Load First

- `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-all.sh`
- AGY fixture directory from prior slices.

## Scope

Allowed paths:

- default-resolution code in `scripts/cli-probe.sh` and
  `scripts/dispatch-family-review.sh`
- `tokens.md` only for legacy-fallback or kill-switch wording
- `templates/02-phase-dispatch-handoff.md`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`
- release docs and notes.

Read/run only:

- `scripts/verify-all.sh`

Forbidden paths:

- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `tokens.md` net-new AGY token additions
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `scripts/verify-all.sh` AGY fixture loop registration
- prior-slice fixture authorship changes except post-flip F14 re-execution
  evidence and readiness provenance

Default flip is allowed only in this slice and only after all entry criteria are
met.

## 1. Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration-default-flip`

Use this exact token for the manifest, tracker, review-board paths, D.6 gate,
retro, and final status strings. The parent deliverable is
`v1-10-0-antigravity-cli-migration`.

## 2. User goal

The user wants AGY to become the preferred Google-family execution CLI only
after the fixture matrix and direct probes prove it is safe. Success means
healthy AGY is preferred, Gemini CLI remains a forced legacy fallback, timeout
and rate-limit hazards are proven guarded, and release docs clearly state that
strict-P3 provider counting is unchanged.

## 3. Exact artifact list through Phase E

Create or update these artifacts:

- `manifest/v1-10-0-antigravity-cli-migration-default-flip.yaml`
- `docs/specs/v1-10-0-antigravity-cli-migration-default-flip-spec.md` only if
  the readiness spec is not sufficient.
- `docs/trackers/v1-10-0-antigravity-cli-migration-default-flip.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-D.2-*.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-D.3-verdict.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-D.5-*-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate.md`
- `docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md`
- Phase E Ontos log under `docs/logs/`.

Implementation artifacts include default-resolution code, release docs, F1-F17
fixture proof, direct AGY probe provenance, and kill-switch rollback proof.

## 4. Strict-provider path

Use the strict-provider path only if three non-author-family CLIs produce real
verdict-shaped evidence. Required commands:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh --require-complete`
- `scripts/verify-lifecycle.sh --mode strict-p3`

If strict evidence passes, the exact final status string is:

`strict_p3_review_complete`

Strict-P3 requires three non-author-family CLIs actually dispatched in this
session, with `scripts/verify-family-dispatch.sh --require-complete` exiting
0. A 2-of-3 family dispatch is provider-limited fallback by definition.

## 5. Provider-limited fallback path

If strict dispatch is unavailable, continue in provider-limited fallback. D.6
and Phase E continuation are mandatory. Direct AGY probes may support readiness
but do not certify strict-P3.

Expected final status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## 6. Stop-only path

Stop only if a prerequisite is missing, an earlier AGY slice has not landed,
F1-F17 are incomplete, direct probe provenance is missing, the kill switch does
not force Gemini CLI, or the implementation would remove Gemini CLI support.

CLI unavailable is NOT a stop condition by itself. It records a readiness
blocker or routes to provider-limited fallback.

## 7. Validation commands

Run these exact commands before final response:

```bash
bash scripts/cli-probe.sh
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-default-flip" --auto
```

If live AGY probes cannot be ethically or reliably induced, record the blocker
in D.6 and the retro. Do not fabricate probe output.

## 8. Commit / tag / push / merge / issue-closure policy

All release actions are maintainer-deferred unless explicitly authorized.

| Action | May perform in session? | Owner |
| --- | --- | --- |
| git commit | No, unless explicitly authorized | Maintainer-deferred |
| git tag | No | Maintainer-deferred |
| git push | No | Maintainer-deferred |
| GitHub PR / merge | No | Maintainer-deferred |
| GitHub release | No | Maintainer-deferred |
| Issue closure | No | Maintainer-deferred |

Post-merge restamping commits in this workstream must be mechanical-only per
the `framework.md:1117-1120` cap amendment policy: only ROADMAP status/SHA lines and
proposal metadata `TBD` fields may change. Verifier, schema, template, token,
script, fixture, and runtime payload changes are forbidden in restamps.

Do not close issue #26 or #27 under this cap amendment.

## 9. Final response status language

If validation passes under provider-limited fallback, emit:

`v1-10-0-antigravity-cli-migration-default-flip: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes, emit:

`v1-10-0-antigravity-cli-migration-default-flip: strict_p3_review_complete; maintainer release actions deferred`
