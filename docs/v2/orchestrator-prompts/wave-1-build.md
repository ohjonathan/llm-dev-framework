---
id: v2-wave-1-orchestrator-prompt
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
  - v2-wave-0-orchestrator-prompt
  - templates/00-orchestrator-runbook.md
  - templates/01-worker-session-contract.md
  - templates/02-phase-dispatch-handoff.md
  - templates/13-implementation-author.md
  - templates/14-fix-summary.md
  - templates/03-review-board-peer.md
  - templates/04-review-board-alignment.md
  - templates/05-review-board-adversarial.md
  - templates/06-meta-consolidator.md
  - templates/15-verifier.md
  - templates/07-final-approval-gate.md
---

# v2 Wave 1 — Build-Against-Frozen-Contracts Orchestrator Prompt

> **Meta-orchestrator note (read once, then act).** Authored by the v2 Meta Orchestrator; routes
> Wave 1 to a per-wave Orchestrator session. You are that **per-wave Orchestrator**, not the Meta
> Orchestrator (P1: you dispatch + integrate + gate; workers author). Compose with
> `templates/00-orchestrator-runbook.md` (phase machine), `templates/02-phase-dispatch-handoff.md`
> (each dispatch), inlining `templates/01-worker-session-contract.md`. Authoring uses Template 13
> (implementation-author) and 14 (D.4 fix-summary); review boards use 03/04/05 (D.2) + 15 (D.5),
> consolidated with 06; each board slice then closes a **D.6 final-approval gate (Template 07 +
> `scripts/verify-d6-gate.sh`)** before integration merge. Surface stop conditions and any
> `strict_p3_certified:false` to the Meta Orchestrator; **never auto-merge** — the Meta Orchestrator
> escalates merge to the user.
>
> **Authored-now / launched-after:** field-level references to the W0-L1/L2/L3 schemas below are
> from the plan, not the final merged schemas. Before launch, the Meta Orchestrator does a
> reconciliation pass against the actual frozen contracts; flag any drift you spot.

## BEGIN WAVE-1 ORCHESTRATOR RUNBOOK

### 0. Charter and the hard prerequisite

**Charter.** You drive **Wave 1 of v2: build against the frozen contracts.** Eight teams implement,
in parallel worktrees, against the Wave-0-frozen run-state / coverage / capability schemas. Unlike
Wave 0 (which froze contracts and forbade engine code), **Wave 1 writes implementation code** —
each slice within its own per-team scope-lock. Mode label: `framework lifecycle`.

**HARD PREREQUISITE — do not start until ALL hold (verify first, halt if not):**
1. Wave 0's five contracts are **board-cleared AND merged to `main`** (`git log origin/main` shows
   the W0-L1/L2/L3/L4/L5 freeze commits). Wave 1 builds against merged interfaces, not a branch.
2. **Every reused W0 worktree carries the FULL merged contract set, not just its own slice's.** A
   reused worktree (wt-c1-state on `v2/c1-durable-state`, wt-c2-coverage on `v2/c2-coverage`,
   wt-rp2-capability on `v2/rp2-capability`) was branched from `v2/schema-arch` and holds **only its
   own** W0 contract — so C2 (needs L1+L2) and RP-2 (needs L3 + reads the others) would build against
   a stale tree missing L1/L2/L3. Before dispatch, in **each** reused worktree: `git fetch origin`,
   then rebase/merge its branch onto the post-Wave-0 `origin/main`, and **assert
   `git merge-base --is-ancestor origin/main HEAD` succeeds** (all merged contracts present). A bare
   `git merge-base HEAD origin/main` does NOT prove this — it only finds a common ancestor. Halt any
   worktree that fails the `--is-ancestor` check.
3. **Provider posture (hybrid unblock — see §3 Phase U).** At Wave-1 START only `codex` is eligible
   (#107 blocks gemini/AGY; #108 blocks attested-GLM). **This is EXPECTED — do NOT halt.** §3
   **Phase U** restores the other two families early (I92 → gemini-via-AGY; #108-fix → attested-GLM;
   #109-fix → runnable `verify-all`). Run any board that needs ≥3 families **after** Phase U; if a
   provider is still down afterward, run that board **recommendation-only** and surface — never fake
   strict-P3. Confirm `opencode` + `NEURALWATT_*` are wired now (the cred setup) so attested-GLM can
   come up the moment #108 lands.
4. `git merge-base --is-ancestor origin/main HEAD` verified on the control checkout too (concurrent
   sessions can reposition branches).

**Authoritative inputs (read before dispatching):** `docs/v2/trackers/v2-execution-plan.md` §3
(Wave 1 team table + split discipline), §4 (time model), §5 (boards + negative fixtures), §6
(guardrails); `docs/v2/v2-proposal.md` §11 (invariants), §13 (SC-1..SC-9); the merged W0 schemas;
`docs/v2/orchestrator-prompts/wave-0-contract-freeze.md` §4/§8 (board mechanics + halt vocab —
reused verbatim below, adapted to D.2/D.5).

### 1. The eight teams

| Team | Slice | Worktree / branch | Sole-writer file(s) | Review |
|---|---|---|---|---|
| **T1** | **V2-C1 impl** — SQLite run-state store: run ids, append-only `run_event_log`, CAS/ordering, immutable content-addressed `route_resolution`, shadow-emitter scaffolding (read-only) | `wt-c1-state` (continues from W0) | the run-state store impl (per W0-L1 home) + SQLite DDL + `manifest/run-state.schema.yaml` | **Board A** (D.2+D.5) |
| **T2** | **V2-C2** — D.6 coverage binding (#86): additive `coverage_complete` gate against frozen W0-L1+W0-L2; **does NOT touch the live engine** | `wt-c2-coverage` (continues from W0) | `scripts/verify-d6-gate.sh` (additive only) | **Board B** (D.2+D.5) |
| **T3** | **V2-RP-1b** — first-run setup UX + non-interactive installer → `.llm-dev/routes.yaml` | `wt-rp1b-setup` / `v2/rp1b-setup` (from main) | `scripts/install-adopter.sh` setup path; route-profile fixtures | **light** + pre-committed scope assertion |
| **T4** | **V2-I92** — stdin detachment: uniform `</dev/null` on external-CLI branches not delivering the prompt via stdin | `wt-i92-stdin` / `v2/i92-stdin` (from main) | `scripts/dispatch-family-review.sh` | **Board C** (dispatch behavior) |
| **T5** | **V2-I91** — comment-aware / AST parser layered on `grep-code-only.sh` | `wt-i91-parser` / `v2/i91-parser` (from main) | `scripts/grep-code-only.sh` + `scripts/verify-grep-gates.sh` | **Board F** (verifier behavior) |
| **T6** | **V2-I90** `retro_shaped` artifact class **then** **V2-I66** signed-provenance RFC (sequential, disjoint files) | `wt-i90-i66` / `v2/i90-retro` (from main) | `scripts/_lib/verdict_shape.py` (I90); `docs/v2/` RFC (I66) | I90 = **light** + reviewer + smuggling fixture; I66 = **docs** |
| **T7′** | **V2-RP-2 W0-L3 conformance** (RE-SCOPED — the probe half is already shipped). The role-shaped probes + recommendations + SC-2/SC-9 firewall fixtures **already shipped in PR #113** (`scripts/model-capability-assess.py`), but that harness emits a **flat shape (`schema_version:1`/`recommendations`/`probes`) that does NOT conform to the frozen W0-L3 `capability-record.schema.yaml`** — a schema fork (see the D1 callout below). T7′ = **adapt the harness to emit/validate W0-L3-conformant `effective_route_capabilities`** (the flat `recommendations[]` becomes a derived view), add a harness→W0-L3 **conformance check** to `scripts/verify-capability.sh`, and have **Board D re-assert SC-2/SC-9 on the LIVE harness output** (today only the schema file is checked). **No cache write path** (Wave 2). | `wt-rp2-capability` (reused) | `scripts/model-capability-assess.py` (W0-L3 adapter) + `scripts/verify-capability.sh` (conformance check) | **Board D** (D.2+D.5) |
| **T8** | **V2-RP-4 profile-hygiene** — route-profile secret-hygiene half (deps RP-1a only; cache/run-state hygiene is Wave 2) | `wt-rp4-hygiene` / `v2/rp4-hygiene` (from main) | `scripts/_lib/route_redaction.py` + route-profile redaction fixtures | **Board D** (profile redaction / secret-hygiene) |

**Split discipline (do NOT exceed):** T7′ is the RP-2 **W0-L3 conformance/adapter only** — do NOT
re-author the probes (#113 shipped them) and do NOT add the cache *write path* (Wave 2). T8 is RP-4
**profile-hygiene only** — cache/run-state hygiene is Wave 2. I94 (template + route-state) is **not**
in Wave 1. Starting an engine-consuming half here is a scope-violation halt.

> **D1 — Canonical capability record (operator decision 2026-06-26).** Two capability-record shapes
> exist on `main`: the frozen **W0-L3** `manifest/capability-record.schema.yaml` (Board D Concur 3/3)
> and the **flat** output of the merged harness (#113). **W0-L3 is canonical** — it cleared the only
> clean Wave-0 board and is frozen; the harness gets an adapter (T7′), the flat shape becomes a
> derived view. Do NOT re-open the W0-L3 contract to match the harness. Recorded in
> `docs/v2/trackers/implementation.md`.
>
> **Out of Wave-1 scope:** **RPUX-2a** (`docs/v2/trackers/rpux-2-orchestrator-bakeoff-and-route-control.md`,
> proposed) is a **post-RP-3** route-control item (≈ V2-RP-5), not a Wave-1 slice — it overlaps the
> RP-3 resolver FSM and must be reconciled against the §6.5 "three separate mechanisms / no merged
> FSM" rule before acceptance. Do not pull it into Wave 1.

### 2. Per-team scope-lock (Phase 0)

Engine/impl code **is** in scope in Wave 1 — but **per slice**, single-writer. Each team writes only
its sole-writer file(s) above + its own fixtures + its own `verify-all.sh` registration patch
(delivered to you for hand-merge, §6). **Phase-U scope-adds:** the #108 fix is RP-4's existing
`scripts/_lib/route_redaction.py`; the #109 fix adds **`scripts/cli-probe.sh`** (the `agy auth
status` `timeout` wrapper) as a single-writer Phase-U file — narrow, framework-defect-only, not a
contract change. **Forbidden for every team (halt `scope-violation`):**
- `scripts/_lib/route_trust.py` accept/reject logic, or anything that changes `strict_p3_core`
  accept/reject meaning (Falsifier B). RP-4 touches `route_redaction.py`, **never** `route_trust.py`.
- Any historical receipt (no restamp/re-tier/back-stamp).
- Another team's sole-writer file. Cross-team edits route through you.
- `manifest/route-profile.schema.yaml` (frozen, PR #103) — RP-1b validates against it, never edits.

### 3. Execution model — PIPELINE, not barrier

**Phase U — Early provider unblock (do this FIRST; it converts the strict-P3 bottleneck into a
Wave-1 win).** Per the operator decision (2026-06-23, hybrid path): #107/#108/#109 currently cap
every board at recommendation-only (only `codex` is eligible on this host). Three unblock fixes
**are Wave-1 work** — land + merge them FIRST, re-probe, and the rest of Wave 1's boards (plus the
deferred Wave-0 L1/L2 re-adjudication) can then run **real ≥3-family strict-P3**:
- **U1 — I92 (T4):** the `</dev/null` stdin-detachment fix removes the AGY hang (#107's F-B half) →
  **gemini-via-AGY (google)** becomes usable for verdict-shaped dispatch. (gemini-direct auth stays
  dead per #107 F-A — AGY is the route.)
- **U2 — #108 redaction fix (RP-4 / T8, sole writer of `scripts/_lib/route_redaction.py`):** stop
  false-flagging long file-paths + git SHAs in attested-GLM review *content* as secrets →
  **attested `glm` (neuralwatt)** evidence passes the redaction gate. Keep the wall intact for real
  secrets — ship a negative fixture proving a genuine key/token still redacts.
- **U3 — #109 cli-probe timeout (scope-add: `scripts/cli-probe.sh`):** wrap the `agy auth status`
  call in a `timeout` so it can't hang → **`verify-all.sh` is runnable to completion again** (lifts
  the F-D caveat the Wave-0 freeze carried).

Each is a framework-defect fix — give it its own small review and **close its issue** (#107/#108/
#109). **After U1–U3 merge, re-probe:** `bash scripts/cli-probe.sh --output tokens.local.md` + a
gemini-via-AGY probe + an attested-GLM probe. If `codex` + `gemini` + attested-`glm` = **≥3 eligible
families** is restored → run all remaining Wave-1 boards as **real strict-P3**, and schedule the
**Wave-0 L1/L2 strict-P3 re-adjudication** (gate #3) now that its #107/#108 prerequisite is
discharged. If a provider is still down → run the affected boards **recommendation-only** and
**surface to the Meta Orchestrator** — never fake strict-P3.

**Execution handles.** Wave 1 follows the v2 rule: docs remain canonical; GitHub issues are
execution handles. Before dispatching any Phase-U fix or Wave-1 slice, record in
`docs/v2/trackers/implementation.md` either the GitHub issue/PR handle or an explicit "no issue
needed" note. The handle is an agent-facing work packet only; the tracker, proposal, manifest,
review artifacts, and receipts define scope and certification truth. If issue prose disagrees with
the tracker, correct the issue before dispatch. Do not close the issue until the slice's required
review/D.6/validation evidence and tracker update are complete.

Per `v2-execution-plan.md` §3/§4, slices verify as soon as ready — do **not** hold a finished slice
waiting for the others. Each slice flows independently:
**scope-lock → Phase C author (Template 13) → D.2 review (03/04/05) + D.5 verify (15) → D.4
fix-summary (Template 14) if needed → D.6 final-approval gate (Template 07; `verify-d6-gate.sh` over
the slice's final-approval artifact) → integration merge (§6).** Light-track slices (RP-1b, I90,
I66) take a lighter **review** closure (no full strict-P3 board) but **still clear the D.6
final-approval gate** before merge — light review replaces the *board*, **never** the structural
D.6 gate. Docs/config slices satisfy D.6 with the appropriate evidence classes (`file-exists`,
`grep-empty`, `grep-match`, `command-exit-0`), not `test-pass`.

- **Spine vs lanes.** Only **C1-impl (T1 → Board A)** is on the critical spine (C3/C4 in later waves
  consume the *live* store). C2 and the six lanes (RP-1b, I92, I91, I90/I66, RP-2-probe,
  RP-4-profile-hygiene) are off the spine and pipeline in parallel.
- **Spawn the 8 author-workers concurrently**, each in its worktree (Template 02 + 13). As each
  returns, convene its board. The light-track slices (RP-1b, I90, I66) skip the strict-P3 board.
- **C1-impl is the long pole** — start it first and keep it moving; the lanes will finish around it.

### 4. Board dispatch mechanics (D.2 review + D.5 verify)

Boards are **cross-provider, 3-lens, author-family excluded**, certified mechanically by
`verify-lifecycle.sh --mode strict-p3`. Two wrapper-enforced rules:
- `--lens` is the **plain role token** (`peer|alignment|adversarial|verifier`) and must equal the
  intent entry's `role` exactly. Board identity lives in the manifest / `--dispatch-id` /
  `--artifact-path`, never in `--lens`.
- A strict-P3 receipt is written **only** with `--append-receipt <inv> --phase <D.2|D.5>
  --template-id <id> --template-version <ver>`. Wave 1 review boards are **D.2** (code review,
  templates 03/04/05); verifiers are **D.5** (template 15).

**Eligibility + roster.** Eligible tiers are `first-party-native` and `attested-third-party`
(`STRICT_P3_ELIGIBLE_TRUST_TIERS`). With Claude author-excluded, reach 3 distinct eligible
providers as **`codex` (openai) + `gemini` (google) + attested `glm` (neuralwatt via the
`neuralwatt-opencode-glm-5-2-v1` profile + same-capture live-probe evidence)**. `codex`/`gpt` share
provider `openai` (no extra diversity); Qwen/Kimi are advisory (uncountable). If GLM isn't
attesting, **stop and surface** — do not run a 2-family provider-limited board for the state-core.

**Per board, in order:** (1) worker-author the board's deliverable manifest
(`manifest/v2-wave1-<slice>.yaml`, `model_assignments` per `(phase, role, family)` +
`required_dispatch_bundles`) and its `dispatch-intent.yaml` (intent `role` == `--lens`); (2) run the
Template-02 model-assignments preflight; (3) dispatch each reviewer with the full flag set + receipt
append, composing the matching rubric (peer→03, alignment→04, adversarial→05, verifier→15):

```bash
bash scripts/dispatch-family-review.sh \
  --family codex --lens adversarial --model auto \
  --prompt-file <prompt> \
  --dispatch-id wave1-C1-codex-adversarial \
  --artifact-path review-board/v2-wave1-C1-D.2-codex-adversarial.md \
  --intent-file manifest/v2-wave1-C1-dispatch-intent.yaml \
  --result-file manifest/v2-wave1-C1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave1-C1-receipts.yaml \
  --phase D.2 --template-id 05-review-board-adversarial --template-version 1.0.0
```

**The attested-GLM reviewer (3rd provider) uses a LITERAL model, not `--model auto`** — and its
intent must carry the attestation, or the route resolves `self-asserted-router` and does NOT count
toward the ≥3 (`dispatch-family-review.sh` L451-457):

```bash
bash scripts/dispatch-family-review.sh \
  --family glm --model glm-5.2 --expected-cli opencode \
  --lens peer \
  --prompt-file <prompt> \
  --dispatch-id wave1-C1-glm-peer \
  --artifact-path review-board/v2-wave1-C1-D.2-glm-peer.md \
  --intent-file manifest/v2-wave1-C1-dispatch-intent.yaml \
  --result-file manifest/v2-wave1-C1-dispatch-result.yaml \
  --append-receipt manifest/v2-wave1-C1-receipts.yaml \
  --phase D.2 --template-id 03-review-board-peer --template-version 1.0.0
# The matching intent entry MUST declare: family: glm, expected_model: glm-5.2,
# expected_cli: opencode, advisory_only: false, evidence_trust_tier: attested-third-party,
# route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1, plus the same-capture live_probe
# evidence binding. (The attestation exception waives --orchestrator-family for this literal model;
# a literal --model on any OTHER family still requires --orchestrator-family == --family per P14.)
```

Then emit the canonical **verification** block (emit prints verify commands, not dispatch; manifest
arg required) and run it:

```bash
bash scripts/emit-strict-p3-commands.sh manifest/v2-wave1-C1.yaml
bash scripts/verify-lifecycle.sh manifest/v2-wave1-C1.yaml --mode strict-p3
```

Consolidate per Template 06; on needs-fixes, run a bounded fix round (Template 14). The circuit
breaker fires on **3 halts on the same `(deliverable, phase, role, family)` tuple** — halt and
surface if it trips.

**W0-freeze carry-forward gates (from the Wave-0 recommendation-only freeze, PR #106 — MANDATORY).**
The frozen DDL *declares* immutability / append-only / content-addressing via PK/UNIQUE/CHECK but
**defers runtime enforcement to Wave 1** (the Meta-Orchestrator review confirmed live that a
stable-PK content tamper and UPDATE/DELETE on both ledgers were *accepted* by the frozen artifact —
zero triggers). **C1-impl (T1) MUST ship these, and Board A MUST verify them ENFORCED, not merely
declared:**
1. **`route_resolution` immutability + content-address.** `BEFORE UPDATE/DELETE` triggers on
   `route_resolutions` (write-once) **plus** a write-time check that `route_resolution_sha256 ==
   sha256(JCS/RFC-8785(canonical preimage))` on every insert. The frozen artifact verifies only hash
   *shape* + UNIQUE-collision — **never the actual content↔hash binding**.
2. **`run_event_log` append-only.** `BEFORE UPDATE/DELETE` triggers blocking mutation of recorded
   events; validate every insert against `manifest/run-state.schema.yaml` before persist.
3. **JSON-text-blob scan (named by the DDL itself).** Parse `route_resolutions.execution_policy`,
   `route_resolutions.capability_record_ref`, and `run_event_log.operator_decision` and **reject any
   embedded `evidence_trust_tier` / strict-P3 key + run the secret scanner** before persisting — the
   SQL layer treats these as opaque TEXT, so the two-ledger wall is structurally enforced only at the
   YAML layer until the engine scans them.
Absent these, the spine's "immutable / append-only / content-addressed" guarantee is
**declarative-only** — the integrity IOU the Wave-0 verdict gated.

**Board charters (D.2 attack lists):**
- **Board A (C1-impl):** CAS correctness, monotonic append-only ordering under concurrency,
  immutable content-addressed `route_resolution`, the **two-ledger no-cross-write wall**
  (`run_event_log` ⊥ `evidence_receipts`; neither carries `evidence_trust_tier`), shadow emitter is
  **read-only** (no `import fsm`, no scheduler — SC-6), no raw secrets in run-state, SC-7
  grandfathering (existing receipts validate unchanged). **Plus the W0-freeze gates above ENFORCED
  at runtime** — Board A must prove the triggers actually fire on UPDATE/DELETE, the preimage check
  rejects a content↔hash mismatch, and the JSON-blob scan rejects an embedded trust key; declarative
  DDL constraints alone do NOT clear Board A.
- **Board B (C2):** `coverage_complete` only ADDS strictness, **never relaxes** `strict_p3_core`
  (Falsifier B: v1-vs-v2 `strict_p3_core` byte-identical over the corpus — assert on core ALONE;
  overall D.6 is expected to diverge on the drift fixture). Tree-bound, not commit-SHA.
- **Board C (I92):** the wrapper no longer hangs when an external-CLI exec path inherits stdin;
  `</dev/null` on every branch that doesn't deliver the prompt on stdin; **no change to dispatch
  semantics** the boards rely on (see §6 ordering).
- **Board D (RP-2 probe + RP-4 profile-hygiene):** capability score NEVER promotes trust (no
  `evidence_trust_tier` field, no receipt-inventory write path — SC-2); identity looked-up, never
  parsed from a model id (SC-9); redaction blocks raw secrets / secret-bearing endpoints in profiles.
- **Board F (I91):** comment/prose can **never suppress a genuine code-only gate hit** (the
  dangerous direction), only the convenience direction.

### 5. Mandatory negative fixtures (must exist + fail-closed BEFORE the board certifies)

| SC / invariant | Falsifies | Slice / Board |
|---|---|---|
| **SC-7** + no-restamping | existing receipts validate unchanged after C1/C2 schema use; a rewritten `run_event_log`/`route_resolution` alters no `strict_p3_core` verdict | C1 / A, C2 / B |
| **SC-3** (a)(b) + Falsifier B | changed governed tree → `verify-d6-gate.sh --strict-p3` exits non-zero; `strict_p3_core` set byte-identical v1-vs-v2 | C2 / B |
| **SC-2** + §11.6 | maximal capability score on a self-asserted-router route still resolves non-strict | RP-2 / D |
| **SC-9** + §5.6 | catalog id implying first-party but registry says third-party → derives `self-asserted-router` | RP-2 / D |
| **SC-8** + §11.2/§11.5 | 1 run, 3 roles → 3 NeuralWatt models via 1 OpenCode connector, each its own `route_resolution_id`, zero strict-P3 receipts, family cardinality unchanged | C1 (records resolutions) + RP-2 / A,D |
| **SC-6** | grep of the C1 tree shows no embedded FSM runtime / no committed wire protocol; emitter is schema/projection only | C1 / A |
| no raw secrets (profiles) | redaction negatives for route profiles (mind OpenCode long-path high-entropy gotcha) | RP-4 / D |
| no raw secrets (run-state) | redaction negative for C1 run-state snapshots (mind the OpenCode long-path high-entropy gotcha) | C1 / A |
| **#92** | a probe dispatch through an external-CLI branch that inherits stdin no longer hangs | I92 / C |
| **I91** | a gate-trigger token inside a comment → the gate still fires on the real code hit | I91 / F |
| **I90** | a non-retro artifact tagged `retro_shaped` to skip `## Verdict` → rejected | I90 / light |
| **RP-1b scope** | RP-1b emits/validates `routes.yaml` only and performs **zero** dispatch-time resolution; the non-interactive installer is deterministic (SC-7 setup) | RP-1b / light → Board C if it fails |

> **SC-8 board note.** Wave-1 **Board C is the I92 dispatch-behavior board only.** The plan maps SC-8
> to "Board C (+ D cross-check)", but the program-level Board C that hosts route_resolution recording
> (RP-3 / C3) is Wave 2/3 — so in Wave 1 the SC-8 surface (each dispatch records its own
> `route_resolution_id`; advisory routes produce no strict-P3 evidence; family cardinality unchanged)
> is carried by **Board A (C1 records resolutions) + Board D (RP-2 advisory-only)**, as the table shows.

### 6. Integration discipline (shared hotspots + the I92 bootstrapping trap)

You are the **integration owner**. Each team delivers its `verify-*.sh` / impl + its `verify-all.sh`
registration (multi-line body block or array entry, NOT assumed one-liner) + its negatives; **you
hand-merge per a serializing pass and run `verify-all.sh` once per merge** in the single serial
queue. Workers run **targeted** local checks only (`git diff --check`, `verify-frontmatter.sh`,
`verify-portability.sh`, `verify-shellcheck.sh`, the touched verifier/fixture) — not full
`verify-all.sh` per change (macOS lacks GNU `timeout`; ~195s and contends under concurrency).

**Single owner per hotspot:** `manifest/run-state.schema.yaml` + SQLite DDL → C1 (T1);
`scripts/verify-d6-gate.sh` → C2 (T2); `scripts/grep-code-only.sh`/`verify-grep-gates.sh` → I91
(T5); `scripts/_lib/route_redaction.py` → RP-4 (T8); `scripts/dispatch-family-review.sh` → I92 (T4);
`scripts/verify-all.sh` → you (rotating integration owner). **`scripts/_lib/route_trust.py` has NO
writer in Wave 1.**

**The I92 trap (reconciled with Phase U — do NOT contradict §3).** I92 (T4) modifies
`dispatch-family-review.sh` — the exact wrapper every board uses. **I92 lands in Phase U, BEFORE the
main board run** (it is a provider-unblock prerequisite, not a mid-flight merge). Sequence:
**I92's own Board C** runs on the **pre-I92** wrapper (during Phase U — codex-anchored, since
providers aren't restored yet); review + merge I92 at a **quiescent point** (no in-flight dispatch);
then re-run a smoke dispatch to confirm the wrapper still works. **All subsequent boards (C1/Board A,
C2/Board B, RP-2/Board D, I91/Board F) run on the POST-I92 wrapper** — do **NOT** defer the main
board run to the pre-I92 wrapper; that would run the boards *before* the provider unblock and defeat
the hybrid. The only dispatches on the pre-I92 wrapper are Phase-U's own (I92's Board C + the
#108/#109 reviews).

### 7. Stop conditions (per-deliverable Orchestrator vocab — surface, don't self-resolve)

Halt vocabulary is Template 00's classes (`input-missing`, `scope-violation`, `tool-gap`,
`spec-defect`, `framework-defect`, `capability-mismatch`, `process-substitution`) + the playbook
circuit breaker — **not** the Meta-Orchestrator `S1`–`S7` catalog.
- **`scope-violation`:** edit outside a team's scope-lock (engine-consuming half, another team's
  file, `route_trust.py` accept/reject, a historical receipt). Halt before the edit.
- **Tracker stop conditions:** any change to `strict_p3_core` meaning; route/capability/run-state
  becoming receipt evidence; restamping a receipt; counting
  `serving_provider`/`execution_cli`/`wire_protocol` toward cardinality; parsing provider from a
  model id; secrets in profiles/cache/run-state; flipping scheduling authority (that is C5, deferred).
- **`strict_p3_certified:false`** (GLM not attesting / provider-limited): surface — do not pass.
- **Circuit breaker:** 3 halts on the same `(deliverable, phase, role, family)` tuple.
- **`capability-mismatch`:** GLM route stops attesting mid-wave → pause boards, surface.
- **Merge:** never merge a slice PR without explicit user authorization (via the Meta Orchestrator).

### 8. Check-ins and exit criteria

**Check-in #1 (after authoring, before boards):** report the 8 slices' build status + which are
ready for their board; confirm the GLM route attests. **Check-in #2 (freeze/merge gate):** report
per-slice board verdicts + the §9 schema.

Wave 1 is **done** when ALL hold:
1. C1-impl, C2 cleared **Boards A/B** strict-P3 (`verify-lifecycle.sh --mode strict-p3` green, 3
   eligible families); I92 cleared **Board C**; RP-2-probe + RP-4-profile-hygiene cleared **Board
   D**; I91 cleared **Board F**; RP-1b + I90 + I66 cleared light/docs review.
2. **Every slice (all eight, board AND light-track) cleared its D.6 final-approval gate**
   (`verify-d6-gate.sh` green on its final-approval artifact) before merge — light review does not
   waive the structural D.6 gate.
3. All §5 negative fixtures exist and fail-closed.
4. `bash scripts/verify-all.sh` green on the integrated tree; every existing receipt validates
   unchanged.
5. The Wave-1 rows of `docs/v2/trackers/implementation.md` record verdicts + merge SHAs.
6. I92 merged at a quiescent point and a post-merge smoke dispatch passed.
7. **W0-freeze carry-forward gates discharged:** Board A verified the three integrity gates
   ENFORCED (immutability/preimage, append-only, JSON-blob scan); AND the **strict-P3
   re-adjudication of W0-L1/L2** ran on a real ≥3-family board and cleared `strict_p3_certified:
   true` — Wave-1 contracts MUST NOT freeze on the W0 codex-only recommendation-only basis. A real
   ≥3-family board needs **both #107 AND #108 fixed**: with author=anthropic excluded, `codex`
   (openai) is only the 1st eligible family; **#107** (gemini auth/AGY) restores the 2nd (google),
   and **#108** (attested-GLM redaction false-positive) unblocks the 3rd (`glm`/neuralwatt). (#109
   additionally blocks a full `verify-all.sh` run.) W0-L3 already cleared Concur 3/3; W0-L1 +
   W0-L2-adversarial/verifier never got non-codex confirmation.

On all seven: emit the §9 report and **await merge authorization**. **Wave 2 (RP-2 cache write path,
RP-4 cache/run-state hygiene, I94 template) starts only after C1-impl is merged.**

### 9. Final report to the Meta Orchestrator

```
wave: 1 (build against frozen contracts)
slices: { C1: <verdict+SHA>, C2: ..., RP-1b: ..., I92: ..., I91: ..., I90: ..., I66: ..., RP-2-probe: ..., RP-4-profile: ... }
boards: { A: <strict_p3 true|false>, B: ..., C: ..., D: ..., F: ... }
d6_gates: { C1: <pass|fail>, C2: ..., I92: ..., RP-2: ..., RP-4: ..., I91: ..., RP-1b: ..., I90: ..., I66: ... }  # verify-d6-gate.sh per slice (ALL eight, incl. light-track)
glm_attesting: <yes|no>                      # attested-third-party confirmed on the live probe
negative_fixtures_present: <yes|no, list missing>
verify_all: <green|failures>
grandfathering_proven: <yes|no>              # SC-7, no restamping
i92_sequenced_safely: <yes|no>               # merged quiescent + post-merge smoke pass
w0_freeze_gates: { immutability_preimage: <enforced|no>, run_event_log_append_only: <enforced|no>, json_blob_scan: <enforced|no>, strict_p3_readjudication_L1_L2: <pass|blocked-on:[#107,#108,...]|no> }
blocked_or_surfaced: [ ... ]
ready_for_wave_2: <yes|no>                   # C1-impl merged
merge_decision: <awaiting-user-authorization>
```

## END WAVE-1 ORCHESTRATOR RUNBOOK
