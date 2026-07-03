---
id: eh-2-reratification-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-03
authored_by: meta-orchestrator (claude-fable)
depends_on:
  - engineering-health-proposal
  - v2-implementation-tracker
  - eh-ratification-kickoff
  - v2-continuation-meta-orchestrator-prompt
---

# Engineering Health — EH-2 Re-Ratification (Kickoff)

> **The blocker that halted EH-2 is fixed and merged.** The original EH-2 board halted 2026-07-02 on
> module-level finding `EH2-B1-STOP-001` (`validate_attestation_record()` accepted non-SHA-shaped
> `prompt_sha256`/`artifact_sha256` when record + live_probe + sidecar agreed). That was filed as
> **issue #143**, fixed by a dedicated strict-P3 slice, and **merged as PR #148** (`ed29282a`;
> `scripts/_lib/route_attestation.py` now enforces `_sha_shaped()` = type-strict `SHA_RE.fullmatch`
> on all three binding sites, and the fixture gained the malformed-binding + `EH2-B1-001` negatives).
> This kickoff runs the **fresh round-1 EH-2 board over the fixed module + extended fixture** — the
> last open **RP-3 / Wave-3 entry criterion**.

## Purpose

Board-ratify the `scripts/_lib/route_attestation.py` pins in `examples/route-attestation-profile-fixture.py`
(now **46 pins**, up from the original 32 — extended by the EH-2 D.4 round and by the #148 fix), per
`docs/trackers/engineering-health.md` (EH-2 row) + `docs/engineering-health-proposal.md` §3.

**"Ratified" means:** a real 3-family board certifies the pins **correctly AND completely** codify the
CURRENT (post-#148) semantics of `route_attestation.py` — the trust-promotion predicate `V2-RP-3` will
build against. Completeness is the load-bearing question this board adds over #148's fix-correctness
board: **do the pins cover every trust / attestation wall the proposal names** (full-tuple match
strictness, stored-tier-never-promotes, `SHA_RE` on endpoint/evidence hashes AND the same-capture
`prompt/artifact_sha256` bindings, same-capture live-evidence requirement, redaction markers, the
`_load_route_attestation` handoff), not just the SHA-binding slice #148 touched.

**On merge:** EH-2 → board-ratified in the register; **propose** #134 closure (maintainer-deferred);
this clears the last RP-3 entry criterion. EH-1 already ratified (PR #142).

## Why a fresh board (not ratify-by-reference)

Maintainer decision 2026-07-03: although #148's merged strict-P3 board reviewed this exact fixture +
module, its **charter was fix-correctness** ("does the SHA-binding fix enforce shape"), not
**pin-completeness for RP-3**. EH-2 gets its own dedicated board so the `eh-2-*` D.2/D.5 artifacts the
register row and #134 reference actually exist as approved, and so a B.1 completeness review runs over
the whole trust surface — not a differently-chartered proxy.

## Scope (review the MERGED, now-fixed fixture + module — do not re-author)

Re-review for certification of artifacts already on `main`:
- **Subject:** `examples/route-attestation-profile-fixture.py` (46 pins) against
  `scripts/_lib/route_attestation.py` (post-#148). Review pin accuracy, **completeness** vs the trust
  walls above, negative-case fail-closed discipline, `verify-all.sh` registration.
- **Pin-level defects** (a pin mis-states behavior, a coverage gap) → a normal D.4 fix round on a
  fresh branch from `origin/main`, re-reviewed, surfaced for user merge authorization.
- **Module-level findings are STILL a stop-only escalation.** #143 closed the known defect, but if
  this board surfaces a NEW `route_attestation.py` / `route_trust.py` trust-predicate defect, that is
  a `strict_p3_core` question — **STOP and surface to the Meta Orchestrator / user.** Those files have
  no writer in this session under any outcome (the firewall the continuation prompt's stop-only path
  protects).

## Board mechanics (reuse the verified re-adjudication mechanics)

- **Deliverable:** run under `deliverable_id: eh-2-route-attestation-pins`, but **preserve the
  2026-07-02 halt artifacts** — the existing `review-board/eh-2-route-attestation-pins-B.1-*` files are
  the historical halt record; do NOT overwrite or relabel them. Follow the Wave-1 reset protocol:
  snapshot the halt B.1 as `.halt.md` / `.r1.md`, reset the B.1 dispatch-result + any receipt entries,
  and run a **fresh round-1** B.1+D.2+D.5. (If cleaner, a distinct `eh-2-route-attestation-pins-readj`
  deliverable_id per the W0-L1/L2 re-adjudication precedent is acceptable — but then update the
  register row + #134 to point at it.)
- **Roster** (author family `anthropic` excluded — Claude authored the pins): **codex (openai) +
  gemini-via-AGY (google) + attested-glm (neuralwatt-via-opencode)** = 3 distinct eligible families.
  Attested-GLM = literal model `--family glm --model glm-5.2 --expected-cli opencode`; intent carries
  `evidence_trust_tier: attested-third-party`, `route_attestation_profile_id:
  neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`, `expected_cli: opencode`, lowercase
  `deliverable_id`, + the same-capture live-probe sidecar.
- **Phases:** `verify-lifecycle --mode strict-p3` hard-requires **B.1 + D.2 + D.5**. B.1 =
  pins-vs-module-contract **completeness** design review; D.2 = fixture code correctness; D.5 =
  verifier (fixtures run green and fail when they should).
- **Dispatch + prompt discipline:** follow the **"Board-execution learnings (Wave 1)"** section of
  `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md` verbatim (GLM stdout-verdict / no-fence /
  no-file-write / no-long-tokens; gemini no-shell; codex `family: codex` hardcode; fresh throwaway
  `XDG_DATA_HOME` per board; round-reset protocol; committed `.raw/` + `.route-attestation/` +
  `.prompts/` sidecars). **GLM dispatches are lock-enforced/serial** across any concurrent session —
  hold the `/tmp/llm-dev-glm-dispatch.lock` mkdir-mutex (learning #4) around every attested-GLM
  dispatch. A GLM reviewer that RUNS the fixture echoes long fixture filenames into its transcript and
  trips attested-tier redaction — give it orchestrator-preflight run results and keep it to file
  reads + qualitative reporting.
- **GLM health:** re-probe at launch — `XDG_DATA_HOME=$(mktemp -d) NEURALWATT_PROBE_FAMILY=glm python3
  examples/model-routing-neuralwatt-opencode-live-probe.py` must PASS with its S6a sidecar (the
  default local data dir may fail `local-cli-error` — a LOCAL OpenCode-state fault, not the provider,
  post-#141; probe with a fresh data dir before declaring GLM down).

## Exit / certification

Per board, the mechanical arbiters (two verifiers + the manifest-aware dispatch check):

1. `verify-family-dispatch.sh --require-complete --manifest <board>` per bundle (R30-B).
2. `verify-lifecycle.sh <manifest> --mode strict-p3` reports the final status string
   **`strict_p3_review_complete`**.
3. `verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>` exit 0
   (the final-approval artifact path is a REQUIRED positional; `--manifest` may be omitted only when
   the artifact's `deliverable_manifest_path` frontmatter resolves it).

Then: (a) update the EH-2 register row (`docs/trackers/engineering-health.md`) → board-ratified with
board id + verdicts + date — THIS session's write; (b) **propose** #134 closure with evidence links
(maintainer-deferred); (c) surface the branch/PR to the Meta Orchestrator / user — **never
auto-merge.** Status language is exact: `strict_p3_review_complete`, or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred` —
and provider-limited does NOT satisfy the RP-3 entry criterion without an explicit user decision.

## Stop conditions

Halt + surface on: a NEW module-level (trust-predicate) finding — do not edit `route_attestation.py`
/ `route_trust.py`; GLM genuinely down after honest diagnosis (fresh-data-dir misdiagnosis pattern) →
provider-limited language + queue re-adjudication, never faked cardinality; any historical-receipt
restamp (incl. overwriting the halt artifacts); scope creep beyond EH-2; the circuit breaker (3 halts
on the same `(deliverable, phase, role, family)` tuple).

## How to start the session

1. Open a new session in this repo (`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`).
2. **Activate Ontos** per `AGENTS.md` (`ontos activate`, confirm `Loaded: [ids]`).
3. Paste:

> You are the **per-deliverable Orchestrator for the EH-2 re-ratification board** — not the Meta
> Orchestrator. Execute `docs/v2/handoffs/2026-07-03_eh-2-reratification-kickoff.md` end to end: the
> #143 module defect that halted EH-2 is fixed + merged (#148), so re-review the merged
> `examples/route-attestation-profile-fixture.py` (46 pins) against the fixed
> `scripts/_lib/route_attestation.py` for certification (never re-author the module; never touch
> `route_trust.py`; preserve the 2026-07-02 halt B.1 artifacts as the historical record). Run a fresh
> round-1 strict-P3 board (B.1 pin-**completeness** + D.2 + D.5; codex + gemini-via-AGY + attested-glm,
> author family `anthropic` excluded), certify with `verify-family-dispatch --require-complete
> --manifest` + `verify-lifecycle <manifest> --mode strict-p3` (`strict_p3_review_complete`) +
> `verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>`, update the
> EH-2 register row, propose (don't perform) #134 closure, and surface for user merge authorization.
> Hold the `/tmp/llm-dev-glm-dispatch.lock` mkdir-mutex around every attested-GLM dispatch. Apply the
> Wave-1 board-execution learnings in `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md` before your
> first dispatch. If a NEW module-level trust-predicate defect surfaces, STOP and surface — do not
> edit the module.
