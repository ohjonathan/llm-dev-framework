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
    classify_artifact_shape(text: str, *, expected_class=None,
                            require_h1: bool = False) -> dict
    validate_retro_shaped(text: str, require_h1: bool = False) -> dict
    strip_bounded_leading_preamble(text: str) -> tuple[str, dict]
    expected_shape_contract(require_h1: bool = False) -> list
    expected_retro_shape_contract(require_h1: bool = False) -> list

Returned dict shape (classify_verdict_shape / validate_retro_shaped):

    {
        "shape": "verdict_shaped" | "retro_shaped" | "shape_invalid",
        "frontmatter": dict | None,           # parsed YAML when present
        "missing": list[str],                  # human-readable missing parts
        "verdict_vocab":                       # normalized verdict on success
            "approve" | "request_changes" | "reject" | "concur" | None,
        "reason": str,                         # short diagnostic string
    }

`classify_artifact_shape()` additionally sets `"artifact_class"` to
`"verdict"`, `"retro"`, or `None` (on `shape_invalid`).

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

`retro_shaped` (issue #90) is a SECOND, additive artifact class for
closeout/retrospective narratives, which are NOT verdict-bearing.
`validate_retro_shaped()` requires ALL of:
  1. Leading YAML frontmatter (same fence/parse rules as above).
  2. Frontmatter keys `phase`, `role`, `family`, `deliverable_id`,
     `status` (non-empty strings) — the SAME binding as a verdict
     artifact, so a retro cannot drift from its intent.
  3. `status` is `completed` or `approved` (case-insensitive).
  4. At least one ATX heading (or H1 when `require_h1=True`).
  5. A genuine retro section heading — `## Retro`, `## Retrospective`,
     `## What went well`, `## What hurt`, or `## Carry-forward`
     (case-insensitive; leading whitespace tolerated).

THE SMUGGLING GUARD (hard invariant): `retro_shaped` MUST NOT be a way
to slip a verdict-bearing/normal artifact past the `## Verdict` gate.
A retro is therefore REJECTED when it ALSO carries a `## Verdict`
heading whose first non-blank body line parses to a bare verdict word
(`Approve | Request changes | Reject | Concur`). Such an artifact is a
disguised verdict artifact — it must go through `classify_verdict_shape`
and satisfy the full verdict shape, not skip it by claiming to be a
retro. (A `## Verdict` heading with NO bare-verdict line beneath it is
not a smuggled verdict and does not trip the guard — but it is still
pointless on a retro and the diagnostic says so.) The default
(non-retro) class is unchanged: it still requires the full verdict
shape including `## Verdict` + bare-verdict line.

`classify_artifact_shape(text, expected_class=...)` is the dispatcher:
`expected_class="retro"` runs the retro validator; `"verdict"` or
`None` runs `classify_verdict_shape` unchanged. When `expected_class`
is None and the artifact frontmatter declares `artifact_class: retro`
(or `retro_shaped: true`), the retro validator is selected — so a
self-declared retro is held to the retro contract (and its smuggling
guard), never silently waved through the verdict path or vice-versa.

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

# Retro-section headings (issue #90). Any ONE of these, at H2+ depth,
# marks a genuine retrospective narrative. Matched case-insensitively
# with leading whitespace tolerated, mirroring the verdict-heading rule.
_RETRO_HEADING = re.compile(
    r"^[ \t]*#{2,6}[ \t]+"
    r"(retro(spective)?|what[ \t]+went[ \t]+well|what[ \t]+hurt|"
    r"carry[ \t-]*forward)\b",
    re.IGNORECASE,
)

# Frontmatter signals an author can use to self-declare a retro so the
# dispatcher routes it to the retro contract (and its smuggling guard).
_RETRO_CLASS_VALUES: Tuple[str, ...] = ("retro", "retro_shaped", "retrospective")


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


def _has_retro_section(body: str) -> bool:
    for line in body.splitlines():
        if _RETRO_HEADING.match(line):
            return True
    return False


def _carries_bare_verdict(body: str) -> bool:
    """True iff `body` has a `## Verdict` heading whose first non-blank
    line beneath it is a bare verdict word.

    This is the smuggling-guard probe: an artifact that satisfies this is
    a verdict-bearing artifact and must NOT be accepted as a retro (it
    would be skipping the verdict gate by mislabelling). A `## Verdict`
    heading with no recognized verdict line beneath it does NOT count —
    it is not a smuggled verdict, just a stray heading.
    """
    after_idx, missing = _find_verdict_section(body)
    if after_idx is None or missing:
        return False
    candidate = _first_nonblank_below(body.splitlines(), after_idx)
    if candidate is None:
        return False
    return _classify_verdict_text(candidate) is not None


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
    max_lines: int = 64,
    max_chars: int = 6000,
) -> Tuple[str, Dict[str, Any]]:
    r"""Strip a bounded leading prose preamble before YAML frontmatter.

    (Raw docstring: the line-ending discussion below quotes backslash
    escapes literally.)

    This is intentionally narrow and side-effect free. It only strips
    prose before the first standalone `---` when that prose is bounded
    and contains NO markdown/code-fence shape that could itself be an
    artifact. Callers use it for raw-transcript promotion candidacy; the
    canonical verifier still requires the promoted bytes themselves to be
    verdict-shaped after stripping.

    Issue #217: the original caps (8 lines / 500 chars) were tuned for a
    terse "Claude-style" preamble and silently discarded genuine
    opencode/GLM verdicts wrapped in agent-loop narration. An agentic CLI
    narrates each read/tool step before emitting the canonical artifact,
    so a real non-author concurrence or dissent routinely carried tens of
    lines of leading prose and failed the fence search ("no bounded
    frontmatter fence") — the F36 `raw_transcript_promoted` path then
    dropped it as `malformed-output`. The caps are widened to admit that
    narration while keeping the strip BOUNDED (never unbounded).

    The security posture is unchanged and is what keeps this safe to
    widen:
      * Only PROSE is strippable. Any preamble line opening with `#`,
        ```` ``` ````, or `~~~` fails the markdown-artifact guard and the
        whole strip is refused — so a smuggled `## Verdict` heading, a
        code-fenced tool-output impersonation, or any heading-bearing
        artifact in the discarded region fails CLOSED (a verdict requires
        a `## Verdict` heading, i.e. a `#` line, which the guard rejects).
      * The strip targets only the FIRST standalone `---`; the bytes from
        that fence onward are what the caller re-classifies. Ambiguity,
        truncation, or a second plausible verdict in the retained region
        is caught by the full `classify_verdict_shape` gate the caller
        applies next (and, for AGY, by the transcript terminal binding),
        never by this helper guessing.
      * A preamble exceeding the (widened) caps, or with no bounded fence,
        still returns the input unchanged and unstripped — fail closed.

    Line endings (issue #217 B.1 review finding P2-1). The returned bytes
    must be a byte-exact suffix of the input (the caller re-hashes them),
    which is why the slice/rejoin operates on `splitlines(keepends=True)`.
    But a retained `\r\n` broke fence matching: `_FRONTMATTER_OPEN` is
    anchored with `$`, which does not match across `\r`, and `\r` is not
    in `[ \t]` — so `match("---\r\n")` was None while `match("---\n")`
    matched. A CRLF input therefore skipped the fence search entirely and
    returned "no bounded frontmatter fence" (fail-closed, never a
    promotion). Fence and blank-line detection now run against the
    terminator-free `splitlines()` view, which is index-aligned with the
    keepends view because both split at identical boundaries; the slice
    and rejoin still use the keepends view. This mirrors
    `_split_frontmatter`, which was already CRLF-correct for the same
    reason, and it generalizes to every line boundary `str.splitlines`
    recognizes (CR-only included), not just `\r\n`. The
    markdown-artifact guard is unaffected — it uses `lstrip()`, which
    already tolerated `\r`.

    HONEST SCOPE of that fix: every current in-repo caller reads its
    input through Python text mode with universal newlines enabled
    (`open(path, encoding=...)` / `Path.read_text(...)` in
    dispatch-family-review.sh's `classify_verdict_shape_file`,
    `write_promotable_raw_transcript`, and the F36 candidate scan, and in
    verify-dispatch-shape.sh), so `\r\n` was already translated to `\n`
    BEFORE this function saw it. No shipped dispatch path was dropping
    CRLF verdicts, and the review's stronger claim — that CRLF-emitting
    providers still lose genuine narrated verdicts — does not hold
    against those call sites. What was actually wrong is narrower and
    still worth fixing: this is a documented public helper whose own
    contract was silently newline-dependent, and its correctness rested
    on an implicit side effect of how every caller happened to read
    bytes. A future caller that reads bytes faithfully (`newline=""`,
    `read_bytes().decode()`, or a direct subprocess capture) would have
    reintroduced the drop with no test catching it. The fix makes the
    helper self-sufficient instead of dependent on caller-side
    normalization.
    """
    if not isinstance(text, str):
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "non-string input",
        }

    # `lines` keeps the terminators so the promoted bytes stay byte-exact;
    # `bare` drops them so the `$`-anchored fence regex matches on CRLF.
    # Both lists are index-aligned (same split boundaries, same length).
    lines = text.splitlines(keepends=True)
    bare = text.splitlines()
    idx = 0
    while idx < len(bare) and bare[idx].strip() == "":
        idx += 1
    if idx >= len(bare) or _FRONTMATTER_OPEN.match(bare[idx]):
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "frontmatter already first",
        }

    fence_idx: Optional[int] = None
    for i in range(idx + 1, min(len(bare), idx + max_lines + 2)):
        if _FRONTMATTER_OPEN.match(bare[i]):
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


def expected_retro_shape_contract(require_h1: bool = False) -> list:
    """Canonical operator-facing retro-shape contract (issue #90).

    Mirrors `expected_shape_contract()` but for the `retro_shaped`
    class: same frontmatter binding, a retro section instead of a
    `## Verdict` section, and the explicit smuggling-guard clause.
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
        "a retro section heading: ## Retro | ## Retrospective | "
        "## What went well | ## What hurt | ## Carry-forward",
        "MUST NOT carry a ## Verdict heading with a bare verdict line "
        "(Approve | Request changes | Reject | Concur) beneath it — a "
        "verdict-bearing artifact cannot be smuggled in as a retro",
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


def validate_retro_shaped(text: str, require_h1: bool = False) -> Dict[str, Any]:
    """Validate `text` as a `retro_shaped` artifact (issue #90).

    Returns a dict in the same shape as `classify_verdict_shape`, with
    `shape` set to `retro_shaped` on success or `shape_invalid` on
    failure. `verdict_vocab` is always None for a retro.

    A retro requires the same frontmatter binding as a verdict artifact
    (so it cannot drift from its intent) plus a genuine retro section,
    and it MUST NOT carry a smuggled verdict. Never raises.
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
        missing.append("missing H1 heading (`# ...`) required for stdout/dispatch parity")

    # A retro must genuinely BE a retro: it needs a retro section.
    if not _has_retro_section(body):
        missing.append(
            "missing a retro section heading "
            "(## Retro | ## Retrospective | ## What went well | "
            "## What hurt | ## Carry-forward); a retro_shaped artifact "
            "must genuinely be a retrospective"
        )

    # THE SMUGGLING GUARD: a verdict-bearing artifact tagged as a retro
    # to skip the `## Verdict` gate is rejected. We reject only when a
    # *bare verdict line* is present beneath a `## Verdict` heading —
    # that is the artifact a forger would use to launder a real verdict
    # through the retro path.
    if _carries_bare_verdict(body):
        missing.append(
            "retro-smuggling-rejected: this artifact carries a `## Verdict` "
            "heading with a bare verdict line beneath it, so it is a "
            "verdict-bearing artifact — it must satisfy the full verdict "
            "shape via classify_verdict_shape, not be accepted as a retro"
        )

    if missing:
        return {
            "shape": "shape_invalid",
            "frontmatter": fm,
            "missing": missing,
            "verdict_vocab": None,
            "reason": missing[0],
        }

    return {
        "shape": "retro_shaped",
        "frontmatter": fm,
        "missing": [],
        "verdict_vocab": None,
        "reason": "retro_shaped",
    }


def _declared_artifact_class(fm: Optional[Dict[str, Any]]) -> Optional[str]:
    """Return 'retro' if frontmatter self-declares a retro, else None.

    Recognizes `artifact_class: retro` (and its synonyms) and a boolean
    `retro_shaped: true`. Used by the dispatcher to route a self-declared
    retro to the retro contract (and its smuggling guard) rather than
    silently accepting or rejecting it under the wrong class.
    """
    if not isinstance(fm, dict):
        return None
    ac = fm.get("artifact_class")
    if isinstance(ac, str) and ac.strip().lower() in _RETRO_CLASS_VALUES:
        return "retro"
    rs = fm.get("retro_shaped")
    if rs is True:
        return "retro"
    if isinstance(rs, str) and rs.strip().lower() in ("true", "yes", "1"):
        return "retro"
    return None


def classify_artifact_shape(
    text: str,
    *,
    expected_class: Optional[str] = None,
    require_h1: bool = False,
) -> Dict[str, Any]:
    """Unified dispatcher over verdict and retro artifact classes (#90).

    - `expected_class="retro"` -> runs `validate_retro_shaped`.
    - `expected_class="verdict"` -> runs `classify_verdict_shape`.
    - `expected_class=None` -> inspects the frontmatter: a self-declared
      retro (`artifact_class: retro` / `retro_shaped: true`) routes to
      the retro validator; everything else routes to the verdict path
      (unchanged default behavior, so existing callers see no change).

    The result is the same dict as the underlying validator plus an
    `artifact_class` key (`"verdict"`, `"retro"`, or None on
    shape_invalid). Never raises.
    """
    chosen = expected_class
    if chosen is None:
        # Peek at frontmatter to honor a self-declared retro. A parse
        # failure here is harmless — we fall through to the verdict path,
        # which will report the frontmatter problem itself.
        fm_yaml, _body, _missing = _split_frontmatter(text) if isinstance(text, str) else (None, None, [])
        fm = None
        if fm_yaml is not None:
            fm, _ = _parse_frontmatter(fm_yaml)
        if _declared_artifact_class(fm) == "retro":
            chosen = "retro"
        else:
            chosen = "verdict"

    if chosen == "retro":
        result = validate_retro_shaped(text, require_h1=require_h1)
        result["artifact_class"] = "retro" if result["shape"] == "retro_shaped" else None
        return result

    result = classify_verdict_shape(text, require_h1=require_h1)
    result["artifact_class"] = "verdict" if result["shape"] == "verdict_shaped" else None
    return result


__all__ = [
    "classify_verdict_shape",
    "classify_artifact_shape",
    "validate_retro_shaped",
    "expected_shape_contract",
    "expected_retro_shape_contract",
    "strip_bounded_leading_preamble",
    "REQUIRED_FRONTMATTER_KEYS",
    "ACCEPTED_STATUS_VALUES",
    "VERDICT_VOCAB",
]
