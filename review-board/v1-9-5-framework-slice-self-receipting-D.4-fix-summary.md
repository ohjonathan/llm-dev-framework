---
id: v1-9-5-framework-slice-self-receipting-D.4-fix-summary
deliverable_id: v1-9-5-framework-slice-self-receipting
phase: D.4
role: fix-author
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.5
---

# D.4 fix summary — v1.9.5 framework-slice self-receipting

## Findings closed

| ID | Source | Disposition |
|----|--------|-------------|
| F1-ADV / F2-PEER (same root) | D.2 adversarial + peer | **CLOSED** — three command bodies patched to skip D.6 self-row. |

## Patch summary

### Patch 1: `manifest/v1.9.5-framework-slice-self-receipting.yaml` — three command bodies

All three command bodies that grep orchestrator_artifact shas inside
the D.6 file body now exclude D.6's own self-row from the grep, with
an inline comment naming the fix:

```python
# D.4 F1-ADV fix: skip D.6's own self-row from the grep —
# sha self-reference has no fixed point so D.6 cannot cite
# its own sha in its own body.
shas = [a["output_artifact_sha256"].replace("sha256:", "")
        for a in oas if a.get("phase") != "D.6"]
```

Patched call sites:

1. `cardinality_assertions:` — "pass fixture D.6 file body cites orchestrator_artifact shas"
2. `regression_guards:` — `RG-v195-d6-cites-orchestrator-artifact-sha`
3. `gate_prerequisites:` — `G-self-receipt-3`

### Verification — each patched command body now exits 0

| Site | Pre-fix exit | Post-fix exit |
|------|--------------|---------------|
| `cardinality_assertions:` (pass-fixture D.6 body cites shas) | 1 | 0 |
| `regression_guards:` `RG-v195-d6-cites-orchestrator-artifact-sha` | 1 | 0 |
| `gate_prerequisites:` `G-self-receipt-3` | 1 | 0 |

### Verification — no regression

| Gate | Pre-fix | Post-fix |
|------|---------|----------|
| `bash scripts/verify-all.sh` | `verify-all: PASSED` | `verify-all: PASSED` |
| `bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml` | `OK (1 manifests validated)` | `OK (1 manifests validated)` |
| `bash scripts/verify-version-bump.sh` | OK | OK |
| `git diff --check` | (clean) | (clean) |

## Findings deferred (NOT closed in D.4)

Per the D.3 verdict's deferred-findings table, the following remain
deferred to v1.9.6 / v1.9.5 retro:

- **F1-PEER / F2-ADV** — same-family re-adjudication rule uses family-equality, not provider-equality. v1.9.6 retro candidate.
- **F3-PEER** — `--allow-warn` + v3 + legacy `p3_exception` compat fixture deferred (already noted in plan).
- **F1-ALIGN** — empty `re_adjudication_queue: []` at Phase 0 is the honest deferral pattern (queue populated at D.5/D.6 only if slice dogfoods).
- **F2-ALIGN** — codify "supersedes / defers-to" section in templates 07/08 (v1.9.4 retro item #6 carry-forward).
- **F3-ADV** — spec § 5.3 could explicitly state the orchestrator-artifact frontmatter contract is 2-field (`deliverable_id` + `phase`), not 4-field. Doc tweak, deferred.

## Round 2 (PR #36 P1 closure — adopter review 2026-05-23)

After PR #36 was pushed, an adopter reviewer found a P1 contract
hole: a v3 inventory could omit / empty / malform
`orchestrator_artifacts[]` and still discharge
`provider_limited_fallback_complete` via the receipts-only path,
because the verifier's validation block at
`scripts/verify-lifecycle.sh` was gated on
`if orchestrator_artifacts_list:` (falsy for missing / empty /
non-list values). The convention's load-bearing claim was therefore
NOT mechanically enforced.

### Patch summary (round-2)

1. **Schema fix** in
   `manifest/lifecycle-receipt-inventory.schema.yaml`: extended the
   `allOf` block with a v3 branch: when `schema_version: 3`, the
   inventory MUST include `orchestrator_artifacts` with
   `minItems: 1`. v1 / v2 inventories still validate unchanged (the
   pre-existing v1/v2 branch forbids the field).
2. **Verifier fix (defense-in-depth)** in
   `scripts/verify-lifecycle.sh`: after the `inv_schema not in
   (1, 2, 3)` guard, when `inv_schema == 3` the verifier
   independently checks `orchestrator_artifacts` is present, is a
   list, and is non-empty. Failure emits new diagnostic
   `orchestrator-artifact-required-under-v3` with one of three
   specific reason texts (missing / non-list / empty). The verifier
   loads YAML directly without re-running `check-jsonschema`, so the
   verifier-side guard is genuine defense-in-depth, not redundant.
3. **Three regression fixtures** added under
   `examples/v1_9_5-self-receipting-fixtures/`:
   - `manifest-v195-v3-missing-orchestrator-artifacts.yaml`
     (inventory omits the field)
   - `manifest-v195-v3-empty-orchestrator-artifacts.yaml`
     (inventory has `orchestrator_artifacts: []`)
   - `manifest-v195-v3-malformed-orchestrator-artifacts.yaml`
     (inventory has `orchestrator_artifacts: "not-a-list"`)
4. **`scripts/verify-all.sh`** loop extended from 8 to 11
   v1.9.5 fixtures.
5. **Manifest updates**: `G-self-receipt-1` cardinality eq:8 → eq:11;
   `G-self-receipt-2` + the cardinality assertion gain
   `orchestrator-artifact-required-under-v3` (5 → 6 diagnostics);
   new gate prereqs `G-test-12` / `G-test-13` / `G-test-14` /
   `G-test-15` exercise the round-2 fixtures (G-test-15 covers the
   schema-layer rejection via check-jsonschema); three new
   regression guards `RG-v195-p1r2-v3-{missing,empty,malformed}-oa`.
6. **Doctrine refresh**: spec § 2 Q4 + § 3 item 1 + CHANGELOG.md +
   framework.md + playbook.md + v1.8 spec amendment all rephrase
   "optional even on v3" → "REQUIRED on v3".

### Round-2 reproduce-pre-fix

Each of the three bypass shapes was reproduced against the
unmodified pre-round-2 verifier:

| Bypass | Pre-round-2 exit | Pre-round-2 status | Post-round-2 exit | Post-round-2 status |
|--------|------------------|--------------------|--------------------|---------------------|
| `orchestrator_artifacts` omitted | 0 | `provider_limited_fallback_complete` (BUG) | 1 | `review_pending` + `orchestrator-artifact-required-under-v3` |
| `orchestrator_artifacts: []` | 0 | `provider_limited_fallback_complete` (BUG) | 1 | `review_pending` + diagnostic |
| `orchestrator_artifacts: "not-a-list"` | 0 | `provider_limited_fallback_complete` (BUG) | 1 | `review_pending` + diagnostic |

### Round-2 regression

- `bash scripts/verify-all.sh` → `verify-all: PASSED` (now 11 v1.9.5 fixtures, all PASS)
- All 31 manifest gate prereqs PASS post-round-2 (was 27; round-2 added 4 new prereqs: G-test-12/13/14/15)
- `bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml` → OK
- `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` → `status=strict_p3_review_complete` (no strict-P3 regression)
- v1.8 fallback fixture spotcheck still `provider_limited_fallback_complete`

### Round-2 framework lesson

When a convention's load-bearing field is "optional" in the schema,
the verifier's existence-check (`if oa:`) becomes the only line of
defense — and a missing / empty / malformed field slips through
silently. The honest design: if a schema version EXISTS specifically
to enable a convention, the schema MUST require the convention's
load-bearing field. Otherwise the schema bump is decorative.

This is the second adopter-found P1 in two consecutive slices
(v1.9.4 PR #35 reviewer-P1: tier-terminal-on-structural-match;
v1.9.5 PR #36 reviewer-P1: v3 inventory bypass). Both fell outside
the D.2 adversarial matrix because both were design-level holes
rather than implementation bugs. v1.9.6 D.2 adversarial guidance
should include a "schema decoration check": for each new schema
version, probe whether the convention's load-bearing field can be
omitted / emptied / malformed and what happens.

## Templates / live docs / spec — not touched by D.4

The D.4 patch is purely a manifest-side correction to three command
bodies that were latent (no script in `scripts/` invokes
`regression_guards:` directly, so verify-all was already passing).
Templates 05/07/08/15 are unchanged. The spec at
`docs/specs/v1.9.5-framework-slice-self-receipting-spec.md` is
unchanged. `framework.md`, `playbook.md`, `README.md`, `CHANGELOG.md`,
`ROADMAP.md` are unchanged.

## D.5 reproduce-pre-fix hand-off

The D.5 verifier MUST:

1. Reproduce F1-ADV pre-fix by reverting the three command bodies to
   the pre-D.4 form (drop the `if a.get("phase") != "D.6"` filter)
   and running each command body — all three should exit 1.
2. Confirm post-fix (D.4 HEAD) all three exit 0.
3. Confirm `verify-all.sh` PASSES end-to-end post-fix.
4. Confirm strict-P3 regression (issue-5) still passes.
5. Document the operator-judged caveat (D.5 family is claude, same
   as the orchestrator author family — re-adjudication queue entry
   `ra-v195-claude-self-d5-verifier` recorded in v1.9.5 retro
   "Deferred follow-ups" section).
