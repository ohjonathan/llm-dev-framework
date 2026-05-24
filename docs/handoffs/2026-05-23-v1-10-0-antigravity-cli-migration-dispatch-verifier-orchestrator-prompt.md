---
id: v1-10-0-antigravity-cli-migration-dispatch-verifier-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
depends_on:
  - v1.10.0-agy-google-dispatch-spec
  - v1.10.0-agy-cli-capability-schema-spec
---

# v1.10.0 AGY Dispatch And Verifier Implementation Orchestrator Prompt

Use this prompt for the AGY dispatch wrapper and verifier substrate exception
slice. This slice enables opt-in AGY execution for Gemini-family work and
preserves Gemini-default behavior.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` with the probe/schema slice landed.
3. Create branch `codex/v1-10-0-agy-dispatch-verifier`.
4. Inspect local dirt and stage only files belonging to this slice.

## Load First

- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-all.sh`
- `templates/02-phase-dispatch-handoff.md`
- `examples/v1_10_0-agy-cli-migration-fixtures/` if already present.

## Scope

Allowed paths:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `templates/02-phase-dispatch-handoff.md`
- `examples/v1_10_0-agy-cli-migration-fixtures/`
- docs named by Spec B.
- `ROADMAP.md` for G-scope-1.5 release note.

Read/run only:

- `scripts/verify-all.sh`

Forbidden paths:

- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `tokens.md` net-new token additions
- `scripts/cli-probe.sh` probe/default-resolution ownership, except fixture
  stubs explicitly required by Spec B
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `scripts/verify-all.sh` AGY fixture loop registration
- `docs/runtime-overlay-architecture.md`
- `review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`
- default-flip release docs that prefer AGY by default

Default flip is forbidden.

## 1. Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration-dispatch-verifier`

Use this exact token for the manifest, tracker, review-board paths, D.6 gate,
retro, and final status strings. The parent deliverable is
`v1-10-0-antigravity-cli-migration`.

## 2. User goal

The user wants Gemini-family dispatch to be able to run through AGY safely
without weakening strict-P3. Success means the wrapper constructs safe AGY argv,
classifies AGY stdout/stderr failures honestly, preserves model restrictions,
and the verifier accepts only the narrow `is_gemini_via_agy_substrate`
exception while rejecting `family: agy`. F12 must cover the Issue #42
(`https://github.com/ohjonathan/llm-dev-framework/issues/42`) Gemini
stdout-shape failure class through wrapper-captured AGY stdout, while leaving
generic receipt-chain hardening out of this slice.

## 3. Exact artifact list through Phase E

Create or update these artifacts:

- `manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml`
- `docs/specs/v1-10-0-antigravity-cli-migration-dispatch-verifier-spec.md`
  only if Spec B is not sufficient.
- `docs/trackers/v1-10-0-antigravity-cli-migration-dispatch-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-D.2-*.md`
- `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-D.3-verdict.md`
- `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-D.5-*-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-D.6-orchestrator-gate.md`
- `docs/retros/v1-10-0-antigravity-cli-migration-dispatch-verifier-retro.md`
- Phase E Ontos log under `docs/logs/`.

Implementation artifacts include wrapper/verifier changes and fixtures F3, F4,
F5, F6, F8b, F10, F11, F12, and F17. Wrapper/verifier changes must carry
`intent_model_restrictions` into AGY result receipts so model-restriction
fail-closed predicates are machine-checkable. F12 must preserve raw and
normalized stdout paths when the F35/F36 single-fence normalization applies. F17
must exercise at least missing AGY binary, broken auth, and failed probe with
binary present.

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
and Phase E continuation are mandatory. Label operator-executed or blocked
dispatches honestly.

Expected final status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## 6. Stop-only path

Stop only if a prerequisite is missing, AGY support would require a new review
family, verifier edits would weaken strict-P3 cardinality, or the default flip
would have to happen in this slice.

CLI unavailable is NOT a stop condition.

## 7. Validation commands

Run these exact commands before final response:

```bash
bash -n scripts/dispatch-family-review.sh
bash -n scripts/verify-family-dispatch.sh
bash scripts/verify-family-dispatch.sh --allow-pending
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-dispatch-verifier" --auto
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

`v1-10-0-antigravity-cli-migration-dispatch-verifier: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes, emit:

`v1-10-0-antigravity-cli-migration-dispatch-verifier: strict_p3_review_complete; maintainer release actions deferred`
