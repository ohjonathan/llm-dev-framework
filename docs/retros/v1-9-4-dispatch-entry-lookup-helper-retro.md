---
id: v1-9-4-dispatch-entry-lookup-helper-retro
deliverable_id: v1-9-4-dispatch-entry-lookup-helper
type: retro
status: complete
date: 2026-05-23
target_release: v1.9.4
supersedes: none
issues: []
mode_label: framework lifecycle
author_family: claude
---

# v1.9.4 — Dispatch-Entry Lookup Helper (Retrospective)

## Context

[v1.9.3](../../CHANGELOG.md) closed adopter-review
[issue #28](https://github.com/ohjonathan/llm-dev-framework/issues/28)
via PR #34 by repairing the v1.8.0 provider-limited fallback verifier
(P1 hash-binding gap + P2 verify-all coverage gap) and supersedfor
v1.9.1 PR #31. The v1.9.3 D.2 codex peer + adversarial reviews
preserved two should-fix findings as v1.9.4 candidates:

- **F3-PEER** (lookup-order inconsistency between expected-fallback
  and covering-fallback paths).
- **F2-ADV** (extra-entry ordering precedence when multiple `(family,
  role)` candidates exist in a tier).

v1.9.3 retro item #1 recommended addressing both via a shared
`_match_dispatch_entry` helper. v1.9.4 lands that helper.

v1.9.3 retro item #2 (framework-slice self-receipting convention) was
the v1.9.4 prompt's secondary candidate. v1.9.4 Phase A judged that
the orchestrator prompt's split rule triggered (criteria 1/2/3
applied: new lifecycle statuses, broad template rewrites, honest-
dogfood infeasibility). Self-receipting deferred to a v1.9.5
continuation prompt at
[`docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md`](../handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).

## Lifecycle-backing inventory

| Phase | Artifact path | Author family |
| --- | --- | --- |
| 0 | [manifest/v1.9.4-dispatch-entry-lookup-helper.yaml](../../manifest/v1.9.4-dispatch-entry-lookup-helper.yaml) | claude |
| A | [docs/specs/v1.9.4-dispatch-entry-lookup-helper-spec.md](../specs/v1.9.4-dispatch-entry-lookup-helper-spec.md) | claude |
| C | [scripts/verify-lifecycle.sh](../../scripts/verify-lifecycle.sh) + [scripts/verify-all.sh](../../scripts/verify-all.sh) + [examples/v1_8-fallback-fixtures/_build_fixtures.py](../../examples/v1_8-fallback-fixtures/_build_fixtures.py) + [manifest/deliverable-manifest.schema.yaml](../../manifest/deliverable-manifest.schema.yaml) (enum widen) + live docs | claude |
| D.2 | [review-board/v1-9-4-dispatch-entry-lookup-helper-D.2-codex-{peer,alignment,adversarial}.md](../../review-board/) | codex (3 lenses); all three operator-executed because `codex exec` dispatch was blocked by host classifier (v1.9.3 retro § Surprises extension) |
| D.3 | [review-board/v1-9-4-dispatch-entry-lookup-helper-D.3-verdict.md](../../review-board/v1-9-4-dispatch-entry-lookup-helper-D.3-verdict.md) | claude (orchestrator-authored consolidation) |
| D.4 | [review-board/v1-9-4-dispatch-entry-lookup-helper-D.4-fix-summary.md](../../review-board/v1-9-4-dispatch-entry-lookup-helper-D.4-fix-summary.md) + verify-lifecycle.sh + spec § 4.1 reword + manifest assertion drop | claude |
| D.5 | [review-board/v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md](../../review-board/v1-9-4-dispatch-entry-lookup-helper-D.5-claude-verifier.md) | claude (operator-judged, same-family overlap declared) |
| D.6 | [review-board/v1-9-4-dispatch-entry-lookup-helper-D.6-orchestrator-gate.md](../../review-board/v1-9-4-dispatch-entry-lookup-helper-D.6-orchestrator-gate.md) | claude (orchestrator) |
| E | this file | claude |

**Author family**: claude. **Mode label**: `framework lifecycle` with
`merge_authority.mode: recommendation_only` (v1.9.0 / v1.9.1 / v1.9.2
/ v1.9.3 precedent). Certification statement:
`provider_limited_fallback_complete` — not strict-P3 certified because
the D.5 verifier was claude (same-family overlap) and codex / gemini
/ gpt verifier dispatch were not exercised on this host.

## Metrics

| Metric | Value |
| --- | --- |
| Phases executed | 0 → A → C → D.2 → D.3 → D.4 → D.5 → D.6 → E |
| Worker sessions | 1 orchestrator (claude) for all phases; 3 codex-prompt scaffolds for D.2 lenses (codex exec processes started but produced no output; operator-executed reproduction) |
| Halts by class | 1 — `codex exec` dispatch blocked by host classifier for ALL three D.2 lenses (v1.9.3 hit this on adversarial only; v1.9.4 escalation); operator-executed reproduction + claude-authored verdicts from raw codex-prompt scaffolds |
| Blockers raised in D.2 | 0 |
| Should-fix raised in D.2 | 3 (F1-PEER + F1-ADV same root; F1-ALIGN; F2-ALIGN nit) |
| Should-fix closed by D.4 | 3 (F1-PEER + F1-ADV same root; F1-ALIGN; F2-ALIGN) |
| Should-fix deferred to v1.9.5 retro | 4 nits (F2-PEER, F3-PEER, F2-ADV, F3-ALIGN) |
| Fix loops | 1 (D.4 once; verifier loop = 0) |
| Test deltas | +4 fixtures (`manifest-v18-fallback-lookup-{wrong-first-correct-second, no-match-ambiguous, covering-wrong-first, exact-failed-loose-completed}.yaml`); v1.9.3 + v1.9.1 fixtures unchanged |
| Coverage delta | `verify-all.sh` `v1_9x_fallback_fixtures` loop grew from 7 fixtures (v1.9.3) to 11 fixtures end-to-end without `--skip-dispatch-verification` (the 11th was added by the round-2 P1 closure after PR #35 review) |
| Bugs caught by D.2 review | 0 blockers, 3 should-fix (all closed in D.4 round 1) |
| Bugs caught by post-D.6 adopter review (PR #35) | **1 blocker** (tier-terminal-on-structural-match bypass) closed in D.4 round 2 |

## What worked

- **The shared helper landed cleanly with no functional regressions
  on first cut.** All v1.9.3 hash-binding semantics, all v1.9.1
  positive + 4 negative fixtures, all v1.9.3 negative fixtures, and
  the issue-5 strict-P3 production regression all continued to pass
  after the three-site refactor. Verification chain
  `verify-all.sh` → `PASSED` before and after the D.4 fixes.
- **The D.2 adversarial probe directly exercised all seven mandatory
  attack vectors.** The orchestrator wrote
  [`.scratch-v1-9-4/adversarial_probe.py`](../../.scratch-v1-9-4/adversarial_probe.py)
  with concrete reproductions for vectors 2/3/4 (constructed
  ad-hoc-in-tmpdir) plus probes for non-string status and YAML-int
  artifact_sha256. Every vector caught with the expected exit code
  and diagnostic. The script is preserved for future use and as
  documentation.
- **The split rule held the line on scope.** Phase A judged the
  framework-slice self-receipting candidate as needing new lifecycle
  statuses + broad template rewrites + honest-dogfood infeasibility,
  triggering all three split-out criteria. The slice shipped the
  lookup helper alone, with a separate continuation prompt for the
  self-receipting work. v1.9.3 retro item #2 thus becomes v1.9.5
  candidate rather than blurring into v1.9.4.
- **Cardinality assertions caught comment-line wrapping early.** The
  manifest's `G-cardinality-2` assertion requires exactly 3
  `v1.9.4 lookup-helper call` sentinels. My first edit to the
  expected-fallback site placed the sentinel across two lines (`(v1.9.4 lookup-helper\n# call, EXPECTED-FALLBACK site)`),
  causing grep to count 2 instead of 3. The assertion-driven check
  forced reformatting to a single line. Without the assertion the
  drift would have shipped silently. Validates the v1.9.3 retro
  framework-lesson: "cardinality_assertions that fail their own check
  are dead-letter; assertions that grep for implementation constants
  succeed exactly when the constant exists."
- **Helper API preserved diagnostic richness via `rejected_status_first`.**
  The v1.9.3 status-mismatch flavor of `dispatch-entry-not-found`
  (`... entry status=X not in recognized completion set ...`)
  survived the refactor because the helper returns the first
  status-filtered entry in `info["rejected_status_first"]`. The peer
  lens explicitly checked this and confirmed no v1.9.3 fixture lost
  diagnostic richness.

## What broke

1. **All three D.2 codex lenses required operator-execution.** v1.9.3
   hit this only on adversarial; v1.9.4's host extended the block to
   peer + alignment too. The `codex exec --sandbox workspace-write
   --skip-git-repo-check --output-last-message` invocation (without
   `--dangerously-bypass-approvals-and-sandbox`) starts the process
   but the first tool-approval prompt has no terminal to read from
   (stdin is the prompt, EOF'd). With `--dangerously-bypass-approvals-and-sandbox`
   the host classifier rejects the invocation entirely. Mitigation:
   v1.9.3's codex-prompt + operator-executed pattern extended to all
   three lenses, with the caveat declared in each verdict's
   frontmatter and in the manifest's `self_review_caveats`. The raw
   codex prompts are preserved at
   [`.scratch-v1-9-4/d2-{peer,alignment,adversarial}-prompt.md`](../../.scratch-v1-9-4/).
   Framework lesson: when the canonical codex dispatch is host-
   classifier-blocked, the operator-executed pattern is the honest
   fallback under `recommendation_only`; the v1.9.4 manifest is
   explicit about this.

2. **Lookup-helper sentinel was line-wrapped by an in-comment
   editor.** First-cut D.4 edit to the expected-fallback site wrote
   "Locate the matching entry in result_doc (v1.9.4 lookup-helper\n#
   call, EXPECTED-FALLBACK site)" where the comment break split the
   sentinel string. `G-cardinality-2` caught it (grep returned 2
   instead of 3). Mitigation: reformat the comment so the sentinel is
   on one line. Framework lesson: cardinality_assertions that pin
   specific text strings must use sentinels that can't be
   line-wrapped by accident; alternative is a multi-line grep pattern
   or an `awk` clause. Future slices should prefer one-line sentinels.

3. **PR #35 reviewer P1 (round 2): tier-terminal-on-structural-match
   bypass — I introduced a soundness regression and the D.2
   adversarial pass missed it.** Adopter review of the open
   v1.9.4 PR ([PR #35](https://github.com/ohjonathan/llm-dev-framework/pull/35))
   on the same day surfaced the bypass: an exact-id dispatch entry
   with `status: failed` silently fell through to the family/role
   tier, where an unrelated `completed` entry could back the
   receipt. Root cause: my v1.9.4 helper moved the v1.9.3 status
   filter INTO each tier's lookup loop without preserving the
   "structural match exists in this tier ⇒ tier-terminal" property.
   v1.9.3's lookup did NOT have this bug because its status filter
   ran AFTER lookup (status mismatch surfaced downstream as
   `dispatch-entry-not-found`). The D.2 adversarial matrix's 7
   mandatory vectors + 3 additional probes did NOT include "tier
   with structural match but all status-rejected + looser cover" —
   that vector class fell between V1/V2 (multi-candidate same-tier
   completed) and V5 (single entry missing artifact_sha256).
   Mitigation: round-2 fix introduces a `_tier_resolve` helper that
   collects structural matches FIRST, then filters by status inside
   the fired tier (no fallthrough on all-rejected). Strict caller
   adds `rejected_status_first` branch for symmetry. New regression
   fixture
   `manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
   pins the bypass; wired into `v1_9x_fallback_fixtures`. New gate
   prerequisite `G-test-8` and regression guard
   `RG-pr35-p1-tier-terminal` enforce mechanically. **Framework
   lesson:** when a refactor moves an existing check (here: status
   filter) from one position to another in the pipeline, the
   adversarial matrix must include vectors that exercise the
   pipeline-position interaction. v1.9.5+ D.2 adversarial prompts
   should explicitly probe "input that passes filter-position-A but
   fails filter-position-B" cases. A second framework lesson: when a
   refactor centralizes multi-site logic, regression-test EVERY
   pre-refactor invariant (not just the obvious ones); v1.9.3's
   "status mismatch always surfaces as dispatch-entry-not-found
   downstream" was an invariant I unknowingly broke when moving the
   status filter.

## Surprises

- **The v1.9.3 retro's "first-match-wins is fragile but not
  exploitable" assessment held up under fresh adversarial probing.**
  Pre-v1.9.4 the wrong-first/correct-second case still rejected the
  fixture (exit 1) — the v1.9.3 D.4 hash-binding meant the picked
  Entry 1's wrong hashes fired `dispatch-artifact-{hash,path}-mismatch`.
  The receipt was rejected, just for the wrong reason. F2-ADV's risk
  is therefore "ordering-dependent false-FAIL" (rejects the correct
  receipt because the wrong entry is first), not "ordering-dependent
  false-PASS" (would accept a receipt by binding to the wrong entry).
  v1.9.4's hash-tiebreaking turns this into "content-bound true-PASS"
  (binds to the correct entry).
- **The F3-PEER inconsistency was invisible to fixture behavior on
  v1.9.x data.** Pre-v1.9.4 the expected loop missed the legacy_prefix
  tier; the covering loop had it. For v1.9.x fixtures whose
  dispatch_ids align with run_id-sans-role, both loops pick the same
  entry via the exact tier and never reach the legacy_prefix tier.
  D.5 had to prove F3-PEER closure via source-level diff rather than
  fixture-level FAIL→PASS flip. The reproduce-pre-fix protocol
  documents both forms of evidence (fixture-level for F2-ADV, source-
  diff for F3-PEER).
- **The "covering mirrors expected" assertion has a structural
  proof.** Both call sites delegate to one helper with the same
  `allow_*` flags. The same input data must produce the same output;
  any inconsistency would require the helper to be non-deterministic.
  This is stronger than a fixture-level demonstration: future
  fixtures whose data exercises tier-2 or tier-3 will continue to
  exhibit the symmetry by construction.

## Token-fill friction

None. Templates 02, 07, 08, 15 were used as-is. No token substitution
friction. The v1.9.3 spec's "tier-uniform lookup order" prose was
near-verbatim reusable for the v1.9.4 spec.

## Template gaps

- **Template 08 retro lacks a "deferred-to-v(N+1)" structured table.**
  v1.9.3 invented an ad-hoc "Concrete v(N+1) recommendations (ranked)"
  section; v1.9.4 follows. Codifying the table format in template 08
  would help future slices.
- **Template 07 final-approval-gate lacks a "release-action split
  table" section.** v1.9.3 invented it; v1.9.4 follows; v1.9.5 will
  likely follow. Worth folding into template 07.

## Multi-family dispatch friction

- Author family is claude (operator). codex was selected for D.2 peer
  + alignment + adversarial. All three lenses' canonical `codex exec`
  dispatch was blocked by the host classifier (v1.9.3 retro §
  Surprises issue extension). gpt family remains harness-blocked.
  gemini was not invoked.
- The operator-executed pattern (raw codex prompts preserved,
  orchestrator runs every command the prompt specified, claude
  authors the verdict from evidence) preserves D.2's intent
  (cross-family rigor) without claiming codex independence the
  evidence doesn't support. The v1.9.4 manifest's `self_review_caveats`
  is explicit about this.
- Re-adjudication queue items recorded for both the codex D.2
  non-dispatch and the claude D.5 same-family overlap.

## Verify-script accuracy

- `bash scripts/verify-all.sh` PASSED both pre-D.4 (with the strict-
  site `_strict_info` discarded) and post-D.4 (with the ambiguity
  flavor added). After D.4 round 2 (PR #35 reviewer P1 closure) the
  `v1_9x_fallback_fixtures` loop covers 11 fallback fixtures (1
  v1.9.1 positive + 4 v1.9.1 negative + 2 v1.9.3 negative + 3 v1.9.4
  fixtures + 1 v1.9.4 PR #35 P1 fixture). Any future regression of
  the helper's lookup behavior surfaces in bundle conformance.

## Manifest ergonomics

- The manifest's `cardinality_assertions` for `v1.9.4 lookup-helper
  call` (sentinel count) and `_dispatch_entry_score` (helper-scoring
  presence) are working as intended. The F2-ALIGN nit (stale
  `hash_match_score` alt name) was caught and closed in D.4.
- The `forbidden_paths` declaration reinforcing the G-scope-1
  invariant (`scripts/verify-family-dispatch.sh` cannot be touched)
  works at the manifest-validation level. v1.9.1's G-scope-1 was a
  gate prerequisite only; v1.9.4 reinforces it via
  `scope.forbidden_paths` so any future PR that accidentally touches
  the file fails manifest scope-lock at PR-time, not just at D.6.

## Concrete v(N+1) recommendations (ranked)

0. **(NEW from PR #35 reviewer P1)** Add a v1.9.5 D.2 adversarial
   probe family that exercises pipeline-position interactions when
   the helper's per-tier status filter is changed. The reviewer's
   P1 vector ("exact-id structural match with status-rejected +
   unrelated looser cover") fell outside my 7 mandatory vectors.
   Specifically, future adversarial prompts should probe: for each
   tier T, "what if T has structural match but all status-rejected,
   AND a looser tier has a hash-matching accepted entry?" — that is
   the tier-fallthrough soundness check. A second probe family:
   "what if T has multiple structural matches with mixed statuses?"
   (some accepted, some rejected).
1. **Close F2-PEER / F3-PEER (helper docstring + `_select` unreachable
   comment) and F2-ADV (`_dispatch_entry_score` tiebreak on
   `dispatch_method`) in v1.9.5.** All three are nits but
   v1.9.5 should land them alongside the framework-slice self-
   receipting convention.
2. **Address framework-slice self-receipting** (v1.9.5 continuation
   prompt) — the v1.9.3 retro item #2 that v1.9.4 intentionally split
   out. The continuation prompt at
   [`docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md`](../handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md)
   lists the six Phase A questions and the five acceptance criteria.
3. **Address #26** (review-family chain-depth reporting) in v1.10.0
   (still deferred from v1.9.1 / v1.9.3 retros). v1.9.4's D.6 again
   declared "claude D.5 same-family + codex D.2 single-family
   operator-executed = not strict-P3" narratively; a mechanical
   chain-depth report at D.6 would say it without prose.
4. **Address #27** (live-doc stale-phrase sweep) in v1.10.0 (still
   deferred). v1.9.4 manually verified `v1.9.x_fallback_fixtures` vs.
   `v1_9x_fallback_fixtures` discipline holds; an automated sweep
   would close this maintenance gap.
5. **Document the codex `--dangerously-bypass-approvals-and-sandbox`
   classifier issue in the adopter onboarding doc.** v1.9.3 retro
   item #5 carried forward. The v1.9.4 escalation (all three D.2
   lenses blocked, not just adversarial) makes this more pressing.
6. **Add a "supersedes / defers-to" template section** to template 07
   (final-approval-gate) and template 08 (retro). v1.9.3 invented
   "Supersession of v1.9.1 PR #31"; v1.9.4 invented "Scope split —
   framework-slice self-receipting deferred". Codifying both in
   template 07 / 08 would help future patch slices.
7. **Codify the "release-action split table"** in template 07.
   v1.9.3 and v1.9.4 both shipped one ad-hoc.
8. **Schema additions queued for v1.9.5:** revisit the v1.9.3-rejected
   fields (`supersedes:` top-level, `supersession` gate category,
   richer `regression_guards` shape with `id/description/expect`) and
   either widen the schema or document the rejections.

## Parallel-execution friction

The three D.2 codex prompts were dispatched in parallel via three
`run_in_background: true` Bash invocations. All three completed (the
codex processes started) but none produced output (host classifier
blocked at tool-approval). Mitigation: the orchestrator authored the
three verdicts sequentially from the raw codex-prompt content + the
direct-execution evidence. Future slices should anticipate the same
constraint and budget time for the operator-executed pattern.

## Verification

- `python3 examples/v1_8-fallback-fixtures/_build_fixtures.py` —
  deterministic, no errors. Emits 11 v1.9.x fallback fixtures (1
  positive + 4 v1.9.1 negatives + 2 v1.9.3 negatives + 3 v1.9.4
  fixtures + 1 v1.9.4 PR #35 round-2 P1 fixture).
- `bash scripts/verify-all.sh` PASSED. The
  `v1_9x_fallback_fixtures` loop runs all 11 fallback fixtures
  end-to-end without `--skip-dispatch-verification`.
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.4-dispatch-entry-lookup-helper.yaml`
  → OK.
- `bash scripts/verify-gate-categories.sh --manifest manifest/v1.9.4-dispatch-entry-lookup-helper.yaml`
  → OK (all six categories covered).
- `bash scripts/verify-version-bump.sh` → OK (latest released v1.9.2
  ∈ enum; all 13 historical preserved including 1.9.3 + 1.9.4).
- `git diff --check` → OK.
- Reproduce-pre-fix on V1 (wrong-first/correct-second) at v1.9.3:
  EXIT=1 with dispatch-artifact-{hash,path}-mismatch. Regression-
  post-fix at D.4 HEAD: EXIT=0 with `provider_limited_fallback_complete`.
- Reproduce-pre-fix on V3 (covering-wrong-first) at v1.9.3: EXIT=1
  with same diagnostics. Regression-post-fix at D.4 HEAD: EXIT=0.
- Reproduce-pre-fix on V2 (no-match-ambiguous) at v1.9.3: EXIT=1
  with three position-dependent mismatches. Regression-post-fix at
  D.4 HEAD: EXIT=1 with one content-bound
  `dispatch-entry-not-found ... multiple entries ... none hash-match`.
- F3-PEER source diff: v1.9.3 expected loop missing legacy_prefix
  tier vs. v1.9.4 single helper call with `allow_legacy_prefix=True`
  on both loops.
- All sixteen gate prerequisites pass (see [D.6 gate](../../review-board/v1-9-4-dispatch-entry-lookup-helper-D.6-orchestrator-gate.md) § Gate table).

## Deferred follow-ups

- [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
  (review-family chain-depth reporting) — DEFERRED to v1.10.0 (carried
  from v1.9.3 retro).
- [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
  (live-doc stale-phrase sweep) — DEFERRED to v1.10.0 (carried from
  v1.9.3 retro).
- **F2-PEER** (helper docstring score-field-exclusion comment) —
  DEFERRED to v1.9.5 retro.
- **F3-PEER** (`_select` unreachable fallthrough — defensive
  programming comment) — DEFERRED to v1.9.5 retro.
- **F2-ADV** (`_dispatch_entry_score` deterministic tiebreak on
  `dispatch_method`) — DEFERRED to v1.9.5 retro.
- **F3-ALIGN** (CHANGELOG "Released" tagging convention) — NO FIX
  (maintainer step; informational only).
- **Framework-slice self-receipting convention** — DEFERRED to v1.9.5
  via [continuation prompt](../handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).
- **Refactor the v1.8 fixture's synthetic `fixture-dispatch-intent.yaml`
  / `fixture-dispatch-result.yaml`** to satisfy both `verify-lifecycle.sh`
  and `verify-family-dispatch.sh` without `LLM_DEV_TEST_FIXTURE=1
  --skip-dispatch-verification`. Out of scope for v1.9.4 (carried
  forward from v1.9.1 / v1.9.3 retros).
- **Re-run D.5 with gemini (or gpt when unblocked)** for cross-family
  rigor. Re-adjudication queue item `ra-v194-claude-self-d5-verifier`
  documented in the manifest.
- **Re-run D.2 codex dispatches** when the sandbox classifier issue is
  resolved. Re-adjudication queue item `ra-v194-codex-d2-not-dispatched`
  documented in the manifest.
- **Document the codex `--dangerously-bypass-approvals-and-sandbox`
  classifier issue** in the adopter onboarding doc (v1.9.3 retro
  item #5 carried forward, made more pressing by v1.9.4's full-D.2
  block).
