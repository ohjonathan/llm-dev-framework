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
# First-run route-profile setup (RP-1b / RPUX-1b) — populates
# .llm-dev/routes.yaml, the operator-owned route profile:
#       [--setup-routes]                # also run first-run route setup
#       [--non-interactive]             # never prompt; use flags/env/defaults
#       [--enabled-family <claude|...>] # repeatable; default: claude
#       [--profile-id <token>]          # default: adopter-default
#       [--operator-id <id>]            # created_by.id; default: local-operator
#   env LLMDEV_SETUP_UPDATED_AT=<ts>    # frozen updated_at (RFC3339 Z); the only
#                                       # non-deterministic input is pinned here so
#                                       # the non-interactive path is reproducible
#                                       # (SC-7: same inputs -> byte-identical).
#
# RP-1b SCOPE (hard boundary): setup ONLY emits and schema-validates the
# route profile. It performs ZERO dispatch-time resolution — no route
# traversal, no eligibility computation, no model dispatch. Resolution is
# RP-3's job, not setup's.
#
# Exit codes:
#   0 — install or no-op succeeded
#   1 — install failed (target not a git repo, missing source, invalid
#       generated routes.yaml, etc.)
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
                     [--no-agents] [--force]
                     [--setup-routes [--non-interactive]
                                     [--enabled-family <family>]...
                                     [--profile-id <token>]
                                     [--operator-id <id>]]
                     [-h|--help]

Bootstraps llm-dev-framework into an adopter repo. With --setup-routes,
also runs first-run route-profile setup that writes (and schema-validates)
.llm-dev/routes.yaml. Setup emits/validates the profile only; it performs
ZERO dispatch-time resolution. See the script header for option semantics.
Default target is $PWD.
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
setup_routes_flag=0
non_interactive=0
profile_id=""
operator_id=""
enabled_families=()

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
    --setup-routes)
      setup_routes_flag=1
      ;;
    --non-interactive)
      non_interactive=1
      ;;
    --enabled-family)
      shift; enabled_families+=("${1:-}")
      ;;
    --profile-id)
      shift; profile_id="${1:-}"
      ;;
    --operator-id)
      shift; operator_id="${1:-}"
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
# 4b. First-run route-profile setup (RP-1b / RPUX-1b)
#
# Populates .llm-dev/routes.yaml — the operator-owned route profile — with
# either an interactive prompt flow or a deterministic non-interactive path
# (flags/env, for CI and fixtures). The generated profile is validated
# against the FROZEN manifest/route-profile.schema.yaml.
#
# SCOPE WALL (RP-1b): this function ONLY emits and validates the profile.
# It does NOT resolve a route, traverse route_order, compute eligibility,
# or dispatch a model. There is intentionally no call to any dispatch /
# resolve / eligibility script anywhere in this file. Route resolution is
# RP-3; capability assessment is RP-2; neither runs at setup time.
# ---------------------------------------------------------------------------

# Per-family route stanza for the generated profile. Emits a conservative,
# auto-policy, halt-and-ask, provider-egress route keyed deterministically
# off the family token so the same family always yields byte-identical YAML.
# These are first-party-native defaults; the operator edits routes.yaml
# afterward to add pins, connectors, or extra routes.
emit_family_route() {
  local fam="$1"
  local route_id serving_provider execution_cli wire_protocol cred_env public_url label hash
  case "$fam" in
    claude)
      serving_provider="anthropic"; execution_cli="claude"; wire_protocol="anthropic-native"
      cred_env="ANTHROPIC_API_KEY"; public_url="https://api.anthropic.com"; label="anthropic" ;;
    gemini)
      serving_provider="google"; execution_cli="gemini"; wire_protocol="gemini-native"
      cred_env="GEMINI_API_KEY"; public_url="https://generativelanguage.googleapis.com"; label="google" ;;
    codex|gpt)
      serving_provider="openai"; execution_cli="$fam"; wire_protocol="openai-native"
      cred_env="OPENAI_API_KEY"; public_url="https://api.openai.com"; label="openai" ;;
    qwen)
      serving_provider="alibaba"; execution_cli="qwen"; wire_protocol="openai-compatible"
      cred_env="DASHSCOPE_API_KEY"; public_url="https://dashscope.aliyuncs.com"; label="alibaba" ;;
    glm)
      serving_provider="zhipu"; execution_cli="glm"; wire_protocol="openai-compatible"
      cred_env="ZHIPUAI_API_KEY"; public_url="https://open.bigmodel.cn"; label="zhipu" ;;
    kimi)
      serving_provider="moonshot"; execution_cli="kimi"; wire_protocol="openai-compatible"
      cred_env="MOONSHOT_API_KEY"; public_url="https://api.moonshot.cn"; label="moonshot" ;;
    *)
      die "setup-routes: unsupported family '$fam' (must be one of: claude gemini codex gpt qwen glm kimi)" ;;
  esac
  route_id="${fam}-native"
  # Deterministic placeholder audit hash: stable per (family,label), never a secret.
  hash="$(printf 'route-profile:%s:%s' "$fam" "$label" | shasum -a 256 | awk '{print $1}')"
  cat <<ROUTE
  - route_id: $route_id
    family: $fam
    serving_provider: $serving_provider
    execution_cli: $execution_cli
    wire_protocol: $wire_protocol
    model_policy:
      mode: auto
    failure_policy:
      mode: halt-and-ask
      cross_family_boundary: forbid
      cross_provider_boundary: forbid
      cross_trust_boundary: forbid
    credential_refs:
      env:
        - name: $cred_env
    endpoint_origin:
      mode: public
      label: $label
      hash: sha256:$hash
      public_url: $public_url
    execution_risk:
      workspace_access: read-only
      network_access: provider-egress
      shell_permissions: none
      secret_path_access: env-refs-only
      sandbox_policy: host-default
ROUTE
}

# Generate the full routes.yaml body to stdout from resolved inputs.
# Pure function of its arguments + the LLMDEV_SETUP_UPDATED_AT env var:
# no clock reads, no randomness, no network — same inputs => identical bytes.
generate_routes_yaml() {
  local prof_id="$1" op_id="$2" updated_at="$3"; shift 3
  local families=("$@")
  printf '%s\n' "# .llm-dev/routes.yaml — operator-owned route profile."
  printf '%s\n' "# Generated by install-adopter.sh --setup-routes (RP-1b first-run setup)."
  printf '%s\n' "# Edit freely: add pins, connector routes, or role/phase preferences."
  printf '%s\n' "schema_version: 1"
  printf 'profile_id: %s\n' "$prof_id"
  printf '%s\n' "created_by:"
  printf '%s\n' "  actor_type: operator"
  printf '  id: %s\n' "$op_id"
  printf 'updated_at: %s\n' "$updated_at"
  printf '%s\n' "enabled_families:"
  local fam
  for fam in "${families[@]}"; do
    printf '  - %s\n' "$fam"
  done
  printf '%s\n' "routes:"
  for fam in "${families[@]}"; do
    emit_family_route "$fam"
  done
  printf '%s\n' "preferences:"
  printf '%s\n' "  family_defaults:"
  for fam in "${families[@]}"; do
    printf '    - family: %s\n' "$fam"
    printf '%s\n' "      route_order:"
    printf '        - %s-native\n' "$fam"
  done
}

setup_routes() {
  local routes_path="$target_root/.llm-dev/routes.yaml"

  # Idempotency: never clobber an existing profile unless --force.
  if [[ -e "$routes_path" && "$force" -eq 0 ]]; then
    info "routes setup: kept $routes_path (already present; pass --force to regenerate)"
    return 0
  fi

  # Resolve inputs. Interactive mode prompts only for the values not already
  # supplied by flags; non-interactive mode uses flags/env/defaults and never
  # reads stdin. A non-TTY stdin is treated as non-interactive (CI safety).
  local prof_id="$profile_id" op_id="$operator_id"
  # Copy the (possibly empty) flag-provided family list. The guarded
  # expansion is required under `set -u` with macOS bash 3.2, where an
  # empty-array `[@]` expansion is treated as unbound.
  local families=()
  if [[ "${#enabled_families[@]}" -gt 0 ]]; then
    families=("${enabled_families[@]}")
  fi
  local interactive=1
  if [[ "$non_interactive" -eq 1 || ! -t 0 ]]; then
    interactive=0
  fi

  if [[ "$interactive" -eq 1 ]]; then
    info "routes setup: first-run interactive route-profile setup"
    if [[ -z "$prof_id" ]]; then
      read -r -p "  profile_id [adopter-default]: " prof_id || true
    fi
    if [[ -z "$op_id" ]]; then
      read -r -p "  operator id [local-operator]: " op_id || true
    fi
    if [[ "${#families[@]}" -eq 0 ]]; then
      local fam_line
      read -r -p "  enabled families (space-separated) [claude]: " fam_line || true
      if [[ -n "$fam_line" ]]; then
        # shellcheck disable=SC2206  # intentional word-split on user input
        families=($fam_line)
      fi
    fi
  fi

  # Defaults (identical for interactive-empty and non-interactive paths).
  [[ -n "$prof_id" ]] || prof_id="adopter-default"
  [[ -n "$op_id" ]] || op_id="local-operator"
  if [[ "${#families[@]}" -eq 0 ]]; then
    families=("claude")
  fi

  # The ONLY non-deterministic input is the timestamp. Pin it via env so the
  # non-interactive path is reproducible (SC-7). When unset, fall back to the
  # current UTC time (real installs); CI/fixtures always set it.
  local updated_at="${LLMDEV_SETUP_UPDATED_AT:-}"
  if [[ -z "$updated_at" ]]; then
    updated_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  fi

  # Atomically write the generated profile. The temp file keeps a `.yaml`
  # suffix so check-jsonschema infers YAML (it format-detects by extension;
  # a bare mktemp name would be parsed as JSON and fail). We mint the temp
  # under a private dir and clean the whole dir on exit.
  local tmp_dir tmp
  tmp_dir="$(mktemp -d)"
  tmp="$tmp_dir/routes.yaml"
  _setup_routes_tmp="$tmp_dir"
  trap 'rm -rf "${_setup_routes_tmp:-}"' EXIT
  generate_routes_yaml "$prof_id" "$op_id" "$updated_at" "${families[@]}" > "$tmp"

  # Validate the GENERATED profile against the FROZEN schema before committing
  # it to the adopter tree. Invalid output is a hard failure (exit 1) — we
  # never leave a malformed routes.yaml behind.
  local verifier="$fw_source/scripts/verify-route-profile.sh"
  if [[ -x "$verifier" ]] || [[ -f "$verifier" ]]; then
    if ! bash "$verifier" "$tmp" >/dev/null 2>&1; then
      # Re-run without suppression so the operator sees the diagnostics.
      bash "$verifier" "$tmp" >&2 || true
      rm -rf "$tmp_dir"; _setup_routes_tmp=""
      die "routes setup: generated routes.yaml failed schema/semantic validation (not written)"
    fi
  else
    info "routes setup: verify-route-profile.sh unavailable; skipping post-generation validation"
  fi

  mv "$tmp" "$routes_path"
  rm -rf "$tmp_dir"
  _setup_routes_tmp=""
  info "routes setup: wrote ${routes_path#"$target_root"/} (families: ${families[*]})"
  info "routes setup: emit/validate only — zero dispatch-time resolution performed"
}

if [[ "$setup_routes_flag" -eq 1 ]]; then
  setup_routes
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
