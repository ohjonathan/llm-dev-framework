# Dispatched review prompt — D8 Phase B.1 adversarial lens (gemini family)

You are the **Adversarial reviewer** for `d8-runtime-state` at phase
**B.1**, family **gemini**. Your lens is failure.

## Round 4 context

This is **Round 4** of B.1 adversarial review. Previous gemini
findings from r1/r2/r3 were all downgraded to should-fix at
consolidation (static-inspection cap, no direct-run corroboration).
A-r5 closes the sole preserved direct-run blocker (SPEC-10
narrower — § 8 prose).

r3 / r4 / r5 addressed most of your previous should-fix findings:
- B-01 policy-facade bypass → § 9.1 D2-import discipline tightened
- B-03 unredacted upserts → § 6.4 redaction extended to upsert path
- Manifest-sync archival cascading → § 8.3 per-aggregate rules + D3-consistent

**Primary job now:** probe for any remaining attack surfaces that
the § 8 r5 rewrite might introduce, and check whether previous
should-fix findings (B-01/B-02/B-03) are addressable as Phase C
implementation tests vs needing spec-level treatment. Retain the
7 pre-declared attack categories.

Previous round's Round 3 context (for reference):

This is **Round 2** of B.1 adversarial review. Round 1 produced 3
blockers (B-01 secrets leak, B-02 idempotency spoofing, B-03
identity collision). At B.3 consolidation, gemini blockers
auto-downgraded under static-inspection cap:

- B-01 → closed at should-fix level by r2's § 6.4 redaction
  invariant (write_event now applies redact_payload_json before
  INSERT).
- B-02 → closed at should-fix level by r2's § 6.3 EventReplayMismatchError
  (id collision + payload mismatch raises).
- B-03 → INSERT OR REPLACE component preserved as SPEC-7 and
  closed in r2's § 5.3 (INSERT ON CONFLICT DO UPDATE SET); the
  malicious-collision component was downgraded.

**Your job now:** confirm those closures are adversarially sound,
AND find new attack categories introduced by the r2 rewrite. Pay
particular attention to:

- The two-step policy pattern in § 9.3 — can it be bypassed?
- The D4 tuple probe in § 3.3 step 7 — what if it's skipped?
- The per-aggregate manifest refresh in § 8.3 — does it have
  new dangling-reference paths?
- The EventReplayMismatchError in § 6.3 — can it be bypassed or
  exploited for denial-of-service?

## Artifact under review

`docs/atom/runtime-state-spec-v1.0.md` — **revision r2**, 2013 lines.

Branch: `phase-2/d8-runtime-state`.

## Your lens

How does this spec fail? What inputs break it? What assumptions are
wrong? What security, regression, or edge-case risks exist?

**Mandatory stance.** Skeptical. The author rated the deliverable
risk "high" (foundation-tier). Prove the spec still hides failure
modes. An artifact with zero adversarial blockers either has been
reviewed by a sharp adversary (rare) or has not been stressed hard
enough (common).

## Evidence cap — STATIC-INSPECTION ONLY

Per `frameworks/manifests/d8-runtime-state.yaml` §
`cli_capability_matrix.gemini.evidence_cap: static-inspection` and
per D4/D7 precedent (FL-gemini-capacity).

**What this means:**
- Your findings are capped at `static-inspection` evidence class.
- You MAY reason over the spec text and cross-reference Phase 1
  docs. You MAY NOT claim `direct-run` evidence (you cannot run
  pytest, the orchestrator cannot trust the run provenance under
  the gemini sandbox).
- All your blocker-grade findings will auto-downgrade to
  should-fix at B.3 consolidation unless corroborated by a direct-run
  family. Plan accordingly: still raise strong findings; present
  them as should-fix with pattern-of-evidence across multiple spec
  sections if direct-run is impossible.

## Pre-declared attack categories

Focus your adversarial review on these seven categories (add more if
you find them — but cover each of these):

**(a) Boot-mode bypass.** Can a hostile or misconfigured caller
force `cli-only` mode when `full` is required (e.g., by setting
`JOHNNY_BOOT_MODE=cli-only` at runtime) to bypass Telegram auth
even when the operator intended Telegram-gated workflows? Review
spec § 3 selection rules.

**(b) Policy-facade leakage.** Can D9 or D10 bypass the `PolicyService`
facade (§ 9) by importing D2 helpers directly? Does the spec forbid
this explicitly in § 16 Frozen Interfaces? Is the boundary
enforceable, or is it only documentation?

**(c) Identity collision.** Can deterministic ULID derivation
(§ 11 option c hybrid) collide for legitimate `manifest_id`
inputs? What is the recovery path if SHA-256-first-128-bits hits
a duplicate? Is the collision probability calculation faithful?

**(d) Event idempotency spoofing.** The event write path (§ 6) is
idempotent on `event_id`. Can a replay attack on a deterministic
`event_id` across different aggregates produce inconsistent writes
(e.g., write to approvals with an id that was already used for
tasks)?

**(e) Secrets leak via redaction bypass.** Can a caller skip
`compose_middleware()` (§ 10.2) and write raw `payload_json`
directly through `write_event()` (§ 6)? Is middleware enforcement
implicit or explicit?

**(f) Notification delivery confusion.** Are notifications delivered
twice if D10 delivery races with D11 retry? Does the spec define
ordering guarantees for `mark_sent()` vs the scheduler's retry
loop?

**(g) Manifest-sync drift.** In `refresh` mode (§ 8.3), if a
manifest row is archived while a surface still references it,
does the spec prevent dangling references? D1 ON DELETE RESTRICT
applies, but archival is a status change — is the transition
semantically safe?

## Additional systemic categories to consider

- **Mode transition races.** Can the runtime transition
  `cli-only → full` at runtime, and if so, does re-validation of
  Telegram creds happen atomically?
- **Degraded-mode privilege escalation.** In `degraded` mode, can an
  action that would require Telegram approval be performed silently
  because `telegram_available == False` causes `PolicyService` to
  return `allowed=False, reason='degraded:...'` which some caller
  might ignore?
- **Hook-chain order dependence.** § 10.3 registry: if two
  deliverables register callbacks on the same hook name, what is
  the invocation order, and is it deterministic?
- **Schema extension rollback.** If `schema_extensions.sql` partially
  applies (e.g., `id_aliases` created but an index fails), can boot
  recover safely on next start?
- **Alias shadowing.** If a `manifest_id` has an alias row AND its
  SHA-256 derivation happens to match another manifest_id's alias
  row, what wins?
- **Transaction bracket violations.** § 5.5 says callers nest
  transactions. What happens on nested `BEGIN IMMEDIATE` (SQLite
  error)?

## Scope (from dispatch-intent)

See `frameworks/llm-dev-v1/review-board/d8-runtime-state-dispatch-intent.yaml` →
entry `d8-runtime-state-B.1-gemini-adversarial`.

## Output

Write your verdict to **`docs/.project-internal/reviews/d8-runtime-state-B.1-gemini-adversarial.md`**.

Use this mandatory scaffolding (from Template 05):

```markdown
---
id: d8-runtime-state-B.1-gemini-adversarial
deliverable_id: d8-runtime-state
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
evidence_cap: static-inspection
status: completed
---

# Adversarial Review — d8-runtime-state / B.1 / gemini

## 1. Attack-category coverage
(one paragraph per pre-declared category: (a) boot-mode bypass, (b)
policy-facade leakage, (c) identity collision, (d) event
idempotency spoofing, (e) secrets leak via redaction bypass, (f)
notification delivery confusion, (g) manifest-sync drift + any
additional systemic categories you discovered)

## 2. Issues found

### Blocking (Critical)
(static-inspection cap — all blockers will be downgraded at B.3
unless corroborated by a direct-run family; nevertheless raise
strong findings)
| ID | Attack | Description | Spec location | Evidence | Reproduction hypothesis |

### Should-fix (Major)

### Minor

## 3. Positive observations

## 4. Verdict
Approve | Needs Fixes | Re-scope

## 5. Notes
```

**Worker-writes, orchestrator-commits (v1.3+).** Write the file and
exit. Do NOT `git commit`.

**File-existence verification.** If claiming a file / path / section
is absent, cite `git ls-files` output.

**Output.** One file at the path above. No other edits. No
auto-commits.
