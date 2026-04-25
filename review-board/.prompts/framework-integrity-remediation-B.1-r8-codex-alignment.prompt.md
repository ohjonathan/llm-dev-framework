activate ontos

You are running Phase B.1 alignment review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Round: r8
- Role: alignment reviewer
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-codex-alignment.md

Round-8 context:
- This is the 8th review round of this spec. It was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r8. The current spec text on disk (~3339 lines, +1956 / -272 vs. the committed `efc4f12` snapshot) is the artifact to review — do NOT normalize back to `efc4f12`. The spec contains inline markers for prior-round closures (e.g. "added in A-r4 to close B.3 SPEC-1", "added in A-r6 to close B.3 r5 SPEC-6", "added in A-r6 to close B.3 r6 SPEC-7", "added in A-r8 to close B.3 r7 SPEC-8"). Treat those as claims to be re-validated against the current text, not as load-bearing evidence. Note that the spec grew substantially through A-r6 + A-r8, so any line numbers cited in prior B.3 r5/r6/r7 verdicts are stale; ground your citations in the current line numbers.
- Prior un-suffixed B.1/B.3 artifacts and the eleven `-r5-`/`-r6-`/`-r7-` board artifacts both exist in the same review-board/ directory. They describe earlier spec revisions and are NOT load-bearing inputs to your review.
- Preserved-blocker carry-forward (informational): the prior B.3 r7 verdict preserved exactly one ID — **SPEC-8: Product verdicts may be authored by the deliverable author family**. The Codex Alignment finding (A-1 at r7) was that §4.9 §validate-FL-product checked Template-19 frontmatter shape but did not reject `family == author_family`, exempting Product verdicts from P3 universal author-family exclusion (`framework.md:127`, `framework.md:167`, `templates/19-review-board-product.md:18`, `playbook.md:536-557`). The author's A-r8 revision is explicitly intended to close SPEC-8 by:
  - §4.1: extending P18's user-facing extension paragraph with explicit P3-author-family exclusion language for the Product lens; the verifier rejects with `author-family-in-product-review` when `family == author_family`,
  - §4.6: adding a new retro halt class for Product author-family overlap on user-facing FL retros (cited Phase B Product verdict OR Phase D.2 Product verdict carrying `family: <author_family>`),
  - §4.9: adding an author-family-exclusion sub-step to `§validate-FL-product` that parses each Product verdict's `family:` frontmatter and rejects equality with `author_family`; check fires unconditionally on user-facing FL retros (no `--manifest` required),
  - §4.9 constraints block: documenting that P3 author-family exclusion IS applied to every cited Product verdict + naming the diagnostic `author-family-in-product-review`,
  - §6 seventh negative self-test: tmp-edit Product verdict frontmatter to inject author-family overlap and expect FAIL with `author-family-in-product-review`,
  - §8 Risk #10 (NEW): Product author-family bypass — full row added,
  - §8 Risk #7 residual wording: corrected to clarify Product author-family overlap is rejected (not permitted).
  Re-test SPEC-8 closure FIRST against the current spec; if the closure is incomplete (e.g., the verifier sub-step does not actually parse Product verdict frontmatter, the §6 self-test fixture is hollow paste of the user-facing happy-path, §11 contract-enumeration omits the new diagnostic, or any cross-reference to `framework.md` / `templates/19` / `playbook.md` is wrong-line), raise it as a blocker with file:line citations to BOTH the spec AND the governing framework doctrine; if it is complete, your finding is "closure verified" and not a blocker. Re-validate that A-r4/A-r5/A-r6 closures of SPEC-1..SPEC-7 did not regress when A-r8 touched adjacent text.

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
- SPEC-8 closure re-test: §4.9 `§validate-FL-product` MUST contain an author-family-exclusion sub-step that parses every entry of `phase_b_product_verdict_paths` AND `phase_d2_product_verdict_path` for `family:` frontmatter and FAILs with `author-family-in-product-review` when any equals `author_family`. The check MUST fire unconditionally on user-facing FL retros (no `--manifest` required). §4.6 retro halt list MUST include the matching halt condition. §4.1 P18 user-facing extension prose MUST explicitly state P3 author-family exclusion applies to the Product lens AND cite the diagnostic name. §6 must include a seventh negative self-test exercising the bypass shape. §8 Risk #10 must enumerate the bypass + mitigation. §8 Risk #7 residual wording must NOT contradict SPEC-8 closure (i.e., it MUST NOT say Product author-family overlap is permitted). §11 contract-enumeration must include the new diagnostic in its surface coverage. Cite current line numbers for each.
- SPEC-7 closure regression check: §10.1 architecture diagram AND the component-and-prose alignment list MUST still contain `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` (A-r6 closure of B.3 r6 SPEC-7). Bidirectional diagram/prose alignment must be preserved.
- SPEC-6 closure regression check: §4.9 role-set walk + adversarial-provider distinctness check MUST still parse `role:` from each cited verdict frontmatter and require {peer, alignment, adversarial} from distinct non-author families AND adversarial-provider distinctness; the two A-r6 fixtures (`lifecycle-claim-missing-role.md`, `lifecycle-claim-same-provider-adversarial.md`) MUST still be enumerated in §4.10 and aligned to §4.9 pseudocode.
- SPEC-5 closure regression check: Template 19 must remain visually distinct as a read-only external dependency in the architecture diagram block, AND the prose external-box count must still match the diagram.
- SPEC-1..SPEC-4 closure regression check: `manifest_version` enum widening to `"1.4.1"`, Template-19 frontmatter shape (`role: product`, `status: completed`, no `lens` field), §11 anchor coverage Template-12 compliance, and `lifecycle-claim-author-family-bypass.md` fixture wiring all preserved.
- compliance with framework doctrine (P3 cardinality + universal author-family exclusion + user-facing extension, P5 evidence-weighted consensus, P14 model-selection / orchestrator-family rule, P18 lifecycle-backing integrity)
- consistency with the amendment boundary (patch class only; no schema rework beyond `manifest_version` enum + optional `lifecycle_mode`); A-r8's additions stayed within patch class
- whether the eight named template/doctrine targets, the new mechanical verifier `scripts/verify-lifecycle-claim.sh`, and its ten regression fixtures match the build plan §6 cluster boundaries and the kickoff §1.5 requirement
- §11 contract-enumeration coverage of every surface (all anchors Template-12-compliant per A-r4 SPEC-3 closure; new `author-family-in-product-review` diagnostic surfaced)
- v1.4.1 release-line stamp consistency with build plan §9 patch-shape constraints
- backward compatibility for v1.0.0–v1.4.0 manifests (additive enum + optional field)

Output requirements:
- Write the final alignment review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-codex-alignment.md
- Frontmatter must include `phase: B.1`, `role: alignment`, `family: codex`, `evidence_labels_used: [...]`, `status: completed | halted`.
- Use the template's required structure and frontmatter.
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
