#!/usr/bin/env bash
# v2-wave2-i94-check-handoff-fixture.sh
#
# Regression coverage for the V2-I94 template-only enforcement in
# scripts/check-handoff.sh (Check E, --handoff-doc):
#
#   1. A compliant handoff-preamble carrying BOTH #94 sections
#      (Sibling-object hardening register + Phase-C refinement section)
#      is ACCEPTED (exit 0).
#   2. A non-compliant handoff-preamble missing the Phase-C refinement
#      section is REJECTED / fails closed (exit 1).
#
# Both runs pass a minimal well-formed manifest so Checks A/B/D stay
# green and only Check E decides the outcome.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/check-handoff.sh"
compliant="$bundle/examples/v2-wave2-i94-compliant-handoff.md"
noncompliant="$bundle/examples/v2-wave2-i94-noncompliant-handoff.md"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# Minimal well-formed manifest — nothing that trips Checks A/B/D.
manifest="$tmp/manifest.yaml"
cat >"$manifest" <<'YAML'
manifest_version: 1.14.0
id: v2-wave2-i94-fixture
slug: v2-wave2-i94-fixture
summary: 'Fixture manifest for the V2-I94 check-handoff Check E regression.'
scope:
  forbidden_symbols: []
model_assignments:
- phase: C
  assignments:
    claude-opus: implementation-author
- phase: D.6
  assignments:
    claude-opus: final-approval
sibling_deliverable_ids: []
YAML

fail=0

# --- Case 1: compliant handoff-doc is accepted -----------------------
got=0
bash "$script" --manifest "$manifest" --handoff-doc "$compliant" \
  >"$tmp/compliant.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS compliant handoff (both #94 sections) is accepted (exit 0)"
else
  echo "  FAIL compliant handoff expected exit=0 got=$got"
  cat "$tmp/compliant.out"
  fail=1
fi

# --- Case 2: non-compliant handoff-doc fails closed ------------------
got=0
bash "$script" --manifest "$manifest" --handoff-doc "$noncompliant" \
  >"$tmp/noncompliant.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  echo "  PASS non-compliant handoff (missing Phase-C refinement section) fails closed (exit 1)"
else
  echo "  FAIL non-compliant handoff expected exit=1 got=$got"
  cat "$tmp/noncompliant.out"
  fail=1
fi
# The rejection message must name the dropped section.
if ! grep -q "Phase-C refinement section" "$tmp/noncompliant.out"; then
  echo "  FAIL rejection message did not name the missing 'Phase-C refinement section'"
  cat "$tmp/noncompliant.out"
  fail=1
fi

if [[ "$fail" -ne 0 ]]; then
  echo "v2-wave2-i94-check-handoff-fixture: FAIL"
  exit 1
fi

echo "v2-wave2-i94-check-handoff-fixture: PASS"
