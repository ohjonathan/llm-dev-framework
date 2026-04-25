---
id: framework-integrity-remediation-B.1-r8-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: B.1
round: r8
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / B.1 / r8 / claude-sonnet

## File-existence attestation (Template 03 v1.3+ requirement)

```
branch:  codex/framework-amendment-cycle  (git branch --show-current)
commit:  381c3c423d0f905e0abd1c5ea824c610554e8923  (git rev-parse HEAD)
tracked: frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md  (git ls-files)
lines:   3339  (wc -l)
```

Evidence: `direct-run` — commands executed from working tree.

---

## Round-8 primary task: SPEC-8 closure re-test

The prior B.3 r7 verdict preserved exactly one blocker: **SPEC-8** — Product
verdicts may be authored by the deliverable author family (the spec at r7
exempted Product verdicts from P3's universal author-family exclusion). The
A-r8 fix-pass is explicitly intended to close SPEC-8. I re-tested SPEC-8
closure first per the prompt.

### SPEC-8 closure status: VERIFIED CLOSED

Evidence: `direct-run` grep against the on-disk spec at commit `381c3c4`.

Each of the seven named A-r8 changes was confirmed present:

**§4.1 P18 user-facing extension** (spec lines 299–304): The final sentences
of the P18 user-facing extension paragraph now read: "P3 author-family
exclusion still applies to the Product lens — Template 19's 'three engineering
families' are the three NON-AUTHOR engineering reviewer families (P3 universal
author-family exclusion per `framework.md`); a Product verdict whose `family:`
frontmatter equals `author_family` is rejected by the verifier with
`author-family-in-product-review`." Diagnostic cited. Closure language
present. `(Added in A-r8 to close B.3 r7 SPEC-8.)` marker present.
Evidence: `direct-run`.

**§4.6 halt conditions** (spec lines 602–610): New halt bullet present —
"The retrospective claims `mode_label: framework lifecycle` AND `user_facing:
true` AND any cited Phase B Product verdict OR the cited Phase D.2 Product
verdict carries `family: <author_family>` in its frontmatter (P3
author-family exclusion breach for the Product lens — Template 19 permits
Product overlap with one of the three non-author engineering reviewer
families, not with the author family). Halt; escalate. (Added in A-r8 to
close B.3 r7 SPEC-8.)" Evidence: `direct-run`.

**§4.9 `§validate-FL-product` sub-step** (spec lines 873–891): New
author-family-exclusion sub-step is the final leaf of the `§validate-FL-
product` subtree. It parses each Product verdict's `family:` frontmatter
(every `phase_b_product_verdict_paths` entry plus `phase_d2_product_verdict_
path`) and FAILs with `author-family-in-product-review` when any equals
`author_family`. Fires unconditionally on user-facing FL retros — no
`--manifest` required. Citations: `framework.md P3 + user-facing extension;
templates/19-review-board-product.md:18; playbook.md:536`. Evidence: `direct-run`.

**§4.9 Constraints** (spec lines 948–963): Constraint bullet added — "Author-
family exclusion (P3) **IS** applied to every cited Product verdict — both
each entry in `phase_b_product_verdict_paths` and the
`phase_d2_product_verdict_path`." The prior constraint bullet about
provider-distinctness OFF for Product is preserved verbatim (first
hyphen-delimited segment context); no regression. Evidence: `direct-run`.

**§10.2 state machine** (spec lines 2218–2233): New `Product author-family
exclusion (P3)` box inserted between the `validate user-facing Product
verdicts` box and the `subprocess verify-d6-gate.sh` box. Failure edge emits
`author-family-in-product-review`. `"Fires unconditionally on user-facing FL
retros (no manifest required)."` present in box body. Evidence: `direct-run`.

**§6 seventh negative self-test** (spec lines 1357–1363): Present — tmp-edit
the amendment's own retro to set `user_facing: true` AND inject a Product
verdict whose `family:` matches `author_family`; expect exit 1 with
`author-family-in-product-review`. `Added in A-r8 to close B.3 r7 SPEC-8.`
marker present. Evidence: `direct-run`.

**§8 Risk #10** (spec lines 1726–1763): `10. **Product author-family bypass.**`
risk present with Mitigation describing `§validate-FL-product`'s
author-family-exclusion sub-step, and Residual acknowledging the body-fidelity
gap. Evidence: `direct-run`.

**§8 Risk #7 residual correction** (spec lines 1660–1665): Updated to read
"P3 author-family exclusion applies to the Product lens as well (mechanized at
Risk #10 via §4.9 `§validate-FL-product`'s author-family-exclusion sub-step);
Template 19 permits Product overlap with one of the three NON-AUTHOR engineering
reviewer families, not with the author family. (Risk #7 residual wording
corrected in A-r8 alongside SPEC-8 closure.)" Prior claim that Product was
permitted to equal author family is gone. Evidence: `direct-run`.

**`grep -n 'MAY be the author family' spec`** returns hits ONLY on the A-r8
verification-command lines inside the closure attestation block (lines 3293,
3297) — NOT on any normative prose surface. The prior exemption phrase is
fully removed from normative text. Evidence: `direct-run`.

**§11 enumeration** (spec lines 2348–2350, 2390, 2398): Three new rows added:
- `Product author-family exclusion (P3)` → function
- `author-family-in-product-review` diagnostic → function
- `amendment-retro-product-author-family-bypass-fails` self-test → test
- `Product author-family bypass` risk row → function
Evidence: `direct-run`.

**SPEC-8 verdict: CLOSED.** All seven named A-r8 changes are present and
internally consistent. The check fires unconditionally on user-facing FL retros
(gate is `user_facing == true` on the retro, which the seventh negative
self-test exercises by tmp-editing the retro to set that field). No fixture
was added (fixture count remains ten); regression coverage uses the §6
seventh negative self-test. This is a deliberate design choice explicitly
stated in the spec (lines 1754–1755, 3259–3260). The choice is acceptable
for a framework-only (non-user-facing) deliverable.

---

## SPEC-1..SPEC-7 regression check

All prior closures were verified against the on-disk spec at commit `381c3c4`.
Evidence: `direct-run` grep.

| Prior closure | Regression check | Result |
|---|---|---|
| SPEC-1 (manifest_version enum widening) | `grep -n '"1.4.1"'` returns hits in §1, §2, §4.12, §6, §7, §9, §11 | INTACT |
| SPEC-2 (Template 19 frontmatter: `role: product`, no `lens` in verdict output) | `grep -n 'role: product'` in normative prose (§4.6, §4.9, §4.10, §10.2, §12); `grep -n 'review-board-product'` returns only historical SPEC-2 citations + §10.1 path references — no normative validation contract | INTACT |
| SPEC-3 (§11 anchor types) | Table-row scan for invalid anchor types returns zero hits | INTACT |
| SPEC-4 (author-family-in-review for engineering board) | `grep -c 'author_family'` = 63 hits; `author-family-in-review` diagnostic present in §4.9, §4.6, §6, §8, §11 | INTACT |
| SPEC-5 (Template 19 as first-class external diagram box) | `grep -n '19-review-board-product.md'` = 17 hits including §10.1 diagram body; three external boxes confirmed | INTACT |
| SPEC-6 (role-set + adversarial-provider distinctness) | `grep -c 'engineering role-set'` = 71 hits; `same-provider-adversarial`, `missing-role`, `duplicate-role` diagnostics all present across §4.6, §4.9, §4.10, §6, §8, §10.2, §11 | INTACT |
| SPEC-7 (three peripheral surfaces as first-class internal boxes) | `grep -n 'thirteen\|13 internal'` returns hits in §10.1 and A.5; three external boxes count unchanged | INTACT |
| DB-1 (verifier NOT in `checks=()` array) | `grep -n 'checks='` in §4.11 step 1 confirms exclusion | INTACT |
| DB-2 (≥1 Product floor; per-board cross-check requires --manifest) | `grep -c '≥1'` floor language in §2, §4.1, §4.3, §4.6, §4.9, §8, §10.2 | INTACT |

**No regressions detected on SPEC-1..SPEC-7 or DB-1..DB-2.**

---

## 1. Completeness check

The spec at A-r8 covers all sections required by Template 12 for a Phase A
spec. Sections §1 through §12 (plus appendix A.5 and closure attestations)
are present and substantive. Every §5 Open Question has a Status of "Closed."
The §9 Exclusion List is complete. The §11 contract-enumeration table maps
all named enums to Template 12-approved anchor types with no placeholder
rows.

One gap was identified in the completeness of the SPEC-8 closure:

**Completeness gap — `§validate-FL-product` trigger vs. "unconditionally"
claim.** The spec says the `author-family-in-product-review` check "fires
unconditionally on user-facing FL retros — no `--manifest` required" (§8
Risk #10 mitigation, line 1749; §4.9 pseudocode sub-step, line 885).
"Unconditionally" here means "no manifest required" — but the sub-step lives
inside `§validate-FL-product`, which only triggers when `user_facing == true`
on the retro (or via `--manifest` with `manifest.user_facing == true`). A
`user_facing: false` retro with non-empty `phase_b_product_verdict_paths`
would skip `§validate-FL-product` entirely, and the author-family check
would never fire for the listed Product paths. The spec addresses the
legitimate case ("when `user_facing: false`, `phase_b_product_verdict_paths`
MAY be empty" — §4.6 prose line 580) but does not state what happens if a
`user_facing: false` retro incorrectly lists Product paths. The
`author-family-in-product-review` check would silently skip them.

This is an **accepted design gap** for a non-user-facing framework deliverable
(the amendment itself is `user_facing: false`, so the check will fire on the
self-test retro only when the tmp-edit sets `user_facing: true`). The spec
should either (a) document this scoping explicitly — "the author-family-
exclusion check fires only on `user_facing: true` retros; non-user-facing
retros that list Product paths are not validated" — or (b) add a guard/warning
when `user_facing: false` but `phase_b_product_verdict_paths` is non-empty.
Without documentation, a future implementer may over-interpret "unconditionally"
to mean the check should fire regardless of `user_facing`.

---

## 2. Diagram-prose cross-reference

The spec declares 13 internal boxes + 3 external boxes in §10.1. I verified
each against the prose:

| Diagram component | In prose? | Prose component | In diagram? |
|---|---|---|---|
| `framework.md (P18)` | §4.1 | P18 doctrine | internal box |
| `playbook.md` | §4.2 | Mode-label discipline | internal box |
| `templates/00` | §4.4 | Orchestrator charter + halt | internal box |
| `templates/02` | §4.5 | **Mode:** preamble + transitions | internal box |
| `templates/08` | §4.6 | `## Lifecycle backing artifacts` | internal box |
| `templates/09` | §4.7 | Tier B + Self-attestation | internal box |
| `templates/13` | §4.8 | Precondition + mode-substitution | internal box |
| `scripts/verify-lifecycle-claim.sh` | §4.9 | Mechanical enforcement | internal box |
| `examples/lifecycle-claim-*.md` | §4.10 | 10 fixtures | internal box |
| `scripts/verify-all.sh` | §4.11 | Regression wiring | internal box |
| `README.md` | §4.3 | Verification-table row | internal peripheral box |
| `manifest/deliverable-manifest.schema.yaml` | §4.12 | Enum + field add | internal peripheral box |
| `manifest/example-user-facing-manifest.yaml` | §4.12 | lifecycle_mode demo | internal peripheral box |
| `scripts/verify-d6-gate.sh` | §3 + §12 | Subprocess consumed | external box |
| `python3 + pyyaml runtime` | §3 | Pre-existing dep | external box |
| `templates/19-review-board-product.md` | §12 | Read-only consumed ref | external box |

All 16 components (13 internal + 3 external) appear in both diagram and prose.
No diagram component is missing from prose, no prose component is missing from
the diagram. **No mismatches.** Evidence: `static-inspection`.

**One minor ambiguity noted** (not a diagram-prose mismatch): The §10.1
component for `templates/19-review-board-product.md` and adjacent spec
references (§4.9 pseudocode line 863, §10.1 external-box comment line 2041,
§12 helper row line 2427) state "Template 19 does not declare one [a `lens:`
field]". But Template 19's own template frontmatter has `lens: product` at
line 7. The spec means the *output verdict files* emitted by Template 19 do
not carry a `lens:` field — which is confirmed by Template 19's output schema
at lines 119–131 of the template. The ambiguity is that Template 19 the
template does carry `lens: product`, while Template 19's verdict output does
not. The phrasing should distinguish between the template's own frontmatter
and the verdict output schema. This does not affect the verifier's
correctness (the verifier reads Product verdict file frontmatter, not Template
19's own frontmatter), but it could confuse a Phase C implementer. Classified
as a should-fix prose imprecision.

---

## 3. Quality assessment

**Design coherence.** The SPEC-8 closure is structurally clean. The
author-family-exclusion sub-step is correctly inserted as the last step of
`§validate-FL-product` (after presence + T19-frontmatter checks, before
returning to the main validation flow). The ordering is logical: presence is
checked first (to confirm the file exists), then shape (role/status), then
author-family exclusion. A Phase C implementer can implement these steps in
order without ambiguity.

The decision to use a §6 negative self-test rather than a new fixture for
SPEC-8 is well-reasoned and explicitly justified (§8 Risk #10, lines
1754–1755; A.5 self-review, line 2467). The ten-fixture count is preserved as
promised. The rationale is that the seventh negative self-test exercises the
same `§validate-FL-product` author-family branch that would be exercised by a
dedicated fixture — no new fixture is needed. This is acceptable.

**Internal consistency.** The spec is self-consistent on all SPEC-8 closure
claims after A-r8. The A.5 self-review summary (lines 2438–2681) accurately
describes the A-r8 changes and cites the closure attestation (lines
3202–3338). Risk count updated 9 → 10. §11 row count updated with three new
rows. Fixture count held at ten. No surface contradiction detected across the
fourteen sections checked.

**Implementability.** The `§validate-FL-product` sub-step pseudocode
(lines 873–891) is specific enough for a Phase C implementer to write:
iterate `phase_b_product_verdict_paths` plus `phase_d2_product_verdict_path`;
for each file, parse `family:` frontmatter; compare to `author_family`
(resolved earlier in `§validate-FL`); emit diagnostic + exit 1 on match.
No ambiguity in the implementation contract.

**One quality concern** (should-fix): The seventh negative self-test (lines
1357–1363) requires the Phase E executor to (a) set `user_facing: true` in the
retro AND (b) inject a Product verdict path pointing to a file with
`family: <author_family>` frontmatter. Unlike earlier negative self-tests
that require only field-value changes, this one requires creating or pointing
to a stub Product-verdict file that the verifier will actually read for
frontmatter. The spec does not explicitly call out this requirement — it says
"inject a Product verdict whose `family:` frontmatter equals `author_family`"
but doesn't clarify that the path must resolve AND the resolved file must have
that `family:` value in its frontmatter. A Phase E executor following only
this prose might create a file with the right path but wrong frontmatter, or
omit the file entirely and find the check short-circuits on missing-file rather
than on family-match. The second negative self-test (line 1327) has the same
structure (set `user_facing: true` and delete a field) but doesn't require a
resolvable file. Recommend adding a note: "the injected path must point to an
on-disk file whose frontmatter carries `family: <author_family>`; use a tmp
stub with the correct frontmatter shape."

**Clarity of "unconditionally"** (should-fix, documented under §1 Completeness
and §5 Issues): The word "unconditionally" in "fires unconditionally on
user-facing FL retros — no `--manifest` required" (lines 885–886, 1749, 2586)
is qualified by "user-facing FL retros." The qualification is logically
correct but the plain reading of "unconditionally" could suggest the check
fires regardless of `user_facing`. Recommend replacing with "fires without
requiring `--manifest` on user-facing FL retros" or similar.

---

## 4. UX review

This deliverable is framework-only and non-user-facing. No end-user UX
surfaces are introduced by this spec. The Template 03 UX section applies to
framework operator ergonomics:

**Operator ergonomics.** The `verify-lifecycle-claim.sh` interface (§4.9) is
consistent with sibling verifiers (`verify-family-dispatch.sh`,
`check-handoff.sh`) in flag style, exit codes, and diagnostic emission. The
four flags (`--retro`, `--archive-log`, `--postmortem`, `--manifest`) are
distinct and non-overlapping. The `--allow-warn` flag for transitional
adoption is a sensible operator affordance.

**Diagnostic message quality.** The six primary diagnostics
(`missing-artifact`, `hollow-field`, `missing-role`, `duplicate-role`,
`same-provider-adversarial`, `author-family-in-review`,
`author-family-in-product-review`, `missing-product-verdict`,
`author-family-disagreement`, `author-family-unattested`) are specific enough
to pinpoint the failing field or relationship. The `info-product-verdict-
cardinality-skipped` info line (not a failure) correctly signals what was
skipped and why.

**No UX issues** specific to A-r8 changes. The new `author-family-in-product-
review` diagnostic follows the same naming convention as `author-family-in-
review` and is self-explanatory in context.

---

## 5. Issues found

### Blocking (Critical)

None. SPEC-8 is verified closed. SPEC-1..SPEC-7 show no regressions.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | The `author-family-in-product-review` check "fires unconditionally on user-facing FL retros" but is actually gated on `§validate-FL-product`, which only triggers when `user_facing == true`. A `user_facing: false` retro with non-empty `phase_b_product_verdict_paths` bypasses the check silently. The spec documents the `user_facing: false` path as "MAY be empty" but does not state the author-family check is skipped when the field is non-empty in that mode. The word "unconditionally" in multiple locations (lines 885, 1749, 2586) could be misread as "fires for any retro with Product paths." | §4.9 pseudocode line 885; §8 Risk #10 line 1749; A.5 line 2586 | static-inspection of §4.9 trigger condition (line 847) vs. "unconditionally" claims | Author a `user_facing: false` FL retro with a `phase_b_product_verdict_paths` entry whose `family:` matches `author_family`; per spec, `§validate-FL-product` never fires, so the author-family check is skipped | (a) Replace "fires unconditionally" with "fires without requiring `--manifest` on user-facing FL retros — when `user_facing: false`, `§validate-FL-product` is skipped and Product paths are not validated"; AND/OR (b) add a guard in `§validate-FL` that warns or fails when `user_facing: false` but `phase_b_product_verdict_paths` is non-empty |
| P-2 | "Template 19 does not declare one" (referring to `lens:` field) is ambiguous. Template 19's own template frontmatter has `lens: product` at line 7; the intended meaning is that the *output verdict files* produced by Template 19 do not carry a `lens:` field. A Phase C implementer reading both the spec and Template 19 could be confused, potentially implementing a `lens:` check on Product verdict files. | §4.9 pseudocode line 863-864; §10.1 external-box comment line 2041; §12 helper row line 2427 | direct-run: `grep -n 'lens: product' frameworks/llm-dev-v1/templates/19-review-board-product.md` returns line 7 (template frontmatter) | Read Template 19 line 7 alongside spec line 863 | Change all occurrences of "Template 19 does not declare one" / "no `lens` field — Template 19 does not declare one" to "the verdict output schema does not include a `lens` field" or "Template 19's output verdict frontmatter does not carry a `lens:` key" |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-3 | The seventh negative self-test (§6) requires both setting `user_facing: true` and injecting a Product verdict whose `family:` frontmatter equals `author_family`. The spec does not explicitly state that the injected path must point to an on-disk stub file with the correct frontmatter. A Phase E executor might create a file at the cited path with the wrong frontmatter (or no frontmatter), causing the check to fail for a different reason (missing-product-verdict or T19-shape mismatch) rather than author-family-in-product-review. | §6 seventh negative self-test, line 1357-1363 | static-inspection: second negative self-test (line 1327) has no resolvable-file requirement; seventh does | Attempt the self-test with a stub file that lacks `family:` frontmatter | Add a parenthetical: "(the injected Product verdict path must resolve to a stub file carrying `role: product`, `status: completed`, `family: <author_family>` frontmatter for the check to reach the author-family comparison)" |
| P-4 | Template 19's `templates/19-review-board-product.md:18` is cited as authority for "Template 19's 'may be the same as one of the three engineering families' refers to the three NON-AUTHOR families." Line 18 of the template says "runs in a separate worker session under P10 (see `framework.md` § P3 user-facing extension)" — it does not say "non-author" explicitly. The citation is correct by reference-following (framework.md P3 does say non-author) but requires the reader to follow the chain. | §4.9 Constraints lines 953-956; §8 Risk #10 line 1735 | static-inspection: `sed -n '17,20p' frameworks/llm-dev-v1/templates/19-review-board-product.md` shows line 18 does not contain "non-author" | Read Template 19 line 18 and trace to framework.md P3 | Either cite the authoritative framework.md P3 line directly (rather than Template 19:18) or add a brief parenthetical clarifying what Template 19:18 + framework.md P3 together imply |

---

## Reachability gaps

**Author-family-in-product-review on non-user-facing retros with Product paths**
(documented under P-1 above):

Rule: `§validate-FL-product` author-family-exclusion sub-step.
Trigger condition: `user_facing == true` on the retro (§4.9 pseudocode line 847).
Gap: When `user_facing: false` AND `phase_b_product_verdict_paths` is non-empty,
the sub-step is never reached.
Classification: Design gap for malformed retros; the spec's expected usage has
`user_facing: false` retros with empty Product-paths lists. The gap is
acceptable-but-undocumented.

No other new rules introduced in A-r8 have reachability gaps. The `§validate-FL-
product` author-family sub-step is structurally correct for the intended
user-facing retro path and is exercised by the seventh negative self-test.

---

## 6. Positive observations

The A-r8 fix-pass is narrow and precise. It closes SPEC-8 with exactly the
changes named in the B.3 r7 verdict's action item — no overreach, no scope
creep, no new fixtures beyond the minimum needed (zero new fixtures; seventh
negative self-test is the regression gate). The fixture count stays at ten as
promised throughout A-r4..A-r8.

The Risk #7 residual wording correction is particularly clean: the prior
sentence that implied Product verdicts were "deliberately exempt" from
author-family exclusion is fully removed from normative text, and the corrected
wording explicitly states the restriction. The A-r8 verification-command block
confirms the removal with a grep that returns zero hits in normative prose.

The §10.2 state machine insertion is correctly positioned: between the Product
verdict validation box and the `verify-d6-gate.sh` subprocess box. The ordering
ensures that Product author-family violations are caught before the D.6 gate
subprocess is called — earlier in the flow means cleaner diagnostics.

The A-r8 closure attestation block (lines 3202–3338) is thorough: each named
A-r8 change is enumerated with the specific spec locations touched, and the
verification greps are specific enough to reproduce. The patch-shape-preserved
section correctly enumerates what did NOT change (no new fixture, no schema
change, no §10.1 diagram change from A-r7, no new dependency).

The provider-distinctness-OFF constraint for Product is correctly preserved:
the A-r8 addition adds author-family exclusion without extending the v1.2+
adversarial-family provider-distinctness invariant to Product verdicts. This
boundary is important and the spec is explicit about it in the Constraints
block (lines 941–947), the verifier sub-step (lines 884–885), and the Risk #10
mitigation (lines 1751–1752).

Prior SPEC-1..SPEC-7 closures are all intact. The A-r8 verification commands
explicitly check each prior closure for preservation and confirm no regression.
This is exemplary multi-round patch discipline.

---

## 7. Verdict

**Needs Fixes**

Two should-fix issues (P-1 and P-2) require prose correction before Phase C
dispatch. Neither is a blocker against SPEC-8 closure (which is verified
complete), but both represent implementability and clarity risks that a Phase C
author or Phase E executor could misread.

- **P-1** (reachability documentation gap): The "unconditionally" claim in
  three locations overstates the reach of the `author-family-in-product-review`
  check. A Phase C implementer guided by "unconditionally" might implement the
  check outside `§validate-FL-product` (applying it to `user_facing: false`
  retros too), or a Phase E executor might expect the check to fire on a
  non-user-facing retro and be confused when it does not. Recommended fix:
  replace "fires unconditionally" with "fires without requiring `--manifest`,
  conditional on `user_facing: true`" and add a note that non-user-facing
  retros with non-empty Product paths are not validated by this sub-step.

- **P-2** (Template 19 `lens:` field ambiguity): Three spec locations claim
  "Template 19 does not declare one [a `lens:` field]" when Template 19's own
  template frontmatter has `lens: product` at line 7. The intended meaning is
  correct (the verdict output schema lacks `lens:`), but the phrasing could
  mislead. Recommended fix: change to "the verdict output frontmatter schema
  does not include `lens:`" in all three locations.

Minor issues P-3 and P-4 are nits that can be addressed in the same pass.

If the author elects to treat P-1 as documentation-only (adding the
clarification note without changing the implementation), the round may proceed
to B.3 with P-1 downgraded to minor. P-2 should be corrected regardless as it
constitutes a direct factual imprecision about Template 19.

---

## 8. Notes

**Scope adherence.** A-r8 stayed strictly within the SPEC-8 closure. No new
principle was introduced. No fixture was added. No §10.1 diagram was changed.
No schema field was added beyond those already in scope. The patch shape is
preserved as claimed.

**Fixture count consistency.** "Ten" fixtures is cited 19+ times across the
spec including §1 Overview, §4.10, §4.11, §5.1, §6, §7, §9, §10.1, A.5, and
the A-r6/A-r7/A-r8 closure attestations. All references are consistent at
ten. The A-r8 choice to use a negative self-test rather than an eleventh
fixture is clearly motivated and internally documented.

**No fabrication detected.** All line-number citations in this peer review
were verified against the on-disk spec at commit `381c3c4`. The verdict
carries no claims made from memory or inference without confirmation.

**This deliverable is not user-facing.** Per the prompt: "This deliverable is
framework-only and not user-facing; do not add a Product-lens review." No
Product-lens review performed.
