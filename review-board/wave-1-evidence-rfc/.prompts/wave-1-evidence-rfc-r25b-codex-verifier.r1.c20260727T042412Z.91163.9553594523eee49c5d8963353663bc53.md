# SECOND AUTHORIZED TERMINAL RE-REVIEW — row 25 — wave-1-evidence-rfc (#214)

You are the **codex** family in the **verifier** role. This is the **second** exceptional re-review
authorized beyond the three-round ceiling, granted by the maintainer on **2026-07-27** after the first
one returned `Request changes`. `evidence_cap: direct-run`. You have your own private detached worktree.

**Pinned immutable target:** `3cb660abe32d6b20f8d51f1bbe39f4ad36e51995`
**The prior seat's verdict was `Request changes` against:** `02c354017ce25c0e1bbf22ae0558475bdf7df4c0`
**The delta you must review:** `git diff 02c3540 3cb660a` — the corrections to its two new P1 blockers.

## The authorization and its exact scope

The maintainer authorized **one further seat, reviewing only the two new P1 blockers** raised by the
prior terminal re-review, and the corrections made to them. Your verdict decides whether D.6 row 25 can
move from FAILED to PASSED. A `Request changes`, or any new blocker, leaves it FAILED — **and that is a
completely legitimate outcome.** There is no automatic round after you.

**Explicitly out of scope, already settled, do not relitigate:** the original A12 fast-forward blocker.
The prior seat ruled it **superseded**, confirmed the §4.6 retraction complete and internally consistent,
and confirmed the cutoff-unspecifiability reasoning **sound** after searching for an overlooked in-repo
witness. Do not reopen it. If you believe that ruling was wrong, say so in one paragraph and move on —
it is not your assignment and cannot be your blocker.

**This certifies nothing.** strict-P3 remains HELD (`verify-lifecycle --mode strict-p3` exits 1 with
`manifest_valid`), #214 remains open, the lane remains design-only, and your verdict authorizes no
further round.

## ATTACK PROPERTIES, NOT PROSE — read this twice

**Four consecutive review passes on this wave have each found a real defect in the previous pass's fix,
and the last three were defects in *reasoning* rather than in code.** The failure mode is specific and
recurring: an author (or a reviewer, including the meta-orchestrator) asserts a property, gestures at
evidence that is consistent with the property, and never actually tests it.

Two concrete instances you should treat as calibration:
- The prior seat's own P1-2 was that gate rows 30/32 tested **substring presence** and called it
  byte-identity. A weakening sentence appended to each surface, with the searched fragments retained,
  passed both rows.
- The meta-orchestrator separately "confirmed" row 30's byte-identity using a fragment-presence grep,
  then attempted an extraction that returned the **empty-string digest for both revisions** and proved
  nothing. That confirmation is recorded as unsound in `final-approval.md` and is **cited as
  corroboration nowhere**. Do not treat it as evidence, and do not repeat its method.

So: for every claim below, determine whether a **mechanism** enforces it or a **paragraph** asserts it.
Confirming that the text changed is not the assignment. **Construct the counterexample and run it.**
Do not soften a finding because this is terminal, and do not manufacture one to appear rigorous.

## P1-1 — is the deletion gate now actually closed?

The prior blocker: §12.1 step 5 / §12.1.1 admissibility checked only `rows_checked == rows_total`,
`slots_checked == slots_total`, a matching `ref_tip`, and zero error totals. An artifact declaring
`rows_total: 0, rows_checked: 0, slots_total: 0, slots_checked: 0`, empty `outcomes`, all-zero error
totals and the current `ref_tip` satisfied **every** normative equality while checking **no receipt
row** — and step 5 then admitted the commit that **deletes legacy evidence**. `accepted: false` with
empty errors was also unprohibited.

The claimed fix is a closed ten-conjunct predicate **AD1–AD10** in §12.1.1, with step 5 gating on the
conjunction by name, plus a closure clause that no weaker predicate may admit step 5 and that an
**unevaluatable** conjunct fails it. Summarised: AD1 totals recomputed from `receipt_source` rather than
believed; AD2 full sweep over derived totals; AD3 outcome `(run_id, slot)` set exactly equal to the
derived set with no duplicate pair; AD4 `len(outcomes) == slots_checked == slots_expected`; AD5 every
outcome `accepted: true` with `errors: []`; AD6 A1–A12 each exactly once per outcome; AD7 totals
reconciled to the outcomes; AD8 a non-zero coverage floor; AD9 literal `relocated-only` mode; AD10 the
authoritative publication.

**Your job:**
1. **Does the all-zero artifact now genuinely fail, and fail for a stated reason?** The author reports it
   is refused by AD1 against a real corpus and by AD8 against a genuinely empty one. Verify both legs.
2. **Find an artifact that still passes all ten conjuncts while checking nothing that matters.** This is
   the central question. Consider: a single real row with eleven fabricated sibling outcomes; a
   `receipt_source` that is itself attacker-chosen or empty; `slots_expected` derived from the same
   document it is meant to check; a corpus that is non-empty but irrelevant to the rows being deleted;
   satisfying AD6 with twelve `E_CONDITION_UNEVALUATED` dispositions.
3. **Is AD1 mechanically different from AD7, or do they share a source and only appear independent?**
   A conjunct that cannot fail when its siblings pass adds no strength.
4. **Can the per-context `E_CONDITION_UNEVALUATED` disposition still launder a tier-1 non-pass into an
   acceptance** through the AD5/AD6 interaction?
5. **Is the closure clause enforceable or aspirational?** "No weaker predicate may admit step 5" is a
   sentence. Does anything make it binding on an implementer?

## P1-2 — do rows 30, 32 and 34 test their asserted properties?

The prior blocker: rows 30 and 32 normalized whole documents and checked only that selected sentence
fragments appeared in both revisions, so a weakening sentence with the fragments retained passed.
**Additionally, row 30's literal byte-identity claim was FALSE** — `git diff 9bd52d8 HEAD` shows
additions to all four cited surfaces.

The claimed fix does two different things, and you must judge them separately:
- **Row 30's claim was withdrawn and replaced.** It now asserts each of the four surfaces at HEAD is the
  `9bd52d8` surface changed **by insertion only** — every character-level diff opcode `equal` or
  `insert`, so nothing present at `9bd52d8` was deleted or modified — with **exactly one** inserted run
  per surface, each mentioning `sidecar`, and the four runs pinned by sha256. RFC §0.6, which restated
  the false claim, is also corrected.
- **Row 32 kept byte-identity**, which the author says does hold across `d2739e5..HEAD`, and now proves
  it by extracting the four surfaces from both revisions and comparing bytes.
- Both now require their signatures in the **operative body**, with the whole of §0 excised.
- **New row 34** pins the AD1–AD10 text, and explicitly disclaims proving that any *implementation*
  enforces the predicate (design-only, N1/N2/N6).

**Your job:**
1. **Is the new row-30 claim TRUE at this head?** Independently compute it. Insertion-only is a real,
   checkable property — verify it rather than accepting the sha256 pins, and confirm the four pinned
   digests actually correspond to the inserted runs.
2. **Is "insertion only" strong enough to carry the weight §8.1 puts on it?** An insertion can weaken an
   invariant without deleting a byte — e.g. inserting "except where a maintainer exception applies"
   after a prohibition. If the new row 30 admits a semantically weakening pure insertion, say so
   plainly: the row would then be true but not load-bearing.
3. **Is row 32's byte-identity claim TRUE across `d2739e5..HEAD`?** Extract and compare. Note the author
   changed the base from `9bd52d8` to `d2739e5` — **check that this re-basing is not how the claim
   became true.** If byte-identity holds only because the base was moved past the commit that changed
   the bytes, the row is a tautology and that is a P1.
4. **Does the "operative body, §0 excised" excision actually work,** or can a signature be satisfied by
   text in an appendix, a fenced block, a comment, or a heading?
5. **Are rows 30/32/34 non-vacuous?** The author reports mutants MUT-A/MUT-B/MUT-C/MUT-D flip
   ADMITTED→REFUSED. Re-run them, and construct at least one mutant of your own that the author did not
   consider.
6. **Row 34 pins prose.** A row that checks the RFC still contains a paragraph is worth little. Say
   whether it earns its place or is ceremonial.

## Also verify, briefly

- **Rows 26–27 wording.** Now claim only preservation and agreement **between committed documents**,
  because the hash inventory and preserved files were committed together with no independent
  wrapper-owned attestation over the pre-copy bytes. Is that bound now honest and no longer overclaimed?
- **`open_findings_at_terminal` stays 1** with the stated reason that it counts the closed D.5 board
  record, so a superseded board finding cannot be netted against two new advisory ones. Is that
  arithmetic honest, or does it conceal the two new P1s?
- **`externally_reviewed` moved `false` → `advisory-only`.** Is that supported by evidence?
- **Gate integrity as a class.** 34 rows, 32 passing, rows 9 and 25 FAILED. A gate row that cannot fail
  is worse than an absent one. Did the row-30/32 corrections weaken any other row?
- **Design-only discipline.** No evidence file relocated, no product code, no resolver or ref tooling, no
  `verify-all` fixture, no runtime-migration claim, non-goals still real, handles still bounded.

## Do NOT run the full suite

`bash scripts/verify-all.sh` is not your job — it runs later at the final published head, and it costs
15+ minutes without informing your verdict. Useful targeted commands:

```
bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md
bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode provider-limited-fallback
bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode strict-p3
bash scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml
```

Expect, respectively: **1** naming rows 9 and 25 only; **0**; **1** (`manifest_valid`); **0**.

## Provider / certification posture

**ADVISORY, provider-limited, NOT strict-P3.** Author family is **claude**, excluded from every seat.
Two route-ready non-author families only; gemini/AGY is version-gated at 1.0.8 below the 1.1.1
certifying gate under a standing maintainer no-upgrade ruling, so the ≥3-family quorum is structurally
infeasible. `strict_p3_claim: false`. Your verdict does not certify this deliverable and does not close
#214.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-evidence-rfc/R25B-codex-verifier.md`

```
---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# Second Authorized Terminal Re-Review — row 25 — wave-1-evidence-rfc (#214)

<for P1-1 and P1-2 separately: state whether the correction closes the blocker, and show the
counterexample you ran; then the brief items; then any new P1/P2 with section refs and a concrete
failure scenario>

## Verdict
Approve
```

All six F35 requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`,
`role`, `family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed`
regardless of verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading;
(6) the first non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation,
no backticks, **not inside a code fence** — exactly one of `Approve` | `Request changes` | `Reject` |
`Concur`. This repo's F35 predicate is fence-aware: a heading or verdict word inside a fenced block does
**not** satisfy it.

**State explicitly, for each of the two P1s, whether it is closed**, because D.6 row 25 will be updated
on that basis and nothing else. If either remains open, row 25 stays FAILED.

**Self-check before finishing:**

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-evidence-rfc/R25B-codex-verifier.md
```

Exit 0 = `verdict_shaped`; fix and re-run until 0. Also print the full review to stdout as a fallback.

## CRITICAL — do not delete your artifact

It is the deliverable. Leave it on disk; `review-board/` is untracked so it never appears in `git diff`.
Restore only **tracked** source files you mutate while testing, so `git diff 3cb660a -- ':!review-board'`
is empty. Deleting the artifact fails the dispatch as "expected artifact not produced" and wastes the
entire review — that has already happened once in this wave.

Never write a GitHub closing keyword followed by #214 anywhere in your artifact; reference it as
`Refs #214`. Closing keywords fire from PR bodies and commit messages, and backticks do not exempt them.
