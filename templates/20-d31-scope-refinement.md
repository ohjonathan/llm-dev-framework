---
id: 20-d31-scope-refinement
role: d31-scope-refinement
version: 1.4.0
required_tokens:
  - DELIVERABLE_ID
  - REVIEWS_DIR
---

# Template 20 — D.3.1 Scope-Refinement (v1.4+, M2)

Template for the orchestrator-authored scope-refinement artifact used
to resolve a D.5 external-family halt-trigger-#8 fire when — and ONLY
when — the disagreement traces to an ambiguous or literally-impossible
acceptance rule in the approved spec. See `playbook.md § D.5 verifier
halt` for the decision tree + entry criteria.

This artifact is orchestrator-authored, user-authorized, and
mechanically injected into D.5 r2 verifier prompts via Template 15's
optional `clarification_artifacts:` frontmatter.

**Non-fix clause (HARD).** D.3.1 MUST NOT be used as orchestrator
override of legitimate D.5 findings. If the finding is a real code
defect, the correct path is D.4 re-round. Authoring a D.3.1 artifact
to explain away a real defect is a framework violation (it rewrites
acceptance-rule intent post-hoc to match broken code). If you are
reading this template for that reason, stop.

**Dispatch composition.** This template wraps around
`01-worker-session-contract.md` like all other role templates, but
the dispatch is synchronous + orchestrator-authored. No external CLI
is invoked; the artifact is committed directly by the orchestrator
under user authorization.

---

## BEGIN D.3.1 ARTIFACT

```markdown
---
role: d31-scope-refinement
deliverable_id: <DELIVERABLE_ID>
phase: D.3.1
# What the scope-refinement clarifies. MUST cite the D.3 canonical
# verdict (e.g., <REVIEWS_DIR>/<DELIVERABLE_ID>-D.3-verdict.md) and
# name the specific acceptance-rule clause the clarification
# addresses (e.g., spec § 8 row 3).
clarifies:
  - path: <REVIEWS_DIR>/<DELIVERABLE_ID>-D.3-verdict.md
    section: <spec section or verdict section>
# What the clarification does NOT supersede. This field is a
# reminder that D.3.1 preserves D.3 verdict TEXT — only the
# acceptance-rule reading is clarified. Any blocker that was
# preserved at D.3 remains preserved unless the clarification
# resolves its root cause.
supersedes: []   # v1.4: explicitly empty per scope-refinement doctrine
# User authorization. The directive that authorized D.3.1 to open.
# Without user authorization, this artifact is invalid (see entry
# criteria).
authorization:
  user_directive: "<quote the user directive that authorized D.3.1>"
  timestamp: "<ISO-8601 UTC>"
# v1.4+ MB-02 fix (mini-board Phase 3 fix-pass F2), plural-aware
# clarification at MB-R3-03 fix F10: disjoint-lens review of this
# D.3.1 artifact is REQUIRED before Template 15 clarification_
# artifacts: can cite it. The review MUST be authored by a family
# that is NOT the orchestrator's authoring family AND NOT ANY of
# the D.5 r1 halt-trigger-#8 losing verifiers — when multiple
# verifiers returned Needs-fixes at D.5 r1, the reviewer differs
# from EVERY losing family (plural-aware). Self-certification
# alone is insufficient — the non-fix attestation checkboxes are a
# necessary-but-not-sufficient gate. See Entry criteria item 5 + the
# playbook § D.5 verifier halt Path (a) Action block.
#
# Template 23 (`templates/23-d31-review.md`) is the canonical prompt
# for dispatching the disjoint-lens reviewer. Ad-hoc reviewer prompts
# are prohibited (v1.4+ MB-02-R2 fix): the reviewer MUST be dispatched
# under Template 23 so the strict-reading validation + Non-fix-clause
# enforcement + halt conditions are normatively applied.
disjoint_review:
  reviewer_family: "<codex | gemini | claude — MUST differ from orchestrator family>"
  review_artifact: "<REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-review.md"
  review_template: "templates/23-d31-review.md"  # v1.4+ MB-02-R2 fix — canonical; ad-hoc prompts prohibited
  evidence_mode: "<direct-run | orchestrator-preflight>"
  verdict: "<Approve | Approve-with-fixes | Needs-fixes>"  # MUST be Approve for injection
# v1.4+ MB-02-R2 fix: orchestrator attestation that the cited
# disjoint_review artifact is READY for injection. Self-certified
# in v1.4 (greppable); mechanical cross-check in v1.4.1 via
# verify-p3.sh extension (verifies artifact exists + verdict:
# Approve + family matches + template ID matches). The attestation
# becomes the mechanical check's target in v1.4.1.
#
# **KNOWN LIMIT — v1.4 declarative-only window (MB-R3-02, Path C).**
# Under v1.4, these booleans are self-attested by the orchestrator
# — no mechanical script re-verifies them against on-disk state.
# An orchestrator who writes `true` without actually verifying, OR
# who drafts a disjoint_review artifact with correct frontmatter
# but hollow body, CAN bypass the v1.4 structural check. This is
# an acknowledged residual, not a silent omission. Adopters who
# opt into this chain in v1.4 MUST add a process-discipline check
# (e.g., human review of the disjoint_review artifact's body +
# evidence citations) until v1.4.1 mechanical cross-check lands.
# See `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`
# § SC-1.4.1-01 for the committed closure scope + timing.
injection_readiness:
  orchestrator_verified_artifact_exists: <true | false>       # disjoint_review.review_artifact path resolves on disk
  orchestrator_verified_verdict_approve: <true | false>       # disjoint_review artifact's verdict frontmatter == "Approve"
  orchestrator_verified_family_match: <true | false>          # disjoint_review artifact's family frontmatter == disjoint_review.reviewer_family
  orchestrator_verified_template_id_match: <true | false>     # disjoint_review artifact's frontmatter id derived from 23-d31-review
  verified_at: "<ISO-8601 UTC>"
  verified_by: "<orchestrator family + session slug>"
# What the clarification impacts downstream. Names the D.4 and D.5
# r2 artifacts that must re-evaluate under the clarified rule.
impact:
  affects_d4: <true | false>
  affects_d5_r2: true
  re-dispatched_verifier_artifacts:
    - <REVIEWS_DIR>/<DELIVERABLE_ID>-D.5-<family>-verifier.md
# Short name for the clarification, machine-readable.
slug: <short-kebab-case-name>
---

# D.3.1 Scope-Refinement — <DELIVERABLE_ID>

## Context

Which D.5 disagreement triggered this scope-refinement. Cite both
verifier artifacts by path; quote the specific conflicting claims.

- **Codex D.5 r1:** <path> — <quoted finding>
- **Gemini D.5 r1:** <path> — <quoted finding>

## Entry criteria check

Confirm all seven are satisfied (see `playbook.md § D.5 verifier halt`):

- [ ] External-family D.5 verifiers disagree on the same round.
- [ ] Codex direct-run confirms the strict reading is literal.
- [ ] The strict reading produces an impossible or multiply-readable
      acceptance criterion.
- [ ] User has explicitly authorized the scope-refinement (cite in
      `authorization:` frontmatter).
- [ ] **Disjoint-lens review of this D.3.1 artifact exists + returned
      Approve** (v1.4+ MB-02 fix; plural-aware at MB-R3-03 fix F10).
      The review artifact is authored by a family that differs from
      the orchestrator's family AND differs from EVERY D.5 r1 halt-
      trigger-#8 losing-verifier family (plural-aware — when >1
      verifier returned Needs-fixes at D.5 r1, all losing families
      are excluded from reviewing). Cite the review artifact path +
      family + verdict in `disjoint_review:` frontmatter. Without
      this, Template 15 `clarification_artifacts:` MUST NOT inject
      this D.3.1 into D.5 r2 (see playbook § D.5 verifier halt
      Path (a) Action).
- [ ] **Disjoint-lens review dispatched under Template 23**
      (v1.4+ MB-02-R2 fix). The disjoint reviewer was dispatched
      using `templates/23-d31-review.md` — the canonical prompt
      with strict-reading validation + Non-fix-clause enforcement
      + halt conditions. Ad-hoc reviewer prompts are prohibited.
- [ ] **Orchestrator attests injection readiness** (v1.4+ MB-02-R2
      fix). All four `injection_readiness.orchestrator_verified_*`
      frontmatter booleans are `true`: artifact-exists + verdict-
      approve + family-match + template-id-match. This is self-
      certified in v1.4 (greppable in the committed artifact);
      v1.4.1 adds `verify-p3.sh` extension to check these
      mechanically against the cited disjoint_review artifact.

## Clarification

Preserve D.3 verdict text. Add a binding clarification of the
acceptance rule. The clarification is a READING of the existing
spec, not a REWRITE.

- **Rule as written (spec § <N>):** <quote the exact spec text>
- **Strict reading (per D.5 codex):** <what the verifier enforced>
- **Binding clarification:** <prose that names the intended
  reading and cites user authorization>

## Impact on D.4

If the clarification does NOT require code changes (the clarified
rule is already satisfied by the as-written implementation):
`affects_d4: false`, and the path forward is directly to D.5 r2
with the clarification injected.

If the clarification DOES require code changes:
`affects_d4: true`, and a fix-author round precedes D.5 r2.

## Impact on D.5 r2

D.5 r2 verifier prompts MUST inject this artifact via Template 15
`clarification_artifacts:` so both verifiers evaluate against the
clarified rule. Re-dispatch both external-family verifier roles
under the clarified rule.

## Non-fix attestation

Confirm D.3.1 is NOT being used to override a real code defect:

- [ ] The codex finding is not a real code defect that direct-run
      detected + the spec wording agrees on.
- [ ] The clarification is a reading of existing spec text, not a
      rewrite that changes intent.
- [ ] Preserved blockers from D.3 remain preserved.

If any checkbox cannot be checked → ABORT. D.3.1 is not the right
resolution. Return to D.4 re-round path.
```

## END D.3.1 ARTIFACT

---

## Halt conditions

- `user_directive` empty or placeholder → orchestrator-authored
  override attempt. **HALT.** User authorization is a hard
  requirement.
- Any entry-criteria checkbox unchecked → wrong resolution path.
  **HALT.** Return to D.4 re-round.
- `supersedes:` non-empty → the artifact is attempting to rewrite
  D.3 verdict text, not clarify acceptance rule reading. **HALT.**
  D.3.1 preserves verdict text by design.
- `disjoint_review.verdict` != `Approve` OR `disjoint_review`
  fields empty / placeholder → **HALT.** D.3.1 may NOT inject into
  D.5 r2 without a disjoint-lens Approve. If `disjoint_review`
  returned `Needs-fixes`, address its findings + re-dispatch the
  disjoint review; only on `Approve` does the D.3.1 become
  injectable. (v1.4+ MB-02 fix.)
- `disjoint_review.reviewer_family` equals the orchestrator family
  OR equals **ANY** D.5 r1 halt-trigger-#8 losing-verifier family
  (plural-aware — when >1 verifier returned Needs-fixes at D.5 r1,
  the reviewer MUST differ from EVERY losing family, not just one
  of them) → **HALT.** The review must be genuinely disjoint
  against the full set of losing verifiers. (v1.4+ MB-02; plural-
  aware clarification added at MB-R3-03 fix F10.)
- `disjoint_review.review_template` != `templates/23-d31-review.md`
  → **HALT.** The disjoint reviewer MUST be dispatched under the
  canonical Template 23. Ad-hoc reviewer prompts bypass the
  strict-reading validation + Non-fix-clause enforcement + halt
  conditions that Template 23 normatively applies. (v1.4+ MB-02-R2.)
- Any `injection_readiness.orchestrator_verified_*` boolean is
  `false` OR absent OR placeholder → **HALT.** Orchestrator has
  not attested the disjoint_review artifact is ready for
  injection. Template 15 `clarification_artifacts:` MUST NOT
  reference this D.3.1 until all four attestations are `true`.
  (v1.4+ MB-02-R2 fix.)

## Provenance

- Retro §5 M2 (halt-trigger-#8 / D.3.1 formalization).
- D9 canonical exemplar:
  `docs/.project-internal/reviews/d9-cli-surface-D.3.1-scope-refinement.md`
  — the D9 run that validated the pattern live.
- D12 counter-exemplar: halt-trigger-#8 fired but D.3.1 was NOT
  used (real code defect → D.4 re-round).
- Retro §9 guard-rail #15 (do not collapse halt-trigger-#8 resolution
  into a single path) — both paths (a) and (b) are first-class.

v1.4 Phase 3 commit 3.2 (M2) introduced this template.
