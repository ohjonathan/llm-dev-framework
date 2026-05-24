---
id: v1-10-0-antigravity-cli-migration-dispatch-verifier-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-dispatch-verifier
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
captured_at: 2026-05-24T18:00:00Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - F3-F6-F11-live-AGY-dispatch-captures-against-real-restrictions-and-broken-states
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Dispatch/Verifier (Slice 2)

## Certification statement

**`provider_limited_fallback_complete`** for Slice 2 of
v1-10-0-antigravity-cli-migration.

The implementation session is a single Claude session; the strict-
P3 review path (three non-author-family CLIs producing verdict-
shaped evidence in the current session) is not achievable. Author
family is `claude`. The two non-Claude review families available
locally are `codex` and `gemini`; AGY counts as a gemini substrate
(execution_cli only), gpt counts as a codex substrate (provider
equivalence), so there are exactly two distinct non-author review
families in this session. Per the source handoff §5, the slice
routes to provider-limited fallback honestly: D.6 + Phase E are
mandatory and present; D.2 / D.3 / D.5 ship as honest stubs
labeled `provider_limited_fallback: true`.

Strict-P3 is **NOT** certified for Slice 2. Closure of the
deferred review chain routes to a maintainer dispatch under a
multi-CLI environment.

## Implementation obligations — verification

The source implementation orchestrator prompt
([`docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-dispatch-verifier-implementation-orchestrator-prompt.md`](../docs/handoffs/2026-05-24-v1-10-0-antigravity-cli-migration-dispatch-verifier-implementation-orchestrator-prompt.md))
lists ten implementation obligations (A through J). All ten are
present in this slice.

| Obligation | Surface | Status |
|------------|---------|--------|
| A. AGY dispatch wrapper | [scripts/dispatch-family-review.sh](../scripts/dispatch-family-review.sh) — `--expected-cli` arg, `gemini_via_agy_substrate` flag, AGY binary resolution + stem guard, AGY invocation `agy --sandbox --print --print-timeout <duration>`, wrapper-owned argv, refused operator flags, `expected-cli-unavailable` halt sentinels (missing binary / kill-switched), AGY-aware failure classifiers on BOTH streams (timeout / auth / sandbox / interactive / non-verdict), stdout-emitted 429 elevation, `intent_model_restrictions` snapshot, `credential_class` probe via `agy auth status`, `raw_stdout_normalized_path` (DC-19), `agy_dispatch_fatal_class` recording, `credential-class-unobservable-under-restrictions` halt | complete |
| B. Verifier substrate exception | [scripts/verify-family-dispatch.sh](../scripts/verify-family-dispatch.sh) — `ALLOW_RE` widened to include `agy` with G-scope-1.5 comment, explicit `family: agy` rejection, `is_gemini_via_agy_substrate` predicate (4-axis honest pre-declaration), active-restriction enforcement (missing snapshot + `cli-default-unknown` + `credential_class: unknown` all rejected) | complete |
| C. Template 02 docs | [templates/02-phase-dispatch-handoff.md](../templates/02-phase-dispatch-handoff.md) — new "Gemini-via-AGY dispatch contract (Slice 2 of v1.10.0)" section documenting operator invocation, wrapper-owned argv, result-field table, DC-19 canonical-stdout-path rule, G-scope-1.5 verifier exception note. No new tokens added — Slice 1 already declared `<CLI_AGY_DISABLE?>` and `<CLI_AGY_TIMEOUT?>`; `verify-frontmatter.sh` exits 0 | complete |
| D. Slice 2 fixtures (9) | [examples/v1_10_0-agy-cli-migration-fixtures/](../examples/v1_10_0-agy-cli-migration-fixtures/) — F3 (happy path), F4 (Gemini fallback), F5 (timeout hard-fail), F6 (permission guard), F8b (verifier gate), F10 (rate limit), F11 (model restrictions), F12 (verdict shape + Issue #42 boundary), F17 (expected-cli-unavailable). All structural with five provenance fields; AGY fixture-provenance loop PASSes all 17 fixtures (Slice 1's 8 + Slice 2's 9) | complete |
| E. Lifecycle manifest + tracker | [manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml](../manifest/v1-10-0-antigravity-cli-migration-dispatch-verifier.yaml), [docs/trackers/v1-10-0-antigravity-cli-migration-dispatch-verifier.md](../docs/trackers/v1-10-0-antigravity-cli-migration-dispatch-verifier.md) — manifest stamps `manifest_version: "1.10.0"`, declares scope (allowed_paths / forbidden_paths), gate_prerequisites including G-scope-1.5, 11 cardinality_assertions, 6 regression_guards; validated against the schema via `check-jsonschema`. Tracker mirrors Slice 1 column structure | complete |
| F. Review-board stubs + retro | review-board/v1-10-0-antigravity-cli-migration-dispatch-verifier-{D.2-codex-peer, D.2-codex-alignment, D.2-codex-adversarial, D.3-verdict, D.5-gemini-verifier, D.6-orchestrator-gate}.md + docs/retros/v1-10-0-antigravity-cli-migration-dispatch-verifier-retro.md — D.2/D.3/D.5 honest stubs under provider-limited fallback; D.4 skipped (D.3 carries no blockers to fix); D.6 this file; retro records goal + outcome + deferred items + lessons | complete |
| G. ROADMAP.md | [ROADMAP.md](../ROADMAP.md) — Slice 2 implementation row updated with status + G-scope-1.5 + DC-19 references | complete |
| H. Validation suite | `bash -n` on both scripts; `verify-family-dispatch.sh --allow-pending` exits 0; `verify-schema.sh` exits 0; `verify-frontmatter.sh` exits 0; `verify-all.sh` AGY loop PASSes all 17 fixtures; `check-meta-orchestrator-handoff.sh` accepts the source orchestrator prompt; `git diff --check` clean | complete |
| I. Strict-P3 dispatch attempt | `scripts/cli-probe.sh` reports all four CLIs healthy (claude 2.1.150, codex 0.133.0, gemini 0.43.0, agy 1.0.2). With author family = claude, only two distinct non-author review families exist (codex, gemini). AGY = gemini substrate and gpt = codex substrate; neither expands cardinality. Strict-P3 is structurally NOT achievable in this session. Provider-limited fallback is the honest outcome | complete |
| J. Phase E Ontos log | [docs/logs/2026-05-24_v1-10-0-antigravity-cli-migration-dispatch-verifier.md](../docs/logs/2026-05-24_v1-10-0-antigravity-cli-migration-dispatch-verifier.md) — written manually using Slice 1's filename convention because `ontos activate` from this repo targets the `company-os` workspace. The maintainer can re-run `ontos log` from inside this repo's root if a regenerated workspace bind is desired | complete |

## Hard-invariant attestation

| Invariant | Verification |
|-----------|--------------|
| No `family: agy` | `RG-v1.10.0-dv-3-no-family-agy` passes (0 ACTIVE hits in `manifest/` + `examples/`; the lone match in F8b's body is a documented negative-case example tagged `# ← rejected` and excluded by the guard's tail filter) |
| No `cli_capability_matrix.agy` as review family | Slice 1's schema constraint + F8a fixture (Slice 1-owned, unchanged) + verifier-side `family: agy` rejection guard added in Slice 2 (F8b) |
| Gemini CLI not removed | `RG-v1.10.0-dv-5-no-gemini-removal` passes — Gemini invocation block at `scripts/dispatch-family-review.sh` is preserved verbatim |
| Gemini-default dispatch preserved | `RG-v1.10.0-dv-4-no-default-flip` — Slice 2 adds AGY only behind opt-in `--expected-cli agy`; without that flag `--family gemini` continues to select Gemini CLI |
| AGY + Gemini CLI ≠ separate Google providers | `is_gemini_via_agy_substrate` predicate keeps provider/family cardinality at google/gemini (no execution-CLI counting); F7 + F8b cover the rule |
| Kill switch honored | `LLM_DEV_AGY_DISABLE` non-empty halts AGY-targeted dispatch with `expected-cli-unavailable`; F14 (Slice 1-owned) covers the probe-side reading; Slice 2 wires the wrapper-side enforcement |
| AGY wrapper-owned argv | `command_argv_redacted` records the wrapper-owned shape (`agy --sandbox --print --print-timeout <duration> <prompt-body-redacted>`); F6 documents the contract |
| Receipt fields complete | F3 (happy path) enumerates the required AGY result fields; F11 (model restrictions) and F12 (verdict shape) cover the conditional fields (`intent_model_restrictions`, `credential_class`, `raw_stdout_normalized_path`) |

## Forbidden-path attestation

`G-scope-2` (manifest gate prerequisite) verifies that no edits
land in any of:

- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`
- `framework.md`
- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `tokens.md`
- `scripts/cli-probe.sh`

This protects Slice 1 (probe-schema, ALREADY MERGED in PR #43),
Slice 3 (runtime overlay), Slice 4 (default flip), the proposal-
body wayfinding rule, and the DC-18 framework-doctrine follow-up
which remains a separate workstream.

PR #44 round-3 review uncovered runtime gaps the structural AGY
fixture-provenance loop could not catch. The fix added an
executable behavior fixture (`examples/v1_10_0-agy-substrate-
fixture.py`) that drives the wrapper end-to-end against a stubbed
AGY binary. Wiring it into `scripts/verify-all.sh` is how every
other Slice 2 fixture is invoked (the AGY fixture-provenance loop
lives there too), so the loop integration is in-scope for Slice 2.
`scripts/verify-all.sh` was therefore moved from the forbidden
list to `allowed_paths` for the narrow purpose of adding the new
fixture invocation; the surrounding loops are untouched. `G-scope-2`
no longer asserts zero diff for that path.

## DC-19 attestation

DC-19 (raw-vs-normalized stdout canonical-path rule) is resolved
in Slice 2:

- the wrapper computes `raw_stdout_normalized_path` and
  `raw_stdout_normalized_sha256` when the F35/F36 single-outer-
  Markdown-fence stripper changes content;
- receipts retain BOTH `raw_stdout_path` AND
  `raw_stdout_normalized_path` when normalization occurs;
- the verdict-shape gate reads the normalized path when present,
  otherwise the raw path;
- F12 documents the contract and the no-raw-stdout-hash-equivalence
  rule across substrates;
- Template 02's Slice 2 section documents the operator-facing rule.

## G-scope-1.5 attestation

G-scope-1 is retired for v1.10.0 and replaced by G-scope-1.5:

> Future verify-family-dispatch.sh edits must cite a named
> substrate exception schema and fixture matrix.

Slice 2's verifier carries this invariant as a code comment next to
`ALLOW_RE`. The `agy` stem widening is permitted only because it
serves the `is_gemini_via_agy_substrate` predicate, which is
covered by the F8a (schema-side) + F8b (verifier-side) fixture
pair. Future widening (e.g., adding a new substrate) must cite its
own schema + fixture pair.

## Issue #42 boundary

Slice 2 does NOT absorb the generic Issue #42 receipt-chain
hardening. F12 covers Issue #42 only through AGY wrapper-captured
stdout replacing the Gemini CLI stdout-shape regression class.
Generic path rebinding, round-path preflight, verifier-command
drift, grouped `review_pending` diagnostics, and post-hoc artifact
rebinding remain deferred framework receipt-chain hardening outside
this v1.10.0 migration.

## Deferred dispatch (maintainer-owned)

| Item | Owner | Closure command (when multi-CLI environment available) |
|------|-------|--------------------------------------------------------|
| D.2 codex peer | maintainer | `bash scripts/dispatch-family-review.sh --deliverable v1-10-0-antigravity-cli-migration-dispatch-verifier --phase D.2 --role peer --family codex` |
| D.2 codex alignment | maintainer | `... --role alignment --family codex` |
| D.2 codex adversarial | maintainer | `... --role adversarial --family codex` |
| D.3 canonical consolidation | maintainer | `... --phase D.3 --role meta-consolidator --family codex` |
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` (optionally add `--expected-cli agy` to dogfood the Slice 2 substrate while attesting the same gemini-family verdict — provider cardinality unchanged) |
| F3 / F11 / F12 live captures | maintainer (multi-CLI environment) | Re-run the structural fixtures against real AGY dispatches to upgrade `runner_output_kind: structural` → live capture with real SHA-256. Slice 4 readiness scope may take this on. |

## Maintainer release actions

Per the source handoff §8, all release actions are maintainer-
deferred unless explicitly authorized. This slice ends with changes
staged in the working tree of `codex/v1-10-0-agy-dispatch-verifier`:

| Action | Status |
|--------|--------|
| git commit | deferred — maintainer |
| git tag | deferred — maintainer |
| git push | deferred — maintainer |
| GitHub PR / merge | deferred — maintainer |
| GitHub release | deferred — maintainer |
| Issue closure | deferred — maintainer |

Restamping commits in this workstream are mechanical-only per
`framework.md:1117-1120`: only ROADMAP status/SHA lines and proposal
metadata `TBD` fields may change; verifier, schema, template,
token, script, fixture, and runtime payload changes are forbidden
in restamps.

## Final status string

```
v1-10-0-antigravity-cli-migration-dispatch-verifier: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
