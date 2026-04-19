"""R-25 (Gemini ADV-04) regression fixture — tactical self-review detection.

Reproduces the B8.5 check in verify-family-dispatch.sh for the four
cases the guard needs to distinguish:

  case A: verdict.family != intent.authoring_session_family
          -> no trigger (cross-family review, healthy)
  case B: verdict.family == intent.authoring_session_family
          AND `self_review: true` absent
          -> TRIGGER (self-review without caveat; P13 Rule 2 violated)
  case C: verdict.family == intent.authoring_session_family
          AND `self_review: true` present
          -> no trigger (self-review with caveat; allowed)
  case D: orchestrator-consolidation entry
          -> no trigger (not a CLI-dispatched review)

This is a tactical closure for v1.3. The scope proxy is
`authoring_session_family` (the orchestrator's family) standing in
for "deliverable-author family." In the common case where the
orchestrator authored the deliverable this is tight; in more
complex cases (orchestrator ≠ author) the proxy can miss. Full
mechanical author-family ≠ reviewer-family enforcement — with a
separate `author_family` manifest field — is tracked as R-31 / #37
for v1.4 and will supersede this check.

Pure-logic fixture — no subprocess, no tmp files.
"""

import sys


def b8_5_triggers(verdict_frontmatter, authoring_session_family, is_orch_consolidation):
    """Port of the B8.5 check in verify-family-dispatch.sh.

    Returns True when the check should emit a FAIL problem.
    """
    verdict_family = verdict_frontmatter.get("family")
    if not verdict_family:
        return False
    if not authoring_session_family:
        return False
    if verdict_family != authoring_session_family:
        return False
    if verdict_frontmatter.get("self_review"):
        return False
    if is_orch_consolidation:
        return False
    return True


def main():
    failures = []

    # case A: cross-family, healthy
    vf = {"family": "codex", "self_review": False}
    if b8_5_triggers(vf, "claude", False):
        failures.append("case A (cross-family): must NOT trigger")

    # case B: self-review without caveat -> TRIGGER
    vf = {"family": "claude"}
    if not b8_5_triggers(vf, "claude", False):
        failures.append("case B (self-review without self_review: true): must TRIGGER")

    # case C: self-review with caveat
    vf = {"family": "claude", "self_review": True}
    if b8_5_triggers(vf, "claude", False):
        failures.append("case C (self-review with caveat): must NOT trigger")

    # case D: orchestrator-consolidation skips the check
    vf = {"family": "claude"}
    if b8_5_triggers(vf, "claude", True):
        failures.append("case D (orchestrator-consolidation): must NOT trigger regardless of fm")

    # case E: verdict frontmatter missing family field
    vf = {"self_review": False}
    if b8_5_triggers(vf, "claude", False):
        failures.append("case E (missing verdict.family): must NOT trigger")

    # case F: intent missing authoring_session_family
    vf = {"family": "claude"}
    if b8_5_triggers(vf, "", False):
        failures.append("case F (missing authoring_session_family): must NOT trigger")

    # case G: self_review key present but falsy (e.g., False or empty string)
    # Not yet `self_review: true`. Must still trigger.
    vf = {"family": "claude", "self_review": False}
    if not b8_5_triggers(vf, "claude", False):
        failures.append("case G (self_review: false): must TRIGGER — only truthy counts as caveat")

    if failures:
        print(
            "R-25 self-review fixture: FAIL — " + str(len(failures)) + " failure(s):",
            file=sys.stderr,
        )
        for f in failures:
            print(f"    ↳ {f}", file=sys.stderr)
        sys.exit(1)

    print(
        "R-25 self-review fixture: PASS — cross-family healthy, self-review "
        "without caveat flagged, self-review with caveat allowed, "
        "orchestrator-consolidation exempt, missing-field cases safe."
    )


if __name__ == "__main__":
    main()
