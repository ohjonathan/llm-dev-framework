activate ontos

You are running Phase B.1 alignment review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Round: r9
- Role: alignment reviewer
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-codex-alignment.md

Round-9 context:
- This is the 9th review round of this spec. It was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r9. The current spec text on disk (3,471 lines) is the artifact to review — do NOT normalize back to any earlier commit. The spec contains inline markers for prior-round closures (A-r4 closures of SPEC-1..SPEC-4, A-r5 closure of SPEC-5, A-r5/A-r6 closure of SPEC-6, A-r6 closure of SPEC-7, A-r7 closures of DB-1/DB-2, A-r8 closure of SPEC-8, and A-r9 closure of B.3 r8 SPEC-6 regression — diagnostic-semantics normalization). Treat those as claims to be re-validated against the current text, not as load-bearing evidence. Note that the spec grew through A-r6 / A-r7 / A-r8 / A-r9 (the A-r9 increment is small — prose-only edits to §4.9 / §4.6 / A.5 + a new end-of-spec A-r9 closure attestation), so any line numbers cited in prior B.3 verdicts are stale; ground your citations in the current line numbers.
- Prior un-suffixed B.1/B.3 artifacts and the fifteen `-r5-`/`-r6-`/`-r7-`/`-r8-` board artifacts both exist in the same review-board/ directory. They describe earlier spec revisions and are NOT load-bearing inputs to your review.
- Preserved-blocker carry-forward (informational): the prior B.3 r8 verdict preserved exactly one ID — **SPEC-6 (regression): role-set diagnostic contract is internally inconsistent**. The Codex Alignment finding (A-1 at r8) was that §4.9 pseudocode assigned `{peer, peer, alignment}` (engineering role-set missing `adversarial`) to `duplicate-role`, while §4.10 fixture table, §6 integration test, §8 attack surface, and §10.2 state-machine box all said the same missing-adversarial shape emits `missing-role`. A Phase C implementation cannot both emit `duplicate-role` and `missing-role` for that input shape. The author's A-r9 revision is explicitly intended to close this regression by:
  - §4.9 pseudocode role-set sub-bullet rewrite: any role-set missing one or more of `{peer, alignment, adversarial}` → `missing-role` (including the case where another role appears multiple times in place of the missing required role; e.g. `{peer, peer, alignment}` with `adversarial` absent → `missing-role`); `duplicate-role` reserved for sets where all three required roles are present and one or more are duplicated (e.g. `{peer, peer, alignment, adversarial}` → `duplicate-role`);
  - §4.6 retro-template prose clause `(i)` rewrite: matches the §4.9 normalized contract;
  - §4.6 retro-template halt condition rewrite: matches the §4.9 normalized contract;
  - §A.5 self-review preamble: adds a new A-r9 clause referencing the diagnostic-semantics normalization;
  - end-of-spec A-r9 closure attestation: asserts the closure with reproducible grep-evidence claims that should hold against the on-disk text (e.g., `grep -nE 'duplicate role with no other role of (a|the) missing type' <spec>` returns zero hits; `grep -n 'adversarial absent' <spec>` returns ≥1 hit in §4.9 + §4.6; fixture count UNCHANGED at ten; SPEC-5/SPEC-7/SPEC-8 closures intact; `manifest_version` enum unchanged at exactly `"1.4.1"` append; no new principle / phase-machine change / fixture / diagnostic introduced).
  Re-test SPEC-6 regression closure FIRST against the current spec; if the closure is incomplete (e.g., any surface still assigns `duplicate-role` to a missing-required-role shape, the §4.6 halt condition still misclassifies, the A.5 preamble omits the A-r9 clause, the end-of-spec A-r9 closure attestation grep claims do not actually hold against the on-disk text, or A-r9's prose-only edits silently broke a §4.10 / §6 / §8 / §10.2 / §11 cross-reference), raise it as a blocker with file:line citations to BOTH the spec AND the governing framework doctrine; if it is complete, your finding is "closure verified" and not a blocker. Re-validate that A-r4/A-r5/A-r6 closures of SPEC-1..SPEC-7, A-r7 closures of DB-1/DB-2, and A-r8 closure of SPEC-8 did not regress when A-r9 touched §4.9 / §4.6 / A.5 prose.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 04 alignment-review shape.
- This is review only. Do not edit the spec. Do not implement code. Do not consolidate verdicts.
- The spec author family was claude-opus; you are a distinct reviewer family.
- This deliverable is framework-only and not user-facing; do not add a Product-lens review.
- Ground blocker findings in file:line citations to the spec AND to the governing framework docs whose authority is allegedly violated.
- Your evidence_cap is `direct-run`. Allowed labels: `direct-run`, `orchestrator-preflight`, `static-inspection`, `not-run`. Direct-run permits grep/diff against committed state.

Read these before reviewing:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/04-review-board-alignment.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
5. /private/tmp/johnny-os-framework-amendment/docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
6. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
7. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Focus (in order):
- SPEC-6 regression closure re-test: §4.9 pseudocode role-set sub-bullet MUST assign `missing-role` to ANY role-set missing one or more of `{peer, alignment, adversarial}` (including `{peer, peer, alignment}` with `adversarial` absent), and MUST reserve `duplicate-role` for sets where all three required roles are present and one or more roles are duplicated. §4.6 retro-template prose clause `(i)` MUST state the same normalized contract. §4.6 retro-template halt condition for the engineering role-set MUST trigger on either diagnostic per the same normalized contract. §A.5 self-review preamble MUST contain an A-r9 clause referencing the diagnostic-semantics normalization. The end-of-spec A-r9 closure attestation MUST exist with reproducible grep-evidence claims; the cited grep claims MUST actually hold (run them yourself: `grep -nE 'duplicate role with no other role of (a|the) missing type' <spec>` should return zero hits; `grep -n 'adversarial absent' <spec>` should return ≥1 hit in §4.9 + §4.6; `grep -nE '\bten\b|\(10 fixtures\)' <spec>` should preserve the prior A-r6/A-r7/A-r8 fixture-count hits). The cross-surface contract MUST be internally consistent: §4.9 pseudocode + §4.6 prose + §4.10 fixture table + §6 integration test + §8 Risk #8 + §10.2 state-machine box + §11 enumeration row MUST all agree on the normalized assignments. Cite current line numbers for each.
- SPEC-8 closure regression check (carry-forward): §4.9 `§validate-FL-product` author-family-exclusion sub-step + §4.6 retro halt class for Product author-family overlap + §4.1 P18 user-facing extension prose + §6 seventh negative self-test + §8 Risk #10 + §11 contract-enumeration MUST remain intact. A-r9's prose-only edits to §4.9 / §4.6 must NOT have weakened SPEC-8 closure.
- SPEC-7 closure regression check (carry-forward): §10.1 architecture diagram AND the component-and-prose alignment list MUST still contain `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` (A-r6 closure of B.3 r6 SPEC-7). Bidirectional diagram/prose alignment must be preserved. Internal-box count UNCHANGED at thirteen, three external boxes preserved.
- SPEC-6 closure regression check (the ORIGINAL closure from A-r6): §4.9 role-set walk + adversarial-provider distinctness check MUST still parse `role:` from each cited verdict frontmatter and require {peer, alignment, adversarial} from distinct non-author families AND adversarial-provider distinctness; the two A-r6 fixtures (`lifecycle-claim-missing-role.md`, `lifecycle-claim-same-provider-adversarial.md`) MUST still be enumerated in §4.10 and aligned to §4.9 pseudocode. The diagnostic enum names (`missing-role`, `duplicate-role`, `same-provider-adversarial`) MUST be unchanged (A-r9 normalizes the assignment of inputs to outputs, not the enum).
- SPEC-5 closure regression check (carry-forward): Template 19 must remain visually distinct as a read-only external dependency in the architecture diagram block, AND the prose external-box count must still match the diagram.
- SPEC-1..SPEC-4 closure regression check (carry-forward): `manifest_version` enum widening to `"1.4.1"` (exactly one append, no schema churn in A-r9), Template-19 frontmatter shape (`role: product`, `status: completed`, no `lens` field), §11 anchor coverage Template-12 compliance, and `lifecycle-claim-author-family-bypass.md` fixture wiring all preserved.
- DB-1 / DB-2 closure regression check (carry-forward): §4.11 step 1 must still state the verifier is NOT in the `verify-all.sh` generic `checks=( ... )` array; the user-facing per-executed-board cardinality cross-check must remain conditional on `--manifest`; the `≥1` Phase B Product verdict floor must remain the unconditional gate when `user_facing: true`.
- compliance with framework doctrine (P3 cardinality + universal author-family exclusion + user-facing extension, P5 evidence-weighted consensus, P14 model-selection / orchestrator-family rule, P18 lifecycle-backing integrity)
- consistency with the amendment boundary (patch class only; no schema rework beyond `manifest_version` enum + optional `lifecycle_mode`); A-r9's edits stayed within patch class (prose-only; no new principle, no phase-machine change, no new fixture, no new diagnostic, no new function, no new contract enumeration row)
- whether the eight named template/doctrine targets, the new mechanical verifier `scripts/verify-lifecycle-claim.sh`, and its ten regression fixtures still match the build plan §6 cluster boundaries and the kickoff §1.5 requirement (fixture count UNCHANGED at ten in A-r9)
- §11 contract-enumeration coverage of every surface (all anchors Template-12-compliant per A-r4 SPEC-3 closure; `author-family-in-product-review` diagnostic surfaced per A-r8; role-set diagnostic rows still anchor to the role-set-validation emitter function)
- v1.4.1 release-line stamp consistency with build plan §9 patch-shape constraints
- backward compatibility for v1.0.0–v1.4.0 manifests (additive enum + optional field)

Output requirements:
- Write the final alignment review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-codex-alignment.md
- Frontmatter must include `phase: B.1`, `role: alignment`, `family: codex`, `evidence_labels_used: [...]`, `status: completed | halted`.
- Use the template's required structure and frontmatter.
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
