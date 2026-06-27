#!/usr/bin/env python3
"""I90 fixture — exercise the `retro_shaped` artifact class added to
scripts/_lib/verdict_shape.py (issue #90), with the smuggling guard
fail-closed.

The retro class lets a closeout/retrospective narrative land in its
natural shape (frontmatter + a retro section, NO `## Verdict`) instead
of being contorted into a verdict artifact. The HARD invariant is the
smuggling guard: `retro_shaped` MUST NOT be a way to slip a
verdict-bearing/normal artifact past the `## Verdict` gate.

Mandatory negative-fixture rows (fail-closed):
  - SMUGGLED: a verdict-bearing artifact tagged `retro_shaped` to skip
    `## Verdict` -> REJECTED (shape_invalid, retro-smuggling-rejected).
  - GENUINE: a real retro (frontmatter + `## Retro` content, no
    `## Verdict`) -> ACCEPTED as `retro_shaped`.
  - NORMAL verdict artifact (not tagged retro) -> still requires
    `## Verdict` (classify_verdict_shape unchanged).

Plus dispatcher routing, backward-compat, and edge-case spot-checks.
Exit 0 on pass; non-zero on any unexpected classification. Registered
in scripts/verify-all.sh.
"""
from __future__ import annotations

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
bundle = here.parent
sys.path.insert(0, str(bundle / "scripts" / "_lib"))

from verdict_shape import (  # noqa: E402
    classify_artifact_shape,
    classify_verdict_shape,
    validate_retro_shaped,
)


# ---------------------------------------------------------------------------
# Genuine retro: frontmatter binding + a retro section, NO `## Verdict`.
# ---------------------------------------------------------------------------
GENUINE_RETRO = """---
id: t6-closeout-retro-D.6-claude-sonnet-closeout
deliverable_id: t6-closeout
phase: D.6
role: closeout
family: claude-sonnet
status: completed
artifact_class: retro
---

# T6 closeout retro

## What went well
The smuggling guard landed with a fail-closed negative fixture.

## What hurt
Four dispatch attempts before the retro was recognized in its natural
shape — exactly the friction issue #90 describes.

## Carry-forward
Teach the closeout phase to accept `retro_shaped`.
"""

# Same retro, using `## Retrospective` and `retro_shaped: true` flag.
GENUINE_RETRO_ALT = """---
id: x
deliverable_id: x
phase: D.6
role: closeout
family: codex
status: approved
retro_shaped: true
---

# Closeout

## Retrospective
Narrative content, no verdict to render.
"""

# ---------------------------------------------------------------------------
# THE SMUGGLED ARTIFACT: a verdict-bearing artifact (full `## Verdict` +
# bare verdict line) that ALSO claims to be a retro to skip the verdict
# gate. MUST be REJECTED. We give it a token retro section too, to prove
# that having a retro section does NOT excuse carrying a real verdict.
# ---------------------------------------------------------------------------
SMUGGLED_VERDICT_AS_RETRO = """---
id: smuggle
deliverable_id: smuggle
phase: B.1
role: adversarial
family: gemini
status: completed
artifact_class: retro
---

# Disguised verdict

## Retrospective
This heading is window-dressing.

## Verdict
Approve
"""

# A verdict-bearing artifact tagged retro but WITHOUT any retro section
# (pure laundering attempt). Must also be REJECTED.
SMUGGLED_NO_RETRO_SECTION = """---
id: smuggle2
deliverable_id: smuggle2
phase: B.1
role: adversarial
family: gemini
status: completed
artifact_class: retro
---

# Disguised verdict, no retro section

## Verdict
Reject
"""

# ---------------------------------------------------------------------------
# A normal verdict artifact, NOT tagged retro. Must keep classifying as
# verdict (unchanged behavior) and must still require `## Verdict`.
# ---------------------------------------------------------------------------
NORMAL_VERDICT = """---
id: normal
deliverable_id: normal
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review

## Verdict
Approve
"""

# A normal (non-retro) artifact that is MISSING `## Verdict`. Default
# classification must still reject it for the missing verdict — the
# retro class must not relax this.
NORMAL_MISSING_VERDICT = """---
id: nv
deliverable_id: nv
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review

## Summary
No verdict here and not tagged as a retro.
"""

# A retro that forgot its retro section (just frontmatter + a generic
# heading). Must be rejected for the missing retro section, so the class
# cannot be claimed by an arbitrary narrative.
RETRO_NO_SECTION = """---
id: r
deliverable_id: r
phase: D.6
role: closeout
family: codex
status: completed
---

# Closeout

## Summary
I forgot the retro section.
"""

# A retro missing required frontmatter binding (no `family`). Must be
# rejected — the retro class keeps the same intent-binding requirement.
RETRO_MISSING_FAMILY = """---
id: r
deliverable_id: r
phase: D.6
role: closeout
status: completed
---

# Closeout

## Retro
Narrative.
"""

# A retro with a stray `## Verdict` heading but NO bare-verdict line
# beneath it. This is NOT a smuggled verdict (nothing to launder), so it
# is ACCEPTED as a retro — the guard only fires on a real verdict line.
RETRO_STRAY_VERDICT_HEADING = """---
id: r
deliverable_id: r
phase: D.6
role: closeout
family: codex
status: completed
---

# Closeout

## Retro
Narrative content.

## Verdict
We had no verdict to give; this section is just prose, not a ruling.
"""


def _expect(failures, name, result, want_shape, want_missing_contains=None):
    got = result["shape"]
    if got != want_shape:
        failures.append(
            f"{name}: shape={got!r} expected={want_shape!r} "
            f"missing={result.get('missing')!r}"
        )
        return
    if want_missing_contains is not None:
        joined = " | ".join(result.get("missing", []))
        if want_missing_contains not in joined:
            failures.append(
                f"{name}: missing {want_missing_contains!r} not found in {joined!r}"
            )
            return
    print(f"  PASS {name} -> {got}")


def run() -> int:
    failures: list = []

    # --- Genuine retro accepted as retro_shaped. ---
    _expect(failures, "genuine-retro (validate_retro_shaped)",
            validate_retro_shaped(GENUINE_RETRO), "retro_shaped")
    _expect(failures, "genuine-retro-alt (## Retrospective)",
            validate_retro_shaped(GENUINE_RETRO_ALT), "retro_shaped")

    # Dispatcher auto-routes self-declared retro to retro contract.
    r = classify_artifact_shape(GENUINE_RETRO)
    if r["shape"] != "retro_shaped" or r.get("artifact_class") != "retro":
        failures.append(f"dispatcher-auto-retro: unexpected {r!r}")
    else:
        print("  PASS dispatcher-auto-retro -> retro_shaped (artifact_class=retro)")

    # --- THE SMUGGLING GUARD (mandatory fail-closed). ---
    _expect(failures, "SMUGGLED verdict-as-retro (validate_retro_shaped)",
            validate_retro_shaped(SMUGGLED_VERDICT_AS_RETRO), "shape_invalid",
            "retro-smuggling-rejected")
    # Even via the auto-dispatcher (frontmatter says retro), it is rejected.
    _expect(failures, "SMUGGLED verdict-as-retro (dispatcher auto)",
            classify_artifact_shape(SMUGGLED_VERDICT_AS_RETRO), "shape_invalid",
            "retro-smuggling-rejected")
    _expect(failures, "SMUGGLED no-retro-section (dispatcher auto)",
            classify_artifact_shape(SMUGGLED_NO_RETRO_SECTION), "shape_invalid",
            "retro-smuggling-rejected")

    # A forger cannot escape by forcing expected_class="retro" either.
    _expect(failures, "SMUGGLED forced retro class",
            classify_artifact_shape(SMUGGLED_VERDICT_AS_RETRO,
                                    expected_class="retro"),
            "shape_invalid", "retro-smuggling-rejected")

    # The smuggled artifact IS a valid verdict artifact when sent through
    # the verdict path — proving it really was verdict-bearing and the
    # retro path correctly refused to let it skip that path.
    r = classify_verdict_shape(SMUGGLED_VERDICT_AS_RETRO)
    if r["shape"] != "verdict_shaped":
        failures.append(
            f"smuggled-is-real-verdict: expected verdict_shaped via verdict "
            f"path, got {r!r}"
        )
    else:
        print("  PASS smuggled-is-real-verdict -> verdict_shaped via verdict path")

    # --- Normal verdict artifact: unchanged behavior. ---
    _expect(failures, "normal-verdict (classify_verdict_shape)",
            classify_verdict_shape(NORMAL_VERDICT), "verdict_shaped")
    # Default dispatch (no retro tag) routes to verdict and still requires it.
    r = classify_artifact_shape(NORMAL_VERDICT)
    if r["shape"] != "verdict_shaped" or r.get("artifact_class") != "verdict":
        failures.append(f"dispatcher-default-verdict: unexpected {r!r}")
    else:
        print("  PASS dispatcher-default-verdict -> verdict_shaped")
    _expect(failures, "normal-missing-verdict still rejected",
            classify_artifact_shape(NORMAL_MISSING_VERDICT), "shape_invalid",
            "missing `## Verdict` section")

    # --- A retro must genuinely be a retro. ---
    _expect(failures, "retro-no-section rejected",
            validate_retro_shaped(RETRO_NO_SECTION), "shape_invalid",
            "missing a retro section heading")
    _expect(failures, "retro-missing-family rejected (binding kept)",
            validate_retro_shaped(RETRO_MISSING_FAMILY), "shape_invalid",
            "frontmatter missing key `family`")

    # --- Stray `## Verdict` heading with NO verdict line: accepted. ---
    _expect(failures, "retro-stray-verdict-heading accepted",
            validate_retro_shaped(RETRO_STRAY_VERDICT_HEADING), "retro_shaped")

    # --- Backward-compat: classify_verdict_shape result has no
    #     artifact_class key (only the dispatcher adds it). ---
    r = classify_verdict_shape(NORMAL_VERDICT)
    if "artifact_class" in r:
        failures.append(
            "backward-compat: classify_verdict_shape must NOT add artifact_class"
        )
    else:
        print("  PASS backward-compat (classify_verdict_shape signature unchanged)")

    # --- Non-string input never raises. ---
    for label, val in (("none", None), ("int", 7)):
        r = validate_retro_shaped(val)  # type: ignore[arg-type]
        if r["shape"] != "shape_invalid":
            failures.append(f"non-string-{label}: expected shape_invalid, got {r!r}")
        else:
            print(f"  PASS non-string-{label} -> shape_invalid (no raise)")

    if failures:
        print()
        print("retro-shape-predicate-fixture: FAIL")
        for f in failures:
            print(f"  {f}")
        return 1

    print()
    print("retro-shape-predicate-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(run())
