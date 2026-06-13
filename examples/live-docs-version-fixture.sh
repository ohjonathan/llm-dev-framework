#!/usr/bin/env bash
# Regression coverage for the v1.11.1 verify-live-docs fixes (B1):
#   - current_version is DERIVED from the CHANGELOG top released
#     heading (the hardcoded literal had gone two releases stale and
#     neutered every version-aware rule);
#   - README.md is swept and its first non-blank line must name the
#     current version (stale-version-banner — the README-title drift
#     class that motivated this slice);
#   - a policy file's explicit current_version still overrides the
#     derivation (documented precedence preserved).
#
# Runs against a synthetic repo with a copied wrapper: find_repo_root
# binds a copied scripts/llm-dev to its own git toplevel.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "live-docs-version-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi
if ! command -v git >/dev/null 2>&1; then
  echo "live-docs-version-fixture: SKIP (git missing)"
  exit 2
fi

mkdir -p "$tmp/scripts"
cp "$bundle/scripts/llm-dev" "$tmp/scripts/"
# v1.12.0: the banner machinery lives in scripts/_lib (resolved via
# framework_path_or_self — in this synthetic repo, the repo itself).
cp -R "$bundle/scripts/_lib" "$tmp/scripts/_lib"

cat >"$tmp/CHANGELOG.md" <<'MD'
# Changelog

## v3.1.0 — Fixture Release (released 2026-06-12)

- synthetic newest release.

## v3.0.0 — Older Fixture Release (released 2026-06-01)

- synthetic older release.
MD

git -C "$tmp" -c user.name=fixture -c user.email=fixture@example.invalid init -q

failures=0

run_case() {
  local label="$1" want_rc="$2" want_text="$3"
  local rc=0 out
  out="$(cd "$tmp" && bash scripts/llm-dev verify-live-docs 2>&1)" || rc=$?
  if [[ "$rc" -eq "$want_rc" ]] && { [[ -z "$want_text" ]] || grep -q "$want_text" <<<"$out"; }; then
    echo "  PASS $label"
  else
    echo "  FAIL $label (rc=$rc wanted $want_rc); output:"
    printf '%s\n' "$out" | sed 's/^/    /'
    failures=$((failures + 1))
  fi
}

# Case 1: README banner pinned to the OLDER version → stale-version-banner.
printf '# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "stale README banner is caught against the CHANGELOG-derived version" 1 "stale-version-banner: README.md:1"

# Case 2: README banner names the current version → PASS.
printf '# Fixture Framework — v3.1.0\n\nbody.\n' >"$tmp/README.md"
run_case "current README banner passes" 0 "verify-live-docs: PASS"

# Case 3: policy-file current_version override still wins over derivation.
printf '# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
mkdir -p "$tmp/.llm-dev"
printf 'current_version: "3.0.0"\n' >"$tmp/.llm-dev/live-docs-policy.yaml"
run_case "explicit policy current_version overrides the derivation" 0 "verify-live-docs: PASS"

# Case 4 (D.2 review PEER-2/ALIGN-1, D3-2): the policy override must
# also rescue an UNDERIVABLE CHANGELOG (lazy derivation).
printf '# Changelog\n\nno releases yet.\n' >"$tmp/CHANGELOG.md"
run_case "policy override rescues an underivable CHANGELOG" 0 "verify-live-docs: PASS"
rm -f "$tmp/.llm-dev/live-docs-policy.yaml"

# Case 5: underivable CHANGELOG with NO override fails loud.
run_case "underivable current_version without override fails with a diagnostic" 1 "cannot derive current_version"
cat >"$tmp/CHANGELOG.md" <<'MD'
# Changelog

## v3.1.0 — Fixture Release (released 2026-06-12)

- synthetic newest release.
MD

# Case 6 (D.2 review ADV-1, D3-1 blocker): a current-version HTML
# comment above a stale visible title must NOT satisfy the banner check.
printf '<!-- current v3.1.0 -->\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "hidden HTML-comment version does not mask a stale visible title" 1 "stale-version-banner: README.md:2"

# Case 7 (D.2 review ADV-1, D3-1 blocker): a prerelease-looking banner
# (v3.1.0-beta) must not pass via substring match.
printf '# Fixture Framework — v3.1.0-beta\n\nbody.\n' >"$tmp/README.md"
run_case "prerelease-suffixed banner does not pass via substring" 1 "stale-version-banner: README.md:1"

# Case 7b (D.2 round-2 ADV-R2-1): a dotted longer version token
# (v3.1.0.1) must not pass by prefix either.
printf '# Fixture Framework — v3.1.0.1\n\nbody.\n' >"$tmp/README.md"
run_case "dotted longer version token does not pass by prefix" 1 "stale-version-banner: README.md:1"

# Case 7c (D.2 round-3 ADV-R3-1): a current version hidden in a
# Markdown link DESTINATION after a stale visible title must not pass.
printf '# Fixture Framework — v3.0.0 [](https://example.invalid/releases/v3.1.0)\n\nbody.\n' >"$tmp/README.md"
run_case "link-destination version does not mask a stale visible title" 1 "stale-version-banner: README.md:1"

# Case 7d (D.2 round-3 ADV-R3-1): a Markdown reference-comment line
# ([//]: # (v3.1.0)) renders as nothing and must not be the banner line.
printf '[//]: # (v3.1.0)\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "markdown reference-comment does not mask a stale visible title" 1 "stale-version-banner: README.md:2"

# Case 7e (positive control): a legitimate title with a trailing badge
# keeps passing — visible text still names the current version.
printf '# Fixture Framework — v3.1.0 [![CI](https://example.invalid/badge.svg)](https://example.invalid/ci)\n\nbody.\n' >"$tmp/README.md"
run_case "legitimate title with trailing badge still passes" 0 "verify-live-docs: PASS"

# Case 7f (D.2 round-4 ADV-R4-1): a quoted link TITLE after a
# balanced-paren destination must not leak into the matched text.
printf '# Fixture Framework — v3.0.0 [docs](https://example.invalid/a_(old) "v3.1.0")\n\nbody.\n' >"$tmp/README.md"
run_case "quoted link title after balanced-paren destination does not pass" 1 "stale-version-banner: README.md:1"

# Case 7g (D.2 round-4 ADV-R4-2): a '>' inside a quoted HTML attribute
# must not leak the rest of the attribute into the matched text.
printf '# Fixture Framework — v3.0.0 <span title="> v3.1.0"></span>\n\nbody.\n' >"$tmp/README.md"
run_case "quoted-gt HTML attribute version does not pass" 1 "stale-version-banner: README.md:1"

# Case 7h (D.2 round-5 ADV-R5-1): a backslash-escaped paren in the link
# destination must not close the span early and leak the quoted title.
printf '# Fixture Framework — v3.0.0 [docs](https://example.invalid/a\\) "v3.1.0")\n\nbody.\n' >"$tmp/README.md"
run_case "escaped-paren destination does not leak the link title" 1 "stale-version-banner: README.md:1"

# Case 7i (D.2 round-5 ADV-R5-2): an inline HTML comment closes at -->,
# not at an embedded '>'; comment text must not leak.
printf '# Fixture Framework — v3.0.0 <!-- > v3.1.0 -->\n\nbody.\n' >"$tmp/README.md"
run_case "embedded-gt inline HTML comment does not leak" 1 "stale-version-banner: README.md:1"

# Case 7j (D.2 round-6 ADV-R6-1): a pointy-bracket destination with an
# embedded ')' must not close the link span early. Caught structurally
# by the conflicting-version-token rule (the stale token is visible).
printf '# Fixture Framework — v3.0.0 [docs](<https://example.invalid/a) v3.1.0>)\n\nbody.\n' >"$tmp/README.md"
run_case "pointy-bracket destination leak fails on the stale visible token" 1 "README.md:1"

# Case 7k (D.2 round-6 ADV-R6-2): a multi-line reference-definition
# title renders as nothing and must not become the banner line.
printf '[ref]: https://example.invalid\n  "v3.1.0"\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "reference-definition title continuation does not mask a stale title" 1 "README.md:3"

# Case 7l (D.2 round-6 ADV-R6-3): an escaped ']' in a reference label
# must still be recognized as a (skipped) reference definition.
printf '[foo\\]bar]: https://example.invalid/v3.1.0\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "escaped-bracket reference label does not mask a stale title" 1 "README.md:2"

# Case 7m (D.2 round-6 structural rule): ANY non-current version-shaped
# token on the banner line fails, even alongside the current version.
printf '# Fixture Framework — v3.1.0 (formerly v3.0.0)\n\nbody.\n' >"$tmp/README.md"
run_case "a conflicting version token alongside the current version fails" 1 "conflicting-version-token: README.md:1"

# Case 7n (D.2 round-7 ADV-R7-1): a reference-style link LABEL is
# syntax, not visible text — a versionless title must not pass via the
# label of [docs][v3.1.0].
printf '# Fixture Framework [docs][v3.1.0]\n\n[v3.1.0]: https://example.invalid/current\n\nbody.\n' >"$tmp/README.md"
run_case "reference-link label does not satisfy a versionless title" 1 "stale-version-banner: README.md:1"

# Case 7o (positive control): a current title with a reference-style
# link still passes — the visible text carries the version.
printf '# Fixture Framework — v3.1.0 [docs][ref]\n\n[ref]: https://example.invalid\n\nbody.\n' >"$tmp/README.md"
run_case "current title with a reference-style link still passes" 0 "verify-live-docs: PASS"

# Case 7p (D.2 round-8 ADV-R8-1): image ALT text is not rendered title
# text — a versionless title must not pass via ![v3.1.0](badge.svg).
printf '# Fixture Framework ![v3.1.0](https://example.invalid/badge.svg)\n\nbody.\n' >"$tmp/README.md"
run_case "image alt text does not satisfy a versionless title" 1 "stale-version-banner: README.md:1"

# Case 7q (positive control): a current title WITH a badge image still
# passes — the visible text carries the version, the image is stripped.
printf '# Fixture Framework — v3.1.0 ![build](https://example.invalid/badge.svg)\n\nbody.\n' >"$tmp/README.md"
run_case "current title with an image badge still passes" 0 "verify-live-docs: PASS"

# Case 7r (D.2 round-9 ADV-R9-1): a script element above a stale title
# renders to nothing and must not be selectable as the banner line.
printf '<script>/* v3.1.0 */</script>\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "script element does not shield a stale visible title" 1 "stale-version-banner: README.md:2"

# Case 7s (D.2 round-9): multi-line script bodies are stripped
# block-level — content lines inside the element are not banner lines.
printf '<script>\nconst v = "v3.1.0";\n</script>\n# Fixture Framework — v3.0.0\n\nbody.\n' >"$tmp/README.md"
run_case "multi-line script body does not shield a stale visible title" 1 "stale-version-banner: README.md:4"

# Case 7t (round-9 queued-hardening, closed by the same restructure):
# a versionless title cannot pass via hidden script content either.
printf '<script>/* v3.1.0 */</script>\n# Fixture Framework\n\nbody.\n' >"$tmp/README.md"
run_case "script content does not satisfy a versionless title" 1 "stale-version-banner: README.md:2"

# Case 7u (positive control): an image-only first line is skipped and a
# current title on the next line passes.
printf '![logo](https://example.invalid/logo.svg)\n# Fixture Framework — v3.1.0\n\nbody.\n' >"$tmp/README.md"
run_case "image-only first line yields to a current title beneath it" 0 "verify-live-docs: PASS"

# Case 7v (D.2 round-10 ADV-R10-1): the conflicting-token rule scans the
# RAW banner line — a comment-embedded non-current token on the banner
# line fails even when the visible title is current.
printf '# Fixture Framework — v3.1.0 <!-- v3.0.0 -->\n\nbody.\n' >"$tmp/README.md"
run_case "comment-embedded conflicting token on the banner line fails" 1 "conflicting-version-token: README.md:1"

# Case 7w (same invariant, script form on one line).
printf '# Fixture Framework — v3.1.0 <script>/* v3.0.0 */</script>\n\nbody.\n' >"$tmp/README.md"
run_case "script-embedded conflicting token on the banner line fails" 1 "conflicting-version-token: README.md:1"

# Case 8 (D.2 review PEER-1, D3-3): banner policy paths must stay inside
# the repo — an absolute path is rejected without being read.
printf '# Fixture Framework — v3.1.0\n\nbody.\n' >"$tmp/README.md"
mkdir -p "$tmp/.llm-dev"
printf 'required_current_version_banners:\n  - "/etc/hosts"\n' >"$tmp/.llm-dev/live-docs-policy.yaml"
run_case "absolute banner path is rejected (repo containment)" 1 "absolute path rejected"
printf 'required_current_version_banners:\n  - "../outside.md"\n' >"$tmp/.llm-dev/live-docs-policy.yaml"
run_case "escaping banner path is rejected (repo containment)" 1 "escapes the repo"
rm -f "$tmp/.llm-dev/live-docs-policy.yaml"

if [[ $failures -gt 0 ]]; then
  echo "live-docs-version-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "live-docs-version-fixture: PASS"
