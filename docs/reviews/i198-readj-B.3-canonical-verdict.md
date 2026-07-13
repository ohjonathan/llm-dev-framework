---
id: i198-readj-B.3-canonical-verdict
type: review
status: completed
deliverable_id: i198-readj
phase: B.3
role: meta-consolidator
family: codex
round: 1
---

# i198-readj — B.3 Canonical Verdict, Round 1

## Verdict

**B.1 Round 1 does not certify. Phase C does not open.** Preserve every
Round-1 byte and stop with `re_adjudication_blocked`. No Round 2, product fix,
fallback, D.2, D.5, post-board falsification, or D.6 is authorized.

The Round-1 tracker and full-SHA intents/prompts cited
`75a37e3fa5c3e73168758bc3a9e0901c82df6d84`, which is not a Git object. The
actual Phase-A charter commit is
`75a37e3f891e1595b8f86714754a14b291d7e06a`. The lifecycle operator reproduced
the mismatch with `git cat-file -t` (exit 128) and `git rev-parse 75a37e3f`
(exit 0). This invalidates the wave-level target binding even where a seat
independently resolved the short prefix to the real object.

This verdict is structural lifecycle adjudication by the excluded Codex
family. It is not a counted external seat and creates no review evidence.

## Mechanical adjudication

| Seat | Wrapper outcome | Strict `--require-complete` | Verdict | Round-1 disposition |
|---|---|---|---|---|
| Claude peer | completed, exit 0; receipt appended | exit 0 | `Request changes` | Mechanically valid seat, but not transferable because the wave intent/prompt binds a nonexistent full target |
| Gemini alignment via AGY | failed, exit 1; no receipt | exit 1, `result.status=failed` | F35-valid static artifact says `Request changes` | Not countable. The recorded `agy_dispatch_fatal_class: auth-unavailable` is itself false-positive product evidence, adjudicated below. |
| attested GLM adversarial | completed, exit 0; receipt and S6a sidecar appended | exit 1 under strict mode: R30-B rejects `artifact_source: worker_file` | `Approve` | Not countable in strict mode despite valid attestation and artifact shape |

The wrapper-generated Round-1 evidence is committed at `f8aded67`. The GLM
receipt's declarative `strict_p3_candidate: true` does not override the strict
verifier's R30-B rejection. Gemini's substantive stdout artifact does not
override its failed wrapper result. No fallback, substitution, or cardinality
waiver applies.

## Finding adjudication

### R1-F1 — nonexistent target citation (accepted, reproduced, blocking Round 1)

Claude and Gemini independently identified the same new-lifecycle defect. The
operator reproduced it exactly. Correct only new control artifacts, freeze the
real correction commit, and use new round-suffixed evidence paths. Never edit
the hash-bound Round-1 prompts, intents, results, verdicts, captures, receipts,
or sidecar.

### R1-F2 — delta table omitted two GPT-only commits (accepted, non-product)

The operator reproduced that `20270846` and `7525c6cd` touched governed shared
files but were absent from the table. Bounded diffs confine their behavior to
the GPT branch/capability guard, so they do not affect any AGY invariant. The
charter now names them and makes the completeness boundary explicit.

### R1-F3 — forbidden list omitted ten governed read-only paths (accepted as defense in depth)

The allowlist and blob-equality gates already rejected writes, so this was not
a scope hole. The new manifest nevertheless lists every governed path
explicitly as forbidden to align intent and mechanics.

### R1-F4 — transported review prose is admitted as startup diagnostics (accepted, reproduced input-provenance/spec-completeness blocker)

Gemini returned a complete F35 review on stdout and empty stderr, but AGY
exited 1. Its wrapper log shows startup auth failures followed by ordered
recovery and a completed response stream:

- line 61: `ChainedAuth: authenticated via keyring`;
- line 74: `Print mode: silent auth succeeded`;
- line 320: `Stream completed ... clearing ResponsePending`.

The operator ran the shipped classifier directly on the exact preserved
captures:

```text
agy_classify_streams <raw> <stderr> <log>  => auth-unavailable, rc 0
agy_classify_log_text "$(cat <log>)"       => no class, rc 1
agy_text_matches_auth_unavailable <raw>    => rc 0
agy_log_auth_recovered_after_failure <log> => rc 0
```

The raw stdout's only matches to the auth pattern are lines 36–37 of the
completed review table, where the reviewer discusses the literal issue terms
`auth unavailable` and `auth-unavailable`. They are transported model output,
not AGY startup diagnostics. Therefore the wrapper's recorded fatal class is
derived from model-authored review prose even though the AGY log recovered,
stderr is empty, and the response stream completed.

This does **not** show a literal violation of numbered invariants 4 or 5. Once
raw stdout is admitted as startup-diagnostic input, the phrases are
auth-shaped: listener > sandbox > auth precedence remains correct, and auth
remediation is still emitted only for a matched auth pattern. The reproduced
gap is instead one step earlier, at input provenance and specification
completeness. The shipped wrapper feeds a mixed-purpose stream containing the
review artifact into a classifier whose issue-198 documentation and fixtures
do not delimit transported model content from substrate diagnostics. Ordinary
discussion of the classifier's own vocabulary can consequently turn a
recovered, completed review into a fatal dispatch result.

That gap remains in this charter's scope through its explicit issue-198
documentation/fixture accuracy-and-completeness boundary and is adjacent to
the promised classification/remediation behavior. The Gemini seat stays
uncountable because its wrapper exit is 1 regardless; the blocker is the
unspecified provenance boundary that produced that exit, not a claim that the
seat completed or that literal precedence/matching is wrong.

### GLM non-blocking history-base observation (accepted clarification)

The historical issue-198 manifest changed during later AGY maintenance before
this slice. The charter now states that byte immutability begins at the routed
control commit. The re-adjudication still reviews the maintenance delta and
does not rewrite any historical byte.

## Shipped-surface disposition

The focused fixtures are green and the external seats did not identify this
case, but the lifecycle operator reproduced R1-F4 directly from the governed
wrapper's own fresh Round-1 capture. A green fixture cannot override a missing
provenance case. R1-F4 is in the shipped product surface and falls within the
charter's issue-198 documentation/fixture accuracy-and-completeness scope. It
is adjacent to classification/remediation, but it does not establish that the
literal precedence order or matched-pattern remediation behavior is wrong.

The kickoff forbids product repair in this evidence-only slice. It also says a
reproduced shipped-surface blocker outranks provider-limited disposition. The
wrong target citation and GLM R30-B source mismatch remain separately preserved
new-lifecycle defects, but neither changes the terminal class.

Round 2 does not open. Any future remediation requires an explicit scope
amendment, a product/fixture change in a separately authorized slice, and then
a wholly fresh re-adjudication.

Exact disposition:

`i198-readj: re_adjudication_blocked; strict P3 not certified; shipped-surface blocker preserved; historical gated record preserved; #198 remains open; remediation scope amendment required`
