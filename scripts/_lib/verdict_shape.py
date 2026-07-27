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

Requirements 4, 5 and 6 are satisfiable ONLY by lines OUTSIDE every
fenced code block (issue #217 round-2 finding P1-A). Content a reviewer
quotes inside a ```` ``` ````/`~~~` fence — tool output, another agent's
artifact, a prior round's verdict — is quoted material, never this
artifact's own shape. An unbalanced fence masks the body from the stray
delimiter onward, which fails CLOSED.

Any other input — including code-fenced artifacts where the fence
opens before the YAML frontmatter, SPLIT documents whose frontmatter is
top-level but whose verdict body is fenced, summary stubs ("I wrote …"),
prompt echoes, meta-commentary, or empty strings — returns shape_invalid
with the `missing` list naming the failing requirements.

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


def _find_verdict_section(
    body: str, mask: Optional[List[bool]] = None
) -> Tuple[Optional[int], List[str]]:
    """Return (line_index_after_heading, missing).

    `mask` is the fenced-code mask for `body` (True = the line sits OUTSIDE
    every fenced block). When supplied, a `## Verdict` heading that appears
    inside a fenced block is NOT a verdict section — see the P1-A note on
    `classify_verdict_shape`. `mask=None` means "treat every line as
    top-level" and is used only by the retro smuggling guard, which is
    deliberately kept maximally strict.
    """
    lines = body.splitlines()
    heading_idx: Optional[int] = None
    for i, line in enumerate(lines):
        if mask is not None and not mask[i]:
            continue
        if _VERDICT_HEADING.match(line):
            heading_idx = i
            break
    if heading_idx is None:
        return None, ["missing `## Verdict` section"]
    return heading_idx + 1, []


def _has_retro_section(body: str, mask: Optional[List[bool]] = None) -> bool:
    for i, line in enumerate(body.splitlines()):
        if mask is not None and not mask[i]:
            continue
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

    P1-A NOTE: this probe is deliberately FENCE-UNAWARE (`mask=None`). Making
    the verdict predicate fence-aware would, if mirrored here, WEAKEN a hard
    invariant — a retro could then carry a fenced verdict and pass. The guard
    keeps its maximal strictness: any `## Verdict` + bare verdict word anywhere
    in a retro body, fenced or not, still disqualifies it as a retro.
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


def _has_any_heading(body: str, mask: Optional[List[bool]] = None) -> bool:
    for i, line in enumerate(body.splitlines()):
        if mask is not None and not mask[i]:
            continue
        if _ATX_HEADING.match(line):
            return True
    return False


def _has_h1_heading(body: str, mask: Optional[List[bool]] = None) -> bool:
    for i, line in enumerate(body.splitlines()):
        if mask is not None and not mask[i]:
            continue
        if _H1_HEADING.match(line):
            return True
    return False


_FENCE_LINE = re.compile(r"^[ \t]{0,3}(?P<marker>`{3,}|~{3,})[ \t]*(?P<info>.*?)[ \t]*$")

# Resource guard, NOT a shape heuristic. A stream with more MASK-ELIGIBLE
# (top-level, unfenced) `---` delimiters than this is not classified
# line-by-line (each such candidate costs a full-suffix classification); the
# extraction fails CLOSED instead. Real transcripts carry a handful of
# standalone top-level `---` lines, so this never discriminates against long
# narration or large fenced tool dumps — only against pathological input.
# Round-2 finding P2: the count is taken AFTER the fence mask is applied, so
# fenced separator rows (which are never classified) cost no budget.
_MAX_DOCUMENT_CANDIDATES = 200


def _fenced_code_mask(bare: list) -> list:
    """Mark which lines sit OUTSIDE a fenced code block.

    A CommonMark-subset fence machine: a fence opens on ```` ``` ````/`~~~`
    (3+ markers, up to 3 leading spaces; a backtick fence's info string may not
    contain a backtick) and closes on a same-character marker of at least the
    opening length with an empty info string. Fence delimiter lines and their
    contents are marked False.

    An UNCLOSED fence masks everything after it. That is deliberate: a stream
    whose fence never terminates cannot be told apart from tool output that
    swallowed the rest of the transcript, so nothing inside it is eligible.
    """
    mask = [True] * len(bare)
    open_char: Optional[str] = None
    open_len = 0
    for i, line in enumerate(bare):
        m = _FENCE_LINE.match(line)
        if open_char is None:
            if m:
                marker = m.group("marker")
                info = m.group("info") or ""
                if marker[0] == "~" or "`" not in info:
                    open_char = marker[0]
                    open_len = len(marker)
                    mask[i] = False
            continue
        mask[i] = False
        if m:
            marker = m.group("marker")
            if (
                marker[0] == open_char
                and len(marker) >= open_len
                and not (m.group("info") or "").strip()
            ):
                open_char = None
                open_len = 0
    return mask


def extract_final_verdict_document(
    text: str,
    *,
    require_h1: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    r"""Extract the single valid F35 verdict document out of a narrated stream.

    POST-BOARD CORRECTION (Issue #217, maintainer falsification pass, finding
    P1-A). This REPLACES the bounded-preamble allowlist on the shipped
    classification path. That allowlist rejected a preamble over 64 nonblank
    lines, over 6000 characters, or containing any line opening with `#`,
    ```` ``` ````, or `~~~` — so it still dropped the transcript shapes issue
    #217 actually documents (102-line narrations, multi-kilobyte narrations,
    and narration containing markdown headings or fenced tool output). Widening
    the caps only moved the failure threshold; it never closed the issue.

    This extractor has NO preamble size or lexical allowlist at all. It works
    on the stream's BLOCK STRUCTURE:

      1. A fenced-code mask is computed over the whole stream, so `#` headings
         and fenced tool output in narration are simply not document
         boundaries — they are no longer fatal.
      2. Every standalone `---` line OUTSIDE a fenced block is a candidate
         document start. Each candidate's full byte suffix is classified
         through `classify_verdict_shape` (the same gate the caller applies).
      3. Exactly ONE candidate may classify as `verdict_shaped`.

    ROUND-2 POST-BOARD CORRECTIONS (maintainer falsification re-review):

      * FINDING P1-A — the round-1 invariant was FALSIFIED. Masking only the
        candidate BOUNDARY was not enough: `classify_verdict_shape` itself was
        fence-unaware, so a candidate with valid top-level frontmatter could
        borrow its H1, its `## Verdict` heading and its bare verdict word from
        inside a fenced tool dump and still classify `verdict_shaped`. The
        complete predicate is now fence-aware (see `classify_verdict_shape`);
        this extractor's step 2 is therefore load-bearing end-to-end rather
        than at its opening boundary only.
      * FINDING P2 — the candidate cap is applied AFTER the mask, so a large
        fenced tool dump cannot consume the classification budget.

    Security properties, all retained or strengthened relative to the caps:

      * AMBIGUITY fails CLOSED. Two or more independently valid candidate
        documents return the input unstripped with a `multiple candidate`
        reason. The old caps had no such rule — they took the FIRST `---` and
        left ambiguity to the caller.
      * TOOL-OUTPUT IMPERSONATION fails CLOSED, and now for a structural
        reason rather than a lexical one. A verdict smuggled inside a
        ```` ``` ````/`~~~` block is masked out, so it is never a candidate; if
        it is the only verdict in the stream, nothing is promoted. An unclosed
        fence masks the remainder of the stream for the same reason. Round 2
        extends this to the SPLIT shape — top-level frontmatter plus a fenced
        verdict body — which the round-1 mask did not cover.
      * TRUNCATION fails CLOSED. A candidate is accepted only if its byte
        suffix is a COMPLETE F35 document (closing frontmatter fence, H1 when
        `require_h1`, `## Verdict`, bare verdict word). A cut-off stream has no
        accepted candidate.
      * NO FABRICATION. The returned bytes are always an exact byte suffix of
        the input (the keepends line list is sliced, never rewritten), so the
        promoted artifact is provably a substring of the captured transcript.

    HONEST SCOPE — what this is NOT. The B.1/maintainer review asked for
    extraction of OpenCode's *structured final assistant event* (`opencode run
    --format json`). That is NOT what this does, and the argv is unchanged. See
    the Issue #217 note in docs/ and the fix summary: the JSON event schema is
    not observable from this repo, the only captured `run --help` is from
    OpenCode 1.17.9 while 1.18.4 is what is installed, and `docs/specs/
    i205-sboxfs-spec.md` plus the `historical-compat` fixture make any OpenCode
    argv change a fail-closed violation of a frozen contract. A parser written
    against a guessed event schema, validated by a stub emitting that same
    guess, would prove nothing. This extractor is provider-agnostic and needs
    no CLI capability that has not been observed.
    """
    if not isinstance(text, str):
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "non-string input",
        }
    lines = text.splitlines(keepends=True)
    bare = text.splitlines()
    first_nonblank = next((i for i, ln in enumerate(bare) if ln.strip()), None)
    if first_nonblank is None:
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "empty input",
        }
    mask = _fenced_code_mask(bare)
    open_indexes = [i for i, ln in enumerate(bare) if _FRONTMATTER_OPEN.match(ln)]
    # ROUND-2 POST-BOARD CORRECTION (finding P2). Apply the fence mask BEFORE
    # the resource guard. The guard exists because each accepted candidate costs
    # a full-suffix classification — and a FENCED `---` is never classified, so
    # it costs nothing and must not consume the budget. Counting pre-mask made
    # the cap a property of the tool output a reviewer happened to quote: a
    # transcript with 198 fenced separator rows plus one valid outside verdict
    # passed, while the identical 199-row dump failed as malformed, because the
    # document's own two real frontmatter fences pushed the pre-mask total to
    # 201. Cost and count now agree.
    fenced_seen = sum(1 for i in open_indexes if not mask[i])
    candidate_indexes = [i for i in open_indexes if mask[i]]
    if len(candidate_indexes) > _MAX_DOCUMENT_CANDIDATES:
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "too many candidate document boundaries",
        }
    accepted = []
    fenced_verdict_line = 0
    for i in candidate_indexes:
        suffix = "".join(lines[i:])
        res = classify_verdict_shape(suffix, require_h1=require_h1)
        if res.get("shape") == "verdict_shaped":
            accepted.append(i)
        elif any(
            str(m).startswith("verdict-line-fenced") for m in res.get("missing") or ()
        ):
            # P1-A: a TOP-LEVEL candidate whose verdict word was reachable only
            # from inside a fence. Counted purely so the diagnostic can name the
            # split-document shape instead of the misleading "no top-level
            # verdict document". No extra classification pass is performed.
            fenced_verdict_line += 1
    if len(accepted) > 1:
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": (
                "ambiguous: multiple candidate verdict documents "
                f"({len(accepted)})"
            ),
        }
    if not accepted:
        reason = "no top-level verdict document"
        if fenced_seen:
            reason = "candidate verdict document appears only inside a code fence"
        if fenced_verdict_line:
            reason = (
                "split document: top-level frontmatter but the verdict body is "
                "inside a code fence"
            )
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": reason,
        }
    idx = accepted[0]
    if idx == first_nonblank:
        # Preserve the historical contract: an artifact that already begins with
        # its frontmatter is NOT a promotion-by-strip, and callers branch on
        # `preamble_stripped` to choose the promotion path and caveat wording.
        return text, {
            "preamble_stripped": False,
            "preamble_strip_reason": "frontmatter already first",
        }
    return "".join(lines[idx:]), {
        "preamble_stripped": True,
        "preamble_stripped_lines": idx,
        "preamble_strip_reason": "leading narration removed by final-document extraction",
    }


def strip_bounded_leading_preamble(
    text: str,
    *,
    max_lines: Optional[int] = None,
    max_chars: Optional[int] = None,
    require_h1: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    r"""Strip a leading narration preamble before YAML frontmatter.

    POST-BOARD CORRECTION (finding P1-A): with no explicit caps — which is how
    every shipped dispatch call site invokes this — the work is delegated to
    `extract_final_verdict_document`, a structural, size-unbounded,
    fence-aware, ambiguity-rejecting extraction. The LEGACY bounded algorithm
    documented below runs ONLY when a caller passes `max_lines`/`max_chars`
    explicitly, which in-repo is exclusively the fixtures that assert what the
    historical 8/500 and 64/6000 caps used to reject. Those assertions are the
    non-vacuity record for this correction; they are not a live code path.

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
    if max_lines is None and max_chars is None:
        return extract_final_verdict_document(text, require_h1=require_h1)
    # ---- LEGACY bounded algorithm (explicit caps only; see docstring) -------
    max_lines = 64 if max_lines is None else max_lines
    max_chars = 6000 if max_chars is None else max_chars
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


def _first_nonblank_below(
    lines: List[str], start_idx: int, mask: Optional[List[bool]] = None
) -> Optional[str]:
    """First non-blank line under a `## Verdict` heading, or None.

    With a `mask` supplied (True = outside every fenced block), the candidate
    must itself be a TOP-LEVEL line. A masked first non-blank line — the fence
    delimiter that opens a block, or any line inside one — returns None rather
    than being skipped: fenced content is quoted material, so a verdict word
    reachable only from inside a fence must never satisfy the F35 predicate,
    and skipping past the fence to keep looking would re-open exactly that
    hole from the other side.
    """
    for i in range(start_idx, len(lines)):
        line = lines[i]
        if line.strip() == "":
            continue
        if mask is not None and not mask[i]:
            return None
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

    ROUND-2 POST-BOARD CORRECTION (Issue #217, maintainer falsification pass,
    finding P1-A). The round-1 fix made only the candidate BOUNDARY search in
    `extract_final_verdict_document` fence-aware; THIS classifier's body scans
    were still fence-unaware, and that falsified the invariant. A candidate
    document could carry valid TOP-LEVEL frontmatter and borrow its only H1,
    its `## Verdict` heading, and its bare verdict word from inside a
    ```` ```markdown ```` fence holding quoted tool output. The extractor
    masked the fenced `---` lines, then handed the complete suffix here, and
    here the fence did not exist — so the split document classified
    `verdict_shaped` and the wrapper persisted a fenced tool dump as the
    reviewer's verdict. The round-1 negative control only covered "the WHOLE
    document inside a fence", which is why the split case survived it.

    The fix is structural and applies to the COMPLETE predicate: a single
    fenced-code mask is computed over the body and every shape scan — any
    heading, the H1, the `## Verdict` heading, and the bare verdict line —
    consults it. Requirements 4, 5 and 6 of the F35 contract are therefore
    satisfiable only by TOP-LEVEL lines. Because this function is the single
    source of truth (the dispatch wrapper, verify-dispatch-shape.sh,
    verify-family-dispatch.sh's F38 disk check, `llm-dev lint-artifact`, and
    agy_transcript.py's terminal binding all route through it), the invariant
    now holds on the promotion path AND on any artifact written directly to
    disk — not just at the extractor's opening boundary.

    HONEST CONSEQUENCE, stated because it is a real tightening: a body whose
    fences are unbalanced is masked from the stray fence onward, so an artifact
    that emits a stray closing ```` ``` ```` before its own headings now fails
    CLOSED. One historical in-repo artifact has that defect
    (review-board/framework-integrity-remediation-D.5-gemini-verifier.md, a
    stray fence on the line after its frontmatter). It is referenced by no
    manifest and gates nothing. Failing closed on it is the correct reading:
    its H1 and `## Verdict` genuinely do sit inside an open fence, and the
    alternative — letting an unclosed fence stop masking — is precisely the
    hole this finding is about.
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
    # P1-A: ONE mask, consulted by EVERY body scan below. The mask is computed
    # over the body only, so frontmatter bytes can never open or close a body
    # fence, and a candidate suffix handed in by the extractor is masked from
    # its own first body line — independent of any fence in discarded narration.
    body_lines = body.splitlines()
    body_mask = _fenced_code_mask(body_lines)
    if not _has_any_heading(body, body_mask):
        missing.append("missing any markdown heading after frontmatter")
    if require_h1 and not _has_h1_heading(body, body_mask):
        missing.append("missing H1 heading (`# ...`) required for Gemini stdout/dispatch parity")

    after_heading_idx, verdict_missing = _find_verdict_section(body, body_mask)
    missing.extend(verdict_missing)

    verdict_vocab: Optional[str] = None
    if after_heading_idx is not None:
        candidate = _first_nonblank_below(body_lines, after_heading_idx, body_mask)
        if candidate is None:
            # P1-A: name the fenced case explicitly. An operator whose verdict
            # word sits inside a code fence otherwise reads "section is empty"
            # and cannot tell why a visibly-present verdict was refused.
            _raw = _first_nonblank_below(body_lines, after_heading_idx)
            if _raw is not None:
                missing.append(
                    "verdict-line-fenced: the first non-blank line under "
                    "`## Verdict` is inside a code fence; a fenced verdict is "
                    "quoted material and cannot satisfy the F35 predicate"
                )
            else:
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
    # P1-A parity: a retro's own structural requirements are satisfiable only by
    # TOP-LEVEL lines, exactly as for a verdict. The smuggling guard below is
    # the deliberate exception — see `_carries_bare_verdict`.
    _retro_mask = _fenced_code_mask(body.splitlines())
    if not _has_any_heading(body, _retro_mask):
        missing.append("missing any markdown heading after frontmatter")
    if require_h1 and not _has_h1_heading(body, _retro_mask):
        missing.append("missing H1 heading (`# ...`) required for stdout/dispatch parity")

    # A retro must genuinely BE a retro: it needs a retro section.
    if not _has_retro_section(body, _retro_mask):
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
