#!/usr/bin/env python3
"""OpenCode capture supervisor and wrapper-owned XDG runtime root (issue #205).

This is the NARROW process-supervisor helper named by the i205 contract (R8).
It gives every OpenCode capture one private, wrapper-owned, writable runtime
root (`XDG_DATA_HOME` + `XDG_STATE_HOME`), supervises the OpenCode `--version`
probe and every existing primary/fallback attempt of that capture in a fresh
process group/session, binds the raw local failure class, sanitizes every
capture-derived surface, and performs identity-checked, fd-rooted, no-follow,
BEST-EFFORT cleanup after `capture-stable`.

It is NOT a projection, transaction, result, receipt, lock, or policy
coordinator, and it adds no cgroups, prctl/ptrace policy, process-tree
enumeration, privilege separation, sandboxing, or platform-specific
containment.

Two states are defined; NEITHER proves tree-wide descendant termination:

* ``managed-group-drained`` — the original process group returns ``ESRCH``.
* ``capture-stable`` — all four of: the supervisor's stdout/stderr pipes have
  reached EOF; the direct child has been reaped; the nonce acknowledgement
  matched; and the original process group returns ``ESRCH``.

An escaped descendant retaining a capture pipe prevents EOF, so `capture-stable`
is never reached and the caller fails closed. A detached descendant that closes
the capture pipes but retains an XDG path is an EXPLICIT RESIDUAL RISK, not a
solved condition.

Capture spool handling is DEFENSE IN DEPTH, NOT a same-UID boundary. The child
is given no capture pathname; spool descriptors are unlinked before the child is
spawned (``st_nlink == 0`` at spawn), are mode 0600, carry ``FD_CLOEXEC``, and
are non-inheritable; no spool descriptor is inherited (among capture-storage
descriptors only the stdout/stderr pipe write ends are passed, and existing
stdin handling is unchanged); and no spool pathname enters argv or the
environment. On hosts permitting cross-process descriptor discovery or
duplication (``/proc/<pid>/fd``, ``pidfd_getfd``, ``ptrace`` — subject to host
policy) a hostile same-UID escaped descendant may still reach an open spool
descriptor. That, and hostile same-UID tampering with supervisor memory or
process state, are explicit residual risks; `capture-stable` does not attest
spool integrity against them.
"""

from __future__ import annotations

import argparse
import errno
import fcntl
import hashlib
import json
import os
import re
import select
import signal
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

# The single fixed marker every generated-root spelling collapses to.
RUNTIME_ROOT_MARKER = "<redacted:runtime-root>"
ROOT_PREFIX = "llm-dev-opencode-capture-"

LOCAL_CLI_ERROR = "local-cli-error"
SANDBOX_FILESYSTEM_DENIED = "sandbox-filesystem-denied"

# Strong process-local markers (unchanged from the frozen classifier): the bun
# sqlite module tag and the OpenCode migration exit-code enum names. Bare SQL
# prose can legitimately appear in a genuine UPSTREAM error body and must keep
# its upstream class.
STRONG_LOCAL_MARKERS = re.compile(r"(bun:sqlite|databasemigrations|localmigrations)")

# Diagnostic label words. Case-insensitivity applies ONLY to these words — never
# to the captured path, which is compared exactly.
_ERRNO_NAMES = sorted({name for name in errno.errorcode.values()}, key=len, reverse=True)
_LABEL_WORDS = ["unknown", "error", "fatal"] + [name.lower() for name in _ERRNO_NAMES]


# R2 — the FIXED, PORTABLE trailing errno-phrase vocabulary. These five phrases
# are the whole trailer grammar: nothing else may follow the closing paren.
#
# The vocabulary is frozen here rather than derived from the host's
# errno.errorcode / os.strerror, so the classifier is NOT OS-dependent and can
# never admit a network/provider errno phrase (e.g. "connection refused"),
# arbitrary prose, a bare errno NAME after the paren, a valid phrase followed by
# extra words, or a same-line HTTP/JSON upstream envelope such as
# "HTTP 503 service unavailable" — all of which keep their existing generic
# class.
_TRAILER_PHRASES = (
    "permission denied",
    "operation not permitted",
    "read-only file system",
    "access denied",
    "no such file or directory",
)

_NONCE_DOMAIN = "opencode-capture-v1:"

DEFAULT_CAPTURE_TIMEOUT = float(os.environ.get("LLM_DEV_OPENCODE_CAPTURE_TIMEOUT", "3600"))
DEFAULT_KILL_GRACE = float(os.environ.get("LLM_DEV_OPENCODE_KILL_GRACE", "10"))
DEFAULT_DRAIN_TIMEOUT = float(os.environ.get("LLM_DEV_OPENCODE_DRAIN_TIMEOUT", "20"))


class SanitizerError(RuntimeError):
    """The fail-closed sentinel assertion failed: a generated-root spelling survived."""


class RuntimeRootError(RuntimeError):
    """The validated absolute temp parent, or the created root, is unusable."""


# ---------------------------------------------------------------------------
# Wrapper-owned per-capture runtime root
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RuntimeRoot:
    """One capture owns one runtime root; it is never shared across captures."""

    root: str
    root_realpath: str
    data_home: str
    data_home_realpath: str
    state_home: str
    spool_dir: str
    sentinel: str
    dev: int
    ino: int
    mode: int

    def to_json(self) -> dict:
        # Never emitted to a persisted surface: this crosses the process
        # boundary to the wrapper's shell variables only.
        return {
            "root": self.root,
            "root_realpath": self.root_realpath,
            "data_home": self.data_home,
            "state_home": self.state_home,
            "spool_dir": self.spool_dir,
            "sentinel": self.sentinel,
            "dev": self.dev,
            "ino": self.ino,
            "mode": oct(self.mode),
        }


def validated_temp_parent(parent: str | None = None) -> str:
    """Return a validated ABSOLUTE temp parent directory for the runtime root."""
    candidate = parent or tempfile.gettempdir()
    if not candidate or not os.path.isabs(candidate):
        raise RuntimeRootError("temp parent must be an absolute path")
    if os.path.islink(candidate):
        # The parent itself must not be a symlink: identity checks below bind to
        # the directory we actually created the root in.
        candidate = os.path.realpath(candidate)
    if not os.path.isdir(candidate):
        raise RuntimeRootError("temp parent is not a directory")
    return candidate


def create_runtime_root(parent: str | None = None) -> RuntimeRoot:
    """Create the per-capture runtime root: mode 0700, identity recorded."""
    base = validated_temp_parent(parent)
    root = tempfile.mkdtemp(prefix=ROOT_PREFIX, dir=base)
    os.chmod(root, 0o700)
    st = os.lstat(root)
    if not stat.S_ISDIR(st.st_mode):
        raise RuntimeRootError("runtime root is not a directory")
    if stat.S_IMODE(st.st_mode) != 0o700:
        raise RuntimeRootError("runtime root is not mode 0700")
    data_home = os.path.join(root, "data")
    state_home = os.path.join(root, "state")
    spool_dir = os.path.join(root, "spool")
    for child in (data_home, state_home, spool_dir):
        os.mkdir(child, 0o700)
    return RuntimeRoot(
        root=root,
        root_realpath=os.path.realpath(root),
        data_home=data_home,
        data_home_realpath=os.path.realpath(data_home),
        state_home=state_home,
        spool_dir=spool_dir,
        sentinel=os.path.basename(root),
        dev=st.st_dev,
        ino=st.st_ino,
        mode=stat.S_IMODE(st.st_mode),
    )


def runtime_root_from_parts(root: str, sentinel: str = "") -> RuntimeRoot:
    """Rebuild the root view from a path (used by the CLI subcommands)."""
    st = os.lstat(root)
    data_home = os.path.join(root, "data")
    return RuntimeRoot(
        root=root,
        root_realpath=os.path.realpath(root),
        data_home=data_home,
        data_home_realpath=os.path.realpath(data_home),
        state_home=os.path.join(root, "state"),
        spool_dir=os.path.join(root, "spool"),
        sentinel=sentinel or os.path.basename(root),
        dev=st.st_dev,
        ino=st.st_ino,
        mode=stat.S_IMODE(st.st_mode),
    )


# ---------------------------------------------------------------------------
# Sanitizer boundary (R4.3)
# ---------------------------------------------------------------------------


def _json_escaped(path: str) -> str:
    return path.replace("/", "\\/")


def root_spellings(root: RuntimeRoot) -> list[str]:
    """Every spelling of the generated root, longest first.

    lexical, realpath, JSON-escaped, ``file://``, and finally the bare sentinel
    (the root basename) as a fail-closed backstop.
    """
    spellings: set[str] = set()
    for base in (root.root, root.root_realpath):
        if not base:
            continue
        escaped = _json_escaped(base)
        spellings.update(
            {
                base,
                escaped,
                "file://" + base,
                "file://" + escaped,
            }
        )
    spellings.add(root.sentinel)
    return sorted((s for s in spellings if s), key=len, reverse=True)


def sanitize_text(text: str, root: RuntimeRoot) -> str:
    """Replace every generated-root spelling with the fixed marker, longest-first.

    Fails closed: the bare sentinel must be absent afterwards.
    """
    if not text:
        return text
    out = text
    for spelling in root_spellings(root):
        out = out.replace(spelling, RUNTIME_ROOT_MARKER)
    if root.sentinel and root.sentinel in out:
        raise SanitizerError("generated-root sentinel survived sanitization")
    return out


def sanitize_bytes(data: bytes, root: RuntimeRoot) -> bytes:
    return sanitize_text(data.decode("utf-8", errors="replace"), root).encode("utf-8")


def write_sanitized(dest: str, text: str, root: RuntimeRoot) -> None:
    """Atomically persist the SANITIZED bytes of a capture-derived surface."""
    sanitized = sanitize_text(text, root)
    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest_path.with_name(dest_path.name + ".capture-tmp")
    try:
        tmp.unlink()
    except FileNotFoundError:
        pass
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(sanitized)
    os.replace(str(tmp), str(dest_path))


def sanitize_file(path: str, root: RuntimeRoot) -> None:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    write_sanitized(path, text, root)


# ---------------------------------------------------------------------------
# Capture-bound local failure classes (R2 / R3)
# ---------------------------------------------------------------------------


def _normalize_line_stream(text: str) -> list[str]:
    # Pre-match normalization is limited to stripping \r and normalizing the
    # JSON `\/` escape to `/`. The captured path is NEVER lowercased.
    return text.replace("\r", "").replace("\\/", "/").split("\n")


def sandbox_signature_patterns(root: RuntimeRoot) -> list[re.Pattern[str]]:
    """Whole-line patterns built from re.escape() of THIS capture's two literals.

    The grammar is STRUCTURALLY LOCAL, PORTABLE, and admits nothing else on the
    line:

        [ label ":" ] "FileSystem.open" "(" <this capture's literal> ")"
                      [ (ws | ":") errno-phrase ] EOL

    The optional label is ``unknown``/``error``/``fatal`` or a POSIX errno name
    and MUST be COLON-DELIMITED — a label concatenated directly to
    ``FileSystem.open`` is not accepted. The optional trailer is exactly one of
    the five fixed phrases in ``_TRAILER_PHRASES``, case-insensitively. A bare
    errno name after the closing paren, a valid phrase followed by extra words,
    arbitrary prose, a network/provider phrase, and a same-line HTTP/JSON
    upstream envelope — before or after the paren — do NOT match and keep their
    existing generic class.
    """
    literals = [
        f"{root.data_home}/opencode/log/opencode.log",
        f"{root.data_home_realpath}/opencode/log/opencode.log",
    ]
    label = (
        r"(?:(?i:"
        + "|".join(re.escape(w) for w in _LABEL_WORDS)
        + r")[ \t]*:[ \t]*)?"
    )
    # The separator is EXACT: either at least one horizontal whitespace
    # character, or an optionally-spaced colon. A phrase concatenated directly
    # to the closing paren — "(…/opencode.log)permission denied" — is NOT a
    # local diagnostic and does not match.
    trailer_sep = r"(?:[ \t]+|[ \t]*:[ \t]*)"
    trailer = (
        r"(?:"
        + trailer_sep
        + r"(?i:"
        + "|".join(re.escape(p) for p in _TRAILER_PHRASES)
        + r"))?"
    )
    patterns = []
    seen = set()
    for literal in literals:
        if literal in seen:
            continue
        seen.add(literal)
        patterns.append(
            re.compile(
                r"[ \t]*"
                + label
                + r"(?i:FileSystem\.open)[ \t]*\([ \t]*"
                + re.escape(literal)
                + r"[ \t]*\)"
                + trailer
                + r"[ \t]*"
            )
        )
    return patterns


def matches_sandbox_signature(stderr_text: str, root: RuntimeRoot) -> bool:
    """True only for a whole-line local open-denial naming THIS capture's log path."""
    patterns = sandbox_signature_patterns(root)
    for line in _normalize_line_stream(stderr_text):
        for pattern in patterns:
            if pattern.fullmatch(line):
                return True
    return False


def local_failure_class(stdout_text: str, stderr_text: str, root: RuntimeRoot) -> str:
    """Bind the CLOSED-enum local class from the RAW snapshot (R3 / R4.7).

    The raw bytes are read ONLY long enough to choose a member of the closed
    ``opencode_dispatch_failure_class`` enum. Only that fixed enum value may
    persist: no raw capture byte, generated-root spelling, path, excerpt,
    diagnostic, or pre-sanitization hash is returned or persisted.
    """
    combined = ((stdout_text or "") + "\n" + (stderr_text or "")).lower()
    if STRONG_LOCAL_MARKERS.search(combined):
        return LOCAL_CLI_ERROR
    if matches_sandbox_signature(stderr_text or "", root):
        return SANDBOX_FILESYSTEM_DENIED
    return ""


# ---------------------------------------------------------------------------
# Supervisor (R5)
# ---------------------------------------------------------------------------


def nonce_ack(nonce: str) -> str:
    return hashlib.sha256((_NONCE_DOMAIN + nonce).encode("utf-8")).hexdigest()


def capture_stable_from(
    pipes_eof: bool, child_reaped: bool, nonce_matched: bool, managed_group_drained: bool
) -> bool:
    """`capture-stable` requires ALL FOUR conditions. Neither state proves
    tree-wide descendant termination."""
    return bool(pipes_eof and child_reaped and nonce_matched and managed_group_drained)


@dataclass
class CaptureResult:
    exit_code: int = -1
    pipes_eof: bool = False
    child_reaped: bool = False
    nonce_matched: bool = False
    managed_group_drained: bool = False
    signal_latched: str = ""
    local_failure_class: str = ""
    persisted: bool = False
    child_pid: int = 0
    child_pgid: int = 0
    spool_ids: list = field(default_factory=list)
    spool_nlink_at_spawn: list = field(default_factory=list)
    spool_modes: list = field(default_factory=list)
    spool_cloexec: list = field(default_factory=list)
    spool_inheritable: list = field(default_factory=list)
    spool_creation_paths: list = field(default_factory=list)
    spool_creation_path_absent: bool = False
    spool_closed_after_final_read: bool = False
    proc_fd_policy: str = "unprobed"
    diagnostics: list = field(default_factory=list)

    @property
    def capture_stable(self) -> bool:
        return capture_stable_from(
            self.pipes_eof, self.child_reaped, self.nonce_matched, self.managed_group_drained
        )

    def status_json(self, nonce: str) -> dict:
        """The status channel. Carries NO raw capture byte, no generated-root
        spelling, no path, no excerpt, and no pre-sanitization hash — only the
        closed-enum decision and the supervisor's own state flags."""
        return {
            "nonce_ack": nonce_ack(nonce) if self.nonce_matched else "",
            "exit_code": self.exit_code,
            "capture_stable": self.capture_stable,
            "managed_group_drained": self.managed_group_drained,
            "pipes_eof": self.pipes_eof,
            "child_reaped": self.child_reaped,
            "nonce_matched": self.nonce_matched,
            "signal_latched": self.signal_latched,
            "local_failure_class": self.local_failure_class,
            "persisted": self.persisted,
            "proc_fd_policy": self.proc_fd_policy,
            "diagnostics": self.diagnostics,
        }


def _probe_proc_fd_policy() -> str:
    """Optional Linux diagnostic ONLY. Behavior is NOT gated on /proc denial:
    either outcome is acceptable and neither changes the contract."""
    if not sys.platform.startswith("linux"):
        return "unprobed"
    try:
        os.listdir("/proc/self/fd")
    except OSError:
        return "denied"
    return "readable"


def _open_spool(root: RuntimeRoot) -> tuple[int, str, int, bool, bool, int]:
    """Create one spool descriptor: 0600, FD_CLOEXEC, non-inheritable, unlinked
    before the child is spawned (st_nlink == 0 at spawn). No pathname is ever
    given to the child."""
    fd, path = tempfile.mkstemp(prefix="capture-", dir=root.spool_dir)
    os.fchmod(fd, 0o600)
    flags = fcntl.fcntl(fd, fcntl.F_GETFD)
    fcntl.fcntl(fd, fcntl.F_SETFD, flags | fcntl.FD_CLOEXEC)
    os.set_inheritable(fd, False)
    os.unlink(path)  # the creation pathname is gone BEFORE spawn
    st = os.fstat(fd)
    cloexec = bool(fcntl.fcntl(fd, fcntl.F_GETFD) & fcntl.FD_CLOEXEC)
    inheritable = os.get_inheritable(fd)
    return fd, path, st.st_nlink, cloexec, inheritable, stat.S_IMODE(st.st_mode)


def _terminate_group(pgid: int, sig: int) -> None:
    if pgid <= 1:
        return
    try:
        os.killpg(pgid, sig)
    except OSError:
        pass


def _group_drained(pgid: int) -> bool:
    if pgid <= 1:
        return True
    try:
        os.killpg(pgid, 0)
    except OSError as exc:
        return exc.errno == errno.ESRCH
    return False


def run_supervised(
    argv: list[str],
    *,
    root: RuntimeRoot,
    nonce: str,
    cwd: str | None = None,
    env_overrides: dict | None = None,
    stdout_dest: str | None = None,
    stderr_dest: str | None = None,
    timeout: float = DEFAULT_CAPTURE_TIMEOUT,
    kill_grace: float = DEFAULT_KILL_GRACE,
    drain_timeout: float = DEFAULT_DRAIN_TIMEOUT,
) -> CaptureResult:
    """Supervise one OpenCode invocation (the `--version` probe or one existing
    primary/fallback attempt) in a fresh process group/session.

    Classification, sanitization, and persistence happen ONLY after
    `capture-stable`, from ONE wrapper-owned post-capture snapshot; the spool is
    not reread for persistence.
    """
    result = CaptureResult()
    result.proc_fd_policy = _probe_proc_fd_policy()

    spool_fds: list[int] = []
    for _ in range(2):
        fd, path, nlink, cloexec, inheritable, mode = _open_spool(root)
        spool_fds.append(fd)
        st = os.fstat(fd)
        result.spool_ids.append([st.st_dev, st.st_ino])
        result.spool_nlink_at_spawn.append(nlink)
        result.spool_modes.append(mode)
        result.spool_cloexec.append(cloexec)
        result.spool_inheritable.append(inheritable)
        result.spool_creation_paths.append(path)
    result.spool_creation_path_absent = all(
        not os.path.lexists(p) for p in result.spool_creation_paths
    )

    r_out, w_out = os.pipe()
    r_err, w_err = os.pipe()

    child_env = dict(os.environ)
    # R4.1 — the ONLY child-environment rebinding is XDG_DATA_HOME and
    # XDG_STATE_HOME. HOME, XDG_CONFIG_HOME, and XDG_CACHE_HOME are never set,
    # cleared, or rebound here.
    child_env["XDG_DATA_HOME"] = root.data_home
    child_env["XDG_STATE_HOME"] = root.state_home
    for key, value in (env_overrides or {}).items():
        child_env[str(key)] = str(value)

    latch: dict = {"signal": "", "at": 0.0, "killed": False}
    previous_handlers: dict = {}
    proc = None

    def _handler(signum, _frame):
        if not latch["signal"]:
            latch["signal"] = signal.Signals(signum).name
            latch["at"] = time.monotonic()
            if proc is not None and result.child_pgid:
                _terminate_group(result.child_pgid, signal.SIGTERM)

    try:
        proc = subprocess.Popen(  # noqa: S603 — argv is wrapper-owned
            argv,
            cwd=cwd,
            env=child_env,
            stdin=subprocess.DEVNULL,  # existing stdin handling is unchanged
            stdout=w_out,
            stderr=w_err,
            close_fds=True,
            start_new_session=True,  # fresh process group AND session
        )
    finally:
        os.close(w_out)
        os.close(w_err)

    result.child_pid = proc.pid
    try:
        result.child_pgid = os.getpgid(proc.pid)
    except OSError:
        result.child_pgid = proc.pid

    for signame in ("SIGHUP", "SIGINT", "SIGTERM"):
        signum = getattr(signal, signame)
        try:
            previous_handlers[signum] = signal.signal(signum, _handler)
        except (ValueError, OSError):  # not the main thread / unsupported
            pass

    try:
        deadline = time.monotonic() + max(timeout, 0.1)
        open_pipes = {r_out: spool_fds[0], r_err: spool_fds[1]}
        while open_pipes:
            if latch["signal"] and not latch["killed"]:
                if time.monotonic() - latch["at"] >= kill_grace:
                    _terminate_group(result.child_pgid, signal.SIGKILL)
                    latch["killed"] = True
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                # An escaped descendant retaining a capture pipe prevents EOF:
                # `capture-stable` is never reached and we fail closed.
                result.diagnostics.append("capture pipes did not reach EOF before the deadline")
                break
            ready, _, _ = select.select(list(open_pipes), [], [], min(remaining, 0.25))
            for fd in ready:
                try:
                    chunk = os.read(fd, 65536)
                except OSError:
                    chunk = b""
                if not chunk:
                    os.close(fd)
                    del open_pipes[fd]
                else:
                    os.write(open_pipes[fd], chunk)
        else:
            result.pipes_eof = True

        for fd in list(open_pipes):
            try:
                os.close(fd)
            except OSError:
                pass

        if result.pipes_eof:
            try:
                result.exit_code = proc.wait(timeout=max(kill_grace, 1.0))
                result.child_reaped = True
            except subprocess.TimeoutExpired:
                _terminate_group(result.child_pgid, signal.SIGTERM)
                try:
                    result.exit_code = proc.wait(timeout=max(kill_grace, 1.0))
                    result.child_reaped = True
                except subprocess.TimeoutExpired:
                    _terminate_group(result.child_pgid, signal.SIGKILL)
                    try:
                        result.exit_code = proc.wait(timeout=max(kill_grace, 1.0))
                        result.child_reaped = True
                    except subprocess.TimeoutExpired:
                        result.diagnostics.append("direct child was not reaped")
        else:
            # Fail closed. Reclaim the managed group with TERM then a bounded
            # KILL so the wrapper does not leak the capture's processes.
            _terminate_group(result.child_pgid, signal.SIGTERM)
            try:
                proc.wait(timeout=max(kill_grace, 1.0))
            except subprocess.TimeoutExpired:
                _terminate_group(result.child_pgid, signal.SIGKILL)
                try:
                    proc.wait(timeout=max(kill_grace, 1.0))
                except subprocess.TimeoutExpired:
                    pass

        # managed-group-drained: the ORIGINAL process group returns ESRCH.
        drain_deadline = time.monotonic() + max(drain_timeout, 0.1)
        escalated = False
        while time.monotonic() < drain_deadline:
            if _group_drained(result.child_pgid):
                result.managed_group_drained = True
                break
            if not escalated and time.monotonic() > drain_deadline - max(kill_grace, 1.0):
                # Bounded escalation, confined to the group this supervisor
                # created. It never reaches a process outside that group.
                _terminate_group(result.child_pgid, signal.SIGTERM)
                _terminate_group(result.child_pgid, signal.SIGKILL)
                escalated = True
            time.sleep(0.05)
        else:
            if _group_drained(result.child_pgid):
                result.managed_group_drained = True
        if not result.managed_group_drained:
            result.diagnostics.append("managed process group did not drain")

        result.nonce_matched = bool(nonce)

        # Classify, sanitize, and persist ONLY after capture-stable — and never
        # after a caught signal (no capture-derived persistence before the first
        # persistence write).
        if result.capture_stable and not latch["signal"]:
            snapshots = []
            for fd in spool_fds:
                os.lseek(fd, 0, os.SEEK_SET)
                chunks = []
                while True:
                    chunk = os.read(fd, 65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
                snapshots.append(b"".join(chunks).decode("utf-8", errors="replace"))
            # The spool descriptors are closed promptly after their FINAL
            # processing read (hygiene only — not claimed to defeat ptrace or a
            # prior hostile duplicate), and the spool is NOT reread for
            # persistence.
            for fd in spool_fds:
                os.close(fd)
            spool_fds = []
            result.spool_closed_after_final_read = True

            raw_stdout, raw_stderr = snapshots
            # R4.7: the SOLE bounded raw DECISION-provenance exception. Only the
            # closed-enum value survives this call.
            result.local_failure_class = local_failure_class(raw_stdout, raw_stderr, root)

            if stdout_dest:
                write_sanitized(stdout_dest, raw_stdout, root)
            if stderr_dest:
                write_sanitized(stderr_dest, raw_stderr, root)
            result.persisted = True
        else:
            result.signal_latched = latch["signal"]
    finally:
        for signum, handler in previous_handlers.items():
            try:
                signal.signal(signum, handler)
            except (ValueError, OSError):
                pass
        for fd in spool_fds:
            try:
                os.close(fd)
            except OSError:
                pass

    result.signal_latched = latch["signal"]
    result.diagnostics = [sanitize_text(d, root) for d in result.diagnostics]
    return result


# ---------------------------------------------------------------------------
# Cleanup — identity-checked, fd-rooted, no-follow, BEST-EFFORT (R4.5)
# ---------------------------------------------------------------------------


def _purge_dir(dirfd: int, root_dev: int, depth: int = 0) -> bool:
    if depth > 64:
        return False
    ok = True
    try:
        names = os.listdir(dirfd)
    except OSError:
        return False
    for name in names:
        try:
            st = os.lstat(name, dir_fd=dirfd)
        except FileNotFoundError:
            continue
        except OSError:
            ok = False
            continue
        if st.st_dev != root_dev:
            # Boundary ambiguity (a mount point appeared inside the root).
            ok = False
            continue
        if stat.S_ISDIR(st.st_mode):
            try:
                sub = os.open(
                    name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dirfd
                )
            except OSError:
                ok = False
                continue
            try:
                if not _purge_dir(sub, root_dev, depth + 1):
                    ok = False
                    continue
            finally:
                os.close(sub)
            try:
                os.rmdir(name, dir_fd=dirfd)
            except OSError:
                ok = False
        else:
            try:
                os.unlink(name, dir_fd=dirfd)  # never follows the final component
            except FileNotFoundError:
                continue
            except OSError:
                ok = False
    return ok


def cleanup_runtime_root(
    root: str, dev: int, ino: int, *, after_purge_hook=None
) -> str:
    """Best-effort removal of the wrapper-created runtime root.

    NOT "safe". Aborts and LEAVES RESIDUE on identity/boundary ambiguity,
    repopulation, or a non-empty directory at removal time. Adds no projection,
    transaction, or rollback subsystem. Best-effort residue may remain: the root
    is created 0700, but its mode and name are not guaranteed afterwards.

    ``after_purge_hook`` is a deterministic test seam used by the fixture to
    reproduce repopulation; production callers never pass it.
    """
    try:
        st = os.lstat(root)
    except OSError:
        return "aborted-missing"
    if not stat.S_ISDIR(st.st_mode):
        return "aborted-identity-ambiguous"
    if st.st_dev != dev or st.st_ino != ino:
        return "aborted-identity-ambiguous"
    try:
        dirfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError:
        return "aborted-identity-ambiguous"
    try:
        fst = os.fstat(dirfd)
        if fst.st_dev != dev or fst.st_ino != ino:
            return "aborted-identity-ambiguous"
        purged = _purge_dir(dirfd, dev)
    finally:
        os.close(dirfd)
    if after_purge_hook is not None:
        after_purge_hook(root)
    if not purged:
        return "aborted-non-empty"
    try:
        os.rmdir(root)
    except OSError as exc:
        if exc.errno == errno.ENOTEMPTY:
            return "aborted-repopulated"
        return "aborted-non-empty"
    return "removed"


# ---------------------------------------------------------------------------
# CLI — the wrapper's only interface to this helper
# ---------------------------------------------------------------------------


def _cmd_create_root(args) -> int:
    root = create_runtime_root(args.parent or None)
    print(json.dumps(root.to_json(), sort_keys=True))
    return 0


def _cmd_run(args) -> int:
    root = runtime_root_from_parts(args.root, args.sentinel)
    env_overrides = {}
    for item in args.env or []:
        key, _, value = item.partition("=")
        if key:
            env_overrides[key] = value
    result = run_supervised(
        args.argv,
        root=root,
        nonce=args.nonce,
        cwd=args.cwd or None,
        env_overrides=env_overrides,
        stdout_dest=args.stdout_dest or None,
        stderr_dest=args.stderr_dest or None,
        timeout=args.timeout,
        kill_grace=args.kill_grace,
    )
    print(json.dumps(result.status_json(args.nonce), sort_keys=True))
    if not result.persisted:
        return 70
    return 0


def _cmd_cleanup_root(args) -> int:
    status = cleanup_runtime_root(args.root, args.dev, args.ino)
    print(json.dumps({"cleanup": status}, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="opencode_capture")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create-root")
    create.add_argument("--parent", default="")
    create.set_defaults(func=_cmd_create_root)

    run = sub.add_parser("run")
    run.add_argument("--root", required=True)
    run.add_argument("--sentinel", default="")
    run.add_argument("--nonce", required=True)
    run.add_argument("--cwd", default="")
    run.add_argument("--env", action="append", default=[])
    run.add_argument("--stdout-dest", default="")
    run.add_argument("--stderr-dest", default="")
    run.add_argument("--timeout", type=float, default=DEFAULT_CAPTURE_TIMEOUT)
    run.add_argument("--kill-grace", type=float, default=DEFAULT_KILL_GRACE)
    run.add_argument("argv", nargs=argparse.REMAINDER)
    run.set_defaults(func=_cmd_run)

    cleanup = sub.add_parser("cleanup-root")
    cleanup.add_argument("--root", required=True)
    cleanup.add_argument("--dev", type=int, required=True)
    cleanup.add_argument("--ino", type=int, required=True)
    cleanup.set_defaults(func=_cmd_cleanup_root)

    args = parser.parse_args(argv)
    if args.command == "run":
        if args.argv and args.argv[0] == "--":
            args.argv = args.argv[1:]
        if not args.argv:
            parser.error("run requires a child argv after --")
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
