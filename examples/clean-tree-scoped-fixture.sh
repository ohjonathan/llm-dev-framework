#!/usr/bin/env bash
# Regression coverage for scripts/clean-tree-scoped.sh (issue #64 item 1;
# the company-os G-branch-2 ambient-noise incident).

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/clean-tree-scoped.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "clean-tree-scoped-fixture: SKIP (python3/pyyaml missing)"
  exit 0
fi

repo="$tmp/repo"
mkdir -p "$repo"
git init -q "$repo"
git -C "$repo" config user.email "fixture@example.invalid"
git -C "$repo" config user.name "Fixture"

mkdir -p "$repo/src/myproj"
printf 'print("v1")\n' >"$repo/src/myproj/app.py"
printf 'seed\n' >"$repo/README.md"
git -C "$repo" add -A
git -C "$repo" commit -qm "seed"

manifest="$tmp/manifest.yaml"
cat >"$manifest" <<'YAML'
manifest_version: "1.11.0"
id: myslug
slug: myslug
scope:
  allowed_paths:
    - src/myproj/
    - review-board/
  allowed_path_patterns: []
  cleanliness:
    exclude_pathspecs:
      - review-board/.external/
artifacts:
  spec:              "docs/specs/myslug-spec.md"
  family_verdict:    "docs/reviews/myslug-<phase>-<family>-<role>.md"
  canonical_verdict: "docs/reviews/myslug-<phase>-verdict.md"
  fix_summary:       "docs/reviews/myslug-D.4-fix-summary.md"
  verification:      "docs/reviews/myslug-D.5-<family>-verifier.md"
  final_approval:    "docs/reviews/myslug-final-approval.md"
  retro:             "docs/retros/myslug-retro.md"
tracker:
  path: "docs/trackers/myslug.md"
YAML

failures=0

run_scoped() {
  (cd "$repo" && bash "$script" "$@")
}

# (baseline) freshly committed repo is clean inside scope.
got=0
run_scoped --manifest "$manifest" >"$tmp/baseline.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF "clean-tree-scoped: OK (scoped working tree clean)" "$tmp/baseline.out"; then
  echo "  PASS baseline committed tree is clean"
else
  echo "  FAIL baseline expected exit=0+OK got=$got"
  cat "$tmp/baseline.out"
  failures=$((failures + 1))
fi

# (a) ambient untracked file OUTSIDE scope is ignored (the company-os incident).
mkdir -p "$repo/notes"
printf 'sibling session scratch\n' >"$repo/notes/scratch.txt"
got=0
run_scoped --manifest "$manifest" >"$tmp/a.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS (a) ambient untracked file outside scope ignored"
else
  echo "  FAIL (a) expected exit=0 got=$got"
  cat "$tmp/a.out"
  failures=$((failures + 1))
fi

# (e) exclude_pathspecs masks review-board/.external/ noise.
mkdir -p "$repo/review-board/.external"
printf 'external capture\n' >"$repo/review-board/.external/capture.txt"
got=0
run_scoped --manifest "$manifest" >"$tmp/e.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS (e) exclude_pathspecs masks review-board/.external/"
else
  echo "  FAIL (e) expected exit=0 got=$got"
  cat "$tmp/e.out"
  failures=$((failures + 1))
fi

# (extra) a non-excluded review-board file IS caught (the exclusion is
# a mask on a live positive pathspec, not dead weight). git porcelain
# may collapse the fully-untracked dir to '?? review-board/'.
printf 'in-scope verdict draft\n' >"$repo/review-board/draft.md"
got=0
run_scoped --manifest "$manifest" >"$tmp/rb.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "review-board/" "$tmp/rb.out" \
  && grep -qF "clean-tree-scoped: DIRTY" "$tmp/rb.out"; then
  echo "  PASS (extra) non-excluded review-board file is caught"
else
  echo "  FAIL (extra) expected exit=1 naming review-board/ got=$got"
  cat "$tmp/rb.out"
  failures=$((failures + 1))
fi
rm -f "$repo/review-board/draft.md"

# (d) untracked SIBLING artifact in the shared docs/reviews/ dir
# (different slug) is ignored — pins the placeholder->'*' derivation,
# not the bare dirname.
mkdir -p "$repo/docs/reviews"
printf 'sibling deliverable verdict\n' >"$repo/docs/reviews/otherslug-B.1-codex-peer.md"
got=0
run_scoped --manifest "$manifest" >"$tmp/d.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS (d) sibling-slug artifact in shared docs/reviews/ ignored"
else
  echo "  FAIL (d) expected exit=0 got=$got"
  cat "$tmp/d.out"
  failures=$((failures + 1))
fi

# (c) untracked file matching this deliverable's artifacts glob is caught.
printf 'my verdict\n' >"$repo/docs/reviews/myslug-B.1-codex-peer.md"
got=0
run_scoped --manifest "$manifest" >"$tmp/c.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "docs/reviews/myslug-B.1-codex-peer.md" "$tmp/c.out" \
  && grep -qF "clean-tree-scoped: DIRTY (1 entries inside deliverable scope):" "$tmp/c.out" \
  && grep -qF "ambient files outside the scoped pathspec are ignored by design" "$tmp/c.out"; then
  echo "  PASS (c) own-slug artifact glob match is caught"
else
  echo "  FAIL (c) expected exit=1 naming myslug artifact got=$got"
  cat "$tmp/c.out"
  failures=$((failures + 1))
fi
rm -f "$repo/docs/reviews/myslug-B.1-codex-peer.md"

# (b) dirty tracked file under allowed_paths is caught.
printf 'print("v2 uncommitted")\n' >"$repo/src/myproj/app.py"
got=0
run_scoped --manifest "$manifest" >"$tmp/b.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]] && grep -qF "src/myproj/app.py" "$tmp/b.out"; then
  echo "  PASS (b) dirty tracked file under allowed_paths is caught"
else
  echo "  FAIL (b) expected exit=1 naming src/myproj/app.py got=$got"
  cat "$tmp/b.out"
  failures=$((failures + 1))
fi
git -C "$repo" checkout -q -- src/myproj/app.py

# (f) --print-pathspec emits the exact command including the exclusion.
got=0
run_scoped --manifest "$manifest" --print-pathspec >"$tmp/f.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] && grep -qF "git status --porcelain --" "$tmp/f.out" \
  && grep -qF ":(exclude)review-board/.external/" "$tmp/f.out" \
  && grep -qF ":(glob)docs/reviews/myslug-*-*-*.md" "$tmp/f.out"; then
  echo "  PASS (f) --print-pathspec emits command with exclusion + derived glob"
else
  echo "  FAIL (f) expected exit=0 with exclusion pathspec got=$got"
  cat "$tmp/f.out"
  failures=$((failures + 1))
fi

# (g) missing manifest -> exit 2.
got=0
run_scoped --manifest "$tmp/does-not-exist.yaml" >"$tmp/g.out" 2>&1 || got=$?
if [[ "$got" -eq 2 ]]; then
  echo "  PASS (g) missing manifest exits 2"
else
  echo "  FAIL (g) expected exit=2 got=$got"
  cat "$tmp/g.out"
  failures=$((failures + 1))
fi

if [[ "$failures" -gt 0 ]]; then
  echo "clean-tree-scoped-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "clean-tree-scoped-fixture: PASS"
