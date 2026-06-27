#!/usr/bin/env bash
# verify-route-profile-hygiene.sh — RP-4 route-PROFILE secret hygiene.
#
# Raw-text secret-hygiene scan over a route profile (`.llm-dev/routes.yaml` or a
# route-profile artifact). This is the PROFILE-HYGIENE half of V2-RP-4: it flags
# raw secrets / secret-bearing endpoint URLs that the structured
# `verify-route-profile.py` walk cannot reach (e.g. credentials smuggled into
# YAML comments) while allowing env-refs (`{env:NAME}` / `$ENV{NAME}` / `${NAME}`)
# and public, credential-free URLs.
#
# Scope: PROFILE text ONLY. It does NOT touch capability-cache or run-state
# hygiene (RP-2 + C1, Wave 2). It calls scripts/_lib/route_redaction.py's
# scan_route_profile(); it never imports or mutates route_trust.py.
#
# Usage:
#   bash scripts/verify-route-profile-hygiene.sh [route-profile.yaml]
# With no argument, validates the adopter-owned default profile when present:
#   <adopter>/.llm-dev/routes.yaml

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"
profile=""

usage() {
  echo "usage: bash scripts/verify-route-profile-hygiene.sh [route-profile.yaml]" >&2
}

if [[ $# -gt 1 ]]; then
  usage
  exit 64
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-route-profile-hygiene: FAILED — python3 is required." >&2
  exit 1
fi

if [[ $# -eq 1 ]]; then
  profile="$1"
  if [[ ! -r "$profile" ]]; then
    echo "verify-route-profile-hygiene: route profile is not readable: $profile" >&2
    exit 64
  fi
else
  profile="$(
    python3 - "$bundle" <<'PY'
import sys
from pathlib import Path

bundle = Path(sys.argv[1])
sys.path.insert(0, str(bundle / "scripts" / "_lib"))
from adopter_root import resolve_adopter_root  # noqa: E402

adopter_root = resolve_adopter_root(Path.cwd())
print(adopter_root / ".llm-dev" / "routes.yaml")
PY
  )"
  if [[ ! -e "$profile" ]]; then
    echo "verify-route-profile-hygiene: OK (no .llm-dev/routes.yaml present)"
    exit 0
  fi
  if [[ ! -r "$profile" ]]; then
    echo "verify-route-profile-hygiene: route profile is not readable: $profile" >&2
    exit 64
  fi
fi

python3 - "$bundle" "$profile" <<'PY'
import importlib.util
import sys
from pathlib import Path

bundle = Path(sys.argv[1])
profile_path = Path(sys.argv[2])

lib = bundle / "scripts" / "_lib" / "route_redaction.py"
spec = importlib.util.spec_from_file_location("_llmdev_route_redaction", lib)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)

text = profile_path.read_text(encoding="utf-8")
problems = mod.scan_route_profile(text, label=str(profile_path))
if problems:
    print("verify-route-profile-hygiene: FAILED", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    raise SystemExit(1)
print(f"verify-route-profile-hygiene: hygiene OK ({profile_path})")
PY
