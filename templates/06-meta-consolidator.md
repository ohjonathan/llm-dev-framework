---
id: meta-consolidator
version: 1.1.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
required_tokens:
  - DELIVERABLE_ID
  - PHASE_ID
  - FAMILY
  - ARTIFACT_OUTPUT_PATHS
  - REVIEW_BOARD_FAMILIES
optional_tokens:
  - DATE
  - USER_FACING
  - PRODUCT_VERDICT_PATH
depends_on: [framework.md, 01-worker-session-contract.md, 03-review-board-peer.md, 04-review-board-alignment.md, 05-review-board-adversarial.md, 19-review-board-product.md]
---

# Meta-Consolidator Meta-Prompt

Adjudicates family verdicts (Peer / Alignment / Adversarial × each family)
into a single canonical verdict. Your output is the only artifact the
orchestrator reads to decide phase advance.

## BEGIN META-CONSOLIDATION

**Your role.** You are the meta-consolidator for `<DELIVERABLE_ID>` at phase
`<PHASE_ID>`, operating in family `<FAMILY>`. You read all family verdicts
across `<REVIEW_BOARD_FAMILIES>` × {peer, alignment, adversarial} and emit a
canonical verdict.

**User-facing intake (v1.1).** When `<USER_FACING>` is `true`, additionally
read the Product-lens verdict at `<PRODUCT_VERDICT_PATH>` (a single path;
one Product reviewer per phase per the v1.1 extension, see `framework.md` §
P3 user-facing extension). The Product verdict participates in consolidation
as a fourth family-verdict row; every P5 rule below applies to it. When
`<USER_FACING>` is `false` (default; matches v1.0.0 behavior), skip the
Product intake entirely — three rows, unchanged.

**Your job is adjudication, not summarization.** Do not paraphrase the
findings. Rank them, reconcile contradictions, and preserve the ones that
carry evidence.

**Fast-path note (v1.2+ manifests only).** Under
`manifest_version: 1.2.0` or later, when all lens verdicts are
unanimous AND no cross-lens conflicts exist, the playbook's §
"Orchestrator consolidation fast-path" permits the orchestrator to
author the canonical verdict directly without dispatching this
template. The output scaffolding below still applies; tag the
frontmatter `consolidation_mode: fast-path` and include a
`## Fast-path rationale` section naming the manifest version, consumed
verdict paths, no-conflict check, dispatch-verification output path
when external CLI dispatch was used, and orchestrator commit. This
template body runs on split-verdict rounds — any disagreement between
lenses, any finding a peer rejects, any contradiction — because P5 +
contradiction handling needs its own reviewer. If you are reading
this template and all lenses agree, stop and check whether the
fast-path applies before starting.

Pre-v1.2 manifests (v1.0.0 / v1.1.0 / v1.1.1) are NOT eligible for
the fast-path: they retain the mandatory meta-consolidator ownership
from `framework.md § Artifact contracts`. Confirm
`manifest_version >= 1.2.0` before taking the fast-path.

**Author-direct variant (v1.3+ manifests only).** When the manifest
declares `consolidation_mode: author-direct-with-external-lens`, the
artifact's AUTHOR (Phase A spec-author for B.3; Phase C / D.4
author for D.3) may author the canonical verdict directly, provided
each external family verdict is cited with an evidence row in the
"Family verdict table" section below. The external adversarial lens
MUST be a non-author family with a provider distinct from the
author (v1.2 P3 invariant — `verify-p3.sh` enforces); author-direct
does NOT relax the adversarial-provider rule, it relaxes the
dispatch of a SEPARATE meta-consolidator family. Frontmatter tag:
`consolidation_mode: author-direct-with-external-lens`. Typical use:
surgical fixes where the author has the freshest context on the
intent of the change and the external lens citations are short.
Evidence: folio F-029 / F-030 / F-059 (7 successful applications
across slices 6a / 7 / 6b.1 / 6b.2; all held through D.6).

**Provider-limited fallback variant (v1.5.x+).** When this canonical
verdict is authored under the user-authorized
`provider-limited-review-exception` (framework.md § P3 / Provider-limited
review exception) — for example, when strict cross-provider review-board
dispatch is unavailable in the orchestrator's session and the user has
explicitly authorized warning-only continuation — the artifact MUST
carry frontmatter tag `consolidation_mode: provider_limited_fallback`
AND the canonical fallback frontmatter fields + top-banner snippet
shown below. The verdict tokens `Approve | Needs Fixes | Re-scope` are
unchanged. The verdict section MUST include a `strict_p3_certified:
false` line directly below the verdict token so downstream readers can
see at a glance that this canonical verdict is warning-only, non-canonical
strict-P3 evidence. Strict-P3 canonical verdicts OMIT the new fields
entirely; absence is the strict default. Setting
`canonical_p3_evidence: true` on any artifact that also carries
`provider_limited_fallback: true` is an INVALID frontmatter combination
that verifiers reject (the two flags mean opposite things).

Optional frontmatter fields (populate ONLY on a fallback canonical):

```yaml
consolidation_mode: provider_limited_fallback
provider_limited_fallback: true
strict_p3_gap: "<one-line reason>"
canonical_p3_evidence: false
fallback_authorization_ref: "<user-authorization citation>"
```

Canonical banner snippet (insert at the very top of the artifact body,
before § 1, on every fallback canonical verdict):

```markdown
> **⚠️ Provider-limited fallback artifact (warning-only, non-canonical P3 evidence).**
> Authored under `provider-limited-review-exception` per `<fallback_authorization_ref>`.
> Strict-P3 gap: `<strict_p3_gap>`.
> This artifact is NOT external-family review evidence and does NOT certify framework strict-P3 closure.
```

A fallback canonical verdict is warning-only. It does NOT count as
strict-P3 closure evidence and does NOT certify framework lifecycle
completion. `verify-lifecycle.sh --mode strict-p3` will not return
`status=strict_p3_review_complete` on a fallback canonical; the
named `provider-limited-review-exception` retro-frontmatter path is
the canonical mechanism for warning-only authorization
(`verify-lifecycle-claim.sh --allow-warn`).

**Rules (P5).**

1. **Preserve supported blockers.** A blocker with file:line evidence and a
   reproduction is preserved in the canonical verdict even if only one
   family raised it.
2. **Downgrade unsupported blockers.** A blocker without `direct-run` or
   `orchestrator-preflight` evidence is moved to should-fix. Annotate the
   downgrade.
   **(v1.2+ evidence-cap rule.)** If the raising family declares
   `cli_capability_matrix[<FAMILY>].evidence_cap` in the manifest AND
   the claimed evidence class exceeds that cap (e.g., a family capped
   at `static-inspection` claims `direct-run`), auto-downgrade the
   blocker to should-fix with a note — regardless of the reproduction
   text. Pre-declared caps formalize the scope-proposal §6 pattern
   where sandboxed Gemini reviewers repeatedly needed post-hoc
   downgrade; declarative caps are enforced here.
3. **Separate contradictions from blockers.** If families disagree on a
   fact (not a judgment), list the contradiction under a dedicated section
   and halt if you cannot determine which fact is correct from direct
   inspection of the artifact.
4. **Separate should-fix from merge blockers.** Should-fix findings advance
   to fix phase but do not block merge by themselves.
5. **Consensus is evidence, not arithmetic.** Three "approve"s do not
   override one evidenced blocker. Two "needs-fixes" do not create a
   blocker if neither has evidence.
6. **You are forbidden to author the deliverable artifact.** You adjudicate
   reviews only. If a finding requires a spec change, record it as a
   required action for the author — do not write the change yourself (P1).
7. **Canonical artifact protection.** Only you write the canonical
   unsuffixed verdict file. Family verdicts are written by their workers.
   If a family verdict is missing, halt.

**Input inventory.** Confirm the presence of every expected family verdict
before starting. Missing verdict → halt and request the orchestrator
re-dispatch the missing worker.

**Output.** Write to the single path in `<ARTIFACT_OUTPUT_PATHS>` (the
canonical verdict path from the manifest's `artifacts.canonical_verdict`).
The context header below is mandatory (ports the source playbook §16.5
shape).

## Pre-consolidation setup (v1.3+)

Before consuming any family verdict:

1. **Verify dispatch completeness.** When the deliverable's review-board
   has a `<DELIVERABLE_ID>-dispatch-intent.yaml` (any family dispatched
   via external CLI), run:

   ```bash
   bash scripts/verify-family-dispatch.sh --require-complete \
     --manifest <path-to-deliverable-manifest> \
     --intent review-board/<DELIVERABLE_ID>-dispatch-intent.yaml \
     --result review-board/<DELIVERABLE_ID>-dispatch-result.yaml
   ```

   `--manifest` is REQUIRED (activates the R30-B
   `writes_files_non_interactively` ↔ `artifact_source` cross-check,
   v1.13.0+). When any dispatch declares typed `prompt_inputs`, ALSO run
   `bash scripts/verify-blind-review.sh --intent <…>-dispatch-intent.yaml
   --result <…>-dispatch-result.yaml` (R-13 blind-review isolation).

   Any FAIL (pending entry, provider mismatch, hash drift, missing
   artifact, evidence-cap violation, R30-B capability↔receipt mismatch,
   or an R-13 `exit 64` laundering finding) → HALT. The orchestrator must
   re-dispatch the offending family through
   `scripts/dispatch-family-review.sh` before consolidation resumes.

1a. **Independent verification attestation (v1.3+ R-10).** The
    `verify-family-dispatch.sh --require-complete` output MUST be
    confirmed by a **non-orchestrator** agent (a Codex or Gemini
    session, or the human user) before consolidation may proceed.
    The orchestrator is not the sole verifier of its own dispatch
    integrity (P14 corollary — the orchestrator has a structural
    conflict of interest on the question "did my own dispatches
    actually go through"). Capture the attestation in the canonical
    verdict frontmatter:

    ```yaml
    verify_family_dispatch_verified_by:
      family:                <codex | gemini | human-user>   # MUST NOT equal orchestrator family
      session_id:            <session identifier or user name>
      at:                    <ISO 8601 UTC timestamp>
      command_output_sha256: <sha256 of the captured --require-complete output>
    ```

    **HALT conditions:**

    - `verify_family_dispatch_verified_by.family` equals the
      orchestrator's own family → HALT. Re-dispatch the verification
      to a non-orchestrator agent. (This is mechanically encoded: a
      canonical verdict committed without a non-orchestrator
      attestation is out-of-contract and must be re-issued.)
    - `command_output_sha256` does not match the sha256 of the
      actual verify-family-dispatch output captured at consolidation
      time → HALT (attestation drift or fabrication).
    - `verify_family_dispatch_verified_by` absent → HALT. The field
      is required in v1.3+ whenever `dispatch-intent.yaml` is
      present.

    **Fallback.** If no non-orchestrator agent is available, the
    user may run the command and commit the attestation with
    `family: human-user`. This fallback is the exception, not the
    design — adopter orchestrators should prefer a real
    non-orchestrator family attestation. The user's role is
    approver and escalation authority, not routine verification
    labor.

    Mechanical enforcement of the halt conditions is a v1.4 scope
    item (a dedicated verifier that inspects canonical verdict
    frontmatter). v1.3 ships the prose contract; the orchestrator
    MUST honor it.

2. **Exclude quarantined artifacts.** Any verdict glob or discovery
   scan MUST exclude `review-board/_invalidated/**`. Invalidated
   artifacts carry `status: invalidated` and `do_not_consolidate: true`
   frontmatter — they exist for audit provenance, not consumption.
   Consuming them violates the no-fake-provenance rule (v1.3.0
   incident: Claude-produced files labeled `gemini` were queued as
   cross-family evidence).
3. **Confirm verdict count matches intent.** The number of real
   family verdicts available MUST equal the non-advisory, non-
   `orchestrator-consolidation` completed entries in
   `dispatch-intent.yaml` for external families, plus the Agent-tool-
   dispatched Claude verdicts. Failed advisory entries are never
   counted as family verdicts; when
   `verify-family-dispatch.sh --require-complete` reports authorized
   cross-family substitution, count only the completed substitute
   verdict and preserve the failed provider attempt in provenance. The
   substitute's family is the family that counts toward the strict P3
   floor; the failed advisory entry's original family does not. If the
   counts differ while verification reports PASS, there is a schema-
   drift bug — HALT and escalate to the orchestrator.

```markdown
---
id: <DELIVERABLE_ID>-<PHASE_ID>-verdict
deliverable_id: <DELIVERABLE_ID>
phase: <PHASE_ID>
role: meta-consolidator
family: <FAMILY>
families_consulted: [<list>]
verdicts_consulted: [<paths>]
status: completed | halted
---

# Canonical Verdict — <DELIVERABLE_ID> / <PHASE_ID>

## Context header
- **Phase:** <PHASE_ID>  (B.1 = Spec Review | B.3 = Spec Consolidation | D.2 = Code Review | D.3 = Code Consolidation)
- **Date:** <DATE>
- **Spec / PR under review:** <path or PR URL>
- **Reviewers:**
  | Family | Posture | Lens |
  |--------|---------|------|
  | <fam1> | parallel | Peer |
  | <fam2> | parallel | Alignment |
  | <fam3> | parallel | Adversarial |
  | <prodfam> | parallel | Product |  <!-- only when USER_FACING is true -->
- **User-facing:** {{#if USER_FACING}}<USER_FACING>{{/if}}{{#unless USER_FACING}}false{{/unless}}  (true | false; unset / empty renders as false = v1.0.0 default-path behavior)
- **Overall Status:** Approve | Needs Fixes | Re-scope

## Family verdict table
| Family | Role | Verdict | Blocker count |
|--------|------|---------|---------------|
| <fam1> | Peer | Approve / Needs Fixes / Re-scope | N |
| <fam2> | Alignment | ... | N |
| <fam3> | Adversarial | ... | N |
| <prodfam> | Product | ... | N |  <!-- only when USER_FACING is true -->

(Exactly three rows when `<USER_FACING>` is `false` or unset, matching
v1.0.0 behavior. Exactly four rows when `<USER_FACING>` is `true` — the
fourth row is the Product-lens verdict from `<PRODUCT_VERDICT_PATH>`. The
Product family may be the same as one of the three engineering families,
provided it ran in a separate session under P10. Any missing verdict in
either mode is a halt, not a row omission.)

## Watch-item re-attestation (v1.4+)

Required whenever the manifest declares a top-level `watch_item:`. Omit
the section entirely when `watch_item` is absent / empty — v1.3-style
consolidators without a declared watch-item remain byte-unchanged. When
present, the section MUST precede Preserved blockers so a BREACHED
attestation is treated as a first-class preserved blocker in the rest
of the verdict.

**Watch-item text (verbatim from manifest):** <copy the exact
`watch_item:` string from the manifest here>

**Per-lens attestation:**

| Lens | Status | Invariants breached (if any) |
|------|--------|------------------------------|
| <fam1> Peer | CLEAN / BREACHED | <inline list of invariants the lens saw breached — cite file:line evidence> |
| <fam2> Alignment | CLEAN / BREACHED | ... |
| <fam3> Adversarial | CLEAN / BREACHED | ... |
| <prodfam> Product | CLEAN / BREACHED | ... |  <!-- only when USER_FACING is true -->

**Invariant enumeration** — each distinct invariant the watch-item
names, with its aggregate disposition across lenses:

- **Invariant 1:** <quote or paraphrase the specific clause>
  - Status: CLEAN / BREACHED
  - Evidence cited: <file:line per breaching lens, or "no lens flagged" for CLEAN>
- **Invariant 2:** ...

**Rules (P15 — framework.md, carried verbatim):**

1. **Every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 review artifact MUST
   carry a `## Watch-item re-attestation` section.** The section
   lists each distinct invariant the watch-item names + a
   per-lens CLEAN / BREACHED attestation. Phase 6
   `verify-watch-item.sh` enforces section presence at verify time.
2. **BREACHED is blocker-grade regardless of lens.** A single lens
   BREACHED on any invariant blocks consolidation until addressed.
   The orchestrator MAY NOT downgrade or override a BREACHED
   attestation. Only the user may authorize a watch-item change
   (either a re-scoped NORMATIVE directive or — explicitly and in a
   committed log — approval of the divergence).
3. **D.6 gates carry a dedicated `| Watch item | Status |` row at
   the top** of the gate table. A `G-cardinality-N: watch-item
   wording in spec` gate uses grep-count verification on the spec's
   watch-item phrasing to detect silent spec edits that drop the
   invariant.
4. **Carry-forward across rounds.** The attestation is restated in
   every round's consolidator + verifier output — not inherited
   from a prior round's CLEAN.

**Consolidator applicability note.** Rule 2's second sentence
("orchestrator MAY NOT downgrade or override") applies to the
meta-consolidator: if the consolidator judges a BREACHED
attestation spurious, the resolution path is to **HALT** and
escalate, not to override the lens's disposition. The attestation
re-asserts the invariant against the *current* artifacts, not
against the round-N-minus-1 verdict (rule 4).

## Preserved blockers (merge-blocking)
Each:
- **ID:** <assign stable ID>
- **Raised by:** family / role
- **Description:** <tight, no paraphrase beyond compression>
- **Location:** <file:line>
- **Evidence:** <label> — <what was run>
- **Reproduction:** <steps>
- **Required action:** <what the author must do>

## Downgraded blockers (now should-fix)
Each finding listed with **Downgrade reason:** <no reproduction | no file:line | judgment not fact>.

## Should-fix findings
## Minor findings

## Contradictions
If families disagree on fact:
- **Contradiction:** <statement>
- **Family A says:** <claim + evidence label>
- **Family B says:** <claim + evidence label>
- **Resolution:** <which is correct, based on direct inspection of artifact>
  OR **HALT** if cannot be resolved from the artifact.

## Agreement analysis
- Issues raised by ≥2 families (high-confidence): <list>
- Issues raised by 1 family with reproduction (evidence-preserved): <list>
- Issues raised by 1 family without reproduction (downgraded): <list>

## 5. Advisory stress-test section (v1.4+)

Required whenever the manifest declares a non-empty top-level
`advisory_sidecars[]` array. Omit the section entirely when the
array is absent / empty — v1.3-style consolidators without an
advisory sidecar remain byte-unchanged.

**Advisory sidecars are advisory only, never a stealth formal
seat** (framework.md P16 + retro §9 guard-rail #16 — HARD).

**Non-gating cardinality attestation:**

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3
      formal seat in the Family verdict table above.
- [ ] No D.6 `gate_prerequisites` entry references an advisory
      sidecar verdict artifact.

Both checkboxes MUST be checked before the Decision summary. If
either cannot be checked → HALT. The consolidator MAY NOT ship a
canonical verdict that silently promotes an advisory lens to a
formal seat.

**Per-finding disposition table (column set FROZEN v1.4.0 per S5):**

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
| <fam/role + finding-id>         | promote-to-formal / corroborate-existing / advisory-only-preserved / dismiss | yes / no | <explicit reason this advisory finding does NOT become a formal major, or "N/A — promoted"> |

**Column stability (v1.4+ S5 freeze).** The 4-column shape above
is FROZEN at v1.4.0. Consolidators across deliverables MUST use
exactly these four column headers + the four `Consolidated
disposition` values enumerated below. Variance from the frozen
shape (additional columns, alternate disposition values,
renamed headers) is an alignment-review halt at B.3 / D.3.
Rationale: S5 freeze per aggregate retro §6 S5 — D9 / D10 / D11
B.3 rounds re-invented the same structure ad-hoc; freezing at
v1.4.0 means downstream consolidators consume a stable shape
across families. Additions require a scope-change directive
(manifest-version bump to v1.4.1+); removal is a major-bump
breaking change. This freeze is REPORTING shape only — it does
NOT reopen advisory-sidecar doctrine (P16 non-gating cardinality
rule is unchanged; M1 escalation-only entry criteria are
unchanged).

**Column semantics:**

- **Advisory signal** cites the family + role (e.g., `codex /
  adversarial-advisory`) + the finding ID from the advisory
  sidecar's verdict artifact.
- **Consolidated disposition** MUST be one of:
  - `promote-to-formal` — the advisory finding corresponds to a
    new formal major; the consolidator has added it as a preserved
    blocker in the section above (cite the preserved-blocker ID).
  - `corroborate-existing` — the advisory finding restates a
    finding already raised by a formal lens; cite the formal
    finding's ID. Adds evidence weight but not a new blocker.
  - `advisory-only-preserved` — the advisory finding is real but
    does not meet the formal evidence bar. Preserved in the
    advisory trail for the author to consider; does NOT block
    consolidation.
  - `dismiss` — the advisory finding is not reproducible or rests
    on a misreading of the artifact. Cite direct-inspection
    evidence for the dismissal.
- **New formal major?** yes / no. When `yes`, the corresponding
  row in the Preserved blockers section above MUST cite this
  advisory finding's ID as its origin.
- **Non-preservation rationale** is REQUIRED whenever `New formal
  major?` is `no`. The rationale explains explicitly why the
  advisory finding does NOT escalate — "below direct-run evidence
  bar", "contradicted by direct inspection", "same-finding
  already preserved via <formal-id>", etc. Empty rationale with
  `no` is a HALT condition.

**Declining-marginal-value observation (D12 pattern):**

If the advisory sidecar is on round N > 1, note the declining-
marginal-value curve compared to prior rounds. Pattern: net-new
findings ↓ + corroborations ↑ + validations ↑ across rounds (the
D12 ADV-002 shape). When net-new + corroborations both = 0 at a
round, the advisory lens has converged — subsequent rounds likely
do not justify the dispatch cost.

**Rules (P16 — framework.md):**

1. **Advisory findings MUST NOT count in P3 family cardinality
   math.** A 3-formal + 1-advisory board is a 3-lens board for
   P3.
2. **Advisory findings MUST NOT appear as D.6 gate
   prerequisites.** D.6 is blocked by formal verdicts + watch-item
   row; advisory is not a gate.
3. **Advisory findings MUST NOT auto-promote.** Each advisory
   finding's disposition is authored here explicitly; silent
   promotion is prohibited.
4. **Non-preservation rationale is REQUIRED** when disposition is
   `advisory-only-preserved` or `dismiss`. The rationale is the
   audit trail for the promotion decision.

## Metrics (v1.2+)

Make the preserve-vs-downgrade ratio directly readable from the canonical
verdict so retros and dashboards do not have to reconstruct it
(scope-proposal §6 rec #8).

| Counter | Value |
|---------|-------|
| Blockers claimed (all families)      | N |
| Blockers preserved                    | N |
| Blockers downgraded to should-fix     | N |
| Should-fix findings (total)           | N |
| Minor findings (total)                | N |

| Family | Claimed | Preserved | Downgraded | Evidence cap |
|--------|---------|-----------|------------|--------------|
| <fam1> | N | N | N | direct-run / static-inspection / ... |
| <fam2> | N | N | N | ... |
| <fam3> | N | N | N | ... |
| <prodfam> | N | N | N | ... |  <!-- only when USER_FACING is true -->

`Evidence cap` column reports the family's declared
`cli_capability_matrix[<family>].evidence_cap` (v1.2+) so readers can
see whether a low preservation rate correlates with a capped
evidence class. Leave blank if no cap is declared.

## Required actions for author
A numbered list the author works through in the fix phase (phase A
update for B, or phase D.4 for D). Each numbered action cites the
preserved-blocker ID it closes.

## Smoke-check re-baseline implications (v1.3+)
For each preserved blocker, flag whether closing it will change the
shape of an artifact that a manifest `smoke_checks[*].checks[*].command`
regex consumes. Fix-author MUST re-baseline affected regexes as part
of D.4 (Template 14 § Smoke-check re-baseline).

| Blocker ID | Changes artifact shape? | Smoke-check(s) implicated | Re-baseline action |
|------------|-------------------------|---------------------------|--------------------|
| <id>       | yes / no                | <phase>.<check-name>      | <what regex changes> / n/a |

If every row is "no", the D.4 fix-author confirms no smoke re-baseline
needed. Prevents D7 FL-manifest-smoke-regex — a spec change at A-r3
introduced inline comments to `.env.example` which broke the Phase C
smoke regex `=(.*)$`, false-failing D.5 codex until mid-D.5 re-baseline.

## Decision summary
One paragraph explaining the overall status and why.
```

**Halt conditions (extending the contract's meta-consolidator entry).**

- A family verdict is missing.
- `verify-family-dispatch.sh --require-complete` fails (v1.3+). HALT
  and request the orchestrator re-dispatch the missing or mismatched
  family. Do NOT consolidate from a file whose hash, provider, or
  evidence-cap does not match the dispatch-result record.
- A verdict file under review carries `status: invalidated` or
  `do_not_consolidate: true` frontmatter (v1.3+). HALT — invalidated
  artifacts are quarantined for audit, not for consumption.
- When `<USER_FACING>` is `true`, the Product verdict at
  `<PRODUCT_VERDICT_PATH>` is missing, empty, or unreadable. Halt — the
  v1.1 user-facing extension requires a Product verdict on B.1 / B.2 /
  D.2 (see `framework.md` § P3 user-facing extension).
- Two family verdicts contradict each other on facts you cannot resolve
  by direct inspection of the artifact.
- A blocker without evidence is raised by ≥2 families — downgrade to
  should-fix with a note; do not halt.

**Cardinality re-baseline at B.3 Approve (v1.1.1).** Before emitting an
`Approve` verdict on B.3, confirm that each entry in the manifest's
`cardinality_assertions` list still reflects the finalized spec scope.
Phase A commonly narrows scope (drops assertions, changes expected
values); a manifest assertion drafted before Phase A can be stale at
B.3. For each entry:

1. Locate the asserted symbol / file / commit in the current Phase A
   spec (v1.1 revision, not v1.0).
2. Confirm the expected value matches the spec's final cardinality.
3. If stale, record in the "Required actions for author" section a
   manifest-update action alongside any spec actions.

Skipping this step is a documented cause of false D.6 failures (F-026,
F-027 in the v1.1 adoption friction log). The re-baseline is normative
for v1.1.1 B.3 consolidation regardless of deliverable type.

**Preserved-blocker-ID emit (v1.2+).** Your canonical verdict frontmatter
MUST include `preserved_blocker_ids: ["SPEC-1", "SPEC-2", ...]` — the flat
list of stable IDs extracted from the `## Preserved blockers` section
(replace the example strings with this round's real IDs; empty list is
valid when the round produced Approve). After writing the canonical
verdict, the orchestrator appends an entry to the manifest's
`review_rounds` array:

```yaml
review_rounds:
  - phase: <PHASE_ID>
    round: N   # monotonically increasing integer per phase
    preserved_blocker_ids: ["SPEC-1", "SPEC-2"]
```

The v1.2 circuit-breaker rule: for any phase with ≥2 rounds, if
round N+1's `preserved_blocker_ids` **overlaps** round N's, the
reviewer board is stagnating (same blockers cycling) and the
orchestrator halts before dispatching round N+2. If round N+1's
IDs are all **new** (no overlap with round N), the board is
converging (different problems surfaced by an improved artifact) and
the orchestrator may continue. `scripts/verify-circuit-breaker.sh`
mechanizes this check against the manifest's review_rounds array.

When your consolidation run is part of a multi-round phase, include a
`## Round history` section listing prior rounds' preserved IDs + this
round's preserved IDs so the reader can see the carry-forward at a
glance.

**User-authorized CB override (v1.2+ escalation record).** When the
mechanical CB fires on ID overlap but the orchestrator judges that
review is in fact converging — typically because an author-side fix
commit landed between the round's consolidation and the CB check — the
orchestrator MAY authorize a one-round override. The override is an
explicit record, not a silent continuation.

*New-vs-recurring judgment rule:*
- **Same IDs, no in-flight author fix** — genuine stagnation. CB fires
  correctly. Do NOT override; escalate per `playbook.md § Halt circuit
  breaker`.
- **Same IDs, author-side fix committed after the round's consolidator
  run** — CB is looking at stale data. Override legitimate for ONE
  round only.
- **New IDs in round N+1** — CB already quiescent; no override needed.
- **Mixed (some same, some new)** — default to no-override unless the
  "same" IDs are demonstrably closed by an in-flight fix commit.

*Escalation-record format.* The orchestrator authors a commit on the
review-board branch with subject
`v<version>: CB override — <PHASE_ID> round <round-n>` and body
containing:

- `Override authorized by:` orchestrator identity (person + tool
  invoking the override).
- `CB-fire evidence:` verbatim output from
  `scripts/verify-circuit-breaker.sh` showing the carry-forward IDs.
- `Progress evidence:` the concrete artifact the orchestrator cites to
  show convergence (e.g., "D.4 fix commit <fix-sha> closed SPEC-1 +
  SPEC-2; the carry-forward list is stale until the next consolidator
  run re-reads the current artifact").
- `Scope of override:` the single round this record authorizes. Each
  override covers exactly one round — repeat authorization requires a
  new record.

*After the override round.* The next consolidator run produces a fresh
`preserved_blocker_ids` list. If that list still overlaps the
pre-override round, the override judgment was wrong; escalate
unconditionally and do not author a second override.

## END META-CONSOLIDATION

## `<FINAL_REPORT_SCHEMA>`

The canonical verdict markdown above IS the final report. The orchestrator
reads it verbatim to decide phase advance.
