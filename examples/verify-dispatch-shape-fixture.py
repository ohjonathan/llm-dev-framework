#!/usr/bin/env python3
"""v1.11.0 (Issue #64) fixture — exercise scripts/verify-dispatch-shape.sh.

End-to-end CLI fixture (subprocess, temp-dir sandboxed). Asserts:

  (a) fully shaped artifact            -> exit 0, OK line names the vocab.
  (b) bare-H1-no-frontmatter artifact  -> exit 1, output names the missing
      opening frontmatter fence item.
  (c) labeled verdict line             -> exit 1, output carries the
      verdict-line-labeled diagnostic.
  (d) `Verified` as the verdict word   -> exit 1 (verdict-verified-rejected).
  (e) --print-contract                 -> contains all 6 requirements;
      --require-h1 flips requirement 4 to H1 wording.
  (f) stdin `-` mode                   -> exit 0 on a shaped artifact.
  (g) --family gemini on a frontmatter+ATX-but-no-H1 artifact -> exit 1
      (H1 required); same artifact without --family gemini -> exit 0.
  (h) --json emits parseable JSON with a `shape` field, no prose.

Soft-skips (exit 0 with a SKIP message) when python3/pyyaml is
unavailable, mirroring verdict-shape-predicate-fixture.py's dependency
posture: the wrapper script exits 2 in that case and this fixture
treats exit 2 as SKIP.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
SCRIPT = BUNDLE / "scripts" / "verify-dispatch-shape.sh"

try:
    import yaml  # noqa: F401
except ImportError:
    print("verify-dispatch-shape-fixture: SKIP (pyyaml unavailable)")
    sys.exit(0)

if not shutil.which("python3") or not shutil.which("bash"):
    print("verify-dispatch-shape-fixture: SKIP (python3/bash unavailable)")
    sys.exit(0)


SHAPED = """---
id: dispatch-shape-fixture-B.1-claude-sonnet-peer
deliverable_id: dispatch-shape-fixture
phase: B.1
role: peer
family: claude-sonnet
status: completed
---

# Peer review — fixture

## Summary
All checks pass.

## Verdict
Approve

## Blockers
"""

BARE_H1_NO_FRONTMATTER = """# Peer review

## Verdict
Approve
"""

LABELED_VERDICT = SHAPED.replace("Approve\n", "Verdict: Approve\n")

VERIFIED_VERDICT = SHAPED.replace("Approve\n", "Verified\n")

# Frontmatter + ATX headings but no H1 anywhere (### only).
ATX_NO_H1 = SHAPED.replace(
    "# Peer review — fixture", "### Peer review — fixture"
)

# Key substrings of the six expected_shape_contract() requirements
# (ATX wording for requirement 4; the H1 variant is asserted separately).
CONTRACT_SUBSTRINGS = [
    "leading YAML frontmatter fenced by --- lines",
    "frontmatter keys phase, role, family, deliverable_id, status (non-empty strings)",
    "status is completed or approved",
    "at least one ATX heading (# ...) outside frontmatter",
    "a ## Verdict heading",
    "first non-blank line under ## Verdict is the BARE verdict word: "
    "Approve | Request changes | Reject | Concur — no label prefix, "
    "no punctuation, no Verified",
]


def run_cli(args: list[str], stdin_text: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        check=False,
        cwd=str(BUNDLE),
    )


def main() -> int:
    failures: list[str] = []

    def require(condition: bool, message: str) -> None:
        if condition:
            print(f"  PASS {message}")
        else:
            print(f"  FAIL {message}")
            failures.append(message)

    with tempfile.TemporaryDirectory(prefix="verify-dispatch-shape-fixture.") as td:
        tmp = Path(td)

        shaped = tmp / "shaped.md"
        shaped.write_text(SHAPED, encoding="utf-8")
        bare = tmp / "bare-h1.md"
        bare.write_text(BARE_H1_NO_FRONTMATTER, encoding="utf-8")
        labeled = tmp / "labeled.md"
        labeled.write_text(LABELED_VERDICT, encoding="utf-8")
        verified = tmp / "verified.md"
        verified.write_text(VERIFIED_VERDICT, encoding="utf-8")
        atx_no_h1 = tmp / "atx-no-h1.md"
        atx_no_h1.write_text(ATX_NO_H1, encoding="utf-8")

        # Dependency probe: the wrapper soft-fails with exit 2 when
        # python3/pyyaml is missing from the PATH it resolves.
        probe = run_cli([str(shaped)])
        if probe.returncode == 2:
            print("verify-dispatch-shape-fixture: SKIP (wrapper reports python3/pyyaml missing)")
            return 0

        # (a) fully shaped artifact -> exit 0.
        cp = probe
        require(
            cp.returncode == 0
            and "verify-dispatch-shape: OK — verdict_shaped (verdict: approve)" in cp.stdout,
            "(a) shaped artifact -> exit 0 with OK line",
        )

        # (b) bare-H1-no-frontmatter -> exit 1 naming the fence item.
        cp = run_cli([str(bare)])
        out = cp.stdout + cp.stderr
        require(
            cp.returncode == 1
            and "verify-dispatch-shape: FAIL — shape_invalid" in out
            and "missing: missing opening `---` frontmatter fence" in out,
            "(b) bare-H1-no-frontmatter -> exit 1, names missing frontmatter fence",
        )
        require(
            "hint: fix the prompt, not the bytes — see "
            "templates/02-phase-dispatch-handoff.md § Verdict artifact shape contract (F35)"
            in out,
            "(b) FAIL output carries the fix-the-prompt hint",
        )

        # (c) labeled verdict line -> exit 1 with the labeled diagnostic.
        cp = run_cli([str(labeled)])
        out = cp.stdout + cp.stderr
        require(
            cp.returncode == 1 and "verdict-line-labeled" in out,
            "(c) labeled verdict line -> exit 1 with verdict-line-labeled diagnostic",
        )

        # (d) `Verified` verdict word -> exit 1.
        cp = run_cli([str(verified)])
        out = cp.stdout + cp.stderr
        require(
            cp.returncode == 1 and "verdict-verified-rejected" in out,
            "(d) Verified verdict word -> exit 1 with verdict-verified-rejected diagnostic",
        )

        # (e) --print-contract contains all 6 requirements.
        cp = run_cli(["--print-contract"])
        ok = cp.returncode == 0 and "F35 verdict artifact shape contract:" in cp.stdout
        missing_reqs = [s for s in CONTRACT_SUBSTRINGS if s not in cp.stdout]
        require(
            ok and not missing_reqs,
            "(e) --print-contract -> exit 0 with all 6 requirements"
            + (f" (missing: {missing_reqs})" if missing_reqs else ""),
        )
        cp = run_cli(["--print-contract", "--require-h1"])
        require(
            cp.returncode == 0
            and "at least one H1 heading (# ...) outside frontmatter" in cp.stdout
            and "at least one ATX heading" not in cp.stdout,
            "(e) --print-contract --require-h1 flips requirement 4 to H1 wording",
        )

        # (f) stdin '-' mode.
        cp = run_cli(["-"], stdin_text=SHAPED)
        require(
            cp.returncode == 0 and "verdict_shaped" in cp.stdout,
            "(f) stdin '-' mode classifies a shaped artifact -> exit 0",
        )

        # (g) --family gemini implies require-h1: ATX-but-no-H1 fails
        #     under gemini, passes without it.
        cp = run_cli(["--family", "gemini", str(atx_no_h1)])
        out = cp.stdout + cp.stderr
        require(
            cp.returncode == 1 and "missing H1 heading" in out,
            "(g) --family gemini on ATX-but-no-H1 artifact -> exit 1 (H1 required)",
        )
        cp = run_cli([str(atx_no_h1)])
        require(
            cp.returncode == 0,
            "(g) same artifact without --family gemini -> exit 0",
        )

        # (h) --json emits parseable JSON with a shape field, no prose.
        cp = run_cli(["--json", str(shaped)])
        parsed = None
        try:
            parsed = json.loads(cp.stdout)
        except json.JSONDecodeError:
            pass
        require(
            cp.returncode == 0
            and isinstance(parsed, dict)
            and parsed.get("shape") == "verdict_shaped",
            "(h) --json -> parseable JSON dict with shape=verdict_shaped",
        )
        cp = run_cli(["--json", str(bare)])
        parsed = None
        try:
            parsed = json.loads(cp.stdout)
        except json.JSONDecodeError:
            pass
        require(
            cp.returncode == 1
            and isinstance(parsed, dict)
            and parsed.get("shape") == "shape_invalid",
            "(h) --json on invalid artifact -> exit 1, JSON shape=shape_invalid, no prose",
        )

    if failures:
        print()
        print(f"verify-dispatch-shape-fixture: FAIL ({len(failures)} assertion(s))")
        return 1

    print()
    print("verify-dispatch-shape-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
