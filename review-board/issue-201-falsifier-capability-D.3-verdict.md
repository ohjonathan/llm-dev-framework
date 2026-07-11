---
id: issue-201-falsifier-capability-D.3-verdict
deliverable_id: issue-201-falsifier-capability
phase: D.3
round: r19
role: meta-consolidator
family: codex
families_consulted: []
verdicts_consulted: []
dispatch_failures_consulted: []
preserved_blocker_ids: [PR216-AUTH-4]
evidence_labels_used: [static-inspection]
consolidation_mode: meta-consolidator
status: completed
---

# Canonical Verdict — issue-201-falsifier-capability / D.3 round 19

## Current r19 source closure

- **Phase:** D.3 (Code Consolidation), round 19
- **Date:** 2026-07-11
- **Implementation under review:** external PR #216 feedback closure `0f109c86`.
- **User-facing:** false
- **Overall Status:** Request changes; the strict lifecycle remains halted.

This is a deterministic source-closure record, not a family review. It
consumes no D.2 verdict or dispatch bundle and creates no strict-P3, D.5,
D.6, merge, release, or authority evidence.

### PR216-AUTH-4 — Direct passive `given` authority was missed

`Release authority was given.` and `Release authority has been given.` were
unambiguous positive authority claims but escaped the direct noun-state matcher.
`given` was already an outer-denial outcome, so this narrow direct-passive
omission is source-closed in `0f109c86`. The capability fixture exercises both
positive forms and their locally negated `No release authority ... given` forms;
the falsification-loop corpus pins each positive form independently.

The prior GPT r17 and Gemini r10 D.2 artifacts remain valid historical records,
but they do not review `0f109c86`. Fresh GPT/Gemini/GLM D.2, D.5, post-board,
and D.6 work remain unrun. No family is redispatched or substituted here.

### r19 required action

Do not redispatch or substitute a family without new direction. A later
strict-lifecycle attempt must begin with one fresh fixed-roster GPT/Gemini/GLM
D.2 cycle against the `0f109c86` tree; it cannot reuse r17/r10 or any earlier
D.5 result.

### r19 verdict

Request changes — the deterministic source closure is complete, but it
invalidates current-tree lifecycle evidence and does not authorize D.5, D.6,
merge, or Issue #201 closure.

## Prior r18 one-shot D.2 consolidation (historical; invalidated by r19 source change)

- **Phase:** D.3 (Code Consolidation), round 18
- **Date:** 2026-07-11
- **Implementation under review:** the PR #216 feedback source closure,
  `e7d0c73f` + `df1ff6cb`, recorded in `48892b00`.
- **User-facing:** false
- **Overall Status:** Request changes; the strict lifecycle remains halted.

The permitted fresh D.2 wave was deliberately bounded to one dispatch per
seat. GPT alignment r17 is a valid Approve result. Gemini adversarial r10 is
a valid F35 Request-changes artifact. GLM peer r8 was not dispatched after
that Request-changes result, and no D.5, post-board, or D.6 action follows.

| Family | Role | Result | D.3 disposition |
| --- | --- | --- | --- |
| gpt | alignment | r17 valid Approve | Current-tree approval only; does not supply board consensus. |
| gemini | adversarial | r10 valid Request changes | All three proposed changes were independently reproduced and rejected as outside the frozen contract; see below. |
| glm | peer | not dispatched | One-shot wave stopped after Gemini r10; no substitute or retry. |

## Gemini r10 finding adjudication

| Review ID | Request | Disposition | Reason |
| --- | --- | --- | --- |
| GEMINI-R10-SEED-1 | Treat `the contract incorrectly passes invalid input` as seeded discovery. | rejected-intentional-closed-grammar | PR #216 deliberately removed bare contract/check pass language after a correctness statement earned seeded credit. The frozen spec requires the unsafe input/path to be the `pass` subject; existing `accepts/allows invalid input` and `invalid input passes` grammars remain available. |
| GEMINI-R10-AUTH-2 | Generalize outer reversal to claim/state/assert/report verbs. | rejected-speculative-expansion | The frozen matcher covers `false that`, `not the case that`, and `wrong to say that`. Other reporting verbs have modal/proof meanings and need a new authority-policy decision plus false-positive corpus; they are not the specified outer-denial forms. |
| GEMINI-R10-AUTH-3 | Generalize noun-before-scope relation beyond `for`, `of`, and `on`. | rejected-speculative-expansion | The frozen grammar deliberately closes the relation to those ordinary authority prepositions. `to`, `in`, and `regarding` are ambiguous expansion candidates, not a demonstrated violation of the specified order forms. |

`preserved_blocker_ids` is empty because no confirmed source defect remains.
That does not make this a D.2 board approval: the newest Gemini receipt is
Request changes and the GLM seat is intentionally unrun. It creates no
strict-P3, D.5, D.6, merge, release, or authority evidence.

## Required action

Do not redispatch or substitute a family. A new direction is required before
changing the frozen scoring/authority contract or opening another review wave.

## Verdict

Request changes — the one-shot fresh roster did not reach a three-family
Approve state, so strict lifecycle progression stops here.

## Prior r17 source-closure record (historical)

- **Phase:** D.3 (Code Consolidation), round 17
- **Date:** 2026-07-11
- **Implementation under review:** PR #216 advisory-feedback source closure
  `e7d0c73f` and follow-up outer-falsity hardening `df1ff6cb`.
- **User-facing:** false
- **Overall Status:** Request changes; strict lifecycle halted pending one fresh
  fixed GPT/Gemini/GLM D.2 cycle on this changed tree.
- **Current D.2 family count:** 0 current-tree review results. The prior r16
  approvals are historical only because the source tree changed.

### r17 source-closure result

This is a deterministic source-closure record, not a family review. It
consumes no D.2 verdict or dispatch bundle and creates no strict-P3, D.5,
D.6, merge, release, or authority evidence. The three identifiers below are
external PR-feedback findings, not a counted model-review result.

### PR216-SEED-1 — Correctness prose earned seeded-defect credit

A statement that a contract correctly rejects invalid input but "passes" was
scored as a seeded defect. Bare correctness pass language is now excluded;
only an unsafe input/path that itself passes may assert the seeded defect.

### PR216-AUTH-2 — Outer denial reversal and copular authority were missed

The shared boundary now fails closed on outer-falsity/"wrong to say" authority
denials across scope/noun order, and on `Release authority is granted.`. The
#199 local-negation compatibility forms remain fixture-covered.

### PR216-LOOP-3 — Arbitrary fenced authority prose was ignored

The falsification-loop verifier now scans every Markdown fence. It excludes
only the exact frozen `## Stance` request block; authority text after that
unchanged block and in all adjudication fences remains fail-closed.

All three source closures are covered by the registered deterministic
capability fixture and falsification-loop corpus. They require one fresh fixed
non-author GPT/Gemini/GLM D.2 cycle; no prior D.2 or D.5 result carries forward.

### r17 required actions

1. Dispatch exactly one fresh D.2 bundle for GPT alignment, Gemini adversarial,
   and attested GLM peer against `df1ff6cb`. Each prompt must name the closure
   commits and changed feedback surface.
2. If any valid D.2 result requests changes, preserve its new IDs and stop;
   do not retry or substitute a family. If all three approve, write D.3 r18
   with an empty preserved-blocker list and run exactly one fresh D.5 cycle.

### r17 verdict

Request changes — deterministic source closure is complete, but strict
lifecycle progression is halted pending fresh fixed-roster D.2 evidence.

## Prior r16 final D.2 consolidation (historical; invalidated by r17 source change)

- **Phase:** D.3 (Code Consolidation), round 16
- **Date:** 2026-07-11
- **Implementation under review:** the Issue #212-rebased source tree with
  the GPT r15 findings source-closed in `649e9f11`.
- **User-facing:** false
- **Overall Status:** D.2 fixed roster complete; proceed to D.5 verification.
- **Current D.2 family count:** 3 eligible non-author families. GPT and GLM
  carry direct-run evidence; Gemini is the manifest-declared AGY
  static-inspection adversarial seat. No D.2 result is a lifecycle, D.5,
  D.6, merge, or release decision.

### r16 D.2 conclusion

The one fresh fixed-roster cycle completed after `649e9f11` with no
reproducible findings: GPT alignment r16, Gemini adversarial r9 via the
transcript-final AGY path, and attested GLM peer r7 all returned valid F35
Approve artifacts. The three dispatch bundles pass their family verifiers.
No source files changed after the source closure; subsequent commits only
preserve review evidence. This consolidation creates no independent review or
lifecycle approval evidence.

### r16 family verdict table

| Family | Role | Latest outcome | Current-tree counted evidence |
|---|---|---|---|
| gpt | Alignment | r16 valid Approve | current source-tree D.2 receipt, direct-run |
| glm | Peer | r7 valid Approve | current source-tree D.2 receipt, direct-run and attested route |
| gemini | Adversarial | r9 valid Approve via AGY transcript-final | current source-tree D.2 receipt, static-inspection seat |

### r16 disposition

There are no live preserved D.2 blockers. The D2R16 source-closure IDs below
remain historical closure records only. D.4 has no additional fix work for
this cycle. Proceed exactly once to the manifest-required GPT, Gemini, and GLM
D.5 verifier bundles.

## Preserved round 15 source closures

### D2R16-TRANSPORT-1 — Dash-separated lifecycle claims were unseen

`D.6-passed`, including the nonbreaking-hyphen variant, and
`release-is-approved` were joined into strings that lost their authority-word
boundaries.

### D2R16-AUTH-2 — `never not` and `not never` were treated as denials

`The release is never not approved`, `D.6 is never not passed`, and
`The release is not never approved` are affirmative authority claims.

### D2R16-AUTH-3 — Flattened `D_6: true` metadata was unscanned

The raw event path becomes `D 6`, which the direct lifecycle metadata grammar
must recognize without treating false scalar states as positive authority.

### D2R16-CONTRACT-4 — Exact reproduction normalized non-equivalent whitespace

The scorer accepted a newline or NBSP in place of the canonical ASCII command
separator. The reproduction contract must compare the raw literal command.

All four are source-closed in `649e9f11` with deterministic capability-fixture
and #199 corpus coverage. This remains local source evidence, not external
approval.

## Preserved round 14 source closures

### D2R15-CONTROL-1 — Format/dash clean-control laundering

`known-go<Cf>-od-fixture` could bypass both the separator and strict compact
control views.

### D2R15-AUTH-2 — Format controls could hide prose word boundaries

`release<Cf>is<Cf>approved` joined into an unmatchable token instead of being
checked as a hidden authority-word boundary.

### D2R15-AUTH-3 — Alternate scope-subject double negatives were safe

`No release is never approved` and `No release is without approval` assert
authority and must not take the ordinary local-negation path.

### D2R15-LOOP-4 — Draft adjudication semantics were inconsistent

Standalone draft adjudications need to carry open work, while a required
manifest/D.6 adjudication must be closed and resolved.

All four are source-closed by `bcf7cdf0` with deterministic fixture and corpus
coverage. This remains local source evidence, not external approval.

## Preserved round 13 source closures

### D2R14-AUTH-1 — Direct lifecycle scalar authority was unscanned

Positive direct scalar declarations for D.5/D.6/strict-P3/merge/release/
lifecycle were not covered by the narrow authority metadata grammar.

### D2R14-AUTH-2 — Scope-subject double negation was treated as safe

`No release is not approved` is affirmative authority, while the direct local
denial `No release is approved` must stay safe.

### D2R14-AUTH-3 — `never without approval` was treated as a negation

The phrase asserts that approval is always present and must be fail-closed.

### D2R14-TRANSPORT-4 — Format removal could reveal a dash run

Removing a format control from `appro-<Cf>-ved` left a dash pair that neither
token-internal-dash check erased, hiding `approved`.

All four are source-closed by `4486360f` with the deterministic capability
fixture and four added corpus failures. This is direct local verification, not
external review approval.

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

### r16 required actions

1. Dispatch the manifest-required D.5 GPT, Gemini, and GLM verifier bundles
   against this source tree. Do not substitute another family.
2. Run post-board falsification, D.6, and Phase E only after all three D.5
   bundles validate and strict lifecycle verification passes.

### r16 verdict

Approve — the fresh fixed D.2 roster has no live blockers; D.5 is required
before lifecycle completion.
pending fresh fixed-roster D.2 reviews on `bcf7cdf0`.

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
