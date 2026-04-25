activate ontos

You are running Phase B.3 canonical consolidation for the full llm-dev-v1 lifecycle.

Role:
- Phase: B.3
- Round: r7
- Role: meta-consolidator
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle
- Output path: /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r7-verdict.md
- Review board families consulted: [claude-sonnet, codex, gemini]

Round-7 context:
- This is the 7th canonical-consolidation round of this spec. The spec was originally authored at commit `efc4f12` and has been revised in place through A-r1..A-r6. The current spec text on disk (~3009 lines, +1626 / -272 vs. the committed `efc4f12` snapshot) is the artifact under review — do NOT normalize back to `efc4f12`.
- Prior un-suffixed B.1/B.3 artifacts and the eight `-r5-`/`-r6-` board artifacts both exist in the same review-board/ directory. They are NOT inputs to this consolidation. Use only the three r7 B.1 artifacts named below.
- Preserved-blocker carry-forward (informational): the prior B.3 r6 verdict preserved ID SPEC-7 (§10.1 architecture diagram and alignment list omit three Phase C modified files: `README.md`, `manifest/deliverable-manifest.schema.yaml`, and `manifest/example-user-facing-manifest.yaml`). The current spec claims an A-r6 closure of SPEC-7 plus A-r6 strengthening of the earlier A-r5 SPEC-6 closure. Do not treat the prior preservation as a current preservation; preserve only blockers carried forward by an r7 family verdict with sufficient evidence.
- Circuit-breaker (Template 06 §"Preserved-blocker circuit-breaker"): if the r7 preserved set overlaps the prior B.3 r6 preserved set on identical IDs (SPEC-7), that is a stagnation signal. Note the overlap explicitly in the verdict's "Notes" or "Decision summary" section; do not silently re-emit the prior preservation. Additionally, re-emergence of any of SPEC-1..SPEC-6 (already closed via A-r4/A-r5/A-r6) would constitute a regression of prior closure work and must be flagged explicitly.

Inputs to consolidate (r7 only):
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-codex-alignment.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-gemini-adversarial.md
- Spec under review:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Hard requirements:
- Use the full llm-dev-v1 framework and Template 06 meta-consolidator shape.
- This deliverable is framework-only and not user-facing; no Product verdict participates in B.3.
- No manifest declares `watch_item` for this deliverable; omit the Watch-item re-attestation section.
- No `advisory_sidecars[]` declared; omit the Advisory stress-test section.
- Preserve supported blockers (file:line + reproduction).
- Downgrade unsupported blockers per Template 06 §P5 (no reproduction / no file:line / judgment not fact).
- Auto-downgrade gemini blockers to should-fix unless corroborated by a same-finding direct-run citation from another lens (Template 06 evidence-cap rule).
- Separate contradictions from blockers.
- Do not edit the spec or the family verdicts.
- Your evidence_cap is `direct-run`. Direct-run permits cross-checking verdict claims against the spec on disk.

Read these before consolidating:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/06-meta-consolidator.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. the three r7 B.1 verdict artifacts
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md

Output requirements:
- Write the canonical verdict to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r7-verdict.md
- Frontmatter must include `phase: B.3`, `role: meta-consolidator`, `family: codex`, `families_consulted: [claude-sonnet, codex, gemini]`, `verdicts_consulted: [<the three r7 B.1 paths>]`, `preserved_blocker_ids: [<list>]`, `evidence_labels_used: [...]`, `status: completed | halted`.
- Use Template 06 required structure and frontmatter.
- Be explicit about whether the spec is:
  - Approve
  - Needs Fixes
  - Halted due to contradiction or missing evidence
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.

---

## Orchestrator addendum — R-10 independent-verification self-attestation

Before emitting the canonical verdict, run this attestation step inside this codex session (codex is non-orchestrator family per P14; the orchestrator session that dispatched you is `claude-opus`, so you satisfy the R-10 non-orchestrator rule):

**Important:** The B.3 r7 codex-meta-consolidator entry in the parent r7 dispatch-intent yaml is the dispatch that's currently running you — its result entry will be appended only AFTER you exit. Running `--require-complete` against the parent intent would therefore FAIL on a pending entry that is in-flight. The orchestrator has prepared a B.1-only snapshot intent file at:

  `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r7-snapshot.yaml`

that scopes verification to the two B.1 external dispatches you are about to consolidate (codex-alignment r7 + gemini-adversarial r7). The claude-sonnet peer was dispatched via the Agent-tool subagent path (Template 06's "Agent-tool-dispatched Claude verdicts") and therefore is NOT recorded in any dispatch-intent yaml — its verdict file lands on disk directly.

1. From `/private/tmp/johnny-os-framework-amendment`, ensure pyyaml is available in this codex sandbox before invoking the verifier. The verifier requires `python3 + pyyaml`; if the sandbox does not have pyyaml, it exits 2 (SKIP, prereq-unavailable) and consolidation must HALT. Install best-effort:

   ```bash
   python3 -c "import yaml" 2>/dev/null \
     || python3 -m pip install --quiet --user pyyaml 2>/dev/null \
     || python3 -m pip install --quiet --break-system-packages pyyaml 2>/dev/null \
     || true
   python3 -c "import yaml; print('pyyaml OK ' + yaml.__version__)" || echo "pyyaml UNAVAILABLE"
   ```

   Then run the verification against the B.1 r7 snapshot, capture stdout, and compute sha256:

   ```bash
   bash frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh \
     --require-complete \
     --intent frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r7-snapshot.yaml \
     --result frameworks/llm-dev-v1/review-board/framework-integrity-remediation-r7-dispatch-result.yaml \
     2>&1 | tee /tmp/vfd-attest-r7.txt
   shasum -a 256 /tmp/vfd-attest-r7.txt | awk '{print $1}'
   ```

   Expected outcome: exit 0, with two PASS lines (codex-alignment-r7 + gemini-adversarial-r7). If the verifier exits non-zero, HALT (see step 4). Note: the r5 attempt-1 was halted at attempt 1 (preserved at `frameworks/llm-dev-v1/review-board/_invalidated/framework-integrity-remediation-B.3-r5-verdict-attempt1.md`) because pyyaml was unavailable in the codex sandbox; the install step above closes that environmental gap.

2. Independently confirm the claude-sonnet peer r7 verdict file exists and has matching frontmatter (the Agent-tool path bypasses the wrapper's hash check, so you must spot-check it yourself):

   ```bash
   test -s frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
   head -10 frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
   shasum -a 256 frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
   ```

   The file must exist and be non-empty; the frontmatter must declare `family: claude-sonnet`, `role: peer`, `phase: B.1`, `status: completed`.

3. Embed the attestation block in the verdict frontmatter exactly as Template 06 § "Independent verification attestation (v1.3+ R-10)" requires:

   ```yaml
   verify_family_dispatch_verified_by:
     family:                codex
     session_id:            <this codex session identifier>
     at:                    <ISO 8601 UTC timestamp at the moment you ran the command>
     command_output_sha256: <the sha256 you computed above>
     intent_file_used:      frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-B.1-r7-snapshot.yaml
     agent_tool_peer_verified:
       artifact_path:       frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-r7-claude-sonnet-peer.md
       artifact_sha256:     <the sha256 you computed in step 2>
       frontmatter_family:  claude-sonnet
       frontmatter_role:    peer
       frontmatter_status:  completed
   ```

4. HALT and emit the canonical verdict with `status: halted` and a `## Halt reason` section if any of:
   - the verifier exits non-zero (mismatch, missing artifact, evidence-cap violation, hash drift),
   - any of the three r7 B.1 verdict files is missing, empty, or unreadable,
   - any r7 B.1 verdict's frontmatter `family:` does not match the expected family.

5. Do NOT hand-author the attestation block. The sha256 must be the actual hash of stdout produced by the script invocation in this session. The orchestrator (claude-opus) cannot self-attest under R-10 — that is precisely why this self-attestation step is delegated to you.
