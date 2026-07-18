#!/usr/bin/env python3
"""Run one command with macOS-safe process-group timeout handling.

Issue #122 (tactical half): a framework primitive for the dispatch
wrapper's `--timeout` watchdog. macOS ships no GNU `timeout(1)`, so we
implement the bound ourselves: launch the command in its own process
group (`start_new_session=True`), wait up to `--timeout-seconds`, and on
the deadline terminate the WHOLE group with SIGTERM, wait a bounded grace
period, then SIGKILL any survivor. Returns the child exit status, or 124
(the conventional timeout status) when the deadline fired.

The timeout diagnostic is appended to the captured stderr file only AFTER
the child-facing stderr handle is closed and the process group has been
terminated, through a fresh append handle — so no lingering descriptor
can truncate or clobber it.

Pure POSIX (`os.killpg` / `signal` / `subprocess`); works on macOS and on
supported Linux hosts without relying on any external timeout binary.
"""

from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time

GRACE_SECONDS = 2.0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout-seconds", type=float, required=True)
    parser.add_argument("--cwd", default="")
    parser.add_argument("--stdin", default="")
    parser.add_argument("--stdout", required=True)
    parser.add_argument("--stderr", required=True)
    parser.add_argument("cmd", nargs=argparse.REMAINDER)
    ns = parser.parse_args(argv)
    if ns.cmd and ns.cmd[0] == "--":
        ns.cmd = ns.cmd[1:]
    if not ns.cmd:
        parser.error("missing command after --")
    if ns.timeout_seconds <= 0:
        parser.error("--timeout-seconds must be > 0")
    return ns


def terminate_group(proc: subprocess.Popen, grace_seconds: float = GRACE_SECONDS) -> int | None:
    """TERM the child's process group, wait a bounded grace, then KILL.

    Returns the process-group id that was signalled (for diagnostics), or
    None if the group had already gone away.
    """
    try:
        pgid = os.getpgid(proc.pid)
    except ProcessLookupError:
        return None
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return pgid
    deadline = time.time() + grace_seconds
    while time.time() < deadline:
        if proc.poll() is not None:
            return pgid
        time.sleep(0.05)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    return pgid


def main(argv: list[str]) -> int:
    ns = parse_args(argv)
    stdin_fh = open(ns.stdin or os.devnull, "rb")
    stdout_fh = open(ns.stdout, "wb")
    stderr_fh = open(ns.stderr, "wb")
    timed_out = False
    killed_pgid: int | None = None
    try:
        proc = subprocess.Popen(
            ns.cmd,
            cwd=ns.cwd or None,
            stdin=stdin_fh,
            stdout=stdout_fh,
            stderr=stderr_fh,
            start_new_session=True,
        )
        try:
            return proc.wait(timeout=ns.timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out = True
            killed_pgid = terminate_group(proc)
            try:
                proc.wait(timeout=GRACE_SECONDS)
            except subprocess.TimeoutExpired:
                pass
            return 124
    finally:
        stdin_fh.close()
        stdout_fh.close()
        stderr_fh.close()
        if timed_out:
            group = f" (process group {killed_pgid})" if killed_pgid is not None else ""
            try:
                with open(ns.stderr, "a", encoding="utf-8", errors="replace") as err:
                    err.write(
                        f"\nprocess-timeout: deadline exceeded after "
                        f"{ns.timeout_seconds:g}s; terminated the spawned process"
                        f"{group} with SIGTERM then SIGKILL after a bounded grace period\n"
                    )
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
