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
#   - Before lifecycle delegation, run the EH-15-A D.4 regression
#     coverage conjunct against the same manifest. This can only add
#     strictness: a v2.0.0+ fix summary cannot certify without an
#     exercised Regression fixture or the documented non-code escape
#     hatch. For v2.0.0+ manifests with an artifacts.fix_summary path,
#     the Gate table must also carry a command-exit-0 row whose
#     Reproduction invokes verify-fix-summary-regressions.sh for that
#     same manifest/fix-summary. Historical summaries without the
#     EH-15-A section remain forward-compatible.
#   - For v2.1.0+ manifests, require a Gate table row whose
#     Prerequisite normalizes to
#     'Advisory falsification blockers resolved' with Evidence class
#     'command-exit-0' and whose Reproduction invokes
#     verify-falsification-loop.sh for that same manifest. Then call
#     verify-falsification-loop.sh --manifest <manifest> --stage
#     post_board directly. The row is advisory-loop closure only; it
#     is not strict-P3 evidence or approval authority.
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
  # C2-D4-BLOCKER-FIX-B1B2B3: stable sentinel — the D.4 fix round that closes
  # codex Board-B blockers B1 (path_coverage + explicit coverage_complete
  # required, absent⇒deny), B2 (target_treeish tree-identity), and B3
  # (recompute+verify reviewed_tree_digest/review_scope_digest binding; reject
  # empty governed scope). The regression fixture keys its pre-fix baseline on
  # the ABSENCE of this marker.
  # C2-D4-R2-FIX-B4: stable sentinel — the D.4 ROUND-2 fix that closes codex
  # blocker B4 (path_coverage VERIFICATION, not mere presence): every governed
  # code FILE must have a path_coverage entry with reviewed:true; a governed
  # path absent OR reviewed:false denies, and the §1.1 unique-by-path invariant
  # is enforced. The B4 regression fixture keys its pre-fix baseline (the
  # round-1 gate that HAS B1B2B3 but NOT this marker) on the ABSENCE of this
  # marker.
  # C2-D4-R3-FIX-B5-SCOPE-SHRINK: stable sentinel — the D.4 ROUND-3 fix that
  # closes the codex Board-B scope-shrink BYPASS (§5 over-broad-exclude rule).
  # A stale reviewed tree could PASS by SHRINKING the governed scope with
  # over-broad `:(exclude)` entries for exactly the changed code files: those
  # files then vanish from the §7.1 digest, the B4 per-path set, AND the §4
  # `git diff --quiet`, hiding the drift (gate exits 0). L2 §5 makes excludes
  # that remove governed CODE a SCOPE ERROR — coverage may only ADD strictness,
  # never silently shrink the governed set; excludes may only carve out the
  # canonical non-code surfaces (docs/, review-board/). This fix (a) requires
  # both canonical non-code prefixes to be excluded and (b) rejects any exclude
  # that drops a governed code path. The R3 regression fixture keys its pre-fix
  # baseline (the round-2 gate that HAS B4 but NOT this marker) on the ABSENCE
  # of this marker.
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

  # C2-P1-FIX-SCHEMA-VALIDATION: fail-closed schema validation of the
  # coverage manifest BEFORE any of its fields are read or trusted.
  #
  # P1 (4th external reviewer, PR #118): coverage_gate() parsed the manifest
  # AD HOC and never validated it against the FROZEN
  # manifest/coverage-manifest.schema.yaml. A schema-INVALID manifest (e.g.
  # missing required `schema_version` / `base_tree_digest`, or a mismatched
  # `pathspec_version`) is rejected by `check-jsonschema` yet still certified
  # strict D.6 here — only the subset of fields the gate consumes had to be
  # internally consistent. Malformed coverage records could thus CLOSE strict
  # D.6. We now validate the resolved manifest against the frozen schema as
  # the FIRST thing the gate does with it; a schema failure DENIES closure.
  #
  # Fail-closed on the tooling gap too (mirrors verify-coverage.sh, which
  # SKIPs when check-jsonschema is absent — but a SKIP that PASSES is not
  # acceptable here): under --strict-p3, an UNVALIDATED coverage record must
  # never certify D.6, so a missing check-jsonschema DENIES (return 1) rather
  # than silently trusting the manifest. (verify-coverage.sh's exit-2 SKIP is
  # fine in its non-strict shape-only role; this is a strict closure decision.)
  #
  # This is ADDITIVE on the coverage face only — strict_p3_core accept/reject
  # is untouched (coverage_gate runs ONLY when a coverage manifest resolves;
  # Falsifier-B corpus supplies none, so this code never executes there).
  local cov_schema
  cov_schema="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/manifest/coverage-manifest.schema.yaml"
  if [[ ! -r "$cov_schema" ]]; then
    echo "verify-d6-gate: coverage DENIED — frozen coverage schema not found: $cov_schema (cannot validate coverage manifest)" >&2
    return 1
  fi
  if ! command -v check-jsonschema >/dev/null 2>&1; then
    echo "verify-d6-gate: coverage DENIED — check-jsonschema unavailable; strict-P3 closure must not proceed on an UNVALIDATED coverage manifest (install: pip install check-jsonschema)" >&2
    return 1
  fi
  if ! check-jsonschema --schemafile "$cov_schema" "$cov_manifest" >/dev/null 2>&1; then
    echo "verify-d6-gate: coverage DENIED — coverage manifest fails schema validation against $cov_schema: $cov_manifest" >&2
    echo "verify-d6-gate: (re-run for detail: check-jsonschema --schemafile $cov_schema $cov_manifest)" >&2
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

# §3.2/§7.1 (B3): the CLAIMED tree/scope digests. These are
# manifest-asserted; the gate RECOMPUTES them from live git + the declared
# pathspec and compares (forged digests are rejected). We surface the
# claimed values so the bash side can verify the binding.
reviewed_tree = doc.get("reviewed_tree_digest")
if isinstance(reviewed_tree, str) and reviewed_tree.startswith("sha256:"):
    emit("claimed_reviewed_tree_digest", reviewed_tree)
review_scope = doc.get("review_scope_digest")
if isinstance(review_scope, str) and review_scope.startswith("sha256:"):
    emit("claimed_review_scope_digest", review_scope)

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

# §3.2 fail-closed (B1): path_coverage is a REQUIRED proof field for
# coverage_complete:true. Absent (or not a non-empty list) ⇒ no path proven
# reviewed ⇒ deny.
pc = doc.get("path_coverage")
emit("path_coverage_present", "1" if isinstance(pc, list) and len(pc) > 0 else "0")

# C2-D4-R2 B4: surface the per-path coverage entries so the gate can VERIFY
# coverage, not just presence. For each well-formed record emit
#   pc_entry <reviewed-bit> <path>
# where <reviewed-bit> is "1" iff reviewed is True. A missing/false/non-bool
# reviewed becomes "0" and is NOT proof of review per L2 section 1.1. The
# unique-by-path invariant is enforced here because draft-07 cannot express
# key-uniqueness: a second record for an already-seen path emits pc_dup so the
# gate denies. A duplicate path could otherwise mark one governed path both
# reviewed and unreviewed, defeating gap detection.
if isinstance(pc, list):
    seen_paths = set()
    for entry in pc:
        if not isinstance(entry, dict):
            continue
        p = entry.get("path")
        if not isinstance(p, str) or not p:
            continue
        if p in seen_paths:
            emit("pc_dup", p)
            continue
        seen_paths.add(p)
        reviewed_bit = "1" if entry.get("reviewed") is True else "0"
        emit("pc_entry", f"{reviewed_bit}\t{p}")

# §3.2 (B1): distinguish ABSENT coverage_complete (⇒ false ⇒ deny) from an
# explicit `coverage_complete: true`. Absent must NOT be treated as
# acceptable just because the live diff is quiet.
emit("coverage_complete_present", "1" if "coverage_complete" in doc else "0")
emit("self_asserted_complete", "1" if doc.get("coverage_complete") is True else "0")
COVPARSE
)"

  # Decode the fixed protocol into bash state.
  local sha_ack_present=0 diff_present=0 govern_present=0 recorded_quiet=0
  local reviewed_treeish="" target_treeish="" self_asserted=0 parse_err=""
  local path_coverage_present=0 complete_present=0 pc_dup_found=0
  local claimed_reviewed_tree_digest="" claimed_review_scope_digest=""
  local -a includes=() excludes=()
  local key val
  while IFS=$'\t' read -r key val; do
    case "$key" in
      ERR) parse_err="$val" ;;
      sha_ack_override_present) sha_ack_present="$val" ;;
      diff_predicate_present) diff_present="$val" ;;
      governed_pathspec_present) govern_present="$val" ;;
      path_coverage_present) path_coverage_present="$val" ;;
      coverage_complete_present) complete_present="$val" ;;
      recorded_quiet) recorded_quiet="$val" ;;
      reviewed_treeish) reviewed_treeish="$val" ;;
      target_treeish) target_treeish="$val" ;;
      claimed_reviewed_tree_digest) claimed_reviewed_tree_digest="$val" ;;
      claimed_review_scope_digest) claimed_review_scope_digest="$val" ;;
      include) includes+=("$val") ;;
      exclude) excludes+=("$val") ;;
      self_asserted_complete) self_asserted="$val" ;;
      pc_dup) pc_dup_found=1 ;;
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

  # §3.2 fail-closed (B1): an ABSENT `coverage_complete` is treated as FALSE
  # and DENIES closure — absence is never silence, and a quiet live diff does
  # NOT make a manifest that never asserted coverage_complete acceptable. A
  # bare/explicit `coverage_complete: true` is required (the schema B1
  # conditional additionally requires it carry its proof fields).
  if [[ "$complete_present" != "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — coverage_complete absent ⇒ treated as false (fail-closed, L2 §3.2)" >&2
    return 1
  fi
  if [[ "$self_asserted" != "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — coverage_complete is not true (L2 §3.2)" >&2
    return 1
  fi

  # §3.2 fail-closed: the proof fields MUST be present.
  if [[ "$govern_present" != "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — governed_code_pathspec absent ⇒ scope unproven (fail-closed, L2 §3.2)" >&2
    return 1
  fi
  # §3.2 fail-closed (B1): path_coverage is a REQUIRED proof field. Absent ⇒
  # no governed path proven reviewed ⇒ deny. Previously the gate never checked
  # it, so a quiet diff certified closure with NO per-path coverage proof.
  if [[ "$path_coverage_present" != "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — path_coverage absent ⇒ no path proven reviewed (fail-closed, L2 §3.2)" >&2
    return 1
  fi
  # C2-D4-R2 (B4): §1.1 unique-by-`path` invariant. A duplicate path could mark
  # one governed path both reviewed and unreviewed in the same manifest,
  # defeating gap detection — draft-07 can't express key-uniqueness, so the
  # verifier MUST enforce it. Deny on any duplicate path.
  if [[ "$pc_dup_found" == "1" ]]; then
    echo "verify-d6-gate: coverage DENIED — path_coverage carries a duplicate path (§1.1 unique-by-path invariant violated)" >&2
    return 1
  fi
  if [[ "$diff_present" != "1" || -z "$reviewed_treeish" || -z "$target_treeish" ]]; then
    echo "verify-d6-gate: coverage DENIED — diff_quiet_predicate / tree endpoints absent ⇒ coverage gap (fail-closed, L2 §3.2)" >&2
    return 1
  fi

  # §7.2 tree-identity: BOTH reviewed_treeish AND target_treeish MUST resolve
  # to git TREE objects. A commit-shaped SHA (same hex shape) is REJECTED. We
  # bind to the reviewed/target trees (code identity), never to a commit.
  # (B2: previously only reviewed_treeish was type-checked, so a
  # target_treeish carrying a commit OID passed.)
  local rt_type tt_type
  if ! rt_type="$(git cat-file -t "$reviewed_treeish" 2>/dev/null)"; then
    echo "verify-d6-gate: coverage DENIED — reviewed_treeish $reviewed_treeish is not a known git object (tree-identity, L2 §7.2)" >&2
    return 1
  fi
  if [[ "$rt_type" != "tree" ]]; then
    echo "verify-d6-gate: coverage DENIED — reviewed_treeish $reviewed_treeish is a '$rt_type', not a tree (commit-SHA rejected, L2 §7.2)" >&2
    return 1
  fi
  if ! tt_type="$(git cat-file -t "$target_treeish" 2>/dev/null)"; then
    echo "verify-d6-gate: coverage DENIED — target_treeish $target_treeish is not a known git object (tree-identity, L2 §7.2)" >&2
    return 1
  fi
  if [[ "$tt_type" != "tree" ]]; then
    echo "verify-d6-gate: coverage DENIED — target_treeish $target_treeish is a '$tt_type', not a tree (commit-SHA rejected, L2 §7.2)" >&2
    return 1
  fi

  # Assemble the governed pathspec (include then exclude, verbatim — exclude
  # entries already carry git's :(exclude)/:! magic). Used by BOTH the B3
  # digest recompute and the §4 diff-quiet recompute below.
  local -a pathspec_args=()
  local p
  for p in "${includes[@]}"; do pathspec_args+=("$p"); done
  for p in "${excludes[@]}"; do pathspec_args+=("$p"); done

  # C2-D4-R2 (B4): the repo's canonical EMPTY-TREE OID (object-format aware —
  # SHA-1 or SHA-256), used below to enumerate the governed FILE set as a diff
  # of the empty tree against the reviewed tree. Computed from git, not a
  # hard-coded SHA-1 constant, so it is correct for SHA-256 repos too.
  local EMPTY_TREE_OID
  if ! EMPTY_TREE_OID="$(git hash-object -t tree /dev/null 2>/dev/null)"; then
    echo "verify-d6-gate: coverage DENIED — could not resolve the canonical empty-tree OID for governed-file enumeration" >&2
    return 1
  fi

  # §7.1 (B3): VERIFY the tree/scope digest binding instead of trusting the
  # manifest's claimed digests. We RECOMPUTE, from live git + the declared
  # pathspec:
  #   - the canonical governed-tree LISTING digest of reviewed_treeish, and
  #   - the length-prefixed review-scope digest of the include/exclude set,
  # then compare to the manifest's claimed reviewed_tree_digest /
  # review_scope_digest (mismatch ⇒ forged ⇒ deny). We also REJECT a
  # governed pathspec that resolves to an EMPTY/nonexistent scope over the
  # reviewed tree (coverage over nothing cannot be certified). The recompute
  # is a pure function of git object content + the recorded pathspec (no eval;
  # ls-tree output is fed to a constrained python reader on stdin).
  if [[ -z "$claimed_reviewed_tree_digest" || -z "$claimed_review_scope_digest" ]]; then
    echo "verify-d6-gate: coverage DENIED — reviewed_tree_digest / review_scope_digest absent ⇒ binding unproven (fail-closed, L2 §3.2/§7.1)" >&2
    return 1
  fi

  # Materialize the raw `git ls-tree -z` bytes for the reviewed tree over the
  # governed scope into a temp file (NUL bytes don't survive a bash variable).
  # NOTE: `git ls-tree` does NOT support exclude (`:(exclude)`/`:!`) pathspec
  # magic — it errors on it — so we enumerate with the INCLUDE pathspecs only
  # and apply the EXCLUDE pathspecs as a post-filter in the python reader
  # (mirroring git's exclude semantics). This yields the §7.1 canonical
  # governed-tree listing (include minus exclude). The constrained reader
  # hashes from these files; nothing is eval'd.
  local b3_data
  b3_data="$(mktemp "${TMPDIR:-/tmp}/c2-b3-XXXXXX")"
  if ! git ls-tree -r -t -z --full-tree "$reviewed_treeish" -- "${includes[@]}" >"$b3_data" 2>/dev/null; then
    rm -f "$b3_data"
    echo "verify-d6-gate: coverage DENIED — git ls-tree failed over the governed include pathspec on reviewed tree $reviewed_treeish" >&2
    return 1
  fi

  # Serialize the scope entries (`<kind>\t<pathspec>`, NUL-terminated) to a
  # second temp file so arbitrary pathspec bytes (incl. embedded newlines)
  # are unambiguous to the reader.
  local b3_scope
  b3_scope="$(mktemp "${TMPDIR:-/tmp}/c2-scope-XXXXXX")"
  local e
  for e in "${includes[@]:-}"; do [[ -n "$e" ]] && printf 'include\t%s\0' "$e" >>"$b3_scope"; done
  for e in "${excludes[@]:-}"; do [[ -n "$e" ]] && printf 'exclude\t%s\0' "$e" >>"$b3_scope"; done

  # Recompute both digests from live git + the declared pathspec (§7.1
  # canonical preimages). argv: <ls-tree-z-file> <scope-file>. The python
  # script comes via heredoc on stdin; the data comes via argv files (so the
  # heredoc and the data never contend for stdin). The reader applies the
  # EXCLUDE pathspecs as a post-filter (git ls-tree can't), prints the
  # filtered-record COUNT first (0 ⇒ empty governed scope ⇒ deny), then the
  # tree digest, then the scope digest.
  # Run the reader writing to a temp file (NOT captured via $() — bash 3.2's
  # command-substitution parser mis-scans a heredoc that contains unbalanced
  # parens, so we redirect to a file and read it back with sed).
  local b3_out
  b3_out="$(mktemp "${TMPDIR:-/tmp}/c2-b3out-XXXXXX")"
  python3 - "$b3_data" "$b3_scope" >"$b3_out" 2>/dev/null <<'B3PY'
import hashlib, sys

with open(sys.argv[1], "rb") as f:
    lstree = f.read()
with open(sys.argv[2], "rb") as f:
    scope_lines = f.read()

# Parse the scope entries; keep raw include/exclude pathspec bytes.
includes = []
excludes = []
for line in scope_lines.split(b"\x00"):
    if not line:
        continue
    kind, _, pathspec = line.partition(b"\t")
    if kind == b"include":
        includes.append(pathspec)
    elif kind == b"exclude":
        excludes.append(pathspec)

def strip_magic(ps: bytes) -> bytes:
    # Normalize git exclude magic to the bare glob:
    #   :(exclude)<glob> | :(exclude,...)<glob> | :!<glob> | <glob>
    if ps.startswith(b":("):
        end = ps.find(b")")
        if end != -1:
            ps = ps[end + 1:]
    elif ps.startswith(b":!"):
        ps = ps[2:]
    elif ps.startswith(b":"):
        ps = ps[1:]
    # A trailing slash means the directory subtree.
    if ps.endswith(b"/"):
        ps = ps + b"**"
    return ps

def wild_to_re(glob: bytes):
    # Translate a git-style pathspec glob to a regex over the full path.
    # `**` matches across `/`; `*` matches within a path segment; `?` one char.
    import re
    out = []
    i = 0
    n = len(glob)
    while i < n:
        c = glob[i:i+1]
        if c == b"*":
            if glob[i+1:i+2] == b"*":
                out.append(b".*")
                i += 2
                # swallow a following slash so `**/` matches zero dirs too
                if glob[i:i+1] == b"/":
                    i += 1
                continue
            out.append(b"[^/]*")
        elif c == b"?":
            out.append(b"[^/]")
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile(b"^" + b"".join(out) + b"(/.*)?$")

exclude_res = [wild_to_re(strip_magic(x)) for x in excludes]

def excluded(path: bytes) -> bool:
    return any(r.match(path) for r in exclude_res)

# --- reviewed_tree_digest: NUL field+record listing, path-sorted (§7.1) ---
# Apply the exclude post-filter (git ls-tree can't honor exclude magic).
NUL = b"\x00"
recs = []
for rec in lstree.split(b"\x00"):
    if not rec:
        continue
    # `<mode> SP <type> SP <object> TAB <path>`
    meta, _, path = rec.partition(b"\t")
    parts = meta.split(b" ")
    if len(parts) < 3:
        continue
    if excluded(path):
        continue
    mode, typ, obj = parts[0], parts[1], parts[2]
    block = mode + NUL + typ + NUL + obj + NUL + path + NUL
    recs.append((path, block))
recs.sort(key=lambda x: x[0])
tree_digest = "sha256:" + hashlib.sha256(b"".join(b for _, b in recs)).hexdigest()

# --- review_scope_digest: length-prefixed, combined-set byte sort (§7.1) ---
LF = b"\n"
blocks = []
for kind, ps in [(b"include", p) for p in includes] + [(b"exclude", p) for p in excludes]:
    blocks.append(
        str(len(kind)).encode() + LF + kind + LF
        + str(len(ps)).encode() + LF + ps
    )
blocks.sort()
scope_digest = "sha256:" + hashlib.sha256(b"".join(blocks)).hexdigest()

print(len(recs))
print(tree_digest)
print(scope_digest)
B3PY
  local recomputed_count recomputed_tree_digest recomputed_scope_digest
  recomputed_count="$(sed -n '1p' "$b3_out")"
  recomputed_tree_digest="$(sed -n '2p' "$b3_out")"
  recomputed_scope_digest="$(sed -n '3p' "$b3_out")"
  rm -f "$b3_data" "$b3_scope" "$b3_out"

  # B3: an EMPTY governed set means the pathspec resolves to nothing in the
  # reviewed tree (e.g. include narrowed to a nonexistent path, or excluded
  # away entirely). Coverage over nothing is not certifiable — deny BEFORE
  # accepting the digests.
  if [[ "$recomputed_count" == "0" ]]; then
    echo "verify-d6-gate: coverage DENIED — governed_code_pathspec resolves to an EMPTY scope on reviewed tree $reviewed_treeish (cannot certify coverage over nothing, L2 §5/§7.1)" >&2
    return 1
  fi

  if [[ "$recomputed_tree_digest" != "$claimed_reviewed_tree_digest" ]]; then
    echo "verify-d6-gate: coverage DENIED — reviewed_tree_digest binding FORGED: manifest claims $claimed_reviewed_tree_digest but live git recomputes $recomputed_tree_digest (L2 §7.1)" >&2
    return 1
  fi
  if [[ "$recomputed_scope_digest" != "$claimed_review_scope_digest" ]]; then
    echo "verify-d6-gate: coverage DENIED — review_scope_digest binding FORGED: manifest claims $claimed_review_scope_digest but recomputes $recomputed_scope_digest (L2 §7.1)" >&2
    return 1
  fi

  # --- C2-D4-R3 (B5): governed-scope SHRINK guard (L2 §5 over-broad-exclude) -
  # B3 above proves the manifest's digests are HONEST for the scope it DECLARES.
  # But an honest digest over a SHRUNK scope is still a bypass: a stale reviewed
  # tree passes by listing `include: scripts/**` while adding `:(exclude)`
  # entries for exactly the changed code files. Those files then drop out of the
  # §7.1 listing, the B4 per-path set, AND the §4 `git diff --quiet` — drift
  # hidden, gate exits 0. L2 §5 forbids this: excludes may ONLY carve out the
  # canonical NON-CODE surfaces (docs/, review-board/); an exclude that removes
  # governed CODE is a SCOPE ERROR (coverage only ADDS strictness, never shrinks
  # the governed set).
  #
  # Two enforcements, both pure functions of live git + the declared pathspec:
  #   (1) Required-prefix MUST: docs/ and review-board/ must EACH be covered by
  #       some exclude entry (accepting :(exclude)/:!/trailing-slash spellings).
  #   (2) Over-broad-exclude rejection: compute the files the excludes REMOVE
  #       from the include set (include-only set MINUS include+exclude set), on
  #       BOTH the reviewed tree and HEAD (so a path that DIFFERS between them is
  #       caught either way). Any removed path NOT under a canonical non-code
  #       surface is a governed CODE path being shrunk out ⇒ deny.
  # `git diff --name-only` honors :(exclude) magic natively (same enumeration
  # semantics the B4 / §4 steps use). No eval; pathspecs are data after `--`.

  # Canonical non-code surfaces coverage may legitimately exclude (L2 §5). A
  # removed path is only OK if it lives under one of these subtrees.
  local -a c2_noncode_prefixes=("docs/" "review-board/")

  # (1) Required-prefix MUST — each canonical non-code prefix must be covered by
  # some exclude entry. We normalize each exclude to its bare glob (strip
  # :(...)/:! magic and a trailing slash) and accept it as covering a prefix if
  # the glob is that prefix, that prefix + a wildcard tail, or the bare dir.
  local req_prefix bare ex_entry covered
  for req_prefix in "${c2_noncode_prefixes[@]}"; do
    covered=0
    local dir="${req_prefix%/}"   # e.g. docs
    for ex_entry in "${excludes[@]:-}"; do
      [[ -z "$ex_entry" ]] && continue
      bare="$ex_entry"
      # Strip git exclude magic: :(exclude,...) | :! | leading :
      case "$bare" in
        ":("*) bare="${bare#*)}" ;;
        ":!"*) bare="${bare#:!}" ;;
        ":"*)  bare="${bare#:}" ;;
      esac
      # Normalize a trailing slash (directory subtree) to the bare dir form.
      bare="${bare%/}"
      bare="${bare%/\*\*}"   # docs/** -> docs
      bare="${bare%/\*}"     # docs/*  -> docs
      if [[ "$bare" == "$dir" ]]; then
        covered=1
        break
      fi
    done
    if [[ "$covered" != "1" ]]; then
      echo "verify-d6-gate: coverage DENIED — governed_code_pathspec excludes do NOT cover the required non-code prefix '$req_prefix' (L2 §5: docs/ and review-board/ MUST each be excluded so coverage is code-only)" >&2
      return 1
    fi
  done

  # (2) Over-broad-exclude rejection. Enumerate, on a given tree:
  #   I  = files matched by INCLUDE-only (no excludes)
  #   E  = files matched by INCLUDE + the manifest's EXCLUDES
  # The removed set R = I \ E is exactly what the excludes carved out. Any
  # removed path NOT under a canonical non-code surface is governed CODE that
  # the manifest shrank out of scope ⇒ scope error. We check on BOTH the
  # reviewed tree AND HEAD so a path that differs between them (the drift-hiding
  # case) is caught regardless of which endpoint it exists on.
  local c2_shrink_tree
  for c2_shrink_tree in "$reviewed_treeish" "HEAD"; do
    local c2_inc_only c2_inc_exc c2_shrink_out
    c2_inc_only="$(mktemp "${TMPDIR:-/tmp}/c2-incl-XXXXXX")"
    c2_inc_exc="$(mktemp "${TMPDIR:-/tmp}/c2-inclexc-XXXXXX")"
    c2_shrink_out="$(mktemp "${TMPDIR:-/tmp}/c2-shrink-XXXXXX")"
    if ! git diff --name-only -z "$EMPTY_TREE_OID" "$c2_shrink_tree" -- "${includes[@]}" >"$c2_inc_only" 2>/dev/null; then
      rm -f "$c2_inc_only" "$c2_inc_exc" "$c2_shrink_out"
      echo "verify-d6-gate: coverage DENIED — could not enumerate the INCLUDE-only governed scope on $c2_shrink_tree (L2 §5 scope-shrink guard)" >&2
      return 1
    fi
    if ! git diff --name-only -z "$EMPTY_TREE_OID" "$c2_shrink_tree" -- "${pathspec_args[@]}" >"$c2_inc_exc" 2>/dev/null; then
      rm -f "$c2_inc_only" "$c2_inc_exc" "$c2_shrink_out"
      echo "verify-d6-gate: coverage DENIED — could not enumerate the INCLUDE+EXCLUDE governed scope on $c2_shrink_tree (L2 §5 scope-shrink guard)" >&2
      return 1
    fi
    # Reader: prints the FIRST removed (I \ E) path that is NOT under any
    # canonical non-code prefix, or nothing. argv: <include-only> <inc+exc>
    # <prefix...>. NUL-delimited git output is read as argv FILES (the heredoc
    # owns stdin). Redirect to a file (not $()) — bash 3.2 parser + heredoc.
    python3 - "$c2_inc_only" "$c2_inc_exc" "${c2_noncode_prefixes[@]}" >"$c2_shrink_out" 2>/dev/null <<'B5PY'
import sys
with open(sys.argv[1], "rb") as f:
    inc_only = [p for p in f.read().split(b"\x00") if p]
with open(sys.argv[2], "rb") as f:
    inc_exc = set(p for p in f.read().split(b"\x00") if p)
prefixes = [p.encode("utf-8") for p in sys.argv[3:]]
# R = I \ E : paths the excludes carved out of the include set.
removed = [p for p in inc_only if p not in inc_exc]
# A removed path is LEGITIMATE only if it lives under a canonical non-code
# surface; otherwise it is governed CODE shrunk out of scope ⇒ scope error.
for p in removed:
    if not any(p == pre.rstrip(b"/") or p.startswith(pre) for pre in prefixes):
        sys.stdout.write(p.decode("utf-8", "replace"))
        break
B5PY
    local c2_offender
    c2_offender="$(cat "$c2_shrink_out")"
    rm -f "$c2_inc_only" "$c2_inc_exc" "$c2_shrink_out"
    if [[ -n "$c2_offender" ]]; then
      echo "verify-d6-gate: coverage DENIED — over-broad exclude SHRINKS governed scope: code path '$c2_offender' (on $c2_shrink_tree) is removed by an exclude but is NOT a canonical non-code surface (docs/, review-board/). Excludes may only carve out non-code; removing governed code is a SCOPE ERROR (L2 §5)" >&2
      return 1
    fi
  done

  # --- C2-D4-R2 (B4): VERIFY per-path coverage, not just presence -----------
  # The pre-fix gate reduced path_coverage to a "non-empty list present" bit,
  # so a manifest whose path_coverage was [{path: <governed>, reviewed: false}]
  # — or that simply omitted a governed path — still closed strict D.6. That is
  # NOT proof the board reviewed the governed code (L2 §1.1, §3.2). Here we
  # require that EVERY governed code path has a path_coverage entry with
  # `reviewed: true`. Any governed path ABSENT from path_coverage, or present
  # with `reviewed: false`, is a coverage gap ⇒ deny.
  #
  # Governed-FILE enumeration: we enumerate the governed code FILES present in
  # the reviewed tree with the SAME pathspec semantics the §4 diff-quiet
  # predicate uses — i.e. `git diff` over the include/exclude `pathspec_args`,
  # NOT the §7.1 ls-tree listing. (ls-tree treats a `dir/**` include literally
  # and would under-enumerate to the single `dir` tree node, whereas `git diff`
  # — the predicate that DEFINES coverage — expands it to every file under the
  # scope. The two must agree on WHAT is governed, so coverage is checked over
  # the diff's file set.) We diff the canonical EMPTY tree against the reviewed
  # tree, which lists exactly the governed FILES present in the reviewed tree
  # (every file is an "add" relative to the empty tree); exclude magic is
  # honored natively by git. `-z` keeps arbitrary path bytes intact. No eval.
  local b4_gov b4_parsed b4_out
  b4_gov="$(mktemp "${TMPDIR:-/tmp}/c2-b4gov-XXXXXX")"
  if ! git diff --name-only -z "$EMPTY_TREE_OID" "$reviewed_treeish" -- "${pathspec_args[@]}" >"$b4_gov" 2>/dev/null; then
    rm -f "$b4_gov"
    echo "verify-d6-gate: coverage DENIED — could not enumerate governed code files over the reviewed tree $reviewed_treeish (L2 §1.1)" >&2
    return 1
  fi
  # The reviewed:true path set is recovered DIRECTLY from the COVPARSE protocol
  # output (`$parsed`) by the python reader — NOT from a bash variable, because
  # bash silently DROPS NUL bytes from variables (which would run all paths
  # together and defeat the per-path comparison). The reader reads the governed
  # FILE set (NUL-delimited git output) and the COVPARSE lines (LF-delimited
  # `pc_entry\t<bit>\t<path>` records) as argv FILES (the heredoc owns stdin),
  # compares them, and prints the first uncovered governed file or empty. We
  # redirect to a temp file rather than capture via $() — bash 3.2's
  # command-substitution parser mis-scans a heredoc containing unbalanced parens
  # (same pattern as B3PY above).
  b4_parsed="$(mktemp "${TMPDIR:-/tmp}/c2-b4parsed-XXXXXX")"
  b4_out="$(mktemp "${TMPDIR:-/tmp}/c2-b4out-XXXXXX")"
  printf '%s\n' "$parsed" >"$b4_parsed"
  python3 - "$b4_gov" "$b4_parsed" >"$b4_out" 2>/dev/null <<'B4PY'
import sys
with open(sys.argv[1], "rb") as f:
    governed = [p for p in f.read().split(b"\x00") if p]
# Recover the reviewed:true path set from the COVPARSE `pc_entry` lines:
#   pc_entry \t <reviewed-bit> \t <path>
# Only reviewed-bit == "1" counts; <path> may itself contain tabs, so split at
# most twice and keep the remainder verbatim. (path bytes are UTF-8 from YAML.)
reviewed = set()
with open(sys.argv[2], "rb") as f:
    for raw in f.read().split(b"\n"):
        if not raw.startswith(b"pc_entry\t"):
            continue
        parts = raw.split(b"\t", 2)
        if len(parts) == 3 and parts[1] == b"1" and parts[2]:
            reviewed.add(parts[2])
# A governed file proves reviewed ONLY if it has a reviewed:true path_coverage
# entry. Absent OR reviewed:false ⇒ first uncovered file reported ⇒ deny.
# An empty governed FILE set is itself a coverage gap (nothing proven reviewed):
# emit a sentinel so the gate denies rather than vacuously passing.
if not governed:
    sys.stdout.write("\t__EMPTY_GOVERNED_SET__")
else:
    for p in governed:
        if p not in reviewed:
            sys.stdout.write(p.decode("utf-8", "replace"))
            break
B4PY
  local uncovered
  uncovered="$(cat "$b4_out")"
  rm -f "$b4_gov" "$b4_parsed" "$b4_out"
  if [[ "$uncovered" == $'\t__EMPTY_GOVERNED_SET__' ]]; then
    echo "verify-d6-gate: coverage DENIED — governed code FILE set is empty over the reviewed tree $reviewed_treeish (no path proven reviewed, L2 §1.1/§3.2)" >&2
    return 1
  fi
  if [[ -n "$uncovered" ]]; then
    echo "verify-d6-gate: coverage DENIED — governed code path '$uncovered' is not proven reviewed (absent from path_coverage OR reviewed:false ⇒ coverage gap, L2 §1.1/§3.2)" >&2
    return 1
  fi

  # §4 derive-never-trust: RECOMPUTE the diff-quiet predicate over live
  # git. The reviewed TREE vs HEAD over the governed code-only pathspec.
  # git diff --quiet exits 0 iff there is NO governed-code drift. We use
  # the include/exclude pathspecs verbatim (exclude entries already carry
  # git's :(exclude)/:! magic), passed as data after a `--` separator.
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
    regression_script="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/verify-fix-summary-regressions.sh"
    if [[ ! -x "$regression_script" && ! -r "$regression_script" ]]; then
      echo "verify-d6-gate: verify-fix-summary-regressions.sh missing alongside this script" >&2
      exit 1
    fi
    python3 - "$target" "$effective_manifest" "$regression_script" <<'REGRESSION_ROW'
import re
import shlex
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("verify-d6-gate: pyyaml is required for EH-15-A regression row validation", file=sys.stderr)
    sys.exit(2)

target = Path(sys.argv[1]).resolve()
manifest_path = Path(sys.argv[2]).resolve()
regression_script = Path(sys.argv[3]).resolve()
BUNDLE = regression_script.parents[1]
ROW_TEXT = "d.4 regression coverage verified"
SCRIPT_NAME = "verify-fix-summary-regressions.sh"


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


def gate_rows(text):
    lines = text.splitlines()
    in_section = False
    header = None
    rows = []
    row_lines = []
    for line_no, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_section:
            if stripped.lower().startswith("## gate table"):
                in_section = True
            continue
        if stripped.startswith("## "):
            break
        if not stripped.startswith("|"):
            continue
        cells = split_row(stripped)
        if not cells:
            continue
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if is_separator(stripped):
            continue
        rows.append(cells)
        row_lines.append(line_no)
    return header or [], rows, row_lines


def repo_resolve(value, base=None):
    p = Path(value)
    if p.is_absolute():
        return p.resolve()
    bases = []
    if base is not None:
        bases.append(base)
    bases.extend([manifest_path.parent, target.parent, BUNDLE, Path.cwd()])
    for candidate_base in bases:
        candidate = (candidate_base / p).resolve()
        if candidate.exists():
            return candidate
    return (bases[0] / p).resolve() if bases else p.resolve()


try:
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
except Exception as exc:
    print(f"verify-d6-gate: cannot parse manifest for regression row validation: {exc}", file=sys.stderr)
    sys.exit(2)

artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), dict) else {}
fix_summary = artifacts.get("fix_summary")
requires_regression_row = (
    isinstance(fix_summary, str)
    and fix_summary.strip()
    and version_tuple(manifest.get("manifest_version")) >= (2, 0, 0)
)
if not requires_regression_row:
    sys.exit(0)

expected_fix_summary = repo_resolve(fix_summary, manifest_path.parent)
text = target.read_text(encoding="utf-8")
headers, rows, line_numbers = gate_rows(text)
required_columns = {"prerequisite", "evidence class", "reproduction"}
missing = required_columns - set(headers)
if missing:
    print(
        f"verify-d6-gate: {target}: Gate table missing columns needed for EH-15-A regression row: {sorted(missing)}",
        file=sys.stderr,
    )
    sys.exit(1)
idx = {name: headers.index(name) for name in required_columns}
row_re = re.compile(rf"^{re.escape(ROW_TEXT)}(\s*[—\-:.]\s+.+)?$")

matching = []
for line_no, row in zip(line_numbers, rows):
    if len(row) <= max(idx.values()):
        continue
    prereq = row[idx["prerequisite"]].replace("`", "").strip().lower()
    norm = re.sub(r"\s+", " ", prereq)
    if row_re.match(norm):
        matching.append((line_no, row))

if not matching:
    print(
        f"verify-d6-gate: {target}: --strict-p3 with v2.0.0+ fix summary requires a Gate-table row whose Prerequisite is 'D.4 regression coverage verified' and Evidence class is 'command-exit-0'",
        file=sys.stderr,
    )
    sys.exit(1)
if len(matching) > 1:
    print(
        f"verify-d6-gate: {target}: found {len(matching)} D.4 regression coverage rows; expected exactly one",
        file=sys.stderr,
    )
    sys.exit(1)

line_no, row = matching[0]
evclass = row[idx["evidence class"]].strip("`").strip()
if evclass != "command-exit-0":
    print(
        f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage row Evidence class {evclass!r} (expected 'command-exit-0')",
        file=sys.stderr,
    )
    sys.exit(1)

repro = row[idx["reproduction"]].strip().strip("`").strip()
try:
    tokens = shlex.split(repro)
except ValueError as exc:
    print(
        f"verify-d6-gate: {target}:{line_no}: cannot parse D.4 regression coverage Reproduction cell: {exc}",
        file=sys.stderr,
    )
    sys.exit(1)

script_index = None
for i, token in enumerate(tokens):
    if Path(token).name == SCRIPT_NAME:
        script_index = i
        break
if script_index is None:
    print(
        f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage Reproduction must invoke {SCRIPT_NAME}",
        file=sys.stderr,
    )
    sys.exit(1)

args = tokens[script_index + 1 :]
if not args:
    print(
        f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage Reproduction must pass --manifest <path> or a fix-summary path",
        file=sys.stderr,
    )
    sys.exit(1)
if args[0] == "--manifest":
    if len(args) < 2:
        print(
            f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage Reproduction has --manifest without a path",
            file=sys.stderr,
        )
        sys.exit(1)
    row_manifest = repo_resolve(args[1])
    if row_manifest != manifest_path:
        print(
            f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage row references manifest {row_manifest}, expected {manifest_path}",
            file=sys.stderr,
        )
        sys.exit(1)
else:
    row_fix_summary = repo_resolve(args[0])
    if row_fix_summary != expected_fix_summary:
        print(
            f"verify-d6-gate: {target}:{line_no}: D.4 regression coverage row references fix summary {row_fix_summary}, expected {expected_fix_summary}",
            file=sys.stderr,
        )
        sys.exit(1)
sys.exit(0)
REGRESSION_ROW
    echo "verify-d6-gate: --strict-p3 verifying D.4 regression coverage"
    bash "$regression_script" --manifest "$effective_manifest"
    falsification_script="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/verify-falsification-loop.sh"
    if [[ ! -x "$falsification_script" && ! -r "$falsification_script" ]]; then
      echo "verify-d6-gate: verify-falsification-loop.sh missing alongside this script" >&2
      exit 1
    fi
    python3 - "$target" "$effective_manifest" "$falsification_script" <<'FALSIFICATION_ROW'
import re
import shlex
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("verify-d6-gate: pyyaml is required for V2-I127 falsification row validation", file=sys.stderr)
    sys.exit(2)

target = Path(sys.argv[1]).resolve()
manifest_path = Path(sys.argv[2]).resolve()
falsification_script = Path(sys.argv[3]).resolve()
BUNDLE = falsification_script.parents[1]
ROW_TEXT = "advisory falsification blockers resolved"
SCRIPT_NAME = "verify-falsification-loop.sh"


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


def gate_rows(text):
    lines = text.splitlines()
    in_section = False
    header = None
    rows = []
    row_lines = []
    for line_no, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not in_section:
            if stripped.lower().startswith("## gate table"):
                in_section = True
            continue
        if stripped.startswith("## "):
            break
        if not stripped.startswith("|"):
            continue
        cells = split_row(stripped)
        if not cells:
            continue
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if is_separator(stripped):
            continue
        rows.append(cells)
        row_lines.append(line_no)
    return header or [], rows, row_lines


def repo_resolve(value, base=None):
    p = Path(value)
    if p.is_absolute():
        return p.resolve()
    bases = []
    if base is not None:
        bases.append(base)
    bases.extend([manifest_path.parent, target.parent, BUNDLE, Path.cwd()])
    for candidate_base in bases:
        candidate = (candidate_base / p).resolve()
        if candidate.exists():
            return candidate
    return (bases[0] / p).resolve() if bases else p.resolve()


try:
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
except Exception as exc:
    print(f"verify-d6-gate: cannot parse manifest for falsification row validation: {exc}", file=sys.stderr)
    sys.exit(2)

advisory = manifest.get("advisory_falsification") if isinstance(manifest.get("advisory_falsification"), dict) else {}
post_board = advisory.get("post_board") if isinstance(advisory.get("post_board"), dict) else {}
requires_falsification_row = (
    version_tuple(manifest.get("manifest_version")) >= (2, 1, 0)
    or bool(post_board.get("required"))
)
if not requires_falsification_row:
    sys.exit(0)

text = target.read_text(encoding="utf-8")
headers, rows, line_numbers = gate_rows(text)
required_columns = {"prerequisite", "evidence class", "reproduction"}
missing = required_columns - set(headers)
if missing:
    print(
        f"verify-d6-gate: {target}: Gate table missing columns needed for V2-I127 falsification row: {sorted(missing)}",
        file=sys.stderr,
    )
    sys.exit(1)
idx = {name: headers.index(name) for name in required_columns}
row_re = re.compile(rf"^{re.escape(ROW_TEXT)}(\s*[—\-:.]\s+.+)?$")

matching = []
for line_no, row in zip(line_numbers, rows):
    if len(row) <= max(idx.values()):
        continue
    prereq = row[idx["prerequisite"]].replace("`", "").strip().lower()
    norm = re.sub(r"\s+", " ", prereq)
    if row_re.match(norm):
        matching.append((line_no, row))

if not matching:
    print(
        f"verify-d6-gate: {target}: --strict-p3 with v2.1.0+ advisory falsification requires a Gate-table row whose Prerequisite is 'Advisory falsification blockers resolved' and Evidence class is 'command-exit-0'",
        file=sys.stderr,
    )
    sys.exit(1)
if len(matching) > 1:
    print(
        f"verify-d6-gate: {target}: found {len(matching)} advisory falsification rows; expected exactly one",
        file=sys.stderr,
    )
    sys.exit(1)

line_no, row = matching[0]
evclass = row[idx["evidence class"]].strip("`").strip()
if evclass != "command-exit-0":
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification row Evidence class {evclass!r} (expected 'command-exit-0')",
        file=sys.stderr,
    )
    sys.exit(1)

repro = row[idx["reproduction"]].strip().strip("`").strip()
try:
    tokens = shlex.split(repro)
except ValueError as exc:
    print(
        f"verify-d6-gate: {target}:{line_no}: cannot parse advisory falsification Reproduction cell: {exc}",
        file=sys.stderr,
    )
    sys.exit(1)

script_index = None
for i, token in enumerate(tokens):
    if Path(token).name == SCRIPT_NAME:
        script_index = i
        break
if script_index is None:
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification Reproduction must invoke {SCRIPT_NAME}",
        file=sys.stderr,
    )
    sys.exit(1)

args = tokens[script_index + 1 :]
if "--manifest" not in args:
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification Reproduction must pass --manifest <path>",
        file=sys.stderr,
    )
    sys.exit(1)
manifest_idx = args.index("--manifest")
if manifest_idx + 1 >= len(args):
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification Reproduction has --manifest without a path",
        file=sys.stderr,
    )
    sys.exit(1)
row_manifest = repo_resolve(args[manifest_idx + 1])
if row_manifest != manifest_path:
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification row references manifest {row_manifest}, expected {manifest_path}",
        file=sys.stderr,
    )
    sys.exit(1)

stage = "post_board"
if "--stage" in args:
    stage_idx = args.index("--stage")
    if stage_idx + 1 >= len(args):
        print(
            f"verify-d6-gate: {target}:{line_no}: advisory falsification Reproduction has --stage without a value",
            file=sys.stderr,
        )
        sys.exit(1)
    stage = args[stage_idx + 1].replace("-", "_")
if stage != "post_board":
    print(
        f"verify-d6-gate: {target}:{line_no}: advisory falsification row must verify stage post_board, got {stage!r}",
        file=sys.stderr,
    )
    sys.exit(1)
sys.exit(0)
FALSIFICATION_ROW
    echo "verify-d6-gate: --strict-p3 verifying advisory falsification loop"
    bash "$falsification_script" --manifest "$effective_manifest" --stage post_board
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
