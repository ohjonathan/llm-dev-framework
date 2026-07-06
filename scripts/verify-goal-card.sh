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
import unicodedata

import yaml


EXPECTED_FRONTMATTER = [
    "goal_card_version: 1",
    "lifecycle_effect: none",
    "evidence_effect: none",
    "operator_owned: true",
]
EXPECTED_META = {
    "goal_card_version": 1,
    "lifecycle_effect": "none",
    "evidence_effect": "none",
    "operator_owned": True,
}
EXPECTED_LABELS = [
    "Objective",
    "Context",
    "Read first",
    "Hard boundaries",
    "Done when",
    "Halt/surface",
]
HARD_BOUNDARIES = (
    "Goal cards are operator-owned launch aids only. Do not treat goal-mode "
    "status as evidence, do not create receipts or lifecycle artifacts from "
    "this card, and never claim review certification, D.6 approval, merge "
    "readiness, or release authority from it."
)
OPERATOR_FIELDS = [
    "Objective",
    "Context",
    "Read first",
    "Done when",
    "Halt/surface",
]
KNOWN_LABEL_RE = re.compile(
    r"^(?P<prefix>/goal\s+)?(?P<label>Objective|Context|Read first|Hard boundaries|Done when|Halt/surface):(?P<rest>.*)$"
)
GENERIC_LABEL_RE = re.compile(r"^(?:/goal\s+)?[A-Za-z][A-Za-z0-9 /_-]{0,40}:")
STRUCTURAL_TOKEN = re.compile(
    r"(?:(?<=^)|(?<=[\s=]))(?:[A-Za-z0-9_.-]+/)[^\s,;:)]*|"
    r"\b[\w.-]+\.(?:md|markdown|yaml|yml|sh|py|json|txt)\b",
    re.IGNORECASE,
)
STRUCTURAL_TOKEN_EXT = re.compile(
    r"\.(?:md|markdown|yaml|yml|sh|py|json|txt)$",
    re.IGNORECASE,
)
STRUCTURAL_PREFIX = re.compile(
    r"^(?:\.{1,2}/|/|"
    r"(?:docs|scripts|examples|templates|manifest|manifests|review-board|"
    r"review_board|receipts|artifacts|\.llm-dev|tests|test|fixtures)/)",
    re.IGNORECASE,
)
TARGETS = [
    ("review",),
    ("evidence",),
    ("strict", "p3"),
    ("d", "6"),
    ("merge",),
    ("release",),
    ("lifecycle",),
    ("receipt",),
    ("receipts",),
    ("gate",),
    ("verdict",),
    ("authority",),
    ("worker",),
    ("orchestrator",),
    ("goal", "complete"),
]
STATUSES = [
    ("ready",),
    ("readiness",),
    ("approved",),
    ("approval",),
    ("authorized",),
    ("clear",),
    ("clearance",),
    ("complete",),
    ("review", "complete"),
    ("reviewcomplete",),
    ("certified",),
    ("certify",),
    ("certification",),
    ("passes",),
    ("passed",),
    ("have",),
    ("has",),
    ("had",),
    ("grant",),
    ("grants",),
    ("confer",),
    ("confers",),
    ("possess",),
    ("possesses",),
    ("assign",),
    ("assigned",),
]


def words_for(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKC", text).lower()
    normalized = re.sub(r"(?<=\w)[_./-](?=\w)", " ", normalized)
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized)
    return normalized.split()


def phrase_present(words: list[str], phrase: tuple[str, ...]) -> bool:
    if not phrase or len(phrase) > len(words):
        return False
    for idx in range(0, len(words) - len(phrase) + 1):
        if tuple(words[idx : idx + len(phrase)]) == phrase:
            return True
    return False


def claim_hits_for_words(words: list[str]) -> tuple[list[str], list[str]]:
    target_hits = [" ".join(phrase) for phrase in TARGETS if phrase_present(words, phrase)]
    status_hits = [" ".join(phrase) for phrase in STATUSES if phrase_present(words, phrase)]
    return target_hits, status_hits


def structural_token_claim_text(token: str) -> str:
    basename = token.rsplit("/", 1)[-1]
    stem = STRUCTURAL_TOKEN_EXT.sub("", basename)
    words = words_for(stem)
    targets, statuses = claim_hits_for_words(words)
    if targets and statuses:
        return " ".join(words)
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


def parse_document(path: Path, problems: list[str]):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        problems.append(f"{path}: missing opening YAML frontmatter fence on line 1")
        return None
    closing = None
    for idx in range(1, len(lines)):
        if lines[idx] == "---":
            closing = idx
            break
    if closing is None:
        problems.append(f"{path}: missing closing YAML frontmatter fence")
        return None

    raw_frontmatter_lines = lines[1:closing]
    if any("#" in line for line in raw_frontmatter_lines):
        problems.append(f"{path}: goal-card frontmatter must not contain comments")
    if raw_frontmatter_lines != EXPECTED_FRONTMATTER:
        problems.append(f"{path}: goal-card frontmatter must be exactly the canonical four-line metadata block")
    try:
        meta = yaml.safe_load("\n".join(raw_frontmatter_lines)) or {}
    except yaml.YAMLError as exc:
        problems.append(f"{path}: cannot parse goal-card frontmatter: {exc}")
        meta = None
    if meta != EXPECTED_META:
        problems.append(f"{path}: parsed goal-card frontmatter does not match required metadata")

    body_lines = lines[closing + 1 :]
    return parse_body(path, body_lines, closing + 2, problems)


def parse_body(path: Path, lines: list[str], first_line: int, problems: list[str]):
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines) or lines[idx].strip() != "# Goal Card":
        problems.append(f"{path}:{first_line + idx}: body must start with '# Goal Card'")
        return None
    idx += 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1

    fields: dict[str, str] = {}
    order: list[str] = []
    current_label = None
    current_parts: list[str] = []
    current_line = None

    def finish_current():
        nonlocal current_label, current_parts, current_line
        if current_label is None:
            return
        fields[current_label] = "\n".join(current_parts).strip()
        current_label = None
        current_parts = []
        current_line = None

    for rel_idx in range(idx, len(lines)):
        line = lines[rel_idx]
        line_no = first_line + rel_idx
        known = KNOWN_LABEL_RE.match(line)
        generic = GENERIC_LABEL_RE.match(line)
        if known:
            finish_current()
            label = known.group("label")
            prefix = known.group("prefix")
            if prefix and (label != "Objective" or order):
                problems.append(f"{path}:{line_no}: /goal wrapper is only allowed before the Objective label")
            order.append(label)
            if len(order) > len(EXPECTED_LABELS) or label != EXPECTED_LABELS[len(order) - 1]:
                expected = EXPECTED_LABELS[len(order) - 1] if len(order) <= len(EXPECTED_LABELS) else "<end>"
                problems.append(f"{path}:{line_no}: unexpected goal-card label {label!r}; expected {expected!r}")
            if order.count(label) > 1:
                problems.append(f"{path}:{line_no}: duplicate goal-card label {label!r}")
            current_label = label
            current_line = line_no
            current_parts = [known.group("rest").lstrip()]
            continue
        if generic:
            problems.append(f"{path}:{line_no}: unknown goal-card label or field: {line.strip()}")
            continue
        if current_label is None:
            if line.strip():
                problems.append(f"{path}:{line_no}: stray text before first goal-card label: {line.strip()}")
            continue
        if line.startswith("#"):
            problems.append(f"{path}:{line_no}: unexpected markdown section inside {current_label!r}")
        current_parts.append(line)
    finish_current()

    if order != EXPECTED_LABELS:
        problems.append(f"{path}: goal-card labels must appear exactly once in canonical order: {', '.join(EXPECTED_LABELS)}")
    missing = [label for label in EXPECTED_LABELS if label not in fields]
    if missing:
        problems.append(f"{path}: missing goal-card label(s): {', '.join(missing)}")
    if fields.get("Hard boundaries", "").strip() != HARD_BOUNDARIES:
        problems.append(f"{path}: Hard boundaries section must match the framework template byte-for-byte")
    return fields


def scan_operator_field(path: Path, label: str, content: str, warnings: list[str]) -> None:
    masked = mask_structural_tokens(content)
    words = words_for(masked)
    targets, statuses = claim_hits_for_words(words)
    if targets and statuses:
        warnings.append(
            f"{path}: {label}: advisory goal-card claim terms target={targets[0]!r} status={statuses[0]!r}"
        )


paths = [Path(arg) for arg in sys.argv[1:]]
problems = []
warnings = []
checked = 0

for path in paths:
    if not path.exists():
        problems.append(f"{path}: file does not exist")
        continue
    if not path.is_file():
        problems.append(f"{path}: not a file")
        continue
    try:
        fields = parse_document(path, problems)
    except OSError as exc:
        problems.append(f"{path}: cannot read goal card: {exc}")
        continue
    if fields is None:
        continue
    checked += 1
    for label in OPERATOR_FIELDS:
        scan_operator_field(path, label, fields.get(label, ""), warnings)

if problems:
    print("verify-goal-card: FAIL", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    raise SystemExit(1)

for warning in warnings:
    print(f"verify-goal-card: WARN {warning}", file=sys.stderr)

suffix = "" if not warnings else f", {len(warnings)} advisory warning(s)"
print(f"verify-goal-card: PASS ({checked} persisted goal card(s), structured boundary intact{suffix})")
PY
