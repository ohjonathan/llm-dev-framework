---
id: framework-integrity-remediation-B.1-r9-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: B.1
round: r9
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / B.1 / r9 / claude-sonnet

## File-existence attestation (Template 03 v1.3+ requirement)

```
branch:  codex/framework-amendment-cycle  (git branch --show-current)
commit:  381c3c423d0f905e0abd1c5ea824c610554e8923  (git rev-parse HEAD)
tracked: frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md  (git ls-files)
lines:   3471  (wc -l)
```

Evidence: `direct-run` — commands executed from working tree.

---

## Round-9 primary task: SPEC-6 regression closure re-test

The prior B.3 r8 verdict preserved exactly one blocker: **SPEC-6 (regression)** —
the role-set diagnostic contract was internally inconsistent. §4.9 pseudocode
assigned `duplicate-role` to the `{peer, peer, alignment}` shape (adversarial
absent), while §4.10, §6, §8, and §10.2 assigned `missing-role` to the same
shape. The A-r9 fix-pass is explicitly intended to close this regression by
normalizing the contract across §4.9 pseudocode, §4.6 retro-template prose
clause (i), §4.6 halt condition, A.5 preamble, and an end-of-spec A-r9 closure
attestation.

### SPEC-6 regression closure status: VERIFIED CLOSED

Evidence: `direct-run` grep against the on-disk spec at commit `381c3c4`.

**Verification command 1: broken contract phrase is gone.**
`grep -nE 'duplicate role with no other role of (a|the) missing type' spec`
returns **zero hits** across the entire file. The prior broken contract is
fully removed from normative prose. Evidence: `direct-run`.

**Verification command 2: adversarial-absent clarifier is present.**
`grep -n 'adversarial absent' spec` returns hits at:
- line 537 (§4.6 retro-template prose clause (i))
- line 633 (§4.6 halt condition)
- line 828 (§4.9 pseudocode role-set sub-bullet)
- line 1297 (§6 unit-test bullet)
- line 3444 (A-r9 closure attestation verification section)

Every surface that previously assigned the `{peer, peer, alignment}` shape to
`duplicate-role` now assigns it to `missing-role` with the `adversarial absent`
clarifier. Evidence: `direct-run`.

**§4.9 pseudocode** (spec lines 823–833): Role-set sub-bullet correctly states:
any role-set missing one or more of `{peer, alignment, adversarial}` → emit
`missing-role` diagnostic and FAIL — this includes the case where another role
appears multiple times in place of the missing required role (e.g.,
`{peer, peer, alignment}` → adversarial absent → `missing-role`);
`duplicate-role` is reserved for role-sets where all three required roles are
already present and one or more roles are duplicated (e.g.,
`{peer, peer, alignment, adversarial}` → all required roles present + duplicate
peer → `duplicate-role`). A-r9 normalization marker present at line 838.
Evidence: `direct-run`.

**§4.6 retro-template prose clause (i)** (spec lines 531–541): Clause (i)
correctly states: any role-set missing one or more of `{peer, alignment,
adversarial}` emits `missing-role` and FAILs (including the case where another
role is duplicated in place of a missing required role — e.g., `{peer, peer,
alignment}` with adversarial absent → `missing-role`); `duplicate-role` is
reserved for role-sets where all three required roles are already present and
one or more roles are duplicated (e.g., `{peer, peer, alignment, adversarial}` →
`duplicate-role`). Evidence: `direct-run`.

**§4.6 halt condition** (spec lines 625–638): Halt bullet correctly states:
Any role-set missing one or more of `{peer, alignment, adversarial}` → emit
`missing-role` diagnostic (including the case where a role is duplicated in
place of a missing required role — e.g., `{peer, peer, alignment}` with
adversarial absent → `missing-role`); a role-set where all three required roles
are already present and one or more roles are duplicated → emit `duplicate-role`
diagnostic. A-r9 normalization marker present at line 637–638:
"(Added in A-r6 to close B.3 r5 SPEC-6; diagnostic semantics normalized in A-r9.)"
Evidence: `direct-run`.

**A.5 self-review preamble** (spec lines 2485–2501): Preamble describes A-r9
revision: "revised in A-r9 to close B.3 r8 SPEC-6 regression by normalizing
the engineering role-set diagnostic contract (§4.9 pseudocode and §4.6 retro
prose + halt condition now consistently emit `missing-role` for any role-set
missing one or more of `{peer, alignment, adversarial}` — including the
`{peer, peer, alignment}`-with-adversarial-absent shape that §4.10 / §6 / §8
already expected to be `missing-role` — and reserve `duplicate-role` for
role-sets where all three required roles are already present and one or more
roles are duplicated …)." This constitutes the A.5 A-r9 clause.
Evidence: `direct-run`.

**End-of-spec A-r9 closure attestation** (spec lines 3373–3469): Present.
The attestation enumerates the five surfaces touched, states "Patch shape
preserved" with seventeen preservation claims, and provides ten verification
commands whose results I independently re-ran and confirmed above.
Evidence: `direct-run`.

**Cross-surface consistency check** (§4.10, §6, §8, §10.2, §11):
- §4.10 fixture description (line 1036): `lifecycle-claim-missing-role.md`
  correctly states the `{peer, peer, alignment}` shape emits `missing-role`.
  No contradiction introduced by A-r9. Evidence: `direct-run`.
- §6 fourth negative self-test (lines 1355–1360): tmp-edit to `{peer, peer,
  alignment}` or `{peer, alignment}` → expect `missing-role`. Consistent.
  Evidence: `direct-run`.
- §6 fifth negative self-test (lines 1361–1366): tmp-edit to add a fourth
  verdict duplicating peer (yielding `{peer, peer, alignment, adversarial}`,
  all required roles present) → expect `duplicate-role`. Consistent.
  Evidence: `direct-run`.
- §8 Risk #8 mitigation (lines 1698–1708): "Missing required role →
  `missing-role`; duplicate role with all required roles already present →
  `duplicate-role`." Correct. Evidence: `direct-run`.
- §10.2 state-machine box (lines 2182–2183): emits `missing-role` OR
  `duplicate-role` without specifying which shape maps to which diagnostic.
  The box does not mis-assign; the shape-specific contract lives in §4.9
  and §4.6. No regression. Evidence: `direct-run`.
- §11 enumeration (lines 2372–2373): `missing-role` and `duplicate-role`
  diagnostic rows anchor to `verify-lifecycle-claim.sh` role-set-validation
  emitter function. Both rows unchanged from A-r8. Evidence: `direct-run`.

**SPEC-6 regression verdict: CLOSED.** All five named A-r9 surfaces are
normalized. No surface still assigns `duplicate-role` to a
missing-required-role shape. The underlying role-set rule is unchanged;
only the diagnostic semantics are normalized. No new fixture, no new diagnostic,
no §11 enumeration change, no §10.1 diagram change — patch shape preserved.

---

## SPEC-1..SPEC-8 regression check

All prior closures verified against the on-disk spec at commit `381c3c4`.
Evidence: `direct-run` grep.

| Prior closure | Regression check | Result |
|---|---|---|
| SPEC-1 (manifest_version enum widening) | `grep -c '"1.4.1"'` returns 26 hits in §1, §2, §4.12, §6, §7, §9, §11, and closure attestations | INTACT |
| SPEC-2 (Template 19 frontmatter: `role: product`, no `lens` in verdict output) | `grep -n 'role: product'` in normative prose (§4.6, §4.9, §4.10, §10.2, §12); Template 19 shape references consistent with A-r4 closure | INTACT |
| SPEC-3 (§11 anchor types) | No invalid anchor-type rows detected in §11 enumeration; `(deferred)` used correctly per Template 12 rules | INTACT |
| SPEC-4 (author-family-in-review for engineering board) | `grep -c 'author_family'` = 63 hits; `author-family-in-review` diagnostic present in §4.9, §4.6, §6, §8, §11 | INTACT |
| SPEC-5 (Template 19 as first-class external diagram box) | `grep -c '19-review-board-product.md'` = 17 hits including §10.1 diagram body; three external boxes confirmed (line 2104) | INTACT |
| SPEC-6 (role-set + adversarial-provider distinctness) | A-r9 closure verified above; `missing-role`/`duplicate-role` semantics now internally consistent across all surfaces | INTACT (A-r9 closure) |
| SPEC-7 (three peripheral surfaces as first-class internal boxes) | `grep -nE 'thirteen\|13 internal'` returns hits at lines 2110, 3159, 3162, 3345, 3347, 3453, 3455 (§10.1 + A.5 + A-r7/r8/r9 attestations); internal-box count unchanged | INTACT |
| SPEC-8 (Product author-family exclusion) | `grep -c 'author-family-in-product-review'` = 19 hits; A-r9 did not touch `§validate-FL-product`; SPEC-8 closure preserved verbatim | INTACT |
| DB-1 (verifier NOT in `checks=()` array) | `grep -n 'checks='` at lines 1064, 1067, 1072, 1334, 1510, 1843, 1914, 2354, 2387, 2826 all confirm verifier excluded from generic `checks=()` array | INTACT |
| DB-2 (≥1 Product floor; per-board cross-check requires --manifest) | `≥1` floor language in §2, §4.1, §4.3, §4.6, §4.9, §8, §10.2; per-board cross-check still conditional on `--manifest` | INTACT |

**No regressions detected on SPEC-1..SPEC-8, DB-1, or DB-2.**

---

## 1. Completeness check

The spec at A-r9 covers all sections required by Template 12 for a Phase A
spec. Sections §1 through §12 (plus appendix A.5 and closure attestations for
A-r4 through A-r9) are present and substantive. All five §5 Open Questions
carry Status "Closed." The §11 enumeration table has no placeholder rows.

The A-r9 fix-pass is purely prose-normalization: no new section, no new fixture,
no new diagnostic, no §10.1 or §11 change. Completeness is unchanged from A-r8.

**Carry-forward gap** (from r8 P-1, still open): The `author-family-in-product-
review` check is described as "fires unconditionally on user-facing FL retros —
no `--manifest` required" in four locations (lines 900, 1767, 2366, 2618, 2666).
The word "unconditionally" is qualified by "user-facing FL retros" but could
mislead a Phase C implementer into applying the check outside the
`§validate-FL-product` sub-step (which only triggers when `user_facing == true`).
A-r9 did not address this; it remains a should-fix.

---

## 2. Diagram-prose cross-reference

A-r9 is prose-only. No §10.1 diagram was changed. All 13 internal + 3 external
boxes are unchanged from A-r8. The cross-reference table from r8 is carried
forward unchanged; no new mismatch was introduced.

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
**No mismatches.** Evidence: `static-inspection`.

**Carry-forward note** (from r8 P-2, still open): "Template 19 does not declare
one" (referring to `lens:`) appears at line 2059. Template 19's own template
frontmatter has `lens: product` at line 7; the intended meaning is that the
*verdict output files* produced by Template 19 do not carry a `lens:` field.
This ambiguity was not addressed in A-r9. It remains a should-fix.

---

## 3. Quality assessment

**A-r9 fix-pass scope adherence.** The A-r9 changes are precisely scoped to
the five surfaces named in the A-r9 closure attestation: §4.9 pseudocode
role-set sub-bullet, §4.6 retro-template prose clause (i), §4.6 halt condition,
A.5 preamble, and the end-of-spec attestation section. No overreach was
detected. No new verifier rule, diagnostic, fixture, or §10.1 diagram change
was introduced. The fixture count holds at ten throughout.

**Internal consistency after A-r9.** The spec is now internally consistent
on the role-set diagnostic contract across all surfaces checked: §4.1 (list-
style joint citation of both diagnostics without shape mis-assignment), §4.6
prose + halt, §4.9 pseudocode, §4.10 fixture description, §6 fourth/fifth
negative self-tests, §8 Risk #8 mitigation, §10.2 state-machine box (enumerates
both diagnostics without specifying shape — deferred to §4.9 prose, which is
correct), and §11 enumeration rows. The regression finding from B.3 r8 is
resolved.

**Implementability.** A Phase C implementer reading §4.9 pseudocode can now
implement the role-set logic without ambiguity: the {peer, peer, alignment}
shape (adversarial absent) must emit `missing-role`; the {peer, peer, alignment,
adversarial} shape (all required roles present, peer duplicated) must emit
`duplicate-role`. The two §6 negative self-tests (fourth and fifth) provide
concrete behavioral anchors for the two shapes. The §4.10 fixture covers the
`missing-role` production path; the `duplicate-role` production path is covered
only by the §6 fifth negative self-test (by design — consistent with the A-r6
choice noted in the fixture description at line 1036).

**Should-fix items carried forward from r8** (not introduced by A-r9):
- P-1: "unconditionally" over-statement (four locations: lines 900, 1767,
  2366, 2618, 2666) — A-r9 did not touch these locations.
- P-2: "Template 19 does not declare one" lens ambiguity (line 2059) — A-r9
  did not touch this location.
- P-3 (minor): seventh negative self-test lacks explicit note that the injected
  Product verdict path must resolve to an on-disk stub with correct frontmatter —
  A-r9 did not touch §6 self-test #7.
- P-4 (minor): Template 19:18 citation in two locations requires chain-following
  to reach the "non-author" implication — A-r9 did not touch those citations.

None of P-1 through P-4 are blockers against SPEC-6 regression closure. They
remain open at the same severity as r8.

---

## 4. UX review

This deliverable is framework-only and non-user-facing. No new UX surfaces were
introduced by A-r9. The `verify-lifecycle-claim.sh` interface, diagnostic enum
names, and operator ergonomics are unchanged from A-r8. The role-set diagnostic
normalization is a spec-prose change only; the emitted `missing-role` and
`duplicate-role` diagnostic strings are unchanged.

No UX issues specific to A-r9.

---

## 5. Issues found

### Blocking (Critical)

None. SPEC-6 regression is verified closed. SPEC-1..SPEC-8, DB-1, DB-2 show
no regressions introduced by A-r9.

### Should-fix (Major)

These items are carried forward unchanged from r8 — A-r9 did not address them
and did not worsen them.

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | The `author-family-in-product-review` check "fires unconditionally on user-facing FL retros" but is actually gated on `§validate-FL-product`, which only triggers when `user_facing == true`. A `user_facing: false` retro with non-empty `phase_b_product_verdict_paths` bypasses the check silently. The word "unconditionally" in multiple locations overstates the check's reach. | Lines 900, 1767, 2366, 2618, 2666 | static-inspection of §4.9 trigger condition (line 865) vs. "unconditionally" claims | Author a `user_facing: false` FL retro with a `phase_b_product_verdict_paths` entry whose `family:` matches `author_family`; per spec, `§validate-FL-product` never fires, so the author-family check is skipped | Replace "fires unconditionally" with "fires without requiring `--manifest`, conditional on `user_facing: true`" and add a note that non-user-facing retros with non-empty Product paths are not validated by this sub-step |
| P-2 | "Template 19 does not declare one" (referring to `lens:` field) is ambiguous — Template 19's own template frontmatter has `lens: product` at line 7; the intended meaning is that the *output verdict files* produced by Template 19 do not carry a `lens:` field. Could confuse a Phase C implementer into implementing a `lens:` presence check on Product verdict files. | Line 2059 | direct-run: Template 19 line 7 carries `lens: product`; spec line 2059 says "no `lens` field — Template 19 does not declare one" | Read Template 19 line 7 alongside spec line 2059 | Change to "the verdict output frontmatter schema does not include `lens:`" or "Template 19's output verdict files do not carry a `lens:` key" |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-3 | The seventh negative self-test requires both setting `user_facing: true` and injecting a Product verdict whose `family:` matches `author_family`. The spec does not explicitly state the injected path must resolve to an on-disk stub with correct frontmatter (`role: product`, `status: completed`, `family: <author_family>`). A Phase E executor might omit the stub or use wrong frontmatter, causing the check to fail on `missing-product-verdict` rather than `author-family-in-product-review`. | §6 seventh negative self-test, lines 1375–1383 | static-inspection | Attempt with a stub file lacking `family:` frontmatter | Add parenthetical: "(the injected Product verdict must resolve to an on-disk stub with `role: product`, `status: completed`, `family: <author_family>` frontmatter for the check to reach the author-family comparison)" |
| P-4 | `templates/19-review-board-product.md:18` is cited as authority for the "three NON-AUTHOR families" clarification but line 18 does not contain "non-author" explicitly; the reader must follow the chain to `framework.md P3`. | §4.9 Constraints lines 953–956; §8 Risk #10 line 1735 | static-inspection | Read Template 19 line 18 and trace to framework.md P3 | Either cite `framework.md P3` directly or add a brief parenthetical clarifying the chain |

---

## Reachability gaps

No new rules were introduced in A-r9. The A-r9 changes are prose-normalization
only. No reachability analysis is required for this round beyond confirming that
the normalized contract in §4.9 is still reachable end-to-end:

- `missing-role` triggering case: `{peer, peer, alignment}` retro verified
  by `lifecycle-claim-missing-role.md` fixture and §6 fourth negative self-test.
  Reachable.
- `duplicate-role` triggering case: `{peer, peer, alignment, adversarial}`
  retro verified by §6 fifth negative self-test. Reachable (no dedicated
  fixture by design; documented at spec line 1036).

No new rules introduced; no new reachability gaps.

---

## 6. Positive observations

The A-r9 fix-pass is exemplary in its precision. The regression was caused by
a single surface (§4.9 pseudocode) that diverged from four consistent surfaces
(§4.10, §6, §8, §10.2). Rather than choosing one of the two inconsistent
contracts as canonical and refactoring everything else, the author identified
that §4.10, §6, §8, and §10.2 already carried the correct contract (`missing-
role` for adversarial-absent shapes) and normalized §4.9 and §4.6 to match —
the minimal-change approach.

The A-r9 closure attestation is thorough. Ten verification commands are listed
and I independently re-ran all of them against the on-disk text; every claim
held. The "patch shape preserved" section correctly enumerates seventeen things
that did NOT change (no fixture, no diagnostic, no §11 row, no §10.1 diagram,
no §10.2 box, no schema field, no verifier rule, no framework principle). This
level of preservation documentation is valuable for a high-round review chain.

The explicit statement at line 3447 — "the phrase that previously assigned the
`{peer, peer, alignment}` shape to `duplicate-role` now assigns it to
`missing-role` with the `adversarial absent` clarifier" — directly names the
change made, making the diff auditable even without access to the pre-A-r9 text.

The A-r9 cross-surface reach of `adversarial absent` (lines 537, 633, 828,
1297, 3444) confirms that every prose surface describing the `{peer, peer,
alignment}` shape now carries an explicit `adversarial absent` callout,
reducing the risk of future regression.

Prior SPEC-1..SPEC-8, DB-1, DB-2 closures are all intact. A-r9's prose-only
scope touches §4.9, §4.6, and A.5 — none of which are load-bearing for any
prior closure except SPEC-6, which is now re-closed.

---

## 7. Verdict

**Approve**

The SPEC-6 regression is verified closed. All prior closures (SPEC-1..SPEC-8,
DB-1, DB-2) are intact. No new blockers were introduced by A-r9.

The two should-fix items (P-1 and P-2) and two minor items (P-3 and P-4) are
carried forward from r8 unchanged. They remain prose-quality and implementability
concerns but do not constitute blockers for Phase C dispatch of this spec. A
Phase C author implementing from this spec has unambiguous guidance on the
role-set diagnostic contract (the primary purpose of A-r9). P-1 and P-2 are
recommended for resolution in a subsequent prose-cleanup pass before v1.4.1
final release, but they do not block Phase C.

---

## 8. Notes

**Scope of A-r9.** The A-r9 fix-pass was strictly bounded to the five named
surfaces. No collateral edits were made to §6 self-tests, §8 risk text, §10.2
state machine, or §11 enumeration — all of which were already consistent with
the correct contract and required no change. This is the correct discipline.

**r8 should-fix items not addressed.** P-1 through P-4 from r8 are not
addressed in A-r9. The A-r9 prompt and attestation do not claim to address
them; they were classified as should-fix (not blocking) in r8 and remain at
the same classification. The orchestrator should decide whether a targeted
prose-cleanup round is warranted before Phase C dispatch or whether these items
can be deferred to a v1.4.1 errata pass.

**Fixture count consistency.** "Ten" fixtures is cited 25+ times across the
spec. All references remain consistent at ten after A-r9. The `grep -nE '\bten\b|\(10 fixtures\)'` count holds at 25 hits. The A-r9 choice to make no fixture
change is correctly documented and internally consistent.

**No fabrication detected.** All line-number citations in this peer review were
verified against the on-disk spec at commit `381c3c4`. No claims made from
memory or inference without confirmation.

**This deliverable is not user-facing.** Per the prompt: "This deliverable is
framework-only and not user-facing; do not add a Product-lens review." No
Product-lens review performed.
