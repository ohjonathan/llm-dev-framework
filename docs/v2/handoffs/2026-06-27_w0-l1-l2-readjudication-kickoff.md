---
id: v2-w0-l1-l2-readjudication-kickoff
type: handoff
role: handoff
status: active
date: 2026-06-27
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-implementation-tracker
  - v2-wave1-closure-report
---

# v2 — W0-L1/L2 Strict-P3 Re-Adjudication (Kickoff)

> **DO NOT START until the attested-GLM serving endpoint is HEALTHY.** It returned `server-5xx` at
> the Wave-1 close (2026-06-27), which is exactly why this was deferred. First confirm: `opencode`
> installed + `NEURALWATT_*` set, and a probe dispatch derives `attested-third-party` (not 5xx). If
> it's still down, hold — this is wait-for-recovery, not a code task.

## Purpose

Close **gate #3** from the Wave-0 review (the recommendation-only loop). The five W0 state contracts
were frozen in Wave 0 as **codex-only, recommendation-only** (`strict_p3_certified: false`) because
gemini + attested-GLM were unavailable. Wave 1's Phase U restored all three families, so the
**W0-L1 (+ W0-L4) and W0-L2 contracts can now be re-adjudicated to real ≥3-family strict-P3.** This
is the **hard prerequisite that unblocks Wave 2** (the Wave-2 prompt halts until this clears).

## Scope (review the FROZEN contracts — do not change them)

Re-review the contracts already merged on `main` (PR #106) — this is a **re-review for certification**,
not a re-author:
- **W0-L1** run-state — `manifest/run-state.schema.yaml` + `manifest/run-state.ddl.sql`
- **W0-L4** receipt↔resolution binding — the `route_resolution_sha256` field on
  `manifest/lifecycle-receipt-inventory.schema.yaml` (was bundled under Board A with L1 in Wave 0)
- **W0-L2** coverage — `manifest/coverage-manifest.schema.yaml`

**NOT in scope:** **W0-L3** capability is **not** re-adjudicated — its Wave-0 board reached a clean
3-lens concur and it is the strongest contract; L5 is light-review only. (If you disagree on L3,
surface to the Meta Orchestrator before adding it.)

**These contracts are FROZEN.** If a genuine ≥3-family board surfaces a **new blocker** in a frozen
contract, that is a **contract re-open** — STOP and route to the Meta Orchestrator / user. Do **not**
silently edit a frozen, merged contract. (Re-adjudication is expected to confirm; a surfaced blocker
is a real escalation, not a routine fix.)

## Board (reuse the verified Wave-1 mechanics)

- **Roster:** author-family `anthropic` excluded → **codex (openai) + gemini-via-AGY (google) +
  attested-glm (neuralwatt-via-opencode)** = 3 distinct eligible families.
- **Phases:** `verify-lifecycle --mode strict-p3` hard-requires **B.1 + D.2 + D.5** — run all three
  (B.1 = design-vs-intent on the frozen contract; D.2 = schema/DDL correctness; D.5 = verifier).
  If a pure-schema contract makes a phase awkward, surface it as a framework question rather than
  relabeling.
- **Dispatch:** `dispatch-family-review.sh` with `--lens <plain role token>` (= intent.role),
  `--append-receipt <inv> --phase <B.1|D.2|D.5> --template-id --template-version`. The attested-GLM
  reviewer uses the literal model: `--family glm --model glm-5.2 --expected-cli opencode`, intent
  carries `evidence_trust_tier: attested-third-party`, `route_attestation_profile_id:
  neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, + the same-capture live-probe sidecar.
- **Reuse** the Wave-0 board manifests/intents (`manifest/v2-wave0-L1.yaml`, `…L2.yaml`, the
  `review-board/v2-wave0-L{1,2}-*` artifacts) as the starting point — extend `model_assignments` to
  the 3 families and regenerate the dispatch/receipt set.

## Exit / certification

`verify-lifecycle.sh --mode strict-p3` reaches **`strict_p3_certified: true`** on W0-L1 / W0-L4 /
W0-L2 with ≥3 distinct non-author families, each board B.1+D.2+D.5, author-excluded, GLM receipts
carrying `attested-third-party` + committed `.route-attestation/*.live-probe.yaml` + `.raw/*`
sidecars. Then:
1. Update `docs/v2/trackers/implementation.md` (the Wave-0 freeze rows → `strict_p3_certified: true`,
   re-adjudicated) and the closure report's `w0_freeze_gates` note.
2. **Surface to the Meta Orchestrator** — this clears the Wave-2 prerequisite. Never auto-merge any
   tracker/evidence update without user authorization.

## Stop conditions

Halt + surface on: a new blocker in a frozen contract (contract re-open — do not edit); GLM endpoint
down / `strict_p3_certified:false` (provider-limited — do not fake strict-P3); any attempt to change
`strict_p3_core` / `route_trust.py` accept-reject or restamp a historical receipt; the circuit
breaker (3 halts on the same `(deliverable, phase, role, family)` tuple).
