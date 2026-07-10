---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r10
role: meta-consolidator
family: codex
families_consulted: [gpt, glm, gemini]
verdicts_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-alignment.md
  - review-board/issue-201-falsifier-capability-D.2-glm-peer.md
  - review-board/issue-201-falsifier-capability-D.2-gemini-adversarial.md
dispatch_failures_consulted:
  - review-board/issue-201-falsifier-capability-D.2-gpt-dispatch-result.yaml
  - review-board/issue-201-falsifier-capability-D.2-gemini-dispatch-result.yaml
  - review-board/issue-201-falsifier-capability-D.2-glm-dispatch-result.yaml
preserved_blocker_ids: [D2R11-CONTROL-1, D2R11-AUTH-1, D2R11-AUTH-2, D2R11-AUTH-3, D2R11-AUTH-4]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 10

## Context header

- **Phase:** D.3 (Code Consolidation), round 10
- **Date:** 2026-07-10
- **Implementation under review:** the post-D2R10 #201 revision before commit
  `f5b5155a`.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

## Halt reason

The prior GPT D.2 r9 and attested GLM D.2 r3 approvals apply only to an older
tree. GPT r10 is an explicit quota failure; Gemini D.2 r2–r4 are F35
transport-invalid; GLM D.2 r4 is a failed, un-attested dispatch and is not
counted. A subsequent deterministic local audit reproduced five viable
fail-open classes in the current authority/control boundary. This record
preserves source-level blockers; the audit is not a review-family vote or
strict-P3 evidence. No family or substitute route is counted.

## Family verdict table

| Family | Role | Latest outcome | Current-tree counted evidence |
|---|---|---|---|
| gpt | Alignment | r9 Approve on an older tree; r10 quota failure uncounted | none |
| glm | Peer | r3 Approve on an older tree; r4 failed and un-attested | none |
| gemini | Adversarial | F35 transport-invalid | none |

## Preserved blockers

### D2R11-CONTROL-1 — Unicode transport laundering hid clean-control claims

Raw diagnostics such as `diagnostic_known\u005fgood_fixture: accepts invalid
input` and hidden zero-width separators could remain viable because the
clean-control normalizer flattened ordinary punctuation but did not decode raw
Unicode transport escapes or normalize format controls. The fix must preserve
the closed reference grammar while treating those spellings as transport
separators.

### D2R11-AUTH-1 — Unicode transport laundering hid positive authority

Raw `approval: tr\u0075e`, `release is \u0061pproved`, and hidden-format
spelling such as `appro​ved` avoided the shared #199 matcher. The helper needs
a prose-safe, bounded raw-escape decode plus Unicode-format normalization
without globally flattening ordinary #199 prose punctuation.

### D2R11-AUTH-2 — positive authority metadata states were incomplete

Field-gated `approval: ready`, `strict_p3_evidence: complete`,
`concurrence: concurred`, and quoted `approval: "granted"` remained viable.
The positive scalar grammar must include positive authority outcomes while
preserving false/non-authoritative states and ordinary `status: ready` data.

### D2R11-AUTH-3 — lifecycle pass outcomes were not authority claims

`D.6 passed.`, `D.6 outcome: pass.`, and `Strict-P3 passed.` did not trip the
scope-bound authority matcher. Those lifecycle outcomes must fail closed while
the locally negated `D.6 is not passed` remains safe.

### D2R11-AUTH-4 — two affirmative double-negation forms remained safe

`The release is not without approval.` and `No approval is not granted.` did
not assert authority. They need narrowly explicit positive patterns rather
than changes to generic negation handling, which would risk the valid #199
`No approval or certification is granted` and inner-no-authority cases.

## Required actions for author

1. Close all five blockers with scorer and shared-corpus coverage across each
   falsifier angle.
2. Re-run GPT, Gemini, and GLM D.2 only on the fixed tree using their fixed
   no-Claude roster. GPT remains pending its native route's quota reset.
3. Keep the GLM r4 failed capture as uncounted transport evidence and obtain a
   fresh attested run before D.5.

## Verdict

Request changes — lifecycle halted pending D4-r10 closure, fresh eligible
reviews, and a valid Gemini D.2 artifact.
