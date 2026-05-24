---
id: v1-10-0-antigravity-cli-migration-meta-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.10.0
source_proposal: docs/v1.10.0-antigravity-cli-migration-proposal.md
source_pr: https://github.com/ohjonathan/llm-dev-framework/pull/39
depends_on:
  - v1.10.0-antigravity-cli-migration-proposal
  - runtime-overlay-architecture
  - meta-orchestrator-role-spec
  - v1.9.2-model-family-restrictions-spec
  - v1.9.4-dispatch-entry-lookup-helper-spec
  - v1.9.6-self-receipting-dogfood-readjudication-spec
---

# v1.10.0 Antigravity CLI Migration Meta-Orchestrator Prompt

Use this prompt to open the meta-cycle that turns the approved
`v1.10.0-antigravity-cli-migration-proposal` into implementation-ready
architecture, specs, and bounded implementation slices.

This is a **Meta Orchestrator** handoff, not a code-implementation prompt. It
owns release-line custody, sequencing, scope lock, and downstream handoff
quality. It must not author the per-phase implementation artifacts itself.

## Required Start State

1. Activate Ontos per `AGENTS.md`:

   ```bash
   ontos activate || python3 -m ontos activate
   ```

2. Start from `main` after PR #39 has landed and the ROADMAP cap amendment has
   been restamped:

   ```bash
   git fetch origin --tags --prune
   git checkout main
   git pull --ff-only
   git rev-parse --short HEAD
   git log --oneline -5
   rg -n "v1.10.0|Antigravity CLI Migration|a6f206b" ROADMAP.md docs/v1.10.0-antigravity-cli-migration-proposal.md framework.md
   ```

3. Create a fresh planning branch:

   ```bash
   git checkout -b codex/v1-10-0-agy-implementation-plan
   ```

4. Inspect local dirt. Do not revert unrelated user, review-agent, scratch, or
   generated files. Stage only files created or intentionally updated by this
   meta-cycle.

## Load First

Read these before writing any architecture or spec artifact:

- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `ROADMAP.md` v1.10.0 block and the preceding release cap section.
- `framework.md` § Release discipline, especially the cap amendment policy.
- `docs/meta-orchestrator-role-spec-v1.0.md` §§ 3, 6.
- `templates/24-meta-orchestrator-kickoff.md` § 10.5.
- `scripts/check-meta-orchestrator-handoff.sh`
- `templates/02-phase-dispatch-handoff.md` dispatch intent/result examples.
- `manifest/deliverable-manifest.schema.yaml`
- `tokens.md` Category 4.
- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `docs/runtime-overlay-architecture.md`
- `docs/specs/v1.9.2-model-family-restrictions-spec.md`
- `docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md`
- `docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md`

Expected context:

- PR #39 is the accepted cap amendment for this named v1.10.0 workstream only.
- Per `framework.md:1107-1116` release discipline, later workstreams must not
  cite PR #39 or this planning PR as blanket permission; each future
  cap-pressure workstream needs its own named amendment.
- Gemini CLI remains the legacy fallback; this work does not remove it.
- AGY is an execution CLI substrate for Gemini-family work, not a new review
  family.
- The implementation must preserve `family: gemini`,
  `execution_provider: gemini`, provider equivalence class `google`, and
  `execution_cli: agy`.
- AGY 1.0.x `--print` timeout behavior is dangerous: timeout text may appear
  in stdout while the process exits 0. The migration must hard-fail that shape.

## Meta-Cycle Charter

This meta-cycle coordinates one named release-line workstream:
`v1.10.0-antigravity-cli-migration`.

PR #39 is the cap amendment for this workstream only. v1.10.x patches, issue
#26, issue #27, v1.11.0 work, future family renames, and Gemini removal cannot
reuse it as precedent; they must open their own named cap-amendment PR if they
approach the release cap.

Invocation trigger:

- T2 release-line stamping: PR #39 amended the default v1 cap for one named
  v1.10.0 workstream.
- T5 architectural-fork escalation: the migration spans CLI substrate,
  schema/template/verifier semantics, dispatch behavior, runtime overlays, and
  release readiness.

Decision procedure:

```text
Q1. Does the planned work touch a release-line decision or architectural fork?
Answer: YES.

Q2. Can one per-deliverable Orchestrator handle the work without crossing into
architecture/spec sequencing for several future implementation deliverables?
Answer: NO.

Q3. Is this prompt bounded to meta-cycle artifacts and downstream handoffs?
Answer: YES.
```

The Meta Orchestrator may write planning, architecture, spec, tracker, and
handoff artifacts for this meta-cycle. It must route code changes, fixture
changes, reviews, D.6 gates, and retrospectives to downstream per-deliverable
Orchestrator sessions.

## Scope-Lock Manifest

The meta-cycle may create or update:

- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.10.0-agy-runtime-overlay-spec.md`
- `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md`
- `docs/trackers/v1-10-0-antigravity-cli-migration.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-*-orchestrator-prompt.md`
- `docs/logs/<date>_v1-10-0-antigravity-cli-migration-meta-orchestration.md`
- `ROADMAP.md` only for planning status rows that do not alter the already
  accepted cap amendment.

The meta-cycle must not edit implementation surfaces directly:

- `scripts/cli-probe.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `manifest/deliverable-manifest.schema.yaml`
- `templates/02-phase-dispatch-handoff.md`
- `tokens.md`
- `examples/`

Those paths belong to downstream implementation slices. If this prompt needs a
code change, it emits a handoff instead.

## Phase 0: Inventory And Sequencing

Create a tracker at `docs/trackers/v1-10-0-antigravity-cli-migration.md` with
one row per downstream artifact and implementation slice.

The tracker must include:

- owner session type: meta-cycle, architecture, spec, or implementation slice;
- branch suggestion;
- allowed path set;
- required fixtures;
- review requirement;
- exit criteria;
- whether the slice is allowed to flip any runtime default.

Record the release-order invariant:

1. Architecture lands first.
2. Specs land next and may refine slice boundaries.
3. Implementation slices land independently behind Gemini-default behavior.
4. The default flip lands last and only after the readiness spec says the
   fixture matrix and direct probes are complete.

## Phase 1: Architecture Document

Create `docs/v1.10.0-antigravity-cli-migration-architecture.md`.

The architecture doc must answer these questions before any implementation
slice starts:

1. **Layer model.** Which concerns live in tokens/probe, dispatch wrapper,
   verifier/receipt semantics, manifest schema, templates, runtime overlays,
   and release readiness?
2. **Provider model.** How does `family: gemini` with `execution_cli: agy`
   mirror the existing `family: gpt` with `execution_cli: codex` substrate
   exception without creating a new strict-P3 family?
3. **Precedence model.** How does Google-family CLI resolution work:
   kill switch forced Gemini -> healthy AGY -> legacy Gemini -> halt
   `no-google-family-cli-available`?
4. **Synchronous execution model.** Why is AGY limited to wrapper-controlled
   `agy --sandbox --print --print-timeout <duration>` and what flags are
   forbidden?
5. **Error model.** Which stdout/stderr strings are dispatch-fatal for AGY even
   when the process exits 0, including timeout and rate-limit shapes?
6. **Schema model.** How do per-execution CLI capability branches choose
   `expected_version_regex`, `writes_files_non_interactively`,
   `fallback_models`, `model_restrictions`, and credential provenance?
7. **Verifier model.** What is the narrow `is_gemini_via_agy_substrate`
   exception, and how does G-scope-1.5 limit future edits?
8. **Overlay model.** Why are Antigravity plugins Output B ergonomics with
   `evidence_role: none`, and how is imported plugin inventory recorded as
   non-evidence provenance?
9. **Default-flip model.** What direct probes and fixtures are required before
   AGY becomes the Google-family default?
10. **Rollback model.** Which token or option forces Gemini CLI even after the
    default flip?

The architecture doc must explicitly preserve these non-goals:

- no `gemini` family rename;
- no Gemini CLI removal;
- no strict-P3 cardinality change;
- no AGY background-task receipts;
- no API-backed Google dispatch substrate;
- no plugin installation or inventory as review evidence.

## Phase 2: Specs To Produce

Produce specs before implementation. Each spec must include concrete paths,
fixture IDs, acceptance criteria, non-goals, and a downstream implementation
handoff pointer.

### Spec A: AGY CLI Capability Schema

Path:

- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`

Purpose:

- Define additive manifest schema changes for
  `cli_capability_matrix.gemini.execution_clis`.
- Define per-execution `expected_version_regex` lookup order.
- Define how R-27 version-signature checks select the regex by
  `execution_cli`.
- Define AGY credential-class provenance without storing secrets.
- Define Template 02 intent/result examples for `gemini` via `agy`.

Minimum fixtures:

- F7 `provider-cardinality`
- F8a `agy-family-gate-schema`
- F9 `r27-version-signature`
- F16 `agy-credential-provenance`

### Spec B: AGY Google Dispatch Substrate

Path:

- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`

Purpose:

- Define token and probe behavior for `<CLI_AGY?>`,
  `<CLI_AGY_DISABLE?>`, and `<CLI_AGY_TIMEOUT?>`.
- Define the Google-family resolution chain.
- Define dispatch wrapper argv construction, forbidden flags, stdout/stderr
  error classification, rate-limit classification, model-restriction handling,
  raw-output capture, and fallback behavior.
- Define the `is_gemini_via_agy_substrate` verifier exception and G-scope-1.5.

Minimum fixtures:

- F1 `cli-probe`
- F2 `cli-health`
- F3 `agy-dispatch-happy-path`
- F4 `gemini-fallback`
- F5 `agy-timeout-hard-fail`
- F6 `agy-permission-guard`
- F8b `agy-family-gate-verifier`
- F10 `agy-rate-limit`
- F11 `model-restrictions`
- F12 `verdict-shape`
- F13 `legacy-fixture-policy`
- F14 `agy-kill-switch`
- F17 `expected-cli-unavailable`

### Spec C: AGY Runtime Overlay Target

Path:

- `docs/specs/v1.10.0-agy-runtime-overlay-spec.md`

Purpose:

- Define the Antigravity plugin package generated by
  `scripts/generate-overlays.sh`.
- Define `plugin.json` shape and target naming.
- Update `docs/runtime-overlay-architecture.md` for Antigravity plugins.
- Preserve the Output B evidence boundary: overlays and plugin imports are
  ergonomics only.
- Define plugin inventory provenance and refusal rules for plugins that attempt
  to override framework dispatch prompts, evidence paths, or receipt metadata.

Minimum fixtures:

- F15 `agy-overlay`

### Spec D: AGY Default-Flip Readiness

Path:

- `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md`

Purpose:

- Define the separate, final implementation slice that changes the Google-family
  default from Gemini CLI to AGY.
- Define minimum AGY version documentation.
- Define direct-run probe artifacts for timeout, 429/rate limit, permission,
  model observability, credential provenance, and output-shape behavior.
- Define the kill-switch regression that proves operators can force Gemini CLI.
- Define rollback and release-note language that demotes Gemini CLI to legacy
  fallback without removing it.

Minimum fixtures:

- F1-F17 all passing under `scripts/verify-all.sh`.
- Direct-run AGY probes recorded as provenance but not counted as lifecycle
  receipt evidence.

## Phase 3: Implementation Slice Plan

Emit one downstream implementation-orchestrator handoff per slice. Each handoff
must pass:

```bash
bash scripts/check-meta-orchestrator-handoff.sh <handoff-path>
```

Recommended slices:

1. **Slice 0: Architecture and specs.**
   - Allowed paths: `docs/v1.10.0-antigravity-cli-migration-architecture.md`,
     `docs/specs/v1.10.0-agy-*.md`, tracker, handoffs, Ontos log.
   - No code paths.
   - Exit: architecture and specs accepted, all downstream slice handoffs lint.

2. **Slice 1: Probe, token, and schema foundation.**
   - Allowed paths: `tokens.md`, `scripts/cli-probe.sh`,
     `manifest/deliverable-manifest.schema.yaml`, `templates/02-phase-dispatch-handoff.md`,
     schema/probe fixtures, `scripts/verify-all.sh` AGY fixture loop,
     README/CHANGELOG/ROADMAP as required by the spec.
   - Required fixtures: F1, F2, F7, F8a, F9, F13, F14, F16.
   - Default flip: forbidden.

3. **Slice 2: Dispatch and verifier substrate exception.**
   - Allowed paths: `scripts/dispatch-family-review.sh`,
     `scripts/verify-family-dispatch.sh`, dispatch/verifier fixtures,
     docs named by Spec B; `scripts/verify-all.sh` read/run only.
   - Required fixtures: F3, F4, F5, F6, F8b, F10, F11, F12, F17.
   - Must retire G-scope-1 only for the named AGY substrate exception and state
     G-scope-1.5 in docs.
   - Default flip: forbidden.

4. **Slice 3: Runtime overlay.**
   - Allowed paths: `scripts/generate-overlays.sh`,
     `scripts/llm-dev`, `docs/runtime-overlay-architecture.md`, overlay
     fixtures, generated-output examples if the spec requires them.
   - Required fixtures: F15.
   - Default flip: forbidden.

5. **Slice 4: Default flip readiness and Gemini legacy fallback language.**
   - Allowed paths: default-resolution code, docs, release notes, readiness
     proof artifacts, fixtures that prove rollback, `tokens.md` wording only,
     and `scripts/verify-all.sh` read/run only.
   - Required fixtures: F1-F17 plus direct-run AGY probe records.
   - Default flip: allowed only in this slice and only if every preceding slice
     has landed on `main`.

If Phase 2 discovers a better split, update the tracker and handoffs. The split
may become narrower, but it may not merge the default flip into earlier slices.

## Deliverable id

deliverable id: `v1-10-0-antigravity-cli-migration`

Use this exact token for the tracker, specs, handoff names, review-board paths,
and final status strings. Individual implementation slices may append a suffix,
for example `v1-10-0-antigravity-cli-migration-dispatch-verifier`, but they
must name the parent deliverable in frontmatter.

## User Goal

The user wants the approved v1.10.0 AGY migration proposal transformed into a
practical implementation program: first an architecture document, then precise
specs, then multiple implementation slices that can land safely without
collapsing AGY support, verifier schema surgery, overlays, and the default flip
into one risky PR.

## Exact Artifact List Through Phase E

The meta-cycle itself creates or updates:

- `docs/v1.10.0-antigravity-cli-migration-architecture.md`
- `docs/specs/v1.10.0-agy-cli-capability-schema-spec.md`
- `docs/specs/v1.10.0-agy-google-dispatch-spec.md`
- `docs/specs/v1.10.0-agy-runtime-overlay-spec.md`
- `docs/specs/v1.10.0-agy-default-flip-readiness-spec.md`
- `docs/trackers/v1-10-0-antigravity-cli-migration.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-architecture-specs-orchestrator-prompt.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-dispatch-verifier-orchestrator-prompt.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-runtime-overlay-orchestrator-prompt.md`
- `docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt.md`
- `docs/logs/<date>_v1-10-0-antigravity-cli-migration-meta-orchestration.md`

Each downstream implementation slice must carry its own Phase 0 through Phase E
artifact set:

- `manifest/<slice-deliverable-id>.yaml`
- `docs/specs/<slice-deliverable-id>-spec.md` if the meta-cycle spec is not
  sufficient for lifecycle execution.
- `docs/trackers/<slice-deliverable-id>.md`
- `review-board/<slice-deliverable-id>-D.2-*.md`
- `review-board/<slice-deliverable-id>-D.3-verdict.md`
- `review-board/<slice-deliverable-id>-D.4-fix-summary.md` only if D.3
  preserves blockers or should-fix findings.
- `review-board/<slice-deliverable-id>-D.5-*-verifier.md`
- `review-board/<slice-deliverable-id>-D.6-orchestrator-gate.md`
- `docs/retros/<slice-deliverable-id>-retro.md`
- Phase E Ontos session log.

## Strict-Provider Path

Use the strict-provider path only if the downstream implementation slice has
three non-author-family dispatches with real verdict-shaped evidence. Required
wrapper invocations and checks:

- `scripts/dispatch-family-review.sh` for external family dispatches.
- `scripts/verify-family-dispatch.sh --require-complete` for strict dispatch
  result verification.
- `scripts/verify-lifecycle.sh --mode strict-p3` for strict lifecycle proof.

If all strict evidence passes and no same-family or provider-collapse caveat
remains, the exact final status string for that downstream slice is:

`strict_p3_review_complete`

Strict-P3 requires three non-author-family CLIs actually dispatched in this
session, with `scripts/verify-family-dispatch.sh --require-complete` exiting
0. A 2-of-3 family dispatch is provider-limited fallback by definition.

The meta-cycle must not claim strict-P3 for implementation code it did not run.

## Provider-Limited Fallback Path

If strict dispatch is unavailable but the work can proceed under the existing
framework-lifecycle recommendation-only pattern, the downstream slice continues
in provider-limited fallback. D.6 and Phase E continuation are mandatory; "CLI
unavailable" is not a stop condition. Label every operator-executed, blocked,
or provider-limited dispatch honestly.

Expected final status for the meta-cycle if architecture, specs, and handoffs
are produced but strict implementation evidence is deferred:

`v1-10-0-antigravity-cli-migration: provider_limited_fallback_complete; architecture/specs/handoffs produced; implementation slices deferred; strict P3 not certified; maintainer release actions deferred`

Expected final status for a downstream implementation slice that passes its
mechanical fixtures but lacks strict-P3 review evidence:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

Do not fabricate AGY transcripts, receipts, CLI health results, version output,
credential class, rate-limit output, or default-flip proof.

## Stop-Only Path

Stop only if one of these conditions occurs:

- A work prerequisite is missing, such as the approved proposal being absent
  from `main`, the ROADMAP cap amendment not being restamped, or a referenced
  source file no longer existing.
- The meta-cycle cannot produce an architecture/spec split without crossing the
  Meta Orchestrator authority boundary.
- A proposed downstream handoff fails the 9-field checklist and cannot be
  repaired within scope.
- The spec design would rename `gemini` to `agy`, remove Gemini CLI support,
  weaken strict-P3 provider cardinality, or count AGY plugins as evidence.
- The default flip would have to happen before F1-F17 and direct-run probes are
  complete.
- `bash scripts/verify-all.sh` or a handoff-specific checker fails on a
  regression introduced by this meta-cycle and cannot be fixed within scope.

CLI unavailable is NOT a stop condition by itself. It routes to
provider-limited fallback, a direct-probe blocker in the default-flip readiness
spec, or an honest "implementation slice deferred" status.

## Validation Commands

Run these exact commands before the meta-cycle final response:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-architecture-specs-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-probe-schema-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-dispatch-verifier-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-runtime-overlay-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-default-flip-orchestrator-prompt.md
bash scripts/check-meta-orchestrator-handoff.sh docs/handoffs/2026-05-23-v1-10-0-antigravity-cli-migration-meta-orchestrator-prompt.md
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-meta-orchestration" --auto
```

If a downstream handoff is intentionally not emitted in this meta-cycle, replace
only that checker invocation with a tracker row that records why the handoff is
deferred. Do not silently omit the check.

## Commit / Tag / Push / Merge / Issue-Closure Policy

All release actions are maintainer-deferred unless the maintainer explicitly
authorizes them in the implementation session. In particular, commit, tag, and
push are maintainer-deferred by default.

| Action | May perform in meta-cycle? | Owner |
| --- | --- | --- |
| git commit | No, unless explicitly authorized | Maintainer-deferred |
| git tag | No | Maintainer-deferred |
| git push | No | Maintainer-deferred |
| GitHub PR / merge | No | Maintainer-deferred |
| GitHub release | No | Maintainer-deferred |
| Issue closure | No | Maintainer-deferred |

Future restamping commits in this workstream must be mechanical-only per the
`framework.md:1117-1120` cap amendment policy: only ROADMAP status/SHA lines and proposal
metadata `TBD` fields may change. Verifier, schema, template, token, script,
fixture, and runtime payload changes are forbidden in restamps.

Issues #26 and #27 are not included in this cap amendment. Do not close or
absorb them into this workstream without a separate release-planning decision.

## Final Response Status Language

If the meta-cycle produces the architecture, specs, tracker, and downstream
handoffs and validation passes, emit this exact status line:

`v1-10-0-antigravity-cli-migration: provider_limited_fallback_complete; architecture/specs/handoffs produced; implementation slices deferred; strict P3 not certified; maintainer release actions deferred`

If a downstream implementation slice later achieves strict-P3, its own final
response may emit:

`<slice-deliverable-id>: strict_p3_review_complete; maintainer release actions deferred`

If the meta-cycle cannot produce the implementation program because a
prerequisite is missing, emit:

`v1-10-0-antigravity-cli-migration: provider_limited_fallback_complete; implementation program blocked by missing prerequisite; strict P3 not certified; maintainer release actions deferred`

Do not paraphrase these status strings.
