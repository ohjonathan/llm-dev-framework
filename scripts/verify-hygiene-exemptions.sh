#!/usr/bin/env bash
# verify-hygiene-exemptions.sh — receipt-safe artifact hygiene gate
# (v1.7.1 Workstream C).
#
# Validates that every `hygiene_exemptions[]` entry in the manifest is:
#   - exact (one artifact path, one sha256, one gate rule) — globs,
#     directories, and rule wildcards are rejected;
#   - hash-bound (the bytes on disk match the recorded sha256);
#   - receipt-pinned (the named receipt path or run_id references the
#     receipt inventory recorded by lifecycle_receipt_inventory_path or
#     the default `review-board/<id>-lifecycle-receipts.yaml`);
#   - schema-conformant (gate_rule is in the closed enum the schema
#     defines).
#
# This mechanically prevents two failure modes the v1.7.1 hardening
# slice closes:
#
#   1. Broad / glob / directory-wide hygiene bypasses that would
#      otherwise weaken the gate for files outside the dispositioned
#      artifact.
#   2. Exemptions whose hash drifted after the bytes were "fixed in
#      place" — a silent rewrite of receipt-pinned evidence. The
#      schema-recorded sha256 must always match the bytes on disk;
#      otherwise the operator MUST either redispatch the artifact (new
#      receipt) or supersede it (later canonical artifact).
#
# Schema enforcement: scripts/verify-schema.sh already rejects globs /
# directories / out-of-enum gate_rule values; this script adds the
# byte-level + receipt-pinning checks that the schema cannot express.
#
# Exit codes:
#   0 — all hygiene_exemptions valid (or none declared in any manifest)
#   1 — at least one exemption failed validation
#   2 — python3 / pyyaml missing
#   64 — usage error

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  cat <<'USAGE'
usage: verify-hygiene-exemptions.sh [--manifest <path>] ...

Validates `hygiene_exemptions[]` entries against the on-disk artifact
bytes and the lifecycle-receipt inventory. With no flags, validates
every yaml under <bundle>/manifest/ that declares hygiene_exemptions.

Exit codes:
  0   all exemptions valid
  1   at least one invalid
  2   python3 / pyyaml missing
  64  usage error
USAGE
  exit 0
fi

manifests=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-hygiene-exemptions: missing path after --manifest" >&2; exit 64; }
      [[ -r "$1" ]] || { echo "verify-hygiene-exemptions: cannot read manifest: $1" >&2; exit 64; }
      manifests+=("$1")
      ;;
    *)
      echo "verify-hygiene-exemptions: unknown argument: $1" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ ${#manifests[@]} -eq 0 ]]; then
  # Default: scan every yaml under <bundle>/manifest/. Skip non-readable
  # entries silently so a dirty working tree does not trip the gate.
  while IFS= read -r -d '' f; do
    manifests+=("$f")
  done < <(find "$bundle/manifest" -maxdepth 1 -type f -name '*.yaml' -print0 2>/dev/null || true)
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-hygiene-exemptions: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-hygiene-exemptions: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

python3 - "$bundle" "${manifests[@]}" <<'PY'
import hashlib
import sys
from pathlib import Path

import yaml

bundle = Path(sys.argv[1]).resolve()
manifests = [Path(p).resolve() for p in sys.argv[2:]]

failures: list[str] = []
ok_count = 0
exemption_count = 0
manifests_with_exemptions = 0


def fail(msg: str) -> None:
    failures.append(f"verify-hygiene-exemptions: FAIL — {msg}")


def normalize_sha(value: str) -> str:
    v = (value or "").strip()
    if v.startswith("sha256:"):
        v = v[7:]
    return v.lower()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_relative(value: str, manifest_path: Path) -> Path:
    """Resolve a manifest-relative path against the manifest's directory
    first, then the bundle, then cwd. Returns the first candidate that
    exists; otherwise the manifest-relative resolution (so the
    not-found diagnostic is deterministic)."""
    p = Path(value).expanduser()
    if p.is_absolute():
        return p
    for base in (manifest_path.parent, bundle, Path.cwd()):
        cand = (base / p).resolve()
        if cand.exists():
            return cand
    return (manifest_path.parent / p).resolve()


def load_yaml_safe(path: Path):
    try:
        return yaml.safe_load(path.read_text()) or {}
    except yaml.YAMLError as e:
        fail(f"cannot parse YAML {path}: {e}")
        return None


def receipt_pinned(
    artifact_path_str: str,
    receipt_ref: str,
    artifact_sha256_normalized: str,
    manifest: dict,
    manifest_path: Path,
) -> bool:
    """Confirm the named receipt references the artifact_path/sha256."""
    inventory_path_value = (manifest.get("lifecycle_receipt_inventory_path") or "").strip()
    deliverable_id = (manifest.get("id") or "").strip()
    candidates = []
    if inventory_path_value:
        candidates.append(resolve_relative(inventory_path_value, manifest_path))
    if deliverable_id:
        candidates.append(
            resolve_relative(f"review-board/{deliverable_id}-lifecycle-receipts.yaml", manifest_path)
        )
    inventory = None
    for cand in candidates:
        if cand.is_file():
            inventory = load_yaml_safe(cand)
            if inventory is not None:
                break
    if inventory is None:
        fail(
            f"{manifest_path.name}: hygiene_exemption for {artifact_path_str!r} "
            f"references receipt {receipt_ref!r} but no lifecycle receipt "
            f"inventory was found (looked in: {[str(c) for c in candidates]})"
        )
        return False
    receipts = inventory.get("receipts") if isinstance(inventory, dict) else None
    if not isinstance(receipts, list):
        fail(
            f"{manifest_path.name}: lifecycle receipt inventory has no "
            f"`receipts` list; cannot pin hygiene_exemption "
            f"{artifact_path_str!r}"
        )
        return False
    # `receipt_path_or_item_id` is authoritative: look up the receipt
    # named by this reference (run_id match OR output_artifact_path
    # match — paths in receipts are repo-relative and may equal the
    # exemption's artifact_path when no separate path-style receipt
    # reference is in use). The artifact_path coincidentally matching
    # SOME OTHER receipt is not sufficient; the exemption must name
    # its own receipt.
    matched_entry = None
    for entry in receipts:
        if not isinstance(entry, dict):
            continue
        out_path = (entry.get("output_artifact_path") or "").strip()
        run_id = (entry.get("run_id") or "").strip()
        if run_id == receipt_ref or out_path == receipt_ref:
            matched_entry = entry
            break
    if matched_entry is None:
        fail(
            f"{manifest_path.name}: hygiene_exemption for {artifact_path_str!r} "
            f"references receipt {receipt_ref!r} but no matching receipt "
            f"was found in the inventory — every exemption must be pinned "
            f"by an existing receipt (matched on run_id or "
            f"output_artifact_path)."
        )
        return False
    out_path = (matched_entry.get("output_artifact_path") or "").strip()
    run_id = (matched_entry.get("run_id") or "").strip()
    out_sha = normalize_sha(matched_entry.get("output_artifact_sha256") or "")
    if out_path != artifact_path_str:
        fail(
            f"{manifest_path.name}: hygiene_exemption artifact_path "
            f"{artifact_path_str!r} does not match the "
            f"output_artifact_path on receipt {run_id!r} ({out_path!r}); "
            f"the exemption must target the same path the receipt pinned."
        )
        return False
    if out_sha != artifact_sha256_normalized:
        fail(
            f"{manifest_path.name}: hygiene_exemption sha256 "
            f"{artifact_sha256_normalized!r} does not match the "
            f"sha256 in receipt {run_id!r} ({out_sha!r}) — the "
            f"exemption is hash-mismatched; either the bytes "
            f"drifted (redispatch or supersede) or the exemption "
            f"declared the wrong receipt."
        )
        return False
    return True


for mpath in manifests:
    manifest = load_yaml_safe(mpath)
    if not isinstance(manifest, dict):
        continue
    exemptions = manifest.get("hygiene_exemptions")
    if not exemptions:
        continue
    if not isinstance(exemptions, list):
        fail(f"{mpath.name}: hygiene_exemptions must be a list")
        continue
    manifests_with_exemptions += 1
    for idx, ex in enumerate(exemptions):
        exemption_count += 1
        if not isinstance(ex, dict):
            fail(f"{mpath.name}: hygiene_exemptions[{idx}] is not a mapping")
            continue
        artifact_path_str = (ex.get("artifact_path") or "").strip()
        artifact_sha256 = normalize_sha(ex.get("artifact_sha256") or "")
        receipt_ref = (ex.get("receipt_path_or_item_id") or "").strip()
        gate_rule = (ex.get("gate_rule") or "").strip()
        reason = (ex.get("reason") or "").strip()
        disposition = (ex.get("final_approval_disposition") or "").strip()

        # Defense in depth: even though the schema forbids these, recheck
        # so this script alone catches the failure even when verify-schema
        # is skipped or run separately.
        if any(ch in artifact_path_str for ch in "*?"):
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].artifact_path "
                f"contains glob metacharacters ({artifact_path_str!r}); "
                f"exemptions must name exactly one file."
            )
            continue
        if artifact_path_str.endswith("/"):
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].artifact_path "
                f"is a directory ({artifact_path_str!r}); exemptions must "
                f"name exactly one file."
            )
            continue
        if gate_rule in {"*", ""}:
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].gate_rule wildcard "
                f"or empty ({gate_rule!r}); exemptions must name exactly "
                f"one rule from the closed enum."
            )
            continue
        if not reason or not disposition:
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}] missing reason or "
                f"final_approval_disposition"
            )
            continue
        if not artifact_sha256:
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].artifact_sha256 "
                f"missing or unparseable"
            )
            continue
        resolved = resolve_relative(artifact_path_str, mpath)
        if not resolved.is_file():
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].artifact_path "
                f"does not exist on disk: {resolved}"
            )
            continue
        actual_sha = file_sha256(resolved)
        if actual_sha != artifact_sha256:
            fail(
                f"{mpath.name}: hygiene_exemptions[{idx}].artifact_sha256 "
                f"({artifact_sha256!r}) does not match bytes on disk at "
                f"{resolved} ({actual_sha!r}); the receipt-pinned "
                f"artifact has drifted — redispatch or supersede instead "
                f"of carrying the exemption."
            )
            continue
        if not receipt_pinned(artifact_path_str, receipt_ref, artifact_sha256, manifest, mpath):
            continue
        ok_count += 1

for f in failures:
    print(f, file=sys.stderr)

if failures:
    sys.exit(1)

if exemption_count == 0:
    print(
        f"verify-hygiene-exemptions: OK (no hygiene_exemptions declared across "
        f"{len(manifests)} manifests)"
    )
else:
    print(
        f"verify-hygiene-exemptions: OK ({ok_count}/{exemption_count} exemptions "
        f"validated across {manifests_with_exemptions} manifest(s))"
    )
PY
