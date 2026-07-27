# B.1 Adversarial Review — wave-1-route-reliability (#217, #198)

You are the **glm** family in the **adversarial** role for phase **B.1** of an advisory review board.

**Review target commit:** `3989499367f98d1f1917c4bebe874fff9ff983eb` (branch `codex/wave-1-route-reliability`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

## IMPORTANT execution constraint

Perform **IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects
external directories — do **NOT** attempt to write to or read from `/tmp` or `/var`, and do **NOT** run
`mktemp`-based fixtures. Read the repository files at the paths below and reason about them. If a tool
call is rejected, continue with static reading; do not abort the review.

## Scope under review

4 files, +284/-7 (`git diff 4e3330cc8..HEAD`):

- `scripts/_lib/verdict_shape.py` — function `strip_bounded_leading_preamble`
- `scripts/dispatch-family-review.sh` — F36 `raw_transcript_promoted` path
- `examples/verdict-shape-predicate-fixture.py` (#217 fixture)
- `examples/v1_10_0-agy-substrate-fixture.py` (#198 fixture)

### #217
`strip_bounded_leading_preamble` preamble caps were 8 lines / 500 chars — too tight for agent-loop
narration, so genuine opencode/GLM verdicts were dropped as `malformed-output`. The caps are
**widened to 64 lines / 6000 chars**.

### #198
`agy_dispatch_fatal_class` scanned review STDOUT and matched an auth-shaped string appearing in a
*completed self-referential review's own prose*, forcing `exit_code=1` and suppressing transcript-final
recovery. A new `agy_stdout_is_review_stream()` excludes a recoverable review stdout from the
fatal-stream scan; STDERR and the wrapper-owned LOG are still always scanned.

## Your adversarial mandate

Do not assume the change is correct. Evaluate these correctness questions rigorously:

1. **Is the widened window still sound?** The stated invariant is that any line beginning with `#`,
   ```` ``` ````, or `~~~` fails the markdown-artifact guard, so a heading or code-fenced block inside
   the stripped preamble causes the input to fail CLOSED rather than be accepted. Read the guard and
   assess whether that invariant holds on every path — including `---` frontmatter-fence handling, CRLF
   line endings, leading whitespace before a `#`, non-ASCII characters resembling `#`, and input that
   reaches the 6000-char bound mid-token. Report any path where the invariant does not hold.
2. **Ambiguity handling.** Does the larger window allow two plausible verdict candidates to coexist
   where the tighter cap admitted only one? Per the contract, ambiguity must be rejected, not silently
   resolved. Assess whether that is preserved.
3. **#198 — assess the over-recovery risk (the dangerous direction).** Determine whether
   `agy_stdout_is_review_stream()` could classify a *genuine* stdout-only startup failure (auth,
   listener, filesystem, or flag-drift) as a recoverable review stream, which would mask a real
   provider failure. Confirm the STDERR and LOG scans are not weakened.
4. **Fixture vacuity.** By reading only, judge whether each fixture would still pass if the fix were
   reverted. Name any assertion that cannot fail.

## Provider / certification posture

This board is **ADVISORY / provider-limited**, not strict-P3. Two non-author families are route-ready
(codex and you = glm); gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a
standing maintainer no-upgrade ruling, so the ≥3-family quorum is structurally infeasible.
`strict_p3_claim: false`. Do not describe this review as certifying.

Author family is **claude**, excluded from every seat. Do not defer to the author's reasoning.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Emit your review in the **exact** shape below. Do BOTH of the following, because either path can carry
your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat — if your sandbox
   rejects file writes, stdout promotion is how your verdict is recovered).
2. **Also** try to write it to `review-board/wave-1-route-reliability/B.1-glm-adversarial.md`. If the
   write is rejected by the sandbox, do not abort — the stdout copy suffices.

Use this skeleton verbatim, filling in the body:

```
---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# B.1 Adversarial Review — wave-1-route-reliability (#217, #198)

<your findings; list them as P1/P2 with file:line and a concrete argument>

## Verdict
Request changes
```

Rules, all mandatory:

1. Leading YAML frontmatter fenced by `---` lines. Keep any narration BEFORE the `---` to a minimum.
2. Frontmatter keys `phase`, `role`, `family`, `deliverable_id`, `status` — non-empty, exactly as above.
3. `status:` must be `completed` (keep it `completed` regardless of your verdict).
4. At least one ATX `#` heading outside the frontmatter.
5. A `## Verdict` heading.
6. The first non-blank line under `## Verdict` is the **BARE** verdict word — no label prefix, no
   punctuation, no backticks, not inside a code fence. Exactly one of:
   `Approve` | `Request changes` | `Reject` | `Concur`
   Do NOT write "Approve with nits", "VERDICT: Approve", or "Verified" — any non-canonical verdict word
   is recorded as `shape_invalid` and does **not** count. Put nits in the body and still choose exactly
   one canonical word.
