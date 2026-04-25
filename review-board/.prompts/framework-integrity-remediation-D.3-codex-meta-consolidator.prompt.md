activate ontos

You are running Phase D.3 meta-consolidation for the full llm-dev-v1 lifecycle.

Role:
- Phase: D.3 (Code Consolidation)
- Round: r1
- Role: meta-consolidator
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle (parent commit 381c3c4 plus uncommitted Phase C edits)
- Output path:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.3-verdict.md

Round-1 context:
- This is the first D.3 round. Phase C is complete; D.2 just produced
  three lens verdicts. Your job is to adjudicate them into a canonical
  verdict per Template 06.
- The orchestrator family is claude-opus. R-10 (Template 06 §
  Independent verification attestation) requires that the
  `verify-family-dispatch.sh --require-complete` output be confirmed
  by a non-orchestrator agent — codex (you) satisfies that rule.
- The deliverable is framework-only and not user-facing; do NOT add
  a Product-lens row, do NOT include a `## Watch-item re-attestation`
  section (manifest declares no watch_item), do NOT include a
  `## 5. Advisory stress-test section` (no advisory_sidecars[]
  declared). The deliverable's manifest does NOT declare
  `cardinality_assertions`; emit an info line in the
  pre-consolidation checks and skip the re-baseline step.

Verdicts to consolidate (consume EXACTLY these three; reject any
other artifact):
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-claude-sonnet-peer.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-codex-alignment.md
- /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-gemini-adversarial.md

Pre-consolidation setup (Template 06 §Pre-consolidation setup; v1.3+):

1. **Verify dispatch completeness.** Run:
   ```bash
   bash /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh \
     --require-complete \
     --intent /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-D.2-snapshot.yaml \
     --result /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-dispatch-result.yaml
   ```
   Capture stdout + stderr; sha256 the captured stdout output. ANY
   FAIL (pending entry, provider mismatch, hash drift, missing
   artifact, evidence-cap violation) → HALT. Record the captured
   sha256 in the verdict frontmatter under
   `verify_family_dispatch_verified_by`.

2. **Independent verification attestation (R-10).** You (codex) are
   non-orchestrator (orchestrator family = claude-opus). Record:
   ```yaml
   verify_family_dispatch_verified_by:
     family: codex
     session_id: <your codex session id>
     at: <ISO 8601 UTC timestamp of the verify run>
     command_output_sha256: <sha256 of the captured --require-complete stdout>
     intent_file_used: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-dispatch-intent-D.2-snapshot.yaml
     agent_tool_peer_verified:
       artifact_path: frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-claude-sonnet-peer.md
       artifact_sha256: <sha256 of that file>
       frontmatter_family: claude-sonnet
       frontmatter_role: peer
       frontmatter_status: completed
   ```

3. **Exclude quarantined artifacts.** Confirm none of the three D.2
   verdict files lives under `review-board/_invalidated/` and none
   declares `status: invalidated` or `do_not_consolidate: true` in
   frontmatter.

4. **Confirm verdict count.** `dispatch-intent.yaml` snapshot lists
   2 external entries (codex alignment + gemini adversarial); the
   Agent-tool-dispatched claude-sonnet peer artifact is the third.
   Total = 3 family verdicts. Match against intent + Agent-tool
   peer; HALT on schema-drift.

Hard rules:
- Use Template 06 (meta-consolidator) shape verbatim.
- This is review only. Do NOT edit any spec, fixture, schema,
  template, doctrine, or script file. Do NOT commit anything.
- The implementation author family was claude-opus; you (codex) are
  non-author. P3 + P10 satisfied.
- DO NOT use the orchestrator-direct fast-path. The deliverable's
  manifest does NOT declare `manifest_version: 1.2.0+`, so the fast-
  path is NOT eligible regardless of unanimity. Run the full
  meta-consolidator workflow (input inventory + P5 rules +
  contradictions + agreement analysis + metrics + decision summary).
- DO NOT use the author-direct variant.
- Apply Template 06 §Rules (P5):
  1. Preserve supported blockers (file:line + reproduction).
  2. Downgrade unsupported blockers to should-fix; auto-downgrade
     any blocker whose claimed evidence exceeds the family's
     `evidence_cap` (gemini = `static-inspection`, claude-sonnet =
     no declared cap, codex = `direct-run`).
  3. Separate contradictions from blockers; HALT if you cannot
     resolve a contradiction by direct inspection of the
     implementation.
  4. Separate should-fix from merge blockers.
  5. Consensus is evidence, not arithmetic. Three Approves do not
     override one evidenced blocker; two Needs-Fixes do not create
     a blocker if neither has evidence.
  6. You are forbidden to author the deliverable artifact (no
     spec edits, no implementation edits).
  7. Canonical artifact protection: only you write the canonical
     unsuffixed verdict file at the output path.

Read these before consolidating:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/06-meta-consolidator.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md  (for prior-round preserved-blocker-id history; B.3 r9 preserved 0 IDs)
6. The three D.2 verdict files listed above.
7. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh  (the implementation under review — direct inspection for resolving contradictions)

Round history note: This is the first D.3 round. The B.3 r9 verdict
preserved zero blocker IDs (the only preserved id at any prior round
was SPEC-6 at B.3 r8, which the author closed via A-r9 normalization
and B.3 r9 verified). Carry-forward circuit-breaker check: D.3 r1 is
the first round of Phase D consolidation; previous-round overlap is
n/a. (B-phase preserved IDs do not carry forward into D-phase
preserved IDs unless the same defect resurfaces in the
implementation; if D.2 reviewers preserved a blocker that mirrors
a B-phase preserved id, note the carry-forward explicitly in
agreement analysis.)

Output requirements:
- Write the canonical verdict to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.3-verdict.md
- Frontmatter must include: `id: framework-integrity-remediation-D.3-verdict`,
  `deliverable_id: framework-integrity-remediation`, `phase: D.3`,
  `round: r1`, `role: meta-consolidator`, `family: codex`,
  `families_consulted: [claude-sonnet, codex, gemini]`,
  `verdicts_consulted: [<paths>]`, `preserved_blocker_ids: [...]`
  (empty list `[]` is valid when verdict is Approve),
  `evidence_labels_used: [...]`, `consolidation_mode: meta-consolidator`,
  `status: completed`, plus the `verify_family_dispatch_verified_by`
  block above.
- Body must follow Template 06's full split-verdict shape:
  Context header (Phase / Date / Spec under review / Reviewers table
  with EXACTLY 3 rows / User-facing: false / Overall Status),
  Family verdict table (3 rows; no Product row),
  Pre-consolidation checks (input inventory, dispatch verification,
  Agent-tool peer verification, quarantine check, Product lens
  omission note, Watch-item re-attestation omission note,
  Advisory stress-test omission note, cardinality re-baseline info
  line),
  Preserved blockers (or "None"),
  Downgraded blockers (now should-fix),
  Should-fix findings,
  Minor findings,
  Contradictions,
  Agreement analysis (issues raised by ≥2 families / 1 family with
  reproduction / 1 family without preservation; prior-round closure
  regression check against SPEC-1..SPEC-8 ids),
  Round history (table with one row for D.3 r1; preserved IDs +
  notes),
  Metrics (table per Template 06 §Metrics with claimed / preserved /
  downgraded / should-fix / minor counts AND per-family counts +
  evidence cap),
  Required actions for author (numbered list; cite preserved-blocker
  IDs for each action; "None" if Approve),
  Smoke-check re-baseline implications (table; "no" rows + a final
  no-re-baseline-needed line if Approve),
  Decision summary (one paragraph).
- Verdict line: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named
  output path; no other files.
