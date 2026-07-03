---
id: eh-ratification-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-02
authored_by: meta-orchestrator (claude-fable)
depends_on:
  - engineering-health-proposal
  - v2-implementation-tracker
  - v2-continuation-meta-orchestrator-prompt
  - v2-wave-2-kickoff-handoff
---

# Engineering Health — EH-1/EH-2 Ratification Boards + EH-5/6/7 Light Reviews (Kickoff)

> **Runs in parallel to Wave 2** (continuation prompt Move 2) with ONE hard coordination rule:
> **GLM dispatches are SERIAL across ALL sessions** — never dispatch GLM while the Wave-2 session
> has a GLM dispatch in flight (concurrent opencode load raises the no-write failure rate even
> with separate data dirs). This is **lock-enforced, not discipline-enforced**: wrap every
> attested-GLM dispatch in the shared mkdir-mutex `/tmp/llm-dev-glm-dispatch.lock` per the
> protocol in `2026-07-02_wave-2-kickoff.md` learning #4. Everything else parallelizes freely.

## Purpose

Board-ratify the two P0 engineering-health fixture sets merged via **PR #132** and clear the three
light reviews, per `docs/trackers/engineering-health.md` (register) +
`docs/engineering-health-proposal.md` §3:

- **EH-1** (issue #133): strict-P3-capable board over `examples/route-trust-derivation-fixture.py`
  — 38 pins codifying `scripts/_lib/route_trust.py` trust-derivation semantics
  (`STRICT_P3_ELIGIBLE_TRUST_TIERS` membership, token regex, lineage/CLI/provider/protocol
  branches, fail-closed on unknown tiers, the `_load_route_attestation` handoff).
- **EH-2** (issue #134): strict-P3-capable board over
  `examples/route-attestation-profile-fixture.py` — 32 pins codifying
  `scripts/_lib/route_attestation.py` profile validation (fail-closed parsing, full-tuple match
  strictness, stored-tier-never-promotes, `SHA_RE`, same-capture live-evidence, redaction markers).
- **EH-5/EH-6/EH-7** (issues #135/#136/#137): light reviews at each row's declared tier —
  `strip_comments` pins (30, lifecycle-light), the cross-file fallback-enum drift-pin (fixture
  review), and the `_lib/common.sh` + `_lib/frontmatter.py` helpers (docs/schema + fixture review,
  21 pins).

**"Ratified" means:** a real 3-family board certifies that the pins correctly codify the CURRENT
semantics of the touched module — semantics `V2-RP-3` will build against. **EH-1/EH-2 ratified is
an RP-3 / Wave-3 entry criterion** (v2 tracker `V2-RP-3` row): Wave 3 must not start without it or
without an explicit user-approved waiver recorded.

**NOT in scope:** EH-9/#138 (round-trip fixture — Wave-3-adjacent backlog), any EH fold-in row
(EH-3/EH-4 ride Wave-2 slices; EH-8/EH-10 ride Wave-3), and any edit to the pinned modules.

## Scope (review the MERGED fixtures — do not re-author)

This is a **re-review for certification** of artifacts already on `main` (PR #132), exactly like
the W0-L1/L2 re-adjudication (`docs/v2/handoffs/2026-06-27_w0-l1-l2-readjudication-kickoff.md`):

- The fixtures are the review subject: pin accuracy, negative-case coverage, fail-closed
  discipline, `verify-all.sh` registration. Do **not** silently edit merged fixtures.
- **Pin-level defects** (a pin mis-states behavior, a gap in coverage) → a normal D.4 fix round on
  a fresh branch from `origin/main`, re-reviewed, surfaced for user merge authorization.
- **Module-level findings are an escalation, not a fix:** if a board concludes the pinned
  SEMANTICS themselves are wrong (i.e. `route_trust.py` / `route_attestation.py` behavior should
  change), that is a **`strict_p3_core` / trust-predicate question — STOP and surface to the Meta
  Orchestrator / user.** Those files have no writer in this session under any outcome (they are
  the firewall the continuation prompt's stop-only path protects).

## Board mechanics (reuse the verified Wave-1 / re-adjudication mechanics)

- **Deliverables:** two new lowercase deliverable ids — suggested `eh-1-route-trust-pins` and
  `eh-2-route-attestation-pins` — each with its own board manifest (pattern:
  `manifest/v2-wave0-L1.yaml` shape; adopter-conformance: `artifacts` needs `spec` + `retro` keys,
  verdict paths need a literal `<phase>` placeholder), dispatch intents/results and a receipt
  inventory under `review-board/`, and a D.6 gate artifact (Template 07).
- **Roster** (author family `anthropic` excluded — Claude authored the fixtures): **codex (openai)
  + gemini-via-AGY (google) + attested-glm (neuralwatt-via-opencode)** = 3 distinct eligible
  families. Attested-GLM dispatch is the literal model: `--family glm --model glm-5.2
  --expected-cli opencode`; intent carries `evidence_trust_tier: attested-third-party`,
  `route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false`,
  `expected_cli: opencode`, lowercase `deliverable_id`, + the same-capture live-probe sidecar.
- **Phases:** `verify-lifecycle --mode strict-p3` hard-requires **B.1 + D.2 + D.5** — run all
  three per board (B.1 = pins-vs-module-contract design review: do the pins cover the trust /
  attestation walls the proposal names?; D.2 = fixture code correctness; D.5 = verifier — the
  fixtures run green and fail when they should). If a fixture-only deliverable makes a phase
  awkward, surface it as a framework question rather than relabeling.
- **Dispatch + prompt discipline:** follow the **"Board-execution learnings (Wave 1)"** section of
  `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md` verbatim (GLM stdout-verdict / no-fence /
  no-file-write / no-long-tokens discipline; gemini no-shell discipline; codex `family: codex`
  hardcode; fresh throwaway `XDG_DATA_HOME` per board; round-2 reset protocol; committed
  `.raw/` + `.route-attestation/` + `.prompts/` sidecars). Note: a GLM reviewer that RUNS the
  fixture will echo long fixture filenames into its transcript and trip the attested-tier
  redaction scan — give it orchestrator-preflight run results and keep it to file reads +
  qualitative reporting.

## Exit / certification

Per board, the mechanical arbiters (two verifiers + the manifest-aware dispatch check):

1. `verify-family-dispatch.sh --require-complete --manifest <board>` per bundle (R30-B).
2. `verify-lifecycle.sh <manifest> --mode strict-p3` reports the final status string
   **`strict_p3_review_complete`** (it emits a status line — there is no literal
   `strict_p3_certified: true` output; the ≥3-family floor is `verify-p3.sh`'s).
3. `verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>` exit 0
   (the final-approval artifact path is a REQUIRED positional; `--manifest` may be omitted only
   when the artifact's `deliverable_manifest_path` frontmatter resolves the manifest).

Then: (a) update the EH register rows (`docs/trackers/engineering-health.md`) — EH-1/EH-2 →
board-ratified with board ids + verdicts; EH-5/6/7 → reviewed; these rows are THIS session's
writes; (b) **propose** closure of #133–#137 with the evidence links — closure itself is
maintainer-deferred; (c) surface the branch/PR to the Meta Orchestrator / user — **never
auto-merge**. Status language is exact: `strict_p3_review_complete` per ratified board, or
`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`
— and provider-limited ratification does NOT satisfy the RP-3 entry criterion without an explicit
user decision.

## Stop conditions

Halt + surface on: a module-level (trust-predicate) finding — do not edit `route_trust.py` /
`route_attestation.py`; GLM genuinely down after honest diagnosis (remember the 2026-07-02 local
`XDG_DATA_HOME` misdiagnosis pattern — upstream was healthy; probe with a fresh data dir before
declaring the provider down) → provider-limited language + queue re-adjudication
(`scripts/verify-re-adjudication.sh`), never faked cardinality; any historical-receipt restamp;
scope creep beyond the five register rows; the circuit breaker (3 halts on the same
`(deliverable, phase, role, family)` tuple).

## How to start the session

1. Open a new session in this repo (`/Users/jonathanoh/Developer/workspaces/llm-dev-framework`).
2. **Activate Ontos** per `AGENTS.md` (`ontos activate`, confirm `Loaded: [ids]`).
3. Paste:

> You are the **per-deliverable Orchestrator for the engineering-health EH-1/EH-2 ratification
> boards + EH-5/6/7 light reviews** — not the Meta Orchestrator, and not the Wave-2 Orchestrator.
> Execute `docs/v2/handoffs/2026-07-02_eh-ratification-kickoff.md` end to end: re-review the
> merged PR #132 fixtures for certification (never re-author them; never touch
> `route_trust.py`/`route_attestation.py`), run the two strict-P3 boards (B.1+D.2+D.5; codex +
> gemini-via-AGY + attested-glm, author family `anthropic` excluded) and the three light reviews
> at their register tiers, certify with `verify-family-dispatch --require-complete --manifest` +
> `verify-lifecycle <manifest> --mode strict-p3` (`strict_p3_review_complete`) +
> `verify-d6-gate.sh --strict-p3 --manifest <board-manifest> <d6-final-approval-artifact>`,
> update the EH register rows, propose (don't perform) closure of #133–#137, and surface for user
> merge authorization. **GLM dispatches are serialized globally and lock-enforced: hold the
> `/tmp/llm-dev-glm-dispatch.lock` mkdir-mutex around every attested-GLM dispatch (protocol:
> wave-2 kickoff learning #4).** Apply the Wave-1 board-execution learnings in
> `docs/v2/handoffs/2026-07-02_wave-2-kickoff.md` before your first dispatch.
