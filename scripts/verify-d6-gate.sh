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
# v2 Wave 1 C2 (#86) — ADDITIVE coverage closure gate:
#   - When --strict-p3 is set AND a COVERAGE manifest is resolvable
#     (via --coverage-manifest <path>, or the final-approval frontmatter
#     `coverage_manifest_path`), additionally compute/verify
#     `coverage_complete` and require D.6 closure =
#     `strict_p3_core AND coverage_complete`.
#   - `coverage_complete` binds the certified verdict to the REVIEWED
#     TREE (#86): a board that did not cover HEAD over the governed
#     code-only pathspec cannot certify strict-P3. It can ONLY ADD
#     strictness; it NEVER relaxes `strict_p3_core`.
#   - Coverage is DERIVED from live git, never trusted from the manifest
#     boolean (L2 spec §3): tree identity is enforced
#     (`git cat-file -t <reviewed_tree> == tree`, commit SHAs rejected,
#     §7.2) and the diff-quiet predicate is recomputed
#     (`git diff --quiet <reviewed_tree> HEAD -- <governed_pathspec>`,
#     §4). Absent coverage fields ⇒ false (fail-closed, §3.2); a present
#     `sha_ack_override` forces `coverage_complete: false` (§6).
#   - The coverage manifest is DISTINCT from the deliverable/lifecycle
#     manifest (--manifest). Inputs that supply NO coverage manifest are
#     byte-behaviorally identical to the pre-C2 gate (Falsifier B).
#
# Exits 0 on success, 1 with row-level diagnostics on failure.
# Exit 2 if python3 missing or the argument is unreadable.

set -euo pipefail

strict_p3=0
manifest_path=""
coverage_manifest_path=""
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
    --coverage-manifest)
      # v2 Wave 1 C2 (#86): the ADDITIVE coverage manifest, DISTINCT from
      # the deliverable/lifecycle --manifest. Supplying it (or a
      # frontmatter `coverage_manifest_path`) is what turns the coverage
      # conjunct on; omitting it leaves the pre-C2 gate behavior intact.
      shift
      coverage_manifest_path="${1:-}"
      [[ -n "$coverage_manifest_path" ]] || { echo "verify-d6-gate: missing path after --coverage-manifest" >&2; exit 1; }
      ;;
    -h|--help)
      echo "usage: verify-d6-gate.sh [--strict-p3] [--allow-gated] [--allow-warn] [--skip-dispatch-verification] [--manifest <path>] [--coverage-manifest <path>] <final-approval-path>"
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
if [[ -n "$coverage_manifest_path" && ! -r "$coverage_manifest_path" ]]; then
  echo "verify-d6-gate: cannot read coverage manifest: $coverage_manifest_path" >&2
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

# --- v2 Wave 1 C2 (#86): ADDITIVE coverage_complete closure gate ------
# D.6 closure = strict_p3_core AND coverage_complete. This conjunct can
# ONLY ADD strictness; it NEVER relaxes strict_p3_core. It runs ONLY in
# --strict-p3 mode AND ONLY when a COVERAGE manifest is resolvable (via
# --coverage-manifest or the final-approval frontmatter
# `coverage_manifest_path`). When NO coverage manifest is resolvable the
# function returns 3 (not-applicable) and the pre-C2 control flow below
# runs byte-for-byte unchanged — that is the Falsifier-B guarantee.
#
# Return codes (internal):
#   0  coverage_complete == true  (DERIVED from live git; proceed to the
#                                  unchanged strict_p3_core delegation)
#   1  coverage_complete == false (DENY: tree drift, override present,
#                                  fail-closed absent fields, or bad input)
#   3  no coverage manifest resolvable -> coverage not applicable
#
# coverage_complete is DERIVED, never trusted (L2 spec §3):
#   - reviewed-tree identity is enforced: git cat-file -t <reviewed_tree>
#     must be "tree"; a commit-shaped SHA is REJECTED (§7.2);
#   - the diff-quiet predicate is RECOMPUTED over live git:
#     git diff --quiet <reviewed_tree> HEAD -- <governed_pathspec> (§4);
#   - an sha_ack_override present forces coverage_complete:false (§6);
#   - absent governed_code_pathspec/reviewed_tree_digest/diff predicate
#     => false (fail-closed, §3.2).
# We NEVER eval any manifest field as a shell command — fields are read
# by a constrained python reader and only fed to fixed git plumbing.
coverage_gate() {
  local cov_manifest="$coverage_manifest_path"

  # Resolve from frontmatter if not given on the CLI.
  if [[ -z "$cov_manifest" ]]; then
    cov_manifest="$(python3 - "$target" <<'EXTRACT'
import re, sys
text = open(sys.argv[1]).read()
if text.startswith("---"):
    end = text.find("\n---", 3)
    if end > 0:
        m = re.search(r"^coverage_manifest_path:\s*(.+)$", text[3:end], re.MULTILINE)
        if m:
            print(m.group(1).strip().strip('"').strip("'"))
EXTRACT
)"
    if [[ -n "$cov_manifest" ]]; then
      case "$cov_manifest" in
        /*) ;;
        *)
          local tdir
          tdir="$(cd "$(dirname "$target")" && pwd)"
          cov_manifest="$tdir/$cov_manifest"
          ;;
      esac
    fi
  fi

  # No coverage manifest -> coverage not applicable (pre-C2 behavior).
  [[ -n "$cov_manifest" ]] || return 3

  if [[ ! -r "$cov_manifest" ]]; then
    echo "verify-d6-gate: --strict-p3 coverage manifest not readable: $cov_manifest" >&2
    return 1
  fi

  # Parse the coverage manifest fields with a constrained python reader,
  # then DERIVE coverage_complete from live git below. The reader emits a
  # small, fixed key=value protocol on stdout; it never executes anything.
  local parsed
  parsed="$(python3 - "$cov_manifest" <<'COVPARSE'
import sys
try:
    import yaml
except ImportError:
    print("ERR\tpyyaml-missing")
    sys.exit(0)

try:
    with open(sys.argv[1]) as f:
        doc = yaml.safe_load(f) or {}
except Exception as e:  # noqa: BLE001 - report, never raise
    print("ERR\tparse-error")
    sys.exit(0)

if not isinstance(doc, dict):
    print("ERR\tnot-a-mapping")
    sys.exit(0)

def emit(k, v):
    # Tab-delimited; values are git object names / pathspecs / booleans.
    print(f"{k}\t{v}")

# §6: a present sha_ack_override forces coverage_complete:false.
emit("sha_ack_override_present", "1" if "sha_ack_override" in doc else "0")

# §3.2 fail-closed: reviewed-tree binding must be present.
reviewed_tree = doc.get("reviewed_tree_digest")
if isinstance(reviewed_tree, str) and reviewed_tree.startswith("sha256:"):
    # reviewed_tree_digest is a CONTENT-LISTING digest, not a git tree
    # object name; the diff endpoints carry the tree object names. We
    # surface it only for diagnostics.
    emit("reviewed_tree_digest", reviewed_tree)

dqp = doc.get("diff_quiet_predicate")
if isinstance(dqp, dict):
    rt = dqp.get("reviewed_treeish")
    tt = dqp.get("target_treeish")
    if isinstance(rt, str):
        emit("reviewed_treeish", rt)
    if isinstance(tt, str):
        emit("target_treeish", tt)
    emit("recorded_quiet", "1" if dqp.get("quiet") is True else "0")
    emit("diff_predicate_present", "1")
else:
    emit("diff_predicate_present", "0")

gcp = doc.get("governed_code_pathspec")
if isinstance(gcp, dict):
    inc = gcp.get("include")
    exc = gcp.get("exclude")
    if isinstance(inc, list):
        for p in inc:
            if isinstance(p, str) and p:
                emit("include", p)
    if isinstance(exc, list):
        for p in exc:
            if isinstance(p, str) and p:
                emit("exclude", p)
    emit("governed_pathspec_present", "1")
else:
    emit("governed_pathspec_present", "0")

emit("self_asserted_complete", "1" if doc.get("coverage_complete") is True else "0")
COVPARSE
)"

  # Decode the fixed protocol into bash state.
  local sha_ack_present=0 diff_present=0 govern_present=0 recorded_quiet=0
  local reviewed_treeish="" target_treeish="" self_asserted=0 parse_err=""
  local -a includes=() excludes=()
  local key val
  while IFS=$'\t' read -r key val; do
    case "$key" in
      ERR) parse_err="$val" ;;
      sha_ack_override_present) sha_ack_present="$val" ;;
      diff_predicate_present) diff_present="$val" ;;
      governed_pathspec_present) govern_present="$val" ;;
      recorded_quiet) recorded_quiet="$val" ;;
      reviewed_treeish) reviewed_treeish="$val" ;;
      target_treeish) target_treeish="$val" ;;
      include) includes+=("$val") ;;
      exclude) excludes+=("$val") ;;
      self_asserted_complete) self_asserted="$val" ;;
    esac
  done <<<"$parsed"

  if [[ -n "$parse_err" ]]; then
    echo "verify-d6-gate: coverage manifest unreadable ($parse_err): $cov_manifest" >&2
    return 1
  fi

  echo "verify-d6-gate: --strict-p3 deriving coverage_complete from $cov_manifest"

  # §6: override present -> coverage_complete:false, full stop.
  if [[ "$sha_ack_present" == "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — sha_ack_override present forces coverage_complete:false (L2 §6)" >&2
    return 1
  fi

  # §3.2 fail-closed: the proof fields MUST be present.
  if [[ "$govern_present" != "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — governed_code_pathspec absent ⇒ scope unproven (fail-closed, L2 §3.2)" >&2
    return 1
  fi
  if [[ "$diff_present" != "1" || -z "$reviewed_treeish" || -z "$target_treeish" ]]; then
    echo "verify-d6-gate: coverage DENIED — diff_quiet_predicate / tree endpoints absent ⇒ coverage gap (fail-closed, L2 §3.2)" >&2
    return 1
  fi

  # §7.2 tree-identity: reviewed_treeish MUST resolve to a git TREE
  # object. A commit-shaped SHA (same hex shape) is REJECTED. We bind to
  # the reviewed tree (code identity), never to a commit.
  local rt_type
  if ! rt_type="$(git cat-file -t "$reviewed_treeish" 2>/dev/null)"; then
    echo "verify-d6-gate: coverage DENIED — reviewed_treeish $reviewed_treeish is not a known git object (tree-identity, L2 §7.2)" >&2
    return 1
  fi
  if [[ "$rt_type" != "tree" ]]; then
    echo "verify-d6-gate: coverage DENIED — reviewed_treeish $reviewed_treeish is a '$rt_type', not a tree (commit-SHA rejected, L2 §7.2)" >&2
    return 1
  fi

  # §4 derive-never-trust: RECOMPUTE the diff-quiet predicate over live
  # git. The reviewed TREE vs HEAD over the governed code-only pathspec.
  # git diff --quiet exits 0 iff there is NO governed-code drift. We use
  # the include/exclude pathspecs verbatim (exclude entries already carry
  # git's :(exclude)/:! magic), passed as data after a `--` separator.
  local -a pathspec_args=()
  local p
  for p in "${includes[@]}"; do pathspec_args+=("$p"); done
  for p in "${excludes[@]}"; do pathspec_args+=("$p"); done

  local diff_rc=0
  git diff --quiet "$reviewed_treeish" HEAD -- "${pathspec_args[@]}" >/dev/null 2>&1 || diff_rc=$?

  if [[ "$diff_rc" -gt 1 ]]; then
    echo "verify-d6-gate: coverage DENIED — git diff failed (rc=$diff_rc) over the governed pathspec" >&2
    return 1
  fi
  if [[ "$diff_rc" -eq 1 ]]; then
    echo "verify-d6-gate: coverage DENIED — governed code drifted between reviewed tree $reviewed_treeish and HEAD (diff NOT quiet ⇒ coverage_complete:false, L2 §3/§4)" >&2
    return 1
  fi

  # diff_rc == 0: derived diff is quiet. coverage_complete := true.
  # DERIVE-NEVER-TRUST (L2 §3): we IGNORE the manifest's self-asserted
  # `coverage_complete` and the recorded `diff_quiet_predicate.quiet`;
  # the closure result is the value we just RECOMPUTED from live git.
  # Surface the self-asserted vs derived comparison for the audit trail.
  echo "verify-d6-gate: coverage_complete=true (DERIVED from live git: reviewed tree $reviewed_treeish == HEAD over governed pathspec; self_asserted_complete=$self_asserted recorded_quiet=$recorded_quiet — recomputed, not trusted)"
  return 0
}

# --- strict-P3 lifecycle delegation -----------------------------------
# If we got here in strict-p3 mode, the Python payload above already
# confirmed the canonical row is present + correctly tagged. Now (and
# only when a manifest is supplied or extractable) delegate to
# verify-lifecycle.sh to confirm the row is honest. We NEVER eval the
# Reproduction column — the manifest path comes from the CLI flag or
# the final-approval artifact's frontmatter, not from the table cell.

if [[ "$strict_p3" == "1" ]]; then
  # ADDITIVE coverage conjunct (#86). Run it FIRST so a coverage gap
  # DENIES closure (exit 1) regardless of strict_p3_core — coverage can
  # only ADD strictness. When no coverage manifest is resolvable, the
  # function returns 3 and we fall through to the UNCHANGED strict_p3_core
  # path below (byte-identical pre-C2 behavior — Falsifier B).
  coverage_rc=0
  coverage_gate || coverage_rc=$?
  if [[ "$coverage_rc" -eq 1 ]]; then
    echo "verify-d6-gate: FAILED — D.6 strict closure denied on the coverage face (strict_p3_core AND coverage_complete; coverage_complete=false)" >&2
    exit 1
  fi
  # coverage_rc 0 (complete) or 3 (not applicable): continue to the
  # unchanged strict_p3_core delegation. strict_p3_core meaning/verdict
  # is untouched by this block.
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
