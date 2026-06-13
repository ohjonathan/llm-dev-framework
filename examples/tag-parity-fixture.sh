#!/usr/bin/env bash
# Regression coverage for the v1.11.1 verify-version-bump.sh
# CHANGELOG↔tag parity stage (B2).
#
# Builds a synthetic bundle (copied verifier + minimal CHANGELOG/schema)
# inside a temp git repo with controlled tags and asserts:
#   - all released versions tagged            → exit 0
#   - only the NEWEST untagged               → exit 0 (pre-tag-at-PR exemption)
#   - an OLDER released version untagged     → exit 1 naming it
#   - no v* tags at all (shallow clone case) → exit 2 (skip convention)
# Versions are chosen outside the frozen pre-discipline grandfather
# list so the fixture exercises the live rule, not the debt allowlist.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "tag-parity-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi
if ! command -v git >/dev/null 2>&1; then
  echo "tag-parity-fixture: SKIP (git missing)"
  exit 2
fi

GIT="git -C $tmp -c user.name=fixture -c user.email=fixture@example.invalid"

mkdir -p "$tmp/scripts" "$tmp/manifest"
cp "$bundle/scripts/verify-version-bump.sh" "$tmp/scripts/"

cat >"$tmp/CHANGELOG.md" <<'MD'
# Changelog

## v2.1.0 — Newest Thing (released 2026-06-12)

- newest release entry.

## v2.0.0 — Older Thing (released 2026-06-01)

- older release entry.
MD

cat >"$tmp/manifest/deliverable-manifest.schema.yaml" <<'YAML'
properties:
  manifest_version:
    enum: ["2.0.0", "2.1.0"]
YAML

$GIT init -q
$GIT add -A
$GIT commit -qm "fixture bundle"

failures=0

# run_case [extra-flag]: the optional 4th arg is passed to the script.
run_case() {
  local label="$1" want_rc="$2" want_text="$3" flag="${4:-}"
  local rc=0 out
  if [[ -n "$flag" ]]; then
    out="$(bash "$tmp/scripts/verify-version-bump.sh" "$flag" 2>&1)" || rc=$?
  else
    out="$(bash "$tmp/scripts/verify-version-bump.sh" 2>&1)" || rc=$?
  fi
  if [[ "$rc" -eq "$want_rc" ]] && { [[ -z "$want_text" ]] || grep -q "$want_text" <<<"$out"; }; then
    echo "  PASS $label"
  else
    echo "  FAIL $label (rc=$rc wanted $want_rc); output:"
    printf '%s\n' "$out" | sed 's/^/    /'
    failures=$((failures + 1))
  fi
}

# Case 1: no v* tags at all → skip (exit 2).
run_case "tagless checkout soft-skips the parity stage" 2 "no v\* tags fetched"

# Case 2 (P1b): newest untagged WITHOUT the flag → hard FAIL (the
# v1.10.3-class drift is caught for the newest release too).
$GIT tag v2.0.0
run_case "untagged NEWEST release FAILS by default (P1b)" 1 "NEWEST released entry"

# Case 2b (P1b): same state WITH --allow-untagged-newest → exempt
# (the PR/dev window the flag exists for).
run_case "untagged NEWEST release exempt under --allow-untagged-newest" 0 "permitted by --allow-untagged-newest" "--allow-untagged-newest"

# Case 3: all tagged → exit 0 (no flag needed).
$GIT tag v2.1.0
run_case "all released versions tagged passes" 0 "OK tag-parity"

# Case 4: an OLDER release untagged → exit 1 naming it.
$GIT tag -d v2.0.0 >/dev/null
run_case "untagged OLDER release fails parity naming the version" 1 "no git tag: v2.0.0"

# Case 5 (D.2 review ADV-3, D3-4): release-like heading VARIANTS — an
# en-dash separator and a capitalized "(Released" — must still count
# toward the parity set (each older + untagged → exit 1).
cat >"$tmp/CHANGELOG.md" <<'MD'
# Changelog

## v2.1.0 — Newest Thing (released 2026-06-12)

- newest release entry.

## v2.0.5 – En Dash Thing (released 2026-06-05)

- en-dash separator variant.

## v2.0.0 — Older Thing (Released 2026-06-01)

- capitalized parenthetical variant... wait, this one uses the bare style.
MD
cat >"$tmp/manifest/deliverable-manifest.schema.yaml" <<'YAML'
properties:
  manifest_version:
    enum: ["2.0.0", "2.0.5", "2.1.0"]
YAML
run_case "en-dash heading variant still counts toward parity" 1 "no git tag: v2.0.5"

cat >"$tmp/CHANGELOG.md" <<'MD'
# Changelog

## v2.1.0 — Newest Thing (released 2026-06-12)

- newest release entry.

## v2.0.6 — Capital Thing (Released 2026-06-06)

- capitalized "(Released" parenthetical variant.
MD
cat >"$tmp/manifest/deliverable-manifest.schema.yaml" <<'YAML'
properties:
  manifest_version:
    enum: ["2.0.6", "2.1.0"]
YAML
run_case "capitalized (Released variant still counts toward parity" 1 "no git tag: v2.0.6"

if [[ $failures -gt 0 ]]; then
  echo "tag-parity-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "tag-parity-fixture: PASS"
