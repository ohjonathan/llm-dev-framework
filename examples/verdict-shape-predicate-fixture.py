#!/usr/bin/env python3
"""F35 fixture — exercise scripts/_lib/verdict_shape.py against a
canonical truth table.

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
"""
from __future__ import annotations

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
bundle = here.parent
sys.path.insert(0, str(bundle / "scripts" / "_lib"))

from verdict_shape import classify_verdict_shape  # noqa: E402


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
