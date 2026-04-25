activate ontos

You are running Phase B.1 peer review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Round: r8
- Role: peer reviewer
- Family: claude-sonnet
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-claude-sonnet-peer.md

Round-8 context:
- This is the 8th review round of this spec. It was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r8. The current spec text on disk (~3339 lines, +1956 / -272 vs. the committed `efc4f12` snapshot) is the artifact to review — do NOT normalize back to `efc4f12`. The spec contains inline markers for prior-round closures (e.g. "added in A-r4 to close B.3 SPEC-1", "added in A-r6 to close B.3 r5 SPEC-6", "added in A-r6 to close B.3 r6 SPEC-7", "added in A-r8 to close B.3 r7 SPEC-8"); treat those as claims to be re-validated against the current text, not as load-bearing evidence.
- Prior un-suffixed B.1/B.3 artifacts and the eleven `-r5-`/`-r6-`/`-r7-` board artifacts both exist in the same review-board/ directory. None of them are inputs to this review and must NOT be cited as authority; they describe earlier spec revisions.
- Preserved-blocker carry-forward (informational): the prior B.3 r7 verdict preserved exactly one ID — **SPEC-8: Product verdicts may be authored by the deliverable author family** (Codex Alignment finding A-1; the spec at the time exempted Product verdicts from P3 author-family exclusion and explicitly permitted the Product family to be the author family, contradicting `framework.md` P3 universal author-family exclusion). The author's A-r8 revision is explicitly intended to close SPEC-8 by:
  - §4.1: extending P18's user-facing extension paragraph with explicit P3-author-family exclusion language for the Product lens (rejected with `author-family-in-product-review`),
  - §4.6: extending the retro halt-conditions list with a new halt class for Product-author-family overlap on user-facing FL retros,
  - §4.9: adding an author-family-exclusion sub-step to `§validate-FL-product` that parses each Product verdict's `family:` frontmatter and rejects equality with `author_family`,
  - §4.9 constraints block: documenting the P3 application to Product verdicts and citing `framework.md:127`, `framework.md:167`, `templates/19-review-board-product.md:18`, and `playbook.md:536-557`,
  - §6 seventh negative self-test: tmp-edit Product verdict frontmatter to inject author-family overlap and expect FAIL with `author-family-in-product-review`,
  - §8 Risk #10 (NEW): Product author-family bypass attack surface + mitigation,
  - §8 Risk #7 residual: corrected wording (Product author-family overlap is rejected, not allowed).
  Re-test SPEC-8 closure FIRST against the current spec; if the closure is incomplete (e.g., the verifier sub-step does not actually parse Product verdict frontmatter, the §6 self-test fixture is hollow paste of the user-facing happy-path, or §11 contract-enumeration omits the new diagnostic), raise it as a blocker with file:line citation; if it is complete, your finding is "closure verified" and not a blocker. Re-validate that A-r4/A-r5/A-r6 closures of SPEC-1..SPEC-7 did not regress when A-r8 touched adjacent text — re-emergence of any of them would constitute a regression of prior closure work and must be raised.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 03 peer-review shape.
- This is review only. Do not edit the spec. Do not implement code. Do not consolidate verdicts.
- The spec author family was claude-opus; you are a distinct reviewer family.
- This deliverable is framework-only and not user-facing; do not add a Product-lens review.
- Ground blocker findings in file:line citations to the spec and use honest evidence labels.
- Your evidence_cap is `direct-run`. Allowed labels: `direct-run`, `orchestrator-preflight`, `static-inspection`, `not-run`.

Read these before reviewing:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/03-review-board-peer.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
5. /private/tmp/johnny-os-framework-amendment/docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
6. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
7. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Output requirements:
- Write the final peer review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-claude-sonnet-peer.md
- Frontmatter must include `phase: B.1`, `role: peer`, `family: claude-sonnet`, `evidence_labels_used: [...]`, `status: completed | halted`.
- Use the template's required structure and frontmatter.
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
