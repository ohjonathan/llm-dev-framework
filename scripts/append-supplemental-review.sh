#!/usr/bin/env bash
# append-supplemental-review.sh — v1.11.0 (issue #64 item 7)
#
# Append one SUPPLEMENTAL same-provider review entry to a schema_version 4
# lifecycle receipt inventory's `supplemental_reviews[]` array (e.g., the
# orchestrator's claude-sonnet variant reviewing a claude-opus-authored
# artifact). Supplemental entries are NEVER strict-P3 receipts: they never
# satisfy expected (phase, role, family) tuples, never count in family-
# cardinality math, and always carry the defensive constant
# `counts_toward_strict_p3: false`.
#
# Evidence derivation is dispatch-anchored: the entry is built from the
# dispatch-result row matching --capture-id plus its sibling dispatch-intent
# file, and every recorded sha256 is RECOMPUTED from the real bytes on disk
# ('no fabricated hashes' doctrine — a hash this tool cannot recompute is a
# refusal, not a copy). The output artifact must be F35 verdict-shaped
# (scripts/_lib/verdict_shape.py; gemini-family artifacts get the same
# require-h1 + fence-strip pairing the dispatch wrapper applies).
#
# Same-provider enforcement replicates verify-lifecycle.sh same_provider():
# ADR 0007 §4 vendor equivalence classes over the first hyphen-delimited
# family stem (codex/gpt → openai, claude → anthropic, gemini → google;
# unknown stems compare literally). A cross-provider review is regular
# receipt evidence; record it as a receipt, not supplemental.
#
# Inventory contract:
#   - absent inventory      → refusal (run your first strict receipt append
#                             first; receipts requires minItems 1 and this
#                             tool will not fabricate one)
#   - schema_version 1-3    → refusal with upgrade instructions (stamp
#                             schema_version: 4 after confirming bundle
#                             >= v1.11.0); never silently rewritten
#   - schema_version 4      → append under the same PID-file lock protocol
#                             as the dispatch wrapper's receipt append
#
# After a successful append the written inventory is re-validated against
# manifest/lifecycle-receipt-inventory.schema.yaml when check-jsonschema is
# available (warn-only when the validator is missing).
#
# Exit codes: 0 appended, 1 refusal (named), 2 missing deps / usage /
# unreadable manifest.

set -euo pipefail

usage() {
  cat <<'USAGE'
usage: append-supplemental-review.sh --inventory <path> --manifest <path> --result <dispatch-result.yaml> --capture-id <id> --provider-overlap-basis <family> --rationale <text> [--manifest-ref <id>] [--round <n>]

Appends one supplemental same-provider review entry (counts_toward_strict_p3:
false) to a schema_version 4 lifecycle receipt inventory, deriving all
fields and recomputing all hashes from the dispatch-result row matching
--capture-id. Refuses cross-provider passes: a cross-provider review is
regular receipt evidence; record it as a receipt, not supplemental.
USAGE
}

inventory=""
manifest=""
result_file=""
capture_id=""
overlap_basis=""
rationale=""
manifest_ref=""
round_override=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --inventory)              shift; inventory="${1:-}" ;;
    --manifest)               shift; manifest="${1:-}" ;;
    --result)                 shift; result_file="${1:-}" ;;
    --capture-id)             shift; capture_id="${1:-}" ;;
    --provider-overlap-basis) shift; overlap_basis="${1:-}" ;;
    --rationale)              shift; rationale="${1:-}" ;;
    --manifest-ref)           shift; manifest_ref="${1:-}" ;;
    --round)                  shift; round_override="${1:-}" ;;
    -h|--help)                usage; exit 0 ;;
    *)
      echo "append-supplemental-review: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
  shift || true
done

missing_args=()
[[ -z "$inventory" ]]     && missing_args+=("--inventory")
[[ -z "$manifest" ]]      && missing_args+=("--manifest")
[[ -z "$result_file" ]]   && missing_args+=("--result")
[[ -z "$capture_id" ]]    && missing_args+=("--capture-id")
[[ -z "$overlap_basis" ]] && missing_args+=("--provider-overlap-basis")
[[ -z "$rationale" ]]     && missing_args+=("--rationale")
if (( ${#missing_args[@]} > 0 )); then
  echo "append-supplemental-review: missing required argument(s): ${missing_args[*]}" >&2
  usage >&2
  exit 2
fi
if [[ -n "$round_override" && ! "$round_override" =~ ^[1-9][0-9]*$ ]]; then
  echo "append-supplemental-review: --round must be a positive integer (got: $round_override)" >&2
  exit 2
fi

# ---- dependency + readability gates (exit 2, repo soft-skip convention) ---

if ! command -v python3 >/dev/null 2>&1; then
  echo "append-supplemental-review: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "append-supplemental-review: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi
if [[ ! -r "$manifest" ]]; then
  echo "append-supplemental-review: cannot read manifest: $manifest" >&2
  exit 2
fi
if [[ ! -r "$result_file" ]]; then
  echo "append-supplemental-review: cannot read --result dispatch-result file: $result_file" >&2
  exit 2
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
schema_file="$bundle/manifest/lifecycle-receipt-inventory.schema.yaml"

# Inventory absence is a named refusal, not a deps problem: the receipts
# array requires minItems 1, so an inventory must be born from a real
# strict receipt append — this tool never fabricates one.
if [[ ! -f "$inventory" ]]; then
  echo "append-supplemental-review: refusing — inventory-missing: $inventory does not exist." >&2
  echo "    Run your first strict receipt append first (scripts/dispatch-family-review.sh --append-receipt)." >&2
  echo "    The inventory schema requires receipts minItems 1; supplemental entries never create an inventory." >&2
  exit 1
fi
if [[ ! -r "$inventory" ]]; then
  echo "append-supplemental-review: refusing — inventory-unreadable: cannot read $inventory" >&2
  exit 1
fi

# ---- inventory lock (same PID-file protocol as the wrapper receipt append)

inventory_lock="$inventory.lock"
acquire_inv_lock() {
  local attempts=50
  while (( attempts > 0 )); do
    if ( set -C; echo "$$" > "$inventory_lock" ) 2>/dev/null; then
      return 0
    fi
    local owner
    owner="$(cat "$inventory_lock" 2>/dev/null || true)"
    if [[ -n "$owner" ]] && ! kill -0 "$owner" 2>/dev/null; then
      rm -f "$inventory_lock"
    fi
    sleep 0.1
    (( attempts -= 1 ))
  done
  return 1
}
if ! acquire_inv_lock; then
  echo "append-supplemental-review: could not acquire receipt-inventory lock on $inventory_lock" >&2
  exit 1
fi
trap 'rm -f "$inventory_lock"' EXIT

# ---- derive, validate, append (single atomic read-modify-write) ----------

rc=0
python3 - \
  "$bundle" \
  "$inventory" \
  "$manifest" \
  "$result_file" \
  "$capture_id" \
  "$overlap_basis" \
  "$rationale" \
  "$manifest_ref" \
  "$round_override" \
<<'PY' || rc=$?
import hashlib
import os
import re
import sys
from pathlib import Path

import yaml

(_script, bundle, inventory_path, manifest_path, result_path,
 capture_id, overlap_basis, rationale, manifest_ref,
 round_override) = sys.argv

import importlib.util as _ilu  # noqa: E402


def _load_lib_module(_lib_dir, _name):
    # v1.12.0 P1 import-shadow remediation (external review): load
    # shared _lib modules by ABSOLUTE PATH under the verified bundle —
    # never via sys.path — so a copied script with a missing _lib and
    # ambient shim modules cannot shadow a safety predicate. A missing
    # module is a HARD fail (fail-closed even under verify-all's
    # exit-2-is-skip semantics), not a silent fall-through. This
    # bootstrap loader is the one piece deliberately replicated across
    # _lib consumers: it protects the single-sourced modules and cannot
    # itself live in _lib without the shadowing risk it prevents.
    _p = os.path.join(str(_lib_dir), _name + ".py")
    if not os.path.isfile(_p):
        sys.exit(
            "append-supplemental-review: framework _lib module missing: " + _p
            + " — refusing to import from elsewhere (check framework_path)"
        )
    _spec = _ilu.spec_from_file_location("_llmdev_lib_" + _name, _p)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    return _mod


_lib_dir = str(Path(bundle) / "scripts" / "_lib")
classify_verdict_shape = _load_lib_module(_lib_dir, "verdict_shape").classify_verdict_shape

TOOL = "append-supplemental-review"


def refuse(name, *lines):
    print(f"{TOOL}: refusing — {name}: {lines[0]}", file=sys.stderr)
    for line in lines[1:]:
        print(f"    {line}", file=sys.stderr)
    sys.exit(1)


def load_yaml(path, label):
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as exc:
        refuse(f"{label}-unparseable", f"{path} did not parse as YAML: {exc.__class__.__name__}")
    except OSError as exc:
        refuse(f"{label}-unreadable", f"{path}: {exc}")


# --- same-provider semantics (ADR 0007 §4): shared _lib module
# (v1.12.0 D.4 — the board found this fourth copy after the slice
# claimed single-sourcing; replicated-from comments are exactly the
# drift pattern the module exists to end).
_pe = _load_lib_module(_lib_dir, "provider_equivalence")  # noqa: E402
provider_of = _pe.provider_of
same_provider = _pe.same_provider
_equivalence_class = _pe.equivalence_class


def detect_repo_root(anchor):
    """Walk up from `anchor` until a directory looks like a repo root
    (contains .git, manifest/, or scripts/) — same bounded walk as
    scripts/verify-lifecycle.sh detect_repo_root()."""
    cur = Path(anchor).resolve()
    for _ in range(8):
        for marker in (".git", "manifest", "scripts"):
            if (cur / marker).exists():
                return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return Path(anchor).resolve()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_sha_prefix(s):
    s = (s or "").strip()
    return s[7:] if s.startswith("sha256:") else s


result_path = Path(result_path).resolve()
repo_root = detect_repo_root(result_path.parent)


def resolve_repo_relative(value):
    p = Path(value)
    if p.is_absolute():
        return p
    candidate = repo_root / p
    if candidate.exists():
        return candidate
    # Fall back to the result file's directory (fixture layouts).
    sibling = result_path.parent / p
    if sibling.exists():
        return sibling
    return candidate


def rel_to_repo(path):
    return os.path.relpath(os.path.abspath(str(path)), str(repo_root))


# --- manifest --------------------------------------------------------------
manifest_doc = load_yaml(manifest_path, "manifest")
if not isinstance(manifest_doc, dict):
    refuse("manifest-unparseable", f"{manifest_path} is not a YAML mapping")
manifest_id = (manifest_doc.get("id") or "").strip()
if not manifest_id:
    refuse("manifest-id-missing", f"{manifest_path} has no top-level `id`")

# --- dispatch-result row lookup ---------------------------------------------
result_doc = load_yaml(result_path, "dispatch-result")
if not isinstance(result_doc, dict):
    refuse("dispatch-result-unparseable", f"{result_path} is not a YAML mapping")
rows = result_doc.get("results") or []
row = None
for r in rows:
    if isinstance(r, dict) and (r.get("capture_id") or "").strip() == capture_id:
        row = r
        break
if row is None:
    refuse(
        "result-row-not-found",
        f"no dispatch-result row with capture_id {capture_id!r} in {result_path}",
    )
status = (row.get("status") or "").strip()
if status != "completed":
    refuse(
        "result-row-not-completed",
        f"dispatch-result row {capture_id!r} has status {status!r}; supplemental entries attest completed dispatches only",
    )
if row.get("superseded_by_capture_id"):
    refuse(
        "result-row-superseded",
        f"dispatch-result row {capture_id!r} is superseded by capture {row.get('superseded_by_capture_id')!r}; append from the superseding capture instead",
    )

family = (row.get("family") or "").strip()
role = (row.get("role") or "").strip()
if not family:
    refuse("result-row-family-missing", f"dispatch-result row {capture_id!r} has no `family`")
ALLOWED_ROLES = ("peer", "alignment", "adversarial", "product", "verifier")
if role not in ALLOWED_ROLES:
    refuse(
        "result-row-role-invalid",
        f"dispatch-result row role {role!r} is not one of {list(ALLOWED_ROLES)}",
    )

# --- same-provider enforcement (refuse cross-provider) ----------------------
if not same_provider(family, overlap_basis):
    refuse(
        "supplemental-not-same-provider",
        f"family {family!r} (provider class "
        f"{_equivalence_class(provider_of(family))!r}) does not share a provider with "
        f"--provider-overlap-basis {overlap_basis!r} (provider class "
        f"{_equivalence_class(provider_of(overlap_basis))!r}).",
        "a cross-provider review is regular receipt evidence; record it as a receipt, not supplemental",
    )

# --- evidence files on disk: recompute every hash ('no fabricated hashes') --
artifact_rel = (row.get("artifact_path") or "").strip()
transcript_rel = (row.get("raw_output_path") or "").strip()
prompt_rel = (row.get("prompt_path") or "").strip()
if not artifact_rel:
    refuse("result-row-artifact-missing", f"dispatch-result row {capture_id!r} has no `artifact_path`")
if not transcript_rel:
    refuse("result-row-transcript-missing", f"dispatch-result row {capture_id!r} has no `raw_output_path`")

artifact_abs = resolve_repo_relative(artifact_rel)
if not artifact_abs.is_file():
    refuse(
        "artifact-file-missing",
        f"output artifact {artifact_rel} not found on disk (resolved: {artifact_abs}).",
        "No fabricated hashes: this tool only records sha256 values it recomputed from real bytes.",
    )
transcript_abs = resolve_repo_relative(transcript_rel)
if not transcript_abs.is_file():
    refuse(
        "transcript-file-missing",
        f"transcript {transcript_rel} not found on disk (resolved: {transcript_abs}).",
        "No fabricated hashes: supplemental entries must point at real capture files.",
    )

artifact_sha = sha256_file(artifact_abs)
recorded_artifact_sha = strip_sha_prefix(row.get("artifact_sha256"))
if recorded_artifact_sha and artifact_sha != recorded_artifact_sha:
    refuse(
        "artifact-hash-drift",
        f"recomputed sha256({artifact_rel}) = {artifact_sha} does not match the dispatch-result row's artifact_sha256 = {recorded_artifact_sha}.",
        "The bytes on disk are no longer the dispatched evidence; redispatch or restore the original artifact.",
    )

prompt_sha = ""
if prompt_rel:
    prompt_abs = resolve_repo_relative(prompt_rel)
    if prompt_abs.is_file():
        prompt_sha = sha256_file(prompt_abs)
        recorded_prompt_sha = strip_sha_prefix(row.get("prompt_sha256"))
        if recorded_prompt_sha and prompt_sha != recorded_prompt_sha:
            refuse(
                "prompt-hash-drift",
                f"recomputed sha256({prompt_rel}) = {prompt_sha} does not match the dispatch-result row's prompt_sha256 = {recorded_prompt_sha}.",
                "Prompt captures are immutable evidence; restore the original capture.",
            )
    else:
        print(
            f"{TOOL}: WARN — prompt capture {prompt_rel} not found on disk; "
            "omitting optional prompt_sha256 (hashes are never copied uncomputed)",
            file=sys.stderr,
        )

# --- F35 shape gate (same require-h1 + fence-strip pairing as the wrapper
# applies to gemini-family artifacts; non-gemini artifacts classify as-is) ---
text = artifact_abs.read_text(encoding="utf-8", errors="replace")
require_h1 = provider_of(family) == "gemini"
if require_h1:
    bt = chr(96)
    text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
shape = classify_verdict_shape(text, require_h1=require_h1)
if shape["shape"] != "verdict_shaped":
    refuse(
        "shape-invalid",
        f"output artifact {artifact_rel} is not F35 verdict-shaped; missing:",
        *[f"- {m}" for m in shape["missing"]],
        "Supplemental entries attest verdict-shaped evidence only; fix the artifact and re-dispatch.",
    )
frontmatter = shape["frontmatter"] or {}

phase = str(frontmatter.get("phase") or "").strip()
ALLOWED_PHASES = ("B.1", "B.2", "D.2", "D.5")
if phase not in ALLOWED_PHASES:
    refuse(
        "phase-invalid",
        f"artifact frontmatter phase {phase!r} is not one of {list(ALLOWED_PHASES)}",
    )
fm_role = str(frontmatter.get("role") or "").strip()
fm_family = str(frontmatter.get("family") or "").strip()
fm_deliverable = str(frontmatter.get("deliverable_id") or "").strip()
if fm_role != role:
    refuse(
        "frontmatter-role-mismatch",
        f"artifact frontmatter role {fm_role!r} disagrees with dispatch-result row role {role!r}",
    )
if fm_family != family:
    refuse(
        "frontmatter-family-mismatch",
        f"artifact frontmatter family {fm_family!r} disagrees with dispatch-result row family {family!r}",
    )
if fm_deliverable != manifest_id:
    refuse(
        "deliverable-id-mismatch",
        f"artifact frontmatter deliverable_id {fm_deliverable!r} does not match manifest id {manifest_id!r}",
    )

# --- sibling dispatch-intent file -------------------------------------------
result_name = result_path.name
if "dispatch-result" not in result_name:
    refuse(
        "intent-path-underivable",
        f"--result file name {result_name!r} does not contain 'dispatch-result'; cannot derive the sibling dispatch-intent path",
    )
intent_path = result_path.parent / result_name.replace("dispatch-result", "dispatch-intent")
if not intent_path.is_file():
    refuse(
        "intent-file-missing",
        f"sibling dispatch-intent file not found: {intent_path}",
        "Supplemental entries are dispatch-anchored; the originating intent must exist on disk.",
    )
intent_doc = load_yaml(intent_path, "dispatch-intent")
dispatch_id = (row.get("dispatch_id") or "").strip()
intent_entry = None
for d in (intent_doc.get("dispatches") or []) if isinstance(intent_doc, dict) else []:
    if isinstance(d, dict) and (d.get("dispatch_id") or "").strip() == dispatch_id:
        intent_entry = d
        break
if intent_entry is None:
    refuse(
        "intent-entry-missing",
        f"no dispatches[] entry with dispatch_id {dispatch_id!r} in {intent_path}",
    )
template_id = str(intent_entry.get("template_id") or "").strip()
template_version = str(intent_entry.get("template_version") or "").strip()

# --- provider: ADR 0007 §4 vendor identity of the family stem (matches the
# v4 schema's field description, e.g. claude-sonnet → anthropic) -------------
provider = _equivalence_class(provider_of(family))

try:
    round_n = int(round_override) if round_override else int(row.get("round") or 1)
except (TypeError, ValueError):
    round_n = 1

# --- manifest back-reference validation -------------------------------------
if manifest_ref:
    declared = manifest_doc.get("supplemental_reviews") or []
    match = None
    for item in declared:
        if isinstance(item, dict) and (item.get("id") or "").strip() == manifest_ref:
            match = item
            break
    if match is None:
        refuse(
            "manifest-ref-unknown",
            f"--manifest-ref {manifest_ref!r} does not resolve to any manifest supplemental_reviews[].id in {manifest_path}",
        )
    for key, actual in (
        ("phase", phase),
        ("role", role),
        ("family", family),
        ("provider_overlap_basis", overlap_basis),
    ):
        declared_val = str(match.get(key) or "").strip()
        if declared_val and declared_val != actual:
            refuse(
                "manifest-ref-mismatch",
                f"manifest supplemental_reviews[{manifest_ref!r}].{key} = {declared_val!r} disagrees with the derived value {actual!r}",
            )

# --- inventory load + version gating ----------------------------------------
inv_doc = load_yaml(inventory_path, "inventory")
if not isinstance(inv_doc, dict):
    refuse("inventory-unparseable", f"{inventory_path} is not a YAML mapping")
schema_version = inv_doc.get("schema_version")
if schema_version in (1, 2, 3):
    refuse(
        "inventory-schema-version-upgrade-required",
        f"{inventory_path} has schema_version: {schema_version}; supplemental_reviews[] is forbidden under v1-v3.",
        "Upgrade path: stamp schema_version: 4 after confirming bundle >= v1.11.0.",
        "This tool never rewrites schema_version silently.",
    )
if schema_version != 4:
    refuse(
        "inventory-schema-version-invalid",
        f"{inventory_path} has schema_version: {schema_version!r} (expected 4)",
    )
inv_deliverable = (inv_doc.get("deliverable_id") or "").strip()
if inv_deliverable != manifest_id:
    refuse(
        "deliverable-id-mismatch",
        f"inventory deliverable_id {inv_deliverable!r} does not match manifest id {manifest_id!r}",
    )
receipts = inv_doc.get("receipts") or []
if not isinstance(receipts, list) or not receipts:
    refuse(
        "inventory-receipts-empty",
        f"{inventory_path} has no receipts; run your first strict receipt append (scripts/dispatch-family-review.sh --append-receipt) first.",
        "The inventory schema requires receipts minItems 1; supplemental entries never substitute for it.",
    )

supplemental = inv_doc.get("supplemental_reviews") or []
if not isinstance(supplemental, list):
    refuse("inventory-supplemental-not-a-list", f"{inventory_path} supplemental_reviews is not a list")

supplemental_id = f"{manifest_id}-{phase}-{family}-{role}-supplemental-r{round_n}"
for existing in supplemental:
    if not isinstance(existing, dict):
        continue
    if (existing.get("supplemental_id") or "").strip() == supplemental_id:
        refuse(
            "supplemental-duplicate",
            f"supplemental_id {supplemental_id!r} already exists in {inventory_path}; pass --round <n> to bump",
        )
    if (existing.get("capture_id") or "").strip() == capture_id:
        refuse(
            "supplemental-duplicate-capture",
            f"capture_id {capture_id!r} is already attested by supplemental entry {existing.get('supplemental_id')!r}",
        )

entry = {
    "supplemental_id": supplemental_id,
    "phase": phase,
    "role": role,
    "family": family,
    "provider": provider,
    "provider_overlap_basis": overlap_basis,
    "rationale": rationale,
    "round": round_n,
    "run_id": f"{capture_id}-{role}-supplemental",
    "capture_id": capture_id,
    "output_artifact_path": artifact_rel,
    "output_artifact_sha256": artifact_sha,
    "transcript_or_log_path": transcript_rel,
    "dispatch_intent_path": rel_to_repo(intent_path),
    "dispatch_result_path": rel_to_repo(result_path),
    "counts_toward_strict_p3": False,
}
if prompt_sha:
    entry["prompt_sha256"] = prompt_sha
if template_id:
    entry["template_id"] = template_id
if template_version:
    entry["template_version"] = template_version
if manifest_ref:
    entry["manifest_ref"] = manifest_ref

supplemental.append(entry)
inv_doc["supplemental_reviews"] = supplemental

# Atomic write — same F23 idiom as the wrapper receipt append.
tmp = inventory_path + ".tmp"
try:
    os.unlink(tmp)
except FileNotFoundError:
    pass
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
with os.fdopen(fd, "w") as f:
    yaml.safe_dump(inv_doc, f, default_flow_style=False, sort_keys=False)
os.replace(tmp, inventory_path)
print(
    f"{TOOL}: appended supplemental review ({phase}, {role}, {family}) "
    f"to {inventory_path} (counts_toward_strict_p3: false)"
)
PY

rm -f "$inventory_lock"
trap - EXIT

if (( rc != 0 )); then
  exit "$rc"
fi

# ---- post-append schema re-validation (warn-only when validator missing) --

if command -v check-jsonschema >/dev/null 2>&1; then
  if ! check-jsonschema --schemafile "$schema_file" "$inventory"; then
    echo "append-supplemental-review: post-append-schema-validation-failed — $inventory no longer validates against $schema_file" >&2
    echo "    The entry was appended; inspect the inventory before relying on it." >&2
    exit 1
  fi
  echo "append-supplemental-review: post-append schema validation OK ($inventory)"
else
  echo "append-supplemental-review: WARN — check-jsonschema not installed; skipping post-append schema re-validation (pip install check-jsonschema)" >&2
fi

exit 0
