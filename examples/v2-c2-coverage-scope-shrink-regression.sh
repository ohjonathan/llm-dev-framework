#!/usr/bin/env bash
# v2 Wave 1 C2 (#86) — D.4 ROUND-3 SCOPE-SHRINK regression (codex Board-B).
#
# Proves the codex round-3 scope-shrink BYPASS is CLOSED and the fix is
# LOAD-BEARING (L2 §5 over-broad-exclude rule). The hole: a STALE reviewed
# tree (governed code DID drift vs HEAD) PASSES the gate by SHRINKING the
# manifest's governed scope — it keeps `include: scripts/**` but adds
# over-broad `:(exclude)` entries for EXACTLY the changed code files. Those
# files then vanish from:
#   - the §7.1 reviewed_tree_digest / review_scope_digest (so B3 binding still
#     matches — the digests are HONEST over the shrunk scope),
#   - the B4 per-path governed FILE set (so no path_coverage is demanded), AND
#   - the §4 `git diff --quiet <reviewed_tree> HEAD` (so the drift is hidden and
#     the recomputed predicate reports quiet),
# and the gate exits 0 even though governed code drifted. L2 §5 makes this a
# SCOPE ERROR: excludes may ONLY carve out the canonical non-code surfaces
# (docs/, review-board/); an exclude that removes governed CODE silently shrinks
# the governed set, and coverage may only ADD strictness, never shrink it.
#
# This fixture builds the repro on a REAL stale tree (an ancestor commit whose
# scripts/** content differs from HEAD), with HONEST §7.1 digests over the
# shrunk scope and a FULL reviewed:true path_coverage for the shrunk file set —
# so it passes B1/B2/B3/B4 and isolates the §5 scope-shrink hole.
#
# For every repro we run the EXACT command against TWO gate binaries:
#   v1 = the ROUND-2 (B4) gate — the most recent committed verify-d6-gate.sh
#        that ALREADY carries the round-2 B4 marker (C2-D4-R2-FIX-B4) but does
#        NOT yet carry the round-3 marker (C2-D4-R3-FIX-B5-SCOPE-SHRINK). It is
#        the gate that closed B1/B2/B3/B4 yet still trusted the manifest's
#        include/exclude arrays verbatim — so the scope-shrink manifest STILL
#        closed D.6 under it. Keying the pre-fix baseline on this gate proves
#        the §5 fix is load-bearing on top of round-2 (not vacuously inherited).
#   v2 = the POST-FIX verify-d6-gate.sh (the working tree under test).
# A repro that already exits 1 under v1 would be vacuous; the v1==0 assertion
# guarantees the test exercises the historical hole.
#
# Repros:
#   B5a — DENY: scope-shrink manifest (stale tree + over-broad excludes for the
#         changed code files). v1 MUST be 0 (hole), v2 MUST be 1 (closed).
#   B5b — PASS (positive control): CANONICAL scope (only docs/ + review-board/
#         excluded), FULL reviewed:true path_coverage, matching tree (HEAD tree,
#         quiet against HEAD). v2 MUST be 0 — the §5 fix denies shrinks WITHOUT
#         over-denying a legitimate canonical-scope manifest.
#   B5c — DENY (required-prefix MUST): canonical-shaped scope but with the
#         `review-board/` exclude DROPPED ⇒ §5 required non-code prefix not
#         covered ⇒ deny. v1 MUST be 0 (round-2 gate never enforced the prefix
#         MUST), v2 MUST be 1.
#
# Exit convention (matches verify-all.sh):
#   0 — every repro behaved (B5a v1=0->v2=1, B5b v2=0, B5c v1=0->v2=1)
#   1 — a repro regressed / was vacuous
#   2 — a required dependency / fixture is missing (SKIP)

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
v2_gate="$bundle/scripts/verify-d6-gate.sh"
deliverable="examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml"
target="examples/d6-strict-fixture-passing.md"

if ! command -v git >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: git not available" >&2; exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: python3 not available" >&2; exit 2
fi
for f in "$v2_gate" "$bundle/$deliverable" "$bundle/$target"; do
  if [[ ! -r "$f" ]]; then
    echo "SKIP v2-c2-coverage-scope-shrink-regression: missing $f" >&2; exit 2
  fi
done
if ! git -C "$bundle" rev-parse --git-dir >/dev/null 2>&1; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: not a git work tree" >&2; exit 2
fi

# Materialize the ROUND-2 (B4) pre-fix gate: the most recent committed
# verify-d6-gate.sh that HAS the round-2 B4 marker but NOT the round-3 marker.
# It MUST live inside scripts/ so its sibling verify-lifecycle.sh lookup
# resolves the same real directory as v2 (a /tmp copy would diverge for a PATH
# reason unrelated to the §5 fix).
tmp_v1="$bundle/scripts/.verify-d6-gate.v1-r3-shrink.$$.sh"
trap 'rm -f "$tmp_v1"' EXIT
v1_ref=""
for ref in $(git -C "$bundle" rev-list HEAD -- scripts/verify-d6-gate.sh 2>/dev/null); do
  blob="$(git -C "$bundle" show "$ref:scripts/verify-d6-gate.sh" 2>/dev/null)" || continue
  if grep -q 'C2-D4-R2-FIX-B4' <<<"$blob" \
     && ! grep -q 'C2-D4-R3-FIX-B5-SCOPE-SHRINK' <<<"$blob"; then
    v1_ref="$ref"; break
  fi
done
if [[ -z "$v1_ref" ]]; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: no round-2 (B4, pre-R3) gate baseline in history" >&2; exit 2
fi
if ! git -C "$bundle" show "$v1_ref:scripts/verify-d6-gate.sh" >"$tmp_v1" 2>/dev/null; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: cannot retrieve round-2 pre-R3 gate ($v1_ref)" >&2; exit 2
fi

head_tree="$(git -C "$bundle" rev-parse 'HEAD^{tree}')"
empty_tree_oid="$(git -C "$bundle" hash-object -t tree /dev/null)"

# Find a REAL stale tree whose scripts/** content differs from HEAD — i.e. an
# ancestor commit's tree with a NON-EMPTY governed-code drift against HEAD. This
# is the scope-shrink target: the over-broad excludes will carve out exactly the
# files that drifted. Walk back through history until we find one.
stale_tree=""
for anc in $(git -C "$bundle" rev-list --max-count=40 HEAD 2>/dev/null); do
  t="$(git -C "$bundle" rev-parse "$anc^{tree}" 2>/dev/null)" || continue
  [[ "$t" == "$head_tree" ]] && continue
  drift="$(git -C "$bundle" diff --name-only "$t" HEAD -- "scripts/**" | head -1)"
  if [[ -n "$drift" ]]; then stale_tree="$t"; break; fi
done
if [[ -z "$stale_tree" ]]; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: no ancestor tree with scripts/** drift vs HEAD" >&2; exit 2
fi

# The set of governed code files that drifted between the stale tree and HEAD —
# the files the scope-shrink manifest will over-exclude (NUL-safe; bash 3.2).
changed=()
while IFS= read -r -d '' f; do changed+=("$f"); done \
  < <(git -C "$bundle" diff --name-only -z "$stale_tree" HEAD -- "scripts/**")
if [[ "${#changed[@]}" -eq 0 ]]; then
  echo "SKIP v2-c2-coverage-scope-shrink-regression: stale tree had no governed drift to over-exclude" >&2; exit 2
fi

# compute_digests <tree> <scope-entry...>  → prints scope_digest then tree_digest
# Mirrors the gate's §7.1 recompute EXACTLY (ls-tree includes-only + exclude
# post-filter), so the repro manifests carry HONEST digests over their (possibly
# shrunk) scope and reach the §5 check rather than tripping B3.
compute_digests() {
  local tree="$1"; shift
  local scope_file lstree_file out
  scope_file="$(mktemp "${TMPDIR:-/tmp}/c2r3-scope-XXXXXX")"
  lstree_file="$(mktemp "${TMPDIR:-/tmp}/c2r3-lstree-XXXXXX")"
  out="$(mktemp "${TMPDIR:-/tmp}/c2r3-dig-XXXXXX")"
  local entry
  local -a inc=()
  for entry in "$@"; do
    printf '%s\0' "$entry" >>"$scope_file"
    case "$entry" in include$'\t'*) inc+=("${entry#include$'\t'}") ;; esac
  done
  git -C "$bundle" ls-tree -r -t -z --full-tree "$tree" -- "${inc[@]}" >"$lstree_file" 2>/dev/null
  python3 - "$lstree_file" "$scope_file" >"$out" 2>/dev/null <<'PY'
import hashlib, re, sys
with open(sys.argv[1], "rb") as f: lstree = f.read()
with open(sys.argv[2], "rb") as f: scope = f.read()
LF = b"\n"; NUL = b"\x00"; inc = []; exc = []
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
print("sha256:" + hashlib.sha256(b"".join(blocks)).hexdigest())
recs = []
for rec in lstree.split(b"\x00"):
    if not rec: continue
    m, _, path = rec.partition(b"\t"); pa = m.split(b" ")
    if len(pa) < 3 or excl(path): continue
    recs.append((path, pa[0]+NUL+pa[1]+NUL+pa[2]+NUL+path+NUL))
recs.sort(key=lambda x: x[0])
print("sha256:" + hashlib.sha256(b"".join(b for _, b in recs)).hexdigest())
PY
  sed -n '1p;2p' "$out"
  rm -f "$scope_file" "$lstree_file" "$out"
}

# emit_full_pc <tree> <exclude-arg...>  → emits a `path_coverage:` block with a
# reviewed:true entry per governed FILE in <tree> under scripts/** minus the
# given excludes (SAME enumeration the gate's B4 step uses).
emit_full_pc() {
  local tree="$1"; shift
  echo "path_coverage:"
  git -C "$bundle" diff --name-only -z "$empty_tree_oid" "$tree" -- "scripts/**" "$@" \
    | while IFS= read -r -d '' f; do
        printf '  - path: "%s"\n    reviewed: true\n' "$f"
      done
}

work="$(mktemp -d "${TMPDIR:-/tmp}/c2r3-XXXXXX")"
trap 'rm -f "$tmp_v1"; rm -rf "$work"' EXIT

# ---- B5a — scope-shrink (DENY) -----------------------------------------------
# include scripts/**, exclude docs/ + review-board/ + EXACTLY the drifted files.
shrink_scope=( $'include\tscripts/**' $'exclude\t:(exclude)docs/**' $'exclude\t:(exclude)review-board/**' )
shrink_excl=( ":(exclude)docs/**" ":(exclude)review-board/**" )
for f in "${changed[@]}"; do
  shrink_scope+=( "$(printf 'exclude\t:(exclude)%s' "$f")" )
  shrink_excl+=( ":(exclude)$f" )
done
shrink_digests="$(compute_digests "$stale_tree" "${shrink_scope[@]}")"
shrink_scope_digest="$(printf '%s\n' "$shrink_digests" | sed -n '1p')"
shrink_tree_digest="$(printf '%s\n' "$shrink_digests" | sed -n '2p')"
{
  echo "schema_version: 1"
  echo "run_id: c2-regress-b5a-scope-shrink"
  echo "review_round: 1"
  echo "deliverable_id: lifecycle-strict-happy-fixture"
  echo "reviewed_tree_digest: \"$shrink_tree_digest\""
  echo "review_scope_digest: \"$shrink_scope_digest\""
  echo "base_tree_digest: \"sha256:3333333333333333333333333333333333333333333333333333333333333333\""
  echo "pathspec_version: coverage-pathspec-v1"
  echo "governed_code_pathspec:"
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  include:"
  echo "    - \"scripts/**\""
  echo "  exclude:"
  echo "    - \":(exclude)docs/**\""
  echo "    - \":(exclude)review-board/**\""
  for f in "${changed[@]}"; do echo "    - \":(exclude)$f\""; done
  emit_full_pc "$stale_tree" "${shrink_excl[@]}"
  echo "diff_quiet_predicate:"
  echo "  reviewed_treeish: \"$stale_tree\""
  echo "  target_treeish: \"$head_tree\""
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  quiet: true"
  echo "coverage_complete: true"
} >"$work/b5a.yaml"

# ---- B5b — canonical scope (PASS positive control) ---------------------------
canon_scope=( $'include\tscripts/**' $'exclude\t:(exclude)docs/**' $'exclude\t:(exclude)review-board/**' )
canon_digests="$(compute_digests "$head_tree" "${canon_scope[@]}")"
canon_scope_digest="$(printf '%s\n' "$canon_digests" | sed -n '1p')"
canon_tree_digest="$(printf '%s\n' "$canon_digests" | sed -n '2p')"
{
  echo "schema_version: 1"
  echo "run_id: c2-regress-b5b-canonical"
  echo "review_round: 1"
  echo "deliverable_id: lifecycle-strict-happy-fixture"
  echo "reviewed_tree_digest: \"$canon_tree_digest\""
  echo "review_scope_digest: \"$canon_scope_digest\""
  echo "base_tree_digest: \"sha256:3333333333333333333333333333333333333333333333333333333333333333\""
  echo "pathspec_version: coverage-pathspec-v1"
  echo "governed_code_pathspec:"
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  include:"
  echo "    - \"scripts/**\""
  echo "  exclude:"
  echo "    - \":(exclude)docs/**\""
  echo "    - \":(exclude)review-board/**\""
  emit_full_pc "$head_tree" ":(exclude)docs/**" ":(exclude)review-board/**"
  echo "diff_quiet_predicate:"
  echo "  reviewed_treeish: \"$head_tree\""
  echo "  target_treeish: \"$head_tree\""
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  quiet: true"
  echo "coverage_complete: true"
} >"$work/b5b.yaml"

# ---- B5c — required non-code prefix dropped (DENY) ---------------------------
# Canonical-shaped scope on the HEAD tree but with the review-board/ exclude
# REMOVED ⇒ §5 required-prefix MUST violated ⇒ deny. Digests recomputed over
# this (single-exclude) scope so it is HONEST and reaches the §5 check.
missprefix_scope=( $'include\tscripts/**' $'exclude\t:(exclude)docs/**' )
missprefix_digests="$(compute_digests "$head_tree" "${missprefix_scope[@]}")"
missprefix_scope_digest="$(printf '%s\n' "$missprefix_digests" | sed -n '1p')"
missprefix_tree_digest="$(printf '%s\n' "$missprefix_digests" | sed -n '2p')"
{
  echo "schema_version: 1"
  echo "run_id: c2-regress-b5c-missing-prefix"
  echo "review_round: 1"
  echo "deliverable_id: lifecycle-strict-happy-fixture"
  echo "reviewed_tree_digest: \"$missprefix_tree_digest\""
  echo "review_scope_digest: \"$missprefix_scope_digest\""
  echo "base_tree_digest: \"sha256:3333333333333333333333333333333333333333333333333333333333333333\""
  echo "pathspec_version: coverage-pathspec-v1"
  echo "governed_code_pathspec:"
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  include:"
  echo "    - \"scripts/**\""
  echo "  exclude:"
  echo "    - \":(exclude)docs/**\""
  emit_full_pc "$head_tree" ":(exclude)docs/**"
  echo "diff_quiet_predicate:"
  echo "  reviewed_treeish: \"$head_tree\""
  echo "  target_treeish: \"$head_tree\""
  echo "  pathspec_version: coverage-pathspec-v1"
  echo "  quiet: true"
  echo "coverage_complete: true"
} >"$work/b5c.yaml"

echo "::: v2-c2-coverage-scope-shrink-regression :::"
echo "  v1=round-2 pre-R3 $v1_ref   v2=working tree (post-fix)"
echo "  (HEAD tree=$head_tree  stale tree=$stale_tree  drifted files=${#changed[@]})"

run_gate() {
  local gate="$1" man="$2" rc=0
  ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$gate" \
      --strict-p3 --skip-dispatch-verification \
      --manifest "$deliverable" --coverage-manifest "$man" "$target" ) >/dev/null 2>&1 || rc=$?
  echo "$rc"
}

fail=0
# DENY repro: v1 MUST be 0 (hole present), v2 MUST be 1 (closed).
check_deny() {
  local label="$1" man="$2"
  local v1 v2
  v1="$(run_gate "$tmp_v1" "$man")"
  v2="$(run_gate "$v2_gate" "$man")"
  if [[ "$v1" == "0" && "$v2" == "1" ]]; then
    echo "  PASS $label  v1(round-2 pre-R3)=$v1 (hole) -> v2(post-fix)=$v2 (DENIED)"
  elif [[ "$v1" != "0" ]]; then
    echo "  FAIL $label  vacuous: round-2 gate already denied (v1=$v1); repro does not exercise the hole" >&2
    fail=1
  else
    echo "  FAIL $label  NOT CLOSED: post-fix gate did not deny (v2=$v2, want 1)" >&2
    fail=1
  fi
}

check_deny "B5a scope-shrink (over-broad exclude of changed code)" "$work/b5a.yaml"
check_deny "B5c required non-code prefix dropped (review-board/)" "$work/b5c.yaml"

# B5b — positive control: canonical scope, full coverage, matching tree ⇒ the
# POST-FIX gate must PASS (exit 0). Proves the §5 fix denies shrinks WITHOUT
# over-denying a legitimate canonical-scope manifest.
b5b_rc="$(run_gate "$v2_gate" "$work/b5b.yaml")"
if [[ "$b5b_rc" == "0" ]]; then
  echo "  PASS B5b canonical scope (full coverage, matching tree)  v2(post-fix)=$b5b_rc (PASS — legitimate scope accepted)"
else
  echo "  FAIL B5b canonical scope  v2(post-fix)=$b5b_rc (want 0 — legitimate canonical scope wrongly denied)" >&2
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo "FAIL v2-c2-coverage-scope-shrink-regression — the §5 scope-shrink bypass is not closed" >&2
  exit 1
fi
echo "PASS v2-c2-coverage-scope-shrink-regression — §5 scope-shrink closed (pre-fix=0 -> post-fix=1 on shrink + missing-prefix; canonical scope still passes)"
exit 0
