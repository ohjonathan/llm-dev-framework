#!/usr/bin/env python3
"""cb_spend_ledger.py — the CANONICAL #228 circuit-breaker spend ledger.

ROUND-3 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26). This module
is the single source of truth for THREE things the round-2 head got wrong, and it
exists as a module rather than three inline heredocs in
scripts/dispatch-family-review.sh precisely so the gate that EVALUATES the budget,
the claim that CONSUMES it, and the finalizer that STAMPS the outcome cannot
drift into deriving different paths or taking different locks.

  P1-1  CANONICAL IDENTITY (`enforcement_ledger_path` / `mirror_ledger_path`)
  P1-2  ONE TRANSACTION    (`flock_fd` / `LedgerLock` + `load_verified`
                            + `claim_attempt`)
  P1-3  SAFE FINALIZATION  (`finalize_outcome`)

The ROUND-4 corrections below replaced the P1-2 lock primitive outright and split
the single P1-1 location into two separated surfaces; read the ROUND-4 section
before the round-3 sections, which are retained so the superseded reasoning stays
visible rather than being quietly rewritten.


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


ROUND-4 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26)
==================================================================

R4-P1-1 — THE ROUND-3 PID-FILE LOCK COULD ADMIT TWO OWNERS
----------------------------------------------------------
Round 3 replaced "no lock around the decision" with a lock that was itself
unsound, and ROUND 3'S OWN FIXTURES FALSIFIED IT: the maintainer forced the
stale-replacement interleaving and both contenders returned successfully from
`acquire()`, after which contender 1 unlinked contender 2's live lock. Cases
20/2 and 20/3 then entered `write_durable` concurrently and collided on `.tmp`,
and a focused run lost a finalization outcome. Three unsafe transitions, all
inherent to a pathname+PID token:

  (a) EMPTY-NEW-LOCK THEFT. `os.open(O_CREAT|O_EXCL)` created the lock and the
      PID was written AFTERWARDS. In that window the file exists and is EMPTY,
      and the round-3 reaper treated an empty owner as "cannot be attributed" ->
      stale -> `unlink`. So a contender deleted a lock that had just been
      legitimately acquired, and then created its own.
  (b) STALE-READ / LIVE-REPLACEMENT THEFT. The reaper read the owner PID, decided
      it was dead, and unlinked — but `read` and `unlink` are two syscalls on a
      PATHNAME, not on a lock instance. Between them the original owner could
      release and a THIRD caller could acquire, so the unlink destroyed a
      DIFFERENT, live lock.
  (c) RELEASE-BY-PATHNAME. `release()` unconditionally unlinked the pathname
      without proving it still owned that lock instance, so a late release from
      an old owner deleted its successor's lock.

THE FIX IS NOT A BETTER HEURISTIC — IT IS A DIFFERENT PRIMITIVE. The lock is now
a KERNEL-BACKED `fcntl.flock(LOCK_EX)` on an open file descriptor, and:

  * OWNERSHIP CANNOT BE STOLEN because there is no pathname operation in the
    protocol at all. Nothing ever unlinks the lock file — not acquisition, not
    "stale recovery" (which no longer exists), not release. (a), (b) and (c) are
    not mitigated, they are UNREACHABLE: there is no code path that removes the
    lock pathname, so no contender can remove another's.
  * STALENESS NEEDS NO PID HEURISTIC. A flock is owned by an OPEN FILE
    DESCRIPTION and the kernel releases it when the last descriptor referring to
    that description is closed — which happens on exit, on crash, and on
    SIGKILL. A dead owner therefore cannot wedge the deliverable and a LIVE owner
    can never be reaped. The PID written into the lock file is now diagnostics
    only: nothing reads it to make a decision.
  * FILE IDENTITY IS VERIFIED, not assumed. After the lock is taken,
    `fstat(fd).st_dev/st_ino` is compared against `lstat(lock_path)`, so a
    descriptor that does not refer to the file currently at the canonical
    pathname is refused rather than trusted (this is what catches any
    out-of-band replacement of the lock file, and it is also why release never
    needs to unlink: it never has to prove anything about a pathname).

HOW A LOCK OUTLIVES A PYTHON PROCESS. The transaction spans bash: the wrapper
must hold the lock across read -> decision -> durable claim while it runs
scripts/verify-circuit-breaker.sh in between. A flock dies with the last
descriptor, so the descriptor is held by the LONG-LIVED SUPERVISOR — the bash
wrapper itself — via `exec 9>>"$lockfile"`, and the short-lived python child
inherits fd 9 and calls `flock` on it. Because flock attaches to the OPEN FILE
DESCRIPTION shared by parent and child, the lock survives the child's exit and
is released by `exec 9>&-` (or by bash dying, for any reason, at any point).
There is no lockfile to clean up and therefore no EXIT trap to get wrong.

R4-P1-2 — "CANONICAL" HISTORY FRAGMENTED ACROSS WORKTREES
---------------------------------------------------------
The maintainer created two protocol-compliant DETACHED WORKTREES at the same
SHA with the same deliverable id: worktree A reported one attempt, B reported
zero, because each resolved `<adopter root>/.llm-dev/circuit-breaker/<id>.yaml`
to ITS OWN adopter root. That follows directly from the mandatory per-seat
isolation protocol (every git worktree is its own adopter root), so a fresh
per-seat worktree reset the bound later review waves must use.

THE TWO REQUIREMENTS ARE DIFFERENT AND ARE NOW SEPARATED:

  * ENFORCEMENT STATE must be shared by every worktree of one repository. It is
    anchored at `<git common dir>/llm-dev-circuit-breaker/<deliverable_id>.yaml`.
    `git rev-parse --git-common-dir` is IDENTICAL in every worktree of a
    repository (it names the main repository's `.git`), so all worktrees resolve
    the same enforcement ledger and take the same lock. This is derived, not
    argued: there is no flag and no environment variable that selects it, and it
    is accepted only when `git rev-parse --show-toplevel` proves the adopter root
    IS a worktree top of that repository (otherwise a scratch tree that merely
    happens to sit inside some enclosing checkout would inherit that
    repository's enforcement state).
  * THE COMMITTABLE EVIDENCE MIRROR stays at
    `<adopter root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml`: in-tree,
    not `.gitignore`d, reviewable in a diff, durable across a fresh clone. It is
    written under the same lock immediately after the enforcement ledger.

BUDGET IS THE UNION of the enforcement ledger and the mirror (plus receipts and
the result ledger, as before). Union is the only fail-closed combination: a
caller who empties or partitions either surface cannot LOWER the count, and a
mirror committed by an earlier wave still counts even if the enforcement root
was recreated (a fresh clone has an empty `.git/llm-dev-circuit-breaker/`).

When the adopter root is NOT a git worktree top (temporary fixture trees,
non-git adopters) the enforcement root falls back to the adopter root's own
`.llm-dev/circuit-breaker/`, i.e. enforcement and mirror coincide — exactly the
round-3 behaviour, which is correct there because such a root has no worktree
siblings to share with.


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
import fcntl
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

# The repo-controlled state root, relative to the adopter root. `.llm-dev/` is
# the PRIMARY adopter marker directory and the established home for durable
# wrapper-owned state (capability-runs/, goal-cards/); `circuit-breaker/` is this
# correction's addition. Not caller-overridable by construction: nothing in this
# module accepts a substitute. This is the COMMITTABLE EVIDENCE MIRROR (R4-P1-2).
STATE_ROOT_PARTS = (".llm-dev", "circuit-breaker")

# The SHARED ENFORCEMENT root, relative to the git COMMON directory — the one
# identity that is the same in every worktree of a repository (R4-P1-2). Named
# with a `llm-dev-` prefix so it cannot collide with git's own `.git/` entries.
ENFORCEMENT_ROOT_PARTS = ("llm-dev-circuit-breaker",)

LEDGER_KIND = "cb-spend-pre-spend-attempt-claims"
SCHEMA_VERSION = 3

# R4-P1-2: which of the two separated surfaces a document is. Recorded in the
# document and REQUIRED to match on read, so an enforcement ledger copied over a
# mirror (or vice versa) is refused rather than counted as the other.
ROLE_ENFORCEMENT = "enforcement"
ROLE_MIRROR = "evidence-mirror"

# Per-process counter for the per-writer tmp name in `write_durable` (R4-P1-1).
_TMP_SEQ = 0

# A deliverable id must be ONE safe path token. `<state root>/<id>.yaml` would
# otherwise be a traversal primitive: an intent declaring
# `deliverable_id: ../../../etc/passwd` passes B1/B2 as long as the manifest
# agrees, and only this check stops it becoming a write target.
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

_LEDGER_HEADER = (
    "# CANONICAL #228 SPEND LEDGER (V2-I228 / #228, round-4 post-board P1).\n"
    "# APPEND-ONLY pre-spend attempt claims, one row per provider attempt for this\n"
    "# deliverable, written by scripts/dispatch-family-review.sh under the shared\n"
    "# enforcement lock (a kernel flock, NOT a PID file) immediately BEFORE the\n"
    "# first provider binary execution.\n"
    "#\n"
    "# TWO SURFACES, separated on purpose (`ledger_role` says which this is):\n"
    "#   enforcement     <git common dir>/llm-dev-circuit-breaker/<id>.yaml — the\n"
    "#                   SAME file in every worktree of the repository, so a fresh\n"
    "#                   per-seat worktree cannot reset the bound.\n"
    "#   evidence-mirror <adopter root>/.llm-dev/circuit-breaker/<id>.yaml — in-tree\n"
    "#                   and committable, so the ledger is durable review evidence.\n"
    "# The budget is the UNION of the two, so neither being empty lowers the count.\n"
    "#\n"
    "# Neither location is a function of --intent-file, --result-file or\n"
    "# --append-receipt, so the review budget cannot be reset by naming a fresh\n"
    "# output file, nor by copying or relocating a dispatch intent. A row with no\n"
    "# matching outcome is a FAILED / ABORTED / NO-VERDICT attempt and still\n"
    "# consumes the attempt budget. Do not edit, move or prune by hand.\n"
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
    """`<repo_root>/.llm-dev/circuit-breaker` — lexical, unchecked.

    This is the COMMITTABLE EVIDENCE MIRROR root (R4-P1-2), per adopter root.
    """
    return Path(repo_root).joinpath(*STATE_ROOT_PARTS)


def git_common_dir(repo_root):
    """The absolute git COMMON directory shared by every worktree, or None.

    R4-P1-2. `git rev-parse --git-common-dir` names the MAIN repository's `.git`
    and is identical in every worktree of that repository, which is exactly the
    repository-wide identity the enforcement root needs. Two guards make it safe
    to derive from:

      * `--show-toplevel` must equal `repo_root` (after realpath), i.e. the
        adopter root must BE a worktree top of that repository. Without this a
        throwaway directory that merely happens to sit inside some enclosing
        checkout would silently inherit that repository's enforcement state.
      * the result must be an existing directory.

    Returns None on ANY failure (not a repo, git absent, output unusable) so the
    caller falls back to adopter-root anchoring rather than raising: a non-git
    adopter root has no worktree siblings to share enforcement state with.

    Deliberately NOT influenced by any flag or environment variable: the only
    input is `repo_root`, which the wrapper resolved before this point.
    """
    root = Path(repo_root).expanduser()
    try:
        root_real = root.resolve(strict=True)
    except OSError:
        return None
    def _git(*argv):
        try:
            out = subprocess.run(
                ["git", "-C", str(root_real), *argv],
                capture_output=True, text=True, check=False, timeout=20,
            )
        except (OSError, subprocess.SubprocessError):
            return ""
        if out.returncode != 0:
            return ""
        return (out.stdout or "").strip()
    top = _git("rev-parse", "--show-toplevel")
    if not top:
        return None
    try:
        if Path(top).resolve(strict=False) != root_real:
            return None
    except OSError:
        return None
    common = _git("rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        # git < 2.31 has no --path-format; --git-common-dir may then be relative
        # to the top of the working tree.
        common = _git("rev-parse", "--git-common-dir")
        if common and not os.path.isabs(common):
            common = str(root_real / common)
    if not common:
        return None
    p = Path(common)
    if not p.is_absolute() or not p.is_dir():
        return None
    return p.resolve(strict=False)


def enforcement_root(repo_root):
    """`(root, kind, anchor)` for the SHARED enforcement state (R4-P1-2).

    kind `git-common-dir`  — `<git common dir>/llm-dev-circuit-breaker`, the same
        directory for every worktree of one repository. This is the surface that
        makes a per-seat worktree unable to reset the bound.
    kind `adopter-root`    — `<repo_root>/.llm-dev/circuit-breaker`, used when the
        adopter root is not a git worktree top. Enforcement and mirror coincide
        there, which is the round-3 behaviour and correct for a root with no
        worktree siblings.

    `anchor` is the directory the document's self-recorded `canonical_path` is
    relative to, and the root every containment/symlink assertion is made against.
    """
    common = git_common_dir(repo_root)
    if common is not None:
        return (common.joinpath(*ENFORCEMENT_ROOT_PARTS), "git-common-dir", common)
    root = Path(repo_root).expanduser()
    return (state_root(root), "adopter-root", root)


class LedgerRef:
    """One located ledger surface: WHERE it is, WHAT it is, and WHAT anchors it.

    R4-P1-2 separates two surfaces that round 3 conflated into one "canonical"
    path. Every read and write goes through a ref so the role and the anchor
    travel with the path and cannot be mismatched by a caller:

      role   `enforcement`    — shared across all worktrees of one repository.
             `evidence-mirror`— in-tree, committable, per adopter root.
      anchor the root `canonical_path` is recorded relative to and containment is
             asserted against.
      kind   how the anchor was derived (`git-common-dir` / `adopter-root`), for
             the diagnostics the gate prints.
    """

    __slots__ = ("path", "anchor", "role", "kind", "deliverable_id")

    def __init__(self, path, anchor, role, kind, deliverable_id):
        self.path = Path(path)
        self.anchor = Path(anchor)
        self.role = role
        self.kind = kind
        self.deliverable_id = deliverable_id

    def __str__(self):
        return str(self.path)

    def exists(self) -> bool:
        return self.path.exists()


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


def _locate(sroot: Path, anchor: Path, did: str, role: str, kind: str,
            create_root: bool) -> LedgerRef:
    """Shared body of the two locators: containment, creation, re-assertion."""
    if not anchor.is_absolute():
        raise LedgerError(
            "adopter-root-not-absolute",
            f"the ledger anchor must be absolute to locate the {role} ledger; "
            f"got {anchor}",
        )
    if not anchor.is_dir():
        raise LedgerError(
            "adopter-root-missing",
            f"the ledger anchor {anchor} is not a directory, so no "
            f"repository-controlled state root can be derived from it",
        )
    _assert_repo_contained(sroot, anchor, f"{role} state root")
    if create_root:
        try:
            os.makedirs(str(sroot), exist_ok=True)
        except OSError as exc:
            raise LedgerError(
                "ledger-root-uncreatable",
                f"could not create the {role} spend-ledger state root "
                f"{sroot}: {exc}",
            )
        # Re-assert AFTER creation: makedirs would happily have followed a
        # pre-existing symlinked parent.
        _assert_repo_contained(sroot, anchor, f"{role} state root")
    path = sroot / f"{did}.yaml"
    _assert_repo_contained(path, anchor, f"{role} ledger")
    return LedgerRef(path, anchor, role, kind, did)


def mirror_ledger_path(repo_root, deliverable_id, *,
                       create_root: bool = False) -> LedgerRef:
    """The COMMITTABLE EVIDENCE MIRROR for one deliverable (properties 1-3).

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
    return _locate(state_root(root), root, did, ROLE_MIRROR, "adopter-root",
                   create_root)


def enforcement_ledger_path(repo_root, deliverable_id, *,
                            create_root: bool = False) -> LedgerRef:
    """The SHARED ENFORCEMENT ledger for one deliverable (R4-P1-2).

    `<git common dir>/llm-dev-circuit-breaker/<deliverable_id>.yaml` whenever the
    adopter root is a worktree top, so EVERY worktree of the repository resolves
    the same file and takes the same lock; otherwise the mirror location, where
    there are no worktree siblings to share with.

    Same signature discipline as the mirror: `repo_root` and `deliverable_id`
    only. No flag, no environment variable, no caller-supplied evidence path.
    """
    did = validate_deliverable_id(deliverable_id)
    sroot, kind, anchor = enforcement_root(repo_root)
    return _locate(sroot, anchor, did, ROLE_ENFORCEMENT, kind, create_root)


# Round-3 name, retained so the meaning of "canonical" is explicit at every call
# site rather than implied: the CANONICAL ledger is now the ENFORCEMENT one, and
# the mirror is evidence. Nothing outside this module should assume they are the
# same file — they are the same file only in the non-worktree fallback.
def canonical_ledger_path(repo_root, deliverable_id, *,
                          create_root: bool = False) -> LedgerRef:
    return enforcement_ledger_path(repo_root, deliverable_id,
                                   create_root=create_root)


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
# P1-2 / R4-P1-1: the transaction lock — KERNEL-BACKED, NOT A PID FILE
# ---------------------------------------------------------------------------
#
# The round-3 protocol was: create `<ledger>.lock` O_EXCL, write the owner PID,
# reap a lock whose recorded PID is gone, release by `unlink`. Its own fixtures
# falsified it — see the module docstring, R4-P1-1 (a)/(b)/(c). Every one of those
# defects is a consequence of the lock BEING A PATHNAME plus a FORGEABLE TOKEN.
#
# What replaces it holds no token and touches no pathname after creation:
#
#   * `flock(fd, LOCK_EX)` — the lock lives in the kernel, attached to the OPEN
#     FILE DESCRIPTION behind `fd`. Two contenders on the same file cannot both
#     hold LOCK_EX; that is the kernel's guarantee, not a heuristic of ours.
#   * NOTHING EVER UNLINKS THE LOCK FILE. There is no reaper, so there is no
#     "empty means stale" rule to exploit (theft (a)), no read-then-unlink pair to
#     interleave against (theft (b)), and release cannot delete a successor's lock
#     because release does not delete anything (theft (c)).
#   * STALENESS IS THE KERNEL'S JOB. When the last descriptor on the description
#     closes — normal exit, `die()`, crash, SIGKILL — the lock is released. A dead
#     owner never wedges the deliverable and a live owner is never robbed.
#   * IDENTITY IS CHECKED, NOT INFERRED. `fstat(fd)` must match `lstat(path)` on
#     `st_dev`/`st_ino`, so a descriptor that no longer refers to the file at the
#     canonical pathname is refused instead of being treated as ownership.
#
# The PID still written into the lock file is DIAGNOSTIC ONLY. Nothing reads it to
# make a decision, which is the point: there is no ownership token to forge.

ENFORCEMENT_LOCK_NAME = ".enforcement.lock"


def enforcement_lock_path(repo_root, *, create_root: bool = False) -> Path:
    """THE one lock for a repository's enforcement state.

    `<enforcement root>/.enforcement.lock` — deliberately NOT per-deliverable.

    WHY REPO-WIDE. The bash wrapper has to open the descriptor BEFORE the
    transaction starts, and therefore before the deliverable id has been VERIFIED
    against the governing manifest (that verification is itself part of the
    binding that runs under the lock). A per-deliverable lock would mean bash
    guessing an id from a caller-supplied intent to choose which lock to take —
    i.e. a caller-selected input deciding the rendezvous, which is the shape of
    defect this whole correction exists to remove. A single enforcement-root lock
    needs no id at all, so there is nothing to guess and nothing to verify after
    the fact.

    THE COST, disclosed: two dispatches for DIFFERENT deliverables in the same
    repository serialize through their gate-and-claim transactions. The critical
    section is bounded — read history, run scripts/verify-circuit-breaker.sh,
    write one claim — and is closed BEFORE the provider is executed, so no
    provider round-trip is ever inside it. Correctness of the bound is worth more
    than gate-phase parallelism.
    """
    sroot, _kind, anchor = enforcement_root(repo_root)
    _assert_repo_contained(sroot, anchor, "enforcement state root")
    if create_root:
        try:
            os.makedirs(str(sroot), exist_ok=True)
        except OSError as exc:
            raise LedgerError(
                "ledger-root-uncreatable",
                f"could not create the enforcement state root {sroot}: {exc}")
        _assert_repo_contained(sroot, anchor, "enforcement state root")
    path = sroot / ENFORCEMENT_LOCK_NAME
    _assert_repo_contained(path, anchor, "enforcement lock")
    return path


def lock_path_for(enforcement_ref: LedgerRef) -> Path:
    """The enforcement lock guarding an ENFORCEMENT ref's repository.

    Kept as a name because call sites read better with it, but it resolves to the
    REPO-WIDE enforcement lock (see `enforcement_lock_path`), not to
    `<ledger>.lock`: the lock is a property of the enforcement root — which is
    exactly the directory an enforcement ref lives in — not of one document.
    """
    if not isinstance(enforcement_ref, LedgerRef) \
            or enforcement_ref.role != ROLE_ENFORCEMENT:
        raise LedgerError(
            "ledger-lock-unavailable",
            "the enforcement lock can only be derived from an enforcement "
            "ledger ref; the evidence mirror is not a lock domain")
    return Path(enforcement_ref.path).parent / ENFORCEMENT_LOCK_NAME


def open_lock_fd(lock_path) -> int:
    """Open (creating if needed) the lock file and return a raw fd.

    `O_NOFOLLOW` on the leaf, `O_CREAT` without `O_EXCL` — deliberately: with a
    kernel lock the file is a rendezvous INODE, not a claim, so "who created it"
    carries no meaning and there is no empty-file window to steal (theft (a)).
    Contenders open the SAME inode and then contend in the kernel.
    """
    lock_path = Path(lock_path)
    try:
        os.makedirs(str(lock_path.parent), exist_ok=True)
    except OSError as exc:
        raise LedgerError("ledger-lock-unavailable",
                          f"could not create {lock_path.parent}: {exc}")
    try:
        return os.open(str(lock_path),
                       os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.EMLINK):
            raise LedgerError(
                "ledger-lock-symlink",
                f"the canonical ledger lock {lock_path} is a symlink; refusing "
                f"to follow it")
        raise LedgerError("ledger-lock-unavailable",
                          f"could not open {lock_path}: {exc}")


def assert_fd_is_lock(fd: int, lock_path) -> None:
    """The fd must refer to the file CURRENTLY at `lock_path` (R4-P1-1).

    Compares `fstat(fd)` against `lstat(path)` on `(st_dev, st_ino)`. This is the
    unforgeable identity check the round-3 protocol lacked: it holds a descriptor
    to a specific inode and proves that inode is still the canonical rendezvous,
    rather than reading a PID somebody could have written.
    """
    try:
        fst = os.fstat(fd)
    except OSError as exc:
        raise LedgerError("ledger-lock-unavailable",
                          f"the ledger lock descriptor is unusable: {exc}")
    try:
        lst = os.lstat(str(lock_path))
    except OSError as exc:
        raise LedgerError(
            "ledger-lock-identity",
            f"the ledger lock {lock_path} cannot be stat'ed while a descriptor "
            f"claims to hold it: {exc}")
    if (fst.st_dev, fst.st_ino) != (lst.st_dev, lst.st_ino):
        raise LedgerError(
            "ledger-lock-identity",
            f"the held descriptor refers to dev/ino {fst.st_dev}/{fst.st_ino} "
            f"but {lock_path} is now dev/ino {lst.st_dev}/{lst.st_ino}",
            "The lock file at the canonical pathname is not the file this "
            "descriptor locked, so holding it proves nothing about the "
            "deliverable's budget. Fail closed rather than claim under a lock "
            "that has been replaced out of band.")


def flock_fd(fd: int, lock_path, owner_pid=None, timeout_s: float = 20.0,
             poll_s: float = 0.02) -> None:
    """Take `LOCK_EX` on `fd`, or raise (fail closed).

    Polls `LOCK_NB` rather than blocking so the timeout is honoured on every
    platform, then verifies file identity. On success the lock is held for as long
    as ANY descriptor on this open file description stays open — which is why the
    bash wrapper, not this process, is the descriptor holder for the pre-spend
    transaction (`exec 9>>"$lockfile"`; the python child inherits fd 9).
    """
    deadline = time.monotonic() + max(timeout_s, 0.0)
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError as exc:
            if exc.errno not in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
                raise LedgerError(
                    "ledger-lock-unavailable",
                    f"could not lock {lock_path}: {exc}")
            if time.monotonic() >= deadline:
                raise LedgerError(
                    "ledger-lock-timeout",
                    f"could not acquire the canonical #228 ledger lock "
                    f"{lock_path} within {timeout_s:g}s (held by another live "
                    f"owner)",
                    "The budget decision and the pre-spend claim are ONE "
                    "transaction, so a dispatch that cannot take the lock "
                    "cannot know its own budget. Fail closed rather than spend "
                    "unaccounted.")
            time.sleep(poll_s)
    assert_fd_is_lock(fd, lock_path)
    if owner_pid is not None:
        # DIAGNOSTICS ONLY. Nothing reads this to decide anything; it exists so a
        # human debugging a timeout can see who is holding the lock.
        try:
            os.lseek(fd, 0, os.SEEK_SET)
            os.ftruncate(fd, 0)
            os.write(fd, f"{int(owner_pid)}\n".encode())
        except OSError:
            pass


def release(lock_path_or_fd) -> None:
    """Release the lock. Idempotent; never raises; NEVER UNLINKS (theft (c)).

    Accepts an fd (the normal case: closing the last descriptor is the release) or
    a path, for which it is a NO-OP by design — round 3's `release(path)` unlinked
    the pathname and thereby deleted whatever lock happened to be there, including
    a successor's. Removing the pathname is not part of this protocol at all, so a
    late or replayed release from a former owner cannot affect the current one.
    """
    if isinstance(lock_path_or_fd, int):
        try:
            fcntl.flock(lock_path_or_fd, fcntl.LOCK_UN)
        except OSError:
            pass
        try:
            os.close(lock_path_or_fd)
        except OSError:
            pass
    # A path argument releases nothing: see the docstring. Retained so callers
    # written against the round-3 signature are inert rather than destructive.


class LedgerLock:
    """Context manager holding the ENFORCEMENT lock for the whole `with` body.

    Used by `finalize_outcome` and by any single-process transaction. The
    wrapper's PRE-SPEND transaction cannot use it, because there the lock must
    outlive the python process that takes it: bash holds the descriptor
    (`exec 9>>`), runs scripts/verify-circuit-breaker.sh while it is held, writes
    the claim, and closes the descriptor. That is what the `lock-fd` CLI is for.
    """

    def __init__(self, repo_root, owner_pid: int = None, timeout_s: float = 20.0):
        self.path = enforcement_lock_path(repo_root, create_root=True)
        self.owner_pid = owner_pid
        self.timeout_s = timeout_s
        self.fd = None

    def __enter__(self):
        self.fd = open_lock_fd(self.path)
        try:
            flock_fd(self.fd, self.path, self.owner_pid, self.timeout_s)
        except BaseException:
            release(self.fd)
            self.fd = None
            raise
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            release(self.fd)
            self.fd = None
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


def new_document(ref: LedgerRef, deliverable_id: str) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "ledger_kind": LEDGER_KIND,
        "ledger_role": ref.role,
        "deliverable_id": deliverable_id,
        "canonical_path": canonical_rel(ref.anchor, ref.path),
        "attempts": [],
    }


def load_verified(ref: LedgerRef, deliverable_id: str) -> dict:
    """Read one ledger surface and VERIFY ITS IDENTITY BEFORE TRUSTING IT.

    Returns the parsed document, or a fresh skeleton if the file does not exist
    (first attempt for this deliverable on this surface). Raises `LedgerError` on
    any document the gate must not believe:

      * unparseable / not a mapping;
      * `deliverable_id` ABSENT — round 2 checked the id only `if sl_did`, so an
        id-less ledger was trusted wholesale. Absence is not agreement;
      * `deliverable_id` present but different;
      * `ledger_role` absent or not this surface's role (R4-P1-2) — the two
        separated surfaces must not be substituted for one another;
      * `canonical_path` absent or not equal to the path it was just read from,
        RELATIVE TO THIS SURFACE'S ANCHOR — a ledger copied or moved into this
        location is not this deliverable's durable history, and a ledger that
        fails to record its own location cannot be shown not to be one;
      * `attempts` not a list, or any row declaring another deliverable.
    """
    path = Path(ref.path)
    try:
        raw = _read_nofollow(path)
    except FileNotFoundError:
        return new_document(ref, deliverable_id)
    try:
        doc = yaml.safe_load(raw) or {}
    except Exception as exc:
        raise LedgerError(
            "ledger-unparseable",
            f"the {ref.role} spend ledger {path} is not parseable YAML: {exc}",
            "The gate cannot account for prior spend it cannot read; fail closed.")
    if not isinstance(doc, dict):
        raise LedgerError("ledger-unparseable",
                          f"the {ref.role} spend ledger {path} is not a YAML mapping")
    did = doc.get("deliverable_id")
    did = did.strip() if isinstance(did, str) else ""
    if not did:
        raise LedgerError(
            "ledger-identity-absent",
            f"the {ref.role} spend ledger {path} declares no deliverable_id",
            "An anonymous ledger cannot be shown to be THIS deliverable's "
            "durable spend record, so it may not be counted as one. Round 2 "
            "trusted it (the identity check was conditional on the field being "
            "present), which made absence read as agreement.")
    if did != deliverable_id:
        raise LedgerError(
            "ledger-identity-mismatch",
            f"the {ref.role} spend ledger {path} declares "
            f"deliverable_id={did!r} but this dispatch is for {deliverable_id!r}")
    role = doc.get("ledger_role")
    role = role.strip() if isinstance(role, str) else ""
    if not role:
        raise LedgerError(
            "ledger-role-unrecorded",
            f"the spend ledger {path} does not record its own ledger_role",
            f"Expected ledger_role: {ref.role}. R4-P1-2 separates the SHARED "
            f"enforcement ledger from the COMMITTABLE evidence mirror; a "
            f"document that does not say which it is cannot be shown not to be "
            f"the other one copied here.")
    if role != ref.role:
        raise LedgerError(
            "ledger-role-mismatch",
            f"the spend ledger {path} declares ledger_role={role!r} but this "
            f"location is the {ref.role} surface")
    recorded = doc.get("canonical_path")
    recorded = recorded.strip() if isinstance(recorded, str) else ""
    expected = canonical_rel(ref.anchor, ref.path)
    if not recorded:
        raise LedgerError(
            "ledger-location-unrecorded",
            f"the {ref.role} spend ledger {path} does not record its own "
            f"canonical_path",
            f"Expected canonical_path: {expected}. A ledger that does not "
            f"record where it belongs cannot be distinguished from one copied "
            f"here from somewhere else.")
    if recorded != expected:
        raise LedgerError(
            "ledger-relocated",
            f"the {ref.role} spend ledger at {path} records "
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


def write_durable(ref: LedgerRef, doc: dict) -> None:
    """Atomically and DURABLY replace one ledger surface.

    tmp is created `O_EXCL|O_NOFOLLOW`, fsynced, then `os.replace`d, and the
    containing directory is fsynced too so the rename itself survives a crash —
    "durably write the pre-spend claim" is a durability requirement, not just an
    atomicity one, because the whole point of a pre-spend claim is that it exists
    even if the wrapper dies mid-attempt.

    R4-P1-1 HARDENING: the tmp name is PER-WRITER (`.<pid>.<counter>.tmp`) instead
    of a single shared `.tmp`. Under the round-3 lock two callers could be inside
    this function at once and collided on the one shared tmp name — the maintainer
    observed exactly that in cases 20/2 and 20/3. The kernel lock now prevents the
    overlap, but a unique tmp name means a bug elsewhere degrades to two
    independent atomic writes rather than an `O_EXCL` crash, and it costs nothing.
    """
    path = Path(ref.path)
    doc = dict(doc)
    doc.setdefault("schema_version", SCHEMA_VERSION)
    doc.setdefault("ledger_kind", LEDGER_KIND)
    doc["ledger_role"] = ref.role
    doc["canonical_path"] = canonical_rel(ref.anchor, ref.path)
    global _TMP_SEQ
    _TMP_SEQ += 1
    tmp = Path(f"{path}.{os.getpid()}.{_TMP_SEQ}.tmp")
    try:
        os.unlink(str(tmp))
    except FileNotFoundError:
        pass
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(_LEDGER_HEADER)
            yaml.safe_dump(doc, f, default_flow_style=False, sort_keys=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(str(tmp), str(path))
    except BaseException:
        try:
            os.unlink(str(tmp))
        except OSError:
            pass
        raise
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


def _stamp(ref: LedgerRef, deliverable_id, capture_id, outcome, artifact_status,
           exit_code, stamped_at) -> str:
    """Stamp one surface, already under the enforcement lock. Never raises for a
    missing file: an absent mirror is not a reason to lose an enforcement stamp."""
    if not ref.exists():
        return "no-ledger"
    doc = load_verified(ref, deliverable_id)
    target = None
    for row in doc.get("attempts") or []:
        if isinstance(row, dict) and row.get("capture_id") == capture_id:
            target = row
            break
    if target is None:
        return "no-such-claim"
    if target.get("outcome"):
        # Stamped ONCE: a replayed finalize can never relabel a failed attempt as
        # a completed round.
        return "already-stamped"
    target["outcome"] = outcome
    target["artifact_status"] = artifact_status
    try:
        target["exit_code"] = int(exit_code)
    except (TypeError, ValueError):
        target["exit_code"] = None
    target["outcome_stamped_at"] = stamped_at
    write_durable(ref, doc)
    return "stamped"


def finalize_outcome(repo_root, deliverable_id: str, capture_id: str,
                     outcome: str, artifact_status: str, exit_code,
                     stamped_at: str, owner_pid: int = None,
                     timeout_s: float = 20.0) -> str:
    """Stamp one claim's outcome UNDER THE ENFORCEMENT LOCK (P1-3 / R4-P1-2).

    Acquires the shared enforcement lock, RE-READS the latest documents while
    holding it, updates ONLY the row whose `capture_id` matches on BOTH surfaces,
    and atomically replaces each file. Round 2 did none of that: it read, mutated
    in memory and replaced with no lock, so two concurrent finalizers each wrote
    back their own view of the base document and the second silently discarded the
    first's stamp.

    Returns the ENFORCEMENT surface's state — one of `stamped`,
    `already-stamped`, `no-such-claim`, `no-ledger` — since that is the surface
    the budget is enforced from. The mirror is stamped on a best-effort basis and
    its state is appended when the two differ, so a divergence is visible rather
    than silent.
    """
    enf = enforcement_ledger_path(repo_root, deliverable_id)
    mir = mirror_ledger_path(repo_root, deliverable_id)
    if not enf.exists() and not mir.exists():
        return "no-ledger"
    with LedgerLock(repo_root, owner_pid, timeout_s):
        state = _stamp(enf, deliverable_id, capture_id, outcome, artifact_status,
                       exit_code, stamped_at)
        mstate = state
        if mir.path != enf.path:
            mstate = _stamp(mir, deliverable_id, capture_id, outcome,
                            artifact_status, exit_code, stamped_at)
        if mstate != state:
            return f"{state}+mirror-{mstate}"
        return state


def claim_attempt(repo_root, deliverable_id: str, row: dict) -> str:
    """Append one pre-spend claim to BOTH surfaces (R4-P1-2). Caller holds the lock.

    Enforcement FIRST, mirror second: if the process dies between the two writes
    the surviving state is "the budget was consumed and the evidence mirror is
    behind", which is the fail-closed direction. The reverse order would leave a
    committed mirror row that the enforcement surface does not know about — the
    same permissive shape as a lost claim.

    Returns `claimed` if the enforcement surface gained a row, else
    `claim-idempotent` (the same capture_id was already claimed).
    """
    enf = enforcement_ledger_path(repo_root, deliverable_id, create_root=True)
    mir = mirror_ledger_path(repo_root, deliverable_id, create_root=True)
    doc = load_verified(enf, deliverable_id)
    added = append_claim(doc, dict(row))
    write_durable(enf, doc)
    if mir.path != enf.path:
        mdoc = load_verified(mir, deliverable_id)
        append_claim(mdoc, dict(row))
        write_durable(mir, mdoc)
    return "claimed" if added else "claim-idempotent"


def durable_attempt_rows(repo_root, deliverable_id: str):
    """`(rows, states)` — the UNION of both surfaces' attempt rows (R4-P1-2).

    Rows are deduplicated on `capture_id`. Union, never "whichever surface is
    authoritative", because either surface can legitimately be behind:

      * a FRESH CLONE has an empty enforcement root but a committed mirror;
      * a per-seat WORKTREE has an empty mirror but the shared enforcement ledger
        of every sibling worktree.

    Taking the union means neither emptiness lowers the count, so no caller can
    reset a budget by choosing which surface to look at — which is the whole
    defect class.
    """
    rows, seen, states = [], set(), {}
    enf = enforcement_ledger_path(repo_root, deliverable_id)
    surfaces = [enf]
    mir = mirror_ledger_path(repo_root, deliverable_id)
    if mir.path != enf.path:
        surfaces.append(mir)
    for ref in surfaces:
        existed = ref.exists()
        doc = load_verified(ref, deliverable_id)
        states[ref.role] = "reconciled" if existed else "absent"
        for a in (doc.get("attempts") or []):
            if not isinstance(a, dict):
                continue
            key = a.get("capture_id") or a.get("attempt_uid")
            if key:
                if key in seen:
                    continue
                seen.add(key)
            rows.append(a)
    return rows, states


# ---------------------------------------------------------------------------
# bash-callable CLI
# ---------------------------------------------------------------------------
_USAGE = """cb_spend_ledger.py — canonical #228 spend ledger (V2-I228 / #228)

  path      <repo_root> <deliverable_id>          # the evidence mirror
  enf-path  <repo_root> <deliverable_id>          # the shared enforcement ledger
  lockfile  <repo_root>                           # the path bash must `exec 9>>`
  lock-fd   <fd> <repo_root> [timeout_s]
  claim     <repo_root> <deliverable_id> <capture_id> <dispatch_id> <phase> \\
            <role> <family> <round> <claimed_at> <owner_pid>
  finalize  <repo_root> <deliverable_id> <capture_id> <outcome> \\
            <artifact_status> <exit_code> <stamped_at> [owner_pid]

`lock-fd` flocks a descriptor the CALLER already holds open (bash:
`exec 9>>"$(... lockfile ...)"`), so the kernel lock outlives this process and is
released when bash closes the descriptor or dies. There is no `unlock` command
and no lockfile to remove: releasing is `exec 9>&-`.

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
            print(mirror_ledger_path(rest[0], rest[1]).path)
            return 0
        if cmd == "enf-path" and len(rest) == 2:
            ref = enforcement_ledger_path(rest[0], rest[1])
            print(ref.path)
            return 0
        if cmd == "lockfile" and len(rest) == 1:
            lp = enforcement_lock_path(rest[0], create_root=True)
            # Materialize the rendezvous inode with the same O_NOFOLLOW discipline
            # every other write uses, so bash's own `exec 9>>` cannot be the first
            # thing to create it (bash follows symlinks).
            os.close(open_lock_fd(lp))
            print(lp)
            return 0
        if cmd == "lock-fd" and len(rest) in (2, 3):
            fd, repo_root = int(rest[0]), rest[1]
            timeout = float(rest[2]) if len(rest) == 3 else 20.0
            lp = enforcement_lock_path(repo_root, create_root=True)
            # The descriptor belongs to the PARENT (bash), which is why the lock
            # survives this process exiting; `os.getppid()` is recorded purely as
            # the diagnostic "who holds it".
            flock_fd(fd, lp, os.getppid(), timeout)
            print(f"CB-LEDGER=locked {lp}")
            return 0
        if cmd == "claim" and len(rest) == 10:
            (repo_root, did, capture_id, dispatch_id, phase, role, family,
             round_s, claimed_at, pid) = rest
            # The caller ALREADY holds the lock (bash holds the flocked descriptor
            # taken before the budget was evaluated); re-taking it here would
            # block against a lock this process cannot inherit ownership of.
            try:
                rnd = int(round_s or "1")
            except (TypeError, ValueError):
                rnd = 1
            state = claim_attempt(repo_root, did, {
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
            print(f"CB-LEDGER={state}")
            return 0
        if cmd == "finalize" and len(rest) in (7, 8):
            (repo_root, did, capture_id, outcome, artifact_status, exit_code,
             stamped_at) = rest[:7]
            pid = int(rest[7]) if len(rest) == 8 else os.getpid()
            state = finalize_outcome(repo_root, did, capture_id, outcome,
                                     artifact_status, exit_code, stamped_at,
                                     pid)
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
