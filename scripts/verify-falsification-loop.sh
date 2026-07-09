#!/usr/bin/env bash
# verify-falsification-loop.sh — V2-I127 advisory falsification loop guard.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage:
  bash scripts/verify-falsification-loop.sh
  bash scripts/verify-falsification-loop.sh --manifest <path> [--stage bootstrap|post_board|rerun]
  bash scripts/verify-falsification-loop.sh --path <artifact.md> [...]

Without flags, runs bundled pass/fail fixture regressions under
examples/falsification-loop/.
USAGE
}

manifest=""
stage="post_board"
paths=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift || true
      [[ -n "${1:-}" ]] || { echo "verify-falsification-loop: missing value after --manifest" >&2; exit 64; }
      manifest="$1"
      ;;
    --stage)
      shift || true
      [[ -n "${1:-}" ]] || { echo "verify-falsification-loop: missing value after --stage" >&2; exit 64; }
      stage="$1"
      ;;
    --path)
      shift || true
      [[ -n "${1:-}" ]] || { echo "verify-falsification-loop: missing value after --path" >&2; exit 64; }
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

case "$stage" in
  bootstrap|post_board|rerun) ;;
  post-board) stage="post_board" ;;
  *) echo "verify-falsification-loop: unknown --stage '$stage'" >&2; exit 64 ;;
esac

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-falsification-loop: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-falsification-loop: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python_args=("$bundle" "$manifest" "$stage")
if [[ ${#paths[@]} -gt 0 ]]; then
  python_args+=("${paths[@]}")
fi

python3 - "${python_args[@]}" <<'PY'
from __future__ import annotations

from pathlib import Path
import re
import sys
from typing import Any

import yaml


BUNDLE = Path(sys.argv[1]).resolve()
manifest_arg = sys.argv[2].strip()
stage_arg = sys.argv[3].strip()
path_args = [Path(p) for p in sys.argv[4:]]

ALLOWED_KINDS = {
    "bootstrap-falsification-request",
    "post-board-falsification-request",
    "falsification-adjudication",
    "falsification-rerun-request",
}
REQUEST_KINDS = {
    "bootstrap": "bootstrap-falsification-request",
    "post_board": "post-board-falsification-request",
    "rerun": "falsification-rerun-request",
}
ALLOWED_DISPOSITIONS = {
    "accepted-blocker",
    "accepted-nonblocking",
    "rejected-not-reproducible",
    "rejected-invalid-invariant",
    "out-of-scope",
    "needs-more-evidence",
}
OPEN_STATUSES = {"open", "live", "unresolved", "pending", "todo", "blocked"}
EMPTY_VALUES = {"", "n/a", "na", "none", "-", "tbd", "todo"}

AUTHORITY_PATTERNS = [
    re.compile(r"\bfalsification(?:\s+review)?\s+(?:is\s+)?(?:approved|concurred|certified)\b", re.I),
    re.compile(r"\b(?:strict[-_ ]?p3|d\.?6|merge|release|lifecycle)\b.{0,80}\b(?:approved|certified|authorized|ready|complete|concurred)\b", re.I | re.S),
    re.compile(r"\b(?:approved|certified|authorized|ready|complete|concurred)\b.{0,80}\b(?:strict[-_ ]?p3|d\.?6|merge|release|lifecycle)\b", re.I | re.S),
    re.compile(r"\bcounts\s+as\s+(?:strict[-_ ]?p3|evidence|certification|approval)\b", re.I),
    re.compile(r"\b(?:creates|provides|grants)\s+(?:strict[-_ ]?p3\s+)?(?:evidence|approval|certification|merge\s+authority|release\s+authority)\b", re.I),
]
AUTHORITY_WORD_RE = re.compile(
    r"\b(?:approval|approved|concurrence|concurred|certification|certified|"
    r"evidence|authority|authorized|readiness|ready|complete)\b",
    re.I,
)
NEGATION_RE = re.compile(r"\b(?:not|never|without|does\s+not|do\s+not)\b", re.I)
NO_AUTHORITY_RE = re.compile(
    r"\bno\s+(?:(?:strict[-_ ]?p3|d\.?6|merge|release|lifecycle)\s+){0,3}"
    r"(?:approval|concurrence|certification|evidence|authority|readiness)\b",
    re.I,
)
NO_AUTHORITY_SUBJECT_RE = re.compile(
    r"\bno\s+(?:advisory\s+)?(?:falsification\s+review|review|artifact|"
    r"adjudication|request|rerun\s+request)\s+"
    r"(?:is|are|was|were|has\s+been|have\s+been|can\s+be|may\s+be)\s*$",
    re.I,
)
SENTENCE_BOUNDARY_RE = re.compile(r"(?:[.!?]\s+|\n+)")
CLAUSE_BOUNDARY_RE = re.compile(r"(?:[,;:|]|\bbut\b|\bhowever\b|\byet\b)", re.I)
NEGATION_LOOKBACK_CHARS = 64


def fail(message: str) -> None:
    raise SystemExit(f"verify-falsification-loop: FAILED — {message}")


def version_tuple(value: Any) -> tuple[int, int, int]:
    text = str(value or "0.0.0").strip().strip('"')
    parts = text.split(".")
    if len(parts) != 3:
        return (0, 0, 0)
    try:
        return tuple(int(p) for p in parts)  # type: ignore[return-value]
    except ValueError:
        return (0, 0, 0)


def load_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text()) or {}
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")
    except yaml.YAMLError as exc:
        fail(f"invalid YAML in {path}: {exc}")


def read_text(path: Path) -> str:
    try:
        return path.read_text()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def split_frontmatter(text: str, path: Path) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        fail(f"{path} missing YAML frontmatter")
    end = text.find("\n---", 4)
    if end < 0:
        fail(f"{path} missing closing YAML frontmatter delimiter")
    raw = text[4:end]
    body = text[end + len("\n---") :]
    try:
        meta = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        fail(f"{path} has invalid YAML frontmatter: {exc}")
    if not isinstance(meta, dict):
        fail(f"{path} frontmatter must be a mapping")
    return meta, body


def strip_fenced_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def containing_sentence(text: str, start: int, end: int) -> tuple[str, int]:
    sentence_start = 0
    for match in SENTENCE_BOUNDARY_RE.finditer(text, 0, start):
        sentence_start = match.end()
    next_boundary = SENTENCE_BOUNDARY_RE.search(text, end)
    sentence_end = next_boundary.start() if next_boundary else len(text)
    return text[sentence_start:sentence_end], sentence_start


def has_scoped_negation(prefix: str) -> bool:
    # Keep negation local to the authority word so one negated boundary clause
    # cannot mask a later positive approval/certification claim.
    scoped_prefix = prefix[-NEGATION_LOOKBACK_CHARS:]
    return bool(
        NEGATION_RE.search(scoped_prefix)
        or NO_AUTHORITY_RE.search(scoped_prefix)
        or NO_AUTHORITY_SUBJECT_RE.search(scoped_prefix)
    )


def is_negated_authority_claim(text: str, start: int, end: int) -> bool:
    sentence, sentence_start = containing_sentence(text, start, end)
    relative_start = start - sentence_start
    relative_end = end - sentence_start
    saw_authority_word = False
    for authority_word in AUTHORITY_WORD_RE.finditer(sentence):
        if authority_word.end() <= relative_start or authority_word.start() >= relative_end:
            continue
        saw_authority_word = True
        prefix = sentence[: authority_word.start()]
        clause_start = 0
        for boundary in CLAUSE_BOUNDARY_RE.finditer(prefix):
            clause_start = boundary.end()
        if not has_scoped_negation(prefix[clause_start:]):
            return False
    return saw_authority_word


def validate_boundary(meta: dict[str, Any], body: str, path: Path) -> list[str]:
    problems: list[str] = []
    if meta.get("lifecycle_effect") != "none":
        problems.append("frontmatter lifecycle_effect must be none")
    if meta.get("evidence_effect") != "none":
        problems.append("frontmatter evidence_effect must be none")
    if meta.get("strict_p3_evidence") is not False:
        problems.append("frontmatter strict_p3_evidence must be false")
    scan_text = strip_fenced_blocks(body)
    for pattern in AUTHORITY_PATTERNS:
        for match in pattern.finditer(scan_text):
            if is_negated_authority_claim(scan_text, match.start(), match.end()):
                continue
            snippet = " ".join(match.group(0).split())
            problems.append(f"forbidden approval/evidence authority claim: {snippet[:120]}")
            break
        if problems:
            break
    return problems


def validate_artifact(path: Path, expected_stage: str | None = None, expected_kind: str | None = None) -> list[str]:
    problems: list[str] = []
    text = read_text(path)
    meta, body = split_frontmatter(text, path)
    kind = str(meta.get("artifact_kind", "")).strip()
    stage = str(meta.get("stage", "")).strip()
    if kind not in ALLOWED_KINDS:
        problems.append(f"artifact_kind must be one of {sorted(ALLOWED_KINDS)}")
    if expected_kind and kind != expected_kind:
        problems.append(f"artifact_kind must be {expected_kind}")
    if stage not in {"bootstrap", "post_board", "rerun"}:
        problems.append("stage must be bootstrap, post_board, or rerun")
    if expected_stage and stage != expected_stage:
        problems.append(f"stage must be {expected_stage}")
    if "manifest_path" not in meta:
        problems.append("frontmatter must declare manifest_path")
    if not str(meta.get("status", "")).strip():
        problems.append("frontmatter must declare status")
    problems.extend(validate_boundary(meta, body, path))
    if kind == "falsification-adjudication":
        problems.extend(validate_adjudication_body(body, path))
    return problems


def normalize_table_cell(value: str) -> str:
    return re.sub(r"<br\s*/?>", "; ", value, flags=re.I).strip()


def parse_disposition_rows(body: str, path: Path) -> tuple[list[dict[str, str]], list[str]]:
    problems: list[str] = []
    if "## Finding dispositions" not in body:
        problems.append("missing ## Finding dispositions section")
        return [], problems
    section = body.split("## Finding dispositions", 1)[1]
    next_heading = re.search(r"\n##\s+", section)
    if next_heading:
        section = section[: next_heading.start()]
    table_lines = [line.strip() for line in section.splitlines() if line.strip().startswith("|")]
    if len(table_lines) < 2:
        problems.append("Finding dispositions section must include a markdown table")
        return [], problems
    headers = [h.strip().lower() for h in table_lines[0].strip("|").split("|")]
    required = ["finding id", "disposition", "status", "rationale", "evidence", "follow-up"]
    missing = [h for h in required if h not in headers]
    if missing:
        problems.append(f"Finding dispositions table missing columns: {', '.join(missing)}")
        return [], problems
    rows: list[dict[str, str]] = []
    for line in table_lines[2:]:
        cells = [normalize_table_cell(c) for c in line.strip("|").split("|")]
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        row = {headers[i]: cells[i] for i in range(len(headers))}
        rows.append(row)
    if not rows:
        problems.append("Finding dispositions table has no rows")
    return rows, problems


def nonempty(value: str) -> bool:
    return value.strip().lower() not in EMPTY_VALUES


def validate_adjudication_body(body: str, path: Path) -> list[str]:
    rows, problems = parse_disposition_rows(body, path)
    for idx, row in enumerate(rows, 1):
        finding_id = row.get("finding id", "").strip()
        disposition = row.get("disposition", "").strip()
        status = row.get("status", "").strip().lower()
        rationale = row.get("rationale", "")
        evidence = row.get("evidence", "")
        follow_up = row.get("follow-up", "")

        if not finding_id:
            problems.append(f"row {idx}: finding id is required")
        if disposition not in ALLOWED_DISPOSITIONS:
            problems.append(f"row {idx}: unknown disposition '{disposition}'")
            continue
        if status in OPEN_STATUSES or not status:
            problems.append(f"row {idx}: disposition {disposition} is still live ({status or 'missing status'})")

        if finding_id.lower() == "none":
            if disposition not in {"accepted-nonblocking", "out-of-scope"}:
                problems.append("row with finding id 'none' cannot carry blocker/rejected/evidence-needed disposition")
            if status not in {"closed", "clear", "not-falsified"}:
                problems.append("row with finding id 'none' must be closed/clear/not-falsified")
            continue

        if disposition == "accepted-blocker":
            if status != "closed":
                problems.append(f"row {idx}: accepted-blocker must be closed before D.6")
            if not nonempty(rationale) or not nonempty(evidence):
                problems.append(f"row {idx}: accepted-blocker requires rationale and closure evidence")
        elif disposition == "needs-more-evidence":
            if status != "closed":
                problems.append(f"row {idx}: needs-more-evidence must be closed with evidence before D.6")
            if not nonempty(rationale) or not nonempty(evidence):
                problems.append(f"row {idx}: needs-more-evidence requires rationale and evidence")
        elif disposition in {"rejected-not-reproducible", "rejected-invalid-invariant"}:
            if status not in {"closed", "rejected"}:
                problems.append(f"row {idx}: rejected finding must have status closed or rejected")
            if not nonempty(rationale) or not nonempty(evidence):
                problems.append(f"row {idx}: rejected finding requires counter-evidence or corrected-invariant rationale")
        elif disposition in {"accepted-nonblocking", "out-of-scope"}:
            if status not in {"closed", "deferred"}:
                problems.append(f"row {idx}: {disposition} must have status closed or deferred")
            if not nonempty(rationale) or not nonempty(follow_up):
                problems.append(f"row {idx}: {disposition} requires rationale and follow-up reference")
    return problems


def resolve_path(value: str, manifest_path: Path) -> Path:
    raw = Path(value)
    candidates = []
    if raw.is_absolute():
        candidates.append(raw)
    else:
        candidates.extend([
            manifest_path.parent / raw,
            BUNDLE / raw,
            Path.cwd() / raw,
        ])
    for candidate in candidates:
        if candidate.exists():
            return candidate.resolve()
    return candidates[0].resolve()


def validate_manifest(manifest_path: Path, stage: str) -> list[str]:
    problems: list[str] = []
    if not manifest_path.exists():
        fail(f"manifest not found: {manifest_path}")
    data = load_yaml(manifest_path)
    if not isinstance(data, dict):
        fail(f"manifest must be a mapping: {manifest_path}")
    manifest_version = version_tuple(data.get("manifest_version"))
    advisory = data.get("advisory_falsification") or {}
    if advisory and not isinstance(advisory, dict):
        return ["advisory_falsification must be a mapping"]
    stage_key = "post_board" if stage == "post_board" else stage
    stage_block = advisory.get(stage_key) or {}
    if stage_block and not isinstance(stage_block, dict):
        return [f"advisory_falsification.{stage_key} must be a mapping"]

    required = False
    if stage == "post_board" and manifest_version >= (2, 1, 0):
        required = True
    if bool(stage_block.get("required")):
        required = True
    if stage == "bootstrap" and not required:
        return []

    if not required:
        return []
    if not stage_block:
        return [f"advisory_falsification.{stage_key} is required for this manifest/stage"]

    request_path_text = str(stage_block.get("request_path") or "").strip()
    adjudication_path_text = str(stage_block.get("adjudication_path") or "").strip()
    if not request_path_text:
        problems.append(f"advisory_falsification.{stage_key}.request_path is required")
    if not adjudication_path_text:
        problems.append(f"advisory_falsification.{stage_key}.adjudication_path is required")
    if problems:
        return problems

    request_path = resolve_path(request_path_text, manifest_path)
    adjudication_path = resolve_path(adjudication_path_text, manifest_path)
    if not request_path.exists():
        problems.append(f"request artifact not found: {request_path}")
    else:
        problems.extend(f"{request_path}: {p}" for p in validate_artifact(request_path, expected_stage=stage, expected_kind=REQUEST_KINDS[stage]))
    if not adjudication_path.exists():
        problems.append(f"adjudication artifact not found: {adjudication_path}")
    else:
        problems.extend(f"{adjudication_path}: {p}" for p in validate_artifact(adjudication_path, expected_stage=stage, expected_kind="falsification-adjudication"))
    return problems


def run_bundle_fixtures() -> None:
    pass_dir = BUNDLE / "examples" / "falsification-loop" / "pass"
    fail_dir = BUNDLE / "examples" / "falsification-loop" / "fail"
    manifest_path = pass_dir / "manifest-v210-clear.yaml"
    missing = [p for p in [pass_dir, fail_dir, manifest_path] if not p.exists()]
    if missing:
        fail("fixture files missing: " + ", ".join(str(p) for p in missing))

    problems = validate_manifest(manifest_path.resolve(), "post_board")
    if problems:
        fail(f"pass fixture manifest failed:\n  " + "\n  ".join(problems))

    pass_artifacts = sorted(pass_dir.glob("request-*.md")) + sorted(pass_dir.glob("adjudication-*.md"))
    for path in pass_artifacts:
        problems = validate_artifact(path.resolve())
        if problems:
            fail(f"pass fixture {path} failed:\n  " + "\n  ".join(problems))

    fail_seen = 0
    for path in sorted(fail_dir.glob("*.md")):
        problems = validate_artifact(path.resolve())
        if not problems:
            fail(f"fail fixture unexpectedly passed: {path}")
        fail_seen += 1
    if fail_seen == 0:
        fail("no fail fixtures found")
    print(f"verify-falsification-loop: OK (bundle fixtures: {len(pass_artifacts)} pass artifacts, {fail_seen} fail artifacts)")


if manifest_arg:
    problems = validate_manifest(Path(manifest_arg).resolve(), stage_arg)
    if problems:
        fail("\n  " + "\n  ".join(problems))
    print(f"verify-falsification-loop: OK ({manifest_arg}, stage={stage_arg})")
elif path_args:
    all_problems: list[str] = []
    for path in path_args:
        all_problems.extend(f"{path}: {p}" for p in validate_artifact(path.resolve()))
    if all_problems:
        fail("\n  " + "\n  ".join(all_problems))
    print(f"verify-falsification-loop: OK ({len(path_args)} artifact(s))")
else:
    run_bundle_fixtures()
PY
