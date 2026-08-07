# LLM Development Framework — v2.0.4

A portable, project-agnostic meta-prompt framework for LLM-driven
software development. Adopt it into any repo, point it at the model
CLIs you already have, and you get a working orchestration contract
for cross-model LLM workers across a four-phase development lifecycle
(Spec → Spec Review → Implementation → Code Review) with hash-bound
execution receipts, strict-P3 review-board cardinality, and honest
provider-limited fallback modes when your CLI fleet can't satisfy
strict-P3.

v2.0.4 — **Wave 1 reliability and preflight truth** — hardens fence-aware
review-stream classification, AGY transcript recovery, transactional
review-spend bounds, process-group timeout handling, and the worker-CLI
inventory reported by `doctor`. It also publishes the design-only
evidence-location RFC and the truthful Wave 1 authority/closeout record.
Strict-P3 invariants remain unchanged: `family` is still the sole cardinality
axis, and route, run-state, fallback, control-plane, or preflight metadata
never becomes receipt evidence. Provider-limited and waived work remains
explicitly **HELD**; #126, #214, and #246 remain open. The schema widen is
additive: existing v1.0.0–v2.0.3 manifests and v1–v4 receipt inventories
validate and behave unchanged.
Per-release detail lives in [`CHANGELOG.md`](CHANGELOG.md); adopter
upgrade paths live in
[`docs/adopter-v1-11-0-upgrade-guide.md`](docs/adopter-v1-11-0-upgrade-guide.md)
and [`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md).

> **Release status.** The current released version is the top entry of
> [`CHANGELOG.md`](CHANGELOG.md) (mechanically enforced: `scripts/llm-dev
> verify-live-docs` checks this README's title against it, and
> `scripts/verify-version-bump.sh` checks tag parity). Framework slices
> ship without strict-P3 certification (`scripts/verify-lifecycle.sh`
> emits `strict_p3_review_complete`, `provider_limited_fallback_complete`,
> or `operator_judged_fallback_complete`; framework-slice boards reach
> none of the strict tier) because a single-orchestrator-session review
> board has fewer than three distinct non-author families; strict-P3
> certification for adopter deliverables is unchanged and remains
> achievable when the adopter's CLI fleet provides ≥3 distinct non-author
> families.

## How It Works — Visual Overview

A four-phase lifecycle (`0 → A → B → C → D → E`) with two hard gates,
driven by an orchestrator that dispatches headless workers across model
families. The complete visual walkthrough — full phase state machine,
dispatch sequence, branch/worktree model, and artifact flow — lives in
[`docs/workflow-visualization.md`](docs/workflow-visualization.md).

**The lifecycle at a glance**

```mermaid
flowchart LR
    PRE["Pre-A<br/>(optional)"] --> P0["0 · Scope Lock"]
    P0 --> A["A · Spec"]
    A --> B["B · Spec Review"]
    B --> G1{{"Gate 1<br/>Spec Approved"}}
    G1 --> C["C · Implement"]
    C --> D["D · Code Review"]
    D --> G2{{"Gate 2<br/>Merge Approved"}}
    G2 --> M["Merge --no-ff<br/>+ release tag"]
    M --> E["E · Retro"]
    B -.->|needs fixes| A
    D -.->|needs fixes| C
```

**Every review board is three independent lenses, held by three distinct non-author families**

```mermaid
flowchart TD
    ART["Artifact under review<br/>spec or PR diff"]
    ART --> PEER["Peer<br/>Is this good?"]
    ART --> ALIGN["Alignment<br/>Does it match approved docs?"]
    ART --> ADV["Adversarial<br/>How does it fail?"]
    PEER --> META["Meta-consolidator<br/>non-author family"]
    ALIGN --> META
    ADV --> META
    META --> V["Canonical verdict<br/>Blocking / Should-fix / Minor"]
```

The adversarial lens must be a different *provider* than the author
family (`anthropic` / `openai` / `google`); every board needs ≥3
distinct non-author families (strict-P3).

**Model diversity is by family; dispatch is by execution CLI**

```mermaid
flowchart LR
    CL["Claude<br/>anthropic"] --> D1["Agent-tool dispatch"]
    CX["Codex<br/>openai"] --> D2["codex exec …"]
    GM["Gemini<br/>google"] --> D3["agy --sandbox --print @prompt-file"]
    GP["GPT<br/>openai"] --> D4["via codex substrate<br/>--model gpt-*"]
    GL["GLM / Qwen<br/>(v1.14.0)"] --> D5["opencode substrate<br/>Neuralwatt-served"]
```

AGY and OpenCode are execution **substrates**, not families. The v1.14.0
routing tuple separates `family` (the only strict-P3 cardinality axis)
from `serving_provider` / `execution_cli` / `evidence_trust_tier`. AGY is the
Google-family execution substrate, and `codex` / `gpt` share vendor
`openai`. GLM and Qwen are non-first-party routes: **GLM** can be
promoted to strict-P3 by the named profile
`neuralwatt-opencode-glm-5-2-v1`, while **Qwen** stays advisory-only
until a future Qwen profile exists.

**Consensus is evidence, not arithmetic (P5)**

```mermaid
flowchart LR
    AP["2 families: Approve"] --> Q{"Blocker carries<br/>file:line + reproduction?"}
    BL["1 family: Blocker"] --> Q
    Q -->|yes| K["Blocker preserved"]
    Q -->|no| DG["Downgraded to should-fix"]
```

A single evidence-backed blocker overrides two unsupported approvals.

## Quick Start

### One-prompt install (v1.5.0+)

For an LLM agent operating in a fresh adopter repo, copy-paste this
prompt — it activates the framework via the canonical installer
without needing maintainer-machine paths or environment knowledge:

```text
Install llm-dev-framework into this repo using the canonical
installer:

1. Confirm the working directory is a git repository (run
   `git rev-parse --show-toplevel`); if not, ask before running
   `git init`.

2. Run the installer from a temporary clone of the framework:
       FW=$(mktemp -d)
       git clone --depth=1 https://github.com/ohjonathan/llm-dev-framework.git "$FW"
       bash "$FW/scripts/install-adopter.sh"
   This adds the framework as a git submodule at
   `.llm-dev/framework` pinned to the latest semver tag (falling
   back to the remote default branch if no semver tag exists yet),
   writes `.llm-dev/config.yaml`, copies `scripts/llm-dev` into
   this repo, and inserts the managed AGENTS.md activation block
   (placed inside any existing `<!-- USER CUSTOM -->` section).

3. Verify the install:
       scripts/llm-dev doctor

4. Stage and commit:
       git add .gitmodules .llm-dev/ scripts/llm-dev AGENTS.md
       git commit -m "Adopt llm-dev-framework"

5. Scaffold a deliverable when ready:
       scripts/llm-dev new <deliverable-id>
```

After the install, `scripts/llm-dev` is the canonical entry point.
For air-gapped or fixture installs, the installer accepts
`--from <local-framework-path>` instead of cloning from a remote;
see [`examples/install-adopter-fixture.sh`](examples/install-adopter-fixture.sh)
for the documented contract.

The legacy manual onboarding flow (verbatim bundle copy +
`tokens.local.md` + `day-one.sh`) is still supported for adopters
who do not want a submodule; see the
[v1.2 manual onboarding appendix](#legacy-manual-onboarding-v12) below.

### Upgrade an existing adopter to the current release

```bash
scripts/llm-dev update --to latest        # resolves to the newest published tag
scripts/llm-dev doctor
```

Existing intent files remain schema-compatible. After June 18, 2026,
Google-family work should use AGY; direct Gemini CLI dispatch and AGY-to-Gemini
fallback are retired in the wrapper.
See
[`docs/adopter-v1-11-0-upgrade-guide.md`](docs/adopter-v1-11-0-upgrade-guide.md)
for the current-release upgrade path (Adopter Retro Ergonomics), and
[`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md)
for AGY health classes and retired Gemini fallback guidance.

## What You Get

| Surface | What it is |
|---|---|
| `framework.md` | Doctrine: numbered principles, phase state machine, review-board design |
| `playbook.md` | Operator walkthrough: how to wire the templates together |
| `tokens.md` | Canonical `<ANGLE_UPPER>` substitution-token glossary |
| `templates/00`-`24` | Per-phase / per-role meta-prompt templates (spec, spec-review, implementation, code-review, plus pre-A entry points, product lens, meta-orchestrator, etc.) |
| `manifest/deliverable-manifest.schema.yaml` | Typed YAML schema for a deliverable (additive, version-gated fields through v2.0.4 — new requirements bind only at new manifest_version values) |
| `manifest/route-profile.schema.yaml` | Typed schema for `.llm-dev/routes.yaml` operator route profiles (model family, serving provider, execution CLI, protocol, credentials, and role/phase preferences) |
| `manifest/example-manifest.yaml` | Worked v1.0.0-shape example (non-user-facing) |
| `manifest/example-user-facing-manifest.yaml` | Worked v1.1-shape example with Product lens |
| `scripts/llm-dev` | Repo-local adopter wrapper (resolves the framework via `.llm-dev/config.yaml`) |
| `scripts/install-adopter.sh` | Adopter installer + auto-pin to latest semver tag |
| `scripts/verify-*.sh` | Mechanical conformance suite (schema, tokens, frontmatter, P3, lifecycle, dispatch, release, portability) |
| `scripts/generate-overlays.sh` | Generates non-evidence runtime overlay packages for Codex / Claude / Gemini / AGY |

A full per-file inventory lives in
[`PROVENANCE.md`](PROVENANCE.md). The template index is in
[`playbook.md`](playbook.md).

## Daily Workflow

| Command | Purpose |
|---|---|
| `scripts/llm-dev doctor` | Verify config + framework checkout + dependency CLIs; use `--intent <path>` to surface post-cutoff legacy Gemini advisories. |
| `scripts/llm-dev new <id>` | Scaffold manifest + tracker for a new deliverable. |
| `scripts/llm-dev verify <manifest>` | Run the four manifest-scoped conformance checks. |
| `scripts/llm-dev verify-lifecycle <manifest>` | Verify lifecycle receipts against strict-P3 or fallback modes. |
| `scripts/llm-dev verify-staging ...` | Check staged / unstaged paths before commit and D.6 approval. |
| `scripts/llm-dev re-adjudication list\|verify <manifest>` | Inspect or verify provider-limited fallback re-adjudication queues. |
| `scripts/llm-dev record-fallback-receipt --manifest <path> --inventory <path> --phase <phase> --role <role> --family <family> --from-failed-dispatch <result.yaml> --dispatch-id <id>` | Generate a provider-limited fallback receipt + dispatch bundle from manifest-declared blockage evidence after validating a real failed dispatch row. |
| `scripts/llm-dev rebind-artifact --result <path> --dispatch-id <id> --artifact <path> --reason <text>` | Validate and record post-hoc artifact relocation. |
| `scripts/llm-dev repair-redispatch --manifest <path> --old-run-id <id> --new-run-id <id> --reason <text> --issue-ref <ref> [--freeze-new-captures]` | Mark pre-fix redispatch histories superseded and freeze shared captures to immutable paths. |
| `scripts/llm-dev strict-p3-commands <manifest>` | Emit canonical final verification commands from manifest fields. |
| `scripts/llm-dev post-merge --pr <n> --branch <branch> [--verify-all]` | Reconcile merged PR branches and run post-merge validation. |
| `scripts/llm-dev review-chain report <manifest>` | Report non-gating review-family chain depth. |
| `scripts/llm-dev verify-live-docs` | Sweep live docs for stale release/version phrases. |
| `scripts/llm-dev verify-authoring-constraints ...` | Run the scoped proximity, AC-drift, and token-scope scanners (v1.10.3+). |
| `scripts/llm-dev verify-post-d6-scope ...` | Reject post-D.6 normative edits without re-review/scope-down disposition. |
| `scripts/llm-dev verify-handoff-base ...` | Fetch remote main and reject stale handoff-base assumptions. |
| `scripts/llm-dev capability assess --mode inventory\|live [--include-primary]` | Inventory Neuralwatt/OpenCode routes or run paid advisory role probes; raw transcripts stay local under `.llm-dev/capability-runs/`; redacted reports are operator-reviewed commit artifacts. |
| `scripts/llm-dev generate-overlays --target codex\|claude\|gemini\|agy\|all --out <dir>` | Emit non-evidence runtime overlay packages. |
| `scripts/llm-dev update --to latest\|vX.Y.Z\|<ref>` | Re-pin the framework checkout. |
| `scripts/llm-dev agents install` | Refresh the AGENTS.md managed block. |

## Release history

Per-release notes — including the v1.10.x line (Adopter Retro
Hardening, Redispatch Evidence Repair, Open-Issue Remediation, and the
AGY substrate introduction) — live in [`CHANGELOG.md`](CHANGELOG.md).
This README no longer duplicates them: triple-maintained release prose
is exactly how the README drifted two releases stale before v1.11.1's
mechanically-enforced banner (see `scripts/llm-dev verify-live-docs`).

One recurring confusion is worth restating here: **AGY is an execution
CLI substrate for Gemini-family dispatch, not a review family.** There
is no `family: agy`; AGY plugin/skill/hook output is never lifecycle
evidence. The current AGY contract is summarized in
[`docs/specs/v1.10.0-agy-google-dispatch-spec.md`](docs/specs/v1.10.0-agy-google-dispatch-spec.md);
the historical fallback contract is
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md);
the upgrade path is
[`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md).

## Safety And Evidence Model

- **Strict-P3 cardinality.** Phases B.1 / D.2 / D.5 require ≥3
  distinct non-author review families. AGY does not relax this — AGY
  and Gemini CLI count as one `google`/`gemini` provider slot.
- **Hash-bound execution receipts.** `scripts/verify-lifecycle.sh`
  recomputes output-artifact sha256 against each lifecycle receipt
  and rejects forged receipts. Receipts are consistency-bound but
  unsigned; CI-side HMAC + attestation is future work.
- **Provider-limited fallback.** Adopters whose CLI fleet cannot
  satisfy strict-P3 can declare `harness_blocked_families[]`,
  `harness_blocked_providers[]`, and a
  `provider_limited_review_exception` block; the verifier emits
  `provider_limited_fallback_complete` instead of failing. See
  [`docs/specs/v1.8-provider-limited-fallback-spec.md`](docs/specs/v1.8-provider-limited-fallback-spec.md).
  Since v1.10.1, zero-attempt fallback claims fail closed. Use
  `scripts/llm-dev record-fallback-receipt` to generate the fallback
  receipt and supporting dispatch bundle from manifest-declared
  blockage evidence plus a pre-existing failed dispatch result row.
  The generator binds evidence at creation time; the verifier then
  validates receipt evidence path/sha self-consistency and preserves
  the strict-P3 gap.
- **Author-family exclusion + adversarial-provider distinction.**
  Carried forward from v1.7.x. The adversarial reviewer's provider
  must differ from the author's.
- **Active `model_restrictions` fail closed under fallback.** The
  `intent_model_restrictions` snapshot is keyed on intent's
  `expected_cli`. A forged receipt that drops the snapshot or claims
  a denied model is rejected (v1.10.0 fixture F25 exercises this
  guard explicitly).
- **Runtime overlays are non-evidence.** Generated Codex / Claude /
  Gemini / AGY packages stamp `evidence_role: none` and
  `strict_p3_evidence: false`. Plugin imports, skill activation, and
  hook output are not lifecycle evidence.
- **Framework-slice release status.** Framework slices ship without
  strict-P3 certification — their boards reach none of
  `scripts/verify-lifecycle.sh`'s strict-tier statuses (see the
  Release status note above). Strict-P3 certification for adopter
  deliverables is unchanged.

## Docs Map

| When you need… | Read |
|---|---|
| The full release history and per-version detail | [`CHANGELOG.md`](CHANGELOG.md) |
| Release-line planning and deferred items | [`ROADMAP.md`](ROADMAP.md) |
| Numbered doctrine, phase state machine, review-board design | [`framework.md`](framework.md) |
| A visual walkthrough of the whole workflow (diagrams) | [`docs/workflow-visualization.md`](docs/workflow-visualization.md) |
| Operator walkthrough and per-phase recipes | [`playbook.md`](playbook.md) |
| Substitution-token glossary | [`tokens.md`](tokens.md) |
| The AGY fallback contract (v1.10.0) | [`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md) |
| AGY upgrade path for existing adopters | [`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md) |
| v1.11.0 Adopter Retro Ergonomics upgrade path | [`docs/adopter-v1-11-0-upgrade-guide.md`](docs/adopter-v1-11-0-upgrade-guide.md) |
| Normative vs non-normative file inventory; downstream adoption notes | [`PROVENANCE.md`](PROVENANCE.md) |
| End-to-end mental walkthrough (non-user-facing) | [`examples/walkthrough-mini-deliverable.md`](examples/walkthrough-mini-deliverable.md) |
| End-to-end mental walkthrough (user-facing with Product lens) | [`examples/walkthrough-user-facing.md`](examples/walkthrough-user-facing.md) |

## Requirements

- **≥4 model-family CLIs configured** (for strict-P3 dispatch).
  v1 requires one author family plus three distinct non-author
  families for every review board, with no degraded modes. A second
  variant of the same family (e.g., a smaller sibling model) counts
  as a distinct family so long as it is a separate CLI invocation.
  Adopters whose CLI fleet cannot satisfy this can use the
  provider-limited fallback mode (see "Safety And Evidence Model"
  above).
- **Git + shell access on the orchestrator host.** Workers may have
  reduced capability (some families cannot execute shell); the
  orchestrator always does.
- **`check-jsonschema` is required** (not optional).
  `scripts/verify-schema.sh` validates the example manifests against
  `manifest/deliverable-manifest.schema.yaml` using this tool. As of
  v1.1.1 the script fails hard (exit 1) if the tool is absent — the
  silent-skip mode was removed because it looked identical to a
  passing check.

  ```bash
  pipx install check-jsonschema
  python3 -m pip install --user --break-system-packages pyyaml
  ```

- **PyYAML must be importable by the interpreter `python3` resolves to —
  a virtualenv does not work.**
  `examples/post-cutoff-legacy-gemini-warning-fixture.py` symlinks
  `python3` to `sys.executable` inside a stub `bin` directory and resets
  `PATH`; resolving that symlink discards a virtualenv's `site-packages`,
  so the probe falls back to the *base* interpreter and reports
  `PyYAML unavailable` even when the venv has it.

  This matters more than a normal missing dependency: without PyYAML the
  suite does not fail, it passes **vacuously**. Roughly 40 verifiers exit 2
  (skip) and `scripts/verify-all.sh` still exits 0. Confirm with:

  ```bash
  python3 -c 'import yaml; print(yaml.__version__)'
  ```

  Pinned versions for the deterministic suite live in
  [`requirements-dev.txt`](requirements-dev.txt).

- **AGY (v1.10.0+).** New consumer/free Google-family work should
  use the AGY substrate (`intent.expected_cli: agy`) after Google's
  June 18, 2026 Gemini CLI serving cutoff. `--expected-cli gemini`,
  `intent.expected_cli: gemini`, and `execution_cli_fallback.allowed: true`
  are refused by the wrapper. Receipt-bearing AGY dispatch requires stable
  `1.1.1+` for the `--print @<canonical-prompt-file>` contract; older or
  unparseable versions are refused. Install per Google's Antigravity CLI
  documentation.

## Versioning

This bundle versions as a unit: `llm-dev-vMAJOR.MINOR.PATCH`. See
[`CHANGELOG.md`](CHANGELOG.md) for the full release log; recent
release tags are visible via `git tag --list 'v1.*'`. Breaking
changes to template contracts bump the major (→ `llm-dev-v2/`).
v1.11.0 closed the issue #64 Adopter Retro Ergonomics backlog. The
F-AUTH closure work remains deferred (tracked in
[`ROADMAP.md`](ROADMAP.md)) until AGY 1.1.x ships a real `auth`
subcommand.

## Provenance

Derived from an internal four-phase playbook and a post-mortem
orchestration report from a multi-model deliverable. Every numbered
principle in [`framework.md`](framework.md) carries a provenance
comment pointing back to its source. Normative vs non-normative file
boundaries are documented in [`PROVENANCE.md`](PROVENANCE.md).

## License

Apache License 2.0. See [`LICENSE`](LICENSE) at the bundle root for
the full text. Downstream adopters copying this bundle must retain
`LICENSE` in the downstream copy. Apache 2.0 is permissive, includes
an explicit patent grant, and is compatible with most commercial and
open-source licenses.

---

## Legacy: manual onboarding (v1.2+)

For adopters who do not want a git submodule, the v1.2 manual
onboarding flow is still supported.

### 1. Drop the bundle into your repo

Copy `frameworks/llm-dev-v1/` into `<adopter-repo-root>/ops/llm-dev-v1/`
(or any path — the bundle is self-contained).

### 2. Run the bootstrap

```bash
cd <adopter-repo-root>
bash ops/llm-dev-v1/examples/day-one.sh <deliverable-id>
```

This creates a manifest skeleton at
`<MANIFEST_DIR>/<deliverable-id>.yaml`, a tracker skeleton at
`docs/trackers/<deliverable-id>.md`, and `tokens.local.md` alongside
the bundle copy.

### 3. Fill `tokens.local.md`

Open `ops/llm-dev-v1/tokens.local.md` and populate at minimum:

- `<WORKSPACE>` — absolute path to `<adopter-repo-root>`.
- `<REPO_URL>`, `<DEFAULT_BRANCH>` — your VCS identity.
- `<CLI_CLAUDE?>` / `<CLI_CODEX?>` / `<CLI_CODEX_MODEL?>` /
  `<CLI_GEMINI?>` / `<CLI_AGY?>` — your CLI invocations + the Codex
  model.
- `<TEST_COMMAND>` — your test runner.
- `<MANIFEST_DIR>` — where your manifests live.

### 4. Preflight + verify-adopter

```bash
bash ops/llm-dev-v1/scripts/verify-tokens.sh --probe-codex-model <CLI_CODEX_MODEL>
bash ops/llm-dev-v1/scripts/verify-adopter.sh <MANIFEST_DIR>/<deliverable-id>.yaml
```

Both must pass before any worker dispatches. The Codex probe catches
the D3 FL#2 failure mode (model-access denied despite CLI working);
`verify-adopter` runs the four manifest-scoped conformance checks
(schema, P3, gate-categories, artifact-paths).

For the strict-P3 lifecycle-execution gate, run:

```bash
scripts/llm-dev verify-lifecycle <MANIFEST_DIR>/<deliverable-id>.yaml
# or directly:
bash ops/llm-dev-v1/scripts/verify-lifecycle.sh \
  <MANIFEST_DIR>/<deliverable-id>.yaml --mode strict-p3
```

### 5. Dispatch

Follow the entry-point table in [`playbook.md`](playbook.md)
(Proposal / Triage / Validation / Phase 0). Workers use the templates
under [`templates/`](templates/). Resume a halted session via
[`templates/11-continuation-prompt.md`](templates/11-continuation-prompt.md);
run a standalone review board via templates 03 / 04 / 05 + 06.

### Per-language scope-lock starting points

Scope-lock blocks (`scope.allowed_paths`, `scope.forbidden_paths`,
`scope.forbidden_symbols`) depend on your project's language. These
are starting points, not prescriptions.

**Python**
- `allowed_paths`: `src/<module>/`, `tests/test_<module>.py`.
- `forbidden_paths`: `migrations/`, `.github/`, secrets paths.
- `forbidden_symbols`: `requests.`, `httpx.`, `import asyncio` (for
  sync/offline modules); adjust per deliverable.
- `<TEST_COMMAND>`: `pytest -xvs`.

**TypeScript / Node.js**
- `allowed_paths`: `src/<feature>/`, `src/components/<feature>/`,
  `tests/<feature>.test.ts` (or `.spec.ts`).
- `forbidden_paths`: `node_modules/`, `.next/`, `dist/`, `build/`,
  `.github/`.
- `forbidden_symbols`: `any` (typed-out), `@ts-ignore`, raw `fetch(`
  if a project wrapper exists.
- `<TEST_COMMAND>`: `vitest run`, `jest --ci`, or `npm test`.

**Go**
- `allowed_paths`: `internal/<package>/`, `pkg/<package>/`, adjacent
  `*_test.go` files.
- `forbidden_paths`: `vendor/`, `.github/`.
- `forbidden_symbols`: `fmt.Println` (prefer a logger),
  `interface{}`, `time.Sleep` outside tests.
- `<TEST_COMMAND>`: `go test ./... -race`.

Other languages follow the same shape — source root + test path in
`allowed_paths`; generated code + dependency caches in
`forbidden_paths`; language anti-patterns in `forbidden_symbols`.
`verify-portability.sh` guarantees the bundle itself carries no
language-specific strings, so your scope-lock is adopter-local.

### Adopter CI integration

```yaml
- name: Validate adopter manifest
  run: bash ops/llm-dev-v1/scripts/verify-adopter.sh ops/manifests/my-deliverable.yaml
```

`verify-circuit-breaker.sh <manifest-path>` is runtime-state-aware
(reads `review_rounds`); invoke it post-round rather than in manifest
CI.

If a dependency is missing, individual scripts generally exit 2 and
`verify-all.sh` treats that as skipped (not failed) and prints which
checks were skipped so CI can catch the gap. **Exception (v1.1.1):**
`verify-schema.sh` now exits 1 (hard fail) when `check-jsonschema` is
absent.

### AGENTS.md ownership

For repos where another tool owns AGENTS.md (for example, an
Ontos-generated AGENTS.md), keep that tool as the owner. The wrapper
places the llm-dev managed block inside an existing
`<!-- USER CUSTOM -->` / `<!-- /USER CUSTOM -->` section when
present; otherwise it appends the block at EOF between its own
start/end markers. Re-running `scripts/llm-dev agents install` also
moves an older llm-dev block from outside USER CUSTOM into that
preserved section. Whitespace around USER CUSTOM markers and CRLF
line endings are accepted. If AGENTS.md is a symlink, the wrapper
updates the symlink target and leaves the link in place; invalid
AGENTS.md paths are refused with a diagnostic.
