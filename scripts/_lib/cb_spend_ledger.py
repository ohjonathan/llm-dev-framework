#!/usr/bin/env python3
"""cb_spend_ledger.py — the CANONICAL #228 circuit-breaker spend ledger.

ROUND-3 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26). This module
is the single source of truth for THREE things the round-2 head got wrong, and it
exists as a module rather than three inline heredocs in
scripts/dispatch-family-review.sh precisely so the gate that EVALUATES the budget,
the claim that CONSUMES it, and the finalizer that STAMPS the outcome cannot
drift into deriving different paths or taking different locks.

  P1-1  CANONICAL IDENTITY (`canonical_ledger_path`)
  P1-2  ONE TRANSACTION    (`LedgerLock` + `load_verified` + `append_claim`)
  P1-3  SAFE FINALIZATION  (`finalize_outcome`)


P1-1 — WHY THE ROUND-2 ANCHOR WAS NOT CANONICAL
-----------------------------------------------
Round 2 derived the ledger from the CALLER-SELECTED intent directory:

    <dirname(--intent-file)>/<deliverable_id>-cb-spend-ledger.yaml

The round-2 commit message defended this as "derived, never argued", on the
grounds that relocating the ledger would require relocating the whole dispatch
bundle. That defence is wrong, and the maintainer's round-3 instruction names the
counterexample exactly: `cp` the IDENTICAL, still-valid intent into another
in-repository directory and dispatch through the copy. Nothing is edited, nothing
is forged, the intent still passes every identity check (B1/B2 compare the
manifest id against `intent.deliverable_id`, neither of which mentions a path) —
and `os.path.dirname` now yields a different directory, so a SECOND ledger is
created, `durable_attempts` reads 0, and the budget is reset. Relocating the
bundle was never a barrier; it was one shell command, and it left the original
bundle intact so the tree looked untouched.

THE FIX: the ledger location is a function of exactly two things, NEITHER of
which any caller-supplied evidence path can influence:

    <repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml

  * `repo_root` is the ADOPTER ROOT the wrapper already resolved before this
    point (`--adopter-root`, else the `.llm-dev/config.yaml` / `.git` /
    `manifests/` walk-up in `find_adopter_root`, mirrored by
    `adopter_root.resolve_adopter_root`). It is a property of the REPOSITORY, not
    of any argument that names evidence: `--intent-file`, `--result-file` and
    `--append-receipt` are not consulted here and are not reachable from here.
  * `<deliverable_id>` is the id B1/B2 already proved the governing manifest and
    the dispatch intent agree on.

`.llm-dev/` is the repository's existing repo-controlled state root — it is the
PRIMARY adopter marker directory (`.llm-dev/config.yaml`) and already holds
durable wrapper-owned state under exactly this convention
(`.llm-dev/capability-runs/` for model-capability raw runs,
`.llm-dev/goal-cards/` for emitted goal cards). Adding
`.llm-dev/circuit-breaker/` reuses that root instead of inventing a new one, and
it respects the adopter-root boundary: the ledger is a SIBLING of the framework
checkout (`<adopter>/.llm-dev/framework/`), never inside it, so
`adopter_root.assert_path_contained` accepts it in self-test mode AND in adopter
mode without `allow_framework_owned`. Deliberately NOT `.gitignore`d: unlike the
capability-run scratch directories, the spend ledger is durable review evidence
and must remain committable.

WHY NOT A MANIFEST-DECLARED LOCATION. The instruction allows the manifest to
declare the canonical location provided the declaration is "required,
schema-validated, and immutable for the deliverable", and otherwise says to
derive it from `repo_root` + `deliverable_id`. `manifest/deliverable-manifest.
schema.yaml` declares NO such field — it has no `circuit_breaker` property at all
— so there is nothing to make required or schema-validate, and the fallback is
what applies. That is also the safer branch on its own merits: adding a
manifest-writable path field would re-introduce a caller-editable input to the
very identity this correction exists to make caller-independent, and it would
have to carry its own immutability mechanism. Derivation needs none: there is
nothing to keep immutable because there is nothing to change.

THE FIVE REQUIRED PROPERTIES, and where each is enforced:

  1. Derived from a single repository-controlled root plus the bound deliverable
     id — `canonical_ledger_path()`, which takes `repo_root` and
     `deliverable_id` and NOTHING else. There is no parameter through which an
     evidence path could reach it.
  2. Cannot be changed by renaming, copying or relocating a dispatch intent —
     the intent path is not an input. The relocated-intent counterexample now
     resolves to the SAME ledger and is refused on the round floor / attempt
     budget (fixture case 19).
  3. Containment-checked and symlink-safe — `_assert_repo_contained()` rejects a
     symlink at ANY existing component from `repo_root` down to the leaf (the F26
     rule, not merely a leaf check, so `<state root>/alias -> /tmp` cannot
     redirect the write), then re-checks realpath containment under
     `realpath(repo_root)`. The deliverable id is additionally validated as a
     single safe path token, so an id like `../../etc/passwd` is refused rather
     than traversed. All reads and writes use `O_NOFOLLOW`.
  4. Deliverable identity verified before the ledger is trusted —
     `load_verified()` REQUIRES `deliverable_id` to be present and to equal the
     bound id (round 2 only checked it `if sl_did`, so an id-LESS ledger was
     trusted), REQUIRES the ledger's self-recorded `canonical_path` to equal the
     path it was just read from, and requires every attempt row that declares a
     deliverable to declare THIS one.
  5. See "WHY NOT A MANIFEST-DECLARED LOCATION" above.


P1-2 — WHY THE ROUND-2 GATE WAS NOT ATOMIC
------------------------------------------
Round 2 ran: read ledger -> compute durable history -> run the budget gate ->
[~2300 lines of unrelated wrapper work] -> acquire lock -> append claim. Two
callers could therefore both pass the gate before either took the lock, and both
would then spend: the lock protected the WRITE but not the DECISION, so with
`attempt_budget: 1` two concurrent same-seat dispatches both reached the
provider. `LedgerLock` plus the caller-side ordering documented in
scripts/dispatch-family-review.sh makes the decision and the claim one
transaction: the lock is taken BEFORE any authoritative history is read and is
still held when the claim is durably written, so a second caller cannot observe
the pre-claim state.

The lock is a `O_CREAT|O_EXCL|O_NOFOLLOW` file holding the OWNER'S PID, which
must be the long-lived wrapper process rather than a short-lived python child —
otherwise the stale-owner reaper would free the lock the moment the child
exited, which is the same defect in a smaller window. `acquire()` reaps a lock
whose owner is provably gone (`os.kill(pid, 0)` -> ProcessLookupError) so a
killed wrapper cannot wedge the deliverable, and fails CLOSED on timeout: an
attempt that cannot be accounted for must not be spent.


P1-3 — WHY THE ROUND-2 FINALIZER LOST WRITES
--------------------------------------------
Round 2's finalizer read the document, mutated it in memory, and replaced the
file with NO lock. Two concurrent finalizers each read the same base document and
each wrote it back, so the second replace silently discarded the first's outcome
stamp — losing the completed-round evidence the round floor depends on.
`finalize_outcome()` takes the same canonical lock, RE-READS the latest document
under it, updates ONLY the row whose capture_id matches, and atomically replaces
the file. Concurrent finalizers therefore serialize and both stamps survive
(fixture case 21).

EH-8: library functions raise `LedgerError`; only the `__main__` CLI exits.
"""

from __future__ import annotations

import errno
import os
import re
import sys
import time
from pathlib import Path

import yaml

# The repo-controlled state root, relative to the adopter root. `.llm-dev/` is
# the PRIMARY adopter marker directory and the established home for durable
# wrapper-owned state (capability-runs/, goal-cards/); `circuit-breaker/` is this
# correction's addition. Not caller-overridable by construction: nothing in this
# module accepts a substitute.
STATE_ROOT_PARTS = (".llm-dev", "circuit-breaker")

LEDGER_KIND = "cb-spend-pre-spend-attempt-claims"
SCHEMA_VERSION = 2

# A deliverable id must be ONE safe path token. `<state root>/<id>.yaml` would
# otherwise be a traversal primitive: an intent declaring
# `deliverable_id: ../../../etc/passwd` passes B1/B2 as long as the manifest
# agrees, and only this check stops it becoming a write target.
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

_LEDGER_HEADER = (
    "# CANONICAL #228 SPEND LEDGER (V2-I228 / #228, round-3 post-board P1).\n"
    "# APPEND-ONLY pre-spend attempt claims, one row per provider attempt for this\n"
    "# deliverable, written by scripts/dispatch-family-review.sh under the canonical\n"
    "# ledger lock BEFORE the provider is invoked and BEFORE the local capability\n"
    "# probe. The location is derived from the ADOPTER ROOT plus the bound\n"
    "# deliverable id (.llm-dev/circuit-breaker/<deliverable_id>.yaml) and is NOT a\n"
    "# function of --intent-file, --result-file or --append-receipt, so the review\n"
    "# budget cannot be reset by naming a fresh output file, nor by copying or\n"
    "# relocating a dispatch intent. A row with no matching outcome is a FAILED /\n"
    "# ABORTED / NO-VERDICT attempt and still consumes the attempt budget.\n"
    "# Do not edit, move or prune by hand.\n"
)


class LedgerError(Exception):
    """Raised (EH-8) when the canonical ledger cannot be located or trusted.

    Carries a stable `token` so the bash caller can assert on a diagnostic
    rather than on prose.
    """

    def __init__(self, token: str, message: str, *remedy: str):
        self.token = token
        self.remedy = list(remedy)
        super().__init__(message)

    def render(self) -> str:
        lines = [f"CB-LEDGER={self.token} — {self}"]
        lines.extend(f"    {r}" for r in self.remedy)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# P1-1: canonical location
# ---------------------------------------------------------------------------

def validate_deliverable_id(deliverable_id: str) -> str:
    """Return the id if it is one safe path token; else raise (property 3)."""
    did = (deliverable_id or "").strip()
    if not did:
        raise LedgerError(
            "deliverable-id-absent",
            "the canonical spend ledger cannot be located without a bound "
            "deliverable id",
        )
    if did in {".", ".."} or not _ID_RE.match(did) or ".." in did:
        raise LedgerError(
            "deliverable-id-unsafe",
            f"deliverable_id {did!r} is not a single safe path token "
            f"(want ^[A-Za-z0-9][A-Za-z0-9._-]*$ with no '..')",
            "The canonical ledger path embeds the deliverable id, so an id "
            "carrying path separators or traversal would be a write primitive "
            "outside the state root. Fail closed.",
        )
    return did


def state_root(repo_root) -> Path:
    """`<repo_root>/.llm-dev/circuit-breaker` — lexical, unchecked."""
    return Path(repo_root).joinpath(*STATE_ROOT_PARTS)


def _assert_repo_contained(candidate: Path, repo_root: Path, label: str) -> Path:
    """Symlink-safe containment of `candidate` under `repo_root` (property 3).

    Two checks, both required:

      * F26 COMPONENT SYMLINK REJECTION. Every EXISTING component from
        `repo_root` down to the leaf must not be a symlink. A leaf-only check
        misses `<state root>/alias -> /tmp/evil` where the leaf itself is a
        regular file reached through a symlinked parent — and a realpath-only
        check would ACCEPT `.llm-dev -> /tmp/elsewhere` as long as the target
        happened to sit under the repo. Nonexistent components are fine: the
        first claim creates them.
      * REALPATH CONTAINMENT. `candidate.resolve()` must be `repo_root` or a
        descendant, after `repo_root` itself is resolved, so a `..` segment or a
        symlink above the repo cannot escape.
    """
    repo_resolved = Path(repo_root).expanduser().resolve(strict=False)
    if not candidate.is_absolute():
        candidate = repo_resolved / candidate
    try:
        rel_parts = candidate.relative_to(Path(repo_root).expanduser()).parts
    except ValueError:
        rel_parts = None
    if rel_parts is None:
        try:
            rel_parts = candidate.relative_to(repo_resolved).parts
        except ValueError:
            raise LedgerError(
                "ledger-path-outside-repo",
                f"the canonical spend-ledger {label} {candidate} is not lexically "
                f"under the adopter root {repo_root}",
            )
    cur = repo_resolved
    if os.path.islink(str(cur)):
        raise LedgerError(
            "ledger-path-symlink",
            f"the adopter root {cur} is itself a symlink; the canonical spend "
            f"ledger refuses to resolve through it",
        )
    for part in rel_parts:
        cur = cur / part
        if os.path.islink(str(cur)):
            raise LedgerError(
                "ledger-path-symlink",
                f"the canonical spend-ledger {label} traverses a symlink at "
                f"{cur}",
                "A symlink anywhere on the canonical path could redirect the "
                "durable spend record outside the repository, which is the "
                "budget-reset defect in a different shape. Fail closed; remove "
                "the symlink rather than exempting it.",
            )
    resolved = candidate.resolve(strict=False)
    try:
        resolved.relative_to(repo_resolved)
    except ValueError:
        raise LedgerError(
            "ledger-path-outside-repo",
            f"the canonical spend-ledger {label} {candidate} resolves to "
            f"{resolved}, outside the adopter root {repo_resolved}",
        )
    return candidate


def canonical_ledger_path(repo_root, deliverable_id, *, create_root: bool = False) -> Path:
    """THE canonical ledger path for one deliverable (properties 1-3).

    `<repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`.

    Deliberately takes NO other parameter: there is no argument through which an
    `--intent-file`, `--result-file` or `--append-receipt` value could reach the
    result, which is what makes the location immune to renaming, copying or
    relocating a dispatch intent (property 2).

    `create_root=True` creates the state root (parents included) before the
    symlink/containment assertions are re-run, so the writer and the reader
    validate the same materialized tree.
    """
    did = validate_deliverable_id(deliverable_id)
    root = Path(repo_root).expanduser()
    if not root.is_absolute():
        raise LedgerError(
            "adopter-root-not-absolute",
            f"the adopter root must be absolute to anchor the canonical ledger; "
            f"got {root}",
        )
    if not root.is_dir():
        raise LedgerError(
            "adopter-root-missing",
            f"the adopter root {root} is not a directory, so no repository-"
            f"controlled state root can be derived from it",
        )
    sroot = state_root(root)
    _assert_repo_contained(sroot, root, "state root")
    if create_root:
        try:
            os.makedirs(str(sroot), exist_ok=True)
        except OSError as exc:
            raise LedgerError(
                "ledger-root-uncreatable",
                f"could not create the canonical spend-ledger state root "
                f"{sroot}: {exc}",
            )
        # Re-assert AFTER creation: makedirs would happily have followed a
        # pre-existing symlinked parent.
        _assert_repo_contained(sroot, root, "state root")
    path = sroot / f"{did}.yaml"
    _assert_repo_contained(path, root, "ledger")
    return path


def canonical_rel(repo_root, path) -> str:
    """The ledger path relative to the adopter root, POSIX-style.

    Recorded inside the document as its own identity so a ledger that was moved
    (or a document copied from another deliverable's location) is detected on
    read instead of silently believed.
    """
    repo_resolved = Path(repo_root).expanduser().resolve(strict=False)
    p = Path(path)
    try:
        return p.relative_to(repo_resolved).as_posix()
    except ValueError:
        return p.relative_to(Path(repo_root).expanduser()).as_posix()


# ---------------------------------------------------------------------------
# P1-2: the transaction lock
# ---------------------------------------------------------------------------

def lock_path_for(ledger_path) -> Path:
    return Path(str(ledger_path) + ".lock")


def _owner_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True          # exists, not ours — treat as alive (fail closed)
    except OSError:
        return True
    return True


def acquire(lock_path, owner_pid: int, timeout_s: float = 20.0,
            poll_s: float = 0.05) -> None:
    """Take the canonical ledger lock, or raise (fail closed).

    `owner_pid` MUST be the long-lived process that will hold the lock across the
    whole transaction — the bash wrapper's `$$`, never a python child's pid, or
    the stale reaper below would free the lock as soon as the child exited.
    """
    lock_path = Path(lock_path)
    try:
        os.makedirs(str(lock_path.parent), exist_ok=True)
    except OSError as exc:
        raise LedgerError("ledger-lock-unavailable",
                          f"could not create {lock_path.parent}: {exc}")
    deadline = time.monotonic() + max(timeout_s, 0.0)
    while True:
        try:
            fd = os.open(str(lock_path),
                         os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o644)
        except FileExistsError:
            pass
        except OSError as exc:
            if exc.errno in (errno.ELOOP, errno.EMLINK):
                raise LedgerError(
                    "ledger-lock-symlink",
                    f"the canonical ledger lock {lock_path} is a symlink; "
                    f"refusing to follow it")
            raise LedgerError("ledger-lock-unavailable",
                              f"could not create {lock_path}: {exc}")
        else:
            with os.fdopen(fd, "w") as f:
                f.write(f"{int(owner_pid)}\n")
                f.flush()
                os.fsync(f.fileno())
            return
        # Held. Reap it only if the recorded owner is provably gone, so a killed
        # wrapper cannot wedge the deliverable while a live one is never robbed.
        owner_txt = ""
        try:
            with open(str(lock_path)) as f:
                owner_txt = f.read().strip()
        except OSError:
            owner_txt = ""
        stale = False
        if owner_txt:
            try:
                stale = not _owner_alive(int(owner_txt.split()[0]))
            except (TypeError, ValueError):
                stale = False
        else:
            stale = True     # empty/unreadable owner: cannot be attributed
        if stale:
            try:
                os.unlink(str(lock_path))
            except OSError:
                pass
            continue
        if time.monotonic() >= deadline:
            raise LedgerError(
                "ledger-lock-timeout",
                f"could not acquire the canonical #228 ledger lock {lock_path} "
                f"within {timeout_s:g}s (held by pid {owner_txt or 'unknown'})",
                "The budget decision and the pre-spend claim are ONE "
                "transaction, so a dispatch that cannot take the lock cannot "
                "know its own budget. Fail closed rather than spend "
                "unaccounted.")
        time.sleep(poll_s)


def release(lock_path) -> None:
    """Release the lock. Idempotent; never raises."""
    try:
        os.unlink(str(lock_path))
    except OSError:
        pass


class LedgerLock:
    """Context manager for the canonical lock (used by `finalize_outcome`).

    The wrapper's PRE-SPEND transaction does NOT use this, because the lock has
    to outlive the python process that takes it: bash acquires it, runs
    scripts/verify-circuit-breaker.sh while holding it, then writes the claim and
    releases. That is why `acquire`/`release` are also exposed as a CLI.
    """

    def __init__(self, ledger_path, owner_pid: int, timeout_s: float = 20.0):
        self.path = lock_path_for(ledger_path)
        self.owner_pid = owner_pid
        self.timeout_s = timeout_s

    def __enter__(self):
        acquire(self.path, self.owner_pid, self.timeout_s)
        return self

    def __exit__(self, *exc):
        release(self.path)
        return False


# ---------------------------------------------------------------------------
# read / verify / write
# ---------------------------------------------------------------------------

def _read_nofollow(path: Path) -> str:
    try:
        fd = os.open(str(path), os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        raise
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.EMLINK):
            raise LedgerError(
                "ledger-path-symlink",
                f"the canonical spend ledger {path} is a symlink; refusing to "
                f"read the deliverable's budget through it")
        raise LedgerError("ledger-unreadable",
                          f"could not read the canonical spend ledger {path}: {exc}")
    with os.fdopen(fd, "r") as f:
        return f.read()


def new_document(repo_root, path, deliverable_id: str) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "ledger_kind": LEDGER_KIND,
        "deliverable_id": deliverable_id,
        "canonical_path": canonical_rel(repo_root, path),
        "attempts": [],
    }


def load_verified(repo_root, path, deliverable_id: str) -> dict:
    """Read the ledger and VERIFY ITS IDENTITY BEFORE TRUSTING IT (property 4).

    Returns the parsed document, or a fresh skeleton if the file does not exist
    (first attempt for this deliverable). Raises `LedgerError` on any document
    the gate must not believe:

      * unparseable / not a mapping;
      * `deliverable_id` ABSENT — round 2 checked the id only `if sl_did`, so an
        id-less ledger was trusted wholesale. Absence is not agreement;
      * `deliverable_id` present but different;
      * `canonical_path` absent or not equal to the path it was just read from —
        a ledger copied or moved into this location is not this deliverable's
        durable history, and a ledger that fails to record its own location
        cannot be shown not to be one;
      * `attempts` not a list, or any row declaring another deliverable.
    """
    path = Path(path)
    try:
        raw = _read_nofollow(path)
    except FileNotFoundError:
        return new_document(repo_root, path, deliverable_id)
    try:
        doc = yaml.safe_load(raw) or {}
    except Exception as exc:
        raise LedgerError(
            "ledger-unparseable",
            f"the canonical spend ledger {path} is not parseable YAML: {exc}",
            "The gate cannot account for prior spend it cannot read; fail closed.")
    if not isinstance(doc, dict):
        raise LedgerError("ledger-unparseable",
                          f"the canonical spend ledger {path} is not a YAML mapping")
    did = doc.get("deliverable_id")
    did = did.strip() if isinstance(did, str) else ""
    if not did:
        raise LedgerError(
            "ledger-identity-absent",
            f"the canonical spend ledger {path} declares no deliverable_id",
            "An anonymous ledger cannot be shown to be THIS deliverable's "
            "durable spend record, so it may not be counted as one. Round 2 "
            "trusted it (the identity check was conditional on the field being "
            "present), which made absence read as agreement.")
    if did != deliverable_id:
        raise LedgerError(
            "ledger-identity-mismatch",
            f"the canonical spend ledger {path} declares "
            f"deliverable_id={did!r} but this dispatch is for {deliverable_id!r}")
    recorded = doc.get("canonical_path")
    recorded = recorded.strip() if isinstance(recorded, str) else ""
    expected = canonical_rel(repo_root, path)
    if not recorded:
        raise LedgerError(
            "ledger-location-unrecorded",
            f"the canonical spend ledger {path} does not record its own "
            f"canonical_path",
            f"Expected canonical_path: {expected}. A ledger that does not "
            f"record where it belongs cannot be distinguished from one copied "
            f"here from somewhere else.")
    if recorded != expected:
        raise LedgerError(
            "ledger-relocated",
            f"the canonical spend ledger at {path} records "
            f"canonical_path={recorded!r} but this location is {expected!r}",
            "The ledger's location is part of its identity: a document that "
            "belongs at another path is not this deliverable's durable history "
            "at this one. Fail closed rather than reset the budget.")
    rows = doc.get("attempts")
    if rows is None:
        doc["attempts"] = rows = []
    if not isinstance(rows, list):
        raise LedgerError("ledger-unparseable",
                          f"{path}: `attempts` is not a list")
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise LedgerError("ledger-unparseable",
                              f"{path}: attempts[{i}] is not a mapping")
        rdid = row.get("deliverable_id")
        rdid = rdid.strip() if isinstance(rdid, str) else ""
        if rdid and rdid != deliverable_id:
            raise LedgerError(
                "ledger-row-identity-mismatch",
                f"{path}: attempts[{i}] declares deliverable_id={rdid!r} but "
                f"this dispatch is for {deliverable_id!r}")
    return doc


def write_durable(repo_root, path, doc: dict) -> None:
    """Atomically and DURABLY replace the ledger.

    tmp is created `O_EXCL|O_NOFOLLOW`, fsynced, then `os.replace`d, and the
    containing directory is fsynced too so the rename itself survives a crash —
    "durably write the pre-spend claim" is a durability requirement, not just an
    atomicity one, because the whole point of a pre-spend claim is that it exists
    even if the wrapper dies mid-attempt.
    """
    path = Path(path)
    doc = dict(doc)
    doc.setdefault("schema_version", SCHEMA_VERSION)
    doc.setdefault("ledger_kind", LEDGER_KIND)
    doc["canonical_path"] = canonical_rel(repo_root, path)
    tmp = Path(str(path) + ".tmp")
    try:
        os.unlink(str(tmp))
    except FileNotFoundError:
        pass
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, "w") as f:
        f.write(_LEDGER_HEADER)
        yaml.safe_dump(doc, f, default_flow_style=False, sort_keys=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(str(tmp), str(path))
    try:
        dfd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass


def append_claim(doc: dict, row: dict) -> bool:
    """APPEND-ONLY pre-spend claim. Returns True if a row was added.

    Idempotent on capture_id: a retried write of the SAME capture is a no-op
    rather than a second attempt, so a replayed claim cannot inflate the count
    either. Prior rows are never rewritten or dropped.
    """
    rows = doc.setdefault("attempts", [])
    cid = row.get("capture_id")
    for existing in rows:
        if isinstance(existing, dict) and existing.get("capture_id") == cid:
            return False
    rows.append(row)
    return True


def finalize_outcome(repo_root, deliverable_id: str, capture_id: str,
                     outcome: str, artifact_status: str, exit_code,
                     stamped_at: str, owner_pid: int,
                     timeout_s: float = 20.0) -> str:
    """Stamp one claim's outcome UNDER THE CANONICAL LOCK (P1-3).

    Acquires the lock, RE-READS the latest document while holding it, updates
    ONLY the row whose `capture_id` matches, and atomically replaces the file.
    Round 2 did none of that: it read, mutated in memory and replaced with no
    lock, so two concurrent finalizers each wrote back their own view of the
    base document and the second silently discarded the first's stamp.

    Returns one of: `stamped`, `already-stamped`, `no-such-claim`, `no-ledger`.
    """
    path = canonical_ledger_path(repo_root, deliverable_id)
    if not path.exists():
        return "no-ledger"
    with LedgerLock(path, owner_pid, timeout_s):
        doc = load_verified(repo_root, path, deliverable_id)
        target = None
        for row in doc.get("attempts") or []:
            if isinstance(row, dict) and row.get("capture_id") == capture_id:
                target = row
                break
        if target is None:
            return "no-such-claim"
        if target.get("outcome"):
            # Stamped ONCE: a replayed finalize can never relabel a failed
            # attempt as a completed round.
            return "already-stamped"
        target["outcome"] = outcome
        target["artifact_status"] = artifact_status
        try:
            target["exit_code"] = int(exit_code)
        except (TypeError, ValueError):
            target["exit_code"] = None
        target["outcome_stamped_at"] = stamped_at
        write_durable(repo_root, path, doc)
        return "stamped"


# ---------------------------------------------------------------------------
# bash-callable CLI
# ---------------------------------------------------------------------------
_USAGE = """cb_spend_ledger.py — canonical #228 spend ledger (V2-I228 / #228)

  path      <repo_root> <deliverable_id>
  lock      <repo_root> <deliverable_id> <owner_pid> [timeout_s]
  unlock    <repo_root> <deliverable_id>
  claim     <repo_root> <deliverable_id> <capture_id> <dispatch_id> <phase> \\
            <role> <family> <round> <claimed_at> <owner_pid>
  finalize  <repo_root> <deliverable_id> <capture_id> <outcome> \\
            <artifact_status> <exit_code> <stamped_at> <owner_pid>

Exit codes: 0 ok | 1 ledger refusal (CB-LEDGER=<token> on stdout) | 64 usage
"""


def _cli(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in {"-h", "--help"}:
        sys.stdout.write(_USAGE)
        return 0
    cmd, rest = args[0], args[1:]
    try:
        if cmd == "path" and len(rest) == 2:
            print(canonical_ledger_path(rest[0], rest[1]))
            return 0
        if cmd == "lock" and len(rest) in (3, 4):
            repo_root, did, pid = rest[0], rest[1], int(rest[2])
            timeout = float(rest[3]) if len(rest) == 4 else 20.0
            p = canonical_ledger_path(repo_root, did, create_root=True)
            acquire(lock_path_for(p), pid, timeout)
            print(p)
            return 0
        if cmd == "unlock" and len(rest) == 2:
            p = canonical_ledger_path(rest[0], rest[1])
            release(lock_path_for(p))
            return 0
        if cmd == "claim" and len(rest) == 10:
            (repo_root, did, capture_id, dispatch_id, phase, role, family,
             round_s, claimed_at, pid) = rest
            p = canonical_ledger_path(repo_root, did, create_root=True)
            # The caller ALREADY holds the lock (bash took it before the budget
            # was evaluated); re-taking it here would deadlock against itself.
            doc = load_verified(repo_root, p, did)
            try:
                rnd = int(round_s or "1")
            except (TypeError, ValueError):
                rnd = 1
            added = append_claim(doc, {
                "capture_id": capture_id,
                "deliverable_id": did,
                "dispatch_id": dispatch_id,
                "phase": phase,
                "role": role,
                "family": family,
                "round": rnd,
                "claimed_at": claimed_at,
                "claimed_by_pid": int(pid),
                "claim_stage": "pre-spend",
            })
            write_durable(repo_root, p, doc)
            print("CB-LEDGER=claimed" if added else "CB-LEDGER=claim-idempotent")
            return 0
        if cmd == "finalize" and len(rest) == 8:
            (repo_root, did, capture_id, outcome, artifact_status, exit_code,
             stamped_at, pid) = rest
            state = finalize_outcome(repo_root, did, capture_id, outcome,
                                     artifact_status, exit_code, stamped_at,
                                     int(pid))
            print(f"CB-LEDGER=finalize-{state}")
            return 0
    except LedgerError as exc:
        print(exc.render())
        return 1
    except ValueError as exc:
        print(f"CB-LEDGER=usage — {exc}")
        return 64
    sys.stderr.write(_USAGE)
    return 64


if __name__ == "__main__":
    sys.exit(_cli())
