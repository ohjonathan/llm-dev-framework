---
phase: D.5
role: verifier
family: claude
deliverable_id: model-routing-opencode-advisory-substrate
status: completed
evidence_labels_used:
  - static-inspection
---

# Model Routing OpenCode Advisory Substrate D.5 Claude Verifier R3

## Verdict

Approve

## Verification Notes

Non-author basis: the dispatch intent declares `authoring_session_family`,
`meta_orchestrator_family`, and `deliverable_author_family` all `codex`, so this
Claude verifier is non-author. R3 is narrow — only the four round-2 optional
items were inspected.

1. **Non-terminal failure-class rejection (`scripts/verify-family-dispatch.sh`).**
   The new block (lines 2447–2459) sits inside the `res_status not in
   {completed, failed}` branch and runs *before* the `mode == "require-complete"`
   split (line 2460). It fires when `exp_cli` or `res.execution_cli` is
   `opencode` and `opencode_dispatch_failure_class` is present (not `None`/`""`),
   emitting a FAIL and `continue`. Because it precedes the require-complete
   gate, it also fails under `--allow-pending` — exactly the round-2 ask. The
   guard `not in (None, "")` correctly leaves legitimate pending rows (no stray
   class) on the existing INFO path. This is a tightening, not an allowlist
   widening; `family=opencode` rejection and GLM/route checks are untouched.

2. **Fixture coverage (`examples/model-routing-opencode-fixture.py`).** Case
   `non-terminal-with-failure-class` (lines 742–757) sets `status: pending` plus
   `opencode_dispatch_failure_class: timeout` and expects rc 1 with needle
   "only permitted on failed". Ran the fixture: EXIT 0; the case passes
   (`PASS family-dispatch non-terminal-with-failure-class` and the diagnostic
   needle match). The pre-existing `completed-with-failure-class` case still
   passes, confirming no regression in the terminal-status enforcement.

3. **Merge authority declaration (dispatch-intent YAML).** The
   `review_board_classification` block declares `strict_p3_certified: false`
   (line 10) and `merge_authority: recommendation_only` (line 11), with
   `strict_p3_claim: false` at top level and a rationale stating OpenCode
   remains advisory tooling under `family=glm`, not strict-P3 eligible.

4. **Proposal/tracker guidance.** The proposal adds the advisory-widening
   carve-out in two places (§4.3 area and the board-discipline section) and the
   tracker adds it to the non-negotiable invariants. All three copies state that
   advisory, non-cardinality substrate allowlist widening may use available
   provider-limited board strength *only* when it declares
   `strict_p3_certified: false` and `merge_authority: recommendation_only`,
   consistent with the YAML declaration in item 3.

Posture check: none of the four changes alter OpenCode's advisory,
non-cardinality stance. The verifier-script edit only adds a rejection; the docs
explicitly bound the relaxation to non-cardinality, recommendation-only boards.

## Residual Risks

- The non-terminal check keys on `exp_cli`/`execution_cli == "opencode"`; a row
  that omits both `expected_cli` and `execution_cli` but still carries the
  field would slip past. Low severity — such rows fail other contract checks,
  and the field is OpenCode-specific by construction.
- `merge_authority: recommendation_only` is a declared/honor-system field; this
  R3 pass confirms it is *declared*, not that a downstream gate enforces it.
  Enforcement remains an out-of-scope follow-up.
