---
id: gemini-cli-consumer-cutoff-impact-response-phase-a-claude-substitute-adversarial-review-r1
deliverable_id: gemini-cli-consumer-cutoff-impact-response-phase-a
phase: D.2
role: adversarial
family: claude
round: 1
substitute_for: gemini-cli-consumer-cutoff-impact-response-phase-a-gemini-adversarial-review-r1
substitution_reason: >-
  Cross-family substitute for the blocked Gemini-family adversarial review.
  AGY produced provider-limited artifact-shape/timeout captures; Gemini CLI
  direct then failed with the post-cutoff ineligible-tier authentication error.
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
  - docs/logs/2026-06-18_gemini-cli-consumer-cutoff-impact-response-phase-a.md
status: completed
---

# Adversarial Substitute Review — gemini-cli-consumer-cutoff-impact-response-phase-a / D.2 / claude

Targeted, adversarial cross-family substitute for the blocked Gemini adversarial
lens. I attacked the docs-and-diagnostics slice along every axis the prompt
named — could it mislead adopters, silently change dispatch, conflate manifest
vs. dispatch-intent shapes, or overstate Gemini CLI removal — by directly
executing the probe/fixture/doctor surfaces and statically reading every diffed
file. I did **not** require runtime refusal of Gemini CLI; the accepted Phase A
decision is advisory diagnostics plus guidance, and I judged the slice against
that contract.

## Verdict

Approve

The slice is advisory-only, schema-neutral, dispatch-neutral, and its docs are
carefully scoped. My adversarial probes failed to find a way it misleads
adopters or changes behavior. Three non-blocking observations are recorded
below; none rises to a change request. One `verify-all.sh` red line is an
expected pre-completion board-bookkeeping state, not a slice defect (§6).

## 1. Attack: silent dispatch-behavior change

Refuted. The new surface area in `cli-probe.sh` is: a `--intent` flag, the
`LLM_DEV_PROBE_DATE` override, and `post_cutoff_legacy_gemini_warning`. None
touch the emitted Category-4 stanza, the family table, the AGY health detail,
the Google-family resolution block, or the exit-code ladder for normal runs.

- The advisory writes **only** to stderr (`printf ... >&2`, cli-probe.sh:621),
  never through `emit()`, so it cannot leak into a `--output` token stanza.
  Verified by fixture (`--output file excludes advisory warning`) and by
  re-running the probe: post-cutoff legacy intent yields `rc=0`.
- The warning function never mutates `exit_code`; it only `exit`s with the
  PyYAML/parse return code (64) on an unparseable intent. A triggered advisory
  leaves `rc=0` (confirmed live).
- `doctor --intent` runs the probe into a tempfile, greps only the warning
  token, discards the rest, and fails only on `rc=64` input errors — it does not
  alter `doctor`'s no-arg output. Verified: `doctor --intent` surfaces the line
  and still PASSes.

## 2. Attack: cutoff date off-by-one / parsing bypass

Refuted. The cutoff is inclusive on `2026-06-18` and exclusive before it:

- `[[ "$effective_date" < "$cutoff_date" ]] && return 0` with
  `cutoff_date=2026-06-18`. Live: `LLM_DEV_PROBE_DATE=2026-06-18` →
  1 warning; `2026-06-17` → 0 warnings. ISO `YYYY-MM-DD` strings collate
  identically across locales, so the string `<` is safe here.
- Date parsing is double-gated: a strict regex (`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`)
  rejects `2026-6-18`, and a Python `date.fromisoformat` round-trip rejects
  format-valid-but-impossible dates (e.g. `2026-13-45`). Both exit 64. Fixture
  covers the `2026-6-18 → 64` path.

## 3. Attack: manifest vs. dispatch-intent shape conflation

Refuted. The two scanners are kept disjoint and correctly scoped:

- `--manifest` drives R-27 version-signature checks against
  `cli_capability_matrix` only.
- `--intent` drives the legacy-Gemini trigger scan over dispatch-intent shapes
  (`expected_cli`, `execution_cli_fallback.allowed_clis`).
- The fixture `manifest fallback capability alone does not warn` proves a
  manifest declaring `execution_clis.agy` does **not** raise the advisory — i.e.
  a capability-matrix shape is never mistaken for a dispatch intent. The intent
  scanner is case-insensitive (`scalar_is_gemini` strips+lowercases) and walks
  nested mappings/lists, so it is not trivially evaded by reordering or casing.

## 4. Attack: overstated Gemini CLI removal

Refuted. I grepped the full diff for removal/disable/deprecation language and
read every hit in context. Every doc edit distinguishes *schema/runtime
compatibility* (preserved) from *consumer/free operational viability* (changed),
and each one explicitly keeps Gemini CLI valid for legacy/enterprise/paid/
API-key contexts:

- README, adopter guide, fallback spec, handoff template, reviewer quickref, and
  `tokens.md` all retain the "Gemini CLI remains valid for entitled contexts"
  framing; none claims the CLI is removed or that the framework refuses it.
- `family: gemini` / `execution_cli: agy` and the single google/gemini provider
  slot are preserved verbatim (tokens.md, handoff template: "AGY + Gemini CLI
  continue to count as one google/gemini provider slot. There is no
  `family: agy`"). Strict-P3 cardinality is untouched.
- The new `post-cutoff-legacy-gemini-warning` quickref row is explicitly
  self-limiting: "non-failing and does not prove the host lacks
  enterprise/paid/API-key entitlement."

## 5. Attack: fixture coverage gaps

Refuted as material. `examples/post-cutoff-legacy-gemini-warning-fixture.py`
stubs all worker CLIs on PATH (no real credentials) and covers every claimed
behavior: pre-cutoff silence, host trigger (`host-gemini-without-healthy-agy`),
`expected_cli: gemini` trigger, `execution_cli_fallback` trigger, kill-switch
(`agy-disable-env`) trigger, manifest-only non-trigger, stderr-only/`--output`
exclusion, the "warning never implies `family: agy`" invariant, both `rc=64`
error paths, and `doctor --intent` surfacing. All 22 assertions PASS on my run.

## 6. The one red line in `verify-all.sh`

`scripts/verify-all.sh` exits non-zero, failing at `verify-family-dispatch.sh`
with:

```
FAIL gemini-cli-consumer-cutoff-impact-response-phase-a-gemini-adversarial-review-r1:
  ↳ [CFS-34] superseded_by_dispatch_id
    'gemini-cli-consumer-cutoff-impact-response-phase-a-claude-substitute-adversarial-review-r1'
    has no matching result entry
```

This is **not** a defect in the slice under review. It is the review board's own
supersession pointer: the blocked Gemini adversarial dispatch is marked
superseded by *this* substitute review, whose dispatch result entry does not yet
exist because this review is what is being produced now. It resolves once the
orchestrator records the substitute's result entry. Every other
`verify-family-dispatch` group, and all other verifiers in the suite, pass. The
slice's own surfaces (`cli-probe.sh`, fixture, `doctor --intent`, `git diff
--check`) are all clean.

## 7. Non-blocking observations

1. **Pre-cutoff `--intent` does no validation.** Because the intent scan runs
   only inside `post_cutoff_legacy_gemini_warning` (which returns early before
   the cutoff), `cli-probe.sh --intent malformed.yaml` with a pre-cutoff
   `LLM_DEV_PROBE_DATE` exits 0 without parsing. Benign for an advisory tool, but
   the `--intent path does not exist` check (rc 64) and the parse check are not
   symmetric across the cutoff boundary. Worth a one-line doc note if `--intent`
   ever grows non-advisory uses.

2. **Advisory cannot be suppressed by entitlement provenance.** The
   `expected_cli: gemini` trigger fires even when the dispatch declares
   `legacy_execution_cli_override_reason` (the `legacy-expected-cli-intent.yaml`
   fixture does exactly this and still warns). This is intentional per the
   prompt and the warning is hedged ("may require entitlement"), but a
   correctly-documented entitled host gets advisory noise it cannot quiet. If
   adopters complain, consider downgrading the line when an entitlement reason is
   present.

3. **`doctor` advisory PASS is scoped, not global.** `doctor --intent` prints
   "PASS no post-cutoff legacy Gemini warning" for any non-64 probe exit, so a
   probe that exits 1 (partial) or 2 (CLI drift) with no cutoff warning still
   reads PASS in the advisory section. The "Gemini CLI cutoff advisory:" header
   scopes this adequately, but a reader could over-read the PASS as general probe
   health. Acceptable as-is.

## Evidence

Direct-run (this review):

- `python3 examples/post-cutoff-legacy-gemini-warning-fixture.py` → OK (22 PASS).
- `bash scripts/cli-probe.sh` → `rc=0`, `agy_status=ok, gemini_status=ok`.
- `LLM_DEV_PROBE_DATE=2026-06-18 ... --intent legacy-expected-cli-intent.yaml`
  → `rc=0`, 1 advisory line.
- `LLM_DEV_PROBE_DATE=2026-06-17 ... --intent legacy-expected-cli-intent.yaml`
  → `rc=0`, 0 advisory lines.
- `git diff --check` → clean.
- `bash scripts/verify-all.sh` → non-zero solely at the CFS-34 supersession
  pointer described in §6; all slice-owned verifiers pass.

Static-inspection: full diffs of all seven docs/code files plus the fixture
suite and `_fixture_lib.py` env extension.
