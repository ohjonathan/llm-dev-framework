#!/usr/bin/env bash
# v2 Wave 1 C2 (#86) — D.4 BLOCKER REGRESSIONS (codex Board-B repros).
#
# Proves the three codex adversarial Board-B blockers are CLOSED, and that
# each fix is LOAD-BEARING. For every repro we run the EXACT codex command
# against TWO gate binaries and assert the verdict MOVED the right way:
#   v1 = the PRE-FIX verify-d6-gate.sh (most recent committed gate that does
#        NOT carry the C2-D4-BLOCKER-FIX-B1B2B3 sentinel) — exits 0 (the bug)
#   v2 = the POST-FIX verify-d6-gate.sh (working tree under test) — exits 1
# A repro that already exits 1 under v1 would be vacuous; the v1==0 assertion
# guarantees the test actually exercises the historical hole.
#
# Blockers / repros (each: v1 MUST be 0, v2 MUST be 1):
#   B1a — coverage_complete:true, quiet tree, valid governed_code_pathspec,
#         but NO path_coverage (§3.2 + schema B1: proof field required).
#   B1b — path_coverage present but NO coverage_complete (§3.2: absent
#         coverage_complete ⇒ false ⇒ deny; a quiet live diff is NOT enough).
#   B2  — reviewed_treeish = HEAD tree, target_treeish = HEAD COMMIT OID
#         (§7.2: BOTH endpoints must be tree objects; commit rejected).
#   B3a — forged reviewed_tree_digest / review_scope_digest / base_tree_digest
#         over an otherwise-quiet tree (§7.1: recompute + compare; forged
#         digests rejected).
#   B3b — governed_code_pathspec.include narrowed to a NONEXISTENT path ⇒
#         empty governed scope (§5/§7.1: cannot certify coverage over nothing).
#
# Exit convention (matches verify-all.sh):
#   0 — every repro is closed (v1=0, v2=1) — all three blockers fixed
#   1 — a repro regressed (v2 did not deny) or the test was vacuous (v1!=0)
#   2 — a required dependency / fixture is missing (SKIP)

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
v2_gate="$bundle/scripts/verify-d6-gate.sh"
deliverable="examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml"
target="examples/d6-strict-fixture-passing.md"

if ! command -v git >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-blocker-regressions: git not available" >&2; exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-blocker-regressions: python3 not available" >&2; exit 2
fi
for f in "$v2_gate" "$bundle/$deliverable" "$bundle/$target"; do
  if [[ ! -r "$f" ]]; then
    echo "SKIP v2-c2-coverage-blocker-regressions: missing $f" >&2; exit 2
  fi
done
if ! git -C "$bundle" rev-parse --git-dir >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-blocker-regressions: not a git work tree" >&2; exit 2
fi

# Materialize the PRE-FIX (v1) gate: the most recent committed
# verify-d6-gate.sh that ALREADY carries the coverage flag (so it is a C2
# gate) but does NOT yet carry the D.4 blocker-fix sentinel. It MUST live
# inside scripts/ so its sibling verify-lifecycle.sh lookup resolves the same
# real directory as v2 (a /tmp copy would diverge for a PATH reason).
tmp_v1="$bundle/scripts/.verify-d6-gate.v1-blocker-regress.$$.sh"
trap 'rm -f "$tmp_v1"' EXIT
v1_ref=""
for ref in $(git -C "$bundle" rev-list HEAD -- scripts/verify-d6-gate.sh 2>/dev/null); do
  blob="$(git -C "$bundle" show "$ref:scripts/verify-d6-gate.sh" 2>/dev/null)" || continue
  # Must be a C2 coverage gate (has the flag) but pre-fix (no sentinel).
  if grep -q -- '--coverage-manifest' <<<"$blob" \
     && ! grep -q 'C2-D4-BLOCKER-FIX-B1B2B3' <<<"$blob"; then
    v1_ref="$ref"; break
  fi
done
if [[ -z "$v1_ref" ]]; then
  echo "SKIP v2-c2-coverage-blocker-regressions: no pre-fix C2 gate baseline in history" >&2; exit 2
fi
if ! git -C "$bundle" show "$v1_ref:scripts/verify-d6-gate.sh" >"$tmp_v1" 2>/dev/null; then
  echo "SKIP v2-c2-coverage-blocker-regressions: cannot retrieve pre-fix gate ($v1_ref)" >&2; exit 2
fi

# C2-D4-R2 (B4): a SECOND pre-fix baseline for the B4 repros — the most recent
# committed gate that ALREADY carries the round-1 D.4 fix (C2-D4-BLOCKER-FIX-
# B1B2B3) but does NOT yet carry the round-2 B4 marker (C2-D4-R2-FIX-B4). This
# is the gate that closed B1/B2/B3 yet still reduced path_coverage to a mere
# presence bit — so a reviewed:false / missing-path manifest STILL closed D.6
# under it (the codex round-2 hole). Keying B4's pre-fix baseline on this gate
# proves the B4 fix is load-bearing on top of round-1 (not vacuously inherited
# from the older B1 path_coverage-presence check).
tmp_v1_b4="$bundle/scripts/.verify-d6-gate.v1-b4-regress.$$.sh"
trap 'rm -f "$tmp_v1" "$tmp_v1_b4"' EXIT
v1_b4_ref=""
for ref in $(git -C "$bundle" rev-list HEAD -- scripts/verify-d6-gate.sh 2>/dev/null); do
  blob="$(git -C "$bundle" show "$ref:scripts/verify-d6-gate.sh" 2>/dev/null)" || continue
  if grep -q 'C2-D4-BLOCKER-FIX-B1B2B3' <<<"$blob" \
     && ! grep -q 'C2-D4-R2-FIX-B4' <<<"$blob"; then
    v1_b4_ref="$ref"; break
  fi
done
b4_enabled=1
if [[ -z "$v1_b4_ref" ]]; then
  echo "  (no round-1 (B1B2B3, pre-B4) gate baseline in history — B4 repros will SKIP)" >&2
  b4_enabled=0
elif ! git -C "$bundle" show "$v1_b4_ref:scripts/verify-d6-gate.sh" >"$tmp_v1_b4" 2>/dev/null; then
  echo "  (cannot retrieve round-1 pre-B4 gate ($v1_b4_ref) — B4 repros will SKIP)" >&2
  b4_enabled=0
fi

head_tree="$(git -C "$bundle" rev-parse 'HEAD^{tree}')"
head_commit="$(git -C "$bundle" rev-parse HEAD)"
empty_tree_digest="sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
empty_tree_oid="$(git -C "$bundle" hash-object -t tree /dev/null)"

# C2-D4-R2 (B4): emit a COMPLETE `reviewed: true` path_coverage block over the
# governed scripts/** scope, enumerated with the SAME pathspec semantics the
# gate's B4 check uses (a `git diff` of the empty tree vs HEAD over the
# include/exclude pathspec). Used to build the fully-covered (PASS) repro and,
# minus one entry, the missing-path (DENY) repro.
emit_full_pc() {
  echo "path_coverage:"
  git -C "$bundle" diff --name-only -z "$empty_tree_oid" "$head_tree" \
      -- "scripts/**" ":(exclude)docs/**" ":(exclude)review-board/**" \
    | while IFS= read -r -d '' f; do
        printf '  - path: "%s"\n    reviewed: true\n' "$f"
      done
}
# Same, but FLIP one governed file to reviewed:false (B4a) or DROP it (B4b).
# arg1: mode (false|drop), arg2: the governed path to target.
emit_pc_minus_one() {
  local mode="$1" target_path="$2"
  echo "path_coverage:"
  git -C "$bundle" diff --name-only -z "$empty_tree_oid" "$head_tree" \
      -- "scripts/**" ":(exclude)docs/**" ":(exclude)review-board/**" \
    | while IFS= read -r -d '' f; do
        if [[ "$f" == "$target_path" ]]; then
          case "$mode" in
            false) printf '  - path: "%s"\n    reviewed: false\n' "$f" ;;
            drop)  : ;;  # omit this governed path entirely
          esac
        else
          printf '  - path: "%s"\n    reviewed: true\n' "$f"
        fi
      done
}

# Compute the REAL §7.1 digests for the scripts/** governed scope over the
# live HEAD tree (mirrors the gate: ls-tree includes-only + exclude
# post-filter). The B1/B2/B3a repros carry these so they isolate the blocker
# under test (they would otherwise also trip B3's binding check).
scope_file="$(mktemp "${TMPDIR:-/tmp}/c2reg-scope-XXXXXX")"
lstree_file="$(mktemp "${TMPDIR:-/tmp}/c2reg-lstree-XXXXXX")"
digest_out="$(mktemp "${TMPDIR:-/tmp}/c2reg-dig-XXXXXX")"
{
  printf 'include\t%s\0' "scripts/**"
  printf 'exclude\t%s\0' ":(exclude)docs/**"
  printf 'exclude\t%s\0' ":(exclude)review-board/**"
} >>"$scope_file"
git -C "$bundle" ls-tree -r -t -z --full-tree "$head_tree" -- "scripts/**" >"$lstree_file" 2>/dev/null
python3 - "$lstree_file" "$scope_file" >"$digest_out" 2>/dev/null <<'PY'
import hashlib, re, sys
with open(sys.argv[1], "rb") as f: lstree = f.read()
with open(sys.argv[2], "rb") as f: scope = f.read()
LF = b"\n"; NUL = b"\x00"
inc = []; exc = []
for line in scope.split(b"\x00"):
    if not line: continue
    k, _, p = line.partition(b"\t")
    (inc if k == b"include" else exc).append(p)
def strip(ps):
    if ps.startswith(b":("):
        e = ps.find(b")")
        if e != -1: ps = ps[e+1:]
    elif ps.startswith(b":!"): ps = ps[2:]
    elif ps.startswith(b":"): ps = ps[1:]
    if ps.endswith(b"/"): ps += b"**"
    return ps
def w2r(g):
    o = []; i = 0
    while i < len(g):
        c = g[i:i+1]
        if c == b"*":
            if g[i+1:i+2] == b"*":
                o.append(b".*"); i += 2
                if g[i:i+1] == b"/": i += 1
                continue
            o.append(b"[^/]*")
        elif c == b"?": o.append(b"[^/]")
        else: o.append(re.escape(c))
        i += 1
    return re.compile(b"^" + b"".join(o) + b"(/.*)?$")
ex = [w2r(strip(x)) for x in exc]
def excl(p): return any(r.match(p) for r in ex)
blocks = []
for kind, ps in [(b"include", p) for p in inc] + [(b"exclude", p) for p in exc]:
    blocks.append(str(len(kind)).encode()+LF+kind+LF+str(len(ps)).encode()+LF+ps)
blocks.sort()
print("sha256:" + hashlib.sha256(b"".join(blocks)).hexdigest())  # scope
recs = []
for rec in lstree.split(b"\x00"):
    if not rec: continue
    m, _, path = rec.partition(b"\t"); pa = m.split(b" ")
    if len(pa) < 3 or excl(path): continue
    recs.append((path, pa[0]+NUL+pa[1]+NUL+pa[2]+NUL+path+NUL))
recs.sort(key=lambda x: x[0])
print("sha256:" + hashlib.sha256(b"".join(b for _, b in recs)).hexdigest())  # tree
PY
scope_digest="$(sed -n '1p' "$digest_out")"
tree_digest="$(sed -n '2p' "$digest_out")"
rm -f "$scope_file" "$lstree_file" "$digest_out"
if [[ -z "$scope_digest" || -z "$tree_digest" ]]; then
  echo "SKIP v2-c2-coverage-blocker-regressions: could not compute canonical digests" >&2; exit 2
fi

work="$(mktemp -d "${TMPDIR:-/tmp}/c2reg-XXXXXX")"
trap 'rm -f "$tmp_v1"; rm -rf "$work"' EXIT

# B1a — no path_coverage.
cat >"$work/b1a.yaml" <<YAML
schema_version: 1
run_id: c2-regress-b1a
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

# B1b — no coverage_complete.
cat >"$work/b1b.yaml" <<YAML
schema_version: 1
run_id: c2-regress-b1b
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
path_coverage:
  - path: "scripts/verify-d6-gate.sh"
    reviewed: true
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
YAML

# B2 — target_treeish is a commit OID.
cat >"$work/b2.yaml" <<YAML
schema_version: 1
run_id: c2-regress-b2
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
path_coverage:
  - path: "scripts/verify-d6-gate.sh"
    reviewed: true
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_commit"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

# B3a — forged tree/scope digests.
cat >"$work/b3a.yaml" <<YAML
schema_version: 1
run_id: c2-regress-b3a
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "sha256:dead0000000000000000000000000000000000000000000000000000beef0000"
review_scope_digest: "sha256:dead1111111111111111111111111111111111111111111111111111beef1111"
base_tree_digest: "sha256:dead2222222222222222222222222222222222222222222222222222beef2222"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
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

# B3b — nonexistent governed path ⇒ empty scope.
cat >"$work/b3b.yaml" <<YAML
schema_version: 1
run_id: c2-regress-b3b
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$empty_tree_digest"
review_scope_digest: "sha256:9999999999999999999999999999999999999999999999999999999999999999"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["nonexistent-dir-xyz/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
path_coverage:
  - path: "nonexistent-dir-xyz/foo"
    reviewed: true
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML

# --- C2-D4-R2 (B4) repros ------------------------------------------------
# These carry REAL §7.1 digests and a (near-)complete path_coverage so they
# pass B1/B2/B3 and isolate the path_coverage VERIFICATION hole. The governed
# scope is scripts/** (many files); the gate now requires EVERY governed file
# to be reviewed:true.
b4_target="scripts/verify-d6-gate.sh"   # a real governed file under scripts/**

# B4a — a governed path is present with reviewed:false (codex round-2 repro):
#   path_coverage[scripts/verify-d6-gate.sh].reviewed = false ⇒ NOT proof of
#   review ⇒ deny. (All other governed files reviewed:true, to isolate B4a.)
{
  cat <<YAML
schema_version: 1
run_id: c2-regress-b4a
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
YAML
  emit_pc_minus_one false "$b4_target"
  cat <<YAML
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML
} >"$work/b4a.yaml"

# B4b — a governed path is MISSING from path_coverage entirely ⇒ deny.
#   (scripts/verify-d6-gate.sh dropped; all other governed files reviewed:true.)
{
  cat <<YAML
schema_version: 1
run_id: c2-regress-b4b
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
YAML
  emit_pc_minus_one drop "$b4_target"
  cat <<YAML
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML
} >"$work/b4b.yaml"

# B4c — ALL governed paths reviewed:true + matching tree ⇒ PASS (post-fix).
#   The positive control: the fix denies gaps WITHOUT denying a fully-covered,
#   quiet, correctly-bound manifest.
{
  cat <<YAML
schema_version: 1
run_id: c2-regress-b4c
review_round: 1
deliverable_id: lifecycle-strict-happy-fixture
reviewed_tree_digest: "$tree_digest"
review_scope_digest: "$scope_digest"
base_tree_digest: "sha256:3333333333333333333333333333333333333333333333333333333333333333"
pathspec_version: coverage-pathspec-v1
governed_code_pathspec:
  pathspec_version: coverage-pathspec-v1
  include: ["scripts/**"]
  exclude: [":(exclude)docs/**", ":(exclude)review-board/**"]
YAML
  emit_full_pc
  cat <<YAML
diff_quiet_predicate:
  reviewed_treeish: "$head_tree"
  target_treeish: "$head_tree"
  pathspec_version: coverage-pathspec-v1
  quiet: true
coverage_complete: true
YAML
} >"$work/b4c.yaml"

echo "::: v2-c2-coverage-blocker-regressions :::"
echo "  v1=pre-fix $v1_ref   v2=working tree (post-fix)"
echo "  v1_b4=round-1 pre-B4 ${v1_b4_ref:-<none>}"
echo "  (HEAD tree=$head_tree  HEAD commit=$head_commit)"

# Run the EXACT codex command against a gate.
run_gate() {
  local gate="$1" man="$2" rc=0
  ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$gate" \
      --strict-p3 --skip-dispatch-verification \
      --manifest "$deliverable" --coverage-manifest "$man" "$target" ) >/dev/null 2>&1 || rc=$?
  echo "$rc"
}

fail=0
# check <label> <manifest>: v1 MUST be 0 (vuln present), v2 MUST be 1 (closed).
check() {
  local label="$1" man="$2"
  local v1 v2
  v1="$(run_gate "$tmp_v1" "$man")"
  v2="$(run_gate "$v2_gate" "$man")"
  if [[ "$v1" == "0" && "$v2" == "1" ]]; then
    echo "  PASS $label  v1(pre-fix)=$v1 (vuln) -> v2(post-fix)=$v2 (DENIED)"
  elif [[ "$v1" != "0" ]]; then
    echo "  FAIL $label  vacuous: pre-fix gate already denied (v1=$v1); repro does not exercise the hole" >&2
    fail=1
  else
    echo "  FAIL $label  NOT CLOSED: post-fix gate did not deny (v2=$v2, want 1)" >&2
    fail=1
  fi
}

check "B1a no path_coverage"            "$work/b1a.yaml"
check "B1b no coverage_complete"        "$work/b1b.yaml"
check "B2  commit target_treeish"       "$work/b2.yaml"
check "B3a forged tree/scope digests"   "$work/b3a.yaml"
check "B3b nonexistent-path empty scope" "$work/b3b.yaml"

# --- C2-D4-R2 (B4) checks ------------------------------------------------
# check_b4 <label> <manifest>: like check(), but the pre-fix baseline is the
# ROUND-1 (B1B2B3, pre-B4) gate — it closed B1/B2/B3 yet STILL closed D.6 on a
# reviewed:false / missing-path manifest (the codex round-2 hole). v1_b4 MUST
# be 0 (hole present), v2 (working tree) MUST be 1 (closed).
check_b4() {
  local label="$1" man="$2"
  if [[ "$b4_enabled" != "1" ]]; then
    echo "  SKIP $label  (no round-1 pre-B4 baseline in history)"
    return
  fi
  local v1 v2
  v1="$(run_gate "$tmp_v1_b4" "$man")"
  v2="$(run_gate "$v2_gate" "$man")"
  if [[ "$v1" == "0" && "$v2" == "1" ]]; then
    echo "  PASS $label  v1(round-1 pre-B4)=$v1 (hole) -> v2(post-fix)=$v2 (DENIED)"
  elif [[ "$v1" != "0" ]]; then
    echo "  FAIL $label  vacuous: round-1 gate already denied (v1=$v1); repro does not exercise the B4 hole" >&2
    fail=1
  else
    echo "  FAIL $label  NOT CLOSED: post-fix gate did not deny (v2=$v2, want 1)" >&2
    fail=1
  fi
}

check_b4 "B4a governed path reviewed:false" "$work/b4a.yaml"
check_b4 "B4b governed path missing from path_coverage" "$work/b4b.yaml"

# B4c — positive control: ALL governed paths reviewed:true + matching tree ⇒
# the POST-FIX gate must PASS (exit 0). Proves the B4 fix denies gaps WITHOUT
# over-denying a fully-covered, quiet, correctly-bound manifest.
b4c_rc="$(run_gate "$v2_gate" "$work/b4c.yaml")"
if [[ "$b4c_rc" == "0" ]]; then
  echo "  PASS B4c all-governed-paths reviewed:true  v2(post-fix)=$b4c_rc (PASS — full coverage accepted)"
else
  echo "  FAIL B4c all-governed-paths reviewed:true  v2(post-fix)=$b4c_rc (want 0 — full coverage wrongly denied)" >&2
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo "FAIL v2-c2-coverage-blocker-regressions — a Board-B blocker is not closed" >&2
  exit 1
fi
echo "PASS v2-c2-coverage-blocker-regressions — B1/B2/B3/B4 closed (pre-fix=0 -> post-fix=1 on every gap repro; full coverage still passes)"
exit 0
