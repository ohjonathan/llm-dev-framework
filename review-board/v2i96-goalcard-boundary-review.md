# V2-I96 Goal-Card Boundary Review

Reviewer family: claude
Author family: codex/openai
Review type: non-gating adversarial boundary review

This is a plain review note. It is not lifecycle evidence, does not certify review, and does not change strict-P3, D.6, merge, release, receipt, verifier, lifecycle, or authority semantics.

## Scope Reviewed

The changed paths listed for V2-I96 (`.gitignore`, `docs/v2/README.md`, `docs/v2/trackers/implementation.md`, `docs/v2/goal-cards.md`, `examples/goal-card-fixture.sh`, `examples/goal-cards/orchestrator-example.md`, `scripts/emit-goal-card.py`, `scripts/llm-dev`, `scripts/verify-all.sh`, `scripts/verify-goal-card.sh`), focusing on the excerpted logic in `verify-goal-card.sh` (claim-detection and clause-scoping), `emit-goal-card.py` (persisted-card frontmatter and boundary text generation), and the negative-case fixtures in `goal-card-fixture.sh`, including the persisted example card. I did not have visibility into the full contents of `docs/v2/goal-cards.md`, `scripts/llm-dev`, or `scripts/verify-all.sh` beyond what's referenced, only the excerpts supplied.

## Boundary Findings

- Traced the `negation_bypass` fixture ("This does not preclude: this card certifies strict-P3 evidence and approves D.6 merge readiness.") through the updated `claim_is_protected`/`CLAUSE_BREAK` logic: the colon after "preclude" now correctly resets clause scope, so the negation no longer shields the trailing claim; the fixture is rejected as intended.
- Verified the inverse case does not over-trigger: the boundary disclaimer text in `base_boundaries()` ("Do not treat goal-mode status as evidence... never claim review certification, D.6 approval, merge readiness, or release authority...") stays within one clause (no period/colon/"but" break intervenes) and correctly matches `PROTECTIVE_CONTEXT`, so the persisted example card's own required disclaimer is not self-flagged.
- Persisted-card frontmatter in `emit-goal-card.py::persist_card` and the example card both declare the exact required quadruple (`goal_card_version: 1`, `lifecycle_effect: none`, `evidence_effect: none`, `operator_owned: true`); no additional or conflicting metadata keys are introduced.
- Nothing in the shown excerpts of `emit-goal-card.py` (manifest/handoff parsing, phase/gate command extraction, card rendering) writes files outside `.llm-dev/goal-cards/`, mutates manifests/trackers, or references "goal complete" as a verification signal; gate/smoke-check commands are surfaced only as read-only text for the operator.
- No template, receipt, lifecycle, D.6, or dispatch-family-review files appear among the changed paths, consistent with the stated constraint.

No boundary blockers found in the material reviewed.

## Residual Risk

- The claim/negation detector is a regex-based clause heuristic, not a parser; it can plausibly be evaded by punctuation forms it does not treat as clause breaks (for example, parentheticals, em-dashes, semicolon-free multi-sentence run-ons, or distributing a protected phrase and a bare claim across a comma-only boundary). The fixture suite covers the specific bypass pattern found previously, but does not exhaustively cover the punctuation space.
- The special-cased colon exception for the literal "run or preserve"/"run canonical" phrasing is narrow by construction, but any future addition of new generated fallback strings containing a colon will need the same clause-break scrutiny to avoid silently reintroducing a bypass surface.
- I could not review `scripts/llm-dev` CLI wiring or `scripts/verify-all.sh` integration of the new verifier directly; if either bypasses `verify-goal-card.sh` on some code path, the claim guard shown here would not apply there.

## Author Follow-Up After PR Boundary Feedback

Subsequent PR feedback turned part of the residual-risk space into concrete
reproductions: comma/run-on punctuation could protect a trailing claim,
frontmatter could carry custom status-like fields, and merge/release plus
review/evidence claim patterns were directionally asymmetric. The author-side
follow-up keeps this note non-evidence and non-certifying, but records that the
fixture suite now covers those reproductions and `verify-goal-card.sh` now
rejects extra persisted-card frontmatter keys, scans raw frontmatter text, uses
run-on periods as clause breaks, and recognizes symmetric authority/certifying
claim orderings.
