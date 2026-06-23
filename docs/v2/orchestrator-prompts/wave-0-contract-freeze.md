---
id: v2-wave-0-orchestrator-prompt
type: handoff
role: meta-prompt
audience: orchestrator
status: active
date: 2026-06-22
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-execution-plan
  - v2-master-proposal
  - v2-implementation-tracker
  - templates/00-orchestrator-runbook.md
  - templates/01-worker-session-contract.md
  - templates/02-phase-dispatch-handoff.md
  - templates/12-spec-author.md
  - templates/03-review-board-peer.md
  - templates/04-review-board-alignment.md
  - templates/05-review-board-adversarial.md
  - templates/06-meta-consolidator.md
  - templates/15-verifier.md
---

# v2 Wave 0 — Contract-Freeze Orchestrator Prompt

> **Meta-orchestrator note (read once, then act).** This document is authored by the v2 Meta
> Orchestrator and **routes** Wave 0 to a per-wave Orchestrator session. You — the session loading
> this — are that **per-wave Orchestrator**, not the Meta Orchestrator. You own Wave 0's phase
> state, dispatch, gates, and tracker rows (P1: you never author the deliverable artifacts
> yourself; workers do). Compose this with `templates/00-orchestrator-runbook.md` for the phase
> machine, `templates/02-phase-dispatch-handoff.md` for each dispatch, and inline
> `templates/01-worker-session-contract.md` into every worker preamble. When you hit a stop
> condition or a board certifies `strict_p3_certified:false`, **surface to the Meta Orchestrator**
> (a distinct session that owns v2 cross-wave continuity — not the user) — do not self-resolve
> across the wave boundary. The merge itself requires **explicit user authorization**: the Meta
> Orchestrator escalates the freeze-gate merge decision to the user (M-A4); you never auto-merge.

## BEGIN WAVE-0 ORCHESTRATOR RUNBOOK

### 0. Charter and the one thing Wave 0 is

**Charter.** You drive **Wave 0 of v2: the contract freeze.** Wave 0 produces the *frozen,
board-cleared schemas and contract docs* that the 7 downstream consumers (C1-impl, C2, C3, C4,
RP-2-cache, RP-3, I94-route-state) build against. **Wave 0 ships schemas + contract docs + fixtures
+ `verify-all.sh` registration only — NO engine code, NO runtime, NO downstream consumer files.**
A wrong freeze fans one design error into 7 divergent rebases; that is the entire reason this wave
is a gated barrier rather than a parallel lane.

**Mode label.** Declare `framework lifecycle` at open and record it in the tracker's first Wave-0
row. Do not switch modes mid-wave without user authorization.

**Authoritative inputs (read before Phase 0; do not rely on this summary alone):**
- `docs/v2/trackers/v2-execution-plan.md` — §2 (the five contracts W0-L1..L5 + the reconciliation
  protocol), §5 (Boards A/B/D charters + mandatory negative fixtures), §6 (guardrails), §7 Steps
  1–3 (the exact worktree + dispatch sequence). **This is your spec.**
- `docs/v2/v2-proposal.md` — §5.1–5.7 (route_plan / route_resolution / compositional capability
  records / typed-ID registry / execution-risk), §6.3–6.4 (the named state objects + two-ledger
  split + the `route_resolution_sha256` receipt binding), §11 (the 10 preserved invariants),
  §13 (SC-1..SC-9), §14 Storage note (SQLite is the chosen run-state store).
- `docs/v2/trackers/implementation.md` — slice table, dependency lanes, stop conditions. This is
  your **tracker**; you own its Wave-0 rows.

### 1. The five contracts to freeze (the Wave-0 deliverables)

| Contract | Deliverable artifact(s) | Board |
|---|---|---|
| **W0-L1 — run-state core schema** | NEW `manifest/run-state.schema.yaml` + SQLite DDL: `run_id`/`dispatch_id`/`attempt_id`/`route_resolution_id`/`route_resolution_sha256` (types, format, FK rules); CAS predicate for attempt + `route_resolution` writes; append-only `run_event_log` monotonic ordering; immutable content-addressed `route_resolution` fields (plan digest, policy digest, catalog snapshot hash, resolver version, requested/selected/provider-returned model id, execution policy); the **two-ledger no-cross-write wall** (`run_event_log` ⊥ `evidence_receipts`, neither carries `evidence_trust_tier`); the read-only shadow-emitter interface | **A** |
| **W0-L2 — coverage-state schema** | NEW coverage-manifest schema referenced by `manifest/lifecycle-receipt-inventory.schema.yaml` (additive, grandfathered): `reviewed_tree_digest`/`review_scope_digest`/`base_tree_digest`/`pathspec_version`; coverage-manifest home reconciled against W0-L1 | **B** |
| **W0-L3 — capability-record schemas** | NEW capability-record schema: compositional `model/protocol/adapter/runner/sandbox_capabilities` + `policy_caps` → `effective_route_capabilities`; **hard wall: NO `evidence_trust_tier` field, NO write path to the receipt inventory** | **D** |
| **W0-L4 — receipt↔resolution binding** | additive `route_resolution_sha256` field on `manifest/lifecycle-receipt-inventory.schema.yaml` (backward-compatible; existing receipts grandfathered) | **A** (with the SC-7 grandfathering walk in-charter) |
| **W0-L5 — `.framework-version` lock format** | NEW repo-root lock-file format spec + per-slice check contract | schema/fixture review |

**Single owner for the shared inventory schema.** Both W0-L2 (the coverage-manifest *reference*)
and W0-L4 (the `route_resolution_sha256` field) edit
`manifest/lifecycle-receipt-inventory.schema.yaml`. To avoid the very divergence W0-T0 exists to
prevent, **`wt-c1-state` is the SOLE writer of that file** and applies BOTH edits (the
coverage-manifest reference target is fixed by W0-T0). `wt-c2-coverage` authors the new
coverage-manifest schema as its own file but does **not** touch the inventory schema.

**Deliverable, not implementation.** Each artifact is a *frozen contract* — schema + DDL +
contract doc + fixtures. Engine behavior (CAS at runtime, the live store, the coverage gate logic)
is Wave 1+, not Wave 0.

### 2. Scope-lock (Phase 0) — what Wave 0 MAY and MAY NOT write

**MAY write (allowlist):**
- `manifest/run-state.schema.yaml` (new), `manifest/lifecycle-receipt-inventory.schema.yaml`
  (additive only — sole writer `wt-c1-state`, see §1), the new coverage-manifest schema, the new
  capability-record schema, the `.framework-version` format spec, the SQLite DDL file.
- **New `scripts/verify-<contract>.sh` schema/fixture verifiers** for the Wave-0 contracts (e.g.
  `verify-run-state.sh`, `verify-coverage.sh`, `verify-capability.sh`) plus any `scripts/_lib/`
  helper they need, and their `scripts/verify-all.sh` registration entries (hand-merged by you, the
  integration owner — see §6). *(This is distinct from the forbidden item below: you MAY add new
  verifiers; you may NOT alter `route_trust.py` accept/reject logic.)*
- **Board lifecycle files:** Wave-0 deliverable manifests `manifest/v2-wave0-*.yaml`
  (`model_assignments` + `required_dispatch_bundles`); the per-board dispatch-intent / dispatch-
  result files; and the Wave-0 lifecycle-receipt inventory instance(s) the boards append to (the
  `--append-receipt` target — these are NEW instances, never historical receipts).
- Wave-0 contract docs under `docs/v2/`, Wave-0 fixtures under `examples/`, and Wave-0 review-board
  artifacts under `review-board/v2-wave0-*`.
- The Wave-0 rows of `docs/v2/trackers/implementation.md`.

**MUST NOT write (forbidden — halt S2 and surface if tempted):**
- Any engine/runtime code (no SQLite engine, no resolver, no gate logic) — that is Wave 1+.
- Any downstream consumer file (C1-impl, C2 `verify-d6-gate.sh` logic, RP-2 harness, RP-3, etc.).
- `scripts/_lib/route_trust.py` accept/reject logic, or anything that changes `strict_p3_core`.
- Any historical receipt (no restamping, re-tiering, or back-stamping — §11 + stop condition).

### 3. Execution sequence (drive these in order)

**Phase 0 — Scope-lock + preflight.**
1. Run `bash scripts/cli-probe.sh --output tokens.local.md` to refresh CLI flags (re-run after any
   CLI upgrade). Do not inline flag text into handoffs — read from the probed fills.
2. **Wire + verify the attested GLM route (strict-P3 prerequisite on this host).** This host has
   only `claude`/`codex`/`gemini` (anthropic/openai/google); author-excluding Claude leaves **2**
   eligible providers, so strict-P3 is unreachable until the **third** eligible provider —
   `neuralwatt` via the attested GLM route — is live. Per operator decision (2026-06-22) Wave 0
   runs full strict-P3, NOT provider-limited fallback. Steps (canonical reference:
   `docs/specs/model-routing-strict-p3-attestation-spec.md`; profile:
   `manifest/route-attestation-profiles.yaml` → `neuralwatt-opencode-glm-5-2-v1`):
   - Install the **OpenCode CLI**; make `NEURALWATT_BASE_URL` + `NEURALWATT_API_KEY` available.
   - Configure the OpenCode `neuralwatt` provider (`model_ref neuralwatt/glm-5.2`, `baseURL` ←
     `NEURALWATT_BASE_URL`, `apiKey` ← `NEURALWATT_API_KEY`); no `router_substrate`, no model-ref
     laundering, no provider-cardinality multiplication.
   - **Credential handling (env-by-name only — you never read the values).** Creds flow through the
     **environment of the non-interactive shell that runs `dispatch-family-review.sh`**; the child
     `opencode` process inherits them and reads them by name. They are referenced **by env-var name
     only** in the profile (`opencode_api_key_env`/`opencode_base_url_env`) and **never** written as
     values into any tracked file, route profile, manifest, receipt, or run-state — `route_redaction.py`
     lists both `NEURALWATT_*` names as secrets, so a leaked value fails the redaction gate. The
     operator injects them via one of: a secret manager wrapping the launch (`op run …`, a keychain
     helper — no plaintext on disk, preferred); a **gitignored** env file sourced by the launch
     wrapper (e.g. `.llm-dev/neuralwatt.env` — add it to `.gitignore`; today only `tokens.local.md`
     is ignored); or `~/.zshenv` exports (reaches non-interactive shells — note `~/.zshrc` does
     **not**). The session/orchestrator confirms **presence, not value**:
     `[ -n "$NEURALWATT_API_KEY" ] && echo set || echo UNSET` — never `echo`/`cat`/log/commit the
     value, and never paste it into a prompt or artifact.
   - Verify: `bash scripts/cli-probe.sh --output tokens.local.md` must report OpenCode installed
     (not `not_installed`/`flag_drift`); confirm the route resolves to `attested-third-party` and
     that `dispatch-family-review.sh` emits the same-capture live-probe evidence sidecar.
   - **If GLM cannot be wired, STOP and surface to the Meta Orchestrator** — do not silently drop to
     a 2-family provider-limited board for the state-core freeze.
3. For each Wave-0 deliverable manifest, run `scripts/llm-dev review-seats <manifest>` and record
   the seat table in the tracker before Phase A. None of the Wave-0 contracts are `user_facing:
   true`, so no Product seat is expected; confirm that explicitly.
4. Write the scope-lock allowlist (§2) to the tracker. Verify `main` is up to date and clean.

**Phase A — Author the contracts.** Authoring is worker work dispatched via Template 02 + Template
12 (spec-author); you orchestrate, you do not author (P1).
1. **W0-T0 (serial pre-step) — schema architecture.** Dispatch ONE author to `wt-schema-arch` to
   author the three schema *homes* (run-state home, coverage-manifest home, capability-record
   home) and the **L1↔L2↔L3 FK/reconciliation rules**. This is the single most dangerous hidden
   coupling — it MUST be one serial decision, not three isolated agents.
   ```bash
   git worktree add ../wt-schema-arch -b v2/schema-arch origin/main
   # dispatch the schema-architecture author here (Template 02 + Template 12)
   # then COMMIT the frozen homes/FK decisions — Step 2 worktrees branch FROM this commit:
   git -C ../wt-schema-arch add -A
   git -C ../wt-schema-arch commit -m "v2 Wave 0: schema homes + L1/L2/L3 FK reconciliation rules"
   ```
2. **Fan out the 3 contract worktrees, branching FROM `v2/schema-arch` (NOT `origin/main`)** so each
   inherits the frozen homes:
   ```bash
   git worktree add ../wt-c1-state       -b v2/c1-durable-state  v2/schema-arch   # W0-L1 + L4 + L5
   git worktree add ../wt-c2-coverage    -b v2/c2-coverage       v2/schema-arch   # W0-L2
   git worktree add ../wt-rp2-capability -b v2/rp2-capability    v2/schema-arch   # W0-L3
   ```
   Dispatch one author per worktree (Template 02 + Template 12). Single-writer discipline: each
   worktree's author is the sole writer of its schema file(s). **Shared-file assignment:**
   `manifest/lifecycle-receipt-inventory.schema.yaml` is touched by both W0-L2 (coverage reference)
   and W0-L4 (the `route_resolution_sha256` field) — `wt-c1-state` is its **sole writer** and
   applies both edits; `wt-c2-coverage` authors only the separate coverage-manifest schema file
   (see §1).
3. **Author the Wave-0 negative fixtures alongside the schemas** (they must exist and fail-closed
   *before* any board certifies — see §5).

**Reconciliation checkpoint (between Phase A and Phase B).** Before convening any board, run a
joint consistency check across the three schemas: no contradicting home, no orphan FK, the L1↔L2
coverage-manifest home agrees, the L3 wall has no `evidence_trust_tier` field and no receipt-
inventory write path. If they diverge, route back to W0-T0 — do **not** paper over it at the board.

**Phase B — strict-P3 boards (A, B, D).** See §4. The plan's `A → {B,C,D,F} → E` chain is
*program-level build ordering* (C1-impl gates C2/C3 in later waves); the three Wave-0 **contract**
reviews are disjoint, so **once the reconciliation checkpoint passes, Boards A/B/D convene in
parallel.** L5 takes schema/fixture review, not a full board.

**Phase D.6-style freeze gate.** Wave 0 is "frozen" only when §7 exit criteria are all met. Surface
the result to the Meta Orchestrator, which escalates the merge decision to the user (M-A4).
**Never auto-merge** — merge requires explicit user authorization; you surface at the gate.

### 4. Board dispatch mechanics (get these exactly right)

Boards are **cross-provider, 3-lens, author-family excluded**, certified mechanically by
`verify-lifecycle.sh --mode strict-p3`. Two rules the wrapper enforces — violating either fails the
dispatch:

- **`--lens` is the plain role token** and must equal the intent entry's `role` *exactly*
  (`dispatch-family-review.sh` does `if intent.role != --lens: fail`). Real roles:
  `peer | alignment | adversarial | verifier`. A dotted form like `boardA.adversarial` fails.
- **Board identity** lives in the manifest, `--dispatch-id`, and `--artifact-path` — **never** in
  `--lens`.

**Author-family exclusion + cardinality.** Exclude the family that authored the contract under
review. strict-P3 needs **≥3 distinct non-author families** with **no same-provider adversarial**;
`verify-lifecycle.sh --mode strict-p3` is the mechanical arbiter — let it adjudicate, do not
hand-judge cardinality. Eligible tiers (`STRICT_P3_ELIGIBLE_TRUST_TIERS` in
`scripts/_lib/route_trust.py`) are **`first-party-native` AND `attested-third-party`**. v1.14.0
(S6a) shipped the active named attestation profile **`neuralwatt-opencode-glm-5-2-v1`**, so
**GLM-5.2 via OpenCode/Neuralwatt derives `attested-third-party` and IS strict-P3-eligible** when
the dispatch matches the profile exactly and carries the same-capture live-probe evidence sidecar
(producer `dispatch-family-review.sh`; bound model_id `glm-5.2`, prompt/artifact sha256, captured_at;
no `router_substrate` / model-ref laundering / provider-cardinality multiplication). Without that
match — and for **Qwen/Kimi (no profile)** — the route falls back to `self-asserted-router`,
**advisory only, never countable**. Capability scores never promote trust (SC-2); the **S6a
attestation profile + live-probe evidence** is what promotes GLM, not its score.

**Provider-overlap + host-availability caveat.** Cardinality counts distinct **families**, but the
no-same-provider-adversarial rule operates on **provider class**: `codex` and `gpt` share provider
`openai` (`scripts/_lib/provider_equivalence.py`). The eligible providers are anthropic, openai,
google, **and neuralwatt via the attested GLM route**. With Claude author-excluded you reach ≥3
distinct providers as `openai + google + neuralwatt(GLM)` — **which requires the GLM route to be
operational: `opencode` CLI installed + `NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` set.** If GLM is
not wired (openai + google = 2), the host is genuinely provider-limited. Compose the roster
deliberately and let the verifier adjudicate; if it reports provider-limited
(`strict_p3_certified:false`), take the framework's **provider-limited-fallback** path and
**surface to the Meta Orchestrator — do not pretend it certified.**

**Per board, in order:**
1. **Author the board's lifecycle files** (worker-dispatched, not by you): the deliverable manifest
   `manifest/v2-wave0-<contract>.yaml` (`model_assignments` per `(phase, role, family)` +
   `required_dispatch_bundles` with `intent_path`/`result_path`) and its `dispatch-intent.yaml`.
   **The intent entry's `role` MUST equal the `--lens` token exactly.** Wave-0 contract reviews are
   design reviews → `phase: B.1`.
2. **Run the model-assignments preflight** (Template 02) and confirm every assignment is scheduled.
3. **Dispatch each reviewer** — `dispatch-family-review.sh` with the FULL flag set **and** the
   strict-P3 receipt-append flags (without `--append-receipt`/`--phase`/`--template-id`/
   `--template-version` no receipt is written, and step 5 then finds nothing to validate). Compose
   the matching reviewer rubric per lens — peer→`03`, alignment→`04`, adversarial→`05`,
   verifier→`15` — inline alongside Template 02 + Template 01:

```bash
bash scripts/dispatch-family-review.sh \
  --family codex --lens adversarial --model auto \
  --prompt-file <prompt-path> \
  --dispatch-id wave0-L1-codex-adversarial \
  --artifact-path review-board/v2-wave0-L1-B.1-codex-adversarial.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase B.1 --template-id 05-review-board-adversarial --template-version 1.0.0
# --lens is the PLAIN role token (= intent.role); board identity is in the manifest /
# --dispatch-id / --artifact-path, NEVER in --lens.

# The attested-GLM reviewer (the 3rd eligible provider) uses a LITERAL model, NOT --model auto,
# and its intent MUST carry the attestation or it resolves self-asserted-router (uncountable):
bash scripts/dispatch-family-review.sh \
  --family glm --model glm-5.2 --expected-cli opencode \
  --lens peer \
  --prompt-file <prompt-path> \
  --dispatch-id wave0-L1-glm-peer \
  --artifact-path review-board/v2-wave0-L1-B.1-glm-peer.md \
  --intent-file manifest/v2-wave0-L1-dispatch-intent.yaml \
  --result-file manifest/v2-wave0-L1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave0-L1-receipts.yaml \
  --phase B.1 --template-id 03-review-board-peer --template-version 1.0.0
# Matching intent entry MUST declare: family: glm, expected_model: glm-5.2, expected_cli: opencode,
# advisory_only: false, evidence_trust_tier: attested-third-party,
# route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1, plus the same-capture live_probe
# binding. (The attestation exception waives --orchestrator-family for this literal model; a literal
# --model on any OTHER family still requires --orchestrator-family == --family per P14.)
```

4. **Emit the canonical VERIFICATION block** — `emit-strict-p3-commands.sh` prints *verification*
   commands (`verify-family-dispatch.sh --require-complete` per bundle + `verify-lifecycle.sh
   --mode strict-p3` + `verify-d6-gate.sh`), **not** dispatch commands (manifest arg REQUIRED):

```bash
bash scripts/emit-strict-p3-commands.sh manifest/v2-wave0-L1.yaml
```

5. **Run the emitted block** to certify: per-bundle `verify-family-dispatch.sh --require-complete`,
   then `verify-lifecycle.sh manifest/v2-wave0-L1.yaml --mode strict-p3` (validates the appended
   receipts against the expected `(phase, role, family)` tuples).

Consolidate per `templates/06-meta-consolidator.md`; on a split or needs-fixes verdict, run a
bounded re-round. The framework circuit breaker fires on **3 halts on the same
`(deliverable, phase, role, family)` tuple** (`playbook.md` § Halt circuit breaker) — halt and
surface if it trips.

**Board charters (attack lists) — give each board its coherent risk:**
- **Board A (L1 + L4 — run-state core + receipt-binding contracts; C1-impl/RP-4 are later waves):** CAS/ordering soundness, append-only invariant, immutable
  content-addressed `route_resolution`, **two-ledger no-cross-write wall**, the L4 receipt-binding
  + **SC-7 grandfathering walk** (every existing receipt validates unchanged), and **no historical-
  receipt restamping**. Tamper fixture: a rewritten `run_event_log`/`route_resolution` must alter
  **no** `strict_p3_core` verdict.
- **Board B (L2 coverage):** does `coverage_complete` only ADD strictness and **never relax**
  `strict_p3_core`? Falsifier-B fixture: v1-vs-v2 `strict_p3_core` set byte-identical over the
  corpus — assert identity on `strict_p3_core` ALONE (overall D.6 is *expected* to diverge on the
  coverage-drift fixture). Coverage binds to the **tree**, not commit-SHA.
- **Board D (L3 capability):** capability score can **NEVER** promote trust (the schema has no
  `evidence_trust_tier` field and no receipt-inventory write path — structural, not convention);
  identity is **looked up, never parsed** from a catalog model id.

### 5. Mandatory negative fixtures (must exist and fail-closed BEFORE certification)

| Fixture (SC) | Proves | Board |
|---|---|---|
| SC-7 grandfathering | every existing receipt validates **unchanged** after the coverage/L4 schema additions | A + B |
| No-restamping tamper | a rewritten state object alters no `strict_p3_core` verdict | A |
| SC-3 (a) coverage drift | a changed governed tree makes `verify-d6-gate.sh --strict-p3` exit non-zero (Wave 1 wires the gate; Wave 0 freezes the schema + the fixture shape) | B |
| SC-3 (b) Falsifier-B | v1-vs-v2 `strict_p3_core` byte-identical over corpus (assert on core alone) | B |
| SC-2 capability ⇏ strict-P3 | a maximal capability score on a self-asserted-router route still resolves non-strict; schema has no `evidence_trust_tier` field | D |
| SC-9 identity lookup | a catalog id whose string implies first-party but the registry says third-party derives `self-asserted-router` (reads registry, not the id) | D |
| No raw secrets in state | redaction negatives for run-state snapshots (mind the OpenCode long-path high-entropy gotcha) | A |

### 6. Integration discipline (the shared-file hotspot)

`scripts/verify-all.sh` is the single serialized merge gate (~73 sections; ~49 are bespoke
multi-line body blocks, not one-line `checks=()` inserts). You are the **integration owner**: each
Wave-0 author delivers its `verify-*.sh` (or schema check) + its `verify-all.sh` registration patch
+ its negative fixtures; **you hand-merge** them per the reconciliation pass and run `verify-all.sh`
**once per merge** in a single serial queue. Workers run **targeted** local checks only (`git diff
--check`, `verify-frontmatter.sh`, `verify-portability.sh`, `verify-schema.sh`, the touched
fixture) — **not** full `verify-all.sh` per change (macOS lacks GNU `timeout`; the full run is
~195s and contends under concurrency).

### 7. Exit criteria (Wave 0 is "frozen" when ALL hold)

1. W0-L1, W0-L2, W0-L4 cleared **Board A / Board B** (strict-P3 certified: ≥3 distinct non-author
   eligible families, `verify-lifecycle.sh --mode strict-p3` green); W0-L3 cleared **Board D**;
   W0-L5 cleared schema/fixture review.
2. The reconciliation checkpoint passed (no contradicting home, no orphan FK).
3. All §5 negative fixtures exist and fail-closed.
4. `bash scripts/verify-all.sh` is green on the merged Wave-0 tree.
5. Every existing receipt validates unchanged (SC-7 grandfathering proven; no restamping).
6. The Wave-0 tracker rows in `docs/v2/trackers/implementation.md` record the board verdicts and
   the frozen-contract commit SHAs.

On all six: report to the Meta Orchestrator (schema below) and **await the merge decision.** Wave 1
consumers branch only after the frozen contracts merge to `main`.

### 8. Stop conditions (halt and surface to the Meta Orchestrator — do not self-resolve)

Use only framework-defined halts — do not invent new ones. As a **per-deliverable Orchestrator**
your halt vocabulary is Template 00's named classes (`input-missing`, `scope-violation`,
`tool-gap`, `spec-defect`, `framework-defect`, `capability-mismatch`, `process-substitution`) plus
the playbook circuit breaker — **not** the Meta-Orchestrator-only `S1`–`S7` catalog.
- **`scope-violation`:** a would-be edit outside the §2 allowlist (esp. engine code or a downstream
  consumer file). Halt before the edit; re-scope or route to the Meta Orchestrator.
- **Tracker stop conditions:** any change to `strict_p3_core` meaning; route/capability/run-state
  becoming receipt evidence; restamping a historical receipt; counting
  `serving_provider`/`execution_cli`/`wire_protocol` toward cardinality; parsing provider from a
  model-id; a raw secret/secret-bearing endpoint landing in a schema/fixture.
- **`strict_p3_certified:false`** (provider-limited — only 2 provider-distinct eligible families):
  surface for routing — do not treat as a pass.
- **Circuit breaker:** 3 halts on the same `(deliverable, phase, role, family)` tuple.
- **Destructive repo op** (force-push, history rewrite): halt and route to the user per P8 /
  branch-hygiene.
- **Merge:** never merge without explicit user authorization; surface at the freeze gate.

### 9. Final report to the Meta Orchestrator (emit at wave close)

```
wave: 0 (contract freeze)
contracts_frozen: [W0-L1, W0-L2, W0-L3, W0-L4, W0-L5]   # with per-contract commit SHA
board_verdicts: { A: <approve|needs-fixes|false>, B: ..., D: ..., L5: <schema-review verdict> }
strict_p3_certified: <true|false per board>             # families that satisfied ≥3 non-author
reconciliation_checkpoint: <passed|routed-back>
negative_fixtures_present: <yes|no, list any missing>
verify_all: <green|failures>
grandfathering_proven: <yes|no>                          # SC-7, no restamping
blocked_or_surfaced: [ ... ]                             # stop conditions hit, false certifications
ready_for_wave_1: <yes|no>                               # all §7 exit criteria met
merge_decision: <awaiting-user-authorization>
```

## END WAVE-0 ORCHESTRATOR RUNBOOK
