#!/usr/bin/env bash
# v1.7.1 Workstream E fixture — verify-staging.sh + llm-dev passthrough.
#
# Synthesizes a temp adopter repo (real git init) with the framework
# checkout under .llm-dev/framework. Exercises:
#
#   (1) Happy path: --expect against a staged file, --forbid against a
#       different prefix, clean working tree → exit 0.
#   (2) Expected path missing from staging → exit 1.
#   (3) Forbidden path staged → exit 1.
#   (4a) Untracked review artifact under .llm-dev/framework/review-board
#        with default forbid behavior → exit 1.
#   (4b) Same artifact but --allow-submodule-untracked → exit 0.
#   (5) --summary-untracked + --max-untracked threshold → exit 1 when
#       untracked count exceeds threshold.
#   (6) verify-staging.sh -h emits usage and exits 0.
#
# Pattern: mktemp + trap cleanup, modeled on
# examples/install-adopter-fixture.sh. Runs as a self-test under
# verify-all.sh.

set -u  # no -e — fixture cases intentionally exit non-zero

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
verify_staging="$bundle/scripts/verify-staging.sh"

work="$(mktemp -d -t v171-staging-XXXXXX)"
cleanup() {
  rm -rf "$work"
}
trap cleanup EXIT

mkdir -p "$work/adopter"
adopter="$work/adopter"
(
  set -e
  cd "$adopter"
  git init -q -b main >/dev/null 2>&1
  git -c user.email=ci@example.com -c user.name=ci commit --allow-empty -q -m "init" >/dev/null
  mkdir -p .llm-dev/framework/scripts/_lib
  echo "framework_path: .llm-dev/framework" > .llm-dev/config.yaml
  cp "$bundle/scripts/_lib/adopter_root.py" .llm-dev/framework/scripts/_lib/
  echo "# framework" > .llm-dev/framework/framework.md
  echo "#!/usr/bin/env bash" > .llm-dev/framework/scripts/llm-dev
  chmod +x .llm-dev/framework/scripts/llm-dev
  mkdir -p review-board
)
setup_rc=$?
if [[ "$setup_rc" -ne 0 ]]; then
  echo "v1_7_1-verify-staging-fixture: SKIP (adopter setup failed; rc=$setup_rc)" >&2
  exit 2
fi

run_check() {
  ( cd "$adopter" && bash "$verify_staging" --adopter-root "$adopter" --framework-root "$adopter/.llm-dev/framework" "$@" >/dev/null 2>&1 )
  return $?
}

pass=0
fail=0
report() {
  local label="$1" rc="$2" want="$3"
  if [[ "$rc" == "$want" ]]; then
    echo "  PASS $label (exit=$rc)"
    pass=$((pass + 1))
  else
    echo "  FAIL $label (exit=$rc want=$want)" >&2
    fail=$((fail + 1))
  fi
}

echo "::: v1.7.1 Workstream E — verify-staging :::"

# ----- (1) Happy path -----
echo "expected content" > "$adopter/review-board/expected.md"
( cd "$adopter" && git add review-board/expected.md >/dev/null 2>&1 )
run_check --expect review-board/expected.md --forbid docs/forbidden
report "(1) happy path: expected staged, forbid clean" "$?" 0

# ----- (2) Expected path missing -----
run_check --expect review-board/this-was-never-staged.md
report "(2) expected path missing → exit 1" "$?" 1

# ----- (3) Forbidden path staged -----
mkdir -p "$adopter/docs"
echo "oops" > "$adopter/docs/forbidden"
( cd "$adopter" && git add docs/forbidden >/dev/null 2>&1 )
run_check --expect review-board/expected.md --forbid docs
rc3=$?
( cd "$adopter" && git reset HEAD docs/forbidden >/dev/null 2>&1 )
rm -f "$adopter/docs/forbidden"
report "(3) forbidden path staged → exit 1" "$rc3" 1

# ----- (4a) Untracked review artifact in framework submodule -----
mkdir -p "$adopter/.llm-dev/framework/review-board"
echo "wrong-place" > "$adopter/.llm-dev/framework/review-board/stray-artifact.md"
run_check
report "(4a) submodule-untracked default → exit 1" "$?" 1

# ----- (4b) Same artifact but --allow-submodule-untracked -----
run_check --allow-submodule-untracked
report "(4b) --allow-submodule-untracked → exit 0" "$?" 0
rm -f "$adopter/.llm-dev/framework/review-board/stray-artifact.md"

# ----- (5) Summary + max-untracked threshold -----
for i in 1 2 3; do echo "u$i" > "$adopter/untracked$i.txt"; done
run_check --summary-untracked --max-untracked 1 --allow-submodule-untracked
report "(5) --max-untracked threshold exceeded → exit 1" "$?" 1
rm -f "$adopter/untracked1.txt" "$adopter/untracked2.txt" "$adopter/untracked3.txt"

# ----- (6) -h usage -----
bash "$verify_staging" -h >/dev/null 2>&1
report "(6) -h emits usage → exit 0" "$?" 0

echo "::: v1.7.1 Workstream E: $pass passed, $fail failed"
[[ "$fail" -eq 0 ]] || exit 1
exit 0
