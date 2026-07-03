---
id: v2-wave-2-retrospective
deliverable_id: v2-wave-2
deliverable_id_note: "synthetic wave-rollup id; not a registered slice (rollup of the registered slice deliverables v2-wave2-rp2, v2-wave2-rp4, v2-wave2-i94)"
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-03
depends_on:
  - v2-implementation-tracker
  - v2-wave-2-kickoff-handoff
---

# Retrospective — v2 Wave 2 (Capability Cache Write-Path + Hygiene)

Phase-E retrospective (Template 08, `retro_shaped` per V2-I90 — NOT verdict-bearing).
Written after merge, reading the tracker, canonical verdicts, fix summaries, the D.6 gates,
the Meta adjudications, and commit history. It documents orchestration learnings; it does
**not** re-review the code.

## Context

Wave 2 persisted the W0-L3 capability records into a durable cache (T1 / `V2-RP-2`, Board D,
folds EH-4) and extended `route_redaction` secret-hygiene from the route profile to the
capability cache + run-state snapshots (T2 / `V2-RP-4`, Boards A+D, folds EH-3), plus a
template-only handoff hardening (T3 / `V2-I94`, light + D.6). Author family `anthropic` was
excluded from every reviewer slot; boards ran **codex** (openai) + **gemini-via-AGY** (google)
+ **attested-GLM** (`neuralwatt-opencode-glm-5-2-v1`) across **B.1 + D.2 + D.5**. Merged
2026-07-03 as PRs #144 (`bff842f7`), #146 (`0c40e0c0`), #145 (`32dd94eb`), #147 (`79701bb4`).

## Metrics

- **Phases executed:** 0 (prereq/GLM-health) → C (author) → B.1 + D.2 + D.5 (strict slices) →
  D.3 (consolidate) → D.4 (fix) → D.6 (gate) → integration merge → **two Meta re-review
  rounds on the G1 defect** → E (this retro).
- **Slices merged:** 4 PRs (T1 strict-P3, T2 strict-P3, T3 light, tracker docs).
- **Boards:** T1 Board D (3-family B.1+D.2+D.5); T2 Boards A+D (3-family B.1+D.2+D.5); T3 light + D.6. All strict slices reached `strict_p3_review_complete`; all D.6 gates PASSED.
- **Halts (Template-00 classes):** 0 blocking. No `scope-violation` / `spec-defect` / `tool-gap` halt fired; scope-locks held (`route_trust.py` + `run_state_store.py` byte-unchanged the whole wave).
- **Real bugs caught pre-merge:** **7 fixed + 1 accepted should-fix + 1 Meta-gating defect.** T1: RP2-B1-01 (restamp bypass), RP2-B1-CX-01 (missing W0-L3 shape gate). T2: D2-CODEX-001/002/003/004 + RP4-001 (invisible-splice / URL-fragment / cli-probe PGID / JSON-string comment-key). Deferred: D2-CODEX-RP4-002 (visible combining-mark). Post-board: **G1** (shared-scanner un-grandfathers committed receipts).
- **Fix loops:** T2 D.2 ran 4 codex rounds; G1 = a D.4 round + a 3-family delta D.2/D.5 re-review; then a Meta re-review **round 2** (closed-set pin + D.6 regen + fold-ins).
- **Final-approval gate outcome:** PASSED (all slices); regenerated once for T2 to reflect the G1 delta honestly.

## What went well

- **Observation:** Author-excluded 3-family strict-P3 boards caught real, non-obvious bugs the author would not have. **Evidence:** codex B.1 found the T1 restamp bypass (RP2-B1-01) and the missing W0-L3 shape gate (RP2-B1-CX-01) *at the design board, before code hardened*; codex D.2 found the invisible default-ignorable splice class (D2-CODEX-001/003). **Generalizable?** yes — keep the design-board (B.1) as a first-class bug surface, not a rubber stamp.
- **Observation:** Scope-locks held under sustained pressure. **Evidence:** `route_trust.py` + `run_state_store.py` byte-unchanged vs `origin/main` across the entire wave (cardinality assertions + regression guards; re-verified post-merge). The C1 spine and the trust firewall were never touched even while T2 rewrote the shared scanner. **Generalizable?** yes — the "sole-writer + forbidden_paths byte-unchanged" manifest pattern is worth inheriting verbatim.
- **Observation:** The B.1 design board is where a genuinely hard architectural call got ratified cleanly. **Evidence:** the Q10 cache-expiry decision and the persistence deviation (below) were both adjudicated at T1's B.1 by all three families, not deferred or unilaterally chosen.
- **Observation:** The hash-pinned at-rest exemption fixed G1 without weakening the scanner or restamping a single historical receipt. **Evidence:** post-merge integration sweep = **0 route-redaction violations** across all bundles incl. eh-1 + wave1-RP4, with `scan_text_for_secrets` byte-unchanged; §8/§11 restored **through the `verify-family-dispatch` committed-artifact re-scan** (the path the defect surfaced on). **Caveat (not fully general):** the exemption is not yet hooked into `verify-lifecycle --mode strict-p3`'s re-scan sites, so grandfathering is **incomplete on the lifecycle path** — the historical wave1-RP4 receipts still fail there (~62 route-redaction violations). Tracked as **#153**; not Wave-2-attributable to fix (the lifecycle re-scan hook is the follow-up).

## What hurt

- **Observation:** A shared-scanner hardening retroactively failed `verify-family-dispatch` on FOUR committed historical GLM bundles (the **G1 defect class**). **Evidence:** Finding B / Meta adjudication; `eh-1-route-trust-pins-D.2-glm-peer` (PR #142) + `v2-wave1-RP4` B.1/D.2/D.5. **Root cause:** illustrative fake secrets (`#api_key: <lit>`) baked into historical review prose validated clean before T2 tightened the KV scanner; a stricter shared scanner un-grandfathers frozen receipts (breaches §8/§11; editing them is a §2 hard stop). **Mitigation applied:** a hash-pinned, **at-rest-only** exemption consulted by exactly one new function (`scan_committed_artifact`) wired into the committed-file re-scan only — never capture-time, never the cache/run-state persist path; void-on-edit; 3 negative fixtures. **Framework update:** new principle — *hardening a shared verifier over frozen inputs must ship with a grandfather mechanism that is context-gated on the call path, not on content* (see recommendations).
- **Observation:** My first G1 disposition ("accepted exemption + tooling follow-up") was **insufficient** and I under-reported the blast radius (missed eh-1 from a sibling PR). **Evidence:** Meta merge-gating G1. **Root cause:** I A/B'd only my slice's own artifacts, not the full integration tree. **Mitigation applied:** Meta forced the correct in-slice fix; I now A/B the FULL integration tree (clean `origin/main` + slice merge) before classing a scanner change as clean. **Framework update:** none needed in a template — this is an orchestrator-discipline learning (saved to memory).
- **Observation:** The regenerated-artifact discipline is easy to miss. The T2 D.6 final-approval **predated** the G1 fix and described D.5 as all-Approve, contradicting the committed codex D.5. **Evidence:** Meta re-review round-2 Major M2. **Root cause:** a D.6 gate that passes on structured rows + lifecycle delegation does NOT catch stale *prose*. **Mitigation applied:** regenerated the final-approval to state the D.5 outcome honestly (codex Request-changes adjudicated resolved). **Framework update:** after any D.4 fix that materially changes the board, **regenerate** the D.6 artifact; a gate-green artifact can still be prose-stale.
- **Observation:** GLM (attested tier) is a strong adversarial reviewer but operationally expensive and discipline-fragile. **Evidence:** repeated F35 shape-invalid failures (prose narration; ≥40-char fixture-filename tokens tripping attested redaction; missing `## Verdict`), serial ~15 min/dispatch under the mkdir-mutex. **Root cause:** attested-tier redaction + strict verdict shape vs a chatty model. **Mitigation applied:** hardened every GLM prompt (frontmatter-first, no long tokens, verdict-to-stdout-only) — captured in memory. **Framework update:** fold the GLM prompt-discipline checklist into the dispatch template's GLM branch.
- **Observation:** I mis-attributed a `verify-all` red to the `s6a-wrapper-peer` / `model-routing-strict-p3-attestation-fixture` as "pre-existing on `origin/main` (#143)." **Evidence:** the RETRACTED bullet in the #147 tracker — Meta re-review could not reproduce it (the fixture passes rc=0 standalone on BOTH `origin/main` and the integration tree, and the #143 over-acceptance defect cannot mechanically cause a validation FAILURE). **Root cause:** three sessions were dispatching concurrently at the time; the red was an unreproduced single-environment transient that I pinned to a named fixture. **Mitigation applied:** retracted the attribution in the tracker; the real #143 defect was separately fixed + closed via #148. **Framework update:** orchestrator discipline — **do not attribute a concurrent-session transient to a fixture; reproduce a red in isolation before pinning it to a named cause** (saved to memory).

## Surprises

- **Observation:** The directory-wide `verify-family-dispatch --require-complete` sweep exits non-zero on a LARGE pre-existing R30-B/pending backlog. **Evidence:** identical rc=1 on clean `origin/main` (a212945a); every pre-#120 GLM `artifact_source=worker_file` receipt + legacy gemini/pending bundles. **Implication:** it is **not** a Wave-2 defect (zero route-redaction violations there — G1 grandfathering is orthogonal to R30-B), it is invisible to `verify-all` (whose vfd leg runs self-fixtures, not a dir sweep), and it needed its own tracked issue (#149) rather than folding into the wave. Doctrine sibling to G1: a later-hardened verifier vs frozen inputs, different dimension.
- **Observation:** The closed-set drift-pin caught a subtle attack in adversarial testing that the count check alone would miss. **Evidence:** a duplicate `- path:` line with an identical hash dedups to 9 in the parsed dict (count passes) but is caught by the raw `- path:` line-count guard. **Implication:** allowlist pins need both a parsed-set check and a raw-line check.

## Framework learnings (7 subsections)

### 1. Token-fill friction
Low. The manifest/artifact tokens were reused from Wave-1 v1.14.0 patterns. The one friction: the retro/final-approval templates use section names (`## What worked`) that are NOT the `retro_shaped` validator's recognized set (`## What went well | ## What hurt | ## Carry-forward`) — this retro uses the recognized headings to satisfy V2-I90. Worth reconciling Template 08's prose headings with the validator vocabulary.

### 2. Template gaps
Two real gaps. (a) No template step says "after a material D.4 fix, REGENERATE the D.6 final-approval" — the stale-prose class (G1 M2) slipped through a gate-green artifact. (b) No template guidance on grandfathering when a **shared verifier** is hardened — the G1 pattern (hash-pinned at-rest exemption + closed-set pin) should become documented doctrine so the next wave doesn't rediscover it under a merge-gating defect.

### 3. Multi-family dispatch friction
codex (openai): reliable, hardcode `family: codex` or it writes `family: openai`; characteristically does NOT converge to Approve on open-ended security surfaces (the D2-CODEX-RP4-002 visible-obfuscation tail) — the consolidator must adjudicate that tail with operator sign-off, which worked. gemini-via-AGY: file-reads-only, no shell (shell → narration breaks F35 stdout); frontmatter-first fixed its shape failures. attested-GLM: excellent adversarial signal (independently classed the combining-mark class as F1 informational, corroborating the codex-tail deferral) but slow (~15 min, serial under the lock) and F35-fragile (see What-hurt). No provider outage this wave (the Wave-1 `server-5xx` was a local OpenCode-DB misdiagnosis; live-probe healthy).

### 4. Verify-script accuracy
`verify-d6-gate` + `verify-lifecycle --mode strict-p3` were accurate and load-bearing (they gated the honest cert). `verify-all` stayed green on the credential-free subset (sole non-green = operator-local live-probe) and correctly does NOT sweep the real bundle directory — but that same property makes it BLIND to the pre-existing R30-B backlog (#149), which only the directory-sweep/manifest-aware vfd form surfaces. Not a false positive; a coverage gap tracked in #149. The closed-set fixture (M1) is a new, effective drift-pin over the exemption allowlist.

### 5. Manifest / schema ergonomics
Good. `cardinality_assertions` as code-only greps + the `sole-writer/forbidden_paths byte-unchanged` pattern carried the scope discipline mechanically. One gap the G1 round exposed: the manifest had no assertion that the exemption registry is a CLOSED SET — added as a cardinality assertion + fixture in round 2. Recommend that any hash-pinned allowlist ship a closed-set assertion from the start.

### 6. Concrete v(N+1) recommendations (ranked)
1. Target: `templates/14-fix-summary` (or `07-final-approval-gate`). Change: add a mandatory "regenerate the D.6 final-approval after a material D.4 fix" step + a note that a gate-green artifact can be prose-stale. Rationale: G1 M2.
2. Target: framework doctrine (new principle) + `templates/03/05` dispatch. Change: document the shared-verifier-hardening grandfather pattern (hash-pinned at-rest exemption, context-gated on call path, void-on-edit, closed-set pin, delta re-review). Rationale: G1 defect class.
3. Target: `templates/03-phase-dispatch` GLM branch. Change: inline the GLM F35 prompt-discipline checklist (frontmatter-first, no ≥40-char tokens, verdict-to-stdout-only, no file write). Rationale: repeated GLM F35 failures.
4. Target: `scripts/verify-all.sh` or a new manifest-aware leg. Change: decide whether verify-all should surface the pre-existing R30-B backlog (#149) rather than leaving it invisible. Rationale: the #149 surprise.
5. Target: `templates/08-retrospective`. Change: align its section headings with the `retro_shaped` validator vocabulary. Rationale: subsection 1.

### 7. Parallel-execution friction
The three slices pipelined (C1 already merged, no critical-spine barrier) and ran concurrently with a sibling EH-ratification session sharing the GLM mkdir-mutex — the main friction was **GLM serialization wall-clock** (~15 min/dispatch, lock-shared) and **origin/main advancing twice** under two *different* sibling workstreams — **#141 (model-routing)** and **#142 (EH-boards)** (branches stayed clean; reconciled at merge). Tracker SHA staleness was handled by backfilling real merge SHAs into #147 before merging it last. No scope-isolation near-miss. (See also the What-hurt lesson on not attributing a concurrent-session transient red to a fixture — the retracted #143 s6a-fixture false-red.)

## Recommended framework updates

1. **Template 14/07** — mandate D.6 final-approval regeneration after a material D.4 fix (G1 M2).
2. **Doctrine** — codify the shared-verifier grandfather pattern (G1 defect class): hash-pinned at-rest exemption + closed-set pin + delta re-review; context-gate on the call path, never on content; the void-on-edit guarantee is anchored at the call-site raw-byte hash gate, not the exemption function's decoded-text hash.
3. **Template 03** — GLM F35 prompt-discipline checklist.
4. **verify-all** — resolve the #149 blindness (manifest-aware directory sweep or an explicit skip-log).
5. **Template 08** — reconcile headings with the `retro_shaped` validator vocabulary.

## Recommended manifest inheritance

Wave 3 should inherit: (a) the `sole-writer + forbidden_paths byte-unchanged` scope pattern; (b) code-only-grep `cardinality_assertions`; (c) author-family exclusion + the 3-family (codex/gemini/attested-GLM) roster; (d) for ANY hash-pinned allowlist, a **closed-set assertion + fixture from the start**. It should change: budget explicitly for GLM serial wall-clock, and stamp a consistent round number across artifact frontmatter + inventory + dispatch-result in delta rounds (the round-2 receipt-inventory addendum noted the inconsistency).

## Carry-forward (open items)

- **#149** — pre-existing R30-B (`artifact_source=worker_file`) directory-sweep backlog; era-gate R30-B per §11 grandfathering as a standalone verifier-behavior slice. NOT Wave-2 scope.
- **#150** — I91 multi-line shell-string / JS-template-literal tokenization residual in `grep-code-only.sh`; `wt-i91-parser` verifier-behavior slice at Wave-3 planning.
- **D2-CODEX-RP4-002** — visible combining-mark splice; accepted should-fix (unbounded visible-obfuscation class), tracked follow-up.
- **C1 raw-`sqlite3.connect` bypass** — documented deferred hardening; spine off-limits until C3; any clean non-spine mitigation routes through the Meta Orchestrator (#125 guard).
- **#153** — the G1 at-rest exemption is hooked into `verify-family-dispatch`'s committed-artifact re-scan but **NOT** into `verify-lifecycle --mode strict-p3`'s re-scan sites, so the historical wave1-RP4 receipts still fail through the lifecycle path (~62 route-redaction violations). G1 grandfathering is therefore **incomplete on the lifecycle path**; the fix is to hook the exemption into the lifecycle re-scan. NOT Wave-2 scope.
- **Adopter-registry governance (open question)** — the closed-set drift-pin hard-pins **9 framework-repo paths**; there is no path for a downstream **adopter** to grandfather *their own* historical receipts under the same doctrine. If the shared-scanner-hardening pattern generalizes, adopters need a per-repo exemption registry (or a documented convention) rather than a framework-repo-only allowlist. Route to the Meta Orchestrator as a governance decision before the pattern is reused.
- **EH-2 re-ratification (#134, OPEN)** — the `route_attestation.py` direct pins are still board-running; RP-3's B.1 entry criterion requires EH-2 ratified. Gates Wave-3 RP-3 (see next).
- **Wave 3 — Wave-2-owed prerequisites met, but not fully unblocked.** RP-2 merged (RP-3's data dependency) and RP-4 run-state hygiene merged (C3's dependency). **RP-3's B.1 is ADDITIONALLY gated on EH-2 re-ratification (#134), which is NOT yet ratified** (board still running). So: C3's Wave-2-owed prerequisite is met; RP-3 is Wave-2-unblocked but EH-2-gated. Do not read "Wave 3 unblocked" as unconditional.

## Q-decisions and deviations ratified this wave (for the record)

- **Q10 (cache-side expiry)** — ruling: **read-time invalidation, append-only, no delete/restamp** (a lookup misses on `now ≥ body.expiry` OR registry-fingerprint drift; freshness by supersession). Decided at T1's B.1 design board, recorded to the tracker.
- **B.1-ratified persistence deviation** — the durable cache is a standalone **content-addressed file store** under `.llm-dev/capability-cache/` + an append-only index (reusing the C1 content-address / secret-scan / no-raw-connect discipline), **NOT** the C1 SQLite store. The frozen `capability_record_ref` stays the advisory L1→L3 bridge (never an evidence path — SC-2 wall intact). Adjudicated at B.1 by all three families (codex ADJ-1 Pass, gemini Point 1, glm Ratify).
- **codex non-convergence tail** — D2-CODEX-RP4-002 (visible combining-mark) adjudicated an accepted should-fix by the consolidator with operator sign-off + cross-family Approve (gemini alignment, glm peer) + glm B.1 independent F1 informational classification. Not a merge blocker; a tracked follow-up.
