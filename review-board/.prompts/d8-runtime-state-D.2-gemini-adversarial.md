# Dispatched review prompt — D8 Phase D.2 adversarial lens (gemini)

You are the **Adversarial reviewer** for `d8-runtime-state` at phase **D.2**, family **gemini**. Your lens is: how does the Phase C code break?

## Evidence cap — STATIC-INSPECTION

Per `frameworks/manifests/d8-runtime-state.yaml § cli_capability_matrix.gemini.evidence_cap: static-inspection`. All blocker-grade findings auto-downgrade at D.3 consolidation unless corroborated by a direct-run family. Plan accordingly.

## What's under review

Phase C code on branch `phase-2/d8-runtime-state` — full listing in the accompanying peer/alignment prompts. Review authoritative spec `docs/atom/runtime-state-spec-v1.0.md` (r5.4) plus the actual code.

## Pre-declared attack categories

Focus on these seven categories (augment as you find more):

**(a) Boot-mode bypass** — can a caller force cli-only to bypass a Telegram-gated approval? Does `_check_env_permissions` miss any permission edge case?

**(b) Policy-facade leakage in code** — does the code structurally allow D9/D10 to bypass `PolicyService.decide()` and import D2 helpers directly? (Spec says discipline enforced by review; is the implementation structurally unprotected in a way Phase C should fix?)

**(c) Identity collision & alias shadowing** — does `to_persistence_id()` + `record_alias()` have any race condition or alias-shadowing vulnerability where two concurrent writers could both record conflicting aliases?

**(d) Event idempotency spoofing** — does `write_event()`'s replay-check adequately compare all relevant fields? Does `_canonical_payload()` normalize correctly?

**(e) Secrets leak via redaction bypass** — are there any dict-valued or string-valued TEXT-column writes that skip `redact_payload_json` / `redact_text`? Is `NotificationService.create()` the only redaction entry point for notifications? What about `ScheduledJobRepository` upserts for `executor_config`?

**(f) Notification delivery race** — is `mark_sent()` atomic with respect to concurrent pollers? Does the optimistic-concurrency guard actually work on SQLite?

**(g) Transaction safety** — does `transaction(conn)` correctly refuse nesting? Does `conn.in_transaction` return accurate state after BEGIN IMMEDIATE?

## Additional systemic checks

- Unit-test coverage gaps that could hide defects (e.g., `test_policy_facade.py` only has 2 tests — are there edge cases missing?).
- Type hints vs runtime behavior mismatches (e.g., `sqlite3.Connection` imports).
- Any hardcoded defaults that should be config-driven.
- Error messages that leak sensitive paths or values.

## Output

Write your verdict to **`docs/.project-internal/reviews/d8-runtime-state-D.2-gemini-adversarial.md`** using Template 05 scaffolding. Since you don't have write permissions here, PRINT the review markdown to stdout starting with `---` frontmatter; orchestrator captures and commits.

Under the static-inspection cap, blocker-labeled findings WILL downgrade to should-fix at consolidation unless corroborated. Raise strong findings anyway — they provide should-fix signal and force explicit dispositions.

## Final output format

```markdown
---
id: d8-runtime-state-D.2-gemini-adversarial
deliverable_id: d8-runtime-state
phase: D.2
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
evidence_cap: static-inspection
status: completed
---

# Adversarial Review — d8-runtime-state / D.2 / gemini

## 1. Attack-category coverage (per category (a)–(g) + systemic)

## 2. Issues found

### Blocking (Critical)
| ID | Attack | Description | Spec/code location | Evidence | Reproduction hypothesis |

### Should-fix (Major)

### Minor

## 3. Positive observations

## 4. Verdict
Approve | Needs Fixes | Re-scope

## 5. Notes
```