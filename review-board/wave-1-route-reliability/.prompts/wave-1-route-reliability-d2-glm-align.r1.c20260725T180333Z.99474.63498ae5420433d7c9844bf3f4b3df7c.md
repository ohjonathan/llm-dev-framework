# D.2 Alignment Review — wave-1-route-reliability (#217, #198)

You are the **glm** family in the **alignment** role for phase **D.2** of an advisory review board.

**Review target commit:** `97a47a6ed67b17b85802c3e2c865f0818458a65f` (branch `codex/wave-1-route-reliability`)
**Your previous reviewed SHA (B.1):** `3989499367f98d1f1917c4bebe874fff9ff983eb`
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

See the correction delta with:
`git diff 3989499367f98d1f1917c4bebe874fff9ff983eb 97a47a6ed67b17b85802c3e2c865f0818458a65f`

## IMPORTANT execution constraint

**IN-REPO STATIC INSPECTION ONLY** (`evidence_cap: static-inspection`). Your sandbox rejects external
directories — do NOT read from or write to `/tmp` or `/var`, and do NOT run `mktemp`-based fixtures. You
may read repository files and reason about them. If a tool call is rejected, continue with static
reading; do not abort the review.

## Context — this is your own B.1 review being answered

At B.1 you reviewed `3989499` and returned **Approve** with two P2 findings. Lane A has now cut
`97a47a6` (3 files, +245/-22) responding to both. Your alignment task is to judge whether the response
actually discharges what you filed.

### Your P2-1, and the author's partial rebuttal

You filed: `strip_bounded_leading_preamble` used `splitlines(keepends=True)` while matching
`^[ \t]*---[ \t]*$`, which cannot match `'---\r\n'`; you concluded CRLF-terminated genuine narrated
verdicts "are still silently dropped" for CRLF-emitting providers and transports.

The author **agrees the helper was wrong and fixed it**, but **disputes your impact claim**. The author
reports that every in-repo caller reads through Python text mode with universal newlines
(`classify_verdict_shape_file`, `write_promotable_raw_transcript`, the F36 candidate scan via
`Path.read_text`, and `verify-dispatch-shape.sh`), so `\r\n` was already normalized to `\n` before the
helper ran — and that a CRLF-on-disk narrated verdict classifies `verdict_shaped` end-to-end **both with
and without** the fix. The author re-scoped the defect as latent/contract-level: a documented public
helper whose correctness depended on an implicit caller side effect, which a future caller using
`newline=""`, `read_bytes().decode()`, or a direct subprocess capture would silently reintroduce.

**Assess, by reading the callers yourself:**
1. Is the author's rebuttal factually correct — was there any *shipped* path that could deliver `\r\n`
   to this helper? Check all callers, including `scripts/_lib/opencode_capture.py` and any subprocess
   capture path.
2. Is the re-scoping honest, or is it minimizing a live defect? Say so plainly either way. If the
   author is right, it is entirely appropriate to record that your B.1 impact claim was too strong.
3. Is the fix itself correct? The author matches fences/blank lines against a terminator-free
   `text.splitlines()` view index-aligned with the keepends view, while slicing/rejoining the keepends
   view so promoted bytes stay a byte-exact suffix. Judge whether that index-alignment assumption holds
   for every terminator Python's universal newlines recognize (LF, CRLF, CR, `\x0b`, `\x0c`, `\x1c`,
   `\x1d`, `\x1e`, U+0085, U+2028, U+2029). **A length or alignment mismatch between the two views is a
   P1.**

### Your P2-2 — the author concedes it

You filed that `auth_stdout_only_startup` is vacuous as a #198 fix verifier. The author agrees, made no
code change, corrected the claim in the commit message, and labeled the distinction at four surfaces
(module docstring item 7, stub-mode comment, case docstring, both call sites), keeping the negative
guard. The author reports verifying empirically that with the exclusion branch neutralized,
`auth-stdout-only-startup` still PASSES while `case_transcript_final_self_referential_authprose` FAILS.
The author also states no other #198 assertion in the fixture is vacuous.

**Assess:** is the labeling now clear enough that a future maintainer cannot re-confuse a negative guard
for a fix verifier? Is the "no other vacuous #198 assertion" claim credible on reading?

## Also confirm the original invariants still hold at this head

- Markdown-artifact guard still fails CLOSED for `#` / ```` ``` ```` / `~~~` after `lstrip()`, at the
  widened 64-line / 6000-char bound and under CRLF.
- Only the FIRST standalone `---` is ever selected (no new ambiguity).
- `agy_stdout_is_review_stream()` cannot classify a genuine stdout-only startup failure as a recoverable
  review stream; STDERR and the wrapper-owned LOG remain always scanned.
- No unrelated scope crept in beyond the three changed files.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Two non-author families are route-ready (codex and you);
gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`. Do not
describe this review as certifying. Author family is **claude**, excluded from every seat — do not defer
to the author's reasoning, including the rebuttal above.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

Do BOTH, because either path can carry your verdict:

1. **Print the whole artifact as your stdout response** (primary path for your seat).
2. **Also** try to write it to `review-board/wave-1-route-reliability/D.2-glm-alignment.md`. If the
   sandbox rejects the write, do not abort — the stdout copy suffices.

Use this skeleton verbatim, filling in the body:

```
---
phase: D.2
role: alignment
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# D.2 Alignment Review — wave-1-route-reliability (#217, #198)

<your assessment of whether 97a47a6 discharges your B.1 findings, then any new P1/P2 with file:line>

## Verdict
Concur
```

All six requirements are mandatory:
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
