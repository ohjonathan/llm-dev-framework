# D.2 Adversarial Review Prompt — v1.9.5 Framework-Slice Self-Receipting

You are an adversarial reviewer for v1.9.5 of the llm-dev-framework.
The deliverable adds the framework-slice self-receipting convention.

## Mandatory attack vectors

The v1.9.5 spec § 8 (Threat surface) enumerates five threat classes.
You MUST construct a probe for each, regardless of whether the
existing fixtures already exercise it. For each probe, report the
verifier's response and whether it matches the spec's claim.

1. **Discharging without proof.** A v3 inventory with garbage
   orchestrator_artifacts (wrong hashes, missing files, frontmatter
   mismatches). Spec claim: each is rejected with a specific
   `orchestrator-artifact-*` diagnostic. Probe each path individually.

2. **Substituting orchestrator artifacts for receipts.** A v3
   inventory with orchestrator_artifacts complete but receipts[]
   omitted entirely. Spec claim: receipts validation fires first,
   orchestrator_artifacts never substitute.

3. **Strict-P3 by orchestrator artifact.** A v3 inventory with one
   orchestrator_artifact at `counts_toward_strict_p3: true`. Spec
   claim: hard-fail with
   `orchestrator-artifact-strict-p3-claim-rejected` in BOTH modes.
   The defensive constant must not be mode-gated.

4. **Same-family dogfood without re-adjudication.** A v3 inventory
   where D.3 / D.6 orchestrator_artifacts have author_family that
   overlaps a D.2 / D.5 receipt author_family, AND
   `re_adjudication_ref` is missing or unresolvable. Spec claim:
   `orchestrator-artifact-re-adjudication-missing` fires.

5. **D.6 prose unchanged by mechanical backing.** A v3 inventory
   whose D.6 body does NOT cite the D.3/D.4 orchestrator_artifact
   shas. Spec claim: the `RG-v195-d6-cites-orchestrator-artifact-sha`
   regression guard in the manifest catches it.

## Pipeline-position-interaction probe family (NEW in v1.9.5+)

Per the v1.9.4 retro lesson codified in
[`templates/05-review-board-adversarial.md`](../templates/05-review-board-adversarial.md)
§ "Pipeline-position-interaction probe family", the v1.9.5
verifier introduces a NEW orchestrator_artifacts validation block
ADDED to the inventory-parsing pipeline. The adversarial matrix
MUST probe whether the addition interacts incorrectly with existing
pipeline stages:

6. **inv_schema guard widening interaction.** The spec § 5.1 widens
   `inv_schema not in (1, 2)` to `(1, 2, 3)`. Probe: a v3 inventory
   that triggers each downstream `inv_schema >= 2` / `< 2` site
   (lines ~1442, ~1487, ~2378, ~2445). Confirm each site applies
   the same semantics under v3 as under v2 (v3 ⊇ v2 for receipts
   side). Specifically test:
   - operator_judged / mechanical_stub receipts in a v3 inventory
     (must validate same as v2)
   - covering-receipt fallback validation under v3 inventory
   - re_adjudication_queue cross-check under v3

7. **Receipts validation + orchestrator_artifacts ordering.** The
   v1.9.5 verifier appends orchestrator_artifacts validation AFTER
   receipts validation. Probe: an inventory with both a broken
   receipt AND a broken orchestrator_artifact. Confirm BOTH
   diagnostics surface (not just the first one — `all_problems`
   aggregation must collect both).

8. **Frontmatter contract collision.** Receipt frontmatter
   validation at verify-lifecycle.sh:~1603+ checks
   `deliverable_id` + `phase` + `role` + `family`. Orchestrator-
   artifact frontmatter contract checks `deliverable_id` + `phase`
   (no `role` / `family` check). Probe: an orchestrator artifact
   whose frontmatter has wrong `role` value. Should this fire a
   diagnostic, or is `role` correctly excluded from the contract?

## Acceptance

- Probe each of vectors 1-8 with a concrete reproduction (CLI
  command + expected diagnostic + observed exit code).
- For any probe whose observed behavior does NOT match the spec's
  claim, emit a BLOCKER with reproduction.
- For any probe where the spec is silent but the verifier behavior
  is honest, emit a SHOULD-FIX or note.

## Output

Emit your verdict at
`review-board/v1-9-5-framework-slice-self-receipting-D.2-codex-adversarial.md`
with the same frontmatter / section shape as the peer prompt, plus
a structured "Attack vector matrix" table listing each probe with
its reproduction + verifier response.
