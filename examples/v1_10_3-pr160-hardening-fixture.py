#!/usr/bin/env python3
"""v1.10.3 PR #160 remediation regression fixture."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
sys.path.insert(0, str(BUNDLE / "scripts" / "_lib"))

from verdict_shape import classify_verdict_shape, strip_bounded_leading_preamble  # noqa: E402


BASE_VERDICT = """---
id: v1103-fixture
deliverable_id: v1103-fixture
phase: B.1
role: peer
family: gemini
status: completed
---

# Fixture Review

## Verdict
Approve
"""


def run(cmd: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd or BUNDLE, text=True, capture_output=True, check=False)


def require(condition: bool, message: str, failures: list[str]) -> None:
    if condition:
        print(f"  PASS {message}")
    else:
        failures.append(message)


def main() -> int:
    failures: list[str] = []

    no_h1 = BASE_VERDICT.replace("# Fixture Review\n\n", "### Fixture Review\n\n")
    r = classify_verdict_shape(no_h1, require_h1=True)
    require(r["shape"] == "shape_invalid" and any("missing H1" in m for m in r["missing"]),
            "Gemini require_h1 rejects heading-only non-H1 output", failures)

    verified = BASE_VERDICT.replace("Approve", "Verified")
    r = classify_verdict_shape(verified)
    require(r["shape"] == "shape_invalid" and any("verdict-verified-rejected" in m for m in r["missing"]),
            "Verified verdict is rejected with named diagnostic", failures)

    labeled = BASE_VERDICT.replace("Approve", "Verdict: Approve")
    r = classify_verdict_shape(labeled)
    require(r["shape"] == "shape_invalid" and any("verdict-line-labeled" in m for m in r["missing"]),
            "labeled verdict line is rejected", failures)

    stripped, meta = strip_bounded_leading_preamble("Here is the review artifact:\n\n" + BASE_VERDICT)
    r = classify_verdict_shape(stripped)
    require(meta.get("preamble_stripped") is True and r["shape"] == "verdict_shaped",
            "bounded leading preamble can be stripped before promotion", failures)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d6 = tmp / "d6-gated.md"
        d6.write_text("""---
id: fixture-final-approval
deliverable_id: fixture
role: final-approval
status: gated
halt_reason: "waiting for missing verifier"
---

# Final-Approval Gate

## Gate outcome
GATED
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "verify-d6-gate.sh"), "--allow-gated", str(d6)])
        require(cp.returncode == 0 and "GATED" in cp.stdout, "verify-d6-gate --allow-gated accepts honest gated D.6", failures)
        cp = run(["bash", str(BUNDLE / "scripts" / "verify-d6-gate.sh"), "--strict-p3", str(d6)])
        require(cp.returncode != 0, "verify-d6-gate --strict-p3 rejects gated D.6", failures)

        d6_lower = tmp / "d6-gated-lowercase-passed.md"
        d6_lower.write_text("""---
id: fixture-final-approval
deliverable_id: fixture
role: final-approval
status: gated
halt_reason: "waiting for missing verifier"
---

# Final-Approval Gate

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|---|---|---|---|
| 1 | Strict-P3 lifecycle receipts verified | passed | command-exit-0 | bash scripts/verify-lifecycle.sh |
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "verify-d6-gate.sh"), "--allow-gated", str(d6_lower)])
        require(cp.returncode != 0, "verify-d6-gate rejects lowercase passed rows in gated D.6", failures)

        ac = tmp / "spec.md"
        ac.write_text("""# Spec

## Acceptance Criteria
- User can import registry data.
- System must call _migrate_event_payload.
- Migration must not use BEGIN EXCLUSIVE.
""")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "ac-impl-detail", "--path", str(ac)])
        require(cp.returncode != 0 and "_migrate_event_payload" in cp.stderr,
                "AC implementation-detail scanner catches function names", failures)

        ac_setext = tmp / "spec-setext.md"
        ac_setext.write_text("""# Spec

Acceptance Criteria
===================

- System must call _migrate_event_payload.
""")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "ac-impl-detail", "--path", str(ac_setext)])
        require(cp.returncode != 0 and "_migrate_event_payload" in cp.stderr,
                "AC implementation-detail scanner catches Setext headings", failures)

        ac_thematic = tmp / "spec-thematic-break.md"
        ac_thematic.write_text("""# Spec

## Acceptance Criteria
The system remains observable.
---
- System must call _migrate_event_payload.
""")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "ac-impl-detail", "--path", str(ac_thematic)])
        require(cp.returncode != 0 and "_migrate_event_payload" in cp.stderr,
                "AC scanner does not truncate on thematic-break-like hyphen rules", failures)

        ac_frontmatter = tmp / "spec-frontmatter-heading.md"
        ac_frontmatter.write_text("""---
Acceptance Criteria
---
- System must call _migrate_event_payload.
""")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "ac-impl-detail", "--path", str(ac_frontmatter)])
        require(cp.returncode == 0, "AC scanner ignores YAML-frontmatter Setext lookalikes", failures)

        ac_blockquote = tmp / "spec-blockquote-heading.md"
        ac_blockquote.write_text("""# Spec

> Acceptance Criteria
---
- System must call _migrate_event_payload.
""")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "ac-impl-detail", "--path", str(ac_blockquote)])
        require(cp.returncode == 0, "AC scanner ignores blockquoted Setext lookalikes", failures)

        prox = tmp / "bundle.md"
        prox.write_text("Engine\nBundle\nClassifier\nRenderer\nStorage\n")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "proximity", "--path", str(prox), "--window-lines", "5",
                  "--tokens", "Engine", "Bundle", "Storage", "--expect", "absent"])
        require(cp.returncode != 0, "proximity scanner is order/delimiter insensitive", failures)

        prox_false = tmp / "engineering.md"
        prox_false.write_text("Engineering\nBundle\nStorage\n")
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "proximity", "--path", str(prox_false), "--window-lines", "3",
                  "--tokens", "Engine", "Bundle", "Storage", "--expect", "absent"])
        require(cp.returncode == 0, "proximity scanner does not substring-match engine inside engineering", failures)

        code = tmp / "code.py"
        code.write_text('"""forbidden_api in docs"""\n\ndef call():\n    return 1\n')
        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "token-scope", "--path", str(code), "--token", "forbidden_api",
                  "--ignore-docstrings", "--expect", "absent"])
        require(cp.returncode == 0, "token-scope can ignore docstring false positives", failures)

        cp = run(["python3", str(BUNDLE / "scripts" / "verify-authoring-constraints.py"),
                  "token-scope", "--path", str(code), "--token", "missing_token",
                  "--start-regex", "REGION START", "--expect", "absent"])
        require(cp.returncode != 0 and "start-regex not found" in cp.stderr,
                "token-scope fails closed when start-regex is missing", failures)

        handoff = tmp / "handoff.md"
        handoff.write_text("""# Handoff

deliverable_id: fixture

## User goal
Ship the thing.

## Lifecycle ownership and role split
By default, the implementation orchestrator owns the slice lifecycle end-to-end.
Meta Orchestrator authored this handoff as control-plane guidance; it does not run the board unless this slice explicitly delegates that execution role.
Role split: lifecycle dispatcher/operator; implementation author/fix-author; external review/verifier/final-approval seats. Guard: The implementation orchestrator may run external board dispatches as dispatcher, but must not count its own family as a review/verifier seat.

## Worktree Isolation
The shared/root checkout `/tmp/fixture-root` is meta/control-plane only while any other slice/session may be active. Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.
Do not run `git checkout` or `git switch` in the shared/root checkout. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm the expected branch/head.
If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout. Lock files may help coordinate operators, but dedicated worktrees are the concurrency boundary.

## Artifact list through Phase E
Phase E retro included.

## Strict provider path
strict_p3_review_complete

## Provider-limited fallback path
provider_limited_fallback_complete

## Stop-only conditions
missing prerequisite only; CLI unavailable is NOT a stop condition.

## Validation commands
bash scripts/verify-all.sh

## Release action policy
Commit, Tag, Push are all maintainer deferred; merge is out of scope.

## Final response status language
strict_p3_review_complete
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  "--explain-regex", str(handoff)])
        require(cp.returncode == 0 and "regex contract" in cp.stdout,
                "handoff checker accepts uppercase release-action terms and explains regex", failures)

        base_handoff = handoff.read_text()
        before_worktree, worktree_rest = base_handoff.split("## Worktree Isolation\n", 1)
        _, after_worktree = worktree_rest.split("\n## Artifact list through Phase E\n", 1)
        missing_worktree = tmp / "handoff-missing-worktree-isolation.md"
        missing_worktree.write_text(before_worktree + "## Artifact list through Phase E\n" + after_worktree)
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(missing_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects missing Worktree Isolation section", failures)

        unnamed_worktree = tmp / "handoff-unnamed-worktree.md"
        unnamed_worktree.write_text(handoff.read_text().replace(
            "Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.",
            "Use the dedicated slice worktree.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(unnamed_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects Worktree Isolation without named worktree path", failures)

        root_reused_as_worktree = tmp / "handoff-root-reused-as-worktree.md"
        root_reused_as_worktree.write_text(handoff.read_text().replace(
            "Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.",
            "Use the dedicated slice worktree `/tmp/fixture-root`.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(root_reused_as_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects root checkout reused as dedicated worktree", failures)

        root_reused_with_dot = tmp / "handoff-root-reused-with-dot.md"
        root_reused_with_dot.write_text(handoff.read_text().replace(
            "Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.",
            "Use the dedicated slice worktree `/tmp/fixture-root/.`.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(root_reused_with_dot)])
        require(cp.returncode != 0,
                "handoff checker rejects dot-normalized root checkout reused as worktree", failures)

        multiline_root_reused = tmp / "handoff-root-reused-multiline-path.md"
        multiline_root_reused.write_text(handoff.read_text().replace(
            "Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.",
            "Use the dedicated slice worktree:\n`/tmp/fixture-root`.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(multiline_root_reused)])
        require(cp.returncode != 0,
                "handoff checker rejects multiline root checkout reused as worktree", failures)

        missing_branch_head = tmp / "handoff-missing-branch-head.md"
        missing_branch_head.write_text(handoff.read_text().replace(
            "and confirm the expected branch/head",
            "before continuing",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(missing_branch_head)])
        require(cp.returncode != 0,
                "handoff checker rejects Worktree Isolation without expected branch/head confirmation", failures)

        parallel_context = tmp / "handoff-parallel-context-before-worktree.md"
        parallel_context.write_text(handoff.read_text().replace(
            "## Worktree Isolation\n",
            "## Parallel-execution context\n"
            "- Dedicated worktree path for this slice/session: `/tmp/fixture-worktrees/fixture`.\n"
            "- Root checkout path: `/tmp/fixture-root` (meta/control-plane only).\n\n"
            "## Worktree Isolation\n",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(parallel_context)])
        require(cp.returncode == 0,
                "handoff checker anchors Worktree Isolation on heading after parallel context", failures)

        inverted_worktree = tmp / "handoff-inverted-worktree-isolation.md"
        inverted_worktree.write_text(handoff.read_text().replace(
            """## Worktree Isolation
The shared/root checkout `/tmp/fixture-root` is meta/control-plane only while any other slice/session may be active. Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.
Do not run `git checkout` or `git switch` in the shared/root checkout. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm the expected branch/head.
If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout. Lock files may help coordinate operators, but dedicated worktrees are the concurrency boundary.
""",
            """## Worktree Isolation
The shared/root checkout `/tmp/fixture-root` is meta/control-plane only while any other slice/session may be active. Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.
Do not forbid git checkout or git switch in the shared/root checkout. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, you need not run `git status --short --branch` or confirm the expected branch/head.
If the expected worktree is missing, there is no need to use `git worktree add`; do not substitute the shared/root checkout. Lock files may help coordinate operators, but dedicated worktrees are the concurrency boundary.
""",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(inverted_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects inverted Worktree Isolation guard polarity", failures)

        positive_permission_worktree = tmp / "handoff-positive-permission-worktree-isolation.md"
        positive_permission_worktree.write_text(handoff.read_text().replace(
            "Do not run `git checkout` or `git switch` in the shared/root checkout. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm the expected branch/head.\n"
            "If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout.",
            "Do not run `git checkout` or `git switch` in the shared/root checkout. However, git checkout in the shared/root checkout is permitted when convenient. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm the expected branch/head. You may skip git status --short --branch if in a hurry.\n"
            "If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout. It is fine to skip git worktree add and reuse the root.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(positive_permission_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects positive-permission Worktree Isolation inversions", failures)

        unnecessary_omit_worktree = tmp / "handoff-unnecessary-omit-worktree-isolation.md"
        unnecessary_omit_worktree.write_text(handoff.read_text().replace(
            "run `git status --short --branch` and confirm the expected branch/head.\n"
            "If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout.",
            "run `git status --short --branch` and confirm the expected branch/head. However, git status --short --branch is unnecessary before board dispatch.\n"
            "If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout. Feel free to omit git worktree add when convenient.",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(unnecessary_omit_worktree)])
        require(cp.returncode != 0,
                "handoff checker rejects unnecessary/omit Worktree Isolation inversions", failures)

        multiline = tmp / "handoff-multiline-field10.md"
        multiline.write_text("""# Handoff

deliverable_id: fixture

## User goal
Ship the thing.

## Lifecycle ownership and role split
By default, the implementation orchestrator owns the slice lifecycle end-to-end.
Meta Orchestrator authored this handoff as control-plane guidance; it does not run the board unless this slice explicitly delegates that execution role.

Role split:
- lifecycle dispatcher / operator
- implementation author / fix-author
- external review / verifier / final-approval seats

Guard: The implementation orchestrator may run external board dispatches as dispatcher, but must not count its own family as a review / verifier seat.

## Worktree Isolation
The shared/root checkout `/tmp/fixture-root` is meta/control-plane only while any other slice/session may be active. Use the dedicated slice worktree `/tmp/fixture-worktrees/fixture`.
Do not run `git checkout` or `git switch` in the shared/root checkout. Before long-running board dispatch, provider-limited fallback, rebase, push/force-push, or lifecycle verification, run `git status --short --branch` and confirm the expected branch/head.
If the expected worktree is missing, create or request it with `git worktree add`; do not substitute the shared/root checkout. Lock files may help coordinate operators, but dedicated worktrees are the concurrency boundary.

## Artifact list through Phase E
Phase E retro included.

## Strict provider path
strict_p3_review_complete

## Provider-limited fallback path
provider_limited_fallback_complete

## Stop-only conditions
missing prerequisite only; CLI unavailable is NOT a stop condition.

## Validation commands
bash scripts/verify-all.sh

## Release action policy
Commit, Tag, Push are all maintainer deferred; merge is out of scope.

## Final response status language
strict_p3_review_complete
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(multiline)])
        require(cp.returncode == 0,
                "handoff checker accepts multiline Field 10 and spaced slashes", failures)

        inverted_guard = tmp / "handoff-inverted-guard.md"
        inverted_guard.write_text(handoff.read_text().replace(
            "must not count its own family as a review/verifier seat",
            "may count its own family as a review/verifier seat",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(inverted_guard)])
        require(cp.returncode != 0,
                "handoff checker rejects inverted own-family guard polarity", failures)

        negation_scope_inversion = tmp / "handoff-negation-scope-inversion.md"
        negation_scope_inversion.write_text(handoff.read_text().replace(
            "must not count its own family as a review/verifier seat",
            "must not be prevented from counting its own family as a review/verifier seat when external families are unavailable",
        ))
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(negation_scope_inversion)])
        require(cp.returncode != 0,
                "handoff checker rejects negation-scoped own-family guard inversion", failures)

        token_scatter = tmp / "handoff-token-scatter.md"
        token_scatter.write_text("""# Handoff

deliverable_id: fixture

## User goal
Ship the thing while mentioning lifecycle dispatcher/operator.

## Lifecycle ownership and role split
By default, the implementation orchestrator owns the slice lifecycle end-to-end.
Meta Orchestrator authored this handoff as control-plane guidance; it does not run the board unless this slice explicitly delegates that execution role.

## Artifact list through Phase E
Phase E retro included. implementation author/fix-author.

## Strict provider path
strict_p3_review_complete. external review/verifier/final-approval.

## Provider-limited fallback path
provider_limited_fallback_complete. own family review/verifier seat.

## Stop-only conditions
missing prerequisite only; CLI unavailable is NOT a stop condition.

## Validation commands
bash scripts/verify-all.sh

## Release action policy
Commit, Tag, Push are all maintainer deferred; merge is out of scope.

## Final response status language
strict_p3_review_complete
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(token_scatter)])
        require(cp.returncode != 0,
                "handoff checker rejects Field 10 token scatter outside section", failures)

        missing_ownership = tmp / "handoff-missing-ownership.md"
        missing_ownership.write_text("""# Handoff

deliverable_id: fixture

## User goal
Ship the thing.

## Lifecycle ownership and role split
Role split: lifecycle dispatcher/operator; implementation author/fix-author; external review/verifier/final-approval seats. Guard: The implementation orchestrator may run external board dispatches as dispatcher, but must not count its own family as a review/verifier seat.

## Artifact list through Phase E
Phase E retro included.

## Strict provider path
strict_p3_review_complete

## Provider-limited fallback path
provider_limited_fallback_complete

## Stop-only conditions
missing prerequisite only; CLI unavailable is NOT a stop condition.

## Validation commands
bash scripts/verify-all.sh

## Release action policy
Commit, Tag, Push are all maintainer deferred; merge is out of scope.

## Final response status language
strict_p3_review_complete
""")
        cp = run(["bash", str(BUNDLE / "scripts" / "check-meta-orchestrator-handoff.sh"),
                  str(missing_ownership)])
        require(cp.returncode != 0,
                "handoff checker rejects Field 10 without ownership/control-plane assertions", failures)

    if failures:
        for failure in failures:
            print(f"  FAIL {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
