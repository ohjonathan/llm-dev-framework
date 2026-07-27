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

Both `os.killpg` sites tolerate EPERM. macOS returns EPERM — not ESRCH — for a
process group with no signalable member left, and it can also mean the group id
was recycled by a process we do not own; either way an uncaught `PermissionError`
used to escape as a traceback and skip the SIGKILL. EPERM is now caught at both
sites, classified (see the notes below `GRACE_SECONDS`), and recorded in the
durable diagnostic rather than swallowed. The grace loop also no longer reaps the
leader early, so the group id cannot be recycled out from under the kill.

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
from typing import NamedTuple

GRACE_SECONDS = 2.0

# `os.killpg` fails with EPERM when the caller may not signal ANY member of the
# target group. Three different situations produce that here and the code must
# stay truthful about all of them rather than swallowing the errno:
#
#   1. EXHAUSTED GROUP (benign, and by far the common case on macOS). Darwin
#      returns EPERM — not ESRCH — for a group whose only remaining member is an
#      unreaped zombie, because no member can be signalled. Verified directly:
#      `killpg` on a group whose sole member is our own exited-but-unreaped
#      leader gives EPERM(1) every time, while the same call succeeds as soon as
#      one live member remains. Nothing of ours is still running, so there is
#      nothing left to kill and no operator action to take.
#   2. RECYCLED GROUP ID. The child is a `setsid` group leader, so its pgid IS
#      its pid; once that pid has been reaped the kernel may hand it — and
#      therefore the pgid — to an unrelated process, and the id then names a
#      FOREIGN group we must NOT signal. `_leader_still_running` closes this
#      window (we never reap before the kill), and `_pgid_provably_ours` lets us
#      state positively when it cannot apply.
#   3. A GENUINE PERMISSION PROBLEM — e.g. a live privileged group member. This
#      one the operator has to see.
#
# Case 1 is distinguishable from 2 and 3: it holds exactly when the group id is
# still provably ours AND our leader has already exited. Cases 2 and 3 are not
# distinguishable from each other by errno, so they are reported together and
# flagged for an operator. Either way the condition is recorded, never dropped.
_EPERM_EXHAUSTED_NOTE = (
    "killpg({signame}) on process group {pgid} returned EPERM: the group had no "
    "signalable member left (macOS reports EPERM, not ESRCH, for a group whose "
    "only remaining member is an unreaped zombie, and we deliberately hold our "
    "exited leader unreaped until after the kill). Nothing of ours was still "
    "running, so no {signame} was needed"
)
_EPERM_UNRESOLVED_NOTE = (
    "killpg({signame}) on process group {pgid} failed with EPERM (operation not "
    "permitted); no {signame} was delivered. Either that group id was recycled "
    "after our child was reaped — so the group is no longer ours and nothing of "
    "ours remained to kill — or this is a genuine permission failure that needs "
    "an operator"
)


class GroupKill(NamedTuple):
    """Result of one `terminate_group` attempt.

    `pgid` is the process group we signalled (None if the group had already gone
    away, or was not ours to signal, before we could touch it) and is used only
    for diagnostics. `notes` carries every survivable-but-noteworthy condition —
    today only EPERM — so the caller can put them in a durable diagnostic
    instead of silently discarding them. `needs_operator` marks the subset that
    a human has to look at, so the benign exhausted-group case does not cry wolf
    on every timeout.
    """

    pgid: int | None
    notes: tuple[str, ...] = ()
    needs_operator: bool = False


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


def _leader_still_running(proc: subprocess.Popen) -> bool:
    """Is the group leader still running? — answered WITHOUT reaping it.

    `subprocess.Popen.poll()` would REAP an exited leader. That frees its pid
    and, because the child is a `setsid` group leader, our pgid with it — so the
    very next `os.killpg` can address a stranger's group: EPERM on macOS, or
    (worse) a successful SIGKILL against an innocent process group. Keeping the
    leader unreaped keeps its pid allocated, and a process group id can only be
    created by the process that owns that pid, so the pgid provably stays ours
    until we deliberately reap after the SIGKILL.

    `os.waitid(..., WNOWAIT)` reports the exit while LEAVING the child waitable,
    which is exactly what we need. Nothing is lost by holding the zombie:
    `killpg` still reaches the live members of a group whose leader is an
    unreaped zombie (verified on macOS), which is the case that matters here.

    If `waitid` is unavailable we simply never break early — the grace runs to
    its bound and the unconditional SIGKILL still fires (B.1 finding B1). We do
    NOT fall back to `poll()`, which would reopen the recycling window.
    """
    if proc.returncode is not None:
        return False
    waitid = getattr(os, "waitid", None)
    if waitid is None:
        return True
    try:
        return waitid(os.P_PID, proc.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is None
    except ChildProcessError:
        return False
    except OSError:
        return True


def _pgid_provably_ours(proc: subprocess.Popen, pgid: int) -> bool:
    """Can we still PROVE this group id belongs to our own child?

    `start_new_session=True` makes the child a session and process-group leader,
    so its pgid equals its pid; and while we have not reaped it that pid stays
    allocated. A process group id can only be created by the process owning that
    pid, so an unreaped child means the id cannot have been handed to anyone
    else. When this holds, the recycled-group reading of EPERM is ruled out.

    This is a positive proof of ownership, not a liveness test, and it is only
    ever used to CLASSIFY an EPERM we already caught — never to skip a kill and
    never in place of the handlers, since any check can go stale by the time the
    signal lands.
    """
    return proc.returncode is None and pgid == proc.pid


def _classify_eperm(proc: subprocess.Popen, pgid: int, signame: str) -> tuple[str, bool]:
    """Turn a caught EPERM into (note, needs_operator). See the notes above."""
    if _pgid_provably_ours(proc, pgid) and not _leader_still_running(proc):
        # Group id is still ours AND our leader has already exited: the group is
        # exhausted (at worst our own zombie remains), so there was nothing left
        # to signal. Recorded, but no operator action.
        return _EPERM_EXHAUSTED_NOTE.format(signame=signame, pgid=pgid), False
    return _EPERM_UNRESOLVED_NOTE.format(signame=signame, pgid=pgid), True


def terminate_group(proc: subprocess.Popen, grace_seconds: float = GRACE_SECONDS) -> GroupKill:
    """TERM the child's process group, wait a bounded grace, then KILL.

    SIGKILL is sent UNCONDITIONALLY after the grace window — not only when
    the group leader is still alive — so a descendant that ignored SIGTERM
    (or outlived the leader) is still reaped and can no longer run or write.
    Returns the signalled process-group id (for diagnostics), or None if the
    group had already gone away — or was demonstrably no longer ours — before we
    could signal it, plus any noteworthy conditions (see the EPERM notes above).
    """
    notes: list[str] = []
    needs_operator = False
    if proc.returncode is not None:
        # Once the child has been reaped, `proc.pid` no longer identifies it and
        # the kernel may already have reused that pid (hence that pgid) for
        # someone else, so signalling now could hit a stranger's group. Refuse —
        # and say so rather than going quiet. This does not replace the EPERM
        # handlers below: the check can go stale before the signal lands.
        return GroupKill(None, ("process group not signalled: the child was already "
                                "reaped, so its pid (and pgid) may have been recycled",),
                         True)
    try:
        pgid = os.getpgid(proc.pid)
    except ProcessLookupError:
        return GroupKill(None)
    except PermissionError:
        return GroupKill(None, ("could not resolve the child's process group: getpgid "
                                f"on pid {proc.pid} failed with EPERM",), True)
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return GroupKill(pgid)
    except PermissionError:
        note, alarm = _classify_eperm(proc, pgid, "SIGTERM")
        notes.append(note)
        needs_operator = needs_operator or alarm
        if not _pgid_provably_ours(proc, pgid):
            # We cannot prove this group is still ours, so the id may have been
            # recycled: bail out rather than escalate SIGKILL at a stranger's
            # group. This is the ONLY case that skips the SIGKILL, and it skips
            # it because the target is not ours — never because our own leader
            # exited, which is the early return B.1 finding B1 outlawed.
            return GroupKill(pgid, tuple(notes), needs_operator)
        # Still provably our own group, so fall through to the bounded grace and
        # the unconditional SIGKILL (B.1 finding B1) exactly as if the SIGTERM
        # had landed: a descendant may yet be reachable even though the group as
        # a whole refused this signal.
    # Give the group a bounded chance to exit gracefully on SIGTERM. We wait
    # on the leader as a proxy for progress, but do NOT return early: we must
    # still SIGKILL the group to catch any surviving descendant.
    #
    # B.1 finding B4: use a MONOTONIC clock for the grace deadline — wall-clock
    # time (time.time()) can jump backward (NTP step, manual set) and prolong
    # the grace past its bound, delaying the SIGKILL and the durable diagnostic.
    deadline = time.monotonic() + grace_seconds
    while time.monotonic() < deadline and _leader_still_running(proc):
        time.sleep(0.05)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        note, alarm = _classify_eperm(proc, pgid, "SIGKILL")
        notes.append(note)
        needs_operator = needs_operator or alarm
    return GroupKill(pgid, tuple(notes), needs_operator)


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
        outcome = terminate_group(proc)
        # There is no timeout marker and no captured-stderr diagnostic on this
        # path (this is not a deadline kill), so a condition an operator has to
        # act on must not vanish: report it on the helper's OWN stderr. The
        # benign exhausted-group case is deliberately not echoed here — it would
        # be pure noise on every signalled run.
        if outcome.needs_operator:
            for note in outcome.notes:
                try:
                    sys.stderr.write(f"process-timeout: {note}\n")
                    sys.stderr.flush()
                except Exception:
                    pass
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
    kill_notes: tuple[str, ...] = ()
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
            killed_pgid, kill_notes, _ = terminate_group(proc)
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
                    # Written in the SAME append as the sentence above so the two
                    # can never be read apart: a recorded EPERM qualifies that
                    # sentence (a signal it claims to have sent did not land).
                    for note in kill_notes:
                        err.write(f"process-timeout: {note}\n")
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
