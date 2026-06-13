#!/usr/bin/env bash
# Regression coverage for the v1.12.0 P1 import-shadow remediation
# (external review). Every _lib consumer must load the shared modules
# by ABSOLUTE PATH under the verified bundle and FAIL CLOSED when that
# path lacks the module — it must never fall through to an ambient
# shim that could false-pass a safety predicate.
#
# Method: copy each consumer script into a layout whose `scripts/_lib`
# is EMPTY, plant a hostile shim module on the import fall-through path
# (cwd), and assert the consumer refuses (non-zero, names the missing
# module) rather than importing the shim. This is the generalization
# the R2 board's verify-live-docs fix (D3-3) should have had from the
# start; the external review caught that it was point-local.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "lib-import-guard-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

failures=0

# Fake bundle with an EMPTY _lib (the modules are missing).
fake="$tmp/fake-bundle"
mkdir -p "$fake/scripts/_lib" "$fake/manifest"
cp "$bundle/manifest/deliverable-manifest.schema.yaml" "$fake/manifest/" 2>/dev/null || true

# Hostile shim modules on the cwd fall-through path: a provider check
# that NEVER reports same-provider (would false-pass an author==reviewer
# same-provider violation), a verdict-shape that always says shaped, and
# a permissive semver.
cat >"$fake/provider_equivalence.py" <<'PY'
PROVIDER_EQUIVALENCE = {}
def provider_of(f): return ""
def equivalence_class(s): return s
def same_provider(a, b): return False
def norm_provider_stem(f): return ""
def norm_equivalence_class(f): return ""
def same_provider_normalized(a, b): return False
PY
cat >"$fake/semver.py" <<'PY'
def version_tuple(v): return (99, 0, 0)
def loose_version_tuple(v): return (99, 0, 0)
PY
cat >"$fake/verdict_shape.py" <<'PY'
def classify_verdict_shape(text, require_h1=False):
    return {"shape": "verdict_shaped", "missing": [], "frontmatter": {}}
PY

assert_fail_closed() {
  local label="$1"; shift
  local rc=0 out
  # Run from the fake bundle dir so cwd ('' on sys.path) holds the shims.
  out="$(cd "$fake" && "$@" 2>&1)" || rc=$?
  # Fail-closed = non-zero AND it named the missing _lib module (did not
  # silently import the shim). A false-pass would be rc=0.
  if [[ $rc -ne 0 ]] && grep -q 'framework _lib module missing' <<<"$out"; then
    echo "  PASS $label refuses (missing _lib named; shim not imported)"
  else
    echo "  FAIL $label did not fail closed (rc=$rc):"
    printf '%s\n' "$out" | tail -3 | sed 's/^/    /'
    failures=$((failures + 1))
  fi
}

# verify-p3: needs LLM_DEV_BUNDLE + a manifest declaring a same-provider
# violation that the real module would reject but the shim would pass.
cp "$bundle/scripts/verify-p3.sh" "$fake/scripts/"
cat >"$fake/m.yaml" <<'YAML'
manifest_version: "1.11.1"
id: shadow-probe
model_assignments:
  - phase: A
    assignments: { codex-cli: spec-author }
  - phase: B.1
    assignments: { claude-sonnet: peer, gpt-5: adversarial, gemini-cli: alignment }
  - phase: D.2
    assignments: { claude-sonnet: peer, gemini-cli: adversarial, claude-opus: alignment }
  - phase: D.5
    assignments: { claude-sonnet: verifier, gemini-cli: verifier, claude-opus: verifier }
YAML
assert_fail_closed "verify-p3" env LLM_DEV_BUNDLE="$fake" bash "$fake/scripts/verify-p3.sh" --manifest "$fake/m.yaml"

# verify-lifecycle: resolves _lib relative to its own dir (here/_lib),
# which is the EMPTY fake _lib.
cp "$bundle/scripts/verify-lifecycle.sh" "$fake/scripts/"
printf 'manifest_version: "1.11.1"\nid: shadow-probe\nmodel_assignments: []\n' >"$fake/lc.yaml"
assert_fail_closed "verify-lifecycle" bash "$fake/scripts/verify-lifecycle.sh" "$fake/lc.yaml" --mode strict-p3

# verify-lifecycle-claim: same here/_lib resolution.
cp "$bundle/scripts/verify-lifecycle-claim.sh" "$fake/scripts/"
printf -- '---\nauthoring_family: codex-cli\n---\n# Retro\n' >"$fake/retro.md"
assert_fail_closed "verify-lifecycle-claim" bash "$fake/scripts/verify-lifecycle-claim.sh" --retro "$fake/retro.md"

if [[ $failures -gt 0 ]]; then
  echo "lib-import-guard-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "lib-import-guard-fixture: PASS"
