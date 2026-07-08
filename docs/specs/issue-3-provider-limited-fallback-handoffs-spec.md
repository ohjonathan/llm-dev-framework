---
id: issue-3-provider-limited-fallback-handoffs-spec
deliverable_id: issue-3-provider-limited-fallback-handoffs
phase: A
role: spec-author
family: claude-opus
version: 1.0
status: completed
---

# Spec v1.0 — issue-3-provider-limited-fallback-handoffs

> **⚠️ Lifecycle mode:** This deliverable runs under
> `consolidation_mode: provider_limited_fallback` with the user-authorized
> `provider-limited-review-exception (warning-only)` recorded in the
> Phase E retro. Strict P3 is NOT certified; review-board artifacts in
> Phases B.1 / B.3 / D.2 / D.3 / D.5 are authored in-session and
> labeled `provider_limited_fallback: true`. D.4 fix-author and D.6
> final-approval remain non-fallback honest work.

## 1. Overview

v1.5.0 closed the industrialized-adopter-onboarding deliverable end-to-end, but the Meta Orchestrator failed to write a complete one-shot implementation-orchestrator handoff prompt: the prompt warned not to fabricate strict-P3 evidence yet did not specify a continuation path when strict cross-family CLI dispatch was unavailable. Claude Code interpreted "missing viable strict dispatch" as a lifecycle stop condition and halted before D.6 and Phase E. The user had to hand-patch a second prompt authorizing fallback continuation.

This is a framework-level prompt-design and contract failure, not an installer bug. The framework currently teaches honesty around missing external-family CLIs but does not teach the corresponding fallback continuation path. <!-- watch-item-anchor: fallback-not-strict -->

Issue #3 (`ohjonathan/llm-dev-framework#3`) closes that gap by making provider-limited fallback handoffs first-class:

- **Template doctrine.** Review templates 03 / 04 / 05 / 06 / 15 ship sanctioned fallback frontmatter fields + a canonical top-banner snippet so fallback authors stop improvising labels.
- **Release-action split.** Template 07 + the playbook D.6 section add an explicit session-action vs maintainer-deferred release-action table (commit / tag / push / GitHub release / issue closure).
- **Provider-limited exception doctrine.** `framework.md § P3` clarifies that strict mode still rejects same-provider adversarial as strict P3, and that warning-only fallback mode is valid only with explicit labeling.
- **Implementation-orchestrator handoff checklist.** Template 24 + `playbook.md § Meta-orchestrator role` get a required 10-field handoff checklist (deliverable id, user goal, exact artifact list through Phase E, strict-provider path, provider-limited fallback path, stop-only path, validation commands, commit/tag/push/merge/issue-closure policy, final response status language, lifecycle ownership and role split).
- **Regression coverage.** New bad/good fixture pair under `examples/meta-orchestrator-handoff/` + `scripts/check-meta-orchestrator-handoff.sh` mechanically enforces the checklist; wired into `scripts/verify-all.sh`.
- **Public inventory.** CHANGELOG / README / PROVENANCE updated for the new script + fixture surface. No release date, no git tag, no schema enum widening.

Strict-P3 behavior must remain unchanged for non-fallback runs. <!-- watch-item-anchor: fallback-not-strict -->

## 2. Scope

Source of truth: GitHub issue #3 body, scope items 1–8 (verbatim below).

| # | Surface | Files |
|---|---------|-------|
| 1 | Fallback frontmatter + banner in three review templates | `templates/03-review-board-peer.md`, `templates/04-review-board-alignment.md`, `templates/05-review-board-adversarial.md` |
| 2 | Provider-limited consolidation mode | `templates/06-meta-consolidator.md` |
| 3 | Verifier fallback semantics | `templates/15-verifier.md` |
| 4 | D.6 maintainer-action vs session-action split | `templates/07-final-approval-gate.md`, `playbook.md` (§ D.6) |
| 5 | framework.md § P3 / provider-limited exception doctrine | `framework.md` |
| 6 | Meta Orchestrator one-shot handoff checklist | `templates/24-meta-orchestrator-kickoff.md`, `playbook.md` (§ Meta-orchestrator role) |
| 7 | Regression fixture + checker script | `examples/meta-orchestrator-handoff/{good-full-checklist.md,bad-no-fallback-continuation.md,README.md}`, `scripts/check-meta-orchestrator-handoff.sh`, `scripts/verify-all.sh` |
| 8 | Public docs + inventory | `CHANGELOG.md`, `README.md`, `PROVENANCE.md` |

Forbidden paths (cf. `manifest/issue-3-provider-limited-fallback-handoffs.yaml`): `src/`, `core/`, `lib/`, `app/`, `docs/logs/`. The deliverable is doctrine/template/script work only; no host-product source code touched.

## 3. Dependencies

- `framework.md § P3` — existing provider-limited review exception (v1.4.3 transition rule, lines ~321–340). This spec adds bullets to the existing block; it does NOT delete or weaken any existing rule.
- `framework.md § P9` — strict-P3 lifecycle receipt row (v1.6+, issue #5). Unchanged.
- `framework.md § P18` — lifecycle-backing integrity (v1.4.1+). Unchanged.
- `templates/06-meta-consolidator.md § Consolidation mode` — adds `provider_limited_fallback` as a new artifact-side mode value; existing `external` / `fast-path` / `author-direct-with-external-lens` values stay valid.
- `templates/07-final-approval-gate.md` — adds a new mandatory section for the session-vs-maintainer-deferred release-action table.
- `templates/24-meta-orchestrator-kickoff.md § 10 Halt catalog` — adds a new § 10.5 Implementation-orchestrator handoff checklist between Halt catalog and Final report schema.
- `playbook.md § Meta-orchestrator role` (~lines 583–750) — adds O7 standard output (implementation-orchestrator handoff prompt) to the O1..O6 catalog.
- `playbook.md § D.6 Final-approval gate` (~lines 1283–1339) — adds release-action split cross-reference to Template 07.
- `scripts/verify-all.sh` — extends fixture loop to run the new checker against the bad/good handoff pair.
- `examples/provider-limited-exception-fixture.py` — existing fixture (v1.4.3) for retro-frontmatter exception block; this deliverable does NOT modify it.

## 4. Technical Design

### 4.1 Canonical fallback frontmatter fields

Four optional frontmatter keys, added to templates 03 / 04 / 05 / 06 / 15:

```yaml
provider_limited_fallback: true            # absent or false on strict-P3 artifacts
strict_p3_gap: "<one-line reason>"          # why strict P3 is not certified for this artifact
canonical_p3_evidence: false                # MUST be false on fallback artifacts; absent on strict
fallback_authorization_ref: "<citation>"    # log path / session id / user-prompt timestamp
```

Field semantics:
- `provider_limited_fallback: true` is the discriminator. Verifiers and consolidators treat any artifact carrying this flag as warning-only, non-canonical evidence.
- `strict_p3_gap` is plain prose; consumers grep for non-empty.
- `canonical_p3_evidence: false` is the explicit denial of strict-P3 weight. Strict artifacts omit this field entirely (absence is the strict default; setting it to `true` is a violation that mechanical verifiers reject).
- `fallback_authorization_ref` cites a user-visible authorization (e.g., a log path, session id, or the implementation-orchestrator handoff prompt itself).

### 4.2 Canonical banner snippet

Inserted at the very top of the artifact body, before § 1:

```markdown
> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `<fallback_authorization_ref>`.
> Strict-P3 gap: `<strict_p3_gap>`.
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.
```

The banner is mandatory on every fallback artifact. Strict artifacts ship without it; absence is the strict default.

### 4.3 Same-provider adversarial preservation

The existing Template 05 same-provider strict-P3 halt (around line 271 of the template) is preserved unchanged. Fallback explicitly does NOT relax this:

- Strict mode (manifest_version ≥ 1.2.0, no exception): same-provider adversarial halts with `status: halted`; orchestrator MUST reassign to a cross-provider family or declare the `cross_provider_adversarial_passes[]` advisory-only path.
- Fallback mode (`provider_limited_fallback: true`): same-provider adversarial may proceed as warning-only, non-canonical evidence with banner + `canonical_p3_evidence: false`. It does NOT count as strict-P3 adversarial proof.

### 4.4 Template 06 consolidation mode

Template 06 already supports artifact-side `consolidation_mode` values: `external`, `fast-path`, `author-direct-with-external-lens`. This spec adds a fourth value:

- `consolidation_mode: provider_limited_fallback` — the verdict was consolidated in-session under warning-only fallback. The verdict tokens `Approve | Needs Fixes | Re-scope` are unchanged. The verdict MUST include a `strict_p3_certified: false` line below the verdict token.

### 4.5 Template 15 evidence-mode semantics

Template 15 (verifier) keeps its existing four-class `evidence_mode` model (`direct-run`, `orchestrator-preflight`, `static-inspection`, `not-run`). The new fallback rules layered on top:

- A verifier artifact authored under `provider_limited_fallback: true` MAY claim `direct-run` for checks it actually ran in-session (e.g., `bash scripts/verify-all.sh`, fixture invocations, frontmatter checks).
- The fallback authorization MUST NOT upgrade `static-inspection` evidence into gating evidence. Provider/family independence claims remain fallback-only; per-check evidence quality is independent.

### 4.6 Template 07 release-action split

Template 07 adds a mandatory section before the existing "Halt conditions": **Session-action vs maintainer-deferred release-action table.**

Required rows: `Commit`, `Tag`, `Push`, `GitHub release`, `Issue closure`.

Required columns: `Action`, `Performed in session?`, `Deferred to maintainer?`, `Evidence reference`.

Required prose: "D.6 PASSED means the lifecycle/session gate passed. It does NOT mean release operations happened. The session author and orchestrator are forbidden from committing, tagging, pushing, opening/merging PRs, creating GitHub releases, or closing issues unless the user has explicitly authorized those actions for this deliverable."

Playbook D.6 section gets a one-paragraph cross-reference.

### 4.7 framework.md § P3 provider-limited exception bullets

The existing `Provider-limited review exception (v1.4.3 transition rule)` block gets four new bullets:

1. Strict mode rejects same-provider adversarial as strict-P3 evidence (no change).
2. Provider-limited fallback mode may proceed only with explicit warning-only labeling (banner + `provider_limited_fallback: true` + `canonical_p3_evidence: false` + `strict_p3_gap` + `fallback_authorization_ref`).
3. Valid fallback claim: implementation and mechanical/session checks completed under warning-only fallback.
4. Invalid fallback claim: strict-P3 certification, external-family review certification, provider diversity, or full framework certification.

### 4.8 Template 24 § 10.5 — Implementation-orchestrator handoff checklist

New normative section in Template 24, inserted after § 10 Halt catalog and before § 11 Final report schema. Spell-out:

> **§ 10.5 Implementation-orchestrator handoff checklist (mandatory when emitting a one-shot implementation-orchestrator prompt).**
>
> When this Meta Orchestrator kickoff emits a one-shot implementation-orchestrator handoff prompt (a Template 02-style prompt the user can paste into a fresh implementation session), the prompt MUST include the following 10 fields. Missing or implicit fields are framework violations.
>
> 1. **Deliverable id.** Exact `deliverable_id` token.
> 2. **User goal.** One-paragraph plain-English statement of what success looks like for the user.
> 3. **Exact artifact list through Phase E.** Every required artifact path from Phase 0 manifest/tracker through Phase E retro and Ontos session log.
> 4. **Strict-provider path.** What happens when ≥3 non-author family CLIs are dispatchable. Final status string: `strict_p3_review_complete`.
> 5. **Provider-limited fallback path.** What happens when strict dispatch is unavailable but the user authorized `provider-limited-review-exception`. Final status string: `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`. The implementation orchestrator MUST continue through D.6 and E under this path.
> 6. **Stop-only path.** Conditions under which the implementation orchestrator is allowed to stop (a work prerequisite is missing — NOT "CLI unavailable").
> 7. **Validation commands.** Exact bash commands the implementation orchestrator must run (e.g. `bash scripts/verify-all.sh`, `git diff --check`, deliverable-specific fixtures).
> 8. **Commit / tag / push / merge / issue-closure policy.** Session-author vs maintainer-deferred per Template 07's release-action table.
> 9. **Final response status language.** The exact string the implementation orchestrator must emit at session end, depending on which path it took.
> 10. **Lifecycle ownership and role split.** State that the implementation orchestrator owns the slice lifecycle end-to-end by default; Meta Orchestrator remains control-plane unless the slice explicitly delegates an execution role; separate lifecycle dispatcher/operator, implementation author/fix-author, and external review/verifier/final-approval seats; and prohibit counting the implementation orchestrator's own family as a review/verifier seat.
>
> **D.6 and E continuation is not optional under provider-limited fallback.** "Do not fabricate evidence" is a labeling rule, not a stop condition.

`playbook.md § Meta-orchestrator role` gets a paired entry in the O1..O6 standard-output catalog: **O7. One-shot implementation-orchestrator handoff prompt** with the same 10-field requirement.

### 4.9 Regression fixture + checker script

`scripts/check-meta-orchestrator-handoff.sh`:

- Usage: `bash scripts/check-meta-orchestrator-handoff.sh <prompt-file>`.
- Mechanically checks the 10 required fields with case-insensitive multi-pattern matching. Each field's canonical signature(s) are documented in the script header; Field 10 is section-scoped to reject token scatter and inverted own-family guard wording.
- Exits 0 on PASS (all 10 fields detected), 1 on FAIL (at least one missing), 64 on usage error.

Fixtures under `examples/meta-orchestrator-handoff/`:

- `good-full-checklist.md` — a complete one-shot handoff prompt that defines all 10 fields. MUST pass.
- `bad-no-fallback-continuation.md` — a prompt that warns "do not fabricate evidence" but omits the provider-limited fallback path, D.6/E continuation policy, and final-status language. MUST fail.
- `README.md` — short pointer to Template 24 § 10.5 and the checker.

`scripts/verify-all.sh` extension: a fixture-loop block that runs the checker against both fixtures with expected exit codes (`good → 0`, `bad → 1`).

## 5. Open Questions

| # | Question | Recommendation |
|---|----------|----------------|
| 1 | Should the new `consolidation_mode: provider_limited_fallback` value also widen the manifest-level `consolidation_mode` enum in `manifest/deliverable-manifest.schema.yaml`? | **No** for this deliverable. The manifest-level field is the deliverable's *declared default*; the artifact-side mode is the actual consolidator's runtime mode. They are separate concerns. Widening the manifest enum requires a manifest_version bump and is out of scope. |
| 2 | Should `scripts/check-meta-orchestrator-handoff.sh` lint OTHER existing prompts in the repo (e.g., `docs/handoffs/*`)? | **No.** Scope is the fixture pair only. Adopters wire the checker into their own CI per their preferences. |
| 3 | Should the new fields be added to `verify-frontmatter.sh`'s allowlist? | **No** — verify-frontmatter only checks tokens declared in `required_tokens` / `optional_tokens` against body references. Optional frontmatter fields pass through harmlessly. |

## 6. Test Strategy

### 6.1 Bundle conformance

`bash scripts/verify-all.sh` MUST exit 0. The verify-all entry for the new checker fixture loop is the discriminating addition.

### 6.2 Checker fixture loop

| Test | Command | Expected |
|------|---------|----------|
| Good fixture passes | `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/good-full-checklist.md` | exit 0 |
| Bad fixture fails | `bash scripts/check-meta-orchestrator-handoff.sh examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` | exit 1 |
| Missing arg | `bash scripts/check-meta-orchestrator-handoff.sh` | exit 64 |
| Missing file | `bash scripts/check-meta-orchestrator-handoff.sh /nonexistent/path.md` | exit 1 or 64 |

### 6.3 Strict-P3 regression (no weakening)

| Test | Command | Expected |
|------|---------|----------|
| Strict-happy still passes | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml --mode strict-p3 --skip-dispatch-verification` | exit 0 |
| Fallback masquerading as strict still rejected | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-fallback-as-strict.yaml --mode strict-p3 --skip-dispatch-verification` | exit 1 |
| Existing fallback-warning-only fixture still passes | `LLM_DEV_TEST_FIXTURE=1 bash scripts/verify-lifecycle.sh examples/lifecycle-receipt-fixtures/manifest-fallback-warning-only.yaml --mode strict-p3 --skip-dispatch-verification --allow-warn` | exit 0 |
| Existing provider-limited-exception-fixture.py still passes | `python3 examples/provider-limited-exception-fixture.py` | exit 0 |

### 6.4 Frontmatter additivity

`bash scripts/verify-frontmatter.sh` MUST exit 0 against the updated templates. The new optional frontmatter fields are template-side comments + scaffolding; they are not introduced as `<TOKEN>` substitutions, so verify-frontmatter's token-allowlist check is unaffected.

## 7. Migration / Compatibility

- **Existing strict-P3 artifacts:** unchanged. Omitting the new fallback frontmatter fields and the banner is the strict default.
- **Existing fallback artifacts** (the v1.5.0 industrialized-adopter-onboarding lifecycle): authored before this template doctrine landed. They use ad-hoc labeling that is functionally equivalent to the new canonical fields; they remain valid as historical record and are NOT retroactively rewritten.
- **Manifest schema:** unchanged. `manifest_version: "1.5.0"` continues to validate without modification.
- **`verify-lifecycle-claim.sh --allow-warn`:** unchanged. The existing `p3_exception` block in retro frontmatter continues to be the canonical mechanism for warning-only authorization.
- **Templates 03 / 04 / 05 / 06 / 15 / 07 / 24:** version footers are inline; no template-suite version bump is required by this deliverable. Adopters that pin template versions are unaffected unless they opt into the new fields.

## 8. Risk Assessment

Author risk rating: **low-medium.**

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| New fallback frontmatter accidentally weakens strict-P3 enforcement | low | high | Regression check in § 6.3 — fallback-as-strict fixture must still exit non-zero. <!-- watch-item-anchor: fallback-not-strict --> |
| Bad/good fixture pair drifts from checker semantics | medium | medium | Both fixtures + checker land in the same Phase C commit; verify-all.sh wiring fails the suite if either fixture's expected exit code changes. |
| Template 24 § 10.5 prose drifts from the playbook O7 entry | low | low | Both edits land in the same Phase C commit; D.2 alignment lens audits cross-reference. |
| Strict-P3 reviewers / verifiers reject a fallback artifact (correct behavior) is mistaken for a regression | low | low | `provider_limited_fallback: true` IS the discriminator; this is the intended behavior. The retro documents the warning-only outcome. |
| Schema enum widening regret (Open Q1) | low | low | Decision documented in § 5. Easy to revisit in a future v1.5.x patch if adopters need manifest-level fallback declaration. |

## 9. Exclusion List

- **Manifest schema widening.** `manifest/deliverable-manifest.schema.yaml`'s `consolidation_mode` enum is NOT widened. See § 5 Q1.
- **Strict-P3 dispatch wrappers.** This deliverable does not modify `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, or `scripts/verify-lifecycle.sh`. Strict-P3 behavior is preserved by leaving the dispatch surface untouched.
- **CI integration.** Wiring the new checker into adopters' CI pipelines is adopter-specific; the framework only ships the script + fixture + verify-all entry.
- **Auto-rewriting historical fallback artifacts.** Phase 1.5.0 review-board artifacts are NOT retroactively relabeled.
- **Issue #3 closure.** This session does not close the GitHub issue. Maintainer-deferred.
- **Git tag / release.** No new release date or tag. CHANGELOG entry is `Unreleased`.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
                                ┌──────────────────────────────┐
                                │  Meta Orchestrator (T24)     │
                                │  emits one-shot handoff      │
                                └─────────────┬────────────────┘
                                              │
                                              ▼
            ┌─────────────────────────────────────────────────────────┐
            │  Implementation-orchestrator handoff prompt (10 fields) │
            │  - deliverable id        - validation commands          │
            │  - user goal             - commit/tag/push policy       │
            │  - artifact list -> E    - final-status language        │
            │  - strict path           - stop-only path               │
            │  - fallback path                                        │
            └─────────────┬───────────────────────────────────────────┘
                          │ checked at adopter side
                          ▼
           ┌──────────────────────────────────────────────┐
           │  scripts/check-meta-orchestrator-handoff.sh  │
           └──────────────┬───────────────────────────────┘
                          │
            ┌─────────────┴────────────────┐
            ▼                              ▼
  examples/.../good-full-checklist.md   examples/.../bad-no-fallback-continuation.md
  (PASS, exit 0)                        (FAIL, exit 1)

  ─── Phase B/D review-board labeling ─────────────────────────────────
  Templates 03 / 04 / 05 / 06 / 15 ship:
    - optional fallback frontmatter (provider_limited_fallback,
      strict_p3_gap, canonical_p3_evidence, fallback_authorization_ref)
    - canonical top banner snippet
    - same-provider adversarial halt preserved for strict mode

  ─── Phase D.6 release-action split ──────────────────────────────────
  Template 07 + playbook §D.6 ship a session-action vs
  maintainer-deferred release-action table.
```

### 10.2 State Machine or Sequence Diagram

```text
   Implementation orchestrator opens session
              │
              ▼
   Read one-shot handoff prompt
              │
   ┌──────────┼──────────┬──────────────┐
   ▼          ▼          ▼              ▼
 (strict)  (fallback)  (stop-only)   (missing field)
   │          │          │              │
   │          │          │              ▼
   │          │          │       HALT — handoff is malformed
   │          │          │       (check-meta-orchestrator-handoff.sh
   │          │          │        would have caught this)
   │          │          │
   │          │          ▼
   │          │      work prereq missing
   │          │      → halt + surface to user
   │          ▼
   │   fallback path:
   │   - banner + frontmatter on B.1/B.3/D.2/D.3/D.5 artifacts
   │   - D.4 + D.6 are non-fallback honest work
   │   - retro records p3_exception (warning-only)
   │   - final status: provider_limited_fallback_complete;
   │                   strict P3 not certified;
   │                   maintainer release actions deferred
   ▼
 strict path:
 - dispatch via scripts/dispatch-family-review.sh
 - verify with verify-family-dispatch.sh --require-complete
 - verify lifecycle via verify-lifecycle.sh --mode strict-p3
 - final status: strict_p3_review_complete
```

## 11. Contract enumeration checklist (v1.2+)

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.1 Fallback frontmatter fields | `provider_limited_fallback` | new YAML scaffolding block added to templates 03 / 04 / 05 / 06 / 15 output sections | schema-field |
| §4.1 Fallback frontmatter fields | `strict_p3_gap` | same as above | schema-field |
| §4.1 Fallback frontmatter fields | `canonical_p3_evidence` | same as above | schema-field |
| §4.1 Fallback frontmatter fields | `fallback_authorization_ref` | same as above | schema-field |
| §4.2 Banner snippet | "Provider-limited fallback artifact" header line | new "Provider-limited fallback labeling" block added to templates 03 / 04 / 05 / 06 / 15 | schema-field |
| §4.3 Same-provider adversarial preservation | strict-mode halt | `templates/05-review-board-adversarial.md § Halt conditions § Same-provider adversarial dispatch under a v1.2+ manifest` (existing; unchanged) | function |
| §4.4 Template 06 consolidation mode | `provider_limited_fallback` | new value added to `templates/06-meta-consolidator.md § consolidation_mode` doctrine + output frontmatter scaffolding | schema-field |
| §4.4 Template 06 consolidation mode | `strict_p3_certified: false` discriminator line | new clause in template 06 verdict-section doctrine | schema-field |
| §4.5 Template 15 evidence-mode | `direct-run` permitted under fallback | new clause in `templates/15-verifier.md § Output scaffolding` doctrine | schema-field |
| §4.5 Template 15 evidence-mode | `static-inspection` not upgraded to gating evidence | same as above | schema-field |
| §4.6 Template 07 release-action split | `Commit` row | new section in `templates/07-final-approval-gate.md` before § Halt conditions | schema-field |
| §4.6 Template 07 release-action split | `Tag` row | same as above | schema-field |
| §4.6 Template 07 release-action split | `Push` row | same as above | schema-field |
| §4.6 Template 07 release-action split | `GitHub release` row | same as above | schema-field |
| §4.6 Template 07 release-action split | `Issue closure` row | same as above | schema-field |
| §4.6 Template 07 release-action split | playbook cross-reference | new paragraph in `playbook.md § D.6 Final-approval gate` | function |
| §4.7 framework.md § P3 provider-limited bullets | "Strict mode rejects same-provider adversarial" | new bullet in `framework.md § P3 Provider-limited review exception` block | function |
| §4.7 framework.md § P3 provider-limited bullets | "Warning-only labeling required" | same as above | function |
| §4.7 framework.md § P3 provider-limited bullets | "Valid fallback claim" | same as above | function |
| §4.7 framework.md § P3 provider-limited bullets | "Invalid fallback claim" | same as above | function |
| §4.8 Template 24 § 10.5 handoff checklist | `Deliverable id` field | new § 10.5 section in `templates/24-meta-orchestrator-kickoff.md` | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `User goal` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Exact artifact list through Phase E` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Strict-provider path` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Provider-limited fallback path` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Stop-only path` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Validation commands` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Commit / tag / push / merge / issue-closure policy` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | `Final response status language` field | same as above | schema-field |
| §4.8 Template 24 § 10.5 handoff checklist | playbook O7 entry | new bullet in `playbook.md § Meta-orchestrator role § Standard outputs` | function |
| §4.9 Regression fixture + checker | `scripts/check-meta-orchestrator-handoff.sh` | new file | function |
| §4.9 Regression fixture + checker | `examples/meta-orchestrator-handoff/good-full-checklist.md` | new file | test |
| §4.9 Regression fixture + checker | `examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md` | new file | test |
| §4.9 Regression fixture + checker | `examples/meta-orchestrator-handoff/README.md` | new file (pointer to T24 § 10.5) | function |
| §4.9 Regression fixture + checker | verify-all.sh fixture-loop entry | new block in `scripts/verify-all.sh` | function |
| §6.3 Strict-P3 regression | strict-happy fixture | existing `examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml` (not modified) | test |
| §6.3 Strict-P3 regression | fallback-as-strict fixture | existing `examples/lifecycle-receipt-fixtures/manifest-fallback-as-strict.yaml` (not modified) | test |
| §6.3 Strict-P3 regression | provider-limited-exception-fixture | existing `examples/provider-limited-exception-fixture.py` (not modified) | test |
| §6.4 Public docs | CHANGELOG Unreleased entry | new section in `CHANGELOG.md` above v1.5.0 | function |
| §6.4 Public docs | README script + fixture entries | new rows in `README.md § Public scripts / fixtures` | function |
| §6.4 Public docs | PROVENANCE examples inventory | updated line in `PROVENANCE.md § Normative files` | function |

## 12. Helper-divergence disclosure (v1.3+)

This spec does NOT import or wrap an existing helper family beyond reusing existing template scaffolding (which is the documented extension pattern, not a divergence). No § 12 row required.
