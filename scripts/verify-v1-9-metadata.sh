#!/usr/bin/env bash
# verify-v1-9-metadata.sh — v1.9.0 draft
#
# Mechanical checks for v1.9 metadata that would otherwise be merely
# declarative: closeout-proof deliverable shape, gate-only invariant
# anchoring, and convergence metric evidence.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-v1-9-metadata.sh [--manifest <path>]

Validates v1.9 metadata fields. With no --manifest, bundled examples are
checked and usually pass with no v1.9 metadata.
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
import re
import sys

import yaml

failures = []
checked = 0


def gate_rows(manifest):
    for gate in manifest.get("gate_prerequisites") or []:
        verification = gate.get("verification") or {}
        haystack = " ".join(
            str(part or "")
            for part in (
                gate.get("id"),
                gate.get("description"),
                verification.get("command"),
            )
        ).lower()
        yield gate, haystack


def contains_any(haystacks, needles):
    return any(any(needle in haystack for needle in needles) for haystack in haystacks)


def has_invariant_ref(haystack, needle):
    escaped = re.escape(needle.lower())
    pattern = re.compile(
        rf"(?<![A-Za-z0-9_-])gate[_ -]only[_ -]invariant(?:_ref)?\s*[:=]\s*{escaped}(?![A-Za-z0-9_-])"
    )
    return bool(pattern.search(haystack))


for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    rows = list(gate_rows(manifest))
    haystacks = [haystack for _gate, haystack in rows]

    deliverable_type = manifest.get("deliverable_type", "standard")
    if deliverable_type == "closeout-proof":
        checked += 1
        if not contains_any(haystacks, ("proof", "proof script", "proof test")):
            failures.append(f"{path}: closeout-proof requires a proof test/script gate")
        if not contains_any(haystacks, ("zero product", "product-code", "product code")):
            failures.append(f"{path}: closeout-proof requires a zero product-code or product-code-scope gate")
        if not contains_any(haystacks, ("live-doc", "live doc", "reconciliation")):
            failures.append(f"{path}: closeout-proof requires a live-doc reconciliation gate")

    gate_only = manifest.get("gate_only_invariants") or []
    if not isinstance(gate_only, list):
        failures.append(f"{path}: gate_only_invariants must be a list")
    for index, invariant in enumerate(gate_only, start=1):
        checked += 1
        if not isinstance(invariant, dict):
            failures.append(f"{path}: gate_only_invariants[{index}] must be an object")
            continue
        invariant_id = str(invariant.get("id") or "").strip()
        if not invariant_id:
            failures.append(f"{path}: gate_only_invariants[{index}].id is required")
            continue
        if not any(has_invariant_ref(haystack, invariant_id) for haystack in haystacks):
            failures.append(
                f"{path}: gate_only_invariants[{index}] ({invariant_id}) needs an exact gate_only_invariant:<id> reference in a gate_prerequisites row"
            )

    convergence = manifest.get("convergence_metrics") or []
    if not isinstance(convergence, list):
        failures.append(f"{path}: convergence_metrics must be a list")
    for index, metric in enumerate(convergence, start=1):
        checked += 1
        if not isinstance(metric, dict):
            failures.append(f"{path}: convergence_metrics[{index}] must be an object")
            continue
        count = metric.get("count")
        families = metric.get("families") or []
        if not isinstance(count, int):
            failures.append(f"{path}: convergence_metrics[{index}].count must be an integer")
            continue
        if families and not isinstance(families, list):
            failures.append(f"{path}: convergence_metrics[{index}].families must be a list")
            continue
        if count > 1 and (not isinstance(families, list) or len(set(families)) < 2):
            failures.append(
                f"{path}: convergence_metrics[{index}] count > 1 requires at least two distinct families"
            )
        if isinstance(families, list) and count < len(set(families)):
            failures.append(
                f"{path}: convergence_metrics[{index}].count cannot be less than distinct family count"
            )

if failures:
    for failure in failures:
        print(f"verify-v1-9-metadata: FAIL: {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-v1-9-metadata: OK ({checked} metadata item(s) checked)")
PY
