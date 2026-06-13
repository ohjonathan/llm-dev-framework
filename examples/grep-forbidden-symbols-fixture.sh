#!/usr/bin/env bash
# Regression coverage for scripts/grep-forbidden-symbols.sh (issue #64
# item 4; "NO octokit" comments and ghp_-shaped fake tokens tripping
# literal forbidden-symbol gates — 3rd adopter recurrence).

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/grep-forbidden-symbols.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "grep-forbidden-symbols-fixture: SKIP (python3/pyyaml missing)"
  exit 0
fi

repo="$tmp/repo"
mkdir -p "$repo"
git init -q "$repo"
git -C "$repo" config user.email "fixture@example.invalid"
git -C "$repo" config user.name "Fixture"

mkdir -p "$repo/src" "$repo/tests/fixtures"
printf 'import octokit\n' >"$repo/src/app.py"
printf '# NO octokit here\n' >"$repo/src/notes.py"
# Deliberately ghp_-shaped but obviously fake (underscores break the
# real token format) — this is exactly the fixture-data case the
# exemption exists for.
printf 'FAKE_TOKEN = "ghp_fixture_fake_value_not_real"\n' >"$repo/tests/fixtures/tokens.py"

manifest="$tmp/manifest.yaml"
cat >"$manifest" <<'YAML'
manifest_version: "1.11.0"
id: forbidden-symbols-fixture
scope:
  allowed_paths:
    - src/
    - tests/
  forbidden_symbols:
    - "octokit"
    - "ghp_"
  forbidden_symbol_exemptions:
    - path: tests/fixtures/
      reason: "Non-runtime fixture data; fake token shapes are required by token-parsing tests."
      symbols: ["ghp_"]
YAML

manifest_empty="$tmp/manifest-empty.yaml"
cat >"$manifest_empty" <<'YAML'
manifest_version: "1.11.0"
id: forbidden-symbols-fixture-empty
scope:
  allowed_paths:
    - src/
YAML

git -C "$repo" add -A
git -C "$repo" commit -qm "seed"

failures=0

run_scan() {
  (cd "$repo" && bash "$script" "$@")
}

# 1. full run: runtime hit + comment hit fail; comment hint printed
#    exactly once; exempted fake token is counted as suppressed.
got=0
run_scan --manifest "$manifest" >"$tmp/full.out" 2>&1 || got=$?
hint_count="$(grep -cF "hint: match looks like a comment" "$tmp/full.out" || true)"
if [[ "$got" -eq 1 ]] && grep -qF "src/app.py" "$tmp/full.out" \
  && grep -qF "src/notes.py" "$tmp/full.out" \
  && [[ "$hint_count" -eq 1 ]] \
  && grep -qF "rewrite to cite the gate id" "$tmp/full.out" \
  && grep -qF "suppressed: 1 match(es) across 1 exempted path(s)" "$tmp/full.out" \
  && ! grep -qF "tests/fixtures/tokens.py" "$tmp/full.out"; then
  echo "  PASS full run fails on runtime+comment hits with one hint and suppressed count"
else
  echo "  FAIL full run expected exit=1 with hint and suppressed:1 got=$got (hints=$hint_count)"
  cat "$tmp/full.out"
  failures=$((failures + 1))
fi

# 2. --show-suppressed lists the exempted match.
got=0
run_scan --manifest "$manifest" --show-suppressed >"$tmp/show.out" 2>&1 || got=$?
if grep -qF "tests/fixtures/tokens.py" "$tmp/show.out"; then
  echo "  PASS --show-suppressed lists the exempted fixture match"
else
  echo "  FAIL --show-suppressed expected tests/fixtures/tokens.py in output got=$got"
  cat "$tmp/show.out"
  failures=$((failures + 1))
fi

# 3. after removing the src hits the scan passes, and the suppressed
#    count stays visible (coverage reduction declared, not silent).
printf 'import approved_sdk\n' >"$repo/src/app.py"
printf '# direct GitHub SDK forbidden — see G-scope-1\n' >"$repo/src/notes.py"
git -C "$repo" commit -qam "fix forbidden-symbol hits"
got=0
run_scan --manifest "$manifest" >"$tmp/clean.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] \
  && grep -qF "grep-forbidden-symbols: OK (no non-exempt matches on runtime surfaces)" "$tmp/clean.out" \
  && grep -qF "suppressed: 1 match(es) across 1 exempted path(s)" "$tmp/clean.out"; then
  echo "  PASS clean run passes with suppressed count still printed"
else
  echo "  FAIL clean run expected exit=0 with suppressed:1 got=$got"
  cat "$tmp/clean.out"
  failures=$((failures + 1))
fi

# 4. manifest without forbidden_symbols -> nothing to scan, exit 0.
got=0
run_scan --manifest "$manifest_empty" >"$tmp/empty.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]] \
  && grep -qF "grep-forbidden-symbols: nothing to scan (no forbidden_symbols declared)" "$tmp/empty.out"; then
  echo "  PASS manifest without forbidden_symbols is a no-op pass"
else
  echo "  FAIL nothing-to-scan expected exit=0 got=$got"
  cat "$tmp/empty.out"
  failures=$((failures + 1))
fi

# 5. missing manifest -> exit 2.
got=0
run_scan --manifest "$tmp/does-not-exist.yaml" >"$tmp/missing.out" 2>&1 || got=$?
if [[ "$got" -eq 2 ]]; then
  echo "  PASS missing manifest exits 2"
else
  echo "  FAIL missing manifest expected exit=2 got=$got"
  cat "$tmp/missing.out"
  failures=$((failures + 1))
fi

if [[ "$failures" -gt 0 ]]; then
  echo "grep-forbidden-symbols-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "grep-forbidden-symbols-fixture: PASS"
