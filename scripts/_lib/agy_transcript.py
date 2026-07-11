#!/usr/bin/env python3
"""Fail-closed capture helpers for AGY's structured terminal response.

AGY ``--print`` is a multiplexed transport stream: planner updates and the
terminal model response can share stdout.  The dispatcher normally treats
stdout as the Gemini artifact, but it may use this module only when the
wrapper-owned AGY log and a fresh ``transcript_full.jsonl`` prove which final
model response produced that stream.

The capture path never edits raw stdout.  It writes a separate, immutable
sidecar only after the transcript reconstructs raw stdout exactly (apart from
one final line feed) and the terminal response independently satisfies F35
plus the dispatch-intent frontmatter binding.  The verifier uses the
repo-owned raw capture and sidecar only; it never reads a host transcript.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import importlib.util
import json
import os
import re
import secrets
import stat
import sys
from pathlib import Path
from typing import Any

try:
    from verdict_shape import classify_verdict_shape
except ModuleNotFoundError:  # Loaded by verify-family-dispatch via a file spec.
    _verdict_shape_path = Path(__file__).with_name("verdict_shape.py")
    _verdict_shape_spec = importlib.util.spec_from_file_location(
        "_agy_transcript_verdict_shape", _verdict_shape_path
    )
    assert _verdict_shape_spec and _verdict_shape_spec.loader
    _verdict_shape = importlib.util.module_from_spec(_verdict_shape_spec)
    _verdict_shape_spec.loader.exec_module(_verdict_shape)
    classify_verdict_shape = _verdict_shape.classify_verdict_shape


MAX_LOG_BYTES = 2 * 1024 * 1024
MAX_TRANSCRIPT_BYTES = 8 * 1024 * 1024
# The existing Gemini artifact path read raw stdout and a prior artifact
# without a separate size cap. Keep that compatibility when materialize is
# used for ordinary raw_stdout; transcript capture itself remains bounded.
MAX_MATERIALIZE_BYTES: int | None = None
CONVERSATION_RE = re.compile(
    r"\bCreated\s+conversation\s+"
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b",
    re.IGNORECASE,
)
PRINT_CONVERSATION_RE = re.compile(
    r"\bPrint\s+mode:\s+conversation="
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
    r",\s*sending\s+message\b",
    re.IGNORECASE,
)
PROTOCOL = "agy-transcript-final-v1"
BINDING_PROTOCOL = "agy-transcript-binding-v1"
BINDING_SOURCE = "wrapper-owned-agy-log-v1"
_MISSING = object()


def sha256_prefixed(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _failure(reason: str) -> dict[str, Any]:
    """Return an intentionally path-free capture failure result."""
    return {"promoted": False, "reason": reason}


def _identity(st: os.stat_result) -> tuple[int, int]:
    return (st.st_dev, st.st_ino)


def _read_identity(st: os.stat_result) -> tuple[int, int, int, int]:
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)


def _has_safe_dirfd_primitives(*, materialize: bool = False) -> bool:
    """Return whether this Python can make the required POSIX calls safely.

    There is intentionally no pathname-I/O fallback. macOS provides all of
    these primitives, but a host that does not must fail closed rather than
    silently reintroduce symlink races.
    """
    required = ("O_DIRECTORY", "O_NOFOLLOW")
    if not all(hasattr(os, name) for name in required):
        return False
    if os.open not in os.supports_dir_fd or os.stat not in os.supports_dir_fd:
        return False
    if os.stat not in os.supports_follow_symlinks:
        return False
    if materialize and (
        os.mkdir not in os.supports_dir_fd or os.rename not in os.supports_dir_fd
    ):
        return False
    return True


def _directory_flags() -> int:
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    return flags


def _regular_read_flags() -> int:
    flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    return flags


def _regular_create_flags() -> int:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    return flags


def _safe_leaf_name(name: str) -> bool:
    return bool(name) and name not in {".", ".."} and os.sep not in name


def _absolute_components(path: Path) -> tuple[list[str] | None, str | None]:
    raw = os.fspath(path)
    if not os.path.isabs(raw):
        return None, "not-absolute"
    raw_parts = raw.split(os.sep)
    if any(part == ".." for part in raw_parts):
        return None, "path-traversal"
    normalized = os.path.normpath(raw)
    if normalized == os.path.sep:
        return [], None
    return [part for part in normalized.split(os.sep) if part], None


def _relative_components(root: Path, candidate: Path) -> tuple[list[str] | None, str | None]:
    """Return lexical child components without resolving symlinks."""
    root_parts, root_error = _absolute_components(root)
    candidate_parts, candidate_error = _absolute_components(candidate)
    if root_error:
        return None, "root-" + root_error
    if candidate_error:
        return None, "candidate-" + candidate_error
    assert root_parts is not None and candidate_parts is not None
    if candidate_parts[: len(root_parts)] != root_parts:
        return None, "outside-root"
    return candidate_parts[len(root_parts) :], None


class _SafeDirectory:
    """A no-follow directory FD plus the chain that binds it to ``/``."""

    def __init__(
        self,
        fds: list[int],
        links: list[tuple[int, str, int]],
        anchor: "_SafeDirectory | None" = None,
    ) -> None:
        self.fds = fds
        self.links = links
        self.anchor = anchor

    @property
    def fd(self) -> int:
        if self.fds:
            return self.fds[-1]
        assert self.anchor is not None
        return self.anchor.fd

    def verify(self) -> str | None:
        if self.anchor:
            anchor_error = self.anchor.verify()
            if anchor_error:
                return anchor_error
        for parent_fd, name, child_fd in self.links:
            try:
                current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
                opened = os.fstat(child_fd)
            except OSError:
                return "ancestor-replaced"
            if (
                stat.S_ISLNK(current.st_mode)
                or not stat.S_ISDIR(current.st_mode)
                or _identity(current) != _identity(opened)
            ):
                return "ancestor-replaced"
        return None

    def close(self) -> None:
        for descriptor in reversed(self.fds):
            try:
                os.close(descriptor)
            except OSError:
                pass
        self.fds.clear()


def _open_child_directory(parent_fd: int, name: str) -> tuple[int | None, str | None]:
    if not _safe_leaf_name(name):
        return None, "unsafe-component"
    try:
        descriptor = os.open(name, _directory_flags(), dir_fd=parent_fd)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            return None, "symlink"
        if exc.errno == errno.ENOTDIR:
            try:
                current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
            except OSError:
                current = None
            if current is not None and stat.S_ISLNK(current.st_mode):
                return None, "symlink"
        if exc.errno == errno.ENOENT:
            return None, "missing"
        if exc.errno == errno.ENOTDIR:
            return None, "not-directory"
        return None, "open-failed"
    try:
        opened = os.fstat(descriptor)
    except OSError:
        os.close(descriptor)
        return None, "open-failed"
    if not stat.S_ISDIR(opened.st_mode):
        os.close(descriptor)
        return None, "not-directory"
    return descriptor, None


def _open_absolute_directory(path: Path) -> tuple[_SafeDirectory | None, str | None]:
    """Open an absolute directory through a no-follow FD chain from ``/``."""
    if not _has_safe_dirfd_primitives():
        return None, "safe-open-unsupported"
    components, component_error = _absolute_components(path)
    if component_error:
        return None, component_error
    assert components is not None
    try:
        root_fd = os.open(os.path.sep, _directory_flags())
    except OSError:
        return None, "root-open-failed"
    chain = _SafeDirectory([root_fd], [])
    try:
        parent_fd = root_fd
        for component in components:
            child_fd, child_error = _open_child_directory(parent_fd, component)
            if child_error:
                chain.close()
                return None, child_error
            assert child_fd is not None
            chain.fds.append(child_fd)
            chain.links.append((parent_fd, component, child_fd))
            parent_fd = child_fd
        return chain, None
    except Exception:
        chain.close()
        raise


def _open_relative_directory(
    anchor: _SafeDirectory,
    components: list[str],
    *,
    create: bool,
) -> tuple[_SafeDirectory | None, str | None]:
    """Open (and, when requested, mkdir) a no-follow child directory chain."""
    if not _has_safe_dirfd_primitives(materialize=create):
        return None, "safe-open-unsupported"
    anchor_error = anchor.verify()
    if anchor_error:
        return None, anchor_error
    chain = _SafeDirectory([], [], anchor=anchor)
    parent_fd = anchor.fd
    try:
        for component in components:
            if not _safe_leaf_name(component):
                chain.close()
                return None, "unsafe-component"
            child_fd, child_error = _open_child_directory(parent_fd, component)
            if child_error == "missing" and create:
                try:
                    os.mkdir(component, 0o755, dir_fd=parent_fd)
                except FileExistsError:
                    pass
                except OSError:
                    chain.close()
                    return None, "mkdir-failed"
                child_fd, child_error = _open_child_directory(parent_fd, component)
            if child_error:
                chain.close()
                return None, child_error
            assert child_fd is not None
            chain.fds.append(child_fd)
            chain.links.append((parent_fd, component, child_fd))
            parent_fd = child_fd
        return chain, None
    except Exception:
        chain.close()
        raise


def _read_regular_at(
    directory: _SafeDirectory,
    name: str,
    max_bytes: int | None,
    *,
    min_mtime_ns: int | None = None,
) -> tuple[bytes | None, str | None]:
    """Read a named regular file through a verified directory FD.

    The leaf is checked by descriptor before and after reading, and by a final
    no-follow fstatat lookup.  That detects both mutation through the same
    inode and a pathname replacement after the descriptor was opened.
    """
    if not _has_safe_dirfd_primitives():
        return None, "safe-open-unsupported"
    if not _safe_leaf_name(name):
        return None, "unsafe-name"
    chain_error = directory.verify()
    if chain_error:
        return None, chain_error
    try:
        descriptor = os.open(name, _regular_read_flags(), dir_fd=directory.fd)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            return None, "symlink"
        if exc.errno == errno.ENOENT:
            return None, "missing"
        if exc.errno == errno.ENOTDIR:
            return None, "not-regular"
        return None, "open-failed"
    try:
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            return None, "not-regular"
        if before.st_size < 0 or (max_bytes is not None and before.st_size > max_bytes):
            return None, "size"
        if min_mtime_ns is not None and before.st_mtime_ns < min_mtime_ns:
            return None, "stale"
        chunks: list[bytes] = []
        remaining = before.st_size + 1
        while remaining:
            chunk = os.read(descriptor, min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        data = b"".join(chunks)
        after = os.fstat(descriptor)
        if _read_identity(before) != _read_identity(after) or len(data) != before.st_size:
            return None, "changed-during-read"
        try:
            current = os.stat(name, dir_fd=directory.fd, follow_symlinks=False)
        except OSError:
            return None, "replaced-after-open"
        if (
            stat.S_ISLNK(current.st_mode)
            or not stat.S_ISREG(current.st_mode)
            or _identity(current) != _identity(before)
        ):
            return None, "replaced-after-open"
        chain_error = directory.verify()
        if chain_error:
            return None, chain_error
        return data, None
    except OSError:
        return None, "unreadable"
    finally:
        os.close(descriptor)


def _cleanup_owned_leaf(directory: _SafeDirectory, name: str, identity: tuple[int, int]) -> None:
    """Remove a failed temporary/sidecar only if it is still our inode."""
    try:
        current = os.stat(name, dir_fd=directory.fd, follow_symlinks=False)
        if _identity(current) == identity:
            os.unlink(name, dir_fd=directory.fd)
    except OSError:
        pass


def _create_new_regular_at(
    directory: _SafeDirectory,
    name: str,
    data: bytes,
    *,
    mode: int = 0o600,
) -> str | None:
    """Create an immutable new evidence leaf in a verified directory."""
    if not _has_safe_dirfd_primitives():
        return "safe-open-unsupported"
    if not _safe_leaf_name(name):
        return "unsafe-name"
    chain_error = directory.verify()
    if chain_error:
        return "parent-" + chain_error
    try:
        descriptor = os.open(name, _regular_create_flags(), mode, dir_fd=directory.fd)
    except OSError as exc:
        if exc.errno == errno.EEXIST:
            return "exists"
        if exc.errno == errno.ELOOP:
            return "symlink"
        return "create-failed"
    identity: tuple[int, int] | None = None
    write_error: str | None = None
    try:
        opened = os.fstat(descriptor)
        identity = _identity(opened)
        if not stat.S_ISREG(opened.st_mode):
            write_error = "not-regular"
        else:
            offset = 0
            while offset < len(data):
                written = os.write(descriptor, data[offset:])
                if written <= 0:
                    write_error = "write-failed"
                    break
                offset += written
            if write_error is None:
                os.fsync(descriptor)
                after = os.fstat(descriptor)
                if _identity(after) != identity or after.st_size != len(data):
                    write_error = "changed-during-write"
    except OSError:
        write_error = "write-failed"
    finally:
        os.close(descriptor)
    if write_error:
        _cleanup_owned_leaf(directory, name, identity or (-1, -1))
        return write_error
    try:
        current = os.stat(name, dir_fd=directory.fd, follow_symlinks=False)
    except OSError:
        _cleanup_owned_leaf(directory, name, identity or (-1, -1))
        return "replaced-during-write"
    if (
        identity is None
        or stat.S_ISLNK(current.st_mode)
        or not stat.S_ISREG(current.st_mode)
        or _identity(current) != identity
    ):
        _cleanup_owned_leaf(directory, name, identity or (-1, -1))
        return "replaced-during-write"
    chain_error = directory.verify()
    if chain_error:
        _cleanup_owned_leaf(directory, name, identity)
        return "parent-" + chain_error
    return None


def _parse_conversation_id(log_bytes: bytes) -> tuple[str | None, str | None]:
    try:
        log_text = log_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None, "log-not-utf8"
    created_ids = {match.group(1).lower() for match in CONVERSATION_RE.finditer(log_text)}
    printed_ids = {match.group(1).lower() for match in PRINT_CONVERSATION_RE.finditer(log_text)}
    if not created_ids:
        return None, "conversation-id-missing"
    if len(created_ids) != 1 or len(printed_ids) != 1:
        return None, "conversation-id-ambiguous"
    created_id = next(iter(created_ids))
    printed_id = next(iter(printed_ids))
    if created_id != printed_id:
        return None, "conversation-id-mismatch"
    return created_id, None


def _load_planner_responses(
    transcript_bytes: bytes,
) -> tuple[list[dict[str, Any]] | None, list[dict[str, Any]] | None, str | None]:
    if not transcript_bytes.endswith(b"\n"):
        return None, None, "transcript-truncated"
    try:
        transcript_text = transcript_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None, None, "transcript-not-utf8"

    responses: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    for line in transcript_text.splitlines():
        if not line.strip():
            return None, None, "transcript-blank-line"
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            return None, None, "transcript-jsonl-invalid"
        if not isinstance(row, dict):
            return None, None, "transcript-row-not-object"
        rows.append(row)
        if row.get("type") != "PLANNER_RESPONSE":
            continue

        # AGY records tool actions as MODEL/DONE PLANNER_RESPONSE rows with
        # nonempty ``tool_calls`` but without a ``content`` key.  They are
        # part of the transcript provenance, but contribute no bytes to the
        # print-stream reconstruction.  Do not generalize that exception to
        # content-less, non-tool planner responses: those remain malformed.
        tool_calls = row.get("tool_calls", _MISSING)
        if tool_calls is not _MISSING and not isinstance(tool_calls, list):
            return None, None, "planner-tool-calls-not-list"
        content = row.get("content", _MISSING)
        if content is _MISSING:
            if (
                not isinstance(tool_calls, list)
                or not tool_calls
                or row.get("source") != "MODEL"
                or row.get("status") != "DONE"
            ):
                return None, None, "planner-content-not-string"
        elif not isinstance(content, str):
            return None, None, "planner-content-not-string"
        responses.append(row)
    if not responses:
        return None, None, "planner-response-missing"
    return responses, rows, None


def _tool_call_free(row: dict[str, Any]) -> bool:
    """Return whether a response has no tool calls.

    AGY omits ``tool_calls`` on the final response.  Absence therefore means
    no calls, while an explicitly malformed value is never treated as clean.
    ``_load_planner_responses`` rejects malformed values before this helper is
    normally reached; retaining the check here keeps the terminal predicate
    fail-closed when called independently.
    """
    if "tool_calls" not in row:
        return True
    tool_calls = row["tool_calls"]
    return isinstance(tool_calls, list) and not tool_calls


def _validate_terminal(
    responses: list[dict[str, Any]],
    rows: list[dict[str, Any]],
    *,
    raw_bytes: bytes,
    phase: str,
    role: str,
    family: str,
    deliverable_id: str,
) -> tuple[bytes | None, str | None]:
    """Validate transcript reconstruction and return exact final bytes."""
    contents = [
        content
        for row in responses
        if isinstance((content := row.get("content")), str) and content
    ]
    if not contents:
        return None, "planner-content-empty"
    reconstructed = "\n".join(contents).encode("utf-8")
    if raw_bytes not in {reconstructed, reconstructed + b"\n"}:
        return None, "raw-reconstruction-mismatch"

    terminal_indexes = [
        index
        for index, row in enumerate(rows)
        if row.get("type") == "PLANNER_RESPONSE"
        and row.get("status") == "DONE"
        and row.get("source") == "MODEL"
        and _tool_call_free(row)
    ]
    if len(terminal_indexes) > 1:
        return None, "terminal-response-ambiguous"
    if not terminal_indexes:
        model_done_rows = [
            row
            for row in rows
            if row.get("status") == "DONE" and row.get("source") == "MODEL"
        ]
        if model_done_rows:
            if any(row.get("type") == "PLANNER_RESPONSE" for row in model_done_rows):
                return None, "terminal-response-has-tools"
            return None, "terminal-response-wrong-type"
        return None, "terminal-response-missing"
    terminal_index = terminal_indexes[0]
    if terminal_index != len(rows) - 1:
        return None, "terminal-response-not-last"
    terminal_row = rows[terminal_index]
    if not _tool_call_free(terminal_row):
        return None, "terminal-response-has-tools"
    terminal_text = terminal_row.get("content")
    if not isinstance(terminal_text, str):
        return None, "terminal-response-not-string"
    if not terminal_text:
        return None, "terminal-response-empty"
    terminal_bytes = terminal_text.encode("utf-8")
    if not raw_bytes.endswith(terminal_bytes) and not raw_bytes.endswith(terminal_bytes + b"\n"):
        return None, "terminal-not-raw-suffix"

    shape = classify_verdict_shape(terminal_text, require_h1=True)
    if shape.get("shape") != "verdict_shaped":
        return None, "terminal-f35-invalid"
    frontmatter = shape.get("frontmatter") or {}
    expected = {
        "phase": phase,
        "role": role,
        "family": family,
        "deliverable_id": deliverable_id,
        "status": "completed",
    }
    if any(not value for key, value in expected.items() if key != "status"):
        return None, "intent-binding-missing"
    for key, expected_value in expected.items():
        if str(frontmatter.get(key) or "") != expected_value:
            return None, "terminal-intent-mismatch"
    return terminal_bytes, None


def capture_terminal_sidecar(
    *,
    artifact_root: Path,
    evidence_dir: Path,
    raw_path: Path,
    agy_log_path: Path,
    sidecar_path: Path,
    home: Path,
    started_ns: int,
    phase: str,
    role: str,
    family: str,
    deliverable_id: str,
) -> dict[str, Any]:
    """Capture a verified terminal AGY response or return a fail-closed reason."""
    artifact_root_fd: _SafeDirectory | None = None
    evidence_fd: _SafeDirectory | None = None
    home_fd: _SafeDirectory | None = None
    transcript_fd: _SafeDirectory | None = None
    try:
        artifact_root_fd, artifact_root_error = _open_absolute_directory(artifact_root)
        if artifact_root_error:
            return _failure("artifact-root-" + artifact_root_error)
        assert artifact_root_fd is not None
        evidence_components, evidence_error = _relative_components(artifact_root, evidence_dir)
        if evidence_error or not evidence_components:
            return _failure("evidence-dir-" + (evidence_error or "not-child"))
        evidence_fd, evidence_open_error = _open_relative_directory(
            artifact_root_fd, evidence_components, create=False
        )
        if evidence_open_error:
            return _failure("evidence-dir-" + evidence_open_error)
        assert evidence_fd is not None

        def evidence_leaf(path: Path, label: str) -> tuple[str | None, dict[str, Any] | None]:
            components, component_error = _relative_components(evidence_dir, path)
            if component_error or not components or len(components) != 1:
                return None, _failure(label + "-outside-evidence")
            return components[0], None

        raw_name, raw_path_failure = evidence_leaf(raw_path, "raw")
        if raw_path_failure:
            return raw_path_failure
        log_name, log_path_failure = evidence_leaf(agy_log_path, "agy-log")
        if log_path_failure:
            return log_path_failure
        sidecar_name, sidecar_path_failure = evidence_leaf(sidecar_path, "sidecar")
        if sidecar_path_failure:
            return sidecar_path_failure
        assert raw_name is not None and log_name is not None and sidecar_name is not None

        raw_bytes, raw_error = _read_regular_at(evidence_fd, raw_name, MAX_TRANSCRIPT_BYTES)
        if raw_error:
            return _failure("raw-" + raw_error)
        assert raw_bytes is not None
        log_bytes, log_error = _read_regular_at(evidence_fd, log_name, MAX_LOG_BYTES)
        if log_error:
            return _failure("agy-log-" + log_error)
        assert log_bytes is not None
        conversation_id, conversation_error = _parse_conversation_id(log_bytes)
        if conversation_error:
            return _failure(conversation_error)
        assert conversation_id is not None

        home_fd, home_error = _open_absolute_directory(home)
        if home_error:
            return _failure("home-" + home_error)
        assert home_fd is not None
        transcript_components = [
            ".gemini",
            "antigravity-cli",
            "brain",
            conversation_id,
            ".system_generated",
            "logs",
        ]
        transcript_fd, transcript_open_error = _open_relative_directory(
            home_fd, transcript_components, create=False
        )
        if transcript_open_error:
            return _failure("transcript-" + transcript_open_error)
        assert transcript_fd is not None
        transcript_bytes, transcript_error = _read_regular_at(
            transcript_fd,
            "transcript_full.jsonl",
            MAX_TRANSCRIPT_BYTES,
            min_mtime_ns=int(started_ns),
        )
        if transcript_error:
            return _failure("transcript-" + transcript_error)
        assert transcript_bytes is not None
        responses, rows, responses_error = _load_planner_responses(transcript_bytes)
        if responses_error:
            return _failure(responses_error)
        assert responses is not None and rows is not None
        terminal_bytes, terminal_error = _validate_terminal(
            responses,
            rows,
            raw_bytes=raw_bytes,
            phase=phase,
            role=role,
            family=family,
            deliverable_id=deliverable_id,
        )
        if terminal_error:
            return _failure(terminal_error)
        assert terminal_bytes is not None

        sidecar_error = _create_new_regular_at(evidence_fd, sidecar_name, terminal_bytes)
        if sidecar_error:
            return _failure("sidecar-" + sidecar_error)

        return {
            "promoted": True,
            "protocol": PROTOCOL,
            "sidecar_sha256": sha256_prefixed(terminal_bytes),
            # This is deliberately derived from the exact no-follow bytes
            # consumed above, rather than from a later pathname re-read.  The
            # dispatcher carries it into the portable binding and refuses a
            # log whose binding-time bytes differ.
            "agy_log_sha256": sha256_prefixed(log_bytes),
            "transcript_sha256": sha256_prefixed(transcript_bytes),
            "conversation_sha256": sha256_prefixed(conversation_id.encode("ascii")),
            "planner_response_count": len(responses),
            "raw_reconstruction_sha256": sha256_prefixed(raw_bytes),
        }
    finally:
        if transcript_fd:
            transcript_fd.close()
        if home_fd:
            home_fd.close()
        if evidence_fd:
            evidence_fd.close()
        if artifact_root_fd:
            artifact_root_fd.close()


def _atomic_replace_regular_at(
    directory: _SafeDirectory,
    name: str,
    data: bytes,
) -> tuple[dict[str, Any] | None, str | None]:
    """Atomically replace one regular leaf without ever following its path.

    ``os.replace`` does not expose dir-fd arguments on macOS Python. POSIX
    ``rename`` in the same directory does, remains atomic, and replaces a
    destination symlink entry rather than following it.
    """
    if not _has_safe_dirfd_primitives(materialize=True):
        return None, "safe-open-unsupported"
    if not _safe_leaf_name(name):
        return None, "unsafe-name"
    chain_error = directory.verify()
    if chain_error:
        return None, "parent-" + chain_error

    previous, previous_error = _read_regular_at(
        directory, name, MAX_MATERIALIZE_BYTES
    )
    if previous_error == "missing":
        previous = None
    elif previous_error:
        return None, "destination-" + previous_error
    pre_hash = sha256_prefixed(previous) if previous is not None else ""
    conflict = previous is not None and previous != data

    temp_name = ""
    for _ in range(8):
        candidate = f".{name}.{secrets.token_hex(16)}.tmp"
        create_error = _create_new_regular_at(directory, candidate, data)
        if create_error == "exists":
            continue
        if create_error:
            return None, "temp-" + create_error
        temp_name = candidate
        break
    if not temp_name:
        return None, "temp-collision"

    try:
        temp_stat = os.stat(temp_name, dir_fd=directory.fd, follow_symlinks=False)
    except OSError:
        return None, "temp-replaced"
    if stat.S_ISLNK(temp_stat.st_mode) or not stat.S_ISREG(temp_stat.st_mode):
        return None, "temp-replaced"
    temp_identity = _identity(temp_stat)
    temp_bytes, temp_error = _read_regular_at(directory, temp_name, MAX_MATERIALIZE_BYTES)
    if temp_error or temp_bytes != data:
        _cleanup_owned_leaf(directory, temp_name, temp_identity)
        if temp_error:
            return None, "temp-" + temp_error
        return None, "temp-content-mismatch"
    chain_error = directory.verify()
    if chain_error:
        _cleanup_owned_leaf(directory, temp_name, temp_identity)
        return None, "parent-" + chain_error
    try:
        os.rename(
            temp_name,
            name,
            src_dir_fd=directory.fd,
            dst_dir_fd=directory.fd,
        )
    except OSError:
        _cleanup_owned_leaf(directory, temp_name, temp_identity)
        return None, "rename-failed"
    try:
        os.fsync(directory.fd)
    except OSError:
        # Directory fsync is not uniformly supported on macOS. The file was
        # already fsynced before rename; durability is not a reason to weaken
        # the no-follow containment guarantee.
        pass
    installed, installed_error = _read_regular_at(directory, name, MAX_MATERIALIZE_BYTES)
    if installed_error or installed != data:
        if installed_error:
            return None, "installed-" + installed_error
        return None, "installed-content-mismatch"
    return {
        "artifact_write_conflict": conflict,
        "artifact_prewrite_sha256": pre_hash,
    }, None


def _normalize_gemini_fences(data: bytes) -> bytes:
    """Preserve the existing Gemini raw-stdout normalization behavior."""
    text = data.decode("utf-8", errors="replace")
    bt = chr(96)
    text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
    return text.encode("utf-8")


def materialize_artifact(
    *,
    artifact_root: Path,
    source_path: Path,
    artifact_path: Path,
    normalize_gemini_fences: bool,
) -> dict[str, Any]:
    """Safely materialize a captured source as the canonical artifact.

    Both source and destination must remain lexically below the supplied
    artifact root. Their actual directory walks are descriptor-relative and
    no-follow, so a symlink or ancestor swap cannot redirect either operation.
    """
    artifact_root_fd: _SafeDirectory | None = None
    source_fd: _SafeDirectory | None = None
    artifact_fd: _SafeDirectory | None = None
    try:
        artifact_root_fd, root_error = _open_absolute_directory(artifact_root)
        if root_error:
            return {"materialized": False, "error": "artifact-root-" + root_error}
        assert artifact_root_fd is not None
        source_components, source_error = _relative_components(artifact_root, source_path)
        artifact_components, artifact_error = _relative_components(artifact_root, artifact_path)
        if source_error or not source_components:
            return {
                "materialized": False,
                "error": "source-" + (source_error or "not-child"),
            }
        if artifact_error or not artifact_components:
            return {
                "materialized": False,
                "error": "artifact-" + (artifact_error or "not-child"),
            }
        source_fd, source_open_error = _open_relative_directory(
            artifact_root_fd, source_components[:-1], create=False
        )
        if source_open_error:
            return {"materialized": False, "error": "source-" + source_open_error}
        artifact_fd, artifact_open_error = _open_relative_directory(
            artifact_root_fd, artifact_components[:-1], create=True
        )
        if artifact_open_error:
            return {"materialized": False, "error": "artifact-" + artifact_open_error}
        assert source_fd is not None and artifact_fd is not None
        source_bytes, source_read_error = _read_regular_at(
            source_fd, source_components[-1], MAX_MATERIALIZE_BYTES
        )
        if source_read_error:
            return {"materialized": False, "error": "source-" + source_read_error}
        assert source_bytes is not None
        output_bytes = (
            _normalize_gemini_fences(source_bytes)
            if normalize_gemini_fences
            else source_bytes
        )
        result, replace_error = _atomic_replace_regular_at(
            artifact_fd, artifact_components[-1], output_bytes
        )
        if replace_error:
            return {"materialized": False, "error": "artifact-" + replace_error}
        assert result is not None
        return {"materialized": True, "error": "", **result}
    finally:
        if artifact_fd:
            artifact_fd.close()
        if source_fd:
            source_fd.close()
        if artifact_root_fd:
            artifact_root_fd.close()


def write_binding(
    *,
    artifact_root: Path,
    evidence_dir: Path,
    agy_log_path: Path,
    binding_path: Path,
    payload_json: str,
) -> dict[str, Any]:
    """Atomically create one compact portable transcript-final binding.

    The dispatcher owns the semantic payload, but this helper owns its only
    filesystem write.  The write is therefore anchored below the already
    verified artifact root and uses the same descriptor-relative no-follow
    primitive as raw-sidecar creation and artifact materialization.
    """
    try:
        payload = json.loads(payload_json)
    except (TypeError, json.JSONDecodeError):
        return {"bound": False, "error": "binding-json-invalid"}
    if not isinstance(payload, dict):
        return {"bound": False, "error": "binding-not-object"}

    required_keys = {
        "schema_version",
        "protocol",
        "capture_source",
        "capture_id",
        "dispatch_id",
        "intent_path",
        "intent_sha256",
        "intent_phase",
        "receipt_phase",
        "family",
        "role",
        "deliverable_id",
        "prompt_path",
        "prompt_sha256",
        "agy_log_path",
        "agy_log_sha256",
        "capture_log_sha256",
        "conversation_sha256",
        "raw_output_path",
        "raw_output_sha256",
        "terminal_sidecar_path",
        "terminal_sidecar_sha256",
        "terminal_protocol",
        "transcript_full_sha256",
        "planner_response_count",
        "raw_reconstruction_sha256",
    }
    if set(payload) != required_keys:
        return {"bound": False, "error": "binding-schema-invalid"}
    if (
        type(payload.get("schema_version")) is not int
        or payload.get("schema_version") != 1
        or payload.get("protocol") != BINDING_PROTOCOL
        or payload.get("capture_source") != BINDING_SOURCE
        or payload.get("terminal_protocol") != PROTOCOL
    ):
        return {"bound": False, "error": "binding-protocol-invalid"}
    if not isinstance(payload.get("planner_response_count"), int) or payload["planner_response_count"] < 1:
        return {"bound": False, "error": "binding-planner-count-invalid"}
    receipt_phase = payload.get("receipt_phase")
    if receipt_phase is not None and (
        not isinstance(receipt_phase, str) or receipt_phase != payload.get("intent_phase")
    ):
        return {"bound": False, "error": "binding-receipt-phase-invalid"}
    required_strings = (
        "capture_id",
        "dispatch_id",
        "intent_path",
        "intent_phase",
        "family",
        "role",
        "deliverable_id",
        "prompt_path",
        "agy_log_path",
        "raw_output_path",
        "terminal_sidecar_path",
    )
    if any(not isinstance(payload.get(key), str) or not payload[key] for key in required_strings):
        return {"bound": False, "error": "binding-required-field-missing"}
    hash_fields = (
        "intent_sha256",
        "prompt_sha256",
        "agy_log_sha256",
        "capture_log_sha256",
        "conversation_sha256",
        "raw_output_sha256",
        "terminal_sidecar_sha256",
        "transcript_full_sha256",
        "raw_reconstruction_sha256",
    )
    hash_re = re.compile(r"^sha256:[a-f0-9]{64}$")
    if any(not isinstance(payload.get(key), str) or not hash_re.fullmatch(payload[key]) for key in hash_fields):
        return {"bound": False, "error": "binding-hash-invalid"}

    artifact_root_fd: _SafeDirectory | None = None
    evidence_fd: _SafeDirectory | None = None
    try:
        artifact_root_fd, root_error = _open_absolute_directory(artifact_root)
        if root_error:
            return {"bound": False, "error": "artifact-root-" + root_error}
        assert artifact_root_fd is not None
        evidence_components, evidence_error = _relative_components(artifact_root, evidence_dir)
        if evidence_error or not evidence_components:
            return {"bound": False, "error": "evidence-dir-" + (evidence_error or "not-child")}
        evidence_fd, evidence_open_error = _open_relative_directory(
            artifact_root_fd, evidence_components, create=False
        )
        if evidence_open_error:
            return {"bound": False, "error": "evidence-dir-" + evidence_open_error}
        assert evidence_fd is not None
        binding_components, binding_error = _relative_components(evidence_dir, binding_path)
        if binding_error or not binding_components or len(binding_components) != 1:
            return {"bound": False, "error": "binding-path-" + (binding_error or "not-child")}

        # Re-open the exact wrapper-owned log by descriptor-relative,
        # no-follow path immediately before creating the binding.  The
        # dispatcher already compares this value to the capture-time hash;
        # retaining the check here closes the final capture→binding race and
        # prevents a binding from being written for a replaced log.
        log_components, log_error = _relative_components(evidence_dir, agy_log_path)
        if log_error or not log_components or len(log_components) != 1:
            return {"bound": False, "error": "binding-agy-log-path-" + (log_error or "not-child")}
        log_bytes, log_read_error = _read_regular_at(
            evidence_fd, log_components[0], MAX_LOG_BYTES
        )
        if log_read_error:
            return {"bound": False, "error": "binding-agy-log-" + log_read_error}
        assert log_bytes is not None
        binding_log_sha256 = sha256_prefixed(log_bytes)
        if (
            payload.get("agy_log_sha256") != binding_log_sha256
            or payload.get("capture_log_sha256") != binding_log_sha256
        ):
            return {"bound": False, "error": "binding-agy-log-hash-changed"}

        data = (
            json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
            + "\n"
        ).encode("utf-8")
        create_error = _create_new_regular_at(evidence_fd, binding_components[0], data)
        if create_error:
            return {"bound": False, "error": "binding-" + create_error}
        return {
            "bound": True,
            "protocol": BINDING_PROTOCOL,
            "binding_sha256": sha256_prefixed(data),
        }
    finally:
        if evidence_fd:
            evidence_fd.close()
        if artifact_root_fd:
            artifact_root_fd.close()


def verify_sidecar_evidence(
    *,
    raw_bytes: bytes,
    sidecar_bytes: bytes,
    phase: str,
    role: str,
    family: str,
    deliverable_id: str,
) -> list[str]:
    """Independently verify repo-owned raw/sidecar evidence without a host read."""
    problems: list[str] = []
    if not sidecar_bytes:
        return ["sidecar is empty"]
    if raw_bytes == sidecar_bytes or raw_bytes == sidecar_bytes + b"\n":
        problems.append("raw stdout lacks the required multiplexed prefix")
    elif raw_bytes.endswith(sidecar_bytes):
        pass
    elif raw_bytes.endswith(sidecar_bytes + b"\n"):
        pass
    else:
        problems.append("raw stdout does not end with the captured terminal message")

    try:
        sidecar_text = sidecar_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return problems + ["sidecar is not UTF-8"]
    shape = classify_verdict_shape(sidecar_text, require_h1=True)
    if shape.get("shape") != "verdict_shaped":
        problems.append("sidecar is not F35 verdict-shaped")
        return problems
    fm = shape.get("frontmatter") or {}
    for key, expected in {
        "phase": phase,
        "role": role,
        "family": family,
        "deliverable_id": deliverable_id,
        "status": "completed",
    }.items():
        if str(fm.get(key) or "") != str(expected or ""):
            problems.append(f"sidecar frontmatter {key!r} does not match dispatch intent")
    return problems


def _capture_main(args: argparse.Namespace) -> int:
    try:
        result = capture_terminal_sidecar(
            artifact_root=Path(args.artifact_root),
            evidence_dir=Path(args.evidence_dir),
            raw_path=Path(args.raw),
            agy_log_path=Path(args.agy_log),
            sidecar_path=Path(args.sidecar),
            home=Path(args.home),
            started_ns=int(args.started_ns),
            phase=args.phase,
            role=args.role,
            family=args.family,
            deliverable_id=args.deliverable_id,
        )
    except Exception:  # noqa: BLE001 - wrapper must fail closed, not crash.
        result = _failure("capture-exception")
    print(json.dumps(result, sort_keys=True))
    return 0


def _materialize_main(args: argparse.Namespace) -> int:
    try:
        result = materialize_artifact(
            artifact_root=Path(args.artifact_root),
            source_path=Path(args.source),
            artifact_path=Path(args.artifact),
            normalize_gemini_fences=bool(args.normalize_gemini_fences),
        )
    except Exception:  # noqa: BLE001 - wrapper must fail closed, not crash.
        result = {"materialized": False, "error": "materialize-exception"}
    print(json.dumps(result, sort_keys=True))
    return 0


def _binding_main(args: argparse.Namespace) -> int:
    try:
        result = write_binding(
            artifact_root=Path(args.artifact_root),
            evidence_dir=Path(args.evidence_dir),
            agy_log_path=Path(args.agy_log),
            binding_path=Path(args.binding),
            payload_json=args.payload_json,
        )
    except Exception:  # noqa: BLE001 - wrapper must fail closed, not crash.
        result = {"bound": False, "error": "binding-exception"}
    print(json.dumps(result, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("capture")
    capture.add_argument("--artifact-root", required=True)
    capture.add_argument("--evidence-dir", required=True)
    capture.add_argument("--raw", required=True)
    capture.add_argument("--agy-log", required=True)
    capture.add_argument("--sidecar", required=True)
    capture.add_argument("--home", required=True)
    capture.add_argument("--started-ns", required=True)
    capture.add_argument("--phase", required=True)
    capture.add_argument("--role", required=True)
    capture.add_argument("--family", required=True)
    capture.add_argument("--deliverable-id", required=True)
    materialize = sub.add_parser("materialize")
    materialize.add_argument("--artifact-root", required=True)
    materialize.add_argument("--source", required=True)
    materialize.add_argument("--artifact", required=True)
    materialize.add_argument("--normalize-gemini-fences", action="store_true")
    binding = sub.add_parser("binding")
    binding.add_argument("--artifact-root", required=True)
    binding.add_argument("--evidence-dir", required=True)
    binding.add_argument("--agy-log", required=True)
    binding.add_argument("--binding", required=True)
    binding.add_argument("--payload-json", required=True)
    args = parser.parse_args(argv)
    if args.command == "capture":
        return _capture_main(args)
    if args.command == "materialize":
        return _materialize_main(args)
    if args.command == "binding":
        return _binding_main(args)
    return 64


if __name__ == "__main__":
    raise SystemExit(main())
