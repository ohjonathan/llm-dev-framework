#!/usr/bin/env bash
# cli-probe.sh — v1.3
#
# Probe the worker-CLI binaries (claude, codex, gemini) at 0-setup and
# emit a verified Category-4 stanza suitable for `tokens.local.md`.
# This replaces the pattern of inlining stale flag text into handoffs
# (D3 FL#2, D4 FL#1, D5+D6 FL-CLI, D7 FL-CLI-1/-2/-opus-4-7/-claude-flags —
# 4 drift events across 3 consecutive deliverables).
#
# Usage:
#   bash scripts/cli-probe.sh                       # write stanza to stdout
#   bash scripts/cli-probe.sh --output FILE         # append stanza to FILE
#   bash scripts/cli-probe.sh --manifest MANIFEST   # apply R-27 version-signature gate
#
# Exit codes:
#   0 — all 3 families probed and canonical flags confirmed.
#   1 — at least one family's binary missing; report still emitted with notes.
#   2 — at least one canonical flag absent in the installed CLI's --help
#       (invocation likely drifted upstream; adopter must re-derive), OR
#       (v1.9.7+) a family with a declared
#       `cli_capability_matrix.<family>.expected_version_regex` produced a
#       `--version` first line that did not match the regex (R-27 /
#       cli-version-signature-mismatch). The diagnostic line in the
#       Category-4 stanza distinguishes mismatch from flag drift.
#
# The script is deliberately adopter-friendly: missing binaries do not hard
# fail (exit 1, not 2) so adopters with only a subset of families still get
# a usable stanza. Canonical-flag drift and R-27 version-signature mismatch
# fail louder (exit 2) because both are failure modes that silently break
# dispatch.
#
# R-27 (v1.9.7+): when `--manifest <path>` is passed and the manifest
# declares `cli_capability_matrix.<family>.expected_version_regex`, the
# probe enforces the same per-family `--version` signature gate that
# `dispatch-family-review.sh --manifest <path>` enforces at dispatch
# time. Without `--manifest`, the gate is silent and behavior is
# unchanged from v1.9.6.

set -u

output=""
manifest_path=""
exit_code=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output)
      shift
      output="${1:-}"
      ;;
    --manifest)
      shift
      manifest_path="${1:-}"
      ;;
    -h|--help)
      sed -n '2,40p' "$0"
      exit 0
      ;;
    *)
      echo "cli-probe: unknown argument: $1" >&2
      echo "usage: bash scripts/cli-probe.sh [--output FILE] [--manifest MANIFEST]" >&2
      exit 64
      ;;
  esac
  shift || true
done

if [[ -n "$manifest_path" && ! -f "$manifest_path" ]]; then
  echo "cli-probe: refusing — --manifest path does not exist: $manifest_path" >&2
  exit 64
fi

# R-27 (v1.9.7+) — look up cli_capability_matrix.<family>.expected_version_regex
# from the manifest. The probe iterates wrapper-binary family stems
# (`claude`, `codex`, `gemini`) but adopter manifests typically key
# `cli_capability_matrix` by orchestrator family variant (e.g.
# `claude-opus`, `claude-sonnet`). When no direct stem entry declares a
# regex, fall back to scanning matrix keys that start with `<stem>-`
# and reuse the first declared regex; conflicting variant regexes emit
# a stderr WARN and the deterministic-first (alphabetical) regex wins.
#
# Emits a multi-line token on REGEX hits:
#     REGEX
#     <regex>
#     <matched manifest key>
# and a single-line token otherwise:
#   ""                 — manifest not supplied OR neither stem nor any
#                        `<stem>-*` variant present in matrix
#   "WARN_NO_REGEX"    — at least one matching entry exists (stem or
#                        variant) but none declared `expected_version_regex`
#   "ERR:<message>"    — manifest load / schema error
r27_lookup_regex() {
  local family="$1"
  if [[ -z "$manifest_path" ]]; then
    return 0
  fi
  python3 - "$manifest_path" "$family" <<'PY'
import sys, yaml
manifest_path, family = sys.argv[1:3]
try:
    with open(manifest_path) as f:
        m = yaml.safe_load(f) or {}
except Exception as exc:
    print("ERR:manifest-load-failed:" + str(exc), end="")
    sys.exit(0)
capmat = m.get("cli_capability_matrix") or {}
if not isinstance(capmat, dict):
    print("ERR:cli_capability_matrix is not a mapping", end="")
    sys.exit(0)

def regex_of(entry, key):
    if not isinstance(entry, dict):
        return None, "ERR:cli_capability_matrix." + key + " is not a mapping"
    regex = entry.get("expected_version_regex")
    if regex in (None, ""):
        return None, None
    if not isinstance(regex, str):
        return None, "ERR:cli_capability_matrix." + key + ".expected_version_regex must be a string"
    return regex, None

candidates = []
direct = capmat.get(family)
if direct is not None:
    candidates.append((family, direct))
variant_keys = sorted(k for k in capmat
                      if isinstance(k, str) and k.startswith(family + "-"))
for vk in variant_keys:
    candidates.append((vk, capmat.get(vk)))

if not candidates:
    print("", end="")
    sys.exit(0)

found = []
for key, entry in candidates:
    regex, err = regex_of(entry, key)
    if err is not None:
        print(err, end="")
        sys.exit(0)
    if regex is not None:
        found.append((key, regex))

if not found:
    print("WARN_NO_REGEX", end="")
    sys.exit(0)

distinct = sorted({r for _, r in found})
if len(distinct) > 1:
    keys_listing = ", ".join(k for k, _ in found)
    print(("cli-probe: WARN: cli_capability_matrix." + family
           + "* variants disagree on expected_version_regex ("
           + keys_listing
           + "); using first deterministic (" + found[0][0]
           + " → '" + found[0][1] + "'). See R-27."), file=sys.stderr)

print("REGEX")
print(found[0][1])
print(found[0][0], end="")
PY
}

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
    # Only escalate to PARTIAL (exit 1); never downgrade an already-set hard
    # failure (exit 2 from canonical-flag drift OR R-27 cli-version-signature
    # mismatch on an earlier family in the iteration).
    if [[ "$exit_code" -lt 1 ]]; then
      exit_code=1
    fi
    return
  fi

  version_out="$("$binary" --version 2>&1 | head -1 || true)"

  # R-27 (v1.9.7+) per-family --version signature gate. Only fires when
  # the caller passed --manifest <path>. Mismatch sets exit_code=2 and
  # records a distinguishing diagnostic in the Category-4 stanza row.
  # The lookup function may return a multi-line REGEX token where line
  # 2 is the regex and line 3 is the matched manifest key (e.g.
  # `claude-sonnet` when probing `claude` against a variant-keyed
  # matrix).
  local r27_token="" r27_first_line="" r27_regex="" r27_matched_key="" r27_mismatch=""
  if [[ -n "$manifest_path" ]]; then
    r27_token="$(r27_lookup_regex "$family")"
    r27_first_line="$(printf '%s' "$r27_token" | head -n1)"
    case "$r27_first_line" in
      "")
        :
        ;;
      WARN_NO_REGEX)
        echo "cli-probe: WARN: cli_capability_matrix.$family (or any $family-* variant) declared but no expected_version_regex — passive provenance only. See R-27." >&2
        ;;
      REGEX)
        r27_regex="$(printf '%s' "$r27_token" | sed -n '2p')"
        r27_matched_key="$(printf '%s' "$r27_token" | sed -n '3p')"
        if ! printf '%s' "$version_out" | grep -qE "$r27_regex"; then
          r27_mismatch="$r27_regex"
          exit_code=2
        fi
        ;;
      ERR:*)
        echo "cli-probe: refusing — ${r27_first_line#ERR:}" >&2
        exit 64
        ;;
      *)
        echo "cli-probe: refusing — R-27 lookup returned unexpected token: $r27_first_line" >&2
        exit 64
        ;;
    esac
  fi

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
    *)
      invocation="$binary"
      notes=""
      ;;
  esac

  if [[ -n "$r27_mismatch" ]]; then
    emit "| \`$family\` | \`$version_out\` | \`$invocation\` | **cli-version-signature-mismatch (R-27)**: matched manifest key \`$r27_matched_key\`; expected regex \`$r27_mismatch\` did not match \`--version\` first line. Verify the resolved binary at $bin_path is the real $family CLI (not a shim), or update the manifest's \`cli_capability_matrix.$r27_matched_key.expected_version_regex\` if the upstream version-string format changed. |"
    return
  fi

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
stanza_footer

if [[ "$exit_code" -eq 0 ]]; then
  echo "cli-probe: OK (4/4 families probed; canonical flags confirmed)" >&2
elif [[ "$exit_code" -eq 1 ]]; then
  echo "cli-probe: PARTIAL (one or more families not installed; see stanza)" >&2
elif [[ "$exit_code" -eq 2 ]]; then
  echo "cli-probe: CLI DRIFT or R-27 cli-version-signature-mismatch (see stanza — re-derive invocation, replace binary, or update manifest regex)" >&2
fi

exit "$exit_code"
