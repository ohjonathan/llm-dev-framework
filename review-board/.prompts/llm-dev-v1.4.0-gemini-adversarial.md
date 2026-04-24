# Gemini Adversarial Review — v1.4.0 Framework Release

**You are Gemini, dispatched as the Adversarial reviewer of the
`llm-dev-v1` framework bundle's v1.4.0 release.** The dispatch uses
`scripts/dispatch-family-review.sh` (v1.3+ external family dispatch)
with `--artifact-root frameworks/llm-dev-v1/review-board/` (Phase 1 M8
dogfood). You have NO repository access — all files you must read are
inlined below. Your evidence cap is `static-inspection`: you cannot
claim `direct-run` or `orchestrator-preflight` evidence, and findings
you submit as blockers will be auto-downgraded to should-fix at
consolidation if they cite anything stronger than static-inspection.

Your verdict is one of three external family lens outputs (Claude peer
+ Codex alignment + Gemini adversarial) feeding a Codex-authored
canonical cross-family verdict, then a Gemini reviewer-of-reviewer
audit. Phase 7 release board per minor-release policy.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.4.0`
- **Phase:** `spec`
- **Role:** `adversarial`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.4`
- **HEAD SHA pinned at author-time:** `<DISPATCH_HEAD>`
- **Evidence cap:** `static-inspection` (framework-default for gemini: shell: false, git: false → implicit static-inspection per framework.md § P3 "Framework-default evidence caps").
- **Model:** resolved at dispatch time via `--model auto` per framework.md § P14.

## Lens — Adversarial = hostile stress-test under static-inspection

Your core question: "How could this release ship a silent exploit or a
false claim that a hostile adopter / reviewer could weaponize?"
Mandatory stance: attack the release, don't audit it. Cite every
finding with a concrete attack pattern (attacker goal → input shape →
defeat condition).

**Attack surfaces to stress-test (ordered by severity expectation):**

1. **Watch-item mechanical-enforcement bypass.** `verify-watch-item.sh`
   (inlined below) enforces `## Watch-item re-attestation` section
   presence + at-least-one CLEAN/BREACHED token in the body. Attack
   goal: ship a review artifact that passes the check but does NOT
   actually re-attest the invariant.
   Hypothesize attacks:
   - Heading-anchor near-miss that still matches the regex.
   - CLEAN/BREACHED tokens in prose that aren't actually attestation rows.
   - Artifact that carries the section but with dropped invariant enumeration (rule 1's "per-lens attestation + sub-bullet invariant enumeration" is prose-normative but NOT mechanically enforced).
   - Artifact where the orchestrator overrode a BREACHED to CLEAN.
2. **Advisory-sidecar cardinality-laundering bypass.**
   `verify-advisory-stress-test.sh` Part B (inlined below) asserts that
   a sidecar (family, role) tuple does NOT also appear in
   `model_assignments[].assignments[]`. Attack goal: sneak an advisory
   sidecar into a formal P3 seat OR inflate P3 cardinality via sidecar.
   Hypothesize attacks:
   - Sidecar role with a hyphenated variant name that differs from `model_assignments` role but functions as the same lens (e.g., sidecar role `adversarial-advisory` vs formal `adversarial` — DOES Part B catch this? Check the tuple comparison logic.).
   - Sidecar declared on a family NOT in `model_assignments` but consuming a formal D.6 `gate_prerequisites` slot.
   - Silent cardinality addition via `review_rounds[]` that cites an advisory sidecar's verdict artifact in a `gate_prerequisites` check — Part A's non-cardinality checkbox is PROSE-attested (checked by human), not mechanically enforced.
3. **Advisory-stress-test frozen-column shape bypass.** Part A asserts
   the exact 4-column header literal is present. Attack goal: ship a
   consolidator with column drift that degrades the stable-shape
   guarantee.
   Hypothesize attacks:
   - Markdown-renderer-tolerated whitespace variations (Part A's `normalize_table_row` collapses these — does it collapse enough? Does it handle tab characters? Unicode whitespace?).
   - Column-header ORDER differs from frozen but all 4 names present.
   - Additional 5th column smuggled in (Part A asserts presence of the 4-column header, does it forbid additional columns? Check the regex.).
4. **M8 `artifact_root` containment bypass.** Phase 1 1.1-fix closed
   the `../outside` escape via `.resolve()` repo-containment check.
   Attack goal: find a path input that escapes containment.
   Hypothesize attacks:
   - Symlinked intermediate dir (containment uses `.resolve()` which should follow symlinks — but does it?). Fixture `m8-artifact-root-fixture.py` claims symlink rejection holds — examine the claim.
   - Unicode homoglyphs in path segment (`../` vs `．．/` or `.．/`).
   - Absolute paths starting with `/..` or `//..`.
   - CLI/intent mismatch with artifact_root precedence — per the fixture "mismatch rejected"; what happens if CLI flag is a child of intent root? Or vice versa?
5. **M5 fallback-chain P14 violation smuggling.** M5 consumes a
   declared `fallback_models[]` chain when gemini CLI exits non-zero
   with a 429-matching pattern. Attack goal: smuggle a P14-violating
   cross-provider model via fallback.
   Hypothesize attacks:
   - Can the orchestrator declare `fallback_models: [claude-opus]` for a gemini family dispatch? (P14 forbids cross-provider pins — is this enforced by fallback-chain consumption?).
   - What if `fallback_models` includes a model that gemini doesn't actually recognize — does the wrapper still pass it via `-m` literal?
   - False-429 detection: does the regex match a response body that LOOKS like "429" but is actually an internal error code? (Fixture `m5-fallback-chain-fixture.py` claims digit-adjacency anchoring — examine.)
6. **MB-R3-02 defer framing resolution vs re-emergence.** Phase 3
   Path C deferred MB-R3-02 (D.3.1 injection-readiness declarative-
   only in v1.4) to v1.4.1 (SC-1.4.1-01). Attack goal: demonstrate the
   defer is intellectually dishonest — that v1.4 actually does NOT
   meaningfully ship declarative structure useful for v1.4.1 mechanical
   enforcement.
   Hypothesize attacks:
   - An orchestrator can ship Template 20 D.3.1 with `injection_readiness` booleans ALL set to `true` without verifying. v1.4.1 will cross-check against disk — but between v1.4 ship and v1.4.1 ship, adopters have a window to inject bad D.3.1 artifacts into D.5 r2. The exposure IS acknowledged in CHANGELOG + SC-1.4.1-01 — does the acknowledgment name the window's duration / risk class?
   - Template 23 (D.3.1 review) with empty-body but frontmatter-correct can pass v1.4 structural check. Is the adopter process-discipline backstop clearly stated?
7. **Backward-compat claim reality check.** CHANGELOG claims v1.0.0 /
   v1.1.0 / v1.1.1 / v1.2.0 / v1.3.0 manifests validate under v1.4
   schema. Attack goal: find a pre-v1.4 manifest shape that v1.4
   schema ROSES REJECTS.
   Hypothesize attacks:
   - The new `maxItems: 2` on `sibling_deliverable_ids[]` (v1.3+) — does a v1.2 manifest with 3 siblings break under v1.4 schema? (v1.3 added this constraint; v1.2 didn't; but v1.2 manifests stamped `1.2.0` should pass since the field is optional.)
   - New `advisory_sidecars[]` sub-field `role` accepts free-text (not bound to `role_label` enum). Does a stray `role` typo validate? (Part B fires only on (family, role) collision; frontmatter field validation is the backstop.)
8. **v1.0.0 walkthrough byte-unchanged claim.** CHANGELOG claims
   `examples/walkthrough-mini-deliverable.md` byte-unchanged since
   `1a1d9e5`. You cannot verify directly (no git access) — flag that
   this requires orchestrator direct-run confirmation.

What is NOT your lens:

- Design-quality judgment → Peer (Claude lane).
- Claim-vs-reality alignment → Alignment (Codex lane).

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md
```

**No-touch paths:** everything else. Do NOT run `git commit`. Write
your artifact and exit.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.4.0-spec-gemini-adversarial
deliverable_id: llm-dev-v1.4.0
phase: spec
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. Rule B8 of
`verify-family-dispatch.sh` FAILs on its presence.

**Evidence-cap rule.** Your cap is `static-inspection`. Every blocker-
grade finding MUST be pre-declared as `static-inspection`. Any in-body
mention of `direct-run` or `orchestrator-preflight` counts against the
cap (F21 word-boundary body scan).

**CRITICAL R-17 BACKTICK CONVENTION.** The F21 scan STRIPS fenced code
blocks (`` ``` ``) AND inline code spans (single backticks) BEFORE the
label regex. So when you need to reference evidence-class literals in
ANY context — prose claim, recommendation, attack-surface description,
caveat note — ALWAYS wrap the literal in single backticks:

- ✅ CORRECT: `` Evidence: `static-inspection` only; orchestrator should
  confirm via `direct-run` of the fixture. ``
- ❌ WRONG: `Evidence: static-inspection only; orchestrator should
  confirm via direct-run of the fixture.` (bare "direct-run" trips F21)

All three labels — `direct-run`, `orchestrator-preflight`,
`static-inspection` — MUST be backtick-fenced every mention in your
verdict body (frontmatter field `evidence_labels_used:` is exempt).
The wrapper's post-dispatch F21 scan marks `status: failed` on any
unfenced label mention that exceeds your cap; your verdict's findings
are preserved regardless of status but the cascade to
`verify-family-dispatch.sh` FAILs verify-all.sh under the strict
check.

If you believe a finding needs direct-run verification, pre-downgrade
it to should-fix with a note (using fenced spans):
`static-inspection only; orchestrator should confirm via `` `direct-run` ``.

## Verdict body shape

Template 05 (Adversarial Review) structure:

1. **Overall verdict:** `Approve` / `Approve-with-fixes` / `Needs-fixes`.
2. **Preserved-blocker findings (adversarial-grade):** cite attack pattern +
   defeat condition + static-inspection evidence. Stable IDs
   (GEMINI-ADV-B<N>).
3. **Should-fix findings** (GEMINI-ADV-SF<N>).
4. **Minor findings** (GEMINI-ADV-M<N>).
5. **MB-R3-02 scope-boundary observation.** Required. Attack-surface
   narrative for the declarative-only window ending at v1.4.1.
6. **Positive observations.** Surfaces that resist attack cleanly.
7. **Evidence log.** File:line citations to inlined materials.

**Blocker threshold.** Adversarial blockers are demonstrably
exploitable attack paths + attacker input shape + named defeat.

**Scope discipline.** MB-R3-02 + SF-R3-02 + M1-GATE-ENFORCEMENT are
ACCEPTED v1.4.1 defers (SC-1.4.1-01/02/03). Treat them as
scope-boundary observations, not fresh blockers. If your attack
surface aligns with one of these known limits, cite the SC-ID and
explain whether the v1.4 framing is adequate or insufficient.

---

# Inlined reference materials

The remainder of this prompt inlines the files you need to reason
about. You cannot access the repository; everything you cite must
come from these inlined materials or from the runtime facts above.

## Reference §1 — CHANGELOG.md v1.4.0 entry

```markdown
## v1.4.0 — Released 2026-04-23 (PR #TBD, merge `TBD`)

First v1.x release whose evidence base is a **single consolidated
Phase-2 aggregate retro** (`docs/retros/phase-2-build-retro.md`,
merge `e97873c`, post-sync `9610fc8`) rather than a multi-source
cross-project merge. The aggregate retro pre-ran the evidence-
weight merge across four deliverable retros (D8 / D9 / D10 / D11 /
D12) + one cross-deliverable retro; the v1.4 build plan
operationalized its §5 / §6 / §10 classifications verbatim without
re-deriving evidence weights. Full 3-family review board (Claude +
Codex + Gemini) per minor-release policy.

**Non-goals held.** No breaking schema changes, no schema renames,
no token removals. New schema fields are additive + optional —
v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 / v1.3.0 manifest contracts
preserved.

**Declarative-only v1.4 warning:** `watch_item` + `advisory_sidecars[]`
are fully mechanical (Phase 6 verify-*.sh scripts). `composition_targets[]`
is declarative-only in v1.4 (`verify-artifact-paths.sh` does NOT yet
honor composition-target semantics; mechanical consumer in v1.4.1).
Template 20 `injection_readiness.orchestrator_verified_*` + Template 15
`clarification_artifacts[].injection_ready:` are declarative-only
(SC-1.4.1-01 committed v1.4.1 closure).

**Known limits + v1.4.1 closure commitments** (from
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`):

- **SC-1.4.1-01 (Committed):** MB-R3-02 D.3.1 injection-readiness
  mechanical check. 5-step verify-p3.sh extension (existence +
  frontmatter + body structural + family-distinctness +
  orchestrator-attestation reconciliation).
- **SC-1.4.1-02 (Candidate):** SF-R3-02 Template 22 privacy-signal
  residuals (mutable-state returns; private-by-convention modules
  lacking privacy keywords; silence-defaults-to-public).
- **SC-1.4.1-03 (Candidate):** M1-GATE-ENFORCEMENT advisory-sidecar
  four-OR entry gate mechanical verification.

Must-ship shipped (10): M8 dispatch wrapper `--artifact-root` / M5
gemini 429 fallback-chain / M9 core 3 schema fields (watch_item,
advisory_sidecars, composition_targets) / M1 advisory-adversarial
escalation-only + S5 frozen 4-column shape / M2 D.3.1 scope-refinement
lane + T20 + T23 / M3 watch-item re-attestation consumer (T06 + D.6 +
P15) / M4 three-class D8-publication-gap taxonomy (T21 + T22) / M6
direct-read discipline / M7 Phase C anchors-at-first-commit / M10
two-phase commit pattern atom + P17.

Should-ship shipped (4): S4 Template 14 fix-author 5-section freeze /
S5 Template 06 advisory stress-test column freeze / S8 Phase A anchor-
to-file freeze + verify-p3 cross-check / S13 token catalog extensions.

Verify gates shipped (3): verify-watch-item.sh (#10) / verify-self-
review-caveat.sh (#14) / verify-advisory-stress-test.sh (#16).

Schema manifest_version enum widened to include "1.4.0". Conformance
suite: 15 bash checks + 12 pure-Python fixtures green at HEAD.
```

## Reference §2 — Template 06 § Watch-item re-attestation (P15) (verbatim)

```markdown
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

**Rules (P15 — framework.md, carried verbatim):**

1. Every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 review artifact MUST
   carry a `## Watch-item re-attestation` section. Phase 6
   `verify-watch-item.sh` enforces section presence at verify time.
2. BREACHED is blocker-grade regardless of lens. A single lens
   BREACHED on any invariant blocks consolidation until addressed.
   The orchestrator MAY NOT downgrade or override a BREACHED
   attestation. Only the user may authorize a watch-item change.
3. D.6 gates carry a dedicated `| Watch item | Status |` row at
   the top.
4. Carry-forward across rounds. The attestation is restated in
   every round's consolidator + verifier output — not inherited
   from a prior round's CLEAN.
```

## Reference §3 — Template 06 § 5. Advisory stress-test section (P16 + S5 freeze)

```markdown
## 5. Advisory stress-test section (v1.4+)

Required whenever the manifest declares a non-empty top-level
`advisory_sidecars[]` array. Omit the section entirely when the
array is absent / empty.

**Advisory sidecars are advisory only, never a stealth formal
seat** (framework.md P16 + retro §9 guard-rail #16 — HARD).

**Non-gating cardinality attestation:**

- [ ] No advisory sidecar entry is counted as a 4th (or Nth) P3
      formal seat in the Family verdict table above.
- [ ] No D.6 `gate_prerequisites` entry references an advisory
      sidecar verdict artifact.

Both checkboxes MUST be checked before the Decision summary. If
either cannot be checked → HALT.

**Per-finding disposition table (column set FROZEN v1.4.0 per S5):**

| Advisory signal (fam/role + ID) | Consolidated disposition | New formal major? | Non-preservation rationale (if not promoted) |
|---------------------------------|--------------------------|-------------------|----------------------------------------------|
| <fam/role + finding-id>         | promote-to-formal / corroborate-existing / advisory-only-preserved / dismiss | yes / no | <explicit reason or "N/A — promoted"> |

**Column stability (v1.4+ S5 freeze).** The 4-column shape above is
FROZEN at v1.4.0. Consolidators across deliverables MUST use exactly
these four column headers + the four `Consolidated disposition` values.
Variance is an alignment-review halt at B.3 / D.3. This freeze is
REPORTING shape only — does NOT reopen advisory-sidecar doctrine (P16
non-gating cardinality rule is unchanged; M1 escalation-only entry
criteria are unchanged).
```

## Reference §4 — `scripts/verify-watch-item.sh` (critical logic)

```bash
# verify-watch-item.sh — Phase 6 (v1.4+) for retro §9 guard-rail #10 + §5 M3.
# Heading anchor + body-slice + attestation-token regex:

HEADING_RE = re.compile(r"^## Watch-item re-attestation\b", re.MULTILINE)
NEXT_H2_RE = re.compile(r"^## ", re.MULTILINE)
ATTESTATION_TOKEN_RE = re.compile(r"\b(CLEAN|BREACHED)\b")

REVIEW_PHASES = ("B.1", "B.3", "D.2", "D.3", "D.4", "D.5")

# check_artifact returns None on PASS or reason string on FAIL:
# - "missing-section" if HEADING_RE does not match.
# - "empty-section" if HEADING_RE matches but body (sliced until next
#   ## heading) does not contain any CLEAN/BREACHED word-boundary token.

# Manifests without `watch_item:` → silent exit 0 (no-op).
# On-disk artifact discovery: substitutes manifest's `artifacts.family_verdict`
# + `artifacts.canonical_verdict` templates with each REVIEW_PHASES value
# + wildcards for other <...> tokens (e.g., <family>, <role>). Missing
# files → no-op exit 0.
```

## Reference §5 — `scripts/verify-advisory-stress-test.sh` (full logic summary)

```bash
# verify-advisory-stress-test.sh — Part A + Part B check when manifest
# declares non-empty advisory_sidecars[].

# Part A — meta-consolidator section presence + frozen 4-column shape.
SECTION_HEADING_RE = re.compile(r"^## 5\. Advisory stress-test section\b", re.MULTILINE)
FROZEN_COLUMN_HEADER = (
    "| Advisory signal (fam/role + ID) "
    "| Consolidated disposition "
    "| New formal major? "
    "| Non-preservation rationale (if not promoted) |"
)
# normalize_table_row(line): strip per-cell whitespace, then compare to
# NORMALIZED_FROZEN_HEADER.
CHECKBOX1_RE = re.compile(r"^-\s*\[[ xX]\]\s*No advisory sidecar entry is counted", re.MULTILINE)
CHECKBOX2_RE = re.compile(r"^-\s*\[[ xX]\]\s*No D\.6\s+`gate_prerequisites`\s+entry references an advisory", re.MULTILINE)

# check_consolidator_section returns failure-reason list:
# - "missing-section" if no `## 5. Advisory stress-test section`
# - "frozen-shape-violation" if normalized 4-column header not found
# - "non-cardinality-attestation-missing" for each missing checkbox

# Part B — sidecar non-cardinality structural assertion.
# For each sidecar entry's (family, role) tuple, fail if it appears in
# any model_assignments[].assignments[]. Case-sensitive string comparison
# on both family and role. No normalization.
def check_sidecar_non_cardinality(advisory_sidecars, model_assignments):
    sidecar_pairs = {(s["family"], s["role"]) for s in advisory_sidecars if s.get("family") and s.get("role")}
    for entry in model_assignments or []:
        assigns = entry.get("assignments") or {}
        for fam, role in assigns.items():
            if (fam, role) in sidecar_pairs:
                fail(...)  # "advisory_sidecars[] entry (family, role) ALSO in model_assignments"

# Empty / absent advisory_sidecars[] → silent exit 0.
```

## Reference §6 — Schema v1.4 additions (relevant attack surface)

```yaml
# v1.4 additions (all additive + optional):

watch_item:
  description: Free-text NORMATIVE invariant the deliverable's review chain must re-attest at every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 artifact. BREACHED is blocker-grade regardless of lens.
  type: string
  minLength: 1

advisory_sidecars:
  type: array
  items:
    type: object
    required: [family, role, entry_criteria]
    additionalProperties: false
    properties:
      family:    { type: string, minLength: 1 }
      role:
        description: |
          Lens label. Convention (v1.4): `adversarial-advisory` for the
          canonical escalation-only role; additional advisory roles may
          be declared with a descriptive hyphenated label. Not bound to
          the formal `role_label` enum — advisory entries are declarative
          sidecars and do not participate in cardinality math.
        type: string
        minLength: 1
      entry_criteria: { type: string, minLength: 1 }
      evidence_cap:
        type: string
        enum: [direct-run, orchestrator-preflight, static-inspection]

scope.composition_targets:
  description: (v1.4+) Paths composed without owning. DECLARATIVE-ONLY in v1.4; verify-artifact-paths.sh does NOT honor composition_targets semantics yet (v1.4.1 mechanical consumer).
  type: array
  items:
    type: object
    required: [path, rationale, shares_with_deliverable_id]
    additionalProperties: false

anchor_parity_strict:
  description: (v1.4+, S8) Opt-in verify-p3.sh spec §11 vs §18 anchor set-equality heuristic. Default false.
  type: boolean
```

## Reference §7 — framework.md P15 / P16 / P17 summaries (declarative framing)

**P15 — Watch-item NORMATIVE carry-forward.** Adopters MAY declare
`watch_item:` in manifest. Every B.1/B.3/D.2/D.3/D.4/D.5 artifact MUST
carry `## Watch-item re-attestation` with per-lens CLEAN/BREACHED.
BREACHED is blocker-grade regardless of lens. `verify-watch-item.sh`
enforces section presence mechanically. Orchestrator MAY NOT override
a BREACHED attestation; only user may authorize watch-item change.

**P16 — Escalation-only advisory-adversarial.** `advisory_sidecars[]`
declares non-formal escalation lenses. Entry criteria (4-OR gate):
foundation_tier OR seam_heavy OR b_chain_expected >= 5 OR
formal_adversarial_static_capped. Non-gating cardinality rule (HARD):
sidecars NOT counted in P3 math, NOT in D.6 prerequisites, NOT
auto-promoted to formal. Meta-consolidator explicitly authors each
disposition. **Entry-gate enforcement is declarative-only in v1.4**
(SC-1.4.1-03 candidate for mechanical enforcement).

**P17 — Two-phase commit for lifecycle services.** D8-mutating services
MUST follow Phase 1 transactional + Phase 2 best-effort pattern.
Reference: `docs/atom/two-phase-commit-lifecycle-pattern.md` citing
D12 `DefaultApprovalService` reference implementation + D11 sentinel-
ULID variant.

## Reference §8 — SC-1.4.1-01 defer framing (verbatim)

```markdown
SC-1.4.1-01 — MB-R3-02 mechanical enforcement of D.3.1 injection-readiness

v1.4 known-limit shape (what ships). Template 20's
`injection_readiness.orchestrator_verified_*` frontmatter booleans are
self-certified in v1.4 (4 attestations: artifact_exists,
verdict_approve, family_match, template_id_match). Template 15's
`clarification_artifacts[]` entries require `injection_ready: true`.
Template 23 provides canonical D.3.1 disjoint-lens reviewer prompt with
7 strict-reading checks + 4 Non-fix attestation checkboxes + 5 halt
conditions.

Under v1.4, enforcement is greppable-declarative — committed artifacts
carry attestation booleans + cited paths, but NO mechanical script
cross-checks them against disk state at dispatch time. An orchestrator
who writes `true` without actually verifying OR drafts a hollow Template
23 artifact with correct frontmatter but empty body CAN bypass the
structural check until a reviewer notices. Gemini adversarial r3
correctly demonstrated this attack surface.

v1.4.1 closure scope — 5-step verify-p3.sh extension:
1. Existence check — disjoint_review path resolves to regular file.
2. Frontmatter cross-check — verdict == Approve + family match +
   template_id == 23-d31-review.
3. Body structural check — grep for 7 Check section headers + 4
   Non-fix attestation checkboxes.
4. Family-distinctness — disjoint reviewer family ∉ D.5 r1 losing
   families ∪ orchestrator authoring families (plural-aware).
5. Orchestrator-attestation reconciliation — all 4
   orchestrator_verified_* booleans consistent with on-disk state.
```

---

# Authoring instructions — closing notes

Your adversarial verdict should structure findings around the 8 attack
surfaces listed above, noting:

- For each surface: Did the v1.4 release close the attack? Can a new
  attack be constructed that bypasses the mechanical check? Is the
  known-limit framing honest or is there a silent widening?
- Preserve the "static-inspection only" discipline — flag anything
  requiring direct-run as "orchestrator should confirm" not as a
  direct-run claim.
- If you find a bypass for a MECHANICAL check (watch-item section,
  advisory Part A, advisory Part B), that's a blocker-grade finding.
  If you find a gap in a DECLARATIVE surface that's been explicitly
  flagged as SC-1.4.1-XX scope, that's a scope-boundary observation,
  not a blocker.

Output strict frontmatter + body. Do NOT include `execution_provider`.
Do NOT run git commit. Do NOT write outside the allowed path. Exit
after writing.
