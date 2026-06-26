---
id: v2-wave0-freeze-gate-report
type: handoff
role: freeze-gate-report
audience: meta-orchestrator
status: awaiting-user-merge-authorization
date: 2026-06-23
---

# v2 Wave 0 — Freeze-Gate Report (recommendation-only)

Per-wave Orchestrator → Meta Orchestrator. **Wave 0 is at the freeze gate; the merge to `main`
requires explicit user authorization (M-A4). NOT auto-merged.**

## §9 Final report

```
wave: 0 (contract freeze)
frozen_tree: v2/wave0-integration = PR #106 head   # contract content through the ChatGPT-P1 L2 digest fix; intermediate freeze points were 67902bb6 (D.4) and 9879ec04 (L1 round-3) — those SHAs are historical, NOT the current head
contracts_frozen: [W0-L1, W0-L2, W0-L3, W0-L4, W0-L5]
board_verdicts:
  A (W0-L1 run-state + W0-L4 receipt-binding): round-3 hardened (see Round-3 addendum); recommendation-only
  B (W0-L2 coverage):                          Request-changes (peer Concur; adversarial/verifier residual)
  D (W0-L3 capability):                        Concur (clean, 3/3)
  L5 (.framework-version lock format):         frozen; light review only (no dedicated board)
strict_p3_certified: false   # per board — provider-limited, see below
reconciliation_checkpoint: passed
negative_fixtures_present: yes   # six fail-closed LIVE: SC-2, SC-3b, SC-7, SC-9, no-restamp tamper, no-secrets-in-state. SC-3a is shape+exit-only (drift-enforcement is Wave-1, no-op proxy today) — NOT counted in the six; see caveat below.
verify_all: green-deterministic   # full verify-all.sh exit 0 at 5e3bc46c; now unrunnable-to-completion here (F-D agy-auth hang; F-D fix = #109, which Wave-1 Phase-U U3 wraps in a `timeout` → runnable again). Tree confirmed green via deterministic checks + per-bundle verify-family-dispatch --require-complete (all 3 OK)
grandfathering_proven: yes   # SC-7: every existing receipt validates unchanged; no restamping
blocked_or_surfaced: [gemini-auth-dead, attested-GLM-redaction-false-positive, attested-GLM-I92-hang, residual-L1-L2-enforcement-boundary]
ready_for_wave_1: conditional   # see "What this freeze is / is not"
merge_decision: awaiting-user-authorization
```

## External review (ChatGPT, PR #106 @ 499fc968) — dispositions

ChatGPT reviewed the PR and recommended holding the freeze until the L2 digest issue is fixed and the
evidence is relabeled. Dispositions (the three evidence lanes ChatGPT asked for are now explicit:
**attempted plan** → `review-board/v2-wave0-boards-DISPATCH-PLAN.md` banner; **actual evidence
accepted** → this report + the per-bundle/deterministic checks; **known framework defects** → F-A..F-D
below + filed follow-up issues):
- **P1 #1 (L2 digest non-injective) — FIXED.** Length-prefixed `review_scope_digest` + NUL-delimited
  tree digests (injective by construction); new `examples/v2-wave0-l2-digest-injectivity-fixture.py`
  proves the reviewer's two collision cases now differ + witnesses the old encoding collided.
- **P1 #2 (overstated "verify-all green") — FIXED (relabel).** This report, the tracker, and the
  manifest `G-test-1` gates now state the freeze rests on the deterministic subset + explicitly
  failed/unrunnable probes, not a full-suite green (see the Verification caveat below).
- **P2 #3 (stale strict-P3 DISPATCH-PLAN + manifests) — FIXED.** DISPATCH-PLAN banner marks it the
  superseded attempted plan + an actual-execution-record; manifest `G-verdict-1` gates relabeled to
  codex-anchored recommendation-only (`gte:2` B.1 codex artifacts, not `gte:3` families).
- **P2 #4 (stale SHA provenance) — FIXED.** §9 `frozen_tree` now names the PR head + flags 67902bb6 /
  9879ec04 as historical intermediate points.
- **P2 #5 (cli-probe agy-auth hang / r27 PATH) — TRACKED as F-D** (not fixed in this contract-scoped
  PR; follow-up framework issue, since editing `cli-probe.sh` is out of the Wave-0 contract scope).
- **P3 #6 (L3 SC-2 "future work" drift) — FIXED.** L3 spec now says the SC-2 fixture ships + is
  verified in this freeze.

**Round 2 (ChatGPT re-review @ c4fa4fbb) — cleanup done:** (a) the manifest `G-test-1` gates no
longer *command* the unrunnable `verify-all.sh` — they now run the new **`scripts/verify-wave0-deterministic.sh`**
wrapper (the runnable deterministic merge-evidence gate; exit 0 only if the checks actually verified);
(b) the L2 digest-injectivity fixture is now also registered in `verify-coverage.sh` (so it runs in
the deterministic gate, not only `verify-all.sh`); (c) the last stale "`verify-all`-green" shorthand in
the recommendation section is relabeled "deterministic-subset green."

## What this freeze is / is not

**Is:** the five v2 state contracts frozen as board-reviewed schemas + DDL + contract docs +
negative fixtures, **green on the deterministic verification subset** (`verify-schema` /
`verify-frontmatter` / `verify-run-state` / `verify-coverage` / `verify-capability` + per-bundle
`verify-family-dispatch --require-complete`, all confirmed by the external reviewer too), SC-7
grandfathering proven, all hard-walls intact (two-ledger wall, write-once `route_resolution`, L3
no-`evidence_trust_tier`/no-receipt-FK, coverage-never-relaxes-`strict_p3_core`). Two D.4 fix rounds
+ a round-3 L1 hardening + the ChatGPT-P1 L2 digest-injectivity fix hardened the contracts
substantially against real review findings.

**Verification caveat (honest):** the FULL `verify-all.sh` is **NOT verifiably green at the PR head**
on this host — it is unrunnable to completion (F-D: `cli-probe.sh`'s `agy auth status` hangs with no
timeout), and the live-agent probes (`model-routing-neuralwatt-opencode-live-probe.py`,
`model-routing-strict-p3-attestation-fixture.py`) SKIP/fail without live creds. The freeze
recommendation rests ONLY on the deterministic subset above + the explicitly failed/unrunnable
probes — not on a full-suite green. (Full `verify-all` was last green at `5e3bc46c`, before F-D
manifested.)

**Is not:** strict-P3 certified. This is **recommendation-only** (`merge_authority:
recommendation_only`, `strict_p3_certified: false`) — see provider reality below — **with residual
L1/L2 findings documented as Wave-1 enforcement requirements** (below). A reviewer Concur was reached
only on L3 (3/3) and L2-peer; L1 and L2-adversarial/verifier remain "Request changes."

## Provider reality (why recommendation-only)

Strict-P3 needs ≥3 distinct non-author eligible families. On this host, author-family `anthropic`
excluded:
- **codex (openai)** — reliable; the only fully usable review family.
- **gemini (google)** — **unavailable**: gemini-direct CLI auth is dead (`IneligibleTierError`,
  Google free-tier Code Assist client deprecation → Antigravity migration); the AGY substrate
  **hangs** (~1.5h) on verdict-shaped dispatches (I92 stdin-detachment).
- **glm (neuralwatt, attested)** — **unusable for these reviews**: although the attested route
  derives `attested-third-party` and produces excellent reviews, its evidence **fails the
  attested-route redaction gate** — `route_redaction.py` flags long file-paths + git SHAs in review
  content as high-entropy secrets (false positive); it also hung ~1.5h once. Both are framework
  defects out of Wave-0 fix scope.

Per operator decision (2026-06-22) Wave 0 ran the boards **codex-anchored recommendation-only** rather
than dropping silently. GLM's earlier adversarial findings (including a unique JSON-text-blob wall
gap) were incorporated into the D.4 fixes before GLM was set aside.

## Per-board detail

- **Board D — W0-L3 capability: Concur ×3.** D.4 moved `prompt_shape` to L1 dispatch-time (SC-5),
  froze the composition lattice + `min()` clamp, defined missing-data semantics, and anchored
  fingerprint invalidation as an external invariant. Hard wall verified (no `evidence_trust_tier`,
  `additionalProperties:false` everywhere, SC-2/SC-9 fixtures pass).
- **Board B — W0-L2 coverage: peer Concur; adversarial + verifier Request-changes (residual).**
  D.4 made absent-state fail-closed, made any `sha_ack_override` force `coverage_complete:false`,
  required closure-proof fields for `coverage_complete:true`, and canonicalized the digest preimages.
  Residual (minor/major): a `coverage_complete:true` record can still carry `path_coverage:[]` or a
  `reviewed:false` row and validate — reviewer explicitly notes this **does not relax
  `strict_p3_core`** (the Wave-1 derive-never-trust rule prevents a strict bypass); it weakens the
  schema's "affirmative proof" framing. → **Wave-1 must DERIVE/verify `coverage_complete`, never
  trust the self-asserted boolean** (documented in the L2 spec).
- **Board A — W0-L1 run-state + W0-L4: Request-changes ×3 (residual).** D.4 closed the cas_predicate
  conditionals (+ first-append `const 0`), the composite-FK spine NULL-bypass (cross-run mixing now
  rejected), the RFC-8785 `route_resolution_sha256` preimage, the DDL hash CHECK, the coverage
  dependency, and the L4 dangling-hash policy. Residual codex-flagged blockers/majors are the
  **Wave-0/Wave-1 enforcement boundary**: the declarative DDL cannot fully mirror the YAML event
  matrix (e.g. per-`event_type` required-field CHECKs, write-time hash-presence). The contract now
  **documents these as Wave-1 write-path requirements** (every `run_event_log` insert MUST validate
  against `run-state.schema.yaml` before persistence) — the reviewers' own offered resolution.

## Residual findings → Wave-1 must-address (carried, not lost)

1. **L1**: declarative DDL ≠ full runtime enforcement. Wave-1 write path MUST validate every
   `run_event_log` insert against the YAML event matrix + enforce hash presence/`at_sequence`
   arithmetic (draft-07/SQLite cannot express these). Contract documents the requirement.
2. **L2**: Wave-1 MUST derive/verify `coverage_complete` from the proof fields, never trust the
   boolean; `path_coverage` completeness is a derive-time check. Does not affect `strict_p3_core`.
3. Full per-finding detail: `review-board/v2-wave0-L{1,2,3}-{B.1,D.5}-codex-*.md`.

## Framework defects surfaced to the Meta Orchestrator (Wave-0 byproduct, not Wave-0 fixes)

- **F-A: gemini-direct auth dead** (Google free-tier deprecation) — review-board loses the google
  family until migrated; AGY is not a verdict-shaped substitute.
- **F-B: AGY I92 stdin hang** on verdict-shaped dispatches (~1.5h) — needs the I92 stdin-detachment
  fix to make AGY usable for verdict-shaped reviews.
- **F-C: `route_redaction.py` long-path/SHA high-entropy false-positive** blocks attested-route
  (GLM) evidence on any schema/path/hash-heavy review — needs a path/SHA-shape exemption for
  free-text attested evidence so the attested-GLM 3rd-family route is usable for strict-P3 boards.
- **F-D: `cli-probe.sh` `agy auth status` hangs with no timeout.** The r27/agy fixtures inside
  `verify-all.sh` shell out to `agy auth status`, which never returns when the AGY/gemini auth
  environment is broken — so `verify-all.sh` hangs indefinitely (observed: an 8-hour stuck run, and
  3-day-old stuck runs from prior sessions). Needs a timeout on the agy-auth probe. Until then,
  green is confirmed on this host via the deterministic checks (`verify-schema`/`verify-frontmatter`/
  `verify-run-state`/`verify-coverage`/`verify-capability`) + per-bundle `verify-family-dispatch
  --require-complete`, per the branch-hygiene playbook.
- **Filed as follow-up framework issues:** #107 (F-A gemini auth + F-B AGY I92 hang), #108 (F-C
  route_redaction long-path/SHA false-positive), #109 (F-D cli-probe agy-auth hang / r27 PATH).
- Until F-A/F-B/F-C are fixed, this host cannot field a genuine ≥3-family strict-P3 board (and F-D
  blocks full `verify-all`); Wave-0 contracts can be **re-adjudicated to strict-P3** once they are.

## Frozen-contract provenance

- Integration branch `v2/wave0-integration @ 67902bb6` (base `origin/main` 5b97135e).
- Lineage: W0-T0 `v2/schema-arch` d7a13cad → contract worktrees v2/c1-durable-state, v2/c2-coverage,
  v2/rp2-capability (homes) → integrated → D.4 round-1 + round-2 → codex-anchored board.
- Green on the **deterministic subset** (`scripts/verify-wave0-deterministic.sh` — the runnable
  merge-evidence gate); the **six live §5 negatives fail-closed** (SC-2, SC-3b, SC-7, SC-9,
  no-restamp tamper, no-secrets-in-state) — **SC-3a is shape/exit-only**, drift-enforcement is Wave-1
  (see the SC-3a caveat above), so it is NOT counted among the fail-closed six; SC-7 proven. (Full
  `verify-all.sh` unrunnable here — F-D / #109.)
  - **SC-3a caveat (post-merge follow-up):** the coverage-drift fixture freezes the gate's *shape +
    exit contract*, not live drift-enforcement — drift-enforcement is a Wave-1 derive-time check, so
    SC-3a is a **no-op proxy today** (its own GUARDRAIL in `examples/d6-strict-fixture-coverage-drift.md`
    + the L2 spec disclose this; it is **not** enforced by `verify-d6-gate.sh`). The other six
    negatives fail-closed in the live sense.

## Round-3 addendum (user-requested 3rd L1 round, 2026-06-23) — frozen tree now `9879ec04`

Per the user's freeze-gate choice ("hold for a 3rd L1 review round"), L1 received a 3rd round. The
round-3 codex **peer** reviewed the round-2 L1 schema and **confirmed all round-1/round-2 fixes
resolved**, surfacing 3 residual DDL-only items — all now **closed and deterministically verified**
in `manifest/run-state.ddl.sql`:
1. **NOT NULL on all text PKs** (`route_resolution_sha256`/`run_id`/`dispatch_id`/`attempt_id`) —
   SQLite rowid non-INTEGER PKs otherwise accept NULL (content-address bypass). Repro now rejected.
2. **Event-type CHECK matrix** mirroring the YAML schema (`route_resolved`/`attempt_*`/
   `dispatch_created`/`operator_decision` required fields) — a route-less `route_resolved` event is
   now DDL-rejected.
3. **STRICT tables** (SQLite ≥ 3.37) — integer ordering columns (`sequence`/`next_sequence`) reject
   non-integer values (`0.5` now rejected); closes the dynamic-typing class.
Verified on sqlite3 3.51: DDL loads, all 3 repros rejected, happy-path inserts, `verify-run-state`
exit 0, and the round-1/2 fixes (composite FK spine, hash CHECKs, CAS conditionals) intact.

**Environmental ceiling reached — no further boarding is possible on this host.** The round-3
**adversarial + verifier** dispatches, and any further board round, **could not run**: during round-3
the **codex** review CLI hung for 68 minutes producing 0 bytes (saturated by the concurrent
company-os session) — joining the already-blocked **gemini** (auth dead, F-A) and **attested-GLM**
(redaction false-positive F-C + I92 hang F-B). All three external review families are now unusable
here. The 3 round-3 DDL fixes are therefore **applied + deterministically verified + peer-confirmed
(items 1–2) / peer-prescribed (item 3)**, but **not independently re-boarded by a full 3-lens panel**.

Net: across rounds 1–3, L1 received a full GLM+codex board (r1), a full codex board (r2), and a codex
peer (r3); the contracts are substantially hardened. The board cycle cannot continue on this host
until the CLI environment is healthy (concurrent-session contention clears) and F-A/F-B/F-C are fixed.

## Recommendation to the user (merge decision is yours)

The contracts are materially hardened across 3 review rounds, **deterministic-subset green**
(`scripts/verify-wave0-deterministic.sh`), L3 clean, L2 peer Concur, and L1's converged DDL residuals
closed + verified. The board cycle has hit the environment's
ceiling (all external review CLIs unusable). Options:
1. **Authorize merge to `main` recommendation-only** (recommended given the ceiling) — Wave 1 proceeds
   against the frozen, hardened contracts and discharges the documented Wave-1 enforcement
   requirements; re-adjudicate to strict-P3 once the environment is healthy and F-A/F-B/F-C are fixed.
2. **Hold for strict-P3** — pause Wave 0 until the CLI environment is healthy + F-A/F-B/F-C are fixed,
   then run a genuine ≥3-family board (incl. a clean L1 adversarial/verifier re-board) before any
   merge. (No further boarding is possible until then.)
