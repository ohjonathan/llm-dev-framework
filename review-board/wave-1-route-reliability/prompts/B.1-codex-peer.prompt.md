# B.1 Peer Review — wave-1-route-reliability (#217, #198)

You are the **codex** family in the **peer** role for phase **B.1** of an advisory review board.

**Review target commit:** `3989499367f98d1f1917c4bebe874fff9ff983eb` (branch `codex/wave-1-route-reliability`)
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`
**You are running inside the repo at that commit.** Read the files directly. You MAY execute the
fixtures (`evidence_cap: direct-run`).

## Scope under review

Two route-reliability defects. Inspect `git diff 4e3330cc8..HEAD` — 4 files, +284/-7:

- `scripts/_lib/verdict_shape.py` — `strip_bounded_leading_preamble`
- `scripts/dispatch-family-review.sh` — the F36 `raw_transcript_promoted` path
- `examples/verdict-shape-predicate-fixture.py` (fixture, #217)
- `examples/v1_10_0-agy-substrate-fixture.py` (fixture, #198)

### #217 — F36 `raw_transcript_promoted` silently drops genuine opencode/GLM verdicts
The preamble caps in `strip_bounded_leading_preamble` were 8 lines / 500 chars — too tight for
agent-loop narration, so genuine non-author concurrences/dissents were discarded as
`malformed-output`. The change **widens the caps to 64 lines / 6000 chars**.

### #198 — AGY health misclassifies a completed review as an auth failure
`agy_dispatch_fatal_class` scanned review STDOUT and matched an auth-shaped string inside a
*completed self-referential review's own prose*, forcing `exit_code=1` and thereby suppressing
transcript-final recovery. The change adds `agy_stdout_is_review_stream()`; when STDOUT is a
recoverable review stream it is excluded from the fatal-stream scan. STDERR and the wrapper-owned
LOG are still always scanned.

## What I need you to falsify

Attack these specifically — this is a security-sensitive relaxation:

1. **Does widening 8/500 → 64/6000 open a verdict-spoofing hole?** The claim is that all guards are
   preserved: any line starting with `#`, ```` ``` ````, or `~~~` fails the markdown-artifact guard, so a
   smuggled `## Verdict` heading or a code-fenced tool-output impersonation inside the discarded
   preamble still fails CLOSED. Try to construct a payload that survives the widened strip and
   injects or alters a verdict. A `## Verdict` requires a `#` line — verify that is genuinely
   rejected.
2. **Truncation / ambiguity / multiple plausible final verdicts** — can the widened window now admit
   two candidate verdicts where the old caps admitted one?
3. **#198 over-recovery.** Can `agy_stdout_is_review_stream()` be made to return true for a *genuine*
   stdout-only startup failure (auth, listener, filesystem, flag-drift), thereby masking a real
   provider failure? That is the dangerous direction. Confirm STDERR/LOG scanning is not weakened.
4. **Fixture non-vacuity.** Run `python3 examples/verdict-shape-predicate-fixture.py` and
   `python3 examples/v1_10_0-agy-substrate-fixture.py`. Do they actually fail if the fix is reverted?
   Neutralize the guard and confirm the fixture flips. A fixture that passes both ways is vacuous.

## Provider / certification posture (read carefully)

This board is **ADVISORY / provider-limited**, not strict-P3. Only two non-author families are
route-ready (you = codex, and glm); gemini/AGY is version-gated at 1.0.8 (< the 1.1.1 certifying gate)
per a standing maintainer no-upgrade ruling, so the ≥3-family quorum is structurally infeasible.
`strict_p3_claim: false`. Do not describe this review as certifying.

The author family is **claude** and is excluded from every seat. Do not defer to the author's reasoning.

## REQUIRED OUTPUT — write a file, exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-route-reliability/B.1-codex-peer.md`

It MUST satisfy all six F35 requirements. Use this skeleton verbatim, filling in the body:

```
---
phase: B.1
role: peer
family: codex
deliverable_id: wave-1-route-reliability
status: completed
---

# B.1 Peer Review — wave-1-route-reliability (#217, #198)

<your findings; enumerate blockers as P1/P2 with file:line and a concrete reproduction>

## Verdict
Approve
```

Rules, all mandatory:
1. Leading YAML frontmatter fenced by `---` lines.
2. Frontmatter keys `phase`, `role`, `family`, `deliverable_id`, `status` — all non-empty, exactly as above.
3. `status:` must be `completed` (keep it `completed` regardless of your verdict).
4. At least one ATX `#` heading outside the frontmatter.
5. A `## Verdict` heading.
6. The first non-blank line under `## Verdict` is the **BARE** verdict word — no label prefix, no
   punctuation, no backticks, not fenced. Exactly one of:
   `Approve` | `Request changes` | `Reject` | `Concur`
   Do NOT write "Approve with nits", "VERDICT: Approve", or "Verified" — any of those is recorded as
   `shape_invalid` and does not count as a verdict. Put nits in the body and still choose one
   canonical word.

**Self-check before you finish** (you have a direct-run seat, so actually run it):

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-route-reliability/B.1-codex-peer.md
```

Exit 0 means `verdict_shaped` and your review will count. Exit 1 means `shape_invalid` — fix the file
and re-run until it exits 0. Also print the full review to stdout as a fallback capture path.
