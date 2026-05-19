#!/usr/bin/env bash
# model-availability-probe.sh — v1.3 (pre-P14 legacy; same-family use only)
#
# Probe a family's fallback_models[] list by issuing a cheap "ok" request to
# each candidate in order. Emit the identifier of the first responsive model
# to stdout. Pairs with `cli_capability_matrix.<family>.fallback_models[]` in
# the manifest schema.
#
# P14 narrowing (R-32 / v1.3): cross-provider dispatch MUST go through
# `scripts/dispatch-family-review.sh --model auto`. That wrapper delegates
# model selection to the target CLI's own default configuration (Claude
# uses published aliases; Codex/Gemini omit -m and inherit CLI config).
# Passing a concrete competitor model to a competitor CLI via -m/--model
# is rejected by the wrapper under P14 (cross-provider literal → exit 64).
#
# This script is retained as pre-P14 infrastructure for SAME-FAMILY
# fallback probing (e.g., a Claude orchestrator probing its own alias
# list). Cross-provider use is superseded by the R-21 doctrine
# (playbook.md § External family dispatch): on P3 fallback ladder
# trigger, append a NEW dispatch-intent entry with expected_model: auto
# and a distinct dispatch_id for the substitute family. Mechanical
# cross-provider fall-through (auto-append + auto-dispatch) is v1.4.
#
# Addresses D4 FL#4 + D5+D6 FL#2 + D7 FL-gemini-capacity (3-deliverable
# recurrence of gemini-3.1-pro-preview 429s / "no capacity" hard-stops
# under v1.2.0's stricter P3, which converted what was soft friction in
# v1.1.x into hard-blocking).
#
# Usage:
#   bash scripts/model-availability-probe.sh <family> <model1> [<model2> ...]
#
# Exit codes:
#   0  — one of the candidates responded; its identifier is on stdout.
#   1  — no candidate responded (all returned 429 / capacity / network errors).
#   2  — family CLI binary not installed on this host; dispatch-skip signal.
#   64 — usage error.
#
# Known-family coverage:
#   claude — Claude Code CLI does not expose a cheap model-availability probe
#            without a full dispatch, so we only verify the binary exists and
#            emit the first candidate as-if-available. Recorded as a caveat.
#   codex  — `codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write
#            --skip-git-repo-check --model <MODEL>` with a tiny prompt (v1.6+: CLI 0.130.0 retired
#            `--full-auto`; non-interactive equivalent is the three-flag form above).
#   gemini — `gemini -p "<prompt>" -m <MODEL>`. This is the canonical use case:
#            gemini-3.1-pro-preview hit 429 across D4/D5+D6/D7.
#
# Unknown families fall through to binary-only probe. Adopters adding a new
# family should extend the case block below.

set -u

family="${1:-}"
if [[ -z "$family" ]]; then
  echo "usage: model-availability-probe.sh <family> <model1> [<model2> ...]" >&2
  exit 64
fi
shift

if [[ $# -eq 0 ]]; then
  echo "model-availability-probe: at least one model identifier required" >&2
  echo "usage: model-availability-probe.sh <family> <model1> [<model2> ...]" >&2
  exit 64
fi

probe_binary() {
  local binary="$1"
  command -v "$binary" >/dev/null 2>&1
}

probe_model() {
  local family="$1"
  local model="$2"
  case "$family" in
    claude)
      probe_binary claude || return 2
      # Claude Code does not offer a cheap model-availability endpoint; treat
      # binary presence as sufficient and emit the first candidate.
      return 0
      ;;
    codex)
      probe_binary codex || return 2
      # v1.6+: Codex CLI 0.130.0 retired `--full-auto`. Non-interactive
      # equivalent: --dangerously-bypass-approvals-and-sandbox
      # --sandbox workspace-write --skip-git-repo-check.
      codex exec \
        --dangerously-bypass-approvals-and-sandbox \
        --sandbox workspace-write \
        --skip-git-repo-check \
        --model "$model" "say 'ok'" >/dev/null 2>&1
      return $?
      ;;
    gemini)
      probe_binary gemini || return 2
      gemini -p "say 'ok'" -m "$model" >/dev/null 2>&1
      return $?
      ;;
    gpt)
      # ADR 0007 §4 + v1.6: gpt-family probes go through the codex CLI
      # substrate (codex is the only OpenAI-family non-interactive CLI
      # available locally and is authenticated as ChatGPT). The probe
      # uses the same non-interactive form the v1.6 gpt dispatch path
      # uses, with --sandbox read-only so a quick "say 'ok'" cannot
      # touch the working tree. PROVIDER_EQUIVALENCE in the verifiers
      # treats codex and gpt as same-vendor, so this shared substrate
      # is honest.
      probe_binary codex || return 2
      codex exec \
        --dangerously-bypass-approvals-and-sandbox \
        --sandbox read-only \
        --skip-git-repo-check \
        --model "$model" \
        "say 'ok'" >/dev/null 2>&1
      return $?
      ;;
    *)
      probe_binary "$family" || return 2
      # Unknown family — best-effort: binary exists, assume first candidate works.
      return 0
      ;;
  esac
}

any_binary_missing=false
for model in "$@"; do
  probe_model "$family" "$model"
  status=$?
  case "$status" in
    0)
      printf "%s\n" "$model"
      exit 0
      ;;
    2)
      any_binary_missing=true
      break
      ;;
    *)
      continue
      ;;
  esac
done

if [[ "$any_binary_missing" == "true" ]]; then
  echo "model-availability-probe: $family CLI binary not installed" >&2
  exit 2
fi

echo "model-availability-probe: $family — no model in [$*] responded" >&2
exit 1
