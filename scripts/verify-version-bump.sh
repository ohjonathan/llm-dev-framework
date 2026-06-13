#!/usr/bin/env bash
# verify-version-bump.sh — v1.11
#
# Asserts that the latest released entry in CHANGELOG.md is present in
# the `manifest_version` enum of
# `manifest/deliverable-manifest.schema.yaml`. Catches the v1.1.1
# regression that let a stamped release ship with an unwidened
# schema enum — v1.2 fix-pass ALIGN-B1 (v1.2-build-retro #17).
#
# v1.11: the heading regex also accepts the modern
# `## vX.Y.Z — <Title> (released YYYY-MM-DD)` style used since v1.9.3;
# the original `## vX.Y.Z — Released ...` style remains accepted. The
# old regex silently resolved "latest" as 1.9.2 (issue #64 packaging
# pre-flight), leaving enum widening unenforced for modern headings.
#
# Rule of thumb: every bundle-version bump MUST also widen the
# `manifest_version` enum so adopters can declare the new version
# in their manifests. Version-gated invariants (like v1.2's
# adversarial-family provider rule) are dead-letter until the enum
# allows the version string to appear.
#
# v1.11.1 (B2): CHANGELOG↔git-tag parity. Every released CHANGELOG
# entry EXCEPT the newest must have a local annotated/lightweight tag
# `v<version>`. The newest entry is exempt because at PR time the
# release heading legitimately precedes the tag. This catches the
# v1.10.3 incident: CHANGELOG + README declared the release while the
# latest published tag was v1.10.2, and install-adopter.sh pins
# adopters to the latest tag — docs described behavior adopters could
# not install. Tagless or non-git checkouts soft-skip the parity stage
# (exit 2 convention) rather than fail; `--remote` additionally checks
# `git ls-remote --tags origin` for release preflight (needs network).
#
# Exits 0 on success; 1 on enum/version mismatch or missing tag for an
# older released version; 2 if CHANGELOG.md / the schema is missing or
# the parity stage cannot run (not a git checkout / no tags fetched).

set -euo pipefail

remote_check=0
allow_untagged_newest=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --remote) remote_check=1 ;;
    # v1.11.1 P1b remediation (external review): the newest released
    # CHANGELOG entry is exempt from tag parity ONLY with this flag,
    # which the PR/dev pipeline passes during the window where the
    # heading legitimately precedes the tag. WITHOUT it (the default,
    # and release preflight), an untagged newest released entry is a
    # hard FAIL — otherwise the v1.10.3-class "released but never
    # tagged" drift could recur silently and permanently for the
    # newest release, contradicting the "mechanically enforced" claim.
    --allow-untagged-newest) allow_untagged_newest=1 ;;
    -h|--help)
      echo "usage: bash scripts/verify-version-bump.sh [--remote] [--allow-untagged-newest]" >&2
      exit 0
      ;;
    *)
      echo "verify-version-bump: unknown argument: $1" >&2
      exit 64
      ;;
  esac
  shift || true
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

changelog="$bundle/CHANGELOG.md"
schema="$bundle/manifest/deliverable-manifest.schema.yaml"

if [[ ! -r "$changelog" ]]; then
  echo "verify-version-bump: CHANGELOG.md not readable at $changelog" >&2
  exit 2
fi
if [[ ! -r "$schema" ]]; then
  echo "verify-version-bump: schema not readable at $schema" >&2
  exit 2
fi

python3 - "$changelog" "$schema" <<'PY'
import sys, re, yaml

changelog_path = sys.argv[1]
schema_path = sys.argv[2]

# Extract the latest `## vX.Y.Z — Released ...` version from CHANGELOG.
latest = None
with open(changelog_path) as f:
    for line in f:
        m = re.match(r"^##\s+v(\d+\.\d+\.\d+)\s+[—–-]\s+(?:Released|.*\((?:Released|released)\b)", line)
        if m:
            latest = m.group(1)
            break

if latest is None:
    print("verify-version-bump: no `## vX.Y.Z — Released ...` entry found in CHANGELOG.md", file=sys.stderr)
    sys.exit(1)

# Extract manifest_version enum from schema.
with open(schema_path) as f:
    schema = yaml.safe_load(f)

enum = (
    (schema.get("properties") or {})
    .get("manifest_version", {})
    .get("enum", [])
)

if latest not in enum:
    print(
        f"verify-version-bump: CHANGELOG.md latest-released version {latest!r} "
        f"is NOT in the manifest_version enum {enum}. Every bundle-version "
        f"bump MUST widen the enum so adopters can declare the new version "
        f"in their manifests (v1.2-build-retro #17 / ALIGN-B1).",
        file=sys.stderr,
    )
    sys.exit(1)

# CLAUDE-MIN-14 (v1.3+): assert that ALL historically-released versions
# (every `## vX.Y.Z — Released` heading in CHANGELOG) appear in the enum.
# Accidental prune of `"1.0.0"` mid-release would otherwise pass the
# latest-only check silently, breaking backward compatibility for
# adopters whose manifests stamp older versions.
all_released = []
with open(changelog_path) as f:
    for line in f:
        m = re.match(r"^##\s+v(\d+\.\d+\.\d+)\s+[—–-]\s+(?:Released|.*\((?:Released|released)\b)", line)
        if m:
            all_released.append(m.group(1))

missing_historical = [v for v in all_released if v not in enum]
if missing_historical:
    print(
        f"verify-version-bump: the following previously-released "
        f"version(s) are missing from the manifest_version enum: "
        f"{missing_historical}. Enum widening must be additive — never "
        f"prune older versions or backward-compat breaks for manifests "
        f"stamped at those versions. Current enum: {enum}.",
        file=sys.stderr,
    )
    sys.exit(1)

print(
    f"verify-version-bump: OK (CHANGELOG latest {latest!r} ∈ enum {enum}; "
    f"all {len(all_released)} historical version(s) preserved)"
)
sys.exit(0)
PY

# --- v1.11.1 CHANGELOG↔tag parity stage (B2) -------------------------------

released_versions="$(python3 - "$changelog" <<'PY'
import re
import sys

rx = re.compile(r"^##\s+v(\d+\.\d+\.\d+)\s+[—–-]\s+(?:Released|.*\((?:Released|released)\b)")
with open(sys.argv[1]) as f:
    for line in f:
        m = rx.match(line)
        if m:
            print(m.group(1))
PY
)"

if ! git -C "$bundle" rev-parse --git-dir >/dev/null 2>&1; then
  echo "verify-version-bump: SKIP tag-parity (not a git checkout)" >&2
  exit 2
fi
tag_count="$(git -C "$bundle" tag --list 'v*' | wc -l | tr -d ' ')"
if [[ "$tag_count" -eq 0 ]]; then
  echo "verify-version-bump: SKIP tag-parity (no v* tags fetched — shallow/tagless clone?)" >&2
  exit 2
fi

# Pre-discipline grandfather list (FROZEN 2026-06-12 — never append).
# These releases predate the bundle's tagging discipline (begun at
# v1.5.0; v1.9.2 was a discipline lapse) and were never tagged anywhere.
# They are named here as explicit historical debt rather than silently
# skipped; backfilling a tag and deleting its entry shrinks the list.
# Any release NOT in this list that is missing a tag fails parity.
# Known limitation (D.2 review ADV-4/D3-6, accepted as narrow debt):
# exemption is keyed by version string only, so a hypothetical NEW
# CHANGELOG heading re-releasing a grandfathered version would pass
# untagged. Semver forbids re-releasing a published version; the list
# is frozen and these nine version strings are permanently dead.
grandfathered_untagged=(
  v1.0.0 v1.1.0 v1.1.1 v1.2.0 v1.3.0 v1.4.0 v1.4.1 v1.4.2 v1.9.2
)

is_grandfathered() {
  local needle="$1" g
  for g in "${grandfathered_untagged[@]}"; do
    [[ "$g" == "$needle" ]] && return 0
  done
  return 1
}

newest=1
grandfathered_seen=0
missing_tags=()
while IFS= read -r ver; do
  [[ -z "$ver" ]] && continue
  if [[ "$newest" -eq 1 ]]; then
    newest=0
    if ! git -C "$bundle" rev-parse -q --verify "refs/tags/v$ver" >/dev/null; then
      if [[ "$allow_untagged_newest" -eq 1 ]]; then
        # PR/dev window: the heading legitimately precedes the tag.
        echo "verify-version-bump: note — newest release v$ver is untagged (permitted by --allow-untagged-newest; tag it on merge)"
      else
        # Default + release preflight: an untagged newest RELEASED entry
        # is a hard fail (P1b remediation).
        missing_tags+=("v$ver (NEWEST released entry — untagged; pass --allow-untagged-newest only during the PR window)")
      fi
    fi
    continue
  fi
  if ! git -C "$bundle" rev-parse -q --verify "refs/tags/v$ver" >/dev/null; then
    if is_grandfathered "v$ver"; then
      grandfathered_seen=$((grandfathered_seen + 1))
      continue
    fi
    missing_tags+=("v$ver")
  elif [[ "$remote_check" -eq 1 ]]; then
    if [[ -z "$(git -C "$bundle" ls-remote --tags origin "refs/tags/v$ver" 2>/dev/null)" ]]; then
      missing_tags+=("v$ver (local only — not on origin)")
    fi
  fi
done <<<"$released_versions"

if [[ "${#missing_tags[@]}" -gt 0 ]]; then
  echo "verify-version-bump: FAIL tag-parity — the following released CHANGELOG version(s) have no git tag: ${missing_tags[*]}" >&2
  echo "    Every released entry except the newest must be tagged: adopters pin to the latest tag (install-adopter.sh), so an untagged release is documentation describing behavior nobody can install." >&2
  echo "    Fix: git tag -a v<version> -m '<version> - <Release Name>' <release-commit> && git push origin v<version>" >&2
  exit 1
fi

released_count="$(printf '%s\n' "$released_versions" | sed '/^$/d' | wc -l | tr -d ' ')"
newest_note="newest enforced"
[[ "$allow_untagged_newest" -eq 1 ]] && newest_note="newest exempt (--allow-untagged-newest)"
echo "verify-version-bump: OK tag-parity ($((released_count - 1 - grandfathered_seen)) older released version(s) tagged; $newest_note; $grandfathered_seen pre-discipline release(s) grandfathered)"
exit 0
