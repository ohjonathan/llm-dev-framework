#!/usr/bin/env bash
# EH-12 focused regression: makes the table-driven, sequential python-fixture
# runner in scripts/verify-all.sh non-vacuous.
#
# It proves two things about the REAL runner (never a hand-copied replica):
#   (A) STATIC — the `python_fixtures=()` array carries the migrated
#       EH-1/EH-2/EH-5/EH-6/EH-7 fixtures plus EH-9 in their exact declared
#       order and labels; the loop honors exit 2 = honest skip; and the loop
#       body contains no background/concurrency constructs (sequential).
#   (B) DYNAMIC — the ACTUAL loop body, extracted verbatim from verify-all.sh,
#       is executed over synthetic fixtures with known exit codes (0/2/other)
#       and must (1) emit headings in declared array order and (2) route each
#       fixture to pass / skipped[] / failed[] by the 0=pass, 2=skip,
#       any-other=fail contract.
#
# Exit: 0 all assertions pass; 1 any assertion fails.
set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle_root="$(cd "$here/.." && pwd)"
VA="$bundle_root/scripts/verify-all.sh"

fail=0
pass() { echo "  PASS $*"; }
bad()  { echo "  FAIL $*"; fail=1; }

if [[ ! -f "$VA" ]]; then
  echo "eh12-runner-order-fixture: FAIL (verify-all.sh not found at $VA)"
  exit 1
fi

# ---------------------------------------------------------------------------
# (A) STATIC assertions against the real runner in verify-all.sh
# ---------------------------------------------------------------------------
grep -q 'python_fixtures=(' "$VA" \
  && pass "ordered python_fixtures=() array exists" \
  || bad "python_fixtures=() array missing"

# Exact declared order + labels of the array rows (comments/whitespace stripped).
expected_order='route-trust-derivation-fixture.py|EH-1
route-attestation-profile-fixture.py|EH-2
strip-comments-invariant-fixture.py|EH-5
fallback-enum-drift-fixture.py|EH-6
lib-common-helpers-fixture.py|EH-7
eh9-first-party-round-trip-fixture.py|EH-9
i123-dispatch-telemetry-fixture.py|I123
i124-fb-provider-fallback-state-fixture.py|I124
i129-capture-fixture.py|I129
i87-lean-fixture.py|I87'
actual_order="$(
  awk '/^python_fixtures=\(/{f=1; next} f && /^\)/{f=0} f' "$VA" \
    | sed -e 's/^[[:space:]]*//' \
    | grep -E '^"' \
    | sed -e 's/^"//' -e 's/".*$//'
)"
if [[ "$actual_order" == "$expected_order" ]]; then
  pass "migrated EH-1/2/5/6/7 + EH-9 + I123 + I124 + I129 + I87 rows retain exact declared order and labels"
else
  bad "array order/labels drifted; got:"$'\n'"$actual_order"
fi

grep -q '"$py_rc" -eq 2' "$VA" \
  && pass "runner maps exit 2 = honest skip" \
  || bad "runner missing exit-2 = honest-skip branch"

# Extract the loop body verbatim (literal-substring match; robust to metachars).
loop_body="$(
  awk 'index($0, "for entry in \"${python_fixtures[@]}\""){f=1} f{print} f && /^done$/{exit}' "$VA"
)"
if [[ -z "$loop_body" ]]; then
  bad "could not extract the python_fixtures loop body"
elif printf '%s' "$loop_body" | sed 's/&&//g; s/||//g' | grep -qE '&|xargs|parallel'; then
  # After stripping logical && / ||, any remaining `&` is a background/job
  # operator; xargs/parallel would batch. Either breaks strict sequential order.
  bad "runner loop contains background/concurrency constructs (must be sequential)"
else
  pass "runner loop is sequential (no background jobs / concurrency)"
fi

# ---------------------------------------------------------------------------
# (B) DYNAMIC: execute the REAL extracted loop body over synthetic fixtures
# ---------------------------------------------------------------------------
if [[ -n "$loop_body" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  mkdir -p "$tmp/examples"
  printf 'import sys; print("z-pass ran"); sys.exit(0)\n' > "$tmp/examples/z-pass.py"
  printf 'import sys; print("z-skip ran"); sys.exit(2)\n' > "$tmp/examples/z-skip.py"
  printf 'import sys; print("z-fail ran"); sys.exit(5)\n' > "$tmp/examples/z-fail.py"

  # The variables the extracted loop references, set for a synthetic run.
  # shellcheck disable=SC2034  # consumed inside the eval'd $loop_body (extracted from verify-all.sh); use is not statically visible to shellcheck.
  bundle="$tmp"
  failed=()
  skipped=()
  # shellcheck disable=SC2034  # consumed inside the eval'd $loop_body (extracted from verify-all.sh); use is not statically visible to shellcheck.
  python_fixtures=(
    "z-pass.py|S1"
    "z-skip.py|S2"
    "z-fail.py|S3"
  )
  # eval runs in THIS shell so failed[]/skipped[] mutate here; stdout -> file.
  eval "$loop_body" > "$tmp/out.txt" 2>&1

  # (B1) ordered, sequential headings in declared order
  order="$(grep -oE '^::: z-[a-z]+\.py \(S[0-9]\) :::' "$tmp/out.txt" | tr '\n' ',')"
  if [[ "$order" == "::: z-pass.py (S1) :::,::: z-skip.py (S2) :::,::: z-fail.py (S3) :::," ]]; then
    pass "loop emits headings in declared array order (sequential)"
  else
    bad "heading order wrong: $order"
  fi

  # (B2) exit-code -> ledger routing
  failed_str=" ${failed[*]:-} "
  skipped_str=" ${skipped[*]:-} "
  [[ "$failed_str" != *" z-pass.py "* && "$skipped_str" != *" z-pass.py "* ]] \
    && pass "exit 0 -> pass (not recorded in failed[]/skipped[])" \
    || bad "exit 0 misrouted (failed=[$failed_str] skipped=[$skipped_str])"
  [[ "$skipped_str" == *" z-skip.py "* && "$failed_str" != *" z-skip.py "* ]] \
    && pass "exit 2 -> honest skip (recorded in skipped[])" \
    || bad "exit 2 misrouted (failed=[$failed_str] skipped=[$skipped_str])"
  [[ "$failed_str" == *" z-fail.py "* && "$skipped_str" != *" z-fail.py "* ]] \
    && pass "exit 5 -> failure (recorded in failed[])" \
    || bad "exit 5 misrouted (failed=[$failed_str] skipped=[$skipped_str])"
fi

if [[ "$fail" -ne 0 ]]; then
  echo "eh12-runner-order-fixture: FAIL"
  exit 1
fi
echo "eh12-runner-order-fixture: PASS"
