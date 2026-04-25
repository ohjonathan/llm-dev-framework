activate ontos

You are running Phase B.1 adversarial review for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.1
- Role: adversarial reviewer
- Family: gemini
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Artifact under review: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-gemini-adversarial.md

Hard requirements:
- Use the full llm-dev-v1 framework and Template 05 adversarial-review shape.
- This is review only. Do not edit the spec. Do not implement code. Do not consolidate verdicts.
- The spec author family was claude-opus; you are a distinct reviewer family.
- This deliverable is framework-only and not user-facing; do not add a Product-lens review.
- Ground blocker findings in file:line citations to the spec and framework docs.

Adversarial focus:
- loopholes in the new lifecycle-backing verifier
- label laundering or hollow-artifact bypasses
- under-specified archive/postmortem enforcement
- mismatch between the spec and the framework's real artifact model
- patch-shape drift hidden inside "just one verifier" framing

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
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-gemini-adversarial.md
- Use the template's required structure and frontmatter.
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly.

CRITICAL — output discipline (mandatory):

- Use your write_file tool to write the verdict directly to the output path. If your environment lacks file-write capability, then emit the verdict markdown as your stdout response such that the FIRST CHARACTER of the response is the literal `---` (the YAML frontmatter delimiter). Do NOT prefix the markdown with any preamble like "I have prepared..." or "Below is the review...". The wrapper that captures your stdout treats your entire response AS the artifact file; any prose before `---` corrupts the artifact's YAML frontmatter parse.
- Do NOT wrap the verdict in a fenced code block (no leading ```markdown / no trailing ```). Emit the markdown body as raw text.
- Your evidence_cap is `static-inspection`. In the frontmatter, set `evidence_labels_used: [static-inspection]` ONLY. Inside finding tables, label every Evidence cell as `static-inspection`. If a finding feels like it needs file:line confirmation, frame it as "orchestrator should confirm via direct-run" — do NOT claim `direct-run` yourself. The wrapper auto-fails the dispatch if any `direct-run` or `orchestrator-preflight` token appears anywhere in the verdict body or frontmatter.
- After writing the file (or after emitting the markdown to stdout), exit. Do NOT include any trailing prose.
- Do NOT run git commit. Do NOT write any file other than the verdict at the named output path.
