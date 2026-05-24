---
id: v1-10-0-antigravity-cli-migration-runtime-overlay-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
depends_on:
  - v1.10.0-agy-runtime-overlay-spec
  - runtime-overlay-architecture
---

# v1.10.0 AGY Runtime Overlay Implementation Orchestrator Prompt

Use this prompt for the AGY runtime overlay slice. This slice adds Antigravity
plugin Output B ergonomics and must not change dispatch evidence semantics.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` with architecture/specs landed.
3. Create branch `codex/v1-10-0-agy-runtime-overlay`.
4. Inspect local dirt and stage only files belonging to this slice.

## Load First

- `docs/specs/v1.10.0-agy-runtime-overlay-spec.md`
- `docs/runtime-overlay-architecture.md`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `examples/runtime-overlay-fixture.py`

## Scope

Allowed paths:

- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `examples/runtime-overlay-fixture.py`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- generated-output examples if the spec requires them.

Forbidden paths:

- `tokens.md`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-all.sh` AGY fixture loop registration
- default-resolution flip code
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`
- dispatch/verifier fixture payloads outside F15 attack-input coverage

Default flip is forbidden.

## 1. Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration-runtime-overlay`

Use this exact token for the manifest, tracker, review-board paths, D.6 gate,
retro, and final status strings. The parent deliverable is
`v1-10-0-antigravity-cli-migration`.

## 2. User goal

The user wants Antigravity users to get the same generated Output B ergonomics
as Codex, Claude, and Gemini users, without blurring overlays into lifecycle
evidence. Success means `--target agy` generates a plugin package with
`evidence_role: none`, plugin inventory is non-evidence provenance, and override
attempts against prompts, evidence paths, or receipt metadata are refused.

## 3. Exact artifact list through Phase E

Create or update these artifacts:

- `manifest/v1-10-0-antigravity-cli-migration-runtime-overlay.yaml`
- `docs/specs/v1-10-0-antigravity-cli-migration-runtime-overlay-spec.md` only
  if the parent overlay spec is not sufficient.
- `docs/trackers/v1-10-0-antigravity-cli-migration-runtime-overlay.md`
- `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-D.2-*.md`
- `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-D.3-verdict.md`
- `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-D.5-*-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-runtime-overlay-D.6-orchestrator-gate.md`
- `docs/retros/v1-10-0-antigravity-cli-migration-runtime-overlay-retro.md`
- Phase E Ontos log under `docs/logs/`.

Implementation artifacts include the overlay generator, wrapper command, runtime
overlay architecture update, and F15 fixture coverage. F15 must record the
generator or validator refusal phase and non-success outcome for override
attempts.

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
and Phase E continuation are mandatory.

Expected final status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## 6. Stop-only path

Stop only if a prerequisite is missing, AGY has no plugin surface that can be
represented without guesswork, or the implementation would make overlays count
as review evidence.

CLI unavailable is NOT a stop condition. It routes to provider-limited fallback
or an honest plugin-validation blocker.

## 7. Validation commands

Run these exact commands before final response:

```bash
bash -n scripts/generate-overlays.sh
bash scripts/generate-overlays.sh --target all --out "$(mktemp -d)" --force
python3 examples/runtime-overlay-fixture.py
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-runtime-overlay" --auto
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

`v1-10-0-antigravity-cli-migration-runtime-overlay: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes, emit:

`v1-10-0-antigravity-cli-migration-runtime-overlay: strict_p3_review_complete; maintainer release actions deferred`
