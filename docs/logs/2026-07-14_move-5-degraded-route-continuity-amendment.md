---
id: log_20260714_move-5-degraded-route-continuity-amendment
type: log
status: active
event_type: decision
source: codex
branch: main
created: '2026-07-14'
concepts:
  - degraded-route-continuity
  - lifecycle-quorum-feasibility
  - loop-engineering-control-plane
  - policy-sovereign-fsm
  - strict-p3
  - route-health
---

# move-5-degraded-route-continuity-amendment

## Goal

Record the maintainer's Move-5 scope amendment as a binding design input for
`lcp-spec` and the fresh-main `fsm-gov` replacement, without starting Move 5 or
authorizing implementation or release actions.

## Key Decisions

- Added v2 Addendum 3 to require route health at the full
  account/provider/family/model/connector identity, ordered fallback candidates
  per lifecycle role and phase, deterministic retry/substitution, and a new
  immutable attempt plus route resolution for every execution.
- Required whole-lifecycle feasibility checks before author-family selection and
  before every certifying board, covering author exclusion, distinct-family
  quorum, provider-distinct adversarial coverage, verifier-predicted trust
  eligibility, and current route readiness.
- Fixed the three control outcomes as strict-P3 continuation,
  pre-authorized implementation with certification held, or halt awaiting
  maintainer authority. Certification-held is an orthogonal permission latch,
  not a new S4 state/event or certification claim.
- Made substitution envelopes immutable, externally authorized, closed-set,
  scoped, expiring, and default-deny. The applicable S2 `operator_decision`,
  ordering, board-plan re-issue, and verifier-derived trust rules remain
  authoritative.
- Kept route selection in the resolver, control-outcome evaluation in the LCP,
  transition permission in the FSM, and certification adjudication in existing
  boards and verifiers.
- Required truthful execution-ledger lineage for both executed failures and
  pre-dispatch readiness exclusions, plus S1 partial/cancellation prefixes,
  while preserving the two-ledger wall. W0-L4/S1 remain the receipt-to-executed-
  attempt anchor; the future design must add a separate immutable operational
  decision/health record and deterministic read-only link for the full chain.

## Alternatives Considered

- Provider-wide or slice-wide availability flags were rejected because they
  collapse materially different account/model/connector routes.
- Silent, capability-score-driven, or evidence-upgrading fallback was rejected
  because it would obscure route lineage and could manufacture certification
  implications from operational state.
- Automatic family, provider, trust-tier, or board-composition changes were
  rejected in favor of closed pre-authorization envelopes and halt-first board
  plan revision outside those envelopes.
- Giving the FSM route-selection or certification-adjudication authority was
  rejected; it governs transition permission only.
- Implementing the LCP now was rejected because this amendment changes only the
  future Move-5 design-freeze scope.

## Impacts

- The sequencing roadmap, v2 implementation tracker, and active
  meta-orchestrator handoff now point to Addendum 3 and require a fresh-main
  `fsm-gov` replacement rather than revival of stale PR #74.
- Sequential control remains at blocked `i150-token`; no Move-4 or Move-5 slice
  was opened.
- `i94-route` and `i124-fb` remain unchanged adjacent Move-6 substrate.
- No runtime, schema, receipt-schema, verifier, implementation, branch,
  worktree, provider-substitution, merge, issue-closure, tag, or release action
  was authorized or performed. LCP implementation remains maintainer-deferred
  after design freeze.

## Testing

- `scripts/verify-all.sh`: PASS; the opt-in live model-routing probe remained
  skipped.
- Meta-orchestrator handoff lint: PASS (10/10 fields).
- Independent adversarial compatibility re-review: PASS after checking frozen
  S1/S2/S4 and W0-L4 integration, authority separation, ledger truthfulness,
  and scope boundaries.
- Frontmatter, portability, token, live-doc, authoring-constraint, tracked diff,
  and untracked-file whitespace checks: PASS. The token checker retained the
  pre-existing unused `<AUTHOR_RISK_LEVEL>` warning.
- Ontos activation: `usable_with_warnings`, 522 documents scanned, 520 loaded,
  10 existing validation errors, and 813 warnings; no amendment-created
  dependency cycle or new validation error was introduced.
