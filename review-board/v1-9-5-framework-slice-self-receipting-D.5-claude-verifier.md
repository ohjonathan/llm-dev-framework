---
id: v1-9-5-framework-slice-self-receipting-D.5-claude-verifier
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.5
role: verifier
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.5
evidence_labels_used: [direct-run]
operator_judged: true
canonical_p3_evidence: false
same_family_overlap: claude (verifier family == orchestrator author family); re_adjudication_queue candidate ra-v195-claude-self-d5-verifier carried in v1.9.5 retro "Deferred follow-ups" for v1.9.6 cross-family rerun.
---

# D.5 verifier — v1.9.5 framework-slice self-receipting

## Author-execution caveat

D.5 verifier is claude (same family as the v1.9.5 orchestrator
author). Operating in **operator-judged** mode under the v1.9.4
precedent. Cross-family rerun is queued for v1.9.6 via the
re-adjudication queue candidate
`ra-v195-claude-self-d5-verifier` (documented in the v1.9.5 retro's
"Deferred follow-ups" section). Strict-P3 is NOT certifiable under
same-family overlap; the v1.9.5 certification statement at D.6 is
`provider_limited_fallback_complete`.

## Verification protocol

This verifier reproduces the D.4-closed F1-ADV finding on a pre-fix
checkout (or intentionally inverted code path) and confirms the D.4
fix resolves it. This is the v1.9.3 / v1.9.4 reproduce-pre-fix
discipline applied to v1.9.5.

### 1. F1-ADV reproduce-pre-fix

The D.4 fix added `if a.get("phase") != "D.6"` to three command
bodies' list comprehensions. To reproduce the pre-fix behavior, I
inverted the filter in-place (ran the Python heredoc without the
filter). Evidence:

```
--- PRE-FIX body (no D.6 filter) ---
  PRE_FIX_EXIT=1

--- POST-FIX body (with D.6 filter) ---
  POST_FIX_EXIT=0
```

PRE_FIX_EXIT=1 confirms F1-ADV existed: the D.6 self-row was being
greped and could not match (sha self-reference has no fixed point).
POST_FIX_EXIT=0 confirms the D.4 fix closes the finding by
excluding D.6 from the grep set.

### 2. verify-all end-to-end

```
bash scripts/verify-all.sh
verify-all: PASSED
```

All v1.8 fallback fixtures, v1.9.x dispatch-helper fixtures, and the
new v1.9.5 self-receipting fixtures (8 entries) pass end-to-end
without `--skip-dispatch-verification`.

### 3. Strict-P3 regression

```
bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3
verify-lifecycle: status=strict_p3_review_complete
```

The strict-P3 issue-5 production fixture passes unchanged — v1.9.5's
v3 inventory schema bump and verifier extension are additive only;
the receipts side is untouched.

### 4. v1.8 fallback fixtures regression spotcheck

```
bash scripts/verify-lifecycle.sh \
  examples/v1_8-fallback-fixtures/manifest-v18-external-cli-fell-back-to-no-cli.yaml \
  --mode provider-limited-fallback
verify-lifecycle: status=provider_limited_fallback_complete
```

The v1.8 fallback fixture exercises the receipts-side fallback
provenance check (untouched by v1.9.5). It still passes, confirming
no regression in the v1.9.1 / v1.9.3 / v1.9.4 lineage.

### 5. AC #1-#5 + defensive constant per-fixture status

| Fixture | Mode | Status | AC mapping |
|---------|------|--------|------------|
| `manifest-v195-self-receipted-pass.yaml` | provider-limited-fallback | `provider_limited_fallback_complete` | AC #1 ✓ + AC #5 ✓ |
| `manifest-v195-no-inventory-review-pending.yaml` | provider-limited-fallback | `review_pending` | AC #2 ✓ |
| `manifest-v195-same-family-non-strict.yaml` | provider-limited-fallback | `provider_limited_fallback_complete` (NOT strict-P3) | AC #3 ✓ |
| `manifest-v195-bad-receipt-hash.yaml` | provider-limited-fallback | `provider_limited_fallback_incomplete` | AC #4 receipt branch ✓ |
| `manifest-v195-bad-orchestrator-artifact-hash.yaml` | provider-limited-fallback | `provider_limited_fallback_incomplete` | AC #4 orch branch ✓ |
| `manifest-v195-missing-orchestrator-d6.yaml` | provider-limited-fallback | `provider_limited_fallback_incomplete` | AC #5 negative ✓ |
| `manifest-v195-d6-cites-bad-sha.yaml` | provider-limited-fallback | `provider_limited_fallback_incomplete` | AC #5 mechanical ✓ |
| `manifest-v195-strict-p3-rejects-counts-toward-true.yaml` | provider-limited-fallback | `provider_limited_fallback_incomplete` (fires `orchestrator-artifact-strict-p3-claim-rejected`) | Defensive constant ✓ |

### 6. Per-acceptance-criterion attestation

The five orchestrator-prompt acceptance criteria from
[`docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md`](../docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md):

1. **Self-receipted provider-limited framework slice passes.** ✓
   (`manifest-v195-self-receipted-pass.yaml` exits 0 with
   `provider_limited_fallback_complete`.)
2. **No inventory remains `review_pending`.** ✓
   (`manifest-v195-no-inventory-review-pending.yaml` exits 1 with
   `review_pending`.)
3. **Self-receipts cannot certify strict-P3 when families overlap.** ✓
   (`manifest-v195-same-family-non-strict.yaml` emits
   `provider_limited_fallback_complete`, NOT
   `strict_p3_review_complete`.)
4. **Bad self-receipt hashes fail.** ✓
   (`manifest-v195-bad-receipt-hash.yaml` fires
   `hash-mismatch` + `dispatch-artifact-hash-mismatch`;
   `manifest-v195-bad-orchestrator-artifact-hash.yaml` fires
   `orchestrator-artifact-hash-mismatch`.)
5. **D.6 wording becomes mechanically backed.** ✓
   (`manifest-v195-d6-cites-bad-sha.yaml` fires
   `orchestrator-artifact-hash-mismatch` because the D.6 body
   mutation changes the file sha; AND
   `manifest-v195-missing-orchestrator-d6.yaml` fires
   `orchestrator-artifact-tuple-missing`. The D.4-fixed regression
   guard `RG-v195-d6-cites-orchestrator-artifact-sha` and the
   matching gate prerequisite `G-self-receipt-3` both exit 0 against
   the pass fixture, mechanically verifying that the D.6 body cites
   every D.3/D.4 orchestrator_artifact sha verbatim.)

All five ACs satisfied. Plus the defensive
`counts_toward_strict_p3: false` constant is enforced regardless of
mode.

## Round-2 re-verification (PR #36 P1 closure)

After PR #36 was pushed, an adopter reviewer found a P1 bypass
(v3 inventory without `orchestrator_artifacts` certifies
`provider_limited_fallback_complete` via receipts-only path).
D.4 round-2 closed the bypass at both the schema layer and the
verifier layer; this D.5 round-2 re-verification confirms:

1. Each of the three bypass shapes (omit / empty / malformed)
   exits 1 with diagnostic `orchestrator-artifact-required-under-v3`
   post-round-2.
2. Schema-layer rejection via `check-jsonschema --schemafile
   manifest/lifecycle-receipt-inventory.schema.yaml` on the new
   round-2 receipts files emits the appropriate JSON Schema errors
   ("'orchestrator_artifacts' is a required property" for omit;
   "[] should be non-empty" for empty; "'not-a-list' is not of type
   'array'" for malformed).
3. The eight pre-round-2 fixtures continue to behave identically.
4. `bash scripts/verify-all.sh` PASSED end-to-end with the 11-fixture
   v1.9.5 loop.
5. Strict-P3 issue-5 regression preserved.
6. All 31 manifest gate prereqs PASS post-round-2.

The round-2 patch is structurally sound and closes the contract
hole the adopter reviewer found.

## Findings raised by D.5

None new (round-2 closed the single P1 from the round-1 review). D.5 confirms the D.4 patch closes F1-ADV (the sole D.2
should-fix) without regression. The remaining D.2 minor findings
(F1-PEER/F2-ADV provider-equality, F3-PEER allow-warn fixture,
F1-ALIGN empty queue, F2-ALIGN supersedes-section codification,
F3-ADV spec doc clarity) carry forward to the v1.9.5 retro and
v1.9.6 candidate list per the D.3 verdict + D.4 fix summary
deferral lists.

## Verdict

**Approve** for D.6 gate.

Certification level: `provider_limited_fallback_complete` (NOT
strict-P3) due to:
- All v1.9.5 fixture receipts being `provider_limited_fallback`
  (canonical receipts intentionally absent — v1.9.5 fixtures route
  through the in-process fallback provenance check by design).
- D.5 verifier same-family overlap with orchestrator author family
  (`claude`); cross-family rerun queued for v1.9.6.

## Operator-judged caveat (mandatory)

This verdict is operator-judged because:

1. Claude D.5 verifier shares the `claude` author family with the
   orchestrator (canonical strict-P3 D.5 verifier requires a
   distinct family from the author per
   [framework.md § P3 author-family exclusion](../framework.md)).
2. The reproduce-pre-fix protocol was executed by the orchestrator
   (claude) rather than by an independent harness.

Cross-family verifier rerun (gemini or gpt when unblocked) is
recorded as v1.9.6 candidate
`ra-v195-claude-self-d5-verifier` in the v1.9.5 retro's
"Deferred follow-ups" section. The D.6 final-approval gate carries
this caveat in its certification statement.
