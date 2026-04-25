---
id: framework-integrity-remediation-B.1-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: B.1
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / B.1 / claude-sonnet

Branch verification (file-existence attestation per Template 03 v1.3+):

```
git branch --show-current  → codex/framework-amendment-cycle
git rev-parse HEAD         → 381c3c423d0f905e0abd1c5ea824c610554e8923
git ls-files frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md → present
```

Spec line count: 2836 lines. Prior B.3 r5 preserved blockers SPEC-5 and
SPEC-6 are the first items retested below.

---

## Priority: SPEC-5 and SPEC-6 closure re-test

### SPEC-5 re-test — Template 19 in architecture diagram + external-box count

**Evidence:** `direct-run` (grep + Read of §10.1 diagram).

`grep -n '19-review-board-product.md' spec` returns hits at lines 1848,
1859, 1884 inside the §10.1 diagram body and alignment list. The diagram
(lines 1851–1865) shows `templates/19-review-board-product.md` inside the
`+:::...:::+` external-dependency box alongside `scripts/verify-d6-gate.sh`
and the `python3 + pyyaml` runtime. The external-vs-internal distinction
prose (line 1913) explicitly states "Three external boxes". The
component-and-prose alignment list (lines 1883–1896) includes Template 19
as a third external entry with a parenthetical citing "promoted from
prose-only annotation in A-r6 to close B.3 r5 SPEC-5."

**Verdict: closure verified.** Template 19 appears as a first-class diagram
component with the correct `+:::...:::+` border, the external box count
reads "three" everywhere, and the alignment list is complete for the three
external components. No residual gap.

### SPEC-6 re-test — Phase B role-set + adversarial-provider distinctness

**Evidence:** `direct-run` (grep + Read of §4.1, §4.6, §4.9, §10.2, §4.10).

Role-set validation: `grep -nE 'role-set|engineering role-set' spec` returns
hits in §4.1 P18 doctrine (lines 222–265), §4.6 retro body schema (lines
470–478), §4.6 prose (lines 519–543), §4.6 halt conditions (lines 600–615),
§4.9 pseudocode (lines 785–799), §4.9 constraints (lines 916–926), §10.2
state machine (lines 1982–1992), and §11 enumeration. The verifier pseudocode
adds a dedicated `role-set validation (P3/P4 engineering review-board)` bullet
that walks each cited Phase B verdict's `role:` frontmatter and asserts the
set `{peer, alignment, adversarial}` is present. Emits `missing-role`
(missing required role) and `duplicate-role` (required role doubled out,
another missing). The `lifecycle-claim-missing-role.md` fixture covers the
`{peer, peer, alignment}` shape.

Adversarial-provider distinctness: `grep -n 'same-provider-adversarial' spec`
returns hits in §4.1, §4.6, §4.9, §4.10, §6, §8, §10.2, §11. The verifier
pseudocode adds a dedicated `adversarial-provider distinctness (P3 v1.2+
invariant)` bullet that locates the `role: adversarial` family via the
role-set walk and asserts its provider segment differs from `author_family`'s
provider segment. The `lifecycle-claim-same-provider-adversarial.md` fixture
covers the `{claude-opus author, claude-sonnet adversarial}` shape. Three
new §6 negative self-tests (fourth, fifth, sixth) cover the same shapes on
the amendment's own retro.

Prior weak rule superseded: the old "at least one provider-distinct family"
check is explicitly noted as superseded by the new stricter
adversarial-provider-distinctness check; the ≥3 cardinality check is retained
as belt-and-suspenders.

**Verdict: closure verified.** Both the engineering role-set validation and
the adversarial-provider-distinctness check are present in the doctrine
(§4.1 P18), verifier pseudocode (§4.9), halt conditions (§4.6), state
machine (§10.2), fixtures (§4.10), test strategy (§6), risk assessment (§8),
and contract enumeration (§11). The two new diagnostics (`missing-role`,
`duplicate-role`, `same-provider-adversarial`) are anchored as `function`
type in §11. No residual gap on either closure.

---

## 1. Completeness check

The spec covers all four clusters required by the scope proposal and kickoff
handoff:

- **Cluster A** (doctrine + mode labels): §4.1 framework.md P18, §4.2
  playbook.md mode-label discipline, §4.3 README.md, §4.4 templates/00,
  §4.5 templates/02. All mandatory sections present.
- **Cluster B** (archive and retro closure): §4.6 templates/08 with the
  `## Lifecycle backing artifacts` mandatory section, halt conditions, and
  OFW / PRR disclaimer rules.
- **Cluster C** (incident-input durability + self-attestation): §4.7
  templates/09 with `## Tier B transcript-evidence durability` and
  `## Self-attestation status` sections plus the `--postmortem` verifier
  branch.
- **Cluster D** (mechanical enforcement): §4.9 verifier pseudocode,
  §4.10 ten fixtures, §4.11 verify-all.sh wiring, §4.12 manifest schema
  edits.

Open questions (§5.1–§5.5) are all closed with explicit Status lines. The
five `(deferred)` items in §11 link to §9 Exclusion List as Template 12
requires. The §12 helper-divergence table accounts for all three external
consumers. The §A.5 self-review block is present and detailed.

One coverage gap is worth noting: `README.md` (§4.3) and
`manifest/deliverable-manifest.schema.yaml` (§4.12) are in-scope modified
files. Neither appears in the §10.1 architecture diagram or its
component-and-prose alignment list. The alignment list currently shows only
10 internal boxes (the two doctrine files + 5 templates + 3 Cluster D
files) and omits the README and schema file even though both are produced
as deliverable artifacts. This is a diagram-completeness gap; see § 5
Blocking items below.

---

## 2. Diagram-prose cross-reference

**§10.1 Architecture Diagram — evidence: direct-run (Read of lines 1793–1865
and alignment list lines 1868–1919)**

| Diagram component | In prose? | Prose component | In diagram? |
|-------------------|-----------|-----------------|-------------|
| `framework.md (P18)` | Yes (§4.1) | `framework.md` §4.1 | Yes |
| `playbook.md` | Yes (§4.2) | `playbook.md` §4.2 | Yes |
| `templates/00` | Yes (§4.4) | `templates/00` §4.4 | Yes |
| `templates/02` | Yes (§4.5) | `templates/02` §4.5 | Yes |
| `templates/08` | Yes (§4.6) | `templates/08` §4.6 | Yes |
| `templates/09` | Yes (§4.7) | `templates/09` §4.7 | Yes |
| `templates/13` | Yes (§4.8) | `templates/13` §4.8 | Yes |
| `scripts/verify-lifecycle-claim.sh` | Yes (§4.9) | §4.9 | Yes |
| `scripts/verify-all.sh` | Yes (§4.11) | §4.11 | Yes |
| `examples/lifecycle-claim-*.md` | Yes (§4.10) | §4.10 | Yes |
| External: `scripts/verify-d6-gate.sh` | Yes (§3, §12) | §3 + §12 | Yes |
| External: `python3 + pyyaml` | Yes (§3, §12) | §3 + §12 | Yes |
| External: `templates/19-review-board-product.md` | Yes (§4.9, §12) | §4.9 + §12 | Yes |
| `README.md` (§4.3, modified file) | Yes (§4.3) | §4.3 | **No** |
| `manifest/deliverable-manifest.schema.yaml` (§4.12, modified file) | Yes (§4.12) | §4.12 | **No** |
| `manifest/example-user-facing-manifest.yaml` (§4.9 constraint §4.12) | Yes (§4.12) | §4.12 | **No** |

The alignment list's self-claim "Every component named in the diagram appears
in the spec prose" is satisfied. The converse direction has a gap: three
modified files (`README.md`, `manifest/deliverable-manifest.schema.yaml`,
`manifest/example-user-facing-manifest.yaml`) are described in prose but
absent from the diagram. The framework diagram gate requires both directions.
Per the framework diagram gate: prose-diagram mismatches are **blocking**.
See P-1 below.

However, I note the spec's self-description deliberately says "10 internal
boxes" (line 2319) — which matches what is in the diagram. The gap is that
the spec chose to omit these three files from the diagram, not that the
count is wrong. The architectural diagram focuses on the enforcement and
data-flow chain; the README and schema files are "modified but peripheral"
to that chain. This mitigates severity but the framework's diagram gate is
binary: prose components in diagram, diagram components in prose.

**§10.2 State Machine — evidence: direct-run (Read of lines 1920–2066)**

The state machine covers all paths: parsing, mode-routing (FL/OFW/PRR),
FL sub-path (paths-exist → frontmatter → hollow-value → author-family
resolution → author-family exclusion → role-set validation → adversarial-
provider → cardinality → product → D.6 → forbidden-phrase), OFW path,
PRR path, postmortem side branch, and exit codes 0/1/2/64. Error edges
are shown for each validation step.

---

## 3. Quality assessment

**Design clarity.** The spec is architecturally coherent. The division of
concerns is clean: P18 doctrine → template patches → verifier → fixtures.
The pseudocode in §4.9 is detailed enough that a Phase C author can derive
the implementation with minimal guesswork. The helper-divergence table (§12)
is thorough. The contract enumeration (§11) covers every surface with
Template 12 approved anchor types after the A-r4 rewrite.

**Implementability.** Overall strong. A Phase C author can build the
verifier from §4.9 pseudocode plus §10.2 state machine. Several gaps
reduce confidence for specific sub-surfaces:

- The WARN-vs-FAIL adopter/bundle distinction (§7 deprecation) is stated
  as a behavioral rule but lacks a detection mechanism. The spec says "FAIL
  on the framework-bundle's own retros, WARN on adopter retros" — yet the
  verifier is invoked with `--retro <path>` and a path alone cannot
  distinguish bundle retros from adopter retros. The `--allow-warn` flag is
  defined, but the spec does not tell the Phase C author when to default to
  WARN versus FAIL on missing `## Lifecycle backing artifacts` sections.
  This leaves the Phase C author to invent the detection rule.

- The forbidden-phrase allowlist scope is described in §5.3 as "fenced
  blocks" but §6's manual check says "the spec's §11 names the allowlist
  contexts." Section 11 contains no allowlist-context enumeration. The
  Phase C author must infer the rule from §5.3 prose alone.

**Clarity for future readers.** The spec is dense but self-consistent after
six rounds of revision. The A-r4..A-r6 closure attestations are thorough.
The §11 table is the authoritative anchor surface and is well-organized. The
layered external-vs-internal box distinction in the diagram is a genuine
readability improvement. The "duplicate-role" diagnostic's triggering
condition (role present more than once AND another required role absent) is
clearly defined.

**Test strategy.** Ten fixtures for the retro path are appropriate. The
negative self-tests in §6 cover additional shapes not warranting standalone
fixtures. However, the `§validate-PRR` and `--postmortem` branches have
no fixture coverage at all (see § 5 Should-fix items below).

---

## 4. UX review

This deliverable is framework-only. No user-facing surfaces are affected.
The Product lens is excluded per the prompt instructions.

---

## 5. Issues found

### Blocking (Critical)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | `README.md` (§4.3), `manifest/deliverable-manifest.schema.yaml` (§4.12), and `manifest/example-user-facing-manifest.yaml` (§4.12 optional) are prose-described modified files absent from the §10.1 architecture diagram and its component-and-prose alignment list. The framework's diagram gate requires both "diagram component → in prose" and "prose component → in diagram." The spec self-declares "10 internal boxes" matching what is drawn, but three in-scope modified files are omitted. | spec §10.1 lines 1868–1896 (alignment list), §4.3, §4.12 | direct-run (`grep -n 'README' spec` returns §4.3 hits; `sed -n '1793,1870p' spec` shows no README in diagram; same for manifest schema) | Read §10.1 diagram; grep for `README`, `schema.yaml` within the diagram block — both absent | Add README.md and manifest schema as diagram boxes (they can be drawn as a smaller "modified files" cluster separate from the data-flow chain, or annotated as peripheral MODIFY targets) and add them to the alignment list. The manifest/example-user-facing-manifest.yaml is optional if the spec chooses to treat it as a pure documentation artifact. |

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-2 | The `§validate-PRR` (product-recovery review) branch in the verifier has no fixture in the ten-fixture set. The branch is reachable when a retro carries `mode_label: product-recovery review`, but the spec provides no regression coverage for it — neither a PASS fixture (PRR retro with correct disclaimers) nor a FAIL fixture (PRR retro missing disclaimers or SHA citations). Per the Template 03 rule-reachability audit: "a rule that is statically present but cannot be reached by any dispatched worker is dead code." | spec §4.9 lines 862–869 (§validate-PRR branch), §4.10 fixture table (lines 954–963), §11 | static-inspection (grep for `product-recovery.*fixture` returns no hits; fixture table has no PRR entry) | Grep `examples/lifecycle-claim-` names in §4.10; none maps to a PRR mode_label | Add at least one PRR fixture (e.g., `lifecycle-claim-product-recovery.md` with exit 0, verifying disclaimer + commit-SHA citation) and wire it into §4.11's regression block. A PRR FAIL fixture is also recommended. |
| P-3 | The `--postmortem` branch has no fixture and no coverage in `verify-all.sh`. The `--postmortem` flag is a named CLI surface (§4.9, §11 `cli-flag` anchor), the `§postmortem mode` pseudocode specifies three assertions, and the `## Self-attestation status` section is a Template 09 mandatory section — but no regression test fires the branch. | spec §4.9 lines 870–878 (`§postmortem mode`), §4.7 §4.11, §11 `cli-flag` row for `--postmortem` | static-inspection (grep for `postmortem.*fixture\|fixture.*postmortem` in spec returns no hits; §6 test strategy lists no postmortem fixture) | Grep §6 for postmortem test entry — absent | Add at least one postmortem fixture (a PASS case with provider-distinct attestation, and a FAIL case with same-provider attestation) and wire them into §4.11. |
| P-4 | The WARN-vs-FAIL adopter/bundle distinction is stated as a behavioral rule but the verifier cannot implement it from the spec: "FAIL on the framework-bundle's own retros, WARN on adopter retros for one release" (§7, line 1405–1407) gives no detection criterion. The `--allow-warn` flag is defined but the default behavior when `--allow-warn` is absent and the retro lacks `## Lifecycle backing artifacts` is ambiguous. | spec §7 lines 1403–1407, §4.9 arg-parser bullet | static-inspection (no path-based or field-based detection rule specified for adopter-vs-bundle distinction) | Read §7 deprecation block; search for "adopter" detection rule in §4.9 — none found | Define the detection mechanism: either (a) `--allow-warn` is always required explicitly for WARN mode (simplest — Phase C author needs no detection logic), or (b) a named path prefix or `--bundle-mode` flag signals bundle-self-check. Whichever choice is made, document it as a Phase C constraint. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-5 | The `§validate-OFW` branch has only a happy-path fixture (`lifecycle-claim-outside-framework.md`, exit 0). A FAIL fixture for OFW mode (e.g., OFW retro containing a forbidden phrase) is not specified. The FL happy path and forbidden-phrase scan exist in the FL fixtures, but a direct OFW failure path is untested. | spec §4.10 fixture table line 958, §4.9 §validate-OFW lines 857–863 | static-inspection (no `lifecycle-claim-outside-framework-forbidden-phrase.md` or equivalent in fixture table) | Read fixture table — one OFW entry, exit 0 only | Optionally add an OFW FAIL fixture or cover the case via a §6 negative self-test note. Low severity because the forbidden-phrase scanner logic is the same module tested in FL fixtures. |
| P-6 | The spec's §6 manual check (line 1307) states "the spec's §11 names the allowlist contexts" for the forbidden-phrase scanner. Section 11 contains no such enumeration. The Phase C author is left to derive allowlist semantics from §5.3's prose alone ("small allowlist for legitimate quoted references inside fenced blocks"). The indirect cross-reference is misleading. | spec §6 line 1307–1309, §11 | static-inspection | grep `allowlist context` in §11 — no hit | Fix §6 to cite §5.3 directly (where the allowlist rationale lives) rather than §11. Or add a concrete allowlist note to §11 alongside the `phrase-scan function` row. |
| P-7 | The mode router pseudocode (§4.9, lines 761–764) shows three named branches but no else clause. If a retro carries a `mode_label` value outside the three canonical values (e.g., a typo or an unknown label), the spec does not define the verifier's behavior. The state machine (§10.2) handles "YAML load fail" but not "parsed YAML with unrecognized mode_label." | spec §4.9 lines 761–764, §10.2 | static-inspection | Read mode-router branch list — no else branch or "unknown mode_label" handler | Add a note in §4.9 constraints or §10.2 specifying that an unrecognized `mode_label` is treated as a `usage-error` (exit 64) or as a FAIL with a diagnostic like `unknown-mode-label`. |

---

## 6. Positive observations

**SPEC-5 and SPEC-6 closures are thorough and internally consistent.** The
A-r6 fix-pass did not merely add surface-level text — it integrated the
role-set and adversarial-provider checks at every required location: P18
doctrine, retro body schema inline comments, verifier pseudocode, halt
conditions, state machine, fixture table, §6 test strategy (unit fixtures,
three new negative self-tests, two new Phase D adversarial attacks), §8 risk
assessment (Risks #8 and #9 with mitigations and residuals), §9 exclusion
list, and §11 enumeration. The prior weak "at least one provider-distinct
family" rule is explicitly superseded rather than silently replaced, which
is important for auditability.

**The §11 contract enumeration is exemplary.** After the A-r4 rewrite, every
row maps to a Template 12 approved anchor type with no invented types. The
separation of verifier-enforced rules (anchored as `function`) from
doctrine/template prose (anchored as `deferred` with §9 links) is the
correct architecture for a patch-shaped amendment.

**The residual risk disclosures in §8 are honest and specific.** Each mitigation
names its residual gap without over-promising. The "fabricated verdict file
with hand-edited `role:` frontmatter passes the structural check" residual
for SPEC-6 is correctly characterized as the qualitative reviewer's
responsibility, not something the verifier can close.

**The implementation length target (≤ 350 LoC) and style constraint (bash +
python3 heredoc mirroring siblings)** are concrete and testable, giving the
Phase C author clear acceptance criteria for the verifier's physical shape.

**The deferred `verify-attestation-promotion.sh` (§5.5)** is correctly
scoped out of this deliverable with explicit reasoning. The spec does not
overpromise on the Tier B postmortem-durability enforcement and is honest
that only the presence-check on the postmortem itself ships in v1.4.1.

---

## 7. Verdict

**Needs Fixes**

The SPEC-5 and SPEC-6 closures from A-r6 are verified complete and
are not blockers. One blocker remains: the architecture diagram omits three
in-scope modified files (`README.md`, `manifest/deliverable-manifest.schema.yaml`,
`manifest/example-user-facing-manifest.yaml`) that are named in spec prose.
The framework's diagram gate is binary; the alignment list must be symmetric.
This is the sole blocking issue.

Three should-fix items address reachability gaps (no PRR fixture, no postmortem
fixture) and an implementability gap (WARN-vs-FAIL detection rule). These are
not blockers on their own but should be resolved before Phase C to prevent
a Phase D reopen.

---

## 8. Notes

- The A-r6 round accomplished a structurally significant closure: SPEC-6
  moved the verifier from a weak "≥3 distinct families + at least one
  provider-distinct" check to a strong "complete engineering role-set
  {peer, alignment, adversarial} from distinct non-author families, adversarial
  provider != author provider" check. This is the correct policy alignment
  with P3/P4 and closes the bypass shapes identified at B.3 r5.

- The spec is 2836 lines. It is long but not bloated — the length reflects
  genuine complexity in the verifier design (10 branches, multiple diagnostic
  codes, YAML parsing via python3 heredoc) plus six rounds of closure
  attestations that provide a valuable audit trail. Future readers who
  want to understand the design evolution can read the A-r4/A-r5/A-r6
  attestation blocks; they are accurate and internally consistent with the
  normative sections.

- The phase-B.1-r6-claude-sonnet-peer review is not a re-review of
  SPEC-1 through SPEC-4 closures; those were confirmed in prior rounds and
  this round found no evidence of regression against them. The A-r4 and A-r5
  closure attestations are consistent with the current spec text.
