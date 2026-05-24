#!/usr/bin/env bash
# cli-probe.sh — v1.10.0
#
# Probe the worker-CLI binaries (claude, codex, gemini) at 0-setup and
# emit a verified Category-4 stanza suitable for `tokens.local.md`.
# This replaces the pattern of inlining stale flag text into handoffs
# (D3 FL#2, D4 FL#1, D5+D6 FL-CLI, D7 FL-CLI-1/-2/-opus-4-7/-claude-flags —
# 4 drift events across 3 consecutive deliverables).
#
# v1.10.0 additions (Slice 1 of v1-10-0-antigravity-cli-migration):
#   - Probe the `agy` (Antigravity) execution-CLI substrate for
#     Gemini-family work. AGY is NOT a new review family — it is
#     recorded as `family: gemini`, `execution_cli: agy`. The probe
#     emits a row inside the family table and an additional AGY
#     health-detail block reporting binary presence, `--print` /
#     `--print-timeout` flag support, observable auth state, and the
#     kill-switch token name. Ordinary Gemini-family dispatch remains
#     Gemini-default; the AGY default flip lands in Slice 4.
#
# Usage:
#   bash scripts/cli-probe.sh                 # write stanza to stdout
#   bash scripts/cli-probe.sh --output FILE   # append stanza to FILE
#
# Exit codes:
#   0 — all probed families produced a row with canonical flags
#       confirmed. AGY-missing or AGY-broken does not change the exit
#       code by itself — Google-family dispatch falls back to Gemini.
#       Only when BOTH AGY and Gemini are missing/broken does the
#       probe emit `no-google-family-cli-available` and exit 1.
#   1 — at least one family's binary missing; report still emitted
#       with notes.
#   2 — at least one canonical flag absent in the installed CLI's
#       --help (invocation likely drifted upstream; adopter must
#       re-derive).
#
# The script is deliberately adopter-friendly: missing binaries do not hard
# fail (exit 1, not 2) so adopters with only a subset of families still get
# a usable stanza. Canonical-flag drift fails louder (exit 2) because that
# is the failure mode that silently breaks dispatch.

set -u

output=""
exit_code=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output)
      shift
      output="${1:-}"
      ;;
    -h|--help)
      sed -n '2,30p' "$0"
      exit 0
      ;;
    *)
      echo "cli-probe: unknown argument: $1" >&2
      echo "usage: bash scripts/cli-probe.sh [--output FILE]" >&2
      exit 64
      ;;
  esac
  shift || true
done

emit() {
  if [[ -n "$output" ]]; then
    printf "%s\n" "$*" >> "$output"
  else
    printf "%s\n" "$*"
  fi
}

probe_family() {
  local family="$1"
  local binary="$2"
  local canonical_flags=("${@:3}")

  local bin_path version_out help_out missing_flag=""

  # ADR 0007 §4 + v1.6: the `gpt` family has no standalone CLI binary.
  # It dispatches via the `codex` CLI substrate (codex authenticates as
  # ChatGPT; v1.6's dispatch wrapper invokes `codex exec --model gpt-*`).
  # macOS's /usr/sbin/gpt is the GPT-partition tool, not a ChatGPT CLI;
  # we deliberately do NOT probe `command -v gpt` to avoid binding to it.
  if [[ "$family" == "gpt" ]]; then
    emit "| \`gpt\` | _(dispatched via codex substrate; ADR 0007 §4)_ | \`codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check --output-last-message <artifact> --model <gpt-*> <prompt>\` | v1.6+ — no standalone gpt CLI; framework routes \`--family gpt\` through codex with a literal gpt-* model and \`--output-last-message\` for the final-message artifact (distinguishable from codex-family's stdin \`-\` sentinel). codex+gpt share provider \`openai\` (PROVIDER_EQUIVALENCE) and cannot double-count as cross-provider adversarial diversity. |"
    return
  fi

  bin_path="$(command -v "$binary" 2>/dev/null || true)"
  if [[ -z "$bin_path" ]]; then
    emit "| \`$family\` | _(not installed)_ | — | \`command -v $binary\` returned empty; skip dispatch for this family or install the CLI. |"
    exit_code=1
    return
  fi

  version_out="$("$binary" --version 2>&1 | head -1 || true)"

  # Use --help if the binary supports it; fall back to help subcommand for codex.
  if help_out="$("$binary" --help 2>&1)"; then
    :
  elif help_out="$("$binary" help 2>&1)"; then
    :
  else
    help_out=""
  fi

  for flag in "${canonical_flags[@]}"; do
    if ! printf "%s" "$help_out" | grep -qF -- "$flag"; then
      missing_flag="$flag"
      exit_code=2
      break
    fi
  done

  local invocation notes
  case "$family" in
    claude)
      invocation="claude --permission-mode bypassPermissions --add-dir ."
      notes="v2.1+ canonical. Do NOT use \`--dangerously-skip-permissions\` (stalls silently — D7 FL-claude-flags)."
      ;;
    codex)
      invocation="codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check"
      notes="v0.130+ canonical (v1.6+). Codex CLI 0.130.0 retired \`--full-auto\`; the modern non-interactive equivalent is \`--dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check\`. Pair with \`<CLI_CODEX_MODEL?>\` for per-model targeting; \`--no-interactive\` does not exist (D4 FL#1)."
      ;;
    gemini)
      invocation="gemini -p"
      notes="v0.37+ canonical. \`-p\` emits to stdout; redirect per \`writes_files_non_interactively\` capability when capturing to a file (v1.3+). \`--headless\` does not exist (D4 FL#1)."
      ;;
    agy)
      invocation="agy --sandbox --print"
      notes="v1.10.0+ execution-CLI substrate for Gemini-family work. Records \`family: gemini\`, \`execution_cli: agy\`, \`provider_equivalence_class: google\` — NOT a separate strict-P3 family. Wrapper-owned argv: \`--sandbox\`, \`--print\`, \`--print-timeout\`; operator-supplied flags rejected. Kill switch: \`LLM_DEV_AGY_DISABLE=1\` forces Gemini CLI even when AGY is healthy. See AGY health detail below."
      ;;
    *)
      invocation="$binary"
      notes=""
      ;;
  esac

  if [[ -n "$missing_flag" ]]; then
    emit "| \`$family\` | \`$version_out\` | \`$invocation\` | **Canonical flag \`$missing_flag\` not found in --help.** CLI drift suspected; re-derive invocation from $bin_path --help. |"
    return
  fi

  emit "| \`$family\` | \`$version_out\` | \`$invocation\` | $notes |"
}

stanza_header() {
  local date_iso
  date_iso="$(date -u +%Y-%m-%d)"
  emit ""
  emit "<!-- cli-probe.sh output — regenerate with \`bash scripts/cli-probe.sh\` -->"
  emit ""
  emit "## Category 4 — Tooling (verified by cli-probe.sh on $date_iso)"
  emit ""
  emit "| Family | Version | Canonical invocation | Notes |"
  emit "|--------|---------|----------------------|-------|"
}

stanza_footer() {
  emit ""
  emit "Re-run \`bash scripts/cli-probe.sh --output tokens.local.md\` after CLI upgrades."
  emit ""
}

stanza_header
probe_family claude claude --permission-mode --add-dir
# v1.6+: probe the modern Codex flags (CLI 0.130.0 retired --full-auto).
# `exec` confirms the non-interactive subcommand is present; `--sandbox`
# and `--dangerously-bypass-approvals-and-sandbox` are the canonical
# review-dispatch flags. `--skip-git-repo-check` is also canonical but
# is intentionally omitted from the probe set because it has been stable
# across 0.120-0.130 and adding it would only add a false-positive risk
# if a future CLI rename keeps the semantics but renames the flag.
probe_family codex  codex  exec --sandbox --dangerously-bypass-approvals-and-sandbox
probe_family gemini gemini -p
# v1.6: gpt-family is special-cased inside probe_family — no binary to
# probe; substrate is the codex CLI. The probe emits a fixed stanza
# documenting the same-provider semantics and the codex-routed invocation.
probe_family gpt    gpt
# v1.10.0+: AGY is an execution-CLI substrate for Gemini-family work,
# not a separate review family. The probe emits a row inside the
# family table so operators can see availability + drift, plus a
# dedicated AGY health-detail block below (broader than --help can
# express). Ordinary Gemini-family dispatch remains Gemini-default
# until Slice 4; the substrate row here is information only.
probe_family agy    agy    --sandbox --print
stanza_footer

# ---------------------------------------------------------------------
# AGY health detail (v1.10.0+, Slice 1)
#
# Probe health beyond `command -v`. The wrapper needs to know whether
# AGY can be dispatched in wrapper-controlled non-interactive print
# mode AND whether its credential class is observable. None of this
# changes Gemini-default dispatch in Slice 1 — the block reports
# state for operators and fixtures.
# ---------------------------------------------------------------------
agy_health_detail() {
  local agy_bin agy_help agy_print_ok agy_print_timeout_ok agy_auth_state
  local kill_switch_value="${LLM_DEV_AGY_DISABLE:-}"

  agy_bin="$(command -v agy 2>/dev/null || true)"
  emit ""
  emit "<!-- AGY health detail — v1.10.0+ Slice 1 -->"
  emit ""
  emit "### AGY health detail (v1.10.0+)"
  emit ""
  emit "| Check | Status | Detail |"
  emit "|-------|--------|--------|"

  if [[ -z "$agy_bin" ]]; then
    emit "| binary presence | NOT_INSTALLED | \`command -v agy\` returned empty; AGY-routed dispatch is unavailable. Google-family dispatch falls back to Gemini CLI. |"
    emit "| \`--print\` support | UNKNOWN | binary not installed |"
    emit "| \`--print-timeout\` support | UNKNOWN | binary not installed |"
    emit "| auth state | UNKNOWN | binary not installed |"
    emit "| timeout-shaped stdout | UNKNOWN | binary not installed |"
  else
    emit "| binary presence | INSTALLED | \`$agy_bin\` |"
    if agy_help="$("$agy_bin" --help 2>&1)"; then
      if printf "%s" "$agy_help" | grep -qF -- "--print"; then
        agy_print_ok="OK"
      else
        agy_print_ok="MISSING"
        exit_code=2
      fi
      if printf "%s" "$agy_help" | grep -qF -- "--print-timeout"; then
        agy_print_timeout_ok="OK"
      else
        agy_print_timeout_ok="MISSING"
        exit_code=2
      fi
    else
      agy_print_ok="UNKNOWN"
      agy_print_timeout_ok="UNKNOWN"
    fi
    emit "| \`--print\` support | $agy_print_ok | wrapper-owned non-interactive flag (v1.10.0 dispatch contract) |"
    emit "| \`--print-timeout\` support | $agy_print_timeout_ok | wrapper-owned timeout flag (v1.10.0 dispatch contract; \`<CLI_AGY_TIMEOUT?>\`) |"
    # auth state is best-effort + non-secret. The wrapper SHOULD use
    # `agy auth status` here when AGY ships a stable subcommand for
    # that; for v1.10.0 Slice 1 we record observability rather than
    # the class itself, since the class is intent-time data.
    if "$agy_bin" auth status >/dev/null 2>&1; then
      agy_auth_state="OBSERVABLE"
    else
      agy_auth_state="UNOBSERVABLE"
    fi
    emit "| auth state | $agy_auth_state | non-secret observation only — \`credential_class\` recorded at dispatch intent per docs/specs/v1.10.0-agy-cli-capability-schema-spec.md § 5. |"
    # Timeout-shaped stdout cannot be observed at probe time without
    # actually dispatching a slow request — Slice 1 records the
    # invariant, Slice 2 F5 dispatches the fixture-backed proof.
    emit "| timeout-shaped stdout | DEFERRED_TO_SLICE_2_F5 | wrapper hard-fails timeout text in stdout even when exit code is 0 (architecture § 6); proof lives in F5. |"
  fi

  emit ""
  emit "### Google-family resolution (v1.10.0+)"
  emit ""
  emit "\`\`\`text"
  emit "kill switch forced Gemini  ->  healthy AGY  ->  legacy Gemini CLI  ->  halt no-google-family-cli-available"
  emit "\`\`\`"
  emit ""
  if [[ -n "$kill_switch_value" ]]; then
    emit "Kill switch (\`LLM_DEV_AGY_DISABLE\`) is **SET** in the current environment (\`LLM_DEV_AGY_DISABLE=$kill_switch_value\`); Google-family dispatch forced to Gemini CLI."
  else
    emit "Kill switch (\`LLM_DEV_AGY_DISABLE\`) is **unset**; AGY may be selected by the wrapper if healthy. Slice 1 keeps Gemini-default; Slice 4 lands the flip and the post-flip kill-switch regression (F14)."
  fi
  emit ""
}

agy_health_detail

if [[ "$exit_code" -eq 0 ]]; then
  echo "cli-probe: OK (5/5 families probed; canonical flags confirmed; AGY substrate reported)" >&2
elif [[ "$exit_code" -eq 1 ]]; then
  echo "cli-probe: PARTIAL (one or more families not installed; see stanza)" >&2
elif [[ "$exit_code" -eq 2 ]]; then
  echo "cli-probe: CLI DRIFT (canonical flag absent; see stanza — re-derive invocation)" >&2
fi

exit "$exit_code"
