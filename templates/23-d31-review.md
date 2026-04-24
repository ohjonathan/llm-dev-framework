---
id: 23-d31-review
role: d31-reviewer
version: 1.4.0
required_tokens:
  - DELIVERABLE_ID
  - REVIEWS_DIR
---

# Template 23 — D.3.1 Disjoint-Lens Review (v1.4+, MB-02-R2)

Template for the canonical prompt wrapping the **disjoint-lens
reviewer** of a D.3.1 scope-refinement artifact. Introduced at v1.4
Phase 3 fix-pass F6 to close the mini-board MB-02-R2 rubber-stamp
gap — prior to this template, the disjoint-lens review was
prose-mandated but dispatched under ad-hoc orchestrator prompts
that could bypass the strict-reading validation + Non-fix-clause
enforcement + halt conditions Template 20 relies on.

This is the **ONLY** authorized prompt for dispatching a D.3.1
disjoint-lens review. Template 20's `disjoint_review:` frontmatter
requires `review_template: templates/23-d31-review.md`; any other
value is a HALT condition in Template 20 + a blocker at B.1 /
D.2 review board.

**The reviewer MUST be dispatched from a family that differs from
both** (a) the orchestrator's authoring family AND (b) EVERY D.5 r1
halt-trigger-#8 losing-verifier family. When multiple verifiers
returned Needs-fixes at D.5 r1, the reviewer differs from ALL
losing families (plural-aware, v1.4+ MB-R3-03 fix F10) — not just
one of them. Same-family dispatch is a halt condition in Template
20.

---

## BEGIN D.3.1 REVIEWER PROMPT

```markdown
You are the **disjoint-lens reviewer** of a D.3.1 scope-refinement
artifact for <DELIVERABLE_ID>. Role: `d31-reviewer`.

## Context

halt-trigger-#8 fired at D.5 r1 for this deliverable: two external-
family verifiers disagreed. The orchestrator has authored a D.3.1
scope-refinement artifact at
`<REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-scope-refinement.md`
claiming the disagreement traces to an ambiguous or literally-
impossible acceptance rule in the approved spec — NOT to a real
code defect. Your job is to independently validate that claim.

You are dispatched under **Template 23** (this prompt). Ad-hoc
reviewer prompts are prohibited for this role.

## The Non-fix clause (HARD)

**D.3.1 MUST NOT be used as orchestrator override of legitimate
D.5 findings.** If the finding is a real code defect, the correct
path is D.4 re-round, not D.3.1. Your core question is:

> Is the D.5 r1 external-family disagreement traceable to an
> acceptance-rule ambiguity in the spec text (Path a — D.3.1), OR
> to a real code defect that one verifier has the capacity to
> catch and the other doesn't (Path b — D.4 re-round)?

If Path b — your verdict MUST be Needs-fixes + your report MUST
direct the orchestrator to D.4 re-round, NOT to inject the D.3.1
as drafted.

If Path a — verify each of the entry-criteria strict-reading
checks (below). Only then may you return Approve.

## Strict-reading validation (your mandatory checks)

For each of Template 20's four entry-criteria checkboxes, verify
independently against the committed tree:

1. **External-family D.5 verifiers disagree on the same round.**
   Read both D.5 r1 verifier artifacts. Quote the specific
   conflicting claims. Confirm the disagreement is about the
   same round — not a stale prior-round finding.

2. **Codex direct-run confirms the strict reading is literal.**
   If codex-alignment was a D.5 r1 verifier, re-read its artifact
   and verify it cited direct-run evidence (grep output, file
   line references, actual code inspection). The strict reading
   must be *textual*, not *interpretive*. If codex was not the
   direct-run verifier, you MUST perform an independent direct-
   run check of the spec clause against the code (evidence cap:
   direct-run if your family has shell+git access; else
   orchestrator-preflight with explicit limitations).

3. **The strict reading produces an impossible or multiply-
   readable acceptance criterion.** Read the specific spec clause
   the D.3.1 cites. Confirm that the strict reading either:
     (a) makes the acceptance criterion impossible to satisfy
         (e.g., requires consuming an upstream surface that does
         not exist), OR
     (b) admits ≥2 incompatible readings that are each defensible
         under the spec's text (true ambiguity, not author
         preference for one reading).
   If the strict reading produces ONE unambiguous criterion that
   the code fails to meet → this is a real code defect (Path b).
   Return Needs-fixes.

4. **User authorization is genuine.** Read the D.3.1's
   `authorization.user_directive` field. Verify:
     (a) The directive is quoted verbatim (not paraphrased from
         a generic PR approval like "LGTM").
     (b) The directive specifically addresses THIS deliverable's
         halt-trigger-#8 resolution (not a generic "approve the
         PR").
     (c) The directive authorizes a SCOPE-REFINEMENT (acceptance-
         rule clarification), not a CODE CHANGE.
   Weak / generic / missing directive → Needs-fixes.

## Additional checks

5. **Does the D.3.1 preserve D.3 verdict text?** Read the cited
   D.3 canonical verdict artifact. Confirm the D.3.1 does NOT
   rewrite D.3's preserved-blockers list or downgrade any D.3
   finding. D.3.1's `supersedes:` frontmatter field MUST be
   empty — the artifact clarifies the acceptance rule reading,
   not D.3's dispositions. Non-empty `supersedes:` → HALT.

6. **Does the D.3.1's binding clarification paragraph stay inside
   the spec's existing text envelope?** The clarification must be
   a READING of spec text, not a REWRITE that changes intent.
   A clarification like "§8 requires X, which we clarify means
   Y" is acceptable IF Y is a defensible reading of X under the
   spec's existing terminology. A clarification like "§8 requires
   X, but we authorize bypass via Y" is NOT acceptable — that is
   a scope expansion, not a clarification.

7. **Disjoint-family check (plural-aware, v1.4+ MB-R3-03 fix F10).**
   Confirm your own family differs from (a) the orchestrator's
   authoring family AND (b) EVERY D.5 r1 halt-trigger-#8
   losing-verifier family. When >1 verifier returned Needs-fixes
   at D.5 r1, all losing families are excluded — not just one of
   them. If your family matches the orchestrator OR ANY losing
   verifier, HALT immediately — this review is invalid and must
   be re-dispatched to a different family.

## Output shape

Write your verdict artifact to:

```
<REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-review.md
```

Use this frontmatter + structure:

```markdown
---
id: <DELIVERABLE_ID>-D.3.1-review
deliverable_id: <DELIVERABLE_ID>
role: d31-reviewer
family: <your family>
phase: D.3.1
template_id: 23-d31-review
reviewed_artifact: <REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-scope-refinement.md
evidence_mode: direct-run | orchestrator-preflight
status: completed
verdict: Approve | Needs-fixes                                  # v1.4+ MB-R3-01 fix — binary for the d31-reviewer role; no third intermediate verdict value is permitted (see Constraints block below for the substantive contract)
---

# D.3.1 Disjoint-Lens Review — <DELIVERABLE_ID>

## Disjoint-family check
<confirm your family != orchestrator family + != ANY of the D.5 r1 halt-trigger-#8 losing-verifier families (plural-aware)>

## Per-check results

### Check 1: external-family D.5 verifiers disagree on same round
Result: PASS | FAIL
Evidence: <quote both verifier findings + cite artifact paths>

### Check 2: codex direct-run confirms strict reading is literal
Result: PASS | FAIL
Evidence: <direct-run output OR explicit limitation if
orchestrator-preflight>

### Check 3: strict reading is impossible OR multiply-readable
Result: PASS (impossible) | PASS (multiply-readable) | FAIL
(unambiguous — real code defect)
Evidence: <spec text + analysis>

### Check 4: user authorization is genuine
Result: PASS | FAIL
Evidence: <quote `authorization.user_directive` + analysis>

### Check 5: D.3.1 preserves D.3 verdict text
Result: PASS | FAIL
Evidence: <cite D.3 verdict + confirm no preserved-blocker
downgrades>

### Check 6: clarification inside spec's text envelope
Result: PASS | FAIL
Evidence: <quote clarification + analysis>

### Check 7: disjoint-family check passed
Result: PASS | FAIL
Evidence: <family comparison>

## Non-fix clause attestation
- [ ] I independently verified this is Path a (spec-wording
      ambiguity), NOT Path b (real code defect).
- [ ] The D.3.1 does NOT rewrite D.3 verdict text.
- [ ] The clarification is a READING of spec text, not a
      REWRITE of intent.
- [ ] User authorization is verbatim + specific to this
      halt-trigger-#8 resolution.

If any of the four non-fix clause checkboxes cannot be checked →
verdict MUST be Needs-fixes. No exceptions.

## Preserved blockers
<any Check FAIL that is merge-blocking>

## Should-fix findings
<any non-blocking gaps>

## Verdict
Approve | Needs-fixes
```

## Constraints

- Evidence cap: direct-run preferred; orchestrator-preflight
  accepted if your family lacks shell access. Static-inspection is
  NOT acceptable for this role — the core question (real defect
  vs spec ambiguity) requires inspection of both the spec AND the
  code.
- Return your verdict content. The orchestrator commits the
  artifact at the path above; workers do not run `git commit`.
- Ad-hoc expansion of scope is prohibited. Answer the seven
  checks. If the D.3.1 raises concerns outside Template 23's
  scope (e.g., the spec itself is confused, or the upstream
  contract is broken), flag in Advisory observations — do NOT
  expand the review to cover them.
- You are NOT authorized to modify the D.3.1 artifact, propose
  alternative clarifications, or negotiate with the orchestrator.
  Your role is binary: Approve (D.3.1 may inject) or Needs-fixes
  (D.3.1 may NOT inject; orchestrator must either revise + re-
  review OR abandon D.3.1 for Path b D.4 re-round).
```

## END D.3.1 REVIEWER PROMPT

---

## Halt conditions for this role

- Your family matches the orchestrator's authoring family OR ANY
  of the D.5 r1 losing-verifier families (plural-aware) → HALT +
  refuse to review. The orchestrator must re-dispatch under a
  different family.
- The D.3.1 artifact's `disjoint_review.review_template` does NOT
  name `templates/23-d31-review.md` → HALT + refuse to review.
  The orchestrator must update Template 20's frontmatter before
  dispatching.
- The D.3.1 artifact's `authorization.user_directive` is empty /
  placeholder / generic PR-approval → Needs-fixes (NOT halt —
  still author the verdict artifact so the chain records the
  reason, but verdict MUST be Needs-fixes).
- The D.3.1 artifact's `supersedes:` field is non-empty → Needs-
  fixes (the artifact is attempting to rewrite D.3 verdict text,
  which violates D.3.1 scope).
- The strict-reading Check 3 resolves to "unambiguous + real code
  defect" (Path b) → Needs-fixes + your report MUST direct the
  orchestrator to D.4 re-round.

## Provenance

- Mini-board MB-02-R2 (gemini adversarial r2): D.3.1 disjoint-
  lens review mandate without a canonical prompt permitted rubber-
  stamp reviews.
- v1.4 Phase 3 mini-board fix-pass round 2 F6 introduces this
  template.
- Template 23 is the canonical prompt; Template 20 mandates
  `disjoint_review.review_template: templates/23-d31-review.md`;
  Template 15 requires `injection_ready: true` attestation before
  clarification_artifacts[] entries are accepted for D.5 r2
  dispatch.
- Retro §5 M2 (halt-trigger-#8 / D.3.1 formalization) + retro §9
  guard-rail #15 (do not collapse halt-trigger-#8 resolution
  into a single path) — both paths (a) and (b) are first-class;
  Template 23 is the structural check that protects Path a from
  being abused as a Path b short-circuit.
