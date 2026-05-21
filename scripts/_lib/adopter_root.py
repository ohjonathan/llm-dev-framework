"""Shared adopter-root resolution + realpath path containment (v1.7.1, Workstream A).

Single source of truth used by:
  - scripts/dispatch-family-review.sh (pre-flight before F19/F23 canonicalization
    for --artifact-path, --result-file).
  - scripts/verify-family-dispatch.sh (replaces inline detect_repo_root).
  - scripts/verify-staging.sh (containment summary across the staging surface).

Mirrors the bash find_adopter_root walk-up in scripts/dispatch-family-review.sh
(lines 525-551) exactly, then adds:

  - resolve_framework_root: locate the framework bundle directory by looking
    for the framework.md + scripts/llm-dev pair walking upward.
  - assert_path_contained: realpath-based containment that rejects paths
    whose resolved location lies outside the adopter repo (always) or
    under the framework submodule when the deliverable is adopter-owned
    (adopter mode only).
  - ContainmentError.format_diagnostic: the canonical 6-line operator
    diagnostic the v1.7.1 handoff Workstream A requires (resolved adopter
    root, resolved framework root if different, offending path as
    provided, offending after realpath, expected containment root, source
    field/command).

Importers locate this module via the F32 pattern: the bash caller computes
$bundle (the framework checkout root) and the embedded Python heredoc does
`sys.path.insert(0, str(Path(bundle) / "scripts" / "_lib"))` before
`from adopter_root import ...`. Never derive the module path from
`$(pwd)`.

Self-test vs. adopter mode is a function of the relationship between the
adopter root and the framework bundle:

  - Self-test mode: the framework is its own adopter (this repository's
    own deliverables). resolve_adopter_root and resolve_framework_root
    return the same path. The framework-root rejection branch is a no-op
    so every existing framework fixture / self-test path continues to
    pass.
  - Adopter mode: framework checked out under <adopter>/.llm-dev/framework
    (canonical v1.5.0+ install layout) or <adopter>/frameworks/<name>
    (legacy). resolve_adopter_root returns <adopter>; resolve_framework_root
    returns the framework checkout. assert_path_contained rejects paths
    whose realpath lies under the framework checkout unless the caller
    passes allow_framework_owned=True (reserved for the rare case of
    intentionally updating framework-owned public docs from an adopter
    context).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union

_WALKUP_LIMIT = 8


@dataclass(frozen=True)
class ContainmentFailure:
    """Structured fields for a containment failure (one-shot, immutable)."""

    candidate_as_provided: str
    candidate_after_realpath: str
    adopter_root: str
    framework_root: Optional[str]
    expected_containment_root: str
    reason: str
    command_or_field: str


class ContainmentError(Exception):
    """Raised when a candidate path resolves outside the allowed adopter tree.

    Carries the structured fields needed to produce the operator-facing
    6-line diagnostic the v1.7.1 handoff Workstream A specifies.
    """

    def __init__(self, failure: ContainmentFailure):
        self.failure = failure
        super().__init__(self.format_diagnostic())

    def format_diagnostic(self) -> str:
        """Produce the canonical 6-line operator diagnostic.

        Block shape (exact line order is part of the v1.7.1 contract):

          adopter-root containment: refusing — <reason>
            resolved adopter root:         <path>
            resolved framework root:       <path>   # only if != adopter root
            offending path as provided:    <as written by manifest/CLI>
            offending path after realpath: <resolved>
            expected containment root:     <adopter root>
            source:                        <manifest field or CLI flag>
        """
        f = self.failure
        lines = [
            f"adopter-root containment: refusing — {f.reason}",
            f"  resolved adopter root:         {f.adopter_root}",
        ]
        if f.framework_root and f.framework_root != f.adopter_root:
            lines.append(f"  resolved framework root:       {f.framework_root}")
        lines.extend(
            [
                f"  offending path as provided:    {f.candidate_as_provided}",
                f"  offending path after realpath: {f.candidate_after_realpath}",
                f"  expected containment root:     {f.expected_containment_root}",
                f"  source:                        {f.command_or_field}",
            ]
        )
        return "\n".join(lines)


def resolve_adopter_root(
    start: Union[Path, str],
    override: Optional[Union[Path, str]] = None,
) -> Path:
    """Walk upward from `start` looking for the adopter-root marker.

    Resolution order (mirrors find_adopter_root in
    scripts/dispatch-family-review.sh:525-551 exactly):

      1. `override` if provided and is a directory.
      2. Walk up _WALKUP_LIMIT levels looking for `.llm-dev/config.yaml`
         (PRIMARY adopter marker per F31, v1.6.1+).
      3. Same walk for `.git` or `manifests/`.
      4. Fallback: if the parent directory name of `start` is
         `frameworks` or `.llm-dev`, return the grandparent.
      5. Final fallback: return `start` unchanged (self-test / bare
         framework checkout outside any adopter repo).
    """
    if override is not None:
        ov = Path(override).expanduser()
        if not ov.is_absolute():
            ov = (Path.cwd() / ov).resolve()
        if not ov.is_dir():
            raise FileNotFoundError(
                f"adopter-root override is not a directory: {ov}"
            )
        return ov.resolve()

    start_path = Path(start).expanduser().resolve()
    cur = start_path
    for _ in range(_WALKUP_LIMIT):
        if (cur / ".llm-dev" / "config.yaml").is_file():
            return cur
        if (cur / ".git").exists() or (cur / "manifests").is_dir():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent

    parent_name = start_path.parent.name
    if parent_name in {"frameworks", ".llm-dev"}:
        return start_path.parent.parent.resolve()
    return start_path


def resolve_framework_root(start: Union[Path, str]) -> Path:
    """Find the framework bundle root (directory holding framework.md + scripts/llm-dev).

    Walks upward up to _WALKUP_LIMIT levels. In adopter installs this
    returns `<adopter>/.llm-dev/framework`; in self-tests it returns the
    framework repo itself; in legacy `<adopter>/frameworks/<name>` it
    returns that path.

    If no framework marker is found within the walk-up window, falls back
    to `start`. Callers that need a definitive framework path can compare
    the return value against `start` and treat equality as "no framework
    root found" — but in practice the bash caller always passes its own
    `$bundle` as `start`, so the first iteration always matches.
    """
    cur = Path(start).expanduser().resolve()
    for _ in range(_WALKUP_LIMIT):
        if (cur / "framework.md").is_file() and (cur / "scripts" / "llm-dev").is_file():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return Path(start).expanduser().resolve()


def is_self_test(adopter_root: Union[Path, str], framework_root: Union[Path, str]) -> bool:
    """Return True iff adopter and framework roots resolve to the same directory.

    Self-test mode = the framework runs against itself (this repository's
    own deliverables). Containment never rejects paths under the framework
    root in self-test mode because every path is framework-owned by
    definition.
    """
    return Path(adopter_root).expanduser().resolve() == Path(framework_root).expanduser().resolve()


def assert_path_contained(
    candidate: Union[Path, str],
    adopter_root: Union[Path, str],
    framework_root: Optional[Union[Path, str]] = None,
    *,
    allow_framework_owned: bool = False,
    command_or_field: str = "<unknown>",
) -> Path:
    """Assert that `candidate` is realpath-contained inside the allowed tree.

    Invariants asserted (always):

      - candidate.resolve(strict=False) must be `adopter_root` or a
        descendant. Symlink escapes and `..` traversals are resolved
        before the comparison, so a relative path that strings-contains
        under `adopter_root` but realpaths outside still fails.

    Additional invariant (adopter mode only — when adopter_root and
    framework_root resolve to different directories):

      - candidate.resolve() must NOT be under framework_root, unless
        `allow_framework_owned=True`. This is the v1.7.1 Workstream A
        containment rule: an adopter manifest pointing an artifact at
        `.llm-dev/framework/docs/...` fails before dispatch.

    On any failure, raises ContainmentError carrying the structured
    fields needed for the 6-line operator diagnostic.

    Returns the resolved Path on success.

    Note on `resolve(strict=False)`: the candidate need not exist yet
    (first-time dispatch creates it). Parents that DO exist are followed
    through their symlinks; nonexistent leaf components are appended
    lexically. This matches the F19/F23 behavior already in the
    dispatcher.
    """
    candidate_str = str(candidate)
    cand_path = Path(candidate).expanduser()
    if not cand_path.is_absolute():
        cand_path = Path.cwd() / cand_path
    cand_resolved = cand_path.resolve(strict=False)

    adopter_resolved = Path(adopter_root).expanduser().resolve(strict=False)
    fw_resolved: Optional[Path] = None
    if framework_root is not None:
        fw_resolved = Path(framework_root).expanduser().resolve(strict=False)

    # Primary check: candidate must be under adopter_root.
    try:
        cand_resolved.relative_to(adopter_resolved)
    except ValueError:
        raise ContainmentError(
            ContainmentFailure(
                candidate_as_provided=candidate_str,
                candidate_after_realpath=str(cand_resolved),
                adopter_root=str(adopter_resolved),
                framework_root=str(fw_resolved) if fw_resolved else None,
                expected_containment_root=str(adopter_resolved),
                reason="path resolves outside adopter repository",
                command_or_field=command_or_field,
            )
        )

    # Secondary check: in adopter mode, reject paths under framework_root
    # unless the caller explicitly opted into framework-owned writes.
    if (
        fw_resolved is not None
        and fw_resolved != adopter_resolved
        and not allow_framework_owned
    ):
        try:
            cand_resolved.relative_to(fw_resolved)
        except ValueError:
            # Not under framework_root — good.
            pass
        else:
            raise ContainmentError(
                ContainmentFailure(
                    candidate_as_provided=candidate_str,
                    candidate_after_realpath=str(cand_resolved),
                    adopter_root=str(adopter_resolved),
                    framework_root=str(fw_resolved),
                    expected_containment_root=str(adopter_resolved),
                    reason="path resolves under framework submodule but deliverable is adopter-owned",
                    command_or_field=command_or_field,
                )
            )

    return cand_resolved


def _cli(argv: Optional[list] = None) -> int:
    """Bash-callable CLI: `python3 adopter_root.py check ...`.

    Form:
      python3 .../adopter_root.py check <adopter_root> <framework_root> \\
                                        <candidate> <source_label> \\
                                        [--allow-framework-owned]

    Exit codes:
      0  — contained, OK
      64 — usage error
      65 — containment failure (EX_DATAERR-ish; matches F19/F23 convention
           where a malformed dispatch input exits 64; we use 65 to
           distinguish "valid arg shape but path outside adopter tree"
           from "missing/garbled CLI arg shape").

    On containment failure the 6-line diagnostic is written to stderr.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] != "check" or len(args) < 5:
        print(
            "adopter_root: usage: python3 adopter_root.py check "
            "<adopter_root> <framework_root> <candidate> <source_label> "
            "[--allow-framework-owned]",
            file=sys.stderr,
        )
        return 64
    _, ar, fr, cand, src, *rest = args
    allow_fw = "--allow-framework-owned" in rest
    try:
        assert_path_contained(
            cand,
            ar,
            fr if fr else None,
            allow_framework_owned=allow_fw,
            command_or_field=src,
        )
    except ContainmentError as e:
        print(e.format_diagnostic(), file=sys.stderr)
        return 65
    except FileNotFoundError as e:
        print(f"adopter_root: {e}", file=sys.stderr)
        return 64
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
