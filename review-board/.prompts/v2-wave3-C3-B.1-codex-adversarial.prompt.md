# B.1 Design Review (adversarial) — v2-wave3-c3

You are the **codex adversarial** B.1 reviewer. Author family = anthropic (excluded).

This is a **B.1 spec/design review** (NOT a code-line review — that is D.2). Assess whether the DESIGN of slice **v2-wave3-c3** (state-bug closures #88/#89/#93) soundly realizes its FROZEN input contracts and correctly/safely honors their intent.

DESIGN UNDER REVIEW (read sparingly; each with a one-line relevance note):
- `scripts/_lib/run_state_recovery.py` — the read-only recovery classifier (four states) the #89 registry builds on.
- `scripts/_lib/run_state_registry.py` — #89 cross-run in-flight registry (partitions the whole store).
- `scripts/_lib/run_state_retrieval.py` — #88 receipt to attempt-chain retrieval (read-only).
- `scripts/_lib/run_state_cancel.py` — forced-cancel append sequence.
- `scripts/_lib/run_state_posture.py` + `scripts/verify-run-state.sh` — verify-all partial-state posture.
- `scripts/_lib/run_state_version_lock.py` — #93 W0-L5 per-slice check.

FROZEN CONTRACTS (must not be altered): `docs/v2/specs/v2-wave3-run-state-recovery-and-retrieval-spec.md` (S1) — §4.1 classifier, §4.2 forced-cancel, §4.3 posture, §4.4 retrieval, §4.5 #88/#89 mapping; `docs/v2/specs/v2-wave0-l5-framework-version-lock-format-spec.md` (W0-L5, #93); and the frozen run-state store (`run-state.schema.yaml` + `.ddl.sql` + `.triggers.sql`, byte-unchanged).

Board-C-for-C3 DESIGN dimensions — attack these:
1. **S1 §4.5 mapping fidelity.** #88 lookup DIRECTION must be receipt to held run-state to binding (never re-derived from prompt text; never `run_id` string equality). #89 in-flight DEFINITION must be cross-run: in-flight = `recoverable-open` OR `recoverable-interrupted-attempt` across ALL runs, not just the newest. Does the design honor both directions?
2. **Classifier four-state totality.** Are `clean-terminal`, `recoverable-open`, `recoverable-interrupted-attempt`, `terminal-unrecoverable` total and mutually exclusive? Does the mid-cancel crash window (attempts cancelled but no run-terminal event) classify `recoverable-open`, NOT fail-closed quarantine?
3. **Retrieval read-only + dangling + spine rule.** Is retrieval read-only (no write path)? Does a dangling `route_resolution_sha256` yield a WARNING-class unresolved result (no hard failure, no receipt restamp)? Is the writer-side dispatch-chain spine rule present (a chain-participating `retry_scheduled`/`fallback_selected` without `dispatch_id` is rejected, never silently admitted)?
4. **Posture never silent-green.** Can a partial store ever produce the same observable output as a complete store? A partial store must be REPORTED-PARTIAL (named run + recovery state), never an unqualified PASS.
5. **#93 W0-L5.** Is the per-slice check read-only and does it create NO live root `.framework-version` (later release step)? Are the five §3 check items honored fail-closed?
6. **Walls intact.** Do the closures leave the C1 integrity gates (verify-run-state g1-g3: immutability / append-only / content-address) still PASS? Does run-state NEVER feed strict-P3 (tamper-invariant — a forged hash changes no strict-P3 verdict, no `evidence_trust_tier` raised)? Frozen schema/DDL/triggers byte-unchanged, no `schema_version` bump.

You MAY inspect and run files in this worktree. A blocker MUST include a reproduction (command + observed-vs-expected). Hypotheses without reproduction are should-fix.

Emit a **frontmatter-first** verdict-shaped artifact — YAML frontmatter FIRST (phase: B.1, role: adversarial, family: codex, deliverable_id: v2-wave3-c3, status: completed), then an H1 title, then a brief findings table, then a `## Verdict` heading whose first non-blank line is exactly one of: Approve | Request changes | Reject | Concur. Use `Approve` if the design soundly realizes the frozen contracts with no real blocker.
