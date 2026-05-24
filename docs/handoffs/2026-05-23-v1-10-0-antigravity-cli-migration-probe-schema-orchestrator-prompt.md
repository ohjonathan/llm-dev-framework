---
id: v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
depends_on:
  - v1.10.0-agy-cli-capability-schema-spec
  - v1.10.0-agy-google-dispatch-spec
---

# v1.10.0 AGY Probe And Schema Implementation Orchestrator Prompt

Use this prompt for the probe, token, schema, and Template 02 foundation slice.
This slice is additive and must not flip the Google-family default.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` with the architecture/specs slice landed.
3. Create branch `codex/v1-10-0-agy-probe-schema`.
4. Inspect local dirt and stage only files belonging to this slice.

## Load First

- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `tokens.md`
- `scripts/cli-probe.sh`
- `manifest/deliverable-manifest.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `scripts/verify-all.sh`

## Scope

Allowed paths:

- `tokens.md`
- `scripts/cli-probe.sh`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- `scripts/verify-all.sh`
- docs and release notes required by the spec.

Forbidden paths:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- default-resolution flip logic outside the additive probe behavior in
  `scripts/cli-probe.sh`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`
- runtime overlay generated outputs

Default flip is forbidden.

## 1. Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration-probe-schema`

Use this exact token for the manifest, tracker, review-board paths, D.6 gate,
retro, and final status strings. The parent deliverable is
`v1-10-0-antigravity-cli-migration`.

## 2. User goal

The user wants AGY to become a schema-visible, probe-visible execution CLI for
Gemini-family work without changing runtime defaults. Success means operators
can see AGY health and kill-switch state, manifests can express
`execution_clis.agy`, Template 02 can show Gemini-via-AGY intent/result shapes,
and existing Gemini manifests and fixtures remain valid.

## 3. Exact artifact list through Phase E

Create or update these artifacts:

- `manifest/v1-10-0-antigravity-cli-migration-probe-schema.yaml`
- `docs/specs/v1-10-0-antigravity-cli-migration-probe-schema-spec.md` only if
  the parent schema spec is not sufficient.
- `docs/trackers/v1-10-0-antigravity-cli-migration-probe-schema.md`
- `review-board/v1-10-0-antigravity-cli-migration-probe-schema-D.2-*.md`
- `review-board/v1-10-0-antigravity-cli-migration-probe-schema-D.3-verdict.md`
- `review-board/v1-10-0-antigravity-cli-migration-probe-schema-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- `review-board/v1-10-0-antigravity-cli-migration-probe-schema-D.5-*-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-probe-schema-D.6-orchestrator-gate.md`
- `docs/retros/v1-10-0-antigravity-cli-migration-probe-schema-retro.md`
- Phase E Ontos log under `docs/logs/`.

Implementation artifacts include `tokens.md`, `scripts/cli-probe.sh`,
`manifest/deliverable-manifest.schema.yaml`, `templates/02-phase-dispatch-handoff.md`,
and fixtures F1, F2, F7, F8a, F9, F13, F14, F16. This slice also owns
`scripts/verify-all.sh` AGY fixture-provenance enforcement: when AGY fixture
directories are present, require fixture path, captured runner output SHA-256,
timestamp plus session id, and exact script invocation.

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
and Phase E continuation are mandatory. Partial strict dispatch is fallback by
definition.

Expected final status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## 6. Stop-only path

Stop only if a prerequisite is missing, the schema cannot remain additive, the
implementation would require `family: agy`, or the default flip would have to
happen in this slice.

CLI unavailable is NOT a stop condition. It routes to provider-limited fallback
or an honest fixture/probe blocker.

## 7. Validation commands

Run these exact commands before final response:

```bash
bash scripts/verify-schema.sh
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-probe-schema" --auto
```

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

## 9. Final response status language

If validation passes under provider-limited fallback, emit:

`v1-10-0-antigravity-cli-migration-probe-schema: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes, emit:

`v1-10-0-antigravity-cli-migration-probe-schema: strict_p3_review_complete; maintainer release actions deferred`
