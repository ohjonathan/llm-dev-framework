---
id: industrialized-adopter-onboarding-spec
deliverable_id: industrialized-adopter-onboarding
role: spec-author
family: claude-opus
version: 1.0
status: draft
original_status: draft-for-review
---

# Spec v1.0 — industrialized-adopter-onboarding

## 1. Overview

v1.5.0 ships **industrialized adopter onboarding**: a canonical
adopter-side public interface so any repo can install, pin,
refresh, and auto-detect `llm-dev-framework` through deterministic
paths and a repo-local wrapper. The goal is that an LLM agent in a
fresh repo can adopt the framework via a single prompt without
needing maintainer-machine paths, environment knowledge, or
manual copy-paste of the bundle.

Prior to v1.5.0 the adopter flow was: copy the bundle into
`ops/llm-dev-v1/`, fill `tokens.local.md`, run
`examples/day-one.sh` per deliverable, and remember to re-copy
when a new bundle ships. This is fine for the maintainer's host
repo but breaks the "easy to adopt across repos" promise: it
leaks absolute paths, has no first-class pin or refresh, and
gives an LLM session no canonical way to know "this repo uses
the framework, activate it."

v1.5.0 replaces the implicit flow with explicit public interfaces:

- `.llm-dev/config.yaml` — adopter-side config (repo-relative).
- `.llm-dev/framework` — framework checkout (default: git
  submodule pinned to a release tag).
- `scripts/llm-dev` — repo-local wrapper that resolves the
  framework from `.llm-dev/config.yaml`.
- AGENTS.md managed activation block between
  `<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->`.

The manual v1.2 onboarding flow remains supported as a fallback.

## 2. Scope

In-scope (this deliverable):

- `scripts/install-adopter.sh` — adopter installer. Accepts
  `--target`, `--repo-url`, `--ref`, `--from`, `--manifest-dir`,
  `--no-agents`, `--force`. Idempotent. Writes only repo-relative
  paths into generated files.
- `scripts/llm-dev` — repo-local wrapper. Commands: `doctor`,
  `new <id>`, `verify <manifest>`, `update --to <ref>`,
  `agents install`. Resolves `framework_path` from
  `.llm-dev/config.yaml`; never hard-codes an absolute path.
- `examples/llm-dev-config.example.yaml` — documented config
  example used by the installer + README.
- `examples/install-adopter-fixture.sh` — bundle-regression
  fixture exercising install, idempotency, AGENTS refresh,
  scaffolding, verification, update, no-tag remote fallback,
  plain-copy fallback, and portability. Wired into
  `scripts/verify-all.sh`.
- `manifest_version` enum widening to include `"1.5.0"`.
- Doctrine paragraph in `framework.md` ("Industrialized adopter
  surface (v1.5.0+)").
- Release-line update in `ROADMAP.md`, `CHANGELOG.md` (TBD entry),
  `PROVENANCE.md` (normative path list + release-line split note).
- README banner bump + new "One-prompt install" section above the
  existing v1.2 manual onboarding flow.

Out-of-scope (deferred to v1.5.x or v1.6):

- ADOPTERS.md registry of downstream users.
- `git subtree` flow for adopters who do not want a submodule.
- Renaming or removal of any existing template, schema field,
  script, or doctrine principle.
- v1.5.0 git tag creation. The tag must be cut by a maintainer
  after the review-board pass concludes.

## 3. Dependencies

- `git` (work-tree detection, submodule add, ls-remote for tag
  resolution).
- `bash` ≥ 4 (the wrapper uses `[[ ... ]]`, `set -euo pipefail`,
  here-docs).
- `python3` (semver tag sort in `resolve_latest_tag`; matches the
  existing bundle's python dependency for `verify-version-bump.sh`).
- `awk` (config rewrite + AGENTS.md block insertion).
- `check-jsonschema` (already required by `verify-schema.sh`;
  surfaced by `doctor`).
- The bundled `examples/day-one.sh` (reused verbatim by
  `scripts/llm-dev new`).
- The bundled `scripts/verify-adopter.sh` (reused verbatim by
  `scripts/llm-dev verify`).

No new runtime dependencies are introduced beyond what the bundle
already requires.

## 4. Technical Design

### 4.1 Installer flow

`bash <fw>/scripts/install-adopter.sh [opts]` performs, in order:

1. Parse args. Defaults: target = `$PWD`, repo-url =
   `https://github.com/ohjonathan/llm-dev-framework.git`, ref =
   latest semver tag at repo-url. If no semver tag exists yet,
   fall back to the remote default branch. When `--from` is
   passed, ref defaults to the source's HEAD tag or short SHA.
2. Validate that the target is a git work tree
   (`git rev-parse --show-toplevel`). If not, fail with a
   suggestion to run `git init` (do not run it implicitly).
3. Create `.llm-dev/` directory in the target.
4. Write `.llm-dev/config.yaml` with `framework_path`,
   `framework_repo_url`, `framework_ref`, `manifest_dir` keys.
   All paths repo-relative.
5. Install `.llm-dev/framework`:
   - Default: `git submodule add` at the resolved ref. With
     `--from`, the submodule URL becomes `file://<from>`.
   - Fallback: when `--from` points at a directory without a
     `.git`, copy the directory contents via `tar` into
     `.llm-dev/framework` ("plain checkout"). This path is used
     by the fixture (which works against a sandbox bundle copy).
6. Copy `<fw>/scripts/llm-dev` to `<target>/scripts/llm-dev` and
   `chmod +x` it. If the wrapper already exists and differs from
   the source, refresh it (logged); if identical, leave it.
7. Unless `--no-agents`, invoke `scripts/llm-dev agents install`
   to insert/refresh the managed AGENTS.md activation block.
8. Print next-step `git add ...` / `git commit ...` guidance.

Idempotency: re-running without `--force` is a no-op on config +
submodule. The wrapper is refreshed only when its content
differs from the source. AGENTS.md user-custom content outside
the start/end markers is preserved across reruns.

### 4.2 Wrapper command surface

| Command | Behavior |
|---|---|
| `doctor` | Reports repo root, config path, framework path, framework ref. PASS/FAIL each: config readable; framework checkout present + git-backed (or contains `scripts/verify-adopter.sh` for plain-checkout mode); framework scripts executable. WARN per worker CLI presence (`claude`, `codex`, `gemini`). Exit 0 on PASS. |
| `new <deliverable-id>` | Resolves `manifest_dir` from config (default `manifests`), then exec's `examples/day-one.sh <deliverable-id>` from the framework checkout with `MANIFEST_DIR=$(abs $manifest_dir)`. Reuses day-one.sh verbatim. |
| `verify <manifest-path>` | Exec's `scripts/verify-adopter.sh $(abs <manifest-path>)` from the framework checkout. |
| `update --to latest\|vX.Y.Z\|<ref>` | `git fetch --tags`; if `latest`, resolve highest semver tag; check out the resolved ref inside the framework checkout; rewrite `framework_ref` in config; re-run schema + tokens checks to detect upstream breakage. |
| `agents install` | Awk pass over `<target>/AGENTS.md`. Replaces content between the start/end markers with the canonical block body. If markers absent, append `\n<block>` at EOF. If file missing, create with block only. |

### 4.3 Config file shape

`.llm-dev/config.yaml` is intentionally a flat single-line
`key: value` shape so the wrapper can read it without a YAML
parser. Keys: `framework_path` (required), `framework_repo_url`,
`framework_ref`, `manifest_dir`. The wrapper's `config_get`
strips inline comments and surrounding quotes. Anything more
complex (nested objects, anchors) would force a Python YAML
dependency on the wrapper, which we explicitly want to avoid for
adopters who only have bash + git on PATH.

### 4.4 AGENTS.md managed block

Markers: `<!-- llm-dev-framework:start -->` and
`<!-- llm-dev-framework:end -->`. Block content is a fixed
template stating: (a) the wrapper is the canonical entry point,
(b) the framework path comes from `.llm-dev/config.yaml`, never
hard-coded, (c) auto-detect rule (activate when config exists;
otherwise only on explicit user request).

Insertion semantics: an awk pass copies file content unchanged
EXCEPT it replaces everything between the llm-dev markers
(inclusive) with the canonical block. If the file has a preserved
`<!-- USER CUSTOM -->` / `<!-- /USER CUSTOM -->` section and no
existing llm-dev block, insert the managed block inside that section
before the closing marker. If the llm-dev block already lives inside
USER CUSTOM, refresh it in place. If a preserved USER CUSTOM section
exists and an older llm-dev block is found outside it, remove that
outside block and insert the refreshed block inside the preserved
section. USER CUSTOM markers are recognized with leading/trailing
whitespace and CRLF line endings; marker examples inside fenced code
blocks are ignored. The canonical llm-dev
`<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->`
markers are matched with the same leading/trailing-whitespace and
trailing-CRLF tolerance, while the emitted managed block always uses
the canonical marker spelling. If AGENTS.md is a symlink, update the
symlink target and preserve the symlink. Refuse with a non-zero exit
and `llm-dev:` diagnostic when AGENTS.md is a directory, the symlink
target cannot be read, is empty, does not exist, is a directory, or the
resolved target is not writable.

### 4.5 Portability invariant

Every generated file (config, AGENTS.md block, wrapper) MUST
contain only repo-relative paths. `/Users/` and `/home/` are
forbidden in committed adopter surfaces and the watch_item +
`G-scope-1` gate enforce this. The fixture's portability assertion
group and "no maintainer-machine absolute paths in generated config"
check verify this mechanically.

## 5. Open Questions

- **O-Q1.** Should the installer auto-stage and auto-commit, or
  only print guidance? **Resolved (this spec):** only print
  guidance. Auto-commit is a higher-blast-radius default that
  the user has not authorized, and adopters often want to inspect
  the diff before staging. The installer prints the exact
  `git add ...` / `git commit ...` commands to run.
- **O-Q2.** What happens when an existing `scripts/llm-dev` is
  present but came from an older bundle version? **Resolved:** if
  the wrapper differs from the source, refresh it (logged as
  "content drift detected"). Adopters who customized the wrapper
  in-place lose their edits — but the wrapper is documented as a
  verbatim copy of the bundle's wrapper, so customizing it is
  out-of-contract.
- **O-Q3.** Should `update --to latest` auto-run the installer
  fixture after re-pinning? **Resolved:** no. Running an
  unrelated regression suite as a side effect of `update` is
  unexpected. `update` runs `verify-schema.sh` + `verify-tokens.sh`
  against the new checkout (cheap; surfaces upstream breakage)
  and prints next-step guidance.

## 6. Test Strategy

`examples/install-adopter-fixture.sh` runs an assertion suite covering:

- Installer exits 0 on initial install and on idempotent re-run.
- `.llm-dev/config.yaml` exists, `framework_path` is
  `.llm-dev/framework` (repo-relative), no absolute paths.
- `framework_ref` is the resolved ref.
- `.llm-dev/framework/scripts/verify-adopter.sh` and
  `examples/day-one.sh` are executable.
- `scripts/llm-dev` is executable, has bash shebang, is
  byte-identical to the framework source.
- `scripts/llm-dev doctor` exits 0.
- Absolute invocation of the copied wrapper from another git repo
  still resolves the adopter repo that owns the wrapper.
- Config + wrapper unchanged after idempotent re-run.
- `agents install` first run inserts the block, second run is
  byte-identical, user-custom suffix survives a refresh.
- A generated AGENTS.md with a preserved USER CUSTOM section receives
  the llm-dev block inside that section and preserves existing custom
  content. A stale llm-dev block outside USER CUSTOM is migrated into
  the section on refresh. The generated-AGENTS assertions cover
  byte-identical reruns, CRLF markers, indented/trailing-whitespace
  markers, fenced marker examples, symlinked AGENTS.md, canonical
  llm-dev marker normalization, and refusal diagnostics for invalid
  AGENTS.md paths.
- `scripts/llm-dev new fixture-deliverable` scaffolds manifest +
  tracker.
- `scripts/llm-dev verify <scaffolded>` exits 0.
- `scripts/llm-dev update --to v9.9.9-fixture-b` flips the pin
  and rewrites `framework_ref`.
- A remote-like source with no semver tags falls back to its
  default branch (`main`) during install.
- `--from <dir-without-.git>` exercises the plain-copy fallback
  path and still passes `doctor`.
- No `/Users/` or `/home/` paths leak into generated config or
  AGENTS.md.
- `git diff --check --cached` on the adopter is clean.

Mechanical checks beyond the fixture:

- `scripts/verify-shellcheck.sh` — bundle shell targets clean at
  severity=warning, including the extensionless `scripts/llm-dev`
  wrapper.
- `scripts/verify-portability.sh` — no host-project strings in
  the new normative files.
- `scripts/verify-version-bump.sh` — `manifest_version` enum
  contains all released versions.
- `scripts/verify-adopter.sh manifest/industrialized-adopter-onboarding.yaml`
  — schema + p3 + gate-categories + artifact-paths PASS.

## 7. Migration / Compatibility

- All existing adopters using the v1.2 manual onboarding flow
  continue to work unchanged. The `examples/day-one.sh`,
  `tokens.local.md`, and `ops/llm-dev-v1/`-style copy approach
  remain supported and documented.
- Adopters can opt into the v1.5.0 industrialized surface at any
  time by running `scripts/install-adopter.sh --force` against an
  existing checkout (this re-pins the submodule, refreshes the
  wrapper, and inserts the managed AGENTS.md block).
- No existing template, schema field, script, or doctrine
  principle is renamed or removed.
- `manifest_version` enum widening is additive; v1.0.0 through
  v1.4.2 stamps remain valid.

## 8. Risk Assessment

- **R-1. AGENTS.md collision with existing repo tooling.** Many
  repos already use `AGENTS.md` (Ontos, Claude Code custom
  instructions). The managed block uses explicit comment markers so
  it never clobbers existing content. If an AGENTS.md has a preserved
  USER CUSTOM section, the block is inserted there rather than at EOF,
  so the owning generator can preserve it on regeneration. Whitespace,
  CRLF line endings, fenced marker examples, canonical llm-dev marker
  normalization, symlinked AGENTS.md, and invalid AGENTS.md path
  refusals are handled explicitly. Adopters with conflicting top-level
  `## llm-dev-framework Activation` headings could still see duplicate
  human-facing headings, but only one llm-dev marker block is managed.
  *Mitigation evidence:* fixture assertions 9-11 (idempotent marker
  refresh, user-custom suffix preservation, generated-AGENTS USER
  CUSTOM insertion, stale-block migration, marker normalization, fence
  ignore, symlink preservation, and refusal diagnostics).
- **R-2. Submodule friction.** A `git clone` without
  `--recurse-submodules` leaves `.llm-dev/framework` empty. `doctor`
  catches this and reports a FAIL with the resolution
  (`git submodule update --init`). *Mitigation:* doctor check +
  one-prompt install instructions explicitly call out the
  submodule init step.
- **R-3. Wrapper drift in adopters.** Adopters who customize
  `scripts/llm-dev` in-place lose their edits when the installer
  refreshes the wrapper. This is intentional — the wrapper is a
  verbatim copy of the bundle's wrapper — but it could surprise
  someone who didn't read the doctrine. *Mitigation:* the
  wrapper's header comment states it is copied verbatim;
  documented in `framework.md § Industrialized adopter surface`.
- **R-4. Latest-tag resolution against a non-bundle remote.**
  Installer `latest` resolution uses `git ls-remote --tags` and
  a python semver sort, then falls back to the remote default
  branch when no semver tag exists. Wrapper `update --to latest`
  stays stricter and requires semver tags. If an adopter points
  `framework_repo_url` at a fork that uses different tag
  conventions, `update --to latest` fails or picks an unexpected
  tag. *Mitigation:* user can pass an explicit `--to <ref>`;
  the installer no-tag fallback keeps the one-prompt pre-release
  path usable before v1.5.0 is tagged.
- **R-5. Review-board CLIs not verified in this session.**
  Phase B / D / E review-board phases require external
  model-family CLIs (`claude-sonnet`, `codex`, `gemini`) which
  this session does not have verified. v1.5.0 cannot be tagged
  until those phases run. *Mitigation:* CHANGELOG entry remains
  `TBD`; tracker and status log explicitly record the limitation;
  ROADMAP documents the release checklist.
- **R-6. Trusted local source execution.** `install-adopter.sh
  --from <local-path>` copies `scripts/llm-dev` from that source
  and invokes it for `agents install`. This is intentional for
  offline and fixture installs, but the local source is trusted
  code. *Mitigation:* default installs use the configured remote;
  `--from` is an explicit operator choice and is documented for
  local/offline use.
- **R-7. Trusted update ref.** `scripts/llm-dev update --to <ref>`
  writes the requested ref into `.llm-dev/config.yaml` and passes
  it to `git checkout --detach` with shell quoting. This is not a
  command-injection path, but the ref is still operator-provided
  trust input. *Mitigation:* update is an explicit command; users
  can inspect the config and submodule pointer before committing.

## 9. Exclusion List

- ADOPTERS.md registry of downstream users.
- `git subtree` workflow.
- Auto-staging or auto-committing inside the installer.
- Removing or renaming `examples/day-one.sh`, `tokens.local.md`,
  or any other v1.2 manual onboarding artifact.
- A YAML parser in the wrapper (config stays flat
  `key: value`).
- Template changes (`templates/` is forbidden_paths).
- v1.5.0 git tag creation in this session.

## 10. Diagrams

### 10.1 Architecture / Component Diagram

```text
+------------------------------------------------------------------+
|                       Adopter repo                                |
|                                                                   |
|  AGENTS.md                                                        |
|    <!-- llm-dev-framework:start -->                               |
|    (managed block: activation rule + wrapper docs)                |
|    <!-- llm-dev-framework:end -->                                 |
|                                                                   |
|  scripts/                                                         |
|    llm-dev      <--+  (verbatim copy of framework's wrapper)      |
|                    |                                              |
|  .llm-dev/         |                                              |
|    config.yaml --->+  framework_path: .llm-dev/framework          |
|                       framework_repo_url, framework_ref,          |
|                       manifest_dir                                |
|                                                                   |
|    framework/   ----> git submodule pinned to vX.Y.Z              |
|       scripts/                                                    |
|         verify-adopter.sh, verify-all.sh, ...                     |
|       examples/                                                   |
|         day-one.sh, install-adopter-fixture.sh, ...               |
|       templates/, manifest/, framework.md, playbook.md, ...       |
|                                                                   |
|  manifests/                                                       |
|    <deliverable-id>.yaml   (created by `scripts/llm-dev new`)     |
+------------------------------------------------------------------+
```

### 10.2 State Machine or Sequence Diagram

```text
LLM agent in fresh repo
   │
   │  1. Read AGENTS.md
   ▼
detect .llm-dev/config.yaml?
   │
   ├── yes ──▶ bash scripts/llm-dev doctor ──▶ plan implementation
   │                                              │
   │                                              ├── scripts/llm-dev new <id>
   │                                              ├── scripts/llm-dev verify <m>
   │                                              ├── scripts/llm-dev update --to latest
   │                                              └── scripts/llm-dev agents install
   │
   └── no ──▶ user asks for framework? ──▶ bash <fw>/scripts/install-adopter.sh
                                                │
                                                ├── 1. write .llm-dev/config.yaml
                                                ├── 2. add .llm-dev/framework submodule
                                                ├── 3. copy scripts/llm-dev
                                                ├── 4. agents install
                                                └── 5. print git-add guidance
```

## 11. Contract enumeration checklist (v1.2+)

| Enum table (§ref) | Enum value | Implementation anchor | Anchor type |
|-------------------|-----------|-----------------------|-------------|
| §4.2 Wrapper commands | `doctor` | `cmd_doctor` in `scripts/llm-dev` | function |
| §4.2 Wrapper commands | `new` | `cmd_new` in `scripts/llm-dev` | function |
| §4.2 Wrapper commands | `verify` | `cmd_verify` in `scripts/llm-dev` | function |
| §4.2 Wrapper commands | `update` | `cmd_update` in `scripts/llm-dev` | function |
| §4.2 Wrapper commands | `agents install` | `cmd_agents_install` in `scripts/llm-dev` | function |
| §4.1 Installer flags | `--target` | `target=` branch in arg-parse of `scripts/install-adopter.sh` | cli-flag |
| §4.1 Installer flags | `--repo-url` | `repo_url=` branch in arg-parse | cli-flag |
| §4.1 Installer flags | `--ref` | `ref=` branch in arg-parse | cli-flag |
| §4.1 Installer flags | `--from` | `from_path=` branch in arg-parse | cli-flag |
| §4.1 Installer flags | `--manifest-dir` | `manifest_dir=` branch in arg-parse | cli-flag |
| §4.1 Installer flags | `--no-agents` | `install_agents=0` branch in arg-parse | cli-flag |
| §4.1 Installer flags | `--force` | `force=1` branch in arg-parse | cli-flag |
| §4.3 Config keys | `framework_path` | `framework_path()` in wrapper; `write_config` in installer | schema-field |
| §4.3 Config keys | `framework_repo_url` | `config_get framework_repo_url` in wrapper | schema-field |
| §4.3 Config keys | `framework_ref` | `set_config_value framework_ref` in wrapper | schema-field |
| §4.3 Config keys | `manifest_dir` | `manifest_dir()` in wrapper | schema-field |
| §4.4 AGENTS markers | `<!-- llm-dev-framework:start -->` | `START_MARKER` in wrapper | schema-field |
| §4.4 AGENTS markers | `<!-- llm-dev-framework:end -->` | `END_MARKER` in wrapper | schema-field |
| §4.5 Portability | "no maintainer-machine absolute paths" | fixture assertions on `/Users/` + `/home/`; `G-scope-1` gate | test |
| §6 Test strategy | install + idempotency | `install-adopter-fixture.sh` assertions 1–6 and 8 | test |
| §6 Test strategy | absolute wrapper invocation | `install-adopter-fixture.sh` assertion 7 | test |
| §6 Test strategy | AGENTS managed-block refresh + user-custom preservation | `install-adopter-fixture.sh` assertions 9–10 | test |
| §6 Test strategy | generated-AGENTS USER CUSTOM insertion + stale-block migration | `install-adopter-fixture.sh` assertion 11 | test |
| §6 Test strategy | generated-AGENTS marker normalization (CRLF + indent + fence) | `install-adopter-fixture.sh` assertion 11 | test |
| §6 Test strategy | canonical llm-dev marker normalization | `install-adopter-fixture.sh` assertion 9 | test |
| §6 Test strategy | generated-AGENTS symlink preservation | `install-adopter-fixture.sh` assertion 11 | test |
| §6 Test strategy | AGENTS.md refusal diagnostics | `install-adopter-fixture.sh` assertion 11 | test |
| §6 Test strategy | scaffold + verify + update | `install-adopter-fixture.sh` assertions 12–14 | test |
| §6 Test strategy | no-semver remote fallback | `install-adopter-fixture.sh` assertion group 15 | test |
| §6 Test strategy | plain-copy fallback | `install-adopter-fixture.sh` assertion group 16 | test |
| §6 Test strategy | portability invariant | `install-adopter-fixture.sh` assertion group 17 + grep check | test |
| §6 Test strategy | diff-check whitespace cleanliness | `install-adopter-fixture.sh` assertion 18 | test |
| §9 Exclusion (ADOPTERS.md) | (deferred) | §9 link | deferred |
| §9 Exclusion (subtree) | (deferred) | §9 link | deferred |
| §9 Exclusion (v1.5.0 tag) | (deferred) | §9 link; ROADMAP release checklist | deferred |

## 12. Helper-divergence disclosure (v1.3+)

| Helper (path / signature) | Existing consumer shape | New consumer need | Disposition | Rationale |
|---------------------------|-------------------------|-------------------|-------------|-----------|
| `examples/day-one.sh` | invoked directly by adopter from inside bundle copy with optional `MANIFEST_DIR` env | invoked indirectly by `scripts/llm-dev new` with `MANIFEST_DIR` resolved from `.llm-dev/config.yaml` | **Extend (no edit needed)** | day-one.sh already honors `MANIFEST_DIR` via env; the wrapper exports it before exec'ing day-one.sh. No source change to day-one.sh. |
| `scripts/verify-adopter.sh` | invoked by adopter directly with absolute manifest path | invoked indirectly by `scripts/llm-dev verify` with manifest path resolved relative to repo root | **Extend (no edit needed)** | verify-adopter.sh already accepts an absolute or relative path arg; the wrapper passes the resolved path. No source change. |

No helper requires divergence; both existing helpers fit cleanly
under the wrapper's invocation pattern.

## A.5 Self-review summary

| Self-review item | Evidence |
|---|---|
| Scope respects manifest's allowed_paths | All Phase C additions land under scripts/, examples/, manifest/, docs/, README, ROADMAP, CHANGELOG, PROVENANCE, framework.md. Verified by §2. |
| forbidden_paths untouched | `templates/` is in forbidden_paths; no template files changed. G-scope-2 gate enforces. |
| Diagrams match prose | §10.1 component diagram and §10.2 sequence both reference the same canonical paths as §4 prose. |
| §11 contract enumeration complete | Every §4 sub-component has an implementation anchor or `(deferred)` link in §11. |
| §12 helper divergence disclosed | Both existing helpers (`day-one.sh`, `verify-adopter.sh`) are reused without divergence; both rows in §12. |
