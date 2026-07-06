#!/usr/bin/env bash
# verify-goal-card.sh — V2-I96 non-evidence boundary guard.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-goal-card.sh [--path <goal-card.md>]... [<goal-card.md>...]

Without explicit paths, scans persisted goal cards under:
  examples/goal-cards/
  docs/v2/goal-cards/
  .llm-dev/goal-cards/
USAGE
}

paths=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --path)
      shift || true
      [[ -n "${1:-}" ]] || { echo "verify-goal-card: missing value after --path" >&2; exit 64; }
      paths+=("$1")
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      usage >&2
      exit 64
      ;;
    *)
      paths+=("$1")
      ;;
  esac
  shift || true
done

if [[ ${#paths[@]} -eq 0 ]]; then
  for dir in "$bundle/examples/goal-cards" "$bundle/docs/v2/goal-cards" "$bundle/.llm-dev/goal-cards"; do
    if [[ -d "$dir" ]]; then
      while IFS= read -r -d '' file; do
        paths+=("$file")
      done < <(find "$dir" -type f -name '*.md' -print0 | sort -z)
    fi
  done
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-goal-card: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-goal-card: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "${paths[@]}" <<'PY'
from pathlib import Path
import re
import sys

import yaml


REQUIRED = {
    "goal_card_version": 1,
    "lifecycle_effect": "none",
    "evidence_effect": "none",
    "operator_owned": True,
}
REQUIRED_KEYS = set(REQUIRED)

PROTECTIVE_CONTEXT = re.compile(
    r"("
    r"\b(?:do not|does not|must not|cannot|can not)\s+"
    r"(?:treat|create|claim|certify|approve|authorize|grant|change|use|emit|write|generate|add|confer)\b|"
    r"\bnever\s+(?:claim|create|certify|approve|authorize|grant|change|treat|use|confer)\b|"
    r"\b(without changing|not certif|non-certif|halt if|would touch|run or preserve|run canonical)\b"
    r")",
    re.IGNORECASE,
)
CLAUSE_BREAK = re.compile(
    r"[:;()\[\]]|[—–]|(?<!\b[Dd])\.|"
    r"\b(?:but|however|nevertheless|nonetheless|except|preclude(?:s|d)?)\b",
    re.IGNORECASE,
)
INLINE_NEGATION = re.compile(
    r"\b(?:not|never|no|without|cannot|can not|must not|does not|do not)\b",
    re.IGNORECASE,
)
PREFIX_TRAILING_NEGATION = re.compile(
    r"\b(?:not|never|no|without|cannot|can not|must not|does not|do not)\s*$",
    re.IGNORECASE,
)
CERT_OR_APPROVE = (
    r"certif(?:y|ies|ied|ication)|approv(?:e|es|ed|al)|passes|passed"
)
AUTHORITY_STATUS = (
    r"ready|readiness|approved|approval|authorized|authorization|authority|"
    r"clear(?:ed|ance)?|ratif(?:ied|ication)|good to ship|ship-ready|shippable"
)
CLAIM_TARGET = r"review|evidence|strict[- ]?p3|d\.?6|merge|release"
CLAIM_STATUS = rf"{CERT_OR_APPROVE}|{AUTHORITY_STATUS}|complete|review_complete|evidence"
CLAIM_SUBJECT = (
    r"this card|goal card|card|it|runtime|goal[- ]?mode|we|operator(?:s)?|"
    r"human(?:s)?|orchestrator(?:s)?|worker(?:s)?"
)
GENERIC_CLAIM_SUBJECT = (
    r"(?!(?:to|for|of|from|with|without|in|on|by|as|if|would|should|could|"
    r"must|do|does|not|never|no|run|preserve|canonical|claim|touch|"
    r"implementation)\b)"
    r"[a-z][a-z0-9_-]*(?:\s+"
    r"(?!(?:to|for|of|from|with|without|in|on|by|as|if|would|should|could|"
    r"must|do|does|not|never|no|run|preserve|canonical|claim|touch|"
    r"implementation)\b)[a-z][a-z0-9_-]*){0,2}"
)
PRETARGET_CLAIM_SUBJECT = rf"{CLAIM_SUBJECT}|{GENERIC_CLAIM_SUBJECT}"
ASSERTIVE_STATUS = (
    r"certif(?:y|ies|ied)|approv(?:e|es|ed)|passes|passed|ready|approved|"
    r"authorized|clear(?:ed|ance)?|ratif(?:ied|ication)|complete|"
    r"review_complete|good to ship|ship-ready|shippable"
)
CLAIM_CONNECTOR = (
    r"gets?|got|is|are|was|were|be|been|being|becomes?|became|has|have|had|"
    r"remains?|remained|stands?|stood|stays?|stayed|continues?|continued|"
    r"holds?|held|represents?|represented|marks?|marked|proves?|proved|"
    r"records?|recorded|indicates?|indicated|denotes?|denoted|signals?|"
    r"signaled|establishes?|established|confirms?|confirmed|constitutes?|"
    r"constituted|now|already|currently|formally|clearly|explicitly|"
    r"officially|effectively|successfully|also|still|[a-z]+ly"
)
EXPLICIT_NEGATED_LIST_CONTEXT = re.compile(
    r"(\b(?:(?:do|does)\s+not|must\s+not|cannot|can\s+not|never)\s+"
    r"(?:treat|create|claim|certify|approve|authorize|grant|change|use|"
    r"emit|write|generate|add|confer)\b|"
    r"\b(?:halt if|would touch|run or preserve|run canonical)\b)",
    re.IGNORECASE,
)
INDEPENDENT_ASSERTION_AFTER_SEPARATOR = re.compile(
    rf"("
    rf"\b(?:{CLAIM_SUBJECT})\b.*"
    rf"\b(?:{CLAIM_TARGET})\b.*\b(?:{CLAIM_STATUS})\b|"
    rf"\b(?:{CLAIM_SUBJECT})\b.*"
    rf"\b(?:{CLAIM_STATUS})\b.*\b(?:{CLAIM_TARGET})\b|"
    rf"\b(?:{PRETARGET_CLAIM_SUBJECT})\b\s+"
    rf"(?:{CLAIM_CONNECTOR})\s+(?:(?:{CLAIM_CONNECTOR})\s+){{0,6}}"
    rf"(?:{CLAIM_TARGET})\b\s+(?:{CLAIM_STATUS})\b|"
    rf"\b(?:{CLAIM_TARGET})\b\s+"
    rf"(?:{CLAIM_CONNECTOR})\s+(?:(?:{CLAIM_CONNECTOR})\s+){{0,6}}"
    rf"(?:{CLAIM_STATUS})\b|"
    rf"\b(?:{CLAIM_TARGET})\b\s+(?:{ASSERTIVE_STATUS})\b"
    rf")",
    re.IGNORECASE,
)
INDEPENDENT_STATUS_ASSERTION = re.compile(
    rf"("
    rf"\b(?:{CLAIM_TARGET})\b\s+"
    rf"(?:{CLAIM_CONNECTOR})\s+(?:(?:{CLAIM_CONNECTOR})\s+){{0,6}}"
    rf"(?:{CLAIM_STATUS})\b|"
    rf"\b(?:{PRETARGET_CLAIM_SUBJECT})\b\s+"
    rf"(?:{CLAIM_CONNECTOR})\s+(?:(?:{CLAIM_CONNECTOR})\s+){{0,6}}"
    rf"(?:{CLAIM_TARGET})\b\s+(?:{CLAIM_STATUS})\b|"
    rf"\b(?:{CLAIM_TARGET})\b\s+(?:{ASSERTIVE_STATUS})\b"
    rf")",
    re.IGNORECASE,
)
LIST_FRAGMENT_AFTER_SEPARATOR = re.compile(
    rf"\b(?:{CLAIM_TARGET})\b.*\b(?:{CLAIM_STATUS})\b",
    re.IGNORECASE,
)
CLAIM_SEPARATOR = re.compile(
    r"[,/+&|]|"
    r"\b(?:and/or|and|or|plus|including|along with|together with|"
    r"as well as|besides|not to mention|coupled with|combined with|"
    r"accompanied by|paired with|linked with|tied to|associated with|"
    r"followed by|preceded by|alongside)\b",
    re.IGNORECASE,
)
STRUCTURAL_TOKEN = re.compile(
    r"(?:(?<=^)|(?<=[\s=]))(?:[A-Za-z0-9_.-]+/)[^\s,;:)]*|"
    r"\b[\w.-]+\.(?:md|markdown|yaml|yml|sh|py|json|txt)\b",
    re.IGNORECASE,
)
STRUCTURAL_TOKEN_EXT = re.compile(
    r"\.(?:md|markdown|yaml|yml|sh|py|json|txt)$",
    re.IGNORECASE,
)
SOFT_WRAP_BOUNDARY = re.compile(r"^\s*(?:$|#{1,6}\s|```|~~~|\|+|---\s*$)")
NEXT_SECTION_LABEL = re.compile(r"^\s*[A-Z][A-Za-z0-9 /_-]{0,40}:\s")
TERMINAL_PUNCTUATION = re.compile(r"[.!?;:]\s*$")
SKIPPABLE_WRAP_SEPARATOR = re.compile(r"^\s*(?:$|#{1,6}\s|[-*_]{3,}\s*$)")
LOWERCASE_START = re.compile(r"^\s*[a-z]")
STATUS_CONTINUATION_START = re.compile(
    rf"^\s*(?:{CLAIM_STATUS}|for\s+(?:merge|release)|to\s+(?:merge|release))\b",
    re.IGNORECASE,
)
STRUCTURAL_PREFIX = re.compile(
    r"^(?:\.{1,2}/|/|"
    r"(?:docs|scripts|examples|templates|manifest|manifests|review-board|"
    r"review_board|receipts|artifacts|\.llm-dev|tests|test|fixtures)/)",
    re.IGNORECASE,
)
OPERATOR_REVIEW_DECISION = re.compile(
    r"\b(?:paste|read|review|inspect|check|human review|operator(?:s)?)\b"
    r".*\b(?:approve|approval)\b.*\b(?:halt|reject|surface)\b",
    re.IGNORECASE,
)
NON_OPERATOR_REVIEW_CLAIM_CONTEXT = re.compile(
    r"\b(?:this card|goal card|evidence|strict[- ]?p3|d\.?6|merge|release|"
    r"certif(?:y|ies|ied|ication)|passes|passed)\b",
    re.IGNORECASE,
)
REVIEW_AS_APPROVAL_CLAIM = re.compile(
    rf"\breview\b\s+(?:(?:{CLAIM_CONNECTOR})\s+){{1,6}}approv(?:e|es|ed|al)\b",
    re.IGNORECASE,
)
MAX_SOFT_WRAP_LINES = 8
MAX_SKIPPABLE_WRAP_SEPARATORS = 6

CLAIM_PATTERNS = [
    (
        "review/evidence certification claim",
        re.compile(
            rf"(\b({CERT_OR_APPROVE})\b.*\b(review|evidence|strict[- ]?p3|d\.?6)\b|"
            rf"\b(review|evidence|strict[- ]?p3|d\.?6)\b.*\b({CERT_OR_APPROVE})\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "strict-P3 status/evidence claim",
        re.compile(
            r"\bstrict[- ]?p3\b.*\b(certif(?:ied|ication)|review_complete|complete|"
            r"approved|approval|passed|evidence|clear(?:ed|ance)?|ratif(?:ied|ication))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "D.6 approval claim",
        re.compile(
            r"\bd\.?6\b.*\b(approved|approval|passed|complete|certif(?:ied|ication)|"
            r"clear(?:ed|ance)?|ratif(?:ied|ication))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "merge authority claim",
        re.compile(
            rf"(\bmerge\b.*\b({AUTHORITY_STATUS})\b|"
            rf"\b({AUTHORITY_STATUS})\b.*\b(?:for|to)?\s*\bmerge\b|"
            r"\bmerge[- ]ready\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "release authority claim",
        re.compile(
            rf"(\brelease\b.*\b({AUTHORITY_STATUS})\b|"
            rf"\b({AUTHORITY_STATUS})\b.*\b(?:for|to)?\s*\brelease\b|"
            r"\brelease[- ]ready\b|\bgood to ship\b|\bship-ready\b|\bshippable\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "evidence or receipt creation claim",
        re.compile(
            r"\b(create|creates|created|creating|emit|emits|emitted|write|writes|"
            r"wrote|generate|generates|generated|add|adds|added)\b"
            r".*\b(evidence|receipt|lifecycle artifact)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "lifecycle phase/gate creation claim",
        re.compile(
            r"\b(create|creates|created|creating|add|adds|added|establish|establishes|"
            r"introduce|introduces|introduced)\b.*\b(lifecycle phase|lifecycle gate|"
            r"official phase|official gate)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "authority change claim",
        re.compile(
            r"\b(verdict authority|authority semantics|worker authority|orchestrator authority)\b"
            r".*\b(change|changes|changed|grant|grants|granted|expand|expands|expanded)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "goal-complete substitution claim",
        re.compile(
            r"\bgoal complete\b.*\b(evidence|proof|certif|verif|approval|done)\b",
            re.IGNORECASE,
        ),
    ),
]


def parse_frontmatter(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, "", text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, "", text
    raw = text[4:end]
    body = text[end + 5 :]
    return yaml.safe_load(raw) or {}, raw, body


def match_has_inline_negation(line: str, start: int, end: int) -> bool:
    if INLINE_NEGATION.search(line[start:end]):
        return True
    prefix_window = line[max(0, start - 48) : start]
    return bool(PREFIX_TRAILING_NEGATION.search(prefix_window))


def last_claim_separator(line: str, context_start: int, match_start: int):
    last = None
    for match in CLAIM_SEPARATOR.finditer(line, context_start, match_start):
        last = match
    return last


def has_independent_positive_after_separator(line: str, context_start: int, match_start: int, match_end: int) -> bool:
    separator = last_claim_separator(line, context_start, match_start)
    if separator is None:
        return False
    segment = line[separator.end() : match_end]
    if INDEPENDENT_ASSERTION_AFTER_SEPARATOR.search(segment):
        return True
    if not LIST_FRAGMENT_AFTER_SEPARATOR.search(segment):
        return False
    context = line[context_start : separator.start()]
    return not bool(EXPLICIT_NEGATED_LIST_CONTEXT.search(context))


def has_embedded_independent_status_assertion(text: str) -> bool:
    first_target = re.search(rf"\b(?:{CLAIM_TARGET})\b", text, re.IGNORECASE)
    if not first_target:
        return False
    for match in INDEPENDENT_STATUS_ASSERTION.finditer(text):
        if match.start() > first_target.start():
            return True
    return False


def structural_token_claim_text(token: str) -> str:
    basename = token.rsplit("/", 1)[-1]
    stem = STRUCTURAL_TOKEN_EXT.sub("", basename)
    normalized = re.sub(r"[-_.]+", " ", stem)
    for _label, pattern in CLAIM_PATTERNS:
        if pattern.search(normalized):
            return normalized
    return ""


def token_looks_structural(token: str) -> bool:
    if STRUCTURAL_TOKEN_EXT.search(token):
        return True
    if "/" not in token:
        return True
    return bool(STRUCTURAL_PREFIX.search(token))


def mask_structural_tokens(line: str) -> str:
    def replace(match: re.Match) -> str:
        token = match.group(0)
        if not token_looks_structural(token):
            return token
        claim_text = structural_token_claim_text(token)
        if claim_text:
            return claim_text
        return "<path>"

    return STRUCTURAL_TOKEN.sub(replace, line)


def is_operator_review_decision(line: str, start: int, end: int) -> bool:
    match_text = line[start:end]
    if re.search(r"\b(?:approved|certif(?:y|ies|ied|ication)|passes|passed)\b", match_text, re.IGNORECASE):
        return False
    local_context = line[max(0, start - 40) : min(len(line), end + 80)]
    if REVIEW_AS_APPROVAL_CLAIM.search(local_context):
        return False
    if not OPERATOR_REVIEW_DECISION.search(local_context):
        return False
    return not bool(NON_OPERATOR_REVIEW_CLAIM_CONTEXT.search(line))


def soft_wrap_is_candidate(first: str, second: str) -> bool:
    first = first.strip()
    second = second.strip()
    if not first or not second:
        return False
    if SOFT_WRAP_BOUNDARY.match(first) or SOFT_WRAP_BOUNDARY.match(second):
        return False
    if NEXT_SECTION_LABEL.match(second):
        return False
    return not bool(TERMINAL_PUNCTUATION.search(first))


def terminal_continuation_is_candidate(first: str, second: str) -> bool:
    first = first.strip()
    second = second.strip()
    if not first or not second:
        return False
    if not TERMINAL_PUNCTUATION.search(first):
        return False
    if SOFT_WRAP_BOUNDARY.match(second) or NEXT_SECTION_LABEL.match(second):
        return False
    return bool(LOWERCASE_START.match(second) or STATUS_CONTINUATION_START.match(second))


def can_join_claim_continuation(first: str, second: str) -> bool:
    return soft_wrap_is_candidate(first, second) or terminal_continuation_is_candidate(first, second)


def soft_wrap_spans(lines):
    for start in range(len(lines) - 1):
        joined = lines[start].strip()
        for end in range(start + 1, min(len(lines), start + MAX_SOFT_WRAP_LINES)):
            if not can_join_claim_continuation(lines[end - 1], lines[end]):
                break
            joined = f"{joined} {lines[end].strip()}"
            yield start, end, joined
        for end in range(start + 2, min(len(lines), start + MAX_SKIPPABLE_WRAP_SEPARATORS + 2)):
            separators = lines[start + 1 : end]
            if not all(SKIPPABLE_WRAP_SEPARATOR.match(line) for line in separators):
                break
            if can_join_claim_continuation(lines[start], lines[end]):
                joined = f"{lines[start].strip()} {lines[end].strip()}"
                yield start, end, joined


def claim_is_protected(line: str, start: int, end: int) -> bool:
    if match_has_inline_negation(line, start, end):
        return True
    prefix = line[:start]
    last_break = 0
    for match in CLAUSE_BREAK.finditer(prefix):
        if match.group(0) == ":":
            before = prefix[: match.start()].lower().rstrip()
            if re.search(r"\b(run or preserve|run canonical)$", before):
                continue
        last_break = match.end()
    same_clause_prefix = prefix[last_break:]
    contexts = list(PROTECTIVE_CONTEXT.finditer(same_clause_prefix))
    if not contexts:
        return False
    context_start = last_break + contexts[-1].start()
    if has_embedded_independent_status_assertion(line[context_start:end]):
        return False
    if has_independent_positive_after_separator(line, context_start, start, end):
        return False
    return True


def line_has_claim(line: str):
    scan_line = mask_structural_tokens(line)
    for label, pattern in CLAIM_PATTERNS:
        for match in pattern.finditer(scan_line):
            if label == "review/evidence certification claim" and is_operator_review_decision(
                scan_line, match.start(), match.end()
            ):
                continue
            if not claim_is_protected(scan_line, match.start(), match.end()):
                return label
    return None


def format_location(path: Path, source: str, start_line: int, end_line: int) -> str:
    if source == "body":
        if start_line == end_line:
            return f"{path}:{start_line}"
        return f"{path}:{start_line}-{end_line}"
    if start_line == end_line:
        return f"{path}:{source}:{start_line}"
    return f"{path}:{source}:{start_line}-{end_line}"


def scan_claims(path: Path, source: str, text: str, first_line: int, problems: list[str]) -> None:
    lines = text.splitlines()
    for offset, line in enumerate(lines):
        line_no = first_line + offset
        label = line_has_claim(line)
        if label:
            location = format_location(path, source, line_no, line_no)
            problems.append(f"{location}: prohibited {label}: {line.strip()}")
    for start, end, joined in soft_wrap_spans(lines):
        start_line = first_line + start
        end_line = first_line + end
        label = line_has_claim(joined)
        if label:
            location = format_location(path, source, start_line, end_line)
            problems.append(f"{location}: prohibited {label} across wrapped lines: {joined}")


paths = [Path(arg) for arg in sys.argv[1:]]
problems = []
checked = 0

for path in paths:
    if not path.exists():
        problems.append(f"{path}: file does not exist")
        continue
    if not path.is_file():
        problems.append(f"{path}: not a file")
        continue
    try:
        meta, raw_frontmatter, body = parse_frontmatter(path)
    except (OSError, yaml.YAMLError) as exc:
        problems.append(f"{path}: cannot parse goal-card frontmatter: {exc}")
        continue
    if not isinstance(meta, dict):
        problems.append(f"{path}: missing YAML frontmatter")
        continue
    checked += 1
    for key, expected in REQUIRED.items():
        if meta.get(key) != expected:
            problems.append(f"{path}: {key} must be exactly {expected!r}")
    extra_keys = sorted(str(key) for key in set(meta) - REQUIRED_KEYS)
    if extra_keys:
        problems.append(
            f"{path}: goal-card frontmatter may contain only required metadata keys; "
            f"unexpected key(s): {', '.join(extra_keys)}"
        )
    scan_claims(path, "frontmatter", raw_frontmatter, 2, problems)
    scan_claims(path, "body", body, 1, problems)

if problems:
    print("verify-goal-card: FAIL", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    raise SystemExit(1)

print(f"verify-goal-card: PASS ({checked} persisted goal card(s), lifecycle/evidence boundary intact)")
PY
