---
phase: D.2
role: alignment
family: glm
deliverable_id: wave-1-route-reliability
status: completed
---

# D.2 Alignment Review — wave-1-route-reliability (#217, #198)

Static inspection of `97a47a6` against my B.1 target `3989499` (base `4e3330c`).
Delta is 3 files (+245/-22): `scripts/_lib/verdict_shape.py`,
`examples/verdict-shape-predicate-fixture.py`, `examples/v1_10_0-agy-substrate-fixture.py`.
Reviewed against the COMMITTED state at `97a47a6` (the working tree additionally
has an uncommitted `if false &&` neutralization at `dispatch-family-review.sh:3921`
plus a stray fixture run dir — neither is part of this commit; I reviewed the
committed active exclusion).

## P2-1 (CRLF fence match) — DISCHARGED; the author's rebuttal is correct and my B.1 impact claim was too strong

I re-walked every caller myself, including the subprocess path the prompt flagged:

- `classify_verdict_shape_file` — `scripts/dispatch-family-review.sh:3442`
  `open(path, encoding="utf-8", errors="replace").read()` → universal newlines.
- `write_promotable_raw_transcript` — `scripts/dispatch-family-review.sh:3528`
  `Path(in_path).read_text(encoding="utf-8", errors="replace")` → universal newlines.
- F36 candidate scan — `scripts/dispatch-family-review.sh:4496` (consumed at
  `:4596-4597`) `Path(path).read_text(...)` → universal newlines.
- `verify-dispatch-shape.sh:196` `open(path, encoding=...).read()` → universal newlines.
- `scripts/_lib/opencode_capture.py` — the subprocess capture path. It builds
  `raw_stdout` in-memory via `os.read()` + `.decode("utf-8", errors="replace")`
  (`:682`), which PRESERVES `\r\n`, but it does NOT call
  `strip_bounded_leading_preamble` at all: `raw_stdout` flows only to
  `write_sanitized(stdout_dest, ...)` (`:698`, a file write) and to
  `local_failure_class` (`:695`, whose `_normalize_line_stream` strips `\r`
  itself at `:294`). The consumer of that written file then reads it back through
  universal-newline text mode. So no `\r\n` reaches the helper via this path either.

**Rebuttal is factually correct: no shipped dispatch path could deliver `\r\n`
to `strip_bounded_leading_preamble`.** My B.1 P2-1 impact claim — that
"CRLF-emitting providers still silently lose genuine narrated verdicts" — does
not hold against the actual shipped call sites; `\r\n` was already translated to
`\n` before the helper ran on every one of them. I record that my impact framing
was overstated. The author's re-scoping to a latent/contract-level defect is
HONEST, not minimizing: this is a documented public helper whose correctness
rested on an implicit, unstated caller-side normalization, and a future caller
using `newline=""`, `read_bytes().decode()`, or a direct in-memory subprocess
handoff would reintroduce the drop with no test catching it. Fixing the helper's
own contract is the right scope.

## P2-1 fix correctness — index-alignment holds for every splitlines boundary; NOT a P1

`scripts/_lib/verdict_shape.py:388-389` builds `lines = text.splitlines(keepends=True)`
and `bare = text.splitlines()`, then computes `idx` / `fence_idx` against `bare`
(`:391-403`) while slicing/rejoining the keepends view (`:410`, `:425`).

Python's `str.splitlines()` and `str.splitlines(keepends=True)` split at
IDENTICAL boundaries — the sole difference is whether the terminator is
retained. Therefore `len(lines) == len(bare)` and `lines[i] == bare[i] +
<terminator>` (or equal for the final unterminated line), universally. This
holds for every boundary the prompt enumerated — LF, CRLF, CR, `\x0b`, `\x0c`,
`\x1c`, `\x1d`, `\x1e`, U+0085, U+2028, U+2029 — because all of them are
recognized identically by both calls. The `$`-anchored `_FRONTMATTER_OPEN` now
matches `bare[i]` (terminator-free), so `"---\r\n"` (and `"---\x0b"`, etc.) fence
lines finally match; pre-fix `"---\r\n"` returned None because `$` does not match
across `\r` and `\r` is not in `[ \t]`. Byte-exact suffix is preserved because
`"".join(text.splitlines(keepends=True)) == text` for all inputs, so
`"".join(lines[fence_idx:])` is a char-exact (= byte-exact for UTF-8) suffix;
the fixture pins this with `CRLF_NARRATED.endswith(c_text)` and a
`\r\n`-still-present check. **No length or alignment mismatch on any terminator
→ not a P1.** I did not execute the fixture (evidence_cap is static-inspection);
the structural trace is sufficient.

## P2-2 (vacuous fix-verifier labeling) — DISCHARGED

The load-bearing-vs-negative-guard distinction is now stated at all four
surfaces, each cross-referencing the other:

- module docstring item 7 — `examples/v1_10_0-agy-substrate-fixture.py:29-44`
- `auth_stdout_only_startup` stub comment — `:282-307` ("NEGATIVE
  OVER-PERMISSIVENESS GUARD (NOT a fix verifier)", "passes WITH OR WITHOUT the
  #198 exclusion applied", names the load-bearing case)
- `case_transcript_final_self_referential_authprose` docstring — `:1575-1604`
  ("THE LOAD-BEARING #198 FIX VERIFIER", non-vacuity clause, contrast with the
  negative guard)
- both call sites — `:2134-2141` (load-bearing) and `:2196-2207` (negative guard)

The wording is unambiguous (load-bearing vs negative), states the test-vacuity
property at each surface, and points at the paired case. A future maintainer
cannot reasonably re-confuse a negative guard for a fix verifier. The "no other
vacuous #198 assertion" claim is credible on reading: the only #198-specific
case assertions are these two plus the retired-fallback rejections
(`case_*_fallback` at `:2079`, `:2096`), which assert that a forbidden policy is
REJECTED — flipping the retirement would flip them, so they are non-vacuous. The
author's empirical non-vacuity claim (neutralize the exclusion →
`auth-stdout-only-startup` PASSes, `authprose` FAILs) is structurally sound
against my trace of the committed active exclusion at
`scripts/dispatch-family-review.sh:3921`: the authprose stdout IS
`verdict_shaped` → takes the branch → stdout excluded → no `auth-unavailable`
→ transcript-final recovery proceeds → PASS with fix, FAIL on revert; the
auth-only stdout is never `verdict_shaped` → never takes the branch → outcome
independent of the fix. (I observed the working tree currently neutralizes this
branch with an uncommitted `if false &&` — that is a local edit for the
empirical check, not part of commit `97a47a6`, and I reviewed the committed
active state.)

## Original invariants — still hold at `97a47a6`

- Markdown-artifact guard fails CLOSED for `#` / ` ``` ` / `~~~` after
  `lstrip()` (`scripts/_lib/verdict_shape.py:418-424`) at the widened 64-line /
  6000-char bound (`:300-301`) and under CRLF — `\r` is trailing in a keepends
  line, so `lstrip()` leaves the leading `#`/fence char intact.
- Only the FIRST standalone `---` is selected: first-match `break` at `:401-403`.
  No new ambiguity introduced by the CRLF widening.
- `agy_stdout_is_review_stream()` (`scripts/dispatch-family-review.sh:3576-3581`,
  committed active) requires full F35 `verdict_shaped`; a genuine stdout-only
  startup failure is never `verdict_shaped` → returns false → stdout stays
  scanned. STDERR and the wrapper-owned LOG are passed unconditionally to
  `agy_dispatch_fatal_class` at `:3924` — always scanned, never excluded.
- No unrelated scope: exactly the three files in the delta, no scope creep.

## Verdict
Concur
