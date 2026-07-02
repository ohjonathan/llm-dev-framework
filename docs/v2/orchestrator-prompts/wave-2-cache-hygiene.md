---
id: v2-wave-2-orchestrator-prompt
type: handoff
role: meta-prompt
audience: orchestrator
status: active
date: 2026-06-27
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-execution-plan
  - v2-master-proposal
  - v2-implementation-tracker
  - v2-wave-1-orchestrator-prompt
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

# v2 Wave 2 — Capability Cache Write-Path + Hygiene Orchestrator Prompt

> **Meta-orchestrator note.** Authored by the v2 Meta Orchestrator; routes Wave 2 to a per-wave
> Orchestrator session. You are that **per-wave Orchestrator**, not the Meta Orchestrator (P1:
> dispatch + integrate + gate; workers author). Compose with `templates/00-orchestrator-runbook.md`,
> `templates/02-phase-dispatch-handoff.md` (inline `01`); authoring uses Template 13, fix-summary 14,
> review boards 03/04/05 consolidated with 06, verify 15, D.6 gate Template 07 + `verify-d6-gate.sh`.
> Surface stop conditions + any `strict_p3_certified:false` to the Meta Orchestrator; **never
> auto-merge.**
>
> **Board-phase correction inherited from the Wave-1 closure (load-bearing).** A strict-P3 slice
> requires **B.1 (design) + D.2 (code) + D.5 (verify)** — `verify-lifecycle --mode strict-p3`
> hard-requires B.1 (v1.7.1+). The Wave-1 runbook said D.2+D.5 only and the closure caught it as a
> `spec-defect`. **This prompt designs boards as B.1+D.2+D.5 from the start.**

## BEGIN WAVE-2 ORCHESTRATOR RUNBOOK

### 0. Charter and the hard prerequisites

**Charter.** You drive **Wave 2 of v2: the capability cache write-path + cache/run-state secret
hygiene, beside the (now-real) state spine.** Wave 1 built the durable C1 store (integrity gates
runtime-enforced), the C2 coverage gate, the W0-L3 capability binding (T7′), and the point-fixes.
Wave 2 persists capability records into the store and extends secret-hygiene to the cache +
run-state. Mode label: `framework lifecycle`.

**HARD PREREQUISITES — do not start the build until ALL hold (verify first, halt if not):**
1. **Wave 1 is merged** (`#118` on `origin/main`; the C1 store, C2 gate, T7′ W0-L3 binding, RP-4
   profile-hygiene, the point-fixes all present).
2. **The W0-L1/L2 strict-P3 re-adjudication cleared `strict_p3_certified: true`** — i.e. the
   originally-codex-only W0-L1/L2 contract boards have been re-run as a real ≥3-family board (gate
   #3 from the Wave-0 review; tracked in `docs/v2/handoffs/2026-06-27_wave-1-closure-report.md`).
   **Wave 2 builds ON the state-core contracts, so they must carry their 3-family certification
   first. If the re-adjudication has not cleared, HALT and surface — do NOT start Wave 2.**
3. **The attested-GLM route is healthy + 3 eligible families reachable.** Re-probe (`opencode` +
   `NEURALWATT_*`; a probe derives `attested-third-party`; codex + gemini-via-AGY + attested-glm).
   *(The endpoint returned `server-5xx` at Wave-1 close — confirm recovery before any board.)*
4. **Create the slice worktrees FRESH from `origin/main`** — the Wave-1 worktrees + branches
   (`v2/rp2-capability`, `v2/rp4-hygiene`, `v2/i94-template`) were **pruned at the #118 merge**, so do
   NOT assume they survive. For each slice: `git fetch origin`, then `git worktree add ../wt-<slice>
   -b v2/w2-<slice> origin/main`. ALL Wave-1 work (the C1 store, the T7′ W0-L3 capability binding,
   RP-4 profile-hygiene, the point-fixes) is on `origin/main`, so a fresh branch carries it — there
   is nothing to "reuse." **Assert `git merge-base --is-ancestor origin/main HEAD`** in each worktree
   and the control checkout (concurrent sessions can reposition `main`).

**Authoritative inputs:** `docs/v2/trackers/v2-execution-plan.md` §3 (Wave 2 table) + §5/§6;
`docs/v2/v2-proposal.md` §5 (capability records, the firewall) + §11 (invariants) + §13 (SC-1..SC-9);
the merged contracts (`manifest/capability-record.schema.yaml` W0-L3, `manifest/run-state.schema.yaml`
+ `run-state.ddl.sql` C1); `docs/v2/orchestrator-prompts/wave-1-build.md` §4/§7 (board mechanics +
halt vocab, reused below). The §8 per-slice verdicts + merge SHAs land in the tracker's
**"Wave 2 — rows"** (`docs/v2/trackers/implementation.md`), which also registers the post-proposal
backlog (`docs/v2/v2-addendum-1-post-wave-1.md`).

### 1. The three teams (+ residual cleanup)

| Team | Slice | Worktree / branch | Sole-writer file(s) | Review |
|---|---|---|---|---|
| **T1** | **V2-RP-2 cache write-path** — persist the **W0-L3-conformant** capability records (from Wave-1 T7′) into the durable **C1 store** via the supported store API; honor fingerprint/expiry (the **cache-side Q10 expiry semantics are decided at this slice's B.1 design board and recorded to the tracker's Wave-2 rows** — addendum-1 §3); the cache is read-back-able for recommendations. Probe logic + role recs already shipped (#113/T7′) — **do NOT re-author them.** | `wt-rp2-capability` / `v2/w2-rp2-cache` (fresh from main) | capability-cache write path + cache fixtures (reads the C1 store contract; never writes the receipt inventory) | **Board D** (B.1+D.2+D.5) |
| **T2** | **V2-RP-4 cache/run-state secret hygiene** — extend redaction/secret-hygiene (profile-hygiene landed W1) to the **capability cache** AND **run-state snapshots**; no raw secrets / secret-bearing endpoints persisted. | `wt-rp4-hygiene` / `v2/w2-rp4-hygiene` (fresh from main) | `scripts/_lib/route_redaction.py` + cache/run-state redaction fixtures | **Board A** (run-state hygiene) + **Board D** (cache hygiene) |
| **T3** | **V2-I94 template-only** — handoff-template change: sibling-object hardening register + Phase-C refinement section (the **route-state carryover is Wave 3**, depends on RP-3/C1). | `wt-i94-template` / `v2/w2-i94-template` (fresh from main) | handoff templates + `scripts/check-handoff.sh` | **light** (template) |

**Residual cleanup (Wave-1 should-fixes — fold into the owning slice; each ships its negative fixture):**
- **RP-4 (T2):** the `#api_key:` no-space comment-key + zero-width variant the W1 redaction missed.
- **cli-probe.sh GNU-timeout** process-group-blind fallback on perl-absent hosts (small fix; T2 or a
  dedicated micro-fix — `cli-probe.sh` is the scope-add owner).
- **I91 multi-line** shell-string / JS-template-literal tokenization edge — a small follow-up in
  `wt-i91-parser` (`scripts/grep-code-only.sh`), its own Board-F-style verifier-behavior review.
- **C1 raw-`sqlite3.connect` bypass** (defense-in-depth): a direct connection bypasses the
  engine-layer content-hash/secret scan. **Do NOT reopen `wt-c1-state`** (it is the strictly-serial
  spine reused for C3 in Wave 3). Treat as a documented, deferred hardening unless a clean
  non-spine mitigation exists (e.g. a connection-guard verifier); if touched, route through me.

### 2. Per-team scope-lock (Phase 0)

Single-writer per slice. **Forbidden for every team (halt `scope-violation`):**
- `scripts/_lib/route_trust.py` **accept/reject logic** or anything changing `strict_p3_core`
  (the firewall — untouched in Wave 2; RP-4 touches `route_redaction.py`, never the trust predicate).
- **The capability cache writing into / referencing the lifecycle-receipt inventory** — the cache
  has **no path into evidence** (SC-2 wall). A cache write that the receipt verifier can read is a
  hard stop.
- Any **secret** persisted into the cache or a run-state snapshot.
- Any **historical receipt** (no restamp/re-tier/back-stamp).
- Another team's sole-writer file; the **`wt-c1-state` spine** (reserved for C3/Wave 3).
- Engine-consuming Wave-3 work: **RP-3 resolver, C3 state-bug closures, I94 route-state carryover**
  are **Wave 3** — starting any is a scope-violation halt.
- **Backlog issues #121–#126** are registered v2 backlog (tracker rows + `v2-addendum-1` §7 map),
  **NOT Wave-2 scope** — picking any up is a scope-violation halt.

### 3. Execution model — PIPELINE (no spine slice this wave)

C1 is already merged, so Wave 2 has **no critical-spine slice** — the three teams pipeline
independently: **scope-lock → Phase C author (13) → B.1 design board + D.2 code board + D.5 verify
(03/04/05 + 15) → D.4 fix-summary (14) if needed → D.6 final-approval gate (07 + `verify-d6-gate.sh`)
→ integration merge.** I94 (template) takes a lighter review but still clears D.6. The RP-2 cache and
RP-4 hygiene are the two strict-P3 slices.

### 4. Board mechanics (B.1 design + D.2 code + D.5 verify)

Boards are **cross-provider, 3-lens, author-family excluded**, certified by `verify-lifecycle.sh
--mode strict-p3` (which requires **B.1 + D.2 + D.5**). Reuse the Wave-1 dispatch mechanics verbatim:
- `--lens` is the **plain role token** (`peer|alignment|adversarial|verifier`) and must equal the
  intent entry's `role`. A strict-P3 receipt needs `--append-receipt <inv> --phase <B.1|D.2|D.5>
  --template-id --template-version`. Board identity is in the manifest / `--dispatch-id` /
  `--artifact-path`, never in `--lens`.
- **Roster (proven in Wave 1):** author-family `anthropic` excluded → `codex` (openai) + `gemini`
  (google, via AGY) + **attested `glm`** (neuralwatt-via-opencode). The attested-GLM dispatch uses a
  **literal model**: `--family glm --model glm-5.2 --expected-cli opencode`, intent carries
  `evidence_trust_tier: attested-third-party`, `route_attestation_profile_id:
  neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, plus the same-capture live-probe sidecar.
  If the GLM endpoint is down, **halt and surface** (do not fake strict-P3).
- **B.1 design board = design-vs-contract:** review the cache write-path design against the C1 store
  contract + the W0-L3 record + the SC-2 firewall (does the design keep the cache out of evidence?).
  D.2 reviews the code; D.5 verifies. Consolidate per Template 06; circuit breaker on 3 halts of the
  same `(deliverable, phase, role, family)` tuple.

**Board charters:**
- **Board D (RP-2 cache + RP-4 cache-hygiene):** the cache **never becomes evidence** and **never
  promotes trust** (no receipt-inventory path, no `evidence_trust_tier` write) — SC-2 re-asserted on
  the **durable** cache (not just the schema); identity looked-up not parsed (SC-9); no raw secrets
  in the cache.
- **Board A (RP-4 run-state hygiene):** no raw secrets / secret-bearing endpoints in run-state
  snapshots; the two-ledger wall + C1 integrity gates remain intact (hygiene must not weaken them).

### 5. Mandatory negative fixtures (must exist + fail-closed BEFORE certification)

| SC / invariant | Falsifies | Slice / Board |
|---|---|---|
| **SC-2** (durable) + §11.6 | a maximal-score / tampered cache entry promotes trust or is readable as receipt evidence — fails: the receipt verifier cannot see the cache; trust derivation ignores it | RP-2 / D |
| **SC-9** + §5.6 | cache identity parsed from a model-id string instead of the typed registry | RP-2 / D |
| no raw secrets (cache) | a secret / secret-bearing endpoint persisted into the capability cache → redaction blocks it | RP-2 + RP-4 / D |
| no raw secrets (run-state) | a secret in a run-state snapshot → blocked (incl. the W1 `#api_key:` no-space + zero-width comment-key residual) | RP-4 / A |
| C1 integrity intact | hygiene edits do not weaken the C1 immutability/append-only/content-address gates (verify-run-state g1–g3 still PASS) | RP-4 / A |
| #94 template | the handoff template carries the sibling-object hardening register + Phase-C section; `check-handoff.sh` enforces it | I94 / light |
| I91 multi-line | a gate-token inside a multi-line shell string / JS template literal no longer suppresses a real code-only hit | I91 residual / verifier-behavior |

### 6. Integration discipline

You are the **integration owner** (hand-merge `verify-all.sh` registrations per a serializing pass;
run `verify-all.sh` once per merge in the single serial queue; workers run targeted local checks
only). **Single owner per hotspot:** `scripts/_lib/route_redaction.py` → RP-4; the capability-cache
write path + cache schema/fixtures → RP-2; `scripts/check-handoff.sh` + handoff templates → I94;
`scripts/cli-probe.sh` → the cli-probe residual fix; `scripts/grep-code-only.sh` → the I91 residual.
**`scripts/_lib/route_trust.py` has NO writer this wave** — this **deliberately overrides**
execution-plan §3's owner-table (which lists RP-4 as sole writer of `route_trust.py`). No Wave-2
slice modifies the trust predicate (per `wave-1-build.md` + proposal §5.2/§11.6), so the plan's
chokepoint-guard intent (`STRICT_P3_ELIGIBLE_TRUST_TIERS`, L25 — no capability/route_resolution path
may raise the tier) is preserved as the **§2 scope-violation prohibition**, not as RP-4 ownership.
*(Exec-plan §3 lines 190/219 are **reconciled to this reading in the same PR** — the two docs no longer disagree.)* The
`wt-c1-state` spine is OFF-LIMITS (C3/Wave 3).

### 7. Stop conditions (per-deliverable Orchestrator vocab — surface, don't self-resolve)

Template-00 halt classes (`input-missing`, `scope-violation`, `tool-gap`, `spec-defect`,
`framework-defect`, `capability-mismatch`, `process-substitution`) + the circuit breaker — NOT the
Meta `S1`–`S7`. Surface: any cache→evidence path; any secret in cache/run-state; any change to
`strict_p3_core` / `route_trust.py` accept-reject; restamping a receipt; touching the `wt-c1-state`
spine or any Wave-3 slice; `strict_p3_certified:false` (GLM down / provider-limited); merge (never
auto-merge — escalate to the user via the Meta Orchestrator).

### 8. Check-ins and exit criteria

**Check-in #1** (after authoring, before boards): build status + GLM/3-family health + confirm the
W0-L1/L2 re-adjudication prerequisite is satisfied. **Check-in #2** (freeze/merge gate): per-slice
B.1+D.2+D.5 verdicts + D.6 gates + the §9 report.

**Done when ALL hold:** RP-2 cache + RP-4 hygiene cleared **Board D / Board A strict-P3**
(B.1+D.2+D.5, 3-family, `verify-lifecycle --mode strict-p3` green); I94 cleared light + D.6; every
slice cleared its **D.6 gate**; all §5 negative fixtures fail-closed; the residual should-fixes
landed (or explicitly deferred with rationale); `verify-all.sh` green (deterministic subset if the
live-probe is down); existing receipts validate unchanged; tracker Wave-2 rows record verdicts +
SHAs. **Surface for merge authorization.**

**Unblocks Wave 3:** RP-3 (resolver) needs **RP-2 merged**; C3 (state bugs) needs **RP-4 run-state
hygiene merged** before `wt-c1-state` reopens for the serial C3 → C4 spine.

### 9. Final report to the Meta Orchestrator

```
wave: 2 (capability cache write-path + hygiene)
prerequisites: { wave1_merged: <yes>, w0_l1l2_readjudication: <strict_p3_certified:true | deferred→HALTED-before-build>, glm_healthy: <yes | server-5xx→HALT>, worktrees_fresh: <yes> }   # deferred/5xx ⇒ build did NOT start (prereq unmet, halt+surface)
slices: { RP-2-cache: <verdict+SHA>, RP-4-hygiene: <verdict+SHA>, I94-template: <verdict+SHA> }
residuals_addressed: { rp4_comment_key: <done|deferred>, cli_probe_timeout: ..., i91_multiline: ..., c1_raw_connect: <deferred + rationale> }
boards: { D(RP-2): <strict_p3 true|false>, A+D(RP-4): ..., I94: light }
d6_gates: { RP-2: <pass>, RP-4: ..., I94: ... }
negative_fixtures_present: <yes|no, list missing>
verify_all: <green|deterministic-subset|failures>
cache_evidence_wall_intact: <yes>   # SC-2: cache never readable as receipt evidence
c1_integrity_intact: <yes>          # verify-run-state g1-g3 still PASS
ready_for_wave_3: <yes|no>          # RP-2 merged + RP-4 run-state hygiene merged
merge_decision: <awaiting-user-authorization>
```

## END WAVE-2 ORCHESTRATOR RUNBOOK
