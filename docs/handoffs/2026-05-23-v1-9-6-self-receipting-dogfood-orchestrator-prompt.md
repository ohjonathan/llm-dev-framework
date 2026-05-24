---
id: v1-9-6-self-receipting-dogfood-orchestrator-prompt
type: reference
status: draft
date: 2026-05-23
target_release: v1.9.6
source_release: v1.9.5
source_prompt: docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/26
  - https://github.com/ohjonathan/llm-dev-framework/issues/27
---

# v1.9.6 Self-Receipting Dogfood Re-Adjudication Implementation Orchestrator Prompt

Use this prompt to run the next narrow `llm-dev-framework` slice after
the v1.9.5 release. v1.9.5 shipped the framework-slice self-receipting
convention, but its own D.5 verifier was authored by `claude`, the same
family as the orchestrator. The v1.9.5 D.6 gate and retro therefore
queued a cross-family re-adjudication candidate:
`ra-v195-claude-self-d5-verifier`.

This v1.9.6 slice closes that dogfood caveat if a non-Claude verifier
can honestly rerun the v1.9.5 D.5 verification. It also makes the one
closely related verifier-semantics decision v1.9.5 deferred:
provider-equality vs family-equality for the same-family
re-adjudication rule. Keep this slice tight. Do not turn it into the
whole v1.9.6 backlog.

## Required Start State

1. Activate Ontos per `AGENTS.md`:

   ```bash
   ontos activate || python3 -m ontos activate
   ```

2. Start from released `main` after v1.9.5:

   ```bash
   git fetch origin --tags --prune
   git checkout main
   git pull --ff-only
   git rev-parse --short HEAD
   git tag -l v1.9.5
   gh release view v1.9.5 --json tagName,url,publishedAt,name,isDraft,isPrerelease,targetCommitish
   ```

3. Create a fresh branch:

   ```bash
   git checkout -b slice/v1.9.6-self-receipting-dogfood-readjudication
   ```

4. Inspect existing local dirt. Do not revert unrelated user, scratch,
   or worktree files. Stage only files belonging to this slice.

## Load First

Read these before Phase 0:

- `docs/retros/v1-9-5-framework-slice-self-receipting-retro.md`
  sections "Concrete v(N+1) recommendations" and "Deferred
  follow-ups".
- `review-board/v1-9-5-framework-slice-self-receipting-D.5-claude-verifier.md`
- `review-board/v1-9-5-framework-slice-self-receipting-D.6-orchestrator-gate.md`
- `docs/specs/v1.9.5-framework-slice-self-receipting-spec.md`
  sections 4, 5, and 11.
- `manifest/v1.9.5-framework-slice-self-receipting.yaml`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/lifecycle-receipt-inventory.schema.yaml`
- `scripts/verify-lifecycle.sh`
- `scripts/verify-re-adjudication.sh`
- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `scripts/verify-all.sh`
- `examples/v1_9_5-self-receipting-fixtures/`
- `templates/07-final-approval-gate.md`
- `templates/08-retrospective.md`
- `templates/15-verifier.md`
- `CHANGELOG.md`
- `ROADMAP.md`

Also inspect current issue states:

```bash
gh issue view 26 --json number,title,state,url,updatedAt
gh issue view 27 --json number,title,state,url,updatedAt
```

Expected context:

- #26 and #27 remain deferred to v1.10.0 unless the maintainer
  explicitly expands scope. Do not absorb them into v1.9.6.
- v1.9.5 is tagged and released. Do not mutate the v1.9.5 tag or
  release body as part of this implementation.

## Mode And Authority

- Deliverable ID: `v1-9-6-self-receipting-dogfood-readjudication`
- Target release: `v1.9.6`
- Branch: `slice/v1.9.6-self-receipting-dogfood-readjudication`
- Mode: framework lifecycle
- Merge authority: `recommendation_only`
- Certification target: prefer a real cross-family D.5 rerun of the
  v1.9.5 verifier. Strict-P3 for the v1.9.6 slice is allowed only if
  real strict evidence exists.

Never forge receipts, dispatch results, raw transcripts, hashes, review
artifacts, issue comments, release artifacts, or family labels.

## Scope

In scope for v1.9.6:

1. **Cross-family v1.9.5 D.5 rerun.** Produce an honest non-Claude
   verifier artifact for the v1.9.5 D.5 verification, preferably
   Gemini. If Gemini is unavailable, use GPT-via-Codex only if that
   path is genuinely unblocked and can produce verdict-shaped evidence.
   If neither is available, do not fake it; record the blocked state and
   leave `ra-v195-claude-self-d5-verifier` open.
2. **Provider-equality vs family-equality decision.** Phase A must
   decide whether the v1.9.5 orchestrator-artifact re-adjudication rule
   should continue using exact family equality (`fam in d2_d5_families`)
   or widen to provider equality using the existing `same_provider()`
   primitive in `scripts/verify-lifecycle.sh`. If the rule changes,
   add fixtures that fail before and pass after the change.
3. **Spec frontmatter clarification.** Clarify that
   `orchestrator_artifacts[]` frontmatter validation checks
   `deliverable_id` and `phase`; it intentionally does not validate
   `role` or `family` because the orchestrator-artifact role enum is
   different from receipt roles and `author_family` is schema data.
4. **Release docs.** Add a focused v1.9.6 entry to `CHANGELOG.md`,
   update `ROADMAP.md`, and widen `manifest_version` to `"1.9.6"` if a
   v1.9.6 manifest is created.

Out of scope unless Phase A proves the change is truly tiny:

- The `--allow-warn` + v3 + legacy `p3_exception` compatibility
  fixture.
- Template 07 / 08 `supersedes` / `defers_to` section codification.
- Template 07 release-action split table codification.
- Cross-template consistency verifier for D.6 prose vs manifest
  command bodies.
- #26 and #27.
- Deleting old unmerged branches.

## Phase A Questions

Before implementation, write explicit Phase A answers for these:

1. **Rerun target.** Is the v1.9.5 D.5 caveat closed by a standalone
   post-release verifier artifact, by a v1.9.6 lifecycle receipt, or by
   both? Default: standalone post-release verifier artifact plus v1.9.6
   release documentation. Do not retroactively rewrite the v1.9.5 tag.
2. **Dispatch family.** Which non-Claude verifier family is actually
   available: Gemini, GPT-via-Codex, both, or neither? Record the probe
   evidence.
3. **Queue expression.** Can the formal `re_adjudication_queue[]`
   schema express this rerun honestly in the v1.9.6 manifest? Remember
   that `blocked_family_ref` must resolve to
   `harness_blocked_families[]` or `harness_blocked_providers[]`. If no
   honest blocked-family/provider entry exists, do NOT force a schema
   item; record the re-adjudication closure in the spec, D.6 gate, and
   retro instead.
4. **Equality rule.** Should orchestrator-artifact re-adjudication use
   exact family equality or provider equality? If provider equality is
   chosen, update code and fixtures. If family equality is retained,
   document the rationale and add a fixture or assertion proving the
   current behavior is intentional.
5. **Strictness claim.** What exact final status can this slice claim:
   `strict_p3_review_complete`, `provider_limited_fallback_complete`,
   or `review_pending`? The cross-family rerun can close the v1.9.5
   dogfood caveat without certifying strict-P3 for v1.9.6.
6. **Scope split.** Are the `--allow-warn` fixture and template
   codification still deferred? Default: yes.

## 1. Deliverable id

deliverable id: `v1-9-6-self-receipting-dogfood-readjudication`

Use this exact token in the v1.9.6 manifest, tracker, spec, review
artifacts, D.6 gate, and retro. The v1.9.5 rerun artifact may reference
`v1-9-5-framework-slice-self-receipting` as the artifact under
judgment, but the v1.9.6 deliverable id remains the lifecycle owner for
this slice.

## 2. User goal

The user wants v1.9.6 to close the most important v1.9.5 dogfood debt
without widening the release into a backlog dump. Success means a
non-Claude verifier honestly re-runs the v1.9.5 D.5 verification when
possible, the provider-vs-family overlap rule is decided and tested or
documented, the frontmatter contract ambiguity is clarified, and all
claims clearly distinguish "v1.9.5 dogfood caveat closed" from
"strict-P3 certified."

## 3. Exact artifact list through Phase E

Create or update these artifacts:

Phase 0 / A / C artifacts:

- `manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml`
- `docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md`
- `docs/trackers/v1-9-6-self-receipting-dogfood-readjudication.md`
- `scripts/verify-lifecycle.sh` if Phase A chooses provider equality
  or adds assertions around the existing family-equality behavior.
- `examples/v1_9_6-self-receipting-dogfood-fixtures/` if code behavior
  changes or a new regression fixture is needed.
- `manifest/deliverable-manifest.schema.yaml` to add
  `manifest_version: "1.9.6"`.
- `CHANGELOG.md`
- `ROADMAP.md`
- `README.md`, `framework.md`, or `playbook.md` only if the
  provider/family decision changes doctrine or operator guidance.

Post-release v1.9.5 re-adjudication evidence artifacts:

- Preferred:
  `review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`
- Conditional fallback if Gemini is unavailable and GPT-via-Codex is
  honestly usable:
  `review-board/v1-9-5-framework-slice-self-receipting-D.5-gpt-via-codex-verifier-rerun-v1.9.6.md`

Phase D / E v1.9.6 lifecycle artifacts:

- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-peer.md`
- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-alignment.md`
- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.2-codex-adversarial.md`
- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.3-verdict.md`
- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.4-fix-summary.md`
  only if D.3 preserves blockers or should-fix findings.
- Preferred:
  `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.5-gemini-verifier.md`
- Conditional fallback if Gemini is unavailable and GPT-via-Codex is
  honestly usable:
  `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.5-gpt-via-codex-verifier.md`
- `review-board/v1-9-6-self-receipting-dogfood-readjudication-D.6-orchestrator-gate.md`
- `docs/retros/v1-9-6-self-receipting-dogfood-readjudication-retro.md`

Ontos / session artifact:

- `docs/logs/<date>_v1-9-6-self-receipting-dogfood-readjudication.md`
  or the path produced by the local `ontos log` command.

## 4. Strict-provider path

Use the strict-provider path only if three non-author-family CLI
dispatches are genuinely available for the v1.9.6 lifecycle. Required
wrapper invocations and checks:

- `scripts/dispatch-family-review.sh` for external family dispatches.
- `scripts/verify-family-dispatch.sh --require-complete` for strict
  dispatch-result verification.
- `scripts/verify-lifecycle.sh --mode strict-p3` for strict lifecycle
  proof.

If all strict evidence passes and no same-family/self-review caveat
remains, the exact final status string is:

`strict_p3_review_complete`

Do not use the v1.9.5 cross-family rerun alone to claim strict-P3 for
v1.9.6. It closes a specific dogfood caveat; it is not by itself a full
strict-P3 lifecycle for the new slice.

## 5. Provider-limited fallback path

If strict dispatch is unavailable but the work can proceed under the
existing framework-lifecycle recommendation-only pattern, continue in
provider-limited fallback. D.6 and E continuation are mandatory; "CLI
unavailable" is not a stop condition. Label every operator-executed or
blocked dispatch honestly.

Expected final status if the v1.9.5 cross-family rerun succeeds but the
v1.9.6 lifecycle is not strict-P3:

`provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication closed; strict P3 not certified; maintainer release actions deferred`

Expected final status if no non-Claude rerun can be produced:

`provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication still pending; strict P3 not certified; maintainer release actions deferred`

Do not fabricate receipts or rerun artifacts to force the closed string.

## 6. Stop-only path

Stop only if one of these conditions occurs:

- A work prerequisite is missing, such as the v1.9.5 D.5 or D.6 artifact
  being absent.
- The v1.9.5 release tag or release cannot be verified.
- The manifest/schema cannot represent the chosen Phase A design without
  violating schema contracts.
- A required verifier change would weaken strict-P3 or let
  orchestrator artifacts certify strict-P3.
- All non-Claude verifier routes fail before producing verdict-shaped
  evidence AND Phase A requires closure rather than honest deferral.
- `bash scripts/verify-all.sh` fails on a regression related to this
  slice and cannot be fixed within scope.

CLI unavailable is NOT a stop condition by itself. It routes either to
provider-limited fallback or to an honest "re-adjudication still
pending" status.

## Implementation Guardrails

- Preserve strict-P3 semantics.
- Preserve the v1.9.5 invariant that orchestrator artifacts never
  discharge missing receipts and never certify strict-P3.
- Do not modify `scripts/verify-family-dispatch.sh` unless Phase A
  discovers a direct verifier bug in that script and the maintainer
  approves expanding scope.
- Do not use `--skip-dispatch-verification` for new regression cases.
- Do not rewrite the v1.9.5 tag, release, or historical review
  artifacts. Add post-release evidence instead.
- If a `re_adjudication_queue[]` item is added, it must pass
  `scripts/verify-re-adjudication.sh`; do not create a queue item whose
  `blocked_family_ref` has no matching blocked family/provider.
- If provider equality is chosen, prefer reusing the existing
  `same_provider()` helper in `scripts/verify-lifecycle.sh`.
- If family equality is retained, make the rationale explicit in the
  spec and D.6 gate.

## Required Acceptance Evidence

At D.6, report these outcomes:

1. Whether the v1.9.5 D.5 rerun exists, which non-Claude family
   produced it, and whether it approves or raises findings.
2. Whether `ra-v195-claude-self-d5-verifier` is closed, superseded, or
   still pending.
3. Whether provider equality or family equality was chosen for the
   re-adjudication overlap rule, with fixture or doc evidence.
4. Whether the orchestrator-artifact frontmatter contract is now clear
   in the spec.
5. Whether strict-P3 is certified for v1.9.6.
6. Which v1.9.5 deferred items remain queued for later releases.

## 7. Validation commands

Run these exact commands before the final response:

```bash
bash scripts/verify-all.sh
bash scripts/verify-schema.sh --manifest manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml
bash scripts/verify-re-adjudication.sh manifest/v1.9.6-self-receipting-dogfood-readjudication.yaml
bash scripts/verify-frontmatter.sh
bash scripts/verify-version-bump.sh
git diff --check
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-9-6-self-receipting-dogfood-readjudication" --auto
```

If a command is inapplicable because Phase A intentionally avoided the
relevant surface, explain why in D.6 and the retro. Do not silently omit
it.

## 8. Commit / tag / push / merge / issue-closure policy

All release actions are maintainer-deferred unless the maintainer
explicitly authorizes them in the implementation session. In particular,
commit, tag, and push are maintainer-deferred by default.

| Action | May perform in session? | Owner |
| --- | --- | --- |
| git commit | No, unless explicitly authorized | Maintainer-deferred |
| git tag | No | Maintainer-deferred |
| git push | No | Maintainer-deferred |
| GitHub PR / merge | No | Maintainer-deferred |
| GitHub release | No | Maintainer-deferred |
| Issue closure | No | Maintainer-deferred |

Do not close #26 or #27. They remain v1.10.0 candidates unless the
maintainer explicitly changes scope.

## 9. Final response status language

If the v1.9.5 cross-family rerun succeeds and validation passes, emit
this exact status line:

`v1-9-6-self-receipting-dogfood-readjudication: provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication closed; strict P3 not certified; maintainer release actions deferred`

If strict-P3 genuinely passes for the v1.9.6 lifecycle, emit this exact
status line:

`v1-9-6-self-receipting-dogfood-readjudication: strict_p3_review_complete; v1.9.5 dogfood re-adjudication closed; maintainer release actions deferred`

If no non-Claude rerun can be produced honestly, emit this exact status
line:

`v1-9-6-self-receipting-dogfood-readjudication: provider_limited_fallback_complete; v1.9.5 dogfood re-adjudication still pending; strict P3 not certified; maintainer release actions deferred`

Do not paraphrase these status strings.
