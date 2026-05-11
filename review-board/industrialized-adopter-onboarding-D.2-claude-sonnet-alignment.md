---
id: industrialized-adopter-onboarding-D.2-claude-sonnet-alignment
deliverable_id: industrialized-adopter-onboarding
phase: D.2
round: r1
role: alignment
family: claude-sonnet
provider_limited_fallback: true
strict_p3_gap: "Author family is claude-opus. D.2 alignment lens claimed as claude-sonnet but executed in the claude-opus orchestrator session as a self-authored fallback review under the user's explicit fallback policy. Same provider as author (claude); no cross-provider Alignment dispatch."
evidence_labels_used: [static-inspection]
reference_documents_consulted:
  - framework.md
  - PROVENANCE.md
  - ROADMAP.md
  - CHANGELOG.md
  - README.md
  - manifest/deliverable-manifest.schema.yaml
  - manifest/industrialized-adopter-onboarding.yaml
  - docs/specs/industrialized-adopter-onboarding-spec.md
status: completed
---

# D.2 Alignment Review — industrialized-adopter-onboarding / r1 / claude-sonnet (PROVIDER-LIMITED FALLBACK)

> **PROVIDER-LIMITED FALLBACK — NOT P3 EXTERNAL-FAMILY EVIDENCE.** D.2
> alignment lens against the implementation, authored inside the
> claude-opus orchestrator session under the user's explicit fallback
> policy. No external claude-sonnet CLI dispatch occurred.

## 1. Architecture compliance

The implementation respects the framework architecture:

- **P15 portability** preserved across all generated surfaces: [examples/llm-dev-config.example.yaml](examples/llm-dev-config.example.yaml) holds only repo-relative paths; the installer writes only repo-relative paths into [scripts/install-adopter.sh:225-228](scripts/install-adopter.sh); the wrapper resolves all paths through `abs_path` over the config-supplied relative `framework_path` at [scripts/llm-dev:91-101](scripts/llm-dev).
- **Additive-only schema enum** preserved at [manifest/deliverable-manifest.schema.yaml:208](manifest/deliverable-manifest.schema.yaml) — `manifest_version` enum gains `"1.5.0"` without dropping any prior value.
- **No template touches** — `git diff --name-only` shows zero changes under `templates/`, satisfying manifest `forbidden_paths`.
- **No doctrine principle renamed or removed** — `framework.md` gains the "Industrialized adopter surface (v1.5.0+)" section additively; prior P1–P18 sections remain.

## 2. Cross-surface consistency

| Surface pair | Consistency check | Status |
|--------------|--------------------|--------|
| Installer `--manifest-dir` default vs Wrapper `manifest_dir()` default | Both default to `manifests` | OK ([scripts/install-adopter.sh:40](scripts/install-adopter.sh); [scripts/llm-dev:228](scripts/llm-dev)) |
| Installer `DEFAULT_FRAMEWORK_PATH` vs Wrapper `framework_path()` resolution | Installer writes `.llm-dev/framework`; wrapper resolves it via `abs_path(config_required framework_path)` | OK |
| Installer config heredoc vs Wrapper `config_get` parser | Installer writes flat `key: value`; `trim_value` strips whitespace, inline comments, and quotes — accepts the heredoc shape | OK |
| Installer wrapper-copy vs Wrapper file-identity | `cmp -s` byte-identity check on refresh; fixture asserts byte-identity to framework source | OK ([examples/install-adopter-fixture.sh:155-158](examples/install-adopter-fixture.sh)) |
| AGENTS marker constants (installer / wrapper / spec / framework.md) | Identical string `<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->` in all four | OK |
| `manifest_version: "1.5.0"` (schema enum / deliverable manifest / CHANGELOG / ROADMAP) | All four cite the same version literal | OK |
| `framework_path` key name (spec §4.3 / wrapper / installer / config example) | All four use the literal `framework_path` | OK |

## 3. Doctrine alignment

- The new framework.md section "Industrialized adopter surface (v1.5.0+)" defines four canonical adopter-side paths. The implementation honors them: installer writes them, wrapper resolves through them, fixture asserts against them.
- The "agent activation rule" in framework.md says: "If `.llm-dev/config.yaml` exists, activate the framework." The wrapper's `cmd_doctor` is the canonical activation health-check, and the README one-prompt install section explicitly tells LLM agents to run `doctor` after install.
- The v1.2 manual onboarding flow remains documented in [README.md](README.md) and supported by [examples/day-one.sh](examples/day-one.sh) — backward-compat preserved.

## 4. PROVENANCE consistency

[PROVENANCE.md](PROVENANCE.md) v1.5.0 normative-files subsection lists:
- `.llm-dev/config.yaml` (load-bearing adopter-side path)
- `.llm-dev/framework` (load-bearing path)
- `scripts/llm-dev` (load-bearing entry point)
- AGENTS managed block (load-bearing markers)

All four are public interfaces. Renaming any breaks adopters. The implementation does not rename them; the spec's §9 anti-goals forbid renaming them.

## 5. Verdict

**Approve (alignment), with deference to D.2 Peer's preserved blockers CODE-1 + CODE-2.**

The alignment lens finds no doctrinal or cross-surface inconsistency. The two blockers preserved at D.2 are implementation-quality concerns about end-to-end fallback paths (no-tag remote / plain-copy), which the Peer lens correctly raised. From an alignment standpoint, the implementation is coherent and consistent; the blockers are about ensuring the implementation's documented fallback paths are exercised by mechanical fixture coverage.

## 6. Findings

### Blocking (Alignment)

None at the alignment lens. (Defer to D.2 Peer's CODE-1 / CODE-2.)

### Should-fix (Alignment)

| ID | Description | Location |
|----|-------------|----------|
| A-2 | The framework.md "Industrialized adopter surface" section ([framework.md](framework.md)) declares the four canonical paths but does not explicitly state that the `manifest_dir` config key resolves via the wrapper's `manifest_dir()` function ([scripts/llm-dev:103-105](scripts/llm-dev)), which falls back to literal `manifests` if absent. Adopters who omit the key get the default; adopters who set an absolute path get it (`abs_path` is a no-op for absolute paths). Documenting this fallback in framework.md would be marginally clearer. Deferred. |

### Minor (Alignment)

None.

## 7. Watch-item re-attestation

CLEAN. The implementation enforces the P15 portability invariant end-to-end (installer writes relative; wrapper resolves via `abs_path`; fixture asserts no absolute paths leaked). Spec §4.5 + manifest `watch_item` + gate `G-scope-1` are mutually reinforcing.
