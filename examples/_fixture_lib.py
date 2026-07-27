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


def reset_fixture_cb_ledger(bundle, deliverable_id):
    """Clear a FIXTURE's own canonical #228 spend ledger before it dispatches.

    ROUND-3 POST-BOARD CORRECTION (V2-I228 / #228, P1-1). The canonical spend
    ledger now lives at `<adopter root>/.llm-dev/circuit-breaker/<deliverable_id>
    .yaml`: repository-controlled state that is deliberately NOT a function of any
    caller-selected path, so a review budget can no longer be reset by naming a
    fresh output file or by copying a dispatch intent into another directory. See
    scripts/_lib/cb_spend_ledger.py for the property-by-property rationale.

    THE CONSEQUENCE FOR SELF-TEST FIXTURES. A fixture that dispatches a SYNTHETIC
    deliverable against the real adopter root now accrues durable spend ACROSS
    RUNS, so its second run is refused on the round floor (`round-misdeclared`) or
    on the attempt budget. Under the round-2 anchor the ledger landed inside the
    fixture's own throwaway tree and vanished with it, which hid the accrual and
    made the fixtures idempotent by accident. Three fixtures are affected:
    v1_10_0-agy-substrate-fixture.py, model-routing-strict-p3-attestation-
    fixture.py and model-routing-opencode-fixture.py. Every other wrapper-driving
    fixture already passes `--adopter-root` into its own temporary tree and needs
    nothing.

    A fixture's deliverable is not a reviewed deliverable and its ledger is
    scratch state, so it is removed here at setup.

    THIS IS NOT A GATE BYPASS. It is the same visible `rm` of a file in the working
    tree that the #228 disclosure already names as the standing residual, performed
    by the test harness on its own scratch deliverable. The production dispatch
    path has no way to request it: nothing in scripts/dispatch-family-review.sh or
    scripts/_lib/cb_spend_ledger.py reads a flag or environment variable that can
    relocate, clear or opt out of the ledger.

    ROUND-4 UPDATE (R4-P1-2): there are now TWO surfaces to clear — the SHARED
    enforcement ledger under the git common directory (the same file for every
    worktree of the repository, which is exactly why a fixture must clear it: its
    scratch deliverable would otherwise accrue across worktrees as well as across
    runs) and the committable evidence mirror under the adopter root. Both are
    resolved through the production module so this helper cannot drift from the
    locations the wrapper actually writes.
    """
    import sys as _sys
    lib = str(Path(bundle) / "scripts" / "_lib")
    if lib not in _sys.path:
        _sys.path.insert(0, lib)
    import cb_spend_ledger as cbl

    targets = []
    for locate in (cbl.enforcement_ledger_path, cbl.mirror_ledger_path):
        try:
            targets.append(Path(locate(bundle, deliverable_id).path))
        except cbl.LedgerError:
            pass
    for base in list(targets):
        targets.extend(base.parent.glob(f"{base.name}.*.tmp"))
    for path in targets:
        try:
            path.unlink()
        except (FileNotFoundError, IsADirectoryError):
            pass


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
