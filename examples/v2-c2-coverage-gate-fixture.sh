#!/usr/bin/env bash
# v2 Wave 1 C2 (#86) — coverage_complete D.6 gate fixture (LIVE git).
#
# Exercises the ADDITIVE coverage closure conjunct in
# scripts/verify-d6-gate.sh end-to-end against LIVE git:
#   D.6 closure = strict_p3_core AND coverage_complete.
#
# Cases (each asserts an EXACT exit code from verify-d6-gate.sh):
#   1. CLEAN  — reviewed_treeish = live HEAD^{tree}, governed scripts/**:
#               git diff --quiet HEAD^{tree} HEAD -- 'scripts/**' is quiet
#               ⇒ coverage_complete=true; combined with a passing
#               strict_p3_core deliverable ⇒ exit 0.
#   2. DRIFT  — reviewed_treeish = canonical git EMPTY TREE over scripts/**
#               ⇒ NOT quiet ⇒ coverage_complete=false ⇒ exit 1, EVEN THOUGH
#               strict_p3_core would pass. (Committed manifest:
#               examples/v2-c2-coverage-manifest-drift.yaml.)
#   3. ABSENT — closure-proof fields omitted ⇒ fail-closed ⇒ exit 1.
#   4. OVERRIDE — sha_ack_override present ⇒ forced false ⇒ exit 1 (§6).
#   5. COMMIT-SHA — reviewed_treeish = live HEAD commit OID (a commit, not
#               a tree) ⇒ rejected by `git cat-file -t == tree` ⇒ exit 1
#               (§7.2 tree-identity; commit-SHA rejection).
#
# All cases pin the SAME passing strict_p3_core deliverable
# (manifest-strict-happy.yaml, --skip-dispatch-verification under the
# LLM_DEV_TEST_FIXTURE env-guard), so the ONLY thing that changes the
# outcome is the coverage face — proving coverage ADDS strictness without
# touching strict_p3_core.
#
# Exit convention (matches verify-all.sh):
#   0 — all cases behaved as expected
#   1 — a case diverged
#   2 — a required dependency / fixture is missing (SKIP)

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
gate="$bundle/scripts/verify-d6-gate.sh"
target="$bundle/examples/d6-strict-fixture-passing.md"
deliverable="$bundle/examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml"

drift_manifest="$bundle/examples/v2-c2-coverage-manifest-drift.yaml"
absent_manifest="$bundle/examples/v2-c2-coverage-manifest-absent-fields.yaml"
override_manifest="$bundle/examples/v2-c2-coverage-manifest-sha-ack-override.yaml"

for f in "$gate" "$target" "$deliverable" "$drift_manifest" "$absent_manifest" "$override_manifest"; do
  if [[ ! -r "$f" ]]; then
    echo "SKIP v2-c2-coverage-gate-fixture: missing $f" >&2
    exit 2
  fi
done
if ! command -v git >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-gate-fixture: git not available" >&2
  exit 2
fi
if ! git -C "$bundle" rev-parse --git-dir >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-gate-fixture: not a git work tree" >&2
  exit 2
fi

head_tree="$(git -C "$bundle" rev-parse 'HEAD^{tree}')"
head_commit="$(git -C "$bundle" rev-parse HEAD)"

fail=0

# run_gate <label> <expected_exit> -- <gate args...>
run_gate() {
  local label="$1" want="$2"; shift 2
  [[ "$1" == "--" ]] && shift
  local got=0
  ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$gate" "$@" ) >/dev/null 2>&1 || got=$?
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $label exit=$got"
  else
    echo "  FAIL $label expected=$want got=$got" >&2
    fail=1
  fi
}

# Write a CLEAN coverage manifest with the LIVE HEAD tree as the reviewed
# tree, governed over scripts/** (quiet against HEAD by construction).
tmp_clean="$(mktemp "${TMPDIR:-/tmp}/c2-clean-XXXXXX.yaml")"
tmp_commit="$(mktemp "${TMPDIR:-/tmp}/c2-commit-XXXXXX.yaml")"
trap 'rm -f "$tmp_clean" "$tmp_commit"' EXIT

cat >"$tmp_clean" <<YAML
schema_version: 1
run_id: wave1-c2-coverage-clean-live
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "sha256:1111111111111111111111111111111111111111111111111111111111111111"
review_scope_digest: "sha256:2222222222222222222222222222222222222222222222222222222222222222"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
path_coverage:
  - path: "scripts/verify-d6-gate.sh"
    reviewed: true
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

# COMMIT-SHA manifest: reviewed_treeish is the live HEAD *commit* OID
# (same hex shape as a tree, but `git cat-file -t` == commit) ⇒ rejected.
cat >"$tmp_commit" <<YAML
schema_version: 1
run_id: wave1-c2-coverage-commit-sha
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "sha256:1111111111111111111111111111111111111111111111111111111111111111"
review_scope_digest: "sha256:2222222222222222222222222222222222222222222222222222222222222222"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
path_coverage:
  - path: "scripts/verify-d6-gate.sh"
    reviewed: true
diff_quiet_predicate:
  reviewed_treeish: "$head_commit"
  target_treeish: "$head_commit"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

echo "::: v2-c2-coverage-gate-fixture :::"
echo "  (HEAD tree=$head_tree  HEAD commit=$head_commit)"

common=(--strict-p3 --skip-dispatch-verification --manifest "$deliverable")

# 1. CLEAN ⇒ coverage_complete=true AND strict_p3_core passes ⇒ exit 0.
run_gate "clean (live HEAD tree, quiet)" 0 -- "${common[@]}" --coverage-manifest "$tmp_clean" "$target"

# 2. DRIFT ⇒ coverage_complete=false ⇒ exit 1 (strict_p3_core still passes).
run_gate "drift (empty tree vs HEAD)" 1 -- "${common[@]}" --coverage-manifest "$drift_manifest" "$target"

# 3. ABSENT closure fields ⇒ fail-closed ⇒ exit 1.
run_gate "absent coverage fields (fail-closed)" 1 -- "${common[@]}" --coverage-manifest "$absent_manifest" "$target"

# 4. sha_ack_override present ⇒ forced false ⇒ exit 1 (§6).
run_gate "sha_ack_override (forced false)" 1 -- "${common[@]}" --coverage-manifest "$override_manifest" "$target"

# 5. reviewed_treeish is a COMMIT OID ⇒ tree-identity rejection ⇒ exit 1.
run_gate "commit-SHA reviewed_treeish (rejected)" 1 -- "${common[@]}" --coverage-manifest "$tmp_commit" "$target"

# 6. CONTROL — same passing deliverable with NO coverage manifest ⇒ exit 0
#    (byte-identical pre-C2 strict_p3_core path; coverage not applicable).
run_gate "no coverage manifest (pre-C2 path)" 0 -- "${common[@]}" "$target"

if [[ "$fail" -ne 0 ]]; then
  echo "FAIL v2-c2-coverage-gate-fixture" >&2
  exit 1
fi
echo "PASS v2-c2-coverage-gate-fixture"
exit 0
