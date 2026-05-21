"""v1.7.1 Workstream D fixture — strict-P3 hard-required phase clarity.

Asserts that scripts/verify-lifecycle.sh --mode strict-p3 emits the
new per-phase diagnostics for manifests declaring `manifest_version:
"1.7.1"`, while preserving the v1.7.0 collapsed message for older
manifests (so every existing lifecycle-receipt fixture exit code holds).

Cases (each runs a real verify-lifecycle.sh subprocess against a
tempdir manifest):

  (1) v1.7.1 manifest missing B.1 → exit 1, stderr names
      "B.1 hard-required for strict-P3 (spec-review family)".
  (2) v1.7.1 manifest missing D.2 → stderr names
      "D.2 hard-required for strict-P3 (code-review family)".
  (3) v1.7.1 manifest missing D.5 verifier → stderr names
      "D.5 hard-required for strict-P3 (verifier role)".
  (4) v1.7.0 manifest missing B.1 / D.2 → preserves the collapsed
      v1.7.0 message ("strict-P3 requires manifest.model_assignments to
      declare ['B.1', 'D.2']") — backward compatibility hold.
  (5) v1.7.1 diagnostics mention the B.3 / D.3 fast-path rule and the
      D.6 separation note so operators can resolve the failure without
      reading framework.md.

Pure tempdir + subprocess; no committed yaml fixtures (keeps the
verify-all.sh fixture loop noise-free). Runs as a self-test under
verify-all.sh.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "verify-lifecycle.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
VERIFY = BUNDLE / "scripts" / "verify-lifecycle.sh"


def write_manifest(dest: Path, *, version: str, omit: str) -> Path:
    """Write a minimal manifest into `dest` with one phase intentionally absent.

    `omit` ∈ {"B.1", "D.2", "D.5", "none"}.
    """
    assignments = [{"phase": "A", "assignments": {"claude-opus": "spec-author"}}]
    if omit != "B.1":
        assignments.append({
            "phase": "B.1",
            "assignments": {"claude-sonnet": "peer", "codex": "alignment", "gemini": "adversarial"},
        })
    if omit != "D.2":
        assignments.append({
            "phase": "D.2",
            "assignments": {"claude-sonnet": "peer", "codex": "alignment", "gemini": "adversarial"},
        })
    if omit != "D.5":
        assignments.append({
            "phase": "D.5",
            "assignments": {"codex": "verifier", "gemini": "verifier"},
        })
    manifest = {
        "manifest_version": version,
        "id": "v1_7_1-required-phase-clarity-fixture",
        "model_assignments": assignments,
    }
    dest.write_text(yaml.safe_dump(manifest, sort_keys=False))
    return dest


def run_verify(manifest: Path):
    """Invoke verify-lifecycle.sh --mode strict-p3 and return (rc, stderr)."""
    env = dict(os.environ)
    env["LLM_DEV_TEST_FIXTURE"] = "1"
    proc = subprocess.run(
        [
            "bash",
            str(VERIFY),
            str(manifest),
            "--mode",
            "strict-p3",
            "--skip-dispatch-verification",
        ],
        capture_output=True,
        text=True,
        env=env,
    )
    return proc.returncode, proc.stderr + proc.stdout


CASES = []


def case(label, fn):
    try:
        fn()
    except AssertionError as e:
        print(f"  FAIL {label}: {e}", file=sys.stderr)
        CASES.append((label, False))
        return
    print(f"  PASS {label}")
    CASES.append((label, True))


def main() -> int:
    print("::: v1.7.1 Workstream D — strict-P3 required-phase clarity :::")

    with tempfile.TemporaryDirectory(prefix="v171-phaseclarity-") as tmp:
        tmp = Path(tmp)

        m1 = write_manifest(tmp / "missing-b1.yaml", version="1.7.1", omit="B.1")
        m2 = write_manifest(tmp / "missing-d2.yaml", version="1.7.1", omit="D.2")
        m3 = write_manifest(tmp / "missing-d5.yaml", version="1.7.1", omit="D.5")
        m4 = write_manifest(tmp / "legacy-missing-b1.yaml", version="1.7.0", omit="B.1")

        def _c1():
            rc, out = run_verify(m1)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "B.1 hard-required for strict-P3 (spec-review family)" in out, out
            # D.2 / D.5 are also present so we should NOT see those failures.
            assert "D.2 hard-required" not in out, out
            assert "D.5 hard-required" not in out, out
            # B.3/D.3 + D.6 advisory note appears.
            assert "B.3 / D.3 consolidation absence is permitted only under consolidation_mode: fast-path" in out, out

        def _c2():
            rc, out = run_verify(m2)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "D.2 hard-required for strict-P3 (code-review family)" in out, out

        def _c3():
            rc, out = run_verify(m3)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "D.5 hard-required for strict-P3 (verifier role)" in out, out

        def _c4():
            # Backward compat: v1.7.0 manifest preserves the collapsed message.
            rc, out = run_verify(m4)
            assert rc == 1, f"rc={rc}\nout={out}"
            assert "strict-P3 requires manifest.model_assignments to declare ['B.1'" in out, out
            # And does NOT use the new per-phase wording.
            assert "B.1 hard-required for strict-P3 (spec-review family)" not in out, out

        def _c5():
            # The v1.7.1 diagnostic mentions D.6 separation explicitly.
            rc, out = run_verify(m3)
            assert "D.6 final approval is separate from family-dispatch evidence" in out, out

        case("(1) v1.7.1 missing B.1 — per-phase named diagnostic", _c1)
        case("(2) v1.7.1 missing D.2 — per-phase named diagnostic", _c2)
        case("(3) v1.7.1 missing D.5 verifier — per-phase named diagnostic", _c3)
        case("(4) v1.7.0 missing B.1 — preserves v1.7.0 collapsed message", _c4)
        case("(5) v1.7.1 diagnostics include B.3/D.3 fast-path + D.6 advisory", _c5)

    passed = sum(1 for _, ok in CASES if ok)
    failed = sum(1 for _, ok in CASES if not ok)
    print(f"::: v1.7.1 Workstream D: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
