#!/usr/bin/env bash
# install-adopter.sh — v1.5.0 industrialized adopter installer.
#
# Bootstraps llm-dev-framework into an adopter repo:
#   - .llm-dev/config.yaml          (repo-relative, no absolute paths)
#   - .llm-dev/framework             (git submodule pinned to a tag,
#                                     or plain checkout when the source
#                                     has no .git, e.g. fixtures)
#   - scripts/llm-dev                (repo-local wrapper, copied verbatim
#                                     from the framework's scripts/llm-dev)
#   - AGENTS.md                      (managed activation block between
#                                     `<!-- llm-dev-framework:start -->`
#                                     and `<!-- llm-dev-framework:end -->`)
#
# Idempotent: re-running on a configured adopter is a no-op unless
# `--force` is passed. Writes only repo-relative paths into generated
# files (verify-portability invariant).
#
# Invocation (from inside the adopter repo, OR with --target):
#   bash <fw>/scripts/install-adopter.sh \
#       [--target <adopter-repo-root>] \
#       [--repo-url <url>]              # default: github.com/ohjonathan/llm-dev-framework
#       [--ref <tag-or-ref>]            # default: latest semver tag at repo-url,
#                                       # else remote default branch
#       [--from <local-fw-path>]        # offline / fixture mode (skips network)
#       [--manifest-dir <relpath>]      # default: manifests
#       [--no-agents]                   # skip AGENTS.md block insertion
#       [--force]                       # overwrite config + wrapper + re-pin
#
# Exit codes:
#   0 — install or no-op succeeded
#   1 — install failed (target not a git repo, missing source, etc.)
#   2 — required dependency missing (git)

set -euo pipefail

DEFAULT_REPO_URL="https://github.com/ohjonathan/llm-dev-framework.git"
DEFAULT_FRAMEWORK_PATH=".llm-dev/framework"
DEFAULT_CONFIG_PATH=".llm-dev/config.yaml"
DEFAULT_MANIFEST_DIR="manifests"
DEFAULT_WRAPPER_PATH="scripts/llm-dev"

usage() {
  cat <<'USAGE'
usage:
  install-adopter.sh [--target <path>] [--repo-url <url>] [--ref <ref>]
                     [--from <local-fw-path>] [--manifest-dir <relpath>]
                     [--no-agents] [--force] [-h|--help]

Bootstraps llm-dev-framework into an adopter repo. See the script
header for option semantics. Default target is $PWD.
USAGE
}

die() {
  echo "install-adopter: $*" >&2
  exit 1
}

info() {
  echo "install-adopter: $*"
}

require_cmd() {
  local name="$1"
  command -v "$name" >/dev/null 2>&1 || {
    echo "install-adopter: required command '$name' not found" >&2
    exit 2
  }
}

target=""
repo_url=""
ref=""
from_path=""
manifest_dir=""
install_agents=1
force=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      shift; target="${1:-}"
      ;;
    --repo-url)
      shift; repo_url="${1:-}"
      ;;
    --ref)
      shift; ref="${1:-}"
      ;;
    --from)
      shift; from_path="${1:-}"
      ;;
    --manifest-dir)
      shift; manifest_dir="${1:-}"
      ;;
    --no-agents)
      install_agents=0
      ;;
    --force)
      force=1
      ;;
    -h|--help)
      usage; exit 0
      ;;
    *)
      die "unknown argument: $1"
      ;;
  esac
  shift || true
done

require_cmd git

[[ -n "$target" ]] || target="$PWD"
[[ -d "$target" ]] || die "target is not a directory: $target"
target="$(cd "$target" && pwd)"

# Resolve the source framework root either from --from or from the
# bundle this script lives in.
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fw_source="$(cd "$script_dir/.." && pwd)"
if [[ -n "$from_path" ]]; then
  [[ -d "$from_path" ]] || die "--from path is not a directory: $from_path"
  fw_source="$(cd "$from_path" && pwd)"
fi

[[ -f "$fw_source/scripts/llm-dev" ]] || die "framework source missing scripts/llm-dev at $fw_source"
[[ -x "$fw_source/scripts/verify-adopter.sh" ]] || die "framework source missing executable scripts/verify-adopter.sh at $fw_source"

# Ensure target is a git work tree (must already be init'd; we do not
# git-init for the user — that should be a deliberate act).
if ! git -C "$target" rev-parse --show-toplevel >/dev/null 2>&1; then
  die "target is not a git work tree: $target (run 'git init' first)"
fi

target_root="$(git -C "$target" rev-parse --show-toplevel)"
config_path="$target_root/$DEFAULT_CONFIG_PATH"
framework_dir="$target_root/$DEFAULT_FRAMEWORK_PATH"
wrapper_path="$target_root/$DEFAULT_WRAPPER_PATH"

[[ -n "$manifest_dir" ]] || manifest_dir="$DEFAULT_MANIFEST_DIR"

# Resolve the ref (tag or branch) we will pin to. With --from, default
# to the source's HEAD tag if available, else the short SHA. Without
# --from, default to the latest semver tag at --repo-url; if no semver
# tags exist yet, fall back to the remote default branch so pre-release
# one-prompt installs still work before the first tag is cut.
resolve_ref_from_source() {
  local src="$1"
  local tag
  tag="$(git -C "$src" describe --tags --exact-match HEAD 2>/dev/null || true)"
  if [[ -n "$tag" ]]; then
    printf '%s\n' "$tag"
    return
  fi
  git -C "$src" rev-parse --short HEAD 2>/dev/null || printf 'HEAD\n'
}

resolve_latest_remote_tag() {
  local url="$1"
  local tags
  tags="$(git -c protocol.file.allow=always ls-remote --tags --refs "$url" 'v[0-9]*.[0-9]*.[0-9]*' 2>/dev/null | awk '{print $2}' | sed 's#refs/tags/##')"
  if [[ -n "$tags" ]]; then
    printf '%s\n' "$tags" | python3 -c '
import re, sys
def key(t):
    m = re.fullmatch(r"v([0-9]+)\.([0-9]+)\.([0-9]+)", t)
    return tuple(int(p) for p in m.groups()) if m else (-1, -1, -1)
tags = [l.strip() for l in sys.stdin if l.strip()]
print(sorted(tags, key=key)[-1])
'
    return
  fi

  local default_branch
  default_branch="$(
    git -c protocol.file.allow=always ls-remote --symref "$url" HEAD 2>/dev/null |
      awk '/^ref:/ { sub("refs/heads/", "", $2); print $2; exit }'
  )"
  if [[ -z "$default_branch" ]] && git -c protocol.file.allow=always ls-remote --heads "$url" main >/dev/null 2>&1; then
    default_branch="main"
  fi
  if [[ -z "$default_branch" ]] && git -c protocol.file.allow=always ls-remote --heads "$url" master >/dev/null 2>&1; then
    default_branch="master"
  fi
  [[ -n "$default_branch" ]] || return 1

  echo "install-adopter: no semver tags found at $url; falling back to remote default branch '$default_branch'" >&2
  printf '%s\n' "$default_branch"
}

if [[ -z "$repo_url" ]]; then
  if [[ -n "$from_path" ]]; then
    # In --from mode, prefer the source's origin URL if it has one;
    # otherwise leave repo_url empty. The wrapper handles a missing
    # repo_url by reading the framework checkout's origin.
    repo_url="$(git -C "$fw_source" remote get-url origin 2>/dev/null || true)"
    [[ -n "$repo_url" ]] || repo_url="$DEFAULT_REPO_URL"
  else
    repo_url="$DEFAULT_REPO_URL"
  fi
fi

if [[ -z "$ref" ]]; then
  if [[ -n "$from_path" ]]; then
    ref="$(resolve_ref_from_source "$fw_source")"
  else
    require_cmd python3
    ref="$(resolve_latest_remote_tag "$repo_url")" || die "could not resolve latest semver tag or default branch at $repo_url; pass --ref vX.Y.Z explicitly"
  fi
fi

# ---------------------------------------------------------------------------
# 1. .llm-dev/ directory + config.yaml
# ---------------------------------------------------------------------------
mkdir -p "$target_root/.llm-dev"

write_config() {
  local tmp
  tmp="$(mktemp)"
  # v1.11.1 (A4): clean the temp file if anything aborts between
  # creation and the mv. The trap references a guarded GLOBAL — a
  # single-quoted '$tmp' would expand the out-of-scope local at fire
  # time and trip set -u at normal script exit.
  _write_config_tmp="$tmp"
  trap 'rm -f "${_write_config_tmp:-}"' EXIT
  cat > "$tmp" <<CONFIG
# .llm-dev/config.yaml — generated by install-adopter.sh.
# All paths are repo-relative. Do not introduce absolute paths here.
framework_path: $DEFAULT_FRAMEWORK_PATH
framework_repo_url: $repo_url
framework_ref: $ref
manifest_dir: $manifest_dir
CONFIG
  mv "$tmp" "$config_path"
}

config_action="created"
if [[ -e "$config_path" ]]; then
  if [[ "$force" -eq 1 ]]; then
    write_config
    config_action="overwritten (--force)"
  else
    config_action="kept (already present; pass --force to overwrite)"
  fi
else
  write_config
fi
info "config $config_action: ${config_path#$target_root/}"

# ---------------------------------------------------------------------------
# 2. .llm-dev/framework — submodule (preferred) or plain checkout
# ---------------------------------------------------------------------------
have_existing_framework=0
if [[ -d "$framework_dir/.git" || -f "$framework_dir/.git" ]]; then
  have_existing_framework=1
fi

if [[ "$have_existing_framework" -eq 1 && "$force" -eq 0 ]]; then
  info "framework checkout kept: $DEFAULT_FRAMEWORK_PATH (already present; pass --force to re-pin)"
else
  if [[ "$have_existing_framework" -eq 1 && "$force" -eq 1 ]]; then
    # De-init existing submodule (or plain checkout) so we can re-add
    # cleanly. Only touches `.llm-dev/framework`.
    git -C "$target_root" submodule deinit -f -- "$DEFAULT_FRAMEWORK_PATH" >/dev/null 2>&1 || true
    rm -rf "$framework_dir" "$target_root/.git/modules/$DEFAULT_FRAMEWORK_PATH"
  fi

  # In --from mode pointing at a git work tree, prefer a submodule
  # against a file:// URL. Otherwise (no .git in source), do a plain
  # rsync-style copy with `cp -R` and skip submodule registration.
  source_is_git=0
  [[ -d "$fw_source/.git" || -f "$fw_source/.git" ]] && source_is_git=1

  if [[ -n "$from_path" && "$source_is_git" -eq 0 ]]; then
    info "framework source has no .git; installing as plain checkout (non-submodule mode)"
    mkdir -p "$framework_dir"
    # Copy contents (preserving execute bits). Exclude any pre-existing
    # .git directory just in case.
    (cd "$fw_source" && tar -cf - --exclude='./.git' .) | (cd "$framework_dir" && tar -xf -)
  else
    submodule_url="$repo_url"
    if [[ -n "$from_path" ]]; then
      submodule_url="file://$fw_source"
    fi
    git -C "$target_root" -c protocol.file.allow=always submodule add --force -b "$ref" "$submodule_url" "$DEFAULT_FRAMEWORK_PATH" 2>/dev/null \
      || git -C "$target_root" -c protocol.file.allow=always submodule add --force "$submodule_url" "$DEFAULT_FRAMEWORK_PATH"
    # Pin to ref.
    git -C "$framework_dir" fetch --tags --force origin >/dev/null 2>&1 || true
    if git -C "$framework_dir" rev-parse -q --verify "refs/tags/$ref^{commit}" >/dev/null; then
      git -C "$framework_dir" checkout --detach "$ref" >/dev/null
    elif git -C "$framework_dir" rev-parse -q --verify "$ref^{commit}" >/dev/null; then
      git -C "$framework_dir" checkout --detach "$ref" >/dev/null
    fi
  fi
  info "framework checkout installed at $DEFAULT_FRAMEWORK_PATH (ref=$ref)"
fi

# ---------------------------------------------------------------------------
# 3. scripts/llm-dev wrapper
# ---------------------------------------------------------------------------
mkdir -p "$(dirname "$wrapper_path")"
wrapper_action="created"
if [[ -e "$wrapper_path" ]]; then
  if [[ "$force" -eq 1 ]]; then
    cp "$fw_source/scripts/llm-dev" "$wrapper_path"
    wrapper_action="overwritten (--force)"
  else
    # Refresh content if it differs (idempotent upgrade).
    if ! cmp -s "$fw_source/scripts/llm-dev" "$wrapper_path"; then
      cp "$fw_source/scripts/llm-dev" "$wrapper_path"
      wrapper_action="refreshed (content drift detected)"
    else
      wrapper_action="kept (byte-identical)"
    fi
  fi
else
  cp "$fw_source/scripts/llm-dev" "$wrapper_path"
fi
chmod +x "$wrapper_path"
info "wrapper $wrapper_action: $DEFAULT_WRAPPER_PATH"

# ---------------------------------------------------------------------------
# 4. AGENTS.md managed activation block
# ---------------------------------------------------------------------------
if [[ "$install_agents" -eq 1 ]]; then
  bash "$wrapper_path" agents install
else
  info "AGENTS.md block skipped (--no-agents)"
fi

# ---------------------------------------------------------------------------
# 5. Next-step guidance
# ---------------------------------------------------------------------------
cat <<NEXT

install-adopter: complete.

Next steps:
  1. Sanity-check the install:
       (cd $target_root && bash $DEFAULT_WRAPPER_PATH doctor)
  2. Stage and commit:
       git -C $target_root add .gitmodules $DEFAULT_CONFIG_PATH \\
           $DEFAULT_FRAMEWORK_PATH $DEFAULT_WRAPPER_PATH AGENTS.md
       git -C $target_root commit -m "Adopt llm-dev-framework@$ref"
  3. Scaffold a deliverable:
       (cd $target_root && bash $DEFAULT_WRAPPER_PATH new <deliverable-id>)
  4. Update later:
       (cd $target_root && bash $DEFAULT_WRAPPER_PATH update --to latest)
NEXT
