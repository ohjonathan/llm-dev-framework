activate ontos

You are running Phase B.1 adversarial review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Round: r8
- Role: adversarial reviewer
- Family: gemini
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-gemini-adversarial.md

Round-8 context:
- This is the 8th review round of this spec. It was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r8. The current spec text on disk (~3339 lines, +1956 / -272 vs. the committed `efc4f12` snapshot) is the artifact under review — do NOT normalize back to `efc4f12`. The spec contains inline markers for prior-round closures (A-r4 closures of SPEC-1..SPEC-4, A-r5 closure of SPEC-5, A-r5/A-r6 closure of SPEC-6, A-r6 closure of SPEC-7, A-r8 closure of SPEC-8). Treat those as claims to be attacked, not as load-bearing evidence. Note that the spec grew substantially through A-r6 + A-r8, so any line numbers cited in the prior B.3 r5/r6/r7 verdicts are stale.
- Prior un-suffixed B.1/B.3 artifacts and the eleven `-r5-`/`-r6-`/`-r7-` board artifacts both exist in the same review-board/ directory. They describe earlier spec revisions and are NOT load-bearing inputs to your review.
- Preserved-blocker carry-forward (informational): the prior B.3 r7 verdict preserved exactly one ID — SPEC-8 (Codex Alignment): Product verdicts could be authored by the deliverable's author family because §4.9 §validate-FL-product did not reject `family == author_family`. The author's A-r8 revision is explicitly intended to close SPEC-8 via §4.1 / §4.6 / §4.9 / §4.9 constraints / §6 / §8 Risk #10 / §8 Risk #7 residual edits. Attack the closure: a label-pass-but-mechanism-broken pattern is exactly the failure shape this deliverable was created to remediate.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 05 adversarial-review shape.
- This is review only. Do not edit the spec. Do not implement code. Do not consolidate verdicts.
- The spec author family was claude-opus; you are a distinct reviewer family.
- This deliverable is framework-only and not user-facing; do not add a Product-lens review.
- Ground blocker findings in file:line citations to the spec and framework docs.

Adversarial focus (the spec's own §6 + §8 name these baits — re-attack each):
- (a) loopholes in the lifecycle-backing verifier (`scripts/verify-lifecycle-claim.sh`) — can a hollow retro slip past the `framework lifecycle` mode-label gate while claiming compliant closure; can the forbidden-phrase scan be bypassed via Unicode normalization (NFKC) or paraphrase (spec §5.3 / risk #3)
- (b) label laundering — orchestrator types `framework lifecycle` but skips one or more backing artifacts; can a fabricated verdict file with same-family triplets defeat the ≥3-distinct-non-author-families check
- (c) hollow-artifact bypass — empty / TBD / whitespace-only canonical fields in cited verdict files (spec risk #2); can the spec's body-field check be bypassed by zero-width-spaces, markdown comments, or HTML escapes
- (d) under-specified archive/postmortem enforcement — Tier B transcript-evidence durability and self-attestation provider-collision (spec §4.7); particularly whether `--postmortem` mode enforces the same Tier B durability checks as `--require-complete`
- (e) author-family-in-review bypass — declare an `author_family` value matching one of the three Phase B verdict families; or omit `author_family` entirely; case/Unicode normalization bypass on the `family == author_family` comparison
- (f) A-r6 SPEC-7 closure regression: did adding `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml` to §10.1 introduce any NEW diagram/prose mismatches (e.g., the diagram now lists the three modified files but a different prose section still claims a stale modified-file count; or the read/write flow arrows for the new boxes point the wrong direction; or the new boxes overflow the documented architecture cluster boundary)
- (g) A-r5/A-r6 SPEC-6 closure regression: does the role-set validation still enforce the role enum strictly (peer/alignment/adversarial), or did A-r6/A-r8 edits introduce a path where it can be satisfied by `{peer, peer, peer}`, by an unknown role string, or by case-folded variants? Does the adversarial-provider distinctness check still normalize provider strings the same way `family == author_family` does? Do the two A-r6 regression fixtures (`lifecycle-claim-missing-role.md`, `lifecycle-claim-same-provider-adversarial.md`) actually regress missing-role bypass AND same-provider-adversarial bypass — or are they hollow paste of the happy-path fixture
- (h) mismatch between the spec and the framework's real artifact model — particularly the user-facing Product-verdict branch (§4.6 + §4.9 §validate-FL-product); does this match Template 19's actual frontmatter shape and Phase B's real artifact pattern
- (i) patch-shape drift — does any §4 component widen the implementation surface past the v1.4.1 patch boundary announced in §1 / §5.1; did A-r6's and A-r8's incremental additions stay within patch class
- (j) NEW r8 — A-r8 SPEC-8 closure attack: did adding the author-family-in-product-review check actually close the bypass shape, or did it introduce a NEW failure surface? Probe specifically:
  - Does §4.9 `§validate-FL-product`'s author-family-exclusion sub-step actually parse Product verdict `family:` frontmatter, or does it merely add prose without naming the parse step?
  - Is the `author-family-in-product-review` diagnostic enforced unconditionally on user-facing FL retros (no `--manifest` required), as the spec claims?
  - Does the §6 seventh negative self-test invocation contract actually exercise the new bypass shape, or is it a hollow paste of the user-facing happy-path fixture (`lifecycle-claim-user-facing.md`)?
  - Does §8 Risk #10 wording pin the §4.9 sub-step name (so a future patch cannot silently rewrite §4.9 without §8 noticing)?
  - Does §11 contract-enumeration include the new `author-family-in-product-review` diagnostic in surface coverage, or is the new diagnostic invisible to the contract-enumeration check?
  - Does the §8 Risk #7 residual wording correction actually remove the contradiction (the prior wording said Product author-family overlap was permitted), or does the corrected wording still leave a parseable claim that Product can equal author?
  - Bypass attempts on the new check: Product verdict frontmatter omits `family:` entirely → does the verifier classify this as `missing-family` or fall through to PASS (silent bypass)? Case-folded variants (`Family: Claude-Opus` vs. canonical `family: claude-opus`) → does the parser case-normalize before comparing? Whitespace, NFKC quirks, surrogate pairs in the family value → does the parser normalize?
  - Cross-reference fidelity: do the citations in §4.9 constraints block (`framework.md:127`, `framework.md:167`, `templates/19-review-board-product.md:18`, `playbook.md:536-557`) actually point at the correct lines in the current bundle, or are they line-number rot from prior framework edits?

Read these before reviewing:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/05-review-board-adversarial.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/docs/handoffs/2026-04-24_framework-integrity-remediation-kickoff.md
5. /private/tmp/johnny-os-framework-amendment/docs/proposals/2026-04-24_framework-integrity-remediation-scope.md
6. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-build-plan.md
7. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Output requirements:
- Write the final adversarial review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r8-gemini-adversarial.md
- Frontmatter must include `phase: B.1`, `role: adversarial`, `family: gemini`, `evidence_labels_used: [static-inspection]`, `status: completed | halted`.
- Use the template's required structure and frontmatter.
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.

CRITICAL — output discipline (mandatory):

- Use your write_file tool to write the verdict directly to the output path. If your environment lacks file-write capability, then emit the verdict markdown as your stdout response such that the FIRST CHARACTER of the response is the literal `---` (the YAML frontmatter delimiter). Do NOT prefix the markdown with any preamble like "I have prepared..." or "Below is the review...". The wrapper that captures your stdout treats your entire response AS the artifact file; any prose before `---` corrupts the artifact's YAML frontmatter parse.
- Do NOT wrap the verdict in a fenced code block (no leading ```markdown / no trailing ```). Emit the markdown body as raw text.
- Your evidence_cap is `static-inspection`. In the frontmatter, set `evidence_labels_used: [static-inspection]` ONLY. Inside finding tables, label every Evidence cell as `static-inspection`. If a finding feels like it needs file:line confirmation, frame it as "orchestrator should confirm via direct-run" — do NOT claim `direct-run` yourself. The wrapper auto-fails the dispatch if any `direct-run` or `orchestrator-preflight` token appears anywhere in the verdict body or frontmatter.
- After writing the file (or after emitting the markdown to stdout), exit. Do NOT include any trailing prose.
- Do NOT run git commit. Do NOT write any file other than the verdict at the named output path.
