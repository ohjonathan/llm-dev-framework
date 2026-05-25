#!/usr/bin/env bash
# emit-strict-p3-commands.sh — v1.9.0 draft
#
# Emits canonical strict-P3 final verification commands from a manifest so
# handoffs do not drift on argument order or omit the lifecycle / D.6 gates.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: bash scripts/emit-strict-p3-commands.sh [--adopter-root <path>]
                                               [--framework-root <path>]
                                               <manifest-path>

Prints the canonical strict-P3 verification command block for a manifest.
USAGE
}

adopter_root=""
framework_root=""
manifest_arg=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --adopter-root) shift; adopter_root="${1:-}" ;;
    --framework-root) shift; framework_root="${1:-}" ;;
    -h|--help) usage; exit 0 ;;
    --*) usage >&2; exit 64 ;;
    *)
      if [[ -z "$manifest_arg" ]]; then
        manifest_arg="$1"
      else
        usage >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$manifest_arg" || ! -r "$manifest_arg" ]]; then
  usage >&2
  exit 64
fi

python3 - "$manifest_arg" "$adopter_root" "$framework_root" <<'PY'
import shlex
import sys
from pathlib import Path

import yaml

manifest_path, adopter_root, framework_root = sys.argv[1:4]
with open(manifest_path) as f:
    manifest = yaml.safe_load(f) or {}

artifacts = manifest.get("artifacts") or {}
strict_bundles = manifest.get("required_dispatch_bundles") or []
p3_exception = manifest.get("p3_exception") or {}
exception_bundles = p3_exception.get("required_dispatch_bundles") or []


def rel_to_root(path, root):
    if not root:
        return str(path)
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve()))
    except ValueError:
        return str(path)


def script_cmd(script_name):
    if framework_root:
        fw = Path(framework_root)
        if adopter_root:
            try:
                fw_rel = fw.resolve().relative_to(Path(adopter_root).resolve())
                return f"bash {shlex.quote(str(fw_rel / 'scripts' / script_name))}"
            except ValueError:
                pass
        return f"bash {shlex.quote(str(fw / 'scripts' / script_name))}"
    return f"bash scripts/{script_name}"


def quoted_manifest_path():
    return shlex.quote(rel_to_root(manifest_path, adopter_root))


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
            f"{script_cmd('verify-family-dispatch.sh')} "
            f"--intent {shlex.quote(str(intent))} "
            f"--result {shlex.quote(str(result))} "
            + ("--adopter-root . " if adopter_root else "")
            + "--require-complete"
        )

print("# Canonical strict-P3 final verification commands")
if adopter_root:
    print("# Run from adopter root.")
if strict_bundles and exception_bundles:
    print("# NOTE: top-level strict bundles and p3_exception warning-only bundles are both present.")
    print("# Emitting both sections explicitly; warning-only bundles do not certify strict-P3.")
emit_bundle_commands("required_dispatch_bundles", strict_bundles)
emit_bundle_commands("p3_exception.required_dispatch_bundles (warning-only)", exception_bundles)

print(
    (
        f"scripts/llm-dev verify-lifecycle {quoted_manifest_path()} --mode strict-p3"
        if adopter_root
        else f"{script_cmd('verify-lifecycle.sh')} {quoted_manifest_path()} --mode strict-p3"
    )
)

final_approval = artifacts.get("final_approval")
if final_approval:
    print(f"{script_cmd('verify-d6-gate.sh')} {shlex.quote(str(final_approval))}")
else:
    print("# manifest.artifacts.final_approval is absent; add it before D.6")
PY
