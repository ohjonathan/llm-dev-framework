#!/usr/bin/env bash
# F32 (v1.6.2 / Issue #53 follow-up) regression fixture.
#
# scripts/dispatch-family-review.sh contains two embedded Python heredocs
# that canonicalize --artifact-path (F19, ~line 952) and --result-file
# (F23, ~line 1058) against the wrapper-detected repo_root. In v1.6.0
# and v1.6.1 each block re-derived repo_root from
#   `bundle.parent.parent if bundle.parent.name == "frameworks" else bundle`
# which silently anchored resolution UNDER the framework submodule for
# adopters using the `.llm-dev/framework/` layout (the only layout
# install-adopter.sh ships). The result: `artifact_root: review-board`
# resolved at `<adopter>/.llm-dev/framework/review-board/...` instead of
# `<adopter>/review-board/...`. The bash wrapper's find_adopter_root /
# --adopter-root logic was already correct (v1.6.1 / PR #14); the
# embedded Python ignored it.
#
# v1.6.2 passes the bash-computed repo_root in as a fourth argument and
# uses it directly — single source of truth between bash and Python.
#
# This fixture extracts the two REAL heredoc bodies from
# scripts/dispatch-family-review.sh and exercises them against synthetic
# on-disk adopter trees. Catches drift between the embedded Python and
# the bash wrapper (e.g., regressing back to deriving repo_root from
# bundle.parent.name, or forgetting to pass repo_root into a future
# python heredoc that needs it).
#
# Companion to:
#   - examples/adopter-root-anchoring-bash-fixture.sh (exercises the
#     bash find_adopter_root walk-up helper directly)
#   - examples/adopter-root-anchoring-fixture.py (ports the same walk-up
#     into Python over a fake in-memory filesystem)
#
# Runs as a self-test under scripts/verify-all.sh.

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
wrapper="$bundle/scripts/dispatch-family-review.sh"

if [[ ! -r "$wrapper" ]]; then
  echo "FAIL embedded-python-adopter-root-fixture: dispatch wrapper not readable at $wrapper" >&2
  exit 1
fi

# Extract a heredoc body keyed by a unique anchor substring on the
# heredoc-opener line. Starts capturing on the line AFTER the opener
# and stops at the first standalone `PY` terminator.
extract_heredoc() {
  local anchor="$1"
  awk -v anchor="$anchor" '
    !capturing && index($0, anchor) > 0 && /<<.PY./ { capturing=1; next }
    capturing && /^PY$/ { exit }
    capturing { print }
  ' "$wrapper"
}

artifact_py="$(mktemp)"
result_py="$(mktemp)"
tmp="$(mktemp -d)"
trap 'rm -f "$artifact_py" "$result_py"; rm -rf "$tmp"' EXIT

extract_heredoc 'artifact_check="$(python3 - "$artifact_path"' > "$artifact_py"
extract_heredoc 'result_check="$(python3 - "$result_file"' > "$result_py"
if [[ ! -s "$artifact_py" ]]; then
  echo "FAIL embedded-python-adopter-root-fixture: could not extract F19 artifact_check heredoc body" >&2
  exit 1
fi
if [[ ! -s "$result_py" ]]; then
  echo "FAIL embedded-python-adopter-root-fixture: could not extract F23 result_check heredoc body" >&2
  exit 1
fi

# Self-test the extraction: the v1.6.2 heredocs must read FOUR sys.argv
# values (including repo_root). If the wrapper regresses to three args,
# the extracted body will reference repo_root_str without sys.argv[4]
# and Python will fail at unpack time — but we add an explicit grep so
# the failure mode is loud rather than a confusing IndexError.
if ! grep -q 'sys.argv\[1:5\]' "$artifact_py"; then
  echo "FAIL embedded-python-adopter-root-fixture: F19 heredoc does not unpack 4 args (sys.argv[1:5]) — wrapper regressed to v1.6.1-shape repo_root derivation" >&2
  exit 1
fi
if ! grep -q 'sys.argv\[1:5\]' "$result_py"; then
  echo "FAIL embedded-python-adopter-root-fixture: F23 heredoc does not unpack 4 args (sys.argv[1:5]) — wrapper regressed to v1.6.1-shape repo_root derivation" >&2
  exit 1
fi
if grep -E -q '^repo_root = bundle\.parent\.parent if bundle\.parent\.name' "$artifact_py" "$result_py"; then
  echo "FAIL embedded-python-adopter-root-fixture: heredoc still derives repo_root from bundle.parent.name (v1.6.1 regression shape)" >&2
  exit 1
fi

fails=0
pass() { echo "  PASS $1"; }
fail() { echo "  FAIL $1"; fails=$((fails + 1)); }

run_artifact_check() {
  # args: artifact_path bundle rb_lexical_abs repo_root
  python3 - "$1" "$2" "$3" "$4" < "$artifact_py"
}
run_result_check() {
  # args: result_file bundle rb_lexical_abs repo_root
  python3 - "$1" "$2" "$3" "$4" < "$result_py"
}

# Resolve a path to its physical form (macOS /var ↔ /private/var).
phys() { (cd "$1" && pwd -P 2>/dev/null) || printf '%s' "$1"; }

# === case 1 — adopter .llm-dev/framework layout, --adopter-root ===
# This is the exact shape that broke under v1.6.1 Company-OS P2-S1
# strict-P3 replay: artifact_root resolved under the framework submodule
# instead of under the adopter root.
adopter1="$tmp/case1-adopter"
mkdir -p "$adopter1/.llm-dev/framework" "$adopter1/review-board"
: > "$adopter1/.llm-dev/config.yaml"
git -C "$adopter1" init -q
adopter1_phys="$(phys "$adopter1")"
case1_bundle="$adopter1_phys/.llm-dev/framework"
case1_rb_abs="$adopter1_phys/review-board"
expected1_artifact="$adopter1_phys/review-board/X.md"
forbidden1_artifact="$case1_bundle/review-board/X.md"

out="$(run_artifact_check "review-board/X.md" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out" in
  "OK:$expected1_artifact")
    pass "case1 F19: artifact resolves under <adopter>/review-board/"
    ;;
  "OK:$forbidden1_artifact")
    fail "case1 F19: artifact resolved under framework submodule (v1.6.1 regression): $out"
    ;;
  *)
    fail "case1 F19: unexpected output: $out"
    ;;
esac

expected1_result="$adopter1_phys/review-board/x-dispatch-result.yaml"
out_r="$(run_result_check "review-board/x-dispatch-result.yaml" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out_r" in
  "OK:$expected1_result")
    pass "case1 F23: result-file resolves under <adopter>/review-board/"
    ;;
  *)
    fail "case1 F23: unexpected output: $out_r"
    ;;
esac

# === case 2 — self-test frameworks/<name>/ layout (legacy preserved) ===
# Bash sets repo_root = <self> (parent of frameworks/). Legacy
# `review-board/` prefix must still resolve bundle-relative because
# legacy_rb exists and is_legacy is True.
self="$tmp/case2-selftest"
mkdir -p "$self/frameworks/llm-dev-v1/review-board"
git -C "$self" init -q
self_phys="$(phys "$self")"
case2_bundle="$self_phys/frameworks/llm-dev-v1"
case2_rb_abs="$case2_bundle/review-board"
expected2="$case2_bundle/review-board/Y.md"

out="$(run_artifact_check "review-board/Y.md" "$case2_bundle" "$case2_rb_abs" "$self_phys" || true)"
case "$out" in
  "OK:$expected2")
    pass "case2 F19: legacy bundle-relative review-board/ unchanged"
    ;;
  *)
    fail "case2 F19: legacy resolution unexpected: $out"
    ;;
esac

# === case 3 — traversal still rejected under adopter root ===
out="$(run_artifact_check "review-board/../../../etc/passwd" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out" in
  OUTSIDE:*)
    pass "case3 F19: traversal rejected (OUTSIDE)"
    ;;
  *)
    fail "case3 F19: traversal should be rejected, got: $out"
    ;;
esac

# === case 4 — _invalidated/ component still rejected (R-26) ===
out="$(run_artifact_check "review-board/_invalidated/Z.md" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out" in
  INVALIDATED:*)
    pass "case4 F19: _invalidated/ component rejected"
    ;;
  *)
    fail "case4 F19: _invalidated/ should be rejected, got: $out"
    ;;
esac

# === case 5 — absolute path outside repo rejected ===
out="$(run_artifact_check "/etc/passwd" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out" in
  OUTSIDE:*)
    pass "case5 F19: absolute path outside repo rejected (OUTSIDE)"
    ;;
  *)
    fail "case5 F19: absolute outside should be rejected, got: $out"
    ;;
esac

# === case 6 — symlinked artifact root rejected (F26/F27 walk) ===
adopter6="$tmp/case6-adopter"
mkdir -p "$adopter6/.llm-dev/framework" "$adopter6/real-board"
: > "$adopter6/.llm-dev/config.yaml"
git -C "$adopter6" init -q
ln -s real-board "$adopter6/review-board"
adopter6_phys="$(phys "$adopter6")"
case6_bundle="$adopter6_phys/.llm-dev/framework"
# rb_lexical_abs is the LEXICAL path (containing the symlinked component).
# Use the unresolved form so F26's parent-walk fires.
case6_rb_abs="$adopter6/review-board"

out="$(run_artifact_check "review-board/W.md" "$case6_bundle" "$case6_rb_abs" "$adopter6_phys" || true)"
case "$out" in
  SYMLINK:*)
    pass "case6 F19: symlinked artifact root rejected"
    ;;
  *)
    fail "case6 F19: symlinked root should be rejected, got: $out"
    ;;
esac

# === case 7 — F23 result-file traversal still rejected ===
out_r="$(run_result_check "review-board/../../../etc/evil-dispatch-result.yaml" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out_r" in
  OUTSIDE:*)
    pass "case7 F23: result-file traversal rejected (OUTSIDE)"
    ;;
  *)
    fail "case7 F23: traversal should be rejected, got: $out_r"
    ;;
esac

# === case 8 — F23 wrong-suffix rejected ===
out_r="$(run_result_check "review-board/x.md" "$case1_bundle" "$case1_rb_abs" "$adopter1_phys" || true)"
case "$out_r" in
  WRONGSUFFIX:*)
    pass "case8 F23: wrong suffix rejected"
    ;;
  *)
    fail "case8 F23: wrong suffix should be rejected, got: $out_r"
    ;;
esac

if [[ $fails -gt 0 ]]; then
  echo "FAIL: embedded-python-adopter-root-fixture ($fails failure(s))"
  exit 1
fi
echo "PASS: embedded-python-adopter-root-fixture (8 cases)"
