---
id: framework-integrity-remediation-B.1-r5-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: B.1
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / B.1 / claude-sonnet (round 5)

## File-existence verification attestation (Template 03 v1.3+)

Three-command attestation run before authoring any finding:

```
git branch --show-current
→ codex/framework-amendment-cycle

git rev-parse HEAD
→ 381c3c423d0f905e0abd1c5ea824c610554e8923

git ls-files frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
→ frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md  (tracked)
```

**Round-5 context.** The spec was originally authored at `efc4f12` and has
been revised in place through A-r1..A-r5. The current text on disk is the
artifact under review. Prior un-suffixed B.1 and B.3 artifacts are NOT inputs
to this round; they describe an earlier spec revision. Inline markers such as
"added in A-r4 to close B.3 SPEC-1" are treated as claims to validate, not
load-bearing evidence.

---

## 1. Completeness check

### A-r4 preserved-blocker closures — validated

All four B.3 preserved blockers (SPEC-1 through SPEC-4) carry in-spec closure
markers. Checking each:

**SPEC-1 (manifest_version enum widening).** §4.12 is present
(`spec-v1.0.md:880–954`) and specifies appending `"1.4.1"` to the
`manifest_version` enum. The A-r4 closure attestation at `spec-v1.0.md:2074`
lists the exact files touched. §7 "Breaking changes" (`spec-v1.0.md:1177–1188`)
now correctly states the enum is widened additively. `verify-version-bump.sh`
test coverage is added in §6 (`spec-v1.0.md:1077–1082`). SPEC-1 closure: valid.

**SPEC-2 (Product-verdict shape misalignment with Template 19).** The spec's
§4.6, §4.9 `§validate-FL-product`, §4.10 fixture descriptions, §10.1 diagram
annotation, and §12 helper-divergence row all now use `role: product` with no
`lens` field (`spec-v1.0.md:436, 485, 489, 714–815, 1606`). §9 NOT-take rule
explicitly forbids amending Template 19 (`spec-v1.0.md:1512–1518`). SPEC-2
closure: valid.

**SPEC-3 (invalid §11 anchor types).** The §11 table at `spec-v1.0.md:1757–1862`
uses only `function`, `class`, `method`, `cli-flag`, `exception`,
`schema-field`, `test`, and `deferred`. The A-r4 attestation at
`spec-v1.0.md:2108–2128` includes a grep verification. I ran the check
independently:

```
grep -nE 'doc-section|doc-list-item|doc-field|doc-table-row|fixture$|script-line|script-const|exit-code$|diagnostic$' \
  frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
```

Returns zero hits in table rows. SPEC-3 closure: valid.

**SPEC-4 (missing author-family exclusion enforcement).** §4.6 retro body
schema now includes `author_family` field (`spec-v1.0.md:432`). §4.9 adds
author-family-resolution and author-family-exclusion bullets
(`spec-v1.0.md:684–798`). Eighth fixture `lifecycle-claim-author-family-bypass.md`
is in the table at `spec-v1.0.md:816`. §10.2 state machine includes the two
new boxes (`spec-v1.0.md:1672–1687`). SPEC-4 closure: valid.

**DB-1 and DB-2 closures.** §4.11 step 1 at `spec-v1.0.md:841–851` explicitly
states the verifier is NOT in the generic `checks=( ... )` array; DB-1 closed.
§4.6 and §4.9 narrow the mechanically enforced rule to `≥1` floor with per-board
cross-check requiring `--manifest`; DB-2 closed.

### A-r5 prose-consistency closures — validated

DB-2 prose drift (P18 user-facing extension + README row + A.5 risk bullet)
and fixture-count drift (seven → eight) are reconciled as stated in the A-r5
attestation at `spec-v1.0.md:2229–2311`. Grep checks:

```
grep -nE '\bseven\b|\(7 fixtures\)' \
  frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
```

Returns only the A-r5 closure-attestation block (historical narrative, not
normative surfaces). DB-2 and count-drift: valid.

### Remaining incompleteness gaps

**Gap 1 — `--archive-log` artifact type still undefined.** SF-1 from the prior
B.3 verdict is not referenced in A-r4 or A-r5 closure attestations. The
`--archive-log` flag remains in the arg parser pseudocode at
`spec-v1.0.md:669`, in the §4.2 playbook prose at `spec-v1.0.md:307`, in the
§4.11 fixture pattern at `spec-v1.0.md:862`, and in the §11 contract table at
`spec-v1.0.md:1807`. The session archive in frameworks/llm-dev-v1/templates/
is a doc-index invocation command, not a governed artifact with a frontmatter
schema. Confirmed:

```
git grep -rn "archive.log\|archive-log" frameworks/llm-dev-v1/templates/
```

Returns zero hits. The `--archive-log` mode cannot be implemented without
guessing the artifact schema. This gap carries forward from the prior round
as SF-1.

**Gap 2 — No `product-recovery review` fixture.** SF-2 from the prior B.3
verdict is also not referenced in A-r4 or A-r5 closure attestations. The
eight-fixture table at `spec-v1.0.md:809–816` covers `framework lifecycle`
(5 fixtures), `outside-framework direct implementation` (1 fixture), and
user-facing FL variants (2 fixtures). The `§validate-PRR` branch at
`spec-v1.0.md:741–746` is still entirely uncovered by regression. A defect
in the PRR branch (e.g., always-PASS regex on the disclaimer check) would not
be caught. The spec names a `lifecycle-claim-outside-framework.md` fixture
(`spec-v1.0.md:813`) but no `lifecycle-claim-product-recovery.md` fixture.

**Gap 3 — No postmortem fixture for `--postmortem` mode.** The `--postmortem
<path>` branch at `spec-v1.0.md:747–754` defines two checks: provider-distinct
attestation and `governing_input` + `docs/drafts/` path check. Neither is
covered by a named fixture. The `§validate-PRR` and `--postmortem` branches
together represent a material uncovered regression surface. The B.3 SF-2
finding covered the PRR gap; this extends it to the parallel postmortem branch.

**Gap 4 — WARN vs FAIL distinction remains implementationally ambiguous
(carried from SF-3).** §7 deprecation prose at `spec-v1.0.md:1195–1202` states:

> "The WARN is opt-in via `--allow-warn`; the default is FAIL on the
> framework-bundle's own retros, WARN on adopter retros for one release."

But the arg parser pseudocode at `spec-v1.0.md:671` states:

> `--allow-warn (transitional mode; default fails hard)`

These two descriptions are contradictory. If the default fails hard, then
adopter retros also FAIL by default — contradicting §7's claim that adopters
get a WARN window without passing `--allow-warn`. The spec does not describe
how the verifier distinguishes "framework-bundle retros" from "adopter retros"
(by path? by a flag?). A Phase C author implementing the verifier faces an
unresolved design decision. This gap was raised as SF-3 at B.3 and is not
addressed in A-r4 or A-r5.

---

## 2. Diagram-prose cross-reference

### §10.1 Architecture/Component Diagram

| Diagram component | In prose? | Prose component | In diagrams? |
|---|---|---|---|
| `framework.md (P18 + canonical mode labels)` | Yes — §4.1 | `framework.md` | Yes |
| `playbook.md (Mode-label discipline + Failure-mode row)` | Yes — §4.2 | `playbook.md` | Yes |
| `templates/00 (charter + halt class)` | Yes — §4.4 | `templates/00` | Yes |
| `templates/02 (dispatch handoff: Mode: field + transitions)` | Yes — §4.5 | `templates/02` | Yes |
| `templates/13 (impl-author precondition + mode-substitution halt)` | Yes — §4.8 | `templates/13` | Yes |
| `templates/08 (retrospective body: ## Lifecycle backing artifacts)` | Yes — §4.6 | `templates/08` | Yes |
| `templates/09 (postmortem: ## Tier B + ## Self-attestation)` | Yes — §4.7 | `templates/09` | Yes |
| `scripts/verify-lifecycle-claim.sh (mechanical enforcement)` | Yes — §4.9 | `verify-lifecycle-claim.sh` | Yes |
| `examples/lifecycle-claim-*.md (8 fixtures)` | Yes — §4.10 | `lifecycle-claim-*.md` | Yes |
| `scripts/verify-all.sh (regression wiring)` | Yes — §4.11 | `verify-all.sh` | Yes |
| `scripts/verify-d6-gate.sh (external; subprocess call)` | Yes — §3, §12 | External box (`:::`) | Yes |
| `python3 + pyyaml runtime (external)` | Yes — §3, §12 | External box (`:::`) | Yes |
| `templates/19-review-board-product.md (read-only reference)` | Mentioned in §10.1 annotation + §12 | Not a diagram box; addressed in annotation prose | Annotation-only |

**Result:** No blocking prose-diagram mismatches. Template 19 is correctly
handled as an annotation note, consistent with the "no edit" constraint in §9.

### §10.2 State Machine Diagram

The author-family resolution box (`spec-v1.0.md:1672–1678`) and
author-family exclusion box (`spec-v1.0.md:1680–1688`) added in A-r4 appear
in the state machine and are described in §4.9 verifier pseudocode
(`spec-v1.0.md:684–798`). All states have explicit failure edges.

**Result:** No blocking prose-diagram mismatches.

---

## 3. Quality assessment

**Overall quality: high on core design, with four persistent gaps.**

The A-r4 fix-pass was thorough and correct: all four B.3 preserved blockers
are validly closed with concrete spec changes. The A-r5 prose-consistency
pass reconciles the fixture-count and DB-2 enforcement-claim drift cleanly
without design changes. The eight-fixture set covers the most important
failure shapes: hollow bypass, missing artifacts, label bypass, author-family
in review, and user-facing product-bypass. The three-mode-label vocabulary
(§4.1) is well-scoped and symmetric. The subprocess delegation to
`verify-d6-gate.sh` is correctly specified as a black-box call.

**Implementability concern remains on `--archive-log`.**
A Phase C author reading §4.9 pseudocode cannot implement `--archive-log`
mode without guessing. The pseudocode places `--archive-log` in the arg
parser and uses it alongside `--retro` in §4.2 and §4.11, but no section
defines what the archive-log artifact looks like: no frontmatter schema, no
governing template reference, no example. Whether it uses the §4.6 YAML body
schema from Template 08, a stripped variant, or a new schema is unresolved.
This was SF-1 at B.3 and remains open.

**WARN vs FAIL ambiguity reduces verifier trust for adopters.**
The inconsistency between "default fails hard" (§4.9) and "default is FAIL on
framework-bundle's own retros, WARN on adopter retros" (§7) creates a trust
problem: adopters reading the README will expect a grace window, but Phase C
authors implementing the verifier have no guidance on how to detect bundle vs
adopter context. The A-r4 fix-pass does not address this. The `--allow-warn`
flag is present but the semantics of who must pass it are contradictory across
the spec.

**PRR and postmortem branches are untested.**
Two complete verifier branches (`§validate-PRR` and `§postmortem mode`) have
no fixture coverage. This is not a design error in the verifier logic itself,
but it means any implementation error in these branches would not be caught by
`verify-all.sh`. Given that the amendment's stated purpose is to mechanically
reject noncompliance, a verifier with uncovered branches is weaker than the
prose implies.

**Test strategy is solid for the covered branches.**
The eight fixtures cover the most adversarially significant shapes: happy
path, hollow artifacts, missing artifacts, label bypass, outside-framework,
user-facing (pass and fail), and author-family bypass. The self-test pattern
(verifier runs against the amendment's own retro at Phase E) is particularly
strong — it creates a forcing function for the retro to be well-formed. The
`exit 2` environment fixture for missing pyyaml correctly mirrors the sibling
verifier pattern.

---

## 4. UX review

This deliverable is framework-only and not user-facing per the dispatch
assignment. Operator/adopter ergonomics only:

**Adopter migration gap.** The `--allow-warn` semantics ambiguity (§3 above)
is an adopter ergonomics problem. An adopter who does not pass `--allow-warn`
may get unexpected FAILs on pre-v1.4.1 retros if "default fails hard" means
all retros regardless of origin. The README verification-table row at
`spec-v1.0.md:342` says the verifier "asserts... lifecycle-backing artifacts
present" without mentioning the WARN vs FAIL distinction for pre-v1.4.1
adopter retros.

**README insertion instruction remains ambiguous (M-1 from prior round,
unaddressed).** §4.3 step 2 at `spec-v1.0.md:337–338` still says: "between
`verify-watch-item.sh` and `verify-self-review-caveat.sh` or at the end." The
README verification table does not contain `verify-watch-item.sh` or
`verify-self-review-caveat.sh` rows (confirmed: `grep "verify-watch-item"
frameworks/llm-dev-v1/README.md` returns zero hits). The "or at the end"
fallback saves the instruction from being a hard blocker, but the primary
instruction names rows that do not exist in the target file.

---

## 5. Issues found

### Blocking (Critical)

No new blocking issues found that carry `direct-run` or
`orchestrator-preflight` evidence AND are not already captured as preserved
blockers or downgraded items from prior rounds. The four B.3 preserved blockers
are validly closed in A-r4. No new spec-level blocker surfaced in this round.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-r5-01 | `--archive-log` artifact type still undefined; Phase C author cannot implement this mode without guessing the input schema. Not addressed in A-r4 or A-r5 closure attestations; SF-1 from B.3 verdict carries forward. | `spec-v1.0.md:307, 669, 844, 862, 1807` | direct-run: `git grep -rn "archive.log\|archive-log" frameworks/llm-dev-v1/templates/` returns zero hits — no governed archive-log artifact type exists in any template | Invoke the verifier with `--archive-log <path>` — Phase C author cannot determine whether to use §4.6 YAML body schema, a simplified schema, or a new schema | Either (a) define the archive-log artifact shape (frontmatter schema + governing template reference) in §4.9, or (b) remove `--archive-log` from this deliverable and track it as a later-patch addition when the artifact type is formally defined. If removed, also remove from §4.2 playbook prose, §4.11 fixture pattern, and §11 contract table. |
| P-r5-02 | No `product-recovery review` fixture; `§validate-PRR` branch entirely uncovered by regression. SF-2 from B.3 verdict carries forward without closure note in A-r4 or A-r5. | `spec-v1.0.md:741–746, 809–816` | direct-run: fixture table at `spec-v1.0.md:809` has no row for `product-recovery review`; `§validate-PRR` at `spec-v1.0.md:741` is the only named branch without a happy-path fixture | A defect in the PRR branch (always-PASS disclaimer regex) would pass all eight existing fixtures and all integration tests clean | Add at least one PRR happy-path fixture (`lifecycle-claim-product-recovery.md`, mode `product-recovery review`, exit 0, cites prior commit SHAs, includes certification disclaimer) and wire it into `verify-all.sh`. Optionally add a fail-case fixture (missing disclaimer, exit 1). |
| P-r5-03 | No postmortem fixture for `--postmortem` mode; provider-distinct attestation check and `governing_input` + `docs/drafts/` path check are uncovered. Closely related to SF-2 but distinct: the `§postmortem mode` branch at `spec-v1.0.md:747–754` is a separate code path from `§validate-PRR`. | `spec-v1.0.md:747–754, 809–816` | static-inspection: fixture table contains no row exercising the `--postmortem` flag; the §6 test strategy at `spec-v1.0.md:1045–1100` lists no postmortem fixture; §11 contract table at `spec-v1.0.md:1804` anchors `§postmortem mode` to a `function` but provides no `test` row for it | A defect in the postmortem provider-distinct check (e.g., wrong provider-segment parsing) would not be caught by any regression in `verify-all.sh` | Add a postmortem fixture exercising the `--postmortem` flag: a happy-path postmortem with a cross-provider attestation (exit 0) and a fail-case with a same-provider attestation (exit 1). Wire both into `verify-all.sh`. If scope pressure forces a choice, the fail-case is higher priority since it regresses the self-attestation bypass described in §8 Risk #4. |
| P-r5-04 | WARN vs FAIL distinction for adopter vs bundle retros is implementationally contradictory. SF-3 from B.3 verdict carries forward without closure note in A-r4 or A-r5. | `spec-v1.0.md:671` (`--allow-warn (transitional mode; default fails hard)`) vs `spec-v1.0.md:1201` (`the default is FAIL on the framework-bundle's own retros, WARN on adopter retros for one release`) | static-inspection: the two quoted strings cannot both be true simultaneously; "default fails hard" means no WARN default for anyone, contradicting the "WARN on adopter retros" claim | A Phase C author implementing the verifier will encounter conflicting requirements and cannot choose the correct behavior without resolving the contradiction | Clarify §4.9 pseudocode: either (a) add a path-detection heuristic that the verifier uses to classify bundle vs adopter retros and document that heuristic, or (b) state that "default fails hard" means all retros fail hard and the `--allow-warn` flag must be passed explicitly by adopters who want the grace window, removing the "WARN on adopter retros by default" claim from §7. Option (b) is lower implementation complexity. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-r5-05 | README verification table insertion instruction still references `verify-watch-item.sh` and `verify-self-review-caveat.sh` rows that do not exist in the README. M-1 from B.3 verdict carries forward. | `spec-v1.0.md:337–338`; README at `frameworks/llm-dev-v1/README.md:181–192` | direct-run: `grep "verify-watch-item\|verify-self-review" frameworks/llm-dev-v1/README.md` returns zero hits; README table ends at `verify-all.sh` | Phase C author following §4.3 step 2 literally finds no rows matching the primary insertion anchor | Change instruction to "at the end of the verification table, before the `verify-all.sh` row" — this is unambiguous and correct for the current README state. The "or at the end" fallback already saves correctness; the primary anchor should match reality. |
| P-r5-06 | The `≥3-distinct-non-author-families` failure path has no isolated fixture. The `lifecycle-claim-label-bypass.md` fixture hits hollow-value rejection before the family-cardinality check; no fixture reaches the cardinality check with valid-but-same-family verdicts as the sole failure reason. M-2 from B.3 verdict carries forward. | `spec-v1.0.md:699–703, 809–816` | static-inspection: the fixture table has no row that provides valid-but-same-family verdicts as input; cardinality check is unreachable in isolation | A partial-family-cardinality implementation defect (e.g., the check counts providers instead of families) would not be caught in isolation by any existing fixture | Add a fixture with three valid-file verdicts all bearing the same `family: foo-peer` frontmatter and distinct file paths; expect exit 1 with a cardinality diagnostic. This fixture is distinct from the author-family-bypass fixture which exercises the exclusion rule, not the count rule. |

---

## 6. Reachability gaps (Rule-reachability audit, Template 03 v1.3+)

The verifier introduces ten named rule-branches. Checking reachability for each:

**`§validate-FL` — triggered when `mode_label: framework lifecycle`**
Trigger: `lifecycle-claim-happy-path.md`. Reachable.

**`§validate-FL` → hollow-value rejection**
Trigger: `lifecycle-claim-label-bypass.md`. Reachable.

**`§validate-FL` → author-family resolution**
Trigger: `lifecycle-claim-author-family-bypass.md` (A-r4 new fixture).
Reachable.

**`§validate-FL` → author-family exclusion (P3)**
Trigger: `lifecycle-claim-author-family-bypass.md`. Reachable.

**`§validate-FL` → `≥3 distinct non-author families` cardinality check**
The `lifecycle-claim-author-family-bypass.md` fixture reaches this check
after author-family exclusion removes the author from the set, reducing to
2 families — it might fail cardinality rather than `author-family-in-review`
depending on implementation order. But no fixture isolates the cardinality
check from the exclusion check. The spec defines the exclusion check as
occurring before the cardinality check (`spec-v1.0.md:694–703`), so exclusion
fires first and the cardinality rule is not independently reached in the
current fixture set. **Reachability gap** (minor, carries from M-2 above).

**`§validate-FL` → `§validate-FL-product`**
Trigger: `lifecycle-claim-user-facing.md` (pass) and
`lifecycle-claim-missing-product-verdict.md` (fail). Reachable on both paths.

**`§validate-FL` → `verify-d6-gate.sh` subprocess**
Trigger: `lifecycle-claim-hollow-artifact.md` (fail case, broken D.6 gate).
Reachable.

**`§validate-FL` → forbidden-phrase scan**
Trigger: implicitly covered in `lifecycle-claim-happy-path.md` (no forbidden
phrases, passes clean). But no fixture exercises the fail path with a
forbidden phrase in the body. The Phase D adversarial attack surface lists this
as attack #3 (`spec-v1.0.md:1151–1155`), but no fixture regresses it. The
scan can be bypassed silently if the regex is malformed — there is no fail-case
fixture for the forbidden-phrase branch.
**Reachability gap** (minor — fail-path is not regression-covered; pass-path
is covered implicitly).

**`§validate-OFW` — triggered when `mode_label: outside-framework...`**
Trigger: `lifecycle-claim-outside-framework.md` (pass case). Reachable (pass
path). No fail-case fixture (OFW with forbidden phrase in body; OFW without
the required disclaimer). **Partial reachability** (minor — fail paths
uncovered).

**`§validate-PRR` — triggered when `mode_label: product-recovery review`**
No fixture triggers this branch. **Reachability gap** (should-fix, raised as
P-r5-02 above).

**`§postmortem mode` — triggered by `--postmortem <path>`**
No fixture triggers this branch. **Reachability gap** (should-fix, raised as
P-r5-03 above).

**NFKC normalization in forbidden-phrase scan**
Named as R-24-aligned (`spec-v1.0.md:771`). No fixture exercises a
NFKC-normalized variant (zero-width-space-injected phrase). This is the
Unicode-bypass attack surface named at §6 Phase D adversarial attack #4
(`spec-v1.0.md:1157–1160`). If the NFKC normalization code is omitted or
incorrectly implemented, no regression catches it. **Reachability gap**
(minor — carries from M-3 at B.3; the spec names it for Phase D adversarial
attack but provides no static fixture).

---

## 7. Test-blessed divergence audit (Template 03 v1.3+, Phase D only)

Phase B review; no Phase C code exists yet. This audit does not apply.

---

## 8. Positive observations

**The four B.3 preserved blockers are correctly and completely closed.**
The A-r4 fix-pass made concrete, traceable changes: §4.12 is a new complete
subsection, the §11 anchor-type rewrite is thorough and covers every row,
the Product-verdict shape alignment is propagated consistently across §4.6,
§4.9, §4.10, §10.1, and §12. The cross-check verification steps embedded in
the A-r4 attestation (`grep -n 'review-board-product'`, `grep -n '"1.4.1"'`,
`grep -n 'author_family'`, `grep -n 'checks='`) are appropriate and their
claims are confirmed by independent direct-run checks in this review.

**The eighth fixture (author-family bypass) is well-designed.**
The `lifecycle-claim-author-family-bypass.md` fixture at `spec-v1.0.md:816`
captures the exact bypass shape from B.3 SPEC-4 (author family `gemini`
appearing as adversarial reviewer — three distinct families that satisfy the
prior "≥3 distinct" check but violate P3 author-family exclusion). The
diagonal cross-check against the manifest and the cited Phase A spec frontmatter
is a good defense-in-depth design.

**The §10.2 state machine is clean and accurate after A-r4.**
The two new boxes for author-family resolution and exclusion sit at the correct
position in the FL validation sequence (after hollow-value rejection, before the
≥3 cardinality check) and every state has explicit FAIL edges. The state machine
is a reliable implementation guide.

**The Phase E self-test pattern is excellent.**
Running `verify-lifecycle-claim.sh --retro
docs/retros/framework-integrity-remediation-retro.md` against the amendment's
own retrospective at `spec-v1.0.md:1100–1103` creates a live integration test
that cannot be faked without also populating the retro with real backing
artifacts. This is the strongest test in the strategy.

**P18 doctrine scope is appropriately narrow.**
The amendment adds one principle (P18), one optional manifest field
(`lifecycle_mode`), and one verifier. It does not change the role table, the
phase state machine, or any existing verifier signature. The patch shape is
preserved as specified in the build plan.

---

## 9. Verdict

**Needs Fixes**

Four should-fix items carry forward from the prior B.3 round without closure
(P-r5-01 through P-r5-04), plus two minor items (P-r5-05 and P-r5-06) and
four reachability gaps in the verifier's rule coverage. None of the new
findings are blocking-grade (no new direct-run or orchestrator-preflight
evidence of a design flaw that prevents Phase C). However, the should-fix
items collectively leave two verifier branches untested (`§validate-PRR`,
`§postmortem`), one implementable flag undefined (`--archive-log`), and
one implementation decision unresolvable without a spec update (WARN vs
FAIL). The A-r4 work is solid; the should-fixes and reachability gaps are
the remaining debt.

---

## 10. Notes

- This review is for round 5 (r5). Output artifact uses the `-r5-` infix
  per dispatch intent.
- No watch-item re-attestation: the dispatch intent confirms no `watch_item`
  is declared.
- No advisory stress-test: no `advisory_sidecars[]` declared.
- No Product lens: deliverable is framework-only and not user-facing
  (`user_facing: false`).
- The prior unsuffixed B.1 artifact
  (`framework-integrity-remediation-B.1-claude-sonnet-peer.md`) was read for
  context only. The findings in this r5 review are independent assessments
  of the current spec text.
- SF-1 through SF-4 from the B.3 verdict map to P-r5-01 through P-r5-04
  respectively; M-1 maps to P-r5-05; M-2 maps to P-r5-06. None of the four
  should-fixes (SF-1..SF-4) appear in the A-r4 or A-r5 closure attestation
  blocks. This peer review carries them forward as should-fix (not blocker-
  grade) because no Phase C implementation error directly results from them —
  but they reduce verifier coverage and implementability clarity.
