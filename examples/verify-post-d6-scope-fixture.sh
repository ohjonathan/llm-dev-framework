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

got=0
(cd "$tmp" && bash "$script" --base HEAD templates) >"$tmp/empty-diff.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS empty diff over watched path is accepted"
else
  echo "  FAIL empty diff over watched path expected exit=0 got=$got"
  cat "$tmp/empty-diff.out"
  exit 1
fi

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
# Spec

---
post_d6_change_disposition: scope_down_non_normative
---

Body-only pseudo-frontmatter must not satisfy the gate.
EOF
got=0
(cd "$tmp" && bash "$script" --base HEAD docs/spec.md) >"$tmp/pseudo-frontmatter.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  echo "  PASS body pseudo-frontmatter marker is rejected"
else
  echo "  FAIL body pseudo-frontmatter marker expected exit=1 got=$got"
  cat "$tmp/pseudo-frontmatter.out"
  exit 1
fi

cat >"$tmp/docs/spec.md" <<'EOF'
---
id: post-d6-fixture
post_d6_change_disposition: scope_down_non_normative

# Spec

Missing closing frontmatter fence must fail closed.
EOF
got=0
(cd "$tmp" && bash "$script" --base HEAD docs/spec.md) >"$tmp/missing-close.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  echo "  PASS missing closing frontmatter fence is rejected"
else
  echo "  FAIL missing closing frontmatter fence expected exit=1 got=$got"
  cat "$tmp/missing-close.out"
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
