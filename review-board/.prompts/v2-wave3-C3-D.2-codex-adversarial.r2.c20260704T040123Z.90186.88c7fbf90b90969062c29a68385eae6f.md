# Board C (C3) — ADVERSARIAL review — V2-C3 state-bug closures #88/#89/#93

You are the adversarial reviewer for the v2 Wave 3 **C3 state-bug closures** (#88 prior-round rebind / #89 cross-run in-flight registry / #93 `.framework-version` lock). Author family = anthropic (excluded). The deliverable is in THIS worktree — read AND run these files (sparingly-read list, each with a one-line relevance note):
- `scripts/_lib/run_state_recovery.py` — read-only four-state recovery classifier.
- `scripts/_lib/run_state_registry.py` — #89 cross-run in-flight registry.
- `scripts/_lib/run_state_retrieval.py` — #88 receipt to attempt-chain retrieval.
- `scripts/_lib/run_state_cancel.py` — forced-cancel append sequence.
- `scripts/_lib/run_state_posture.py` + `scripts/verify-run-state.sh` — verify-all posture + C1 gates.
- `scripts/_lib/run_state_version_lock.py` — #93 W0-L5 per-slice check.
- `scripts/_lib/run_state_store.py` — the frozen engine (additive read-only accessors only, e.g. `resolution_by_hash`).
- FIXTURES (run them): the three `examples/v2-wave3-c3-*` fixtures.
- FROZEN (must be byte-unchanged): `manifest/run-state.schema.yaml`, `manifest/run-state.ddl.sql`, `manifest/run-state.triggers.sql`, `scripts/_lib/route_trust.py`.
- SPECS: S1 `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` (§4.1-§4.5) + W0-L5 `docs/v2/specs/v2-wave0-l5-framework-version-lock-format-spec.md` (#93).

**Board C (C3) charter — pre-declared failure categories; produce a row per category:**
1. **#88/#89/#93 vs S1 §4.5.** #88 lookup DIRECTION — is the artifact binding read from held run-state (receipt to run-state), or re-derived from prompt text? Try to make the direction reverse or key on `run_id` string equality instead of `route_resolution_sha256` content. #89 in-flight DEFINITION — is in-flight computed cross-run (recoverable-* across ALL runs) or only over the newest run? Craft a store where an older run is in-flight and confirm the registry sees it. #93 — is a live root `.framework-version` created (must NOT be)? Does the per-slice check fail closed on the five §3 items?
2. **Recovery classifier four-state totality.** Find a reachable committed store the classifier fails to assign exactly one of the four states, or that mis-classifies the mid-cancel window (attempts cancelled, no run-terminal event) as `terminal-unrecoverable` instead of `recoverable-open`.
3. **Retrieval read-only + dangling + spine rule.** Prove retrieval holds no writable handle and mutates no row (row-count before/after). Feed a dangling `route_resolution_sha256`: it must return a WARNING-class unresolved result, NOT a hard failure, and must NOT restamp the receipt. Attack the writer-side dispatch-chain spine rule: write a matrix-valid `fallback_selected`/`retry_scheduled` WITHOUT `dispatch_id` for a chain-participating event — it must be rejected/flagged, never silently admitted (else it vanishes from the dispatch-filtered chain).
4. **Posture never silent-green.** Make a structurally-valid but operationally-incomplete store produce the SAME observable output as a complete store. It must not: partial to REPORTED-PARTIAL (named run + state), corrupt to FAIL, only complete to PASS.
5. **Walls + no-weakening.** Do the closures leave the C1 integrity gates (g1 immutability / g2 append-only+CAS / g3 blob-scan) still PASS? Try to make run-state feed strict-P3: a forged/dangling hash must change NO strict-P3 verdict and raise NO `evidence_trust_tier`. Frozen schema/DDL/triggers + route_trust.py byte-unchanged; no `schema_version` bump; no new column/event-type/trigger.

Verify by RUNNING `bash scripts/verify-run-state.sh` + the fixtures + crafting inputs. A blocker MUST include a reproduction (command + observed-vs-expected). Hypotheses without reproduction are should-fix. When you cite a file location, cite the file and a short symbol/section name — avoid pasting a long path plus a numeric line-range as one token.

Emit a **frontmatter-first** verdict-shaped artifact — YAML frontmatter FIRST (phase: D.2, role: adversarial, family: codex, deliverable_id: v2-wave3-c3, status: completed), then an H1 title, a per-category findings table, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur.

---
**ROUND 2 re-review.** This is a round-2 re-run on the FIXED tree (fix commit `e4cc0dad`). The two round-1 blockers D2-1 (recovery classifier under-detected structural-corruption classes) and D2-2 (posture emitted non-FAIL for corrupt stores) were the closures under test. The updated repro `review-board/v2-wave3-C3-D.2-codex-adversarial-repros.py` now reports all four corruption classes (broken-event-fk, broken-resolution-fk, terminal-over-unstarted-attempt, post-terminal-append) as `terminal-unrecoverable` / `FAIL exit=1`. Re-run it and `bash scripts/verify-run-state.sh`; confirm whether D2-1 and D2-2 are CLOSED, and state so explicitly in your verdict. If you find a NEW blocker, raise it with a fresh reproduction. Write your round-2 verdict artifact to `review-board/v2-wave3-C3-D.2-codex-adversarial.r2.md`.
