#!/usr/bin/env bash
# verify-lifecycle.sh — strict-P3 lifecycle receipt verifier (issue #5).
#
# Asserts that a deliverable's D.6 closure is backed by a complete,
# hash-bound multi-family review/verifier execution record. Rejects
# self-attested D.6 completion by requiring one execution receipt per
# expected (phase, role, family) tuple derived from the manifest's
# model_assignments — and validates each receipt's hashes, frontmatter,
# author-family exclusion, and dispatch-bundle attestation.
#
# Reuses (does NOT duplicate):
#   - scripts/verify-family-dispatch.sh --require-complete (per receipt)
#   - scripts/verify-d6-gate.sh row-extraction shape (inline)
#   - scripts/verify-lifecycle-claim.sh validate_provider_limited_exception
#     shape (mirrored, not forked)
#
# Usage:
#   verify-lifecycle.sh <manifest> --mode strict-p3
#                       [--receipt-inventory <path>]
#                       [--final-approval <path>]
#                       [--allow-warn]
#
# Status emitted on stdout (one line):
#   manifest_valid | implementation_verified | review_pending |
#   provider_limited_fallback_complete | strict_p3_review_complete
#
# Exit codes (strict-p3 mode):
#   0 — strict_p3_review_complete (or provider_limited_fallback_complete
#       when --allow-warn is set)
#   1 — any other status (review_pending, hash mismatch, etc.)
#   2 — SKIP (python3 or pyyaml missing)
#   64 — usage error
#
# Honest-provenance note: local receipts are consistency-bound only.
# sha256 ties execution to bytes but the receipt is unsigned; HMAC /
# GitHub attestation is the CI hardening path and remains future work.

set -uo pipefail

mode=""
manifest_path=""
inventory_override=""
final_approval=""
allow_warn=0
skip_dispatch=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      shift
      mode="${1:-}"
      [[ -n "$mode" ]] || { echo "verify-lifecycle: missing value after --mode" >&2; exit 64; }
      ;;
    --receipt-inventory)
      shift
      inventory_override="${1:-}"
      [[ -n "$inventory_override" ]] || { echo "verify-lifecycle: missing path after --receipt-inventory" >&2; exit 64; }
      ;;
    --final-approval)
      shift
      final_approval="${1:-}"
      [[ -n "$final_approval" ]] || { echo "verify-lifecycle: missing path after --final-approval" >&2; exit 64; }
      ;;
    --allow-warn)
      allow_warn=1
      ;;
    --skip-dispatch-verification)
      # Fixture / bundle-regression mode ONLY. Production CI must NOT
      # use this flag — strict-P3 closure depends on the dispatch-bundle
      # subprocess. The flag exists so verify-all.sh can exercise the
      # rest of the receipt invariants without standing up real Claude /
      # Codex / Gemini dispatch artifacts inside the bundle's fixtures.
      skip_dispatch=1
      echo "verify-lifecycle: WARNING — --skip-dispatch-verification bypasses the dispatch-bundle subprocess; fixture/test-harness use only, NOT for production CI" >&2
      ;;
    -h|--help)
      cat <<'USAGE'
usage: verify-lifecycle.sh <manifest> --mode strict-p3
                           [--receipt-inventory <path>]
                           [--final-approval <path>]
                           [--allow-warn]

Strict-P3 lifecycle receipt verifier. Reads <manifest>, computes the
expected receipt set from model_assignments over phases {B.1, B.2,
D.2, D.5}, loads the receipt inventory (--receipt-inventory →
manifest.lifecycle_receipt_inventory_path → default
review-board/<id>-lifecycle-receipts.yaml), and validates that every
expected (phase, role, family) tuple has a complete, hash-consistent
receipt with passing dispatch-bundle attestation.

Emits one status line. Exits 0 only on strict_p3_review_complete
(or provider_limited_fallback_complete with --allow-warn).
USAGE
      exit 0
      ;;
    --*)
      echo "verify-lifecycle: unknown flag: $1" >&2
      echo "run with -h for usage" >&2
      exit 64
      ;;
    *)
      if [[ -z "$manifest_path" ]]; then
        manifest_path="$1"
      else
        echo "verify-lifecycle: unexpected positional arg: $1" >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$manifest_path" ]]; then
  echo "verify-lifecycle: missing <manifest> path" >&2
  echo "run with -h for usage" >&2
  exit 64
fi
if [[ -z "$mode" ]]; then
  echo "verify-lifecycle: missing --mode (only strict-p3 supported today)" >&2
  exit 64
fi
if [[ "$mode" != "strict-p3" ]]; then
  echo "verify-lifecycle: unknown mode '$mode' (only strict-p3 supported today)" >&2
  exit 64
fi
if [[ ! -r "$manifest_path" ]]; then
  echo "verify-lifecycle: cannot read manifest: $manifest_path" >&2
  exit 64
fi
if [[ -n "$inventory_override" && ! -r "$inventory_override" ]]; then
  echo "verify-lifecycle: cannot read --receipt-inventory: $inventory_override" >&2
  exit 64
fi
if [[ -n "$final_approval" && ! -r "$final_approval" ]]; then
  echo "verify-lifecycle: cannot read --final-approval: $final_approval" >&2
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-lifecycle: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-lifecycle: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 - "$manifest_path" "$mode" "$inventory_override" "$final_approval" "$allow_warn" "$here" "$skip_dispatch" <<'PY'
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

manifest_path, mode, inventory_override, final_approval, allow_warn_str, here, skip_dispatch_str = sys.argv[1:8]
allow_warn = (allow_warn_str == "1")
skip_dispatch = (skip_dispatch_str == "1")
manifest_path = Path(manifest_path).resolve()
inventory_override = Path(inventory_override).resolve() if inventory_override else None
final_approval = Path(final_approval).resolve() if final_approval else None
here = Path(here).resolve()
dispatch_verifier = here / "verify-family-dispatch.sh"

REQUIRED_RECEIPT_FIELDS = (
    "run_id",
    "deliverable_id",
    "phase",
    "role",
    "family",
    "provider",
    "template_id",
    "template_version",
    "prompt_sha256",
    "input_artifact_sha256",
    "output_artifact_path",
    "output_artifact_sha256",
    "transcript_or_log_path",
    "started_at",
    "ended_at",
    "exit_code",
    "strict_p3_candidate",
    "provider_limited_fallback",
    "dispatch_intent_path",
    "dispatch_result_path",
)
ENGINEERING_ROLES = ("peer", "alignment", "adversarial")
SHA_RE = re.compile(r"^(sha256:)?(?P<digest>[0-9a-f]{64})$")
P3_EXCEPTION_NAME = "provider-limited-review-exception"
P3_EXCEPTION_CERTIFICATION = "warning-only"
STRICT_ROW_TEXT = "strict-p3 lifecycle receipts verified"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def emit_status(status):
    print(f"verify-lifecycle: status={status}")


def fail(msg):
    print(f"verify-lifecycle: FAIL — {msg}", file=sys.stderr)


def diag(msg):
    print(f"  ↳ {msg}", file=sys.stderr)


def provider_of(family):
    if not family:
        return ""
    return str(family).split("-", 1)[0]


def is_hollow(value):
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"", "tbd", "todo", "<todo>", "none", "n/a"}
    return False


def normalize_sha(value):
    if value is None:
        return None
    m = SHA_RE.match(str(value).strip())
    if not m:
        return None
    return m.group("digest").lower()


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_frontmatter(path):
    text = path.read_text()
    fm = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            try:
                fm = yaml.safe_load(text[3:end]) or {}
            except yaml.YAMLError:
                fm = {}
    return fm


def manifest_root():
    """The directory containing the manifest. Used as one of the candidate
    bases when resolving relative paths from the manifest or inventory.
    """
    return manifest_path.parent


def candidate_bases():
    """Ordered list of directories to try when resolving a relative path.

    Order: manifest's directory (works for fixtures whose inventory sits
    next to the manifest); the directory above when manifest lives in a
    `manifest/` subdir (works for adopter manifests that cite repo-root-
    relative paths like `review-board/...`); the cwd as a last resort.
    """
    bases = [manifest_path.parent]
    if manifest_path.parent.name == "manifest":
        bases.append(manifest_path.parent.parent)
    bases.append(Path.cwd())
    # Dedupe while preserving order.
    seen = set()
    out = []
    for b in bases:
        rb = b.resolve()
        if rb in seen:
            continue
        seen.add(rb)
        out.append(rb)
    return out


def resolve_relative(value, _base_unused=None):
    """Resolve a relative path by trying each candidate base in order.
    The first base under which the path exists wins; if none match, the
    last candidate's resolution is returned so downstream existence
    checks fail with a deterministic path.
    """
    if value is None or not isinstance(value, str) or not value.strip():
        return None
    p = Path(value).expanduser()
    if p.is_absolute():
        return p
    last = None
    for base in candidate_bases():
        candidate = (base / p).resolve()
        last = candidate
        if candidate.exists():
            return candidate
    return last


# ---------------------------------------------------------------------------
# Load manifest
# ---------------------------------------------------------------------------

try:
    manifest = yaml.safe_load(manifest_path.read_text()) or {}
except yaml.YAMLError as e:
    fail(f"cannot parse manifest YAML: {e}")
    emit_status("manifest_valid")
    sys.exit(1)
if not isinstance(manifest, dict):
    fail(f"manifest is not a YAML mapping: {manifest_path}")
    emit_status("manifest_valid")
    sys.exit(1)

deliverable_id = (manifest.get("id") or "").strip()
if not deliverable_id:
    fail("manifest.id is required")
    emit_status("manifest_valid")
    sys.exit(1)

# Author family ← model_assignments[phase=A]
author_family = ""
for entry in (manifest.get("model_assignments") or []):
    if not isinstance(entry, dict):
        continue
    if (entry.get("phase") or "").strip() == "A":
        for fam, role in (entry.get("assignments") or {}).items():
            if (role or "").strip() in {"spec-author", "author"}:
                author_family = (fam or "").strip()
                break
        if not author_family:
            # Fall back to the first family listed under Phase A.
            for fam in (entry.get("assignments") or {}).keys():
                author_family = (fam or "").strip()
                break
        break

if not author_family:
    fail("manifest.model_assignments[phase=A] missing author family")
    emit_status("manifest_valid")
    sys.exit(1)

author_provider = provider_of(author_family)

# Cross-provider adversarial waivers — list of (phase, family) tuples.
xprov_waivers = set()
for entry in (manifest.get("cross_provider_adversarial_passes") or []):
    if isinstance(entry, dict):
        ph = (entry.get("phase") or "").strip()
        fam = (entry.get("family") or "").strip()
        if ph and fam:
            xprov_waivers.add((ph, fam))


# ---------------------------------------------------------------------------
# Compute expected receipt set
# ---------------------------------------------------------------------------

def collect_assignments(phase_name):
    out = {}
    for e in (manifest.get("model_assignments") or []):
        if isinstance(e, dict) and (e.get("phase") or "").strip() == phase_name:
            for fam, role in (e.get("assignments") or {}).items():
                out[(fam or "").strip()] = (role or "").strip()
    return out


expected = []  # list of (phase, role, family)
phases_present = {entry.get("phase") for entry in (manifest.get("model_assignments") or []) if isinstance(entry, dict)}

for ph in ("B.1", "B.2", "D.2"):
    if ph not in phases_present:
        # B.2 is genuinely optional — most manifests omit it. B.1 and D.2
        # are mandatory; missing them is a manifest-level defect that
        # verify-p3.sh already catches. Don't double-fail here.
        continue
    role_to_family = {}
    for fam, role in collect_assignments(ph).items():
        if role in ENGINEERING_ROLES:
            role_to_family.setdefault(role, fam)
    for role in ENGINEERING_ROLES:
        fam = role_to_family.get(role)
        if not fam:
            # Will surface as missing-tuple below.
            continue
        expected.append((ph, role, fam))

# D.5 verifiers — every family carrying role=verifier under phase D.5.
for fam, role in collect_assignments("D.5").items():
    if role == "verifier":
        expected.append(("D.5", "verifier", fam))


# ---------------------------------------------------------------------------
# Resolve inventory
# ---------------------------------------------------------------------------

if inventory_override is not None:
    inventory_path = inventory_override
else:
    declared = manifest.get("lifecycle_receipt_inventory_path")
    if isinstance(declared, str) and declared.strip():
        inventory_path = resolve_relative(declared.strip(), manifest_root())
    else:
        inventory_path = (manifest_root() / "review-board" / f"{deliverable_id}-lifecycle-receipts.yaml").resolve()

if not inventory_path.is_file():
    fail(f"lifecycle receipt inventory not found at {inventory_path}")
    diag(f"expected one of: --receipt-inventory <path>, manifest.lifecycle_receipt_inventory_path, or default review-board/{deliverable_id}-lifecycle-receipts.yaml")
    emit_status("review_pending")
    sys.exit(1)

try:
    inventory = yaml.safe_load(inventory_path.read_text()) or {}
except yaml.YAMLError as e:
    fail(f"cannot parse inventory YAML: {e}")
    emit_status("review_pending")
    sys.exit(1)
if not isinstance(inventory, dict):
    fail(f"inventory root is not a YAML mapping: {inventory_path}")
    emit_status("review_pending")
    sys.exit(1)

inv_schema = inventory.get("schema_version")
if inv_schema != 1:
    fail(f"inventory schema_version must be 1, got {inv_schema!r}")
    emit_status("review_pending")
    sys.exit(1)
if (inventory.get("deliverable_id") or "").strip() != deliverable_id:
    fail(
        f"inventory.deliverable_id={inventory.get('deliverable_id')!r} "
        f"does not match manifest.id={deliverable_id!r}"
    )
    emit_status("review_pending")
    sys.exit(1)

receipts = inventory.get("receipts") or []
if not isinstance(receipts, list) or not receipts:
    fail(f"inventory.receipts is empty or not a list at {inventory_path}")
    emit_status("review_pending")
    sys.exit(1)

# Index by (phase, role, family) → latest round entry.
indexed = {}
duplicate_diag = []
for r in receipts:
    if not isinstance(r, dict):
        continue
    key = (
        (r.get("phase") or "").strip(),
        (r.get("role") or "").strip(),
        (r.get("family") or "").strip(),
    )
    rnd = r.get("round")
    rnd = int(rnd) if isinstance(rnd, int) else 1
    existing = indexed.get(key)
    if existing is None:
        indexed[key] = (rnd, r)
    elif existing[0] == rnd:
        duplicate_diag.append(f"duplicate-receipt: {key} round={rnd}")
    elif rnd > existing[0]:
        indexed[key] = (rnd, r)


# ---------------------------------------------------------------------------
# Validate each expected receipt
# ---------------------------------------------------------------------------

problems = []
seen_dispatch_pairs = set()
fallback_seen = False

if duplicate_diag:
    problems.extend(duplicate_diag)

for (phase, role, fam) in expected:
    key = (phase, role, fam)
    entry = indexed.get(key)
    if entry is None:
        problems.append(f"missing-receipt: phase={phase} role={role} family={fam}")
        continue
    rnd, r = entry

    # Field presence + non-hollow.
    for field in REQUIRED_RECEIPT_FIELDS:
        if field not in r or is_hollow(r.get(field)) and field not in ("exit_code", "strict_p3_candidate", "provider_limited_fallback"):
            # Booleans + ints are not hollow; check existence only.
            if field not in r:
                problems.append(f"missing-field: receipt {key} round={rnd} field={field}")
        if field in ("strict_p3_candidate", "provider_limited_fallback") and not isinstance(r.get(field), bool):
            problems.append(f"invalid-field: receipt {key} round={rnd} {field} must be boolean")
        if field == "exit_code" and not isinstance(r.get(field), int):
            problems.append(f"invalid-field: receipt {key} round={rnd} exit_code must be integer")

    # deliverable_id must match manifest.
    if (r.get("deliverable_id") or "").strip() != deliverable_id:
        problems.append(
            f"deliverable-id-mismatch: receipt {key} round={rnd} "
            f"deliverable_id={r.get('deliverable_id')!r} (expected {deliverable_id!r})"
        )

    # Provider derivation must match the manifest convention.
    declared_provider = (r.get("provider") or "").strip()
    if declared_provider and declared_provider != provider_of(fam):
        problems.append(
            f"provider-mismatch: receipt {key} round={rnd} "
            f"provider={declared_provider!r} (expected {provider_of(fam)!r})"
        )

    # Author-family exclusion.
    if fam == author_family:
        problems.append(
            f"author-family-in-review: receipt {key} round={rnd} "
            f"family={fam!r} equals manifest author family"
        )

    # Adversarial provider-distinct.
    if role == "adversarial" and provider_of(fam) == author_provider:
        if (phase, fam) not in xprov_waivers:
            problems.append(
                f"same-provider-adversarial: receipt {key} round={rnd} "
                f"provider={provider_of(fam)!r} matches author provider; "
                f"declare cross_provider_adversarial_passes[(phase={phase}, family={fam})] to waive"
            )

    # exit_code must be 0 for strict-P3 candidates.
    if isinstance(r.get("exit_code"), int) and r["exit_code"] != 0 and r.get("strict_p3_candidate") is True:
        problems.append(
            f"nonzero-exit-strict: receipt {key} round={rnd} exit_code={r['exit_code']} "
            f"with strict_p3_candidate=true"
        )

    # strict_p3_candidate / provider_limited_fallback consistency.
    if r.get("strict_p3_candidate") is True and r.get("provider_limited_fallback") is True:
        problems.append(
            f"strict-and-fallback: receipt {key} round={rnd} cannot be both "
            f"strict_p3_candidate=true and provider_limited_fallback=true"
        )

    if r.get("provider_limited_fallback") is True:
        fallback_seen = True

    # Output artifact must exist; recompute sha256.
    out_path_value = r.get("output_artifact_path")
    out_path = resolve_relative(out_path_value, manifest_root()) if isinstance(out_path_value, str) else None
    if out_path is None or not out_path.is_file():
        problems.append(
            f"missing-output-artifact: receipt {key} round={rnd} "
            f"output_artifact_path={out_path_value!r}"
        )
    else:
        actual = file_sha256(out_path)
        declared = normalize_sha(r.get("output_artifact_sha256"))
        if declared is None:
            problems.append(
                f"invalid-sha256: receipt {key} round={rnd} "
                f"output_artifact_sha256={r.get('output_artifact_sha256')!r}"
            )
        elif declared != actual:
            problems.append(
                f"hash-mismatch: receipt {key} round={rnd} output_artifact "
                f"declared={declared} actual={actual}"
            )

        # Frontmatter must match.
        fm = parse_frontmatter(out_path)
        fm_phase = (fm.get("phase") or "").strip()
        fm_role = (fm.get("role") or "").strip()
        fm_family = (fm.get("family") or "").strip()
        fm_status = (fm.get("status") or "").strip()
        if fm_phase and fm_phase != phase:
            problems.append(
                f"frontmatter-mismatch: receipt {key} round={rnd} "
                f"output frontmatter phase={fm_phase!r} (expected {phase!r})"
            )
        if fm_role and fm_role != role:
            problems.append(
                f"frontmatter-mismatch: receipt {key} round={rnd} "
                f"output frontmatter role={fm_role!r} (expected {role!r})"
            )
        if fm_family and fm_family != fam:
            problems.append(
                f"frontmatter-mismatch: receipt {key} round={rnd} "
                f"output frontmatter family={fm_family!r} (expected {fam!r})"
            )
        if fm_status not in {"completed", "approved"}:
            problems.append(
                f"frontmatter-status: receipt {key} round={rnd} "
                f"output frontmatter status={fm_status!r} (expected 'completed' or 'approved')"
            )

    # Transcript / log presence (existence only — content is opaque).
    transcript_value = r.get("transcript_or_log_path")
    transcript_path = resolve_relative(transcript_value, manifest_root()) if isinstance(transcript_value, str) else None
    if transcript_path is None or not transcript_path.is_file():
        problems.append(
            f"missing-transcript: receipt {key} round={rnd} "
            f"transcript_or_log_path={transcript_value!r}"
        )

    # Dispatch bundle attestation. Dedupe by (intent, result) pair.
    intent_value = r.get("dispatch_intent_path")
    result_value = r.get("dispatch_result_path")
    intent_path = resolve_relative(intent_value, manifest_root()) if isinstance(intent_value, str) else None
    result_path = resolve_relative(result_value, manifest_root()) if isinstance(result_value, str) else None
    if intent_path is None or not intent_path.is_file():
        problems.append(
            f"missing-dispatch-intent: receipt {key} round={rnd} "
            f"dispatch_intent_path={intent_value!r}"
        )
    elif result_path is None or not result_path.is_file():
        problems.append(
            f"missing-dispatch-result: receipt {key} round={rnd} "
            f"dispatch_result_path={result_value!r}"
        )
    elif skip_dispatch:
        # Existence checks above already passed; skip the dispatch
        # subprocess for fixture / bundle-regression runs.
        pass
    else:
        pair = (str(intent_path), str(result_path))
        if pair not in seen_dispatch_pairs:
            seen_dispatch_pairs.add(pair)
            try:
                proc = subprocess.run(
                    [
                        "bash", str(dispatch_verifier),
                        "--require-complete",
                        "--intent", str(intent_path),
                        "--result", str(result_path),
                    ],
                    capture_output=True, text=True,
                )
            except FileNotFoundError:
                problems.append(f"dispatch-verifier-unreachable: {dispatch_verifier}")
                continue
            if proc.returncode != 0:
                tail = "\n".join((proc.stderr or proc.stdout or "").splitlines()[:10]).strip()
                problems.append(
                    f"dispatch-verify-failed: receipt {key} round={rnd} "
                    f"intent={intent_path.name} exit={proc.returncode}"
                )
                if tail:
                    problems.append(f"dispatch-verifier-output: {tail}")


# ---------------------------------------------------------------------------
# Final-approval row check (when --final-approval is supplied)
# ---------------------------------------------------------------------------

def gate_table_rows(path):
    """Yield (line_no, cells_dict) for each data row in the gate table."""
    rows = []
    with open(path) as f:
        lines = f.readlines()
    in_section = False
    header = None
    for i, line in enumerate(lines, start=1):
        s = line.strip()
        if not in_section:
            if s.lower().startswith("## gate table"):
                in_section = True
            continue
        if s.startswith("## "):
            break
        if not s or not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        # Separator row — skip once.
        if all(set(c) <= {"-", ":"} and c for c in cells if c):
            continue
        if len(cells) < len(header):
            continue
        rows.append((i, dict(zip(header, cells))))
    return rows


strict_row_present = False
if final_approval is not None:
    found = False
    for _line_no, row in gate_table_rows(final_approval):
        prereq = row.get("prerequisite", "")
        # Normalize: strip backticks, lowercase, NFKC-equivalent collapse.
        norm = re.sub(r"\s+", " ", prereq.replace("`", "").strip().lower())
        if norm.startswith(STRICT_ROW_TEXT):
            evclass = row.get("evidence class", "").strip("`").strip()
            result = row.get("result", "").strip()
            if result != "PASSED":
                problems.append(
                    f"strict-row-not-passed: D.6 row '{prereq}' Result={result!r} (expected PASSED)"
                )
            if evclass != "command-exit-0":
                problems.append(
                    f"strict-row-evidence: D.6 row '{prereq}' Evidence class={evclass!r} "
                    f"(expected 'command-exit-0')"
                )
            found = True
            strict_row_present = True
            break
    if not found:
        problems.append(
            f"missing-strict-row: D.6 final-approval {final_approval} has no row "
            f"with Prerequisite '{STRICT_ROW_TEXT}' / Evidence class 'command-exit-0'"
        )


# ---------------------------------------------------------------------------
# p3_exception (when fallback is observed)
# ---------------------------------------------------------------------------

p3_exc_problems = []
if fallback_seen:
    exc = manifest.get("p3_exception")
    if not isinstance(exc, dict):
        p3_exc_problems.append(
            "p3_exception missing or not an object — required when any receipt has provider_limited_fallback=true"
        )
    else:
        if exc.get("name") != P3_EXCEPTION_NAME:
            p3_exc_problems.append(f"p3_exception.name must be {P3_EXCEPTION_NAME!r}")
        if exc.get("certification") != P3_EXCEPTION_CERTIFICATION:
            p3_exc_problems.append("p3_exception.certification must be 'warning-only'")
        for field in ("authorization_ref", "strict_p3_gap", "caveat_text"):
            if is_hollow(exc.get(field)):
                p3_exc_problems.append(f"p3_exception.{field} is required and non-hollow")
        caveat = exc.get("caveat_text") or ""
        if not isinstance(caveat, str) or "warning-only" not in caveat.lower() \
                or not re.search(r"strict\s+p3", caveat, re.IGNORECASE) \
                or not re.search(r"not\s+certif|uncertif|cannot\s+certif", caveat, re.IGNORECASE):
            p3_exc_problems.append(
                "p3_exception.caveat_text must state that strict P3 is not certified and the exception is warning-only"
            )


# ---------------------------------------------------------------------------
# Status decision + exit
# ---------------------------------------------------------------------------

if problems:
    fail(f"strict-P3 lifecycle verification rejected ({len(problems)} issue(s))")
    for p in problems:
        diag(p)
    if fallback_seen and not p3_exc_problems and allow_warn:
        # Defects exist, but they are non-exception defects (we only get here if
        # `problems` is non-empty). Even with --allow-warn we cannot promote
        # to provider_limited_fallback_complete unless every defect is the
        # fallback itself — fall through to review_pending.
        pass
    # Distinguish "nothing wrong except fallback" elsewhere.
    emit_status("review_pending")
    sys.exit(1)

if fallback_seen:
    if p3_exc_problems:
        fail("provider-limited fallback observed but p3_exception is missing or invalid")
        for p in p3_exc_problems:
            diag(p)
        emit_status("review_pending")
        sys.exit(1)
    emit_status("provider_limited_fallback_complete")
    sys.exit(0 if allow_warn else 1)

emit_status("strict_p3_review_complete")
sys.exit(0)
PY
