#!/usr/bin/env python3
r"""F35 fixture — exercise scripts/_lib/verdict_shape.py against a
canonical truth table.

(Raw docstring: the CRLF section quotes backslash escapes literally.)

Inputs:
  1. happy verdict-shaped artifact (exact shape an honest dispatcher
     would produce).
  2. missing-frontmatter artifact (prose with `## Verdict` but no
     `---` fence).
  3. missing-`## Verdict` artifact (well-formed frontmatter, body has
     no verdict section).
  4. unsupported-vocab artifact ("Looks good" under `## Verdict`).
  5. code-fenced artifact (whole artifact wrapped in ``` so the
     opening line is the fence, not `---`).
  6. summary-stub artifact ("I wrote the verdict to …").
  7. prompt-echo artifact (the worker repeated the prompt).
  8. empty input.

Each row asserts the returned `shape` and that the `missing` list (when
shape_invalid) names the failing requirement. Exit 0 on pass; non-zero
on any unexpected classification. Registered in
`scripts/verify-all.sh`.

Issue #217 additions (agent-loop-narrated verdict promotion candidacy via
`strip_bounded_leading_preamble`):
  * NON-VACUOUS positive: a genuine opencode/GLM concurrence wrapped in
    12 lines / >600 chars of agent-loop narration (exceeding the OLD 8-
    line / 500-char caps) strips to a verdict-shaped artifact. The fixture
    also asserts the OLD caps rejected it, so the widening stays load-
    bearing.
  * Negative control (garbage): 20 lines of narration with NO frontmatter
    fence stays unstripped and shape_invalid.
  * Negative control (impersonation): a code-fenced tool-output block in
    the preamble is refused by the markdown-artifact guard — nothing is
    promoted.

Issue #217 B.1 review finding P2-1 (CRLF line endings):
  * NON-VACUOUS positive: the same narrated concurrence with `\r\n`
    terminators strips and classifies identically to its LF twin (same
    fence index, same verdict vocab) and the promoted bytes stay a
    byte-exact CRLF suffix. Before the fix the keepends line list handed
    `"---\r\n"` to a `$`-anchored fence regex that cannot match it, so a
    CRLF input fell through to "no bounded frontmatter fence". This row
    FAILS if that fix is reverted.
  * Guard parity: every negative control (``` fence, `~~~` fence,
    smuggled `## Verdict` heading, no-fence garbage) is replayed with
    CRLF terminators and must still fail CLOSED for the same reason as
    its LF twin. CRLF widens no hole.
  * SCOPE, stated honestly: this exercises the helper's own contract, at
    the API level, which is where the defect was. It is NOT evidence that
    a shipped dispatch path was losing CRLF verdicts — every in-repo
    caller reads through universal newlines and had already translated
    `\r\n` to `\n` before calling. See the `strip_bounded_leading_preamble`
    docstring. The row's value is that the helper no longer depends on
    caller-side newline normalization for correctness, and this fixture
    now pins that.
"""
from __future__ import annotations

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
bundle = here.parent
sys.path.insert(0, str(bundle / "scripts" / "_lib"))

from verdict_shape import (  # noqa: E402
    classify_verdict_shape,
    strip_bounded_leading_preamble,
)


HAPPY = """---
id: lifecycle-strict-happy-fixture-B.1-claude-sonnet-peer
deliverable_id: lifecycle-strict-happy-fixture
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review — fixture

## Summary
Approve. All checks pass.

## Verdict
Approve

## Blockers
"""

MISSING_FRONTMATTER = """# Peer review

## Verdict
Approve
"""

MISSING_VERDICT = """---
id: x
deliverable_id: x
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review — fixture

## Summary
The artifact is fine but I forgot the verdict section.
"""

UNSUPPORTED_VOCAB = """---
id: x
deliverable_id: x
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review

## Verdict
Looks good to me
"""

CODE_FENCED = """```markdown
---
id: x
deliverable_id: x
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review

## Verdict
Approve
```
"""

SUMMARY_STUB = (
    "I have written the verdict to "
    "review-board/lifecycle-strict-happy-fixture-B.1-claude-sonnet-peer.md."
)

PROMPT_ECHO = """You are a peer reviewer. Read the spec at docs/spec.md and
produce a strict-P3 verdict in the canonical Template 03 shape.
Output ONLY the markdown artifact body — no surrounding prose.
"""

EMPTY = ""


def run() -> int:
    cases = [
        ("happy", HAPPY, "verdict_shaped", "approve", None),
        ("missing-frontmatter", MISSING_FRONTMATTER, "shape_invalid", None,
         "missing opening `---` frontmatter fence"),
        ("missing-verdict-heading", MISSING_VERDICT, "shape_invalid", None,
         "missing `## Verdict` section"),
        ("unsupported-vocab", UNSUPPORTED_VOCAB, "shape_invalid", None,
         "first non-blank line under `## Verdict` is not in vocabulary"),
        ("code-fenced-artifact", CODE_FENCED, "shape_invalid", None,
         "missing opening `---` frontmatter fence"),
        ("summary-stub", SUMMARY_STUB, "shape_invalid", None,
         "missing opening `---` frontmatter fence"),
        ("prompt-echo", PROMPT_ECHO, "shape_invalid", None,
         "missing opening `---` frontmatter fence"),
        ("empty", EMPTY, "shape_invalid", None, "empty input"),
    ]

    failures = []
    for name, text, want_shape, want_vocab, want_missing_contains in cases:
        result = classify_verdict_shape(text)
        got_shape = result["shape"]
        got_vocab = result["verdict_vocab"]
        if got_shape != want_shape:
            failures.append(
                f"{name}: shape={got_shape!r} expected={want_shape!r} "
                f"missing={result['missing']!r}"
            )
            continue
        if want_vocab is not None and got_vocab != want_vocab:
            failures.append(
                f"{name}: verdict_vocab={got_vocab!r} expected={want_vocab!r}"
            )
            continue
        if want_missing_contains is not None:
            joined = " | ".join(result["missing"])
            if want_missing_contains not in joined:
                failures.append(
                    f"{name}: missing {want_missing_contains!r} not found "
                    f"in {joined!r}"
                )
                continue
        print(f"  PASS {name} -> {got_shape} (vocab={got_vocab})")

    # Additional spot-checks: status enforcement and required-key omission.
    bad_status = HAPPY.replace("status: completed", "status: draft")
    r = classify_verdict_shape(bad_status)
    if r["shape"] != "shape_invalid" or not any(
        "status" in m and "draft" in m for m in r["missing"]
    ):
        failures.append(f"bad-status: unexpected result {r!r}")
    else:
        print("  PASS bad-status -> shape_invalid (status: draft rejected)")

    missing_role = HAPPY.replace("role: peer\n", "")
    r = classify_verdict_shape(missing_role)
    if r["shape"] != "shape_invalid" or not any(
        "role" in m for m in r["missing"]
    ):
        failures.append(f"missing-role: unexpected result {r!r}")
    else:
        print("  PASS missing-role -> shape_invalid (role required)")

    # Case-insensitivity on `## Verdict` heading and vocabulary.
    case_variant = (
        HAPPY.replace("## Verdict", "## verdict").replace("Approve", "APPROVE")
    )
    r = classify_verdict_shape(case_variant)
    if r["shape"] != "verdict_shaped" or r["verdict_vocab"] != "approve":
        failures.append(
            f"case-insensitive: unexpected result shape={r['shape']!r} "
            f"vocab={r['verdict_vocab']!r}"
        )
    else:
        print("  PASS case-insensitive (## verdict / APPROVE accepted)")

    # Status `approved` (canonical-verdict shape) is accepted.
    approved = HAPPY.replace("status: completed", "status: approved")
    r = classify_verdict_shape(approved)
    if r["shape"] != "verdict_shaped":
        failures.append(f"status-approved: unexpected result {r!r}")
    else:
        print("  PASS status-approved -> verdict_shaped")

    # `Concur` vocabulary (meta-consolidator pattern).
    concur = HAPPY.replace("Approve\n", "Concur.\n")
    r = classify_verdict_shape(concur)
    if r["shape"] != "verdict_shaped" or r["verdict_vocab"] != "concur":
        failures.append(f"concur: unexpected result {r!r}")
    else:
        print("  PASS concur -> verdict_shaped (vocab=concur)")

    # `Request changes` vocabulary.
    request = HAPPY.replace("Approve\n", "Request changes\n")
    r = classify_verdict_shape(request)
    if r["shape"] != "verdict_shaped" or r["verdict_vocab"] != "request_changes":
        failures.append(f"request-changes: unexpected result {r!r}")
    else:
        print("  PASS request-changes -> verdict_shaped")

    # v1.10.3: Gemini parity can require an H1 heading.
    no_h1 = HAPPY.replace("# Peer review — fixture", "### Peer review — fixture")
    r = classify_verdict_shape(no_h1, require_h1=True)
    if r["shape"] != "shape_invalid" or not any("missing H1" in m for m in r["missing"]):
        failures.append(f"require-h1: unexpected result {r!r}")
    else:
        print("  PASS require-h1 -> shape_invalid (missing H1 rejected)")

    # v1.10.3: natural-language verifier term stays rejected; prompts
    # must use canonical Approve instead.
    verified = HAPPY.replace("Approve\n", "Verified\n")
    r = classify_verdict_shape(verified)
    if r["shape"] != "shape_invalid" or not any("verdict-verified-rejected" in m for m in r["missing"]):
        failures.append(f"verified-rejected: unexpected result {r!r}")
    else:
        print("  PASS verified-rejected -> shape_invalid")

    labeled = HAPPY.replace("Approve\n", "Verdict: Approve\n")
    r = classify_verdict_shape(labeled)
    if r["shape"] != "shape_invalid" or not any("verdict-line-labeled" in m for m in r["missing"]):
        failures.append(f"labeled-verdict: unexpected result {r!r}")
    else:
        print("  PASS labeled-verdict -> shape_invalid")

    # ------------------------------------------------------------------
    # Issue #217 — agent-loop-narrated verdict promotion candidacy.
    #
    # An agentic CLI (opencode/GLM) narrates each read/tool step before
    # emitting the canonical artifact. Before the fix, the bounded
    # preamble caps (8 lines / 500 chars) were too tight: this genuine
    # concurrence failed the fence search and F36 dropped it as
    # malformed-output. It must now strip to a verdict-shaped artifact,
    # while true garbage and any artifact-shaped (heading/fence) preamble
    # still fail CLOSED.
    #
    # NON-VACUITY: the narration below is 12 non-blank lines / >600 chars,
    # i.e. it genuinely exceeds the OLD caps. We assert that too, so a
    # regression that narrows the caps back re-breaks this case.
    narration_lines = [
        "I'll review the route-reliability slice now.",
        "Reading scripts/_lib/verdict_shape.py to understand the predicate.",
        "Checking scripts/dispatch-family-review.sh for the F36 promotion path.",
        "Cross-checking the acceptance criteria against the handoff scope.",
        "Inspecting the non-vacuous fixture and its negative control.",
        "Verifying the frontmatter binding matches the dispatch intent.",
        "Confirming the ## Verdict section uses a bare vocabulary word.",
        "Re-reading the preamble-cap guard to confirm it fails closed.",
        "Tracing the raw_transcript_promoted provenance fields.",
        "Everything checks out; the caps are widened without a new hole.",
        "I have finished my analysis and will emit the canonical artifact.",
        "Here is my strict-P3 verdict:",
    ]
    AGENT_LOOP_NARRATED = "\n".join(narration_lines) + "\n" + HAPPY.replace(
        "family: claude-sonnet", "family: glm"
    ).replace("Approve\n", "Concur\n")

    nonblank = len([ln for ln in narration_lines if ln.strip()])
    chars_before = AGENT_LOOP_NARRATED.index("---")
    if nonblank <= 8 or chars_before <= 500:
        failures.append(
            "agent-loop non-vacuity: narration must exceed the OLD 8-line / "
            f"500-char caps (got {nonblank} lines / {chars_before} chars)"
        )
    # Old caps must have rejected this (proves the widening is load-bearing).
    _old = strip_bounded_leading_preamble(
        AGENT_LOOP_NARRATED, max_lines=8, max_chars=500
    )[1]
    if _old.get("preamble_stripped"):
        failures.append(
            "agent-loop non-vacuity: OLD caps unexpectedly stripped the "
            "narration — the widened caps would not be load-bearing"
        )
    stripped, meta = strip_bounded_leading_preamble(AGENT_LOOP_NARRATED)
    r = classify_verdict_shape(stripped, require_h1=True)
    if not meta.get("preamble_stripped") or r["shape"] != "verdict_shaped" or r["verdict_vocab"] != "concur":
        failures.append(
            f"agent-loop-narrated: meta={meta!r} shape={r['shape']!r} "
            f"vocab={r['verdict_vocab']!r} (expected stripped -> verdict_shaped/concur)"
        )
    else:
        print("  PASS agent-loop-narrated -> stripped -> verdict_shaped (vocab=concur)")

    # NEGATIVE CONTROL 1 — true garbage: long agent chatter with NO
    # frontmatter fence at all must NOT be promotable (no bounded fence).
    GARBAGE = "\n".join(
        f"[step {i}] still working, no verdict emitted yet, just narration."
        for i in range(20)
    ) + "\n"
    g_text, g_meta = strip_bounded_leading_preamble(GARBAGE)
    g_res = classify_verdict_shape(g_text, require_h1=True)
    if g_meta.get("preamble_stripped") or g_res["shape"] != "shape_invalid":
        failures.append(
            f"garbage-negative-control: meta={g_meta!r} shape={g_res['shape']!r} "
            "(expected NOT stripped and shape_invalid)"
        )
    else:
        print("  PASS garbage-negative-control -> not stripped -> shape_invalid")

    # NEGATIVE CONTROL 2 — tool-output / artifact-shape impersonation: the
    # preamble contains a code fence (a smuggled artifact / tool echo). The
    # markdown-artifact guard must refuse the strip so nothing is promoted.
    IMPERSONATION = (
        "Here is the tool output I captured:\n"
        "```markdown\n"
        "---\nfake: frontmatter\n---\n"
        "## Verdict\nApprove\n"
        "```\n"
        "And now my real answer:\n"
    ) + HAPPY
    i_text, i_meta = strip_bounded_leading_preamble(IMPERSONATION)
    if i_meta.get("preamble_stripped") or "markdown artifact" not in i_meta.get("preamble_strip_reason", ""):
        failures.append(
            f"impersonation-negative-control: meta={i_meta!r} "
            "(expected NOT stripped, reason names markdown artifact)"
        )
    else:
        print("  PASS impersonation-negative-control -> not stripped (markdown-artifact guard)")

    # ------------------------------------------------------------------
    # Issue #217 B.1 review finding P2-1 — CRLF line endings.
    #
    # `strip_bounded_leading_preamble` slices a keepends line list so the
    # promoted bytes stay a byte-exact suffix of the input. That made the
    # fence detector see "---\r\n", which `^[ \t]*---[ \t]*$` does NOT
    # match (`$` does not match across `\r`, and `\r` is not in
    # `[ \t]`) — so a CRLF input skipped the fence search and got
    # "no bounded frontmatter fence" (fail-closed, never a promotion).
    # The helper now matches fences against the terminator-free
    # splitlines() view, so it no longer depends on the caller having
    # normalized newlines. Scope note: every in-repo caller DID normalize
    # (universal-newline text reads), so no shipped dispatch path was
    # losing CRLF verdicts — this pins the helper's own contract, which is
    # where the defect actually was.
    #
    # NON-VACUITY: this block FAILS if the CRLF fix is reverted. The
    # byte-identical LF input is asserted alongside it, so the case
    # isolates line endings as the only variable, and the CRLF input is
    # asserted to actually be CRLF (no bare LF anywhere).
    CRLF_NARRATED = AGENT_LOOP_NARRATED.replace("\n", "\r\n")
    if "\r\n" not in CRLF_NARRATED or "\n" in CRLF_NARRATED.replace("\r\n", ""):
        failures.append(
            "crlf non-vacuity: the CRLF input must use \\r\\n exclusively"
        )
    lf_text, lf_meta = strip_bounded_leading_preamble(AGENT_LOOP_NARRATED)
    lf_res = classify_verdict_shape(lf_text, require_h1=True)
    c_text, c_meta = strip_bounded_leading_preamble(CRLF_NARRATED)
    c_res = classify_verdict_shape(c_text, require_h1=True)
    crlf_problems: list[str] = []
    if not c_meta.get("preamble_stripped"):
        crlf_problems.append(
            f"CRLF preamble not stripped (reason={c_meta.get('preamble_strip_reason')!r})"
        )
    if c_res["shape"] != "verdict_shaped" or c_res["verdict_vocab"] != "concur":
        crlf_problems.append(
            f"CRLF shape={c_res['shape']!r} vocab={c_res['verdict_vocab']!r} "
            "(expected verdict_shaped/concur)"
        )
    # Line endings must be the ONLY difference: same fence index, same
    # classification as the LF twin.
    if c_meta.get("preamble_stripped_lines") != lf_meta.get("preamble_stripped_lines"):
        crlf_problems.append(
            f"CRLF stripped {c_meta.get('preamble_stripped_lines')!r} lines vs "
            f"LF {lf_meta.get('preamble_stripped_lines')!r} — line endings must not shift the fence"
        )
    if (c_res["shape"], c_res["verdict_vocab"]) != (lf_res["shape"], lf_res["verdict_vocab"]):
        crlf_problems.append("CRLF/LF classification parity broken")
    # The promoted bytes must remain a byte-exact CRLF suffix of the input
    # (the caller re-hashes them; a normalizing rewrite would break F36).
    if c_meta.get("preamble_stripped") and not CRLF_NARRATED.endswith(c_text):
        crlf_problems.append("promoted CRLF bytes are not a byte-exact suffix of the input")
    if c_meta.get("preamble_stripped") and "\r\n" not in c_text:
        crlf_problems.append("promoted bytes lost their CRLF terminators")
    if crlf_problems:
        failures.append("crlf-agent-loop-narrated: " + "; ".join(crlf_problems))
    else:
        print("  PASS crlf-agent-loop-narrated -> stripped -> verdict_shaped (LF parity, bytes exact)")

    # CRLF must NOT weaken any guard. Every negative control is replayed
    # with CRLF terminators and must still fail CLOSED for the SAME
    # reason as its LF twin: a `#` heading, a ``` fence, or a `~~~` fence
    # in the preamble refuses the whole strip, and garbage with no fence
    # stays unstripped.
    SMUGGLED_HEADING = (
        "I finished reviewing the slice.\n"
        "## Verdict\n"
        "Approve\n"
        "And here is the artifact I promised:\n"
    ) + HAPPY
    TILDE_IMPERSONATION = (
        "Captured tool output follows:\n"
        "~~~\n"
        "---\nfake: frontmatter\n---\n"
        "## Verdict\nApprove\n"
        "~~~\n"
        "My real answer:\n"
    ) + HAPPY
    crlf_guard_cases = (
        ("impersonation", IMPERSONATION, "markdown artifact"),
        ("smuggled-heading", SMUGGLED_HEADING, "markdown artifact"),
        ("tilde-fence", TILDE_IMPERSONATION, "markdown artifact"),
        ("garbage", GARBAGE, "no bounded frontmatter fence"),
    )
    guard_problems: list[str] = []
    for name, lf_src, expected_reason in crlf_guard_cases:
        crlf_src = lf_src.replace("\n", "\r\n")
        for variant, src in (("LF", lf_src), ("CRLF", crlf_src)):
            _t, _m = strip_bounded_leading_preamble(src)
            _r = classify_verdict_shape(_t, require_h1=True)
            if _m.get("preamble_stripped"):
                guard_problems.append(f"{name}/{variant} was stripped (must fail closed)")
            if expected_reason not in _m.get("preamble_strip_reason", ""):
                guard_problems.append(
                    f"{name}/{variant} reason={_m.get('preamble_strip_reason')!r} "
                    f"(expected to name {expected_reason!r})"
                )
            if _r["shape"] == "verdict_shaped":
                guard_problems.append(f"{name}/{variant} classified verdict_shaped (must not promote)")
    if guard_problems:
        failures.append("crlf-guard-parity: " + "; ".join(guard_problems))
    else:
        print("  PASS crlf-guard-parity -> heading/```/~~~/no-fence still fail CLOSED on LF and CRLF")

    if failures:
        print()
        print("verdict-shape-predicate-fixture: FAIL")
        for f in failures:
            print(f"  {f}")
        return 1

    print()
    print("verdict-shape-predicate-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(run())
