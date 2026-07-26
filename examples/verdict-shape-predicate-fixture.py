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

    # ------------------------------------------------------------------
    # Issue #217 POST-BOARD CORRECTION (maintainer falsification pass,
    # finding P1-A). The board-approved head only WIDENED the preamble caps
    # (8/500 -> 64/6000) and kept a lexical allowlist refusing any preamble
    # line opening with `#`, ``` or ~~~. That moved the failure threshold; it
    # did not close #217, which documents 102-line transcripts and
    # markdown/tool-output preambles. Every positive case below FAILS against
    # the pre-correction predicate (asserted explicitly via the legacy caps)
    # and passes only with structural final-document extraction.
    #
    # `strip_bounded_leading_preamble` with EXPLICIT caps still runs the legacy
    # bounded algorithm — that is how these non-vacuity assertions pin what the
    # old code rejected. Every shipped call site passes no caps.
    def old_caps_rejected(src: str) -> bool:
        """True when the pre-correction 64/6000 predicate refused the strip."""
        return not strip_bounded_leading_preamble(
            src, max_lines=64, max_chars=6000
        )[1].get("preamble_stripped")

    def expect_promoted(name: str, src: str, vocab: str = "concur") -> None:
        if not old_caps_rejected(src):
            failures.append(
                f"{name} non-vacuity: the pre-correction 64/6000 predicate "
                "already accepted this input, so the case proves nothing"
            )
        text, meta = strip_bounded_leading_preamble(src, require_h1=True)
        res = classify_verdict_shape(text, require_h1=True)
        problems: list[str] = []
        if not meta.get("preamble_stripped"):
            problems.append(f"not stripped (reason={meta.get('preamble_strip_reason')!r})")
        if res["shape"] != "verdict_shaped" or res["verdict_vocab"] != vocab:
            problems.append(f"shape={res['shape']!r} vocab={res['verdict_vocab']!r}")
        # No fabrication: promoted bytes are always an exact suffix of the input.
        if not src.endswith(text):
            problems.append("promoted bytes are not a byte-exact suffix of the input")
        if problems:
            failures.append(f"{name}: " + "; ".join(problems))
        else:
            print(f"  PASS {name} -> stripped -> verdict_shaped (vocab={vocab})")

    def expect_closed(name: str, src: str) -> None:
        text, meta = strip_bounded_leading_preamble(src, require_h1=True)
        res = classify_verdict_shape(text, require_h1=True)
        problems: list[str] = []
        if meta.get("preamble_stripped"):
            problems.append("was stripped (must fail CLOSED)")
        if res["shape"] == "verdict_shaped":
            problems.append("classified verdict_shaped (must not promote)")
        if problems:
            failures.append(
                f"{name}: " + "; ".join(problems)
                + f" reason={meta.get('preamble_strip_reason')!r}"
            )
        else:
            print(f"  PASS {name} -> fails CLOSED ({meta.get('preamble_strip_reason')})")

    GLM_HAPPY = HAPPY.replace("family: claude-sonnet", "family: glm").replace(
        "Approve\n", "Concur\n"
    )

    # (1) The 102-line transcript #217 actually documents.
    TRANSCRIPT_102 = "".join(
        f"[{i:03d}] read scripts/_lib/verdict_shape.py and recorded a note.\n"
        for i in range(1, 103)
    ) + GLM_HAPPY
    _pre102 = TRANSCRIPT_102[: TRANSCRIPT_102.index("---")]
    if len([ln for ln in _pre102.splitlines() if ln.strip()]) != 102:
        failures.append("transcript-102 non-vacuity: preamble is not 102 nonblank lines")
    expect_promoted("issue-217-102-line-transcript", TRANSCRIPT_102)

    # (2) A preamble over the 6000-character cap.
    LONG_CHARS = "".join(
        f"[{i:02d}] " + ("narration that is deliberately verbose. " * 9) + "\n"
        for i in range(1, 21)
    ) + GLM_HAPPY
    if LONG_CHARS.index("---") <= 6000:
        failures.append("long-chars non-vacuity: preamble does not exceed 6000 chars")
    expect_promoted("issue-217-over-6000-char-preamble", LONG_CHARS)

    # (3a) A legitimate markdown HEADING preamble. A `#` line in narration was
    #      fatal under the lexical allowlist; it must not be any more.
    HEADING_PREAMBLE = (
        "# Review log\n"
        "\n"
        "## Files inspected\n"
        "\n"
        "- scripts/_lib/verdict_shape.py\n"
        "- scripts/dispatch-family-review.sh\n"
        "\n"
        "## Conclusion\n"
        "\n"
        "The caps are the defect. Emitting the canonical artifact now.\n"
    ) + GLM_HAPPY
    expect_promoted("issue-217-heading-preamble", HEADING_PREAMBLE)

    # (3b) A legitimate FENCED TOOL-OUTPUT preamble. The fenced region even
    #      contains `---` lines; the fence machine must not read those as
    #      document boundaries.
    FENCED_TOOL_OUTPUT = (
        "Running the verifier before I answer:\n"
        "\n"
        "```console\n"
        "$ bash scripts/verify-schema.sh\n"
        "---\n"
        "schema: ok\n"
        "---\n"
        "exit 0\n"
        "```\n"
        "\n"
        "~~~text\n"
        "tail of the log\n"
        "~~~\n"
        "\n"
        "Tool output above is evidence, not my verdict. Here is the artifact:\n"
    ) + GLM_HAPPY
    expect_promoted("issue-217-fenced-tool-output-preamble", FENCED_TOOL_OUTPUT)

    # (3c) COMPANION NEGATIVE CONTROL for (3b) — the load-bearing one. A
    #      COMPLETE, otherwise-valid verdict smuggled INSIDE a fence, with no
    #      verdict outside it, must never be promoted. That is what tool-output
    #      impersonation actually means, and it is now caught STRUCTURALLY (the
    #      fenced region is not a candidate) rather than lexically.
    SMUGGLED_IN_FENCE = (
        "Here is the tool output I captured:\n"
        "```markdown\n"
        + GLM_HAPPY
        + "```\n"
        "That was a file I read, not my own verdict.\n"
    )
    expect_closed("issue-217-smuggled-verdict-in-fence", SMUGGLED_IN_FENCE)

    # (3d) The discriminating pair: the SAME smuggled fenced verdict, but with
    #      the reviewer's real verdict outside the fence. The real one must be
    #      promoted and the fenced decoy ignored — the verdict vocabulary proves
    #      which document was chosen (decoy says Approve, real says Concur).
    DECOY_PLUS_REAL = (
        "Here is a verdict I found in another file:\n"
        "```markdown\n"
        + GLM_HAPPY.replace("Concur\n", "Approve\n")
        + "```\n"
        "My own verdict follows:\n"
    ) + GLM_HAPPY
    expect_promoted("issue-217-fenced-decoy-real-verdict-wins", DECOY_PLUS_REAL, vocab="concur")

    # (3e) AMBIGUITY fails CLOSED: two independently valid, unfenced candidate
    #      documents. The old caps had NO such rule — they took the first `---`.
    TWO_VALID = (
        "First draft:\n" + GLM_HAPPY + "\nOn reflection, revised:\n" + GLM_HAPPY
    )
    expect_closed("issue-217-ambiguous-two-verdicts", TWO_VALID)

    # (3f) An UNCLOSED fence masks the remainder — indistinguishable from tool
    #      output that swallowed the rest of the transcript.
    UNCLOSED_FENCE = "Dumping the file I read:\n```\nsome log line\n" + GLM_HAPPY
    expect_closed("issue-217-unclosed-fence", UNCLOSED_FENCE)

    # (3g) TRUNCATION stays fatal: narration then a cut-off frontmatter with no
    #      closing fence, no H1, and no verdict section.
    TRUNCATED = (
        "".join(f"[{i:03d}] narrating.\n" for i in range(1, 80))
        + "---\nphase: B.1\nrole: peer\n"
    )
    expect_closed("issue-217-truncated-stream", TRUNCATED)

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

    # CRLF must change NOTHING about the corrected contract. Every case above
    # is replayed with CRLF terminators and must reach the SAME verdict as its
    # LF twin — both the ones that must now be PROMOTED (headings, fenced tool
    # output, long narration) and the ones that must fail CLOSED (a verdict
    # smuggled inside a fence, ambiguity, an unclosed fence, truncation,
    # garbage). Line endings must never be the deciding variable.
    #
    # POST-BOARD CORRECTION (P1-A): the previous version of this block asserted
    # that a `#` heading or a ``` / ~~~ fence anywhere in the preamble refused
    # the strip. Those assertions encoded the lexical allowlist that WAS the
    # #217 defect, so they are replaced — not deleted — by the sharper
    # structural contract below.
    crlf_promote_cases = (
        ("transcript-102", TRANSCRIPT_102, "concur"),
        ("long-chars", LONG_CHARS, "concur"),
        ("heading-preamble", HEADING_PREAMBLE, "concur"),
        ("fenced-tool-output", FENCED_TOOL_OUTPUT, "concur"),
        ("fenced-decoy-real-wins", DECOY_PLUS_REAL, "concur"),
    )
    crlf_closed_cases = (
        ("smuggled-in-fence", SMUGGLED_IN_FENCE),
        ("ambiguous-two-verdicts", TWO_VALID),
        ("unclosed-fence", UNCLOSED_FENCE),
        ("truncated", TRUNCATED),
        ("garbage", GARBAGE),
    )
    guard_problems: list[str] = []
    for name, lf_src, vocab in crlf_promote_cases:
        crlf_src = lf_src.replace("\n", "\r\n")
        results = {}
        for variant, src in (("LF", lf_src), ("CRLF", crlf_src)):
            _t, _m = strip_bounded_leading_preamble(src, require_h1=True)
            _r = classify_verdict_shape(_t, require_h1=True)
            results[variant] = (_m.get("preamble_stripped"), _r["shape"], _r["verdict_vocab"])
            if not _m.get("preamble_stripped"):
                guard_problems.append(
                    f"{name}/{variant} not stripped (reason={_m.get('preamble_strip_reason')!r})"
                )
            if _r["shape"] != "verdict_shaped" or _r["verdict_vocab"] != vocab:
                guard_problems.append(
                    f"{name}/{variant} shape={_r['shape']!r} vocab={_r['verdict_vocab']!r}"
                )
            if _m.get("preamble_stripped") and not src.endswith(_t):
                guard_problems.append(f"{name}/{variant} promoted bytes are not a byte-exact suffix")
            if variant == "CRLF" and _m.get("preamble_stripped") and "\r\n" not in _t:
                guard_problems.append(f"{name}/CRLF promoted bytes lost their CRLF terminators")
        if results["LF"] != results["CRLF"]:
            guard_problems.append(f"{name}: LF/CRLF parity broken {results!r}")
    for name, lf_src in crlf_closed_cases:
        for variant, src in (("LF", lf_src), ("CRLF", lf_src.replace("\n", "\r\n"))):
            _t, _m = strip_bounded_leading_preamble(src, require_h1=True)
            _r = classify_verdict_shape(_t, require_h1=True)
            if _m.get("preamble_stripped"):
                guard_problems.append(f"{name}/{variant} was stripped (must fail CLOSED)")
            if _r["shape"] == "verdict_shaped":
                guard_problems.append(f"{name}/{variant} classified verdict_shaped (must not promote)")
    if guard_problems:
        failures.append("crlf-guard-parity: " + "; ".join(guard_problems))
    else:
        print("  PASS crlf-guard-parity -> promote/fail-closed decisions identical on LF and CRLF")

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
