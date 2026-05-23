---
id: v1-9-5-framework-slice-self-receipting-retro
deliverable_id: v1-9-5-framework-slice-self-receipting
type: retro
status: complete
date: 2026-05-23
target_release: v1.9.5
supersedes: none
issues: []
mode_label: framework lifecycle
author_family: claude
self_receipting:
  inventory_path: null   # v1.9.5 slice itself does NOT carry a v3 inventory (fixture-only proof; dogfood deferred to v1.9.6 — same-family overlap + chicken-and-egg artifact_under_judgment requirement)
  schema_version: 3
  orchestrator_artifacts_complete: false
  dogfood_gap_disclosure: |
    v1.9.5 proves the framework-slice self-receipting convention via
    the eleven-fixture suite under
    examples/v1_9_5-self-receipting-fixtures/ (8 covering AC #1-#5 +
    defensive constant + mechanical-backing enforcement, plus 3
    PR #36 P1 round-2 closure fixtures for the v3-bypass shapes)
    rather than via self-application. The slice's own manifest does NOT declare
    lifecycle_receipt_inventory_path. Two reasons:

    1. Same-family overlap: v1.9.5's D.5 verifier is claude (same as
       the orchestrator's author family). Per the new re-adjudication
       rule (verifier-enforced), every D.3 / D.6 orchestrator_artifact
       under same-family overlap MUST declare a re_adjudication_ref
       that resolves in manifest.re_adjudication_queue[]. Building
       the queue requires concrete artifact_under_judgment paths;
       building the orchestrator_artifacts requires those same paths
       to exist with declared shas FIRST. Chicken-and-egg in the
       slice's own bytes.
    2. Honest dogfood requires a cross-family D.5 (gemini or gpt-via-
       codex). Both are blocked on this host (codex sandbox classifier
       + gpt harness block carried from v1.9.4 / v1.9.3 retros).

    Cross-family rerun is queued as v1.9.6 candidate
    ra-v195-claude-self-d5-verifier (see "Concrete v(N+1)
    recommendations" below).
---

# v1.9.5 — Framework-Slice Self-Receipting (Retrospective)

## Context

v1.9.3 ([PR #34](https://github.com/ohjonathan/llm-dev-framework/pull/34))
closed adopter-review
[issue #28](https://github.com/ohjonathan/llm-dev-framework/issues/28)
and retro item #2 named **framework-slice self-receipting** as a
v(N+1) candidate. v1.9.4 ([PR #35](https://github.com/ohjonathan/llm-dev-framework/pull/35))
shipped the dispatch-entry lookup helper alone and **split** the
self-receipting candidate out per the orchestrator prompt's Scope
Split Rule (criteria 1/2/3 applied). v1.9.5 lands the convention
as the deferred continuation.

## Lifecycle-backing inventory

| Phase | Artifact path | Author family |
| --- | --- | --- |
| 0 | [manifest/v1.9.5-framework-slice-self-receipting.yaml](../../manifest/v1.9.5-framework-slice-self-receipting.yaml) | claude |
| A | [docs/specs/v1.9.5-framework-slice-self-receipting-spec.md](../specs/v1.9.5-framework-slice-self-receipting-spec.md) | claude |
| C | [manifest/lifecycle-receipt-inventory.schema.yaml](../../manifest/lifecycle-receipt-inventory.schema.yaml) (schema v3) + [manifest/deliverable-manifest.schema.yaml](../../manifest/deliverable-manifest.schema.yaml) (enum widen) + [scripts/verify-lifecycle.sh](../../scripts/verify-lifecycle.sh) (+253 LOC validator: original v1.9.5 +210 LOC + round-2 +43 LOC for v3 shape guard) + [scripts/verify-all.sh](../../scripts/verify-all.sh) (new loop) + [examples/v1_9_5-self-receipting-fixtures/_build_fixtures.py](../../examples/v1_9_5-self-receipting-fixtures/_build_fixtures.py) (11 fixtures post-round-2) + [templates/05](../../templates/05-review-board-adversarial.md) / [07](../../templates/07-final-approval-gate.md) / [08](../../templates/08-retrospective.md) / [15](../../templates/15-verifier.md) (section additions) + live docs ([CHANGELOG.md](../../CHANGELOG.md), [ROADMAP.md](../../ROADMAP.md), [README.md](../../README.md), [framework.md](../../framework.md), [playbook.md](../../playbook.md), [docs/specs/v1.8-provider-limited-fallback-spec.md](../specs/v1.8-provider-limited-fallback-spec.md)) | claude |
| D.2 | [review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-{peer,alignment,adversarial}.md](../../review-board/) | codex (3 lenses); all three operator-executed because `codex exec` dispatch was blocked by the host classifier (v1.9.4 § "What broke" item 1 carry-forward) |
| D.3 | [review-board/v1-9-5-framework-slice-self-receipting-D.3-verdict.md](../../review-board/v1-9-5-framework-slice-self-receipting-D.3-verdict.md) | claude (orchestrator-authored consolidation) |
| D.4 | [review-board/v1-9-5-framework-slice-self-receipting-D.4-fix-summary.md](../../review-board/v1-9-5-framework-slice-self-receipting-D.4-fix-summary.md) (closes F1-ADV three-site regression-guard / cardinality-assertion / gate-prereq D.6 self-citation bug) | claude |
| D.5 | [review-board/v1-9-5-framework-slice-self-receipting-D.5-claude-verifier.md](../../review-board/v1-9-5-framework-slice-self-receipting-D.5-claude-verifier.md) | claude (operator-judged, same-family overlap declared) |
| D.6 | [review-board/v1-9-5-framework-slice-self-receipting-D.6-orchestrator-gate.md](../../review-board/v1-9-5-framework-slice-self-receipting-D.6-orchestrator-gate.md) | claude (orchestrator) |
| E | this file | claude |

**Author family:** claude. **Mode label:** `framework lifecycle`
with `merge_authority.mode: recommendation_only`. **Certification
statement:** `provider_limited_fallback_complete` (NOT strict-P3 —
same-family overlap; cross-family rerun queued for v1.9.6).

## Self-receipting status

v1.9.5 proves the convention via the eleven-fixture suite under
[`examples/v1_9_5-self-receipting-fixtures/`](../../examples/v1_9_5-self-receipting-fixtures/),
NOT via self-application. The dogfood gap is disclosed in the
frontmatter's `self_receipting.dogfood_gap_disclosure` block above
and queued for v1.9.6.

The 11 fixtures cover the 5 acceptance criteria from the orchestrator
prompt plus the defensive `counts_toward_strict_p3: false` constant
plus the AC #5 mechanical-backing enforcement plus the three PR #36
P1 round-2 closure shapes (v3 inventory with missing / empty /
non-list `orchestrator_artifacts`). All 11 run end-to-end in
`scripts/verify-all.sh` without `--skip-dispatch-verification`.
The defensive constant fixture fires
`orchestrator-artifact-strict-p3-claim-rejected`; the round-2
fixtures fire `orchestrator-artifact-required-under-v3` (the sixth
new diagnostic, added in round-2).

## Metrics

| Metric | Value |
| --- | --- |
| Phases executed | 0 → A → C → D.2 → D.3 → D.4 → D.5 → D.6 → E |
| Worker sessions | 1 orchestrator (claude) for all phases; 3 codex-prompt scaffolds for D.2 lenses (host classifier blocked all three; operator-executed reproduction) |
| Halts by class | 0 inside the workflow; 1 known constraint (codex exec sandbox classifier) carried from v1.9.4 |
| Blockers raised in D.2 | 0 |
| Should-fix raised in D.2 | 1 (F1-ADV / F2-PEER same root: D.6 self-citation in 3 manifest command bodies) |
| Should-fix closed by D.4 | 1 (the same root via 3 patched call sites) |
| Should-fix deferred to v1.9.6 | 5 minor (F1-PEER / F2-ADV provider-equality; F3-PEER allow-warn fixture; F1-ALIGN empty queue; F2-ALIGN supersedes-section codification; F3-ADV spec doc clarity) |
| Fix loops | 1 (D.4 once; verifier loop = 0) |
| Test deltas | +11 new fixtures (`manifest-v195-{self-receipted-pass, no-inventory-review-pending, same-family-non-strict, bad-receipt-hash, bad-orchestrator-artifact-hash, missing-orchestrator-d6, d6-cites-bad-sha, strict-p3-rejects-counts-toward-true}.yaml` from round-1 + `manifest-v195-v3-{missing,empty,malformed}-orchestrator-artifacts.yaml` from round-2 P1 closure); 10 corresponding receipts files (no-inventory fixture has no receipts) + per-receipt dispatch pairs + artifacts; v1.8 / v1.9.x fixtures unchanged |
| Coverage delta | `verify-all.sh` gains a new `v1_9_5_self_receipting_fixtures` loop with 8 entries, all PASS, no `--skip-dispatch-verification` |
| New diagnostics | 6 (`orchestrator-artifact-hash-mismatch`, `orchestrator-artifact-tuple-missing`, `orchestrator-artifact-frontmatter-mismatch`, `orchestrator-artifact-re-adjudication-missing`, `orchestrator-artifact-strict-p3-claim-rejected` from round-1; `orchestrator-artifact-required-under-v3` from round-2 P1 closure) |
| Schema additions | 1 inventory schema bump (v2→v3 additive); 1 manifest_version enum value added (`"1.9.5"`) |
| Bugs caught by D.2 review | 1 should-fix (F1-ADV; closed in D.4) |
| Bugs caught post-D.6 | None yet (the slice is not yet merged) |

## What worked

- **Path 1 ambition narrowing.** When the initial v1.9.5 fixture
  build hit dispatch-verification engineering complexity, the user's
  guidance to "narrow Path 1 aggressively" rather than switch to
  `--skip-dispatch-verification` was load-bearing. Adopting the
  v1.8 fixture topology (per-receipt dispatch pairs, `intents:` /
  `results:` root keys, all-fallback receipts to route through the
  in-process fallback provenance check) got 8 fixtures green
  end-to-end without compromising the "no --skip-dispatch-verification"
  guardrail. (Round-2 added 3 more fixtures to close the P1 bypass;
  final count: 11 fixtures green.)
- **The v1.9.4 operator-executed pattern carried forward cleanly.**
  All three D.2 codex lenses were blocked by the host classifier
  (same constraint as v1.9.4); the codex-prompt + claude-authored
  verdict pattern preserved D.2 intent (cross-family rigor) without
  claiming codex independence the evidence didn't support. Raw
  prompts preserved at `.scratch-v1-9-5/`.
- **The new pipeline-position-interaction probe family caught the
  D.6 self-citation bug.** Adding the companion lesson from v1.9.4
  retro to template 05 (probe vector 6-8 in the D.2 adversarial
  verdict) caught F1-ADV — a latent regression-guard correctness
  issue that would have shipped silently otherwise. The probe
  family pays off on its first use.
- **Schema additive design + `allOf` gating worked first try.**
  No existing v1 / v2 fixture broke. Backward-compat verified via
  `check-jsonschema` on issue-5 strict-P3, v1.8 valid-fallback, and
  v1.8 operator-judged fixtures.
- **Defensive constant `counts_toward_strict_p3: false` is the right
  shape.** Verifier hard-fails on `true` regardless of mode; the
  fixture proves this. The doctrine ("orchestrator artifacts never
  certify strict-P3") becomes a mechanical contract, not prose.

## What broke

1. **F1-ADV: D.6 self-citation impossible (sha self-reference).**
   The pass-fixture's regression guard for AC #5 mechanical backing
   greped EVERY orchestrator_artifact sha in the D.6 body, including
   D.6's own. D.6 sha self-reference has no fixed point, so the
   grep always missed it → exit 1. **Latent** (no script in
   `scripts/` invokes `regression_guards:` directly, so verify-all
   was passing), but the three command bodies (regression_guard +
   cardinality_assertion + gate_prerequisite G-self-receipt-3) all
   carried the bug. Mitigation: D.4 patched all three sites to
   exclude `phase == "D.6"` from the sha list. Framework lesson:
   when a regression guard greps for self-referential bytes, list
   the bytes that CAN exist in the artifact (D.3, D.4) and exclude
   the artifact whose bytes are the haystack (D.6). The template 07
   addition already documented this ("D.6 cannot cite its own sha
   — chicken-and-egg; the regression guard skips the D.6 self-
   row") but the manifest's command body didn't implement the skip.
   Documentation said one thing, implementation did another. Catch
   in D.4 (and a learning for v1.9.6 to audit cross-template
   consistency).
2. **YAML heredoc apostrophe in `D.6's own` broke G-self-receipt-3
   subprocess execution.** Initial gate-prereq command body had
   `# D.4 F1-ADV fix: skip D.6's own self-row from the grep —` as
   an inline comment. The apostrophe in `D.6's` terminated the
   bash `python3 -c '...'` single-quoted string early, causing
   exit 2 when invoked via subprocess but exit 0 when invoked
   directly. Mitigation: rephrased comment to `D.6 self-row` (no
   apostrophe). Framework lesson: when emitting inline Python via
   YAML block scalars to be invoked as `python3 -c '...'`, avoid
   apostrophes and other single-quote characters in comments and
   strings.
3. **PR #36 round-2 P1 (adopter review 2026-05-23): v3 inventory
   bypass.** After PR #36 was pushed, an adopter reviewer found that
   a v3 inventory could omit / empty / malform
   `orchestrator_artifacts[]` and still discharge
   `provider_limited_fallback_complete` via the receipts-only path.
   The verifier's validation block was gated on
   `if orchestrator_artifacts_list:` (falsy for missing / empty /
   non-list), and the schema described `orchestrator_artifacts` as
   "optional even on v3 inventories." Bypass-friendly by design.
   Mitigation: round-2 patches the schema (v3 branch of `allOf`
   now requires `orchestrator_artifacts` with `minItems: 1`) AND
   the verifier (new diagnostic `orchestrator-artifact-required-
   under-v3` fires when `inv_schema == 3` and the field is missing
   / empty / non-list). Three regression fixtures pin the closure.
   **Framework lesson:** when a schema version EXISTS specifically
   to enable a convention, the schema MUST require the convention's
   load-bearing field. "Optional but documented as the point of the
   version" is bypass-friendly. This is the second adopter-found
   P1 in two consecutive slices (v1.9.4 PR #35 reviewer-P1; v1.9.5
   PR #36 reviewer-P1); both fell outside the D.2 adversarial
   matrix because both were design-level holes rather than
   implementation bugs. v1.9.6 D.2 adversarial guidance should
   include a "schema decoration check": for each new schema
   version, probe whether the convention's load-bearing field can
   be omitted / emptied / malformed and what happens.

4. **G-cardinality-4 grep was case-sensitive** but the template
   header is `## Self-receipting mode...` (capital S). Initial
   grep `'self-receipt\|self_receipt\|self-receipting'` missed
   the capital-S match → out=0 → FAIL. Mitigation: added `-i`
   flag (`grep -ci`). Framework lesson: cardinality grep checks
   on template/doc strings should be case-insensitive by default;
   reserve case-sensitive checks for sentinels with specific
   casing requirements.

## Surprises

- **The schema's `receipts: minItems: 1` JSON-Schema guard provides
  belt-and-suspenders for vector 2 (substituting orchestrator
  artifacts for receipts).** I'd designed the verifier to enforce
  receipts-side primacy; the JSON Schema also rejects empty
  receipts. Two-layer defense without intentional coordination.
  Honestly noteworthy.
- **The dispatch-id collision issue I hit in the initial fixture
  build turned out to be a NON-issue under the v1.8 per-receipt
  dispatch pattern.** v1.8 fixtures generate ONE dispatch
  intent/result pair per receipt, so dispatch_id uniqueness is
  trivially satisfied (each pair has one entry). My initial single-
  shared-dispatch-pair design was the source of the collision; the
  per-receipt pattern sidesteps it entirely.
- **The same-family re-adjudication rule's PROVIDER vs FAMILY
  distinction is a real design question.** My fixture's AC #3
  case uses claude-opus author + claude-sonnet D.5 (same provider,
  different family). My implementation uses family-equality
  (`fam in d2_d5_families` set membership); the rule does NOT fire.
  An honest reading of "self-receipting same-family overlap" would
  catch the same-provider case too (claude-opus and claude-sonnet
  are both `claude` provider). v1.9.6 should decide.

## Token-fill friction

None on existing templates (02, 07, 08, 15). The v1.9.5 additions
are new sections inserted before existing `## END <NAME>` markers;
no existing tokens were touched. The v1.9.5 spec was authored from
the spec atom template with no friction.

## Template gaps

- **Template 07 "Release-action split table" still ad-hoc.** v1.9.3,
  v1.9.4, and v1.9.5 all shipped one. v1.9.4 retro item #7 carried
  the candidate; v1.9.5 carries it forward to v1.9.6.
- **Template 07 / 08 "supersedes / defers-to" section still ad-hoc.**
  v1.9.3, v1.9.4, v1.9.5 all invented their own (e.g., this retro's
  frontmatter has `supersedes: none` + `defers_to_v196: [...]`).
  v1.9.4 retro item #6 carried the candidate; v1.9.5 carries forward.

## Multi-family dispatch friction

- Author family is claude (operator). codex was selected for D.2
  peer + alignment + adversarial. All three lenses' canonical
  `codex exec` dispatch was blocked by the host classifier (v1.9.4
  retro § "What broke" item 1 carry-forward; v1.9.3 hit this only
  on adversarial). The operator-executed pattern (raw codex
  prompts preserved, orchestrator runs every command the prompt
  specified, claude authors the verdict from evidence) preserves
  D.2's intent without claiming codex independence the evidence
  doesn't support.
- D.5 verifier is claude (same family as author). Operator-judged
  caveat declared in the D.5 verdict frontmatter. Re-adjudication
  queue candidate `ra-v195-claude-self-d5-verifier` carried to
  v1.9.6.
- gpt family remains harness-blocked on this host; gemini reserved
  for optional supplemental D.2 / D.5 pass.

## Verify-script accuracy

- `bash scripts/verify-all.sh` → PASSED both pre-D.4 and post-D.4.
  (F1-ADV was latent; no script in `scripts/` invokes
  `regression_guards:` directly, so verify-all didn't surface it.)
- D.5 reproduce-pre-fix evidence:
  - PRE_FIX_EXIT=1 (D.6 self-row grep missing) confirms F1-ADV
    existed.
  - POST_FIX_EXIT=0 confirms D.4 closes it.
- All 26 of 27 gate prerequisites PASS at D.6; G-verdict-3 (retro
  presence) PASSes once this file lands.

## Manifest ergonomics

- `re_adjudication_queue: []` was rejected by the deliverable-
  manifest schema at first attempt (I wrote a queue item with
  v1.8 / v1.9.x style fields like `family` / `phase` / `rationale`
  which are NOT in the schema). The schema requires
  `artifact_under_judgment` / `blocked_family_ref` / `reason` /
  `rerun_trigger` / `owner` / `priority` / `status`. Since I had
  no concrete artifact at Phase 0, I left the queue empty and
  noted the deferral in a comment. Pattern: a v1.9.5 framework
  slice that dogfoods should populate the queue at Phase D.5/D.6
  (when artifacts exist), not at Phase 0. The v1.9.5 spec § 11
  records the v1.9.6 honest-dogfood candidate.

## Concrete v(N+1) recommendations (ranked)

0. **Cross-family D.5 verifier rerun for v1.9.5 itself.** Re-run
   the v1.9.5 D.5 verification with gemini (or gpt-via-codex when
   unblocked) for cross-family rigor. Re-adjudication queue
   candidate `ra-v195-claude-self-d5-verifier`. The rerun will
   close the same-family operator-judged caveat carried at D.6.

1. **Decide provider-equality vs family-equality for the same-
   family re-adjudication rule.** F1-PEER / F2-ADV. Currently
   the rule uses set membership (`fam in d2_d5_families`). The
   v1.9.5 AC #3 fixture uses claude-opus + claude-sonnet (same
   provider, different family) and the rule does NOT fire. v1.9.6
   should decide whether `same_provider()` should be used instead
   (catches same-provider dogfood; broader semantics) or
   family-equality is intentionally narrow.

2. **Land the `--allow-warn` + v3 + legacy `p3_exception` compat
   regression-guard fixture.** F3-PEER. Deferred from v1.9.5 due
   to dispatch-verification engineering cost (would require
   `verify-family-dispatch.sh`-shaped dispatch files). v1.9.6 can
   reuse the v1.8 strict-P3 happy-path fixture as the scaffold.

3. **Clarify the orchestrator-artifact frontmatter contract in
   spec § 5.3.** F3-ADV. Currently the spec reads as if all
   4 receipt-frontmatter fields are validated; in fact only
   `deliverable_id` + `phase` are checked. Add an explicit "Why
   `role` / `family` are NOT validated" paragraph (the orchestrator-
   artifact `role` enum is `canonical-consolidator/fix-author/
   final-approval`, distinct from the receipt `role` enum).

4. **Codify "supersedes / defers-to" section in templates 07 / 08.**
   F2-ALIGN. v1.9.3, v1.9.4, v1.9.5 all invented this ad-hoc
   (`defers_to_v196: [...]` in this retro's frontmatter; `defers_to_v195:`
   in v1.9.4's retro). v1.9.6 should codify the field name +
   structure in template 08.

5. **Codify the "release-action split table" in template 07.**
   v1.9.4 retro item #7 carry-forward; v1.9.5 shipped one ad-hoc
   in the D.6 gate.

6. **Audit cross-template consistency** so that a doc claim like
   "the regression guard skips the D.6 self-row" (template 07)
   mechanically matches the manifest's command body. Could be a
   new verify script that compares the template prose's "skip the
   D.6 self-row" assertion against the actual regression-guard
   Python and fails on drift.

7. **Address #26 / #27 in v1.10.0** (carried forward from v1.9.1
   / v1.9.3 / v1.9.4 retros).

8. **Document the codex `--dangerously-bypass-approvals-and-sandbox`
   classifier issue in the adopter onboarding doc.** Carried from
   v1.9.3 / v1.9.4 retros. v1.9.5 hit the same constraint on all
   three D.2 lenses — make this more pressing for v1.9.6 / v1.10.0.

## Deferred follow-ups

- [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
  (review-family chain-depth reporting) — DEFERRED to v1.10.0.
- [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
  (live-doc stale-phrase sweep) — DEFERRED to v1.10.0.
- **F1-PEER / F2-ADV** (provider-equality decision for re-
  adjudication rule) — DEFERRED to v1.9.6 retro.
- **F3-PEER** (`--allow-warn` + v3 + legacy `p3_exception` compat
  fixture) — DEFERRED to v1.9.6.
- **F1-ALIGN** (empty `re_adjudication_queue: []` Phase-0 pattern)
  — DOCUMENTED, no fix needed.
- **F2-ALIGN** (supersedes / defers-to template section
  codification) — DEFERRED to v1.9.6 (carried from v1.9.4 retro
  item #6).
- **F3-ADV** (spec § 5.3 frontmatter contract clarification) —
  DEFERRED to v1.9.6 doc tweak.
- **Same-family overlap re-adjudication queue item**
  `ra-v195-claude-self-d5-verifier`: re-run D.5 with non-claude
  verifier — DEFERRED to v1.9.6.
- **Refactor the v1.8 fixture's synthetic
  `fixture-dispatch-intent.yaml` / `fixture-dispatch-result.yaml`**
  to satisfy both `verify-lifecycle.sh` and `verify-family-dispatch.sh`
  without `LLM_DEV_TEST_FIXTURE=1 --skip-dispatch-verification`.
  Out of scope for v1.9.5 (carried forward from v1.9.1 / v1.9.3
  / v1.9.4 retros).
- **Document the codex `--dangerously-bypass-approvals-and-sandbox`
  classifier issue** in the adopter onboarding doc — DEFERRED
  (v1.9.3 / v1.9.4 retro carry-forward; v1.9.5 makes this more
  pressing).

## Parallel-execution friction

The three D.2 codex prompts were authored sequentially (not
dispatched in parallel) because the v1.9.4 retro established that
`codex exec` is host-classifier-blocked on this host — running
three blocked dispatches in parallel doesn't produce evidence
faster than running three operator-executed prompts sequentially.
Future slices on the same host should continue this pattern unless
the sandbox classifier issue is resolved.

## Verification

- `python3 examples/v1_9_5-self-receipting-fixtures/_build_fixtures.py`
  — deterministic, no errors. Emits 8 manifests + 8 receipts +
  per-receipt dispatch pairs + artifacts (every sha computed from
  actual file bytes).
- `bash scripts/verify-all.sh` → PASSED. The new
  `v1_9_5_self_receipting_fixtures` loop runs all 11 fixtures end-
  to-end without `--skip-dispatch-verification`.
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml`
  → OK.
- `bash scripts/verify-version-bump.sh` → OK (CHANGELOG latest
  `1.9.2` ∈ enum [..., "1.9.5"]; all 14 historical versions
  preserved including 1.9.3 + 1.9.4 + 1.9.5).
- D.5 reproduce-pre-fix: PRE_FIX_EXIT=1, POST_FIX_EXIT=0 for the
  three D.4-patched command bodies (F1-ADV).
- Strict-P3 regression: `bash scripts/verify-lifecycle.sh
  manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` →
  `status=strict_p3_review_complete` (untouched by v1.9.5).
- v1.8 fallback regression: spotcheck on `manifest-v18-external-cli-fell-back-to-no-cli.yaml`
  → `status=provider_limited_fallback_complete` (untouched by
  v1.9.5).
- 26 of 27 gate prerequisites PASS at D.6; G-verdict-3 (retro
  presence) PASSes once this retro file lands.
- `git diff --check` → OK.

## Closing note

v1.9.5 closes the framework-slice self-receipting gap that v1.9.3
retro item #2 named. The convention is mechanically backed via the
11-fixture suite, the 6 new diagnostics, the verifier extension,
and the schema v3 bump. The slice does NOT retroactively self-
certify v1.9.3 or v1.9.4, and does NOT dogfood the convention on
its own bytes (chicken-and-egg + same-family overlap; deferred to
v1.9.6 with `ra-v195-claude-self-d5-verifier` in the
re-adjudication queue candidate list).

Strict-P3 is unchanged; G-scope-1 is preserved
(`scripts/verify-family-dispatch.sh` untouched); all v1.8 and
v1.9.x fixtures continue to pass.
