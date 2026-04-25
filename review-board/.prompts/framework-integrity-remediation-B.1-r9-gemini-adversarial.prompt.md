activate ontos

You are running Phase B.1 adversarial review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Round: r9
- Role: adversarial reviewer
- Family: gemini
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-gemini-adversarial.md

Round-9 context:
- This is the 9th review round of this spec. It was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r9. The current spec text on disk (3,471 lines) is the artifact under review — do NOT normalize back to any earlier commit. The spec contains inline markers for prior-round closures (A-r4 closures of SPEC-1..SPEC-4, A-r5 closure of SPEC-5, A-r5/A-r6 closure of SPEC-6, A-r6 closure of SPEC-7, A-r7 closures of DB-1/DB-2, A-r8 closure of SPEC-8, and A-r9 closure of B.3 r8 SPEC-6 regression). Treat those as claims to be attacked, not as load-bearing evidence. Note that the spec grew through A-r6 / A-r7 / A-r8 / A-r9 (A-r9 was prose-only — small in size but big in surface coverage), so any line numbers cited in prior B.3 verdicts are stale.
- Prior un-suffixed B.1/B.3 artifacts and the fifteen `-r5-`/`-r6-`/`-r7-`/`-r8-` board artifacts both exist in the same review-board/ directory. They describe earlier spec revisions and are NOT load-bearing inputs to your review.
- Preserved-blocker carry-forward (informational): the prior B.3 r8 verdict preserved exactly one ID — SPEC-6 (regression; Codex Alignment): role-set diagnostic contract was internally inconsistent because §4.9 pseudocode said `{peer, peer, alignment}` emits `duplicate-role` while §4.10 fixture table, §6 integration test, §8 attack surface, and §10.2 state-machine box all said the same missing-adversarial shape emits `missing-role`. The author's A-r9 revision is explicitly intended to close this regression via §4.9 pseudocode rewrite + §4.6 prose clause (i) rewrite + §4.6 halt rewrite + A.5 preamble addition + end-of-spec A-r9 closure attestation. Attack the closure: a label-pass-but-mechanism-broken pattern, or an attestation-says-X-but-grep-shows-Y pattern, or a prose-rewrite-leaves-cross-surface-stale pattern, is exactly the failure shape this deliverable was created to remediate.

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
- (f) A-r6/A-r7 SPEC-7 closure regression: did A-r9 prose edits to §4.9 / §4.6 introduce any NEW diagram/prose mismatches in §10.1 (e.g., the diagram still lists three external boxes but a different prose section now claims a different count; or the read/write flow arrows for the new boxes point the wrong direction)
- (g) A-r5/A-r6 SPEC-6 closure regression (the ORIGINAL closure): does the role-set validation still enforce the role enum strictly (peer/alignment/adversarial), or did A-r9 edits introduce a path where it can be satisfied by an unknown role string, or by case-folded variants? Does the adversarial-provider distinctness check still normalize provider strings the same way `family == author_family` does? Do the two A-r6 regression fixtures (`lifecycle-claim-missing-role.md`, `lifecycle-claim-same-provider-adversarial.md`) actually regress missing-role bypass AND same-provider-adversarial bypass — or are they hollow paste of the happy-path fixture? Are the fixture descriptions in §4.10 still consistent with §4.9 pseudocode after A-r9 prose changes
- (h) mismatch between the spec and the framework's real artifact model — particularly the user-facing Product-verdict branch (§4.6 + §4.9 §validate-FL-product); does this still match Template 19's actual frontmatter shape and Phase B's real artifact pattern after A-r9's prose touches
- (i) patch-shape drift — does any §4 component widen the implementation surface past the v1.4.1 patch boundary announced in §1 / §5.1; did A-r9's prose-only edits stay within patch class (no new principle, no phase-machine change, no new fixture, no new diagnostic, no new function, no new contract enumeration row); is the A-r9 closure attestation's "patch shape preserved" claim actually true, or did A-r9 sneak in a non-prose change
- (j) A-r8 SPEC-8 closure attack (carried forward from r8 lane j): does §4.9 `§validate-FL-product`'s author-family-exclusion sub-step still actually parse Product verdict `family:` frontmatter; is the `author-family-in-product-review` diagnostic still enforced unconditionally on user-facing FL retros; is the §6 seventh negative self-test still a real bypass-shape exercise (not a hollow paste); did A-r9 prose edits to adjacent text accidentally weaken any element of the SPEC-8 closure surface; bypass attempts on the new check still rejected (omit `family:`, case-folded variant, NFKC quirks)
- (k) NEW r9 — A-r9 SPEC-6 regression closure attack: did normalizing the diagnostic-semantics ({peer, peer, alignment} → missing-role; {peer, alignment, adversarial, peer} → duplicate-role) actually close the cross-surface inconsistency, or did it introduce a NEW failure surface? Probe specifically:
  - Does §4.9 pseudocode role-set sub-bullet now enumerate both shapes correctly (missing-required-role → `missing-role`; extra-duplicate-role-when-required-present → `duplicate-role`) without any leftover surface that still assigns `duplicate-role` to a missing-required-role shape? Search the entire spec for any phrase like "duplicate role with no other role of the missing type" or "a single role appears in place of a missing required role and emits duplicate-role" — these would be regression survivors.
  - Does §4.6 retro-template prose clause (i) state the normalized contract, and does the §4.6 halt condition use the same normalized contract? Are they cross-internally consistent or did the A-r9 rewriter touch one but leave the other stale?
  - Does the A.5 self-review preamble actually contain an A-r9 clause referencing the diagnostic normalization? Or is it a hollow placeholder ("(see A-r9 closure attestation)" without substantive prose)?
  - Do the end-of-spec A-r9 closure attestation grep claims actually hold against the on-disk text? Specifically: (i) `grep -nE 'duplicate role with no other role of (a|the) missing type' <spec>` SHOULD return zero hits; (ii) `grep -n 'adversarial absent' <spec>` SHOULD return ≥1 hit in §4.9 + §4.6; (iii) `grep -nE '\bten\b|\(10 fixtures\)' <spec>` SHOULD show fixture count UNCHANGED at ten; (iv) `grep -nE 'thirteen|13 internal' <spec>` SHOULD show internal-box count UNCHANGED at thirteen; (v) `grep -nE 'Three external boxes|three external boxes' <spec>` SHOULD show external box count UNCHANGED at three; (vi) `grep -n 'author-family-in-product-review' <spec>` SHOULD show SPEC-8 closure UNCHANGED. If ANY of these grep claims is stale (claim says X hits, reality says Y hits), that is a regression of A-r9's own attestation and a blocker.
  - Cross-surface scan: do §4.10 fixture table, §6 integration test, §8 Risk #8, §10.2 state-machine box, §11 enumeration rows ALL agree with the new normalized contract? Specifically check: does §4.10's fixture-description for `lifecycle-claim-missing-role.md` say the verifier emits `missing-role` (not `duplicate-role`)? Does §6's integration test for the missing-adversarial shape expect `missing-role` (not `duplicate-role`)? Does §8 Risk #8 mitigation still cite the correct diagnostic? Does §10.2's state-machine box correctly emit `missing-role` OR `duplicate-role` based on input shape?
  - Bypass attempts on the new normalization: does the verifier classify `{alignment, alignment, alignment}` (all three are `alignment` — no peer, no adversarial) as `missing-role`? Does it classify `{peer, alignment, adversarial, peer}` (all required present + one duplicate) as `duplicate-role`? What about `{peer, alignment, adversarial, unknown}` — does an unknown role string trigger a third-class error or fall into one of the two existing diagnostics ambiguously?
  - Cross-reference fidelity: are any line numbers cited in the A-r9 closure attestation correct against the current spec, or is it line-number rot?
  - Patch-shape preservation attack: does the A-r9 closure attestation claim "no new fixture" / "no new diagnostic" / "fixture count UNCHANGED at ten" — and is that actually true (count fixtures yourself)?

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
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r9-gemini-adversarial.md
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
