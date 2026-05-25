---
id: v1-10-0-antigravity-cli-migration-default-flip-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-default-flip
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete_flip_blocked
strict_p3_certified: false
default_flip_performed: false
default_flip_blocker: F-FALLBACK (exact intent.expected_cli cross-check incompatible with documented fallback chain)
captured_at: 2026-05-25T01:00:00Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - Redesign-of-exact-expected_cli-contract-to-close-F-FALLBACK (REQUIRED before the default flip can land)
  - Post-flip-F14-re-execution (owned by the follow-up slice that closes F-FALLBACK)
  - Optional-AGY-1-1-x-auth-subcommand-reprobing-when-available (F-AUTH)
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Default Flip (Slice 4)

## Certification statement

**`provider_limited_fallback_complete_flip_blocked`** for Slice 4 of
v1-10-0-antigravity-cli-migration.

The Slice 4 implementation session is a single Claude session; the
strict-P3 review path (three non-author-family CLIs producing
verdict-shaped evidence in the current session) is not achievable.
Author family is `claude`. The two non-Claude review families
available locally are `codex` and `gemini`; AGY counts as a gemini
substrate (execution_cli only), gpt counts as a codex substrate
(provider equivalence), so there are exactly two distinct non-author
review families in this session. Per the source handoff Lifecycle
Review Path, the slice routes to provider-limited fallback honestly:
D.6 + Phase E are mandatory and present; D.2 / D.3 / D.5 ship as
honest stubs labeled `provider_limited_fallback: true`.

Strict-P3 is **NOT** certified for Slice 4. The default flip itself
is **NOT** performed — see § Default-flip outcome below.

## Default-flip outcome

The Slice 4 default flip is **BLOCKED**. The PR #46 review identified
a structural blocker (Finding F-FALLBACK in the
[direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md))
that is independent of AGY's runtime readiness: the documented
`healthy AGY -> legacy Gemini CLI` fallback chain cannot be honestly
expressed for a single `expected_cli: agy` intent under the current
exact `intent.expected_cli` ↔ derived `expected_cli` cross-check
([`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
around line 1153). Closing it requires either a new intent value/field
or softened verifier semantics on the agy↔gemini axis — both of which
are forbidden Slice 4 surfaces
([`scripts/verify-family-dispatch.sh`](../scripts/verify-family-dispatch.sh),
the manifest schema, and the example manifests).

Per orchestrator-prompt §8 stop-condition "the implementation needs
`verify-family-dispatch.sh` schema changes", the right call is to
**block the flip**. The Slice 4 surface reverted the resolution-code
changes in
[`scripts/cli-probe.sh`](../scripts/cli-probe.sh) and
[`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
back to Slice 1/2/3 behavior. The live AGY substrate readiness
evidence (P1–P12 in the direct-probes ledger) remains useful as the
baseline for the follow-up slice that closes F-FALLBACK.

The gating live verdict-shape probe (P6 in the direct-probes ledger)
**did succeed** — AGY 1.0.2 produced verdict-shaped stdout against
the wrapper-mandated argv (stdout sha256
`ff0008dc86af01726b7c78378e93c1f009b1baefe6adbd2d2d485fad138ed24a`).
F-FALLBACK is unrelated to AGY's runtime behavior; it is a
verifier-contract gap that surfaced when the implementation tried to
deliver Obligation A's documented chain through the existing intent
shape.

Readiness-spec §3 entry criteria — recorded honestly:

| Criterion | Status | Evidence |
|-----------|--------|----------|
| Architecture doc landed | yes | [v1.10.0-antigravity-cli-migration-architecture.md](../docs/v1.10.0-antigravity-cli-migration-architecture.md) on main |
| Schema/probe foundation landed | yes | Slice 1 PR #43 merged |
| Dispatch/verifier substrate landed | yes | Slice 2 PR #44 merged |
| Runtime overlay target landed | yes | Slice 3 PR #45 merged |
| F1–F17 fixtures pass `verify-all.sh` | yes | post-revert verification (§ Validation below) |
| Direct AGY probe provenance exists | yes | [direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md) `evidence_role: provenance-only` |
| F14 re-executed against post-flip code path | **N/A — flip not performed** | Slice 1 structural assertion remains canonical; post-flip re-execution owned by the follow-up slice that closes F-FALLBACK |
| Gemini CLI fallback present | yes | gemini 0.43.0 installed; tokens / Template 02 / README all keep "legacy fallback (not removed)" language; current code path remains Gemini-default for ordinary `--family gemini` |
| Documented chain implementable under current verifier contract | **NO (F-FALLBACK)** | merge blocker; see direct-probes ledger |

## Implementation obligations — outcome

The source implementation orchestrator prompt lists six implementation
obligations (A through F per §6). With the flip blocked, the
obligations are honestly recorded as a mix of "blocked," "performed
then reverted," and "complete":

| Obligation | Surface | Status |
|------------|---------|--------|
| A. Default resolution (cli-probe + dispatch wrapper) | [scripts/cli-probe.sh](../scripts/cli-probe.sh) and [scripts/dispatch-family-review.sh](../scripts/dispatch-family-review.sh) | **performed then reverted (F-FALLBACK)** — Slice 4 initially added the auto-resolution block and post-flip wording, then reverted both back to Slice 1/2/3 behavior after the PR #46 reviewer identified the intent-cross-check incompatibility. The "Slice 4 status" comment block in each script points operators at this D.6 / the direct-probes ledger |
| B. Dispatch behavior (intent/result honesty) | dispatch wrapper unchanged from Slice 2 | **preserved** — explicit `--expected-cli agy` still halts `expected-cli-unavailable` when AGY is broken; kill switch still forces Gemini for AGY-intent dispatch; intent cross-check still rejects any mismatch. No silent intent/result downgrade introduced |
| C. Direct probes | [direct-probes ledger](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md) — 12 probe rows, 7 `live_local_probe` + 3 `fixture_backed_probe` + 1 live(non-evidence) + 1 mixed. Live: version, help, auth status (Finding F-AUTH), cli-probe.sh both readings, gating verdict-shape, plugin list, model observability, Issue #42 stdout-shape. Fixture-backed (cited): F5 / F10 / F6. Labeled `evidence_role: provenance-only`, `strict_p3_evidence: false` | **complete** |
| D. F14 post-flip proof | [F14-agy-kill-switch.yaml](../examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml) | **N/A — not applicable** because the flip itself was not performed. The Slice 4 surface marks the would-be post-flip block as `slice_4_post_flip_capture_status: not-applicable-flip-blocked`; the captured `captures/F14-post-flip-kill-switch.txt` (taken against the pre-revert code path) was removed because the path no longer exists on `main` after this slice merges. The follow-up slice that closes F-FALLBACK owns the post-flip F14 re-execution per Architecture §10 |
| E. Minimum AGY version policy | [direct-probes ledger § Minimum AGY version policy](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md#minimum-agy-version-policy) — observed `1.0.2`; expected regex `^[0-9]+[.][0-9]+[.][0-9]+`; minimum probed `1.0.2`; known unsafe behavior (timeout-shaped stdout on exit 0, F5 guard load-bearing); Findings F-AUTH and F-FALLBACK recorded; older versions unprobed | **complete** (audit artifact, not a flip artifact — useful for the follow-up slice) |
| F. Docs + lifecycle artifacts | [templates/02-phase-dispatch-handoff.md](../templates/02-phase-dispatch-handoff.md) Slice 4 subsection rewritten as "BLOCKED" framing pointing at F-FALLBACK. [tokens.md](../tokens.md) `<CLI_GEMINI?>` reverted; `<CLI_AGY?>` description notes the BLOCKED status. [ROADMAP](../ROADMAP.md), [CHANGELOG](../CHANGELOG.md), [README](../README.md) reframed as readiness audit + blocker recording. Manifest + tracker + D.2 / D.3 / D.5 stubs + this D.6 gate + retro + Phase E log all present | **complete** (under the readiness-audit framing) |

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

### Finding F-FALLBACK (PR #46 review — MERGE BLOCKER for the flip)

The documented `healthy AGY -> legacy Gemini CLI` fallback chain
cannot be honestly expressed for a single `expected_cli: agy` intent
under the current exact intent/result cross-check. Closing it
requires schema or verifier changes that are forbidden Slice 4
surfaces. Slice 4 takes the orchestrator-prompt §8 stop-condition
path and blocks the flip. The follow-up slice that closes
F-FALLBACK should pick one of the three remediations listed in the
[direct-probes ledger § Finding F-FALLBACK](v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md#finding-f-fallback--exact-expected_cli-cross-check-incompatible-with-documented-fallback-chain-merge-blocker-for-flip-recorded-by-pr-46-review),
run it through its own architecture + spec + implementation lifecycle,
and then land the actual flip + post-flip F14 re-execution under
that follow-up's name.

### Finding F-AUTH (Slice-2-inherited structural limitation)

AGY 1.0.2 ships **no** `auth` subcommand. The wrapper's
`agy auth status` heuristic in [`scripts/cli-probe.sh`](../scripts/cli-probe.sh)
and [`scripts/dispatch-family-review.sh`](../scripts/dispatch-family-review.sh)
calls a non-existent subcommand, which AGY interprets as a positional
prompt that drops into interactive mode, fails to open `/dev/tty`,
emits `CLI error: bubbletea: …`, and exits 0. The wrapper's
unauth-pattern grep does not match `bubbletea` / `CLI error` /
`device not configured`, so the auth preflight passes.

**Slice 4 disposition.** The flip does NOT proceed — F-FALLBACK is
the load-bearing blocker recorded above; F-AUTH is a separate
inherited limitation that does not by itself gate the flip. The
**live verdict-shape probe** (P6 in the direct-probes ledger) is
the actual AGY-runtime liveness signal and DID pass, but F-FALLBACK
is unrelated to AGY's runtime behavior — it is a verifier-contract
gap. For the current code path on `main`, the wrapper records
`credential_class: unknown` honestly and restricted dispatches
still fail closed via the existing intent-validation path. The
F-AUTH limitation is recorded for maintainer follow-up:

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
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` (intent should declare `expected_cli: gemini` — the Slice 4 default flip is BLOCKED, so no auto-resolution lives on `main`; the optional AGY substrate path remains available through explicit `expected_cli: agy` for any maintainer who wants to exercise it — provider cardinality unchanged either way) |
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
v1-10-0-antigravity-cli-migration-default-flip: provider_limited_fallback_complete_flip_blocked; strict P3 not certified; default flip BLOCKED (F-FALLBACK); maintainer release actions deferred
```
