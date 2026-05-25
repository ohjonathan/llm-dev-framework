---
id: v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-default-flip
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
captured_at: 2026-05-25T00:25:00Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - Optional-live-timeout-and-429-AGY-capture-under-controlled-environment
  - Optional-AGY-1-1-x-auth-subcommand-reprobing-when-available
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Default Flip (Slice 4)

## Certification statement

**`provider_limited_fallback_complete`** for Slice 4 of
v1-10-0-antigravity-cli-migration.

The implementation session is a single Claude session; the strict-P3
review path (three non-author-family CLIs producing verdict-shaped
evidence in the current session) is not achievable. Author family is
`claude`. The two non-Claude review families available locally are
`codex` and `gemini`; AGY counts as a gemini substrate (execution_cli
only), gpt counts as a codex substrate (provider equivalence), so
there are exactly two distinct non-author review families in this
session. Per the source handoff Lifecycle Review Path, the slice
routes to provider-limited fallback honestly: D.6 + Phase E are
mandatory and present; D.2 / D.3 / D.5 ship as honest stubs labeled
`provider_limited_fallback: true`.

Strict-P3 is **NOT** certified for Slice 4. Closure of the deferred
review chain routes to a maintainer dispatch under a multi-CLI
environment.

## Default-flip authorization

The Slice 4 default flip is **AUTHORIZED** for this implementation.
The gating evidence is the live verdict-shape probe (P6 in the
[direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md)):
`agy --sandbox --print --print-timeout 60s` produced verdict-shaped
stdout (frontmatter + heading + `## Verdict / Approve`) against local
`agy 1.0.2` in ~6 seconds with exit 0 and empty stderr. Stdout sha256:
`ff0008dc86af01726b7c78378e93c1f009b1baefe6adbd2d2d485fad138ed24a`.

All readiness-spec §3 entry criteria are satisfied or honestly
recorded:

| Criterion | Status | Evidence |
|-----------|--------|----------|
| Architecture doc landed | yes | [v1.10.0-antigravity-cli-migration-architecture.md](../docs/v1.10.0-antigravity-cli-migration-architecture.md) on main |
| Schema/probe foundation landed | yes | Slice 1 PR #43 merged |
| Dispatch/verifier substrate landed | yes | Slice 2 PR #44 merged |
| Runtime overlay target landed | yes | Slice 3 PR #45 merged |
| F1–F17 fixtures pass `verify-all.sh` | yes | post-Slice-4 verification block (§ Validation below) |
| Direct AGY probe provenance exists | yes | [direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md) `evidence_role: provenance-only` |
| F14 re-executed against post-flip code path | yes | [`slice_4_post_flip_capture:`](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml) + [capture](../examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt) sha256 `346efb486b5e01f47093b86ae94ba5ef728556f5355d2f93ebb491a1c293090e` |
| Gemini CLI fallback present | yes | gemini 0.43.0 installed; tokens / Template 02 / README all keep "legacy fallback (not removed)" language |

## Implementation obligations — verification

The source implementation orchestrator prompt lists six implementation
obligations (A through F per the orchestrator prompt §6). All six are
present in this slice.

| Obligation | Surface | Status |
|------------|---------|--------|
| A. Default resolution (cli-probe + dispatch wrapper) | [scripts/cli-probe.sh](../scripts/cli-probe.sh) — header comment updated, AGY substrate row note replaced ("Preferred Google-family execution CLI for healthy hosts after v1.10.0 Slice 4 default flip; Gemini CLI is the legacy fallback (not removed)"), `agy_health_detail` Google-family resolution UNSET-branch wording replaced ("AGY is preferred for Google-family dispatch when healthy; Gemini CLI is the legacy fallback (v1.10.0 Slice 4 default flip)"). [scripts/dispatch-family-review.sh](../scripts/dispatch-family-review.sh) — new Slice 4 auto-resolution block inserted after the `--expected-cli` validation. Auto-resolution does NOT weaken intent/result verification | complete |
| B. Dispatch behavior (intent/result honesty) | Explicit `--expected-cli agy` continues to halt with `expected-cli-unavailable` when AGY is broken (existing Slice 2 path at lines 908–921 + 1026–1072 unchanged). Auto-resolved dispatches must match the intent file's `expected_cli` field; mismatches fail closed via the existing intent cross-check (lines 1076–1109). Kill switch (`LLM_DEV_AGY_DISABLE=1`) forces Gemini CLI for ordinary dispatch; combined with explicit `--expected-cli agy` it still halts with `expected-cli-unavailable` (existing line 455 check) | complete |
| C. Direct probes | [direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md) — 12 probe rows, 7 `live_local_probe` + 3 `fixture_backed_probe` + 1 live(non-evidence) + 1 mixed. Live: version, help, auth status (with documented Finding F-AUTH limitation), cli-probe.sh both readings, gating verdict-shape, plugin list, model observability, Issue #42 stdout-shape regression class. Fixture-backed (honestly cited): F5 (timeout), F10 (rate-limit), F6 (dangerous-flag refusal). Probe artifact labeled `evidence_role: provenance-only`, `strict_p3_evidence: false` per readiness spec §5 | complete |
| D. F14 post-flip proof | [F14-agy-kill-switch.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml) extended with `slice_4_post_flip_capture:` block carrying the five provenance fields (capture_path, capture_sha256, captured_at, session_id, exact_invocation). Slice 1 top-level provenance preserved verbatim (required by the `verify-all.sh` AGY fixture-provenance loop, which is forbidden to edit). Live capture under [captures/F14-post-flip-kill-switch.txt](../examples/v1_10_0-agy-cli-migration-fixtures/captures/F14-post-flip-kill-switch.txt) confirms kill switch still forces Gemini CLI against the post-flip code path. Architecture §10 satisfied | complete |
| E. Minimum AGY version policy | Documented in [direct-probes ledger § Minimum AGY version policy](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md#minimum-agy-version-policy) — observed `1.0.2`; expected regex `^[0-9]+[.][0-9]+[.][0-9]+`; minimum probed `1.0.2`; known unsafe behavior (timeout-shaped stdout on exit 0, F5 guard load-bearing); structural limitation (F-AUTH); older versions unprobed | complete |
| F. Docs + lifecycle artifacts | [templates/02-phase-dispatch-handoff.md](../templates/02-phase-dispatch-handoff.md) — new "Gemini-via-AGY default flip (Slice 4 of v1.10.0)" subsection. [tokens.md](../tokens.md) — narrow `<CLI_GEMINI?>` + `<CLI_AGY?>` wording updates; NO net-new AGY tokens. [ROADMAP](../ROADMAP.md) Slice 4 row + [CHANGELOG](../CHANGELOG.md) v1.10.0 entry + [README](../README.md) v1.10.0 status note. Manifest + tracker + D.2 / D.3 / D.5 stubs + this D.6 gate + retro + Phase E log all present | complete |

## Hard-invariant attestation

| Invariant | Verification |
|-----------|--------------|
| No `family: agy` | `RG-v1.10.0-df-4` regression guard passes (0 ACTIVE hits in Slice 4 surface) |
| No `cli_capability_matrix.agy` | not introduced; schema unchanged |
| Gemini CLI not removed | "legacy fallback" wording preserved in tokens.md, templates/02, ROADMAP, CHANGELOG, README |
| AGY + Gemini CLI = one google/gemini provider slot | unchanged; verifier predicate `is_gemini_via_agy_substrate` in `scripts/verify-family-dispatch.sh` is untouched (G-scope-4) |
| Plugin install / import / skill activation / hook output not lifecycle evidence | Slice 3 boundary preserved; runtime-overlay-architecture.md untouched |
| Runtime overlay evidence stays `evidence_role: none` | Slice 3 boundary preserved; `scripts/generate-overlays.sh` untouched |
| `scripts/verify-family-dispatch.sh` unchanged | `git diff main..HEAD -- scripts/verify-family-dispatch.sh` is empty (G-scope-4) |
| No silent result mismatch | wrapper's Slice 4 auto-resolution sets `expected_cli_override="agy"` ONLY when AGY healthy + kill switch off; the downstream intent cross-check at lines 1076–1109 still enforces `intent.expected_cli == derived expected_cli`; stale `expected_cli: gemini` intents against healthy-AGY hosts fail honestly |

## Forbidden-path attestation

`G-scope-4` (manifest gate prerequisite) verifies that no edits land
in any of:

- `manifest/deliverable-manifest.schema.yaml`
- `manifest/example-manifest.yaml`
- `manifest/example-user-facing-manifest.yaml`
- `scripts/verify-family-dispatch.sh`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `scripts/verify-all.sh`
- `framework.md`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`

This protects Slice 1 (probe-schema, merged in PR #43), Slice 2
(dispatch-verifier, merged in PR #44), Slice 3 (runtime overlay,
merged in PR #45), the proposal-body wayfinding rule, and the
DC-18 framework-doctrine follow-up which remains a separate workstream.

## Findings (carried from direct-probes ledger)

### Finding F-AUTH (Slice-2-inherited structural limitation)

AGY 1.0.2 ships **no** `auth` subcommand. The wrapper's
`agy auth status` heuristic in [`scripts/cli-probe.sh`](../scripts/cli-probe.sh)
and [`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
calls a non-existent subcommand, which AGY interprets as a positional
prompt that drops into interactive mode, fails to open `/dev/tty`,
emits `CLI error: bubbletea: …`, and exits 0. The wrapper's
unauth-pattern grep does not match `bubbletea` / `CLI error` /
`device not configured`, so the auth preflight passes.

**Slice 4 disposition.** The flip proceeds because the **live
verdict-shape probe** (P6 in the direct-probes ledger) provides the
actual liveness signal. The wrapper records `credential_class: unknown`
honestly; restricted dispatches still fail closed via the existing
intent-validation path. This limitation is recorded for maintainer
follow-up:

1. Re-derive the auth probe against future AGY versions when AGY ships
   a real `auth` subcommand (likely AGY 1.1.x).
2. OR extend the unauth-pattern grep to also catch `bubbletea` /
   `CLI error` / `device not configured` TTY-error strings so the
   structural failure is honestly classified.
3. OR explicitly downgrade the schema-spec §5 contract to "best-effort,
   may be `unknown`" for AGY 1.0.x.

The retro captures the same finding under "What I'd do differently".

### Finding F-MODEL

AGY 1.0.2 does not banner the resolved model and does not honor
`-m` / `--model` in `--print` mode. Wrapper records
`resolved_model: cli-default-unknown` honestly. Slice 4 does not
change this.

### Finding F-TRAILING

The P6 verdict-shape probe stdout carries a single trailing
`--print-timeout` line after the verdict word. The shape predicate at
`scripts/_lib/verdict_shape.py` accepts trailing content, so this
does not invalidate the probe. Noted for maintainer awareness.

## Deferred dispatch (maintainer-owned)

| Item | Owner | Closure command (when multi-CLI environment available) |
|------|-------|--------------------------------------------------------|
| D.2 codex peer | maintainer | `bash scripts/dispatch-family-review.sh --deliverable v1-10-0-antigravity-cli-migration-default-flip --phase D.2 --role peer --family codex` |
| D.2 codex alignment | maintainer | `... --role alignment --family codex` |
| D.2 codex adversarial | maintainer | `... --role adversarial --family codex` |
| D.3 canonical consolidation | maintainer | `... --phase D.3 --role meta-consolidator --family claude` |
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` (optionally OMIT `--expected-cli` to dogfood the Slice 4 default flip — provider cardinality unchanged) |
| Optional live timeout / 429 captures | maintainer (controlled environment) | Re-run `agy --sandbox --print --print-timeout 1s` with a slow prompt to capture timeout-text-on-exit-0; or capture a real 429 if quota allows. Upgrade F5 / F10 fixtures from `fixture_backed` to live where possible |
| Optional AGY 1.1.x auth reprobing | maintainer (when AGY 1.1.x ships) | Re-derive the `agy auth status` heuristic; consider extending the wrapper's unauth-pattern grep to catch the AGY 1.0.x `bubbletea` TTY-error string |

## Validation

Run before merge:

```bash
bash scripts/cli-probe.sh
LLM_DEV_AGY_DISABLE=1 bash scripts/cli-probe.sh
bash -n scripts/cli-probe.sh
bash -n scripts/dispatch-family-review.sh
bash scripts/verify-frontmatter.sh
bash scripts/verify-schema.sh
bash scripts/verify-family-dispatch.sh --allow-pending
python3 examples/v1_10_0-agy-substrate-fixture.py
python3 examples/runtime-overlay-fixture.py
bash scripts/verify-all.sh
check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml manifest/v1-10-0-antigravity-cli-migration-default-flip.yaml
git diff --check
```

Forbidden-surface diff assertion (expect empty):

```bash
git diff --name-only main...HEAD -- \
  manifest/deliverable-manifest.schema.yaml \
  manifest/example-manifest.yaml \
  manifest/example-user-facing-manifest.yaml \
  scripts/verify-family-dispatch.sh \
  scripts/generate-overlays.sh \
  scripts/llm-dev \
  docs/runtime-overlay-architecture.md \
  scripts/verify-all.sh
```

Recorded in the [Phase E log](../docs/logs/2026-05-24_v1-10-0-antigravity-cli-migration-default-flip.md).

## Maintainer release actions

Per the source handoff Release Policy, all release actions are
maintainer-deferred unless explicitly authorized. This slice ends
with changes staged in the working tree of
`codex/v1-10-0-agy-default-flip`:

| Action | Status |
|--------|--------|
| git commit | deferred — maintainer |
| git tag | deferred — maintainer |
| git push | deferred — maintainer |
| GitHub PR / merge | deferred — maintainer |
| GitHub release | deferred — maintainer |
| Issue closure (#26, #27 untouched) | deferred — maintainer |

Restamping commits in this workstream are mechanical-only per
`framework.md:1117-1120`: only ROADMAP status/SHA lines and proposal
metadata `TBD` fields may change; verifier, schema, template, token,
script, fixture, and runtime payload changes are forbidden in
restamps.

## Final status string

```
v1-10-0-antigravity-cli-migration-default-flip: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
