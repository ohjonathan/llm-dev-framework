#!/usr/bin/env bash
# v2 Wave 1 C2 (#86) — Falsifier-B harness (strict_p3_core byte-identity).
#
# CENTRAL GUARDRAIL (proposal §13 Falsifier B / §2.1 SC-3):
#   The additive coverage_complete conjunct may ONLY ADD strictness; it
#   may NEVER change what strict_p3_core ACCEPTS or REJECTS. This harness
#   proves it MECHANICALLY by running the SAME corpus through TWO gate
#   binaries and asserting the strict_p3_core verdict SET is BYTE-IDENTICAL:
#     v1 = the PRE-C2 verify-d6-gate.sh  (committed at HEAD, retrieved via
#          `git show HEAD:scripts/verify-d6-gate.sh`)
#     v2 = the POST-C2 verify-d6-gate.sh (the working-tree script under test)
#
# SCOPE — assert on strict_p3_core ALONE (per the C2 scope-lock):
#   The corpus here carries NO frontmatter `coverage_manifest_path`, and we
#   pass NO `--coverage-manifest`, so the v2 coverage conjunct is INERT in
#   every case. What remains observable is exactly the strict_p3_core
#   accept/reject verdict (table well-formedness, the canonical strict-P3
#   row, and the strict_p3_core lifecycle delegation). If the two binaries
#   ever disagree on this corpus, Falsifier B has FIRED — exit nonzero.
#
#   We deliberately do NOT assert overall-D.6 identity: when a coverage
#   manifest IS supplied (or resolved from frontmatter), v2's OVERALL D.6
#   verdict is EXPECTED to diverge on a drift fixture — that divergence is
#   ADDED strictness on the coverage face, never a strict_p3_core meaning
#   change. The final block proves that the drift artifact's strict_p3_core
#   verdict (observed in plain mode, coverage inert) is STILL identical
#   v1-vs-v2, while its strict-P3+coverage overall verdict legitimately
#   differs — i.e. the divergence lives ONLY on the coverage face.
#
# Exit convention (matches verify-all.sh):
#   0 — strict_p3_core verdict SET is byte-identical (guardrail holds)
#   1 — a strict_p3_core verdict flipped (Falsifier B FIRED)
#   2 — a required dependency / fixture is missing (SKIP)

set -uo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
v2_gate="$bundle/scripts/verify-d6-gate.sh"
deliverable="examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml"

if ! command -v git >/dev/null 2>&1; then
  echo "SKIP v2-c2-falsifier-b: git not available" >&2; exit 2
fi
if [[ ! -r "$v2_gate" ]]; then
  echo "SKIP v2-c2-falsifier-b: missing $v2_gate" >&2; exit 2
fi

# Materialize the PRE-C2 (v1) gate. The v1 baseline is the most recent
# COMMITTED verify-d6-gate.sh that does NOT yet carry the C2 coverage flag
# (so this works whether HEAD is the C2 commit itself, an integration merge,
# or post-merge main — robust against branch position). It MUST live INSIDE
# scripts/ so its `dirname "${BASH_SOURCE[0]}"` sibling lookup (for
# verify-lifecycle.sh) resolves to the SAME real directory as the v2 script —
# otherwise a /tmp copy would fail to find verify-lifecycle.sh and diverge for
# a PATH reason that has nothing to do with strict_p3_core.
tmp_v1="$bundle/scripts/.verify-d6-gate.v1-falsifier.$$.sh"
trap 'rm -f "$tmp_v1"' EXIT
v1_ref=""
for ref in $(git -C "$bundle" rev-list HEAD -- scripts/verify-d6-gate.sh 2>/dev/null); do
  if ! git -C "$bundle" show "$ref:scripts/verify-d6-gate.sh" 2>/dev/null | grep -q -- '--coverage-manifest'; then
    v1_ref="$ref"; break
  fi
done
if [[ -z "$v1_ref" ]]; then
  echo "SKIP v2-c2-falsifier-b: no pre-C2 verify-d6-gate.sh baseline in history; nothing to falsify" >&2; exit 2
fi
if ! git -C "$bundle" show "$v1_ref:scripts/verify-d6-gate.sh" >"$tmp_v1" 2>/dev/null; then
  echo "SKIP v2-c2-falsifier-b: cannot retrieve pre-C2 verify-d6-gate.sh ($v1_ref)" >&2; exit 2
fi

# strict_p3_core corpus. Each entry: artifact|flags. NONE supplies a
# coverage manifest and NONE carries frontmatter coverage_manifest_path,
# so the coverage conjunct is inert in v2 ⇒ only strict_p3_core is under
# test. The corpus mixes ACCEPT (exit 0) and REJECT (exit 1) so identical
# sets are a non-trivial result.
CORPUS=(
  "examples/d6-strict-fixture-passing.md|"                                                   # plain ACCEPT
  "examples/d6-strict-fixture-passing.md|--strict-p3"                                          # REJECT (no manifest)
  "examples/d6-strict-fixture-passing.md|--strict-p3 --skip-dispatch-verification --manifest $deliverable"  # strict ACCEPT
  "examples/d6-strict-fixture-missing-row.md|"                                                 # plain ACCEPT
  "examples/d6-strict-fixture-missing-row.md|--strict-p3"                                       # REJECT (missing row)
  "examples/d6-gate-fixture.md|"                                                                # plain ACCEPT
  "examples/d6-gate-fixture-failed.md|"                                                         # REJECT (failed row)
)

# strict_p3_core verdict := the gate's exit code (ACCEPT=0, else REJECT).
verdict() {
  local gate="$1" artifact="$2" flags="$3" rc=0
  # flags is a controlled, space-split arg list (intentional word-split).
  # shellcheck disable=SC2086
  ( cd "$bundle" && LLM_DEV_TEST_FIXTURE=1 bash "$gate" $flags "$bundle/$artifact" ) >/dev/null 2>&1 || rc=$?
  echo "$rc"
}

echo "::: v2-c2-falsifier-b-strict-core-fixture :::"
echo "  v1=HEAD:scripts/verify-d6-gate.sh (pre-C2)   v2=working-tree (post-C2)"

fail=0
saw_accept=0
saw_reject=0
for entry in "${CORPUS[@]}"; do
  IFS='|' read -r artifact flags <<<"$entry"
  if [[ ! -r "$bundle/$artifact" ]]; then
    echo "  SKIP-MISSING $artifact" >&2
    continue
  fi
  v1="$(verdict "$tmp_v1" "$artifact" "$flags")"
  v2="$(verdict "$v2_gate" "$artifact" "$flags")"
  [[ "$v1" == "0" ]] && saw_accept=1 || saw_reject=1
  if [[ "$v1" == "$v2" ]]; then
    echo "  == $(basename "$artifact") [${flags:-(plain)}]  strict_p3_core v1=$v1 v2=$v2"
  else
    echo "  !! FLIP $(basename "$artifact") [${flags:-(plain)}]  strict_p3_core v1=$v1 v2=$v2  <- Falsifier B FIRED" >&2
    fail=1
  fi
done

# Non-degeneracy: the corpus must exercise BOTH an ACCEPT and a REJECT
# strict_p3_core verdict, else "identical sets" is vacuous.
if [[ "$saw_accept" -ne 1 || "$saw_reject" -ne 1 ]]; then
  echo "  FAIL corpus degenerate (accept=$saw_accept reject=$saw_reject); identity is vacuous" >&2
  fail=1
fi

# ---- Allowed-divergence demonstration (NOT a strict_p3_core flip) -------
# The drift artifact carries frontmatter coverage_manifest_path. Under v2,
# `--strict-p3 --coverage-manifest <drift>` DENIES on the coverage face
# (overall D.6 verdict diverges from a hypothetical coverage-blind run).
# We assert two things:
#   (a) strict_p3_core for the drift artifact, observed in PLAIN mode
#       (coverage inert), is IDENTICAL v1-vs-v2 — the core did not move;
#   (b) the post-C2 strict-P3+coverage overall verdict is a DENY (exit 1),
#       i.e. the added strictness lives ONLY on the coverage face.
drift="examples/d6-strict-fixture-coverage-drift.md"
if [[ -r "$bundle/$drift" ]]; then
  dv1="$(verdict "$tmp_v1" "$drift" "")"   # plain, coverage inert
  dv2="$(verdict "$v2_gate" "$drift" "")"  # plain, coverage inert
  if [[ "$dv1" == "$dv2" ]]; then
    echo "  == drift strict_p3_core (plain, coverage inert) v1=$dv1 v2=$dv2 (core unchanged)"
  else
    echo "  !! FLIP drift strict_p3_core (plain) v1=$dv1 v2=$dv2  <- Falsifier B FIRED" >&2
    fail=1
  fi
  overall="$(verdict "$v2_gate" "$drift" "--strict-p3 --skip-dispatch-verification --manifest $deliverable --coverage-manifest examples/v2-c2-coverage-manifest-drift.yaml")"
  if [[ "$overall" == "1" ]]; then
    echo "  == drift overall D.6 (strict-P3 + coverage) v2=$overall (DENY on coverage face — added strictness, allowed)"
  else
    echo "  FAIL drift overall D.6 expected DENY(1) got=$overall — coverage face not enforced" >&2
    fail=1
  fi
fi

if [[ "$fail" -ne 0 ]]; then
  echo "FAIL v2-c2-falsifier-b-strict-core-fixture — strict_p3_core is NOT byte-identical" >&2
  exit 1
fi
echo "PASS v2-c2-falsifier-b-strict-core-fixture — strict_p3_core verdict SET byte-identical v1↔v2; coverage only ADDS strictness"
exit 0
