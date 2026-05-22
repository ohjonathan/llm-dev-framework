#!/usr/bin/env bash
# verify-re-adjudication.sh — v1.8.0 re-adjudication queue verifier
# (issue #10, provider-limited fallback lifecycle mode).
#
# Validates the `re_adjudication_queue[]` block of a v1.8.0 manifest:
#   - every queue id is unique within the queue;
#   - every artifact_under_judgment path exists in the repo;
#   - every blocked_family_ref resolves to a declared
#     harness_blocked_families[].family or
#     harness_blocked_providers[].provider entry;
#   - status closure rules:
#       superseded   → superseding_evidence_path required + must exist
#       accepted-debt → closure_reason required
#       closed        → closure_reason required
#   - dispatch_intent_path / dispatch_result_path (when set) must exist.
#
# Usage:
#   verify-re-adjudication.sh <manifest>
#
# Exits 0 on clean queue (or empty queue / no queue block at all on a
# pre-v1.8.0 manifest); exits 1 on any queue invariant violation;
# exits 2 on SKIP (python3 or pyyaml missing); exits 64 on usage error.
#
# Wired into scripts/verify-all.sh after the v1.6.0 lifecycle fixture
# loop. Adopter manifests with a queue auto-validate.

set -uo pipefail

manifest_path=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      cat <<'USAGE'
usage: verify-re-adjudication.sh <manifest>

Validates v1.8.0 re_adjudication_queue[] invariants on the supplied
manifest. Pre-v1.8.0 manifests with no queue block pass trivially
(exit 0). Use scripts/llm-dev re-adjudication verify <manifest> for
the wrapper form.
USAGE
      exit 0
      ;;
    --*)
      echo "verify-re-adjudication: unknown flag: $1" >&2
      exit 64
      ;;
    *)
      if [[ -z "$manifest_path" ]]; then
        manifest_path="$1"
      else
        echo "verify-re-adjudication: unexpected positional arg: $1" >&2
        exit 64
      fi
      ;;
  esac
  shift || true
done

if [[ -z "$manifest_path" ]]; then
  echo "verify-re-adjudication: missing <manifest> path" >&2
  echo "run with -h for usage" >&2
  exit 64
fi
if [[ ! -r "$manifest_path" ]]; then
  echo "verify-re-adjudication: cannot read manifest: $manifest_path" >&2
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-re-adjudication: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-re-adjudication: SKIP (pyyaml missing)" >&2
  exit 2
fi

python3 - "$manifest_path" <<'PY'
import sys
from pathlib import Path

import yaml

manifest_path = Path(sys.argv[1]).resolve()


def fail(msg):
    print(f"verify-re-adjudication: FAIL — {msg}", file=sys.stderr)


def diag(msg):
    print(f"  ↳ {msg}", file=sys.stderr)


def detect_repo_root():
    cur = manifest_path.parent.resolve()
    for _ in range(8):
        for marker in (".git", "manifest", "scripts"):
            if (cur / marker).exists():
                return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return manifest_path.parent.resolve()


def candidate_bases():
    bases = [manifest_path.parent, detect_repo_root(), Path.cwd()]
    seen = set()
    out = []
    for b in bases:
        rb = b.resolve()
        if rb in seen:
            continue
        seen.add(rb)
        out.append(rb)
    return out


def is_under(path, anchor):
    try:
        path.resolve().relative_to(anchor.resolve())
        return True
    except ValueError:
        return False


def resolve_relative(value, jail=True):
    """Resolve a relative path against the repo root and refuse paths
    that escape it. P2 soundness fix (adopter review 2026-05-21 /
    @ohjonathan): re-adjudication queue items must reference repo
    evidence — accepting any existing absolute path on the filesystem
    let queue items depend on non-committed local files. Mirrors the
    path-jailing scheme already present in verify-lifecycle.sh.
    """
    if not isinstance(value, str) or not value.strip():
        return None
    p = Path(value).expanduser()
    repo_root = detect_repo_root()
    if p.is_absolute():
        absolute = p.resolve()
        if not absolute.exists():
            return None
        if jail and not is_under(absolute, repo_root):
            return None
        return absolute
    for base in candidate_bases():
        candidate = (base / p).resolve()
        if candidate.exists():
            if jail and not is_under(candidate, repo_root):
                return None
            return candidate
    return None


try:
    manifest = yaml.safe_load(manifest_path.read_text()) or {}
except yaml.YAMLError as e:
    fail(f"cannot parse manifest YAML: {e}")
    sys.exit(1)
if not isinstance(manifest, dict):
    fail(f"manifest is not a YAML mapping: {manifest_path}")
    sys.exit(1)

queue = manifest.get("re_adjudication_queue")
if queue is None:
    # Pre-v1.8.0 manifest or one that simply has no judgment-bearing
    # fallback artifacts: nothing to verify.
    print("verify-re-adjudication: no re_adjudication_queue block — nothing to verify")
    sys.exit(0)
if not isinstance(queue, list):
    fail("manifest.re_adjudication_queue must be a list")
    sys.exit(1)

# Build the set of known blocked-family identifiers (families +
# providers) for blocked_family_ref resolution.
known_blocked = set()
for be in (manifest.get("harness_blocked_families") or []):
    if isinstance(be, dict):
        fam = (be.get("family") or "").strip()
        if fam:
            known_blocked.add(fam)
for be in (manifest.get("harness_blocked_providers") or []):
    if isinstance(be, dict):
        prov = (be.get("provider") or "").strip()
        if prov:
            known_blocked.add(prov)
        for af in (be.get("affected_families") or []):
            if isinstance(af, str) and af.strip():
                known_blocked.add(af.strip())

problems = []
seen_ids = set()
REQUIRED_FIELDS = (
    "id", "artifact_under_judgment", "blocked_family_ref",
    "reason", "rerun_trigger", "owner", "priority", "status",
)
VALID_STATUSES = {
    "pending", "ready", "rerun-dispatched",
    "superseded", "accepted-debt", "closed",
}
VALID_PRIORITIES = {"low", "normal", "high", "blocking"}

for i, item in enumerate(queue):
    if not isinstance(item, dict):
        problems.append(f"queue[{i}]: not a mapping")
        continue
    for fld in REQUIRED_FIELDS:
        v = item.get(fld)
        if not isinstance(v, str) or not v.strip():
            problems.append(f"queue[{i}]: missing required field {fld!r}")
    iid = (item.get("id") or "").strip()
    if iid and iid in seen_ids:
        problems.append(f"queue[{i}]: duplicate id {iid!r}")
    elif iid:
        seen_ids.add(iid)

    status = (item.get("status") or "").strip()
    if status and status not in VALID_STATUSES:
        problems.append(f"queue[{i}]: status={status!r} not in {sorted(VALID_STATUSES)}")
    priority = (item.get("priority") or "").strip()
    if priority and priority not in VALID_PRIORITIES:
        problems.append(f"queue[{i}]: priority={priority!r} not in {sorted(VALID_PRIORITIES)}")

    bf_ref = (item.get("blocked_family_ref") or "").strip()
    if bf_ref and bf_ref not in known_blocked:
        problems.append(
            f"queue[{i}] id={iid!r}: blocked_family_ref={bf_ref!r} does not "
            f"match any harness_blocked_families[].family or "
            f"harness_blocked_providers[].provider entry"
        )

    aup = item.get("artifact_under_judgment")
    if isinstance(aup, str) and aup.strip():
        if resolve_relative(aup) is None:
            problems.append(
                f"queue[{i}] id={iid!r}: artifact_under_judgment={aup!r} not found"
            )

    if status == "superseded":
        sep = item.get("superseding_evidence_path")
        if not isinstance(sep, str) or not sep.strip():
            problems.append(
                f"queue[{i}] id={iid!r}: status=superseded requires "
                f"superseding_evidence_path"
            )
        elif resolve_relative(sep) is None:
            problems.append(
                f"queue[{i}] id={iid!r}: superseding_evidence_path={sep!r} not found"
            )

    if status in ("accepted-debt", "closed"):
        cr = item.get("closure_reason")
        if not isinstance(cr, str) or not cr.strip():
            problems.append(
                f"queue[{i}] id={iid!r}: status={status} requires "
                f"closure_reason"
            )

    for fld in ("dispatch_intent_path", "dispatch_result_path"):
        v = item.get(fld)
        if isinstance(v, str) and v.strip():
            if resolve_relative(v) is None:
                problems.append(
                    f"queue[{i}] id={iid!r}: {fld}={v!r} not found"
                )

if problems:
    fail(f"re-adjudication queue verification rejected ({len(problems)} issue(s))")
    for p in problems:
        diag(p)
    sys.exit(1)

print(f"verify-re-adjudication: PASS — queue has {len(queue)} item(s)")
sys.exit(0)
PY
