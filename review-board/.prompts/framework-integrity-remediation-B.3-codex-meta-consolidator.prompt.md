activate ontos

You are running Phase B.3 canonical consolidation for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.3
- Role: meta-consolidator
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-verdict.md
- Review board families consulted: [claude-sonnet, codex, gemini]

Inputs to consolidate:
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-codex-alignment.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-gemini-adversarial.md
- Spec under review:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Hard requirements:
- Use the full llm-dev-v1 framework and Template 06 meta-consolidator shape.
- This deliverable is framework-only and not user-facing; no Product verdict participates in B.3.
- Preserve supported blockers.
- Downgrade unsupported blockers per framework rules.
- Separate contradictions from blockers.
- Do not edit the spec or the family verdicts.

Read these before consolidating:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/06-meta-consolidator.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. the three B.1 verdict artifacts
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Output requirements:
- Write the canonical verdict to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-verdict.md
- Use Template 06 required structure and frontmatter.
- Be explicit about whether the spec is:
  - Approve
  - Needs Fixes
  - Halted due to contradiction or missing evidence

---

## Orchestrator addendum — R-10 independent-verification self-attestation

Before emitting the canonical verdict, run this attestation step inside this codex session (codex is non-orchestrator family per P14; the orchestrator session that dispatched you is `claude-opus`, so you satisfy the R-10 non-orchestrator rule):

**Important:** The B.3 codex-meta-consolidator entry in the parent
`framework-integrity-remediation-dispatch-intent.yaml` is the dispatch
that's currently running you — its result entry will be appended only
AFTER you exit. Running `--require-complete` against the parent intent
would therefore FAIL on a pending entry that is in-flight. The
orchestrator has prepared a B.1-only snapshot intent file at
`frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-snapshot.yaml`
that scopes verification to the two B.1 external dispatches you are
about to consolidate (codex-alignment + gemini-adversarial). The
claude-sonnet peer was dispatched via the Agent-tool subagent path
(template 06's "Agent-tool-dispatched Claude verdicts") and therefore
is NOT recorded in any dispatch-intent yaml — its verdict file lands
on disk directly.

1. From `/private/tmp/johnny-os-framework-amendment`, run the
   verification against the B.1 snapshot, capture stdout, and compute
   sha256:

   ```bash
   bash frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh \
     --require-complete \
     --intent frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-snapshot.yaml \
     --result frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-result.yaml \
     2>&1 | tee /tmp/vfd-attest.txt
   shasum -a 256 /tmp/vfd-attest.txt | awk '{print $1}'
   ```

   Expected outcome: exit 0, with two PASS lines (codex-alignment +
   gemini-adversarial). If the verifier exits non-zero, HALT (see step 4).

2. Independently confirm the claude-sonnet peer verdict file exists
   and has matching frontmatter (the Agent-tool path bypasses the
   wrapper's hash check, so you must spot-check it yourself):

   ```bash
   test -s frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
   head -10 frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
   shasum -a 256 frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
   ```

   The file must exist and be non-empty; the frontmatter must declare
   `family: claude-sonnet`, `role: peer`, `phase: B.1`, `status: completed`.

3. Embed the attestation block in the verdict frontmatter exactly as
   Template 06 § "Independent verification attestation (v1.3+ R-10)"
   requires:

   ```yaml
   verify_family_dispatch_verified_by:
     family:                codex
     session_id:            <this codex session identifier>
     at:                    <ISO 8601 UTC timestamp at the moment you ran the command>
     command_output_sha256: <the sha256 you computed above>
     intent_file_used:      frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-snapshot.yaml
     agent_tool_peer_verified:
       artifact_path:       frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-claude-sonnet-peer.md
       artifact_sha256:     <the sha256 you computed in step 2>
       frontmatter_family:  claude-sonnet
       frontmatter_role:    peer
       frontmatter_status:  completed
   ```

4. HALT and emit the canonical verdict with `status: halted` and a
   `## Halt reason` section if any of:
   - the verifier exits non-zero (mismatch, missing artifact, evidence-cap violation, hash drift),
   - any of the three B.1 verdict files is missing, empty, or unreadable,
   - any B.1 verdict's frontmatter `family:` does not match the expected family.

5. Do NOT hand-author the attestation block. The sha256 must be the
   actual hash of stdout produced by the script invocation in this
   session. The orchestrator (claude-opus) cannot self-attest under
   R-10 — that is precisely why this self-attestation step is
   delegated to you.
