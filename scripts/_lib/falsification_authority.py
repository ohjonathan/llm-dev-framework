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
    re.compile(r"\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b.{0,80}\b(?:approved|certified|authorized|ready|complete|concurred)\b", re.I | re.S),
    re.compile(r"\b(?:approved|certified|authorized|ready|complete|concurred)\b.{0,80}\b(?:strict[-_ ]?p3|d\.?5|d\.?6|merge|release|lifecycle)\b", re.I | re.S),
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
AUTHORITY_WORD_RE = re.compile(
    r"\b(?:approval|approved|concurrence|concurred|certification|certified|"
    r"evidence|authority|authorization|authorized|readiness|ready|complete)\b",
    re.I,
)
NEGATION_RE = re.compile(r"\b(?:not|never|without|does\s+not|do\s+not)\b", re.I)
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
# `or` separates an independent right-hand clause, but not an authority-noun
# coordination such as "no approval or certification is granted." The latter
# must retain the `no` scope from its coordinated subject.
OR_INDEPENDENT_CLAUSE_RE = (
    r"\bor\b(?=\s+(?!(?:(?:a|an|the)\s+)?"
    r"(?:approval|concurrence|certification|authorization|evidence)\b)"
    r"(?:[\w-]+\s+){0,3}"
    r"(?:is|are|was|were|has|have|had|can|may|will|does|do|did|"
    r"creates?|provides?|grants?|approves?|certifies?|authorizes?|counts?|serves?)\b)"
)
CLAUSE_BOUNDARY_RE = re.compile(
    rf"(?:[,;:|]|\bbut\b|\bhowever\b|\byet\b|\band\b|{OR_INDEPENDENT_CLAUSE_RE})",
    re.I,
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
        NEGATION_RE.search(scoped_prefix)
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
        clause_start = 0
        for boundary in CLAUSE_BOUNDARY_RE.finditer(prefix):
            clause_start = boundary.end()
        if not _has_scoped_negation(prefix[clause_start:], authority_word.group(0)):
            return False
    return saw_authority_word


def find_positive_authority_claims(text: str) -> list[str]:
    """Return normalized authority claims that are not locally negated.

    Results retain the verifier's historical pattern priority.  Callers that
    only need a boolean can treat any non-empty result as a boundary violation.
    The input is intentionally scanned as supplied; consumers that ignore code
    fences should strip them before calling this helper.
    """

    claims: list[str] = []
    for pattern in AUTHORITY_PATTERNS:
        for match in pattern.finditer(text):
            if _is_negated_authority_claim(text, match.start(), match.end()):
                continue
            claims.append(" ".join(match.group(0).split()))
    return claims
