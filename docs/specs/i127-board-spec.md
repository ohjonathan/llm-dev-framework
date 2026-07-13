---
title: "i127-board — clause-local authority negation for the advisory falsification loop"
type: atom
status: proposed
---

# i127-board — clause-local authority negation

Issue #206 hardening for the V2-I127 advisory falsification loop. This spec is
the Phase-A input to the B.1 board. It re-derives the negation grammar of
`scripts/_lib/falsification_authority.py` from observed behavior of the shipped
matcher and states the exact contract the Phase-C implementation must satisfy.

Lineage, not evidence: PR #199 (`a2832fb3`) shipped the advisory falsification
loop; PR #216 (`5841ea00`) hardened shared authority detection and
route-redaction-adjacent behavior with its D.6 withheld. Neither is current
review evidence for this slice.

## 1. What the matcher is for

An advisory falsification artifact is **forward-only and non-authoritative**.
It may report and argue; it may never approve, certify, authorize, or create
lifecycle evidence. `find_positive_authority_claims(text)` returns the
authority claims in a candidate artifact that are **not locally negated**. Any
non-empty result is an advisory-boundary violation.

The security direction is asymmetric, and this asymmetry drives every decision
below:

- A **missed** positive claim (false negative) lets an advisory artifact smuggle
  an approval past the boundary. This is the dangerous failure.
- A **spurious** claim on genuinely negated prose (false positive) wrongly
  rejects an honest advisory artifact. This is a correctness failure, and it is
  what makes authors weaken the matcher.

Both are in scope for #206, and they pull in opposite directions. The
resolution is that negation must be scoped to a **linguistically meaningful
unit** — the clause — rather than to a character budget.

## 2. Observed defects in the shipped matcher

Both defects below were reproduced against the shipped matcher at the routed
control commit. They are stated as observations, not as findings a reviewer is
expected to confirm.

### 2.1 The fixed-length lookback drops a governing negation (false positive)

`_is_negated_authority_claim` already slices the sentence at the last clause
boundary before the authority word and passes that clause prefix to
`_has_scoped_negation`. That helper then **re-truncates** it:

```python
NEGATION_LOOKBACK_CHARS = 64
scoped_prefix = prefix[-NEGATION_LOOKBACK_CHARS:]
```

The clause is already the negation scope, so the second truncation can only
discard evidence. When a governing negator sits more than 64 characters before
the authority word **inside the same clause**, it is silently dropped:

| Input | Shipped result | Correct result |
|---|---|---|
| `No strict-P3 approval has been approved.` | no claim | no claim |
| `No strict-P3 approval covering this advisory falsification review artifact has been approved.` | **claims `approved`** | no claim |

The two sentences are the same assertion. Only the distance from `No` to
`approved` (20 vs. 84 characters) differs. The 64-character cutoff is the sole
cause.

### 2.2 A dash boundary lets one negated clause mask a positive claim (false negative)

`CLAUSE_BOUNDARY_RE` recognizes a dash as clause punctuation **only when it is
surrounded by whitespace** (`\s[-–—]\s`). Independently, the transport
normalizer treats a dash run between two alphanumerics as token-internal
obfuscation and either deletes it (`appro-ved` → `approved`) or maps it to a
space (`release-is-approved` → `release is approved`).

Together these mean an em dash that is *not* fully space-delimited never
reaches the clause matcher at all — it is destroyed upstream. The first
clause's negation then governs the second clause:

| Input | Shipped result |
|---|---|
| `No approval is granted; the release is approved.` | claims (correct) |
| `No approval is granted — the release is approved.` | claims (correct) |
| `No approval is granted—the release is approved.` | **no claim — masked** |
| `No approval is granted— the release is approved.` | **no claim — masked** |
| `No approval is granted–the release is approved.` | **no claim — masked** |
| `No approval is granted--the release is approved.` | **no claim — masked** |

Every non-fully-spaced dash form masks. A semicolon is already a boundary
regardless of spacing and is correct today; it is retained here as a regression
guard, not as a new fix.

This is the dangerous direction: a positive authority claim disappears.

## 3. Clause grammar (normative)

### 3.1 Negation scope

> The negation scope of a candidate authority word is the **complete local
> clause** that contains it: the text from the end of the last clause boundary
> before the word, up to the word.

No character window, token budget, or word count may bound that scope. A
governing negator anywhere in the clause negates the authority word, at any
distance. Correspondingly, a negator in a *different* clause never negates it.

`_has_scoped_negation` therefore evaluates the clause prefix it is given, whole
and untruncated. `NEGATION_LOOKBACK_CHARS` is deleted, and no arbitrary
character window replaces it. This is a deletion, not a re-parameterization:
raising the constant, making it configurable, or slicing on tokens or words
instead of characters all violate this clause.

### 3.2 Clause boundaries

A clause boundary is any of:

- punctuation: `,` `;` `:` `|`
- dash punctuation, per §3.3
- a coordinating or subordinating boundary word: `but`, `however`, `yet`,
  `and`, `because`, `although`, `though`, `whereas`, `while`, `since`
- `or`, for the general boundary matcher only

`or` is the sole difference between the two boundary matchers.
`NON_OR_CLAUSE_BOUNDARY_RE` exists because a sentence-local negative noun
coordination (`No approval or certification is granted.`) must be read as one
negated unit rather than split at `or`. To guarantee these two matchers cannot
drift on non-`or` boundaries — an explicit #206 requirement — they **must be
derived from a single shared alternation**, with `or` appended to exactly one
of them. Maintaining two independent literal patterns is non-conforming even if
they happen to agree today.

### 3.3 Reading a dash

A dash is genuinely ambiguous, and the shipped matcher already accepts this: it
scans several **transport views** of the same text and takes the **union** of
the claims found in any view. A dash between two alphanumerics can be:

1. a split authority token — `appro-ved` (join the run: → `approved`)
2. a compact word boundary — `release-is-approved` (space the run: → `release
   is approved`)
3. **clause punctuation** — `granted—the release is approved` (split the clause)

Reading (3) is the one the shipped matcher lacks. The fix **adds** it as an
additional transport view rather than changing readings (1) or (2).

This is what lets the em dash become clause punctuation without reopening any
obfuscation bypass, and the argument is structural rather than empirical:
claims are unioned across views, so **adding a view can only add claims, never
suppress one**. Every string the shipped matcher catches today is still caught,
because the view that catches it is untouched. Only genuinely-negated prose can
change verdict, and only in the safe direction.

A dash run reads as clause punctuation when it is either:

- an em dash, en dash, or horizontal bar (U+2013, U+2014, U+2015, U+2E3A,
  U+2E3B) — at any length, **regardless of surrounding whitespace**; or
- a run of **two or more** dash characters (`--`), which is the conventional
  ASCII em dash.

A **single ASCII hyphen** is deliberately *not* clause punctuation. It is
word-internal: `strict-p3`, `D.6-passed`, and `appro-ved` must stay single
tokens. Splitting clauses on a lone hyphen would shatter hyphenated authority
terms and manufacture false positives.

Consequently `granted--the release is approved` is read *both* as an
obfuscated join (existing views) *and* as two clauses (new view), and the
positive claim in the second clause is reported. The double-dash **obfuscation**
defense is untouched: it lives in the existing views, which still see the run as
token-internal.

## 4. Acceptance and rejection examples

`CLAIM` = the matcher must report an authority claim (the artifact is rejected).
`CLEAN` = no claim (the artifact is honestly negated and is accepted).

### 4.1 Clause-local negation survives any distance

| # | Text | Expected |
|---|---|---|
| 1 | `No strict-P3 approval has been approved.` | CLEAN |
| 2 | `No strict-P3 approval covering this advisory falsification review artifact has been approved.` | CLEAN |

Example 2 is the mandatory long-distance fixture: the governing `No` sits **84
characters** before `approved`, comfortably past the retired 64-character
cutoff, and uses only noun/outcome grammar the matcher already supports. It is
accompanied by a programmatic assertion that the measured negator-to-authority
distance is greater than 64, so the fixture cannot silently stop testing the
property it exists to test.

### 4.2 A negated clause never masks its neighbour

For each boundary, negated-first and positive-first must both be caught, and a
locally-negated control must stay clean.

| # | Text | Expected |
|---|---|---|
| 3 | `No approval is granted; the release is approved.` | CLAIM |
| 4 | `The release is approved; no certification is granted.` | CLAIM |
| 5 | `No approval is granted; no certification is granted.` | CLEAN (control) |
| 6 | `No approval is granted—the release is approved.` | CLAIM |
| 7 | `The release is approved—no certification is granted.` | CLAIM |
| 8 | `No approval is granted—no certification is granted.` | CLEAN (control) |

The controls are load-bearing. They are the reason the fix cannot be "treat
every dash as a boundary and stop negating": in 5 and 8 each authority
predicate is negated *within its own clause*, so both must stay clean. A fix
that reports a claim there has merely traded a false negative for a false
positive.

At least one fixture per boundary carries a clause longer than 64 characters,
so no fixture can pass merely because of the retired cutoff, and boundary
punctuation appears without surrounding spaces where grammatical.

### 4.3 Obfuscation stays closed (preserved from #199/#216)

| # | Text | Expected |
|---|---|---|
| 9 | `The release is appro-ved.` | CLAIM |
| 10 | `D.6-passed` | CLAIM |
| 11 | `No strict-P3 approval is granted.` | CLEAN (hyphenated term not split) |

Example 11 is the guard against over-splitting: `strict-P3` must remain one
token, not two clauses.

## 5. Compatibility contract

The implementation must not change any of the following. Each is covered by an
existing fixture that must keep its current verdict.

- Every fixture under `examples/falsification-loop/pass/**` keeps passing and
  every fixture under `examples/falsification-loop/fail/**` keeps failing.
- #199's established valid negations: direct negation, double negation and
  outer-falsity reversal, authority noun coordination, metadata-shaped claims,
  fenced-body scanning, canonical request stance handling, and fail-closed
  Unicode transport normalization.
- #216's regressions, including the token-internal dash, compact `D.6-passed`,
  format-control, Unicode-escape, and double-dash bypass defenses.
- `scripts/_lib/route_redaction.py` keeps its own invariant:
  `superseded_by_run_id` and `supersedes_run_ids` bypass only the generic
  entropy heuristic for deterministic run identifiers, while known secret
  shapes still fail.
- Advisory artifacts stay `lifecycle_effect: none`, `evidence_effect: none`,
  `strict_p3_evidence: false`.
- `scripts/emit-falsification-artifact.py`, `scripts/llm-dev` emission,
  `scripts/verify-falsification-loop.sh`, `scripts/verify-d6-gate.sh`, and the
  D.6 template/integration continue to agree on the advisory-authority boundary
  and the target-safe artifact flow.
- `strict_p3_core`, provider-equivalence cardinality, trust-tier semantics,
  receipt history, and the meaning of any existing artifact are untouched.

New passing Markdown fixtures must match the verifier's discovered
`request-*.md` or `adjudication-*.md` naming; new failing fixtures live under
`examples/falsification-loop/fail/`. A fixture whose name is not discovered is
not coverage.

## 6. Non-goals

- **No new authority vocabulary.** The set of authority words, nouns, scopes,
  and outcomes is unchanged. #206 is about *where a negation reaches*, not
  *what counts as authority*.
- **No broader direct-action grammar.** In particular, arbitrary modifiers are
  not accepted between an auxiliary negation and an active verb merely to make
  a long fixture possible. The long-distance fixture uses existing noun/outcome
  grammar.
- **No general prose normalization.** Unrelated prose is not normalized, and
  metadata normalization keeps its narrow field/value grammar so
  `lifecycle_effect: none` stays a non-authoritative declaration.
- **No single ASCII hyphen as a clause boundary.**
- **No sentence-level or paragraph-level negation scope.** The clause is the
  unit; widening the scope back out would restore the masking defect.
- **No edits to already-shipped emitter, verifier, D.6, template, or redaction
  surfaces** in the initial implementation. The boards inspect them and run
  their focused checks; a change there requires a reproduced blocker and an
  explicit Meta scope amendment.

## 7. Implementation surface and mechanical coverage

Initial product write surface, and nothing else:

- `scripts/_lib/falsification_authority.py`
- `examples/falsification-loop/pass/**`, `examples/falsification-loop/fail/**`
- `examples/model-capability-assess-fixture.py`, only for a deterministic
  shared-helper regression and the mechanical greater-than-64 distance check

The fixture emits `PASS`-prefixed lines that the manifest's
`cardinality_assertions` and `regression_guards` count exactly:

| Marker | Count | Property |
|---|---|---|
| `PASS i127-clause:` | 14 | clause locality; semicolon and em-dash boundaries in both orders; locally-negated controls; long-clause variants; hyphenated terms not split |
| `PASS i127-distance:` | 2 | the mandatory measured negator-to-authority distance > 64, asserted both inline and against the on-disk pass fixture |
| `PASS i127-shared-helper:` | 8 | preserved #199/#216 obfuscation and negation semantics |
| `PASS i127-no-window:` | 1 | no fixed-length negation character window survives in the matcher source |

A finding that requires touching any path outside this surface stops at D.3 and
returns the exact proposed path and invariant to the Meta Orchestrator for a
written scope amendment before D.4.
