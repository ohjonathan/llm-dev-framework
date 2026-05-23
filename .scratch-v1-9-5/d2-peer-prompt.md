# D.2 Peer Review Prompt — v1.9.5 Framework-Slice Self-Receipting

You are a peer reviewer for v1.9.5 of the llm-dev-framework. The
deliverable adds the framework-slice self-receipting convention.

## Diff under review

- `manifest/lifecycle-receipt-inventory.schema.yaml` — schema bumps to v3
  (additive); new top-level `orchestrator_artifacts[]` array
- `manifest/deliverable-manifest.schema.yaml` — `manifest_version` enum
  widens to include `"1.9.5"`
- `scripts/verify-lifecycle.sh` — +210 LOC implementing the
  orchestrator_artifacts validator
- `scripts/verify-all.sh` — new `v1_9_5_self_receipting_fixtures` loop
- `examples/v1_9_5-self-receipting-fixtures/` — 8 fixtures + builder
- `templates/05-review-board-adversarial.md`, `templates/07-final-approval-gate.md`,
  `templates/08-retrospective.md`, `templates/15-verifier.md` — section additions
- Doctrine refresh: `framework.md`, `playbook.md`, `README.md`,
  `CHANGELOG.md`, `ROADMAP.md`, `docs/specs/v1.8-provider-limited-fallback-spec.md`
- New artifacts: `manifest/v1.9.5-framework-slice-self-receipting.yaml`,
  `docs/specs/v1.9.5-framework-slice-self-receipting-spec.md`,
  `docs/trackers/v1-9-5-framework-slice-self-receipting.md`

## Review focus (peer lens — correctness + completeness)

1. **Schema v3 correctness.** Does the v3 inventory schema gate
   `orchestrator_artifacts[]` correctly under v1 / v2 (forbidden via
   `allOf`)? Do existing v1/v2 fixtures still validate?
2. **Verifier extension correctness.** Does
   `_validate_orchestrator_artifact` enforce hash-binding, frontmatter
   contract, defensive constant, and re-adjudication rule? Are the
   five new diagnostic strings emitted only from the right code paths?
3. **inv_schema audit completeness.** The spec § 5.1 claims all
   `inv_schema >= 2` / `< 2` comparisons (lines ~1442, ~1487, ~2378,
   ~2445) inherit v2 semantics under v3. Verify by reading each site.
4. **Fixture coverage.** Do the 8 fixtures cover the 5 acceptance
   criteria honestly? Does each negative fixture fire the intended
   diagnostic in stderr?
5. **verify-all wiring.** Does `bash scripts/verify-all.sh` exit 0
   with all 8 v1.9.5 fixtures green?
6. **Template additions.** Do the 4 template updates land as
   appendable sections without breaking existing token contracts?
7. **Doctrine refresh consistency.** Does CHANGELOG / ROADMAP /
   framework.md / README all use the same vocabulary
   ("v3 additive", "orchestrator_artifacts[]", "provider_limited_fallback_complete")?

## Acceptance criteria (from orchestrator prompt)

The spec atom at `docs/specs/v1.9.5-framework-slice-self-receipting-spec.md`
§ 2 carries the six Phase A answers verbatim. Confirm the diff is
consistent with each answer.

## Mandatory commands to run

```bash
python3 examples/v1_9_5-self-receipting-fixtures/_build_fixtures.py
bash scripts/verify-all.sh                     # must PASSED
bash scripts/verify-schema.sh --manifest manifest/v1.9.5-framework-slice-self-receipting.yaml
bash scripts/verify-version-bump.sh
check-jsonschema --schemafile manifest/lifecycle-receipt-inventory.schema.yaml \
  review-board/issue-5-lifecycle-receipts-lifecycle-receipts.yaml     # backward compat
bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3
```

## Output

Emit your verdict at
`review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-peer.md`
with frontmatter (id, deliverable_id, phase, role, family, status,
date, target_release, self_review_caveat) and sections (Summary,
Findings — Blocking/Should-fix/Minor, Verdict, Notes).
