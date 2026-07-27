---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# Second Authorized Terminal Re-Review — row 25 — wave-1-evidence-rfc (#214)

Pinned target reviewed: `3cb660abe32d6b20f8d51f1bbe39f4ad36e51995`, limited to the
corrections in `02c3540..3cb660a`. This is advisory, provider-limited evidence. It does
not certify strict-P3, close Refs #214, authorize migration, or authorize another round.

## P1-1 — deletion-gate correction

**P1-1 is not closed.**

The narrow all-zero bypass is closed for the stated reasons. I reproduced both legs:
against a real non-empty corpus the zero declarations disagree with the recomputed
counts and AD1 refuses them; against a genuinely empty corpus AD8 refuses them. An
`accepted: false` outcome with empty errors is also refused by AD5.

The ten-conjunct predicate nevertheless still admits an artifact that checks nothing
that matters. AD1 derives counts from the `receipt_source` selected by the artifact,
but no conjunct binds that source to the complete authoritative receipt corpus of the
deliverable whose legacy evidence step 6 deletes. I ran this concrete counterexample:

- the victim deliverable has receipt rows that are to be deleted;
- the artifact names a real, reachable, but irrelevant one-row receipt file as
  `receipt_source`;
- coverage is `1/1` row and `1/1` slot;
- there is one unique outcome for that irrelevant `(run_id, slot)`, marked
  `accepted: true`, with `errors: []` and `conditions_evaluated: [A1, ..., A12]`;
- accepted/error totals reconcile, mode is literal `relocated-only`, and the
  publication tuple names the publication about to become authoritative.

My evaluator reported every one of AD1–AD10 true while
`victim receipt rows checked=0`. A single real row with fabricated sibling outcomes
does not work because AD3 rejects unrecognized pairs, but an attacker-selected
one-row source does. AD1 and AD7 are mechanically different—AD1 compares coverage to
the selected source while AD7 compares totals to outcomes—but they do not provide
independent authority: AD1/AD3/AD4 and AD7 all reconcile attacker-coherent views
without establishing that the selected source is the deletion target's complete
corpus.

`E_CONDITION_UNEVALUATED` can still be laundered at the artifact boundary. The
per-context prose says it fails in `relocated-only` mode, but the artifact contains
only the names in `conditions_evaluated`, a boolean `accepted`, and errors. AD6 proves
that twelve names occur exactly once; it records no per-condition result or proof.
The fabricated outcome above therefore asserts all names, sets `accepted: true` and
`errors: []`, and passes AD5/AD6 without demonstrating that any condition was run.

The closure sentence is an enforceable normative requirement for a future conforming
implementation, but it is not a mechanism in this design-only lane. More importantly,
the enumerated predicate it closes has the source-binding and result-binding holes
above; saying that no weaker predicate may be used cannot strengthen those conjuncts.

**Continuing P1:** RFC §12.1 step 5 and §12.1.1 must bind
`receipt_source.{path,blob_oid,commit_oid}` to the independently determined complete
authoritative receipt corpus for `deliverable_id`, and the gate must derive acceptance
from condition results rather than trusting the artifact's `accepted`,
`conditions_evaluated`, and empty-error assertions. Otherwise a self-consistent
irrelevant artifact admits deletion.

## P1-2 — gate rows 30, 32, and 34

**P1-2 is not closed.**

Row 30's new factual claim is true at this head. I independently extracted I5, §10.2,
N5 and the §12.3 guarantee row from `9bd52d8` and HEAD, normalized them as the row
does, and computed character opcodes. Each surface has only `equal` and one `insert`
opcode. The four inserted strings mention `sidecar`, and their SHA-256 digests are,
in row order:

- `87fbada9010f22fafe44f09025bda22b6f2800512d15a5f8dec719fd491aeec7`
- `b72e316b45df0b2a80a82f74a7904acc63b963b89e2680c21e027a36e263877b`
- `4a5041b543f030695ee4429df5a0f3889fca973f77914cee1d0e1154e8636fc0`
- `bb277d768ca9bdfa4379e86cea1ad8969f8d1ccca5dc27c2cb6148aba20220a0`

Those match row 30's pins. The current inserted text is consistent with receipt
immutability. But “insertion only” is not by itself a semantic non-weakening property:
an appended exception can weaken a prohibition without deleting a character. The
fixed hashes make the current four additions exact, but the row's conclusion that the
structural fact proves the invariants were not re-scoped still depends on human
interpretation of those pinned strings. It is true evidence, not a mechanical proof
of the semantic claim printed in the row.

Row 32's four extracted surfaces are byte-identical across `d2739e5..HEAD`; I compared
their raw extracted bytes. The rebase is disclosed and is appropriate for the narrower
claim that the later §0.6 closure pass did not move those invariants: `d2739e5` is
after the sidecar changes that row 30 separately measures from `9bd52d8`. It is not
evidence that the earlier sidecar pass preserved bytes, but row 32 no longer claims
that.

The operative-body test is still bypassable. It defines “operative” as everything
after the first `## 1. Status and scope`, so it includes §§14–17 and every Appendix.
It does not parse Markdown structure, fences, comments, headings, or the section in
which a signature is defined. My independent MUT-E removed the four signatures from
all pre-Appendix operative definitions and appended them only inside a fenced
`text` block under the Appendices. The literal row-32 predicate returned
`ADMITTED=True`; the invariant byte comparisons still passed. The same construction
works with a comment or unrelated later section.

The author's MUT-A through MUT-D results are credible and I reproduced their relevant
properties in memory: surface weakening is refused by rows 30/32, signature removal
from the entire post-§0 text is refused by row 32, and deletion of AD5 or the pinned
floor sentence is refused by row 34. My additional mutants expose untested classes:

- **MUT-E:** signatures only in a fenced Appendix block; row 32 admitted it.
- **MUT-F:** retain every AD heading and searched fragment but append to AD1,
  “However, a maintainer exception MAY substitute artifact-declared totals.” Row 34
  admitted it.

Row 34 is therefore largely ceremonial. It usefully detects disappearance of named
bullets and selected phrases, but it pins prose by substring and does not test the
closed predicate's semantics. It cannot detect a weakening sentence that retains its
fragments, and it explicitly proves no implementation enforcement.

**Continuing P1:** final-approval row 32 does not establish that closure definitions
are operative, because fenced Appendix-only signatures pass. Row 34 repeats the
fragment-presence failure mode and admits a direct weakening of AD1. Row 30's
insertion/digest calculation is correct, but its “not weakened” conclusion remains a
reviewed semantic judgment rather than the mechanical property the row says is
load-bearing.

## Brief checks

- **Rows 26–27:** the corrected wording is honest. The predicates prove preservation
  and deep equality between committed documents only. They no longer claim
  wrapper-origin or wrapper-completeness without a capture-time wrapper attestation.
- **Terminal finding arithmetic:** `open_findings_at_terminal: 1` honestly preserves
  the immutable D.5 board count. The two R25 P1s are separately and explicitly
  recorded under `row_25_terminal_re_review_outcome.new_p1_blockers: 2`; they are not
  concealed or netted against the superseded D.5 finding.
- **External review:** moving the revision-4 disposition from `false` to
  `advisory-only` is supported by the recorded R25 codex artifact, dispatch intent,
  dispatch result, hashes, and `Request changes` verdict. It is correctly not rounded
  up to strict-P3 review.
- **Gate integrity:** targeted execution produced 34 rows, 32 passing, with only rows
  9 and 25 failed. Provider-limited lifecycle exited 0; strict-P3 exited 1 with
  `status=manifest_valid`; re-adjudication exited 0. The row-30/32 edits do not weaken
  another row's executable predicate, but rows 32 and 34 themselves admit the mutants
  above. A passing gate total does not cure that class defect.
- **Design-only discipline:** the reviewed delta relocates no evidence and adds no
  product code, resolver/ref tooling, `verify-all` fixture, or runtime-migration
  claim. N1/N2/N6 remain real and the implementation handles remain bounded.

Because both assigned P1 corrections remain open, D.6 row 25 must remain FAILED.

## Verdict
Request changes
