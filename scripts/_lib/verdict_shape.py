"""Shared strict-P3 verdict-shape predicate (F35, v1.7.0).

Single source of truth used by:
  - scripts/dispatch-family-review.sh (pre-receipt gate, Gemini 429
    shape-gating, raw-transcript promotion candidacy).
  - scripts/verify-lifecycle.sh (--explain-recovery classification).
  - scripts/verify-family-dispatch.sh may consult it for diagnostic
    consistency (existing parse_verdict_frontmatter remains
    authoritative for verifier-side hash and frontmatter binding).

Importers locate the module via the F32 pattern: the bash caller
computes `repo_root` and exports it; the embedded Python heredoc does
`sys.path.insert(0, str(Path(repo_root) / "scripts" / "_lib"))` before
`from verdict_shape import classify_verdict_shape`. Never derive the
module path from `$(pwd)`.

Public API:

    classify_verdict_shape(text: str, require_h1: bool = False) -> dict
    strip_bounded_leading_preamble(text: str) -> tuple[str, dict]
    expected_shape_contract(require_h1: bool = False) -> list

Returned dict shape:

    {
        "shape": "verdict_shaped" | "shape_invalid",
        "frontmatter": dict | None,           # parsed YAML when present
        "missing": list[str],                  # human-readable missing parts
        "verdict_vocab":                       # normalized verdict on success
            "approve" | "request_changes" | "reject" | "concur" | None,
        "reason": str,                         # short diagnostic string
    }

`verdict_shaped` requires ALL of:
  1. Leading YAML frontmatter fenced by `---` lines (whitespace before
     the opening `---` is tolerated to match the existing Gemini
     stdout gate).
  2. Frontmatter parses as a YAML mapping containing `phase`, `role`,
     `family`, `deliverable_id`, and `status` (non-empty strings).
  3. `status` is `completed` or `approved` (case-insensitive).
  4. At least one ATX heading (`# `) outside the frontmatter. When
     `require_h1=True` (Gemini stdout/dispatch parity), at least one
     H1 heading (`# `) is required.
  5. A `## Verdict` heading (case-insensitive on the word "Verdict";
     leading whitespace tolerated on the line).
  6. The first non-blank line beneath the `## Verdict` heading parses
     to one of `Approve`, `Request changes`, `Reject`, or `Concur`
     (case-insensitive; surrounding punctuation/period stripped).

Any other input — including code-fenced artifacts where the fence
opens before the YAML frontmatter, summary stubs ("I wrote …"), prompt
echoes, meta-commentary, or empty strings — returns shape_invalid with
the `missing` list naming the failing requirements.

Strict-P3 invariants this enforces:
  - Forces explicit frontmatter binding (phase/role/family/deliverable
    cannot drift from intent).
  - Forbids raw transcripts and orchestrator prose from being promoted
    to strict-P3 evidence unless they are themselves verdict-shaped.
  - Aligns dispatcher pre-receipt acceptance with verifier expectations
    so the wrapper cannot append a receipt the verifier would later
    reject as frontmatter-mismatch.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover - PyYAML is a hard framework dep
    yaml = None  # type: ignore


REQUIRED_FRONTMATTER_KEYS: Tuple[str, ...] = (
    "phase",
    "role",
    "family",
    "deliverable_id",
    "status",
)

ACCEPTED_STATUS_VALUES: Tuple[str, ...] = ("completed", "approved")

# Verdict vocabulary -> normalized key. Keys are matched case-insensitively
# and may have a trailing period or sentence punctuation in the artifact.
VERDICT_VOCAB: Dict[str, str] = {
    "approve": "approve",
    "approved": "approve",
    "request changes": "request_changes",
    "request-changes": "request_changes",
    "reject": "reject",
    "rejected": "reject",
    "concur": "concur",
}

_FRONTMATTER_OPEN = re.compile(r"^[ \t]*---[ \t]*$")
_FRONTMATTER_CLOSE = re.compile(r"^[ \t]*---[ \t]*$")
_ATX_HEADING = re.compile(r"^#{1,6}[ \t]+\S")
_H1_HEADING = re.compile(r"^#[ \t]+\S")
_VERDICT_HEADING = re.compile(r"^[ \t]*##[ \t]+verdict\b", re.IGNORECASE)


def _split_frontmatter(text: str) -> Tuple[Optional[str], Optional[str], List[str]]:
    """Return (frontmatter_yaml, body, missing).

    Locates the first non-blank line; if it opens with `---`, walks
    forward to the next `---` and treats the lines between as YAML
    frontmatter. Returns (None, None, missing-reason-list) if either
    fence is absent.
    """
    lines = text.splitlines()
    # Skip leading blank lines but record absence early.
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    if idx >= len(lines):
        return None, None, ["empty input"]
    if not _FRONTMATTER_OPEN.match(lines[idx]):
        return None, None, ["missing opening `---` frontmatter fence"]
    open_idx = idx
    idx += 1
    fm_start = idx
    while idx < len(lines) and not _FRONTMATTER_CLOSE.match(lines[idx]):
        idx += 1
    if idx >= len(lines):
        return None, None, ["missing closing `---` frontmatter fence"]
    fm_yaml = "\n".join(lines[fm_start:idx])
    body = "\n".join(lines[idx + 1:])
    _ = open_idx  # retained for future provenance use
    return fm_yaml, body, []


def _parse_frontmatter(fm_yaml: str) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    if yaml is None:
        return None, ["PyYAML unavailable in this Python environment"]
    try:
        parsed = yaml.safe_load(fm_yaml)
    except yaml.YAMLError as exc:
        return None, [f"frontmatter YAML did not parse: {exc.__class__.__name__}"]
    if not isinstance(parsed, dict):
        return None, ["frontmatter is not a YAML mapping"]
    return parsed, []


def _check_required_keys(fm: Dict[str, Any]) -> List[str]:
    missing: List[str] = []
    for key in REQUIRED_FRONTMATTER_KEYS:
        if key not in fm:
            missing.append(f"frontmatter missing key `{key}`")
            continue
        value = fm[key]
        if value is None:
            missing.append(f"frontmatter key `{key}` is null")
            continue
        if isinstance(value, str) and value.strip() == "":
            missing.append(f"frontmatter key `{key}` is empty")
    return missing


def _check_status(fm: Dict[str, Any]) -> List[str]:
    status = fm.get("status")
    if not isinstance(status, str):
        return []  # already reported by _check_required_keys
    if status.strip().lower() not in ACCEPTED_STATUS_VALUES:
        return [
            f"frontmatter `status` is `{status}`; strict-P3 requires "
            f"one of {list(ACCEPTED_STATUS_VALUES)}"
        ]
    return []


def _find_verdict_section(body: str) -> Tuple[Optional[int], List[str]]:
    """Return (line_index_after_heading, missing)."""
    lines = body.splitlines()
    heading_idx: Optional[int] = None
    for i, line in enumerate(lines):
        if _VERDICT_HEADING.match(line):
            heading_idx = i
            break
    if heading_idx is None:
        return None, ["missing `## Verdict` section"]
    return heading_idx + 1, []


def _classify_verdict_text(line: str) -> Optional[str]:
    """Return normalized vocab key or None for unsupported verdict text."""
    stripped = line.strip()
    if not stripped:
        return None
    # Strip a trailing period (the most common artifact convention),
    # any trailing colon or exclamation mark, and surrounding markdown
    # emphasis markers. Do NOT split on space — "Request changes" is a
    # two-word vocabulary.
    cleaned = stripped.rstrip(".!:")
    cleaned = cleaned.strip("*_`")
    lowered = cleaned.lower()
    return VERDICT_VOCAB.get(lowered)


def _has_any_heading(body: str) -> bool:
    for line in body.splitlines():
        if _ATX_HEADING.match(line):
            return True
    return False


def _has_h1_heading(body: str) -> bool:
    for line in body.splitlines():
        if _H1_HEADING.match(line):
            return True
    return False


def strip_bounded_leading_preamble(
    text: str,
    *,
    max_lines: int = 8,
    max_chars: int = 500,
) -> Tuple[str, Dict[str, Any]]:
    """Strip a small Claude-style preamble before YAML frontmatter.

    This is intentionally narrow and side-effect free. It only strips
    prose before the first standalone `---` when that prose is short and
    contains no markdown/code-fence shape that could itself be an
    artifact. Callers use it for raw-transcript promotion candidacy; the
    canonical verifier still requires the promoted bytes themselves to be
    verdict-shaped after stripping.
    """
    if not isinstance(text, str):
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "non-string input",
        }

    lines = text.splitlines(keepends=True)
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    if idx >= len(lines) or _FRONTMATTER_OPEN.match(lines[idx]):
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "frontmatter already first",
        }

    fence_idx: Optional[int] = None
    for i in range(idx + 1, min(len(lines), idx + max_lines + 2)):
        if _FRONTMATTER_OPEN.match(lines[i]):
            fence_idx = i
            break
    if fence_idx is None:
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "no bounded frontmatter fence",
        }

    preamble = lines[:fence_idx]
    preamble_chars = sum(len(line) for line in preamble)
    nonblank_preamble_lines = [line for line in preamble if line.strip()]
    if len(nonblank_preamble_lines) > max_lines or preamble_chars > max_chars:
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "preamble too large",
        }
    for line in nonblank_preamble_lines:
        stripped = line.lstrip()
        if stripped.startswith(("#", "```", "~~~")):
            return text, {
                "preamble_stripped": False,
                "preamble_strip_reason": "preamble looked like markdown artifact",
            }
    return "".join(lines[fence_idx:]), {
        "preamble_stripped": True,
        "preamble_stripped_lines": fence_idx,
        "preamble_strip_reason": "bounded leading preamble stripped",
    }


def expected_shape_contract(require_h1: bool = False) -> list:
    """Canonical operator-facing F35 contract, one requirement per item.

    Single source of truth quoted by verify-dispatch-shape.sh,
    dispatch-family-review.sh failure paths, and Template 02.

    Returns the six verdict-shape requirements as plain strings with no
    embedded numbering — callers number them for display. The wording
    mirrors the module docstring's requirement list; requirement 4
    tightens from "any ATX heading" to "an H1 heading" when
    `require_h1=True` (Gemini stdout/dispatch parity).
    """
    heading_requirement = (
        "at least one H1 heading (# ...) outside frontmatter"
        if require_h1
        else "at least one ATX heading (# ...) outside frontmatter"
    )
    return [
        "leading YAML frontmatter fenced by --- lines",
        "frontmatter keys phase, role, family, deliverable_id, status "
        "(non-empty strings)",
        "status is completed or approved",
        heading_requirement,
        "a ## Verdict heading",
        "first non-blank line under ## Verdict is the BARE verdict word: "
        "Approve | Request changes | Reject | Concur — no label prefix, "
        "no punctuation, no Verified",
    ]


def _first_nonblank_below(lines: List[str], start_idx: int) -> Optional[str]:
    for line in lines[start_idx:]:
        if line.strip() == "":
            continue
        if _ATX_HEADING.match(line):
            # Hit another heading before any verdict text → no verdict body.
            return None
        return line
    return None


def classify_verdict_shape(text: str, require_h1: bool = False) -> Dict[str, Any]:
    """Classify the strict-P3 verdict-shape of `text`.

    Returns a dict with the keys documented in the module docstring.
    Safe to call on any string (including empty, binary-decoded prose,
    or markdown with a fenced artifact block); never raises.
    """
    if not isinstance(text, str):
        return {
            "shape": "shape_invalid",
            "frontmatter": None,
            "missing": ["input was not a string"],
            "verdict_vocab": None,
            "reason": "non-string input",
        }

    fm_yaml, body, fm_missing = _split_frontmatter(text)
    if fm_yaml is None:
        return {
            "shape": "shape_invalid",
            "frontmatter": None,
            "missing": fm_missing,
            "verdict_vocab": None,
            "reason": fm_missing[0] if fm_missing else "frontmatter not found",
        }

    fm, parse_missing = _parse_frontmatter(fm_yaml)
    if fm is None:
        return {
            "shape": "shape_invalid",
            "frontmatter": None,
            "missing": parse_missing,
            "verdict_vocab": None,
            "reason": parse_missing[0] if parse_missing else "frontmatter parse failed",
        }

    missing: List[str] = []
    missing.extend(_check_required_keys(fm))
    if not any(m.startswith("frontmatter missing key `status`") for m in missing):
        missing.extend(_check_status(fm))

    assert body is not None  # _split_frontmatter contract
    if not _has_any_heading(body):
        missing.append("missing any markdown heading after frontmatter")
    if require_h1 and not _has_h1_heading(body):
        missing.append("missing H1 heading (`# ...`) required for Gemini stdout/dispatch parity")

    after_heading_idx, verdict_missing = _find_verdict_section(body)
    missing.extend(verdict_missing)

    verdict_vocab: Optional[str] = None
    if after_heading_idx is not None:
        body_lines = body.splitlines()
        candidate = _first_nonblank_below(body_lines, after_heading_idx)
        if candidate is None:
            missing.append("`## Verdict` section is empty")
        else:
            verdict_vocab = _classify_verdict_text(candidate)
            if verdict_vocab is None:
                if candidate.strip().rstrip(".!:").strip("*_`").lower() == "verified":
                    missing.append(
                        "verdict-verified-rejected: first non-blank line under "
                        "`## Verdict` was `Verified`; use canonical `Approve`"
                    )
                elif candidate.strip().lower().startswith("verdict:"):
                    missing.append(
                        "verdict-line-labeled: first non-blank line under "
                        "`## Verdict` must be bare {Approve | Request changes | Reject | Concur}, "
                        "not a labeled sentence"
                    )
                else:
                    missing.append(
                        "first non-blank line under `## Verdict` is not in "
                        "vocabulary {Approve | Request changes | Reject | Concur}"
                    )

    if missing:
        return {
            "shape": "shape_invalid",
            "frontmatter": fm,
            "missing": missing,
            "verdict_vocab": verdict_vocab,
            "reason": missing[0],
        }

    return {
        "shape": "verdict_shaped",
        "frontmatter": fm,
        "missing": [],
        "verdict_vocab": verdict_vocab,
        "reason": "verdict_shaped",
    }


__all__ = [
    "classify_verdict_shape",
    "expected_shape_contract",
    "strip_bounded_leading_preamble",
    "REQUIRED_FRONTMATTER_KEYS",
    "ACCEPTED_STATUS_VALUES",
    "VERDICT_VOCAB",
]
