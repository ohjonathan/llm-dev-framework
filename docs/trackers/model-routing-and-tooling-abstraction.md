---
id: model-routing-and-tooling-abstraction-tracker
deliverable_id: model-routing-and-tooling-abstraction
type: tracker
status: active
date: 2026-06-20
depends_on:
  - model-routing-and-tooling-abstraction-proposal
---

# Model Routing And Tooling Abstraction Tracker

Proposal: `docs/model-routing-and-tooling-abstraction-proposal.md`
Review board: `review-board/model-routing-and-tooling-abstraction-B.3-verdict.md`
PR: https://github.com/ohjonathan/llm-dev-framework/pull/80

This tracker preserves the PR #80 advisory review board's remaining follow-up
obligations. The proposal may merge with these open because it is docs-only and
`strict_p3_certified: false`; implementation PRs must treat the applicable rows
as binding acceptance criteria for their slices.

## Board Posture

- The PR #80 board is advisory and non-strict-P3 by construction.
- The Gemini adversarial blockers were downgraded for proposal-only scope; the
  same issues become executable risks once verifier, schema, allowlist, or
  cardinality code changes.
- Any implementation touching `provider_equivalence.py`,
  `verify-family-dispatch.sh` executable allowlists, or strict-P3 provider
  cardinality still requires a strict-P3-capable review board.

## Open Obligations

| ID | Source | Required follow-up | Owning slice | Status |
| --- | --- | --- | --- | --- |
| CSF-3 | B.3 verdict | Replace literal secret value templates with detectable redaction rules: key-format regexes, known env-var names with non-redacted values, high-entropy heuristics, positive redaction markers, and structural parser-based env/config redaction. | Redaction slice | open |
| CSF-4 | B.3 verdict | Define how `evidence_trust_tier` maps onto existing lifecycle statuses, including `strict_p3_review_complete`, `provider_limited_fallback_complete`, and `operator_judged_fallback_complete`. | Contract and gate slice | open |
| CSF-5 | B.3 verdict | Make absent `evidence_trust_tier` display as `legacy-unattested` only; do not retroactively gate, ungate, or restamp historical receipts. | Contract and gate slice | open |
| CSF-6 | B.3 verdict | Define endpoint-origin audit evidence alongside endpoint redaction, preserving compliance review without leaking tenant, internal host, region, or secret-bearing URL data. | Redaction slice | open |
| CSF-7 | B.3 verdict | Constrain admissible family values and GLM aliases so self-classing cannot split one lineage into multiple strict-P3 cardinality slots. | Contract and gate slice | open |
| CMN-1 | B.3 verdict | Define `router_substrate` as an explicit receipt field or mark the Claude Code Router example as illustrative-only before implementation. | Claude Code Router exploration | open |
| CMN-2 | B.3 verdict | State that model restrictions remain keyed by `family` or provider-stem lineage, not by `serving_provider`. | Contract and gate slice | open |
| CMN-3 | B.3 verdict | Move the Neuralwatt compliance conditional out of the `serving_provider` field definition and into operator review, compliance, or live-probe guidance. | Contract and gate slice | open |

## Closed In Proposal Text

| ID | Closure |
| --- | --- |
| CSF-1 | `evidence_trust_tier` is now explicitly verifier-derived or clamped from route evidence, never author-trusted. |
| CSF-2 | `serving_provider` is now explicitly separated from the existing wrapper-produced `execution_provider` contract. |

## Implementation Gate

Before any non-first-party or router-mediated route can count for strict-P3, the
implementation must provide direct fixture or live-probe evidence for the
relevant route and a strict-P3-capable board must confirm that all applicable
open obligations above are either closed or intentionally deferred with a
non-strict eligibility label.
