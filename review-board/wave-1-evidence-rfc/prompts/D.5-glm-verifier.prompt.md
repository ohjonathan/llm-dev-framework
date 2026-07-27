# D.5 Verifier Review — wave-1-evidence-rfc (#214)

You are the **glm** family in the **verifier** role for phase **D.5** — the TERMINAL round of an advisory design review board.

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read or write `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. Do not modify
any tracked file. You have your own private worktree.

**Review target:** `0e8146d757b16d93950dde7462298abaebc12073` — **TERMINAL round (D.5). There is NO Round 4.**
**D.2 target:** `eee01b3` (direct parent) · **B.1 target:** `bcf3bbe` · **Wave base:** `4e3330cc8`
Delta to review: `git diff eee01b3 0e8146d` — ONE file, +721/-64. RFC is now ~2150 lines. Still DESIGN-ONLY.

## Round history

- **B.1** — both seats `Request changes`. Both independently found receipt->artifact laundering (codex via
  historical SHA-only lookup; glm via duplicate-content join).
- **D.2** — split: glm `Concur` (its B.1 P1 discharged; it retracted its own framing in three places);
  codex `Request changes` with two P1s.

**Because this is the terminal round, an unresolved P1 here does not get another correction cycle — it
closes the board with an open finding and a maintainer decision. Judge accordingly: be neither lenient nor
performatively harsh.**

## What changed, and the decisive question

### P1a — publisher-side laundering: G6 was **RETRACTED**, not fixed
codex showed a publisher can copy A's byte-identical blob to B's derived address and mint B's
descriptor/`aid`, with all three barriers and A1-A10 passing — because every barrier binds the
**descriptor**, which the publisher authors. The author **agrees, rebuts nothing**, walked the attack
condition-by-condition (A1-A10 all pass; A5 trivially because byte-identical bytes are ONE Git blob), and
replaced G6 with a bounded claim G6' whose operative sentence is:

> "Where two runs produced byte-identical bytes, this RFC **cannot prove** which run produced the bytes it
> serves. Identical-byte origin is **declared and cross-checked, never proven.**"

The author ALSO added a legacy anchor (§4.6 / A12) but states explicitly — in §4.4.1 — that **A11 and A12
pass for the attacker too** (A11 because equal recorded hashes are the attack's premise; A12 because
byte-identical artifacts are one Git object). The anchor's claimed scope is narrower: it removes
"publishing bytes that were never at that row's path" (concretely reachable via the 110-row empty-hash
class), rooted in a commit reachable from a declared product ref with `origin.legacy_path` forced to the
receipt's OWN recorded path — unforgeable because forging it requires rewriting the receipt the anchor is
compared against (fabrication, not substitution). §13.2 discloses that `native`-kind forward publication
has **no anchor at all**.

**THE DECISIVE QUESTION FOR THIS ROUND: is an honest retraction an acceptable disposition for P1a, or do
you hold that a design claiming to relocate lifecycle evidence MUST prove identical-byte origin?** Answer
it directly. If retraction suffices, say so and why. If it does not, say so plainly and accept that the
board closes with that finding open. Do not split the difference.

Verify while you are there: is the retraction complete and consistent (no surviving text still asserting
the strong property), is A11/A12's disclosed ineffectiveness against the attacker stated honestly, and is
the anchor's narrower claim actually true?

### P1b — forward occurrence uniqueness: contract specified (new §4.5)
- **U1** >=128-bit CSPRNG entropy in every `run_id`. Author reports the normal path conformant
  (`dispatch-family-review.sh:1466` -> `:6079`) but the **fallback path NOT** (`scripts/llm-dev:1295` has no
  nonce in `run_id` or `capture_id`, so `capture_id` cannot rescue it).
- **U2** declared uniqueness domain; incomplete enumeration is `E_DOMAIN_INCOMPLETE`, a typed abort, so GC
  state and ref-discovery gaps never pick a winner.
- **U3** collision refusal before receipt creation (`E_RUN_ID_REUSE`), re-checked at S2; never suffix,
  overwrite, or first-match.
- **U4** re-execution = NEW occurrence (fresh `run_id`, supersession via `superseded_by_run_id`);
  re-publication = SAME occurrence, idempotent, byte-identical descriptor required.
- **U5** concedes "A10 failing closed is not uniqueness" verbatim; §2.1/§10.2 now scope 353/353 and
  1743/1743 to bounded historical migration eligibility only.

Verify each clause is normative rather than aspirational, and that the U1 fallback-path non-conformance is
handled (blocked, not merely noted).

### Three findings the author self-reported that NEITHER seat raised — verify them
1. **A1-A10 were self-certifying on bytes**: A3 compared only against publisher-authored `content.hash`;
   nothing compared it to the receipt's own recorded sha256. Claimed fixed by A11.
2. **1059 of 1743 slot citations carry no receipt sha256 at all** (both dispatch slots lack the field;
   `transcript_or_log_sha256` is accepted by `verify-lifecycle.sh:2110` but present on 0/353 rows), so §2's
   earlier "path + its sha" statement was wrong.
3. **§5.2 drift quantified**: 42 citations over 15 paths do not hash-match at `HEAD`, plus 2 absent — which
   is why the anchor must search history and why §12.2 makes an unanchorable citation an eligibility
   failure. Fallback-row exclusion measured as currently vacuous (0/353), stated as a forward guard.

### Also
§11/§13.6/§15 H4/A.3: "truncated capture" -> "hygiene-bearing capture". §7.2's non-atomic procedure
labelled INFORMATIVE/non-normative and retained because §7.3 row 9 and §7.4 item 2 disclose the residual it
explains. glm's three B.1 retractions accepted and not re-litigated.

### Residual scope check
Confirm still design-only: no evidence file moved, no product code, no verifier change, no `verify-all`
fixture, non-goals still real, handles still bounded, no strict-P3 or shipped-runtime claim. Note there is
an untracked fixture temp dir `examples/.model-routing-opencode-nnetv3vv/` in the author's worktree — it is
residue from a killed fixture run, is NOT in the commit, and a cleanup `rm` was denied by the local
permission system. It is not part of the delta; confirm it is absent from the commit rather than treating it
as scope creep.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two route-ready non-author families; gemini/AGY is
version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer no-upgrade ruling, so the
>=3-family quorum is structurally infeasible. `strict_p3_claim: false`; certification HELD. Your verdict does
**not** certify this deliverable and approving a design milestone does not authorize implementation. Author
family is **claude**, excluded from every seat.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-evidence-rfc/D.5-glm-verifier.md`. If the sandbox rejects
   the write, do not abort — the stdout copy suffices.

```
---
phase: D.5
role: verifier
family: glm
deliverable_id: wave-1-evidence-rfc
status: completed
---

# D.5 Verifier Review — wave-1-evidence-rfc (#214)

<your direct answer on P1a's retraction; then P1b clause-by-clause; then the three self-reported findings;
then any remaining P1/P2 with section + failure scenario>

## Verdict
Concur
```

All six requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`, `role`,
`family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed` regardless of
verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading; (6) first
non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation, no backticks, not
fenced — exactly one of `Approve` | `Request changes` | `Reject` | `Concur`. "Approve with nits",
"VERDICT: Approve" and "Verified" are `shape_invalid` and do NOT count.

## CRITICAL — do NOT delete your review artifact

Your artifact is the deliverable. **Leave it on disk.** It lives under `review-board/`, which is untracked,
so it never appears in `git diff` and needs no cleanup. Any mutation-restore applies **only to TRACKED
source files you modified while testing** — restore those so `git diff 0e8146d -- ':!review-board'` is
empty. Deleting the artifact makes the dispatch fail as "expected artifact not produced" and wastes the
whole review.

You returned `Concur` at D.2 and retracted three B.1 points. codex then found the publisher-side hole you
had judged discharged. Weigh that: your D.2 discharge was premature on that specific point. Judge the
retraction on its merits now.
