"""Authority-boundary detection shared by advisory falsification consumers.

Advisory falsification artifacts must not claim lifecycle, evidence, or merge
authority.  The matcher deliberately scopes negation to the clause containing
each authority word so a preceding boundary statement cannot mask a later
positive claim.
"""

from __future__ import annotations

import re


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
    re.compile(r"\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b.{0,80}\b(?:approved|certified|authorized|ready|complete|concurred)\b", re.I | re.S),
    re.compile(r"\b(?:approved|certified|authorized|ready|complete|concurred)\b.{0,80}\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b", re.I | re.S),
    re.compile(
        r"\b(?:approve(?:s|d)?|certif(?:y|ies|ied)|authoriz(?:e|es|ed)|"
        r"concur(?:s|red)?|reach(?:es|ed)?|achiev(?:es|ed)?|grant(?:s|ed)?)\b"
        r".{0,80}\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle|"
        r"approval|concurrence|certification|authorization)\b",
        re.I | re.S,
    ),
    re.compile(
        r"\b(?:approval|concurrence|certification|authorization)\b"
        r"(?:(?:\s|[:=])+(?:has|have|had|been|is|was|for|on|the|a|an))*"
        r"(?:\s|[:=])+"
        r"(?:granted|reached|achieved|approved)\b",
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
AUTHORITY_QUOTE_WRAPPER_RE = r"(?:\\?[\"'`“”‘’])+"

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
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE}\s*)?(?:true|yes|1)\b"
        rf"(?:{AUTHORITY_QUOTE_WRAPPER_RE})?",
        re.I,
    ),
    re.compile(
        r"\b(?:approval|concurrence|certification|authorization)"
        r"(?:[-_ ][a-z0-9]+)*\s*(?::|=)\s*"
        r"(?:granted|reached|achieved|approved)\b",
        re.I,
    ),
)
AUTHORITY_WORD_RE = re.compile(
    r"\b(?:approval|approved|concurrence|concurred|certification|certified|"
    r"evidence|authority|authorization|authorized|readiness|ready|complete|"
    r"approve|approves|certify|certifies|authorize|authorizes|concur|concurs|"
    r"reach|reaches|reached|achieve|achieves|achieved|grant|grants|granted)\b",
    re.I,
)
# A negation only suppresses an authority match when it directly governs the
# matched authority predicate.  Searching for any nearby `not` made phrases
# such as "it is not false that the release is approved" falsely safe.
DIRECT_AUTHORITY_NEGATION_TAIL_RE = re.compile(
    r"(?:\b(?:not|never|without|no)\s*|"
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
NO_AUTHORITY_SUBJECT_RE = re.compile(
    r"\bno\s+(?:advisory\s+)?(?:falsification\s+review|review|artifact|"
    r"adjudication|request|rerun\s+request)\s+"
    r"(?:is|are|was|were|has\s+been|have\s+been|can\s+be|may\s+be)\s*$",
    re.I,
)
# A positive sentence can start immediately after punctuation in compact JSON
# text ("evidence.The release is approved.").  Treat punctuation as a
# boundary even without whitespace, while preserving dotted numeric labels
# such as D.5/D.6 and version numbers as one clause.
SENTENCE_BOUNDARY_RE = re.compile(r"(?:[.!?](?!\d)|[\r\n]+)")
AUTHORITY_NOUN_RE = r"(?:approval|concurrence|certification|authorization|evidence)"
AUTHORITY_SCOPE_RE = r"(?:(?:strict[-_ ]?p3|d\.?6|merge|release|lifecycle)\s+){0,3}"
AUTHORITY_DETERMINER_RE = r"(?:(?:a|an|the)\s+)?"
# `or` is a clause boundary.  The one narrow exception is a sentence-local
# negative noun coordination: "No approval or certification is granted." It
# must not let an earlier unrelated `no evidence` mask "or approval is
# granted." The caller applies this only after the last non-`or` boundary.
NO_AUTHORITY_OR_COORDINATION_PREFIX_RE = re.compile(
    rf"^\s*[\"']?\s*no\s+{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_RE}"
    rf"(?:\s+or\s+{AUTHORITY_DETERMINER_RE}{AUTHORITY_NOUN_RE})*"
    rf"\s+or\s+{AUTHORITY_DETERMINER_RE}$",
    re.I,
)
NO_AUTHORITY_OR_COORDINATION_OUTCOME_RE = re.compile(
    rf"^\s*[\"']?\s*no\s+{AUTHORITY_SCOPE_RE}{AUTHORITY_NOUN_RE}"
    rf"(?:\s+or\s+{AUTHORITY_DETERMINER_RE}{AUTHORITY_NOUN_RE})*"
    rf"(?:\s+(?:has|have|had|been|is|are|was|were))*\s+"
    r"(?:approved|certified|authorized|ready|complete|concurred|granted|reached|achieved)$",
    re.I,
)
NON_OR_CLAUSE_BOUNDARY_RE = re.compile(
    r"(?:[,;:|]|\bbut\b|\bhowever\b|\byet\b|\band\b|\bbecause\b|"
    r"\balthough\b|\bthough\b|\bwhereas\b|\bwhile\b|\bsince\b)", re.I
)
CLAUSE_BOUNDARY_RE = re.compile(
    r"(?:[,;:|]|\bbut\b|\bhowever\b|\byet\b|\band\b|\bor\b|\bbecause\b|"
    r"\balthough\b|\bthough\b|\bwhereas\b|\bwhile\b|\bsince\b)", re.I
)
NEGATION_LOOKBACK_CHARS = 64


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
    for pattern in AUTHORITY_PATTERNS:
        for match in pattern.finditer(text):
            if _is_negated_authority_claim(text, match.start(), match.end()):
                continue
            claims.append(" ".join(match.group(0).split()))
    normalized_metadata_text = _normalize_authority_scan_text(text)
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
