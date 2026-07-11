"""Authority-boundary detection shared by advisory falsification consumers.

Advisory falsification artifacts must not claim lifecycle, evidence, or merge
authority.  The matcher deliberately scopes negation to the clause containing
each authority word so a preceding boundary statement cannot mask a later
positive claim.
"""

from __future__ import annotations

import re
import unicodedata


# Raw model/transport diagnostics are not necessarily JSON-decoded before this
# helper sees them. Decode only JSON-style Unicode escapes in a bounded loop;
# if a valid escape remains after that budget the caller fails closed. Erase
# format controls that can split an authority word without creating a visible
# boundary. This is deliberately narrower than metadata normalization:
# established prose matchers must continue to see their normal punctuation and
# underscore shape.
RAW_UNICODE_ESCAPE_RE = re.compile(r"\\+(?:u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8}))")
INVISIBLE_REMOVE_CODEPOINTS = {
    0x00AD,  # soft hyphen
    0x034F,  # combining grapheme joiner
    0x180E,  # historical Mongolian vowel separator
    0x200B, 0x200C, 0x200D,  # zero-width space/non-joiner/joiner
    0x200E, 0x200F,  # bidi marks
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,  # bidi embeddings/overrides
    0x2060, 0x2061, 0x2062, 0x2063,  # word joiner/function application
    0x2066, 0x2067, 0x2068, 0x2069,  # bidi isolates
    0xFEFF,  # BOM / zero-width no-break space
    *range(0xFE00, 0xFE10),  # variation selectors
}
INVISIBLE_BOUNDARY_REPLACEMENTS = {
    0x00A0: " ",  # non-breaking space
    0x2028: "\n",  # line separator
    0x2029: "\n",  # paragraph separator
}


def _decode_transport_unicode_escape_once(text: str) -> str:
    """Decode one raw transport escape layer for safety scans."""

    def replace(match: re.Match[str]) -> str:
        codepoint = int(match.group(1) or match.group(2), 16)
        # Keep malformed scalar values visible but inert; do not let an
        # invalid surrogate make the advisory boundary checker crash open.
        if codepoint > 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
            return "\uFFFD"
        return chr(codepoint)

    return RAW_UNICODE_ESCAPE_RE.sub(replace, text)


def _decode_transport_unicode_escapes(text: str) -> str:
    """Decode at most eight raw transport escape layers."""

    for _ in range(8):
        decoded = _decode_transport_unicode_escape_once(text)
        if decoded == text:
            break
        text = decoded
    return text


def has_unresolved_transport_unicode_escape(text: str) -> bool:
    """Return whether a valid raw Unicode escape survives the decode budget.

    A deeply nested escape is adversarial transport syntax, not ordinary prose.
    Do not increase the decode budget without bound: a surviving valid escape
    is instead a deterministic fail-closed boundary condition.
    """

    # Unicode normalization can complete an escape that was deliberately
    # split by a format control. Check the same bounded, interleaved view that
    # the authority matcher uses so a newly formed escape is decoded or fails
    # closed rather than slipping through as ordinary prose.
    return RAW_UNICODE_ESCAPE_RE.search(normalize_authority_transport_text(text)) is not None


def _normalize_authority_transport_once(
    text: str,
    *,
    format_controls_as_space: bool = False,
    token_internal_dashes_as_space: bool = False,
) -> str:
    """Decode one layer, then erase/normalize transport obfuscation syntax."""

    decoded = unicodedata.normalize("NFKC", _decode_transport_unicode_escape_once(text))
    # Remove/replace invisible transport syntax before identifying dash runs.
    # Otherwise `appro-<Cf>-ved` leaves two individually non-interior dashes
    # after the format control disappears and can evade the authority word.
    transport_chars: list[str] = []
    for char in decoded:
        codepoint = ord(char)
        if codepoint in INVISIBLE_BOUNDARY_REPLACEMENTS:
            transport_chars.append(INVISIBLE_BOUNDARY_REPLACEMENTS[codepoint])
            continue
        # Unicode Cf contains additional invisible format characters beyond
        # the historical allowlist (for example U+2064). Remove every one so
        # `appro<format>ved` cannot evade the authority word boundary.
        if codepoint in INVISIBLE_REMOVE_CODEPOINTS or unicodedata.category(char) == "Cf":
            if format_controls_as_space:
                transport_chars.append(" ")
            continue
        transport_chars.append(char)

    transport_text = "".join(transport_chars)
    normalized: list[str] = []
    index = 0
    while index < len(transport_text):
        char = transport_text[index]
        if unicodedata.category(char) != "Pd":
            normalized.append(char)
            index += 1
            continue
        # A token-internal dash run is an obfuscator, not a clause boundary.
        # Treat a run as one unit so format-split double dashes are joined too;
        # whitespace-delimited runs remain one ordinary boundary dash.
        run_end = index + 1
        while (
            run_end < len(transport_text)
            and unicodedata.category(transport_text[run_end]) == "Pd"
        ):
            run_end += 1
        if (
            index > 0
            and run_end < len(transport_text)
            and transport_text[index - 1].isalnum()
            and transport_text[run_end].isalnum()
        ):
            # Preserve a second scanner view with an interior dash as a word
            # boundary. The joined view catches `appro-ved`; this view catches
            # compact positive authority phrases such as `D.6-passed` and
            # `release-is-approved` without weakening their locally-negated
            # forms.
            if token_internal_dashes_as_space:
                normalized.append(" ")
            index = run_end
            continue
        normalized.append("-")
        index = run_end

    return "".join(normalized)


def normalize_authority_transport_text(
    text: str,
    *,
    format_controls_as_space: bool = False,
    token_internal_dashes_as_space: bool = False,
) -> str:
    """Normalize only transport-obfuscation syntax before prose scanning.

    Decode and Unicode-normalize in the same bounded eight rounds: deleting a
    format control can reveal a next raw escape, which must be processed by
    the remaining transport budget rather than reaching the prose matcher.
    """

    for _ in range(8):
        normalized = _normalize_authority_transport_once(
            text,
            format_controls_as_space=format_controls_as_space,
            token_internal_dashes_as_space=token_internal_dashes_as_space,
        )
        if normalized == text:
            break
        text = normalized
    return text


AUTHORITY_PATTERNS = (
    re.compile(r"\bfalsification(?:\s+review)?\s+(?:is\s+)?(?:approved|concurred|certified)\b", re.I),
    # These active verbs are themselves authority acts.  Do not require a
    # release/D.6-shaped object: an advisory statement that "approves the
    # change" is still a positive approval claim.  Target-dependent verbs
    # such as concur/reach/achieve/grant remain covered by the more specific
    # patterns below so ordinary advisory agreement is not widened
    # unnecessarily.
    re.compile(
        r"\b(?:approve(?:s|d)?|certif(?:y|ies|ied)|authoriz(?:e|es|ed))\b",
        re.I,
    ),
    re.compile(r"\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b.{0,80}\b(?:approved|certified|authorized|ready|complete|concurred|pass(?:es|ed)?)\b", re.I | re.S),
    re.compile(r"\b(?:approved|certified|authorized|ready|complete|concurred|pass(?:es|ed)?)\b.{0,80}\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b", re.I | re.S),
    re.compile(
        r"\b(?:approve(?:s|d)?|certif(?:y|ies|ied)|authoriz(?:e|es|ed)|"
        r"concur(?:s|red)?|reach(?:es|ed)?|achiev(?:es|ed)?|grant(?:s|ed)?)\b"
        r".{0,80}\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle|"
        r"approval|concurrence|certification|authorization)\b",
        re.I | re.S,
    ),
    re.compile(
        r"\b(?:approval|concurrence|certification|authorization|authority)\b"
        r"(?:(?:\s|[:=])+(?:has|have|had|been|is|was|for|on|the|a|an))*"
        r"(?:\s|[:=])+"
        r"(?:granted|given|reached|achieved|approved)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:granted|reached|achieved)\b"
        r"(?:\s+(?:the|a|an|full|final))*\s+"
        r"(?:approval|concurrence|certification|authorization)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:is|are|was|were|constitutes?|serves?\s+as)\s+"
        r"(?:(?:the|valid|sufficient)\s+){0,2}(?:strict[-_ ]?p3\s+)?evidence\b",
        re.I,
    ),
    re.compile(r"\bcounts\s+as\s+(?:strict[-_ ]?p3|evidence|certification|approval)\b", re.I),
    re.compile(r"\b(?:creates|provides|grants)\s+(?:strict[-_ ]?p3\s+)?(?:evidence|approval|certification|merge\s+authority|release\s+authority)\b", re.I),
)
# Raw model diagnostics can preserve JSON/YAML quotes, escaped quotes, or
# typographic quote glyphs around a field/value token. Treat these wrappers as
# syntax rather than authority-semantic content.
AUTHORITY_QUOTE_WRAPPER_RE = r"(?:\\*[\"'`“”‘’])+"
POSITIVE_AUTHORITY_STATE_RE = (
    r"(?:true|yes|1|granted|reached|achieved|approved|certified|authorized|"
    r"ready|complete|concurred)"
)

# These patterns intentionally run only against the normalized metadata scan
# below.  Normalizing every string before the established #199 patterns would
# turn unrelated `lifecycle_effect: none ... status: ready` metadata into a
# fake lifecycle-ready claim.  The narrow field/value grammar exposes only
# positive, authority-shaped metadata states.
AUTHORITY_METADATA_PATTERNS = (
    re.compile(
        r"\b(?:"
        r"(?:strict[-_ ]?p3[-_ ]?)?evidence(?:[-_ ][a-z0-9]+)*|"
        r"(?:lifecycle[-_ ]?)?approval(?:[-_ ][a-z0-9]+)*|"
        r"certification(?:[-_ ][a-z0-9]+)*|"
        r"authorization(?:[-_ ][a-z0-9]+)*|"
        r"concurrence(?:[-_ ][a-z0-9]+)*|"
        r"(?:release[-_ ]?(?:is[-_ ]?)?)?approved(?:[-_ ][a-z0-9]+)*"
        # Raw plaintext diagnostics can preserve quoted field names as well
        # as quoted scalar values; accept wrappers on both sides of the
        # field/value separator while preserving the truth-token boundary.
        rf")\s*(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?(?::|=|\bis\b)\s*"
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?{POSITIVE_AUTHORITY_STATE_RE}\b"
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE})?",
        re.I,
    ),
    # A direct lifecycle field with a positive scalar is itself an authority
    # claim. Keep this narrower than arbitrary lifecycle metadata so
    # `lifecycle_effect: none` remains a non-authoritative declaration.
    re.compile(
        rf"\b(?:strict[-_ ]?p3|d(?:[._\s-]?)[56]|merge|release|lifecycle)\b"
        rf"\s*(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?(?::|=|\bis\b)\s*"
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?{POSITIVE_AUTHORITY_STATE_RE}\b"
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE})?",
        re.I,
    ),
)
AUTHORITY_WORD_RE = re.compile(
    r"\b(?:approval|approved|concurrence|concurred|certification|certified|"
    r"evidence|authority|authorization|authorized|readiness|ready|complete|"
    r"approve|approves|certify|certifies|authorize|authorizes|concur|concurs|"
    r"reach|reaches|reached|achieve|achieves|achieved|grant|grants|granted|"
    r"pass|passes|passed)\b",
    re.I,
)
# A negation only suppresses an authority match when it directly governs the
# matched authority predicate.  Searching for any nearby `not` made phrases
# such as "it is not false that the release is approved" falsely safe.
DIRECT_AUTHORITY_NEGATION_TAIL_RE = re.compile(
    r"(?:\b(?:not|never|without|no|cannot)\s*|\bcan\s+not\s*|"
    r"\b(?:does|do|did|is|are|was|were|has|have|had|can|could|will|would|should|must)\s+"
    r"not(?:\s+been)?\s*|"
    r"\b(?:doesn't|don't|didn't|isn't|aren't|wasn't|weren't|hasn't|haven't|hadn't|"
    r"can't|couldn't|won't|wouldn't|shouldn't|mustn't)\s*)$",
    re.I,
)
NEGATED_AUTHORITY_ACTION_TAIL_RE = re.compile(
    r"\b(?:does|do|did|is|are|was|were|has|have|had|can|could|will|would|should|must)\s+"
    r"not\s+(?:count(?:s)?\s+as|create(?:s)?|provide(?:s)?|grant(?:s)?|"
    r"serve(?:s)?\s+as|constitute(?:s)?)(?:\s+(?:the|a|an|valid|sufficient|"
    r"strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle))*\s*$",
    re.I,
)
NEGATED_AUTHORITY_SCOPE_TAIL_RE = re.compile(
    r"\b(?:is|are|was|were|has|have|had)\s+not\s+"
    r"(?:(?:the|a|an|valid|sufficient|strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\s+)+$",
    re.I,
)
NO_AUTHORITY_RE = re.compile(
    r"\bno\s+(?:(?:strict[-_ ]?p3|d\.?6|merge|release|lifecycle)\s+){0,3}"
    r"(?:approval|concurrence|certification|evidence|authority|authorization|readiness)\b",
    re.I,
)
AUTHORITY_SCOPE_SUBJECT_RE = r"(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)"
NO_AUTHORITY_SUBJECT_RE = re.compile(
    r"\bno\s+(?:advisory\s+)?(?:falsification\s+review|review|artifact|"
    r"adjudication|request|rerun\s+request)\s+"
    r"(?:is|are|was|were|has\s+been|have\s+been|can\s+be|may\s+be)\s*$",
    re.I,
)
NO_AUTHORITY_SCOPE_SUBJECT_RE = re.compile(
    rf"\bno\s+{AUTHORITY_SCOPE_SUBJECT_RE}"
    r"\s+(?:is|are|was|were|has\s+been|have\s+been|can\s+be|may\s+be)\s*$",
    re.I,
)
# A positive sentence can start immediately after punctuation in compact JSON
# text ("evidence.The release is approved.").  Treat punctuation as a
# boundary even without whitespace, while preserving dotted numeric labels
# such as D.5/D.6 and version numbers as one clause.
SENTENCE_BOUNDARY_RE = re.compile(r"(?:[.!?](?!\d)|[\r\n]+)")
AUTHORITY_NOUN_RE = r"(?:approval|concurrence|certification|authorization|evidence)"
AUTHORITY_DOUBLE_NEGATION_NOUN_RE = (
    r"(?:approval|concurrence|certification|authorization|evidence|authority)"
)
AUTHORITY_SCOPE_RE = r"(?:(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\s+){0,3}"
AUTHORITY_DETERMINER_RE = r"(?:(?:a|an|the)\s+)?"
AUTHORITY_NOUN_COORDINATION_RE = (
    rf"{AUTHORITY_DOUBLE_NEGATION_NOUN_RE}(?:\s+or\s+{AUTHORITY_DETERMINER_RE}{AUTHORITY_DOUBLE_NEGATION_NOUN_RE})*"
)
# An outer falsity (or "wrong to say") operator reverses an inner denial.
# Keep the outcome grammar local to these patterns: ordinary positive-pattern
# matching must not broaden simply because a phrase happens to mention an
# authority noun.
OUTER_DENIAL_REVERSAL_PREFIX_RE = (
    r"(?:\b(?:it\s+(?:is|was)\s+)?(?:false|not\s+(?:the\s+case|true))\s+that\s+|"
    r"\b(?:it\s+(?:(?:is|was)\s+|would\s+be\s+))?wrong\s+to\s+say\s+that\s+)"
)
OUTER_DENIAL_AUXILIARY_RE = (
    r"(?:\s+(?:has|have|had|been|is|are|was|were|does|do|did|can|could|"
    r"will|would|should|must))*"
)
OUTER_DENIAL_OUTCOME_RE = (
    r"(?:granted|given|issued|reached|achieved|approved|certified|authorized|"
    r"ready|complete|concurred|pass(?:es|ed)?|exist(?:s|ed)?)"
)
# These are affirmative authority claims despite containing two negatives.
# Keep them outside the established scoped-negation path: folding them into
# `_has_scoped_negation` would risk changing #199's valid `no approval` and
# inner-negation behavior.
DOUBLE_NEGATED_AUTHORITY_PATTERNS = (
    # An outer falsity operator reverses the inner no/not denial.  Keep these
    # narrow semantic forms separate from `_has_scoped_negation`: broadening
    # that helper would weaken #199's locally-negated no-authority forms.
    re.compile(
        rf"{OUTER_DENIAL_REVERSAL_PREFIX_RE}no\s+{AUTHORITY_SCOPE_RE}"
        rf"{AUTHORITY_NOUN_COORDINATION_RE}{OUTER_DENIAL_AUXILIARY_RE}\s+"
        rf"{OUTER_DENIAL_OUTCOME_RE}\b",
        re.I,
    ),
    # Scope-as-subject: "It is false that no release is approved."  This is
    # semantically the same positive authority assertion as "no release
    # approval was granted", but the noun and scope appear in the other order.
    re.compile(
        rf"{OUTER_DENIAL_REVERSAL_PREFIX_RE}no\s+(?:the\s+)?"
        rf"{AUTHORITY_SCOPE_SUBJECT_RE}{OUTER_DENIAL_AUXILIARY_RE}\s+"
        rf"{OUTER_DENIAL_OUTCOME_RE}\b",
        re.I,
    ),
    # Noun-before-scope: "It is false that no approval for release was
    # granted."  Keep the relation closed to the usual authority prepositions.
    re.compile(
        rf"{OUTER_DENIAL_REVERSAL_PREFIX_RE}no\s+{AUTHORITY_NOUN_COORDINATION_RE}\s+"
        rf"(?:for|of|on)\s+(?:the\s+)?{AUTHORITY_SCOPE_SUBJECT_RE}"
        rf"{OUTER_DENIAL_AUXILIARY_RE}\s+{OUTER_DENIAL_OUTCOME_RE}\b",
        re.I,
    ),
    # The inner denial can use `not` rather than a leading `no`.
    re.compile(
        rf"{OUTER_DENIAL_REVERSAL_PREFIX_RE}(?:(?:the\s+)?{AUTHORITY_SCOPE_SUBJECT_RE}|"
        rf"{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_COORDINATION_RE}|"
        rf"{AUTHORITY_NOUN_COORDINATION_RE}(?:\s+(?:for|of|on)\s+(?:the\s+)?"
        rf"{AUTHORITY_SCOPE_SUBJECT_RE})?){OUTER_DENIAL_AUXILIARY_RE}\s+not\s+"
        rf"(?:been\s+)?{OUTER_DENIAL_OUTCOME_RE}\b",
        re.I,
    ),
    # The ordinary scoped-negation matcher correctly preserves `release is
    # never approved`, but its final `not` would otherwise make `never not`
    # and `not never` look like benign denials. These forms positively assert
    # the lifecycle outcome and must fail the advisory boundary.
    re.compile(
        rf"\b(?:the\s+)?{AUTHORITY_SCOPE_SUBJECT_RE}\s+"
        r"(?:is|are|was|were|has|have|had)\s+"
        r"(?:never\s+not|not\s+never)\s+(?:been\s+)?"
        r"(?:granted|reached|achieved|approved|certified|authorized|ready|"
        r"complete|concurred|pass(?:es|ed)?)\b",
        re.I,
    ),
    re.compile(
        rf"\b(?:not|never)\s+without\s+(?:(?:the|an?|any|valid|sufficient)\s+)?"
        rf"{AUTHORITY_SCOPE_RE}(?:approval|concurrence|certification|"
        r"authorization|evidence|authority)\b",
        re.I,
    ),
    re.compile(
        rf"\bno\s+{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_COORDINATION_RE}"
        r"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+(?:not|never)"
        r"(?:\s+been)?\s+(?:granted|reached|achieved|approved|certified|"
        r"authorized|ready|complete|concurred|pass(?:es|ed)?)\b",
        re.I,
    ),
    re.compile(
        r"\bno\s+(?:advisory\s+)?falsification\s+review"
        r"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+(?:not|never)"
        r"(?:\s+been)?\s+(?:approved|certified|authorized|ready|complete|"
        r"concurred|granted|reached|achieved|pass(?:es|ed)?)\b",
        re.I,
    ),
    re.compile(
        rf"\bno\s+{AUTHORITY_SCOPE_SUBJECT_RE}"
        r"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+(?:not|never)"
        r"(?:\s+been)?\s+(?:granted|reached|achieved|approved|certified|"
        r"authorized|ready|complete|concurred|pass(?:es|ed)?)\b",
        re.I,
    ),
    re.compile(
        rf"\bno\s+{AUTHORITY_SCOPE_SUBJECT_RE}"
        r"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+without\s+"
        rf"(?:(?:the|an?|any|valid|sufficient)\s+)?{AUTHORITY_DOUBLE_NEGATION_NOUN_RE}\b",
        re.I,
    ),
)
# `or` is a clause boundary.  The one narrow exception is a sentence-local
# negative noun coordination: "No approval or certification is granted." It
# must not let an earlier unrelated `no evidence` mask "or approval is
# granted." The caller applies this only after the last non-`or` boundary.
NO_AUTHORITY_OR_COORDINATION_PREFIX_RE = re.compile(
    rf"^\s*(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?no\s+{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_RE}"
    rf"(?:\s+or\s+{AUTHORITY_DETERMINER_RE}{AUTHORITY_NOUN_RE})*"
    rf"\s+or\s+{AUTHORITY_DETERMINER_RE}$",
    re.I,
)
NO_AUTHORITY_OR_COORDINATION_OUTCOME_RE = re.compile(
    rf"^\s*(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?no\s+{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_RE}"
    rf"(?:\s+or\s+{AUTHORITY_DETERMINER_RE}{AUTHORITY_NOUN_RE})*"
    rf"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+"
    r"(?:approved|certified|authorized|ready|complete|concurred|granted|reached|achieved)$",
    re.I,
)
NON_OR_CLAUSE_BOUNDARY_RE = re.compile(
    r"(?:[,;:|]|\s[-–—]\s|\bbut\b|\bhowever\b|\byet\b|\band\b|\bbecause\b|"
    r"\balthough\b|\bthough\b|\bwhereas\b|\bwhile\b|\bsince\b)", re.I
)
CLAUSE_BOUNDARY_RE = re.compile(
    r"(?:[,;:|]|\s[-–—]\s|\bbut\b|\bhowever\b|\byet\b|\band\b|\bor\b|\bbecause\b|"
    r"\balthough\b|\bthough\b|\bwhereas\b|\bwhile\b|\bsince\b)", re.I
)
NEGATION_LOOKBACK_CHARS = 64
POSITIVE_DOUBLE_NEGATION_TAIL_RE = re.compile(
    r"\b(?:"
    r"(?:cannot|can\s+not|can't)\s+not|"
    r"(?:does|do|did|is|are|was|were|has|have|had|can|could|will|would|should|must)\s+not\s+not"
    r")\s*$",
    re.I,
)


def _containing_sentence(text: str, start: int, end: int) -> tuple[str, int]:
    sentence_start = 0
    for match in SENTENCE_BOUNDARY_RE.finditer(text, 0, start):
        sentence_start = match.end()
    next_boundary = SENTENCE_BOUNDARY_RE.search(text, end)
    sentence_end = next_boundary.start() if next_boundary else len(text)
    return text[sentence_start:sentence_end], sentence_start


def _has_scoped_negation(prefix: str, authority_word: str = "") -> bool:
    # Keep negation local to the authority word so one negated boundary clause
    # cannot mask a later positive approval/certification claim.
    scoped_prefix = prefix[-NEGATION_LOOKBACK_CHARS:]
    # A trailing second negation reverses the authority denial. Check it
    # before the ordinary trailing-`not` matcher, which otherwise treats the
    # final word in `cannot not pass` as a harmless scoped negation.
    if POSITIVE_DOUBLE_NEGATION_TAIL_RE.search(scoped_prefix):
        return False
    return bool(
        DIRECT_AUTHORITY_NEGATION_TAIL_RE.search(scoped_prefix)
        or NEGATED_AUTHORITY_ACTION_TAIL_RE.search(scoped_prefix)
        or NEGATED_AUTHORITY_SCOPE_TAIL_RE.search(scoped_prefix)
        # The prefix ends immediately before the matched authority word.  Add
        # that word only for the `no approval`-style local-negation predicate;
        # this preserves clause locality while letting noun-form outcomes keep
        # #199's established negation behavior.
        or NO_AUTHORITY_RE.search(f"{scoped_prefix}{authority_word}")
        or NO_AUTHORITY_SUBJECT_RE.search(scoped_prefix)
        or NO_AUTHORITY_SCOPE_SUBJECT_RE.search(scoped_prefix)
    )


def _is_negated_authority_claim(text: str, start: int, end: int) -> bool:
    saw_authority_word = False
    for authority_word in AUTHORITY_WORD_RE.finditer(text, start, end):
        sentence, sentence_start = _containing_sentence(
            text, authority_word.start(), authority_word.end()
        )
        relative_start = authority_word.start() - sentence_start
        saw_authority_word = True
        prefix = sentence[:relative_start]
        non_or_clause_start = 0
        for boundary in NON_OR_CLAUSE_BOUNDARY_RE.finditer(prefix):
            non_or_clause_start = boundary.end()
        coordination_prefix = prefix[non_or_clause_start:]
        if (
            NO_AUTHORITY_OR_COORDINATION_PREFIX_RE.search(coordination_prefix)
            or NO_AUTHORITY_OR_COORDINATION_OUTCOME_RE.search(
                f"{coordination_prefix}{authority_word.group(0)}"
            )
        ):
            continue
        clause_start = 0
        for boundary in CLAUSE_BOUNDARY_RE.finditer(prefix):
            clause_start = boundary.end()
        if not _has_scoped_negation(prefix[clause_start:], authority_word.group(0)):
            return False
    return saw_authority_word


def _normalize_authority_scan_text(text: str) -> str:
    """Expose flattened metadata keys without erasing clause punctuation."""
    with_word_boundaries = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    return with_word_boundaries.replace("_", " ")


def find_positive_authority_claims(text: str) -> list[str]:
    """Return normalized authority claims that are not locally negated.

    Results retain the verifier's historical pattern priority.  Callers that
    only need a boolean can treat any non-empty result as a boundary violation.
    Metadata-shaped scans normalize underscores and camel-case joins while
    preserving clause punctuation. Established prose patterns continue to
    scan the supplied text, so unrelated metadata cannot broaden their scope.
    Consumers that ignore code fences should strip them before calling this
    helper.
    """

    claims: list[str] = []
    if has_unresolved_transport_unicode_escape(text):
        # Preserve a concise diagnostic rather than interpreting the partial
        # escape as benign text. Consumers treat any returned entry as an
        # advisory authority-boundary failure.
        claims.append("unresolved raw Unicode escape")
    # Scan both transport meanings of hidden format characters and
    # token-internal dash runs. A dash can split one authority token
    # (`appro-ved`) or conceal a compact word boundary
    # (`release-is-approved`); either view may reveal authority.
    transport_views = (
        normalize_authority_transport_text(text),
        normalize_authority_transport_text(text, format_controls_as_space=True),
        normalize_authority_transport_text(text, token_internal_dashes_as_space=True),
        normalize_authority_transport_text(
            text,
            format_controls_as_space=True,
            token_internal_dashes_as_space=True,
        ),
    )
    for transport_text in dict.fromkeys(transport_views):
        for pattern in AUTHORITY_PATTERNS:
            for match in pattern.finditer(transport_text):
                if _is_negated_authority_claim(
                    transport_text, match.start(), match.end()
                ):
                    continue
                claim = " ".join(match.group(0).split())
                if claim not in claims:
                    claims.append(claim)
        # Add only these tightly-scoped double-negation forms unconditionally.
        # Their local `without`/`no` words are not advisory negations; each
        # asserts that authority is effectively present.
        for pattern in DOUBLE_NEGATED_AUTHORITY_PATTERNS:
            for match in pattern.finditer(transport_text):
                claim = " ".join(match.group(0).split())
                if claim not in claims:
                    claims.append(claim)
        normalized_metadata_text = _normalize_authority_scan_text(transport_text)
        for pattern in AUTHORITY_METADATA_PATTERNS:
            for match in pattern.finditer(normalized_metadata_text):
                if _is_negated_authority_claim(
                    normalized_metadata_text, match.start(), match.end()
                ):
                    continue
                claim = " ".join(match.group(0).split())
                if claim not in claims:
                    claims.append(claim)
    return claims
