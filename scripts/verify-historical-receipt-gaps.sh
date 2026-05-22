#!/usr/bin/env bash
# verify-historical-receipt-gaps.sh — v1.9.0 draft
#
# Validates manifest.historical_receipt_gaps[] so old evidence gaps can be
# recorded as replay-required, superseded, or accepted non-blocking debt
# without pretending strict-P3 verification is green.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: bash scripts/verify-historical-receipt-gaps.sh [--manifest <path>]

Validates manifest.historical_receipt_gaps[]. With no --manifest, bundled
example manifests are checked and usually pass with no entries.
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
import sys

import yaml

failures = []
checked = 0

for path in sys.argv[1:]:
    try:
        with open(path) as f:
            manifest = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError) as exc:
        failures.append(f"{path}: cannot read manifest: {exc}")
        continue

    gaps = manifest.get("historical_receipt_gaps") or []
    if not isinstance(gaps, list):
        failures.append(f"{path}: historical_receipt_gaps must be a list")
        continue

    seen = set()
    for index, gap in enumerate(gaps, start=1):
        checked += 1
        if not isinstance(gap, dict):
            failures.append(f"{path}: historical_receipt_gaps[{index}] must be an object")
            continue
        gid = str(gap.get("id") or "").strip()
        prefix = f"{path}: historical_receipt_gaps[{index}] ({gid or '<missing-id>'})"
        if not gid:
            failures.append(f"{prefix}: id is required")
        elif gid in seen:
            failures.append(f"{prefix}: duplicate id")
        seen.add(gid)

        for field in ("affected_phase", "evidence_summary", "owner", "disposition"):
            if not str(gap.get(field) or "").strip():
                failures.append(f"{prefix}: missing required field {field}")

        if gap.get("strict_p3_certified") is not False:
            failures.append(f"{prefix}: strict_p3_certified must be literal false")

        disposition = gap.get("disposition")
        if disposition == "replay-required":
            if not str(gap.get("replay_command") or "").strip():
                failures.append(f"{prefix}: replay-required disposition requires replay_command")
        elif disposition == "accepted-non-blocking-debt":
            if not str(gap.get("closure_reason") or "").strip():
                failures.append(f"{prefix}: accepted debt requires closure_reason")
        elif disposition == "superseded":
            if not str(gap.get("superseding_evidence_path") or "").strip():
                failures.append(f"{prefix}: superseded disposition requires superseding_evidence_path")
        else:
            failures.append(f"{prefix}: unsupported disposition {disposition!r}")

if failures:
    for failure in failures:
        print(f"verify-historical-receipt-gaps: FAIL: {failure}", file=sys.stderr)
    sys.exit(1)

print(f"verify-historical-receipt-gaps: OK ({checked} gap disposition(s) checked)")
PY
