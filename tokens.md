---
id: tokens
version: 1.0.0
role: glossary
---

# Substitution Token Glossary

Every template in `templates/` uses `<ANGLE_UPPER>` placeholders that an
operator (or the manifest generator) substitutes before dispatch. This
glossary is the canonical list. If a template references a token not listed
here, the template is invalid and must be amended.

Operators fill in a project-local copy of this file and commit it alongside
the framework bundle.

## Grammar (normative)

The token system is mechanically resolvable. A substitution pass must leave
zero `<ANGLE_UPPER>` strings in the dispatched prompt, except for
template-local schema placeholders explicitly reserved (currently only
`<FINAL_REPORT_SCHEMA>`).

### Syntactic forms

| Form            | Meaning                                                   | Resolution                                 |
|-----------------|-----------------------------------------------------------|--------------------------------------------|
| `<TOKEN>`       | **Required** scalar. Substitution with empty or undefined value is an error. | Substituted with the scalar from the fill. |
| `<TOKEN?>`      | **Optional** scalar. Renders empty string if undefined; templates must tolerate empty. | Substituted with the scalar or empty.      |
| `<TOKEN[]>`     | **List** token. Rendered as a newline-joined block inside a fenced code block or bullet list — never inline in a markdown table cell. | Substituted with the list elements; orchestrator wraps in `` ``` `` or prefixes with `- ` per template. |
| `<TOKEN:LIST>`  | Deprecated. Legacy spelling of `<TOKEN[]>`. Tokens currently spelled this way (see categories below) are valid but new templates use `[]`. | Equivalent to `<TOKEN[]>`. |
| `{{#if TOKEN}}…{{/if}}` | Conditional block. The body renders only if `TOKEN` is defined and non-empty. Used when an optional token appears inline in prose. | Orchestrator/generator removes the block or emits the body. |
| `{{#unless TOKEN}}…{{/unless}}` | Inverse conditional. Body renders only when `TOKEN` is undefined or empty. | Orchestrator/generator emits the body or removes it. |

### Bare references to declared list tokens (v1.11.1 clarification)

A template MAY reference a token declared as `<TOKEN[]>` /
`<TOKEN:LIST>` using the bare form `<TOKEN>` when the surrounding
context already establishes list rendering (e.g., the token stands
alone inside a fenced block or after a bullet marker). The glossary
entry's declared form remains authoritative for the token's TYPE;
`verify-tokens.sh` normalizes `[]` / `:LIST` / `?` suffixes on both
sides before comparing, so bare references resolve to their declared
glossary entries mechanically. Dozens of such bare references exist
across shipped templates (58 references across 21 template files at
the v1.11.1 count); they are valid and are NOT to be churned to suffixed forms
retroactively. New templates SHOULD prefer the
suffixed form where it does not hurt readability.

### Multiline and list rendering

- Lists never render inline inside markdown tables. Templates that need a
  list token in a tabular context place the list in a fenced block
  immediately after the table, with a marker row.
- Multiline scalars (e.g., `<SMOKE_CHECKS[]>`) render with each element
  on its own line, indented to the context. The template dictates
  whether a bullet prefix is added.
- A list token that is empty renders as "(none)" inside a fenced block,
  not as blank.

### Forbidden patterns

- **Computed pseudo-tokens** (e.g., `<PHASE_ID+1>`). The orchestrator or
  generator must pre-compute and pass as a normal optional scalar
  (e.g., `<NEXT_PHASE_ID?>`). No arithmetic, no string concatenation, no
  slicing inside a token reference.
- **Nested tokens.** A token's value must not itself contain unresolved
  `<ANGLE_UPPER>` references. Nested references are a substitution
  failure.
- **Tokens inside code fences.** Fenced code blocks are substituted the
  same as prose; authors must not use `<ANGLE_UPPER>` to mean a literal
  placeholder in example code — escape with backticks or use a different
  placeholder notation (e.g., `{{placeholder}}`).

### Prose placeholder convention (v1.3+)

When a template needs to show an ILLUSTRATIVE placeholder in prose
(not a real token the orchestrator must substitute), two forms are safe:

1. **Backticked angle-form** — `` `<EX-1>` ``, `` `<EX-2>` ``, `` `<ANY-DASH-UPPER>` ``.
   The `verify-tokens.sh` pseudo-token scanner exempts inline backticked
   spans (v1.3+) and fenced code blocks, so `<UPPER-digit>` style works
   inside backticks without tripping the invariant-13 detector.
2. **Lowercase-angle** — `<free-form>`, `<phase>`, `<your-fill-here>`.
   The pseudo-token scanner only flags UPPER-prefixed tokens; lowercase
   placeholders are never flagged regardless of quoting.

Avoid bare unbackticked `<UPPER-digit>` in prose — the scanner cannot
distinguish a prose illustration from a real computed token and will
flag it. This pattern recurred 3× inside v1.2 build (retro #4 + #11)
before the backtick exemption shipped.

### Frontmatter coverage invariant

Every `<ANGLE_UPPER>` referenced in a template's body must appear in the
template's frontmatter `required_tokens` or `optional_tokens` list (or be
the allowed `<FINAL_REPORT_SCHEMA>` placeholder). Every entry in
`required_tokens`/`optional_tokens` must be referenced at least once in
the body. `scripts/verify-frontmatter.sh` enforces this mechanically.

## Notation (legacy shorthand used in category tables below)

- `<TOKEN>` — simple scalar substitution
- `<TOKEN:LIST>` — list (equivalent to `<TOKEN[]>` in the grammar above)
- `<TOKEN?>` — optional; templates must handle absence gracefully

---

## Category 1 — Workspace & VCS

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<WORKSPACE>` | Absolute path to the repo root on the orchestrator host | `/home/me/myrepo` |
| `<REPO_URL>` | Canonical git remote URL | `git@github.com:me/myrepo.git` |
| `<DEFAULT_BRANCH>` | Branch merges target | `main` |
| `<BRANCH_CONVENTION>` | Pattern for worker branches | `feat/<DELIVERABLE_ID>-<role>` |
| `<WORKTREE_ROOT>` | Directory where per-deliverable worktrees live | `/tmp/myrepo-worktrees` |
| `<MERGE_WORKSPACE?>` | (v1.2+) Fresh non-local clone used at final merge per `playbook.md § Merge safety`. Distinct from `<WORKSPACE>` (orchestrator-host repo) and per-phase worktrees under `<WORKTREE_ROOT>`. Required only on D.6 → merge; leave empty until then. | `/tmp/myrepo-mergeclone-<deliverable-id>` |
| `<MANIFEST_DIR>` | (v1.2+) Directory where adopter deliverable manifests live. Convention: `frameworks/manifests/` for monorepos that host the bundle alongside manifests; `manifests/` for standalone adopter repos. Required fill; referenced by `examples/day-one.sh` bootstrap. | `frameworks/manifests/` or `manifests/` |
| `<PR_TOOL>` | CLI or API name for PR creation | `gh` |

**Workspace / worktree / merge-workspace clarifier (v1.2+).** Three
related directory tokens that the orchestrator must not confuse —
D3 retro §1 recorded one such confusion during merge. Distinct
purposes; distinct lifetimes:

| Token | Purpose | Lifetime | Location |
|-------|---------|----------|----------|
| `<WORKSPACE>` | Orchestrator-host repo; source of truth for branch state, commits, manifest reads. | Persistent; one per project on the orchestrator host. | `/home/me/myrepo` (example) |
| `<WORKTREE_ROOT>` (+ per-phase subdirs) | Per-phase / per-role sandboxes where workers execute. Share the parent clone's `.git`. Cheap to create / destroy; one per `(deliverable, role, family)` dispatch. | Ephemeral (lifetime of the dispatch + any follow-up debugging). | `/tmp/myrepo-worktrees/<DELIVERABLE_ID>/<ROLE>-<FAMILY>` |
| `<MERGE_WORKSPACE?>` | Final-merge-only fresh non-local clone (not a worktree — worktrees share `.git` with the parent, which defeats the integrity guarantee). Used once per merge; then deleted. | Single-use. Created at D.6 gate pass, deleted post-merge. | `/tmp/myrepo-mergeclone-<DELIVERABLE_ID>` |

Rule-of-thumb: phase dispatches use `<WORKTREE_ROOT>` children; the
final merge step uses `<MERGE_WORKSPACE?>`. Manifest reads, canonical
verdict paths, and tracker updates always happen on `<WORKSPACE>`.

## Category 2 — Identity & scope

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<DELIVERABLE_ID>` | Short unique id for the deliverable | `currency-converter` |
| `<DELIVERABLE_SLUG>` | Filesystem-safe slug | `currency-converter` |
| `<PHASE_ID>` | Phase letter (0,A,B,C,D,E) optionally with sub-step | `D.2` |
| `<NEXT_PHASE_ID?>` | Next phase identifier, pre-computed by the orchestrator | `D.3` |
| `<ROLE>` | Worker role label | `peer`, `alignment`, `adversarial`, `author`, `verifier`, `meta-consolidator`, `final-approval`, `retro` |
| `<FAMILY>` | Model family label | `claude`, `codex`, `gemini` |
| `<SCOPE_LOCK_PATHS:LIST>` | Paths the worker may touch | `src/currency/, tests/test_currency.py` |
| `<NO_TOUCH_PATHS:LIST>` | Paths the worker must not touch | `src/auth/, migrations/` |
| `<FORBIDDEN_SYMBOLS:LIST?>` | Strings that must not appear in the artifact | `pydantic, sqlite` |
| `<CARDINALITY_ASSERTIONS:LIST?>` | Runnable assertions (command + expected value) | `len(MATRIX) == 64` |

## Category 3 — Artifact locations

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<SPEC_DIR>` | Where specs live | `docs/specs/` |
| `<REVIEWS_DIR>` | Where review verdicts live | `docs/reviews/` |
| `<RETRO_DIR>` | Where retrospectives live | `docs/retros/` |
| `<INCIDENTS_DIR>` | Where postmortems live | `docs/incidents/` |
| `<LOGS_DIR>` | Where session logs live | `docs/logs/` |
| `<ARTIFACT_OUTPUT_PATHS:LIST>` | Exact output paths allowed for the current worker | `docs/reviews/currency-converter-D-claude-peer.md` |

## Category 4 — Tooling

**CLI canonical invocations (v1.3+).** Run `bash scripts/cli-probe.sh --output tokens.local.md` at 0-setup to append a verified Category-4 stanza to your local fills file. The script probes each installed CLI's `--help` for the canonical flag set and writes an up-to-date version + invocation table — preventing the CLI-flag drift that caused the D3/D4/D5+D6/D7 `FL-CLI-*` class (4 drift events across 3 consecutive deliverables under v1.2.0). Handoff templates no longer inline the flag text; dispatch reads from the probed fills.

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<DOC_INDEX_TOOL?>` | Project-specific documentation indexer | `ontos`, `docindex`, or empty |
| `<DOC_INDEX_ACTIVATION?>` | Command to run at worker start to load context | `ontos map` |
| `<DOC_INDEX_ARCHIVE?>` | Command to run at worker end to archive session. For Phase E retrospectives, runs as the final step **after** the retro is committed — see `templates/08-retrospective.md`. | `ontos log -e "<DELIVERABLE_SLUG>"` |
| `<CLI_CLAUDE?>` | CLI invocation for Claude worker. Re-derive with `scripts/cli-probe.sh`. Review-phase dispatches (Peer / Alignment / Adversarial / Product / Meta-consolidator / Verifier) SHOULD append `--disallowed-tools "Bash(git commit*)"` to mechanically enforce the v1.3 "workers write, orchestrator commits" rule (Template 01 Commit-split-by-role). | Authoring: `claude --permission-mode bypassPermissions --add-dir .`  ·  Review: `claude --permission-mode bypassPermissions --add-dir . --disallowed-tools "Bash(git commit*)"` |
| `<CLI_CODEX?>` | CLI invocation for Codex worker. Re-derive with `scripts/cli-probe.sh`. v1.6+: Codex CLI 0.130.0 retired `--full-auto`; the non-deprecated equivalent for non-interactive review dispatch is `codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check`. | `codex exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check` |
| `<CLI_CODEX_MODEL?>` | Model identifier the Codex CLI should target. Under framework.md § P14 (v1.3+), non-Claude orchestrators do **not** select this token's value — `scripts/dispatch-family-review.sh --model auto` resolves mechanically at dispatch time via the CLI's own config default and records the observed model in `resolved_model`. Hardcoding a literal Codex model identifier from a non-Codex orchestrator session is a P14 violation (`verify-family-dispatch.sh` FAILs such intents). Preflight remains available for adopter-side sanity checks: `bash scripts/verify-tokens.sh --probe-codex-model <model>`. | `auto` (resolved by dispatch wrapper at dispatch time) |
| `<CLI_GEMINI?>` | CLI invocation for Gemini worker. Re-derive with `scripts/cli-probe.sh`. `-p` emits to stdout; wire `cli_capability_matrix.gemini.writes_files_non_interactively: false` so dispatcher captures stdout to a file (v1.3+). After Google's June 18, 2026 consumer/free cutoff, this token represents a legacy, enterprise, paid, or API-key entitled Gemini CLI path rather than the normal consumer/free Google-family path. | `gemini -p` |
| `<CLI_AGY?>` | (v1.10.0+) **Orchestrator-side control.** Canonical AGY (Antigravity) non-interactive base invocation when AGY is the chosen execution-CLI substrate for Gemini-family work. AGY is the normal path for new consumer/free Google-family work after June 18, 2026. It records `family: gemini`, `execution_cli: agy`, `provider_equivalence_class: google` — it is NOT a separate review family and cannot count toward strict-P3 provider diversity. Under the v1.10.0 Slice 5 fallback contract, ordinary `--family gemini` dispatch prefers AGY on healthy hosts and falls back to Gemini CLI only when the dispatch intent declares an `execution_cli_fallback` policy that permits the observed reason code; see `docs/specs/v1.10.0-agy-fallback-contract-spec.md`. No template-owned AGY invocation slot exists in v1.10.0 — operators set `expected_cli: agy` directly in the dispatch intent and the wrapper builds wrapper-owned argv. | `agy --sandbox --print` |
| `<CLI_AGY_DISABLE?>` | (v1.10.0+) **Orchestrator-side control.** Entitled legacy kill switch that forces Gemini CLI for Google-family dispatch even when AGY is healthy. Under the Slice 5 fallback contract, setting `LLM_DEV_AGY_DISABLE=1` routes default Gemini-family dispatch to Gemini CLI with `fallback_reason_code: agy-disabled` when the dispatch intent declares an `execution_cli_fallback` policy that permits the code; otherwise the wrapper halts `expected-cli-unavailable`. F14 re-executes the kill switch against the post-flip default-resolution code path. | `LLM_DEV_AGY_DISABLE=1` |
| `<CLI_AGY_TIMEOUT?>` | (v1.10.0+) **Orchestrator-side control.** Wrapper-owned AGY `--print-timeout` value. Operators do not pass arbitrary AGY argv through the dispatch interface; the wrapper supplies `--sandbox`, `--print`, and `--print-timeout <value>` only. AGY 1.0.x emits timeout-shaped stdout while exiting 0; the wrapper's error model hard-fails that shape regardless of exit code (Slice 2 F5). | `10m` |
| `<TEST_COMMAND>` | Full test suite command. Under v1.4+ adopters may parameterize via `<VENV_BIN?>` (see below) to avoid hardcoded interpreter paths. | `pytest -xvs` or `${VENV_BIN}/python -m pytest` |
| `<SMOKE_CHECKS:LIST>` | Per-phase fast checks (name + command) | `import: python -c "import currency"` |
| `<STATIC_CHECKS:LIST?>` | Linters, typecheckers | `ruff check`, `mypy .` |
| `<VENV_BIN?>` | (v1.4+) Path to the adopter's virtualenv `bin/` directory. Orchestrator-only token; consumed when constructing `<TEST_COMMAND>` or dispatching subagent processes so the invocation stays isolated from the system Python. Absent = adopter runs tools off PATH directly (legacy v1.0–v1.3 behavior). Originally motivated by D8 + D9 convergence (retro §6 S13). | `.venv/bin` or `/home/me/myrepo/.venv/bin` |
| `<SUBAGENT_MODEL_PRODUCT?>` | (v1.4+) Model product identifier the orchestrator passes to a same-family subagent (e.g. Claude Code's `Agent(subagent_type=…)`) when dispatching a same-family peer lens. Orchestrator-only token; framework bundle does not dispatch subagents directly (adopter's orchestrator runbook consumes it). Absent = subagent dispatch uses the runbook default. Motivated by D8 + D9 convergence — see retro §6 S13. | `claude-opus-4-7` |
| `<SUBAGENT_SESSION_ISOLATION?>` | (v1.4+) Session-isolation mode for subagent dispatch. Orchestrator-only token; encodes whether the subagent runs in a fresh session (`fresh`), inherits the dispatcher's context (`inherit`), or uses a worktree-scoped session (`worktree`). Absent = orchestrator default (`fresh` under `feedback_fresh_opus_peer_for_foundation` discipline on foundation-tier deliverables). Motivated by D8 + D9 convergence — see retro §6 S13. | `fresh`, `inherit`, or `worktree` |

**Canonical-flag drift (v1.3).** Known-broken fallbacks — listed so operators can recognize the symptom:

| Family | Broken flag | Symptom | Canonical replacement |
|--------|-------------|---------|-----------------------|
| claude | `--dangerously-skip-permissions` | Stalls silently at 0.1% CPU, 0 bytes output (D7 FL-claude-flags). | `--permission-mode bypassPermissions --add-dir .` |
| codex  | `--no-interactive`              | Flag does not exist; dispatch errors immediately (D4 FL#1). | `exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check` (v1.6+; supersedes `--full-auto`, deprecated in Codex CLI 0.130.0) |
| codex  | `--full-auto`                   | Deprecated in Codex CLI 0.130.0; emits a deprecation warning and may be removed in a future release. | `exec --dangerously-bypass-approvals-and-sandbox --sandbox workspace-write --skip-git-repo-check` (v1.6+) |
| gemini | `--headless`                    | Flag does not exist; dispatch errors immediately (D4 FL#1). | `-p` |
| claude | model `claude-opus-4-6`         | Stale identifier; provider returns "model not found" (D7 FL-opus-4-7). | `claude-opus-4-7` (probe to confirm latest) |

## Category 5 — Tracker & gates

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<TRACKER_PATH>` | Location of the phase-state tracker | `docs/trackers/currency-converter.md` |
| `<TRACKER_ROW_SCHEMA:LIST>` | Column names of the tracker | `phase, owner, status, artifact, evidence` |
| `<GATE_PREREQUISITES:LIST>` | Yes/no items for the final-approval gate | `full test suite passes; no spec deviations; scope lock intact` |
| `<GATE_ENV:LIST?>` | Declared gate environment variables (name + required + default + example) printed by gate surfaces before any gate command executes (v1.11.0+) | `STUDIO_RENDER_PORT (optional, default 8130); PYTHONPATH (required)` |

## Category 6 — Review board composition

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<REVIEW_BOARD_FAMILIES:LIST>` | Families participating in review | `claude, codex, gemini` |
| `<MODEL_ASSIGNMENTS:LIST>` | Family → role map for the current phase | `claude=peer, codex=alignment, gemini=adversarial` |
| `<META_CONSOLIDATOR_FAMILY>` | Family that consolidates the phase | `codex` |
| `<AUTHOR_FAMILY>` | Family that authored the artifact being reviewed (excluded from review of its own artifact) | `claude` |
| `<EVIDENCE_CAP?>` | (v1.2+) Maximum evidence class this reviewer family may claim for blocker-grade findings. Read from `cli_capability_matrix[family].evidence_cap`. Template 05 embeds this so the reviewer self-enforces; Template 06 auto-downgrades claims that exceed the cap. Absent + family has `shell: false` OR `git: false` OR `test_runner: false` → framework default `static-inspection` (v1.3+). Absent + family has all three capabilities true → `direct-run` (no cap). | `direct-run`, `orchestrator-preflight`, `static-inspection` |
| `<USER_FACING?>` | Whether the deliverable touches a user-facing surface (drives the Product lens requirement on B.1/B.2/D.2 per the v1.1 P3 extension). Default `false` matches v1.0.0 behavior. | `true`, `false` |
| `<PRODUCT_VERDICT_PATH?>` | Path to the Product-lens verdict, read by `06-meta-consolidator.md` when `<USER_FACING>` is true. Single path (one Product reviewer per phase). | `docs/reviews/billing-B.1-codex-product.md` |

## Category 7 — Commit & reporting

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<COMMIT_PREFIX>` | Prefix for commit messages | `feat(currency):` |
| `<PR_TITLE_PATTERN>` | Pattern for PR titles | `<DELIVERABLE_ID>: <PHASE_ID> — <short>` |
| `<HALT_REPORT_PATH>` | Where a halting worker writes its halt report | `docs/logs/<DATE>-<DELIVERABLE_ID>-<PHASE_ID>-halt.md` |
| `<FINAL_REPORT_SCHEMA>` | Schema the worker must match in its final report (defined per template) | (template-local) |
| `<DATE>` | Current date, ISO 8601 | `2026-04-15` |

## Category 8 — Review-board specific

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<AUTHOR_RISK_LEVEL?>` | Author-declared risk rating on the artifact being adversarially reviewed | `low`, `medium`, `high` |

## Category 9 — Incident postmortem

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<INCIDENT_DATE?>` | ISO date of the incident | `2026-04-12` |
| `<INCIDENT_SLUG?>` | Short slug for the incident | `api-timeout-cascade` |

## Category 12 — Dispatch preamble runtime facts

Used by `templates/02-phase-dispatch-handoff.md`. All optional; render
empty when the orchestrator has nothing to inject.

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<CLI_DRIFT_NOTES?>` | Live differences between documented CLI and observed CLI | `tool health → tool doctor` |
| `<PREFLIGHT_EVIDENCE?>` | Tracker rows the orchestrator already filled before dispatch | `G4=pass direct-run 2026-04-15T…` |
| `<RUN_ORDER_NOTES?>` | Phase-specific order or sequence hints | `Peer first, then Alignment, then Adversarial` |
| `<ARTIFACT_UNDER_REVIEW?>` | Path to the artifact the worker is reviewing or implementing against | `docs/specs/currency-converter-spec.md` |
| `<HALT_CATALOG_BLOCK>` | Inlined role-specific halt-catalog entry from `01-worker-session-contract.md` | (multiline block) |
| `<IMPLEMENTATION_SEQUENCING_NOTE?>` | (v1.11.0+) Code-first sequencing note inlined into B.1 / B.2 / D.2 Runtime facts; required when the manifest declares `implementation_sequencing.mode: code-first-user-gated`, empty otherwise. Names `implementation_ref` and carries the "review the real diff, not only spec/override inputs" sentence — see `02-phase-dispatch-handoff.md` § Code-first sequencing context. | `artifact under review is the resolved implementation at feat/pr3b2 @ 4f0c2e1; review the real diff, not only spec/override inputs` |
| `<MODE_LABEL?>` | (v1.4.1+) Canonical lifecycle mode label declared by the orchestrator. One of `framework lifecycle`, `outside-framework direct implementation`, `product-recovery review`. Optional in `templates/02-phase-dispatch-handoff.md`'s `optional_tokens` because the field defaults to `framework lifecycle` for v1.4.1+ adopters when undeclared (legacy adopters see the default rather than a hard break). The value flows from the orchestrator's tracker first row + `manifest.lifecycle_mode` (when declared) and is consumed by `scripts/verify-lifecycle-claim.sh` as the source-of-truth for mode-router branching (framework.md § Canonical lifecycle mode labels + § P18). | `framework lifecycle` |

## Category 13 — #94 handoff register / Phase-C refinement placeholders (V2-I94)

Template-local example placeholders for `templates/02-phase-dispatch-handoff.md`'s
**Sibling-object hardening register** and **Phase-C refinement section** (#94). All
optional: each is a table-cell placeholder an author fills per handoff, or leaves as
the section's `none — sole writer` / `none — implemented as specified` default row.

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<GOVERNED_OBJECT?>` | The file / field / schema this slice writes (register row) | `scripts/_lib/route_redaction.py` |
| `<THIS_SLICE_VERB?>` | This slice's operation on the governed object | `extend redaction scan` |
| `<SIBLING_VERBS_OR_NONE?>` | Sibling verb(s) writing the same object, or `none — sole writer` | `none — sole writer` |
| `<HARDENING_OBLIGATION?>` | Hardening obligation carried across the handoff | `keep C1 g1-g3 intact` |
| `<REFINEMENT_ID?>` | Id of a mid-build Phase-C refinement, or `none — implemented as specified` | `RF-1` |
| `<PRE_PIVOT?>` | Pre-pivot design (spec/plan) | `single scanner entry point` |
| `<POST_PIVOT?>` | Post-pivot design as shipped | `shared KV-literal helper` |
| `<RATIONALE?>` | Why the pivot | `close the run-state Gate-3 residual` |
| `<DOWNSTREAM_IMPACT?>` | Downstream impact of the refinement | `reviewer inherits the shared-helper shape` |

## Category 11 — End-to-end authoring (templates 12–15)

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<SPEC_REFERENCE_PATH>` | Path to the approved spec the implementation author reads | `docs/specs/currency-converter-spec.md` |
| `<CANONICAL_VERDICT_PATH>` | Path to the canonical D.3 (or B.3) verdict | `docs/reviews/currency-converter-D.3-verdict.md` |
| `<FIX_SUMMARY_PATH>` | Path to the D.4 fix summary | `docs/reviews/currency-converter-D.4-fix-summary.md` |
| `<REFERENCE_DOCS?>` | Approved architecture / roadmap / strategy docs the spec author must consult | `docs/architecture.md, docs/roadmap.md` |
| `<SPEC_RISK_LEVEL?>` | Author-declared risk rating on the spec | `low`, `medium`, `high` |

## Category 10 — Infra bootstrap

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<CONTROL_PLANE_HOST?>` | Hostname of the orchestrator host | `mac-mini-1.local` |
| `<CONTROL_PLANE_OS?>` | OS name and version | `macOS 15.x` |
| `<SESSION_TOOL?>` | Terminal multiplexer / supervisor | `tmux`, `screen`, `systemd-run` |
| `<REMOTE_ACCESS_TOOL?>` | Remote access mesh / tunnel | `Tailscale`, `Wireguard`, direct SSH |
| `<POWER_RESILIENCE_TOOL?>` | UPS or smart-plug integration | `apcupsd`, `Shelly`, `Tasmota` |
| `<PACKAGE_MANIFEST?>` | Package bootstrap manifest | `Brewfile`, `apt-packages.txt`, `requirements.txt` |
| `<FAMILY_CLI_MAP?>` | YAML fragment mapping family → CLI invocation + capabilities. Used by `templates/10-infra-bootstrap.md` to avoid hardcoding specific model families. | (multiline YAML; see template 10 for example shape) |

## Orchestrator-only tokens (v1.1.1)

The tokens listed below are intentionally consumed **outside template bodies**
— they are read by the manifest generator, the orchestrator runbook, or
CHANGELOG/PR tooling rather than by worker-session templates. They are
legitimate definitions, but `scripts/verify-tokens.sh` will not find
corresponding `<ANGLE_UPPER>` references inside `templates/`, `framework.md`,
`playbook.md`, or `generator-spec.md`.

`verify-tokens.sh` reads this section at runtime and suppresses the
"defined but not referenced" warning for any token listed here.

Orchestrator-only tokens:

- `<DELIVERABLE_SLUG>` — filesystem-safe slug consumed by artifact-path
  construction in the orchestrator.
- `<MANIFEST_DIR>` — (v1.2+) directory where adopter manifests live;
  referenced by `README.md § Adopter onboarding` and `examples/day-one.sh`
  bootstrap, not by template bodies.
- `<MERGE_WORKSPACE>` — (v1.2+) fresh non-local clone used at final-merge
  time per `playbook.md § Merge safety`. Orchestrator-only; templates do
  not substitute it inside worker prompts.
- `<META_CONSOLIDATOR_FAMILY>` — manifest-level role assignment read by the
  dispatch layer when selecting the B.3 / D.3 consolidator.
- `<MODEL_ASSIGNMENTS>` — manifest-level family → role map consumed by the
  orchestrator to construct each phase's launch prompt.
- `<PR_TITLE_PATTERN>` — PR-creation convention string; the orchestrator
  interpolates it when opening the merge request.
- `<REPO_URL>` — manifest-level VCS identity used by the orchestrator for
  clone / remote-tracking operations.
- `<STATIC_CHECKS>` — manifest-level linter/typechecker list; the
  orchestrator pipes it into its pre-merge smoke script.
- `<VENV_BIN>` — (v1.4+) adopter virtualenv `bin/` directory;
  consumed by the orchestrator when constructing `<TEST_COMMAND>`
  or dispatching subagent processes. Not a template body token.
- `<SUBAGENT_MODEL_PRODUCT>` — (v1.4+) same-family subagent model
  product identifier; consumed by the adopter's orchestrator runbook
  at subagent-dispatch time. Not a template body token.
- `<SUBAGENT_SESSION_ISOLATION>` — (v1.4+) subagent session-isolation
  mode; consumed by the adopter's orchestrator runbook at
  subagent-dispatch time. Not a template body token.
- `<CLI_AGY?>` — (v1.10.0+) orchestrator-side AGY (Antigravity)
  canonical invocation. Consumed by the dispatch wrapper when AGY is
  the selected execution-CLI substrate for Gemini-family work; the
  recommended post-cutoff path for new consumer/free Google-family
  dispatch. Templates do not substitute it. Not a template body token.
- `<CLI_AGY_DISABLE?>` — (v1.10.0+) orchestrator-side kill switch
  forcing Gemini CLI for Google-family dispatch when AGY is healthy;
  use only for legacy/enterprise/paid/API-key entitled contexts after
  June 18, 2026. Consumed by the dispatch wrapper and by Slice 4's
  post-flip default-resolution code. Not a template body token.
- `<CLI_AGY_TIMEOUT?>` — (v1.10.0+) orchestrator-side wrapper-owned
  AGY `--print-timeout` value. Consumed by the dispatch wrapper; not
  exposed through the operator dispatch interface. Not a template body
  token.

If you add a new orchestrator-only token, append it to this list so
`verify-tokens.sh` keeps the unused-warning quiet without manual suppression.

## Category 13 — Pre-A variants (v1.1)

Used by templates `16-proposal-review.md`, `17-triage.md`, and
`18-validation-run.md` for the optional pre-Phase-A entry points.

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<PROPOSAL_DOC_PATH>` | Path to the proposal document under Pre-A.proposal review | `docs/proposals/new-billing-tier.md` |
| `<TRIAGE_INPUT_PATH>` | Path to the findings input (bug reports / audit output / backlog dump) for Pre-A.triage | `docs/triage/2026-04-q2-audit-findings.md` |
| `<VALIDATION_RUN_INPUT_PATH>` | Path to the run-input spec (what to observe, which target, expected measurements) for Pre-A.validation | `docs/runs/2026-04-load-test-plan.md` |
| `<VALIDATION_RUN_BUDGET?>` | Budget envelope for the validation run (wall-clock, API spend, sample size) | `60m wall-clock; $5 API spend; 1000 requests` |

## Category 14 — Meta-orchestrator kickoff (v1.4.2; template `24-meta-orchestrator-kickoff.md`)

Used by `24-meta-orchestrator-kickoff.md` to instantiate a Meta
Orchestrator session for cross-deliverable continuity work
(closeout cycles, release-line decisions, halt-resume, stale-
assumption audits, architectural-fork escalation). See
`docs/meta-orchestrator-role-spec-v1.0.md` § 3.

| Token | Meaning | Example fill |
|-------|---------|--------------|
| `<META_CYCLE_ID>` | Slug identifying the meta-cycle. Distinct from `<DELIVERABLE_ID>`: a meta-cycle id names the cross-deliverable scope, not a single deliverable. | `llm-dev-v1-4x-closeout`, `phase-3-resumption-2026-04-27` |
| `<INVOCATION_TRIGGER>` | Which trigger fired (T1 closeout / T2 release-line / T3 resumption / T4 stale-assumption / T5 architectural-fork). Compositions allowed (e.g. `T1+T2`). | `T1+T2` |
| `<SPANNING_DELIVERABLES[]>` | List of deliverable IDs this meta-cycle touches. Each entry references its own tracker. | `framework-integrity-remediation`, `gemini-wrapper-maintenance` |
| `<EXPECTED_OUTPUTS[]>` | List of standard outputs (O1..O6) the session intends to produce. | `O1`, `O3`, `O6` |
| `<SCOPE_LOCK_PATHS[]>` | Allowlist of paths the meta-cycle MAY write. Forbidden paths are recorded inline in the kickoff document; cardinality is enforced by the per-spec scope-lock entry. | `docs/proposals/...`, `frameworks/llm-dev-v1/CHANGELOG.md` |
| `<PRIOR_HALT_STATE_REF?>` | Reference to the parked halt-state being resumed (T3 trigger only). Format: `<branch> @ <commit>`. | `codex/johnny-os-phase-3-resumption @ 3f8f9a4` |
| `<RELEASE_LINE_DECISION?>` | Pre-declared release-line decision when the meta-cycle is opening for T2. Authoritative until the meta-cycle revises it. | `v1.4.2 patch; v1.5.0 reserved for spinoff` |
| `<PROPOSED_RESUMPTION_PROMPT?>` | Path to a Template-11 continuation prompt that the meta-cycle may route work back to a per-deliverable Orchestrator with (T3 trigger). The kickoff *references* the continuation prompt; it does not author one. | `docs/handoffs/2026-04-28_phase-3-resumption-continuation.md` |

---

## How to fill this in

1. Copy this file to `tokens.local.md` (git-ignored if you want).
2. Replace the "Example fill" values with your project's actual values.
3. When dispatching a worker, substitute every `<TOKEN>` reference in the chosen
   template with the value from your fill. The manifest generator (v2) will do
   this mechanically; v1 does it by hand.
4. A substitution pass must leave zero `<ANGLE_UPPER>` strings remaining in the
   dispatched prompt, excepting `<FINAL_REPORT_SCHEMA>` and other template-local
   placeholders explicitly marked in the template.
