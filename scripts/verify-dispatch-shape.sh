#!/usr/bin/env bash
# verify-dispatch-shape.sh — v1.11.0 (Issue #64, Adopter Retro Ergonomics)
#
# Operator-facing CLI over the shared F35 verdict-shape predicate
# (scripts/_lib/verdict_shape.py). Lets an adopter classify a candidate
# verdict artifact (file or stdin) through EXACTLY the same predicate
# modes the dispatch wrapper uses, so "why did my dispatch get
# shape-gated?" is answerable without re-running the dispatch.
#
# Parity notes (load-bearing — do not drift):
#   - `--family gemini` implies `--require-h1 --strip-gemini-fence`,
#     matching the wrapper's Gemini stdout classify site
#     (dispatch-family-review.sh is_substantive_raw_output:
#     `strip-gemini-fence,require-h1`). This pairing carries the
#     v1.10.3 H1-parity guarantee. Other family values imply nothing.
#   - The strip-gemini-fence transformation is replicated byte-for-byte
#     from classify_verdict_shape_file() in dispatch-family-review.sh
#     (the fence-strip helper does not live in verdict_shape.py; only
#     strip_bounded_leading_preamble does).
#   - The predicate module is imported via the F32 bundle-path pattern
#     ($bundle/scripts/_lib), never $(pwd).
#
# Exit codes:
#   0  — verdict_shaped
#   1  — shape_invalid
#   2  — python3 / pyyaml missing
#   64 — usage error (unknown flag, missing/unreadable artifact path)

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

usage() {
  cat <<'USAGE'
usage: verify-dispatch-shape.sh [--family <name>] [--require-h1] [--strip-preamble] [--strip-gemini-fence] [--json] [--print-contract] [<artifact-path>|-]

Classifies a candidate verdict artifact against the F35 verdict-shape
predicate using the same modes scripts/dispatch-family-review.sh uses.

  --family <name>       dispatch family context. `gemini` implies
                        --require-h1 --strip-gemini-fence (wrapper
                        Gemini-stdout parity); other values imply
                        no flags.
  --require-h1          require an H1 heading (# ...) outside
                        frontmatter (Gemini stdout/dispatch parity).
  --strip-preamble      strip one bounded leading prose preamble
                        before the --- fence (raw-transcript
                        promotion candidacy).
  --strip-gemini-fence  strip an opening ```lang fence + trailing
                        ``` before classifying.
  --json                emit the predicate's JSON dict verbatim,
                        suppressing prose.
  --print-contract      print the numbered F35 shape contract and
                        exit 0 (honors --require-h1 / --family for
                        requirement-4 wording).
  <artifact-path>|-     file to classify; `-` reads stdin (pipe
                        candidate stdout before capture).

Exit codes:
  0   verdict_shaped
  1   shape_invalid
  2   python3 / pyyaml missing
  64  usage error
USAGE
}

family=""
require_h1=0
strip_preamble=0
strip_gemini_fence=0
json_mode=0
print_contract=0
artifact=""
artifact_set=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --family)
      shift
      [[ -n "${1:-}" ]] || { echo "verify-dispatch-shape: missing value after --family" >&2; usage >&2; exit 64; }
      family="$1"
      ;;
    --require-h1) require_h1=1 ;;
    --strip-preamble) strip_preamble=1 ;;
    --strip-gemini-fence) strip_gemini_fence=1 ;;
    --json) json_mode=1 ;;
    --print-contract) print_contract=1 ;;
    -h|--help) usage; exit 0 ;;
    -)
      [[ $artifact_set -eq 0 ]] || { echo "verify-dispatch-shape: only one artifact argument allowed" >&2; usage >&2; exit 64; }
      artifact="-"
      artifact_set=1
      ;;
    --*)
      echo "verify-dispatch-shape: unknown flag: $1" >&2
      usage >&2
      exit 64
      ;;
    *)
      [[ $artifact_set -eq 0 ]] || { echo "verify-dispatch-shape: only one artifact argument allowed" >&2; usage >&2; exit 64; }
      artifact="$1"
      artifact_set=1
      ;;
  esac
  shift || true
done

# --family gemini implies the wrapper's Gemini stdout classify modes
# (strip-gemini-fence,require-h1). EXACT parity with
# dispatch-family-review.sh is_substantive_raw_output(); the v1.10.3
# H1-parity guarantee depends on this pairing.
if [[ "$family" == "gemini" ]]; then
  require_h1=1
  strip_gemini_fence=1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verify-dispatch-shape: SKIP (python3 missing)" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "verify-dispatch-shape: SKIP (python3 pyyaml missing)" >&2
  exit 2
fi

if [[ $print_contract -eq 1 ]]; then
  python3 - "$bundle" "$require_h1" <<'PY'
import sys
from pathlib import Path

bundle_path, require_h1 = sys.argv[1:3]
sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
from verdict_shape import expected_shape_contract

print("F35 verdict artifact shape contract:")
for i, requirement in enumerate(expected_shape_contract(require_h1=(require_h1 == "1")), start=1):
    print(f"  {i}. {requirement}")
PY
  exit 0
fi

if [[ $artifact_set -eq 0 ]]; then
  echo "verify-dispatch-shape: missing artifact path (or '-' for stdin)" >&2
  usage >&2
  exit 64
fi

# `-` reads the candidate bytes from stdin. Spool them to a temp file
# BEFORE the classify heredoc below — `python3 -` consumes stdin for
# the script body, so the artifact bytes must arrive as a path.
stdin_spool=""
cleanup() {
  if [[ -n "$stdin_spool" ]]; then
    rm -f "$stdin_spool"
  fi
}
trap cleanup EXIT
if [[ "$artifact" == "-" ]]; then
  stdin_spool="$(mktemp "${TMPDIR:-/tmp}/verify-dispatch-shape.XXXXXX")"
  cat > "$stdin_spool"
  artifact="$stdin_spool"
fi

if [[ ! -r "$artifact" ]]; then
  echo "verify-dispatch-shape: cannot read artifact: $artifact" >&2
  exit 64
fi

# Build the comma-separated mode list using the wrapper's mode names so
# the classify path below stays diff-able against
# classify_verdict_shape_file() in dispatch-family-review.sh.
modes=""
[[ $require_h1 -eq 1 ]] && modes="${modes:+$modes,}require-h1"
[[ $strip_preamble -eq 1 ]] && modes="${modes:+$modes,}strip-preamble"
[[ $strip_gemini_fence -eq 1 ]] && modes="${modes:+$modes,}strip-gemini-fence"
[[ -n "$modes" ]] || modes="as-is"

# Classification exits with the predicate verdict: 0 verdict_shaped,
# 1 shape_invalid. set -e propagates the heredoc's exit code.
python3 - "$bundle" "$artifact" "$modes" "$json_mode" <<'PY'
import json
import re
import sys
from pathlib import Path

bundle_path, path, mode, json_mode = sys.argv[1:5]
sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
from verdict_shape import (
    classify_verdict_shape,
    expected_shape_contract,
    strip_bounded_leading_preamble,
)

try:
    text = open(path, encoding="utf-8", errors="replace").read()
except OSError as exc:
    print(f"verify-dispatch-shape: cannot read artifact: {exc}", file=sys.stderr)
    sys.exit(2)

modes = {part.strip() for part in mode.split(",") if part.strip()}
if "strip-gemini-fence" in modes:
    # Replicated byte-for-byte from classify_verdict_shape_file() in
    # scripts/dispatch-family-review.sh (the fence-strip helper does
    # not live in verdict_shape.py).
    bt = chr(96)
    text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
preamble_meta = {
    "preamble_stripped": False,
    "preamble_stripped_lines": 0,
    "preamble_strip_reason": "",
}
if "strip-preamble" in modes:
    # P1-A: same require_h1 contract for candidate selection and final gate.
    text, preamble_meta = strip_bounded_leading_preamble(
        text, require_h1=("require-h1" in modes)
    )
result = classify_verdict_shape(text, require_h1=("require-h1" in modes))

if json_mode == "1":
    # Same JSON dict the wrapper's classify_verdict_shape_file() emits
    # (parsed frontmatter intentionally omitted), no prose.
    print(json.dumps({
        "shape": result["shape"],
        "missing": result["missing"],
        "verdict_vocab": result["verdict_vocab"],
        "reason": result["reason"],
        "preamble_stripped": preamble_meta.get("preamble_stripped", False),
        "preamble_stripped_lines": preamble_meta.get("preamble_stripped_lines", 0),
        "preamble_strip_reason": preamble_meta.get("preamble_strip_reason", ""),
    }))
    sys.exit(0 if result["shape"] == "verdict_shaped" else 1)

if result["shape"] == "verdict_shaped":
    print(f"verify-dispatch-shape: OK — verdict_shaped (verdict: {result['verdict_vocab']})")
    sys.exit(0)

print("verify-dispatch-shape: FAIL — shape_invalid")
for item in result["missing"]:
    print(f"missing: {item}")
print("F35 verdict artifact shape contract:")
for i, requirement in enumerate(expected_shape_contract(require_h1=("require-h1" in modes)), start=1):
    print(f"  {i}. {requirement}")
print(
    "hint: fix the prompt, not the bytes — see "
    "templates/02-phase-dispatch-handoff.md § Verdict artifact shape contract (F35)"
)
sys.exit(1)
PY
