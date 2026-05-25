---
id: v1-10-0-antigravity-cli-migration-default-flip-direct-probes
deliverable_id: v1-10-0-antigravity-cli-migration-default-flip
phase: C
role: direct-probe-ledger
author_family: claude
status: completed
evidence_role: provenance-only
strict_p3_evidence: false
captured_at: 2026-05-25T00:08:45Z
session_id: slice-4-impl-2026-05-24-claude
host:
  os: darwin
  os_version: "Darwin 25.5.0"
agy_observed:
  version: "1.0.2"
  resolved_path: /Users/jonathanoh/.local/bin/agy
gemini_observed:
  version: "0.43.0"
  resolved_path: /opt/homebrew/bin/gemini
---

# v1.10.0 AGY default-flip direct probes

This ledger captures the direct-run AGY (Antigravity) probes that back the
v1.10.0 Slice 4 default flip readiness gate. Per the readiness spec §3 and
the architecture §10, these probes are **provenance-only** — they prove that
the local AGY substrate behaves the way the implementation slice assumes,
but they are **not** lifecycle receipt evidence and do not count toward
strict-P3 certification.

`evidence_role: provenance-only`
`strict_p3_evidence: false`

The Slice 4 implementation orchestrator prompt requires every readiness
claim to honestly distinguish a `live_local_probe` from a
`fixture_backed_probe`. Both rows are present below.

## Gating contract and outcome

The user-authorized gating contract for Slice 4 was:

> Make it as live as is safe and reproducible, but do not torture the
> provider just to get dramatic evidence. … if the live verdict-shape probe
> cannot be run, I would not flip the default. … flip, unless the live
> verdict-shape probe or model/credential restriction preflight fails.

The gating probe (P6 below) **succeeded** — AGY 1.0.2 produced verdict-
shaped stdout against the wrapper-mandated argv. **However**, the PR #46
review identified a separate structural blocker (Finding F-FALLBACK below)
that is independent of AGY's runtime behavior: the documented
`healthy AGY -> legacy Gemini CLI` fallback chain cannot be honestly
expressed for a single `expected_cli: agy` intent under the current
exact `intent.expected_cli` ↔ derived `expected_cli` cross-check, and
closing it requires verifier-side or schema-side changes that are
forbidden surfaces for Slice 4.

**Outcome: the Slice 4 default flip is BLOCKED.** Slice 4 reverted the
resolution-code changes and ships as a readiness audit + structural
blocker recording. The live probe evidence below remains useful for the
follow-up slice that closes F-FALLBACK and lands the actual flip.

## Probe ledger

| # | Probe | Mode | Result | Notes |
|---|-------|------|--------|-------|
| P1 | `command -v agy` + `agy --version` | live_local_probe | PASS | `/Users/jonathanoh/.local/bin/agy`; version `1.0.2`; exit 0 at `2026-05-25T00:07:12Z` |
| P2 | `agy --help` keyword grep for `--print`, `--print-timeout`, `--sandbox`, `--dangerously-skip-permissions`, `plugin` | live_local_probe | PASS | All five surfaces advertised. `-p` is the short alias for `--print`. `--prompt` is a duplicate alias the wrapper rejects (interactive-mode aliases). Probed at `2026-05-25T00:07:14Z` |
| P3 | `agy auth status` (redacted) | live_local_probe | **STRUCTURAL LIMITATION** — see findings | Exits 0 with output `CLI error: bubbletea: error opening TTY: bubbletea: could not open TTY: open /dev/tty: device not configured`. AGY 1.0.2 does **not** expose an `auth` subcommand at all (`agy --help` subcommand list = `changelog \| help \| install \| plugin \| plugins \| update`); the string `auth status` is parsed as a positional prompt that drops into interactive mode and trips the TUI's TTY requirement. The wrapper's `agy auth status` heuristic in [`scripts/cli-probe.sh`](../scripts/cli-probe.sh) and [`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh) therefore always reports `OBSERVABLE` (exit 0) and passes the unauth-pattern grep, regardless of true auth state. Captured stdout sha256 `69ea5904f22c0e796f106326697c2e9de27c2f2b2e804e80edf598b52d1b42f1` at `2026-05-25T00:07:16Z` |
| P4 | `bash scripts/cli-probe.sh` (pre-edit baseline) | live_local_probe | PASS | All five families probed; AGY substrate row populated; exit 0; combined health `agy_status=ok gemini_status=ok`. Pre-edit Google-family resolution reading still says "Slice 1 keeps Gemini-default; Slice 4 lands the flip" — Slice 4 replaces that wording in Phase 2 |
| P5 | `LLM_DEV_AGY_DISABLE=1 bash scripts/cli-probe.sh` | live_local_probe | PASS | Reads `Kill switch (LLM_DEV_AGY_DISABLE) is SET … forced to Gemini CLI`; exit 0 at `2026-05-25T00:07:24Z`. This is the pre-flip kill-switch surface; the Slice 4 post-flip re-execution (P5b) lives in [F14-agy-kill-switch.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml) `slice_4_post_flip_capture` |
| **P6** | **gating** — `agy --sandbox --print --print-timeout 60s < verdict_prompt.txt` minimal verdict-shape dispatch | **live_local_probe** | **PASS — runtime readiness only; flip BLOCKED by F-FALLBACK** | exit 0 in ~6 seconds at `2026-05-25T00:08:39Z` → `2026-05-25T00:08:45Z`. Stdout sha256 `ff0008dc86af01726b7c78378e93c1f009b1baefe6adbd2d2d485fad138ed24a` carries the requested frontmatter (`id`, `phase`, `role`, `family: gemini`, `status: completed`), a `# AGY readiness verdict-shape probe` heading, and a `## Verdict\nApprove` section. Stderr empty. **Curiosity:** a trailing line `--print-timeout` appears after the verdict — appears to be an AGY argv echo artifact; does not invalidate the verdict-shape predicate (frontmatter + heading + verdict vocabulary all present before the trailing line). Prompt body sha256 unchanged across the round-trip. **The probe proves AGY runtime readiness only**; the default flip itself is blocked by Finding F-FALLBACK below, which is a verifier-contract gap unrelated to AGY's runtime behavior. |
| P7 | `agy plugin list` (non-TTY surface check) | live_local_probe (non-evidence) | PASS | Exits 0 with `No imported plugins.` — confirms AGY exposes a non-TTY subcommand surface (`plugin`), which the runtime overlay (Slice 3) relies on. Plugin install/import/skill activation are NOT lifecycle evidence per the architecture §9 and §10 |
| P8 | timeout-text-on-exit-0 (AGY 1.0.x hazard) | fixture_backed_probe | CITED | [F5 `agy-timeout-hard-fail`](../examples/v1_10_0-agy-cli-migration-fixtures/F5-agy-timeout-hard-fail.yaml) — Slice 2 covers both required pattern-list variants. Live inducement on this host would require deliberately starving the print path; the user-authorized gating contract calls for fixture-backed proof here ("timeout/rate-limit hazards can be fixture-backed") |
| P9 | 429/rate-limit shape | fixture_backed_probe | CITED | [F10 `agy-rate-limit`](../examples/v1_10_0-agy-cli-migration-fixtures/F10-agy-rate-limit.yaml) — provider-capacity classification proven by Slice 2 fixture. Ethical live inducement of a 429 is not possible on this host |
| P10 | dangerous-flag refusal (`--dangerously-skip-permissions`, prompt-mode aliases, background/task-resume) | fixture_backed_probe | CITED | [F6 `agy-permission-guard`](../examples/v1_10_0-agy-cli-migration-fixtures/F6-agy-permission-guard.yaml) — wrapper-side refusal proven by Slice 2 fixture. Live inducement would risk mutating local state |
| P11 | model observability | live_local_probe + structural | LIMITED | `agy --help` does not advertise a `-m` / `--model` flag in `--print` mode and the verdict-shape probe stdout contains no model banner. Wrapper records `resolved_model: cli-default-unknown` honestly. Under active `model_restrictions` the verifier rejects `cli-default-unknown` via the existing intent-validation path (Slice 2 F11 contract) |
| P12 | Issue #42 Gemini stdout-shape regression class | live_local_probe | PASS | P6 is the AGY readiness proof for the [Issue #42](https://github.com/ohjonathan/llm-dev-framework/issues/42) Gemini-stdout brittleness class — AGY produces a verdict-shaped artifact under the wrapper-mandated argv contract for the same logical review shape that historically tripped Gemini CLI. Scope is AGY-only; the generic path-rebind / round-path preflight / verifier-command drift class remains separate framework-hardening work |

## Findings

### Finding F-FALLBACK — exact `expected_cli` cross-check incompatible with documented fallback chain (MERGE BLOCKER for flip; recorded by PR #46 review)

The Slice 4 implementation initially added an auto-resolution block to
[`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
that auto-promoted `--family gemini` (no `--expected-cli`) to AGY when
healthy and fell back to derived `expected_cli=gemini` when AGY was
broken. The PR #46 review reproduced the following failure on a host
with no `agy` on PATH and a healthy stub `gemini`:

- intent declares `expected_cli: agy` (the post-flip authoring
  convention promoted by the original Slice 4 Template 02 subsection);
- wrapper auto-resolution probes AGY → not healthy → leaves
  `expected_cli_override` empty;
- default `expected_cli=$family` kicks in → derived = `gemini`;
- intent cross-check at
  [`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
  ~line 1153 fails: `intent.expected_cli='agy' != --family derived
  cli='gemini'`;
- wrapper exits 1 with `dispatch-family-review: intent cross-check
  failed`.

The documented architecture §4 / readiness-spec §7 chain
`healthy AGY -> legacy Gemini CLI` therefore only works when the
intent was authored as `expected_cli: gemini` from the start — which
is an explicit legacy selection, not dynamic fallback from the new
default. Symmetrically, stale `expected_cli: gemini` intents against a
healthy-AGY host would have been auto-promoted to AGY (derived=`agy`),
which then fails the cross-check too (intent=`gemini` vs
derived=`agy`). Both directions of the chain were broken at the intent
boundary.

**Why this cannot be fixed in Slice 4 scope.** Closing it honestly
requires either:

1. **A new intent field or value** (e.g. `accept_legacy_fallback: true`,
   or an `expected_cli: agy-with-gemini-fallback` enum value) that the
   verifier accepts as binding to either CLI. Touches
   [`manifest/deliverable-manifest.schema.yaml`](../manifest/deliverable-manifest.schema.yaml)
   and the intent-validation surface (FORBIDDEN for Slice 4).
2. **Softened verifier semantics** on the agy↔gemini axis (allow
   `intent.expected_cli=agy` to match a result-recorded honest downgrade
   to `gemini`). Touches
   [`scripts/verify-family-dispatch.sh`](../scripts/verify-family-dispatch.sh)
   (FORBIDDEN for Slice 4).
3. **Operator-side dual-intent + M5-style fallback** authored at
   intent-creation time (primary `expected_cli: agy` + fallback
   `expected_cli: gemini`). The orchestrator picks the substitute on
   primary failure. This works under current semantics but is a
   workflow change for adopters, not a "default flip."

Slice 4 takes the orchestrator-prompt §8 stop-condition path
("the implementation needs `verify-family-dispatch.sh` schema
changes") and **blocks the flip**. The Slice 4 surface reverted the
resolution-code changes in
[`scripts/cli-probe.sh`](../scripts/cli-probe.sh) and
[`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
back to Slice 1/2/3 behavior. Templates and tokens were reverted to
pre-flip wording. F14's `slice_4_post_flip_capture:` block was
removed (no post-flip code path exists after the revert).

**Recommended follow-up (NOT in Slice 4 scope).** A maintainer slice
should pick option 1 or 2 above, run it through its own architecture +
spec + implementation lifecycle (the cap amendment policy already
covers the workstream id), and then land the actual flip + post-flip
F14 re-execution under that follow-up's name. The Slice 4 live probe
evidence below (P1–P12) remains useful as the AGY substrate readiness
baseline.

### Finding F-AUTH — AGY 1.0.2 has no `auth` subcommand (Slice-2-inherited)

`agy 1.0.2` exposes the subcommand list `changelog | help | install | plugin | plugins | update`. There is no `agy auth` and therefore no `agy auth status`. The Slice 2 wrapper preflight at
[`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh) lines 1056–1071 and the Slice 1 health-detail block at
[`scripts/cli-probe.sh`](../scripts/cli-probe.sh) lines 298–306 both call `agy auth status` and treat exit 0 as `OBSERVABLE`. On AGY 1.0.2 that call drops into AGY's interactive fallback, fails to open `/dev/tty`, prints `CLI error: bubbletea: error opening TTY: …`, and exits 0. The wrapper's regex filter does not match any of `bubbletea`, `CLI error`, or `device not configured`, so the preflight passes.

**Implication for Slice 4.** AGY health on this host is distinguishable from binary presence by `--print` / `--print-timeout` advertisement, by the verdict-shape probe (P6), and by `agy plugin list` exit code, but **not** by credential observability. The wrapper records `credential_class: unknown` honestly; under active `model_restrictions`, dispatches fail closed via the existing Slice 2 path with `credential-class-unobservable-under-restrictions`. Operators relying on credential-class provenance MUST treat `credential_class: unknown` as a real-world outcome on AGY 1.0.x.

**Recommended follow-up (NOT in Slice 4 scope).** A maintainer slice should either:

1. Re-derive the AGY auth-status probe against whatever AGY 1.1.x ships for credential introspection;
2. Extend the wrapper's unauth-pattern grep to also catch the `bubbletea` / `CLI error` TTY-error strings so the structural failure is honestly classified;
3. OR explicitly document that AGY 1.0.x cannot prove credential class non-secretly, and downgrade the schema-spec §5 contract to "best-effort, may be `unknown`" for AGY 1.0.x.

Slice 4 captures the limitation here and propagates it into the retro for the maintainer to choose.

### Finding F-MODEL — `cli-default-unknown` is the honest AGY 1.0.x outcome

AGY 1.0.2 does not banner the resolved model in `--print` mode and does not honor `-m` / `--model`. The wrapper already refuses literal `--model` for `--expected-cli agy` and records `resolved_model: cli-default-unknown`. This is consistent with the Slice 2 design and the schema spec §5. Slice 4 does not change this.

### Finding F-TRAILING — verdict-shape probe stdout carries a trailing `--print-timeout` token

The P6 captured stdout ends with a single line `--print-timeout` after the verdict word. The verdict-shape predicate at [`scripts/_lib/verdict_shape.py`](../scripts/_lib/verdict_shape.py) accepts trailing content after the verdict vocabulary, so this does not invalidate the probe. The trailing token may be an AGY argv echo artifact; it is reproducible across this probe run and noted here for the maintainer's awareness when authoring real AGY substrate dispatches.

## Minimum AGY version policy

Per readiness spec §6:

| Field | Value |
|-------|-------|
| Observed `agy --version` | `1.0.2` |
| Expected version regex branch (per [cli-capability-schema-spec §4](../docs/specs/v1.10.0-agy-cli-capability-schema-spec.md)) | `^[0-9]+[.][0-9]+[.][0-9]+` |
| Minimum probed / supported | `1.0.2` |
| Known unsafe behavior | AGY 1.0.x emits timeout-shaped stdout while exiting 0; the wrapper's hard-fail timeout pattern list ([dispatch-family-review.sh](../scripts/dispatch-family-review.sh) + [F5](../examples/v1_10_0-agy-cli-migration-fixtures/F5-agy-timeout-hard-fail.yaml)) is load-bearing and must be reviewed whenever the pinned AGY version regex changes |
| Known structural limitation | `agy auth status` not a real subcommand — credential class is unobservable on AGY 1.0.x (Finding F-AUTH) |
| Older versions | Unprobed; unsupported until a maintainer probes them |
| Newer versions | Will pass the schema-spec regex automatically; pre-1.1.0 behavior changes should re-probe P3 (auth) and P11 (model observability) |

## Provenance and reproduction

Every live row above was captured in a single non-interactive Bash session on the host listed in frontmatter. Probe commands are reproducible verbatim by an operator with `agy 1.0.2` and `gemini 0.43.0` on `darwin`. No secrets (account ids, emails, refresh tokens, access tokens) appear in any captured output above; the redacted `auth status` output is included verbatim because it is a CLI error string, not credential material.

The captured artifact paths (under `/tmp/agy_probe/`) are session-local and not committed. The verdict-shape probe stdout sha256 is recorded above; a maintainer can reproduce the probe with the prompt body from the body of this ledger and verify the response shape independently.
