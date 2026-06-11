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
# Exits 0 on success; 1 on enum/version mismatch; 2 if CHANGELOG.md
# or the schema is missing.

set -u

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
        m = re.match(r"^##\s+v(\d+\.\d+\.\d+)\s+—\s+(?:Released|.*\(released\b)", line)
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
        m = re.match(r"^##\s+v(\d+\.\d+\.\d+)\s+—\s+(?:Released|.*\(released\b)", line)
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
