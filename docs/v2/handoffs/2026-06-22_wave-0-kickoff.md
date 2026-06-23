---
id: v2-wave-0-kickoff-handoff
type: handoff
role: handoff
status: active
date: 2026-06-22
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-wave-0-orchestrator-prompt
  - v2-execution-plan
  - v2-implementation-tracker
---

# v2 Wave 0 — Start Here (new-session handoff)

**Purpose.** Bootstrap a fresh session as the **per-wave Orchestrator for v2 Wave 0 (contract
freeze)**. This is a short handoff; the **canonical runbook** you execute is
[`docs/v2/orchestrator-prompts/wave-0-contract-freeze.md`](../orchestrator-prompts/wave-0-contract-freeze.md).
If anything here conflicts with that runbook, the runbook wins.

## What Wave 0 is (30-second version)

Freeze the five v2 state contracts as board-cleared schemas — **schemas + contract docs + fixtures
+ `verify-all.sh` registration ONLY, no engine code** — so the 7 downstream consumers build against
frozen interfaces instead of a moving target. The whole compressed plan hangs on getting this
freeze right (a wrong contract fans into 7 divergent rebases).

- **W0-L1** run-state schema + SQLite DDL → Board A
- **W0-L2** coverage-state schema → Board B
- **W0-L3** capability-record schemas → Board D
- **W0-L4** `route_resolution_sha256` receipt-binding field → Board A
- **W0-L5** `.framework-version` lock format → schema/fixture review

## Host prerequisite — wire the attested GLM route FIRST (operator decision 2026-06-22)

Wave 0 runs **full strict-P3**, not provider-limited fallback. This host has only
`claude`/`codex`/`gemini` (anthropic/openai/google); author-excluding Claude leaves **2** eligible
providers, so strict-P3 is unreachable until the **third** eligible provider — `neuralwatt` via the
attested GLM route — is live. GLM-5.2 via OpenCode/Neuralwatt is strict-P3-eligible
(`attested-third-party`) under the active S6a profile `neuralwatt-opencode-glm-5-2-v1`.

Before convening any board:
- Install the **OpenCode CLI**; set `NEURALWATT_BASE_URL` + `NEURALWATT_API_KEY`.
- Configure the OpenCode `neuralwatt` provider (`model_ref neuralwatt/glm-5.2`).
- Verify with `bash scripts/cli-probe.sh --output tokens.local.md` (OpenCode must show installed),
  and confirm the route resolves to `attested-third-party`.
- Canonical reference: `docs/specs/model-routing-strict-p3-attestation-spec.md`; profile in
  `manifest/route-attestation-profiles.yaml`.

If GLM can't be wired, **stop and surface to the Meta Orchestrator** — do not silently fall back to
a 2-family provider-limited board for the state-core freeze.

## How to start the session

1. Open a new session in this repo (`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`).
2. **Activate Ontos** per `AGENTS.md` (`ontos activate`, read `Ontos_Context_Map.md`, confirm
   `Loaded: [ids]`).
3. Paste the kickoff prompt below.

### Kickoff prompt (paste this)

> You are the **per-wave Orchestrator for v2 Wave 0 (contract freeze)** — not the Meta Orchestrator.
> Activate Ontos per `AGENTS.md`. Load `docs/v2/orchestrator-prompts/wave-0-contract-freeze.md` as
> your **canonical runbook** and execute it end to end; it composes with Templates 00/01/02/12 and
> the review-board templates 03/04/05/06/15. Your spec is `docs/v2/trackers/v2-execution-plan.md`
> §2 (the five contracts + reconciliation protocol) and §7 (the worktree + dispatch sequence);
> invariants are `docs/v2/v2-proposal.md` §11; your tracker is
> `docs/v2/trackers/implementation.md` (own the Wave-0 rows). Drive: Phase 0 scope-lock — **which on
> this host includes wiring the attested GLM route (OpenCode/Neuralwatt) as the 3rd strict-P3
> provider, a prerequisite before any board** — → W0-T0 serial schema-architecture pre-step → fan
> out the 3 contract worktrees from `v2/schema-arch` → reconciliation checkpoint → strict-P3 Boards
> A/B/D (author-family excluded, plain `--lens` tokens, receipt-append flags on every dispatch). **Do not write engine code or any downstream
> consumer file. Surface stop conditions and any `strict_p3_certified:false` to the Meta
> Orchestrator. Never auto-merge — surface at the freeze gate for user authorization.** Check in
> after the reconciliation checkpoint and again at the freeze gate.

## First commands (the literal start)

```bash
# from repo root, main up to date
git worktree add ../wt-schema-arch -b v2/schema-arch origin/main
# dispatch the schema-architecture author (Template 02 + 12): run-state home, coverage-manifest
# home, capability-record home + the L1<->L2<->L3 FK/reconciliation rules. Then COMMIT — the three
# contract worktrees branch FROM this commit, not origin/main:
git -C ../wt-schema-arch add -A
git -C ../wt-schema-arch commit -m "v2 Wave 0: schema homes + L1/L2/L3 FK reconciliation rules"

# then fan out (note: base is v2/schema-arch, NOT origin/main):
git worktree add ../wt-c1-state       -b v2/c1-durable-state  v2/schema-arch   # W0-L1 + L4 + L5
git worktree add ../wt-c2-coverage    -b v2/c2-coverage       v2/schema-arch   # W0-L2
git worktree add ../wt-rp2-capability -b v2/rp2-capability    v2/schema-arch   # W0-L3
```

## Hard guardrails (the runbook §6/§8 has the full list)

- **Schemas only** — no SQLite engine, no resolver, no gate logic, no downstream consumer files.
- **Never restamp historical receipts**; the `--append-receipt` targets are NEW Wave-0 inventory
  instances only.
- **Never auto-merge.** Surface the frozen result to the Meta Orchestrator; merge needs explicit
  user authorization.

## Done when (runbook §7)

All five contracts board-cleared (Boards A/B/D strict-P3 green via `verify-lifecycle.sh --mode
strict-p3`; L5 reviewed), reconciliation checkpoint passed, all negative fixtures fail-closed,
`verify-all.sh` green, every existing receipt validates unchanged, and the tracker records the
verdicts + frozen-contract SHAs. Then emit the §9 final report to the Meta Orchestrator and await
the merge decision. **Wave 1 branches only after the frozen contracts merge to `main`.**
