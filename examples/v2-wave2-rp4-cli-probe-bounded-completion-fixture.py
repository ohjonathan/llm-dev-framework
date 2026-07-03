#!/usr/bin/env python3
"""V2-RP-4 (Wave 2) cli-probe bounded-completion fixture.

THE WALL THIS PROTECTS
----------------------
`scripts/cli-probe.sh` supervises a live CLI liveness probe with a hard
timeout. The #109 D2-CODEX-U3-1 "orphan-pipe" class: a probed CLI's
`--help`/`--version` can fork an orphan descendant that INHERITS the caller's
captured `$(...)` pipe (fds 1/2). The immediate child exiting does NOT close
that pipe — the orphan keeps the write end open, so the caller's command
substitution never sees EOF and HANGS (up to the 8h hang class), even though
the probe's immediate child already returned. The fix must signal the whole
PROCESS GROUP so no descendant can outlive the probe holding the pipe.

The perl PRIMARY supervisor already does a whole-group TERM->grace->KILL. RP-4
Wave-2 hardens the perl-ABSENT GNU-`timeout` FALLBACK: when `setsid` is present
it runs the bounded command as a new process-group LEADER and signals the whole
group, closing the previously group-blind residual.

This fixture is FAIL-CLOSED. For every timeout supervisor available on the host
it drives the REAL `run_with_timeout` helper (via cli-probe's
`LLM_DEV_PROBE_SELFTEST_TIMEOUT` seam) against two adversarial CLIs — one that
forks an orphan holding the pipe and exits, and one that ALSO ignores TERM and
hangs — and asserts:

  * the captured command substitution RETURNS within a tight wall-clock bound
    (i.e. the orphan did not wedge it), and
  * NO orphan descendant survives after the probe returns (the group was
    reaped).

It exercises BOTH the host's naturally-selected supervisor (perl on most dev
hosts) AND the `setsid`+`timeout` fallback under a shimmed PATH that hides perl
and provides faithful `setsid`/`timeout` shims, so the RP-4 fallback fix is
proven even on a host whose default path is perl. No engine file is edited by
this fixture: it READS cli-probe.sh and ASSERTS.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from _fixture_lib import bundle_root


ROOT = bundle_root(__file__)
CLI_PROBE = ROOT / "scripts" / "cli-probe.sh"

# The two adversarial CLIs. Each first prints a line (so we can prove the
# capture returned real output), then forks a long-lived orphan that inherits
# the captured pipe. ORPHAN_CLI's immediate child exits promptly; HANG_CLI's
# immediate child ALSO ignores TERM and hangs (the 4th-reviewer P1 shape), so
# only a whole-group hard-KILL on the deadline can bound it.
ORPHAN_SLEEP_SECS = 3000  # far longer than any bound we assert
ORPHAN_MARKER = "rp4probe_orphan_marker"  # unique so pgrep only sees our orphans

ORPHAN_CLI = f"""#!/usr/bin/env bash
echo "probe-line-ok"
# orphan descendant inherits fds 1/2 (the captured pipe) and outlives us.
sleep {ORPHAN_SLEEP_SECS} & # {ORPHAN_MARKER}
exit 0
"""

HANG_CLI = f"""#!/usr/bin/env bash
trap "" TERM   # ignore TERM: only a non-catchable KILL of the group bounds us.
echo "hang-line-ok"
sleep {ORPHAN_SLEEP_SECS} & # {ORPHAN_MARKER}
sleep {ORPHAN_SLEEP_SECS}   # {ORPHAN_MARKER} immediate child hangs, ignoring TERM
"""

# Faithful `setsid` shim (os.setsid → new session/group leader, pgid == pid),
# used to force + exercise the RP-4 fallback path on hosts without a real setsid
# (e.g. macOS). It is a genuine setsid, not a stub, so the group-kill it enables
# is real.
SETSID_SHIM = """#!/usr/bin/env python3
import os, sys
os.setsid()
os.execvp(sys.argv[1], sys.argv[1:])
"""

# Faithful GNU-like `timeout` shim: timeout [-k DUR] [-s SIG] DURATION CMD...
# Signals only its DIRECT child (exactly like GNU timeout — group-blind), so the
# fixture proves the RP-4 setsid wrapper (not the shim) is what reaps the group.
TIMEOUT_SHIM = """#!/usr/bin/env python3
import os, sys, signal, time, subprocess
args = sys.argv[1:]
kill_after = None
sig = signal.SIGTERM
while args and args[0].startswith('-'):
    a = args.pop(0)
    if a == '-k':
        kill_after = float(args.pop(0))
    elif a == '-s':
        s = args.pop(0)
        sig = getattr(signal, 'SIG' + s, signal.SIGTERM)
    else:
        break
duration = float(args.pop(0))
cmd = args
p = subprocess.Popen(cmd)
t0 = time.time()
while True:
    rc = p.poll()
    if rc is not None:
        sys.exit(rc if rc >= 0 else 128 - rc)
    if time.time() - t0 >= duration:
        p.send_signal(sig)
        if kill_after is not None:
            k0 = time.time()
            while time.time() - k0 < kill_after:
                if p.poll() is not None:
                    sys.exit(124)
                time.sleep(0.05)
            p.kill()
        p.wait()
        sys.exit(124)
    time.sleep(0.05)
"""


def _write_exec(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _orphans_alive() -> int:
    """Count surviving orphan sleeps by our unique marker."""
    proc = subprocess.run(
        ["pgrep", "-f", ORPHAN_MARKER], capture_output=True, text=True, check=False
    )
    return len([ln for ln in proc.stdout.splitlines() if ln.strip()])


def _reap_orphans() -> None:
    subprocess.run(
        ["pkill", "-f", ORPHAN_MARKER], capture_output=True, text=True, check=False
    )


def _run_probe(cli: Path, deadline_secs: int, env: dict) -> tuple[str, float]:
    """Drive cli-probe's real run_with_timeout via the self-test seam.

    Returns (captured_stdout, wall_clock_seconds). The subprocess call itself is
    given a generous hard cap so a REGRESSION (wedged capture) fails LOUD as a
    TimeoutExpired instead of hanging the fixture forever.
    """
    cmd = ["bash", str(CLI_PROBE), str(deadline_secs), str(cli)]
    run_env = dict(os.environ)
    run_env.update(env)
    run_env["LLM_DEV_PROBE_SELFTEST_TIMEOUT"] = "1"
    start = time.time()
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
        env=run_env,
        # Hard cap >> any legitimate bound but << the 3000s orphan sleep: if the
        # capture wedges on the orphan pipe, THIS fires and the case FAILs.
        timeout=60,
    )
    elapsed = time.time() - start
    if os.environ.get("RP4_FIXTURE_DEBUG"):
        print(f"    [debug] rc={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
    return proc.stdout, elapsed


# Legitimate wall-clock bound: 1s deadline + timeout `-k` grace (~2s) + the
# supervisor's TERM->KILL group grace (~2s) + slack. Anything near the 3000s
# orphan sleep is a wedged capture.
BOUND_SECS = 25.0


def _case(label: str, cli: Path, env: dict, want_marker: str, failures: list) -> None:
    _reap_orphans()
    try:
        out, elapsed = _run_probe(cli, deadline_secs=1, env=env)
    except subprocess.TimeoutExpired:
        print(f"  FAIL {label}: cli-probe capture WEDGED (>60s) — orphan held the pipe")
        failures.append(f"{label}:wedged")
        _reap_orphans()
        return

    ok = True
    if want_marker not in out:
        print(f"  FAIL {label}: expected marker {want_marker!r} not in captured stdout {out!r}")
        failures.append(f"{label}:no-output")
        ok = False
    if elapsed > BOUND_SECS:
        print(f"  FAIL {label}: capture returned but took {elapsed:.1f}s > {BOUND_SECS}s bound")
        failures.append(f"{label}:too-slow")
        ok = False
    # Give the group-reap a beat to complete, then assert no orphan survived.
    time.sleep(0.5)
    survivors = _orphans_alive()
    if survivors:
        print(f"  FAIL {label}: {survivors} orphan descendant(s) survived (group not reaped)")
        failures.append(f"{label}:orphan-survived")
        ok = False
    _reap_orphans()
    if ok:
        print(f"  PASS {label} (returned in {elapsed:.2f}s, orphan reaped)")


def _build_shim_path(shim_dir: Path) -> str:
    """A PATH that hides perl and provides setsid+timeout shims + coreutils.

    Forces cli-probe's perl-absent, setsid-present fallback so the RP-4
    process-group fallback is exercised even on a host whose default path has
    perl. Returns the shim dir alone as PATH (with the needed coreutils
    symlinked in) so `command -v perl` fails.
    """
    _write_exec(shim_dir / "setsid", SETSID_SHIM)
    _write_exec(shim_dir / "timeout", TIMEOUT_SHIM)
    # Symlink the coreutils cli-probe's fallback + our CLIs need. Deliberately
    # NOT perl, so `command -v perl` fails and the fallback is selected.
    for tool in ("bash", "sleep", "seq", "env", "dirname", "python3", "pgrep", "pkill", "date"):
        src = shutil.which(tool)
        if src:
            link = shim_dir / tool
            if not link.exists():
                os.symlink(src, link)
    return str(shim_dir)


def main() -> int:
    print("::: v2-wave2-rp4-cli-probe-bounded-completion-fixture :::")
    failures: list[str] = []

    with tempfile.TemporaryDirectory(prefix="rp4-cli-probe-") as td:
        base = Path(td)
        orphan_cli = base / "orphan-cli.sh"
        hang_cli = base / "hang-cli.sh"
        _write_exec(orphan_cli, ORPHAN_CLI)
        _write_exec(hang_cli, HANG_CLI)

        have_perl = shutil.which("perl") is not None
        have_setsid = shutil.which("setsid") is not None
        have_timeout = shutil.which("timeout") or shutil.which("gtimeout")

        exercised = 0

        # (1) The host's naturally-selected supervisor (perl on most dev hosts;
        # else whatever cli-probe picks). Empty env override = real host PATH.
        if have_perl or have_setsid or have_timeout:
            kind = "perl" if have_perl else ("timeout/gtimeout" if have_timeout else "?")
            print(f"host-selected supervisor ({kind}):")
            _case("host: orphan-pipe exits promptly", orphan_cli, {}, "probe-line-ok", failures)
            _case("host: TERM-ignoring child + orphan hard-timeout", hang_cli, {}, "hang-line-ok", failures)
            exercised += 1
        else:
            print("host-selected supervisor: SKIP (no perl/timeout/setsid on host)")

        # (2) RP-4 setsid+timeout FALLBACK path, forced via a shimmed PATH that
        # hides perl. This is the specific path RP-4 hardens. Requires python3
        # (for the faithful shims) — always present here (fixture is python3).
        shim_dir = base / "shim-bin"
        shim_dir.mkdir()
        shim_path = _build_shim_path(shim_dir)
        forced_env = {"PATH": shim_path}
        # Sanity: confirm the shim PATH actually hides perl and exposes the shims.
        perl_hidden = subprocess.run(
            ["bash", "-c", "command -v perl || true"],
            capture_output=True, text=True, env={"PATH": shim_path}, check=False,
        ).stdout.strip()
        setsid_seen = subprocess.run(
            ["bash", "-c", "command -v setsid || true"],
            capture_output=True, text=True, env={"PATH": shim_path}, check=False,
        ).stdout.strip()
        print("RP-4 setsid+timeout fallback (shimmed PATH, perl hidden):")
        if perl_hidden:
            print(f"  FAIL shim PATH did not hide perl ({perl_hidden}); fallback not forced")
            failures.append("shim:perl-not-hidden")
        elif not setsid_seen:
            print("  FAIL shim PATH did not expose setsid; fallback not forced")
            failures.append("shim:no-setsid")
        else:
            _case("fallback: orphan-pipe exits promptly", orphan_cli, forced_env, "probe-line-ok", failures)
            _case("fallback: TERM-ignoring child + orphan hard-timeout", hang_cli, forced_env, "hang-line-ok", failures)
            exercised += 1

        if exercised == 0:
            print("  FAIL no timeout supervisor path could be exercised")
            failures.append("no-path-exercised")

        _reap_orphans()

    if failures:
        print(f"\nv2-wave2-rp4-cli-probe-bounded-completion-fixture: FAIL ({len(failures)})")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nv2-wave2-rp4-cli-probe-bounded-completion-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
