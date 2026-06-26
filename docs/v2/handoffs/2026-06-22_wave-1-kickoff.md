---
id: v2-wave-1-kickoff-handoff
type: handoff
role: handoff
status: active
date: 2026-06-22
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-wave-1-orchestrator-prompt
  - v2-execution-plan
  - v2-implementation-tracker
---

# v2 Wave 1 — Start Here (new-session handoff)

> **READY TO LAUNCH (2026-06-23; D1 reconciliation 2026-06-26).** The pre-launch gates are cleared:
> (1) Wave 0's five contracts are board-cleared and **merged to `main`** (PR #106 + freeze-gate
> carry-forward #110); (2) the Meta Orchestrator's **reconciliation pass** is done — field references
> match the frozen schemas, and the **D1 capability-record schema fork is resolved (W0-L3 canonical;
> T7→T7′ rescope)** — see the runbook D1 callout; (3) the provider gap (#107/#108) is handled by the
> **hybrid Phase U early-unblock** (runbook §3), not a hard pre-launch block. Carry the 4 integrity
> gates forward, and **run Phase U first** (the #107/#108/#109 unblocks) before the boards.

**Purpose.** Bootstrap a fresh session as the **per-wave Orchestrator for v2 Wave 1 (build against
frozen contracts)**. The **canonical runbook** you execute is
[`docs/v2/orchestrator-prompts/wave-1-build.md`](../orchestrator-prompts/wave-1-build.md). If
anything here conflicts with it, the runbook wins.

## What Wave 1 is (30-second version)

Eight teams implement (Phase C), in parallel worktrees, against the Wave-0-frozen run-state /
coverage / capability contracts — pipelined through review boards. **Phase U runs first** (I92 +
#108 + #109 restore ≥3 eligible providers), then C1-impl (the SQLite store, Board A) is the long
pole; everything else runs around it.

- **T1 C1-impl** (Board A) · **T2 C2 coverage gate** (Board B) · **T4 I92 stdin** (Board C) ·
  **T5 I91 parser** (Board F) · **T7′ RP-2 W0-L3 conformance** (Board D — adapt the shipped #113
  harness to the frozen W0-L3 record; probes are NOT re-authored) · **T8 RP-4 profile-hygiene** (Board D)
- **Light track:** T3 RP-1b setup, T6 I90 retro-class + I66 RFC — lighter *review*, but **still
  clear the D.6 gate** before merge.

## Hard prerequisites (the session verifies these FIRST — runbook §0)

1. Wave 0's five contracts board-cleared AND **merged to `origin/main`** (not just on a branch).
2. **Each reused W0 worktree carries the FULL merged contract set** — not just its own slice's. In
   `wt-c1-state`, `wt-c2-coverage`, `wt-rp2-capability`: `git fetch origin`, rebase/merge onto the
   post-Wave-0 `origin/main`, and assert `git merge-base --is-ancestor origin/main HEAD`. A bare
   `git merge-base` does **not** prove the merge is present.
3. **Provider posture — hybrid Phase U, NOT a hard pre-launch block.** At start only `codex` is
   eligible (#107/#108 block gemini + attested-GLM). Expected — do **not** halt. Runbook §3 **Phase
   U** restores them early (I92 → gemini-via-AGY; #108-fix → attested-GLM; #109-fix → runnable
   `verify-all`), then the remaining boards run real strict-P3. Just confirm `opencode` + the
   `NEURALWATT_*` creds are wired now so attested-GLM comes up the moment #108 lands.

## How to start the session

1. Open a new session in this repo (`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`).
2. **Activate Ontos** per `AGENTS.md` (`ontos activate`, read `Ontos_Context_Map.md`, confirm
   `Loaded: [ids]`).
3. Paste the kickoff prompt below.

### Kickoff prompt (paste this)

> You are the **per-wave Orchestrator for v2 Wave 1 (build against frozen contracts)** — not the
> Meta Orchestrator. Activate Ontos per `AGENTS.md`. Load
> `docs/v2/orchestrator-prompts/wave-1-build.md` as your **canonical runbook** and execute it end to
> end; it composes with Templates 00/01/02, authoring Template 13, fix-summary 14, boards 03/04/05
> (D.2) + 15 (D.5) consolidated with 06, and the D.6 gate (Template 07 + `verify-d6-gate.sh`). Your
> spec is `docs/v2/trackers/v2-execution-plan.md` §3/§5/§6; invariants `docs/v2/v2-proposal.md` §11;
> tracker `docs/v2/trackers/implementation.md` (own the Wave-1 rows).
>
> **Verify the §0 prerequisites BEFORE anything:** (1) Wave 0's W0-L1..L5 contracts are merged to
> `origin/main`; (2) in each reused W0 worktree (`wt-c1-state`, `wt-c2-coverage`, `wt-rp2-capability`)
> `git fetch origin` + rebase/merge onto post-Wave-0 `origin/main` + assert `git merge-base
> --is-ancestor origin/main HEAD` (a bare merge-base is NOT enough); (3) provider posture: only
> `codex` is eligible at start (#107/#108) — EXPECTED, do not halt; Phase U restores the rest.
>
> **First run §3 Phase U (early provider unblock):** land + merge I92 (#107 AGY hang → gemini-via-AGY),
> the #108 redaction fix (RP-4 → attested-GLM), and the #109 cli-probe `timeout` (→ runnable
> `verify-all`); each closes its issue. Re-probe — if `codex` + `gemini` + attested-`glm` = ≥3
> eligible families is restored, the remaining boards run **real strict-P3** and the Wave-0 L1/L2
> re-adjudication (gate #3) can be scheduled. If a provider stays down, run those boards
> recommendation-only and surface — never fake strict-P3.
>
> Then drive **PIPELINE, not barrier** — for each of the 8 slices: scope-lock → Phase C author (13)
> → D.2 review (03/04/05) + D.5 verify (15) → D.4 fix-summary (14) if needed → **D.6 final-approval
> gate (Template 07 + `verify-d6-gate.sh`)** → integration merge. **EVERY slice clears D.6** before
> merge (light review replaces the board, never the D.6 gate). Start **C1-impl (Board A)** first —
> it's the long pole. Author-family excluded; the 3 eligible providers (post-Phase-U) are `codex` +
> `gemini` + **attested `glm`** (`--family glm --model glm-5.2 --expected-cli opencode` + the intent's
> attestation fields; `--model auto` can't attest). Receipts use `--phase D.2`/`D.5` with
> `--append-receipt`/`--template-id`/`--template-version`.
>
> **Sequence the I92 trap (reconciled with Phase U):** I92 modifies `dispatch-family-review.sh` and
> lands in **Phase U, BEFORE the main board run**. Only Phase-U's own dispatches (I92's Board C, the
> #108/#109 reviews) use the **pre-I92** wrapper; merge I92 at a **quiescent point**, smoke-test, then
> **all subsequent boards run on the POST-I92 wrapper** — do NOT defer them to pre-I92 (that would run
> them before the provider unblock and defeat the hybrid).
>
> **Check in at #1** (after authoring: build status + GLM attests) and **#2** (freeze/merge gate:
> per-slice board verdicts + D.6 gates + the §9 report). Surface stop conditions and any
> `strict_p3_certified:false` to the Meta Orchestrator. **Never auto-merge** — surface for user
> authorization.

## Guardrails (runbook §2/§7 has the full list)

- Engine code is in scope **per slice, single-writer**; `scripts/_lib/route_trust.py` has **no
  writer** in Wave 1 (the `strict_p3_core` firewall stays untouched).
- No engine-consuming half (RP-2 cache write path, RP-4 cache/run-state hygiene, I94) — those are
  Wave 2/3. Starting one is a `scope-violation` halt.
- Never restamp historical receipts; never auto-merge.

## Done when (runbook §8)

All eight slices cleared their boards/light review **and their D.6 gate**; all §5 negative fixtures
fail-closed; `verify-all.sh` green; existing receipts validate unchanged; I92 merged quiescent +
smoke-tested; tracker rows record verdicts + SHAs. Then emit the §9 report and **await merge
authorization**. **Wave 2 starts only after C1-impl is merged.**
