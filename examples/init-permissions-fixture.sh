#!/usr/bin/env bash
# Fixture for `scripts/llm-dev init-permissions` (V2-I121 / #121).
#
# Proves the frozen merge contract (docs/specs/i121-perms-spec.md, rows A1-A7)
# against throwaway temporary adopter repositories. Never writes a
# .claude/settings.json into this framework repo.
#
# NOTE: intentionally does NOT use `set -e` — fail-closed cases run the command
# expecting a non-zero exit and assert the target file is byte-unchanged.
set -uo pipefail

bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
wrapper="$bundle/scripts/llm-dev"
template="$bundle/templates/claude-permissions.json"

if ! command -v python3 >/dev/null 2>&1; then
  echo "init-permissions-fixture: SKIP (python3 missing)"
  exit 0
fi

fails=0
tmproot="$(mktemp -d)"
trap 'rm -rf "$tmproot"' EXIT

note_fail() { echo "  FAIL: $1"; fails=$((fails + 1)); }
note_ok() { echo "  ok: $1"; }

make_repo() {
  local repo="$tmproot/$1"
  mkdir -p "$repo/scripts" "$repo/templates"
  cp "$wrapper" "$repo/scripts/llm-dev"
  cp "$template" "$repo/templates/claude-permissions.json"
  chmod +x "$repo/scripts/llm-dev"
  printf '%s\n' "$repo"
}

sha() {
  python3 - "$1" <<'PY'
import hashlib, sys
print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())
PY
}

# --- A1: empty adopter repo => create with exactly the template rules --------
repo="$(make_repo a1)"
if "$repo/scripts/llm-dev" init-permissions >/dev/null; then
  python3 - "$repo/.claude/settings.json" "$template" <<'PY' && note_ok "A1 create == template rules exactly" || note_fail "A1 content"
import json, sys
s = json.load(open(sys.argv[1], encoding="utf-8"))
t = json.load(open(sys.argv[2], encoding="utf-8"))
assert s["permissions"]["allow"] == t["permissions"]["allow"], s["permissions"]["allow"]
PY
else
  note_fail "A1 command exited non-zero"
fi

# --- A2: pre-existing settings.json => append only, preserve everything ------
repo="$(make_repo a2)"
mkdir -p "$repo/.claude"
cat >"$repo/.claude/settings.json" <<'JSON'
{
  "permissions": {
    "allow": [
      "Bash(custom-safe:*)",
      "Bash(custom-safe:*)",
      "Bash(scripts/llm-dev doctor:*)"
    ],
    "deny": [
      "Bash(rm -rf:*)"
    ],
    "ask": [
      "Bash(gh pr create:*)"
    ]
  },
  "defaultMode": "acceptEdits",
  "hooks": {
    "PreToolUse": []
  },
  "theme": "dark"
}
JSON
if "$repo/scripts/llm-dev" init-permissions >/dev/null; then
  python3 - "$repo/.claude/settings.json" "$template" <<'PY' && note_ok "A2 append-only + full preservation" || note_fail "A2 content"
import json, sys
s = json.load(open(sys.argv[1], encoding="utf-8"))
t = json.load(open(sys.argv[2], encoding="utf-8"))
allow = s["permissions"]["allow"]
req = t["permissions"]["allow"]
# existing three entries preserved verbatim, in order, including the duplicate
assert allow[:3] == [
    "Bash(custom-safe:*)",
    "Bash(custom-safe:*)",
    "Bash(scripts/llm-dev doctor:*)",
], allow[:3]
# every framework rule present
for r in req:
    assert r in allow, "missing framework rule: %s" % r
# already-present framework rule not duplicated (exact-string membership)
assert allow.count("Bash(scripts/llm-dev doctor:*)") == 1, "doctor rule duplicated"
# appended tail == template order minus the already-present doctor rule
assert allow[3:] == [r for r in req if r != "Bash(scripts/llm-dev doctor:*)"], allow[3:]
# unrelated config preserved
assert s["permissions"]["deny"] == ["Bash(rm -rf:*)"], "deny changed"
assert s["permissions"]["ask"] == ["Bash(gh pr create:*)"], "ask changed"
assert s["defaultMode"] == "acceptEdits", "defaultMode changed"
assert s["hooks"] == {"PreToolUse": []}, "hooks changed"
assert s["theme"] == "dark", "unrelated theme changed"
PY
else
  note_fail "A2 command exited non-zero"
fi

# --- A4: idempotence => second invocation leaves file byte-identical ---------
h1="$(sha "$repo/.claude/settings.json")"
"$repo/scripts/llm-dev" init-permissions >/dev/null
h2="$(sha "$repo/.claude/settings.json")"
if [[ "$h1" == "$h2" ]]; then note_ok "A4 idempotent (sha256 unchanged on re-run)"; else note_fail "A4 not idempotent ($h1 != $h2)"; fi

# --- A3: settings.local.json is never read/written ---------------------------
repo="$(make_repo a3)"
mkdir -p "$repo/.claude"
printf '{"permissions":{"allow":["Bash(user-local-only:*)"]}}\n' >"$repo/.claude/settings.local.json"
local_before="$(sha "$repo/.claude/settings.local.json")"
"$repo/scripts/llm-dev" init-permissions >/dev/null
local_after="$(sha "$repo/.claude/settings.local.json")"
if [[ "$local_before" == "$local_after" && -f "$repo/.claude/settings.json" ]]; then
  note_ok "A3 settings.local.json byte-unchanged; settings.json created"
else
  note_fail "A3 settings.local.json changed or settings.json missing"
fi

# --- A5/A6/A7: fail closed on malformed data; file byte-unchanged ------------
fail_closed_case() {
  local name="$1" content="$2"
  local repo; repo="$(make_repo "$name")"
  mkdir -p "$repo/.claude"
  printf '%s' "$content" >"$repo/.claude/settings.json"
  local before after
  before="$(sha "$repo/.claude/settings.json")"
  if "$repo/scripts/llm-dev" init-permissions >/dev/null 2>&1; then
    note_fail "$name should fail closed but exited 0"
    return
  fi
  after="$(sha "$repo/.claude/settings.json")"
  if [[ "$before" == "$after" ]]; then
    note_ok "$name fails closed; file byte-unchanged"
  else
    note_fail "$name modified the file while failing"
  fi
}
fail_closed_case a5 '{ this is not valid json'
fail_closed_case a6 '{"permissions": "not-an-object"}'
fail_closed_case a7 '{"permissions": {"allow": [1, 2, 3]}}'

# --- A10: .claude is a symlink to an outside dir => reject; write nothing out -
repo="$(make_repo a10)"
outside="$tmproot/a10-outside"
mkdir -p "$outside"
ln -s "$outside" "$repo/.claude"
if "$repo/scripts/llm-dev" init-permissions >/dev/null 2>&1; then
  note_fail "A10 symlinked .claude dir should fail closed but exited 0"
elif [[ -e "$outside/settings.json" ]]; then
  note_fail "A10 wrote settings.json outside the repo via .claude symlink"
else
  note_ok "A10 symlinked .claude dir rejected; nothing written outside repo"
fi

# --- A11: .claude/settings.json is a symlink to an outside file => reject ------
repo="$(make_repo a11)"
mkdir -p "$repo/.claude"
outside="$tmproot/a11-outside"
mkdir -p "$outside"
printf '{"permissions":{"allow":["Bash(global-only:*)"]}}\n' >"$outside/global-settings.json"
before="$(sha "$outside/global-settings.json")"
ln -s "$outside/global-settings.json" "$repo/.claude/settings.json"
if "$repo/scripts/llm-dev" init-permissions >/dev/null 2>&1; then
  note_fail "A11 symlinked settings.json should fail closed but exited 0"
else
  after="$(sha "$outside/global-settings.json")"
  if [[ "$before" == "$after" ]]; then
    note_ok "A11 symlinked settings.json rejected; external target byte-unchanged"
  else
    note_fail "A11 modified external target via settings.json symlink"
  fi
fi

echo "-----------------------------------------------------------------"
if [[ "$fails" -gt 0 ]]; then
  echo "init-permissions-fixture: FAIL ($fails case(s))"
  exit 1
fi
echo "init-permissions-fixture: PASS"
