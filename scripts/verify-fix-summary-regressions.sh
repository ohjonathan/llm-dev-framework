#!/usr/bin/env bash
# verify-fix-summary-regressions.sh — EH-15-A D.4 regression coverage gate.
#
# Validates the Template-14 "Regression Coverage (EH-15-A)" section:
#   * code rows must name repo-relative fixture paths that exist and are
#     registered in the scripts/verify-all.sh regression-fixture registry;
#   * non-code rows may use only the exact prose escape hatch
#     "no fixture — documented";
#   * non-code rows are rejected when their cited D.4 commit touches code.
#
# With explicit summary paths, the section is required.
# With --manifest, the manifest's artifacts.fix_summary path is checked.
# For manifest_version >= 2.0.0, the section is required when that fix
# summary exists; older manifests remain forward-compatible and are skipped
# unless they already contain the EH-15-A section.
# With no paths, committed review-board D.4 summaries are scanned
# content-first: historical summaries without the EH-15-A section are skipped.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-fix-summary-regressions.sh [--manifest <path>] [fix-summary.md ...]

Validates EH-15-A Regression Coverage rows in D.4 fix summaries.
USAGE
}

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

manifest_path=""
paths=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest_path="${1:-}"
      [[ -n "$manifest_path" ]] || { echo "verify-fix-summary-regressions: missing path after --manifest" >&2; exit 64; }
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      echo "verify-fix-summary-regressions: unknown flag: $1" >&2
      usage >&2
      exit 64
      ;;
    *)
      paths+=("$1")
      ;;
  esac
  shift || true
done

if [[ -n "$manifest_path" && ${#paths[@]} -gt 0 ]]; then
  echo "verify-fix-summary-regressions: pass either --manifest or explicit summaries, not both" >&2
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-fix-summary-regressions: SKIP (python3 missing)" >&2
  exit 2
fi

python_args=("$bundle" "$manifest_path")
if [[ ${#paths[@]} -gt 0 ]]; then
  python_args+=("${paths[@]}")
fi

python3 - "${python_args[@]}" <<'PY'
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("verify-fix-summary-regressions: SKIP (pyyaml missing)", file=sys.stderr)
    sys.exit(2)

BUNDLE = Path(sys.argv[1]).resolve()
MANIFEST = sys.argv[2]
EXPLICIT = [Path(p) for p in sys.argv[3:]]
SECTION = "Regression Coverage (EH-15-A)"
ESCAPE = "no fixture — documented"
VERIFY_ALL = BUNDLE / "scripts" / "verify-all.sh"
REGISTRY_ARRAY = "eh15a_regression_fixtures"
RUNNABLE_FIXTURE_KINDS = {"shell"}
_REGISTERED_FIXTURE_REFS = None


def rel_display(path):
    try:
        return str(path.resolve().relative_to(BUNDLE))
    except ValueError:
        return str(path)


def version_tuple(value):
    parts = []
    for piece in str(value or "0").strip().strip('"').split("."):
        try:
            parts.append(int(piece))
        except ValueError:
            parts.append(0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def split_row(line):
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return []
    return [cell.strip() for cell in line.strip("|").split("|")]


def is_separator(line):
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c.strip()) for c in cells)


def parse_table(lines):
    for i, line in enumerate(lines):
        headers = split_row(line)
        if not headers or i + 1 >= len(lines) or not is_separator(lines[i + 1]):
            continue
        rows = []
        for body in lines[i + 2:]:
            if not body.strip().startswith("|"):
                break
            cells = split_row(body)
            if cells:
                rows.append(cells)
        return headers, rows
    return [], []


def section_lines(text, title):
    lines = text.splitlines()
    header = f"## {title}"
    start = None
    for i, line in enumerate(lines):
        if line.strip() == header:
            start = i + 1
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break
    return lines[start:end]


def frontmatter(text):
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    try:
        doc = yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError:
        return {}
    return doc if isinstance(doc, dict) else {}


def repo_path(value, base=None):
    p = Path(value)
    if p.is_absolute():
        return p.resolve()
    bases = []
    if base is not None:
        bases.append(base)
    bases.append(BUNDLE)
    for candidate_base in bases:
        candidate = (candidate_base / p).resolve()
        if candidate.exists():
            return candidate
    return (bases[-1] / p).resolve()


def registered_fixture_refs():
    global _REGISTERED_FIXTURE_REFS
    if _REGISTERED_FIXTURE_REFS is not None:
        return _REGISTERED_FIXTURE_REFS

    text = VERIFY_ALL.read_text(encoding="utf-8")
    match = re.search(
        rf"(?ms)^\s*{re.escape(REGISTRY_ARRAY)}=\(\s*\n(?P<body>.*?)^\s*\)",
        text,
    )
    if not match:
        _REGISTERED_FIXTURE_REFS = {}, [f"missing {REGISTRY_ARRAY} array in scripts/verify-all.sh"]
        return _REGISTERED_FIXTURE_REFS

    refs = {}
    problems = []
    for line_no, raw in enumerate(match.group("body").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        quoted = re.match(r"""^(['"])(?P<entry>.*?)\1(?:\s*(?:#.*)?)?$""", line)
        if not quoted:
            problems.append(f"{REGISTRY_ARRAY} entry line {line_no} is not a single quoted literal")
            continue
        entry = quoted.group("entry")
        fields = [field.strip() for field in entry.split("|")]
        ref = fields[0] if fields else ""
        kind = fields[1] if len(fields) > 1 else ""
        if not ref:
            problems.append(f"{REGISTRY_ARRAY} entry line {line_no} has an empty fixture ref")
            continue
        if not kind:
            problems.append(f"{REGISTRY_ARRAY} entry {ref!r} has no fixture kind")
            continue
        if ref.startswith("/") or ".." in Path(ref).parts:
            problems.append(f"{REGISTRY_ARRAY} entry {ref!r} must be repo-relative and non-escaping")
            continue
        if ref in refs:
            problems.append(f"{REGISTRY_ARRAY} lists duplicate fixture ref {ref!r}")
            continue
        refs[ref] = kind

    _REGISTERED_FIXTURE_REFS = refs, problems
    return _REGISTERED_FIXTURE_REFS


def verify_all_registers(ref):
    refs, registry_problems = registered_fixture_refs()
    if registry_problems:
        return False, "; ".join(registry_problems), ""
    if ref not in refs:
        return False, f"not listed in {REGISTRY_ARRAY}", ""
    return True, "", refs[ref]


def parse_fixture_refs(value):
    cleaned = value.replace("<br>", ",").replace("<br/>", ",").replace("<br />", ",")
    refs = []
    for part in re.split(r"[,;]", cleaned):
        ref = part.strip().strip("`").strip()
        if ref:
            refs.append(ref)
    return refs


def is_prose_path(path):
    return Path(path).suffix.lower() in {".md", ".markdown", ".txt", ".rst", ".adoc"}


def git_commit_paths(sha):
    proc = subprocess.run(
        ["git", "-C", str(BUNDLE), "diff-tree", "--no-commit-id", "--name-only", "-r", sha],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None, proc.stderr.strip() or proc.stdout.strip()
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()], ""


def commit_rows(text):
    lines = section_lines(text, "Commits")
    if lines is None:
        return []
    headers, rows = parse_table(lines)
    lower = [h.lower() for h in headers]
    if "sha" not in lower or "blocker addressed" not in lower:
        return []
    sha_i = lower.index("sha")
    blocker_i = lower.index("blocker addressed")
    out = []
    for row in rows:
        if len(row) <= max(sha_i, blocker_i):
            continue
        sha = row[sha_i].strip().strip("`")
        blocker = row[blocker_i].strip()
        if sha and not sha.startswith("<"):
            out.append((sha, blocker))
    return out


def validate_summary(path, require_section):
    path = path.resolve()
    text = path.read_text(encoding="utf-8")
    lines = section_lines(text, SECTION)
    if lines is None:
        if require_section:
            return [f"{rel_display(path)}: missing required '## {SECTION}' section"]
        print(f"verify-fix-summary-regressions: SKIP {rel_display(path)} (no EH-15-A section)")
        return []

    headers, rows = parse_table(lines)
    lower = [h.lower() for h in headers]
    required = ["finding id", "change class", "regression"]
    missing = [h for h in required if h not in lower]
    problems = []
    if missing:
        return [f"{rel_display(path)}: Regression Coverage table missing column(s): {missing}"]
    if not rows:
        return [f"{rel_display(path)}: Regression Coverage table has no data rows"]

    idx = {name: lower.index(name) for name in required}
    commits = commit_rows(text)

    for row_no, row in enumerate(rows, start=1):
        if len(row) <= max(idx.values()):
            problems.append(f"{rel_display(path)}: Regression Coverage row {row_no} has too few cells")
            continue
        finding = row[idx["finding id"]].strip().strip("`")
        klass = row[idx["change class"]].strip().lower()
        regression = row[idx["regression"]].strip()
        if klass not in {"code", "non-code"}:
            problems.append(
                f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                f"Change class must be exactly 'code' or 'non-code' (got {klass!r})"
            )
            continue
        if klass == "code":
            if regression == ESCAPE:
                problems.append(
                    f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                    "code fixes must name exercised fixture path(s), not the prose escape hatch"
                )
                continue
            refs = parse_fixture_refs(regression)
            if not refs:
                problems.append(
                    f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                    "Regression must name at least one repo-relative fixture path"
                )
                continue
            for ref in refs:
                if ref.startswith("/") or ".." in Path(ref).parts:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"fixture ref {ref!r} must be repo-relative and must not escape the repo"
                    )
                    continue
                fixture = (BUNDLE / ref).resolve()
                try:
                    fixture.relative_to(BUNDLE)
                except ValueError:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"fixture ref {ref!r} escapes the repo"
                    )
                    continue
                if not fixture.is_file():
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"fixture {ref!r} does not exist"
                    )
                registered, detail, kind = verify_all_registers(ref)
                if not registered:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"fixture {ref!r} is not registered as an exercised regression fixture "
                        f"in scripts/verify-all.sh ({detail})"
                    )
                    continue
                if kind not in RUNNABLE_FIXTURE_KINDS or is_prose_path(ref):
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"code fixes must name a runnable regression fixture, not {kind!r} "
                        f"fixture {ref!r}"
                    )
        else:
            if regression != ESCAPE:
                problems.append(
                    f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                    f"non-code fixes must use exactly {ESCAPE!r}"
                )
                continue
            matching = [(sha, blocker) for sha, blocker in commits if finding and finding in blocker]
            if not matching:
                problems.append(
                    f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                    "non-code escape hatch requires a matching row in ## Commits"
                )
                continue
            for sha, _blocker in matching:
                changed, err = git_commit_paths(sha)
                if changed is None:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"cannot inspect commit {sha!r}: {err}"
                    )
                    continue
                code_paths = [p for p in changed if not is_prose_path(p)]
                if code_paths:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"non-code escape hatch contradicted by code/config path(s) in {sha}: "
                        + ", ".join(code_paths)
                    )

    if problems:
        return problems
    print(f"verify-fix-summary-regressions: OK {rel_display(path)}")
    return []


def manifest_fix_summary(manifest_path):
    mpath = repo_path(manifest_path)
    if not mpath.is_file():
        print(f"verify-fix-summary-regressions: manifest not found: {manifest_path}", file=sys.stderr)
        sys.exit(2)
    try:
        manifest = yaml.safe_load(mpath.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        print(f"verify-fix-summary-regressions: cannot parse manifest {manifest_path}: {exc}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(manifest, dict):
        print(f"verify-fix-summary-regressions: manifest is not a mapping: {manifest_path}", file=sys.stderr)
        sys.exit(2)
    artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), dict) else {}
    fix = artifacts.get("fix_summary")
    if not isinstance(fix, str) or not fix.strip():
        print("verify-fix-summary-regressions: OK (manifest has no artifacts.fix_summary path)")
        return None, False
    fpath = repo_path(fix, mpath.parent)
    require = version_tuple(manifest.get("manifest_version")) >= (2, 0, 0)
    return fpath, require


targets = []
require_by_path = {}
if MANIFEST:
    fpath, require = manifest_fix_summary(MANIFEST)
    if fpath is None:
        print("verify-fix-summary-regressions: OK")
        sys.exit(0)
    if not fpath.exists():
        print(f"verify-fix-summary-regressions: OK (no D.4 fix-summary exists at {rel_display(fpath)})")
        sys.exit(0)
    targets.append(fpath)
    require_by_path[fpath.resolve()] = require
elif EXPLICIT:
    for p in EXPLICIT:
        path = repo_path(str(p))
        if not path.is_file():
            print(f"verify-fix-summary-regressions: cannot read {p}", file=sys.stderr)
            sys.exit(2)
        targets.append(path)
        require_by_path[path.resolve()] = True
else:
    rb = BUNDLE / "review-board"
    targets = sorted(rb.glob("*-D.4-fix-summary.md")) if rb.is_dir() else []
    for path in targets:
        require_by_path[path.resolve()] = False

all_problems = []
for target in targets:
    all_problems.extend(validate_summary(target, require_by_path.get(target.resolve(), False)))

if all_problems:
    print("verify-fix-summary-regressions: FAILED", file=sys.stderr)
    for problem in all_problems:
        print(f"  - {problem}", file=sys.stderr)
    sys.exit(1)

print(f"verify-fix-summary-regressions: OK ({len(targets)} summary path(s) inspected)")
sys.exit(0)
PY
