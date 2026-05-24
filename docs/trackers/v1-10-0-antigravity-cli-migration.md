---
id: v1-10-0-antigravity-cli-migration-tracker
deliverable_id: v1-10-0-antigravity-cli-migration
type: tracker
status: draft
date: 2026-05-23
target_release: v1.10.0
depends_on:
  - v1.10.0-antigravity-cli-migration-proposal
  - v1.10.0-antigravity-cli-migration-architecture
---

# v1.10.0 Antigravity CLI Migration Tracker

## Release-Order Invariant

1. Architecture lands first.
2. Specs land next and may refine slice boundaries.
3. Implementation slices land independently behind Gemini-default behavior.
4. The default flip lands last and only after the readiness spec says F1-F17
   and direct AGY probes are complete.

## Meta-Cycle Artifacts

| Artifact | Owner session type | Branch suggestion | Allowed path set | Required fixtures | Review requirement | Exit criteria | Default flip allowed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Architecture | meta-cycle | `codex/v1-10-0-agy-implementation-plan` | `docs/v1.10.0-antigravity-cli-migration-architecture.md` | None | Meta-cycle self-check plus downstream Slice 0 review | Architecture answers all 10 required questions and preserves non-goals | No |
| Schema spec | spec | `codex/v1-10-0-agy-implementation-plan` | `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md` | F7, F8a, F9, F16 named | Downstream Slice 0 review | Spec has paths, acceptance criteria, non-goals, handoff pointer | No |
| Dispatch spec | spec | `codex/v1-10-0-agy-implementation-plan` | `docs/specs/v1.10.0-agy-google-dispatch-spec.md` | F1-F6, F8b, F10-F14, F17 named | Downstream Slice 0 review | Spec preserves Gemini family/provider and defines AGY hard-fail shapes | No |
| Runtime overlay spec | spec | `codex/v1-10-0-agy-implementation-plan` | `docs/specs/v1.10.0-agy-runtime-overlay-spec.md` | F15 named | Downstream Slice 0 review | Spec keeps Output B non-evidence boundary | No |
| Default-flip readiness spec | spec | `codex/v1-10-0-agy-implementation-plan` | `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md` | F1-F17 plus direct probes named | Downstream Slice 0 review | Spec blocks default flip until all readiness evidence exists | No |
| Tracker | meta-cycle | `codex/v1-10-0-agy-implementation-plan` | `docs/trackers/v1-10-0-antigravity-cli-migration.md` | None | Meta-cycle validation | Rows cover all artifacts and slices | No |
| Downstream handoffs | meta-cycle | `codex/v1-10-0-agy-implementation-plan` | `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-*-orchestrator-prompt.md` | Handoff checker fixture | `scripts/check-meta-orchestrator-handoff.sh` | All five handoffs pass 9-field checker | No |

## Implementation Slices

| Slice | Owner session type | Branch suggestion | Allowed path set | Required fixtures | Review requirement | Exit criteria | Default flip allowed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Slice 0: architecture and specs | implementation slice | `codex/v1-10-0-agy-architecture-specs` | Architecture doc, four v1.10.0 AGY specs, tracker, handoffs, Ontos log | Handoff checker for all emitted prompts | Provider-limited fallback allowed; strict-P3 only with real dispatch evidence | Architecture/specs/handoffs accepted; handoff checker and `verify-all.sh` pass | No |
| Slice 1: probe, token, and schema foundation | implementation slice | `codex/v1-10-0-agy-probe-schema` | `tokens.md`, `scripts/cli-probe.sh`, `manifest/deliverable-manifest.schema.yaml`, `templates/02-phase-dispatch-handoff.md`, schema/probe fixtures, `scripts/verify-all.sh` AGY fixture loop, README/CHANGELOG/ROADMAP if required | F1, F2, F7, F8a, F9, F13, F14, F16 | Regular lifecycle review; provider-limited fallback if strict dispatch unavailable | AGY tokens/probe/schema are additive; existing manifests and Gemini fixtures pass | No |
| Slice 2: dispatch and verifier substrate exception | implementation slice | `codex/v1-10-0-agy-dispatch-verifier` | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, dispatch/verifier fixtures, docs named by Spec B; `scripts/verify-all.sh` read/run only | F3, F4, F5, F6, F8b, F10, F11, F12, F17 | Regular lifecycle review; must state G-scope-1.5 | AGY opt-in dispatch works; timeout/rate/permission/model/verdict guards pass; `family: agy` rejected | No |
| Slice 3: runtime overlay | implementation slice | `codex/v1-10-0-agy-runtime-overlay` | `scripts/generate-overlays.sh`, `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`, overlay fixtures, generated examples if required | F15 | Regular lifecycle review | AGY overlay target generated and labeled `evidence_role: none`; plugin inventory remains non-evidence | No |
| Slice 4: default flip readiness and Gemini legacy fallback | implementation slice | `codex/v1-10-0-agy-default-flip` | Default-resolution code, docs, release notes, readiness proof artifacts, rollback fixtures; `tokens.md` wording only; `scripts/verify-all.sh` read/run only | F1-F17 plus direct AGY probes, with F14 re-executed after the flip | Regular lifecycle review; strict-P3 only if real evidence exists | Healthy AGY is preferred, Gemini remains forced fallback, kill switch passes against post-flip code, release notes are accurate | Yes, only here |

## Fixture And Shared-File Ownership

Each fixture ID has exactly one authoring slice. Other slices may consume the
fixture evidence only after the owner slice has landed it.

| Fixture | Authoring slice | Consumers |
| --- | --- | --- |
| F1 `cli-probe` | Slice 1 | Slices 2 and 4 |
| F2 `cli-health` | Slice 1 | Slices 2 and 4 |
| F3 `agy-dispatch-happy-path` | Slice 2 | Slice 4 |
| F4 `gemini-fallback` | Slice 2 | Slice 4 |
| F5 `agy-timeout-hard-fail` | Slice 2 | Slice 4 |
| F6 `agy-permission-guard` | Slice 2 | Slice 4 |
| F7 `provider-cardinality` | Slice 1 | Slices 2 and 4 |
| F8a `agy-family-gate-schema` | Slice 1 | Slices 2 and 4 |
| F8b `agy-family-gate-verifier` | Slice 2 | Slice 4 |
| F9 `r27-version-signature` | Slice 1 | Slices 2 and 4 |
| F10 `agy-rate-limit` | Slice 2 | Slice 4 |
| F11 `model-restrictions` | Slice 2 | Slice 4; depends on Slice 1 schema fields |
| F12 `verdict-shape` | Slice 2 | Slice 4 |
| F13 `legacy-fixture-policy` | Slice 1 | Slices 2 and 4 |
| F14 `agy-kill-switch` | Slice 1 | Slice 4 re-executes against post-flip default-resolution code |
| F15 `agy-overlay` | Slice 3 | Slice 4 |
| F16 `agy-credential-provenance` | Slice 1 | Slices 2 and 4 |
| F17 `expected-cli-unavailable` | Slice 2 | Slice 4 |

`tokens.md` net-new AGY tokens and the `scripts/verify-all.sh` AGY fixture loop
belong to Slice 1. The loop includes AGY fixture-provenance enforcement for
fixture path, captured runner output SHA-256, timestamp plus session id, and
exact script invocation. Later slices may read and run the loop, add only their
fixture payloads under the established fixture directory, and edit token wording
only where their spec explicitly narrows the allowed change.

## Deferred And Excluded

- Issues #26 and #27 are outside this cap amendment.
- Issue #42's Gemini CLI stdout-shape regression class is included only as F12
  AGY wrapper-captured stdout coverage. Generic path rebinding, round-path
  preflight, verifier-command drift, grouped `review_pending` diagnostics, and
  post-hoc artifact rebinding remain deferred framework receipt-chain hardening
  outside this v1.10.0 migration.
- Gemini CLI removal is out of scope.
- `family: agy` is out of scope.
- API-backed Google dispatch is out of scope.
- AGY plugin installation and inventory are not evidence.
- Downstream implementation slices must not keep editing the proposal body for
  wayfinding; use this tracker, architecture docs, specs, or slice handoffs for
  later clarifications.
