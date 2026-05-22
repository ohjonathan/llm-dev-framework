#!/usr/bin/env bash
# emit-strict-p3-commands.sh — v1.9.0 draft
#
# Emits canonical strict-P3 final verification commands from a manifest so
# handoffs do not drift on argument order or omit the lifecycle / D.6 gates.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/emit-strict-p3-commands.sh <manifest-path>

Prints the canonical strict-P3 verification command block for a manifest.
USAGE
}

if [[ $# -ne 1 || ! -r "${1:-}" ]]; then
  usage >&2
  exit 64
fi

python3 - "$1" <<'PY'
import shlex
import sys

import yaml

manifest_path = sys.argv[1]
with open(manifest_path) as f:
    manifest = yaml.safe_load(f) or {}

artifacts = manifest.get("artifacts") or {}
strict_bundles = manifest.get("required_dispatch_bundles") or []
p3_exception = manifest.get("p3_exception") or {}
exception_bundles = p3_exception.get("required_dispatch_bundles") or []


def emit_bundle_commands(label, bundles):
    if not bundles:
        return
    print(f"# {label}")
    for bundle in bundles:
        intent = bundle.get("intent_path")
        result = bundle.get("result_path")
        if not intent or not result:
            continue
        print(
            "bash scripts/verify-family-dispatch.sh "
            f"--intent {shlex.quote(str(intent))} "
            f"--result {shlex.quote(str(result))} "
            "--require-complete"
        )

print("# Canonical strict-P3 final verification commands")
if strict_bundles and exception_bundles:
    print("# NOTE: top-level strict bundles and p3_exception warning-only bundles are both present.")
    print("# Emitting both sections explicitly; warning-only bundles do not certify strict-P3.")
emit_bundle_commands("required_dispatch_bundles", strict_bundles)
emit_bundle_commands("p3_exception.required_dispatch_bundles (warning-only)", exception_bundles)

print(
    "bash scripts/verify-lifecycle.sh "
    f"{shlex.quote(manifest_path)} --mode strict-p3"
)

final_approval = artifacts.get("final_approval")
if final_approval:
    print(f"bash scripts/verify-d6-gate.sh {shlex.quote(str(final_approval))}")
else:
    print("# manifest.artifacts.final_approval is absent; add it before D.6")
PY
