#!/usr/bin/env bash
# verify-d6-gate.sh — parse a D.6 final-approval gate artifact and
# assert every row in its Gate table is PASSED with an allowed
# evidence-class tag (v1.2+ schema).
#
# This is the script-driven D.6 gate described in:
#   - templates/07-final-approval-gate.md (artifact schema)
#   - playbook.md § "D.6 Final-approval gate (v1.2+)"
#
# Allowed evidence classes: test-pass, file-exists, grep-empty,
# grep-match, count-eq, count-gte, command-exit-0,
# command-exit-nonzero, orchestrator-preflight.
# Disallowed: static-inspection, not-run, or anything else.
#
# Usage:
#   verify-d6-gate.sh <final-approval-path>
#   verify-d6-gate.sh --strict-p3 [--manifest <manifest-path>] <final-approval-path>
#   verify-d6-gate.sh --allow-gated <final-approval-path>
#
# In --strict-p3 mode (issue #5), additionally:
#   - Require exactly one row whose Prerequisite normalizes to
#     'Strict-P3 lifecycle receipts verified' with Evidence class
#     'command-exit-0'.
#   - If --manifest is supplied (or the final-approval frontmatter
#     carries `deliverable_manifest_path`), shell out to
#     `scripts/verify-lifecycle.sh <manifest> --mode strict-p3
#      --final-approval <target>` and require status=
#      strict_p3_review_complete. NEVER eval the Reproduction-column
#     command — security boundary.
#
# Exits 0 on success, 1 with row-level diagnostics on failure.
# Exit 2 if python3 missing or the argument is unreadable.

set -euo pipefail

strict_p3=0
manifest_path=""
target=""
allow_warn=0
skip_dispatch=0
allow_gated=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --strict-p3) strict_p3=1 ;;
    --allow-gated) allow_gated=1 ;;
    --allow-warn) allow_warn=1 ;;
    --skip-dispatch-verification)
      # Passthrough to verify-lifecycle.sh — same env-guard applies
      # downstream (LLM_DEV_TEST_FIXTURE=1 must be set).
      skip_dispatch=1
      ;;
    --manifest)
      shift
      manifest_path="${1:-}"
      [[ -n "$manifest_path" ]] || { echo "verify-d6-gate: missing path after --manifest" >&2; exit 1; }
      ;;
    -h|--help)
      echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-gated] [--allow-warn] [--skip-dispatch-verification] [--manifest <path>] <final-approval-path>"
      exit 0
      ;;
    --*)
      echo "verify-d6-gate: unknown flag: $1" >&2
      exit 1
      ;;
    *)
      if [[ -z "$target" ]]; then
        target="$1"
      else
        echo "verify-d6-gate: unexpected positional arg: $1" >&2
        exit 1
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$target" ]]; then
  echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-gated] [--manifest <path>] <final-approval-path>" >&2
  exit 1
fi

if [[ ! -r "$target" ]]; then
  echo "verify-d6-gate: cannot read $target" >&2
  exit 2
fi
if [[ -n "$manifest_path" && ! -r "$manifest_path" ]]; then
  echo "verify-d6-gate: cannot read manifest: $manifest_path" >&2
  exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-d6-gate: python3 is required" >&2
  exit 2
fi

python3 - "$target" "$strict_p3" "$allow_gated" <<'PY'
import re
import sys
try:
    import yaml
except ImportError:
    yaml = None

path = sys.argv[1]
strict_p3 = (sys.argv[2] == "1")
allow_gated = (sys.argv[3] == "1")
STRICT_ROW_TEXT = "strict-p3 lifecycle receipts verified"

ALLOWED_CLASSES = {
    "test-pass",
    "file-exists",
    "grep-empty",
    "grep-match",
    "count-eq",
    "count-gte",
    "command-exit-0",
    "command-exit-nonzero",
    "orchestrator-preflight",
}

with open(path, "r") as f:
    lines = f.readlines()
text = "".join(lines)

frontmatter = {}
if text.startswith("---"):
    end = text.find("\n---", 3)
    if end > 0 and yaml is not None:
        try:
            parsed = yaml.safe_load(text[3:end]) or {}
            if isinstance(parsed, dict):
                frontmatter = parsed
        except yaml.YAMLError:
            frontmatter = {}

d6_status = str(frontmatter.get("status") or "").strip().lower()
if d6_status in {"gated", "withheld"}:
    if strict_p3:
        print(
            f"verify-d6-gate: {path}: status={d6_status!r} cannot certify --strict-p3",
            file=sys.stderr,
        )
        sys.exit(1)
    if not allow_gated:
        print(
            f"verify-d6-gate: {path}: status={d6_status!r}; rerun with --allow-gated "
            "to validate an honest blocked final-approval artifact",
            file=sys.stderr,
        )
        sys.exit(1)
    halt_reason = str(
        frontmatter.get("halt_reason")
        or frontmatter.get("withheld_reason")
        or frontmatter.get("gate_halt_reason")
        or ""
    ).strip()
    if not halt_reason:
        print(
            f"verify-d6-gate: {path}: gated/withheld D.6 requires frontmatter "
            "`halt_reason`",
            file=sys.stderr,
        )
        sys.exit(1)
    if re.search(r"\|\s*PASSED\s*\|", text, re.IGNORECASE):
        print(
            f"verify-d6-gate: {path}: gated/withheld D.6 must not carry "
            "PASSED gate-table rows",
            file=sys.stderr,
        )
        sys.exit(1)
    print(f"verify-d6-gate: GATED ({d6_status}; halt_reason present)")
    sys.exit(0)

# Locate the Gate table under `## Gate table`.
in_table_section = False
header_seen = False
separator_seen = False
rows = []
row_line_numbers = []

for i, line in enumerate(lines, start=1):
    stripped = line.strip()
    if not in_table_section:
        if stripped.lower().startswith("## gate table"):
            in_table_section = True
        continue
    # We're inside the Gate table section.
    if stripped.startswith("## "):
        # Next section — stop.
        break
    if not stripped:
        # Blank line inside the section — ignore (allows spacing above/below table).
        continue
    if not stripped.startswith("|"):
        # Prose inside the section before or after the table — ignore.
        continue
    # Pipe-delimited line.
    cells = [c.strip() for c in stripped.strip("|").split("|")]
    if not header_seen:
        # Header row: expect at least 5 columns including Result + Evidence class.
        header_seen = True
        expected_cols = {"#", "prerequisite", "result", "evidence class", "reproduction"}
        got_cols = {c.lower() for c in cells}
        missing = expected_cols - got_cols
        if missing:
            print(
                f"verify-d6-gate: {path}: gate table header missing expected "
                f"columns {sorted(missing)}. Got: {cells}",
                file=sys.stderr,
            )
            sys.exit(1)
        # Preserve the column index for Result and Evidence class.
        col_idx = {c.lower(): idx for idx, c in enumerate(cells)}
        continue
    if not separator_seen:
        # Separator row: cells like `---`, `-----`, etc.
        if all(set(c) <= {"-", ":"} and c for c in cells if c):
            separator_seen = True
            continue
        else:
            print(
                f"verify-d6-gate: {path}: expected separator row after header, "
                f"got data row {cells}",
                file=sys.stderr,
            )
            sys.exit(1)
    # Data row.
    if len(cells) < len(col_idx):
        print(
            f"verify-d6-gate: {path}: line {i}: data row has {len(cells)} "
            f"columns, expected ≥{len(col_idx)} ({cells!r})",
            file=sys.stderr,
        )
        sys.exit(1)
    rows.append(cells)
    row_line_numbers.append(i)

if not header_seen:
    print(f"verify-d6-gate: {path}: no Gate table found (looked for '## Gate table')", file=sys.stderr)
    sys.exit(1)

if not rows:
    print(f"verify-d6-gate: {path}: Gate table has a header but no data rows", file=sys.stderr)
    sys.exit(1)

# Validate each row.
failed = 0
for line_no, cells in zip(row_line_numbers, rows):
    row_num = cells[col_idx["#"]]
    prereq = cells[col_idx["prerequisite"]]
    result = cells[col_idx["result"]]
    evclass = cells[col_idx["evidence class"]].strip("`").strip()
    repro = cells[col_idx["reproduction"]]
    if result != "PASSED":
        print(
            f"verify-d6-gate: {path}:{line_no}: row #{row_num} "
            f"({prereq!r}): Result is {result!r}, expected 'PASSED'",
            file=sys.stderr,
        )
        failed += 1
        continue
    if evclass not in ALLOWED_CLASSES:
        print(
            f"verify-d6-gate: {path}:{line_no}: row #{row_num} "
            f"({prereq!r}): Evidence class {evclass!r} not in allowed set "
            f"{sorted(ALLOWED_CLASSES)}",
            file=sys.stderr,
        )
        failed += 1
        continue

if failed:
    print(
        f"verify-d6-gate: FAILED — {failed} row(s) did not satisfy PASSED + "
        f"allowed-evidence-class. See row-level diagnostics above.",
        file=sys.stderr,
    )
    sys.exit(1)

if strict_p3:
    # Issue #5: strict D.6 must require a row whose Prerequisite is
    # EXACTLY 'Strict-P3 lifecycle receipts verified' with
    # command-exit-0 evidence. The match is exact (codex CODE-ALIGN-3):
    # a forged suffix like 'Strict-P3 lifecycle receipts verified by
    # gemini' is NOT accepted. We match on prerequisite text only; the
    # Reproduction column is NEVER executed through a shell — the
    # bash wrapper does the delegation directly.
    strict_row_found = False
    # Canonical phrase + optional delimited descriptive suffix.
    # Accepts: "Strict-P3 lifecycle receipts verified"
    #          "Strict-P3 lifecycle receipts verified — <description>"
    #          "Strict-P3 lifecycle receipts verified: <description>"
    #          "Strict-P3 lifecycle receipts verified. <description>"
    # Rejects: "Strict-P3 lifecycle receipts verified by gemini"
    #          "Strict-P3 lifecycle receipts verified-forged"
    strict_row_re = re.compile(
        rf"^{re.escape(STRICT_ROW_TEXT)}(\s*[—\-:.]\s+.+)?$"
    )
    for line_no, cells in zip(row_line_numbers, rows):
        prereq = cells[col_idx["prerequisite"]].replace("`", "").strip().lower()
        norm = re.sub(r"\s+", " ", prereq)
        if strict_row_re.match(norm):
            evclass = cells[col_idx["evidence class"]].strip("`").strip()
            if evclass != "command-exit-0":
                print(
                    f"verify-d6-gate: {path}:{line_no}: strict-P3 row '{prereq}' "
                    f"Evidence class {evclass!r} (expected 'command-exit-0')",
                    file=sys.stderr,
                )
                sys.exit(1)
            strict_row_found = True
            break
    if not strict_row_found:
        print(
            f"verify-d6-gate: {path}: --strict-p3 requires a row whose "
            f"Prerequisite is EXACTLY 'Strict-P3 lifecycle receipts verified' "
            f"and Evidence class is 'command-exit-0'",
            file=sys.stderr,
        )
        sys.exit(1)

print(f"verify-d6-gate: OK ({len(rows)} rows validated; all PASSED with allowed evidence class)")
sys.exit(0)
PY

# --- strict-P3 lifecycle delegation -----------------------------------
# If we got here in strict-p3 mode, the Python payload above already
# confirmed the canonical row is present + correctly tagged. Now (and
# only when a manifest is supplied or extractable) delegate to
# verify-lifecycle.sh to confirm the row is honest. We NEVER eval the
# Reproduction column — the manifest path comes from the CLI flag or
# the final-approval artifact's frontmatter, not from the table cell.

if [[ "$strict_p3" == "1" ]]; then
  effective_manifest="$manifest_path"
  if [[ -z "$effective_manifest" ]]; then
    # Optional fallback: read `deliverable_manifest_path` from the
    # final-approval frontmatter using a constrained python regex.
    effective_manifest="$(python3 - "$target" <<'EXTRACT'
import re, sys
text = open(sys.argv[1]).read()
if text.startswith("---"):
    end = text.find("\n---", 3)
    if end > 0:
        m = re.search(r"^deliverable_manifest_path:\s*(.+)$", text[3:end], re.MULTILINE)
        if m:
            print(m.group(1).strip().strip('"').strip("'"))
EXTRACT
)"
    if [[ -n "$effective_manifest" ]]; then
      # Resolve relative to the final-approval artifact's directory.
      case "$effective_manifest" in
        /*) ;;
        *)
          target_dir="$(cd "$(dirname "$target")" && pwd)"
          effective_manifest="$target_dir/$effective_manifest"
          ;;
      esac
    fi
  fi

  if [[ -n "$effective_manifest" ]]; then
    if [[ ! -r "$effective_manifest" ]]; then
      echo "verify-d6-gate: --strict-p3 manifest not readable: $effective_manifest" >&2
      exit 1
    fi
    lifecycle_script="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/verify-lifecycle.sh"
    if [[ ! -x "$lifecycle_script" && ! -r "$lifecycle_script" ]]; then
      echo "verify-d6-gate: verify-lifecycle.sh missing alongside this script" >&2
      exit 1
    fi
    echo "verify-d6-gate: --strict-p3 delegating to verify-lifecycle.sh"
    delegate_args=("$effective_manifest" --mode strict-p3 --final-approval "$target")
    [[ "$allow_warn" == "1" ]] && delegate_args+=(--allow-warn)
    [[ "$skip_dispatch" == "1" ]] && delegate_args+=(--skip-dispatch-verification)
    bash "$lifecycle_script" "${delegate_args[@]}"
    exit $?
  fi

  # Codex ALIGN-BLOCKER-4 + claude-sonnet F-3/F-4: previously this path
  # exited 0 with only an advisory, which let an adopter run
  # `verify-d6-gate.sh --strict-p3 <gate>` and reasonably conclude
  # strict-P3 closed cleanly. Now we hard-fail with exit 1: strict
  # mode REQUIRES a verifiable manifest, either via --manifest or via
  # the final-approval artifact's `deliverable_manifest_path`
  # frontmatter.
  echo "verify-d6-gate: --strict-p3 cannot complete without a manifest" >&2
  echo "                supply --manifest <path>, or set 'deliverable_manifest_path:' in the final-approval frontmatter so verify-lifecycle.sh can prove the strict-P3 row" >&2
  exit 1
fi
