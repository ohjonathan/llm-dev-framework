# AUTHORIZED TERMINAL RE-REVIEW — row 25 — wave-1-evidence-rfc (#214)

You are the **codex** family in the **verifier** role. This is a **single, exceptional, terminal
re-review authorized beyond the three-round ceiling** by the maintainer, under the #122 / PR #235
precedent. `evidence_cap: direct-run`. You have your own private detached worktree.

**Pinned immutable target:** `02c354017ce25c0e1bbf22ae0558475bdf7df4c0`
**Your own prior terminal verdict was against:** `0e8146d757b16d93950dde7462298abaebc12073`
**Delta you must review:** `git diff 0e8146d 02c3540` — the RFC alone is **+901/−102** (now 2886 lines).

## The authorization, verbatim — read the bounds carefully

> One Codex verifier re-review is authorized against a freshly pinned PR #260 target. It must review
> the original A12 blocker and the complete post-D.5 RFC delta. It is advisory and non-certifying:
> strict-P3 remains held, #214 remains open, and no further round is automatically authorized. A clean
> verdict may supersede the original Codex blocker for D.6 row 25. A new blocker or `Request changes`
> leaves row 25 failed.

So: **your verdict decides whether D.6 row 25 can move from FAILED to PASSED.** A `Request changes`,
or any new blocker, leaves it FAILED — and that is a completely legitimate outcome. There is **no
further round after you**. Do not soften a finding because it is terminal, and do not manufacture one
to appear rigorous.

**This does not certify anything.** strict-P3 remains held (`verify-lifecycle --mode strict-p3` exits 1
with `manifest_valid`), #214 remains open, and the lane remains design-only.

## Your prior blocker — the thing you must adjudicate first

At D.5 you filed: A12 as specified checked only that `origin.commit` is reachable from a declared
product ref **at verification time**, while §4.6 claimed the object "already existed in committed
history before publication", that forging costs "a history rewrite plus a force-push", and that the
anchor is "publisher-unforgeable". An actor able to publish evidence *and* land an ordinary
**fast-forward** commit at the receipt's recorded path defeats all three.

The author **conceded**, did not rebut, and **retracted** the claim rather than inventing a cutoff —
arguing a pre-publication cutoff is *unspecifiable* here because every candidate witness of "before"
is authored by the same actor (ref tips recorded after advancing; a FF-only cutoff ref, since FF *is*
the attack's motion; local unfetched reflogs; attacker-chosen commit dates), so an unforgeable
ordering requires a signed timestamped attestation over ref state — which is #66, not #214.

**Adjudicate that.** Is the retraction complete and internally consistent? Is the *reasoning* that a
cutoff is unspecifiable actually sound, or is there a witness the author missed? Does any surviving
text still assert the withdrawn property?

## ATTACK PROPERTIES, NOT PROSE — this is the explicit instruction

Three consecutive review passes on this wave each found a real defect in the previous pass's fix, and
**the last two were defects in the reasoning rather than the code**. One sibling lane's defence —
"relocating it means relocating the whole dispatch bundle" — turned out to be a sentence, not a
property. So: for every claim below, determine whether a **mechanism** enforces it or merely a
paragraph asserts it. Confirming that the A12 wording changed is **not** the assignment.

### 1. The three defects the author self-found and closed in this delta (RFC §0.6)
- **Phantom `A4-legacy`.** §8.1's backfill step 5 had promoted "A3-legacy and A4-legacy" to mandatory,
  but **no `A4-legacy` exists** — an earlier pass removed A4 from the tier-1 predicate because no
  receipt records a size, and a later pass promoted it back six paragraphs away. Now closed via a new
  **A3-sidecar** predicate, explicitly weaker than A3-legacy, plus a statement that backfill does not
  reinstate A4 at tier 1, a third row-class counted **0 of 1743** so it cannot read as credited
  coverage, and a clause that the sidecar never counts as A11. **Verify all of that, and look for any
  other predicate that is simultaneously mandatory and unsatisfiable.**
- **`unevaluated` was untyped** while load-bearing in §8.1, §12.1.1 and §12.2, and absent from §8.2's
  "typed, fail-closed" taxonomy. Now `E_CONDITION_UNEVALUATED` with a **per-context** disposition
  (recorded non-pass at tier 1; failure in `relocated-only`; failure of byte-verified classification in
  §12.2). **Check the per-context split cannot be used to launder a tier-1 non-pass into an acceptance.**
- **The `relocated-only` result artifact gating the removal commit was unnamed.** Now
  `manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs`, schema
  `evidence-relocated-only-verification/1`, owned by H1. **Check the step-5 admissibility conditions
  actually gate deletion, and that a default-mode run cannot satisfy them.**

### 2. Claims from earlier passes that you have not yet re-verified at this head
- **Tier-1 legacy predicate.** 684 of 1743 citations bound by A1/A2/A3-legacy; **1059 of 1743** bound by
  A1-legacy + A2-legacy only, with the honest statement that nothing binds current bytes to what the run
  produced and in-place rewriting at a row's own recorded path is undetectable for those 1059. Is that
  characterization accurate, and is the boundary stated where a reader will hit it?
- **The sidecar backfill vs I5.** Backfill appends to `manifests/evidence-backfill/…`, referencing
  receipts **by blob/commit oid only**, with the receipt blob oid provably unchanged as the acceptance
  test. **I5, §10.2, the §12.3 guarantee row and N5 are claimed byte-identical to `9bd52d8`**, and D.6
  row 30 asserts it mechanically. Verify the invariants really are unmoved *and* that the sidecar
  genuinely cannot mutate a receipt.
- **`relocated-only` mode** disables tier 1 outright (not as fallback, not as tie-break) and types
  tier-1-only resolvability as `E_RELOCATED_UNRESOLVED`. Can a migration still pass through tier 1?
- **Per-seat result preservation (rows 26/27).** Six original per-seat `<phase>-dispatch-result.yaml`
  files committed byte-for-byte, with row 27 proving **deep field equality** against the canonical
  merged results keyed by `(dispatch_id, capture_id)`. Does that actually prove the wrapper emitted the
  complete row, or only that two documents agree?

### 3. The gate's own integrity — the author repaired its verifier this pass
Row 31 (which diffs the manifest's prerequisite list against the gate table) **could not see past its
own reproduction cell**: it split the table on bare `## Gate table` / `## Category coverage` strings that
occur *inside* that cell, so newly added rows 32–33 would have been admitted unchecked, and
`route-readiness.yaml`'s `rows_total`/`rows_passed` had drifted to 30/28 against a 31-row table. Now 33
rows, 31 passing.

**Audit that repair, and audit the gate rows as a class.** A gate row that cannot fail is worse than an
absent one. In particular: do rows 30, 31, 32 and 33 actually execute what their prose claims, and can
any of them be satisfied by a document that does not have the asserted property?

### 4. Scope and honesty
Still design-only: confirm no evidence file relocated, no product code, no resolver or ref tooling, no
`verify-all` fixture, no runtime-migration claim, non-goals still real, handles still bounded. Note the
lane re-pinned `G-scope-1` from the wave base `4e3330cc` to the integration base `35c2320` after merging
`origin/main`, because the wave-base range had begun including 63 other-lane files and would have
attributed a sibling lane's work to this one. **Verify the exclude-path sets are byte-identical and the
row is no weaker.**

## Do NOT run the full suite
`bash scripts/verify-all.sh` is **not** your job — it runs later at the final published head. Use the
targeted verifiers and read the RFC. Do not run it; it costs 15+ minutes and will not inform your verdict.

Useful targeted commands:
`bash scripts/verify-d6-gate.sh review-board/wave-1-evidence-rfc/final-approval.md` (expect exit 1,
naming rows 9 and 25 only), `bash scripts/verify-lifecycle.sh manifests/wave-1-evidence-rfc.yaml --mode
provider-limited-fallback` (expect 0), `--mode strict-p3` (expect 1), `bash
scripts/verify-re-adjudication.sh manifests/wave-1-evidence-rfc.yaml` (expect 0).

## Provider / certification posture
**ADVISORY, provider-limited, NOT strict-P3.** Author family is **claude**, excluded from every seat.
Two route-ready non-author families only; gemini/AGY is version-gated at 1.0.8 below the 1.1.1
certifying gate under a standing maintainer no-upgrade ruling, so the ≥3-family quorum is structurally
infeasible. `strict_p3_claim: false`. Your verdict does **not** certify this deliverable, does not close
#214, and authorizes no further round.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-evidence-rfc/R25-codex-verifier.md`

```
---
phase: D.5
role: verifier
family: codex
deliverable_id: wave-1-evidence-rfc
status: completed
---

# Authorized Terminal Re-Review — row 25 — wave-1-evidence-rfc (#214)

<your adjudication of the original A12 blocker first, stated explicitly as superseded or still open;
then sections 1-4 above; then any new P1/P2 with section refs and a concrete failure scenario>

## Verdict
Approve
```

All six F35 requirements are mandatory: (1) leading YAML frontmatter fenced by `---`; (2) keys `phase`,
`role`, `family`, `deliverable_id`, `status`, non-empty exactly as above; (3) `status: completed`
regardless of verdict; (4) at least one ATX `#` heading outside frontmatter; (5) a `## Verdict` heading;
(6) the first non-blank line under `## Verdict` is the **BARE** verdict word — no label, no punctuation,
no backticks, **not inside a code fence** — exactly one of `Approve` | `Request changes` | `Reject` |
`Concur`. Note this repo's F35 predicate is now fence-aware: a heading or verdict word appearing inside
a fenced block does **not** satisfy it.

**State explicitly in your artifact** whether your original A12 blocker is superseded, because D.6 row
25 will be updated on that basis and on nothing else.

**Self-check before finishing:**
```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-evidence-rfc/R25-codex-verifier.md
```
Exit 0 = `verdict_shaped`; fix and re-run until 0. Also print the full review to stdout as a fallback.

## CRITICAL — do not delete your artifact
It is the deliverable. Leave it on disk; `review-board/` is untracked so it never appears in `git diff`.
Restore only **tracked** source files you mutate while testing, so `git diff 02c3540 -- ':!review-board'`
is empty. Deleting the artifact fails the dispatch as "expected artifact not produced" and wastes the
entire review — that has already happened once in this wave.
