---
id: framework-integrity-remediation-B.1-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: B.1
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, orchestrator-preflight, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / B.1 / claude-sonnet

## File-existence verification attestation (Template 03 v1.3+)

```
Branch:  codex/framework-amendment-cycle
HEAD:    efc4f123f91ef841c0863daf77b5a89a9ed26bfa
```

All seven files listed in the assignment were confirmed tracked:

```
git ls-files frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
→ frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md  (present)

git ls-files frameworks/llm-dev-v1/templates/03-review-board-peer.md
→ frameworks/llm-dev-v1/templates/03-review-board-peer.md  (present)

git ls-files frameworks/llm-dev-v1/framework.md
→ frameworks/llm-dev-v1/framework.md  (present)

git ls-files frameworks/llm-dev-v1/playbook.md
→ frameworks/llm-dev-v1/playbook.md  (present)
```

Sibling B.1 artifacts verified on-disk but NOT yet git-tracked (untracked working
tree additions):
- `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-codex-alignment.md`
  (13210 bytes, present)
- `frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.1-gemini-adversarial.md`
  (7845 bytes, present)

These are referenced only for context; no "file missing" finding is raised
against them.

---

## 1. Completeness check

The spec is substantive and well-structured. Sections §1–§12 + A.5 are all
present. The following gaps were found.

**1a. `--archive-log` artifact type is undefined in the framework (should-fix).**
The spec introduces a `--archive-log <path>` CLI mode (§4.9 pseudocode line,
§4.2 playbook prose `verify-lifecycle-claim.sh --archive-log <path>`, §4.11
fixture note, §11 contract table). However, no existing framework artifact
is identified as an "archive log." The phrase appears in Template 02 §Session
archive and Template 01 §Session archive as a doc-index command invocation,
not as a framework-governed file. The spec never names the artifact type
(`doc-index` output? a new artifact type?), its expected path, its frontmatter
shape, or which template governs it. A Phase C author implementing the
`--archive-log` mode would not know what to parse — is this the same structure
as a retro (§4.6 YAML body schema)? A separate schema? The `--archive-log`
branch is referenced in §4.2 (playbook) and §4.11 (fixture test note) but no
fixture exercises it and no §11 entry defines its schema. This leaves the flag
implementable only by guessing.

**1b. No `product-recovery review` fixture in the seven-fixture set (should-fix).**
The fixture table at §4.10 covers: `framework lifecycle` (4 fixtures) +
`outside-framework direct implementation` (1 fixture) + `user-facing framework
lifecycle` (2 fixtures). There is no fixture for the third canonical mode label
`product-recovery review` (§validate-PRR branch). The §validate-PRR branch
(§4.9 pseudocode) asserts two things: (1) document cites prior commits/artifacts
and (2) document explicitly disclaims framework certification. Neither is
regression-covered. A defect in the PRR branch (e.g., a regex that always
passes) would not be caught by `verify-all.sh`.

**1c. v1.4.1 `manifest_version` enum widening not addressed (should-fix).**
The spec targets `v1.4.1` (§1, §5.1 Status: Closed). Framework release
discipline (framework.md § Release discipline) requires: "The
`manifest/deliverable-manifest.schema.yaml` `manifest_version` enum MUST
include the newly-released version string." `verify-version-bump.sh` enforces
this: it parses the latest `## vX.Y.Z — Released ...` entry from CHANGELOG.md
and asserts membership in the schema enum. The spec adds a new optional
`lifecycle_mode:` field (§5.2) to the manifest schema (Phase C MAY list in
§9), and the release is named v1.4.1, which would require a CHANGELOG entry
`## v1.4.1 — Released ...` AND `"1.4.1"` in the schema enum. The spec's §7
Breaking changes states "Adding the optional top-level `lifecycle_mode:` field
does not affect manifest_version enum membership" — but this directly
contradicts the release discipline, which applies to ANY version bump, not just
those with breaking changes. The current enum ends at `"1.4.0"` (confirmed in
manifest schema line 187). Phase C as spec'd will produce a CHANGELOG entry
stamped `v1.4.1` but a schema without `"1.4.1"` in the enum, causing
`verify-version-bump.sh` to FAIL on every bundle run until corrected. The
spec needs to either (a) direct Phase C to widen the enum as part of the
CHANGELOG update, or (b) document a specific exemption to release discipline
with rationale (noting that the `lifecycle_mode:` field is not version-gated
in the same way that adversarial-family rules were).

**1d. README verification table is out of sync; insertion point instruction
ambiguous (minor; see §5).**
The spec's §4.3 says to insert the new row "between `verify-watch-item.sh` and
`verify-self-review-caveat.sh` or at the end." However, the README
verification table (lines 181-192) only documents verifiers through `v1.2`
(`verify-all.sh` is the last row). `verify-watch-item.sh`,
`verify-self-review-caveat.sh`, `verify-family-dispatch.sh`,
`verify-version-bump.sh`, and `verify-advisory-stress-test.sh` are all present
in `verify-all.sh` but absent from the README table. The Phase C author
following this instruction literally finds no `verify-watch-item.sh` row to
insert between. The "or at the end" fallback saves the instruction from being
a blocker, but the primary instruction is unreachable in the current README
state.

---

## 2. Diagram-prose cross-reference

The spec carries two diagrams (§10.1 architecture/component, §10.2 state
machine). Template 03 requires diagram-prose cross-reference.

### §10.1 Architecture/Component Diagram

| Diagram component | In prose? | Prose component | In diagrams? |
|---|---|---|---|
| `framework.md (P18 doctrine + canonical mode labels)` | Yes — §4.1 | `framework.md` | Yes |
| `playbook.md (Mode-label discipline + Failure-mode row)` | Yes — §4.2 | `playbook.md` | Yes |
| `templates/00 (orchestrator runbook charter + halt class)` | Yes — §4.4 | `templates/00` | Yes |
| `templates/02 (dispatch handoff: **Mode:** preamble field + transitions)` | Yes — §4.5 | `templates/02` | Yes |
| `templates/13 (impl-author precondition + mode-substitution halt)` | Yes — §4.8 | `templates/13` | Yes |
| `templates/08 (retrospective body: ## Lifecycle backing artifacts)` | Yes — §4.6 | `templates/08` | Yes |
| `templates/09 (postmortem: ## Tier B durability + ## Self-attestation)` | Yes — §4.7 | `templates/09` | Yes |
| `scripts/verify-lifecycle-claim.sh (mechanical enforcement)` | Yes — §4.9 | `verify-lifecycle-claim.sh` | Yes |
| `examples/lifecycle-claim-*.md (7 fixtures)` | Yes — §4.10 | `lifecycle-claim-*.md` | Yes |
| `scripts/verify-all.sh (regression wiring)` | Yes — §4.11 | `verify-all.sh` | Yes |
| `scripts/verify-d6-gate.sh (external; subprocess call)` | Yes — §3, §12 | External box | Yes |
| `python3 + pyyaml runtime (external)` | Yes — §3, §12 | External box | Yes |
| `templates/19-review-board-product.md (read-only reference; not in §10.1 main body, added as annotation note in §10.1 text)` | Mentioned in §10.1 annotation + §12 | `templates/19` | Not shown as box in diagram, only annotation note |

**Observation (not a blocker):** Template 19 is acknowledged in the §10.1
prose as "a read-only consumed reference" and mentioned in the annotation
immediately following the diagram, but it does not appear as a named box
within the diagram itself. This is a deliberate choice (it is "not edited in
this deliverable"), and the §10.1 prose explicitly explains the exclusion.
Diagram-prose alignment is satisfied by the annotation; this does not constitute
a prose-diagram mismatch.

**Result:** No blocking prose-diagram mismatches found.

### §10.2 State Machine Diagram

Every labeled state in the diagram appears in spec prose:

- `parsing` → §4.9 parser block
- `mode-routing` → §4.9 mode router
- `validate FL (paths, frontmatter, hollow-value, ≥3-distinct, user-facing, D.6, forbidden-phrase)` → §4.9 §validate-FL
- `validate OFW (disclaimer, forbidden phrases)` → §4.9 §validate-OFW
- `validate PRR (recovery references, certification disclaimer)` → §4.9 §validate-PRR
- `postmortem mode` → §4.9 §postmortem mode block
- `PASS (exit 0)`, `FAIL (exit 1)`, `SKIP (exit 2)`, `usage-error (exit 64)` → §4.9 exit codes

**Result:** No blocking prose-diagram mismatches found.

---

## 3. Quality assessment

**Design quality: Strong on core clusters, weak on `--archive-log`.**
The spec is architecturally coherent. The single-file verifier constraint
(§4.9 constraints: "One file. Do not split into a python module"), the `set
-euo pipefail` shebang requirement, the NFKC normalization for the
forbidden-phrase scan, and the provider-distinctness parsing mirror the
existing sibling verifiers — all clear design decisions well-motivated by
the existing codebase. The subprocess delegation to `verify-d6-gate.sh` is
cleanly specified: black-box call, one positional argument, propagate exit code.
P18's user-facing extension paragraph correctly limits provider-distinctness
enforcement to the engineering-family triad and explicitly exempts Product
verdicts, consistent with framework.md P3.

The three-mode-label vocabulary (framework lifecycle / outside-framework direct
implementation / product-recovery review) is introduced with symmetric rigor:
each mode gets its own prose definition in §4.1, its own verifier branch, and
its own template-level enforcement touch. This is well-designed.

**Implementability concern: the `--archive-log` branch.**
A Phase C author given this spec alone cannot implement the `--archive-log`
mode without guessing. The verifier pseudocode lists `--archive-log <path>` in
the arg parser with no unique branch — it shares `§validate-FL`, `§validate-OFW`,
or `§validate-PRR` based on `mode_label`. But the "archive log" artifact is
never defined: no artifact type, no frontmatter schema, no governing template
reference. The §4.6 body schema and halt conditions are specific to
Template-08 retros. The §4.7 schema is specific to Template-09 postmortems.
Whether an "archive log" uses the §4.6 YAML body schema, a stripped-down
variant, or an entirely different shape is unspecified. This is the single
largest implementability gap.

**Clarity: verifier's WARN vs FAIL distinction is underspecified.**
§7 states "WARN on adopter retros for one release" and "FAIL on the
framework-bundle's own retros." The verifier pseudocode shows a single
`--allow-warn` flag described as "transitional mode; default fails hard."
These two descriptions are inconsistent: if the default fails hard, then by
default adopter retros also fail, contradicting §7's claim of a WARN window
for adopters. The spec does not describe how the verifier detects whether it
is operating on a bundle retro versus an adopter retro (by path convention?
by a flag?). A Phase C author reading §7 and §4.9 together faces an
implementation decision the spec leaves unresolved.

**Test strategy coverage is good but has a gap.**
The seven fixtures provide meaningful coverage of the `framework lifecycle`
and `outside-framework direct implementation` branches. The `exit 2`
environment fixture (pyyaml missing) and the integration self-test against the
amendment's own retro are well-designed — the retro-tests-itself pattern is
particularly strong. The gap is the missing `product-recovery review` fixture
(covered in §1b above as should-fix).

---

## 4. UX review

Per the assignment: "This deliverable is framework-only and not user-facing —
do NOT include a Product-lens reviewer or any UX-section blocker about
user-facing flows." Accordingly, this section is scoped to operator/adopter
ergonomics of the framework changes.

**Operator ergonomics are good.** The `--allow-warn` flag provides a migration
window. The seven fixture files give adopters a copy-paste reference for the
new `## Lifecycle backing artifacts` section shape. The README verification
table row (§4.3) communicates the new verifier's scope to adopters in the
standard discovery location.

**One ergonomic rough edge:** The opt-in `lifecycle_mode:` manifest field has
a default of `framework lifecycle` (§4.5: "optional because the field has a
default of `framework lifecycle` for v1.4.1+ adopters"). But the mode label
is described as something the orchestrator declares in the dispatch preamble
(`**Mode:**` field in Template 02) and the tracker's first row — and the
manifest's `lifecycle_mode:` is an optional field. It is unclear whether
adopters must add `lifecycle_mode: framework lifecycle` to their manifests or
whether the absence of the field implies the default. The spec says "optional
because the field has a default" — but the verifier's `--manifest <path>`
cross-check logic and the §validate-FL product branch both reference
`manifest.user_facing`. If the verifier reads the manifest, it should also
read `manifest.lifecycle_mode` when present but skip (not hard-fail) when
absent. This is implied but not stated in the pseudocode. This is minor but
worth clarifying for adopters.

---

## 5. Issues found

### Blocking (Critical)

No blocking issues found that carry `direct-run` or `orchestrator-preflight`
evidence. The should-fix issues below are collectively significant but no
single finding constitutes a merge-blocking design flaw.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-01 | `--archive-log` artifact type undefined; Phase C author cannot implement this mode without guessing the input schema | §4.2 (playbook prose), §4.9 (arg parser line), §4.11 (fixture note), §11 (contract table row) | direct-run: confirmed no "archive log" artifact type in any existing template (`git grep -rn "archive.*log\|archive-log" frameworks/llm-dev-v1/templates/` returns zero hits outside doc-index invocations) | Invoke `verify-lifecycle-claim.sh --archive-log <path>` — a Phase C author cannot determine whether to use §4.6 YAML body schema, a simplified schema, or a new schema | Either (a) define the archive-log artifact shape with a frontmatter schema and a governing template reference in §4.9, or (b) remove `--archive-log` from this deliverable and track it as a later-patch addition when the artifact type is formally defined |
| P-02 | Missing `product-recovery review` fixture; §validate-PRR branch entirely uncovered by regression | §4.10 fixture table (7 fixtures listed, no PRR entry), §4.9 §validate-PRR branch | direct-run: `grep "product-recovery" frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md` confirms PRR is the third named mode label; the fixture table has no row for it | A defect in the PRR branch (always-PASS regex, wrong token pattern) passes all seven fixtures clean | Add an eighth fixture `lifecycle-claim-product-recovery.md` with a happy-path PRR retro that cites prior commit SHAs and includes the disclaimer; wire it into `verify-all.sh` with expected exit 0. Optionally add a ninth `lifecycle-claim-product-recovery-fail.md` (missing disclaimer) with exit 1 |
| P-03 | v1.4.1 `manifest_version` enum widening not specified; `verify-version-bump.sh` will FAIL at D.6 unless addressed | §7 "Breaking changes" (explicit claim that enum is unaffected), §5.2 Status: Closed, §9 Phase C MAY edit `manifest/deliverable-manifest.schema.yaml` | direct-run: `verify-version-bump.sh` parses CHANGELOG.md for the latest `## vX.Y.Z — Released ...` entry and asserts presence in schema enum; current enum ends at `"1.4.0"` (schema line 187); a v1.4.1 CHANGELOG entry without `"1.4.1"` in enum will fail this check | After Phase C adds a CHANGELOG `## v1.4.1 — Released TBD` row, `bash scripts/verify-all.sh` will fail `verify-version-bump.sh` unless `"1.4.1"` is added to the enum | Add explicit Phase C instruction to: (a) add `"1.4.1"` to the `manifest_version` enum in `manifest/deliverable-manifest.schema.yaml`, and (b) update the §7 "Breaking changes" note to acknowledge that enum widening IS required for any version bump per release discipline — even additive-only patches |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-04 | README verification table insertion point instruction references `verify-watch-item.sh` and `verify-self-review-caveat.sh` rows that do not exist in the README; instruction is partially unreachable | §4.3 step 2 ("between `verify-watch-item.sh` and `verify-self-review-caveat.sh` or at the end") | direct-run: `grep "verify-watch-item\|verify-self-review" frameworks/llm-dev-v1/README.md` returns zero hits; the README verification table ends at `verify-all.sh` | Phase C author reading §4.3 cannot find the named insertion rows; falls back to "at the end" | Change the insertion instruction to "at the end of the verification table, before `verify-all.sh`" — this is unambiguous and correct for the current README state |
| P-05 | WARN vs FAIL distinction for adopter vs bundle retros is underspecified; `--allow-warn` pseudocode description conflicts with §7 prose | §7 deprecation section ("default is FAIL on framework-bundle's own retros, WARN on adopter retros") vs §4.9 pseudocode ("default fails hard") | static-inspection: two descriptions of the default behavior cannot both be true simultaneously | N/A — design inconsistency | Clarify in §4.9 pseudocode: either (a) add a `--bundle-mode` flag that selects hard-FAIL regardless of `--allow-warn`, or (b) document that "default fails hard" applies globally and §7's WARN-for-adopters requires the adopter to explicitly pass `--allow-warn`. Remove the statement that the verifier distinguishes bundle vs adopter path automatically |

---

## 6. Reachability gaps (Rule-reachability audit, Template 03 v1.3+)

The spec introduces `verify-lifecycle-claim.sh` as a new validation-layer rule.
Per Template 03, a concrete input triggering each named rule must be citable,
or the rule is flagged as a reachability gap.

**Rule: `§validate-FL` — triggered when `mode_label: framework lifecycle`**
- Concrete trigger: `lifecycle-claim-happy-path.md` fixture with `mode_label:
  framework lifecycle` → all validation sub-steps run. Reachable.

**Rule: `§validate-FL` → hollow-value rejection**
- Concrete trigger: `lifecycle-claim-label-bypass.md` fixture with all path
  fields set to `TBD`. Reachable.

**Rule: `§validate-FL` → ≥3 distinct families check**
- Concrete trigger: `lifecycle-claim-label-bypass.md` (all TBD) would reach
  hollow-value rejection first. A fixture where paths resolve to valid files
  but all three `phase_b_family_verdicts[]` entries have the same `family:`
  frontmatter value is NOT present in the seven fixtures. There is no fixture
  that specifically exercises the "same-family triplet" failure described in
  §6 Phase D adversarial attack surface #1 ("fake verdict files with same-family
  triplets defeat the ≥3-distinct-families check"). This is a sub-branch
  reachability gap: the rule is present in the pseudocode but no fixture
  reaches it with DISTINCT-FAMILY-FAIL as the sole failure reason.
  Status: **Reachability gap** (minor — the rule is mechanically present, but
  unregressed at this granularity).

**Rule: `§validate-FL-product` — triggered when `user_facing: true`**
- Concrete trigger: `lifecycle-claim-user-facing.md` fixture. Reachable
  (happy path). `lifecycle-claim-missing-product-verdict.md` covers the
  failure path. Reachable.

**Rule: `§validate-OFW` — triggered when `mode_label: outside-framework direct implementation`**
- Concrete trigger: `lifecycle-claim-outside-framework.md` fixture. Reachable.

**Rule: `§validate-PRR` — triggered when `mode_label: product-recovery review`**
- No fixture triggers this branch. **Reachability gap** (matches P-02 above —
  should-fix).

**Rule: `§postmortem mode` — triggered by `--postmortem <path>` flag**
- No fixture triggers this branch. The verifier pseudocode includes
  `--postmortem <path>` as a separate arg-parser mode with its own validation
  sub-tree (parse `authoring_family`, assert provider-distinct attestation,
  check `governing_input` + path). No fixture in §4.10 exercises this branch.
  Status: **Reachability gap** (separate from P-02; the postmortem mode is
  entirely unregressed by the seven fixtures).

**Rule: `exit 2` (SKIP on missing pyyaml)**
- Concrete trigger: §6 environment fixture ("scrubbed PYTHONPATH"; not a
  markdown fixture but an environment-scrubbed invocation in `verify-all.sh`).
  Reachable, with the one caveat that this trigger is described in §6 test
  strategy but not wired into §4.10's fixture table — it is an environmental
  invocation, not a static fixture file. This is acceptable given the pattern
  mirrors existing `verify-family-dispatch.sh` skip behavior.

**Rule: NFKC-normalized forbidden-phrase scan**
- Concrete trigger for the Unicode-bypass case: §8 risk #4 describes a
  zero-width-space-injected forbidden phrase test. No fixture file is defined
  for this specific input. The R-24 Unicode-label fixture for the sibling
  verifier (`examples/r24-unicode-label-fixture.py`) exists but covers a
  different verifier. The spec requires NFKC normalization for the
  forbidden-phrase scanner but provides no regression for it. Status:
  **Reachability gap** (minor — Phase D adversarial is named as the trigger
  rather than a static fixture).

**Summary of reachability gaps:**
- PRR branch: no fixture (should-fix, matches P-02)
- `--postmortem` mode: no fixture (should-fix; not covered in P-02; distinct
  from PRR)
- ≥3-distinct-families FAIL case: no fixture that isolates this failure
  (minor)
- Unicode-normalized forbidden-phrase bypass: no fixture (minor)

---

## 7. Verdict

**Needs Fixes**

The spec is architecturally sound and the core design (P18 doctrine, three
canonical mode labels, §validate-FL with user-facing extension, Template 08/09
surgery, `verify-all.sh` wiring) is implementable from the spec as written.
The five §5 open questions are all closed. The §11 contract enumeration is
thorough and the §12 helper-divergence disclosure is well-done.

Three should-fix issues (P-01, P-02, P-03) prevent approval at this pass:

- **P-01** (`--archive-log` undefined): leaves a CLI flag that Phase C must
  implement from scratch without a schema or governing template. Either scope
  it out or define it completely.
- **P-02** (no PRR fixture + no postmortem-mode fixture): two entire verifier
  branches with zero regression coverage.
- **P-03** (`manifest_version` enum widening): a mechanical test
  (`verify-version-bump.sh`) will fail every bundle run post-Phase-C unless
  this is addressed. The fix is a one-line schema change + one-line §7
  amendment.

None of these require re-scoping the deliverable; all are fixable within the
A-r4 spec update cycle. The two minor issues (P-04 README instruction
unreachable, P-05 WARN/FAIL contradiction) can be addressed in the same pass.

---

## 8. Notes

**P18 user-facing extension is coherent and well-bounded.** The per-executed-board
rule (one Product verdict entry per user-facing Phase B board/round) is
correctly specified and matches the framework's actual artifact model after
the A-r3 fix-pass. The distinction between engineering-family provider-distinctness
(enforced) and Product-verdict provider-distinctness (not enforced, matching
Template 19's explicit permission) is clean.

**Self-attestation and transcript-evidence rules are well-designed.** The
provider-segment parsing (first hyphen-delimited segment) is the right
approach — mirrors P3's adversarial-family invariant and is consistent with
the existing dispatch-family verifier. The promotion gate deferral (§5.5) is
correctly scoped: the most critical half (template field + presence-check on
the postmortem itself) ships now; the mechanical Phase-0 promotion-gate is
the follow-on.

**The `--postmortem` reachability gap (noted in §6) is the most operationally
significant unreported gap** given that P18's self-attestation rule is the
entire motivation for Cluster C. A postmortem-mode fixture (equivalent in
priority to the PRR fixture) should be added alongside P-02. The fix is the
same: add a `lifecycle-claim-postmortem-self-attested.md` fixture with a
valid `authoring_family` + provider-distinct `non_author_attestations` entry
and expected exit 0; and a corresponding failure-mode fixture (same-provider
attestation, expected exit 1). These can be named separately from the
`lifecycle-claim-*.md` series since they use `--postmortem` not `--retro`.
