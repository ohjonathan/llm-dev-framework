---
phase: B.1
role: adversarial
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# B.1 Adversarial Review — wave-1-route-reliability (#217, #198)

Adversarial static inspection of commit `3989499` against base `4e3330cc8`. I
read `scripts/_lib/verdict_shape.py`, `scripts/dispatch-family-review.sh`,
`scripts/_lib/agy-health.sh`, and both fixtures, and probed the guard and the
CRLF path empirically with `python3 -c`.

## Findings

### P2 — CRLF fence-matching gap in `strip_bounded_leading_preamble` (pre-existing, fail-closed, NOT mitigated by the widening)

`scripts/_lib/verdict_shape.py:345` builds `lines = text.splitlines(keepends=True)`,
so each line retains its trailing `\r\n`. The fence detector at line 357 uses
`_FRONTMATTER_OPEN = re.compile(r"^[ \t]*---[ \t]*$")` (line 139, non-MULTILINE).
Python's `$` matches only at end-of-string or immediately before a final `\n`;
it does NOT match across `\r\n` because `\r` is not in `[ \t]`. Verified
empirically:

```
_FRONTMATTER_OPEN.match('---\r\n')   -> None (no match)
_FRONTMATTER_OPEN.match('---\n')     -> match
```

So a CRLF-terminated agent verdict wrapped in narration skips the fence search
entirely and returns `"no bounded frontmatter fence"` (`verdict_shape.py:360`).
The bytes are returned unchanged → the F36 `raw_transcript_promoted` path
drops the verdict as `malformed-output` — fail-CLOSED, no promotion.

The downstream `classify_verdict_shape` does NOT share this gap:
`_split_frontmatter` (`verdict_shape.py:168`) uses `text.splitlines()` without
`keepends`, so it handles CRLF frontmatter correctly. I verified that a
CRLF-only HAPPY artifact classifies as `verdict_shaped`.

Net: the #217 invariant (markdown-artifact guard catches `#` / ` ``` ` / `~~~`)
HOLDS on CRLF paths — the guard's `line.lstrip().startswith(...)` strips `\r`
and still trips on a heading/code-fence. There is NO security regression. But
the #217 *stated goal* ("admit genuine opencode/GLM agent-loop narration")
does NOT extend to CRLF-emitting providers or pipes (Windows-mediated stdout,
any LF→CRLF normalizing transport): those genuine narrated verdicts are still
silently dropped. The widening from 8/500 → 64/6000 widens the affected class
without addressing the asymmetry. Recommend a follow-up to make
`strip_bounded_leading_preamble` strip `\r` before matching, or anchor with
`re.MULTILINE`/`\Z`.

### P2 — `auth_stdout_only_startup` fixture is structurally a no-op for the #198 fix path (vacuous as a fix verifier)

`examples/v1_10_0-agy-substrate-fixture.py:269-281` defines `auth_stdout_only_startup`:
it emits auth text ONLY on stdout (no verdict artifact anywhere) and is asserted
via `case_dispatch_fatal_class(..., "auth-stdout-only-startup", "auth-unavailable", ...)`
at line ~2153.

Because `agy_stdout_is_review_stream` (`dispatch-family-review.sh:3576-3581`)
requires full F35 `verdict_shaped` (frontmatter + H1 + `## Verdict` + bare vocab
word), and an auth-only stdout is never `verdict_shaped`, the #198 exclusion
branch (`_agy_fatal_stdout=""` at dispatch-family-review.sh:3920-3923) is NOT
taken for this input. The fatal scan then reads the unmodified stdout, exactly
as it did BEFORE the fix, and returns `auth-unavailable`. The test therefore
PASSES with OR WITHOUT the #198 fix applied (verified by tracing
`agy_classify_streams` in `scripts/_lib/agy-health.sh:137-177`: the empty-stdout
path still scans stderr and the log, and the asserted classification outcome is
unchanged by the presence or absence of the new `agy_stdout_is_review_stream`
guard).

This makes the `auth_stdout_only_startup` case a FUTURE regression guard
against `agy_stdout_is_review_stream` becoming over-permissive (a genuine
value), but it is VACUOUS as a verification of the inserted #198 fix path. The
only non-vacuous #198 regression test is `case_transcript_final_self_referential_authprose`
(fixture line 1546), which DOES exercise the exclusion (review-stream stdout
containing auth-shaped prose) and WOULD fail if the fix were reverted because
`agy_dispatch_fatal_class` would then be `"auth-unavailable"`. Name this case
the load-bearing #198 test; the auth-stdout-only path is a negative guard, not
a fix verifier.

## Soundness verification (no holes found)

- **Markdown-artifact guard holds on every path traced.** `verdict_shape.py:374-380`
  iterates `nonblank_preamble_lines` and applies `line.lstrip().startswith(("#", "```", "~~~"))`.
  `lstrip()` strips `\r`/`\t`/space/`\n`, so `  ## Verdict\r\n` and `  ```markdown\r\n`
  are both correctly caught. A smuggled `## Verdict` heading inside the stripped
  region therefore fails CLOSED, as does a code-fence tool-output impersonation
  (fixture's `impersonation-negative-control`).
- **Leading whitespace before `#` is handled** — `lstrip()` covers indentation.
- **Non-ASCII `＃` (U+FF03) is symmetrically treated**: NOT caught by the guard's
  `startswith("#")` (ASCII only), and the downstream classifier's
  `_ATX_HEADING = re.compile(r"^#{1,6}[ \t]+\S")` is also ASCII-only — so a
  `＃`-prefixed line is rejected by BOTH paths consistently. No asymmetry, no
  promotion hazard.
- **6000-char bound mid-token**: cap operates on `sum(len(line) for line in preamble)`
  plus `len(nonblank_preamble_lines) > max_lines`, both whole-line sums — there is
  no per-line slicing that could split a fence marker. The strict `>` rejects at
  exactly 6001 chars; exactly 6000 is permitted but downstream gates apply.
- **`---` horizontal-rule collision**: a stray `---` in narration is picked as
  `fence_idx`. The caller then runs `classify_verdict_shape`, which attempts to
  read YAML between this first `---` and the next `---` and fails closed on
  invalid YAML / missing required keys / missing `## Verdict`. Forged promotion
  is not achievable.
- **Ambiguity handling is preserved (Q2).** The strip helper targets ONLY the
  FIRST standalone `---` in `range(idx+1, idx+max_lines+2)` (`verdict_shape.py:356`);
  exactly one `fence_idx` is ever recorded. The wider window admits MORE prose
  BEFORE that first fence — it does not enable two plausible verdict candidates
  to coexist where the tighter cap admitted one. Post-strip ambiguity (two
  artifacts past the first `---`) is the unchanged responsibility of
  `classify_verdict_shape`'s "first `---` + first `## Verdict`" rule.
- **#198 over-recovery risk (Q3) is LOW.** STDERR and the wrapper-owned LOG are
  ALWAYS scanned: `agy_classify_streams` (`_lib/agy-health.sh:137-177`) reads
  `$stderr_text` and `$log_text` independently of whether stdout is excluded;
  `agy_text_matches_auth_unavailable` runs on `stderr_text` at line 168-172, and
  `agy_classify_log_text` runs on `log_text` at line 173. The exclusion only
  zeroes the STDOUT contribution at `dispatch-family-review.sh:3920-3923`. A
  genuine auth / listener / filesystem / flag-drift startup failure structurally
  produces an ERROR message on stdout, NEVER a full F35 `verdict_shaped` stream,
  so `agy_stdout_is_review_stream` returns false for it and the stdout stays
  scanned. Over-recovery would require an ADVERSARIALLY FORGED verdict-shaped
  stdout masking a stderr-less / log-less real failure — outside the framework's
  provider trust model. STDERR and LOG scans are confirmed NOT weakened.

## Verdict
Approve
