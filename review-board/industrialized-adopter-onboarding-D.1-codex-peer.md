---
id: industrialized-adopter-onboarding-D.1-codex-peer
deliverable_id: industrialized-adopter-onboarding
phase: D.1
round: r1
role: peer-reviewer
family: codex
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.1 peer-reviewer lens claimed as codex but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. No codex CLI dispatch occurred."
evidence_labels_used: [static-inspection]
spec_doc: docs/specs/industrialized-adopter-onboarding-spec.md
status: completed
---

# D.1 Peer Review — industrialized-adopter-onboarding / r1 / codex (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** D.1
> code-coherence peer review authored inside the claude-opus orchestrator
> session as a self-authored fallback pass under the user's explicit
> fallback policy. No external codex CLI dispatch occurred.

## 1. Context

- Phase: D.1 (single peer-reviewer coherence audit before the D.2 three-lens board).
- Implementation surface (uncommitted, on `main`):
  - Modified: CHANGELOG.md, PROVENANCE.md, README.md, ROADMAP.md, framework.md, manifest/deliverable-manifest.schema.yaml, scripts/verify-all.sh, scripts/verify-shellcheck.sh.
  - New (untracked): scripts/install-adopter.sh, scripts/llm-dev, examples/install-adopter-fixture.sh, examples/llm-dev-config.example.yaml, manifest/industrialized-adopter-onboarding.yaml, docs/specs/industrialized-adopter-onboarding-spec.md, docs/trackers/industrialized-adopter-onboarding.md, docs/logs/2026-05-10-industrialized-adopter-onboarding-status.md.

## 2. Spec vs Implementation parity table

Mapping spec §4 contract items to implementation anchors. PASS = anchor exists and matches contract.

| Spec § | Contract item | Implementation anchor | Status |
|--------|---------------|-----------------------|--------|
| §4.1 step 1 | Installer args: `--target` `--repo-url` `--ref` `--from` `--manifest-dir` `--no-agents` `--force` | [scripts/install-adopter.sh:80-111](scripts/install-adopter.sh) | PASS — all 7 args parsed; `-h\|--help` also supported. |
| §4.1 step 1 | Default ref = latest semver tag at repo-url; fallback to default branch when no semver tags | [scripts/install-adopter.sh:160-191](scripts/install-adopter.sh) `resolve_latest_remote_tag` | PASS — python semver sort + `ls-remote --symref` fallback to main/master. |
| §4.1 step 2 | Validate target is a git work tree | [scripts/install-adopter.sh:133-135](scripts/install-adopter.sh) | PASS — explicit `git rev-parse --show-toplevel` with `git init` suggestion in error. |
| §4.1 step 3 | Create `.llm-dev/` | [scripts/install-adopter.sh:217](scripts/install-adopter.sh) | PASS. |
| §4.1 step 4 | Write `.llm-dev/config.yaml` with the four documented keys | [scripts/install-adopter.sh:219-231](scripts/install-adopter.sh) `write_config` | PASS — `framework_path`, `framework_repo_url`, `framework_ref`, `manifest_dir`; all values relative. |
| §4.1 step 5 (default) | Install `.llm-dev/framework` via `git submodule add` at the resolved ref | [scripts/install-adopter.sh:276-289](scripts/install-adopter.sh) | PASS — `submodule add` with `-b "$ref"` and fallback without `-b`; then `checkout --detach` to ref. |
| §4.1 step 5 (fallback) | Plain-copy when `--from` source lacks `.git` | [scripts/install-adopter.sh:266-275](scripts/install-adopter.sh) | PASS — `source_is_git=0` branch + `tar | tar` copy with `.git` excluded. |
| §4.1 step 6 | Copy `scripts/llm-dev`; idempotent refresh on byte-drift | [scripts/install-adopter.sh:297-316](scripts/install-adopter.sh) | PASS — `cmp -s` content-diff guard; `chmod +x`. |
| §4.1 step 7 | `agents install` unless `--no-agents` | [scripts/install-adopter.sh:321-325](scripts/install-adopter.sh) | PASS. |
| §4.1 step 8 | Print next-step git-add guidance | [scripts/install-adopter.sh:330-345](scripts/install-adopter.sh) | PASS — heredoc with explicit add/commit/new/update commands. |
| §4.2 `doctor` | Reports paths, checks config readability, framework checkout, scripts executable, worker CLIs | [scripts/llm-dev:160-218](scripts/llm-dev) `cmd_doctor` | PASS — all checks present; worker CLIs WARN-only (correct per spec). |
| §4.2 `new <id>` | Resolve `manifest_dir` from config, exec `examples/day-one.sh` | [scripts/llm-dev:223-234](scripts/llm-dev) `cmd_new` | PASS — `MANIFEST_DIR=$(abs $mdir)` exported before exec. |
| §4.2 `verify <m>` | Exec `scripts/verify-adopter.sh $(abs <manifest-path>)` | [scripts/llm-dev:239-244](scripts/llm-dev) `cmd_verify` | PASS. |
| §4.2 `update --to <ref>` | `git fetch --tags`; resolve highest semver if `latest`; checkout; rewrite `framework_ref`; re-run schema + tokens | [scripts/llm-dev:249-290](scripts/llm-dev) `cmd_update` | PASS — `resolve_latest_tag` returns highest semver; `checkout_framework_ref` handles tags/branches/SHAs; `set_config_value` rewrites the key; both `verify-schema.sh` and `verify-tokens.sh` re-run. |
| §4.2 `agents install` | Awk pass over AGENTS.md replacing marker block | [scripts/llm-dev:295-357](scripts/llm-dev) `agents_block` + `cmd_agents_install` | PASS — awk preserves content outside markers; inserts block at EOF if markers absent. |
| §4.3 Config flat key:value | Wrapper reads with `sed` + `trim_value`; no YAML parser | [scripts/llm-dev:65-89](scripts/llm-dev) | PASS — `trim_value` strips inline `# comment`, whitespace, surrounding quotes. |
| §4.4 AGENTS markers literal | `START_MARKER`/`END_MARKER` constants | [scripts/llm-dev:21-22](scripts/llm-dev) | PASS — exact strings match spec §4.4 + §11. |
| §4.5 Portability | All generated files repo-relative | [examples/llm-dev-config.example.yaml](examples/llm-dev-config.example.yaml); [scripts/install-adopter.sh:225-228](scripts/install-adopter.sh); [scripts/llm-dev:91-101](scripts/llm-dev) | PASS — `abs_path` resolves from config; no hard-wired absolute paths in any committed surface. |

## 3. Cross-reference consistency

- **Wrapper-to-spec parity:** Every `cmd_*` function exists and matches the spec §4.2 row. No drift.
- **Installer-to-spec parity:** Every `--<flag>` from spec §4.1 is parsed at [scripts/install-adopter.sh:80-111](scripts/install-adopter.sh).
- **Fixture-to-spec parity:** Every §6 test-strategy bullet maps to an assertion in [examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh) — see §11 of the spec for the cross-reference.
- **Schema-to-spec parity:** `manifest_version` enum at [manifest/deliverable-manifest.schema.yaml:208](manifest/deliverable-manifest.schema.yaml) includes `"1.5.0"`; enum is additive-only (verified by `scripts/verify-version-bump.sh`).
- **PROVENANCE-to-spec parity:** PROVENANCE.md v1.5.0 normative-files list includes installer, wrapper, fixture, config example — matches spec §2 in-scope list.
- **framework.md doctrine-to-spec parity:** The new "Industrialized adopter surface (v1.5.0+)" section in [framework.md](framework.md) defines four canonical paths (`.llm-dev/config.yaml`, `.llm-dev/framework`, `scripts/llm-dev`, AGENTS managed block) — matches spec §1 and §4.

## 4. Implementation quality

### Installer ([scripts/install-adopter.sh](scripts/install-adopter.sh))

- `set -euo pipefail` at line 35 — strict mode. Good.
- Arg parsing uses explicit case branches with `shift; var="${1:-}"` pattern — safe for missing values.
- `require_cmd` helper at line 64 exits 2 on missing dep, matching the documented exit-code contract.
- Python heredoc for semver sort is correctly fenced inside single-quoted ls-remote pipe.
- `mv "$tmp" "$config_path"` is atomic on POSIX file systems; good idempotency.
- Idempotency contract honored: config kept unless `--force`; wrapper refreshed only on `cmp -s` mismatch; submodule kept unless `--force`.

### Wrapper ([scripts/llm-dev](scripts/llm-dev))

- `set -euo pipefail` at line 19 — strict mode.
- `find_repo_root` ([scripts/llm-dev:48-58](scripts/llm-dev)) prefers git toplevel, falls back to `dirname/..` for non-git scenarios (e.g. plain-copy fixture mode). Correct.
- `abs_path` ([scripts/llm-dev:91-97](scripts/llm-dev)) handles both absolute and repo-relative inputs.
- `set_config_value` uses `awk` to rewrite-or-append a single key — preserves other keys; atomic via `mv`.
- `agents_block` is a heredoc with single-quoted EOF — no variable interpolation, so the block is byte-stable.
- `cmd_agents_install` awk script replaces between markers OR appends at EOF — handles both fresh-install and refresh cases.

### Fixture ([examples/install-adopter-fixture.sh](examples/install-adopter-fixture.sh))

- 16 assertion groups covering: install, config shape, framework checkout, wrapper, doctor, idempotency, agents (insert + idempotent + user-custom survival), new, verify, update, no-tag fallback, plain-copy fallback, portability, git-diff-check clean.
- `set -uo pipefail` (no `-e`) is intentional: the script's manual status-code checks via `status=0; ... || status=$?` would be short-circuited by `-e`.
- Trap on EXIT/INT/TERM ensures temp dirs are cleaned even on failure ([examples/install-adopter-fixture.sh:33-61](examples/install-adopter-fixture.sh)).
- All temp dirs created via `mktemp -d` with fallback for macOS BSD mktemp.

## 5. Risk assessment

| Risk (from spec) | Implementation coverage | Residual concern |
|------------------|-------------------------|------------------|
| R-1 AGENTS collision | Markers + awk preserve outside; fixture group 9 asserts user-custom survives | None — fixture covers. |
| R-2 Submodule friction | `doctor` checks framework checkout + scripts presence | None — adopter sees FAIL with submodule-init instruction. |
| R-3 Wrapper drift | `cmp -s` content-diff guard; log "content drift detected" | Documented trade-off; adopters informed via wrapper header. |
| R-4 Latest-tag resolution edge | Installer falls back to default branch; wrapper stays strict | Documented; explicit `--ref` escape hatch. |
| R-5 Review-board CLIs not verified | Explicit fallback artifacts (this review chain) | This lifecycle's central caveat; recorded in retro `p3_exception`. |
| R-6 Trusted local source | `--from` is explicit operator choice; documented | None — default flow uses remote. |
| R-7 Trusted update ref | Ref written to config + passed to `git checkout` | Refs are semver-shaped by convention; no injection vector. |

## 6. Verdict

**Approve.** The implementation is in parity with the approved spec. No D.1 blockers. Items ADV-1 / ADV-2 from B.1 are preserved as CODE-1 / CODE-2 at D.2 (the D.2 trio re-raises them as blockers so D.4 has a fix-summary attestation chain).
