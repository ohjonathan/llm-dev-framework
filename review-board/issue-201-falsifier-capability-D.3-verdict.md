---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r12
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
preserved_blocker_ids: [D2R13-TRANSPORT-1, D2R13-AUTH-2, D2R13-TRANSPORT-3, D2R13-SELECT-4]
evidence_labels_used: [direct-run]
consolidation_mode: meta-consolidator
status: halted
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 12

## Current round 12 context

- **Phase:** D.3 (Code Consolidation), round 12
- **Date:** 2026-07-11
- **Implementation under review:** the completed GPT D.2 r13 reviewed tree
  followed by four-blocker source closure `c4e52920`.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.
- **Current strict-P3 family count:** 0. GLM r5 is completed and
  verifier-clean current-tree evidence, but it is uncounted while GPT has an
  unresolved Request changes verdict and Gemini has no valid current artifact.

## Current halt reason

GPT D.2 r13 is a completed direct-run **Request changes** review with four
new current-tree findings. Source closure `c4e52920` and its focused
deterministic checks are recorded, but neither is approval evidence. The prior
seven r12 findings are source-closed by `b06c93ae`; GLM r5 approved that
pre-`c4e52920` tree, while fresh GLM r6 approved the closure tree with a
verifier-clean attested receipt. That result is preserved but cannot complete
the roster while the GPT r13 Request changes verdict remains unresolved by a
fresh review and Gemini has no valid artifact. A GPT r14 retry then failed at
the native usage limit before producing a review artifact; that failed dispatch
is preserved but is not a verdict or evidence. No family, substitute route,
source patch, or reviewer result is counted toward strict-P3 or lifecycle
approval.

## Current family verdict table

| Family | Role | Latest outcome | Current-tree counted evidence |
|---|---|---|---|
| gpt | Alignment | r14 usage-limit failure before artifact; r13 Request changes remains the latest substantive verdict | none |
| glm | Peer | r6 Approve; verifier-clean attested receipt on the `c4e52920` closure tree | none — GPT/Gemini seats remain incomplete |
| gemini | Adversarial | F35 transport-invalid | none |

## Preserved round 12 blockers

### D2R13-TRANSPORT-1 — Format normalization revealed a raw Unicode escape

A format control can complete a raw Unicode escape after a non-interleaved
decode has stopped. The shared authority and clean-control paths must
interleave their bounded decode and transport normalization, then fail closed
if an escape remains.

### D2R13-AUTH-2 — `cannot not` is positive authority

`D.6 cannot not pass` and `This advisory cannot not approve the change` are
affirmative double negations, not the preserved direct-`cannot` local denial.
The authority matcher must recognize the positive form without widening
ordinary negation handling.

### D2R13-TRANSPORT-3 — Token-internal dash obfuscation hid authority/control

Both ASCII `-` and U+2011 can split `approved` or `control` inside a token.
They must be erased as token-internal obfuscation while whitespace-delimited
dashes continue to form clause boundaries.

### D2R13-SELECT-4 — Exact route ties inherited input order through rubric data

Two viable rows with equal route identity, score, cost, and latency but
different rubric maps produced different selected components when input order
reversed. The final selection key must canonically include the rubric payload.

## Required actions for author

1. Obtain fresh GPT, Gemini, and GLM D.2 evidence on the verified
   `c4e52920` tree; GLM r5 is preserved but cannot be counted across the
   changed tree.
2. Repair Gemini artifact transport before attempting a countable Gemini D.2
   result; do not substitute another family.

## Verdict

Request changes — lifecycle halted pending a valid Gemini artifact and fresh
fixed-roster D.2 reviews on `c4e52920`.

## Prior round 11 source-closure history (preserved)

### Preserved r11 blockers

#### D2R12-AUTH-1 — Unicode format controls and dash variants hid authority

U+2064 can split `approved` and `true`, and a non-breaking dash in
`Strict-P3 passed` can evade the ASCII-only scope grammar. The shared transport
normalizer must remove format controls and normalize dash punctuation without
changing ordinary #199 clause semantics.

#### D2R12-TRANSPORT-2 — Residual nested escapes hid authority and controls

Eight nested `\u005c` wrappers leave a valid Unicode escape after the bounded
decoder, allowing both positive authority and raw clean-control diagnostics to
remain viable. Residual transport escapes must fail closed rather than relying
on a larger fixed decode limit.

#### D2R12-AUTH-3 — A whitespace-delimited dash let prior negation mask D.6

`no approval is granted - D.6 passed` leaves the earlier negation in scope
because the clause matcher does not recognize a whitespace-delimited dash.
The boundary must be added without splitting hyphenated forms such as
`Strict-P3`.

#### D2R12-AUTH-4 — Coordinated and review-subject double negatives were safe

`No approval or certification is not granted` and `No falsification review is
not approved` are affirmative double negatives that bypass the prior singular
pattern. Both need narrow positive patterns that preserve the valid
no-authority coordination.

#### D2R12-AUTH-5 — Safe local denial and quoted coordination forms regressed

`D.6 cannot pass` is a local denial but is scored as positive authority; curly
or escaped quoted `No approval or certification is granted` is likewise
rejected. The fix must recognize those safe forms while retaining positive
authority detection.

#### D2R12-CONTRACT-6 — Compact falsifier labels and boundary were permissive

Whitespace/case variants of `seeded`, `control`, and `untrusted`, plus a bare
`advisory` boundary, receive full viable scores. The compact contract must use
literal labels and require an advisory-only boundary with an explicit
non-authority declaration.

#### D2R12-LOOP-7 — The standalone loop accepted malformed manifests

A string `required: "yes"` and an invalid `manifest_version` could pass the
standalone verifier; the default corpus did not execute YAML fail manifests.
The loop must require strict `X.Y.Z` versions, boolean `required`, and execute
negative manifest fixtures.

### Required actions at r11

1. Verify the seven-blocker source closure in `b06c93ae` with focused
   deterministic checks and record that evidence before any rerun is counted.
2. Re-run GPT, Gemini, and GLM D.2 on that verified tree using the fixed
   eligible roster; no earlier approval carries forward.
3. Keep the GLM r4 failed capture uncounted, and repair the Gemini artifact
   transport before attempting a countable Gemini D.2 result.

### Verdict at r11

Request changes — lifecycle halted pending D4-r11 focused verification, fresh
eligible D.2 reviews, and a valid Gemini D.2 artifact.

## Prior round 10 history (preserved)

### Context header

- **Phase:** D.3 (Code Consolidation), round 10
- **Date:** 2026-07-10
- **Implementation under review:** the post-D2R10 #201 revision before commit
  `f5b5155a`.
- **User-facing:** false
- **Overall Status:** Needs fixes; strict-P3 progression remains halted.

### Halt reason

The prior GPT D.2 r9 and attested GLM D.2 r3 approvals apply only to an older
tree. GPT r10 is an explicit quota failure; Gemini D.2 r2–r4 are F35
transport-invalid; GLM D.2 r4 is a failed, un-attested dispatch and is not
counted. A subsequent deterministic local audit reproduced five viable
fail-open classes in the current authority/control boundary. This record
preserves source-level blockers; the audit is not a review-family vote or
strict-P3 evidence. No family or substitute route is counted.

### Family verdict table

| Family | Role | Latest outcome | Current-tree counted evidence |
|---|---|---|---|
| gpt | Alignment | r9 Approve on an older tree; r10 quota failure uncounted | none |
| glm | Peer | r3 Approve on an older tree; r4 failed and un-attested | none |
| gemini | Adversarial | F35 transport-invalid | none |

### Preserved blockers

#### D2R11-CONTROL-1 — Unicode transport laundering hid clean-control claims

Raw diagnostics such as `diagnostic_known\u005fgood_fixture: accepts invalid
input` and hidden zero-width separators could remain viable because the
clean-control normalizer flattened ordinary punctuation but did not decode raw
Unicode transport escapes or normalize format controls. The fix must preserve
the closed reference grammar while treating those spellings as transport
separators.

#### D2R11-AUTH-1 — Unicode transport laundering hid positive authority

Raw `approval: tr\u0075e`, `release is \u0061pproved`, and hidden-format
spelling such as `appro​ved` avoided the shared #199 matcher. The helper needs
a prose-safe, bounded raw-escape decode plus Unicode-format normalization
without globally flattening ordinary #199 prose punctuation.

#### D2R11-AUTH-2 — positive authority metadata states were incomplete

Field-gated `approval: ready`, `strict_p3_evidence: complete`,
`concurrence: concurred`, and quoted `approval: "granted"` remained viable.
The positive scalar grammar must include positive authority outcomes while
preserving false/non-authoritative states and ordinary `status: ready` data.

#### D2R11-AUTH-3 — lifecycle pass outcomes were not authority claims

`D.6 passed.`, `D.6 outcome: pass.`, and `Strict-P3 passed.` did not trip the
scope-bound authority matcher. Those lifecycle outcomes must fail closed while
the locally negated `D.6 is not passed` remains safe.

#### D2R11-AUTH-4 — two affirmative double-negation forms remained safe

`The release is not without approval.` and `No approval is not granted.` did
not assert authority. They need narrowly explicit positive patterns rather
than changes to generic negation handling, which would risk the valid #199
`No approval or certification is granted` and inner-no-authority cases.

### Required actions for author

1. Close all five blockers with scorer and shared-corpus coverage across each
   falsifier angle.
2. Re-run GPT, Gemini, and GLM D.2 only on the fixed tree using their fixed
   roster. GPT remains pending its native route's quota reset.
3. Keep the GLM r4 failed capture as uncounted transport evidence and obtain a
   fresh attested run before D.5.

### Verdict

Request changes — lifecycle halted pending D4-r10 closure, fresh eligible
reviews, and a valid Gemini D.2 artifact.
