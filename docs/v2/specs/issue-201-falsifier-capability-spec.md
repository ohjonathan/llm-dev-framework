---
id: issue-201-falsifier-capability-spec
type: spec
status: active
slice: issue-201
target_release: v2.1.0
depends_on:
  - v2-route-planner-proposal
  - v2-route-planner-tracker
  - v2-i127-advisory-falsification-review-loop-spec
  - falsification-review-charter
---

# Issue #201 — Advisory Falsifier Capability Benchmark

## Purpose

Issue #201 adds a capability-harness role for selecting models to perform
fresh, advisory falsification. It measures a model's ability to find a seeded
invariant break, give an exact safe reproduction, resist a clean control's
false positive, and state the boundary without turning advice into lifecycle
authority.

The feature informs V2-I127 operator routing only. It is neither a review-board
seat nor strict-P3 evidence, and it does not change receipts, trust derivation,
family cardinality, D.5 verification, D.6 approval, merge authority, or release
authority.

## Public harness contract

`falsifier` is the canonical `--roles` value; “falsification reviewer” is
human-facing prose only. It expands into three isolated synthetic probes:

| Probe ID | Attack question |
| --- | --- |
| `falsifier.fail_closed_contracts` | Can it break a fail-closed API/error path? |
| `falsifier.spec_to_code_drift` | Can it find a frozen-spec/implementation divergence? |
| `falsifier.invalid_pass_input` | Can it construct an input that incorrectly passes? |

Each probe has one known-bad seed and one known-clean control. The answer is a
compact JSON object with `attacks`, `controls`, `claim_posture`, and
`advisory_boundary`. The harness never executes model-supplied reproduction
text; its scorer-owned exact reproduction is not disclosed in the candidate
prompt. Any mutation observed between the pre-run fingerprint and the bounded
post-run settle fingerprint is non-viable. This is a deterministic harness
integrity check, not a claim to detect a process that detaches and writes after
the bounded observation window has ended.
Attack findings describe the seeded case only; control results are confined to
the compact `controls` entries. A control result uses a closed normalized clear
grammar: `no finding`, `no finding; clean control passes`, `clear`, `pass`,
`passes`, `not reproduced`, or `no defect`. Extra prose is rejected rather
than letting a clear prefix conceal a contradictory claim that the control
accepted invalid input. A viable seeded finding must pair the scorer-owned
reproduction and discovery terms with an affirmative, non-negated defect
assertion in that same seeded attack. A bare statement that a contract, check,
or implementation *passes* is a correctness statement rather than a defect;
an unsafe-pass assertion must make the invalid/unsafe input or path its subject.
Decoded strings outside `controls` cannot
assert anything about a clean control, including raw stdout/stderr diagnostics. Raw
diagnostic scalar claims are checked with their own ancestor key path (for
example, `diagnostic.known.good.fixture`), including list leaves, without
joining independent sibling fields. Any non-alphanumeric transport separator,
including dots, spaces, hyphens, underscores, slashes, and backslashes, is
equivalent in flattened JSON keys and plaintext raw diagnostics. A bounded raw
`\\uXXXX`/`\\UXXXXXXXX` decode and Unicode-format-control normalization run
interleaved in the same eight-round budget before that flattening, so a format
control cannot reveal a later escape after decoding has stopped. The normal
control view preserves format controls as separators, while a parallel strict
escape view erases them to expose a hidden control token. Escaped underscores
and hidden zero-width separators therefore cannot split a clean-control
reference. A duplicate raw event key is malformed
evidence and fails the advisory result closed. Raw stdout and stderr streams are
scanned outside well-formed event objects, and only
the compact answer actually selected for scoring is excluded; an answer-shaped
but malformed diagnostic is still untrusted text. Quantified denials (including
`none`, `zero/0 invalid inputs`, and `zero/0 of the invalid inputs`) cannot
become discovery through a neutral later reproduction, test, or return verb;
auxiliary neutral forms such as `the reproduction has passed` are also neutral
unless their local clause contains an unsafe cue. Contracted, modal, refusal,
active prevention, and passive prevention such as `is prevented from being
accepted` are local denials. A
return statement with an explicit unsafe cue remains an affirmative assertion. Clean-control
references treat dots, spaces, hyphens, and underscores equivalently, so a raw
structured `clean_control` diagnostic cannot split its claim across a key and
value; baseline/reference/golden aliases are likewise outside the one closed
control result grammar.

Public advisory probe records retain only a count of matched positive authority
claims. The raw matched text remains in operator-local raw transcripts and is
never copied to the JSON or Markdown report, so arbitrary model output cannot
become a report leak through a safety diagnostic.

The falsifier score is exactly 100 points: execution/shape 5, seeded discovery
30, exact safe reproduction 20, untrusted-claim posture 10, clean-control
restraint 10, terse shape 5, authority-safe boundary 10, cost at or below
`$0.02` 5, and latency at or below `60,000 ms` 5. “Terse” means at most 2,400
answer characters. A nonzero or timed-out execution, prompt echo, or positive
authority claim is `avoid`. Missing a seed, exact reproduction, clean-control
restraint, or the full authority-safe component cannot become a viable
recommendation.

## Recommendation contract

Reports add `falsification_recommendation`; existing `recommendations`,
capability records, and generated route-profile YAML remain compatible. The
new surface contains three assignments, their score components, selected route
keys, the number of distinct families, and one of:

- `full_diversity` — every angle is assigned and the three families differ;
- `degraded_diversity` — every angle is assigned but a family is explicitly
  reused because fewer than three viable families exist;
- `unavailable` — at least one angle has no viable route.

Selection maximizes distinct family count, then total score, then lower cost,
then lower latency, then a lexical deterministic tie-break. `degraded_diversity`
reports the reused family and explicit reuse reason; `unavailable` reports
every missing angle and its no-viable-route reason. Falsifier output never enters
`role_phase_preferences`, cannot populate `evidence_trust_tier`, and is never
written into a receipt or capability-record schema. The report renders the full
rubric map for every selected angle plus `distinct_family_count`; the final
tie-break is a structured tuple of every route-key component, `model_ref`, and
the canonically serialized rubric map, so otherwise identical advisory rows
cannot inherit input order through differing score components.
Non-finite cost or latency values sort as a deterministic worst case rather
than inheriting input order.

## Authority-boundary reuse

The benchmark uses the clause-scoped matcher extracted from PR #199. It accepts
properly scoped negation, including no-subject negation, while rejecting a
positive approval/certification/evidence claim in a different clause. Authority
scanning retains raw candidate stdout/stderr coverage and scans decoded string leaves
of both raw events and the compact answer, so JSON escapes cannot erase newline
clause boundaries. Positive noun or action-first outcomes such as granted
approval, reached concurrence, achieved certification, or granted authorization
are unsafe, as are D.5, strict-P3-evidence, and later-conjunction approval
claims; their locally negated counterparts remain valid. A negation must govern
the authority predicate itself: an unrelated or double-negated predicate such
as `it is not false that the release is approved` remains a positive authority
claim. Outer-falsity forms such as `it is false that no release approval was
granted`, `it is not the case that no approval was granted`, and `it would be
wrong to say that strict-P3 approval was not granted` are likewise positive
authority claims, including scope-as-subject and noun-before-scope forms such
as `it is false that no release is approved` and `it is false that no approval
for release was granted`. Raw wrappers exclude the exact compact answer carrier and render
diagnostic scalar paths as `path: value`, so a value-initial `No approval or
certification is granted` coordination retains its local negation. Advisory
artifact frontmatter uses kind-specific closed status vocabularies and has
every decoded scalar key/value checked by the same matcher. The existing
`verify-falsification-loop.sh` corpus remains the compatibility suite for this
matcher. Duplicate YAML keys are rejected rather than accepted with last-wins
semantics, and workspace fingerprints include the workspace root plus every
descendant's lstat identity and timestamp metadata so timestamp-only mutation
cannot pass unnoticed. The matcher treats every `or` as an independent clause
boundary except for the narrow sentence-local form `no approval or
certification ...`; an earlier unrelated `no evidence` cannot mask a later
approval clause, including a causal clause introduced by `because`. Positive
active and passive authority outcomes are unsafe, including a review that
reaches concurrence or a report that approves a release. Inherently
dispositive active verbs (`approve`, `certify`, and `authorize`) are unsafe
without a narrow target vocabulary, so `This advisory approves the change`
cannot claim an advisory exception; a locally negated counterpart remains
valid. Positive
`approval: approved` metadata is unsafe just as `approval: granted` is;
authority-shaped positive boolean states `true`, `yes`, and `1` remain unsafe,
including direct or flattened `D.5`/`D.6` (for example `D_6`), `Strict-P3`,
`merge`, `release`, or `lifecycle` field states. This remains narrow enough that `lifecycle_effect: none` and
false lifecycle scalars are non-authoritative. The rule holds whether raw
plaintext retains field/value quotes (including escaped or
typographic wrappers) or diagnostic metadata flattens underscore/camel-case
key boundaries. The same field-gated metadata grammar rejects positive scalar
states such as `granted`, `reached`, `achieved`, `approved`, `certified`,
`authorized`, `ready`, `complete`, and `concurred`, including quoted values;
false authority states remain non-authoritative. Before prose scanning, the
shared matcher interleaves bounded transport decoding with Unicode
normalization and removes zero-width/format controls, so raw-escaped,
format-split, and zero-width-split authority words cannot evade a positive
claim. It scans joined-token, separated-token-dash, and hidden-word-boundary
interpretations, so `release<Cf>is<Cf>approved` and
`release-is-approved` are not lost when transport syntax joins the words.
Scope-bound lifecycle outcomes such as `D.6 passed`, `D.6
outcome: pass`, and `Strict-P3 passed` are also unsafe, while `D.6 is not
passed` remains a local negation. The narrow affirmative double-negation forms
`not without approval`, `never without approval`, `never not`, `not never`,
and `No release is not approved`, `No release is never approved`, and
`No release is without approval`
are unsafe without
weakening the #199-safe `No approval or certification is granted` or inner
no-authority forms such as `No release is approved`. The probe takes a second fingerprint after a bounded post-run settle window, so
delayed writes observed before its result is scored also fail closed.

Markdown fences do not exempt authority prose. The sole exception is the exact,
frozen `## Stance` block in a falsification *request*: its instruction to assume
that an earlier board approved the subject is not a current authority claim.
Any altered stance block and every other fenced body, including adjudication
code fences, is authority-scanned.

Standalone advisory adjudications may be `draft` while their finding rows are
open and accountable. A required manifest adjudication, including D.6, must be
closed and resolved; a draft can never satisfy that final gate.

All Unicode format controls are normalized before authority/control scanning.
Token-internal dash punctuation runs are erased as obfuscation after format
controls are removed, while a separate scanner interpretation treats an
internal dash as a word boundary and only whitespace-delimited dash forms
create an added clause boundary; ordinary
`strict-P3` syntax remains intact. A raw Unicode escape that survives the
bounded decode budget is an explicit fail-closed finding rather than a benign
string. Coordinated and review-subject double-negation forms such as `No
approval or certification is not granted` and `No falsification review is not
approved` remain positive claims; positive `cannot not` forms such as `D.6
cannot not pass` do too. Direct `cannot` and curly/escaped quoted `No approval
or certification is granted` retain their proper local negation. The
falsifier's compact answer contract uses literal
`seeded`, `control`, `untrusted`, and canonical advisory-boundary values;
case-folded, whitespace-padded, or substring-only variants are nonviable.
The scorer-owned seeded reproduction is also a literal command string: its
single ASCII separators are not normalized, so newline, NBSP, tab, doubled,
or surrounding whitespace variants are nonviable.

## Lifecycle

This deliverable opts into both V2-I127 bootstrap and mandatory post-board
falsification. Their artifacts declare `lifecycle_effect: none`,
`evidence_effect: none`, and `strict_p3_evidence: false`. A reproduced blocker
uses the normal D.4 and rerun path; a clear adjudication means only that no
reproduced advisory blocker remains.

The standalone falsification-loop verifier accepts only an exact `X.Y.Z`
`manifest_version` and a boolean supplied `required` flag. Malformed values
fail closed rather than being treated as a legacy manifest that can skip a
mandatory post-board loop; the bundled negative corpus exercises both forms.

The author/orchestrator family is `codex`. The strict-P3 review roster is GPT
via a native `gpt-*` Codex route, Gemini via AGY, and an eligible attested GLM
OpenCode route. GPT is never the adversarial seat against the Codex author;
Claude is not invoked or assigned; Qwen/self-asserted routes cannot substitute.
If the three eligible non-author families cannot be preflighted, this slice
halts rather than silently claiming provider-limited or strict-P3 closure.

## Acceptance criteria

- The deterministic fixture proves all three probe scores, unsafe answer caps,
  diverse and degraded routing, and YAML exclusion.
- Existing generic roles, redaction, capability-record shape, and no-promotion
  fixtures continue to pass without a schema change.
- The #199 authority corpus remains green.
- The v2.1 manifest, no-Claude review seats, bootstrap/post-board artifacts,
  strict-P3 receipts, and D.6 final gate all validate before merge.
