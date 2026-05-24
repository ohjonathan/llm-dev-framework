---
id: runtime-overlay-architecture
type: atom
role: architecture-proposal
status: draft
version: 0.2
date: 2026-05-23
depends_on:
  - industrialized-adopter-onboarding-spec
  - v1.9-adopter-retro-backlog-hardening-spec
  - two-phase-commit-lifecycle-pattern
canonical_sources:
  - framework.md
  - playbook.md
  - tokens.md
  - templates/
  - manifest/generator-spec.md
  - scripts/
---

# Runtime Overlay Architecture - LLM Dev Framework

How llm-dev-framework adopts skills, plugins, and runtime extensions without
becoming runtime-specific or weakening strict-P3 evidence.

## 1. Context

The framework has grown into a large portable text bundle: `framework.md`,
`playbook.md`, `tokens.md`, 25 templates, manifest schemas, and 29 top-level
`verify-*.sh` scripts. The size is intentional: repeated prompt scaffolding
preserves role separation, evidence discipline, review-board diversity, and
portable adopter behavior. The cost is also real: prompt assembly is still a
manual macro expansion, and agents regularly need only a small slice of the
doctrine for the task in front of them.

The existing architecture already has the right decomposition. Every dispatch
is a composition of:

1. dispatch preamble,
2. inlined worker session contract,
3. role-specific template, and
4. runtime facts.

Runtime overlays make that composition easier to load and operate. They do not
change what counts as evidence.

## 2. Runtime Evidence

Direct-run checks on 2026-05-23 confirmed all target runtimes have a usable
skills/plugins/extensions surface. These checks establish feasibility only;
they do not establish lifecycle evidence for any deliverable.

| Runtime | Direct-run command | Observed output | Overlay surface confirmed | Evidence artifact |
|---|---|---|---|---|
| Codex | `codex --version`; `codex plugin --help` | `codex-cli 0.133.0`; plugin subcommands include `add`, `list`, `marketplace`, `remove` | Codex plugin with `skills/` and `.codex-plugin/plugin.json` | `docs/runtime-overlay-architecture.md` section 2 |
| Gemini | `gemini --version`; `gemini skills --help`; `gemini extensions --help` | `0.42.0`; skills subcommands include `list`, `enable`, `disable`, `install`, `link`, `uninstall`; extensions subcommands include `new`, `link`, `validate` | Gemini skills and extension package with `gemini-extension.json` | `docs/runtime-overlay-architecture.md` section 2 |
| Claude Code | `claude --version`; `claude plugin --help` | `2.1.149 (Claude Code)`; plugin subcommands include `install`, `list`, `validate`, `enable`, `disable`, `update` | Claude plugin with `.claude-plugin/plugin.json` and `skills/` | `docs/runtime-overlay-architecture.md` section 2 |
| Antigravity (AGY) | `agy --version`; `agy plugin --help` | `1.0.2`; plugin subcommands include `list`, `import`, `install`, `uninstall`, `enable`, `disable`, `validate`, `link` | AGY plugin with `plugin.json` at the package root and `skills/` | `docs/runtime-overlay-architecture.md` section 2 |

## 3. Decision

1. **The canonical source stays the portable bundle.** The source of truth is
   `framework.md`, `playbook.md`, `templates/`, `tokens.md`, manifest schemas,
   and verifier scripts. No runtime-specific overlay may fork doctrine.
2. **Rendered prompts remain the evidence path.** Every strict-P3 worker
   dispatch uses a fully rendered prompt with `prompt_path` and
   `prompt_sha256`. This remains true even when a runtime skill is installed.
3. **Runtime overlays are generated.** Skills, plugin manifests, extension
   manifests, references, and command helpers are emitted from the canonical
   bundle. They are never hand-authored in parallel.
4. **Overlays are ergonomics only.** They help an agent load context, choose
   templates, compose prompts, and invoke deterministic gates. They never
   satisfy P3 family diversity, dispatch completion, receipt validity, D.5
   verification, or D.6 final approval.
5. **Hook output is not receipt output.** A hook may invoke a deterministic
   gate and fail closed, but its output is stored as a gate-run artifact unless
   a future major version intentionally changes the receipt schema.

## 4. Two-Output Generator Model

```text
Canonical bundle
framework.md | playbook.md | templates/00-24 | tokens.md | schemas | scripts
        |
        v
Runtime overlay generator
        |
        +-- Output A: evidence package, mandatory for strict-P3 dispatch
        |   - fully rendered prompts/*.md
        |   - all tokens substituted
        |   - prompt_path + prompt_sha256 recorded
        |   - consumed by dispatch-family-review.sh and lifecycle receipts
        |
        +-- Output B: runtime overlay package, optional ergonomics
            - shared skills/<name>/SKILL.md library
            - shared references/ for progressive disclosure
            - Codex plugin package
            - Claude plugin package
            - Gemini extension package
            - Antigravity (AGY) plugin package
            - gate-run helper scripts
```

Output A is evidence-bearing. Output B is not.

The current implementation in this slice adds Output B generation through
`scripts/generate-overlays.sh` and the adopter wrapper command
`scripts/llm-dev generate-overlays`. Output A remains governed by
`manifest/generator-spec.md`; overlay generation must not alter rendered prompt
bytes or receipt hashes.

## 5. Mapping

| Bundle piece | Overlay form | Evidence-bearing |
|---|---|---|
| `framework.md` doctrine | Generated skill references and source map | No |
| `playbook.md` and `00-orchestrator-runbook.md` | `llm-dev-orchestrator` skill | No |
| `01-worker-session-contract.md` | Referenced by skills; still inlined into rendered prompts | Yes, only as rendered prompt bytes |
| `02-phase-dispatch-handoff.md` | `llm-dev-dispatch` skill guidance | Yes, only through rendered dispatch prompt and receipt fields |
| Templates `03`-`06`, `19` | `llm-dev-review-board` skill guidance | Yes, only through rendered review prompts, verdict artifacts, and receipts where applicable |
| Templates `07`, `15` | `llm-dev-verifier` skill guidance | Yes, only through explicit verifier/gate artifacts and lifecycle verification |
| Templates `08`-`14`, `16`-`18`, `20`-`24` | Skill references and generated source map | Mixed by template; overlays are never evidence |
| `verify-*.sh` scripts | Packaged command references and optional gate-run helper | The script output may be evidence only when captured by the canonical lifecycle artifact, not by skill activation |
| `install-adopter.sh` and `scripts/llm-dev` | `llm-dev-adopter` skill guidance | No |

## 6. Generated Skill Taxonomy

The overlay generator emits five small skills:

| Skill | Purpose |
|---|---|
| `llm-dev-orchestrator` | Entry-point selection, lifecycle navigation, manifest-first operation |
| `llm-dev-dispatch` | Prompt composition, family dispatch preparation, evidence-boundary reminders |
| `llm-dev-review-board` | Peer/alignment/adversarial/product/meta-consolidator orientation |
| `llm-dev-verifier` | D.5/D.6 verification, lifecycle receipts, staging checks, gate invocation |
| `llm-dev-adopter` | Install, doctor, update, new deliverable, overlay generation, strict-P3 command workflows |

Each `SKILL.md` stays short. Longer doctrine, command guidance, source maps,
and packaging details are generated under `references/` and loaded only when
needed.

## 7. Implemented Interfaces

The first concrete interface is Output B generation:

```bash
bash scripts/generate-overlays.sh --target codex|claude|gemini|agy|all --out <dir> [--force]
                                  [--agy-import-manifest <path>]
scripts/llm-dev generate-overlays --target codex|claude|gemini|agy|all --out <dir> [--force]
                                  [--agy-import-manifest <path>]
```

Generated package shape:

```text
<out>/overlays/
|-- .llm-dev-overlay-manifest.json
|-- shared/
|   |-- overlay-metadata.yaml
|   |-- references/
|   |-- scripts/run-gate-artifact.sh
|   `-- skills/<skill-name>/SKILL.md
|-- codex/
|   |-- .codex-plugin/plugin.json
|   |-- overlay-metadata.yaml
|   |-- references/
|   |-- scripts/
|   `-- skills/
|-- claude/
|   |-- .claude-plugin/plugin.json
|   `-- ...
|-- gemini/
|   |-- gemini-extension.json
|   `-- ...
`-- agy/
    |-- plugin.json                       # at package root, not nested
    |-- overlay-metadata.yaml
    |-- references/import-inventory.md    # AGY-specific provenance contract
    |-- scripts/
    `-- skills/
```

The AGY package places `plugin.json` at the package root (mirroring AGY's
`plugin install` discovery contract), unlike Codex and Claude which use
nested `.codex-plugin/` and `.claude-plugin/` directories. AGY's
`references/import-inventory.md` documents the imported-plugin provenance
boundary; the `--agy-import-manifest` validator hard-fails (exit 64)
**before** any overlay file is written when an inventory tries to override
framework-owned evidence fields (prompt hashes, evidence paths, lifecycle
receipt metadata, strict-P3 status). Antigravity plugins, plugin imports,
skill activation, and hook output remain `evidence_role: none` and are
**not** lifecycle evidence under any condition.

Each target package carries metadata equivalent to:

```yaml
overlay_target: shared|codex|claude|gemini|agy
overlay_targets:
  - codex
  - claude
  - gemini
  - agy
overlay_source_bundle_version: <framework-version>
generated_from:
  - framework.md
  - playbook.md
  - templates/
  - tokens.md
  - manifest/generator-spec.md
  - scripts/
evidence_role: none
strict_p3_evidence: false
rendered_prompts_required_for_evidence: true
hook_output_policy: gate-run-artifact-only
```

The root `.llm-dev-overlay-manifest.json` is a generated-ownership sentinel.
`--force` may replace an existing `overlays/` directory only when that sentinel
is present; foreign `overlays/` directories are refused instead of deleted.

Reserved future interfaces for the evidence prompt generator:

```bash
scripts/llm-dev run <manifest>
scripts/llm-dev exec ...
scripts/llm-dev generate <manifest> --out <dir>
scripts/llm-dev generate-all <manifest> --out <dir>
```

Those commands must not be treated as implemented until Output A prompt
generation and evidence execution exist and can prove byte-stable rendered
prompts.

## 8. Hook Policy

Hooks are allowed only as deterministic gate invokers. A hook MAY:

- run a `verify-*.sh` script,
- fail closed when configured as blocking,
- write stdout/stderr and exit status to a gate-run artifact,
- point a human or verifier to the canonical command that should be cited.

A hook MUST NOT:

- append or modify lifecycle receipts,
- claim strict-P3 completion,
- satisfy D.5 or D.6 by itself,
- replace `verify-lifecycle.sh`,
- depend on skill activation as proof that a worker reviewed anything.

The generated `run-gate-artifact.sh` helper encodes this policy by writing an
explicit `evidence_role: gate-run-artifact-only` field into its artifact.

## 9. V2 Output A Alignment

PR #30 can be read as the Output B foundation for an eventual LLM-Dev v2.0
engine. That interpretation is correct only if the v2 evidence engine remains
on the Output A side of the boundary until it is deliberately implemented.

Future Output A work may include:

- an automated orchestrator exposed as `scripts/llm-dev run <manifest>` that
  compiles rendered prompts, dispatches families, collects artifacts, and
  appends receipt data;
- a direct API substrate for Anthropic, Google, OpenAI, and other providers,
  with retry/backoff behavior recorded as execution metadata rather than
  hidden inside local CLI shell-out, likely exposed through a future
  `scripts/llm-dev exec` command;
- cryptographic receipt signing, using a developer-machine key or GitHub OIDC
  runner identity to sign prompt, artifact, and receipt hashes;
- tiered lifecycle modes such as Fast/Advisory, Standard-P3, and
  Cryptographically Certified Strict-P3, selected explicitly by manifest.
- pre-commit staging sweepers for grep-gate, path-containment, and token
  checks, with hook output persisted outside lifecycle receipt inventories;
- outage-resilient re-adjudication replay that reuses exact hash-bound prompts
  after provider capacity recovers;
- spec-diff targeted review prompts that reduce reviewer load while binding
  the base spec, proposed diff, git diff, and affected artifact hashes.

Those directions are intentionally not implemented by this Output B generator.
They carry these guardrails:

- Output B metadata remains `evidence_role: none`.
- Overlays may point an agent to future Output A concepts, but they may not
  claim `llm-dev run`, `llm-dev exec`, API dispatch, signed receipts, tiered
  lifecycle enforcement, re-adjudication replay, or spec-diff targeting are
  available.
- Any API-backed dispatch substrate must preserve provider/family separation,
  rendered prompt hash binding, transcript or response artifact capture, and
  retry/rate-limit provenance.
- Signed receipts must bind at least `prompt_path`, `prompt_sha256`, output
  artifact hashes, receipt hash, execution identity, and timestamp.
- Tiered lifecycle modes must be manifest-declared, visibly label the evidence
  tier, and never silently downgrade a strict-P3 lifecycle.
- Re-adjudication automation must append upgrade evidence and preserve fallback
  history rather than erasing prior provider-limited receipts.
- Spec-diff review must bind the base artifact hash, proposed diff hash, git
  diff hash, and rendered prompt hash so reduced context cannot hide unrelated
  changes.
- Adding signed receipts or skill-bound worker contracts is a future major
  version decision because it changes receipt semantics.

## 10. Rollout

1. Land this architecture proposal and Output B generator.
2. Validate generated Codex, Claude, and Gemini packages in a temporary output
   directory.
3. Run a throwaway pilot with `llm-dev-orchestrator` and `llm-dev-dispatch`
   enabled, while still dispatching workers with rendered prompts.
4. Expand pilot usage to the five-skill taxonomy.
5. Only after stable pilot results, revisit Output A prompt generation and the
   reserved `run` / `exec` / `generate` / `generate-all` wrapper commands.
6. Treat a skill-bound worker contract as a future major-version decision
   requiring receipt schema changes for skill identity/version/hash binding.

## 11. Acceptance Criteria

- `ontos map --verbose` has no new warning for this document.
- `scripts/generate-overlays.sh --target all --out <tmp> --force` emits all
  runtime packages including the AGY (Antigravity) target.
- `python3 examples/runtime-overlay-fixture.py` verifies generated metadata,
  manifests, wrapper delegation, v2 Output A roadmap guardrails, gate-run
  artifact formatting (including fenced output containing backticks), the
  AGY package shape (`plugin.json` at root, metadata stamped
  `evidence_role: none`), the four `--agy-import-manifest` override-attack
  refusals (prompt_sha256, path traversal, evidence metadata mutation,
  strict-P3 status injection), and the safe-inventory recording path.
- Codex plugin JSON parses as valid JSON.
- `claude plugin validate <tmp>/overlays/claude` passes.
- `gemini extensions validate <tmp>/overlays/gemini` passes.
- `agy plugin validate <tmp>/overlays/agy` passes when the AGY CLI is locally
  available; absence of the validator is not a stop condition.
- Existing lifecycle receipt schema remains unchanged.
- Existing strict-P3 lifecycle verification behavior remains unchanged.
- Generated overlays contain `evidence_role: none` metadata; AGY imported
  plugin inventory cannot be cited as lifecycle evidence.
