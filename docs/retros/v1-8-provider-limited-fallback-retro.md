---
id: v1-8-provider-limited-fallback-retro
deliverable_id: v1-8-provider-limited-fallback
type: retro
status: active
date: 2026-05-21
target_release: v1.8.0
issues:
  - https://github.com/ohjonathan/llm-dev-framework/issues/10
---

# v1.8.0 — Provider-Limited Fallback Retrospective

## BEGIN RETROSPECTIVE

## Lifecycle backing artifacts

mode_label: framework lifecycle
user_facing: false
author_family: claude-opus
phase_a_spec_path: docs/specs/v1.8-provider-limited-fallback-spec.md
phase_b_canonical_verdict_path: n/a (B.1 / B.3 not dispatched — fallback)
phase_b_family_verdicts:
  - n/a (B.1 not dispatched under FW-DEFICIENCY-001)
phase_b_product_verdict_paths: []
phase_d2_product_verdict_path: n/a (user_facing: false)
phase_d3_canonical_verdict_path: n/a (D.2 / D.3 not dispatched — fallback)
phase_d5_verifier_output_path: review-board/v1-8-provider-limited-fallback-D.5-claude-opus-verifier.md
phase_d6_final_approval_path: review-board/v1-8-provider-limited-fallback-final-approval.md   # signed 2026-05-21 by Jonathan Oh
required_dispatch_bundles:
  - phase: B.1
    intent_path: examples/v1_8-fallback-fixtures/fixture-dispatch-intent.yaml
    result_path: examples/v1_8-fallback-fixtures/fixture-dispatch-result.yaml
p3_exception:
  name: provider-limited-review-exception
  certification: warning-only
  authorization_ref: "user-authorized in-session orchestrator prompt at docs/handoffs/2026-05-21-v1.8-provider-limited-fallback-orchestrator-prompt.md"
  strict_p3_gap: "Codex CLI harness-blocked (FW-DEFICIENCY-001); Gemini not invoked. Canonical B.1 / D.2 / D.5 multi-family review board did not run."
  caveat_text: "Strict P3 is not certified for this deliverable; the named provider-limited-review-exception is warning-only and cannot be marketed as strict closure."

# v1.8.0 (Issue #10) — Provider-limited fallback lifecycle disclosure.
# The v1.8.0 schema fields below cannot apply to THIS retro's manifest
# (bootstrap: v1.8 manifest stamps `manifest_version: "1.7.1"` and uses
# the legacy `p3_exception` block above). These rows document the
# canonical retro shape that v1.8.0+ adopters will follow.
fallback_evidence_mode: n/a (manifest stamps manifest_version "1.7.1" via bootstrap; richer block reserved for v1.8.0+ adopters)
harness_blocked_families:
  - family: codex
    provider: openai
    affected_phases: [B.1, D.2, D.5]
    blockage_category: harness_blocked
    evidence_path: (in-session refusal; no captured stderr file — FW-DEFICIENCY-001 reproduces across ten prior lifecycles)
    re_adjudication_owner: "Jonathan Oh"
  - family: gemini
    provider: google
    affected_phases: [B.1, D.2, D.5]
    blockage_category: model_unavailable
    evidence_path: (not invoked; capacity/availability not probed this session)
    re_adjudication_owner: "Jonathan Oh"
re_adjudication_queue_open_items: []   # this lifecycle did NOT produce a v1.8.0 queue; the v1.5.1 p3_exception is the bootstrap form
re_adjudication_queue_closed_items: []
upgrade_path: |
  To upgrade the v1.8.0 lifecycle's own evidence from fallback to
  strict-P3:
  1. Restore codex CLI access (FW-DEFICIENCY-001 root-cause fix).
  2. Provision a gemini-cli with verdict-shape contract compliance
     for D.5 verifier role.
  3. Dispatch a real B.1 / B.3 / D.2 / D.3 / D.5 multi-family review
     board against this commit range, on a follow-up deliverable that
     stamps `manifest_version: "1.8.0"` and uses the new
     `provider_limited_review_exception` block (now that the field
     exists). That follow-up's `re_adjudication_queue[]` can cite
     this lifecycle's artifacts as the items being re-adjudicated.

## Context (2 sentences)

v1.8.0 formalizes provider-limited fallback as a first-class
non-certified lifecycle outcome alongside strict-P3 certification,
closing the first P0 bullet of GitHub issue #10. The release adds
manifest fields (harness_blocked_families[],
provider_limited_review_exception, re_adjudication_queue[]),
extends the lifecycle receipt inventory to schema_version 2 with
operator_judged + mechanical_stub categories, introduces
`verify-lifecycle.sh --mode provider-limited-fallback` with five new
recovery classes, ships `verify-re-adjudication.sh` +
`scripts/llm-dev re-adjudication`, and updates Template 07 + Template
08 + framework.md § F38.

## Metrics

- Files touched: 18 modified + 30+ created (manifests, receipts,
  artifacts, transcripts, scripts, templates, docs, fixtures).
- Fixtures added: 16 total (8 v1.8 fallback + 5 re-adjudication + 3
  blockage evidence/synthetic artifacts).
- Lines of code added: ~2400 (schemas ~600, scripts ~700, docs ~700,
  fixtures ~400).
- Backward compatibility: 100% — all 12 v1.7.x lifecycle-receipt
  fixtures, all 19 lifecycle-claim fixtures, all v1.7.1 fixtures,
  and all `verify-all.sh` checks pass unchanged.
- Cardinality assertions in manifest: 12.

## What worked (with evidence)

- **Reusing v1.5.x fallback frontmatter doctrine.** Templates 03 /
  04 / 05 / 06 / 15 / 24 already had `provider_limited_fallback:
  true` + warning-only banner. v1.8.0 added the lifecycle-level mode
  on top of that pattern without changing the per-artifact
  disclosure.
- **Supplemental validation loop** for non-canonical receipts not in
  `expected`. Closed the soundness gap where a covering receipt
  would otherwise bypass main-loop hash / frontmatter / disclosure
  checks.
- **Bootstrap via v1.5.1 `p3_exception`.** Letting the v1.8 manifest
  itself use the legacy fallback form (rather than dogfooding the
  new v1.8.0 fields it adds) avoided a circular dependency while
  keeping the implementation honest about its non-certified state.
- **`scripts/verify-re-adjudication.sh` as a separate file.** Kept
  `verify-lifecycle.sh` focused on receipt+manifest consistency; the
  queue verifier is independently usable and wired into
  `verify-all.sh`.

## What broke (with evidence)

- **Initial bug:** failure-fixture manifests all pointed at the
  passing-fixture receipts file because my build script reused the
  `valid_manifest` string without rewriting
  `lifecycle_receipt_inventory_path`. Caught by the fixture matrix
  on the first run; fixed in the build script.
- **First-pass `fallback_disclosure` check too strict.** Initial
  implementation enforced disclosure on every non-canonical receipt
  regardless of inventory schema_version. Broke the v1.5.1
  `manifest-fallback-warning-only.yaml` fixture. Restricted to
  `schema_version >= 2` so v1 inventories keep validating unchanged.
- **Artifact slug parser bug.** Used `-`-split with `[-1]` to
  extract role; broke when "operator-judged-verifier" parsed as
  family="operator-judged" role="verifier". Switched to
  explicit `__<suffix>` disambiguator in the build script.

## Surprises

- The existing dispatch-result.yaml fixture infrastructure required
  matching entries for canonical receipts. Solved by generating a
  fresh dispatch-result.yaml in the v1.8 fixture set rather than
  reusing the shared one.

## Framework learnings (v1.3+ — 7 subsections, required)

### 1. Token-fill friction

No new tokens added in v1.8.0; existing substitution tokens covered
the new template additions.

### 2. Template gaps

Template 07's lack of an explicit one-of certification rubric had
been a known gap (allowed adopters to claim both strict-P3 and
fallback simultaneously in some prior lifecycles). v1.8.0 closes
it with an explicit certification-statement table.

### 3. Multi-family dispatch friction

FW-DEFICIENCY-001 recurred (codex harness-blocked) for the
eleventh consecutive lifecycle. The v1.8.0 work formalizes what to
do when this happens, but does NOT fix the underlying harness
limitation. The v1.5.1 `p3_exception` bootstrap pattern is the
only honest path for the v1.8 slice itself.

### 4. Verify-script accuracy

`verify-lifecycle.sh` correctly accumulates problems across the
expected loop + supplemental loop + manifest-side blockage check +
discharge cascade + final decision. The `--explain-recovery`
classifier maps all 13 problem prefixes (8 legacy + 5 new) to a
recovery class + next-action hint.

### 5. Manifest / schema ergonomics

Adding the v1.8.0 fields as siblings of `p3_exception` (rather than
nested) preserves the legacy block. The `allOf` cross-claim guards
catch misuse at validation time. `additionalProperties: false` on
the new blocks gives clean rejection of typoed field names.

### 6. Concrete v(N+1) recommendations (ranked)

1. **Implement cross-repo dependency probes** (next P0 in #10).
2. **Implement merge-authority action grammar** (next P0 in #10).
3. **Add review-family chain-depth accounting** (P1 in #10).
4. Address FW-DEFICIENCY-001 directly (out of #10 scope) so future
   slices can dogfood the v1.8.0 fields with real codex dispatches.

### 7. Parallel-execution friction (v1.3+)

n/a — single-session lifecycle.

## Recommended framework updates

None for v1.8.1; the v1.8.0 surface is internally consistent.
Future slices that extend `fallback_evidence_mode` (e.g., add a
`product-recovery` evidence mode) should extend the enum
additively.

## Recommended manifest inheritance

n/a — v1.8.0 schema additions are all optional and apply per-
manifest.

## Open items

- ~~D.6 final-approval gate signature pending maintainer review.~~
  Signed by Jonathan Oh on 2026-05-21 after reproducing the
  mechanical verification matrix locally.
- v1.8 manifest's `re_adjudication_queue[]` is empty by design
  (the v1.5.1 bootstrap form does not support v1.8.0 fields). A
  follow-up lifecycle once codex CLI is restored can populate the
  queue retroactively against this lifecycle's artifacts.
- Push pending: the v1.8.0 commit landed on
  `codex/v1.8-provider-limited-fallback`; push to origin + PR
  creation deferred until maintainer issues an explicit push
  authorization.

## END RETROSPECTIVE
