#!/usr/bin/env bash
# verify-artifact-paths.sh — enforce the placeholder-shape invariants for
# the three artifact path fields in example-manifest.yaml.
#
# Invariants (generator-spec.md 10, 11):
#   - artifacts.canonical_verdict MUST contain <phase> AND must NOT
#     contain <family> or <role>.
#   - artifacts.family_verdict     MUST contain <phase> AND <family> AND
#     <role>.
#   - artifacts.verification       MUST contain <family>.
#
# These invariants catch JSON-Schema-shaped "type: string" approvals of
# wrong-shape paths that the generator or downstream consumers would
# fail on.
#
# Dependency: python3 + pyyaml.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
manifest="$bundle/manifest/example-manifest.yaml"

python3 - "$manifest" <<'PY'
import sys, yaml

path = sys.argv[1]
with open(path) as f:
    m = yaml.safe_load(f)

artifacts = m.get("artifacts", {}) or {}
canonical = artifacts.get("canonical_verdict", "")
family    = artifacts.get("family_verdict", "")
verify    = artifacts.get("verification", "")

rc = 0

def require(needle, where, field):
    global rc
    if needle not in where:
        print(f"verify-artifact-paths: artifacts.{field} missing required "
              f"placeholder '{needle}': {where!r}", file=sys.stderr)
        rc = 1

def forbid(needle, where, field):
    global rc
    if needle in where:
        print(f"verify-artifact-paths: artifacts.{field} must NOT contain "
              f"'{needle}': {where!r}", file=sys.stderr)
        rc = 1

# canonical_verdict: <phase> required; <family>, <role> forbidden.
require("<phase>",  canonical, "canonical_verdict")
forbid ("<family>", canonical, "canonical_verdict")
forbid ("<role>",   canonical, "canonical_verdict")

# family_verdict: <phase>, <family>, <role> all required.
require("<phase>",  family, "family_verdict")
require("<family>", family, "family_verdict")
require("<role>",   family, "family_verdict")

# verification: <family> required.
require("<family>", verify, "verification")

if rc == 0:
    print("verify-artifact-paths: OK "
          "(canonical_verdict / family_verdict / verification placeholders valid)")
sys.exit(rc)
PY
