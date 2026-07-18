#!/usr/bin/env bash
# Fixture for dispatch-family-review.sh --timeout (Issue #122, tactical half).
#
# Proves the wrapper-owned watchdog: a wedged provider CLI (and its
# descendants) is process-group-killed on the deadline, the attempt records
# the conventional exit_code 124 + timed_out: true + dispatch_timeout_seconds,
# the process-timeout diagnostic survives in the captured stderr, and no
# orphaned grandchild is left behind. Deterministic and local — no live
# model/provider call.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1; then
  echo "dispatch-timeout-fixture: SKIP (python3 missing)"
  exit 0
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "dispatch-timeout-fixture: SKIP (python3 pyyaml missing)"
  exit 0
fi

repo="$tmp/repo"
mkdir -p "$repo/review-board/.prompts" "$tmp/bin"
prompt="$repo/review-board/.prompts/timeout-fixture.prompt.md"
artifact_rel="review-board/timeout-fixture-claude-peer.md"
intent="$repo/review-board/timeout-fixture-dispatch-intent.yaml"
result="$repo/review-board/timeout-fixture-dispatch-result.yaml"
marker="$tmp/grandchild-marker.txt"
fake="$tmp/bin/claude"
dispatch_out="$tmp/dispatch.out"

cat >"$prompt" <<'EOF'
Write a timeout fixture verdict.
EOF

cat >"$intent" <<'YAML'
authoring_session_family: codex
artifact_root: review-board
dispatches:
  - dispatch_id: timeout-fixture-claude-peer
    family: claude
    role: peer
    review_mode: phase-b-spec-review
    expected_provider: claude
    expected_cli: claude
    expected_model: auto
    expected_artifact: review-board/timeout-fixture-claude-peer.md
    prompt_path: review-board/.prompts/timeout-fixture.prompt.md
    evidence_cap: static-inspection
    dispatch_method: external-cli
    scope: Timeout fixture.
    status: pending
YAML

# Fake `claude` CLI. The probe surfaces (--version / --help) return fast so
# the wrapper resolves version + model normally; every real dispatch invocation
# instead spawns a grandchild (which would write the marker only if it outlives
# the deadline) and then wedges. The watchdog must terminate the whole group
# before the grandchild's sleep elapses.
cat >"$fake" <<'SH'
#!/usr/bin/env bash
case "${1:-}" in
  --version)
    echo "claude fake 1.0"
    exit 0
    ;;
  --help)
    echo "'opus'"
    echo "'sonnet'"
    exit 0
    ;;
esac
(
  sleep 3
  printf 'grandchild survived\n' >> "$LLM_DEV_TIMEOUT_MARKER"
) &
sleep 30
SH
chmod +x "$fake"

set +e
(
  cd "$repo" && \
  LLM_DEV_TIMEOUT_MARKER="$marker" bash "$bundle/scripts/dispatch-family-review.sh" \
    --family claude \
    --lens peer \
    --prompt-file "$prompt" \
    --model auto \
    --dispatch-id timeout-fixture-claude-peer \
    --artifact-path "$artifact_rel" \
    --intent-file "$intent" \
    --result-file "$result" \
    --artifact-root review-board \
    --adopter-root "$repo" \
    --cli-binary "$fake" \
    --test-mode \
    --timeout 1s
) >"$dispatch_out" 2>&1
rc=$?
set -e

# A timed-out dispatch is a FAILED dispatch: the wrapper's own process exit is
# its conventional failure status 1 (the 124 rides on the recorded attempt).
if [[ "$rc" -ne 1 ]]; then
  echo "dispatch-timeout-fixture: FAIL expected wrapper rc=1 after timed-out failed dispatch, got $rc"
  cat "$dispatch_out"
  exit 1
fi

# No orphaned grandchild: the whole process group was killed before the
# grandchild's 3s sleep completed, so the marker must never appear.
sleep 4
if [[ -e "$marker" ]]; then
  echo "dispatch-timeout-fixture: FAIL grandchild process survived timeout kill"
  cat "$marker"
  exit 1
fi

python3 - "$result" "$repo" <<'PY'
import sys
from pathlib import Path

import yaml

result_path = Path(sys.argv[1])
repo = Path(sys.argv[2])
doc = yaml.safe_load(open(result_path, encoding="utf-8")) or {}
rows = doc.get("results") or []
row = None
try:
    assert len(rows) == 1, f"expected exactly 1 result row, got {len(rows)}"
    row = rows[0]
    assert row["exit_code"] == 124, f"top-level exit_code={row.get('exit_code')} (want 124)"
    assert row.get("timed_out") is True, f"timed_out={row.get('timed_out')!r} (want True)"
    assert row.get("dispatch_timeout_seconds") == 1.0, \
        f"dispatch_timeout_seconds={row.get('dispatch_timeout_seconds')!r} (want 1.0)"
    attempt = row["fallback_attempts"][0]
    assert attempt["exit_code"] == 124, f"attempt exit_code={attempt.get('exit_code')} (want 124)"
    stderr_path = repo / row["stderr_path"]
    stderr_text = stderr_path.read_text(encoding="utf-8", errors="replace") if stderr_path.exists() else ""
    assert "process-timeout" in stderr_text, (
        f"'process-timeout' diagnostic missing from {row['stderr_path']} "
        f"(exists={stderr_path.exists()}, size="
        f"{stderr_path.stat().st_size if stderr_path.exists() else 'NA'}); "
        f"content={stderr_text!r}"
    )
except AssertionError as exc:
    print(f"dispatch-timeout-fixture: {exc}", file=sys.stderr)
    print(f"  result row = {row if row is not None else rows}", file=sys.stderr)
    raise
PY

echo "dispatch-timeout-fixture: PASS"
