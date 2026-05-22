#!/usr/bin/env bash
# verify-cross-repo-dependencies.sh — v1.9.0 draft
#
# Static Phase-0 probe for manifest.cross_repo_dependencies[].
# The check is intentionally deterministic by default: it validates the
# dependency declaration the orchestrator captured before Phase A, without
# requiring network access. A future --probe-live mode can compare the
# declared state to GitHub, but the manifest must already say enough to
# halt on open, closed-unmerged, superseded, or type-only dependencies
# unless the manifest records an explicit waiver_ref.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-cross-repo-dependencies.sh [--manifest <path>]

Validates manifest.cross_repo_dependencies[]. With no --manifest, the
bundled example manifests are checked and usually pass with no entries.
USAGE
}

manifests=()
if [[ "${1:-}" == "--manifest" ]]; then
  if [[ -z "${2:-}" || ! -r "$2" ]]; then
    usage >&2
    exit 64
  fi
  manifests=("$2")
elif [[ $# -eq 0 ]]; then
  manifests=(
    "$bundle/manifest/example-manifest.yaml"
    "$bundle/manifest/example-user-facing-manifest.yaml"
  )
else
  usage >&2
  exit 64
fi

python3 - "${manifests[@]}" <<'PY'
import posixpath
import sys

import yaml

failures = []
checked = 0


def bad_relpath(value):
    if not isinstance(value, str) or not value.strip():
        return "must be a non-empty repo-relative path"
    if value.startswith("/"):
        return "must be repo-relative, not absolute"
    normalized = posixpath.normpath(value)
    if normalized == ".":
        return "must name a checkout path"
    if normalized == ".." or normalized.startswith("../../"):
        return "may name only the current repo or one direct sibling checkout, not higher traversal"
    if normalized.startswith("../"):
        sibling = normalized[3:]
        if not sibling or "/" in sibling or sibling in {".", ".."}:
            return "may name only one direct sibling checkout, e.g. ../ontology-engine"
    return None


def has_waiver(dep):
    return bool(str(dep.get("waiver_ref") or "").strip())


for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    deps = manifest.get("cross_repo_dependencies") or []
    if not isinstance(deps, list):
        failures.append(f"{path}: cross_repo_dependencies must be a list")
        continue

    for index, dep in enumerate(deps, start=1):
        checked += 1
        if not isinstance(dep, dict):
            failures.append(f"{path}: cross_repo_dependencies[{index}] must be an object")
            continue
        label = dep.get("id") or dep.get("repo_path") or f"dependency #{index}"
        prefix = f"{path}: cross_repo_dependencies[{index}] ({label})"

        for field in ("repo_path", "remote_url", "branch_or_sha", "pr_state", "readiness", "supersession_risk"):
            if not str(dep.get(field) or "").strip():
                failures.append(f"{prefix}: missing required field {field}")

        err = bad_relpath(dep.get("repo_path"))
        if err:
            failures.append(f"{prefix}: repo_path {err}")

        pr_state = dep.get("pr_state")
        readiness = dep.get("readiness")
        supersession_risk = dep.get("supersession_risk")
        requires_behavior_ready = dep.get("requires_behavior_ready", True)

        if pr_state in {"open", "closed-unmerged", "superseded"} and not has_waiver(dep):
            failures.append(
                f"{prefix}: pr_state={pr_state} requires waiver_ref before Phase A can proceed"
            )

        if readiness == "type-only" and requires_behavior_ready and not has_waiver(dep):
            failures.append(
                f"{prefix}: readiness=type-only but behavior-ready dependency is required; add waiver_ref or wait"
            )

        if supersession_risk in {"high", "superseded"} and not has_waiver(dep):
            failures.append(
                f"{prefix}: supersession_risk={supersession_risk} requires waiver_ref"
            )

        symbols = dep.get("expected_exported_symbols") or []
        if not isinstance(symbols, list) or not symbols:
            failures.append(f"{prefix}: expected_exported_symbols[] must name at least one symbol")
            continue

        for sym_index, symbol in enumerate(symbols, start=1):
            if not isinstance(symbol, dict):
                failures.append(f"{prefix}: expected_exported_symbols[{sym_index}] must be an object")
                continue
            name = str(symbol.get("name") or "").strip()
            status = symbol.get("status")
            if not name:
                failures.append(f"{prefix}: expected_exported_symbols[{sym_index}].name is required")
            if status not in {"present", "missing", "type-only", "behavior-ready", "unknown"}:
                failures.append(
                    f"{prefix}: expected_exported_symbols[{sym_index}].status has unsupported value {status!r}"
                )
            if status in {"missing", "type-only"} and requires_behavior_ready and not has_waiver(dep):
                failures.append(
                    f"{prefix}: symbol {name or sym_index} status={status} cannot satisfy behavior-ready dependency without waiver_ref"
                )

if failures:
    for failure in failures:
        print(f"verify-cross-repo-dependencies: FAIL: {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-cross-repo-dependencies: OK ({checked} dependencies checked)")
PY
