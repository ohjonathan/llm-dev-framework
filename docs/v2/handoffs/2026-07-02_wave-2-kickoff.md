---
id: v2-wave-2-kickoff-handoff
type: handoff
role: handoff
status: active
date: 2026-07-02
authored_by: meta-orchestrator (claude-fable)
depends_on:
  - v2-wave-2-orchestrator-prompt
  - v2-execution-plan
  - v2-implementation-tracker
  - v2-addendum-1-post-wave-1
  - v2-continuation-meta-orchestrator-prompt
---

# v2 Wave 2 — Start Here (new-session handoff)

> **READY TO LAUNCH (verified 2026-07-02 by the Meta Orchestrator).** All runbook §0 hard
> prerequisites that can be pre-verified are cleared: (1) **Wave 1 merged** (PR #118, `e2e57e05`);
> (2) **W0-L1/L2 strict-P3 re-adjudication certified + merged** (PR #120 — boards
> `v2-wave0-l{1,2}-readj`, `strict_p3_review_complete` + `verify-d6-gate --strict-p3` exit 0);
> (3) the post-Wave-1 stack is on `main` at `451ed052` — **PR #130** (tracker Wave-2 rows +
> backlog `V2-I121`–`V2-I126` + deferred-spec register + Addendum 1), **#131** (EH register),
> **#132** (EH NOW-fixtures), **#139** (continuation plan) — so the tracker rows the runbook's §8
> writes to exist; (4) the deterministic verification subset is green on `origin/main`
> (frontmatter / portability / schema / run-state / coverage / capability, 2026-07-02); (5)
> **attested-GLM live probe PASS** 2026-07-02 (S6a sidecar emitted) — see the GLM caveat below.
> The session re-verifies GLM health and creates fresh worktrees at launch (runbook §0.3/§0.4).

**Purpose.** Bootstrap a fresh session as the **per-wave Orchestrator for v2 Wave 2 (capability
cache write-path + cache/run-state hygiene)**. The **canonical runbook** you execute is
[`docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md`](../orchestrator-prompts/wave-2-cache-hygiene.md)
— launched **verbatim** (it is reviewed; do not rewrite it). If anything here conflicts with it,
the runbook wins — except where the implementation tracker is explicitly canonical (EH fold-ins,
below).

## What Wave 2 is (30-second version)

Three teams pipeline independently (no spine slice — C1 is merged): **T1 `V2-RP-2` cache
write-path** (persist W0-L3-conformant capability records into the C1 store; Board D,
B.1+D.2+D.5) · **T2 `V2-RP-4` cache/run-state secret hygiene** (extend redaction to the capability
cache + run-state snapshots; Boards A+D) · **T3 `V2-I94` template-only** (sibling-object hardening
register + Phase-C section; light track, still clears D.6). Plus the Wave-1 residual should-fixes
(runbook §1) folded into their owning slices.

## Post-runbook tracker additions (canonical — the runbook predates them)

The frozen runbook (2026-06-27) predates the engineering-health register (PRs #131/#132). The
tracker's **Wave-2 rows are canonical** (`docs/v2/trackers/implementation.md`) and add two
validation fold-ins — honor them as part of each slice's validation expectations:

- **T1 folds in EH-4**: `run_state_store.py` gate-edge pins (JCS preimage edges, CAS sequence
  conflicts, event-type-matrix negatives) + the raw-connect closure pin, and the
  `run_state_store.py` I/O-hardening share of EH-8.
- **T2 folds in EH-3**: `route_redaction.py` depth-audit gap pins (entropy scoring, decode
  branches, URL-query scanning, endpoint-origin logic, adversarial false negatives).
- **Backlog `V2-I121`–`V2-I126` is registered and NOT Wave-2 scope** — picking any up is a
  `scope-violation` halt (runbook §2; tracker; addendum §7).

## GLM health caveat (diagnosed 2026-07-02 — read before probing)

The NeuralWatt upstream is **healthy** (`/models` lists `glm-5.2`; live completion OK), and the
attested-GLM probe **PASSES with its S6a sidecar** — but only under a **fresh throwaway
`XDG_DATA_HOME`**. Against the default local OpenCode data dir the probe currently fails
`server-5xx` — that classification is the **local OpenCode state fault** (same misdiagnosis
pattern as 2026-06-27), NOT the provider. Operationally:

- Probe and dispatch with a fresh data dir, e.g. `XDG_DATA_HOME=/tmp/w2-oc-data-<board>`; the
  wrapper injects provider/model config itself (`OPENCODE_CONFIG_CONTENT`). Never modify or delete
  the user's `~/.local/share/opencode/` without explicit user approval.
- The probe's **qwen leg fails independently** (its default model ref is gone from the upstream
  catalog; qwen is advisory-only and never strict-P3-countable). For the definitive `verify-all`
  green use the credential-free form (`env -u NEURALWATT_BASE_URL -u NEURALWATT_API_KEY` — the
  live probe SKIPs); if run with creds, name the live-probe legs explicitly in your report —
  never silently.

## How to start the session

1. Open a new session in this repo (`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`).
2. **Activate Ontos** per `AGENTS.md` (`ontos activate`, confirm `Loaded: [ids]`).
3. Paste the kickoff prompt below.

### Kickoff prompt (paste this)

> You are the **per-wave Orchestrator for v2 Wave 2 (capability cache write-path + hygiene)** —
> not the Meta Orchestrator. Activate Ontos per `AGENTS.md`. Load
> `docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md` as your **canonical runbook** and execute
> it end to end (§0→§9); it composes with Templates 00/01/02, authoring 13, fix-summary 14, boards
> 03/04/05 + verifier 15 consolidated with 06, and the D.6 gate (Template 07 + `verify-d6-gate.sh`).
> Your spec inputs: `docs/v2/trackers/v2-execution-plan.md` §3 (Wave-2 table) + §5/§6; invariants
> `docs/v2/v2-proposal.md` §11 + §13; tracker `docs/v2/trackers/implementation.md` — **you own the
> Wave-2 rows** (verdicts, SHAs, the Q10 cache-side decision) and they are canonical where the
> runbook predates them: **T1 folds in EH-4, T2 folds in EH-3** (see the tracker rows).
>
> **Verify §0 prerequisites FIRST.** Pre-cleared 2026-07-02: Wave 1 merged (#118); W0-L1/L2
> re-adjudication certified + merged (#120); tracker rows exist (#130–#139 stack at `451ed052`).
> You re-verify: (a) **GLM health** — run
> `XDG_DATA_HOME=$(mktemp -d) python3 examples/model-routing-neuralwatt-opencode-live-probe.py`;
> the glm leg must PASS with its S6a sidecar (the default local data dir currently fails
> `server-5xx` — a LOCAL OpenCode-state fault, not the provider; the qwen leg's failure is
> advisory-only catalog drift, not a board blocker); (b) **fresh worktrees** — `git fetch origin`,
> then per slice `git worktree add ../wt-<slice> -b v2/w2-<slice> origin/main` and assert
> `git merge-base --is-ancestor origin/main HEAD` in every worktree (Wave-1 branches were pruned;
> there is nothing to reuse).
>
> Then drive **PIPELINE, not barrier** (runbook §3): per slice, scope-lock → Phase C author (13) →
> **B.1 design + D.2 code + D.5 verify** boards (strict-P3 hard-requires all three) → D.4
> fix-summary if needed → D.6 gate → integration merge queue. The two strict-P3 slices are T1
> (Board D) and T2 (Boards A+D); T3 is light but still clears D.6. The **Q10 cache-side expiry
> decision is made at T1's B.1 board and recorded to the tracker's Wave-2 rows**. Fold the Wave-1
> residuals into their owners (runbook §1): RP-4 `#api_key:` no-space + zero-width comment-key →
> T2; `cli-probe.sh` GNU-timeout fallback → T2 or micro-fix; I91 multi-line tokenization → its own
> verifier-behavior follow-up; **C1 raw-`sqlite3.connect` stays deferred** (spine off-limits —
> route any mitigation through the Meta Orchestrator).
>
> **Board roster** (author-family `anthropic` excluded): `codex` (openai) + `gemini`-via-AGY
> (google) + **attested `glm`** — literal model dispatch `--family glm --model glm-5.2
> --expected-cli opencode`, intent carries `evidence_trust_tier: attested-third-party`,
> `route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`,
> `expected_cli: opencode`, lowercase `deliverable_id`, + the same-capture live-probe sidecar.
> Receipts: `--lens <plain role token>` (= intent `role`), `--append-receipt <inv> --phase
> <B.1|D.2|D.5> --template-id --template-version`; `--result-file` ends `-dispatch-result.yaml`;
> all artifacts/results under the artifact root (`review-board/`), never `manifest/`. **Before your
> first dispatch, read the "Board-execution learnings (Wave 1)" section of
> `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md`** — it encodes the prompt-discipline and
> verification gotchas that cost ~8 retries in Wave 1 (GLM stdout-verdict/no-fence/no-file-write
> discipline; gemini no-shell discipline; fresh `XDG_DATA_HOME` per board with GLM dispatches
> SERIAL across ALL sessions — lock-enforced via the `/tmp/llm-dev-glm-dispatch.lock` mkdir-mutex
> in learning #4, shared with the EH-ratification session; R30-B manifest-aware cert sweep;
> committed dot-dir sidecars).
>
> **Scope-locks (halt `scope-violation`):** backlog **#121–#126**; `scripts/_lib/route_trust.py`
> has **NO writer** this wave (the `strict_p3_core` firewall); the **`wt-c1-state` spine** and all
> Wave-3 slices (RP-3, C3, I94 route-state carryover); any cache→evidence path (SC-2); any secret
> in cache/run-state; any historical-receipt restamp. Halt vocab = Template-00 classes; circuit
> breaker = 3 halts on the same `(deliverable, phase, role, family)` tuple.
>
> **Check in at #1** (post-authoring: build status + GLM/3-family health) and **#2** (freeze/merge
> gate: per-slice B.1+D.2+D.5 verdicts + D.6 gates + the §9 report). Certify per bundle with
> `verify-family-dispatch.sh --require-complete --manifest <board>`, then `verify-lifecycle.sh
> <manifest> --mode strict-p3` (final status string **`strict_p3_review_complete`**) and, per
> slice, `verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>`
> exit 0 (the final-approval artifact path is a REQUIRED positional; `--manifest` may be omitted
> only when the artifact's `deliverable_manifest_path` frontmatter resolves the manifest). If GLM
> is down after honest diagnosis, do NOT fake
> cardinality — provider-limited fallback per the runbook §7 + surface. Status language is exact:
> `strict_p3_review_complete`, or `provider_limited_fallback_complete; strict P3 not certified;
> maintainer release actions deferred`. **Never auto-merge** — surface the integration merge to
> the Meta Orchestrator / user.

## Board-execution learnings (Wave 1) — read before the first dispatch

Verified operational facts from the Wave-1 boards + W0 re-adjudication (they postdate the runbook):

1. **GLM prompt discipline (fixes 3 failure classes at once):** forbid any prose preamble and any
   ` ``` ` fence; require the VERY FIRST output char to be `-` (the frontmatter dash); forbid
   file-writes — the verdict goes to **stdout** (raw-transcript promotion → `artifact_source:
   raw_transcript_promoted`; a written file → `worker_file` → **R30-B FAIL**); no shell commands
   that echo long filenames, and no git SHA / sha256 / long unbroken tokens in the artifact or
   transcript (attested-tier redaction scan flags bare ≥40-char high-entropy tokens); give it
   orchestrator-preflight facts and demand minimal tool use (multi-fixture-RUN prompts flake).
2. **gemini-via-AGY:** file reads ONLY, no shell (shell triggers AGY narration that breaks the F35
   stdout contract); full artifact starting with `---` at the first char; write no file. Never put
   the literals "direct-run"/"orchestrator"/"preflight" anywhere in a static-inspection prompt —
   gemini echoes them and trips the evidence-cap grep.
3. **codex:** the prompt must hardcode `family: codex` (else it writes `family: openai`). Expect
   codex adversarial NOT to converge on security surfaces — fix the real merge-blockers, then the
   consolidator adjudicates the diminishing tail as should-fix/documented-limitation with operator
   sign-off.
4. **opencode isolation:** fresh throwaway `XDG_DATA_HOME` per board; **GLM dispatches SERIAL** —
   concurrent opencode load raises the no-write failure rate even with separate data dirs. The
   serialization spans sessions (Wave-2 AND EH-ratification) and is **lock-enforced, not
   discipline-enforced**: wrap EVERY attested-GLM dispatch in the shared mkdir-mutex
   `/tmp/llm-dev-glm-dispatch.lock` (atomic `mkdir`; macOS ships no `flock(1)`):

   ```bash
   lock=/tmp/llm-dev-glm-dispatch.lock
   until mkdir "$lock" 2>/dev/null; do sleep 30; done  # atomic acquire — blocks, never collides
   echo "<session>:<dispatch-id> $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$lock/holder"
   # ... exactly ONE dispatch-family-review.sh --family glm ... run ...
   rm -f "$lock/holder"; rmdir "$lock"                 # release IMMEDIATELY after the wrapper exits
   ```

   If acquisition stalls >30 min: read `$lock/holder`, confirm no live GLM dispatch owns it
   (`pgrep -fl opencode`), and only then clear a stale lock. Never dispatch GLM without holding it.
5. **Round-2+ re-dispatch** is refused (`prompt-artifact-path-drift`) unless the prompt cites
   `--artifact-path` — usually easier to reset the result + receipts and re-run a fresh round-1 on
   the fixed code (preserve prior artifacts as `.rN.md`). A redaction-flagged GLM run DOES leave a
   receipt to remove; a pure dispatch-failure does not.
6. **Cert sweep is manifest-aware:** bare `verify-family-dispatch.sh --require-complete` skips
   R30-B (opencode must-capture) — always pass `--manifest <board>`. `verify-lifecycle` emits a
   STATUS LINE (`strict_p3_review_complete`), never a literal `strict_p3_certified: true`;
   the ≥3-distinct-family floor lives in `verify-p3.sh`. `emit-strict-p3-commands.sh <manifest>`
   emits the canonical verification block (it does not emit dispatch commands).
7. **Commit the dot-dir sidecars** to the integration tree: `review-board/.raw/*`,
   `review-board/.route-attestation/*.live-probe.yaml`, `review-board/.prompts/*` — a
   `review-board/v2-wave2-*` glob misses them and GLM then downgrades to `self-asserted-router`
   from the integration worktree.
8. **Manifests:** adopter-conformance needs `artifacts.spec` + `artifacts.retro` keys and a literal
   `<phase>` placeholder in `family_verdict`/`canonical_verdict` paths; `deliverable_id` lowercase
   across manifest/inventory/intents/artifact frontmatter (set it in the intent); keep `#` out of
   unquoted YAML prose (silent truncation); cardinality assertions must be code-only commands
   (field-key/comment-stripped greps), not bare literal greps.

## Guardrails (runbook §2/§7 has the full list)

- Single-writer per hotspot (runbook §6); `route_trust.py` has NO writer; `wt-c1-state` OFF-LIMITS.
- The cache never becomes evidence and never promotes trust (SC-2 on the durable cache); identity
  looked-up, not parsed (SC-9); §5 negative fixtures must exist and fail closed BEFORE certification.
- Never restamp historical receipts; never auto-merge; issue closures are proposed, not performed.

## Done when (runbook §8)

RP-2 + RP-4 cleared their strict-P3 boards (B.1+D.2+D.5, 3-family) + D.6; I94 cleared light + D.6;
§5 negative fixtures fail-closed; residuals landed or explicitly deferred with rationale;
`verify-all.sh` green (credential-free form, or deterministic subset with the live-probe legs
named); existing receipts validate unchanged; tracker Wave-2 rows record verdicts + SHAs (incl. the
Q10 decision). Emit the §9 report and **await user merge authorization**. Wave 3 needs **RP-2
merged** (RP-3) and **RP-4 run-state hygiene merged** (C3 spine reopen).
