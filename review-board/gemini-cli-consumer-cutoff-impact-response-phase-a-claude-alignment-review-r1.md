---
id: gemini-cli-consumer-cutoff-impact-response-phase-a-claude-alignment-review-r1
deliverable_id: gemini-cli-consumer-cutoff-impact-response-phase-a
phase: D.2
role: alignment
family: claude
round: 1
evidence_labels_used: [direct-run, static-inspection]
reference_documents_consulted:
  - scripts/cli-probe.sh
  - scripts/llm-dev
  - scripts/verify-all.sh
  - examples/post-cutoff-legacy-gemini-warning-fixture.py
  - examples/post-cutoff-legacy-gemini-warning-fixtures/clean-intent.yaml
  - examples/post-cutoff-legacy-gemini-warning-fixtures/clean-manifest.yaml
  - examples/post-cutoff-legacy-gemini-warning-fixtures/fallback-allowed-intent.yaml
  - examples/post-cutoff-legacy-gemini-warning-fixtures/legacy-expected-cli-intent.yaml
  - examples/post-cutoff-legacy-gemini-warning-fixtures/invalid-intent.yaml
  - examples/_fixture_lib.py
  - README.md
  - CHANGELOG.md
  - docs/adopter-v1-10-0-upgrade-guide.md
  - docs/specs/v1.10.0-agy-fallback-contract-spec.md
  - docs/specs/reviewer-failure-modes-quickref.md
  - tokens.md
  - templates/02-phase-dispatch-handoff.md
status: completed
---

# Alignment Review — gemini-cli-consumer-cutoff-impact-response-phase-a / D.2 / claude

Targeted alignment review of the working-tree Phase A docs-and-diagnostics slice
for the Gemini CLI consumer/free cutoff response. Scope is limited to the listed
files. Verdict is based on direct execution of the orchestrator validation set
plus static inspection of every diffed file.

## 1. Scope and intent alignment

The slice does exactly what its name and CHANGELOG claim: it (a) documents the
distinction between schema/runtime compatibility and consumer/free operational
viability after the June 18, 2026 cutoff, and (b) adds a strictly advisory
diagnostic surface (`cli-probe.sh --intent`, `llm-dev doctor --intent`). It is
additive and confined to docs + diagnostics. No dispatch resolution logic, no
verifier semantics, and no schema/cardinality contracts are touched. This is
faithful to the "Phase A" framing.

## 2. Requirement-by-requirement verification

**Warnings advisory / non-failing except input errors — CONFIRMED.**
`post_cutoff_legacy_gemini_warning` (`scripts/cli-probe.sh:593-625`) only
`emit`s a `WARN` line; it never mutates `exit_code`. Direct run: a post-cutoff
`expected_cli: gemini` intent emits the warning and still exits `0`. Input
errors are the only failing paths and they fail loudly: invalid `LLM_DEV_PROBE_DATE`
(`2026-6-18`) → `rc=64`, non-existent calendar date (`2026-02-30`) → `rc=64`,
malformed intent YAML → `rc=64`. In `doctor`, the warning surfaces without
setting `failed`, while a probe `rc=64` (input error) sets `failed=1` and prints
the diagnostic to stderr (`scripts/llm-dev:470-489`). This matches the contract
precisely.

**No dispatch/family/cardinality changes — CONFIRMED.** `git diff` over the
slice introduces no `family: agy`, no Gemini CLI removal, and no strict-P3
cardinality edit. The substrate row, fallback contract, and
"AGY + Gemini = one google provider slot" invariants are preserved; doc edits
only add the post-cutoff operational caveat on top of the unchanged mechanics
(`templates/02-phase-dispatch-handoff.md`, `docs/specs/v1.10.0-agy-fallback-contract-spec.md`).
The AGY health-detail / Google-family resolution code is unchanged by this slice
(`git diff` of `cli-probe.sh` shows no auth/credential/token lines).

**`LLM_DEV_PROBE_DATE` strict, deterministic, timezone-neutral — CONFIRMED.**
Default is `date -u +%Y-%m-%d` (UTC) and the override is validated by a regex
(`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`) *and* a Python `date.fromisoformat`
round-trip rejecting non-canonical/out-of-range values
(`scripts/cli-probe.sh:111-132`). The cutoff comparison is a lexical compare of
two validated ISO strings — deterministic and clock/timezone-independent.

**`--intent` uses structured YAML + catches both triggers — CONFIRMED.**
`intent_legacy_gemini_triggers` parses with `yaml.safe_load` and walks the tree
(`scripts/cli-probe.sh:142-188`), emitting `intent-expected-cli-gemini` for a
`expected_cli: gemini` scalar and `intent-fallback-allows-gemini` for
`execution_cli_fallback.allowed_clis` containing `gemini`. Direct runs against
`legacy-expected-cli-intent.yaml` and `fallback-allowed-intent.yaml` produce the
respective triggers; the fixture asserts both. Parsing is structural (not grep),
so it is not fooled by comments/strings.

**`--manifest` stays manifest/R-27 scoped — CONFIRMED.** Intent-trigger
collection is gated on `intent_file` and only ever invoked from the cutoff
warning path; the manifest path drives `r27_lookup_regex` only. Direct run:
`--manifest clean-manifest.yaml` (which declares an `execution_cli_fallback`
capability and a `gemini.execution_clis.agy` entry) at a post-cutoff date emits
no warning (`grep -c` → 0). The fixture pins this as a regression guard
("manifest fallback capability alone does not warn").

**`doctor --intent` surfaces advisory without dumping the probe — CONFIRMED.**
`cmd_doctor` captures full probe output to a tracked temp file and only
`grep -F`s the warning token to stdout (`scripts/llm-dev:467-489`); the Category-4
table / AGY health block are not printed. The fixture's adopter-shaped run
("doctor --intent surfaces advisory without failing" / "advisory line present")
passes.

**Docs distinguish compatibility from viability + preserve entitled support —
CONFIRMED.** README, the v1.10.0 adopter guide, the AGY fallback spec, the
dispatch handoff template, `tokens.md`, and the failure-modes quickref are all
edited to state that schema/runtime compatibility ≠ consumer/free operational
viability post-cutoff, while explicitly preserving Gemini CLI for
legacy/enterprise/paid/API-key entitled contexts. The new
`post-cutoff-legacy-gemini-warning` quickref row is correctly marked non-failing
and explicitly notes it does not prove the host lacks entitlement.

**No live auth/account probing or secret material — CONFIRMED.** The Phase A
diff adds no auth/account/token/email/credential inspection (grep of the
`cli-probe.sh` diff returns nothing). Triggers are derived from intent YAML
fields, host binary presence/health state, and the `LLM_DEV_AGY_DISABLE` env
flag — never from credentials. The fixture stubs all worker CLIs on a temp PATH,
so even the suite never touches real Google credentials.

## 3. Validation evidence (direct-run)

- `bash scripts/cli-probe.sh` → `rc=0`.
- pre-cutoff (`2026-06-17`) legacy intent → 0 warning lines.
- post-cutoff (`2026-06-18`) `expected_cli: gemini` intent → warning emitted, `rc=0`.
- post-cutoff fallback intent → `intent-fallback-allows-gemini`.
- `--manifest clean-manifest.yaml` post-cutoff → 0 warning lines.
- invalid date / non-calendar date / malformed intent YAML → `rc=64` each.
- `python3 examples/post-cutoff-legacy-gemini-warning-fixture.py` → `OK`.
- `bash scripts/verify-shellcheck.sh` → `OK (68 scripts clean)`.
- `git diff --check` → clean.

## 4. Observations (non-blocking)

- **O-1 (nit, informational).** The cutoff date `2026-06-18` is expressed in two
  places in `cli-probe.sh` — the `cutoff_date` local (line 594) and the literal
  in the emitted `WARN` message (line 621). They currently agree; a future
  edit could let them drift. A single shared constant would remove that risk.
  Not blocking — both are in one function and within scope of one screenful.
- **O-2 (informational).** The post-cutoff comparison uses bash `[[ <string> < ]]`
  lexical ordering. Because both operands are validated strict `YYYY-MM-DD`
  ASCII, ordering is correct and deterministic; noting only that the safety
  depends on the upstream strict-format validation, which is present.

No findings rise to the level of requested changes; the slice meets every
enumerated contract.

## Verdict

Approve

The Phase A docs-and-diagnostics slice is faithful to its stated scope: every
requirement in the review charter is satisfied and independently verified by
direct execution. Warnings are advisory and non-failing except on input errors;
date handling is strict, deterministic, and UTC-neutral; `--intent` uses
structured YAML parsing catching both `expected_cli: gemini` and
`execution_cli_fallback.allowed_clis: [gemini]`; `--manifest` stays
manifest/R-27 scoped; `doctor --intent` surfaces the advisory without dumping
the probe; docs cleanly separate schema compatibility from consumer/free
viability while preserving entitled Gemini CLI support; and no dispatch
behavior, `family: agy`, strict-P3 cardinality, or auth/secret probing is
introduced. Observations O-1/O-2 are optional polish only.
