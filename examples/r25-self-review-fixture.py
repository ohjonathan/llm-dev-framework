"""R-25 (Gemini ADV-04) + F34 (v1.7.0, Issue #18) regression fixture —
self-review detection across legacy and explicit-identity intent shapes.

Reproduces the B8.5 check in verify-family-dispatch.sh across two
branches:

Legacy branch (≤v1.6.2 intents with only authoring_session_family):
  case A: verdict.family != intent.authoring_session_family
          -> no trigger (cross-family review, healthy)
  case B: verdict.family == intent.authoring_session_family
          AND `self_review: true` absent
          -> TRIGGER advisory (self-review proxy violated; P13 Rule 2)
  case C: verdict.family == intent.authoring_session_family
          AND `self_review: true` present
          -> no trigger (self-review with caveat; allowed)
  case D: orchestrator-consolidation entry
          -> no trigger (not a CLI-dispatched review)

F34 branch (v1.7.0 intents with deliverable_author_family[ies]):
  case A2: reviewer family NOT in author set, regardless of
           authoring_session_family / meta_orchestrator_family
           -> no trigger (Claude artifact reviewed by GPT-via-codex
              under a GPT-family meta-orchestrator session is HEALTHY)
  case B2: reviewer family overlaps author set, no caveat
           -> TRIGGER HARD (no advisory; explicit identity)
  case C2: reviewer family overlaps author set, self_review: true
           -> no trigger
  case D2: orchestrator-consolidation entry
           -> no trigger
  case E2: multi-author deliverable, reviewer overlaps one author
           -> TRIGGER HARD (any-overlap is self-review)
  case F2: explicit identity intent with empty author set
           (deliverable_author_families: []) falls back to legacy
           proxy semantics
  case G2: meta_orchestrator_family alone does NOT trigger self-review

Pure-logic fixture — no subprocess, no tmp files.
"""

import sys


def b8_5_triggers_legacy(verdict_frontmatter, authoring_session_family, is_orch_consolidation):
    """Port of the legacy B8.5 check (≤v1.6.2 intents) in verify-family-dispatch.sh.

    Returns True when the legacy advisory check should emit a FAIL problem.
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


# Back-compat alias: the original fixture exposed `b8_5_triggers` as the
# top-level name. Preserve it so any downstream callers (other fixtures,
# external CI) keep working unchanged.
b8_5_triggers = b8_5_triggers_legacy


def b8_5_triggers_v17(
    verdict_frontmatter,
    deliverable_author_family,
    deliverable_author_families,
    authoring_session_family,
    is_orch_consolidation,
):
    """Port of the F34 (v1.7.0) B8.5 check in verify-family-dispatch.sh.

    Returns (triggered, advisory_ok) tuple:
      triggered: True when B8.5 should emit a problem.
      advisory_ok: False when the trigger is a hard fail (explicit
                   identity intent); True when it falls back to the
                   legacy proxy (no explicit author set declared).

    Mirrors the bash-script logic: when an explicit author set is
    present, the trigger is hard; otherwise the legacy advisory
    branch runs.
    """
    verdict_family = verdict_frontmatter.get("family")
    if not verdict_family:
        return (False, True)
    if is_orch_consolidation:
        return (False, True)
    if verdict_frontmatter.get("self_review"):
        return (False, True)
    # Build explicit author set.
    author_set = set()
    if deliverable_author_family:
        author_set.add(deliverable_author_family)
    if deliverable_author_families:
        author_set.update(deliverable_author_families)
    if author_set:
        if verdict_family in author_set:
            return (True, False)  # hard fail
        return (False, True)
    # Legacy fallback when no explicit author set.
    if authoring_session_family and verdict_family == authoring_session_family:
        return (True, True)  # advisory
    return (False, True)


def main():
    failures = []

    # ----- Legacy branch (≤v1.6.2 intents) -----

    # case A: cross-family, healthy
    vf = {"family": "codex", "self_review": False}
    if b8_5_triggers_legacy(vf, "claude", False):
        failures.append("case A (cross-family): must NOT trigger")

    # case B: self-review without caveat -> TRIGGER
    vf = {"family": "claude"}
    if not b8_5_triggers_legacy(vf, "claude", False):
        failures.append("case B (self-review without self_review: true): must TRIGGER")

    # case C: self-review with caveat
    vf = {"family": "claude", "self_review": True}
    if b8_5_triggers_legacy(vf, "claude", False):
        failures.append("case C (self-review with caveat): must NOT trigger")

    # case D: orchestrator-consolidation skips the check
    vf = {"family": "claude"}
    if b8_5_triggers_legacy(vf, "claude", True):
        failures.append("case D (orchestrator-consolidation): must NOT trigger regardless of fm")

    # case E: verdict frontmatter missing family field
    vf = {"self_review": False}
    if b8_5_triggers_legacy(vf, "claude", False):
        failures.append("case E (missing verdict.family): must NOT trigger")

    # case F: intent missing authoring_session_family
    vf = {"family": "claude"}
    if b8_5_triggers_legacy(vf, "", False):
        failures.append("case F (missing authoring_session_family): must NOT trigger")

    # case G: self_review key present but falsy (e.g., False or empty string)
    # Not yet `self_review: true`. Must still trigger.
    vf = {"family": "claude", "self_review": False}
    if not b8_5_triggers_legacy(vf, "claude", False):
        failures.append("case G (self_review: false): must TRIGGER — only truthy counts as caveat")

    # ----- F34 branch (v1.7.0 explicit identity intents) -----

    # case A2: Claude-authored artifact reviewed by GPT-via-codex under
    # a GPT-family meta-orchestrator session. Reviewer family (gpt) is
    # NOT in author set ({claude-opus}). Healthy — no trigger.
    vf = {"family": "gpt"}
    triggered, advisory_ok = b8_5_triggers_v17(
        vf,
        deliverable_author_family="claude-opus",
        deliverable_author_families=[],
        authoring_session_family="gpt",
        is_orch_consolidation=False,
    )
    if triggered:
        failures.append(
            "case A2 (cross-family explicit identity): must NOT trigger "
            "(Claude artifact + GPT reviewer + GPT meta-orchestrator is healthy)"
        )

    # case B2: reviewer family overlaps explicit author set, no caveat
    # -> HARD trigger (advisory_ok=False).
    vf = {"family": "gpt"}
    triggered, advisory_ok = b8_5_triggers_v17(
        vf,
        deliverable_author_family="gpt",
        deliverable_author_families=[],
        authoring_session_family="codex",
        is_orch_consolidation=False,
    )
    if not triggered or advisory_ok:
        failures.append(
            "case B2 (explicit self-review without caveat): must HARD-trigger "
            "(advisory_ok=False)"
        )

    # case C2: reviewer family overlaps author set, self_review: true
    # -> no trigger.
    vf = {"family": "gpt", "self_review": True}
    triggered, _ = b8_5_triggers_v17(
        vf,
        deliverable_author_family="gpt",
        deliverable_author_families=[],
        authoring_session_family="codex",
        is_orch_consolidation=False,
    )
    if triggered:
        failures.append("case C2 (explicit self-review with caveat): must NOT trigger")

    # case D2: orchestrator-consolidation skips the check.
    vf = {"family": "gpt"}
    triggered, _ = b8_5_triggers_v17(
        vf,
        deliverable_author_family="gpt",
        deliverable_author_families=[],
        authoring_session_family="codex",
        is_orch_consolidation=True,
    )
    if triggered:
        failures.append("case D2 (orchestrator-consolidation explicit): must NOT trigger")

    # case E2: multi-author deliverable, reviewer overlaps ONE author
    # -> HARD trigger (any-overlap is self-review).
    vf = {"family": "codex"}
    triggered, advisory_ok = b8_5_triggers_v17(
        vf,
        deliverable_author_family="claude-opus",
        deliverable_author_families=["codex", "claude-opus"],
        authoring_session_family="codex",
        is_orch_consolidation=False,
    )
    if not triggered or advisory_ok:
        failures.append(
            "case E2 (multi-author overlap): must HARD-trigger when reviewer "
            "is in author set"
        )

    # case F2: explicit identity intent with empty author set falls back
    # to legacy proxy semantics (advisory trigger only).
    vf = {"family": "claude"}
    triggered, advisory_ok = b8_5_triggers_v17(
        vf,
        deliverable_author_family="",
        deliverable_author_families=[],
        authoring_session_family="claude",
        is_orch_consolidation=False,
    )
    if not triggered or not advisory_ok:
        failures.append(
            "case F2 (empty author set): must fall back to legacy advisory trigger"
        )

    # case G2: meta_orchestrator_family alone does NOT trigger self-review.
    # The script's v1.7.0 logic ignores meta_orchestrator_family for B8.5.
    # We simulate by passing an author set that does NOT overlap reviewer
    # even though meta_orchestrator_family does.
    vf = {"family": "gpt"}
    triggered, _ = b8_5_triggers_v17(
        vf,
        deliverable_author_family="claude-opus",
        deliverable_author_families=[],
        # meta_orchestrator_family is gpt but not consumed by the function
        authoring_session_family="",
        is_orch_consolidation=False,
    )
    if triggered:
        failures.append(
            "case G2 (meta_orchestrator_family proxy): must NOT trigger "
            "(F34 forbids meta-orchestrator as self-review proxy)"
        )

    if failures:
        print(
            "R-25 self-review fixture: FAIL — " + str(len(failures)) + " failure(s):",
            file=sys.stderr,
        )
        for f in failures:
            print(f"    ↳ {f}", file=sys.stderr)
        sys.exit(1)

    print(
        "R-25 self-review fixture: PASS — legacy proxy semantics intact "
        "(cases A–G); F34 v1.7.0 explicit-identity branch (cases A2–G2) "
        "hard-fails on author/reviewer overlap, exempts cross-family "
        "substrate routing, exempts meta-orchestrator-only matches, and "
        "falls back to legacy when no explicit author set."
    )


if __name__ == "__main__":
    main()
