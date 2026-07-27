# D.2 Adversarial Code Review — wave-1-route-reliability (#217, #198)

You are the **codex** family in the **adversarial** role for phase **D.2** of an advisory review board.
You have a direct-run seat (`evidence_cap: direct-run`): you MAY read files and execute fixtures.

**Review target commit:** `97a47a6ed67b17b85802c3e2c865f0818458a65f` (branch `codex/wave-1-route-reliability`)
**Previous reviewed SHA (B.1):** `3989499367f98d1f1917c4bebe874fff9ff983eb`
**Base:** `4e3330cc8d0ad4a7a98478dfafcab2afebf0507a`

See the correction delta with:
`git diff 3989499367f98d1f1917c4bebe874fff9ff983eb 97a47a6ed67b17b85802c3e2c865f0818458a65f`

## Round history

B.1 (advisory, 1 of 3 countable) returned **Approve** from the glm adversarial seat with two P2
findings. Your own B.1 seat produced no verdict — a provider 429 — so this is your first look.

Lane A then cut `97a47a6` addressing both findings (3 files, +245/-22).

## PRIMARY TASK — adjudicate a factual dispute

The B.1 reviewer and the author disagree about the **impact** of P2-1. Settle it with evidence.

**P2-1 as filed (glm, B.1).** `strip_bounded_leading_preamble` in `scripts/_lib/verdict_shape.py` built
`lines = text.splitlines(keepends=True)` (retaining `\r\n`) but matched fences with
`_FRONTMATTER_OPEN = re.compile(r"^[ \t]*---[ \t]*$")`, which does not match `'---\r\n'` because `\r` is
not in `[ \t]`. The reviewer concluded that CRLF-terminated genuine narrated verdicts "are still
silently dropped" for CRLF-emitting providers and transports.

**The author's rebuttal (in `97a47a6`).** That impact claim does not hold, because every in-repo caller
reads through Python text mode with universal newlines — `classify_verdict_shape_file`,
`write_promotable_raw_transcript`, the F36 candidate scan (`Path.read_text`), and
`verify-dispatch-shape.sh` — so `\r\n` was already translated to `\n` before the helper ever ran. The
author reports verifying end-to-end that a CRLF-on-disk narrated verdict classifies `verdict_shaped`
through `verify-dispatch-shape.sh` (file and stdin paths) **both with and without** the fix. The author
therefore re-scoped the defect as narrower but still real: a documented public helper whose correctness
rested on an implicit side effect of how callers happened to read bytes, so a future caller using
`newline=""`, `read_bytes().decode()`, or a direct subprocess capture would reintroduce the drop
untested.

**Adjudicate:**
1. Is the author's rebuttal correct? Verify independently whether any *shipped* dispatch path could
   have delivered `\r\n` to `strip_bounded_leading_preamble`. Check every caller, including any
   subprocess capture path and `scripts/_lib/opencode_capture.py`.
2. Is the re-scoped (latent / contract-level) characterization accurate and honest, or is it
   minimizing a live defect?
3. Is the CRLF fix itself correct? The author matches fences and blank lines against a terminator-free
   `text.splitlines()` view that is index-aligned with the keepends view, while still slicing and
   rejoining the keepends view so promoted bytes remain a byte-exact suffix. Verify the index alignment
   assumption holds for LF, CRLF, CR-only, and any line terminator Python's universal newlines
   recognizes (e.g. `\x0b`, `\x0c`, `\x1c`, `\x1d`, `\x1e`, U+0085, U+2028, U+2029). **A mismatch in
   length or alignment between the two views is a P1** — it would misplace the fence or corrupt the
   promoted byte suffix.

## SECONDARY — re-verify the original scope still holds at this head

4. **Markdown-artifact guard must still fail CLOSED.** Any preamble line beginning (after `lstrip()`)
   with `#`, ```` ``` ````, or `~~~` must cause rejection — so a smuggled `## Verdict` heading or a
   code-fenced tool-output impersonation is never promoted. Confirm at the widened 64-line / 6000-char
   bound and under CRLF.
5. **Ambiguity.** Only the FIRST standalone `---` may ever be selected; the widened window must not
   allow two plausible verdict candidates to coexist.
6. **#198 over-recovery.** `agy_stdout_is_review_stream()` must not classify a genuine stdout-only
   startup failure (auth / listener / filesystem / flag-drift) as a recoverable review stream. STDERR
   and the wrapper-owned LOG must always remain scanned.
7. **Fixture non-vacuity — the author's claims to check by execution, not reading.** The author states:
   reverting the CRLF fix makes `examples/verdict-shape-predicate-fixture.py` FAIL with
   `crlf-agent-loop-narrated` plus 3 `crlf-guard-parity` reason mismatches, and restoring it PASSES.
   The author also states that with the #198 exclusion branch neutralized,
   `auth-stdout-only-startup` still PASSES (it is a negative over-permissiveness guard, not a fix
   verifier) while `case_transcript_final_self_referential_authprose` FAILS ("expected zero, got 1").
   **Reproduce both mutations yourself.** Any assertion that cannot fail is a finding.
8. Confirm no unrelated scope crept in beyond the three files.

You may run: `python3 examples/verdict-shape-predicate-fixture.py`,
`python3 examples/v1_10_0-agy-substrate-fixture.py`,
`bash scripts/llm-dev lint-artifact --family codex <path|->`.
Do NOT run the full `scripts/verify-all.sh` — it is slow and the targeted checks suffice.

## Provider / certification posture

**ADVISORY / provider-limited, NOT strict-P3.** Only two non-author families are route-ready (you and
glm); gemini/AGY is version-gated at 1.0.8 below the 1.1.1 certifying gate under a standing maintainer
no-upgrade ruling, so the ≥3-family quorum is structurally infeasible. `strict_p3_claim: false`. Do not
describe this review as certifying. Author family is **claude**, excluded from every seat — do not defer
to the author's reasoning, including the rebuttal above.

## REQUIRED OUTPUT — exact F35 shape (a malformed artifact is discarded)

**Write your review to this exact path:**
`review-board/wave-1-route-reliability/D.2-codex-adversarial.md`

Use this skeleton verbatim, filling in the body:

```
---
phase: D.2
role: adversarial
family: codex
deliverable_id: wave-1-route-reliability
status: completed
---

# D.2 Adversarial Code Review — wave-1-route-reliability (#217, #198)

<your adjudication of the P2-1 dispute, then findings as P1/P2 with file:line and a reproduction>

## Verdict
Approve
```

All six requirements are mandatory:
1. Leading YAML frontmatter fenced by `---` lines.
2. Frontmatter keys `phase`, `role`, `family`, `deliverable_id`, `status` — non-empty, exactly as above.
3. `status:` must be `completed` (keep it `completed` regardless of your verdict).
4. At least one ATX `#` heading outside the frontmatter.
5. A `## Verdict` heading.
6. The first non-blank line under `## Verdict` is the **BARE** verdict word — no label prefix, no
   punctuation, no backticks, not fenced. Exactly one of:
   `Approve` | `Request changes` | `Reject` | `Concur`
   Do NOT write "Approve with nits", "VERDICT: Approve", or "Verified" — any non-canonical word is
   recorded as `shape_invalid` and does not count. Put nits in the body and still choose one word.

**Self-check before finishing** (direct-run seat — actually run it):

```
bash scripts/llm-dev lint-artifact --family codex review-board/wave-1-route-reliability/D.2-codex-adversarial.md
```

Exit 0 = `verdict_shaped` and your review counts. Exit 1 = `shape_invalid`: fix and re-run until 0.
Also print the full review to stdout as a fallback capture path.
