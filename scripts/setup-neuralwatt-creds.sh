#!/usr/bin/env bash
# setup-neuralwatt-creds.sh — interactively provision NeuralWatt route creds for
# the attested GLM (OpenCode/Neuralwatt) strict-P3 route.
#
# What it does:
#   1. Prompts for NEURALWATT_BASE_URL (visible) and NEURALWATT_API_KEY (hidden).
#   2. Writes a gitignored per-repo env file (.llm-dev/neuralwatt.env, mode 0600).
#   3. Confirms it is gitignored and that both vars load (presence only).
#   4. Optionally stores them in the macOS Keychain + adds a ~/.zshenv loader so
#      ALL future terminal-launched sessions inherit them automatically.
#
# It NEVER prints the secret values and NEVER commits anything. Creds flow to the
# framework by env-var NAME only (route_redaction.py treats NEURALWATT_* as
# secrets, so a leaked value fails the redaction gate).
#
# Run from anywhere:  bash scripts/setup-neuralwatt-creds.sh

set -euo pipefail

# --- locate the repo root from the script's own location (robust to cwd) ---
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if ! repo_root="$(git -C "$script_dir" rev-parse --show-toplevel 2>/dev/null)"; then
  echo "Could not find a git repo from $script_dir." >&2
  read -r -p "Enter the llm-dev-framework repo path: " repo_root
fi
if [ ! -d "$repo_root/.git" ]; then
  echo "Not a git repository: $repo_root" >&2
  exit 1
fi

env_dir="$repo_root/.llm-dev"
env_file="$env_dir/neuralwatt.env"

echo "NeuralWatt route credential setup"
echo "  repo:   $repo_root"
echo "  target: $env_file  (gitignored)"
echo

if [ -f "$env_file" ]; then
  read -r -p "$env_file already exists. Overwrite? [y/N] " ow
  case "$ow" in
    [yY]|[yY][eE][sS]) ;;
    *) echo "Aborted; nothing changed."; exit 0 ;;
  esac
fi

# --- prompt for inputs ---
read -r -p "NEURALWATT_BASE_URL (endpoint, e.g. https://api.neuralwatt.com/...): " base_url
case "$base_url" in
  https://*) ;;
  "") echo "Base URL is required. Aborting." >&2; exit 1 ;;
  *) echo "  note: base URL does not start with https:// — continuing anyway." ;;
esac

# read the key WITHOUT echoing it (not shown on screen, not in shell history)
read -r -s -p "NEURALWATT_API_KEY (input hidden): " api_key
echo
if [ -z "$api_key" ]; then
  echo "API key is required. Aborting." >&2
  exit 1
fi

# --- write the per-repo env file at mode 0600 (%q keeps special chars safe) ---
mkdir -p "$env_dir"
old_umask="$(umask)"
umask 177
{
  printf '%s\n' "# NeuralWatt creds for the attested GLM (OpenCode) strict-P3 route."
  printf '%s\n' "# Gitignored — never commit. Framework references these by NAME only."
  printf 'export NEURALWATT_BASE_URL=%q\n' "$base_url"
  printf 'export NEURALWATT_API_KEY=%q\n' "$api_key"
} > "$env_file"
umask "$old_umask"
chmod 600 "$env_file"

# --- confirm gitignored ---
if git -C "$repo_root" check-ignore "$env_file" >/dev/null 2>&1; then
  echo "wrote $env_file (mode 0600) — confirmed gitignored."
else
  echo "WARNING: $env_file is NOT gitignored. Add '.llm-dev/*.env' to .gitignore" >&2
  echo "         before committing anything in this repo." >&2
fi

# --- verify both vars load (presence only; values never printed) ---
if (
  set +u
  # shellcheck disable=SC1090
  . "$env_file"
  [ -n "${NEURALWATT_BASE_URL:-}" ] && [ -n "${NEURALWATT_API_KEY:-}" ]
); then
  echo "verified: both vars load (presence only — values not shown)."
else
  echo "ERROR: vars did not load from $env_file." >&2
  exit 1
fi

echo
echo "This repo's sessions: run  'source .llm-dev/neuralwatt.env'  before dispatch,"
echo "or tell the Wave 0 session: 'method: source .llm-dev/neuralwatt.env'."
echo

# --- optional: persistent setup for ALL future sessions ---
read -r -p "Also store in macOS Keychain + load via ~/.zshenv for ALL future sessions? [y/N] " ans
case "$ans" in
  [yY]|[yY][eE][sS])
    # -U upserts. Value passed via -w; on a single-user machine the brief argv
    # exposure is acceptable. (Omit the value to be prompted instead, if preferred.)
    security add-generic-password -U -a "$USER" -s NEURALWATT_BASE_URL -w "$base_url" \
      || { echo "Keychain store failed for NEURALWATT_BASE_URL." >&2; }
    security add-generic-password -U -a "$USER" -s NEURALWATT_API_KEY  -w "$api_key" \
      || { echo "Keychain store failed for NEURALWATT_API_KEY." >&2; }

    zshenv="$HOME/.zshenv"
    marker="# >>> llm-dev neuralwatt creds (keychain loader) >>>"
    if grep -qF "$marker" "$zshenv" 2>/dev/null; then
      echo "Keychain updated. (~/.zshenv loader already present.)"
    else
      # Quoted delimiter: written literally, evaluated only when ~/.zshenv runs.
      cat >> "$zshenv" <<'ZSHENV_LOADER'

# >>> llm-dev neuralwatt creds (keychain loader) >>>
if [ -z "${NEURALWATT_API_KEY:-}" ]; then
  export NEURALWATT_BASE_URL="$(security find-generic-password -a "$USER" -s NEURALWATT_BASE_URL -w 2>/dev/null)"
  export NEURALWATT_API_KEY="$(security find-generic-password -a "$USER" -s NEURALWATT_API_KEY -w 2>/dev/null)"
fi
# <<< llm-dev neuralwatt creds (keychain loader) <<<
ZSHENV_LOADER
      echo "Stored in Keychain and added the loader to $zshenv."
    fi
    echo "New terminals (or 'exec zsh') load these automatically; already-running"
    echo "sessions need a fresh launch to inherit them."
    ;;
  *)
    echo "Skipped persistent setup — the per-repo file covers this repo's sessions."
    ;;
esac

# defensive: drop in-memory copies
unset api_key base_url
echo
echo "Done."
