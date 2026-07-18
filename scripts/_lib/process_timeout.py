#!/usr/bin/env python3
"""Run one command with macOS-safe process-group timeout handling.

Issue #122 (tactical half): a framework primitive for the dispatch
wrapper's `--timeout` watchdog. macOS ships no GNU `timeout(1)`, so we
implement the bound ourselves: launch the command in its own process
group (`start_new_session=True`), wait up to `--timeout-seconds`, and on
the deadline terminate the WHOLE group with SIGTERM, wait a bounded grace
period, then **unconditionally SIGKILL the whole group** — reaping any
descendant that ignored SIGTERM or outlived the leader. Returns the child
exit status, or 124 (the conventional timeout status) when the deadline
fired.

Timeout is signalled out-of-band via `--marker`: on (and only on) a
deadline kill, an empty marker file is created at that path. The marker
lives at a path the child never receives a descriptor to, so — unlike the
exit code (a child may legitimately exit 124) or the stderr diagnostic (a
surviving/escaped descendant may clobber it) — it is an unambiguous,
tamper-resistant timeout signal for the caller to key `timed_out` on. The
human-readable diagnostic is still appended to the captured stderr AFTER
the group has been killed and the leader reaped, best-effort.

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
    parser.add_argument("--marker", default="")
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

    SIGKILL is sent UNCONDITIONALLY after the grace window — not only when
    the group leader is still alive — so a descendant that ignored SIGTERM
    (or outlived the leader) is still reaped and can no longer run or write.
    Returns the signalled process-group id (for diagnostics), or None if the
    group had already gone away before we could signal it.
    """
    try:
        pgid = os.getpgid(proc.pid)
    except ProcessLookupError:
        return None
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return pgid
    # Give the group a bounded chance to exit gracefully on SIGTERM. We wait
    # on the leader as a proxy for progress, but do NOT return early: we must
    # still SIGKILL the group to catch any surviving descendant.
    #
    # B.1 finding B4: use a MONOTONIC clock for the grace deadline — wall-clock
    # time (time.time()) can jump backward (NTP step, manual set) and prolong
    # the grace past its bound, delaying the SIGKILL and the durable diagnostic.
    deadline = time.monotonic() + grace_seconds
    while time.monotonic() < deadline and proc.poll() is None:
        time.sleep(0.05)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    return pgid


_child_proc: "subprocess.Popen | None" = None


def _forward_signal_and_die(signum: int, _frame: object) -> None:
    """If the helper ITSELF is signalled (HUP/INT/TERM), do not orphan the child.

    The child runs in its own session (`start_new_session=True`), so a signal
    delivered to the helper is NOT delivered to the child. Without this handler
    the helper would exit and leave the child (and its whole group) running —
    exactly the wedged-orphan class Issue #122 exists to prevent. So on any of
    these signals we terminate + reap the child's process group first, then exit
    with the conventional 128+signum status.
    """
    proc = _child_proc
    if proc is not None and proc.poll() is None:
        terminate_group(proc)
        try:
            proc.wait(timeout=GRACE_SECONDS)
        except Exception:
            pass
    raise SystemExit(128 + signum)


def main(argv: list[str]) -> int:
    global _child_proc
    ns = parse_args(argv)
    # Reap the child group if the helper is itself HUP/INT/TERM'd, so the
    # isolated child can never be orphaned (installed before the child exists;
    # harmless if a signal arrives first — there is nothing to reap yet).
    for _sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM):
        signal.signal(_sig, _forward_signal_and_die)
    # A stale marker from a previous run must never be read as this run's
    # timeout, so clear it up front.
    if ns.marker:
        try:
            os.unlink(ns.marker)
        except FileNotFoundError:
            pass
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
        _child_proc = proc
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
            # Out-of-band, tamper-resistant timeout signal: written only on a
            # deadline kill, to a path the child never held a descriptor to.
            if ns.marker:
                try:
                    with open(ns.marker, "w", encoding="utf-8") as m:
                        m.write("timeout\n")
                except OSError:
                    pass
            # Human diagnostic, appended AFTER the group is killed + leader
            # reaped (no live group member can clobber it), through a fresh
            # handle. Best-effort — the marker above is the authoritative signal.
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
