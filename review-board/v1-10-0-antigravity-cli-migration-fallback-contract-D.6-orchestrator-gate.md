---
id: v1-10-0-antigravity-cli-migration-fallback-contract-D.6-orchestrator-gate
deliverable_id: v1-10-0-antigravity-cli-migration-fallback-contract
phase: D.6
role: final-approval
author_family: claude
status: completed
certification_statement: provider_limited_fallback_complete
strict_p3_certified: false
default_flip_performed: true
default_flip_blocker_closed: F-FALLBACK
captured_at: 2026-05-25T03:15:00Z
defers_to_maintainer:
  - D.2-codex-peer-dispatch
  - D.2-codex-alignment-dispatch
  - D.2-codex-adversarial-dispatch
  - D.3-canonical-consolidation
  - D.5-gemini-verifier-dispatch
  - git-commit
  - git-tag
  - git-push
  - GitHub-PR
  - GitHub-merge
  - GitHub-release
  - Issue-closure
  - Optional-AGY-1-1-x-auth-subcommand-reprobing-when-available (F-AUTH; inherited from Slice 4)
---

# D.6 Final-Approval Gate — v1.10.0 AGY CLI Migration Fallback Contract (Slice 5)

## Certification statement

**`provider_limited_fallback_complete`** for Slice 5 of
v1-10-0-antigravity-cli-migration.

The Slice 5 implementation session is a single Claude session; the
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

Strict-P3 is **NOT** certified for Slice 5.

## Default-flip outcome

The Slice 5 default flip is **PERFORMED**. Finding F-FALLBACK
(carried from PR #46 Slice 4 readiness audit) is **CLOSED** by the
narrow AGY → Gemini intent fallback contract introduced in this
slice, documented in
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](../docs/specs/v1.10.0-agy-fallback-contract-spec.md).

| Mechanism | Status | Evidence |
|-----------|--------|----------|
| Wrapper default-flip derivation | landed | `scripts/dispatch-family-review.sh` — `--family gemini` without `--expected-cli` derives preferred `expected_cli: agy` via the new `elif [[ "$family" == "gemini" ]]` branch |
| Intent fallback policy parser | landed | `scripts/dispatch-family-review.sh` — `intent_fallback_policy_json` pre-read + shape-validation block; `check_fallback_policy_permits` helper |
| `switch_to_gemini_fallback` helper | landed | `scripts/dispatch-family-review.sh` — helper re-resolves Gemini, validates stem, populates 5 Slice 5 result fields |
| AGY-failure halt sites route through helper | landed | 5 halt sites (AGY-binary-missing + 2 flag-drift + 2 auth-broken) call helper before halting |
| Kill-switch handler routes through helper | landed | Kill-switch handler at the rewritten block consults `check_fallback_policy_permits` for `agy-disabled` |
| Result-write emits 5 Slice 5 fields | landed | `scripts/dispatch-family-review.sh` — conditional emit block after `agy_fatal_class` |
| Verifier conditional accept | landed | `scripts/verify-family-dispatch.sh` — exact-check at line 2091-2092 wrapped in conditional branch; 5 predicates for fallback receipts |
| Verifier forged-fallback rejection | landed | `result.fallback_policy_applied=true but intent declares no execution_cli_fallback policy` diagnostic |
| Verifier scope-creep guards | landed | `ALLOWED_FALLBACK_CLIS = {gemini}`, `ALLOWED_FALLBACK_REASON_CODES` closed enum; `parse_execution_cli_fallback_policy` helper rejects scope-creep at parse time |
| Schema additive `execution_cli_fallback_supported` | landed | `manifest/deliverable-manifest.schema.yaml` per-execution-CLI subschema |
| Spec amendments (dispatch / capability / architecture) | landed | dispatch spec §7a; capability spec §3a; architecture §4, §10, §11 |
| Template-02 Slice 5 subsection | landed | replaces Slice 4 BLOCKED subsection |
| Tokens.md scrub | landed | `<CLI_AGY?>` and `<CLI_AGY_DISABLE?>` BLOCKED phrases removed |
| F18–F25 fixtures + F4/F14/F17 reframes | landed | 8 new fixtures + 3 reframed + README inventory updated |
| Substrate fixture runner extension | landed | F19 × 2 modes, F21 kill-switch, invalid-policy — all PASS end-to-end |

## Implementation obligations — outcome

The source implementation orchestrator prompt lists obligations
through Phase E. All are complete under provider-limited fallback:

| Obligation | Surface | Status |
|------------|---------|--------|
| A. Schema + spec + tokens + example manifests | manifest schema, 3 spec files, architecture, tokens.md, 2 example manifests | **complete** — additive field on AGY substrate; new spec file; amendments to dispatch + capability + architecture; tokens scrub; example manifests updated |
| B. Wrapper + verifier + probe + template | dispatch-family-review.sh, verify-family-dispatch.sh, cli-probe.sh, templates/02-phase-dispatch-handoff.md | **complete** — helper-based fallback codepath; conditional verifier accept; BLOCKED markers scrubbed; template reframed |
| C. Fixtures F18–F25 + F4/F14/F17 reframes | 8 new fixtures, 3 reframed, README updated, runner extended | **complete** — fixtures structurally documented; runner exercises F19/F21/invalid-policy with end-to-end PASS |
| D. Lifecycle artifacts | manifest, tracker, D.2 × 3 stubs, D.3 stub, D.5 stub, D.6 gate, retro | **complete** (this gate is part of the obligation) |
| E. Release docs + Phase E log | ROADMAP, CHANGELOG, README, Ontos log under `docs/logs/` | **complete** at validation phase |

## Hard-invariant attestation

| Invariant | Verification |
|-----------|--------------|
| No `family: agy` in active scope | `RG-v1.10.0-fc-5` regression guard passes (0 ACTIVE hits in Slice 5 surface; negative-prose hits excluded) |
| No `cli_capability_matrix.agy` | not introduced; schema `propertyNames.not.const: "agy"` guard at `manifest/deliverable-manifest.schema.yaml:601-603` unchanged |
| Gemini CLI not removed | "legacy fallback" / "explicit override" wording preserved in tokens.md, templates/02, ROADMAP, CHANGELOG, README |
| AGY + Gemini CLI = one google/gemini provider slot | unchanged; verifier predicate `is_gemini_via_agy_substrate` in `scripts/verify-family-dispatch.sh` is extended with Slice 5 conditional accept but cardinality semantics are preserved |
| No silent result mismatch | Slice 5 conditional accept fires ONLY when `intent.execution_cli_fallback` is present AND `result.fallback_policy_applied: true`; no-policy intents preserve pre-Slice-5 exact-check bit-for-bit |
| Active model_restrictions still fail closed under fallback | snapshot keyed on intent's `expected_cli` (= `agy` under fallback); snapshot recompute at `scripts/verify-family-dispatch.sh:2143-2187` unchanged; F25 fixture exercises laundering guard |
| Kill switch authoritative | `LLM_DEV_AGY_DISABLE=1` routes through `agy-disabled` reason code only when intent policy permits it; otherwise halts `expected-cli-unavailable` |
| AGY plugin output / inventory / overlay artifacts remain non-evidence | Slice 3 boundary preserved; `scripts/generate-overlays.sh` and `docs/runtime-overlay-architecture.md` untouched |

## Forbidden-path attestation

`G-scope-1` (manifest gate prerequisite) verifies that no edits land
in any of:

- `scripts/verify-all.sh`
- `scripts/generate-overlays.sh`
- `scripts/llm-dev`
- `docs/runtime-overlay-architecture.md`
- `framework.md`
- `docs/v1.10.0-antigravity-cli-migration-proposal.md`

This protects Slice 1 (probe-schema, PR #43), Slice 3 (runtime
overlay, PR #45), the proposal-body wayfinding rule, and the
framework doctrine layer. Issue #47 (post-merge reconciliation
feature request) remains out of scope.

## Findings (carried from Slice 4 + Slice 5 additions)

### Finding F-FALLBACK — CLOSED

**Resolution.** Closed by the narrow AGY → Gemini intent fallback
contract introduced in this slice. See
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](../docs/specs/v1.10.0-agy-fallback-contract-spec.md).
The Slice 4 retro pre-vetted three remediation options
(`docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md`
§5); Slice 5 picked option 1 (new intent field) per the orchestrator
prompt §3.

### Finding F-AUTH — Carried (not load-bearing for Slice 5)

AGY 1.0.x has no `auth` subcommand; the wrapper's `agy auth status`
heuristic in `scripts/cli-probe.sh` and `scripts/dispatch-family-review.sh`
calls a non-existent subcommand. Per the orchestrator prompt §"Operating
Rules", F-AUTH is NOT the load-bearing blocker for this slice. Slice 5
does NOT extend the auth heuristic; the finding is recorded for the
maintainer to resolve when AGY 1.1.x ships or when an extension to
the unauth-pattern grep is prioritized.

### Findings F-MODEL, F-TRAILING — Carried

Same disposition as Slice 4. Slice 5 does not change AGY's runtime
behavior; these findings persist as recorded.

## Deferred dispatch (maintainer-owned)

| Item | Owner | Closure command (when multi-CLI environment available) |
|------|-------|--------------------------------------------------------|
| D.2 codex peer | maintainer | `bash scripts/dispatch-family-review.sh --deliverable v1-10-0-antigravity-cli-migration-fallback-contract --phase D.2 --role peer --family codex` |
| D.2 codex alignment | maintainer | `... --role alignment --family codex` |
| D.2 codex adversarial | maintainer | `... --role adversarial --family codex` |
| D.3 canonical consolidation | maintainer | `... --phase D.3 --role meta-consolidator --family claude` |
| D.5 gemini verifier | maintainer | `... --phase D.5 --role verifier --family gemini` |
| Optional AGY 1.1.x auth reprobing | maintainer (when AGY 1.1.x ships) | Re-derive the `agy auth status` heuristic per F-AUTH retro recommendation |

## Validation

Run before merge (per orchestrator prompt §9):

```bash
bash -n scripts/dispatch-family-review.sh
bash -n scripts/verify-family-dispatch.sh
bash -n scripts/cli-probe.sh
bash scripts/verify-schema.sh
bash scripts/verify-frontmatter.sh
bash scripts/verify-family-dispatch.sh --allow-pending
check-jsonschema --schemafile manifest/deliverable-manifest.schema.yaml manifest/v1-10-0-antigravity-cli-migration-fallback-contract.yaml
python3 examples/v1_10_0-agy-substrate-fixture.py
bash scripts/verify-all.sh
git diff --check
```

Invariant scans:

```bash
rg -n '^family: agy\b|cli_capability_matrix[.]agy' \
  manifest docs examples review-board templates scripts README.md CHANGELOG.md ROADMAP.md

git diff --name-only main...HEAD -- \
  scripts/generate-overlays.sh \
  scripts/llm-dev \
  docs/runtime-overlay-architecture.md
```

First scan: only intentional negative/invariant prose returned.
Second scan: empty.

Ontos closeout:

```bash
ontos map --sync-agents
ontos log --event-type chore --source codex --title "v1-10-0-antigravity-cli-migration-fallback-contract" --auto
bash scripts/verify-frontmatter.sh
bash scripts/verify-all.sh
git diff --check
```

Recorded in the Phase E log under `docs/logs/`.

## Maintainer release actions

Per the source handoff Release Policy, all release actions are
maintainer-deferred unless explicitly authorized. This slice ends
with changes staged in the working tree of
`codex/v1-10-0-agy-fallback-contract`:

| Action | Status |
|--------|--------|
| git commit | deferred — maintainer |
| git tag | deferred — maintainer |
| git push | deferred — maintainer |
| GitHub PR / merge | deferred — maintainer |
| GitHub release | deferred — maintainer |
| Issue closure (#47 untouched) | deferred — maintainer |

## Final status string

```
v1-10-0-antigravity-cli-migration-fallback-contract: provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred
```
