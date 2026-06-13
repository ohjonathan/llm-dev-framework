#!/usr/bin/env bash
# Success-path smoke for scripts/append-supplemental-review.sh
# (v1.12.0 D.4, closing D.2 review ADV-R2-1).
#
# The v1.11.0 supplemental-reviews feature shipped with NO test that
# runs the append tool to a successful append — verify-all only
# validates pre-built inventory fixtures. That gap let a v1.12.0 _lib
# wiring bug (a dropped `_equivalence_class` import) reach the tool's
# success path undetected; the codex adversarial lens caught it by
# running an actual append. This fixture pins both the happy path and
# the cross-provider refusal (which exercises the same equivalence
# diagnostic that crashed), so the gap cannot reopen.

set -euo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script="$bundle/scripts/append-supplemental-review.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "append-supplemental-smoke-fixture: SKIP (python3/pyyaml missing)"
  exit 2
fi

failures=0
rb="$tmp/review-board"
mkdir -p "$rb/.raw" "$rb/.prompts" "$tmp/manifest"

# F35 verdict-shaped artifact: claude-sonnet peer at D.2.
art="$rb/smoke-D.2-claude-sonnet-peer.md"
cat >"$art" <<'MD'
---
phase: "D.2"
role: "peer"
family: "claude-sonnet"
deliverable_id: "append-smoke"
status: "completed"
---
# Supplemental Peer Review — append-smoke

## Verdict

Approve

Same-provider supplemental pass.
MD
transcript="$rb/.raw/smoke-D.2-claude-sonnet-peer.raw.txt"
printf 'raw transcript bytes\n' >"$transcript"
prompt="$rb/.prompts/smoke-D.2-claude-sonnet-peer.prompt.md"
printf 'prompt bytes\n' >"$prompt"

# Dispatch-result row matching --capture-id (shas omitted → the tool
# records its own recomputed values, no drift check).
result="$rb/append-smoke-dispatch-result.yaml"
cat >"$result" <<YAML
deliverable_id: append-smoke
results:
  - dispatch_id: append-smoke-D.2-claude-sonnet-peer
    capture_id: cap-001
    family: claude-sonnet
    role: peer
    status: completed
    round: 1
    artifact_path: review-board/smoke-D.2-claude-sonnet-peer.md
    raw_output_path: review-board/.raw/smoke-D.2-claude-sonnet-peer.raw.txt
    prompt_path: review-board/.prompts/smoke-D.2-claude-sonnet-peer.prompt.md
YAML

# Sibling dispatch-intent with template provenance.
intent="$rb/append-smoke-dispatch-intent.yaml"
cat >"$intent" <<YAML
authoring_session_family: claude
artifact_root: review-board
dispatches:
  - dispatch_id: append-smoke-D.2-claude-sonnet-peer
    family: claude
    role: peer
    template_id: 03-review-board-peer
    template_version: 1.0.0
    expected_artifact: review-board/smoke-D.2-claude-sonnet-peer.md
    status: completed
YAML

manifest="$tmp/manifest/append-smoke.yaml"
printf 'id: append-smoke\nslug: append-smoke\n' >"$manifest"

# schema_version 4 inventory with a (minimal) receipt — the tool
# requires receipts to be a non-empty list.
inventory="$rb/append-smoke-lifecycle-receipts.yaml"
cat >"$inventory" <<YAML
schema_version: 4
deliverable_id: append-smoke
receipts:
  - run_id: append-smoke-D.2-r1-codex-peer
    deliverable_id: append-smoke
    phase: D.2
    role: peer
    family: codex
    provider: codex
    template_id: 03-review-board-peer
    template_version: 1.0.0
    prompt_sha256: "0000000000000000000000000000000000000000000000000000000000000000"
    input_artifact_sha256: "0000000000000000000000000000000000000000000000000000000000000000"
    output_artifact_path: review-board/x.md
    output_artifact_sha256: "0000000000000000000000000000000000000000000000000000000000000000"
    transcript_or_log_path: review-board/x.md
    started_at: "2026-06-12T00:00:00Z"
    ended_at: "2026-06-12T00:01:00Z"
    exit_code: 0
    strict_p3_candidate: true
    provider_limited_fallback: false
    dispatch_intent_path: review-board/append-smoke-dispatch-intent.yaml
    dispatch_result_path: review-board/append-smoke-dispatch-result.yaml
supplemental_reviews: []
YAML

# Case 1: same-provider append succeeds (claude-sonnet reviewed under
# claude-opus overlap basis — both vendor anthropic). This is the path
# that crashed on the dropped _equivalence_class import.
rc=0
out="$(bash "$script" \
  --inventory "$inventory" --manifest "$manifest" --result "$result" \
  --capture-id cap-001 --provider-overlap-basis claude-opus \
  --rationale "orchestrator claude-sonnet supplemental pass over claude-opus work" 2>&1)" || rc=$?
if [[ $rc -eq 0 ]] && grep -q 'supplemental' "$inventory" \
   && python3 -c "import sys,yaml; d=yaml.safe_load(open('$inventory')); sys.exit(0 if len(d.get('supplemental_reviews') or [])==1 else 1)"; then
  echo "  PASS same-provider supplemental append succeeds and writes one entry"
else
  echo "  FAIL same-provider append (rc=$rc); output:"
  printf '%s\n' "$out" | sed 's/^/    /'
  failures=$((failures + 1))
fi

# Case 2: cross-provider is refused (exercises the same equivalence
# diagnostic that the wiring bug crashed on — must produce the named
# refusal, not a NameError).
rc=0
out="$(bash "$script" \
  --inventory "$inventory" --manifest "$manifest" --result "$result" \
  --capture-id cap-001 --provider-overlap-basis gemini-cli \
  --rationale "should refuse: cross-provider" 2>&1)" || rc=$?
if [[ $rc -eq 1 ]] && grep -q 'supplemental-not-same-provider' <<<"$out" \
   && ! grep -q 'NameError' <<<"$out"; then
  echo "  PASS cross-provider append refused with the named diagnostic (no NameError)"
else
  echo "  FAIL cross-provider refusal (rc=$rc); output:"
  printf '%s\n' "$out" | sed 's/^/    /'
  failures=$((failures + 1))
fi

if [[ $failures -gt 0 ]]; then
  echo "append-supplemental-smoke-fixture: FAIL ($failures assertion(s) failed)"
  exit 1
fi
echo "append-supplemental-smoke-fixture: PASS"
