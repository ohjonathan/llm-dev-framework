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


class UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys instead of last-wins."""


def construct_unique_mapping(loader, node, deep=False):
    loader.flatten_mapping(node)
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.YAMLError(f"duplicate YAML key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    construct_unique_mapping,
)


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
ALLOWED_STATUSES_BY_KIND = {
    "bootstrap-falsification-request": {"ready"},
    "post-board-falsification-request": {"ready"},
    "falsification-rerun-request": {"ready"},
    # Draft adjudications are permitted while an advisory finding is being
    # dispositioned; only the lifecycle manifest gate requires its final form.
    "falsification-adjudication": {"draft", "closed"},
}


def fail(message: str) -> None:
    raise SystemExit(f"verify-falsification-loop: FAILED — {message}")


class FrontmatterParseError(ValueError):
    pass


def load_authority_matcher():
    helper_dir = BUNDLE / "scripts" / "_lib"
    if not helper_dir.is_dir():
        fail(f"shared authority helper directory is missing: {helper_dir}")
    sys.path.insert(0, str(BUNDLE))
    try:
        from scripts._lib.falsification_authority import find_positive_authority_claims
    except ImportError as exc:
        fail(f"cannot import shared authority helper: {exc}")
    return find_positive_authority_claims


find_positive_authority_claims = load_authority_matcher()


STRICT_MANIFEST_VERSION_RE = re.compile(
    r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
)


def version_tuple(value: Any) -> tuple[int, int, int] | None:
    """Parse only an exact ``X.Y.Z`` manifest version.

    A malformed version must not silently look like a legacy pre-v2.1 manifest
    and bypass a required post-board falsification loop.
    """
    if not isinstance(value, str):
        return None
    match = STRICT_MANIFEST_VERSION_RE.fullmatch(value)
    if match is None:
        return None
    return tuple(int(part) for part in match.groups())


def load_yaml(path: Path) -> Any:
    try:
        return yaml.load(path.read_text(), Loader=UniqueKeySafeLoader) or {}
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")
    except yaml.YAMLError as exc:
        fail(f"invalid YAML in {path}: {exc}")


def read_text(path: Path) -> str:
    try:
        return path.read_text()
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def split_frontmatter(text: str, path: Path) -> tuple[dict[str, Any], str, str]:
    if not text.startswith("---\n"):
        raise FrontmatterParseError(f"{path} missing YAML frontmatter")
    end = text.find("\n---", 4)
    if end < 0:
        raise FrontmatterParseError(f"{path} missing closing YAML frontmatter delimiter")
    raw = text[4:end]
    body = text[end + len("\n---") :]
    try:
        meta = yaml.load(raw, Loader=UniqueKeySafeLoader) or {}
    except yaml.YAMLError as exc:
        raise FrontmatterParseError(f"{path} has invalid YAML frontmatter: {exc}") from exc
    if not isinstance(meta, dict):
        raise FrontmatterParseError(f"{path} frontmatter must be a mapping")
    return meta, body, raw


CANONICAL_REQUEST_STANCE_BLOCK = """## Stance

```text
STANCE:
· Falsify, don't confirm. Assume a 3-family board already approved this and
  still missed something. Find it.
· Don't trust the description's claims. Re-derive the key invariant, try to break it.
· A finding needs a runnable repro (or the exact command you'd run).
  No repro = not a finding.
· Output: what you attacked + verdict + repro. Terse.
```
"""


def strip_exact_canonical_request_stance(text: str) -> str:
    """Exclude only the frozen request stance, never an arbitrary code fence.

    The charter deliberately says to assume a board already approved the
    subject so the falsifier attacks it rather than confirms it.  That exact,
    frozen stance is instruction text, not an authority assertion.  Any
    altered stance or every other fenced block remains boundary-scanned.
    """

    return text.replace(CANONICAL_REQUEST_STANCE_BLOCK, "")


def iter_metadata_strings(value: Any):
    """Yield decoded metadata keys and string leaves without cross-field joins."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            if isinstance(key, str):
                yield key
                if isinstance(child, (str, int, float, bool)) or child is None:
                    yield f"{key}: {child}"
            yield from iter_metadata_strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_metadata_strings(child)


def iter_metadata_key_value_texts(value: Any, path: tuple[str, ...] = ()):
    """Yield scalar metadata claims with their containing path segments."""
    if isinstance(value, dict):
        for key, child in value.items():
            key_text = str(key)
            next_path = (*path, key_text)
            if isinstance(child, (str, int, float, bool)) or child is None:
                normalized_path = re.sub(r"[\W_]+", " ", " ".join(next_path)).strip()
                child_text = str(child)
                yield f"{normalized_path}: {child_text}"
                # A scalar nested under `approval`, such as
                # `approval: {status: granted}`, is still an authority claim.
                # These pairs stay on one ancestor-to-leaf path and never join
                # independent metadata fields.
                for path_key in next_path:
                    normalized_key = re.sub(r"[\W_]+", " ", path_key).strip()
                    yield f"{normalized_key}: {child_text}"
            yield from iter_metadata_key_value_texts(child, next_path)
    elif isinstance(value, list):
        for child in value:
            yield from iter_metadata_key_value_texts(child, path)


def validate_boundary(
    meta: dict[str, Any], body: str, raw_frontmatter: str, path: Path
) -> list[str]:
    problems: list[str] = []
    if meta.get("lifecycle_effect") != "none":
        problems.append("frontmatter lifecycle_effect must be none")
    if meta.get("evidence_effect") != "none":
        problems.append("frontmatter evidence_effect must be none")
    if meta.get("strict_p3_evidence") is not False:
        problems.append("frontmatter strict_p3_evidence must be false")
    metadata_claims: list[str] = []
    for metadata_text in iter_metadata_strings(meta):
        for claim in find_positive_authority_claims(metadata_text):
            if claim not in metadata_claims:
                metadata_claims.append(claim)
    for metadata_text in iter_metadata_key_value_texts(meta):
        for claim in find_positive_authority_claims(metadata_text):
            if claim not in metadata_claims:
                metadata_claims.append(claim)
    if metadata_claims:
        problems.append(
            "forbidden approval/evidence authority claim in frontmatter: "
            f"{metadata_claims[0][:120]}"
        )
    raw_frontmatter_claims = find_positive_authority_claims(raw_frontmatter)
    if raw_frontmatter_claims:
        problems.append(
            "forbidden approval/evidence authority claim in raw frontmatter: "
            f"{raw_frontmatter_claims[0][:120]}"
        )
    kind = str(meta.get("artifact_kind", "")).strip()
    scan_text = (
        strip_exact_canonical_request_stance(body)
        if kind in REQUEST_KINDS.values()
        else body
    )
    claims = find_positive_authority_claims(scan_text)
    if claims:
        problems.append(f"forbidden approval/evidence authority claim: {claims[0][:120]}")
    return problems


def validate_artifact(path: Path, expected_stage: str | None = None, expected_kind: str | None = None) -> list[str]:
    problems: list[str] = []
    text = read_text(path)
    try:
        meta, body, raw_frontmatter = split_frontmatter(text, path)
    except FrontmatterParseError as exc:
        return [str(exc)]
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
    status = str(meta.get("status", "")).strip().lower()
    if not status:
        problems.append("frontmatter must declare status")
    elif kind in ALLOWED_STATUSES_BY_KIND and status not in ALLOWED_STATUSES_BY_KIND[kind]:
        problems.append(
            f"frontmatter status must be one of {sorted(ALLOWED_STATUSES_BY_KIND[kind])} for {kind}"
        )
    problems.extend(validate_boundary(meta, body, raw_frontmatter, path))
    if kind == "falsification-adjudication":
        problems.extend(validate_adjudication_body(body, path, draft=status == "draft"))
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


def validate_adjudication_body(body: str, path: Path, *, draft: bool = False) -> list[str]:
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
        if not status:
            problems.append(f"row {idx}: disposition {disposition} is still live ({status or 'missing status'})")

        if finding_id.lower() == "none" and disposition not in {"accepted-nonblocking", "out-of-scope"}:
            problems.append("row with finding id 'none' cannot carry blocker/rejected/evidence-needed disposition")

        if draft:
            # A standalone draft may retain open findings while they are being
            # dispositioned. It still needs an accountable rationale and a
            # next step where the disposition is advisory/nonblocking.
            if not nonempty(rationale):
                problems.append(f"row {idx}: draft adjudication requires rationale")
            if disposition in {"accepted-nonblocking", "out-of-scope", "needs-more-evidence"} and not nonempty(follow_up):
                problems.append(f"row {idx}: draft {disposition} requires follow-up")
            continue

        if status in OPEN_STATUSES:
            problems.append(f"row {idx}: disposition {disposition} is still live ({status})")

        if finding_id.lower() == "none":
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
    if manifest_version is None:
        return ["manifest_version must be an exact X.Y.Z semantic version"]
    advisory = data.get("advisory_falsification") or {}
    if advisory and not isinstance(advisory, dict):
        return ["advisory_falsification must be a mapping"]
    stage_key = "post_board" if stage == "post_board" else stage
    stage_block = advisory.get(stage_key) or {}
    if stage_block and not isinstance(stage_block, dict):
        return [f"advisory_falsification.{stage_key} must be a mapping"]

    if "required" in stage_block and not isinstance(stage_block["required"], bool):
        return [f"advisory_falsification.{stage_key}.required must be boolean"]

    required = False
    if stage == "post_board" and manifest_version >= (2, 1, 0):
        required = True
    if stage_block.get("required") is True:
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
        try:
            adjudication_meta, _body, _raw = split_frontmatter(read_text(adjudication_path), adjudication_path)
        except FrontmatterParseError:
            adjudication_meta = {}
        if str(adjudication_meta.get("status", "")).strip().lower() != "closed":
            problems.append(f"{adjudication_path}: required manifest adjudication must be closed")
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
    for path in sorted(fail_dir.glob("manifest-*.yaml")):
        problems = validate_manifest(path.resolve(), "post_board")
        if not problems:
            fail(f"fail manifest unexpectedly passed: {path}")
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
