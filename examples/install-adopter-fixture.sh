#!/usr/bin/env bash
# install-adopter-fixture.sh — v1.5.0 regression for the industrialized
# adopter installer + repo-local wrapper.
#
# Builds a throwaway adopter repo in $(mktemp -d), points the installer
# at the framework via --from <bundle> (so no network is needed), and
# asserts the documented install/idempotency/wrapper/AGENTS/update
# behavior. Cleans up on success and failure.
#
# Wired into scripts/verify-all.sh.
#
# Exit codes:
#   0 — every assertion passed
#   1 — at least one assertion failed
#   2 — required tool missing (git)

set -uo pipefail

if ! command -v git >/dev/null 2>&1; then
  echo "install-adopter-fixture: git not installed — skip" >&2
  exit 2
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

adopter=""
plain_adopter=""
no_tag_adopter=""
other_repo=""
sandbox_bundle=""
plain_source=""
no_tag_bundle=""
cleanup() {
  local code=$?
  if [[ -n "$adopter" && -d "$adopter" ]]; then
    chmod -R +w "$adopter" 2>/dev/null || true
    rm -rf "$adopter"
  fi
  if [[ -n "$plain_adopter" && -d "$plain_adopter" ]]; then
    chmod -R +w "$plain_adopter" 2>/dev/null || true
    rm -rf "$plain_adopter"
  fi
  if [[ -n "$no_tag_adopter" && -d "$no_tag_adopter" ]]; then
    chmod -R +w "$no_tag_adopter" 2>/dev/null || true
    rm -rf "$no_tag_adopter"
  fi
  if [[ -n "$other_repo" && -d "$other_repo" ]]; then
    chmod -R +w "$other_repo" 2>/dev/null || true
    rm -rf "$other_repo"
  fi
  if [[ -n "$sandbox_bundle" && -d "$sandbox_bundle" ]]; then
    chmod -R +w "$sandbox_bundle" 2>/dev/null || true
    rm -rf "$sandbox_bundle"
  fi
  if [[ -n "$plain_source" && -d "$plain_source" ]]; then
    chmod -R +w "$plain_source" 2>/dev/null || true
    rm -rf "$plain_source"
  fi
  if [[ -n "$no_tag_bundle" && -d "$no_tag_bundle" ]]; then
    chmod -R +w "$no_tag_bundle" 2>/dev/null || true
    rm -rf "$no_tag_bundle"
  fi
  exit "$code"
}
trap cleanup EXIT INT TERM

fails=0
assert() {
  local desc="$1" status="$2"
  if [[ "$status" -eq 0 ]]; then
    echo "  PASS $desc"
  else
    echo "  FAIL $desc" >&2
    fails=$((fails + 1))
  fi
}

# ---------------------------------------------------------------------------
# Build a sandbox copy of the bundle as a throwaway git repo so we can
# (a) tag it for the `update --to <ref>` test without touching the live
# bundle, (b) use it as a file:// submodule source. Copy excludes .git
# to avoid polluting our sandbox with the live bundle's history.
# ---------------------------------------------------------------------------
sandbox_bundle="$(mktemp -d 2>/dev/null || mktemp -d -t fixture)"
(cd "$bundle" && tar -cf - --exclude='./.git' --exclude='./review-board' --exclude='./docs/logs' .) \
  | (cd "$sandbox_bundle" && tar -xf -)

git -C "$sandbox_bundle" -c init.defaultBranch=main init -q
git -C "$sandbox_bundle" -c user.email=fixture@example.com -c user.name=fixture add -A
git -C "$sandbox_bundle" -c user.email=fixture@example.com -c user.name=fixture commit -q -m "fixture base"
git -C "$sandbox_bundle" tag v9.9.9-fixture-a
# Make a tiny edit and tag a second version so `update --to v9.9.9-fixture-b`
# actually moves HEAD.
echo "# fixture marker" >> "$sandbox_bundle/README.md"
git -C "$sandbox_bundle" -c user.email=fixture@example.com -c user.name=fixture commit -aq -m "fixture v2"
git -C "$sandbox_bundle" tag v9.9.9-fixture-b

# Build a second remote-like git repo with no semver tags to exercise
# the installer's pre-release fallback from "latest tag" to remote
# default branch.
no_tag_bundle="$(mktemp -d 2>/dev/null || mktemp -d -t no-tag-fixture)"
(cd "$sandbox_bundle" && tar -cf - --exclude='./.git' .) | (cd "$no_tag_bundle" && tar -xf -)
git -C "$no_tag_bundle" -c init.defaultBranch=main init -q
git -C "$no_tag_bundle" -c user.email=fixture@example.com -c user.name=fixture add -A
git -C "$no_tag_bundle" -c user.email=fixture@example.com -c user.name=fixture commit -q -m "fixture no-tag base"

# ---------------------------------------------------------------------------
# Build the throwaway adopter repo.
# ---------------------------------------------------------------------------
adopter="$(mktemp -d 2>/dev/null || mktemp -d -t adopter)"
git -C "$adopter" -c init.defaultBranch=main init -q
# Set local identity so `git submodule add` / commits succeed under any
# CI user without a global gitconfig.
git -C "$adopter" config user.email "fixture@example.com"
git -C "$adopter" config user.name  "fixture"

echo "install-adopter-fixture: adopter=$adopter"
echo "install-adopter-fixture: sandbox_bundle=$sandbox_bundle"

# 1. Install (initial, --no-agents so AGENTS step is exercised separately).
status=0
bash "$bundle/scripts/install-adopter.sh" \
  --target "$adopter" \
  --from "$sandbox_bundle" \
  --ref v9.9.9-fixture-a \
  --no-agents >/dev/null 2>&1 || status=$?
assert "installer exits 0 on initial install" "$status"

# 2. Config exists and uses the documented relative framework_path.
status=0
[[ -f "$adopter/.llm-dev/config.yaml" ]] || status=1
assert ".llm-dev/config.yaml exists" "$status"
status=0
grep -q '^framework_path: .llm-dev/framework$' "$adopter/.llm-dev/config.yaml" || status=1
assert "framework_path is repo-relative (.llm-dev/framework)" "$status"
status=0
! grep -q '^framework_path: /' "$adopter/.llm-dev/config.yaml" || status=1
assert "framework_path is NOT absolute" "$status"
status=0
grep -q '^framework_ref: v9.9.9-fixture-a$' "$adopter/.llm-dev/config.yaml" || status=1
assert "framework_ref pinned to v9.9.9-fixture-a" "$status"

# 3. Framework checkout exists and exposes the expected scripts.
status=0
[[ -x "$adopter/.llm-dev/framework/scripts/verify-adopter.sh" ]] || status=1
assert ".llm-dev/framework/scripts/verify-adopter.sh executable" "$status"
status=0
[[ -x "$adopter/.llm-dev/framework/examples/day-one.sh" ]] || status=1
assert ".llm-dev/framework/examples/day-one.sh executable" "$status"

# 4. Wrapper exists, executable, has bash shebang.
status=0
[[ -x "$adopter/scripts/llm-dev" ]] || status=1
assert "scripts/llm-dev executable" "$status"
status=0
head -1 "$adopter/scripts/llm-dev" | grep -q '^#!/usr/bin/env bash$' || status=1
assert "scripts/llm-dev has bash shebang" "$status"

# 5. Wrapper is byte-identical to the source.
status=0
cmp -s "$bundle/scripts/llm-dev" "$adopter/scripts/llm-dev" || status=1
assert "scripts/llm-dev byte-identical to framework source" "$status"

# 6. Doctor succeeds.
status=0
(cd "$adopter" && bash scripts/llm-dev doctor) >/dev/null 2>&1 || status=$?
assert "scripts/llm-dev doctor exits 0" "$status"

# 7. Absolute wrapper invocation from another git repo still binds to
# the adopter repo that owns the copied wrapper.
other_repo="$(mktemp -d 2>/dev/null || mktemp -d -t other-repo)"
git -C "$other_repo" -c init.defaultBranch=main init -q
status=0
(cd "$other_repo" && bash "$adopter/scripts/llm-dev" doctor) >/dev/null 2>&1 || status=$?
assert "absolute scripts/llm-dev doctor from another repo exits 0" "$status"

# 8. Idempotent reinstall (no --force) leaves config + wrapper unchanged.
config_before="$(cat "$adopter/.llm-dev/config.yaml")"
wrapper_before_sha="$(shasum "$adopter/scripts/llm-dev" | awk '{print $1}')"
status=0
bash "$bundle/scripts/install-adopter.sh" \
  --target "$adopter" \
  --from "$sandbox_bundle" \
  --ref v9.9.9-fixture-a \
  --no-agents >/dev/null 2>&1 || status=$?
assert "installer exits 0 on idempotent re-run" "$status"
config_after="$(cat "$adopter/.llm-dev/config.yaml")"
wrapper_after_sha="$(shasum "$adopter/scripts/llm-dev" | awk '{print $1}')"
status=0
[[ "$config_before" == "$config_after" ]] || status=1
assert "config unchanged after idempotent re-run" "$status"
status=0
[[ "$wrapper_before_sha" == "$wrapper_after_sha" ]] || status=1
assert "wrapper unchanged after idempotent re-run" "$status"

# 9. AGENTS install: first run inserts the block; second run is byte-identical.
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install (first run) exits 0" "$status"
agents_first_sha="$(shasum "$adopter/AGENTS.md" | awk '{print $1}')"
status=0
grep -q '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md" || status=1
assert "AGENTS.md contains start marker" "$status"
status=0
grep -q '<!-- llm-dev-framework:end -->' "$adopter/AGENTS.md" || status=1
assert "AGENTS.md contains end marker" "$status"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install (second run) exits 0" "$status"
agents_second_sha="$(shasum "$adopter/AGENTS.md" | awk '{print $1}')"
status=0
[[ "$agents_first_sha" == "$agents_second_sha" ]] || status=1
assert "AGENTS.md byte-identical across re-runs" "$status"
printf '# AGENTS.md\r\n\r\n  <!-- llm-dev-framework:start -->  \r\nstale block\r\n  <!-- llm-dev-framework:end -->  \r\n' > "$adopter/AGENTS.md"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with CRLF/indented llm-dev markers" "$status"
status=0
! grep -q 'stale block' "$adopter/AGENTS.md" || status=1
assert "CRLF/indented llm-dev markers are refreshed in place" "$status"
status=0
[[ "$(grep -c '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md")" -eq 1 ]] || status=1
assert "CRLF/indented llm-dev marker refresh contains exactly one block" "$status"

# 10. User-custom content outside the markers survives a refresh.
printf '\n## Adopter Custom\n\nKept across refreshes.\n' >> "$adopter/AGENTS.md"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install (with user-custom suffix) exits 0" "$status"
status=0
grep -q '## Adopter Custom' "$adopter/AGENTS.md" || status=1
assert "user-custom content survives refresh" "$status"

# 11. Generated AGENTS.md files with a preserved USER CUSTOM section
# receive the managed block inside that section so regenerators keep it.
cat > "$adopter/AGENTS.md" <<'AGENTS'
# AGENTS.md

Generated by a documentation tool. Do not edit outside USER CUSTOM.

# USER CUSTOM

<!-- USER CUSTOM -->
Existing custom note.
<!-- /USER CUSTOM -->

## Staleness

Regenerate this file with the owning documentation tool.
AGENTS
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with generated USER CUSTOM AGENTS.md" "$status"
generated_custom_segment="$(sed -n '/<!-- USER CUSTOM -->/,/<!-- \/USER CUSTOM -->/p' "$adopter/AGENTS.md")"
status=0
printf '%s\n' "$generated_custom_segment" | grep -q '<!-- llm-dev-framework:start -->' || status=1
assert "llm-dev block inserted inside USER CUSTOM section" "$status"
status=0
grep -q 'Existing custom note.' "$adopter/AGENTS.md" || status=1
assert "existing USER CUSTOM content preserved" "$status"
generated_agents_sha="$(shasum "$adopter/AGENTS.md" | awk '{print $1}')"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install second run exits 0 with generated USER CUSTOM AGENTS.md" "$status"
generated_agents_second_sha="$(shasum "$adopter/AGENTS.md" | awk '{print $1}')"
status=0
[[ "$generated_agents_sha" == "$generated_agents_second_sha" ]] || status=1
assert "generated USER CUSTOM AGENTS.md byte-identical across re-runs" "$status"
status=0
[[ "$(grep -c '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md")" -eq 1 ]] || status=1
assert "generated AGENTS.md contains exactly one llm-dev block" "$status"
cat > "$adopter/AGENTS.md" <<'AGENTS'
# AGENTS.md

Generated by a documentation tool. Do not edit outside USER CUSTOM.

# USER CUSTOM

<!-- USER CUSTOM -->
Existing custom note.
<!-- /USER CUSTOM -->

<!-- llm-dev-framework:start -->
stale block outside USER CUSTOM
<!-- llm-dev-framework:end -->
AGENTS
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with stale outside llm-dev block" "$status"
generated_custom_segment="$(sed -n '/<!-- USER CUSTOM -->/,/<!-- \/USER CUSTOM -->/p' "$adopter/AGENTS.md")"
status=0
printf '%s\n' "$generated_custom_segment" | grep -q '<!-- llm-dev-framework:start -->' || status=1
assert "stale outside llm-dev block migrates into USER CUSTOM section" "$status"
status=0
! grep -q 'stale block outside USER CUSTOM' "$adopter/AGENTS.md" || status=1
assert "stale outside llm-dev block removed" "$status"
status=0
[[ "$(grep -c '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md")" -eq 1 ]] || status=1
assert "migrated AGENTS.md contains exactly one llm-dev block" "$status"
printf '# AGENTS.md\r\n\r\n<!-- USER CUSTOM -->\r\nExisting custom note.\r\n<!-- /USER CUSTOM -->\r\n' > "$adopter/AGENTS.md"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with CRLF USER CUSTOM markers" "$status"
block_line="$(grep -n '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md" | head -n 1 | cut -d: -f1)"
custom_end_line="$(grep -n '<!-- /USER CUSTOM -->' "$adopter/AGENTS.md" | head -n 1 | cut -d: -f1)"
status=0
[[ -n "$block_line" && -n "$custom_end_line" && "$block_line" -lt "$custom_end_line" ]] || status=1
assert "CRLF USER CUSTOM markers receive llm-dev block inside section" "$status"
{
  printf '# AGENTS.md\n\n'
  printf '  <!-- USER CUSTOM -->   \n'
  printf 'Existing custom note.\n'
  printf '  <!-- /USER CUSTOM -->   \n'
} > "$adopter/AGENTS.md"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with indented USER CUSTOM markers" "$status"
block_line="$(grep -n '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md" | head -n 1 | cut -d: -f1)"
custom_end_line="$(grep -n '<!-- /USER CUSTOM -->' "$adopter/AGENTS.md" | head -n 1 | cut -d: -f1)"
status=0
[[ -n "$block_line" && -n "$custom_end_line" && "$block_line" -lt "$custom_end_line" ]] || status=1
assert "indented USER CUSTOM markers receive llm-dev block inside section" "$status"
cat > "$adopter/AGENTS.md" <<'AGENTS'
# AGENTS.md

Example marker syntax:

```html
<!-- USER CUSTOM -->
example
<!-- /USER CUSTOM -->
```
AGENTS
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 when USER CUSTOM marker examples are fenced" "$status"
block_line="$(grep -n '<!-- llm-dev-framework:start -->' "$adopter/AGENTS.md" | head -n 1 | cut -d: -f1)"
fence_close_line="$(grep -n '^```$' "$adopter/AGENTS.md" | tail -n 1 | cut -d: -f1)"
status=0
[[ -n "$block_line" && -n "$fence_close_line" && "$block_line" -gt "$fence_close_line" ]] || status=1
assert "fenced USER CUSTOM marker examples are ignored" "$status"
cat > "$adopter/AGENTS-real.md" <<'AGENTS'
# Real AGENTS

<!-- USER CUSTOM -->
Existing custom note.
<!-- /USER CUSTOM -->
AGENTS
rm -f "$adopter/AGENTS.md"
ln -s AGENTS-real.md "$adopter/AGENTS.md"
status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/dev/null 2>&1 || status=$?
assert "agents install exits 0 with symlinked AGENTS.md" "$status"
status=0
[[ -L "$adopter/AGENTS.md" ]] || status=1
assert "symlinked AGENTS.md remains a symlink" "$status"
status=0
grep -q '<!-- llm-dev-framework:start -->' "$adopter/AGENTS-real.md" || status=1
assert "symlinked AGENTS.md target receives llm-dev block" "$status"
rm -f "$adopter/AGENTS.md"
mv "$adopter/AGENTS-real.md" "$adopter/AGENTS.md"
rm -f "$adopter/AGENTS.md"
mkdir "$adopter/AGENTS.md"
refusal_status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/tmp/llm-dev-agents-dir.out 2>&1 || refusal_status=$?
status=0
[[ "$refusal_status" -ne 0 ]] || status=1
grep -q 'llm-dev: AGENTS.md is a directory; refusing to overwrite it' /tmp/llm-dev-agents-dir.out || status=1
assert "agents install refuses AGENTS.md directory with diagnostic" "$status"
rm -rf "$adopter/AGENTS.md"
ln -s missing-target.md "$adopter/AGENTS.md"
refusal_status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/tmp/llm-dev-agents-dangling.out 2>&1 || refusal_status=$?
status=0
[[ "$refusal_status" -ne 0 ]] || status=1
grep -q 'llm-dev: AGENTS.md symlink target does not exist: missing-target.md' /tmp/llm-dev-agents-dangling.out || status=1
assert "agents install refuses dangling AGENTS.md symlink with diagnostic" "$status"
rm -f "$adopter/AGENTS.md"
mkdir "$adopter/AGENTS-target-dir"
ln -s AGENTS-target-dir "$adopter/AGENTS.md"
refusal_status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/tmp/llm-dev-agents-link-dir.out 2>&1 || refusal_status=$?
status=0
[[ "$refusal_status" -ne 0 ]] || status=1
grep -q 'llm-dev: AGENTS.md symlink target is a directory: AGENTS-target-dir' /tmp/llm-dev-agents-link-dir.out || status=1
assert "agents install refuses symlinked AGENTS.md directory target" "$status"
rm -f "$adopter/AGENTS.md"
rm -rf "$adopter/AGENTS-target-dir"
cat > "$adopter/AGENTS.md" <<'AGENTS'
# Read-only AGENTS
AGENTS
chmod 444 "$adopter/AGENTS.md"
refusal_status=0
(cd "$adopter" && bash scripts/llm-dev agents install) >/tmp/llm-dev-agents-readonly.out 2>&1 || refusal_status=$?
status=0
[[ "$refusal_status" -ne 0 ]] || status=1
grep -q 'llm-dev: AGENTS.md is not writable: AGENTS.md' /tmp/llm-dev-agents-readonly.out || status=1
assert "agents install refuses non-writable AGENTS.md with diagnostic" "$status"
chmod 644 "$adopter/AGENTS.md"

# 12. `new <id>` scaffolds a deliverable manifest + tracker.
status=0
(cd "$adopter" && bash scripts/llm-dev new fixture-deliverable) >/dev/null 2>&1 || status=$?
assert "scripts/llm-dev new fixture-deliverable exits 0" "$status"
status=0
[[ -f "$adopter/manifests/fixture-deliverable.yaml" ]] || status=1
assert "manifests/fixture-deliverable.yaml created" "$status"
status=0
[[ -f "$adopter/docs/trackers/fixture-deliverable.md" ]] || status=1
assert "docs/trackers/fixture-deliverable.md created" "$status"

# 13. `verify <manifest>` against the scaffolded manifest passes the
# 4 manifest-scoped checks.
status=0
(cd "$adopter" && bash scripts/llm-dev verify manifests/fixture-deliverable.yaml) >/dev/null 2>&1 || status=$?
assert "scripts/llm-dev verify <scaffolded-manifest> exits 0" "$status"

# 14. `update --to v9.9.9-fixture-b` flips the pin and rewrites
# framework_ref in config.
status=0
(cd "$adopter" && bash scripts/llm-dev update --to v9.9.9-fixture-b) >/dev/null 2>&1 || status=$?
assert "scripts/llm-dev update --to <ref> exits 0" "$status"
status=0
grep -q '^framework_ref: v9.9.9-fixture-b$' "$adopter/.llm-dev/config.yaml" || status=1
assert "framework_ref rewritten to v9.9.9-fixture-b in config" "$status"

# 15. No-tag remote fallback: without --ref and without semver tags,
# installer falls back to the remote default branch (`main` here).
no_tag_adopter="$(mktemp -d 2>/dev/null || mktemp -d -t no-tag-adopter)"
git -C "$no_tag_adopter" -c init.defaultBranch=main init -q
git -C "$no_tag_adopter" config user.email "fixture@example.com"
git -C "$no_tag_adopter" config user.name  "fixture"

status=0
bash "$bundle/scripts/install-adopter.sh" \
  --target "$no_tag_adopter" \
  --repo-url "file://$no_tag_bundle" \
  --no-agents >/dev/null 2>&1 || status=$?
assert "no-tag remote fallback install exits 0" "$status"
status=0
grep -q '^framework_ref: main$' "$no_tag_adopter/.llm-dev/config.yaml" || status=1
assert "no-tag remote fallback pins framework_ref to main" "$status"
status=0
[[ -x "$no_tag_adopter/.llm-dev/framework/scripts/verify-adopter.sh" ]] || status=1
assert "no-tag remote fallback verify-adopter.sh executable" "$status"
status=0
(cd "$no_tag_adopter" && bash scripts/llm-dev doctor) >/dev/null 2>&1 || status=$?
assert "no-tag remote fallback doctor exits 0" "$status"

# 16. Plain-copy fallback: --from can point at a source without .git.
plain_source="$(mktemp -d 2>/dev/null || mktemp -d -t plain-source)"
(cd "$sandbox_bundle" && tar -cf - --exclude='./.git' .) | (cd "$plain_source" && tar -xf -)

plain_adopter="$(mktemp -d 2>/dev/null || mktemp -d -t plain-adopter)"
git -C "$plain_adopter" -c init.defaultBranch=main init -q
git -C "$plain_adopter" config user.email "fixture@example.com"
git -C "$plain_adopter" config user.name  "fixture"

status=0
bash "$bundle/scripts/install-adopter.sh" \
  --target "$plain_adopter" \
  --from "$plain_source" \
  --ref plain-copy \
  --no-agents >/dev/null 2>&1 || status=$?
assert "plain-copy fallback install exits 0" "$status"
status=0
[[ ! -e "$plain_adopter/.llm-dev/framework/.git" ]] || status=1
assert "plain-copy fallback framework is not git-backed" "$status"
status=0
[[ -x "$plain_adopter/.llm-dev/framework/scripts/verify-adopter.sh" ]] || status=1
assert "plain-copy fallback verify-adopter.sh executable" "$status"
status=0
[[ -x "$plain_adopter/.llm-dev/framework/examples/day-one.sh" ]] || status=1
assert "plain-copy fallback day-one.sh executable" "$status"
status=0
(cd "$plain_adopter" && bash scripts/llm-dev doctor) >/dev/null 2>&1 || status=$?
assert "plain-copy fallback doctor exits 0" "$status"

# 17. No absolute /Users/... or /home/... paths leaked into generated
# files (the adopter's own .llm-dev/config.yaml + scripts/llm-dev +
# AGENTS.md).
status=0
! grep -E '^(framework_path|framework_repo_url|manifest_dir):[[:space:]]*(/Users/|/home/)' "$adopter/.llm-dev/config.yaml" || status=1
assert "no maintainer-machine absolute paths in generated config" "$status"
status=0
! grep -E '/Users/|/home/' "$adopter/AGENTS.md" || status=1
assert "no maintainer-machine absolute paths in generated AGENTS.md" "$status"

# 18. git diff --check on the adopter's working tree (after `git add -A`)
# reports no whitespace errors.
git -C "$adopter" add -A >/dev/null 2>&1 || true
status=0
diff_check_output="$(git -C "$adopter" diff --check --cached 2>&1)" || status=$?
if [[ "$status" -ne 0 ]]; then
  printf '%s\n' "$diff_check_output" >&2
fi
assert "git diff --check clean on adopter staged content" "$status"

echo
if [[ "$fails" -gt 0 ]]; then
  echo "install-adopter-fixture: FAILED ($fails assertion(s))" >&2
  exit 1
fi
echo "install-adopter-fixture: PASSED (all assertions)"
exit 0
