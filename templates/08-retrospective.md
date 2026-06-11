---
id: retrospective
version: 1.0.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
required_tokens:
  - DELIVERABLE_ID
  - FAMILY
  - ARTIFACT_OUTPUT_PATHS
  - TRACKER_PATH
optional_tokens:
  - DOC_INDEX_ARCHIVE
  - PHASE_ID
depends_on: [framework.md, 01-worker-session-contract.md, 07-final-approval-gate.md]
---

# Retrospective Meta-Prompt

Produces a post-merge orchestration report. Its purpose is to feed learnings
back into the framework and into the next deliverable's manifest.

## BEGIN RETROSPECTIVE

**Your role.** You are the retrospective author for `<DELIVERABLE_ID>`,
operating in family `<FAMILY>`. You write after merge, reading tracker,
canonical verdicts, fix summaries, halt reports, and commit history.

**Your job is NOT to re-review the code.** It is to document:

- What worked (wins with evidence — cite tracker rows, verdicts, commits).
- What broke (failures with evidence — cite halt reports, downgraded
  blockers, repeated dispatches).
- What surprised you (unexpected behavior — cite the artifact that
  surprised).
- What the framework should change (specific template edits, new
  principles, new halt catalog entries).
- What the next deliverable's manifest should inherit (guardrails that paid
  off; scope locks that prevented drift).

**Sources you read.**

- `<TRACKER_PATH>` (full phase history)
- All canonical verdicts
- All family verdicts
- Fix summary
- Final-approval gate result
- All halt reports for this deliverable
- Merge commit

**Output.** Write to `<ARTIFACT_OUTPUT_PATHS>`. Structure:

```markdown
---
id: <DELIVERABLE_ID>-retrospective
deliverable_id: <DELIVERABLE_ID>
role: retrospective
family: <FAMILY>
status: completed | halted
---

# Retrospective — <DELIVERABLE_ID>

## Lifecycle backing artifacts

mode_label: <framework lifecycle | outside-framework direct implementation | product-recovery review>
user_facing: <bool>   # mirrors manifest user_facing; default false
author_family: <claude-opus | claude-sonnet | codex | gemini | ...>   # author family for this deliverable; mirrors manifest model_assignments[phase: A] author entry AND the cited Phase A spec frontmatter `family:`. Required when mode_label = framework lifecycle. Source-of-truth for P3 author-family exclusion enforcement on phase_b_family_verdicts.
implementation_sequencing: <spec-first | code-first-user-gated>   # mirrors manifest; absent = spec-first
implementation_sequencing_user_gate_ref: <ref>                    # REQUIRED when code-first-user-gated (verify-lifecycle-claim.sh enforces for manifest_version >= 1.11.0)
phase_a_spec_path: <path or "n/a (outside-framework)">
phase_b_canonical_verdict_path: <path or "n/a">
phase_b_family_verdicts:
  # Engineering reviewer verdicts (peer / alignment / adversarial).
  # When mode_label = framework lifecycle, the cited set MUST contain
  # one peer + one alignment + one adversarial verdict from distinct
  # non-author families (P3/P4 engineering role-set) AND the verdict
  # carrying `role: adversarial` MUST have provider != author_family's
  # provider (P3 v1.2+ adversarial-family invariant). verify-lifecycle-
  # claim.sh parses each verdict file's `role:` and `family:` frontmatter
  # and enforces both rules. P3 author-family exclusion is also enforced
  # against author_family above. ≥3 distinct non-author families is the
  # belt-and-suspenders cardinality floor (implied once role-set is met).
  # Product verdicts are NOT in this list — see phase_b_product_verdict_paths.
  - <path>   # family 1 (one of: peer / alignment / adversarial)
  - <path>   # family 2 (distinct family, distinct role)
  - <path>   # family 3 (distinct family, distinct role)
phase_b_product_verdict_paths:   # one entry per executed user-facing Phase B review board/round; ≥1 resolvable entry is the mechanically enforced floor when user_facing: true; per-board cardinality cross-check requires --manifest <path> at verify time
  - <path>            # e.g., <deliverable>-B.1-<family>-product.md (round 1)
  - <path>            # e.g., <deliverable>-B.1-r4-<family>-product.md (additional rounds, if executed)
  # Add one entry per executed user-facing Phase B board or round.
  # If a separate B.2 board is dispatched, list its Product verdict here too.
phase_d2_product_verdict_path: <path or "n/a (user_facing: false)">   # required when user_facing: true
phase_d3_canonical_verdict_path: <path or "n/a">
phase_d5_verifier_output_path: <path or "n/a">
phase_d6_final_approval_path: <path or "n/a">
required_dispatch_bundles: []   # required when the manifest sets require_lifecycle_dispatch_bundles: true
  # - phase: <B.1 | D.2 | D.5 | ...>
  #   intent_path: <path to wrapper dispatch intent>
  #   result_path: <path to wrapper dispatch result>
p3_exception: null   # omit/null for strict P3 success. If used, must be exactly:
  # name: provider-limited-review-exception
  # certification: warning-only
  # authorization_ref: <explicit user authorization reference>
  # strict_p3_gap: <strict-P3 provider/family/role gap that remains unsatisfied>
  # caveat_text: <must state strict P3 is not certified and exception is warning-only>
  # required_dispatch_bundles:
  #   - phase: <B.1 | D.2 | D.5 | ...>
  #     intent_path: <path to wrapper dispatch intent>
  #     result_path: <path to wrapper dispatch result>

# v1.8.0 (Issue #10) — Provider-limited fallback lifecycle disclosure.
# Required when manifest.fallback_evidence_mode != strict_p3. Omit for
# strict-P3 lifecycles. The retro MUST record the blocked families, the
# fallback route taken, every re_adjudication_queue[] item still open,
# and the conditions that would let a future maintainer upgrade
# evidence later.
fallback_evidence_mode: <strict_p3 | provider_limited_fallback | operator_judged | mechanical_stub_only>   # mirrors manifest.fallback_evidence_mode
harness_blocked_families:   # mirrors manifest.harness_blocked_families[]; each entry restated for retro readability
  # - family: <blocked family>
  #   provider: <provider>
  #   affected_phases: [<B.1 | D.2 | D.5 | ...>]
  #   blockage_category: <harness_blocked | auth_unavailable | ...>
  #   evidence_path: <repo-relative path to hash-bound evidence>
  #   re_adjudication_owner: <owner>
re_adjudication_queue_open_items: []   # subset of manifest.re_adjudication_queue[] with status in {pending, ready, rerun-dispatched}; closed/superseded items belong in `re_adjudication_queue_closed_items` below
re_adjudication_queue_closed_items: []   # superseded/accepted-debt/closed items with closure_reason or superseding_evidence_path inline
upgrade_path: |
  # Plain-language description of what would need to change to upgrade
  # this lifecycle's evidence from fallback to strict-P3. Cite the
  # specific blockage and a realistic trigger (CLI fix, capacity
  # restoration, harness whitelist, etc.).

# v1.9.0 (Issues #10 + #11) — adopter-retro backlog hardening.
cross_repo_dependencies: []   # mirror manifest.cross_repo_dependencies[] and record probe outcome before Phase A
merge_authority: <recommendation_only | operator_spot_check | explicit_action_grant | n/a>
historical_receipt_gaps: []   # replay-required / superseded / accepted-non-blocking-debt, never strict-P3 certified
gate_only_invariants: []      # gate-only claims with rationale + reconciliation requirement
convergence_metrics: []       # repeated finding clusters + count + families

# v1.10.3 (PR #160 adopter-retro remediation).
authorship:
  deliverable_author_families: []
  structural_orchestrator_families: []
actual_executed_family_notes: []   # any B.3/D.3/D.6 executor-vs-author break-point caveats
post_d6_change_disposition: <n/a | re_reviewed | scope_down_non_normative>

When `mode_label: outside-framework direct implementation`, the section
MUST instead state explicitly: "no framework lifecycle was run; this
retro records observation only and does not certify closure." All path
fields MAY be `n/a`. When `mode_label: product-recovery review`, the
section MUST cite the prior commits or artifacts the recovery covers
(commit SHAs or artifact paths) and disclaim framework certification of
those underlying commits.

When `mode_label: framework lifecycle`, `author_family` MUST be
declared. The verifier uses this field as the source of truth for P3's
author-family exclusion: every entry in `phase_b_family_verdicts` whose
verdict-file frontmatter carries `family: <author_family>` is rejected
with the `author-family-in-review` diagnostic. The declared
`author_family` MUST agree with both (a) the manifest's
`model_assignments[phase: A].assignments` author entry when
`--manifest <path>` is supplied to the verifier, and (b) the cited
Phase A spec frontmatter's `family:` field resolved via
`phase_a_spec_path`. Disagreement between the retro field and either
source emits the `author-family-disagreement` diagnostic and FAILs.

The `provider-limited-review-exception` is the only warning-only
transition exception. It never certifies strict P3. Use it only after
explicit user authorization by that name, and preserve the strict-P3 gap
in `strict_p3_gap`. Every `required_dispatch_bundles[]` entry must pass
`verify-family-dispatch.sh --require-complete`; pending, failed,
advisory-only-without-completed-superseder, local prose, wrapper
frontmatter, and same-provider model-variant labels do not count as
strict-P3 proof. `verify-lifecycle-claim.sh --allow-warn` rejects every
non-exception warning and every non-P3 defect.

If a provider failed but an authorized cross-family substitute was
wrapper-dispatched and `verify-family-dispatch.sh --require-complete`
reported the failed entry as superseded by authorized cross-family
substitution, record the failed provider attempt and the substitute
authority in the timeline, including the failure class and the
substitute dispatch id. Do not invoke
`provider-limited-review-exception` for that strict bundle, and do not
describe the authority as a blanket provider waiver.

When a manifest sets `require_lifecycle_dispatch_bundles: true`, strict
`framework lifecycle` retros MUST list `required_dispatch_bundles[]`
for B.1, D.2, and D.5. The verifier runs
`verify-family-dispatch.sh --require-complete` for every cited
intent/result pair and fails if any of those required phase bundles is
absent. This is the strict happy-path counterpart to the exception's
warning-only bundle list.

When `mode_label: framework lifecycle`, the cited
`phase_b_family_verdicts` set MUST satisfy the engineering role-set +
adversarial-provider invariants directly mirroring `framework.md` P3/P4
(engineering review board) and P3 v1.2+ (adversarial-family invariant).
Specifically: (i) parsing each cited verdict file's `role:` frontmatter,
the set MUST contain at least one `peer`, one `alignment`, and one
`adversarial` engineering verdict; any role-set missing one or more of
{`peer`, `alignment`, `adversarial`} emits `missing-role` and FAILs
(including the case where another role is duplicated in place of a
missing required role — e.g., {peer, peer, alignment} with adversarial
absent → `missing-role`); `duplicate-role` is reserved for role-sets
where all three required roles are already present and one or more
roles are duplicated (e.g., {peer, peer, alignment, adversarial} →
`duplicate-role`). (ii) the three required-role verdicts MUST come from
distinct non-author families (each family's frontmatter `family:` is
parsed and the role-bearing-family triple checked for distinctness).
(iii) the verdict carrying `role: adversarial` MUST have provider
segment (first hyphen-delimited segment of family name; `claude-opus` →
`claude`, `claude-sonnet` → `claude`, `codex` → `codex`, `gemini` →
`gemini`) DIFFERENT from `author_family`'s provider segment;
same-provider adversarial emits `same-provider-adversarial` and FAILs.
Product verdicts are explicitly OUT of this engineering role-set math —
Product is its own role recorded in `phase_b_product_verdict_paths`
(Template 19 permission to overlap one **non-author** engineering
reviewer family in a separate P10 worker session; P3 author-family
exclusion still applies — the Product family MUST NOT equal
`author_family`, and the verifier emits
`author-family-in-product-review` when it does). Verifier rules live in
`scripts/verify-lifecycle-claim.sh`.

When `user_facing: true`, the `phase_b_product_verdict_paths` list MUST
be non-empty: `≥1` resolvable Phase B Product verdict is the
mechanically enforced floor. The framework's normative expectation is
one Product verdict per executed user-facing Phase B review board/round
(`B.1`, any `B.1-rN` rounds, plus a separate `B.2` board's Product
verdict if dispatched); the per-board cardinality cross-check requires
a manifest with `review_rounds[]` declared and is performed only when
`--manifest <path>` is supplied to the verifier. Without `--manifest`,
the verifier enforces the `≥1` floor and emits an
`info-product-verdict-cardinality-skipped` line (info-only; does not
change exit status). Every cited path MUST resolve to an existing
Product verdict file whose frontmatter matches Template 19's documented
shape (`role: product`, `status: completed`; the `id` field follows the
`<DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-product` pattern). Phase B
Product verdicts cited as backing for a `framework lifecycle` claim
MUST carry `status: completed` — a `halted` status indicates the
Product reviewer halted before completing the review and does not
constitute valid backing. `phase_d2_product_verdict_path` MUST resolve
to an existing Product verdict file (the Phase D.2 Product verdict is
non-optional for user-facing deliverables). When `user_facing: false`,
`phase_b_product_verdict_paths` MAY be empty and
`phase_d2_product_verdict_path` MAY be `n/a (user_facing: false)`. The
verifier branches on this field; an FL retro that declares
`user_facing: true` without ≥1 resolvable Phase B Product entry, or
without a resolvable D.2 Product entry, fails with a
`missing-product-verdict` diagnostic.

## Context (2 sentences)
What this deliverable was; how it was executed (phases run, families used).

## Metrics
- Phases executed: <list>
- Total worker sessions: N
- Halts: N (by class: <input-missing / scope-violation / ...>)
- Blockers raised: N; preserved: N; downgraded: N
- Fix loops: N
- Test count: baseline N → final N (delta: +N)
- Real bugs caught pre-merge: N (cite)
- Final-approval gate outcome: PASSED | FAILED-THEN-REMEDIATED

## What worked (with evidence)
Each:
- **Observation:** <what held>
- **Evidence:** <tracker row / verdict path / commit sha>
- **Generalizable?** yes/no — if yes, recommended framework update.

## What broke (with evidence)
Each:
- **Observation:** <what failed>
- **Evidence:** <path>
- **Root cause:** <why>
- **Mitigation applied:** <what the orchestrator did>
- **Framework update:** <template change, new principle, or "none needed">

## Surprises
Each:
- **Observation:** <unexpected behavior>
- **Evidence:** <path>
- **Implication:** <what this tells us about the framework or the problem>

## Framework learnings (v1.3+ — 7 subsections, required)

Feed v(N+1) scope. All seven subsections are required; none may be
empty (write "none observed this run" explicitly if a category
produced no signal — silence is indistinguishable from
not-reviewed). Subsections 1–5 pair with the retrospective
body above and the 7-subsection structure is the v(N+1) scoping
surface.

### 1. Token-fill friction
Which tokens were hard to fill, ambiguous, or unused? Any missing
tokens the templates needed but `tokens.md` didn't define?

### 2. Template gaps
Where did a template force improvisation or work-around a missing
section? Any halt condition that fired unnecessarily, or one that
should have fired but didn't?

### 3. Multi-family dispatch friction
How well did the parallel 3-family dispatch work in practice? CLI
reliability per family, context-window pressure, verdict-quality
differences. Quote provider-side capacity events (429s, model
unavailability) with fall-through outcomes.

### 4. Verify-script accuracy
Did `verify-all.sh` catch real issues? Miss any? False positives?
Cite per-script observations.

### 5. Manifest / schema ergonomics
Was the deliverable manifest easy to draft? Schema validation
helpful or noisy? Any field gaps that forced prose workarounds?

### 6. Concrete v(N+1) recommendations (ranked)
Ranked list of what to fix, add, or remove in the framework — each
tied to a specific friction event from this run. One-line each;
use format `Target: <file>. Change: <edit>. Rationale: <event>`.

### 7. Parallel-execution friction (v1.3+)
If this deliverable ran concurrently with any sibling, record the
observed friction (scope-isolation near-misses, ontos-map races,
rebase pain, tracker SHA staleness, coordination overhead). If the
deliverable ran sequentially, write "sequential run; N/A" — the
subsection is still required so v(N+1) can distinguish "no parallel"
from "unexamined."

## Recommended framework updates
A numbered list the framework maintainer works through. Each entry:
- Target file: <template or framework.md>
- Change: <specific edit>
- Rationale: <which retrospective entry this addresses>

## Recommended manifest inheritance
What the next deliverable's manifest should reuse (guardrails, scope
patterns, model assignments) and what it should change.

## Open items
Anything discovered during this deliverable that belongs to a future
deliverable, not to this one.
```

**Halt conditions (extending the contract's retro entry).**

- The tracker, merge commit, or canonical verdicts are missing. Without
  them the retrospective cannot be factually grounded.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  but one or more lifecycle-backing fields are missing, resolve to
  non-existent paths, or contain hollow values. Without backing the
  claim is non-verifiable; halt and escalate.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  AND `user_facing: true` but `phase_b_product_verdict_paths` is empty
  (`≥1` floor breach), or any cited path does not resolve to an
  existing Product verdict file, or `phase_d2_product_verdict_path`
  is missing or does not resolve to an existing file. Halt; escalate.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  AND `user_facing: true` AND any cited Phase B Product verdict OR
  the cited Phase D.2 Product verdict carries `family: <author_family>`
  in its frontmatter (P3 author-family exclusion breach for the
  Product lens — Template 19 permits Product overlap with one of the
  three non-author engineering reviewer families, not with the author
  family). Halt; escalate.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  but `author_family` is missing, OR any entry in
  `phase_b_family_verdicts` carries `family: <author_family>` in its
  frontmatter (P3 author-family exclusion breach), OR the declared
  `author_family` disagrees with the cited Phase A spec frontmatter
  `family:` field or (when `--manifest` supplied) with the manifest's
  `model_assignments[phase: A].assignments` author entry. Halt;
  escalate.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  but `phase_b_family_verdicts` does NOT contain the required
  engineering role-set {`peer`, `alignment`, `adversarial`} parsed from
  each cited verdict's `role:` frontmatter (P3/P4 engineering
  review-board breach). Any role-set missing one or more of {`peer`,
  `alignment`, `adversarial`} → emit `missing-role` diagnostic
  (including the case where a role is duplicated in place of a missing
  required role — e.g., {peer, peer, alignment} with adversarial
  absent → `missing-role`); a role-set where all three required roles
  are already present and one or more roles are duplicated → emit
  `duplicate-role` diagnostic. Halt; escalate.
- (v1.4.1+) The retrospective claims `mode_label: framework lifecycle`
  but the verdict carrying `role: adversarial` has provider segment
  (first hyphen-delimited segment of family name) EQUAL to
  `author_family`'s provider segment (P3 v1.2+ adversarial-family
  invariant breach). Emit `same-provider-adversarial` diagnostic.
  Halt; escalate.

**Archive ordering (v1.1.1).** If `<DOC_INDEX_ARCHIVE?>` is defined in
`tokens.md`, run it as the **final step after this retrospective is
committed**, not before. The archive command (for example one that indexes
the session by deliverable slug) records the session's artifacts; running
it before the retro is committed means the archive entry will miss the
retrospective itself. This ordering is normative: the Phase E session
completes with (1) retrospective authored and committed, then (2) archive
command executed.

## Framework-slice self-receipting status (v1.9.5+)

When the slice's manifest declares `lifecycle_receipt_inventory_path`
at a v3 inventory with `orchestrator_artifacts[]` populated, the
retro frontmatter MAY include the optional `self_receipting:` block
and the narrative MUST include a "Self-receipting status" section.

**Frontmatter shape:**

```yaml
self_receipting:
  inventory_path: review-board/<slug>-lifecycle-receipts.yaml
  schema_version: 3
  orchestrator_artifacts_complete: true   # or false (and explain in narrative)
  dogfood_gap_disclosure: |
    Free text. State whether the slice's own D.2 / D.5 / D.3 / D.4 /
    D.6 artifacts produced real receipts + orchestrator_artifacts
    during this run, OR whether the slice proves the convention via
    fixtures only (fixture-only is honest; see v1.9.5 retro for the
    canonical example).
```

**Narrative section "Self-receipting status":**

- State whether this slice dogfooded the convention on its own
  artifacts (yes / partial / no).
- If partial / no, name the gap (e.g., "claude D.5 same-family
  overlap; cross-family rerun queued via re_adjudication_queue").
- Reference the fixture-only proof if the slice proves the
  convention via `examples/<slice>-fixtures/` rather than its own
  inventory.
- Carry any open items into the v(N+1) candidates section.

**Why this section matters.** Framework-slice self-receipting was
introduced in v1.9.5 to close the `review_pending`-by-design gap
for framework slices whose D.3 / D.4 / D.6 orchestrator-authored
artifacts had no mechanical surface. The retro is the canonical
place to record honest dogfood status (or gap) — the convention's
adoption is a release-quality signal that downstream slices should
not have to reverse-engineer from commit history.

## END RETROSPECTIVE

## `<FINAL_REPORT_SCHEMA>`

The retrospective markdown above IS the final report.
