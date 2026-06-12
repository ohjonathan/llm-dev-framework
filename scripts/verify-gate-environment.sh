#!/usr/bin/env bash
# verify-gate-environment.sh — v1.11.0
#
# Reports and validates the manifest's `gate_env[]` declarations against
# the caller environment (issue #64 item 3; the company-os :8130
# preview-port collision and uv-no-editable-install PYTHONPATH
# incidents). An environment-setup failure must never be misread as a
# product-behavior failure: a `required: true` entry without a `default`
# that is unset in the caller environment fails closed with an
# `environment-setup` classification BEFORE any gate command runs.
#
# Reserved names (PATH, IFS, BASH_ENV, ENV, PYTHONSTARTUP, LD_*, DYLD_*)
# are rejected outright (gate-env-reserved-name) — the schema name
# pattern alone cannot express the denylist.
#
# Usage:
#   bash scripts/verify-gate-environment.sh [--manifest <path>] [--quiet]
#                                           [--scope gate|smoke|all]
#
# Without --manifest the script runs the bundle self-check: it iterates
# the bundled example manifests and applies STATIC rules only
# (reserved-name denylist, entry shape) — the required-unset
# environment check is deliberately skipped because it depends on the
# caller environment, and the suite must not go green/red on ambient
# env vars. The environment half is covered by
# examples/gate-env-fixture.sh, which constructs controlled
# environments. This mode exists so verify-all.sh regression-tests the
# verifier itself at the bundle level (v1.11.0 suite wiring).
#
# --quiet suppresses the NAME / REQUIRED / SCOPE / STATE table on
# success (the table still prints on failure).
#
# --scope (v1.11.0, issue #64 PR review) restricts which entries can
# fail the required-unset check: `--scope gate` blocks only entries
# declared scope gate|both (matching verify-gate-commands.sh, which
# never executes smoke-scoped entries); `--scope smoke` blocks only
# smoke|both. Default `all` blocks any required-unset entry — the full
# environment preflight. Reserved-name failures fire regardless of
# scope. `scripts/llm-dev gate-preflight` invokes `--scope gate` so a
# required smoke-only variable can never block a gate-only preflight.
#
# Exit codes:
#   0 — no gate_env declared, or every entry valid and satisfiable
#       (self-check mode: every example manifest passes the static rules)
#   1 — reserved name declared, or required entry without default unset
#   2 — python3/pyyaml missing or unreadable manifest

set -u

usage() {
  echo "usage: verify-gate-environment.sh [--manifest <path>] [--quiet] [--scope gate|smoke|all]" >&2
}

manifest=""
quiet=0
scope_filter="all"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      manifest="${1:-}"
      ;;
    --quiet)
      quiet=1
      ;;
    --scope)
      shift
      scope_filter="${1:-}"
      case "$scope_filter" in
        gate|smoke|all) ;;
        *)
          echo "verify-gate-environment: --scope must be gate, smoke, or all (got: ${scope_filter:-<empty>})" >&2
          exit 2
          ;;
      esac
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "verify-gate-environment: unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
  shift || true
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# No --manifest → bundle self-check over the example manifests,
# static rules only (see header).
static_only=0
if [[ -z "$manifest" ]]; then
  static_only=1
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
else
  manifests=("$manifest")
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-gate-environment: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-gate-environment: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

rc=0
for m in "${manifests[@]}"; do
  if [[ ! -r "$m" ]]; then
    echo "verify-gate-environment: cannot read manifest: $m" >&2
    exit 2
  fi
  if python3 - "$m" "$quiet" "$scope_filter" "$static_only" <<'PY'
import os
import sys

import yaml

manifest_path, quiet_flag, scope_filter, static_flag = (
    sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4],
)
quiet = quiet_flag == "1"
# Static self-check: apply declaration-level rules only; never consult
# os.environ, so the result cannot depend on the caller environment.
# Output lines in --manifest mode are byte-pinned by
# examples/gate-env-fixture.sh — only static mode may add the label.
static_only = static_flag == "1"

try:
    with open(manifest_path) as f:
        manifest = yaml.safe_load(f) or {}
except (OSError, yaml.YAMLError) as exc:
    print(f"verify-gate-environment: cannot read manifest: {exc}", file=sys.stderr)
    sys.exit(2)

entries = manifest.get("gate_env") or []
if not entries:
    if static_only:
        print(f"verify-gate-environment: OK ({os.path.basename(manifest_path)}: no gate_env declared)")
    else:
        print("verify-gate-environment: OK (no gate_env declared)")
    sys.exit(0)

RESERVED_EXACT = {"PATH", "IFS", "BASH_ENV", "ENV", "PYTHONSTARTUP"}
RESERVED_PREFIXES = ("LD_", "DYLD_")

table = ["NAME / REQUIRED / SCOPE / STATE"]
reserved_failures = []
unset_failures = []

for entry in entries:
    if not isinstance(entry, dict):
        continue
    name = str(entry.get("name") or "")
    required = bool(entry.get("required", False))
    scope = str(entry.get("scope") or "both")
    default = entry.get("default")
    example = entry.get("example")

    if name in RESERVED_EXACT or name.startswith(RESERVED_PREFIXES):
        reserved_failures.append(
            f"verify-gate-environment: FAIL gate-env-reserved-name: {name} may not be declared in gate_env"
        )

    # --scope gate|smoke: an entry participates in the required-unset
    # check only when its declared scope overlaps the filter (`both`
    # always participates). Mirrors verify-gate-commands.sh, which only
    # blocks scope gate|both before executing gate rows.
    in_scope = scope_filter == "all" or scope == "both" or scope == scope_filter

    if static_only:
        state = "declaration-only (static self-check; caller environment not consulted)"
    elif name in os.environ:
        state = "set (caller environment)"
    elif default is not None:
        state = f'unset (default "{default}" available)'
    elif required and in_scope:
        state = "UNSET — required"
        example_text = example if example else f"{name}=<value>"
        unset_failures.append(
            f"FAIL gate_env/{name} — environment-setup: required variable unset. "
            f"Set it, e.g.: {example_text}. "
            "This is an environment-setup failure, NOT a product-behavior failure."
        )
    elif required:
        state = f"unset (required for scope {scope}; out of scope for --scope {scope_filter})"
    else:
        state = "unset (optional)"

    table.append(f"{name} / {'yes' if required else 'no'} / {scope} / {state}")

failed = bool(reserved_failures or unset_failures)
if not quiet or failed:
    for line in table:
        print(line)

for line in reserved_failures:
    print(line)
for line in unset_failures:
    print(line)

if failed:
    sys.exit(1)

if static_only:
    print(
        f"verify-gate-environment: OK ({os.path.basename(manifest_path)}: "
        f"{len(entries)} gate_env entries checked — static self-check)"
    )
else:
    print(f"verify-gate-environment: OK ({len(entries)} gate_env entries checked)")
PY
  then
    :
  else
    status=$?
    if [[ $status -eq 2 ]]; then
      exit 2
    fi
    rc=1
  fi
done
exit "$rc"
