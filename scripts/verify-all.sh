#!/usr/bin/env bash
# verify-all.sh — run the full conformance suite. Exits non-zero if any
# check fails. As of v1.1.1, schema validation hard-fails when
# check-jsonschema is absent (it used to soft-skip; silent-skip on a
# missing validator looked identical to a passing check). Any other
# check that signals exit-2 is still treated as "skipped (not failed)"
# so CI can surface missing optional dependencies without tripping the
# overall gate.

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-all.sh [--adopter-mode --manifest <path>]

Without flags, runs the framework bundle's full self-conformance suite.
With --adopter-mode, runs manifest-scoped adopter verification only and
skips bundle-only fixtures such as AGY substrate/self-test payloads.
USAGE
}

adopter_mode=0
adopter_manifest=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --adopter-mode) adopter_mode=1 ;;
    --manifest)
      shift
      adopter_manifest="${1:-}"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ "$adopter_mode" == "1" ]]; then
  if [[ -z "$adopter_manifest" || ! -r "$adopter_manifest" ]]; then
    echo "verify-all: --adopter-mode requires --manifest <readable-path>" >&2
    exit 64
  fi
  echo "verify-all: adopter-mode — skipping framework bundle self-fixtures"
  bash "$here/verify-adopter.sh" "$adopter_manifest"
  exit $?
elif [[ -n "$adopter_manifest" ]]; then
  echo "verify-all: --manifest is only valid with --adopter-mode" >&2
  exit 64
fi

checks=(
  "verify-schema.sh"
  "verify-tokens.sh"
  "verify-frontmatter.sh"
  "verify-p3.sh"
  "verify-pre-a.sh"
  "verify-gate-categories.sh"
  # Static self-check (reserved names, entry shape) over the example
  # manifests; the environment-dependent half is covered by
  # examples/gate-env-fixture.sh further down.
  "verify-gate-environment.sh"
  "verify-artifact-paths.sh"
  "verify-hygiene-exemptions.sh"
  "verify-cross-repo-dependencies.sh"
  "verify-merge-authority.sh"
  "verify-historical-receipt-gaps.sh"
  "verify-grep-gates.sh"
  "verify-cleanliness-scope.sh"
  "verify-v1-9-metadata.sh"
  "verify-portability.sh"
  "verify-circuit-breaker.sh"
  "verify-family-dispatch.sh"
  "verify-shellcheck.sh"
  "verify-watch-item.sh"
  "verify-self-review-caveat.sh"
  "verify-advisory-stress-test.sh"
  "verify-run-state.sh"
  "verify-route-resolver.sh"
  "verify-coverage.sh"
  "verify-capability.sh"
  "verify-goal-card.sh"
  "verify-falsification-loop.sh"
  "verify-artifact-library.sh"
  "verify-c4-shadow-equivalence.sh"
  "verify-eh15b-must-fire-corpus.sh"
  "verify-defense-in-isolation.sh"
  "verify-fix-summary-regressions.sh"
)

failed=()
skipped=()

for c in "${checks[@]}"; do
  echo "::: $c :::"
  if bash "$here/$c"; then
    :
  else
    status=$?
    if [[ $status -eq 2 ]]; then
      skipped+=("$c")
    else
      failed+=("$c")
    fi
  fi
  echo
done

# v1.11.1 P1b (external review): verify-version-bump runs with
# --allow-untagged-newest here because verify-all is the DEV/PR-window
# context, where the newest released CHANGELOG entry legitimately may
# not be tagged yet. Release preflight runs `verify-version-bump.sh
# --remote` WITHOUT the flag, so an untagged newest release is caught
# before publish (the v1.10.3-class drift cannot recur for the newest
# release).
echo "::: verify-version-bump.sh (--allow-untagged-newest) :::"
if bash "$here/verify-version-bump.sh" --allow-untagged-newest; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("verify-version-bump.sh")
  else
    failed+=("verify-version-bump.sh")
  fi
fi
echo

# v1.11.1: live-docs sweep (B1). Bundle-only — it sweeps THIS repo's
# README/CHANGELOG/docs against the CHANGELOG-derived current version,
# so it must not run in adopter checkouts (adopter-mode exits before
# this section). Previously the watchdog existed but nothing ran it;
# README drifted two releases stale without a hit.
echo "::: llm-dev verify-live-docs :::"
if "$bundle/scripts/llm-dev" verify-live-docs; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("llm-dev-verify-live-docs")
  else
    failed+=("llm-dev-verify-live-docs")
  fi
fi
echo

# v1.2 fixture regression: verify-d6-gate.sh runs per-deliverable, not
# per-bundle, so the bundle check validates the script against a known-good
# fixture (examples/d6-gate-fixture.md). If the parser or schema drifts,
# this fires before any adopter's deliverable run does.
echo "::: verify-d6-gate.sh (fixture) :::"
if bash "$here/verify-d6-gate.sh" "$bundle/examples/d6-gate-fixture.md"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("verify-d6-gate.sh(fixture)")
  else
    failed+=("verify-d6-gate.sh(fixture)")
  fi
fi
echo

# V2-I127 fixture regression: strict D.6 must require advisory
# falsification closure for v2.1.0+ manifests. The lifecycle portion
# reuses the existing strict-happy receipt fixture and sets
# LLM_DEV_TEST_FIXTURE=1 for the repository's existing dispatch-bypass
# guard; the falsification verifier itself still runs normally.
echo "::: verify-d6-gate.sh (V2-I127 advisory falsification fixtures) :::"
v2_i127_manifest="$bundle/examples/lifecycle-receipt-fixtures/manifest-v210-strict-happy-falsification.yaml"
v2_i127_live_manifest="$bundle/examples/lifecycle-receipt-fixtures/manifest-v210-strict-live-blocker.yaml"
v2_i127_pass_gate="$bundle/examples/falsification-loop/d6/final-approval-v210-pass.md"
v2_i127_missing_gate="$bundle/examples/falsification-loop/d6/final-approval-v210-missing-row.md"
v2_i127_live_gate="$bundle/examples/falsification-loop/d6/final-approval-v210-live-blocker.md"
v2_i127_missing_out="$(mktemp "${TMPDIR:-/tmp}/verify-d6-v2-i127-missing.XXXXXX")"
v2_i127_live_out="$(mktemp "${TMPDIR:-/tmp}/verify-d6-v2-i127-live.XXXXXX")"
if LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" \
    --strict-p3 --skip-dispatch-verification \
    --manifest "$v2_i127_manifest" "$v2_i127_pass_gate"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("verify-d6-gate.sh(v2-i127-pass)")
  else
    failed+=("verify-d6-gate.sh(v2-i127-pass)")
  fi
fi

set +e
LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" \
  --strict-p3 --skip-dispatch-verification \
  --manifest "$v2_i127_manifest" "$v2_i127_missing_gate" >"$v2_i127_missing_out" 2>&1
v2_i127_missing_status=$?
LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" \
  --strict-p3 --skip-dispatch-verification \
  --manifest "$v2_i127_live_manifest" "$v2_i127_live_gate" >"$v2_i127_live_out" 2>&1
v2_i127_live_status=$?
set +e
if [[ "$v2_i127_missing_status" -eq 0 ]]; then
  echo "verify-all: FAILED — V2-I127 missing-row D.6 fixture unexpectedly passed" >&2
  failed+=("verify-d6-gate.sh(v2-i127-missing-row)")
elif ! grep -Fq "Advisory falsification blockers resolved" "$v2_i127_missing_out"; then
  echo "verify-all: FAILED — V2-I127 missing-row fixture did not emit expected diagnostic" >&2
  failed+=("verify-d6-gate.sh(v2-i127-missing-row-diagnostic)")
fi
if [[ "$v2_i127_live_status" -eq 0 ]]; then
  echo "verify-all: FAILED — V2-I127 live-blocker D.6 fixture unexpectedly passed" >&2
  failed+=("verify-d6-gate.sh(v2-i127-live-blocker)")
elif ! grep -Fq "accepted-blocker" "$v2_i127_live_out"; then
  echo "verify-all: FAILED — V2-I127 live-blocker fixture did not emit expected diagnostic" >&2
  failed+=("verify-d6-gate.sh(v2-i127-live-blocker-diagnostic)")
fi
rm -f "$v2_i127_missing_out" "$v2_i127_live_out"
echo

# v1.4.1 fixture regression: verify-lifecycle-claim.sh runs per-deliverable
# (--retro / --archive-log / --postmortem). The bundle check exercises the
# verifier against ten lifecycle-claim-*.md fixtures + a no-arg invocation
# that asserts exit 64 (DB-1 closure: the verifier requires an explicit
# input flag, so it intentionally is NOT in the generic checks=( ... )
# array).
echo "::: verify-lifecycle-claim.sh (fixtures) :::"
# Entry format: name|flag|expected_exit[|optional_manifest_relpath]
# The optional 4th `|`-delimited field, when present, is appended to the
# verifier invocation as `--manifest <bundle>/examples/<relpath>`. The
# v1.4.1 fixture loop introduced 3-field entries; the optional 4th field
# was added in the D.4 fix pass to wire the CODE-2 manifest-backed
# cardinality regression (`lifecycle-claim-product-cardinality.md`).
lifecycle_fixtures=(
  "lifecycle-claim-happy-path.md|--retro|0"
  "lifecycle-claim-hollow-artifact.md|--retro|1"
  "lifecycle-claim-missing-artifact.md|--retro|1"
  "lifecycle-claim-label-bypass.md|--retro|1"
  "lifecycle-claim-outside-framework.md|--archive-log|0"
  "lifecycle-claim-user-facing.md|--retro|0"
  "lifecycle-claim-missing-product-verdict.md|--retro|1"
  "lifecycle-claim-author-family-bypass.md|--retro|1"
  "lifecycle-claim-missing-role.md|--retro|1"
  "lifecycle-claim-same-provider-adversarial.md|--retro|1"
  "lifecycle-claim-invalid-backing-frontmatter.md|--retro|1"
  "lifecycle-claim-product-cardinality.md|--retro|1|lifecycle-claim-fixtures/manifest-multi-b1.yaml"
  # v1.11.0 (issue #64 item 5): code-first sequencing mirror. The
  # manifest declares implementation_sequencing.mode:
  # code-first-user-gated; the retro backing block must mirror it with
  # a non-empty user-gate ref.
  "lifecycle-claim-code-first-happy.md|--retro|0|lifecycle-claim-fixtures/manifest-code-first.yaml"
  "lifecycle-claim-code-first-missing-gate.md|--retro|1|lifecycle-claim-fixtures/manifest-code-first.yaml"
)
lifecycle_fail=0
lifecycle_skip=0
for entry in "${lifecycle_fixtures[@]}"; do
  IFS='|' read -r name flag want manifest_rel <<<"$entry"
  got=0
  if [[ -n "${manifest_rel:-}" ]]; then
    bash "$here/verify-lifecycle-claim.sh" "$flag" "$bundle/examples/$name" --manifest "$bundle/examples/$manifest_rel" >/dev/null 2>&1 || got=$?
  else
    bash "$here/verify-lifecycle-claim.sh" "$flag" "$bundle/examples/$name" >/dev/null 2>&1 || got=$?
  fi
  if [[ "$got" -eq "$want" ]]; then
    if [[ -n "${manifest_rel:-}" ]]; then
      echo "  PASS $name ($flag --manifest $manifest_rel, exit=$got)"
    else
      echo "  PASS $name ($flag, exit=$got)"
    fi
  elif [[ "$got" -eq 2 ]]; then
    echo "  SKIP $name (deps missing; exit=2)"
    lifecycle_skip=1
  else
    echo "  FAIL $name $flag expected=$want got=$got"
    lifecycle_fail=1
  fi
done
# DB-1 closure: no-arg invocation must exit 64 (usage error).
got=0
bash "$here/verify-lifecycle-claim.sh" >/dev/null 2>&1 || got=$?
if [[ "$got" -eq 64 ]]; then
  echo "  PASS no-arg-usage-error (exit=64)"
elif [[ "$got" -eq 2 ]]; then
  echo "  SKIP no-arg-usage-error (deps missing; exit=2)"
  lifecycle_skip=1
else
  echo "  FAIL no-arg-usage-error expected=64 got=$got"
  lifecycle_fail=1
fi
if [[ $lifecycle_fail -ne 0 ]]; then
  failed+=("verify-lifecycle-claim.sh(fixtures)")
elif [[ $lifecycle_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle-claim.sh(fixtures)")
fi
echo

echo "::: provider-limited-exception-fixture.py :::"
if python3 "$bundle/examples/provider-limited-exception-fixture.py"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("provider-limited-exception-fixture.py")
  else
    failed+=("provider-limited-exception-fixture.py")
  fi
fi
echo

echo "::: redispatch-evidence-repair-fixture.py :::"
if python3 "$bundle/examples/redispatch-evidence-repair-fixture.py"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("redispatch-evidence-repair-fixture.py")
  else
    failed+=("redispatch-evidence-repair-fixture.py")
  fi
fi
echo

# v1.5.x (issue #3) + issue #188 fixture loop: confirm
# scripts/check-meta-orchestrator-handoff.sh detects the Worktree Isolation
# section plus the 10-field Meta Orchestrator one-shot handoff checklist
# correctly. The "good" fixture must exit 0 (worktree section + all 10
# fields present); the "bad" fixture must
# exit 1 (at minimum fallback continuation + D.6/E policy + final
# status language + role split are missing — the v1.5.0/#187 incident shape). Closes
# the regression-coverage row of `manifest/issue-3-provider-limited-
# fallback-handoffs.yaml § smoke_checks`.
echo "::: check-meta-orchestrator-handoff.sh (fixtures) :::"
# Entry format: name|expected_exit
mo_handoff_fixtures=(
  "good-full-checklist.md|0"
  "bad-no-fallback-continuation.md|1"
  # V2-I246 (#246 item D): proves the exact acceptance criterion that a handoff saying only
  # "dispatch all three" is REJECTED. That wording is satisfiable by three sequential
  # invocations producing three otherwise-valid receipts, which is how a sequential board
  # acquires the appearance of a concurrent one. Fields 1-10 and Worktree Isolation are
  # deliberately compliant in that fixture, so it can only fail on field 11.
  "bad-dispatch-all-three-only.md|1"
)
mo_handoff_fail=0
for entry in "${mo_handoff_fixtures[@]}"; do
  IFS='|' read -r name want <<<"$entry"
  got=0
  # V2-I246: field 11 (the concurrent-wave contract) is opt-in via
  # --require-concurrent-wave-contract, so the #246 fixture is checked WITH the flag while the
  # two pre-#246 fixtures are checked without it. See the note above the fixture list.
  # Empty-array expansion under `set -u` is an unbound-variable error on bash 3.2 (macOS), so the
  # flag is passed as a plain string rather than an array.
  mo_flag=""
  [[ "$name" == "bad-dispatch-all-three-only.md" ]] && mo_flag="--require-concurrent-wave-contract"
  # shellcheck disable=SC2086
  bash "$here/check-meta-orchestrator-handoff.sh" $mo_flag \
    "$bundle/examples/meta-orchestrator-handoff/$name" \
    >/dev/null 2>&1 || got=$?
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $name (exit=$got)"
  else
    echo "  FAIL $name expected=$want got=$got"
    mo_handoff_fail=1
  fi
done
# V2-I246: the canonical good fixture must ALSO pass with field 11 REQUIRED. Without this the
# corpus would only ever exercise field 11's refusal path, and a field that never accepts anything
# is not a check.
got=0
bash "$here/check-meta-orchestrator-handoff.sh" --require-concurrent-wave-contract \
  "$bundle/examples/meta-orchestrator-handoff/good-full-checklist.md" >/dev/null 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS good-full-checklist.md with --require-concurrent-wave-contract (exit=0)"
else
  echo "  FAIL good-full-checklist.md with --require-concurrent-wave-contract expected=0 got=$got"
  mo_handoff_fail=1
fi

# Negative test: missing argument must exit 64 (usage error) so adopters
# can detect a malformed CI wire-up.
got=0
bash "$here/check-meta-orchestrator-handoff.sh" >/dev/null 2>&1 || got=$?
if [[ "$got" -eq 64 ]]; then
  echo "  PASS no-arg-usage-error (exit=64)"
else
  echo "  FAIL no-arg-usage-error expected=64 got=$got"
  mo_handoff_fail=1
fi
if [[ $mo_handoff_fail -ne 0 ]]; then
  failed+=("check-meta-orchestrator-handoff.sh(fixtures)")
fi
echo

# v1.6.0 (issue #5) fixture loop: verify-lifecycle.sh + verify-d6-gate.sh
# strict-P3 surface. The lifecycle-receipt fixtures live under
# examples/lifecycle-receipt-fixtures/ and reuse the existing
# framework-integrity-remediation review-board artifacts as the
# output-artifact target. `--skip-dispatch-verification` bypasses the
# verify-family-dispatch.sh --require-complete subprocess (which is
# covered independently by verify-family-dispatch.sh's own fixtures);
# the rest of the receipt invariants — hash binding, frontmatter match,
# author-family exclusion, adversarial-provider distinction,
# strict/fallback consistency, and the p3_exception warning-only
# branch — are exercised end-to-end here.
echo "::: verify-lifecycle.sh (fixtures) :::"
# Entry format: name|expected_exit[|extra_flags...]
# --skip-dispatch-verification is gated behind LLM_DEV_TEST_FIXTURE=1
# (D.4 hardening per gemini CODE-ADV-3 / SPEC-ADV-1); we set it here
# for the bundle's own fixture loop.
lifecycle_receipt_fixtures=(
  "manifest-strict-happy.yaml|0"
  "manifest-missing-family.yaml|1"
  "manifest-no-receipts.yaml|1"
  "manifest-hash-mismatch.yaml|1"
  "manifest-self-authored.yaml|1"
  "manifest-fallback-as-strict.yaml|1"
  "manifest-fallback-warning-only.yaml|0|--allow-warn"
  "manifest-frontmatter-mismatch.yaml|1"
  "manifest-same-provider-adversarial.yaml|1"
  # v1.6 + ADR 0007 §4: codex (author) + gpt (B.1 adversarial) share
  # provider=openai under PROVIDER_EQUIVALENCE and MUST be rejected.
  # Pre-v1.6 (literal-stem only) would have wrongly accepted.
  "manifest-codex-gpt-same-provider-adversarial.yaml|1"
  # v1.7.0 F37 (Issue #16): parallel sibling-slot dispatch attestation.
  # happy = all B.1/D.2/D.5 sibling receipts share one dispatch_batch_id.
  # missing = neither dispatch_batch_id nor sequential_dispatch_caveat
  #   anywhere → MUST fail with parallelism-attestation-missing under
  #   manifest_version: "1.7.0".
  # sequential = every receipt carries sequential_dispatch_caveat →
  #   passes under clause (b) of the F37 attestation rule.
  "manifest-parallel-batch-happy.yaml|0"
  "manifest-parallel-batch-missing.yaml|1"
  "manifest-parallel-sequential-caveat.yaml|0"
  # v1.11.0 (issue #64 item 7): supplemental same-provider reviews
  # (inventory schema_version 4). happy = strict set complete + one
  # declared claude-sonnet product supplemental pass → exit 0 plus the
  # separate non-gating summary line (asserted below the loop).
  # claims-strict / shadows-tuple / cross-provider exercise the three
  # core refusal diagnostics.
  "manifest-supplemental-happy.yaml|0"
  "manifest-supplemental-claims-strict.yaml|1"
  "manifest-supplemental-shadows-tuple.yaml|1"
  "manifest-supplemental-cross-provider.yaml|1"
)
lr_fail=0
lr_skip=0
for entry in "${lifecycle_receipt_fixtures[@]}"; do
  IFS='|' read -r name want extra <<<"$entry"
  got=0
  LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-lifecycle.sh" \
    "$bundle/examples/lifecycle-receipt-fixtures/$name" \
    --mode strict-p3 \
    --skip-dispatch-verification \
    $extra \
    >/dev/null 2>&1 || got=$?
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $name (exit=$got${extra:+ $extra})"
  elif [[ "$got" -eq 2 ]]; then
    echo "  SKIP $name (deps missing; exit=2)"
    lr_skip=1
  else
    echo "  FAIL $name expected=$want got=$got"
    lr_fail=1
  fi
done
# Negative test: --skip-dispatch-verification without LLM_DEV_TEST_FIXTURE=1
# must hard-fail (exit 64) so adopters can't silently bypass dispatch
# attestation in production CI.
got=0
bash "$here/verify-lifecycle.sh" \
  "$bundle/examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml" \
  --mode strict-p3 --skip-dispatch-verification >/dev/null 2>&1 || got=$?
if [[ "$got" -eq 64 ]]; then
  echo "  PASS env-guard-rejects-skip-flag (exit=64)"
else
  echo "  FAIL env-guard-rejects-skip-flag expected=64 got=$got"
  lr_fail=1
fi
# v1.11.0 (issue #64 item 7): the supplemental-happy fixture must report
# supplemental passes on a SEPARATE summary line, visibly excluded from
# strict-P3 receipt counts.
sup_out="$(LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-lifecycle.sh" \
  "$bundle/examples/lifecycle-receipt-fixtures/manifest-supplemental-happy.yaml" \
  --mode strict-p3 --skip-dispatch-verification 2>&1 || true)"
if grep -q "supplemental same-provider reviews: 1 (non-gating; excluded from strict-P3 receipt counts)" <<<"$sup_out"; then
  echo "  PASS supplemental-summary-line-present"
else
  echo "  FAIL supplemental-summary-line-present — summary line missing from verify-lifecycle output"
  lr_fail=1
fi
if [[ $lr_fail -ne 0 ]]; then
  failed+=("verify-lifecycle.sh(fixtures)")
elif [[ $lr_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle.sh(fixtures)")
fi
echo

# v1.8.0 (Issue #10) fixture loop: provider-limited fallback lifecycle
# mode. Each fixture pair (manifest + receipts under
# examples/v1_8-fallback-fixtures/) exercises one slice of the new
# --mode provider-limited-fallback verifier surface:
#   - valid fallback (passes fallback mode, fails strict-P3 mode)
#   - missing blockage evidence
#   - simultaneous strict-P3 + fallback claim
#   - missing re-adjudication queue (judgment-bearing)
#   - operator-judged clean (passes with operator_judged_fallback_complete)
#   - operator-judged missing disclosure (fails)
#   - mechanical-stub-only (always fails fallback completion)
#   - blocked-family unknown ref (fails)
echo "::: verify-lifecycle.sh --mode provider-limited-fallback (fixtures) :::"
# Entry format: name|mode|expected_exit[|extra_flags]
v18_fallback_fixtures=(
  "manifest-v18-valid-fallback.yaml|provider-limited-fallback|0"
  "manifest-v18-valid-fallback.yaml|strict-p3|1"
  "manifest-v18-missing-blockage-evidence.yaml|provider-limited-fallback|1"
  "manifest-v18-missing-re-adj.yaml|provider-limited-fallback|1"
  "manifest-v18-operator-judged-clean.yaml|provider-limited-fallback|0"
  "manifest-v18-operator-judged-missing-disclosure.yaml|provider-limited-fallback|1"
  "manifest-v18-mechanical-stub-only.yaml|provider-limited-fallback|1"
  "manifest-v18-blocked-family-unknown-ref.yaml|provider-limited-fallback|1"
  # Soundness regression fixtures (adopter review 2026-05-21):
  "manifest-v18-wrong-family-discharge.yaml|provider-limited-fallback|1"
  "manifest-v18-provider-blockage-bad-sha.yaml|provider-limited-fallback|1"
  # Round-2 soundness regression fixtures (adopter review 2026-05-21):
  "manifest-v18-yaml-int-sha-bypass.yaml|provider-limited-fallback|1"
  "manifest-v18-provider-scoped-happy.yaml|provider-limited-fallback|0"
  # Round-3 soundness regression fixture (adopter review 2026-05-21):
  "manifest-v18-provider-ref-discharge.yaml|provider-limited-fallback|0"
  # Round-4 soundness regression fixture (adopter review 2026-05-21):
  "manifest-v18-cross-pollination.yaml|provider-limited-fallback|1"
)
v18_fail=0
v18_skip=0
v18_fixture_dir="$bundle/examples/v1_8-fallback-fixtures"
if [[ ! -d "$v18_fixture_dir" ]]; then
  echo "  SKIP v1.8.0 fixtures (fixture directory missing — v1.8.0 not yet installed)"
  v18_skip=1
else
  for entry in "${v18_fallback_fixtures[@]}"; do
    IFS='|' read -r name mode want extra <<<"$entry"
    got=0
    LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-lifecycle.sh" \
      "$v18_fixture_dir/$name" \
      --mode "$mode" \
      --skip-dispatch-verification \
      $extra \
      >/dev/null 2>&1 || got=$?
    if [[ "$got" -eq "$want" ]]; then
      echo "  PASS $name --mode $mode (exit=$got)"
    elif [[ "$got" -eq 2 ]]; then
      echo "  SKIP $name (deps missing; exit=2)"
      v18_skip=1
    else
      echo "  FAIL $name --mode $mode expected=$want got=$got"
      v18_fail=1
    fi
  done
fi
if [[ $v18_fail -ne 0 ]]; then
  failed+=("verify-lifecycle.sh(v1.8.0-fallback-fixtures)")
elif [[ $v18_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle.sh(v1.8.0-fallback-fixtures)")
fi
echo

echo "::: record-fallback-receipt generator fixtures :::"
if [[ ! -d "$v18_fixture_dir" ]]; then
  echo "  SKIP record-fallback-receipt fixtures (fixture directory missing)"
  skipped+=("record-fallback-receipt-fixtures")
elif [[ ! -f "$v18_fixture_dir/run-record-fallback-receipt-fixtures.sh" ]]; then
  echo "  SKIP record-fallback-receipt fixtures (runner missing)"
  skipped+=("record-fallback-receipt-fixtures")
else
  got=0
  bash "$v18_fixture_dir/run-record-fallback-receipt-fixtures.sh" >/dev/null 2>&1 || got=$?
  if [[ "$got" -eq 0 ]]; then
    echo "  PASS record-fallback-receipt positive + negative fixtures"
  else
    echo "  FAIL record-fallback-receipt fixtures (exit=$got)"
    failed+=("record-fallback-receipt-fixtures")
  fi
fi
echo

# v1.9.x (PR #31 P2 fix, supersedes v1.9.1): provider-limited fallback
# fixtures exercised end-to-end WITHOUT --skip-dispatch-verification.
# This loop is the v1.9.2 closure of v1.9.1 retro item #1 — the silent
# coverage gap that hid the P1 hash-binding bug in v1.9.1 PR #31. Any
# regression of the new fallback dispatch-method / provenance / binding
# branch surfaces here on every verify-all run.
echo "::: v1.9.x fallback fixtures (provider-limited-fallback mode, no --skip-dispatch-verification) :::"
# Entry format: name|mode|expected_exit
v1_9x_fallback_fixtures=(
  # v1.10.1 / issue #52: zero-attempt provider-limited fallback is now a
  # hard failure (`zero-attempt-provider-limited-fallback` /
  # `orchestrator-self-grant`), even for older v1.9.x fixture manifests.
  "manifest-v18-external-cli-fell-back-to-no-cli.yaml|provider-limited-fallback|1"
  "manifest-v18-fallback-output-hash-mismatch.yaml|provider-limited-fallback|1"
  "manifest-v18-fallback-transcript-hash-mismatch.yaml|provider-limited-fallback|1"
  "manifest-v18-fallback-dispatch-result-path-missing.yaml|provider-limited-fallback|1"
  "manifest-v18-fallback-intent-says-external-cli-no-reason.yaml|provider-limited-fallback|1"
  # v1.9.2 PR #31 P1 fix:
  "manifest-v18-fallback-dispatch-artifact-mismatch.yaml|provider-limited-fallback|1"
  # v1.9.2 D.4 fix (peer F1 + adversarial F1): missing-field bypass:
  "manifest-v18-fallback-missing-artifact-sha.yaml|provider-limited-fallback|1"
  # v1.9.4 lookup-helper closure of v1.9.3 D.2 F3-PEER + F2-ADV:
  # wrong-first/correct-second (previously positive for lookup; now
  # intentionally fails earlier because every supporting fallback row is
  # zero-attempt):
  "manifest-v18-fallback-lookup-wrong-first-correct-second.yaml|provider-limited-fallback|1"
  # multiple same-(family, role) candidates, none hash-match (negative —
  # helper refuses to choose, dispatch-entry-not-found fires):
  "manifest-v18-fallback-lookup-no-match-ambiguous.yaml|provider-limited-fallback|1"
  # covering-loop mirror of wrong-first/correct-second (also fails under
  # the zero-attempt fallback hardening):
  "manifest-v18-fallback-lookup-covering-wrong-first.yaml|provider-limited-fallback|1"
  # v1.9.4 PR #35 reviewer P1 fixture (tier-terminal-on-structural-match):
  # exact-id entry with status=failed + unrelated dispatch_id entry
  # with status=completed and matching hash must FAIL closed via
  # dispatch-entry-not-found, NOT be silently backed by the unrelated
  # completed entry.
  "manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml|provider-limited-fallback|1"
)
v1_9x_fail=0
v1_9x_skip=0
if [[ ! -d "$v18_fixture_dir" ]]; then
  echo "  SKIP v1.9.x fixtures (fixture directory missing — v1.8.0 not yet installed)"
  v1_9x_skip=1
else
  for entry in "${v1_9x_fallback_fixtures[@]}"; do
    IFS='|' read -r name mode want <<<"$entry"
    got=0
    bash "$here/verify-lifecycle.sh" \
      "$v18_fixture_dir/$name" \
      --mode "$mode" \
      >/dev/null 2>&1 || got=$?
    if [[ "$got" -eq "$want" ]]; then
      echo "  PASS $name --mode $mode (exit=$got)"
    elif [[ "$got" -eq 2 ]]; then
      echo "  SKIP $name (deps missing; exit=2)"
      v1_9x_skip=1
    else
      echo "  FAIL $name --mode $mode expected=$want got=$got"
      v1_9x_fail=1
    fi
  done
fi
if [[ $v1_9x_fail -ne 0 ]]; then
  failed+=("verify-lifecycle.sh(v1.9.x-fallback-fixtures)")
elif [[ $v1_9x_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle.sh(v1.9.x-fallback-fixtures)")
fi
echo

# v1.9.5 framework-slice self-receipting fixtures (provider-limited-
# fallback mode, no --skip-dispatch-verification). Each fixture
# exercises the new orchestrator_artifacts validator (schema v3) and
# the five new diagnostics:
#   orchestrator-artifact-hash-mismatch
#   orchestrator-artifact-tuple-missing
#   orchestrator-artifact-frontmatter-mismatch
#   orchestrator-artifact-re-adjudication-missing
#   orchestrator-artifact-strict-p3-claim-rejected
# All v1.9.5 fixtures use all-fallback receipts so they route through
# the in-process fallback provenance check (not verify-family-
# dispatch.sh, which the v1.9.5 convention does not need to extend).
# Strict-P3 receipts are unchanged and continue to be carried by the
# issue-5 strict-P3 production fixture above.
# v1.10.1 zero-attempt fallback hardening (#52) intentionally rejects
# the historically accepted all-fallback "pass" fixtures unless a
# legitimate external-cli / external-api / AGY attempt exists first.
echo "::: v1.9.5 self-receipting fixtures (provider-limited-fallback mode, no --skip-dispatch-verification) :::"
v1_9_5_self_receipting_dir="$here/../examples/v1_9_5-self-receipting-fixtures"
v1_9_5_self_receipting_fixtures=(
  "manifest-v195-self-receipted-pass.yaml|provider-limited-fallback|1"
  "manifest-v195-no-inventory-review-pending.yaml|provider-limited-fallback|1"
  "manifest-v195-same-family-non-strict.yaml|provider-limited-fallback|1"
  "manifest-v195-bad-receipt-hash.yaml|provider-limited-fallback|1"
  "manifest-v195-bad-orchestrator-artifact-hash.yaml|provider-limited-fallback|1"
  "manifest-v195-missing-orchestrator-d6.yaml|provider-limited-fallback|1"
  "manifest-v195-d6-cites-bad-sha.yaml|provider-limited-fallback|1"
  "manifest-v195-strict-p3-rejects-counts-toward-true.yaml|provider-limited-fallback|1"
  # PR #36 round-2 P1 closure (adopter review 2026-05-23). A v3
  # inventory that omits / empties / malforms orchestrator_artifacts[]
  # must fail closed with orchestrator-artifact-required-under-v3;
  # without these regression fixtures the convention could be
  # bypassed down to receipts-only proof.
  "manifest-v195-v3-missing-orchestrator-artifacts.yaml|provider-limited-fallback|1"
  "manifest-v195-v3-empty-orchestrator-artifacts.yaml|provider-limited-fallback|1"
  "manifest-v195-v3-malformed-orchestrator-artifacts.yaml|provider-limited-fallback|1"
)
v1_9_5_fail=0
v1_9_5_skip=0
if [[ ! -d "$v1_9_5_self_receipting_dir" ]]; then
  echo "  SKIP v1.9.5 fixtures (fixture directory missing — v1.9.5 not yet installed)"
  v1_9_5_skip=1
else
  for entry in "${v1_9_5_self_receipting_fixtures[@]}"; do
    IFS='|' read -r name mode want <<<"$entry"
    got=0
    bash "$here/verify-lifecycle.sh" \
      "$v1_9_5_self_receipting_dir/$name" \
      --mode "$mode" \
      >/dev/null 2>&1 || got=$?
    if [[ "$got" -eq "$want" ]]; then
      echo "  PASS $name --mode $mode (exit=$got)"
    elif [[ "$got" -eq 2 ]]; then
      echo "  SKIP $name (deps missing; exit=2)"
      v1_9_5_skip=1
    else
      echo "  FAIL $name --mode $mode expected=$want got=$got"
      v1_9_5_fail=1
    fi
  done
fi
if [[ $v1_9_5_fail -ne 0 ]]; then
  failed+=("verify-lifecycle.sh(v1.9.5-self-receipting-fixtures)")
elif [[ $v1_9_5_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle.sh(v1.9.5-self-receipting-fixtures)")
fi
echo

# v1.9.6 self-receipting dogfood re-adjudication fixtures. Exercise
# the provider-equality widening of the orchestrator-artifact
# re-adjudication overlap rule (manifest_version >= 1.9.6 only;
# v1.9.5 manifests keep family-equality). The three fixtures cover:
#   - rule fires under provider-equality without re_adjudication_ref
#   - rule satisfied when re_adjudication_ref resolves to a queue id
#   - rule does NOT fire on a clean cross-provider D.2/D.5 set
# v1.10.1 zero-attempt fallback hardening (#52) intentionally rejects
# the latter two until their fallback receipts are backed by an actual
# external-cli / external-api / AGY attempt.
echo "::: v1.9.6 self-receipting dogfood re-adjudication fixtures (provider-limited-fallback mode) :::"
v1_9_6_self_receipting_dir="$here/../examples/v1_9_6-self-receipting-dogfood-fixtures"
v1_9_6_self_receipting_fixtures=(
  "manifest-v196-provider-equality-fires-without-ref.yaml|provider-limited-fallback|1"
  "manifest-v196-provider-equality-passes-with-ref.yaml|provider-limited-fallback|1"
  "manifest-v196-cross-provider-no-rule-fire.yaml|provider-limited-fallback|1"
)
v1_9_6_fail=0
v1_9_6_skip=0
if [[ ! -d "$v1_9_6_self_receipting_dir" ]]; then
  echo "  SKIP v1.9.6 fixtures (fixture directory missing — v1.9.6 not yet installed)"
  v1_9_6_skip=1
else
  for entry in "${v1_9_6_self_receipting_fixtures[@]}"; do
    IFS='|' read -r name mode want <<<"$entry"
    got=0
    bash "$here/verify-lifecycle.sh" \
      "$v1_9_6_self_receipting_dir/$name" \
      --mode "$mode" \
      >/dev/null 2>&1 || got=$?
    if [[ "$got" -eq "$want" ]]; then
      echo "  PASS $name --mode $mode (exit=$got)"
    elif [[ "$got" -eq 2 ]]; then
      echo "  SKIP $name (deps missing; exit=2)"
      v1_9_6_skip=1
    else
      echo "  FAIL $name --mode $mode expected=$want got=$got"
      v1_9_6_fail=1
    fi
  done
fi
if [[ $v1_9_6_fail -ne 0 ]]; then
  failed+=("verify-lifecycle.sh(v1.9.6-self-receipting-fixtures)")
elif [[ $v1_9_6_skip -ne 0 ]]; then
  skipped+=("verify-lifecycle.sh(v1.9.6-self-receipting-fixtures)")
fi
echo

# v1.10.0 AGY CLI migration fixture-provenance loop (Slice 1 owner;
# Slice 2 + Slice 4 add payloads under the same directory).
#
# Every fixture in examples/v1_10_0-agy-cli-migration-fixtures/ MUST
# carry the five provenance fields:
#   - fixture_path
#   - runner_output_sha256
#   - captured_at
#   - session_id
#   - exact_invocation
#
# It MUST also be free of forbidden secret fields:
#   - account_id, email, refresh_token, access_token
#
# Skip-safe: when the directory is absent or contains no *.yaml files,
# the loop emits SKIP and exits within itself with exit-2-equivalent
# semantics (recorded in the `skipped` ledger).
echo "::: v1.10.0 AGY CLI migration fixture-provenance loop :::"
agy_fixtures_dir="$here/../examples/v1_10_0-agy-cli-migration-fixtures"
agy_required_fields=(
  "fixture_path"
  "runner_output_sha256"
  "captured_at"
  "session_id"
  "exact_invocation"
)
agy_forbidden_fields=(
  "account_id"
  "email"
  "refresh_token"
  "access_token"
)
# Note: `secret`-substring guard is intentionally NOT a regex on the
# whole file — `secrets_stored: false` is the literal provenance
# declaration and must remain. The forbidden-fields loop above
# rejects bare keys named `email`, `account_id`, `refresh_token`,
# `access_token` (the value-side email-leak guard further down
# catches @-bearing values regardless of the key name).
agy_fail=0
agy_skip=0
if [[ ! -d "$agy_fixtures_dir" ]]; then
  echo "  SKIP AGY fixtures (directory missing — v1.10.0 Slice 1 not yet installed)"
  agy_skip=1
else
  shopt -s nullglob
  agy_fixture_files=("$agy_fixtures_dir"/*.yaml)
  shopt -u nullglob
  if [[ ${#agy_fixture_files[@]} -eq 0 ]]; then
    echo "  SKIP AGY fixtures (no *.yaml fixtures present in directory)"
    agy_skip=1
  else
    for fx in "${agy_fixture_files[@]}"; do
      fx_base="$(basename "$fx")"
      # Structural scope: the provenance contract applies to the
      # fixture's YAML frontmatter (between the first two `---`
      # lines). The markdown body documents assertions and may
      # legitimately quote negative-case patterns (e.g., F16
      # documents what a `refresh_token=` leak would look like) —
      # those quoted examples are documentation, not data, and must
      # not trip the secret-leak guard.
      fm="$(awk 'BEGIN{seen=0} /^---[[:space:]]*$/{seen++; if(seen==2)exit; next} seen==1{print}' "$fx")"
      if [[ -z "$fm" ]]; then
        echo "  FAIL $fx_base (no YAML frontmatter found between first two --- markers)"
        agy_fail=1
        continue
      fi
      missing=()
      for field in "${agy_required_fields[@]}"; do
        if ! printf '%s\n' "$fm" | grep -qE "^${field}:"; then
          missing+=("$field")
        fi
      done
      forbidden=()
      for ffield in "${agy_forbidden_fields[@]}"; do
        if printf '%s\n' "$fm" | grep -qE "^[[:space:]]*${ffield}[:=]"; then
          forbidden+=("$ffield")
        fi
      done
      # Email-leak guard: forbid an @-bearing token anywhere in the
      # frontmatter values. The `source` field for
      # credential_provenance must be a human-readable non-secret
      # label, not a literal address.
      email_hits=0
      if printf '%s\n' "$fm" | grep -qE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'; then
        email_hits=1
      fi
      if [[ ${#missing[@]} -eq 0 && ${#forbidden[@]} -eq 0 && $email_hits -eq 0 ]]; then
        echo "  PASS $fx_base (all 5 provenance fields present; no forbidden secrets in frontmatter)"
      else
        msg=""
        if [[ ${#missing[@]} -gt 0 ]]; then
          msg="missing=[${missing[*]}]"
        fi
        if [[ ${#forbidden[@]} -gt 0 ]]; then
          msg="$msg forbidden=[${forbidden[*]}]"
        fi
        if [[ $email_hits -ne 0 ]]; then
          msg="$msg email-leak=yes"
        fi
        echo "  FAIL $fx_base $msg"
        agy_fail=1
      fi
    done
  fi
fi
if [[ $agy_fail -ne 0 ]]; then
  failed+=("verify-all.sh(v1.10.0-agy-fixture-provenance)")
elif [[ $agy_skip -ne 0 ]]; then
  skipped+=("verify-all.sh(v1.10.0-agy-fixture-provenance)")
fi
echo

# PR #80 S1 model-routing contract-gate fixture provenance. These are
# plain YAML descriptors (not markdown-frontmatter fixtures) because
# the executable harness below provides the mechanical output.
echo "::: model-routing contract gate fixture-provenance loop :::"
s1_contract_fixtures_dir="$here/../examples/model-routing-contract-gates-fixtures"
s1_contract_required_fields=(
  "fixture_path"
  "runner_output_sha256"
  "runner_output_kind"
  "captured_at"
  "session_id"
  "exact_invocation"
)
s1_contract_fail=0
s1_contract_skip=0
if [[ ! -d "$s1_contract_fixtures_dir" ]]; then
  echo "  SKIP S1 contract fixtures (directory missing)"
  s1_contract_skip=1
else
  shopt -s nullglob
  s1_contract_fixture_files=("$s1_contract_fixtures_dir"/*.yaml)
  shopt -u nullglob
  if [[ ${#s1_contract_fixture_files[@]} -eq 0 ]]; then
    echo "  SKIP S1 contract fixtures (no *.yaml fixtures present in directory)"
    s1_contract_skip=1
  else
    for fx in "${s1_contract_fixture_files[@]}"; do
      fx_base="$(basename "$fx")"
      missing=()
      for field in "${s1_contract_required_fields[@]}"; do
        if ! grep -qE "^${field}:" "$fx"; then
          missing+=("$field")
        fi
      done
      if ! grep -qE '^runner_output_sha256: "?[0-9a-f]{64}"?$' "$fx"; then
        missing+=("runner_output_sha256:64hex")
      fi
      if [[ ${#missing[@]} -eq 0 ]]; then
        echo "  PASS $fx_base (S1 provenance fields present)"
      else
        echo "  FAIL $fx_base missing=[${missing[*]}]"
        s1_contract_fail=1
      fi
    done
  fi
fi
if [[ $s1_contract_fail -ne 0 ]]; then
  failed+=("verify-all.sh(model-routing-contract-fixture-provenance)")
elif [[ $s1_contract_skip -ne 0 ]]; then
  skipped+=("verify-all.sh(model-routing-contract-fixture-provenance)")
fi
echo

echo "::: model-routing-contract-gates-fixture.py :::"
if python3 "$bundle/examples/model-routing-contract-gates-fixture.py"; then
  :
else
  failed+=("model-routing-contract-gates-fixture.py")
fi
echo

# PR #80 S2 redaction fixture provenance. These descriptors are
# structural; the executable fixture below owns the mechanical cases.
echo "::: model-routing redaction fixture-provenance loop :::"
s2_redaction_fixtures_dir="$here/../examples/model-routing-redaction-fixtures"
s2_redaction_required_fields=(
  "fixture_path"
  "runner_output_kind"
  "captured_at"
  "session_id"
  "exact_invocation"
)
s2_redaction_fail=0
s2_redaction_skip=0
if [[ ! -d "$s2_redaction_fixtures_dir" ]]; then
  echo "  SKIP S2 redaction fixtures (directory missing)"
  s2_redaction_skip=1
else
  shopt -s nullglob
  s2_redaction_fixture_files=("$s2_redaction_fixtures_dir"/*.yaml)
  shopt -u nullglob
  if [[ ${#s2_redaction_fixture_files[@]} -eq 0 ]]; then
    echo "  SKIP S2 redaction fixtures (no *.yaml fixtures present in directory)"
    s2_redaction_skip=1
  else
    for fx in "${s2_redaction_fixture_files[@]}"; do
      fx_base="$(basename "$fx")"
      missing=()
      for field in "${s2_redaction_required_fields[@]}"; do
        if ! grep -qE "^${field}:" "$fx"; then
          missing+=("$field")
        fi
      done
      if [[ ${#missing[@]} -eq 0 ]]; then
        echo "  PASS $fx_base (S2 provenance fields present)"
      else
        echo "  FAIL $fx_base missing=[${missing[*]}]"
        s2_redaction_fail=1
      fi
    done
  fi
fi
if [[ $s2_redaction_fail -ne 0 ]]; then
  failed+=("verify-all.sh(model-routing-redaction-fixture-provenance)")
elif [[ $s2_redaction_skip -ne 0 ]]; then
  skipped+=("verify-all.sh(model-routing-redaction-fixture-provenance)")
fi
echo

echo "::: model-routing-redaction-fixture.py :::"
if python3 "$bundle/examples/model-routing-redaction-fixture.py"; then
  :
else
  failed+=("model-routing-redaction-fixture.py")
fi
echo

# PR #80 S3/S4a OpenCode advisory route fixture provenance.
echo "::: model-routing OpenCode fixture-provenance loop :::"
s3_opencode_fixtures_dir="$here/../examples/model-routing-opencode-fixtures"
s3_opencode_required_fields=(
  "fixture_path"
  "runner_output_kind"
  "captured_at"
  "session_id"
  "exact_invocation"
)
s3_opencode_fail=0
s3_opencode_skip=0
if [[ ! -d "$s3_opencode_fixtures_dir" ]]; then
  echo "  SKIP S3 OpenCode fixtures (directory missing)"
  s3_opencode_skip=1
else
  shopt -s nullglob
  s3_opencode_fixture_files=("$s3_opencode_fixtures_dir"/*.yaml)
  shopt -u nullglob
  if [[ ${#s3_opencode_fixture_files[@]} -eq 0 ]]; then
    echo "  SKIP S3 OpenCode fixtures (no *.yaml fixtures present in directory)"
    s3_opencode_skip=1
  else
    for fx in "${s3_opencode_fixture_files[@]}"; do
      fx_base="$(basename "$fx")"
      missing=()
      for field in "${s3_opencode_required_fields[@]}"; do
        if ! grep -qE "^${field}:" "$fx"; then
          missing+=("$field")
        fi
      done
      if [[ ${#missing[@]} -eq 0 ]]; then
        echo "  PASS $fx_base (OpenCode provenance fields present)"
      else
        echo "  FAIL $fx_base missing=[${missing[*]}]"
        s3_opencode_fail=1
      fi
    done
  fi
fi
if [[ $s3_opencode_fail -ne 0 ]]; then
  failed+=("verify-all.sh(model-routing-opencode-fixture-provenance)")
elif [[ $s3_opencode_skip -ne 0 ]]; then
  skipped+=("verify-all.sh(model-routing-opencode-fixture-provenance)")
fi
echo

echo "::: model-routing-opencode-fixture.py :::"
if python3 "$bundle/examples/model-routing-opencode-fixture.py"; then
  :
else
  failed+=("model-routing-opencode-fixture.py")
fi
echo

echo "::: model-routing-neuralwatt-opencode-live-probe.py :::"
if [[ "${LLM_DEV_VERIFY_LIVE_PROBES:-0}" == "1" ]]; then
  if python3 "$bundle/examples/model-routing-neuralwatt-opencode-live-probe.py"; then
    :
  else
    failed+=("model-routing-neuralwatt-opencode-live-probe.py")
  fi
else
  echo "  SKIP live Neuralwatt/OpenCode probe (set LLM_DEV_VERIFY_LIVE_PROBES=1 to run operator smoke test)"
  skipped+=("model-routing-neuralwatt-opencode-live-probe.py")
fi
echo

echo "::: model-routing-live-probe-gate-fixture.sh :::"
if bash "$bundle/examples/model-routing-live-probe-gate-fixture.sh"; then
  :
else
  failed+=("model-routing-live-probe-gate-fixture.sh")
fi
echo

echo "::: verify-family-dispatch-exec-path-fixture.py :::"
if python3 "$bundle/examples/verify-family-dispatch-exec-path-fixture.py"; then
  :
else
  failed+=("verify-family-dispatch-exec-path-fixture.py")
fi
echo

echo "::: verify-family-dispatch-audit-failure-fixture.py :::"
if python3 "$bundle/examples/verify-family-dispatch-audit-failure-fixture.py"; then
  :
else
  failed+=("verify-family-dispatch-audit-failure-fixture.py")
fi
echo

echo "::: model-routing-strict-p3-attestation-fixture.py :::"
if python3 "$bundle/examples/model-routing-strict-p3-attestation-fixture.py"; then
  :
else
  failed+=("model-routing-strict-p3-attestation-fixture.py")
fi
echo

echo "::: route-profile-fixture.py :::"
if python3 "$bundle/examples/route-profile-fixture.py"; then
  :
else
  failed+=("route-profile-fixture.py")
fi
echo

echo "::: model-capability-assess-fixture.py :::"
if python3 "$bundle/examples/model-capability-assess-fixture.py"; then
  :
else
  failed+=("model-capability-assess-fixture.py")
fi
echo

# v2 Wave 0 negative fixtures — direct-run coverage (also exercised by
# verify-run-state.sh / verify-coverage.sh / verify-capability.sh in the
# checks=() array above). Each is fail-closed: nonzero exit if its wall breaks.
echo "::: v2-wave0-no-restamp-tamper-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-no-restamp-tamper-fixture.py"; then
  :
else
  failed+=("v2-wave0-no-restamp-tamper-fixture.py")
fi
echo

echo "::: v2-wave0-run-state-redaction-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-run-state-redaction-fixture.py"; then
  :
else
  failed+=("v2-wave0-run-state-redaction-fixture.py")
fi
echo

echo "::: v2-wave0-falsifier-b-coverage-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-falsifier-b-coverage-fixture.py"; then
  :
else
  failed+=("v2-wave0-falsifier-b-coverage-fixture.py")
fi
echo

echo "::: v2-wave0-l2-digest-injectivity-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-l2-digest-injectivity-fixture.py"; then
  :
else
  failed+=("v2-wave0-l2-digest-injectivity-fixture.py")
fi
echo

echo "::: v2-wave0-capability-no-promote-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-capability-no-promote-fixture.py"; then
  :
else
  failed+=("v2-wave0-capability-no-promote-fixture.py")
fi
echo

echo "::: v2-wave0-identity-lookup-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-identity-lookup-fixture.py"; then
  :
else
  failed+=("v2-wave0-identity-lookup-fixture.py")
fi
echo

# v2 Wave-2 falsifier fixtures (runbook §6 — the orchestrator owns fixture
# registration on the shared verify-all surface). T2's RP-4 fixtures (rp4-*) live
# on THIS branch and fail-closed. T1's RP-2 fixtures (rp2-*) live on the RP-2
# branch (v2/w2-rp2-cache) — they are registered here so the wall exists the moment
# RP-2 merges, but SKIP (non-failing) while their file is absent on this branch, so
# verify-all stays green here until RP-2 lands. Once both merge, all 11 run green.
for _v2w2_fx in \
  v2-wave2-rp4-cache-run-state-hygiene-fixture.py \
  v2-wave2-rp4-eh3-depth-audit-fixture.py \
  v2-wave2-rp4-cli-probe-bounded-completion-fixture.py \
  v2-wave2-rp4-d2-splice-urlfrag-fixture.py \
  v2-wave2-rp4-at-rest-exemption-fixture.py \
  v2-wave2-rp4-at-rest-registry-closed-set-fixture.py ; do
  echo "::: $_v2w2_fx :::"
  if python3 "$bundle/examples/$_v2w2_fx"; then
    :
  else
    failed+=("$_v2w2_fx")
  fi
  echo
done
for _v2w2_rp2_fx in \
  v2-wave2-rp2-cache-no-promote-fixture.py \
  v2-wave2-rp2-cache-identity-lookup-fixture.py \
  v2-wave2-rp2-cache-no-secrets-fixture.py \
  v2-wave2-rp2-cache-expiry-fixture.py \
  v2-wave2-rp2-eh4-run-state-gate-edges-fixture.py \
  v2-wave2-rp2-cache-w0l3-shape-fixture.py ; do
  echo "::: $_v2w2_rp2_fx :::"
  if [[ ! -f "$bundle/examples/$_v2w2_rp2_fx" ]]; then
    echo "  SKIP $_v2w2_rp2_fx (RP-2 branch fixture; absent until v2/w2-rp2-cache merges)"
    skipped+=("$_v2w2_rp2_fx")
  elif python3 "$bundle/examples/$_v2w2_rp2_fx"; then
    :
  else
    failed+=("$_v2w2_rp2_fx")
  fi
  echo
done

# PR #100 S5 Claude Code Router exploratory metadata fixture provenance.
echo "::: model-routing Claude Code Router fixture-provenance loop :::"
s5_ccr_fixtures_dir="$here/../examples/model-routing-claude-code-router-fixtures"
s5_ccr_required_fields=(
  "fixture_path"
  "runner_output_kind"
  "captured_at"
  "session_id"
  "exact_invocation"
)
s5_ccr_fail=0
s5_ccr_skip=0
if [[ ! -d "$s5_ccr_fixtures_dir" ]]; then
  echo "  SKIP S5 Claude Code Router fixtures (directory missing)"
  s5_ccr_skip=1
else
  shopt -s nullglob
  s5_ccr_fixture_files=("$s5_ccr_fixtures_dir"/*.yaml)
  shopt -u nullglob
  if [[ ${#s5_ccr_fixture_files[@]} -eq 0 ]]; then
    echo "  SKIP S5 Claude Code Router fixtures (no *.yaml fixtures present in directory)"
    s5_ccr_skip=1
  else
    for fx in "${s5_ccr_fixture_files[@]}"; do
      fx_base="$(basename "$fx")"
      missing=()
      for field in "${s5_ccr_required_fields[@]}"; do
        if ! grep -qE "^${field}:" "$fx"; then
          missing+=("$field")
        fi
      done
      if [[ ${#missing[@]} -eq 0 ]]; then
        echo "  PASS $fx_base (Claude Code Router provenance fields present)"
      else
        echo "  FAIL $fx_base missing=[${missing[*]}]"
        s5_ccr_fail=1
      fi
    done
  fi
fi
if [[ $s5_ccr_fail -ne 0 ]]; then
  failed+=("verify-all.sh(model-routing-claude-code-router-fixture-provenance)")
elif [[ $s5_ccr_skip -ne 0 ]]; then
  skipped+=("verify-all.sh(model-routing-claude-code-router-fixture-provenance)")
fi
echo

echo "::: model-routing-claude-code-router-fixture.py :::"
if python3 "$bundle/examples/model-routing-claude-code-router-fixture.py"; then
  :
else
  failed+=("model-routing-claude-code-router-fixture.py")
fi
echo

echo "::: model-routing-claude-code-router-live-probe.py :::"
if python3 "$bundle/examples/model-routing-claude-code-router-live-probe.py"; then
  :
else
  failed+=("model-routing-claude-code-router-live-probe.py")
fi
echo

# v1.10.0 Slice 2 AGY substrate behavior fixture. Stubs the AGY binary
# and drives the wrapper end-to-end for the runtime invariants the
# fixture-provenance loop cannot see: stdout-429 + refused fallback
# chain, broken-auth preflight halt, and flag-drift preflight halt.
echo "::: v1_10_0-agy-substrate-fixture.py :::"
if python3 "$bundle/examples/v1_10_0-agy-substrate-fixture.py"; then
  :
else
  failed+=("v1_10_0-agy-substrate-fixture.py")
fi
echo

# v1.10.1 R-27 per-family --version signature gate. Retargeted from
# PR #40's v1.9.7 branch after the v1.10.0 AGY migration landed.
echo "::: r27-version-signature-fixture.py :::"
if python3 "$bundle/examples/r27-version-signature-fixture.py"; then
  :
else
  failed+=("r27-version-signature-fixture.py")
fi
echo

# v1.12.1 Gemini CLI consumer/free cutoff advisory fixture. Stubs the
# worker CLIs so the post-cutoff warning matrix is deterministic and
# does not rely on real Google credentials or live auth/account probes.
echo "::: post-cutoff-legacy-gemini-warning-fixture.py :::"
if python3 "$bundle/examples/post-cutoff-legacy-gemini-warning-fixture.py"; then
  :
else
  failed+=("post-cutoff-legacy-gemini-warning-fixture.py")
fi
echo

# v1.8.0 (Issue #10) re-adjudication queue fixtures. Exercise
# scripts/verify-re-adjudication.sh against synthetic manifests
# covering valid + four failure cases.
echo "::: verify-re-adjudication.sh (fixtures) :::"
# Entry format: name|expected_exit
re_adj_fixtures=(
  "manifest-re-adj-valid-pending.yaml|0"
  "manifest-re-adj-missing-artifact.yaml|1"
  "manifest-re-adj-unknown-family.yaml|1"
  "manifest-re-adj-closed-without-reason.yaml|1"
  "manifest-re-adj-superseded-without-ref.yaml|1"
  # Soundness regression fixture (adopter review 2026-05-21):
  "manifest-re-adj-outside-repo.yaml|1"
)
re_adj_fail=0
re_adj_skip=0
re_adj_dir="$bundle/examples/re-adjudication-fixtures"
if [[ ! -d "$re_adj_dir" ]]; then
  echo "  SKIP re-adjudication fixtures (directory missing)"
  re_adj_skip=1
else
  for entry in "${re_adj_fixtures[@]}"; do
    IFS='|' read -r name want <<<"$entry"
    got=0
    bash "$here/verify-re-adjudication.sh" "$re_adj_dir/$name" >/dev/null 2>&1 || got=$?
    if [[ "$got" -eq "$want" ]]; then
      echo "  PASS $name (exit=$got)"
    elif [[ "$got" -eq 2 ]]; then
      echo "  SKIP $name (deps missing; exit=2)"
      re_adj_skip=1
    else
      echo "  FAIL $name expected=$want got=$got"
      re_adj_fail=1
    fi
  done
fi
if [[ $re_adj_fail -ne 0 ]]; then
  failed+=("verify-re-adjudication.sh(fixtures)")
elif [[ $re_adj_skip -ne 0 ]]; then
  skipped+=("verify-re-adjudication.sh(fixtures)")
fi
echo

echo "::: verify-d6-gate.sh --strict-p3 (fixtures) :::"
# Entry format: fixture|extra_flags|expected_exit
# --strict-p3 with no manifest now hard-fails (D.4 fix per codex
# ALIGN-BLOCKER-4). The strict_p3 + manifest combination delegates
# through to verify-lifecycle.sh; we exercise both halves below.
d6_strict_fixtures=(
  "examples/d6-strict-fixture-passing.md||0"
  "examples/d6-strict-fixture-passing.md|--strict-p3|1"
  "examples/d6-strict-fixture-passing.md|--strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml|0"
  "examples/d6-strict-fixture-missing-row.md||0"
  "examples/d6-strict-fixture-missing-row.md|--strict-p3|1"
  "examples/d6-strict-fixture-coverage-drift.md||0"
  "examples/d6-strict-fixture-coverage-drift.md|--strict-p3|1"
)
d6_fail=0
for entry in "${d6_strict_fixtures[@]}"; do
  IFS='|' read -r fixture flags want <<<"$entry"
  got=0
  if [[ -n "$flags" ]]; then
    LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" $flags "$bundle/$fixture" >/dev/null 2>&1 || got=$?
  else
    bash "$here/verify-d6-gate.sh" "$bundle/$fixture" >/dev/null 2>&1 || got=$?
  fi
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $(basename "$fixture") ${flags:-(plain)} exit=$got"
  else
    echo "  FAIL $(basename "$fixture") ${flags:-(plain)} expected=$want got=$got"
    d6_fail=1
  fi
done
if [[ $d6_fail -ne 0 ]]; then
  failed+=("verify-d6-gate.sh(strict-p3-fixtures)")
fi
echo

# v1.6.0 (issue #5) — production strict-P3 regression. Unlike the
# fixture loop above (which uses --skip-dispatch-verification under
# the LLM_DEV_TEST_FIXTURE=1 env-guard to exercise receipt-validation
# invariants in isolation), this check exercises the FULL strict-P3
# delegation against the bundle's own committed deliverable
# (`issue-5-lifecycle-receipts`): real wrapper-attested intent + result
# + artifacts under review-board/, so verify-family-dispatch.sh
# --require-complete runs end-to-end. This is the canonical example
# adopters reference when wiring strict-P3 into their own CI.
echo "::: verify-lifecycle.sh production strict-P3 (issue-5 deliverable) :::"
prod_got=0
bash "$here/verify-lifecycle.sh" \
  "$bundle/manifest/issue-5-lifecycle-receipts.yaml" \
  --mode strict-p3 \
  >/dev/null 2>&1 || prod_got=$?
if [[ "$prod_got" -eq 0 ]]; then
  echo "  PASS issue-5-lifecycle-receipts strict_p3_review_complete (no --skip-dispatch-verification)"
elif [[ "$prod_got" -eq 2 ]]; then
  echo "  SKIP issue-5-lifecycle-receipts (deps missing; exit=2)"
  skipped+=("verify-lifecycle.sh(production)")
else
  echo "  FAIL issue-5-lifecycle-receipts strict-P3 expected=0 got=$prod_got"
  failed+=("verify-lifecycle.sh(production)")
fi
echo

# v1.3 regression: check-handoff.sh runs per-deliverable at 0-setup on the
# adopter's manifest, not per-bundle. The bundle check validates the script
# against the two example manifests (both should pass cleanly).
for fixture in "$bundle/manifest/example-manifest.yaml" "$bundle/manifest/example-user-facing-manifest.yaml"; do
  echo "::: check-handoff.sh ($(basename "$fixture")) :::"
  if bash "$here/check-handoff.sh" --manifest "$fixture"; then
    :
  else
    status=$?
    if [[ $status -eq 2 ]]; then
      skipped+=("check-handoff.sh($(basename "$fixture"))")
    else
      failed+=("check-handoff.sh($(basename "$fixture"))")
    fi
  fi
  echo
done

# v1.3 regression: post-rebase-tracker-restamp.sh is adopter-invoked
# post-rebase, not per-bundle. Fixture exercises the script's
# runs-cleanly-on-unmatchable-input path — deadbeefdeadbeef SHAs filter
# as false-positive hex, rewrites=0 unresolved=0, exit 0. Closes
# CLAUDE-SF-7 (fixture-regression wiring deferred in build plan).
echo "::: post-rebase-tracker-restamp.sh (fixture) :::"
# Copy fixture to a tmp file so the script's in-place edit doesn't
# touch the bundled fixture (which is git-tracked).
fixture_copy="$(mktemp)"
cp "$bundle/examples/tracker-rebase-fixture.md" "$fixture_copy"
if bash "$here/post-rebase-tracker-restamp.sh" --tracker "$fixture_copy"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("post-rebase-tracker-restamp.sh(fixture)")
  else
    failed+=("post-rebase-tracker-restamp.sh(fixture)")
  fi
fi
rm -f "$fixture_copy"
echo

# R-26 (MIN-01) fixture: confirm that the `_invalidated/` quarantine
# gate in both verify-family-dispatch.sh and dispatch-family-review.sh
# uses a repo-relative component check, not an absolute substring
# match. A repo cloned into a parent dir whose path happens to contain
# "_invalidated/" must not systematically fail unaffected artifacts.
echo "::: r26-relative-path-fixture.py :::"
if python3 "$bundle/examples/r26-relative-path-fixture.py"; then
  :
else
  failed+=("r26-relative-path-fixture.py")
fi
echo

# R-24 (ADV-02) fixture: confirm that the F21 / F24 evidence-label
# body scans normalize Unicode (NFKC + invisible-codepoint strip) so
# zero-width-space-injected labels and fullwidth-hyphen variants do
# not bypass the verifier while still being read natively by a
# downstream LLM consolidator.
echo "::: r24-unicode-label-fixture.py :::"
if python3 "$bundle/examples/r24-unicode-label-fixture.py"; then
  :
else
  failed+=("r24-unicode-label-fixture.py")
fi
echo

# R-25 (ADV-04) fixture: confirm that the B8.5 self-review check
# distinguishes the four cases (cross-family / self-review-sans-caveat
# / self-review-with-caveat / orchestrator-consolidation) correctly.
# This is a tactical partial closure; R-31 (v1.4, issue #37)
# supersedes with full mechanical author-family != reviewer-family
# enforcement.
echo "::: r25-self-review-fixture.py :::"
if python3 "$bundle/examples/r25-self-review-fixture.py"; then
  :
else
  failed+=("r25-self-review-fixture.py")
fi
echo

# M8 (v1.4+) fixture: confirm that the dispatch wrapper + verifier
# honor the optional intent.artifact_root field + --artifact-root CLI
# flag while preserving legacy bundle/review-board behavior and all
# F19/F22/F23/F25/F26/F27 boundary + traversal + symlink invariants.
echo "::: m8-artifact-root-fixture.py :::"
if python3 "$bundle/examples/m8-artifact-root-fixture.py"; then
  :
else
  failed+=("m8-artifact-root-fixture.py")
fi
echo

# F30 (v1.6.1 / Issue #53) fixture: confirm the gpt-via-codex stem
# allowance at B7 in verify-family-dispatch.sh accepts an honest
# gpt-family review through the Codex CLI substrate while still
# rejecting any other stem-vs-provider mismatch (bogus execution_cli,
# missing intent.expected_cli, foreign substrate stems). Pure-logic
# port of the predicate; trips if a future edit loosens the gate.
echo "::: gpt-via-codex-fixture.py :::"
if python3 "$bundle/examples/gpt-via-codex-fixture.py"; then
  :
else
  failed+=("gpt-via-codex-fixture.py")
fi
echo

# GPT dispatch uses Codex as a substrate, but must disable its asynchronous
# code-mode host before the normal exec flags. The synthetic test-mode
# fixture records the actual argv and the receipt's redacted argv; no model
# is contacted.
echo "::: gpt-codex-code-mode-host-fixture.py :::"
if python3 "$bundle/examples/gpt-codex-code-mode-host-fixture.py"; then
  :
else
  failed+=("gpt-codex-code-mode-host-fixture.py")
fi
echo

# F31 (v1.6.1 / Issue #53) fixture: confirm dispatch-family-review.sh's
# find_adopter_root walk-up agrees with verify-family-dispatch.sh's
# detect_repo_root across self-test layout, adopter layout, gitlink
# submodules, marker-fallback, and final-fallback shapes. Two
# fixtures: the .py file ports both helpers into Python over a fake
# in-memory filesystem; the .sh file extracts the REAL find_adopter_root
# function from the wrapper and exercises it on a real tempdir tree
# (catches drift the pure port would miss).
echo "::: adopter-root-anchoring-fixture.py :::"
if python3 "$bundle/examples/adopter-root-anchoring-fixture.py"; then
  :
else
  failed+=("adopter-root-anchoring-fixture.py")
fi
echo
echo "::: adopter-root-anchoring-bash-fixture.sh :::"
if bash "$bundle/examples/adopter-root-anchoring-bash-fixture.sh"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("adopter-root-anchoring-bash-fixture.sh")
  else
    failed+=("adopter-root-anchoring-bash-fixture.sh")
  fi
fi
echo

# F32 (v1.6.2 / Issue #53 follow-up): exercises the two embedded Python
# heredocs in scripts/dispatch-family-review.sh that canonicalize
# --artifact-path (F19) and --result-file (F23). The find_adopter_root
# bash helper was fixed in v1.6.1, but each Python block re-derived
# repo_root locally with the old `bundle.parent.name == "frameworks"`
# condition and so still anchored under the framework submodule for
# adopters using the `.llm-dev/framework/` layout. v1.6.2 passes the
# bash-computed repo_root in and uses it directly. This fixture extracts
# the REAL heredoc bodies from the wrapper and runs them against
# synthetic adopter trees so regressions are caught at conformance time.
echo "::: embedded-python-adopter-root-fixture.sh :::"
if bash "$bundle/examples/embedded-python-adopter-root-fixture.sh"; then
  :
else
  failed+=("embedded-python-adopter-root-fixture.sh")
fi
echo

# M5 (v1.4+) fixture: confirm that the dispatch wrapper's 429
# detection + bounded fallback-chain retry logic honors the contract:
# primary success = no-op, non-429 errors not retried, empty chain
# escalates, bound at 2 fallback attempts, chain exhaustion records
# reason, 429-regex doesn't false-match digit-adjacent substrings.
echo "::: m5-fallback-chain-fixture.py :::"
if python3 "$bundle/examples/m5-fallback-chain-fixture.py"; then
  :
else
  failed+=("m5-fallback-chain-fixture.py")
fi
echo

# Gemini-wrapper maintenance fixture: pins the Phase-3 wrapper lessons
# around exit-0/non-substantive 429s, advisory-only supersession, artifact
# divergence provenance, exact role/lens matching, and evidence-label
# prompt hygiene.
echo "::: gemini-wrapper-maintenance-fixture.py :::"
if python3 "$bundle/examples/gemini-wrapper-maintenance-fixture.py"; then
  :
else
  failed+=("gemini-wrapper-maintenance-fixture.py")
fi
echo

# S8 (v1.4+) fixture: confirm that the Phase-A anchor-to-file parity
# extractor in verify-p3.sh correctly extracts anchor-identifier sets
# from spec §11 + §18 table rows, filters noise (separator rows, table
# headers, prose outside tables), and reports the in-11-not-18 /
# in-18-not-11 diff under opt-in `anchor_parity_strict: true`.
echo "::: s8-anchor-parity-fixture.py :::"
if python3 "$bundle/examples/s8-anchor-parity-fixture.py"; then
  :
else
  failed+=("s8-anchor-parity-fixture.py")
fi
echo

# Phase 6.1 (v1.4+) fixture: confirm verify-watch-item.sh's section-
# presence + per-lens CLEAN/BREACHED row detection correctly handles
# the heading anchor (with/without (v1.4+) annotation), rejects near-
# misses (Watch item / reattestation typos), and respects the
# B.1/B.3/D.2/D.3/D.4/D.5 phase allowlist for candidate enumeration.
# Closes retro §9 guard-rail #10 + §5 M3 mechanically.
echo "::: verify-watch-item-fixture.py :::"
if python3 "$bundle/examples/verify-watch-item-fixture.py"; then
  :
else
  failed+=("verify-watch-item-fixture.py")
fi
echo

# Phase 6.2 (v1.4+) fixture: confirm verify-self-review-caveat.sh's
# YAML frontmatter parser + (family, phase) glob substitution correctly
# distinguishes the four artifact outcomes (PASS / SKIP / missing-key /
# explicit-false), survives malformed frontmatter (no-close /
# scalar / bad-yaml) without crashing, and produces correct glob
# patterns from the manifest's family_verdict template.
# Closes retro §9 guard-rail #14 + v1.3-retro ranked item 3
# mechanically.
echo "::: verify-self-review-caveat-fixture.py :::"
if python3 "$bundle/examples/verify-self-review-caveat-fixture.py"; then
  :
else
  failed+=("verify-self-review-caveat-fixture.py")
fi
echo

# v1.5.0 fixture: confirm scripts/install-adopter.sh + scripts/llm-dev
# wrapper installs cleanly into a throwaway adopter repo, is idempotent,
# scaffolds + verifies a deliverable, refreshes the AGENTS.md managed
# block without clobbering user-custom suffixes, re-pins on
# `update --to <ref>`, and writes only repo-relative paths. Closes the
# v1.5.0 industrialized-adopter-onboarding fixture coverage row.
echo "::: install-adopter-fixture.sh :::"
if bash "$bundle/examples/install-adopter-fixture.sh"; then
  :
else
  status=$?
  if [[ $status -eq 2 ]]; then
    skipped+=("install-adopter-fixture.sh")
  else
    failed+=("install-adopter-fixture.sh")
  fi
fi
echo

# Phase 6.3 (v1.4+) fixture: confirm verify-advisory-stress-test.sh's
# Part A (consolidator section + frozen 4-column header + non-
# cardinality checkbox grep) tolerates pipe-cell whitespace + checked
# `[x]/[X]` brackets while rejecting renamed columns + extra columns
# + heading typos; and Part B (sidecar (family, role) collision with
# model_assignments) correctly identifies the cardinality-laundering
# attack surface across multi-phase + multi-sidecar scenarios.
# Closes retro §9 guard-rail #16 + §5 M1 + §6 S5 mechanically.
echo "::: verify-advisory-stress-test-fixture.py :::"
if python3 "$bundle/examples/verify-advisory-stress-test-fixture.py"; then
  :
else
  failed+=("verify-advisory-stress-test-fixture.py")
fi
echo

# v1.7.0 F35 (Issue #17 + #18): shared strict-P3 verdict-shape predicate
# at scripts/_lib/verdict_shape.py. Pure-logic fixture exercising the
# canonical truth table (happy + 7 edge cases + status/role/case-
# insensitivity / vocabulary spot-checks).
echo "::: verdict-shape-predicate-fixture.py :::"
if python3 "$bundle/examples/verdict-shape-predicate-fixture.py"; then
  :
else
  failed+=("verdict-shape-predicate-fixture.py")
fi
echo

# v1.11.0 (issue #64 item 2): operator-facing F35 shape lint
# (scripts/verify-dispatch-shape.sh, exposed as `llm-dev lint-artifact`).
echo "::: verify-dispatch-shape-fixture.py :::"
if python3 "$bundle/examples/verify-dispatch-shape-fixture.py"; then
  :
else
  failed+=("verify-dispatch-shape-fixture.py")
fi
echo

# v1.12.0 (C1): unit pins for the shared _lib primitives consumed by
# verify-p3 / verify-lifecycle / verify-lifecycle-claim / verify-live-docs.
echo "::: lib-primitives-fixture.py :::"
if python3 "$bundle/examples/lib-primitives-fixture.py"; then
  :
else
  failed+=("lib-primitives-fixture.py")
fi
echo

# engineering-health EH-12: ordered, sequential, table-driven python-fixture
# runner. Converts the previously hand-unrolled standalone
# `python3 examples/<fixture>.py` registrations for the contiguous EH-1/EH-2/
# EH-5/EH-6/EH-7 block into a single ordered array in the lifecycle_fixtures=()
# style, so a compatible always-pass python fixture registers in ONE
# declarative line. Entries run STRICTLY sequentially in array order (no
# background jobs / concurrency / batching / output reordering); each keeps its
# original operator-visible heading `::: <fixture> (<label>) :::` and prints its
# own output verbatim. Exit handling is preserved and made explicit: 0 = pass,
# 2 = honest skip, any other = recorded failure, with per-fixture names rolled
# into the shared failed()/skipped() ledgers exactly as before. (The 2 = skip
# branch is dormant for the migrated EH-1/2/5/6/7 fixtures, which never emit 2;
# it correctly honest-skips the newly registered EH-9 fixture when python3/pyyaml
# is unavailable.) Registration order is byte-identical to the pre-EH-12
# top-to-bottom order. Only homogeneous standalone `python3 examples/<fixture>`
# invocations are migrated; specialized python blocks (custom args/env,
# expected-failure, live-probe, absent-file skip, or custom postconditions) are
# intentionally left in place. EH-9 (issue #138) registers below via this
# one-line mechanism.
python_fixtures=(
  # EH-1: positive strict-P3 eligibility-derivation pins for route_trust.py.
  "route-trust-derivation-fixture.py|EH-1"
  # EH-2: direct pins for route_attestation.py (attested third-party promotion).
  "route-attestation-profile-fixture.py|EH-2"
  # EH-5: strip_comments.py fail-toward-firing invariant + grep -E parity.
  "strip-comments-invariant-fixture.py|EH-5"
  # EH-6: fallback reason-code enum drift (dispatch vs verify-family-dispatch).
  "fallback-enum-drift-fixture.py|EH-6"
  # EH-7: shared-helper contracts (_lib/common.sh 0-1-2; _lib/frontmatter.py).
  "lib-common-helpers-fixture.py|EH-7"
  # EH-9 (#138): plain first-party producer round-trip (registered via EH-12).
  "eh9-first-party-round-trip-fixture.py|EH-9"
  # I123 (#123): advisory dispatch-telemetry roll-up (read-only; never evidence).
  "i123-dispatch-telemetry-fixture.py|I123"
  # I124 (#124): per-seat provider/route state timeline (read-only; never evidence).
  "i124-fb-provider-fallback-state-fixture.py|I124"
  # I129 (#129): opt-in capture hygiene (truncation/gzip) round-trip + verifier rejections.
  "i129-capture-fixture.py|I129"
  # I87 (#87): substrate-aware prompt-mode renderer + dispatch binding (derive/render/record).
  "i87-lean-fixture.py|I87"
)
for entry in "${python_fixtures[@]}"; do
  IFS='|' read -r py_fixture py_label <<<"$entry"
  echo "::: $py_fixture ($py_label) :::"
  py_rc=0
  python3 "$bundle/examples/$py_fixture" || py_rc=$?
  if [[ "$py_rc" -eq 0 ]]; then
    :
  elif [[ "$py_rc" -eq 2 ]]; then
    skipped+=("$py_fixture")
  else
    failed+=("$py_fixture")
  fi
  echo
done

# EH-12 focused regression for the ordered python-fixture runner above: proves
# it is ordered, sequential, and maps exit codes 0=pass / 2=skip / other=fail.
# It is
# non-vacuous — it asserts the real array's order/labels and the exit-2 skip
# branch, and executes the loop body extracted verbatim from this file over
# synthetic fixtures with known exit codes.
echo "::: eh12-runner-order-fixture.sh :::"
if bash "$bundle/examples/eh12-runner-order-fixture.sh"; then
  :
else
  failed+=("eh12-runner-order-fixture.sh")
fi
echo

# engineering-health EH-15-A: Template-14 Regression Coverage field +
# certification-bound verifier. This registry is the source of truth consumed
# by scripts/verify-fix-summary-regressions.sh. Entries with kind `shell` are
# runnable regression fixtures that code rows may cite; markdown entries are
# verifier inputs only and cannot satisfy code-row Regression claims.
echo "::: EH-15-A registered regression fixtures :::"
eh15a_regression_fail=0
eh15a_regression_fixtures=(
  "examples/fix-summary-regression-fixtures/eh15a-registered-regression-fixture.sh|shell|0||registered runnable fixture suite"
  "examples/fix-summary-regression-fixtures/issue-187-handoff-checker-regression.sh|shell|0||Issue 187 handoff checker regression suite"
  "examples/fix-summary-regression-fixtures/issue-187-active-field-count-regression.sh|shell|0||Issue 187 active stale field-count wording sweep"
  "examples/fix-summary-regression-fixtures/issue-187-route-redaction-regression.sh|shell|0||Issue 187 lifecycle route-redaction regression suite"
  "examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh|shell|0||Issue 201 falsifier capability and authority-boundary regression suite"
  "scripts/verify-eh15b-must-fire-corpus.sh|shell|0||EH-15-B must-fire corpus verifier"
  "examples/fix-summary-regression-fixtures/pass-D.4-fix-summary.md|fix-summary|0||passing D.4 fixture"
  "examples/fix-summary-regression-fixtures/absent-unrun-D.4-fix-summary.md|fix-summary|1||absent/unrun fixture negative"
  "examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.4-fix-summary.md|fix-summary|1||present-but-unregistered spoof negative"
  "examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.4-fix-summary.md|fix-summary|1||registered-markdown spoof negative"
  "examples/fix-summary-regression-fixtures/non-code-code-touch-D.4-fix-summary.md|fix-summary|1||non-code contradiction negative"
  "examples/fix-summary-regression-fixtures/pass-D.6-final-approval.md|d6|0|examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml|D.6 row positive"
  "examples/fix-summary-regression-fixtures/absent-unrun-D.6-final-approval.md|d6|1|examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-absent-unrun.yaml|D.6 absent/unrun negative"
  "examples/fix-summary-regression-fixtures/present-mentioned-spoof-D.6-final-approval.md|d6|1|examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-present-spoof.yaml|D.6 present-but-unregistered spoof negative"
  "examples/fix-summary-regression-fixtures/registered-markdown-spoof-D.6-final-approval.md|d6|1|examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-registered-markdown.yaml|D.6 registered-markdown spoof negative"
  "examples/fix-summary-regression-fixtures/missing-regression-row-D.6-final-approval.md|d6|1|examples/lifecycle-receipt-fixtures/manifest-eh15a-regression-pass.yaml|D.6 missing-row negative"
)
for entry in "${eh15a_regression_fixtures[@]}"; do
  IFS='|' read -r fixture kind want manifest_rel label <<<"$entry"
  got=0
  case "$kind" in
    shell)
      bash "$bundle/$fixture" >/dev/null 2>&1 || got=$?
      ;;
    fix-summary)
      bash "$here/verify-fix-summary-regressions.sh" "$bundle/$fixture" >/dev/null 2>&1 || got=$?
      ;;
    d6)
      LLM_DEV_TEST_FIXTURE=1 bash "$here/verify-d6-gate.sh" \
        --strict-p3 \
        --skip-dispatch-verification \
        --manifest "$bundle/$manifest_rel" \
        "$bundle/$fixture" \
        >/dev/null 2>&1 || got=$?
      ;;
    *)
      echo "  FAIL $fixture has unknown EH-15-A fixture kind: $kind"
      eh15a_regression_fail=1
      continue
      ;;
  esac
  if [[ "$got" -eq "$want" ]]; then
    echo "  PASS $(basename "$fixture") ($label) exit=$got"
  else
    echo "  FAIL $(basename "$fixture") ($label) expected=$want got=$got"
    eh15a_regression_fail=1
  fi
done
if [[ "$eh15a_regression_fail" -ne 0 ]]; then
  failed+=("EH-15-A-registered-regression-fixtures")
fi
echo

# v1.12.0 D.4: success-path smoke for the supplemental-review append
# tool (the v1.11.0 feature shipped with no success-path coverage).
echo "::: append-supplemental-smoke-fixture.sh :::"
if bash "$bundle/examples/append-supplemental-smoke-fixture.sh"; then
  :
else
  rcv=$?
  if [[ "$rcv" -eq 2 ]]; then
    skipped+=("append-supplemental-smoke-fixture.sh")
  else
    failed+=("append-supplemental-smoke-fixture.sh")
  fi
fi
echo

# v1.12.0 P1 import-shadow remediation (external review): every _lib
# consumer must fail closed when its _lib path lacks the module rather
# than importing an ambient shim.
echo "::: lib-import-guard-fixture.sh :::"
if bash "$bundle/examples/lib-import-guard-fixture.sh"; then
  :
else
  rcv=$?
  if [[ "$rcv" -eq 2 ]]; then
    skipped+=("lib-import-guard-fixture.sh")
  else
    failed+=("lib-import-guard-fixture.sh")
  fi
fi
echo

# v1.11.0 (issue #64 items 1/3/4/6): gate-ergonomics + review-seat
# fixtures. Each is temp-dir sandboxed and soft-skips (exit 2) when
# python3/pyyaml is unavailable.
for v111_fixture in \
  clean-tree-scoped-fixture.sh \
  gate-env-fixture.sh \
  grep-forbidden-symbols-fixture.sh \
  review-seats-fixture.sh; do
  echo "::: $v111_fixture :::"
  if bash "$bundle/examples/$v111_fixture"; then
    :
  else
    rcv=$?
    if [[ "$rcv" -eq 2 ]]; then
      skipped+=("$v111_fixture")
    else
      failed+=("$v111_fixture")
    fi
  fi
  echo
done

# v1.11.1 verifier-correctness fixtures: adversarial-substitute
# provider equivalence (verify-p3), strict-mode false-pass closure
# (verify-gate-commands), hollow hard-required phases
# (verify-lifecycle), and pre-A artifact schema gating. Each is
# temp-dir sandboxed and prints its own SKIP when a dependency is
# missing.
for v1111_fixture in \
  p3-substitute-equivalence-fixture.sh \
  gate-commands-strict-fixture.sh \
  lifecycle-hollow-phase-fixture.sh \
  pre-a-schema-gating-fixture.sh \
  tag-parity-fixture.sh \
  live-docs-version-fixture.sh; do
  echo "::: $v1111_fixture :::"
  if bash "$bundle/examples/$v1111_fixture"; then
    :
  else
    rcv=$?
    if [[ "$rcv" -eq 2 ]]; then
      skipped+=("$v1111_fixture")
    else
      failed+=("$v1111_fixture")
    fi
  fi
  echo
done

# v1.7.0 F36 (Issue #17 + #18): wrapper-integration fixture covering
# the four hardening recovery paths: Gemini stderr-429 shape-gated
# recovery (verdict-shaped stdout + 429 stderr → caveat, completed);
# Gemini stderr-429 empty stdout (still fails); Codex/GPT raw-
# transcript promotion happy (summary-stub artifact + verdict-shaped
# raw → promotion + provenance); Codex/GPT promotion fail-closed
# (summary stub + non-verdict raw → fail, no write). Runs synthetic
# CLI binaries via --test-mode + --cli-binary against a tmp adopter
# layout.
echo "::: f36-wrapper-integration-fixture.py :::"
if python3 "$bundle/examples/f36-wrapper-integration-fixture.py"; then
  :
else
  failed+=("f36-wrapper-integration-fixture.py")
fi
echo

# v1.7.1 Workstream A (Issue #11): adopter-root realpath containment.
# Exercises scripts/_lib/adopter_root.py against tempdir adopter
# layouts — adopter-mode rejection of paths under .llm-dev/framework,
# absolute-path-outside, symlink escape after realpath, self-test
# mode containment, and the 6-line operator diagnostic shape.
echo "::: v1_7_1-adopter-root-containment-fixture.py :::"
if python3 "$bundle/examples/v1_7_1-adopter-root-containment-fixture.py"; then
  :
else
  failed+=("v1_7_1-adopter-root-containment-fixture.py")
fi
echo

# v1.7.1 Workstream B (Issue #11): Gemini cwd anchored at adopter root.
# Source-pin fixture asserting the gemini dispatch branch wraps the
# CLI invocation in `(cd "$repo_root" && ...)` and the other family
# branches (codex/claude/gpt) do NOT. Also pins the Workstream A
# containment helper definition + call sites.
echo "::: v1_7_1-gemini-workspace-fixture.py :::"
if python3 "$bundle/examples/v1_7_1-gemini-workspace-fixture.py"; then
  :
else
  failed+=("v1_7_1-gemini-workspace-fixture.py")
fi
echo

# v1.7.1 Workstream D (Issue #11): strict-P3 required-phase clarity.
# Runs verify-lifecycle.sh against synthesized manifests asserting
# per-phase named diagnostics for v1.7.1 manifests (B.1 / D.2 / D.5)
# and backward compat of the v1.7.0 collapsed message.
echo "::: v1_7_1-required-phase-clarity-fixture.py :::"
if python3 "$bundle/examples/v1_7_1-required-phase-clarity-fixture.py"; then
  :
else
  failed+=("v1_7_1-required-phase-clarity-fixture.py")
fi
echo

# v1.7.1 Workstream C (Issue #11): receipt-safe artifact hygiene policy.
# Exercises verify-hygiene-exemptions.sh — exact path+sha+receipt+gate
# exemptions pass, hash mismatch / glob / directory / rule wildcard /
# missing receipt / receipt sha disagreement all fail.
echo "::: v1_7_1-hygiene-exemption-fixture.py :::"
if python3 "$bundle/examples/v1_7_1-hygiene-exemption-fixture.py"; then
  :
else
  failed+=("v1_7_1-hygiene-exemption-fixture.py")
fi
echo

# v1.7.1 Workstream E (Issue #10 overlap): staging + path verifier.
# Synthesizes a real adopter git repo and exercises verify-staging.sh:
# happy path / missing-expected / forbidden-staged / submodule-untracked
# / --max-untracked threshold / -h usage.
echo "::: v1_7_1-verify-staging-fixture.sh :::"
if bash "$bundle/examples/v1_7_1-verify-staging-fixture.sh"; then
  :
else
  failed+=("v1_7_1-verify-staging-fixture.sh")
fi
echo

# v1.7.0 (Issue #17 handoff §E): --explain-recovery classifier fixture.
# Runs verify-lifecycle.sh --explain-recovery against four exercised
# failure classes (parallelism-attestation-missing, receipt-present-
# artifact-frontmatter-invalid, dispatch-attestation-failed, plus
# hash-mismatch) and asserts the classifier emits the expected
# recovery_class strings + next_action hints. Also asserts the
# diagnostic-only invariant: --explain-recovery does NOT mutate the
# inventory file.
echo "::: explain-recovery-fixture.py :::"
if python3 "$bundle/examples/explain-recovery-fixture.py"; then
  :
else
  failed+=("explain-recovery-fixture.py")
fi
echo

# v1.9.0 draft (#10 + #11): adopter-retro backlog hardening fixture.
# Exercises cross-repo dependency probes, merge-authority grammar,
# historical receipt-gap disposition, grep-gate self-match linting, and
# generated strict-P3 command blocks.
echo "::: v1_9_backlog_hardening_fixture.py :::"
if python3 "$bundle/examples/v1_9_backlog_hardening_fixture.py"; then
  :
else
  failed+=("v1_9_backlog_hardening_fixture.py")
fi
echo

# Runtime overlay fixture: Output B generation must stay non-evidence,
# emit valid runtime package metadata/manifests, preserve wrapper
# delegation, and write well-formed gate-run artifacts outside receipts.
echo "::: runtime-overlay-fixture.py :::"
if python3 "$bundle/examples/runtime-overlay-fixture.py"; then
  :
else
  failed+=("runtime-overlay-fixture.py")
fi
echo

echo "::: verify-post-d6-scope-fixture.sh :::"
if bash "$bundle/examples/verify-post-d6-scope-fixture.sh"; then
  :
else
  failed+=("verify-post-d6-scope-fixture.sh")
fi
echo

echo "::: verify-handoff-base-fixture.sh :::"
if bash "$bundle/examples/verify-handoff-base-fixture.sh"; then
  :
else
  failed+=("verify-handoff-base-fixture.sh")
fi
echo

# v1.10.3 (PR #160 adopter retro remediation): compact fixture for
# Gemini H1 parity, verdict-line diagnostics, bounded preamble
# recovery, gated D.6, authoring scanners, and handoff regex explain.
echo "::: v1_10_3-pr160-hardening-fixture.py :::"
if python3 "$bundle/examples/v1_10_3-pr160-hardening-fixture.py"; then
  :
else
  failed+=("v1_10_3-pr160-hardening-fixture.py")
fi
echo

# v1.13.0 R-30: mechanical consumers for declarative-only manifest
# fields (#65). One fixture per landed sub-item.
echo "::: r30-allowed-path-patterns-fixture.py (R30-A) :::"
if python3 "$bundle/examples/r30-allowed-path-patterns-fixture.py"; then
  :
else
  failed+=("r30-allowed-path-patterns-fixture.py")
fi
echo

echo "::: r30-sibling-reciprocity-fixture.py (R30-D) :::"
if python3 "$bundle/examples/r30-sibling-reciprocity-fixture.py"; then
  :
else
  failed+=("r30-sibling-reciprocity-fixture.py")
fi
echo

echo "::: r30-consolidation-mode-fixture.py (R30-C) :::"
if python3 "$bundle/examples/r30-consolidation-mode-fixture.py"; then
  :
else
  failed+=("r30-consolidation-mode-fixture.py")
fi
echo

echo "::: r30-writes-noninteractive-fixture.py (R30-B) :::"
if python3 "$bundle/examples/r30-writes-noninteractive-fixture.py"; then
  :
else
  failed+=("r30-writes-noninteractive-fixture.py")
fi
echo

# v1.13.0 R-13: blind-review structural isolation (#67).
echo "::: r13-blind-review-fixture.py (R-13) :::"
if python3 "$bundle/examples/r13-blind-review-fixture.py"; then
  :
else
  failed+=("r13-blind-review-fixture.py")
fi
echo

# EH-14: adversarial-slot asymmetry and zero-residual prompt input coverage.
echo "::: eh14-adversarial-slot-asymmetry-fixture.py (EH-14) :::"
if python3 "$bundle/examples/eh14-adversarial-slot-asymmetry-fixture.py"; then
  :
else
  failed+=("eh14-adversarial-slot-asymmetry-fixture.py")
fi
echo

# V2-I121 (#121): permission-allowlist template + `llm-dev init-permissions`.
echo "::: init-permissions-fixture.sh (V2-I121) :::"
if bash "$bundle/examples/init-permissions-fixture.sh"; then
  :
else
  failed+=("init-permissions-fixture.sh")
fi
echo

echo "::: init-permissions-match-fixture.py (V2-I121) :::"
if python3 "$bundle/examples/init-permissions-match-fixture.py"; then
  :
else
  failed+=("init-permissions-match-fixture.py")
fi
echo

# V2-I122 (#122): dispatch-family-review.sh --timeout process-group watchdog.
echo "::: dispatch-timeout-fixture.sh (V2-I122) :::"
if bash "$bundle/examples/dispatch-timeout-fixture.sh"; then
  :
else
  failed+=("dispatch-timeout-fixture.sh")
fi
echo

# V2-I94 (#94, Move 6): route_resolution_sha256 intent->result->receipt carryover,
# shape validation, verifier consistency, and read-only W0-L4 resolution warning.
# Drives the real dispatch + verify entrypoints and a real run-state store; the
# last assertion is a non-vacuous mutation test of a production writer.
echo "::: i94-route-fixture.sh (V2-I94) :::"
if bash "$bundle/examples/i94-route-fixture.sh"; then
  :
else
  failed+=("i94-route-fixture.sh")
fi
echo

# V2-I95 (#236): Artifact Library verifier mutation battery (fail-closed proof).
# The positive check runs from the checks=() array above; this asserts the
# verifier actually fires on missing / mutated / malformed / duplicate templates.
echo "::: verify-artifact-library.sh --selftest (V2-I95) :::"
if bash "$here/verify-artifact-library.sh" --selftest; then
  :
else
  failed+=("verify-artifact-library.sh --selftest")
fi
echo

# V2-I228 (#228): bounded circuit breaker. Drives verify-circuit-breaker.sh
# over a must-fire/must-pass corpus proving an UNBOUNDED new-blocker treadmill
# is detected and halts (exit 3) instead of silently "converging"; new blocker
# IDs cannot reset the review-cycle/attempt budgets; and exactly one narrow,
# attributable, non-renewing human override extends the budget once.
#
# B.1 board corrections also covered here: rotating phase (B.1→B.2→D.2→D.5→
# E.1) or role/family no longer resets the budget (treadmill bound); the
# override is single-tuple, capped and self-retiring; and the bound is
# PRE-SPEND — the corpus drives the real dispatch wrapper provider-free and
# asserts that an exhausted manifest blocks the dispatch with the provider
# binary never executed, with a within-budget control proving that assertion
# is meaningful.
#
# D.2 board corrections (case 15): a governing breaker manifest is MANDATORY
# on a review dispatch — the corpus asserts that a review dispatch naming none
# is refused (exit 64, CB-GATE=no-governing-manifest) with NO provider call,
# NO local execution of the binary and no receipt written; that the
# byte-identical invocation WITH a manifest dispatches; and that the single
# NON-REVIEW-DISPATCH carve-out cannot emit a strict-P3 receipt. It also
# asserts the gate now precedes the LOCAL --version/--help capability probe,
# via a second marker the fake CLI touches on those flags.
echo "::: circuit-breaker-bound-fixture.sh (V2-I228) :::"
if bash "$bundle/examples/circuit-breaker-bound-fixture.sh"; then
  :
else
  failed+=("circuit-breaker-bound-fixture.sh")
fi
echo

# V2-I246 (#246): concurrency-by-construction. Drives verify-dispatch-wave.sh
# over a wave-ledger corpus (a claimed concurrent wave that actually overlapped
# passes; a label-only claim fires; batch-id collision / seat-mismatch /
# parent-window / receipt reconciliation gaps fire) AND drives the real
# dispatch-family-review.sh (provider-free) to prove separate sequential
# invocations no longer share an auto dispatch_batch_id.
#
# B.1 board corrections also covered here: a `concurrent` claim is refused
# unless it is receipt-bound; identical / zero-duration ("clock did not
# advance") windows are refused as proof of overlap; the parent window is
# cross-checked against receipt-derived timestamps; and the fixture-only wave
# nonce seam is refused outside --test-mode, so it can no longer silently
# reproduce the collision #246 removes.
echo "::: dispatch-wave-fixture.sh (V2-I246) :::"
if bash "$bundle/examples/dispatch-wave-fixture.sh"; then
  :
else
  failed+=("dispatch-wave-fixture.sh")
fi
echo

# V2-I246 (#246): the PARENT-OWNED wave — the part PR #259 explicitly did not ship. Its own header
# records "Steps i-iv are UNIMPLEMENTED. Only step v exists today."
#
# This corpus RUNS REAL CHILD PROCESSES IN REAL GIT WORKTREES, which is a requirement rather than
# a preference: a handcrafted ledger asserting launch-all-before-await is exactly the
# self-declaration #246 exists to remove. Its central pair is a real 3-child parent-launched wave
# that PASSES, alongside a parent that awaits child 0 before launching the rest and therefore
# DEADLOCKS on the release barrier — the shape B.1's codex peer seat proved a timestamp comparison
# cannot detect, since a parent may poll A while in flight, launch B before A ends, and satisfy
# every timestamp conjunct.
#
# Also asserted: all-or-nothing preflight refusal landing before every provider AND local-probe
# marker; post-seal intent mutation / substitution / deletion / symlink replacement / prompt swap;
# a substrate mutex that serializes only the constrained children while an unrelated provider
# starts without waiting; partial and parent-interrupted staying distinct from concurrent; the
# erasure attack (drop the failed child from BOTH lists, relabel concurrent) refused; single-child
# and empty waves refused with correct diagnostics rather than as clock artifacts; absent
# exit_status / await_started_at / barrier record each refused instead of read as agreement;
# retry_of self-reference and dangling references refused; legacy ledgers still readable and
# explicitly scoped as NOT proving launch-all-before-await; and every fixture seam refused outside
# --test-mode so none becomes a silent production escape hatch.
echo "::: parent-owned-dispatch-wave-fixture.sh (V2-I246 parent-owned) :::"
# 0/1/2 exit contract (glm-D2-P3-8): the fixture SKIPS with a message when python3, PyYAML or git
# is absent, and its sibling checks distinguish skip from failure. Treating a skip as a pass would
# report coverage that did not run.
pow_got=0
bash "$bundle/examples/parent-owned-dispatch-wave-fixture.sh" || pow_got=$?
if [[ $pow_got -eq 0 ]]; then
  :
elif [[ $pow_got -eq 2 ]]; then
  skipped+=("parent-owned-dispatch-wave-fixture.sh")
else
  failed+=("parent-owned-dispatch-wave-fixture.sh")
fi
echo

echo "-----------------------------------------------------------------"
if [[ ${#failed[@]} -gt 0 ]]; then
  echo "verify-all: FAILED: ${failed[*]}"
  exit 1
elif [[ ${#skipped[@]} -gt 0 ]]; then
  echo "verify-all: PASSED (skipped: ${skipped[*]})"
  exit 0
else
  echo "verify-all: PASSED"
  exit 0
fi
