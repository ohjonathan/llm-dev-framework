#!/usr/bin/env bash
# F31 (v1.6.1 / Issue #53) end-to-end bash fixture for find_adopter_root.
#
# adopter-root-anchoring-fixture.py ports the walk-up logic into Python
# and exercises it against a fake in-memory filesystem. This script
# extracts the REAL `find_adopter_root` shell function from
# scripts/dispatch-family-review.sh, sources it, and exercises it
# against a real tempdir tree. Catches drift between the Python port
# and the bash implementation (e.g., quoting bugs, basename edge cases,
# `[[ -d ]]` vs `[[ -f ]]` distinctions for gitlink-style submodules).
#
# Companion to examples/adopter-root-anchoring-fixture.py.
# Runs as a self-test under scripts/verify-all.sh.

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# Extract find_adopter_root from the wrapper. The function starts with
# `find_adopter_root() {` and ends at the closing `}` at column 0.
extracted="$(mktemp)"
trap 'rm -f "$extracted"' EXIT
awk '
  /^find_adopter_root\(\)/ { capturing=1 }
  capturing { print }
  capturing && /^\}$/ { capturing=0; exit }
' "$bundle/scripts/dispatch-family-review.sh" > "$extracted"
if [[ ! -s "$extracted" ]]; then
  echo "FAIL adopter-root-anchoring-bash-fixture: failed to extract find_adopter_root from scripts/dispatch-family-review.sh" >&2
  exit 1
fi
# shellcheck disable=SC1090
source "$extracted"

if ! declare -F find_adopter_root >/dev/null; then
  echo "FAIL adopter-root-anchoring-bash-fixture: find_adopter_root not defined after source" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -f "$extracted"; rm -rf "$tmp"' EXIT

fails=0
pass() { echo "  PASS $1"; }
fail() { echo "  FAIL $1"; fails=$((fails + 1)); }

assert_eq() {
  local label="$1" got="$2" want="$3"
  # Resolve both to physical paths for comparison (macOS /var vs /private/var).
  local got_resolved want_resolved
  got_resolved="$(cd "$got" && pwd -P 2>/dev/null || printf '%s' "$got")"
  want_resolved="$(cd "$want" && pwd -P 2>/dev/null || printf '%s' "$want")"
  if [[ "$got_resolved" == "$want_resolved" ]]; then
    pass "$label"
  else
    fail "$label: got=$got_resolved want=$want_resolved"
  fi
}

# --- Case 1: self-test layout, /repo/frameworks/llm-dev-v1 with /repo/.git
case1="$tmp/case1"
mkdir -p "$case1/frameworks/llm-dev-v1/scripts"
git -C "$case1" init -q
got="$(find_adopter_root "$case1/frameworks/llm-dev-v1")"
assert_eq "self-test layout (.git at /repo)" "$got" "$case1"

# --- Case 2: adopter layout with .llm-dev/config.yaml
case2="$tmp/case2"
mkdir -p "$case2/.llm-dev/framework/scripts"
: > "$case2/.llm-dev/config.yaml"
git -C "$case2" init -q
got="$(find_adopter_root "$case2/.llm-dev/framework")"
assert_eq "adopter layout (.llm-dev/config.yaml present)" "$got" "$case2"

# --- Case 3: adopter without config marker — .git fallback
case3="$tmp/case3"
mkdir -p "$case3/.llm-dev/framework"
git -C "$case3" init -q
got="$(find_adopter_root "$case3/.llm-dev/framework")"
assert_eq "adopter .git fallback" "$got" "$case3"

# --- Case 4: gitlink-style submodule (real shape: .git is a FILE, not dir).
# The wrapper uses `[[ -d "$cur/.git" ]]` which correctly skips a file gitlink.
# Walk must continue past the framework checkout up to the adopter root.
case4="$tmp/case4"
mkdir -p "$case4/.llm-dev/framework"
: > "$case4/.llm-dev/config.yaml"
# Simulate the gitlink at the framework submodule.
printf 'gitdir: ../../.git/modules/llm-dev-framework\n' > "$case4/.llm-dev/framework/.git"
git -C "$case4" init -q
got="$(find_adopter_root "$case4/.llm-dev/framework")"
assert_eq "gitlink submodule (.git as file, not dir)" "$got" "$case4"

# --- Case 5: manifests/ marker only
case5="$tmp/case5"
mkdir -p "$case5/.llm-dev/framework" "$case5/manifests"
got="$(find_adopter_root "$case5/.llm-dev/framework")"
assert_eq "manifests/ marker fallback" "$got" "$case5"

# --- Case 6: no markers anywhere, .llm-dev parent → final fallback
# bundle.parent.parent. Synthesize a directory tree with no .git, no
# .llm-dev/config.yaml, no manifests/. mktemp dirs are typically under
# /var/folders/... which DOES have ancestor .git markers on a developer
# laptop, so we cap the test by isolating under tmp (which has no
# ancestor markers within 8 levels of the bundle).
case6="$tmp/case6/.llm-dev/framework"
mkdir -p "$case6"
got="$(find_adopter_root "$case6")"
# When walk exhausts and bundle.parent.name == ".llm-dev", fall back to
# bundle.parent.parent. The tempdir is unlikely to have ancestor markers
# within 8 levels, so we expect the fallback to fire and return $tmp/case6.
# (If the host's /var/folders/... or /tmp happens to have a .git within
# 8 levels, walk anchors there. We probe and skip the strict assertion
# in that case so the test is portable.)
expected_case6="$tmp/case6"
# Check whether the walk would anchor at an ancestor marker first.
probe="$tmp/case6"
ancestor_anchor=""
for _ in 1 2 3 4 5 6 7 8; do
  if [[ -f "$probe/.llm-dev/config.yaml" ]] || [[ -d "$probe/.git" ]] || [[ -d "$probe/manifests" ]]; then
    ancestor_anchor="$probe"
    break
  fi
  [[ "$probe" == "/" ]] && break
  probe="$(dirname "$probe")"
done
if [[ -n "$ancestor_anchor" && "$ancestor_anchor" != "$expected_case6" ]]; then
  echo "  SKIP no-markers case (host tempdir ancestor has its own marker at $ancestor_anchor)"
else
  assert_eq "no markers → fallback to bundle.parent.parent" "$got" "$expected_case6"
fi

if [[ $fails -gt 0 ]]; then
  echo "FAIL: adopter-root-anchoring-bash-fixture ($fails failure(s))"
  exit 1
fi
echo "PASS: adopter-root-anchoring-bash-fixture (6 cases)"
