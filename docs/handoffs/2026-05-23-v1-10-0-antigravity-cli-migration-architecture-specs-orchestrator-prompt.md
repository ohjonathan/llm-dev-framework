---
id: v1-10-0-antigravity-cli-migration-architecture-specs-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
depends_on:
  - v1.10.0-antigravity-cli-migration-architecture
  - v1.10.0-agy-cli-capability-schema-spec
  - v1.10.0-agy-google-dispatch-spec
  - v1.10.0-agy-runtime-overlay-spec
  - v1.10.0-agy-default-flip-readiness-spec
  - v1-10-0-antigravity-cli-migration-tracker
---

# v1.10.0 AGY Architecture And Specs Implementation Orchestrator Prompt

Use this prompt to run the documentation-only implementation slice that reviews,
repairs, and accepts the AGY migration architecture, specs, tracker, and
downstream handoffs. This slice does not implement tokens, schema, dispatch,
verifier, overlay generation, fixtures, or the default flip.

## Required Start State

1. Activate Ontos per `AGENTS.md`.
2. Start from `main` after PR #39 and the restamp commit are present.
3. Create or switch to branch `codex/v1-10-0-agy-architecture-specs`.
4. Inspect local dirt and do not revert unrelated files.

## Load First

- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.10.0-agy-runtime-overlay-spec.md`
- `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md`
- `docs/trackers/v1-10-0-antigravity-cli-migration.md`
- `templates/24-meta-orchestrator-kickoff.md` section 10.5
- `scripts/check-meta-orchestrator-handoff.sh`

## Scope

Allowed paths:

- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-*.md`
- `docs/trackers/v1-10-0-antigravity-cli-migration.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-*-orchestrator-prompt.md`
- `docs/logs/<date>_v1-10-0-antigravity-cli-migration-architecture-specs.md`

Forbidden paths:

- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `manifest/deliverable-manifest.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `tokens.md`
- `examples/`

## 1. Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration-architecture-specs`

Use this exact token for the manifest, tracker, review-board paths, D.6 gate,
retro, and final status strings. The parent deliverable is
`v1-10-0-antigravity-cli-migration`.

## 2. User goal

The user wants the approved AGY migration proposal converted into stable,
reviewable planning artifacts before implementation starts. Success means the
architecture answers the required layer/provider/precedence/error/schema/
verifier/overlay/default-flip/rollback questions, the specs define concrete
fixture-backed implementation contracts, and every downstream handoff can be
executed safely without collapsing the default flip into earlier work.

## 3. Exact artifact list through Phase E

Create or update these artifacts:

- `manifest/v1-10-0-antigravity-cli-migration-architecture-specs.yaml`
- `docs/specs/v1-10-0-antigravity-cli-migration-architecture-specs-spec.md`
  only if the meta-cycle architecture/specs are not sufficient for lifecycle
  execution.
- `docs/trackers/v1-10-0-antigravity-cli-migration-architecture-specs.md`
- `review-board/v1-10-0-antigravity-cli-migration-architecture-specs-D.2-*.md`
- `review-board/v1-10-0-antigravity-cli-migration-architecture-specs-D.3-verdict.md`
- `review-board/v1-10-0-antigravity-cli-migration-architecture-specs-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- `review-board/v1-10-0-antigravity-cli-migration-architecture-specs-D.5-*-verifier.md`
- `review-board/v1-10-0-antigravity-cli-migration-architecture-specs-D.6-orchestrator-gate.md`
- `docs/retros/v1-10-0-antigravity-cli-migration-architecture-specs-retro.md`
- Phase E Ontos log under `docs/logs/`.

The slice may also update the parent architecture, specs, tracker, and handoffs
listed in Scope.

## 4. Strict-provider path

Use the strict-provider path only if three non-author-family CLIs are genuinely
dispatchable and produce real verdict-shaped evidence. Required commands:

- `scripts/dispatch-family-review.sh` for external family dispatches.
- `scripts/verify-family-dispatch.sh --require-complete` for dispatch-result
  verification.
- `scripts/verify-lifecycle.sh --mode strict-p3` for strict lifecycle proof.

If all strict evidence passes, the exact final status string is:

`strict_p3_review_complete`

Strict-P3 requires three non-author-family CLIs actually dispatched in this
session, with `scripts/verify-family-dispatch.sh --require-complete` exiting
0. A 2-of-3 family dispatch is provider-limited fallback by definition.

## 5. Provider-limited fallback path

If strict dispatch is unavailable, continue under provider-limited fallback.
D.6 and Phase E continuation are mandatory. CLI unavailable is a labeling and
routing condition, not a stop condition.

Expected final status string:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

## 6. Stop-only path

Stop only if a work prerequisite is missing or the architecture/spec split would
violate the meta-orchestrator authority boundary. Examples: PR #39 proposal is
absent, a required source document cannot be read, a downstream handoff fails
the 9-field checklist and cannot be repaired, or the docs would require a
default flip before F1-F17 and direct AGY probes exist.

CLI unavailable is NOT a stop condition.

## 7. Validation commands

Run these exact commands before final response:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-architecture-specs-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-dispatch-verifier-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-runtime-overlay-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt.md
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-architecture-specs" --auto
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

`v1-10-0-antigravity-cli-migration-architecture-specs: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes, emit:

`v1-10-0-antigravity-cli-migration-architecture-specs: strict_p3_review_complete; maintainer release actions deferred`
