#!/usr/bin/env python3
"""run_state_version_lock.py — v2 (C3, #93) `.framework-version` per-slice check.

WHAT THIS IS (W0-L5 §3, closure #93)
------------------------------------
A READ-ONLY per-slice check against the repo-root `.framework-version` lock
FILE FORMAT frozen by W0-L5. It verifies the five per-slice check-contract items
(W0-L5 §3) WITHOUT ever writing or mutating `.framework-version`:

  1. Lock format understood — lock_format_version is a value this check knows
     (currently 1). Unknown -> fail closed.
  2. Bundle in range — framework_version is within this slice's supported
     min/max. Out of range -> fail closed.
  3. Schema ceiling honored — if the slice stamps a manifest/schema value it
     MUST be <= manifest_schema_max (when present). Above ceiling -> fail
     closed.
  4. Fingerprint integrity (optional, when present) — if contract_fingerprints
     carries a home the slice depends on, recompute the home's sha256 and
     compare; a mismatch -> fail closed.
  5. Absent-lock behavior — a slice MUST define its behavior when
     `.framework-version` is absent. This slice's default is a NON-BLOCKING
     informational note (NOT silent-skip), so adopters who never adopt the lock
     are not broken.

IMPORTANT (W0-L5 intro): this check does NOT create a live root
`.framework-version` file (that is a later release step). It only READS one if
present. The check outcome is recorded OPERATIONALLY (never as strict-P3
evidence): this module carries no evidence_trust_tier and feeds no strict-P3
verdict.

EH-8: raises in library code, never bare-exits; the caller decides disposition
(this returns a structured result rather than exiting). STDLIB ONLY plus the
YAML parser used framework-wide.
"""

import hashlib
import os
import re

try:
    import yaml
except ImportError as _e:  # pragma: no cover - yaml is a framework dep.
    raise RuntimeError(
        "run_state_version_lock requires PyYAML (framework dependency)") from _e

# The lock_format_version values this check knows (W0-L5 §2.1 / §3 item 1).
KNOWN_LOCK_FORMAT_VERSIONS = frozenset({1})

_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")

# Check-outcome status values (operational, never a trust tier).
STATUS_PASS = "pass"           # lock present + all checks passed
STATUS_FAIL = "fail"           # lock present but a check failed (fail-closed)
STATUS_ABSENT = "absent"       # no lock file — non-blocking informational note


class VersionLockError(Exception):
    """Raised (EH-8) when the lock file is present but unreadable / malformed at
    a level that is itself a fail-closed condition."""


class VersionLockResult:
    """Structured outcome of the per-slice check (operational, not evidence).

    Attributes
    ----------
    status : str
        STATUS_PASS / STATUS_FAIL / STATUS_ABSENT.
    blocking : bool
        True iff this outcome should block the slice (a FAIL). ABSENT is
        non-blocking by this slice's declared default (W0-L5 §3 item 5).
    problems : list[str]
        Fail-closed diagnostics (empty on PASS / ABSENT).
    notes : list[str]
        Informational notes (e.g. the absent-lock note).
    """

    __slots__ = ("status", "blocking", "problems", "notes")

    def __init__(self, status, blocking, problems=None, notes=None):
        self.status = status
        self.blocking = blocking
        self.problems = problems if problems is not None else []
        self.notes = notes if notes is not None else []

    @property
    def ok(self):
        """True iff the check did not fail closed (PASS or non-blocking
        ABSENT)."""
        return not self.blocking


def _cmp_semver(a, b):
    """Return -1/0/1 comparing two `X.Y.Z` semver strings numerically."""
    pa = tuple(int(x) for x in a.split("."))
    pb = tuple(int(x) for x in b.split("."))
    return (pa > pb) - (pa < pb)


def check_version_lock(lock_path, supported_min, supported_max,
                       stamped_schema=None, depends_on_fingerprints=None,
                       repo_root=None):
    """Run the W0-L5 §3 per-slice check against `lock_path` (read-only).

    Parameters
    ----------
    lock_path : str
        Path to the repo-root `.framework-version` (may be absent).
    supported_min, supported_max : str
        Semver range this slice was authored for (inclusive).
    stamped_schema : str | None
        The manifest/schema value this slice stamps, checked against
        manifest_schema_max when that field is present (§3 item 3).
    depends_on_fingerprints : dict | None
        Map of contract-home id -> absolute path of the frozen home file this
        slice depends on. When the lock carries a fingerprint for such a home,
        the file's sha256 is recomputed and compared (§3 item 4).
    repo_root : str | None
        Unused directly; reserved so a caller can pass context. Fingerprint
        paths are taken from depends_on_fingerprints values.

    Returns a VersionLockResult. NEVER writes `.framework-version`.
    """
    # §3 item 5 — absent-lock behavior: non-blocking informational note.
    if not lock_path or not os.path.exists(lock_path):
        return VersionLockResult(
            STATUS_ABSENT, blocking=False,
            notes=[
                f".framework-version absent at {lock_path!r}: version-lock "
                f"enforcement is a non-blocking informational note for this "
                f"slice (W0-L5 §3 item 5 default; NOT silent-skip). Adopters "
                f"who never adopt the lock are not broken."])

    try:
        raw = _read_text(lock_path)
        doc = yaml.safe_load(raw)
    except Exception as e:  # noqa: BLE001 — surface as EH-8 fail-closed.
        raise VersionLockError(
            f".framework-version at {lock_path} did not parse as YAML: {e}") \
            from e

    problems = []
    if not isinstance(doc, dict):
        return VersionLockResult(
            STATUS_FAIL, blocking=True,
            problems=[".framework-version top-level must be a YAML object "
                      "(W0-L5 §2)"])

    # §3 item 1 — lock format understood.
    lfv = doc.get("lock_format_version")
    if lfv not in KNOWN_LOCK_FORMAT_VERSIONS:
        problems.append(
            f"unknown lock_format_version {lfv!r}: this slice's check knows "
            f"{sorted(KNOWN_LOCK_FORMAT_VERSIONS)} (authored before this lock "
            f"shape) — fail closed (W0-L5 §3 item 1)")
        # An unknown format shape means we cannot trust the remaining fields.
        return VersionLockResult(STATUS_FAIL, blocking=True, problems=problems)

    # §3 item 2 — bundle in range.
    fw = doc.get("framework_version")
    if not isinstance(fw, str) or not _SEMVER_RE.match(fw):
        problems.append(
            f"framework_version {fw!r} is not a valid semver (W0-L5 §2.1)")
    else:
        if _cmp_semver(fw, supported_min) < 0 or _cmp_semver(fw, supported_max) > 0:
            problems.append(
                f"bundle out of range: this slice was authored for "
                f"[{supported_min}, {supported_max}] but the tree is locked to "
                f"{fw} — fail closed (W0-L5 §3 item 2)")

    # §3 item 3 — schema ceiling honored.
    ceiling = doc.get("manifest_schema_max")
    if stamped_schema is not None and ceiling is not None:
        if not isinstance(ceiling, str) or not _SEMVER_RE.match(ceiling):
            problems.append(
                f"manifest_schema_max {ceiling!r} is not a valid semver "
                f"(W0-L5 §2.1)")
        elif _cmp_semver(stamped_schema, ceiling) > 0:
            problems.append(
                f"schema ceiling breached: slice stamps {stamped_schema} but "
                f"manifest_schema_max is {ceiling} — fail closed (W0-L5 §3 "
                f"item 3)")

    # §3 item 4 — fingerprint integrity (optional, when present).
    fingerprints = doc.get("contract_fingerprints") or {}
    if depends_on_fingerprints:
        for home_id, home_path in depends_on_fingerprints.items():
            locked = fingerprints.get(home_id)
            if locked is None:
                continue  # lock does not pin this home — nothing to check.
            if not isinstance(locked, str) or not _SHA256_RE.match(locked):
                problems.append(
                    f"contract_fingerprints[{home_id!r}] = {locked!r} is not a "
                    f"valid 'sha256:<64hex>' value (W0-L5 §2.1)")
                continue
            if not os.path.exists(home_path):
                problems.append(
                    f"fingerprint integrity: home {home_id!r} declared at "
                    f"{home_path} does not exist to recompute — fail closed "
                    f"(W0-L5 §3 item 4)")
                continue
            actual = "sha256:" + _sha256_file(home_path)
            if actual != locked:
                problems.append(
                    f"fingerprint drift for home {home_id!r}: locked {locked} "
                    f"!= recomputed {actual} — a frozen home drifted; fail "
                    f"closed (W0-L5 §3 item 4)")

    if problems:
        return VersionLockResult(STATUS_FAIL, blocking=True, problems=problems)
    return VersionLockResult(
        STATUS_PASS, blocking=False,
        notes=[f".framework-version {fw} verified against slice range "
               f"[{supported_min}, {supported_max}] (W0-L5 §3)"])


def _read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
