#!/usr/bin/env bash
# Regression coverage for verify-handoff-base.sh.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/verify-handoff-base.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

remote="$tmp/remote.git"
seed="$tmp/seed"
consumer="$tmp/consumer"
advancer="$tmp/advancer"

git init --bare -q "$remote"
git init -q "$seed"
git -C "$seed" checkout -q -b main
git -C "$seed" config user.email "fixture@example.invalid"
git -C "$seed" config user.name "Fixture"
git -C "$seed" remote add origin "$remote"
printf 'base\n' >"$seed/README.md"
git -C "$seed" add README.md
git -C "$seed" commit -qm "base"
git -C "$seed" push -q -u origin main
git --git-dir="$remote" symbolic-ref HEAD refs/heads/main

base_sha="$(git -C "$seed" rev-parse HEAD)"
git clone -q --branch main "$remote" "$consumer"
handoff="$tmp/handoff.md"
printf 'handoff_base_sha: %s\n' "$base_sha" >"$handoff"

got=0
bash "$script" --handoff "$handoff" --repo "$consumer" --remote origin --branch main >"$tmp/fresh.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS fresh handoff base is accepted"
else
  echo "  FAIL fresh handoff base expected exit=0 got=$got"
  cat "$tmp/fresh.out"
  exit 1
fi

git clone -q --branch main "$remote" "$advancer"
git -C "$advancer" config user.email "fixture@example.invalid"
git -C "$advancer" config user.name "Fixture"
printf 'remote advance\n' >>"$advancer/README.md"
git -C "$advancer" commit -qam "advance"
git -C "$advancer" push -q origin main
new_sha="$(git -C "$advancer" rev-parse HEAD)"

got=0
bash "$script" --handoff "$handoff" --repo "$consumer" --remote origin --branch main >"$tmp/stale.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  echo "  PASS stale handoff base is rejected after fetch"
else
  echo "  FAIL stale handoff base expected exit=1 got=$got"
  cat "$tmp/stale.out"
  exit 1
fi

printf 'handoff_base_sha: %s\n' "$new_sha" >"$handoff"
got=0
bash "$script" --handoff "$handoff" --repo "$consumer" --remote origin --branch main >"$tmp/refreshed.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  echo "  PASS refreshed handoff base is accepted"
else
  echo "  FAIL refreshed handoff base expected exit=0 got=$got"
  cat "$tmp/refreshed.out"
  exit 1
fi

echo "verify-handoff-base-fixture: PASS"
