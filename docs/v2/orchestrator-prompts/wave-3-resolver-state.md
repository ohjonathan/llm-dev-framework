---
id: v2-wave-3-orchestrator-prompt
type: handoff
role: meta-prompt
audience: orchestrator
status: active
date: 2026-07-04
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-execution-plan
  - v2-master-proposal
  - v2-addendum-1-post-wave-1
  - v2-implementation-tracker
  - v2-wave-2-orchestrator-prompt
  - v2-wave3-s1-recovery-retrieval-spec
  - v2-wave3-s2-dispatch-failure-spec
  - v2-wave3-s3-execution-risk-spec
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

# v2 Wave 3 — Resolver + State-Bug Closures Orchestrator Prompt

> **Meta-orchestrator note.** Authored by the v2 Meta Orchestrator; routes Wave 3 to a per-wave
> Orchestrator session. You are that **per-wave Orchestrator**, not the Meta Orchestrator (P1:
> dispatch + integrate + gate; workers author; you never author a spec — S1/S2/S3 are frozen).
> Compose with `templates/00-orchestrator-runbook.md`, `templates/02-phase-dispatch-handoff.md`
> (inline `01`); authoring uses Template 13, fix-summary 14, review boards 03/04/05 consolidated
> with 06, verify 15, D.6 gate Template 07 + `verify-d6-gate.sh`. Surface stop conditions + any
> `strict_p3_certified:false` to the Meta Orchestrator; **never auto-merge.**
>
> **Board-phase rule (load-bearing, inherited from Wave-1/2).** A strict-P3 slice requires
> **B.1 (design) + D.2 (code) + D.5 (verify)** — `verify-lifecycle --mode strict-p3` hard-requires
> B.1. **This prompt designs the C3 and RP-3 boards as B.1+D.2+D.5 from the start.**
>
> **The Wave-3 spec pre-step is COMPLETE.** S1 (`v2-wave3-s1-recovery-retrieval-spec`), S2
> (`v2-wave3-s2-dispatch-failure-spec`), and S3 (`v2-wave3-s3-execution-risk-spec`) are **frozen on
> `origin/main`** (merged PRs #156/#157/#158; register rows durable; `status: active`). You BUILD
> AGAINST them; you do not re-open or re-litigate a frozen spec. A design that contradicts a frozen
> spec is a `spec-defect` halt surfaced to the Meta — not a unilateral spec change.

## BEGIN WAVE-3 ORCHESTRATOR RUNBOOK

### 0. Charter and the hard prerequisites

**Charter.** You drive **Wave 3 of v2: the route-resolution FSM (RP-3) + the C3 state-bug closures
(#88/#89/#93) + the I94 route-state carryover, beside the light backlog.** Wave 1 built the durable
C1 store; Wave 2 landed the capability-cache write-path (RP-2) and cache/run-state hygiene (RP-4).
Wave 3 makes the resolver real (deterministic resolver + dispatch-attempt machine as **three
separate mechanisms**, §6.5) against real RP-2 outputs and the frozen S1/S2/S3 contracts, and closes
the three live-store state bugs on the serial spine. Mode label: `framework lifecycle`.

**HARD PREREQUISITES — do not start the build until ALL hold (verify first, halt if not):**
1. **Wave 2 is merged** (`#144`/`#145`/`#146`/`#147` on `origin/main`; RP-2 cache write-path, RP-4
   cache/run-state hygiene, I94 template, tracker). RP-2 merged is RP-3's data dependency; **RP-4's
   run-state-hygiene PR merged is the condition to reopen `wt-c1-state`** for C3 (no Wave-2 run-state
   writer overlaps C3's start).
2. **S1/S2/S3 are frozen on `origin/main`** (the spec pre-step). Confirm all three spec files exist
   with `status: active` and the deferred-spec register rows are durable. **Convening C3's board
   without frozen S1, or RP-3's B.1 without frozen S2 + S3, is a `spec-defect` halt** — but all three
   are frozen, so this gate is satisfied; verify it, don't assume it.
3. **EH-1 AND EH-2 are board-ratified** (issues #133/#134 CLOSED — `route_trust.py` eligibility pins
   + `route_attestation.py` direct pins). RP-3 builds against pinned, board-ratified trust semantics.
   If either is not ratified, HALT (RP-3 entry criterion).
4. **RP-1b + C1-impl + RP-2 are all merged** (RP-3 branch condition). C1-impl is Wave-1 (#118); RP-2
   is Wave-2 (#144). Assert before RP-3 branches.
5. **The attested-GLM route is healthy + 3 eligible families reachable.** Re-probe (`opencode` +
   `NEURALWATT_*`; a probe derives `attested-third-party`; codex + gemini-via-AGY + attested-glm). If
   a probe looks like `server-5xx`, first suspect the LOCAL OpenCode SQLite DB (rebuild
   `~/.local/share/opencode/opencode.db`) before declaring the provider down. If genuinely down,
   halt/surface — do NOT fake strict-P3 (provider-limited on a spine board is a last resort the user
   must explicitly accept).
6. **Create the slice worktrees FRESH from `origin/main`** (Wave-2 worktrees were pruned at merge).
   Per slice: `git fetch origin`, then `git worktree add ../wt-<slice> -b v2/w3-<slice> origin/main`.
   **Assert `git merge-base --is-ancestor origin/main HEAD`** in each worktree and the control
   checkout (concurrent sessions can reposition `main`). **`wt-c1-state` is the strictly-serial spine
   reused for C3** (C1-impl → C3 → C4); it reopens ONLY after RP-4 run-state hygiene is confirmed
   merged.

**Authoritative inputs:** `docs/v2/trackers/v2-execution-plan.md` (Wave 3 table + §5/§6 + the
scope-lock manifest) + §"Board Charter" (Board C — Dispatch Behavior); the **frozen S1/S2/S3**
(`docs/v2/specs/v2-wave3-*`) — these are your acceptance-criteria source of truth; `docs/v2/v2-proposal.md`
§6.4/§6.5 (state vocabulary + the three-mechanism separation) + §11 (invariants) + §13 (SC-1..SC-9);
`docs/v2/v2-addendum-1-post-wave-1.md` §3/§5/§10 (Q dispositions, certifying-fallback elements, RP-3
one-directional interface); the merged contracts (`manifest/run-state.schema.yaml` + DDL + triggers,
`manifest/route-profile.schema.yaml`, `manifest/lifecycle-receipt-inventory.schema.yaml`,
`scripts/_lib/run_state_store.py`, `route_trust.py`, `route_attestation.py`); the Wave-2 runbook
(`wave-2-cache-hygiene.md` §4/§7 — board mechanics + halt vocab reused below). Per-slice §8 verdicts
+ merge SHAs land in the tracker's **Wave-3 rows** (`docs/v2/trackers/implementation.md`) — those are
YOUR writes, not the Meta's.

### 1. The teams

| Team | Slice | Worktree / branch | Sole-writer file(s) | Review |
|---|---|---|---|---|
| **T1 (spine, serial)** | **V2-C3 state-bug closures #88/#89/#93** — prior-round rebind (#88), in-flight registry (#89), `.framework-version` lock (#93). Reads+writes the **live store**. **Consumes frozen S1** (recovery/retrieval): #88's receipt→held-state lookup DIRECTION and #89's cross-run in-flight DEFINITION are fixed by S1 §4.5 — implement to them. Carries one **EH-10** extraction if it touches `verify-lifecycle.sh`, plus the `run_state_store.py` share of **EH-8** (exceptions-not-exits) if touched. | `wt-c1-state` (**strictly-serial spine reuse**; reopens after RP-4 hygiene merged) | run-state registry; `.framework-version` | **Board C** strict-P3 (B.1+D.2+D.5) |
| **T2** | **V2-RP-3 route-resolution FSM** — deterministic resolver **and** dispatch-attempt machine as **THREE separate mechanisms, not one merged FSM** (§6.5); builds against **real RP-2 outputs**; **consumes frozen S2 + S3**. Implements S3's `.llm-dev/routes.yaml` `execution_risk` block + the config→snapshot **copy-step** to the S3 §4.5 acceptance criteria; implements the **S1/S2 writer-side dispatch-chain spine rule** on the writer path. Folds the `route_attestation.py`/`adopter_root.py` share of **EH-8** + one **EH-10** extraction if it touches `dispatch-family-review.sh`. | `wt-rp3-fsm` / `v2/w3-rp3-fsm` (fresh from main; may branch only after RP-1b+C1-impl+RP-2 confirmed merged) | resolver verifier (new); RP-3 dispatch-attempt state code | **Board C** strict-P3 (B.1+D.2+D.5) |
| **T3** | **V2-I94 route-state carryover** — the route-state carryover half (the template half landed Wave 2); consumes the frozen `route_resolution` shape. | `wt-i94-route` / `v2/w3-i94-route` (fresh from main; after RP-3 lands its `route_resolution` surface) | route-state carryover in the handoff path | **Board C** |
| **T4 (optional, off-spine)** | **V2-I122 tactical half** — first-class `--timeout` **process-group kill** in `dispatch-family-review.sh`. The `estimated_duration` STATE semantics ride S2/RP-3 (advisory operator-local input — **NOT** this slice; NOT a run-state field). | own worktree `wt-i122-timeout` / `v2/w3-i122-timeout` | `dispatch-family-review.sh` (single writer for the `--timeout` flag) | **Board C** (dispatch behavior) |

**Also eligible during Wave 3 (independent, light — each its own PR, never bundled):** **V2-I121**
(permission allowlist template + `llm-dev init-permissions`; light), **V2-I123** (per-dispatch
wall-clock telemetry roll-up — **advisory-only, never evidence**; light), **V2-I125**
(defense-in-isolation test convention — **verifier-behavior tier IF a lint ships; docs-only does NOT
discharge it**; it is also the honest guard for the C1 raw-`sqlite3.connect` residual), **EH-9's**
one small fake-CLI producer-path receipt-append fixture (spike ZERO-EDIT-FEASIBLE, #138;
fixture-review, no wrapper hook), and **EH-12** verify-all registration ergonomics (table-driven
fixture-runner array; the Wave-2→3 boundary is its window). **`V2-I126` stays design-first behind a
strict-P3-capable board — no wave orchestrator may pick it up as a point-fix, and it never ships
light-track (additive-gate-only framing).** Picking up I126 as a point-fix, or running I121/I123/I125
below its declared tier, is a **governance-tier-mismatch** stop surfaced to the Meta.

### 2. Per-team scope-lock (Phase 0)

Single-writer per slice. **Build against the frozen S-specs; do not re-open them.** Forbidden for
every team (halt `scope-violation`):
- `scripts/_lib/route_trust.py` **accept/reject logic** or anything changing `strict_p3_core`. The
  resolver READS trust; it never widens it. **SC-2 wall:** no capability record / route profile /
  run-state datum becomes receipt evidence or raises `evidence_trust_tier`. **Falsifier-B is
  mandatory for RP-3** — an identical-`strict_p3_core` run asserting on the core predicate alone
  (not overall D.6), proving RP-3 does not change accept/reject meaning.
- **RP-3 one-directionality (acceptance-mandatory):** the lifecycle layer has **NO write path to
  `route_resolutions`** — an attempted write from lifecycle code is **rejected by verifier, not by
  convention**. This negative fixture is a Board-C acceptance gate, not optional.
- The **three mechanisms stay separate** (deterministic resolver ≠ dispatch-attempt machine ≠ the
  A/B/C/D/E lifecycle) — merging them into one FSM is a `spec-defect` vs §6.5 / frozen S2.
- Any **secret** persisted anywhere; any **historical receipt** restamp/re-tier/back-stamp; any
  change to the two-ledger wall or the C1 immutability gates (g1–g3 must still PASS).
- The **certifying-fallback** flow may not cross family/provider/tier without the S2 operator-approval
  flow (pre-submission `operator_decision` on the same `dispatch_id` spine + re-issued board-plan +
  re-derived trust); `run_event_log` visibility alone NEVER keeps certification (§11.1).
- **C5 scheduling-authority flip** is deferred — do not pre-bless it anywhere.
- Another team's sole-writer file; **the `wt-c1-state` spine is C3-only** (RP-3/I94/I122 must not
  touch it). Starting C4 (shadow equivalence) is Wave 4 — a scope-violation here.
- **Backlog #121–#126 tier discipline** (see §1) — governance-tier mismatch is a stop.

### 3. Execution model — ONE serial spine + parallel lanes

- **C3 is the serial spine** on `wt-c1-state` (C1-impl → **C3** → C4). It reopens only after RP-4
  run-state hygiene is confirmed merged, and it runs to completion before C4 (Wave 4) ever opens.
- **RP-3 is the fat parallel lane** — it may branch as soon as RP-1b + C1-impl + RP-2 are merged
  (all satisfied) and S2 + S3 are frozen (satisfied). It does not share `wt-c1-state`.
- **I94 route-state (T3)** depends on RP-3 landing its `route_resolution` surface — sequence it after
  RP-3's shape is real (or gate its board on the frozen shape).
- **I122 tactical (T4)** and the light backlog pipeline independently.
- Per slice: **scope-lock → Phase C author (13) → B.1 design + D.2 code + D.5 verify (03/04/05 + 15)
  → D.4 fix-summary (14) if needed → D.6 final-approval gate (07 + `verify-d6-gate.sh`) → integration
  merge.** C3 and RP-3 are the two strict-P3 slices (B.1+D.2+D.5, 3-family). I94/I122 take Board-C
  review; light backlog takes its declared tier.

### 4. Board mechanics (B.1 design + D.2 code + D.5 verify)

Boards are **cross-provider, 3-lens, author-family excluded**, certified by `verify-lifecycle.sh
--mode strict-p3` (requires B.1 + D.2 + D.5). Reuse the Wave-1/2 dispatch mechanics verbatim:
- `--lens` is the **plain role token** (`peer|alignment|adversarial|verifier`) = the intent entry's
  `role`. A strict-P3 receipt needs `--append-receipt <inv> --phase <B.1|D.2|D.5> --template-id
  --template-version`. Board identity is in the manifest / `--dispatch-id` / `--artifact-path`, never
  in `--lens`.
- **Roster:** author-family `anthropic` excluded → `codex` (openai) + `gemini` (google, via AGY) +
  **attested `glm`** — `--family glm --model glm-5.2 --expected-cli opencode`, intent carries
  `evidence_trust_tier: attested-third-party`, `route_attestation_profile_id:
  neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, same-capture live-probe sidecar. GLM down
  after diagnosis (rebuild the local DB first) ⇒ halt/surface; spine boards (C3) held for a real
  3-family board wherever wall-clock allows.
- Watch the known attested-GLM board failure modes (prior waves): prose-narration → F35
  shape-invalid (frontmatter/verdict shape first); a fixture-filename + line-range ≥40-char token
  trips attested redaction at cert (use a concrete example; python-filter the flagged receipt/result
  then re-dispatch); pre-scan board ids/prompts with `scan_text_for_secrets` before attested-glm;
  gemini-AGY wants a no-shell frontmatter-first verdict prompt.

**Board charter — Board C (Dispatch Behavior):** the resolver reads trust, never widens it (SC-2);
family is the sole strict-P3 cardinality axis (never count serving_provider/execution_cli/wire_protocol;
never parse provider from a model-id — SC-9); the three mechanisms stay separate; the certifying
fallback obeys the S2 three-element flow; execution risk ⟂ evidence trust (S3 §11.9 walk replayed as
the invariant check); the one-directional resolver→lifecycle interface holds by verifier. C3's board
additionally checks the #88/#89/#93 closures against S1 (recovery/retrieval + the S1 §4.5 mapping)
and that the closures don't weaken the C1 integrity gates.

### 5. Mandatory negative fixtures (must exist + fail-closed BEFORE certification)

| SC / invariant | Falsifies | Slice / Board |
|---|---|---|
| **RP-3 one-directionality** | lifecycle-layer code attempts a write to `route_resolutions` → **rejected by verifier** (not convention) | RP-3 / C |
| **Falsifier-B (`strict_p3_core`)** | an identical-`strict_p3_core` run: RP-3 changes accept/reject meaning → caught (assert on the core predicate alone) | RP-3 / C |
| **SC-2** + §11.6 | a capability record / route profile / run-state datum read as receipt evidence or raising `evidence_trust_tier` → blocked | RP-3 / C |
| **SC-9** + §5.6 | resolver identity parsed from a model-id string instead of the typed registry → blocked | RP-3 / C |
| **writer-side spine rule (S1/S2)** | a matrix-valid `fallback_selected`/`retry_scheduled` written WITHOUT `dispatch_id` participating in a chain → rejected/flagged, never silently admitted (keeps S1's receipt→attempt-chain retrieval complete) | RP-3 (+C3 producer path) / C |
| **certifying-fallback (S2 §5)** | a fallback crossing family/provider/tier WITHOUT the pre-submission `operator_decision` on the same `dispatch_id` spine, or `operator_decision` on a **different** `dispatch_id` (wrong spine) → certification NOT retained | RP-3 / C |
| **execution-risk wall (S3 §11.9)** | an `execution_risk` config carrying `evidence_trust_tier` (or any evidence key) → rejected by the verifier's forbidden-key/structural layer (the fixture must genuinely replay to that failure) | RP-3 / C |
| **#88/#89/#93 (S1)** | #88 round-2 auto-binds (no spurious `exit 64`) yet the guard still fires on genuine drift; #89 in-flight registry ≠ completed inventory (cross-run definition per S1 §4.5); #93 `.framework-version` lock behaves | C3 / C |
| **C1 integrity intact** | C3 closures do not weaken the immutability/append-only/content-address gates (verify-run-state g1–g3 still PASS) | C3 / C |
| **EH-9 producer path** | a fake-CLI end-to-end dispatch appends a receipt correctly (one small fixture, #138) | EH-9 light / fixture-review |

### 6. Integration discipline

You are the **integration owner** (hand-merge `verify-all.sh` registrations per a serializing pass;
run `verify-all.sh` once per merge in the single serial queue; workers run targeted local checks
only). **Single owner per hotspot:** the run-state registry + `.framework-version` + `wt-c1-state`
spine → C3; the resolver verifier + RP-3 dispatch-attempt code + the `.llm-dev/routes.yaml`
`execution_risk` block → RP-3; `dispatch-family-review.sh` `--timeout` flag → I122; the route-state
carryover path → I94. **`scripts/_lib/route_trust.py` has NO writer this wave** (the resolver reads
it; the trust predicate is untouched). Register each slice's negative fixtures into `verify-all` as
part of its merge (the §6 Meta-owns-registration discipline from the Wave-2 G1 lesson: a hardened
shared scanner can retroactively fail committed artifacts — if any redaction/scanner change lands,
run the committed-artifact re-scan and use the hash-pinned at-rest exemption pattern, never edit a
historical receipt). **The `wt-c1-state` spine is serial** — do not let RP-3/I94/I122 touch it, and
do not open C4.

### 7. Stop conditions (per-deliverable Orchestrator vocab — surface, don't self-resolve)

Template-00 halt classes (`input-missing`, `scope-violation`, `tool-gap`, `spec-defect`,
`framework-defect`, `capability-mismatch`, `process-substitution`) + the circuit breaker (3 halts on
the same `(deliverable, phase, role, family)` tuple) — NOT the Meta `S1`–`S7`. Surface to the Meta:
a design contradicting a frozen S-spec (`spec-defect`); any resolver→lifecycle write path; any
cache/capability/run-state → evidence path; any `strict_p3_core` / `route_trust.py` accept-reject
change; a merged (not-separate) FSM; a certifying fallback without the S2 flow; restamping a receipt;
touching the `wt-c1-state` spine from a non-C3 slice or opening C4; a governance-tier mismatch
(#126 light-track pickup; #121–#125 below tier); `strict_p3_certified:false` (GLM down /
provider-limited — spine boards need explicit user acceptance); merge (never auto-merge — escalate to
the user via the Meta Orchestrator).

### 8. Check-ins and exit criteria

**Check-in #1** (after authoring, before boards): build status + GLM/3-family health + confirm S1/S2/S3
frozen + RP-4-hygiene-merged (so `wt-c1-state` may reopen) + RP-1b/C1-impl/RP-2 merged (so RP-3 may
branch). **Check-in #2** (freeze/merge gate): per-slice B.1+D.2+D.5 verdicts + D.6 gates + the §9 report.

**Done when ALL hold:** C3 (#88/#89/#93) and RP-3 cleared **Board C strict-P3** (B.1+D.2+D.5,
3-family, `verify-lifecycle --mode strict-p3` green) + `verify-d6-gate.sh --strict-p3` exit 0; I94
route-state + any I122/light slices cleared their tier + D.6; **every §5 negative fixture exists and
fails-closed** (the RP-3 one-directionality, Falsifier-B, and writer-side spine-rule fixtures are
non-negotiable); the EH fold-ins landed on their owning rows (EH-8 exceptions-not-exits, EH-10 one
extraction per touching slice, EH-9 fixture if taken); `verify-all.sh` green (deterministic subset if
the live-probe is down, named explicitly); existing receipts validate unchanged; C1 integrity gates
g1–g3 still PASS; tracker Wave-3 rows record verdicts + SHAs. **Surface for merge authorization.**

**Unblocks Wave 4:** C4 (shadow equivalence, the serialized capstone on `wt-c1-state`) needs **C3
merged**; C4 also needs **S5 frozen** (the SC-4 protocol — a Wave-4 spec pre-step, blocking input to
Board E). Do not open C4 in this wave.

### 9. Final report to the Meta Orchestrator

```
wave: 3 (resolver + state-bug closures)
prerequisites: { wave2_merged: <yes>, specs_frozen: { S1: <yes>, S2: <yes>, S3: <yes> }, eh1_eh2_ratified: <yes|HALT>, rp1b_c1_rp2_merged: <yes>, rp4_hygiene_merged: <yes → wt-c1-state may reopen>, glm_healthy: <yes | server-5xx→HALT>, worktrees_fresh: <yes> }
slices: { C3(#88/#89/#93): <verdict+SHA>, RP-3-FSM: <verdict+SHA>, I94-route-state: <verdict+SHA>, I122-tactical: <verdict+SHA|deferred>, light: { I121:..., I123:..., I125:..., EH-9:..., EH-12:... } }
boards: { C3: <strict_p3 true|false>, RP-3: <strict_p3 true|false>, I94: <Board-C>, I122: <Board-C> }
d6_gates: { C3: <pass>, RP-3: <pass>, ... }
negative_fixtures_present: <yes|no, list>   # one_directionality, falsifier_b, writer_side_spine_rule, certifying_fallback, execution_risk_wall, 88_89_93, c1_integrity, eh9
three_mechanisms_separate: <yes>            # deterministic resolver ≠ dispatch-attempt machine ≠ lifecycle
resolver_reads_trust_never_widens: <yes>    # SC-2 / Falsifier-B on strict_p3_core
spine_serial_intact: <yes>                  # wt-c1-state C3-only; C4 not opened
c1_integrity_intact: <yes>                  # verify-run-state g1-g3 PASS
eh_foldins: { EH-8: <landed on RP-3/C3 rows>, EH-10: <extraction(s)>, EH-9: <fixture|deferred>, EH-12: <done|deferred> }
verify_all: <green|deterministic-subset|failures>
ready_for_wave_4: <yes|no>                  # C3 merged (C4 also needs S5 frozen — a Wave-4 pre-step)
merge_decision: <awaiting-user-authorization>
```

## END WAVE-3 ORCHESTRATOR RUNBOOK

---

## Meta-cycle carry-forward (NOT wave-execution scope — Meta/user items)

The per-wave Orchestrator does NOT action these; they are recorded here so the Meta cycle and the
user can resolve them alongside Wave 3.

- **Adopter-registry governance decision — RULED (user-decided 2026-07-03 via meta escalation;
  revisable by a later board per the addendum amendment convention).** The at-rest exemption
  doctrine **generalizes per-repo, with the closed-set pin made MANDATORY**:
  1. Any repo — framework or downstream adopter — MAY own its own root-scoped
     `manifest/redaction-at-rest-exemptions.yaml`. In vendored/`--adopter-root` mode the adopter
     root's registry governs; **#153's `verify-lifecycle` hook MUST use the SAME root-resolution
     semantics as `verify-family-dispatch`'s** — one registry governs both arbiters per repo.
  2. The non-negotiables carry over verbatim to adopter registries: **AT-REST-ONLY** (never at
     capture time, never the cache/run-state persist path), one entry per file, exact
     `(path, sha256)` pinning, **void-on-edit**, a human-readable reason per entry.
  3. **MANDATORY new element:** a non-empty registry REQUIRES a repo-local **closed-set drift-pin
     fixture** in that repo's verification chain (exact entry set + count; fails on any
     add/remove/hash-change — the **EH-6** discipline). The framework's 9-entry
     `v2-wave2-rp4-at-rest-registry-closed-set-fixture` is the exemplar and becomes the shipped
     template. An unpinned registry is the confirmed abuse vector (silent pre-exemption of a future
     secret-bearing receipt); the pin is what makes the pattern fail-closed, so it is not optional.
  4. **Enforcement:** the framework verifier that consults a registry SHOULD flag a non-empty
     registry lacking a detectable closed-set pin. WARN vs FAIL is a #153-board design detail —
     fail-closed posture preferred; decide with rationale at the board.
  5. **Implementation home:** alongside **#153** (the `verify-lifecycle` exemption hook) — ONE design
     pass owns the hook, the root-resolution semantics, the adopter-guide doctrine docs, and the
     fixture template. Not a separate slice. Recorded to the #153 charter (implementation tracker).
  See `[[hardening-shared-scanner-ungrandfathers-receipts]]`.
- **Follow-up register (not Wave-3 build scope):** **#149** (era-gate R30-B directory-sweep backlog,
  standalone slice per §11); **#150** (I91 multi-line shell-string / JS-template-literal tokenization
  residual — `wt-i91-parser` verifier-behavior slice); **#153** (the G1 at-rest exemption is hooked
  into `verify-family-dispatch`'s committed-artifact re-scan but NOT into `verify-lifecycle --mode
  strict-p3`'s re-scan sites — historical wave1-RP4 receipts still fail through the lifecycle path;
  fix = hook the exemption into the lifecycle re-scan). Each is its own slice, era-gated, never
  bundled into a Wave-3 build slice.
