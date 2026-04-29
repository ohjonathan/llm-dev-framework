---
id: meta-orchestrator-role-B.1-claude-sonnet-peer
deliverable_id: meta-orchestrator-role
phase: B.1
round: 1
role: peer-reviewer
family: claude-sonnet
spec_doc: frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# B.1 Peer Review — meta-orchestrator-role (round 1)

## 1. Context header

- **Spec doc:** frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md
- **Date:** 2026-04-28
- **Reviewer family:** claude-sonnet
- **Author family (excluded from this review):** claude (Claude Opus authored the spec — non-self enforced at agent-instance level)
- **Lens:** peer (primary; internal coherence + clarity)
- **Overall verdict:** Approve with watch-items

---

## 2. Findings

| ID | Severity | Description | Location | Evidence | Attack vector |
|----|----------|-------------|----------|----------|---------------|
| PEER-1 | should-fix | `§3.8 S5` names "a Claude Meta Orchestrator" exclusively: "a Claude Meta Orchestrator must not hardcode model versions for other providers." P14 is symmetric and universal — any Meta Orchestrator from any provider is bound. The phrasing creates a coherence hole: a Codex Meta Orchestrator session reading this spec literally would not be governed by S5. Phase C implementation of Template 24's stop-conditions section inherits the narrowed text verbatim per §12's carry-forward mandate. | spec §3.8, S5 | static-inspection | B-A3 |
| PEER-2 | should-fix | §13 (P18 lifecycle backing inventory) lists the Phase B canonical verdict as `meta-orchestrator-role-B.1-r1-verdict.md`, but the boundary-table row in §4 (last row, "User-routing requirement") says Meta Orchestrator routes on "stop conditions S1–S7 only" with no mention of regular per-round clean-boundary continuation. This is not a factual error but a completeness gap: the boundary table omits a "halt-circuit-breaker trigger" row, so an implementer consulting §4 exclusively cannot determine when to escalate a B-round stalemate vs continue autonomously. The worked example set in §3.5 covers trigger/no-trigger cases, but the boundary table is the authoritative reference surface and should be consistent with the full decision procedure. | spec §4 (boundary table last row) | static-inspection | B-A5, coherence |
| PEER-3 | should-fix | Q3 in §3.4's decision procedure allows Meta Orchestrator to open a session only when the work is "bounded to meta-cycle artifacts only." The standard-outputs list (§3.7) includes O5: "A scope-lock manifest covering more than one deliverable." A scope-lock manifest is also a recognized Orchestrator artifact per §4 boundary-table row "Artifact authoring." The two rows overlap on this artifact type: `cross-deliverable scope-lock manifest` appears in both Orchestrator and Meta Orchestrator artifact columns (§4). The distinction drawn — Orchestrator authors a single-deliverable scope-lock; Meta Orchestrator authors a cross-deliverable scope-lock — is present but not called out with sufficient clarity to prevent an implementer from conflating the two during Phase C. A parenthetical clarification in §3.7 O5 and in §4 would make the distinction unambiguous. | spec §3.7 O5; spec §4 "Artifact authoring" row | static-inspection | B-A2, coherence |
| PEER-4 | should-fix | §13 (P18 inventory) records D.5 verifier output paths as a prose description ("D.5 verifier outputs (codex + gemini)") without explicit file paths matching the artifact-contract naming convention from framework.md. All other entries in §13 carry explicit paths. The tracker (docs/trackers/meta-orchestrator-role.md) carries the actual paths (`review-board/meta-orchestrator-role-D.5-codex-verifier.md`, `review-board/meta-orchestrator-role-D.5-gemini-verifier.md`). For `verify-lifecycle-claim.sh` to operate mechanically, §13 must contain the exact paths or an explicit pointer to the tracker row. The current prose description creates an ambiguity between what the spec declares and what the verifier will scan. | spec §13 | static-inspection | B-A6 |
| PEER-5 | nit | §6.2 section 12 ("Final report schema reference") instructs the template to point to `01-worker-session-contract.md` § final-report schema, "with the Meta Orchestrator-specific fields enumerated." The spec does not enumerate those fields here. A Phase C author must infer what "Meta Orchestrator-specific fields" means — there is no list in §6 or elsewhere in the spec identifying which fields are specific to this role vs which are inherited from the standard session-contract schema. This is low-risk because the worker session contract template is stable, but a short enumeration (e.g., `meta_cycle_id`, `spanning_deliverables`, `invocation_trigger_fired`) would let Phase C author Template 24 section 12 without re-asking. | spec §6.2 §12 | static-inspection | B-A6, implementability |
| PEER-6 | nit | The `Authored by` cell of the §3.1 Roles-table row reads "claude-opus or codex (rotate per cycle); never the same family that authored the meta-cycle's primary input artifact." This is the only place in the spec that records the rotation convention, and it states it as a normative constraint in a table cell rather than in a named principle or §3.2 authority section. The constraint is operationally real — it prevents same-family authoring — but its placement in the table cell makes it easy to miss and hard to cite by ID. The carrier is a display-level artifact (the Roles table row as it will appear in `framework.md`) rather than doctrine prose. If the Phase C author copies the table row verbatim and the framework.md reader skips the `Authored by` column, the constraint is invisible. Consider promoting the rotation rule to a sentence in §3.2, or at minimum flagging it as normative in §3.1 with an explicit "see §3.2 for enforcement." | spec §3.1, §3.2 | static-inspection | B-A1, coherence |
| PEER-7 | nit | §2 Scope item "Cluster F — Verifier-coverage audit" is listed as `[ ]` (open checkbox), implying it is an implementation task. Cluster G is also listed as `[ ]`. The checklist notation is used for all seven clusters, but Clusters F and G are self-referential or lifecycle obligations rather than Phase C implementation items: Cluster F is a Phase A audit (the audit result is already recorded in §8.1–§8.2), and Cluster G consists of artifacts produced across the full lifecycle (the spec itself; B.1 review-board artifacts; D.6 gate; etc.). The checklist implies these are Phase C deliverables, which is misleading — a Phase C author might over-interpret them as work they are obligated to produce in a single implementation session. | spec §2 Cluster F, Cluster G checkboxes | static-inspection | coherence |

---

## 3. Attack-vector coverage matrix

| Vector | Attacked? | Finding IDs |
|--------|-----------|-------------|
| B-A1 paper-distinction | yes | PEER-6 (rotation rule invisible in table cell; risk of collapsing to "whoever does meta work") |
| B-A2 scope-creep | yes | PEER-3 (cross-deliverable scope-lock manifest artifact overlap with Orchestrator column) |
| B-A3 authority-block | yes | PEER-1 (S5 names "Claude" exclusively, leaking authority gap for non-Claude Meta Orchestrator sessions) |
| B-A4 layer-fence | yes | No findings: §5 / §5.1 are internally consistent; the "operating assumption" / "conditional future intent" framing is explicit and sticky. The circular-citation concern (proposal cites note; note recommends proposal) is handled correctly — the spec does not cite the FSM note as ratified doctrine. Clean. |
| B-A5 decision-procedure | yes | PEER-2 (boundary table last row does not capture halt-circuit-breaker trigger; potential false-negative for implementers consulting §4 only) |
| B-A6 verifier-gap | yes | PEER-4 (§13 D.5 verifier output paths are prose, not explicit file paths, potentially causing verify-lifecycle-claim.sh to silently misfire); PEER-5 (Template 24 §12 Meta Orchestrator-specific fields not enumerated) |

---

## 4. Internal coherence audit

### Cross-reference consistency (M-A*, M-NA*, T*, N*, O*, S*, B-A*)

All named cross-references are internally consistent within the spec:

- M-A1…M-A4 and M-NA1…M-NA5 are used correctly throughout §3.2, §3.4 (Q2), §3.8 (S7), §4, §6.2, and §14.
- T1–T5 map cleanly to Q1 in §3.4, the worked examples in §3.5, and the trigger list in §3.3.
- N1–N6 are internally consistent with the decision procedure (Q1 NO → N1 through N6 all satisfy Q1 NO).
- O1–O6 are internally consistent with §3.7 and §3.4 Q3.
- S1–S7 are consistent across §3.8, §4 (last row), §6.2 (section 8), and §12. The single coherence hole is S5 naming "Claude" specifically (PEER-1).
- B-A1…B-A6 are defined in §14 and match the attack vectors expected.

One cross-reference gap: M-NA4 ("Merge `llm-dev` and FSM, Ontos, or Johnny-OS into one system") appears in §3.2 but is **not** referenced in §3.4 (Q2 cites only M-NA1, M-NA2, M-NA3 — not M-NA4) and is **not** included in the S7 stop condition ("any in-session attempt to violate M-NA1 / M-NA2 / M-NA3 / M-NA5"). M-NA4 is therefore present in the authority block but absent from the enforcement pathways. This is a nit-level coherence gap: the failure mode it guards (system merger) would almost certainly also trip S3 (Architectural fork) and Q3 (would not be bounded to meta-cycle artifacts), so it is not dangerously uncovered — but the omission from S7 means a self-incident log entry is not explicitly required when a Meta Orchestrator session attempts to violate M-NA4.

### Boundary table (§4) vs decision procedure (§3.4) vs worked examples (§3.5)

The boundary table and decision procedure are consistent on the core separation. The "Dispatch authority" row in §4 introduces a phrase that requires Phase C author care: "Meta-cycle dispatchers (other Meta Orchestrators or Workers authoring meta-cycle artifacts) only." The phrase "Workers authoring meta-cycle artifacts" is not explained further — it implies that a Worker can be dispatched by a Meta Orchestrator to produce a meta-cycle artifact (e.g., a cross-deliverable verification ledger). This is consistent with §3.4 Q3 allowing meta-cycle artifacts as outputs, but the class of "Workers authoring meta-cycle artifacts" is not enumerated in any named role in `framework.md`'s Roles table. A Phase C author implementing Template 24's composition notes would need to decide whether to add such a dispatch path and how to label it. This is a should-fix level gap if Phase C is expected to specify dispatch pathways; it is low-risk if Template 24 only opens the meta-cycle and defers dispatch to per-deliverable Orchestrators.

### Template 24 schema (§6) completeness for Phase C authorship

§6 provides a complete enough schema for Template 24:

- Frontmatter is fully specified (§6.1) with exact YAML key/value shapes.
- Section enumeration is complete (§6.2, 12 mandatory sections in order).
- Composition rules are explicit (§6.3: does not replace Templates 00, 02, 11).
- The only underspecification is §6.2 section 12 ("Meta Orchestrator-specific fields" — PEER-5), which is low-risk but means Phase C must infer or decide the field names without spec guidance.

### Success criteria (§10) testability

S-C 1–10 are evaluated for testability:

- S-C 1: `grep -E "Meta Orchestrator.*Does not"` — directly runnable. Testable. Clean.
- S-C 2: presence check on playbook section name + 6-part content. Partially mechanical; the "all six required parts" check requires a human or a custom script. The spec does not provide a grep-equivalent for the 6-part check. Flagged as a known mild under-specification: a reviewer could disagree on what constitutes "T1–T5" being present (are they literal headers, or prose mentions?).
- S-C 3: playbook entry-points table row — greppable. Testable. Clean.
- S-C 4: template structure conformance — `verify-frontmatter.sh` catches frontmatter; the 12-section check has no named verifier. This is consistent with the acknowledged verifier gap in §8. Testable for frontmatter; partially untestable for sections.
- S-C 5: public-doc content checks — inspectable. Testable.
- S-C 6: `verify-all.sh` pass — directly runnable. Testable.
- S-C 7: enum grep — directly runnable. Testable.
- S-C 8: `verify-d6-gate.sh` fixture — directly runnable. Testable.
- S-C 9: `git merge --no-ff` clean — directly runnable. Testable.
- S-C 10: retrospective existence + `≥6 framework-learnings` — inspectable. Testable.

All ten success criteria are testable by a reviewer. No success criterion depends on a non-deterministic check. Clean.

---

## 5. Phase C implementability check

Assessment of each scope item S1–S12 from the tracker:

| Scope ID | Item | Phase C implementable from spec alone? | Gap |
|---|---|---|---|
| S1 | Meta Orchestrator row in `framework.md` Roles table | Yes — §3.1 provides the exact row content | None |
| S2 | Optional P19 principle | Yes — conditional; only if B.1 recommends it | None; this review does not recommend adding P19 (the spec's prose coverage of the role's principles is sufficient for a pilot; P19 can be added after operational experience) |
| S3 | Playbook section "Meta-orchestrator role — framework continuity" | Mostly yes — §3.3 through §3.8 provide the content | The insertion-point re-verification obligation (obligation 5 from canonical verdict §4.3) is correctly passed to the spec, and the spec names the section title; Phase C author must still do the direct read of playbook.md to confirm insertion coordinates |
| S4 | Playbook entry-points row for Template 24 | Yes — S-C 3 gives the exact trigger phrase | None |
| S5 | Template 24 | Mostly yes — §6 is detailed enough | Minor underspecification of Meta Orchestrator-specific fields in section 12 (PEER-5) |
| S6 | README banner bump | Yes — §7.1 is concrete | None |
| S7 | CHANGELOG entry | Yes — §7.2 is concrete | None |
| S8 | ROADMAP entry | Yes — §7.3 is concrete | None |
| S9 | PROVENANCE update | Yes — §7.4 is concrete | None |
| S10 | Manifest enum widening | Yes — §9 specifies exact enum entry and what NOT to add | None |
| S11 | Layer fence as proposal-level claim, not ratified doctrine | Yes — §5.1 phrasing is explicit | None |
| S12 | Verifier-coverage audit | Yes — §8 records the audit result and accepts the gap | None; the gap acceptance is sound (partial coverage confirmed by PEER-4 for D.5 verifier paths) |

Overall Phase C implementability: **high**. S1–S12 are all actionable from the spec. PEER-1 (S5 "Claude" scope narrowing) is the most important fix before Phase C, because Template 24's halt catalog inherits S5 verbatim per §12's carry-forward mandate and a Codex Meta Orchestrator would see a Claude-scoped stop condition in the template they are executing.

---

## 6. Verdict

**Approve with watch-items**

Justification: The spec is internally coherent, the decision procedure (§3.4 Q1/Q2/Q3) is crisp, the success criteria are testable, and the Template 24 schema (§6) is complete enough for Phase C authorship. The boundary table (§4) and worked examples (§3.5) are consistent with each other. The layer-fence framing (§5/§5.1) is honest and sticky — the spec correctly treats the FSM-layering note as a proposal-level input, not ratified doctrine, resolving the pre-A U3 finding cleanly.

Four should-fix items require attention before Phase C: PEER-1 (S5 scoped to "Claude" exclusively — violates P14 universality and will propagate into Template 24 via §12 carry-forward), PEER-2 (boundary table §4 last row does not capture halt-circuit-breaker routing, creating a false-negative risk for implementers consulting §4 as the authoritative boundary reference), PEER-3 (cross-deliverable scope-lock manifest appears in both Orchestrator and Meta Orchestrator artifact columns without a crisp distinction callout), and PEER-4 (§13 P18 inventory uses prose for D.5 verifier paths where explicit file paths are needed for `verify-lifecycle-claim.sh` to operate mechanically). None of these is a blocker-grade defect — the spec's overall architecture is sound — but PEER-1 in particular must be fixed before Phase C because the carry-forward mandate in §12 will propagate the provider-scoped language into a normative template. The three nits (PEER-5, PEER-6, PEER-7) are low-risk but reduce Phase C author friction if addressed.

---

## 7. Notes

Round 1. Author family is claude-opus (non-self at agent-instance level confirmed — this is claude-sonnet, a distinct instance). No halt conditions triggered during review. M-NA4 omission from Q2/S7 (noted in §4 coherence audit above) is not raised as a standalone finding because it is covered by adjacent stop conditions (S3, Q3) and does not create an exploitable gap; it is logged here for the consolidator's consideration.

The spec does not declare a `watch_item:` (P15 discipline), consistent with the pilot-role status and the non-user-facing nature of this deliverable.
