#!/usr/bin/env bash
# eh15a-adopter-root-regression.sh — EH-15-A adopter-root + change-classification
# regression suite (v2.0.4).
#
# Covers the two defects fixed in v2.0.4, using synthetic adopter repositories
# built under mktemp -d (same technique as examples/adopter-root-anchoring-bash-fixture.sh):
#
#   1. A D.4 commit that exists ONLY in the adopter repository is resolvable.
#      Before v2.0.4 the verifier ran `git -C <framework>` and reported
#      "fatal: bad object" for every adopter SHA.
#   2. A documented configuration/manifest-only amendment is accepted, because
#      schema-validated declarative manifests are not executable product code.
#      Before v2.0.4 `.yaml` fell into the "everything else is code" bucket.
#   3. A code fix still requires runnable, registered regression coverage.
#   4. A missing commit, a wrong adopter root, an executable-YAML path, a merge
#      commit, and an ambiguous path each fail closed.
#
# Framework-owned fixtures are covered by eh15a-registered-regression-fixture.sh
# and are unaffected: when the framework is its own adopter both roots resolve to
# the same path.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/../.." && pwd)"
verifier="$bundle/scripts/verify-fix-summary-regressions.sh"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

fails=0

expect_exit() {
  local want="$1" label="$2"
  shift 2
  local got=0
  "$@" >/dev/null 2>&1 || got=$?
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $label exit=$got"
  else
    echo "  FAIL $label expected=$want got=$got" >&2
    fails=$((fails + 1))
  fi
}

# Assert a failure names the expected reason, so a case cannot pass for the
# wrong cause (e.g. a generic parse error standing in for a real refusal).
expect_fail_matching() {
  local pattern="$1" label="$2"
  shift 2
  local out got=0
  out="$("$@" 2>&1)" || got=$?
  if [[ "$got" -ne 1 ]]; then
    echo "  FAIL $label expected=1 got=$got" >&2
    fails=$((fails + 1))
    return
  fi
  if ! printf '%s' "$out" | grep -Fq "$pattern"; then
    echo "  FAIL $label exited 1 but diagnostic did not mention: $pattern" >&2
    echo "       got: $out" >&2
    fails=$((fails + 1))
    return
  fi
  echo "  PASS $label exit=1 (diagnostic matched)"
}

# ---------------------------------------------------------------------------
# Build a synthetic adopter repository.
# ---------------------------------------------------------------------------
adopter="$tmp/adopter"
mkdir -p "$adopter/.llm-dev" "$adopter/manifests" "$adopter/docs/reviews" \
         "$adopter/src" "$adopter/.github/workflows" "$adopter/tests"
: > "$adopter/.llm-dev/config.yaml"   # PRIMARY adopter marker (F31)

git -C "$adopter" init -q
git -C "$adopter" config user.email fixture@example.invalid
git -C "$adopter" config user.name  "EH-15-A Fixture"
git -C "$adopter" config commit.gpgsign false

seed() { printf '%s\n' "$2" > "$adopter/$1"; }

# Base commit.
seed docs/seed.md "seed"
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "seed"
base="$(git -C "$adopter" rev-parse HEAD)"

# CONFIG-ONLY commit: prose + a declarative deliverable manifest.
seed docs/specs.md "spec prose"
seed manifests/thing.yaml "manifest_version: \"2.0.0\""
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "config-only amendment"
sha_config="$(git -C "$adopter" rev-parse HEAD)"

# CODE commit.
seed src/app.py "print('x')"
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "code change"
sha_code="$(git -C "$adopter" rev-parse HEAD)"

# EXECUTABLE-YAML commit: CI workflows are executable, not declarative config.
seed .github/workflows/ci.yml "on: push"
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "ci workflow"
sha_ci="$(git -C "$adopter" rev-parse HEAD)"

# AMBIGUOUS commit: a YAML file outside any manifest directory.
seed config.yaml "k: v"
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "loose yaml"
sha_ambiguous="$(git -C "$adopter" rev-parse HEAD)"

# MERGE commit: `diff-tree -r` reports no changed paths for a multi-parent
# commit, which must not be read as "touched nothing".
git -C "$adopter" checkout -q -b side "$base"
seed docs/side.md "side prose"
git -C "$adopter" add -A
git -C "$adopter" commit -q -m "side prose"
git -C "$adopter" checkout -q -
git -C "$adopter" merge -q --no-ff -m "merge side" side
sha_merge="$(git -C "$adopter" rev-parse HEAD)"

# A commit shape that cannot exist in either repository.
sha_absent="0123456789abcdef0123456789abcdef01234567"

# ---------------------------------------------------------------------------
# Fix-summary writer.
# ---------------------------------------------------------------------------
# $1 filename, $2 finding, $3 change class, $4 regression cell, $5 sha
write_summary() {
  cat > "$adopter/docs/reviews/$1" <<EOF
# Fixture D.4 fix summary

## Regression Coverage (EH-15-A)

| Finding ID | Change class | Regression |
|------------|--------------|------------|
| $2 | $3 | $4 |

## Commits

| SHA | Blocker addressed | Message |
|-----|-------------------|---------|
| $5 | $2 | fixture commit |
EOF
  printf '%s\n' "$adopter/docs/reviews/$1"
}

escape="no fixture — documented"

s_config="$(write_summary config-only-D.4-fix-summary.md CFG-1 non-code "$escape" "$sha_config")"
s_code="$(write_summary code-touch-D.4-fix-summary.md CODE-BAD non-code "$escape" "$sha_code")"
s_ci="$(write_summary ci-yaml-D.4-fix-summary.md CI-BAD non-code "$escape" "$sha_ci")"
s_ambig="$(write_summary loose-yaml-D.4-fix-summary.md AMBIG-1 non-code "$escape" "$sha_ambiguous")"
s_merge="$(write_summary merge-D.4-fix-summary.md MERGE-1 non-code "$escape" "$sha_merge")"
s_absent="$(write_summary absent-commit-D.4-fix-summary.md GONE-1 non-code "$escape" "$sha_absent")"
s_coderow="$(write_summary adopter-code-row-D.4-fix-summary.md CODE-1 code tests/test_thing.py "$sha_code")"
: > "$adopter/tests/test_thing.py"

echo "eh15a-adopter-root-regression: adopter=$adopter"

# --- 1 + 2: adopter-only commit resolves, config-only amendment accepted -----
expect_exit 0 "adopter-only commit + config/manifest-only amendment accepted" \
  bash "$verifier" --adopter-root "$adopter" "$s_config"

expect_exit 0 "same, via deterministic default (no --adopter-root)" \
  bash "$verifier" "$s_config"

# --- 3: a code fix still requires runnable registered coverage ---------------
expect_fail_matching "not registered as an exercised regression fixture" \
  "code row still requires a registered runnable fixture" \
  bash "$verifier" --adopter-root "$adopter" "$s_coderow"

# --- 4: fail-closed cases ---------------------------------------------------
expect_fail_matching "executable/product code path(s)" \
  "non-code row contradicted by adopter code path" \
  bash "$verifier" --adopter-root "$adopter" "$s_code"

expect_fail_matching "executable/product code path(s)" \
  "CI workflow YAML is executable, not declarative config" \
  bash "$verifier" --adopter-root "$adopter" "$s_ci"

expect_fail_matching "classification is ambiguous and fails closed" \
  "YAML outside a manifest directory is ambiguous" \
  bash "$verifier" --adopter-root "$adopter" "$s_ambig"

expect_fail_matching "merge commit" \
  "merge commit fails closed instead of reporting no changed paths" \
  bash "$verifier" --adopter-root "$adopter" "$s_merge"

expect_fail_matching "cannot inspect commit" \
  "absent commit fails closed" \
  bash "$verifier" --adopter-root "$adopter" "$s_absent"

# Wrong adopter root: the summary is real but its commit lives elsewhere.
wrong="$tmp/wrong"
mkdir -p "$wrong"
git -C "$wrong" init -q
expect_fail_matching "cannot inspect commit" \
  "wrong adopter root fails closed" \
  bash "$verifier" --adopter-root "$wrong" "$s_config"

expect_exit 64 "--adopter-root with a non-directory is a usage error" \
  bash "$verifier" --adopter-root "$tmp/does-not-exist" "$s_config"

# --- 5: framework-owned fixtures keep their exact expected exits -------------
expect_exit 0 "framework fixture: pass-D.4 still passes" \
  bash "$verifier" "$here/pass-D.4-fix-summary.md"
expect_exit 1 "framework fixture: non-code-code-touch still fails" \
  bash "$verifier" "$here/non-code-code-touch-D.4-fix-summary.md"
expect_exit 1 "framework fixture: absent-unrun still fails" \
  bash "$verifier" "$here/absent-unrun-D.4-fix-summary.md"
expect_exit 1 "framework fixture: present-mentioned-spoof still fails" \
  bash "$verifier" "$here/present-mentioned-spoof-D.4-fix-summary.md"
expect_exit 1 "framework fixture: registered-markdown-spoof still fails" \
  bash "$verifier" "$here/registered-markdown-spoof-D.4-fix-summary.md"

if [[ "$fails" -ne 0 ]]; then
  echo "eh15a-adopter-root-regression: FAILED ($fails case(s))" >&2
  exit 1
fi
echo "eh15a-adopter-root-regression: PASS"
