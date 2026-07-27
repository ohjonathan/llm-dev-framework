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
usage: bash scripts/verify-fix-summary-regressions.sh [--manifest <path>]
                                                     [--adopter-root <path>]
                                                     [fix-summary.md ...]

Validates EH-15-A Regression Coverage rows in D.4 fix summaries.

  --adopter-root <path>  (v2.0.4+) absolute path naming the adopter repository
                         that owns the fix summary. Adopter commits and
                         repo-relative evidence resolve against this root;
                         framework-owned fixtures continue to resolve against
                         the bundle. When omitted, the _lib/adopter_root walk-up
                         runs from the evidence — the first fix summary's
                         directory, else the --manifest directory, else $PWD.
                         In the framework's own self-test both roots resolve to
                         the same path, so bundle behaviour is unchanged.
USAGE
}

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

manifest_path=""
adopter_root_arg=""
paths=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest_path="${1:-}"
      [[ -n "$manifest_path" ]] || { echo "verify-fix-summary-regressions: missing path after --manifest" >&2; exit 64; }
      ;;
    --adopter-root)
      shift
      adopter_root_arg="${1:-}"
      [[ -n "$adopter_root_arg" ]] || { echo "verify-fix-summary-regressions: missing path after --adopter-root" >&2; exit 64; }
      [[ -d "$adopter_root_arg" ]] || { echo "verify-fix-summary-regressions: --adopter-root path is not a directory: $adopter_root_arg" >&2; exit 64; }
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

# Adopter-root resolution (v2.0.4). Uses scripts/_lib/adopter_root.py as the
# single source of truth so this verifier and the dispatch/staging wrappers can
# never disagree about where the adopter boundary is. Deliberately does NOT
# start the walk from $bundle: a plain (non-submodule) framework checkout has
# its own .git directory, so walking up from $bundle terminates at the
# framework and silently reproduces the bug this resolution exists to fix.
# Start from the evidence instead — the fix summary's directory, else the
# manifest's directory, else $PWD.
adopter_root="$(python3 - "$bundle" "$adopter_root_arg" "$manifest_path" "${paths[0]:-}" <<'PY'
import sys
from pathlib import Path

bundle_str, ar_arg, manifest_arg, first_path = sys.argv[1:5]
sys.path.insert(0, str(Path(bundle_str) / "scripts" / "_lib"))
from adopter_root import resolve_adopter_root  # noqa: E402

if ar_arg:
    print(Path(ar_arg).expanduser().resolve())
else:
    for candidate in (first_path, manifest_arg):
        if candidate:
            start = Path(candidate).expanduser().resolve()
            start = start if start.is_dir() else start.parent
            break
    else:
        start = Path.cwd().resolve()
    print(resolve_adopter_root(start))
PY
)"

if [[ ! -d "$adopter_root" ]]; then
  echo "verify-fix-summary-regressions: resolved adopter root does not exist: $adopter_root" >&2
  exit 1
fi

python_args=("$bundle" "$manifest_path" "$adopter_root")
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
# v2.0.4: the adopter repository that owns the fix summary. Distinct from
# BUNDLE, which stays the framework bundle root. In the framework's own
# self-test the two are the same path, so bundle behaviour is unchanged.
ADOPTER = Path(sys.argv[3]).resolve()
EXPLICIT = [Path(p) for p in sys.argv[4:]]
SECTION = "Regression Coverage (EH-15-A)"
ESCAPE = "no fixture — documented"
VERIFY_ALL = BUNDLE / "scripts" / "verify-all.sh"
REGISTRY_ARRAY = "eh15a_regression_fixtures"
RUNNABLE_FIXTURE_KINDS = {"shell"}
_REGISTERED_FIXTURE_REFS = None

# Roots that repo-relative evidence may resolve against, adopter first. When
# the framework is its own adopter these collapse to a single entry, so
# framework-owned fixtures keep their existing resolution order exactly.
EVIDENCE_ROOTS = [ADOPTER] if ADOPTER == BUNDLE else [ADOPTER, BUNDLE]

# --- Change classification (v2.0.4) -----------------------------------------
# The non-code escape hatch is contradicted by a commit that touches executable
# product code. Before v2.0.4 this was a two-way split on suffix (prose vs
# "everything else"), which misclassified schema-validated declarative
# manifests as product code. It is now an explicit three-way split with a
# fail-closed default: anything not positively recognised as prose or as
# declarative configuration rejects the escape hatch.
PROSE_SUFFIXES = {".md", ".markdown", ".txt", ".rst", ".adoc"}
DECLARATIVE_CONFIG_SUFFIXES = {".yaml", ".yml"}
# Narrow on directory AND suffix. Deliverable manifests are declarative data
# validated against manifest/deliverable-manifest.schema.yaml; they do not
# execute. Executable YAML (CI workflows) must never qualify, which is why a
# bare suffix test is not sufficient.
DECLARATIVE_CONFIG_DIRS = ("manifest/", "manifests/")
EXECUTABLE_CONFIG_DIRS = (".github/",)
CODE_SUFFIXES = {
    ".py", ".sh", ".bash", ".zsh", ".ps1", ".js", ".mjs", ".cjs", ".ts",
    ".tsx", ".jsx", ".rb", ".go", ".rs", ".java", ".kt", ".c", ".h", ".cc",
    ".cpp", ".hpp", ".m", ".swift", ".sql", ".toml", ".cfg", ".ini", ".mk",
}
CODE_BASENAMES = {"dockerfile", "makefile", "justfile", "rakefile", "gemfile"}


def classify_path(path):
    """Classify a changed repository path.

    Returns one of "prose", "config", "code", "unknown". Only "prose" and
    "config" may accompany a non-code Regression row; "code" and "unknown"
    both reject it, so an unrecognised path fails closed.
    """
    norm = str(path).replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    lowered = norm.lower()
    suffix = Path(norm).suffix.lower()
    if suffix in PROSE_SUFFIXES:
        return "prose"
    if Path(lowered).name in CODE_BASENAMES or suffix in CODE_SUFFIXES:
        return "code"
    if suffix in DECLARATIVE_CONFIG_SUFFIXES:
        if lowered.startswith(EXECUTABLE_CONFIG_DIRS):
            return "code"
        if lowered.startswith(DECLARATIVE_CONFIG_DIRS):
            return "config"
        return "unknown"
    return "unknown"


def rel_display(path):
    for root in EVIDENCE_ROOTS:
        try:
            return str(path.resolve().relative_to(root))
        except ValueError:
            continue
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
    # v2.0.4: adopter-owned evidence resolves against the adopter repository.
    # BUNDLE stays in the list (last) so framework-owned paths are unaffected,
    # and Path.cwd() is consulted so a relative path passed on the command line
    # from the adopter's own checkout resolves instead of reporting "cannot
    # read" (which verify-all.sh would have mapped to SKIP).
    for root in EVIDENCE_ROOTS:
        if root not in bases:
            bases.append(root)
    cwd = Path.cwd().resolve()
    if cwd not in bases:
        bases.append(cwd)
    for candidate_base in bases:
        candidate = (candidate_base / p).resolve()
        if candidate.exists():
            return candidate
    # Nothing resolved. Report against the adopter root, which is the root the
    # evidence was expected under.
    return (EVIDENCE_ROOTS[0] / p).resolve()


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
    return classify_path(path) == "prose"


def _git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def git_commit_paths(sha):
    """Resolve the paths a commit touches, adopter repository first.

    v2.0.4: previously this ran only against BUNDLE, so a fix summary owned by
    an adopter could never have its commits inspected — git reported
    "fatal: bad object" and the row failed for the wrong reason. The adopter
    root is tried first and the bundle second, so framework-owned fixtures
    (which cite framework SHAs) keep working. A SHA present in NEITHER root
    fails closed, as does a multi-parent commit, whose changed-path set
    `diff-tree -r` reports as empty and would otherwise grant the escape hatch
    unconditionally.
    """
    errors = []
    for root in EVIDENCE_ROOTS:
        if not (root / ".git").exists():
            errors.append(f"{root} is not a git repository")
            continue
        probe = _git(root, "cat-file", "-e", f"{sha}^{{commit}}")
        if probe.returncode != 0:
            errors.append(f"not a commit in {root}")
            continue
        parents = _git(root, "rev-list", "--parents", "-n", "1", sha)
        if parents.returncode != 0:
            return None, parents.stderr.strip() or f"cannot read parents in {root}"
        if len(parents.stdout.split()) > 2:
            return None, (
                f"{sha} is a merge commit in {root}; `diff-tree -r` reports no "
                "changed paths for a multi-parent commit, so its contents cannot "
                "be classified. Cite the individual non-merge commit instead."
            )
        proc = _git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", sha)
        if proc.returncode != 0:
            return None, proc.stderr.strip() or proc.stdout.strip()
        changed = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
        if not changed:
            return None, (
                f"{sha} resolves in {root} but reports no changed paths; refusing "
                "to grant the non-code escape hatch on an empty change set"
            )
        return changed, ""
    return None, "; ".join(errors) or f"cannot resolve {sha} against any known root"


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
                # v2.0.4: repo-relative fixture evidence resolves against the
                # adopter root first, then the bundle. Containment is checked
                # against whichever root it resolved under, so a ref can never
                # escape both roots.
                fixture = None
                for root in EVIDENCE_ROOTS:
                    candidate = (root / ref).resolve()
                    try:
                        candidate.relative_to(root)
                    except ValueError:
                        continue
                    if fixture is None:
                        fixture = candidate
                    if candidate.is_file():
                        fixture = candidate
                        break
                if fixture is None:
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
                    extra = ""
                    if ADOPTER != BUNDLE:
                        extra = (
                            " — the registry is framework-owned, so an "
                            "adopter-owned fixture cannot satisfy a code row "
                            "through this verifier; refusing rather than passing"
                        )
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"fixture {ref!r} is not registered as an exercised regression fixture "
                        f"in scripts/verify-all.sh ({detail}){extra}"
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
                # v2.0.4: three-way classification. Prose and declarative
                # deliverable manifests may accompany a non-code row; executable
                # product code may not, and an unrecognised path fails closed.
                code_paths = [p for p in changed if classify_path(p) == "code"]
                unknown_paths = [p for p in changed if classify_path(p) == "unknown"]
                if code_paths:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"non-code escape hatch contradicted by executable/product "
                        f"code path(s) in {sha}: " + ", ".join(code_paths)
                    )
                if unknown_paths:
                    problems.append(
                        f"{rel_display(path)}: row {row_no} finding {finding!r}: "
                        f"non-code escape hatch cannot be granted — path(s) in {sha} "
                        f"are neither prose nor recognised declarative configuration, "
                        f"so classification is ambiguous and fails closed: "
                        + ", ".join(unknown_paths)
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
        return None, False, ""
    fpath = repo_path(fix, mpath.parent)
    require = version_tuple(manifest.get("manifest_version")) >= (2, 0, 0)
    return fpath, require, fix


targets = []
require_by_path = {}
if MANIFEST:
    fpath, require, fix_summary_declared = manifest_fix_summary(MANIFEST)
    if fpath is None:
        print("verify-fix-summary-regressions: OK")
        sys.exit(0)
    if not fpath.exists():
        # v2.0.4: a manifest at manifest_version >= 2.0.0 that DECLARES a fix
        # summary must have a resolvable one. Reporting OK here was a false
        # PASS: an adopter manifest whose summary resolved under the wrong root
        # silently satisfied the gate. Older manifests keep the
        # forward-compatible skip.
        if require:
            print(
                "verify-fix-summary-regressions: FAILED\n"
                f"  - {MANIFEST}: manifest_version >= 2.0.0 declares "
                f"artifacts.fix_summary {fix_summary_declared!r} but no file "
                f"resolves for it (looked under: "
                + ", ".join(str(r) for r in EVIDENCE_ROOTS)
                + f"; last candidate {rel_display(fpath)})",
                file=sys.stderr,
            )
            sys.exit(1)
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
