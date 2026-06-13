#!/usr/bin/env bash
# Regression coverage for the v1.11.1 verify-p3.sh adversarial-substitute
# provider-equivalence fix.
#
# Pre-v1.11.1, reviewer_family_substitutes adversarial substitutes were
# compared against author providers by LITERAL stem only, so a gpt-*
# substitute slipped past a codex-* author even though both resolve to
# vendor openai (ADR 0007 §4). The fix applies the same
# _same_provider()/_equivalence_class() predicate the direct-assignment
# adversarial check uses, version-gated for additive compatibility:
#   - manifest_version >= 1.11.1 — equivalence collision FAILs (exit 1)
#   - 1.2.0 <= manifest_version < 1.11.1 — WARN only (exit 0)
#   - genuinely cross-provider substitutes pass at any version.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-p3.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  # exit 2 so the verify-all.sh ledger records a skip, not a pass
  # (D.2 review PEER-3).
  echo "p3-substitute-equivalence-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

failures=0

write_manifest() {
  local path="$1" version="$2" substitute="$3"
  cat >"$path" <<YAML
manifest_version: "$version"
id: p3-substitute-equivalence-fixture
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      claude-opus: alignment
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      claude-opus: alignment
  - phase: D.5
    assignments:
      claude-sonnet: verifier
      gemini-cli: verifier
      claude-opus: verifier
reviewer_family_substitutes:
  - primary: gemini-cli
    substitute: $substitute
    lens: adversarial
YAML
}

# Case 1: gpt substitute against codex author at 1.11.1 — equivalence
# collision must FAIL with the equivalence-class diagnostic.
write_manifest "$tmp/new-gpt.yaml" "1.11.1" "gpt-4"
rc=0
out="$(bash "$script" --manifest "$tmp/new-gpt.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "shares a provider equivalence class" <<<"$out"; then
  echo "  PASS gpt substitute vs codex author FAILs at manifest_version 1.11.1"
else
  echo "  FAIL expected exit 1 + equivalence diagnostic at 1.11.1, got exit $rc"
  failures=$((failures + 1))
fi

# Case 2: identical manifest stamped 1.10.3 — additive compatibility:
# WARN only, exit 0.
write_manifest "$tmp/old-gpt.yaml" "1.10.3" "gpt-4"
rc=0
out="$(bash "$script" --manifest "$tmp/old-gpt.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 0 ]] && grep -q "WARN: reviewer_family_substitutes" <<<"$out"; then
  echo "  PASS same manifest at 1.10.3 passes with a WARN (additive compat)"
else
  echo "  FAIL expected exit 0 + WARN at 1.10.3, got exit $rc"
  failures=$((failures + 1))
fi

# Case 3: cross-provider substitute at 1.11.1 — no overreach.
write_manifest "$tmp/new-cross.yaml" "1.11.1" "mistral-large"
rc=0
out="$(bash "$script" --manifest "$tmp/new-cross.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 0 ]] && ! grep -q "WARN: reviewer_family_substitutes" <<<"$out"; then
  echo "  PASS cross-provider substitute still passes cleanly at 1.11.1"
else
  echo "  FAIL expected clean exit 0 for cross-provider substitute, got exit $rc"
  failures=$((failures + 1))
fi

# Case 5 (D.2 review ADV-R2-1): a case-variant DIRECT adversarial
# assignment must not bypass the v1.2+ invariant at 1.11.1 either —
# and the same manifest at 1.10.3 must keep its historical pass
# (case-sensitive comparison preserved below the gate).
write_direct_manifest() {
  local path="$1" version="$2" adversarial_family="$3"
  cat >"$path" <<YAML
manifest_version: "$version"
id: p3-substitute-equivalence-fixture-direct
model_assignments:
  - phase: A
    assignments:
      codex-cli: spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      $adversarial_family: adversarial
      gemini-cli: alignment
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      claude-opus: alignment
  - phase: D.5
    assignments:
      claude-sonnet: verifier
      gemini-cli: verifier
      claude-opus: verifier
YAML
}

write_direct_manifest "$tmp/direct-new-case.yaml" "1.11.1" "GPT-4"
rc=0
out="$(bash "$script" --manifest "$tmp/direct-new-case.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "equivalence class" <<<"$out"; then
  echo "  PASS case-variant direct adversarial assignment FAILs at 1.11.1"
else
  echo "  FAIL expected exit 1 for case-variant direct adversarial at 1.11.1, got exit $rc"
  failures=$((failures + 1))
fi

write_direct_manifest "$tmp/direct-old-case.yaml" "1.10.3" "GPT-4"
rc=0
out="$(bash "$script" --manifest "$tmp/direct-old-case.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 0 ]]; then
  echo "  PASS case-variant direct adversarial keeps its historical pass at 1.10.3"
else
  echo "  FAIL expected exit 0 at 1.10.3 (additive compat), got exit $rc"
  failures=$((failures + 1))
fi

# Case 6 (D.2 review ADV-R3-1): whitespace before the provider hyphen
# ("gpt -4") must not produce a padded stem that misses the
# equivalence table at 1.11.1.
write_direct_manifest "$tmp/direct-ws-hyphen.yaml" "1.11.1" "\"gpt -4\""
rc=0
out="$(bash "$script" --manifest "$tmp/direct-ws-hyphen.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "equivalence class" <<<"$out"; then
  echo "  PASS whitespace-before-hyphen direct adversarial FAILs at 1.11.1"
else
  echo "  FAIL expected exit 1 for 'gpt -4' direct adversarial at 1.11.1, got exit $rc"
  failures=$((failures + 1))
fi

# Author-side variant of the same attack.
cat >"$tmp/direct-ws-author.yaml" <<'YAML'
manifest_version: "1.11.1"
id: p3-substitute-equivalence-fixture-ws-author
model_assignments:
  - phase: A
    assignments:
      "codex -cli": spec-author
  - phase: B.1
    assignments:
      claude-sonnet: peer
      gpt-4: adversarial
      gemini-cli: alignment
  - phase: D.2
    assignments:
      claude-sonnet: peer
      gemini-cli: adversarial
      claude-opus: alignment
  - phase: D.5
    assignments:
      claude-sonnet: verifier
      gemini-cli: verifier
      claude-opus: verifier
YAML
rc=0
out="$(bash "$script" --manifest "$tmp/direct-ws-author.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "equivalence class" <<<"$out"; then
  echo "  PASS whitespace-padded AUTHOR family does not evade the gate at 1.11.1"
else
  echo "  FAIL expected exit 1 for whitespace-padded author at 1.11.1, got exit $rc"
  failures=$((failures + 1))
fi

# Case 7 (v1.12.0 NFKC decision): a fullwidth-lookalike direct
# adversarial family must resolve to its ASCII vendor class at 1.11.1+
# (previously ruled unknown-vendor; the shared _lib normalizes NFKC).
write_direct_manifest "$tmp/direct-fullwidth.yaml" "1.11.1" "ＧＰＴ-4"
rc=0
out="$(bash "$script" --manifest "$tmp/direct-fullwidth.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "equivalence class" <<<"$out"; then
  echo "  PASS fullwidth-lookalike direct adversarial FAILs at 1.11.1 (NFKC)"
else
  echo "  FAIL expected exit 1 for fullwidth lookalike at 1.11.1, got exit $rc"
  failures=$((failures + 1))
fi

write_direct_manifest "$tmp/direct-fullwidth-old.yaml" "1.10.3" "ＧＰＴ-4"
rc=0
out="$(bash "$script" --manifest "$tmp/direct-fullwidth-old.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 0 ]]; then
  echo "  PASS fullwidth lookalike keeps its historical pass at 1.10.3"
else
  echo "  FAIL expected exit 0 at 1.10.3 (gated), got exit $rc"
  failures=$((failures + 1))
fi

# Case 4 (D.2 review ADV-2): case-variant substitute "GPT-4" must NOT
# bypass the equivalence gate at 1.11.1 — stems are normalized before
# the table lookup.
write_manifest "$tmp/new-gpt-case.yaml" "1.11.1" "GPT-4"
rc=0
out="$(bash "$script" --manifest "$tmp/new-gpt-case.yaml" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q "shares a provider equivalence class" <<<"$out"; then
  echo "  PASS case-variant GPT-4 substitute FAILs at 1.11.1 (stem normalization)"
else
  echo "  FAIL expected exit 1 for case-variant GPT-4 substitute, got exit $rc"
  failures=$((failures + 1))
fi

if [[ $failures -gt 0 ]]; then
  echo "p3-substitute-equivalence-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "p3-substitute-equivalence-fixture: PASS"
