"""Shared fixture harness helpers (v1.12.0 C2).

The v1.11.1 review found bundle-root discovery duplicated across 6+
python fixtures and sha256 helpers duplicated verbatim. New fixtures
import from here; existing fixtures migrate OPPORTUNISTICALLY (when a
fixture is next edited for another reason), never in bulk — wholesale
migration churns byte-pinned suites for zero behavior gain.
"""

import hashlib
import subprocess
import sys
from pathlib import Path


def bundle_root(start=None):
    """Walk up from `start` (default: caller's file via sys.argv[0])
    to the bundle root, identified by scripts/verify-all.sh."""
    p = Path(start or sys.argv[0]).resolve()
    for candidate in [p] + list(p.parents):
        if (candidate / "scripts" / "verify-all.sh").is_file():
            return candidate
    raise SystemExit(f"_fixture_lib: bundle root not found above {p}")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_expect(cmd, expect_rc, label, failures, cwd=None, env=None):
    """Run `cmd` (list), append to `failures` on rc mismatch, and print
    a PASS/FAIL line in the suite's house style. Returns the
    CompletedProcess for output assertions."""
    proc = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False
    )
    if proc.returncode == expect_rc:
        print(f"  PASS {label}")
    else:
        print(
            f"  FAIL {label} (rc={proc.returncode} wanted {expect_rc})\n"
            f"    stdout: {proc.stdout[:400]}\n    stderr: {proc.stderr[:400]}"
        )
        failures.append(label)
    return proc
