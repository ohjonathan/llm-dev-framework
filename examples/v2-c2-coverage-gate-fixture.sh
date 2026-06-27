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

# Compute the CANONICAL §7.1 digests (review_scope_digest / reviewed_tree_digest)
# for a tree + governed pathspec, so the CLEAN manifest carries REAL digests
# the gate's B3 binding check will accept. The recipe MIRRORS the gate exactly,
# including the ls-tree-can't-exclude workaround: ls-tree is run with the
# INCLUDE pathspecs only, and the EXCLUDE pathspecs are applied as a post-filter.
#   review_scope_digest = sha256 of the length-prefixed scope serialization of
#     the (kind, pathspec) entries, combined-set byte-sorted.
#   reviewed_tree_digest = sha256 of the NUL-field/record canonical listing of
#     the include-then-exclude-filtered records, per-record
#     `<mode> NUL <type> NUL <object> NUL <path> NUL`, path-sorted.
# Args: <tree> then scope entries each prefixed `include\t` / `exclude\t`.
# Emits two lines: scope_digest then tree_digest.
compute_digests() {
  local tree="$1"; shift
  local scope_file lstree_file
  scope_file="$(mktemp "${TMPDIR:-/tmp}/c2fx-scope-XXXXXX")"
  lstree_file="$(mktemp "${TMPDIR:-/tmp}/c2fx-lstree-XXXXXX")"
  local entry
  local -a includes=()
  for entry in "$@"; do
    printf '%s\0' "$entry" >>"$scope_file"
    case "$entry" in include$'\t'*) includes+=("${entry#include$'\t'}") ;; esac
  done
  git -C "$bundle" ls-tree -r -t -z --full-tree "$tree" -- "${includes[@]}" >"$lstree_file" 2>/dev/null
  python3 - "$lstree_file" "$scope_file" <<'PY'
import hashlib, re, sys
with open(sys.argv[1], "rb") as f: lstree = f.read()
with open(sys.argv[2], "rb") as f: scope = f.read()
LF = b"\n"; NUL = b"\x00"
includes = []; excludes = []
for line in scope.split(b"\x00"):
    if not line: continue
    kind, _, ps = line.partition(b"\t")
    (includes if kind == b"include" else excludes).append(ps)
def strip_magic(ps):
    if ps.startswith(b":("):
        end = ps.find(b")")
        if end != -1: ps = ps[end+1:]
    elif ps.startswith(b":!"): ps = ps[2:]
    elif ps.startswith(b":"): ps = ps[1:]
    if ps.endswith(b"/"): ps = ps + b"**"
    return ps
def wild_to_re(g):
    out=[]; i=0; n=len(g)
    while i<n:
        c=g[i:i+1]
        if c==b"*":
            if g[i+1:i+2]==b"*":
                out.append(b".*"); i+=2
                if g[i:i+1]==b"/": i+=1
                continue
            out.append(b"[^/]*")
        elif c==b"?": out.append(b"[^/]")
        else: out.append(re.escape(c))
        i+=1
    return re.compile(b"^"+b"".join(out)+b"(/.*)?$")
ex=[wild_to_re(strip_magic(x)) for x in excludes]
def excluded(p): return any(r.match(p) for r in ex)
# scope digest
blocks=[]
for kind,ps in [(b"include",p) for p in includes]+[(b"exclude",p) for p in excludes]:
    blocks.append(str(len(kind)).encode()+LF+kind+LF+str(len(ps)).encode()+LF+ps)
blocks.sort()
print("sha256:" + hashlib.sha256(b"".join(blocks)).hexdigest())
# tree digest
recs=[]
for rec in lstree.split(b"\x00"):
    if not rec: continue
    meta,_,path=rec.partition(b"\t"); parts=meta.split(b" ")
    if len(parts)<3 or excluded(path): continue
    recs.append((path, parts[0]+NUL+parts[1]+NUL+parts[2]+NUL+path+NUL))
recs.sort(key=lambda x:x[0])
print("sha256:" + hashlib.sha256(b"".join(b for _, b in recs)).hexdigest())
PY
  rm -f "$scope_file" "$lstree_file"
}

# Governed scope for the CLEAN manifest: scripts/** with docs/review-board
# excluded. Compute the real digests over the live HEAD tree.
clean_scope=( $'include\tscripts/**' $'exclude\t:(exclude)docs/**' $'exclude\t:(exclude)review-board/**' )
clean_digests="$(compute_digests "$head_tree" "${clean_scope[@]}")"
clean_scope_digest="$(printf '%s\n' "$clean_digests" | sed -n '1p')"
clean_tree_digest="$(printf '%s\n' "$clean_digests" | sed -n '2p')"

# C2-D4-R2 (B4): the gate now VERIFIES that EVERY governed code FILE is
# reviewed:true in path_coverage (not just that path_coverage is non-empty).
# Enumerate the governed FILE set with the SAME pathspec semantics the gate
# uses (a `git diff` of the canonical empty tree vs the reviewed tree over the
# include/exclude pathspec) and emit a complete `reviewed: true` path_coverage
# block for the CLEAN manifest. This MIRRORS the gate's B4 enumeration exactly.
empty_tree_oid="$(git -C "$bundle" hash-object -t tree /dev/null)"
emit_full_path_coverage() {
  # args: <tree> <include...> -- <exclude...>  → emits YAML path_coverage block.
  local tree="$1"; shift
  local -a inc=() exc=() acc=("inc")
  local a
  for a in "$@"; do
    if [[ "$a" == "--" ]]; then acc=("exc"); continue; fi
    if [[ "${acc[0]}" == "inc" ]]; then inc+=("$a"); else exc+=("$a"); fi
  done
  echo "path_coverage:"
  git -C "$bundle" diff --name-only -z "$empty_tree_oid" "$tree" -- "${inc[@]}" "${exc[@]}" \
    | while IFS= read -r -d '' f; do
        printf '  - path: "%s"\n    reviewed: true\n' "$f"
      done
}
clean_path_coverage="$(emit_full_path_coverage "$head_tree" "scripts/**" -- ":(exclude)docs/**" ":(exclude)review-board/**")"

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
reviewed_tree_digest: "$clean_tree_digest"
review_scope_digest: "$clean_scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
$clean_path_coverage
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
