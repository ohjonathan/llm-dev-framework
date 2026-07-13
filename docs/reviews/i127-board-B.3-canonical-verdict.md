---
title: "i127-board B.3 — canonical verdict, B.1 round 1"
type: atom
status: completed
phase: B.3
deliverable_id: i127-board
---

# i127-board — B.3 canonical verdict (B.1 round 1)

**Verdict: B.1 does NOT certify. Phase C does NOT open.**

Two independent reasons, either of which is sufficient:

1. **Cardinality.** Only 2 of the 3 required counted non-author seats are
   countable. The Codex/GPT route is unavailable.
2. **Substance.** Both countable seats returned `Request changes` with blockers
   against the Phase-A spec. Each blocker was reproduced first-hand by the
   lifecycle operator. The spec at the B.1 target is materially unsound.

B.1 target SHA: `c23741dd9aef8b76b8809ed89a5175fabd56f038`
(Phase-A spec commit). Changed-path base: `eb3438393be3392fd9cbb168363ec6ee810b31b0`.

This verdict is authored by the Claude lifecycle operator. It is not a counted
seat and creates no external review evidence.

## 1. Seat-by-seat mechanical adjudication

| Seat | Family / CLI | Status | Countable |
|---|---|---|---|
| B.1 peer | Codex/GPT via `codex` 0.144.1 | **failed**, `exit_code=1` | **No** |
| B.1 alignment | Gemini via `agy` 1.1.1 | completed, `exit_code=0` | **Yes** |
| B.1 adversarial | attested GLM via `opencode` 1.17.18 / NeuralWatt | completed, `exit_code=0` | **Yes** |

`verify-family-dispatch.sh --require-complete` results:

- `B.1-gemini-*` → exit 0, `OK — 1 dispatches verified`
- `B.1-glm-*` → exit 0, `OK — 1 dispatches verified`
- `B.1-gpt-*` → **exit 1**, `FAIL result-status: result.status=failed`,
  `0 completed, 1 pending`

### Countable capture and receipt per seat

**Gemini/AGY alignment — countable.**
- capture id: `i127-board-B.1-gemini-alignment.r1.c20260713T184010Z.6827.197947ed1d44c77bf0202951a077d189`
- artifact: `review-board/i127-board/B.1-gemini-alignment.md` (F35-valid; verdict `Request changes`)
- receipt: appended to `review-board/i127-board/lifecycle-receipts.yaml`,
  `(B.1, alignment, gemini, round 1)`, `strict_p3_candidate: true`,
  template `review-board-alignment` 1.0.0
- evidence cap: `static-inspection`, truthfully declared by the seat. AGY carries
  no shell; the artifact claims no execution.

This is a **real, mechanically countable Gemini/AGY leg**, satisfying kickoff
acceptance item 10 — the prerequisite the later `i198-readj` slice depends on.
It routed through AGY with `family: gemini` and `expected_cli: agy`. No direct
Gemini CLI invocation, simulated transcript, stale receipt, or substitution was
used.

**attested GLM adversarial — countable.**
- capture id: `i127-board-B.1-glm-adversarial.r1.c20260713T184004Z.6413.a1b7eef038a417528e2785abb4978e93`
- artifact: `review-board/i127-board/B.1-glm-adversarial.md` (F35-valid; verdict `Request changes`)
- receipt: `(B.1, adversarial, glm, round 1)`, `strict_p3_candidate: true`,
  `evidence_trust_tier: attested-third-party`,
  `route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`,
  template `review-board-adversarial` 1.1.0
- resolved model `glm-5.2`; `advisory_only: false`; same-capture S6a live-probe
  sidecar bound under `review-board/i127-board/.route-attestation/`
- evidence cap: `direct-run`

**Codex/GPT peer — NOT countable.**
- capture id: `i127-board-B.1-gpt-peer.r1.c20260713T185403Z.11126.847d8227311c29f808c1edef4789fc32`
- result: `status: failed`, `exit_code: 1`. **No artifact was produced and no
  receipt was appended.**
- preserved raw stderr capture records the exact route failure:
  `ERROR: You've hit your usage limit. Visit https://chatgpt.com/codex/settings/usage to purchase more credits or try again at Jul 19th, 2026 12:00 PM.`
- The account is authenticated (`codex login status` → `Logged in using ChatGPT`).
  This is a provider **usage-limit exhaustion**, not an auth or configuration
  fault, and not a defect in the deliverable.

No receipt exists for the Claude family in any counted seat. Reviewer/author
overlap is absent.

## 2. Reproduced blockers against the Phase-A spec

Every finding below was **reproduced first-hand** against the shipped matcher and
against a working prototype of the spec's proposed design. None is accepted on a
reviewer's assertion alone.

### BL-1 — Deleting the negation window lets a real approval escape (dangerous direction)

Raised independently by **both** countable seats (Gemini finding 1/2; GLM F2).

The spec (§3.1) deletes the fixed 64-character lookback so the whole clause is
the negation scope. But `NO_AUTHORITY_RE` is an **unanchored substring search**
over that clause. With the window gone, an early `no + authority-noun` reaches
across a sentential connective and negates an unrelated positive authority verb
later in the same clause.

Reproduced (shipped → proposed):

| String | shipped | proposed spec |
|---|---|---|
| `No approval is granted ... context if the release is approved.` | CLAIM | **CLEAN (masked)** |
| `No approval exists for this ... artifact therefore the build is approved.` | CLAIM | **CLEAN (masked)** |

This is the §1 "missed positive claim" failure — the dangerous direction the
spec itself says drives every decision. It **falsifies the spec's load-bearing
safety sentence** in §3.3 ("only genuinely-negated prose can change verdict, and
only in the safe direction"). GLM's diagnosis is correct and precise: the union
property covers only *view addition*; the window deletion mutates the shared
negation helper used by **all** views, so it can suppress an existing view's
catch with no new view involved. The union argument does not cover it.

The operator additionally tested the obvious repair — enumerating the missing
connectives into the clause-boundary set (`if`, `unless`, `so`, `therefore`,
`otherwise`, `nor`, `until`, `when`, `thus`, `hence`, `instead`,
`consequently`). It closes those twelve, but GLM's "whack-a-mole" objection is
**confirmed**: `where`, `which`, `that`, `as a result`, `meaning`, and
`accordingly` still mask identically. Boundary enumeration is not a sound fix.

### BL-2 — The dash rule flags honestly-negated prose (correctness regression)

Raised by GLM (F3). Reproduced:

| String | shipped | proposed spec |
|---|---|---|
| `The release is not—approved.` | CLEAN | **CLAIM** |
| `The release is not--approved.` | CLEAN | **CLAIM** |

Reading a dash as a clause boundary "regardless of surrounding whitespace"
severs a typographic pause-dash between a negator and the verb it governs. This
is a CLEAN→CLAIM flip on honest prose — the false-positive direction, squarely in
#206 scope.

### BL-3 — The mandatory controls can pass vacuously

Raised by GLM (F4). Reproduced. The §7 contract counts *markers*; the only
anti-vacuity guard is the distance assertion on §4.1 example 2. A control such as
`No approval was issued for this advisory falsification review artifact.` is
CLEAN — but its negation-stripped twin is **also** CLEAN, because `issued` is
outside the outcome grammar. Nothing matched at all, so the control proves
nothing about negation while still satisfying the marker count.

GLM's proposed remedy is sound and is adopted as a requirement: **every CLEAN
control must carry a negation-stripped twin that CLAIMs.** (The operator verified
the spec's own §4.1 example 2 is non-vacuous under this test: its twin does
CLAIM.)

### BL-4 — Scope/contract inconsistency (accepted, non-blocking on its own)

Raised by GLM (F5) and Gemini (finding 3/4). The §6 non-goal "no general prose
normalization" is contradicted by a dash view that re-parses ordinary prose
punctuation; the shared-alternation refactor changes boundary semantics for all
inputs, not only dash cases; §7 requires 14 clause markers while §4 enumerates
only 7 examples; and §3.3 does not specify the new view's normalization output
precisely enough for two implementers to agree.

## 3. Disposition

The Phase-A spec must be revised before any B.1 round 2. The revision must at
minimum:

1. Bound the reach of `NO_AUTHORITY_RE` so an early `no + noun` cannot govern an
   authority verb that belongs to a different predicate — **without** restoring a
   fixed character window (kickoff acceptance item 1 forbids that) and without
   relying on connective enumeration (proven insufficient above).
2. Stop the dash reading from firing between a negator and the verb it governs.
3. Require a negation-stripped twin that CLAIMs for every CLEAN control.
4. Reconcile or withdraw the universal §3.3 safety claim, specify the new view's
   normalization exactly, and enumerate all 14 clause markers.

**No spec revision is committed in this round.** Per the kickoff, a change to the
spec or any other B.1-reviewed input requires freezing a new B.1 target and
rerunning **all three** B.1 seats; stale-target concurrence is not transferable.
The Codex/GPT route cannot be dispatched until its usage limit resets on
2026-07-19, so a compliant three-family round 2 cannot be run now. Committing a
revised spec and re-boarding only the two available families would manufacture
exactly the stale/partial concurrence the kickoff forbids.

Control therefore returns to the Meta Orchestrator at the kickoff §5 authorization
gate with the exact status
`provider_limited_authorization_required`.

All evidence — including the failed Codex capture, both countable receipts, and
both reproduced blockers — is preserved and committed.
