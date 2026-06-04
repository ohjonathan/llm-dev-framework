#!/usr/bin/env bash
# Regression coverage for verify-post-d6-scope.sh.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-post-d6-scope.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git -C "$tmp" init -q
git -C "$tmp" config user.email "fixture@example.invalid"
git -C "$tmp" config user.name "Fixture"
mkdir -p "$tmp/docs"
cat >"$tmp/docs/spec.md" <<'EOF'
---
id: post-d6-fixture
---

# Spec

Initial text.
EOF
git -C "$tmp" add docs/spec.md
git -C "$tmp" commit -qm "base"

cat >"$tmp/docs/spec.md" <<'EOF'
---
id: post-d6-fixture
---

# Spec

<!-- post_d6_change_disposition: scope_down_non_normative -->
Normative edit hidden behind a body comment.
EOF
got=0
(cd "$tmp" && bash "$script" --base HEAD docs/spec.md) >"$tmp/body-marker.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  echo "  PASS body-comment disposition marker is rejected"
else
  echo "  FAIL body-comment disposition marker expected exit=1 got=$got"
  cat "$tmp/body-marker.out"
  exit 1
fi

cat >"$tmp/docs/spec.md" <<'EOF'
---
id: post-d6-fixture
post_d6_change_disposition: scope_down_non_normative
---

# Spec

Normative edit explicitly scoped down in frontmatter.
EOF
got=0
(cd "$tmp" && bash "$script" --base HEAD docs/spec.md) >"$tmp/frontmatter-marker.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS frontmatter disposition marker is accepted"
else
  echo "  FAIL frontmatter disposition marker expected exit=0 got=$got"
  cat "$tmp/frontmatter-marker.out"
  exit 1
fi

echo "verify-post-d6-scope-fixture: PASS"
