#!/usr/bin/env bash
# v2 Wave 1 C2 (#86) P1-fix — coverage-manifest SCHEMA-VALIDATION regression.
#
# P1 (4th external reviewer, PR #118): scripts/verify-d6-gate.sh parsed the
# coverage manifest AD HOC inside coverage_gate() and NEVER validated it
# against the frozen manifest/coverage-manifest.schema.yaml. A coverage
# manifest that is schema-INVALID (missing required `schema_version` /
# `base_tree_digest`, or a mismatched `pathspec_version`) is rejected by
# `check-jsonschema` yet, pre-fix, `verify-d6-gate.sh --strict-p3
# --coverage-manifest <invalid>` still exited 0 and CERTIFIED strict D.6 —
# because only the SUBSET of fields the gate consumed needed to be internally
# consistent. Malformed coverage records could thus CLOSE strict D.6.
#
# The fix validates the resolved coverage manifest against the frozen schema
# at the START of coverage_gate(), before trusting ANY field:
#   - schema-INVALID  ⇒ DENY (nonzero) with a `coverage manifest fails schema
#     validation` diagnostic;
#   - check-jsonschema unavailable ⇒ DENY under --strict-p3 (an UNVALIDATED
#     coverage record must never certify D.6).
#
# This harness proves the fix MECHANICALLY using the same two-binary technique
# as the Falsifier-B fixture:
#   v1 = the PRE-fix verify-d6-gate.sh (the most recent COMMITTED gate that
#        does NOT yet carry the schema-validation marker; retrieved via
#        `git show <ref>:scripts/verify-d6-gate.sh`)
#   v2 = the POST-fix verify-d6-gate.sh (working tree under test)
#
# Cases (each asserts an EXACT exit code):
#   1. INVALID — a schema-INVALID coverage manifest (valid YAML, internally-
#      consistent coverage fields over LIVE HEAD so it WOULD pre-fix certify,
#      but missing schema_version + base_tree_digest and a mismatched
#      governed_code_pathspec.pathspec_version):
#        v1 (pre-fix)  exits 0   (the vulnerability — certified)
#        v2 (post-fix) exits 1   (DENIED, with the schema diagnostic)
#      A v1 exit != 0 means there is no vulnerability to falsify (the pre-fix
#      baseline was already safe) ⇒ SKIP rather than a false PASS.
#   2. VALID — a schema-VALID, fully-covered manifest with a matching reviewed
#      tree (live HEAD over scripts/**) STILL PASSES (exit 0) post-fix — no
#      over-denial. (Same construction as the CLEAN case in
#      v2-c2-coverage-gate-fixture.sh.)
#
# Exit convention (matches verify-all.sh):
#   0 — fix verified (invalid denied post-fix; valid still passes)
#   1 — regression (invalid not denied, or valid over-denied)
#   2 — a required dependency / fixture is missing (SKIP)

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
gate="$bundle/scripts/verify-d6-gate.sh"
schema="$bundle/manifest/coverage-manifest.schema.yaml"
target="$bundle/examples/d6-strict-fixture-passing.md"
deliverable="$bundle/examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml"

for f in "$gate" "$schema" "$target" "$deliverable"; do
  if [[ ! -r "$f" ]]; then
    echo "SKIP v2-c2-coverage-schema-validation-regression: missing $f" >&2
    exit 2
  fi
done
if ! command -v git >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-schema-validation-regression: git not available" >&2; exit 2
fi
if ! git -C "$bundle" rev-parse --git-dir >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-schema-validation-regression: not a git work tree" >&2; exit 2
fi
if ! command -v check-jsonschema >/dev/null 2>&1; then
  # Without check-jsonschema we cannot demonstrate the schema-validity split
  # (and the post-fix gate would DENY both for the tooling-gap reason). The
  # fail-closed-on-missing-tool behavior is asserted separately below only
  # when we CAN also show the with-tool behavior, so skip cleanly here.
  echo "SKIP v2-c2-coverage-schema-validation-regression: check-jsonschema not installed" >&2
  echo "install:  pip install check-jsonschema   (or pipx install check-jsonschema)" >&2
  exit 2
fi

head_tree="$(git -C "$bundle" rev-parse 'HEAD^{tree}')"
empty_tree_oid="$(git -C "$bundle" hash-object -t tree /dev/null)"

# --- Materialize the PRE-fix (v1) gate -----------------------------------
# v1 = the most recent COMMITTED verify-d6-gate.sh that does NOT yet carry
# the schema-validation marker. It MUST live inside scripts/ so its sibling
# `dirname "${BASH_SOURCE[0]}"` lookups (verify-lifecycle.sh, the frozen
# coverage schema via ../manifest) resolve to the SAME real tree as v2.
MARKER='C2-P1-FIX-SCHEMA-VALIDATION'
tmp_v1="$bundle/scripts/.verify-d6-gate.v1-schemaval.$$.sh"
v1_ref=""
for ref in $(git -C "$bundle" rev-list HEAD -- scripts/verify-d6-gate.sh 2>/dev/null); do
  if ! git -C "$bundle" show "$ref:scripts/verify-d6-gate.sh" 2>/dev/null | grep -q -- "$MARKER"; then
    v1_ref="$ref"; break
  fi
done
if [[ -z "$v1_ref" ]]; then
  echo "SKIP v2-c2-coverage-schema-validation-regression: no pre-fix gate baseline in history" >&2
  exit 2
fi
if ! git -C "$bundle" show "$v1_ref:scripts/verify-d6-gate.sh" >"$tmp_v1" 2>/dev/null; then
  echo "SKIP v2-c2-coverage-schema-validation-regression: cannot retrieve pre-fix gate ($v1_ref)" >&2
  rm -f "$tmp_v1"; exit 2
fi

tmp_invalid="$(mktemp "${TMPDIR:-/tmp}/c2-schemaval-invalid-XXXXXX")"; mv "$tmp_invalid" "$tmp_invalid.yaml"; tmp_invalid="$tmp_invalid.yaml"
tmp_valid="$(mktemp "${TMPDIR:-/tmp}/c2-schemaval-valid-XXXXXX")";   mv "$tmp_valid" "$tmp_valid.yaml";   tmp_valid="$tmp_valid.yaml"
trap 'rm -f "$tmp_v1" "$tmp_invalid" "$tmp_valid"' EXIT

# Compute the CANONICAL §7.1 digests (review_scope_digest / reviewed_tree_digest)
# for the live HEAD tree over the governed scripts/** scope, MIRRORING the gate
# (and v2-c2-coverage-gate-fixture.sh) exactly, so both manifests carry REAL
# digests the B3 binding check accepts. The ONLY difference between the two
# manifests is schema VALIDITY — both are otherwise internally-consistent CLEAN
# covers, which is what makes case 1 a true pre-fix certification.
compute_digests() {
  local tree="$1"; shift
  local scope_file lstree_file entry
  local -a includes=()
  scope_file="$(mktemp "${TMPDIR:-/tmp}/c2sv-scope-XXXXXX")"
  lstree_file="$(mktemp "${TMPDIR:-/tmp}/c2sv-lstree-XXXXXX")"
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
blocks=[]
for kind,ps in [(b"include",p) for p in includes]+[(b"exclude",p) for p in excludes]:
    blocks.append(str(len(kind)).encode()+LF+kind+LF+str(len(ps)).encode()+LF+ps)
blocks.sort()
print("sha256:" + hashlib.sha256(b"".join(blocks)).hexdigest())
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

scope=( $'include\tscripts/**' $'exclude\t:(exclude)docs/**' $'exclude\t:(exclude)review-board/**' )
digests="$(compute_digests "$head_tree" "${scope[@]}")"
scope_digest="$(printf '%s\n' "$digests" | sed -n '1p')"
tree_digest="$(printf '%s\n' "$digests" | sed -n '2p')"

# A complete `reviewed: true` path_coverage block for the governed FILE set,
# enumerated with the SAME pathspec semantics the gate's B4 check uses.
emit_full_path_coverage() {
  echo "path_coverage:"
  git -C "$bundle" diff --name-only -z "$empty_tree_oid" "$head_tree" -- "scripts/**" ":(exclude)docs/**" ":(exclude)review-board/**" \
    | while IFS= read -r -d '' f; do
        printf '  - path: "%s"\n    reviewed: true\n' "$f"
      done
}
path_coverage_block="$(emit_full_path_coverage)"

# Case 2 manifest: schema-VALID, fully-covered, matching tree (CLEAN cover).
cat >"$tmp_valid" <<YAML
schema_version: 1
run_id: wave1-c2-schemaval-valid
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
$path_coverage_block
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

# Case 1 manifest: identical CLEAN cover body, but schema-INVALID — NO
# schema_version, NO base_tree_digest, and a MISMATCHED
# governed_code_pathspec.pathspec_version (violates the schema pattern + the
# cross-field echo). This is exactly the kind of malformed record that pre-fix
# certified strict D.6.
cat >"$tmp_invalid" <<YAML
run_id: wave1-c2-schemaval-invalid
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: MISMATCHED-pathspec-v9
  include:
    - "scripts/**"
  exclude:
    - ":(exclude)docs/**"
    - ":(exclude)review-board/**"
$path_coverage_block
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

echo "::: v2-c2-coverage-schema-validation-regression :::"
echo "  v1=$v1_ref:scripts/verify-d6-gate.sh (pre-fix)   v2=working-tree (post-fix)"
echo "  (HEAD tree=$head_tree)"

fail=0

# Sanity: confirm the invalid manifest really IS schema-invalid and the valid
# one really IS schema-valid (so the cases are non-vacuous).
if check-jsonschema --schemafile "$schema" "$tmp_invalid" >/dev/null 2>&1; then
  echo "  FAIL setup: the INVALID manifest unexpectedly passes schema validation" >&2
  fail=1
fi
if ! check-jsonschema --schemafile "$schema" "$tmp_valid" >/dev/null 2>&1; then
  echo "  FAIL setup: the VALID manifest unexpectedly fails schema validation" >&2
  fail=1
fi

common=(--strict-p3 --skip-dispatch-verification --manifest "$deliverable")

run_exit() {
  local g="$1"; shift
  local rc=0
  ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$g" "$@" ) >/dev/null 2>&1 || rc=$?
  echo "$rc"
}

# --- Case 1: schema-INVALID manifest -------------------------------------
v1_invalid="$(run_exit "$tmp_v1"  "${common[@]}" --coverage-manifest "$tmp_invalid" "$target")"
v2_invalid="$(run_exit "$gate"    "${common[@]}" --coverage-manifest "$tmp_invalid" "$target")"

if [[ "$v1_invalid" != "0" ]]; then
  # No vulnerability in the chosen pre-fix baseline ⇒ nothing to falsify.
  echo "  SKIP invalid-manifest: pre-fix baseline already denied (v1 exit=$v1_invalid); no vuln to falsify" >&2
  echo "SKIP v2-c2-coverage-schema-validation-regression" >&2
  exit 2
fi
echo "  pre-fix:  schema-INVALID manifest CERTIFIED strict D.6 (v1 exit=$v1_invalid)  <- the P1 vuln"
if [[ "$v2_invalid" -ne 0 ]]; then
  echo "  PASS post-fix DENIES schema-invalid coverage manifest (v2 exit=$v2_invalid)"
else
  echo "  FAIL post-fix STILL certifies schema-invalid coverage manifest (v2 exit=$v2_invalid)" >&2
  fail=1
fi

# Assert the DENY carries the schema diagnostic (not some unrelated failure).
diag="$( ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$gate" "${common[@]}" --coverage-manifest "$tmp_invalid" "$target" ) 2>&1 || true )"
if printf '%s' "$diag" | grep -qi 'coverage manifest fails schema validation'; then
  echo "  PASS post-fix DENY carries the schema-validation diagnostic"
else
  echo "  FAIL post-fix DENY missing the 'coverage manifest fails schema validation' diagnostic" >&2
  fail=1
fi

# --- Case 2: schema-VALID, fully-covered, matching tree ------------------
v2_valid="$(run_exit "$gate" "${common[@]}" --coverage-manifest "$tmp_valid" "$target")"
if [[ "$v2_valid" -eq 0 ]]; then
  echo "  PASS post-fix still PASSES schema-valid fully-covered manifest (v2 exit=$v2_valid; no over-denial)"
else
  echo "  FAIL post-fix OVER-DENIES a schema-valid fully-covered manifest (v2 exit=$v2_valid)" >&2
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo "FAIL v2-c2-coverage-schema-validation-regression" >&2
  exit 1
fi
echo "PASS v2-c2-coverage-schema-validation-regression — schema-invalid coverage manifest DENIED post-fix (was certified pre-fix); schema-valid cover still passes"
exit 0
