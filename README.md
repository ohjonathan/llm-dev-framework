# LLM Development Framework — v1.10.3

A portable, project-agnostic meta-prompt framework for LLM-driven
software development. Adopt it into any repo, point it at the model
CLIs you already have, and you get a working orchestration contract
for cross-model LLM workers across a four-phase development lifecycle
(Spec → Spec Review → Implementation → Code Review) with hash-bound
execution receipts, strict-P3 review-board cardinality, and honest
provider-limited fallback modes when your CLI fleet can't satisfy
strict-P3.

v1.10.3 — **Adopter Retro Hardening** — closes the PR #160
llm-dev-framework adopter findings with stricter Gemini/GPT dispatch
contracts, honest gated D.6 handling, explicit execution/authorship
identity, post-D.6 drift checks, scoped authoring scanners, and adopter
mode verification. It builds on v1.10.2 — **Redispatch Evidence Repair** —
which fixes Issue #61 by making
wrapper dispatch captures immutable per execution, preserving
same-`dispatch_id` history with explicit supersession metadata, and
adding safe repair tooling for pre-fix/shared-path adopter histories.
It builds on v1.10.1's **Open-Issue Remediation**, which tightened
provider-limited fallback evidence, moved AGY prompt delivery to stdin,
defaulted new Gemini-family intents toward AGY, retargeted the R-27 CLI
version-signature gate, and added adopter recovery/reporting commands.
AGY is not a new review family; AGY and Gemini CLI continue to count as
one `google`/`gemini` provider slot for strict-P3 cardinality. Existing
adopters who declare `intent.expected_cli: gemini` (or omit the field)
keep the legacy Gemini-direct path bit-for-bit; new Gemini-family
v1.10.1+ work should declare `intent.expected_cli: agy` unless it also
records a non-empty `legacy_execution_cli_override_reason`. See
[`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md)
for the upgrade path.

> **Release status (v1.10.3).** `provider_limited_fallback_complete; strict P3 not certified.`
> The framework slice itself ships under provider-limited fallback because
> a single-Claude-session review board has only two distinct non-author
> review families (codex, gemini) and cannot satisfy strict-P3
> cardinality on its own. AGY runtime behavior is hash-bound and covered
> by fixtures F18–F25; strict-P3 certification for adopter deliverables
> is unchanged and remains achievable when the adopter's CLI fleet
> provides ≥3 distinct non-author families.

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

### Upgrade an existing adopter to v1.10.3

```bash
scripts/llm-dev update --to latest        # resolves to v1.10.3 once published
scripts/llm-dev doctor
```

Existing intent files do not need to change to keep working. See
[`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md)
to opt into AGY, declare an `execution_cli_fallback` policy, or use
the rollback knobs.

## What You Get

| Surface | What it is |
|---|---|
| `framework.md` | Doctrine: numbered principles, phase state machine, review-board design |
| `playbook.md` | Operator walkthrough: how to wire the templates together |
| `tokens.md` | Canonical `<ANGLE_UPPER>` substitution-token glossary |
| `templates/00`-`24` | Per-phase / per-role meta-prompt templates (spec, spec-review, implementation, code-review, plus pre-A entry points, product lens, meta-orchestrator, etc.) |
| `manifest/deliverable-manifest.schema.yaml` | Typed YAML schema for a deliverable (additive optional fields through v1.10.3) |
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
| `scripts/llm-dev doctor` | Verify config + framework checkout + dependency CLIs. |
| `scripts/llm-dev new <id>` | Scaffold manifest + tracker for a new deliverable. |
| `scripts/llm-dev verify <manifest>` | Run the four manifest-scoped conformance checks. |
| `scripts/llm-dev verify-lifecycle <manifest>` | Verify lifecycle receipts against strict-P3 or fallback modes. |
| `scripts/llm-dev verify-staging ...` | Check staged / unstaged paths before commit and D.6 approval. |
| `scripts/llm-dev re-adjudication list\|verify <manifest>` | Inspect or verify provider-limited fallback re-adjudication queues. |
| `scripts/llm-dev rebind-artifact --result <path> --dispatch-id <id> --artifact <path> --reason <text>` | Validate and record post-hoc artifact relocation. |
| `scripts/llm-dev repair-redispatch --manifest <path> --old-run-id <id> --new-run-id <id> --reason <text> --issue-ref <ref> [--freeze-new-captures]` | Mark pre-fix redispatch histories superseded and freeze shared captures to immutable paths. |
| `scripts/llm-dev strict-p3-commands <manifest>` | Emit canonical final verification commands from manifest fields. |
| `scripts/llm-dev post-merge --pr <n> --branch <branch> [--verify-all]` | Reconcile merged PR branches and run post-merge validation. |
| `scripts/llm-dev review-chain report <manifest>` | Report non-gating review-family chain depth. |
| `scripts/llm-dev verify-live-docs` | Sweep live docs for stale release/version phrases. |
| `scripts/llm-dev verify-authoring-constraints ...` | Run v1.10.3 scoped proximity, AC-drift, and token-scope scanners. |
| `scripts/llm-dev verify-post-d6-scope ...` | Reject post-D.6 normative edits without re-review/scope-down disposition. |
| `scripts/llm-dev verify-handoff-base ...` | Fetch remote main and reject stale handoff-base assumptions. |
| `scripts/llm-dev generate-overlays --target codex\|claude\|gemini\|agy\|all --out <dir>` | Emit non-evidence runtime overlay packages. |
| `scripts/llm-dev update --to latest\|vX.Y.Z\|<ref>` | Re-pin the framework checkout. |
| `scripts/llm-dev agents install` | Refresh the AGENTS.md managed block. |

## v1.10.3: Adopter Retro Hardening

v1.10.3 is a safety patch on top of v1.10.2:

- Gemini dispatch completion now requires the same H1 + verdict shape
  that `verify-family-dispatch.sh` already enforced.
- Verdict diagnostics name `Verified` and labeled verdict-line drift.
- Same-family transient 429 recovery stays strict evidence with a
  throttle caveat; true fallback remains explicitly labeled.
- Lifecycle receipts and orchestrator artifacts may record
  `actual_executed_family`; lifecycle verification uses explicit
  `authorship.*` when present.
- D.6 can honestly end as `gated` / `withheld` via
  `verify-d6-gate.sh --allow-gated` without weakening strict-P3.
- `verify-authoring-constraints.py`, `verify-post-d6-scope.sh`, and
  `verify-handoff-base.sh` cover the PR #160 scanner/base-drift gaps.
- `verify-all.sh --adopter-mode --manifest <path>` skips framework
  bundle self-fixtures for adopter checkouts.

## v1.10.2: Redispatch Evidence Repair

v1.10.2 is a safety patch on top of v1.10.1:

- Dispatch wrapper captures are immutable per execution: prompt,
  raw stdout, and stderr paths use a capture-specific `capture_id`
  instead of the bare `dispatch_id`.
- Dispatch results preserve multiple rows for one `dispatch_id` when
  each row has a distinct `capture_id`; older captures are explicit
  superseded evidence rather than overwritten history.
- Lifecycle receipts and dispatch results record stderr paths and
  hashes, and verifiers reject missing/tampered stderr evidence.
- Capture-level supersession validates target lookup, target back-links,
  required metadata, and cycles.
- `scripts/llm-dev repair-redispatch` can mark pre-fix histories
  superseded and, with `--issue-ref <ref> --freeze-new-captures`, freeze
  recoverable new prompt/raw/stderr bytes to immutable paths.
- Old overwritten bytes are not reconstructed. They remain superseded
  historical evidence.

## v1.10.1: Open-Issue Remediation

v1.10.1 is a safety and operations patch on top of v1.10.0:

- Zero-attempt provider-limited fallback now fails with
  `zero-attempt-provider-limited-fallback` /
  `orchestrator-self-grant`.
- AGY prompt bodies are delivered on stdin and AGY receipts record
  `stdin_path` / `stdin_sha256`.
- New Gemini-family v1.10.1 dispatch intents default to
  `expected_cli: agy`; intentional Gemini-direct work must include
  `legacy_execution_cli_override_reason`.
- The R-27 per-family CLI `--version` signature gate is retargeted
  to v1.10.1 and included in `verify-all`.
- Operators get wrapper drift checks, artifact rebinding,
  post-merge reconciliation, review-chain reporting, and live-doc
  stale phrase sweeps.
## v1.10.0: AGY And Gemini CLI

v1.10.0 closes the multi-slice **Antigravity CLI Migration**
workstream from
[PR #39](https://github.com/ohjonathan/llm-dev-framework/pull/39).
Google now positions Antigravity CLI (`agy`) as the preferred
Google-family terminal substrate; v1.10.0 adds AGY as an opt-in
execution CLI under the existing `family: gemini`, with a narrow
intent-authorized fallback to Gemini CLI for AGY-unhealthy hosts.

### What AGY is — and isn't

- AGY is an **execution CLI substrate** for Gemini-family dispatch.
  It is not a new review family. There is no `family: agy` and no
  `cli_capability_matrix.agy`.
- AGY and Gemini CLI continue to count as **one** `google`/`gemini`
  provider slot for strict-P3 cardinality. The same review board
  cannot use AGY for one role and Gemini CLI for another and claim
  two distinct families.
- AGY plugin install, plugin import, skill activation, and hook
  output are **not** lifecycle evidence (runtime overlay
  `evidence_role: none` invariant carried forward from v1.9.x).

### Intent-driven dispatch (the new norm)

The wrapper consults `intent.expected_cli` first:

| `intent.expected_cli` | Default behavior |
|---|---|
| `gemini` (or omitted) | Dispatches through Gemini CLI under the legacy path. **Existing adopters need no change.** |
| `agy` | Dispatches through AGY. The `--expected-cli agy` command-line flag becomes optional when the intent declares the substrate. |

This is **not** a silent switch: a `--family gemini` dispatch
against an intent that declares `expected_cli: gemini` continues to
hit Gemini CLI bit-for-bit identically to v1.9.x.

### AGY → Gemini fallback (optional, policy-authorized)

Intents that opt into AGY may declare an optional
`execution_cli_fallback` block under each `dispatches[*]` entry:

```yaml
execution_cli_fallback:
  allowed: true
  allowed_clis:
    - gemini
  allowed_reason_codes:
    - agy-disabled
    - agy-missing
    - agy-unhealthy
    - agy-flag-drift
    - agy-auth-unobservable
```

When AGY health checks fail with a classified reason code that the
intent's policy permits, the wrapper falls back to Gemini CLI and
records five additional result fields (`preferred_execution_cli`,
`fallback_from_execution_cli`, `fallback_policy_applied`,
`fallback_reason_code`, `fallback_reason_detail`) so the verifier
can mechanically distinguish a policy-authorized fallback from an
undeclared mismatch. Intents without a policy preserve the
pre-Slice-5 exact-check semantics — AGY-unhealthy halts with
`expected-cli-unavailable`.

The contract is narrow on purpose: `allowed_clis` is hard-restricted
to `[gemini]`, the reason-code enum is closed, and active
`model_restrictions` continue to fail closed under fallback (the
snapshot is keyed on intent's `expected_cli`, so a forged receipt
that drops the snapshot or claims a denied model is rejected). The
full contract is in
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md).

### Rollback knobs

| Knob | Effect |
|---|---|
| `--expected-cli gemini` | One-shot operator override: dispatches the current `--family gemini` invocation through Gemini CLI even if the intent declares AGY. The result records override provenance and emits no fallback fields. |
| `LLM_DEV_AGY_DISABLE=1` | Environment kill switch. When the intent declares an `execution_cli_fallback` policy that permits `agy-disabled`, the wrapper routes to Gemini CLI and records the reason code; otherwise halts `expected-cli-unavailable` (legacy F17 behavior preserved). |

## Upgrade Notes For Existing Adopters

If you already run a v1.9.x adopter install and you have not opted
into AGY:

- Run `scripts/llm-dev update --to latest` (resolves to `v1.10.3`
  once this release publishes), then `scripts/llm-dev doctor`.
- Existing intent files declaring `intent.expected_cli: gemini` (or
  omitting the field) continue to dispatch through Gemini CLI under
  the legacy path. No intent rewrite is required.
- All v1.7.x / v1.8.x / v1.9.x manifests, dispatch results, lifecycle
  receipts, and committed fixtures continue to validate unchanged;
  every v1.10.x schema addition is additive and optional. Historical
  all-fallback provider-limited receipt inventories that never
  recorded an actual external CLI, external API, or AGY attempt now
  fail lifecycle verification until re-run or honestly re-adjudicated.

If you want to opt into AGY for a new deliverable, declare
`intent.expected_cli: agy`, optionally add an
`execution_cli_fallback` policy block, and run your normal dispatch
flow. The upgrade guide walks the full sequence with examples:

- [`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md)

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
  Since v1.10.1, zero-attempt fallback claims fail closed.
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
- **v1.10.3 release status.** `provider_limited_fallback_complete;
  strict P3 not certified` for the framework slice. Strict-P3
  certification for adopter deliverables is unchanged.

## Docs Map

| When you need… | Read |
|---|---|
| The full release history and per-version detail | [`CHANGELOG.md`](CHANGELOG.md) |
| Release-line planning and deferred items | [`ROADMAP.md`](ROADMAP.md) |
| Numbered doctrine, phase state machine, review-board design | [`framework.md`](framework.md) |
| Operator walkthrough and per-phase recipes | [`playbook.md`](playbook.md) |
| Substitution-token glossary | [`tokens.md`](tokens.md) |
| The AGY fallback contract (v1.10.0) | [`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md) |
| AGY upgrade path for existing adopters | [`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md) |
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
  python3 -m pip install --user --break-system-packages pyyaml   # or use a venv
  ```

- **AGY (optional, v1.10.0+).** Only required if an adopter
  deliverable opts into the AGY substrate (`intent.expected_cli:
  agy`). Minimum probed version is `1.0.2`. Install per Google's
  Antigravity CLI documentation.

## Versioning

This bundle versions as a unit: `llm-dev-vMAJOR.MINOR.PATCH`. See
[`CHANGELOG.md`](CHANGELOG.md) for the full release log; recent
release tags are visible via `git tag --list 'v1.*'`. Breaking
changes to template contracts bump the major (→ `llm-dev-v2/`).
v1.10.0 is the closing slice of the named Antigravity CLI Migration
cap amendment from PR #39; the next minor (v1.11.0+) will carry the
F-AUTH closure work deferred to when AGY 1.1.x ships a real `auth`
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
