#!/usr/bin/env bash
# review-seats-fixture.sh — regression coverage for scripts/review-seats.sh
# (v1.11.0 issue #64 item 6).
#
# Assertions:
#   (a) bundled user-facing example -> exit 0; output contains the
#       user-facing NOTE ('BOTH design rounds') and a B.2 row with product.
#   (b) bundled plain example -> exit 0; no product required seats; no
#       GAP lines; no user-facing NOTE.
#   (c) synthesized manifest (user-facing example with the B.2 product
#       assignment removed) -> `review-seats.sh --check` exits 1 naming
#       B.2, AND scripts/verify-p3.sh rejects the same file. This is the
#       drift cross-check pinning review-seats' seat model to verify-p3's
#       floors: if verify-p3 ever passes a manifest review-seats gaps (or
#       vice versa) on this case, the two have drifted.
#   (d) no-arg invocation -> exit 64 (usage).
#   (e) unreadable manifest path -> exit 2 (repo convention).
#   (f) D.5 verifier-participation floor (issue #64 PR review): the
#       bundled plain example (one advisory-only static-inspection
#       verifier, two countable) exits 0 with the advisory note; a
#       synthesized manifest where EVERY D.5 verifier resolves to
#       static-inspection -> `--check` exits 1 with the
#       countable-evidence GAP (Template 15 evidence rule; Template 07
#       verdict-presence: advisory verdicts never count toward verifier
#       participation).
#
# Soft-skips (exit 0) when python3/pyyaml is unavailable, mirroring the
# scripts' own exit-2 dependency convention.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/review-seats.sh"
verify_p3="$bundle/scripts/verify-p3.sh"
uf_manifest="$bundle/manifest/example-user-facing-manifest.yaml"
plain_manifest="$bundle/manifest/example-manifest.yaml"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "review-seats-fixture: SKIP (python3/pyyaml missing)"
  exit 0
fi

fail=0
pass() { echo "  PASS $1"; }
flunk() { echo "  FAIL $1"; fail=1; }

# --- (a) user-facing example: exit 0, NOTE present, B.2 row with product.
got=0
bash "$script" "$uf_manifest" >"$tmp/a.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  pass "(a) user-facing example exits 0"
else
  flunk "(a) user-facing example expected exit=0 got=$got"
  cat "$tmp/a.out"
fi
if grep -q "BOTH design rounds" "$tmp/a.out"; then
  pass "(a) output contains user-facing NOTE ('BOTH design rounds')"
else
  flunk "(a) output missing 'BOTH design rounds' NOTE"
fi
if grep -qE '^B\.2[[:space:]].*product' "$tmp/a.out"; then
  pass "(a) table has a B.2 row with product"
else
  flunk "(a) table missing a B.2 row with product"
fi

# --- (b) plain example: exit 0, no product required seats, no GAP lines.
got=0
bash "$script" "$plain_manifest" >"$tmp/b.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  pass "(b) plain example exits 0"
else
  flunk "(b) plain example expected exit=0 got=$got"
  cat "$tmp/b.out"
fi
if ! grep -q '+ product' "$tmp/b.out" && ! grep -qE '^B\.2[[:space:]]+product' "$tmp/b.out"; then
  pass "(b) no product required seats on a non-user-facing manifest"
else
  flunk "(b) unexpected product required seat on a non-user-facing manifest"
fi
if ! grep -q '^GAP ' "$tmp/b.out"; then
  pass "(b) no GAP lines on the bundled plain example"
else
  flunk "(b) unexpected GAP lines on the bundled plain example"
  grep '^GAP ' "$tmp/b.out" || true
fi
if ! grep -q "BOTH design rounds" "$tmp/b.out"; then
  pass "(b) user-facing NOTE absent on a non-user-facing manifest"
else
  flunk "(b) user-facing NOTE printed on a non-user-facing manifest"
fi

# --- (c) drift cross-check: remove the B.2 product assignment from a copy
# of the user-facing example; review-seats --check AND verify-p3.sh must
# both reject it.
synth="$tmp/no-b2-product.yaml"
python3 - "$uf_manifest" "$synth" <<'PY'
import sys
import yaml

src, dst = sys.argv[1], sys.argv[2]
with open(src) as f:
    m = yaml.safe_load(f)
entries = m.get("model_assignments") or []
for entry in entries:
    if entry.get("phase") == "B.2":
        amap = entry.get("assignments") or {}
        entry["assignments"] = {f: r for f, r in amap.items() if r != "product"}
m["model_assignments"] = [e for e in entries if e.get("assignments")]
with open(dst, "w") as f:
    yaml.safe_dump(m, f, sort_keys=False, allow_unicode=True)
PY

# Baseline: verify-p3 must PASS the unmodified user-facing example, so the
# rejection below is attributable to the removed B.2 product seat.
got=0
bash "$verify_p3" --manifest "$uf_manifest" >"$tmp/c-baseline.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  pass "(c) baseline: verify-p3.sh passes the unmodified user-facing example"
else
  flunk "(c) baseline: verify-p3.sh expected exit=0 on unmodified example, got=$got"
  cat "$tmp/c-baseline.out"
fi

got=0
bash "$script" --check "$synth" >"$tmp/c.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  pass "(c) review-seats --check exits 1 on missing B.2 product seat"
else
  flunk "(c) review-seats --check expected exit=1 got=$got"
  cat "$tmp/c.out"
fi
if grep -q '^GAP B\.2: no product seat' "$tmp/c.out"; then
  pass "(c) GAP line names B.2 product"
else
  flunk "(c) GAP line naming B.2 product missing"
  cat "$tmp/c.out"
fi

got=0
bash "$verify_p3" --manifest "$synth" >"$tmp/c-p3.out" 2>&1 || got=$?
if [[ "$got" -ne 0 ]]; then
  pass "(c) verify-p3.sh also rejects the same synthesized manifest (no drift)"
else
  flunk "(c) DRIFT: verify-p3.sh passed a manifest review-seats gaps — floor models diverged"
  cat "$tmp/c-p3.out"
fi

# --- (d) usage error: no args -> exit 64.
got=0
bash "$script" >"$tmp/d.out" 2>&1 || got=$?
if [[ "$got" -eq 64 ]]; then
  pass "(d) no-arg invocation exits 64"
else
  flunk "(d) no-arg invocation expected exit=64 got=$got"
fi

# --- (e) unreadable manifest -> exit 2.
got=0
bash "$script" "$tmp/does-not-exist.yaml" >"$tmp/e.out" 2>&1 || got=$?
if [[ "$got" -eq 2 ]]; then
  pass "(e) unreadable manifest exits 2"
else
  flunk "(e) unreadable manifest expected exit=2 got=$got"
fi

# --- (f) D.5 verifier-participation floor (issue #64 PR review).
# Plain example: gemini is advisory-only but codex + claude-sonnet are
# countable -> exit 0 AND the advisory note line is printed.
got=0
bash "$script" --check "$plain_manifest" >"$tmp/f1.out" 2>&1 || got=$?
if [[ "$got" -eq 0 ]]; then
  pass "(f) plain example with >=1 countable verifier passes --check"
else
  flunk "(f) plain example --check expected exit=0 got=$got"
  cat "$tmp/f1.out"
fi
if grep -q "do not count toward verifier participation" "$tmp/f1.out"; then
  pass "(f) advisory-only D.5 seats are flagged with the participation note"
else
  flunk "(f) missing advisory-seat participation note"
fi
# All-advisory bench: every D.5 verifier family capped static-inspection
# -> --check exit 1 with the countable-evidence GAP.
python3 - "$plain_manifest" "$tmp/all-advisory.yaml" <<'PYEOF'
import sys, yaml
src, dst = sys.argv[1], sys.argv[2]
m = yaml.safe_load(open(src))
d5_fams = set()
for entry in m.get("model_assignments") or []:
    if entry.get("phase") == "D.5":
        for fam, role in (entry.get("assignments") or {}).items():
            if role == "verifier":
                d5_fams.add(fam)
cap = m.setdefault("cli_capability_matrix", {})
for fam in d5_fams:
    cap.setdefault(fam, {})["evidence_cap"] = "static-inspection"
yaml.safe_dump(m, open(dst, "w"), sort_keys=False)
PYEOF
got=0
bash "$script" --check "$tmp/all-advisory.yaml" >"$tmp/f2.out" 2>&1 || got=$?
if [[ "$got" -eq 1 ]]; then
  pass "(f) all-advisory D.5 bench fails --check"
else
  flunk "(f) all-advisory D.5 bench expected exit=1 got=$got"
  cat "$tmp/f2.out"
fi
if grep -q "GAP D.5: no countable-evidence verifier" "$tmp/f2.out"; then
  pass "(f) GAP names the countable-evidence verifier requirement"
else
  flunk "(f) missing countable-evidence GAP line"
fi

if [[ "$fail" -eq 0 ]]; then
  echo "review-seats-fixture: PASS"
else
  echo "review-seats-fixture: FAIL"
  exit 1
fi
