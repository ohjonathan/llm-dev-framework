---
id: log_20260704_v2-move-5-s4-s5-spec-author-routing-kickoff-staged
type: log
status: active
event_type: decision
source: claude-code
branch: main
created: 2026-07-04
---

# v2 Move 5: S4/S5 spec-author routing kickoff staged (PR #163)

## Context

With Wave-3 certified and merged (C3 #160 at `9d2e99ab`, RP-3 #161 at `0b26c464`), the meta-orchestrator execution enters Move 5. The core spine of v2 (C1 and C3) is certified, and the next step is the capstone Phase C4 (Shadow Equivalence).

To ensure that the C4 board and the LCP/FSM implementation can proceed securely, the remaining deferred specifications must be defined and frozen:
- **S4**: The VSM transition-table spec, governing the ten-state vocabulary.
- **S5**: The shadow-equivalence protocol spec, governing the "==" comparator contract.

An equivalence gate with an undefined comparator is unfalsifiable, making S5 a hard sequencing block on convening Board E / C4.

## Decision

Stage PR #163 containing `docs/v2/handoffs/2026-07-04_wave-4-spec-prestep-kickoff.md` to route the parallel-safe spec-authoring sessions for S4 and S5. 

Key constraints defined for the sessions:
1. **S4 Spec-Author Requirements**: Must define the formal state×event→state transition table over the ten canonical states, establish additive-only gate predicates (strict-P3 quorum, D.6 gate, `coverage_complete`), re-entrance rules, and the halt-reason vocabulary composing with Template-00 and S1 terminals.
2. **S5 Spec-Author Requirements**: Must choose the "==" equivalence candidate (byte-equal, field-equal over JCS/RFC-8785 projection, or verdict-equal) with justification, specify the fixture-corpus covering all S1 recovery classes, set divergence classification, define the read-only harness contract, and mandate a negative vacuity guard (`V2-I125` controller).
3. **Docs-Only Boundaries**: Zero implementation, schema, engine, or verifier code changes are allowed in the spec PRs.
4. **No Pre-Blessing**: C5 (scheduling authority flip) remains deferred and cannot be pre-blessed.

## Rationale

- **Parallel-Safety**: Scoping S4 and S5 as separate, parallel-safe spec-authoring sessions maximizes efficiency without risking state drift. The S4 and S5 trackers are adjacent rows in the register, making the eventual merge rebase simple and benign.
- **Defensive-in-Isolation**: The inclusion of the vacuity guard requirement in S5 prevents the control group from degenerating into a no-op comparison (re-deriving inputs, or always matching due to zero delta-testing), a direct lesson from RP-3's original Falsifier-B review.
- **Governance Alignment**: S4 serves as the necessary input for the maintainer's Q6 ownership ruling, while S5 unblocks Board E. This preserves the strict sequence where specifications freeze at merge prior to any slice implementation.

## Consequences

- Staging PR #163 prepares the repository for the Wave 4 pre-step.
- S4 and S5 spec-authoring tasks are now fully defined and ready to be dispatched to their respective worker sessions.
- Validation scripts (`verify-frontmatter.sh` and `verify-portability.sh`) run and pass cleanly against this staging.