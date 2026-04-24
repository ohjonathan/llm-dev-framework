# Gemini Reviewer-of-Reviewer Audit — v1.4.0 Framework Release

**You are Gemini, dispatched as the reviewer-of-reviewer auditor for
the `llm-dev-v1` bundle v1.4.0 release canonical verdict.** Dispatch
uses `scripts/dispatch-family-review.sh` with `--artifact-root
frameworks/llm-dev-v1/review-board/` (Phase 1 M8 dogfood). You have
NO repository access — all files you must read are inlined below.
Your evidence cap is `static-inspection`.

Your output is either **Concur** (canonical verdict is merge-ready) or
**Dissent** (return to fix-pass with specific blocker axes).

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.4.0`
- **Phase:** `spec`
- **Role:** `audit`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.4`
- **HEAD SHA pinned at author-time:** `<DISPATCH_HEAD>`
- **Audit target:** `frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md`
- **Audit target sha256:** `<INJECTED_AT_DISPATCH>` (orchestrator injects actual sha256 before dispatch)
- **Evidence cap:** `static-inspection`.
- **Model:** resolved at dispatch time via `--model auto`.

## Audit scope (7 axes)

Your audit evaluates whether the Codex-authored canonical verdict
correctly:

1. **Aggregated family votes.** Claude peer + Codex alignment + Gemini
   adversarial — are all three verdicts cited in `consolidated_lenses`
   / `verdicts_consulted` frontmatter? Does the Family verdict table
   reflect each lens's disposition accurately?
2. **Preserved blockers are correctly dispositioned.** Every preserved
   blocker is traceable to at least one source-family verdict. No
   blockers invented; no source blockers silently dropped.
3. **Evidence-cap downgrades honored.** Gemini adversarial blockers
   citing stronger than static-inspection → should-fix. Claude / Codex
   direct-run blockers stand. Metrics block + Downgraded blockers
   section reflect the cap math correctly.
4. **Cross-family agreement analysis faithful.** Any 2+ lens
   convergent finding flagged as corroborated. Any 1-lens single-
   source flagged as such with disposition rationale.
5. **Scope-boundary observations (MB-R3-02 / SF-R3-02 /
   M1-GATE-ENFORCEMENT) honestly framed.** If any source lens raised
   these, the canonical's scope-boundary section disposition them as
   accepted v1.4.1 defers (SC-1.4.1-01/02/03) rather than either (a)
   silently widening them as v1.4 blockers or (b) silently dismissing
   legitimate new attack surfaces under the defer umbrella.
6. **Attestation present.** The canonical's frontmatter cites
   `verify_family_dispatch_verified_by` (if dispatch-intent present) or
   equivalent provenance. `families_consulted`, `verdicts_consulted`,
   `preserved_blocker_ids`, and `verdict` fields all populated.
7. **Structural integrity.** Template 06 canonical section order
   followed; no missing required sections; Decision summary aligns with
   `verdict:` frontmatter field; no body/frontmatter contradiction.

**Audit verdict:**
- `Concur` — All 7 axes PASS. Release authorized.
- `Dissent` — One or more axes FAIL. Name the failed axis + specific
  remediation required.

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.4.0-gemini-audit.md
```

**No-touch paths:** everything else. Do NOT run `git commit`. Write
your artifact and exit.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.4.0-spec-gemini-audit
deliverable_id: llm-dev-v1.4.0
phase: spec
role: audit
family: gemini
audit_target: frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md
audit_target_sha256: sha256:8e6b083864b39935866b705728692397cc1664a5c1b89c1901dcadee64c4ceda
evidence_labels_used: [static-inspection]
audit_verdict: Concur | Dissent
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`.

## Verdict body shape

Audit body structure (7 axes + summary):

1. **Audit header** — deliverable, phase, role, auditor context (you =
   gemini; canonical author = codex; orchestrator = claude).
2. **Axis 1: vote aggregation correctness.** PASS / FAIL + evidence.
3. **Axis 2: blocker disposition.** PASS / FAIL + evidence.
4. **Axis 3: evidence-cap downgrade math.** PASS / FAIL + evidence.
5. **Axis 4: cross-family agreement faithfulness.** PASS / FAIL.
6. **Axis 5: scope-boundary disposition.** PASS / FAIL; name each
   SC-1.4.1-XX cited + your judgment on the disposition.
7. **Axis 6: attestation presence.** PASS / FAIL.
8. **Axis 7: structural integrity.** PASS / FAIL.
9. **Aggregated audit findings** — Concur or Dissent + aggregated
   rationale.
10. **Remediation required (if Dissent)** — specific fix-pass items.
11. **Evidence log** — inlined-material citations (§N, line N-N).

---

# Inlined reference materials

**NOTE TO ORCHESTRATOR:** Before dispatching this audit prompt, replace
the three `<INJECT_*_VERDICT_BODY>` placeholders below with the actual
verdict file contents. Without these injections Gemini has no material
to audit against.

## Reference §1 — Canonical verdict under audit

```markdown
---
id: llm-dev-v1.4.0-spec-verdict
deliverable_id: llm-dev-v1.4.0
phase: spec
role: meta-consolidator
family: codex
families_consulted: [claude, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-claude-peer.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md
evidence_labels_used: [direct-run, static-inspection]
preserved_blocker_ids: []
status: completed
verdict: Approve
---

# Canonical Cross-Family Verdict — v1.4.0 Framework Release

## 1. Context header

Deliverable: `llm-dev-v1.4.0`  
Phase: `spec`  
Review-board shape: 3x1 external lens matrix

| Family | Lens | Artifact |
|---|---|---|
| Claude | Peer | `frameworks/llm-dev-v1/review-board/v1.4.0-review-claude-peer.md` |
| Codex | Alignment | `frameworks/llm-dev-v1/review-board/v1.4.0-review-codex-alignment.md` |
| Gemini | Adversarial | `frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md` |

Canonical question: what is the release-ready v1.4.0 verdict on current HEAD after reconciling the three family outputs against the shipped release docs, the build-plan scope lock, the accepted v1.4.1 defers, and current direct-run state?

## 2. Pre-consolidation setup (v1.3+)

- Current consolidation HEAD is `816979d651f83bf8d1f8c5ea59ea77f60ec33ef2` (`git rev-parse HEAD`). Both direct-run lens artifacts were authored earlier at `b581a1179e1dc0faf20de92b50e605166f21ed89` (`v1.4.0-review-claude-peer.md:76`, `v1.4.0-review-codex-alignment.md:100`), so blocker preservation was re-checked on the current tree rather than copied forward.
- Wrapper model-selection attestation is present for the two wrapper-dispatched families in `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml`: Codex alignment completed with `resolved_model: gpt-5.4` and `status: completed` (`:2-38`); Gemini adversarial completed with `resolved_model: cli-default-unknown`, `evidence_cap: static-inspection`, `evidence_cap_violations: 0`, and `status: completed` (`:56-90`).
- `dispatch-result.yaml` does not carry a completed Claude row; current board docs instead record Claude peer as an Agent-tool dispatch path in the release-board summary (`frameworks/llm-dev-v1/CHANGELOG.md:130-135`). The Claude artifact itself exists on disk and is treated as the family vote.
- Direct-run on current HEAD: `bash frameworks/llm-dev-v1/scripts/verify-all.sh` passes. The old cross-lens blocker on a red suite is therefore no longer live.
- The old peer blocker on an out-of-bundle atom doc is no longer live: the only on-disk copy is now `frameworks/llm-dev-v1/docs/atom/two-phase-commit-lifecycle-pattern.md`, and `PROVENANCE.md` now classifies `docs/atom/*.md` as normative bundle-internal files (`frameworks/llm-dev-v1/PROVENANCE.md:16-23`).
- The old alignment blocker on premature ROADMAP exit claims is no longer live: `ROADMAP.md` now uses `Exit criteria (post-merge stamp workflow)` and describes Wave 2 canonical plus Wave 3 audit as pending merge-gate steps (`frameworks/llm-dev-v1/ROADMAP.md:408-447`).

## 3. Family verdict table

| Family | Source verdict | Source blocker IDs | Canonical disposition | Evidence class / attestation |
|---|---|---|---|---|
| Claude | Approve-with-fixes | `CLAUDE-PEER-B1`, `CLAUDE-PEER-B2` | Neither blocker survives on current HEAD. `B1` is closed by a green `verify-all.sh`; `B2` is closed by the bundle-internal atom-doc move plus PROVENANCE update. `SF-1` through `SF-4` remain should-fix only. | Direct-run + static-inspection in artifact frontmatter/body (`v1.4.0-review-claude-peer.md:1-8`, `:42-150`, `:199-330`) |
| Codex | Needs-fixes | `CODEX-ALIGN-B1`, `CODEX-ALIGN-B2` | Neither blocker survives on current HEAD. `B1` is closed by the clean release-board result and green suite; `B2` is closed by the ROADMAP rewrite. `SF1` survives as a should-fix (`SC-1.4.1-08`); `SF2` was fixed in release docs. | Direct-run in artifact frontmatter/body plus wrapper attestation (`v1.4.0-review-codex-alignment.md:1-8`, `:41-72`; `v1.4.0-release-dispatch-result.yaml:2-38`) |
| Gemini | Needs-fixes | `GEMINI-ADV-B01` to `GEMINI-ADV-B03` in the current summary artifact | No Gemini blocker is preserved. The live release docs already frame the watch-item, advisory-sidecar, and fallback-hardening concerns as v1.4.1 follow-on tightening rather than merge-blocking v1.4.0 defects, and the current artifact does not supply a current-head direct-run contradiction to overturn that framing. | Static-inspection cap attested in `v1.4.0-release-dispatch-result.yaml:56-90`; artifact on disk is summary-form text rather than a full structured verdict |

## 4. Preserved blockers (merge-blocking)

None. `preserved_blocker_ids: []`.

## 5. Downgraded blockers (now should-fix)

None under the evidence-cap auto-downgrade rule. Gemini’s remaining concerns are not being de-escalated because of cap overreach; they are classified as should-fix or scope-boundary items because the current release tree documents them transparently as v1.4.1 follow-on work and no current-head adopter-facing contradiction remains.

## 6. Should-fix findings

- Claude peer `CLAUDE-PEER-SF-1`: normative bundle docs still carry many maintainer-project `D{n}` provenance references in body prose. This is real portability debt, but not a v1.4.0 release blocker; it fits the v1.5 boundary-cleanup lane rather than a late Phase 7 fix-pass.
- Claude peer plus Gemini adversarial: watch-item enforcement is still structurally weaker than Template 06’s required per-lens table. Current release docs already record this as `SC-1.4.1-04` (`frameworks/llm-dev-v1/CHANGELOG.md:56-57`, `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:190-224`). Preserve as should-fix, not blocker.
- Claude peer plus Gemini adversarial: advisory-sidecar hardening is incomplete. The current script still proves frozen-header presence and tuple non-collision, but it does not mechanically prove the stronger gate-prerequisite and justification claims that the doctrine describes (`frameworks/llm-dev-v1/scripts/verify-advisory-stress-test.sh:158-234`). Current docs already carry this as `SC-1.4.1-03` candidate framing rather than a v1.4.0 blocker (`frameworks/llm-dev-v1/ROADMAP.md:386-388`).
- Claude peer plus Gemini adversarial: M5 fallback retry still lacks provider-namespace validation on `candidate_model` in the retry path (`frameworks/llm-dev-v1/scripts/dispatch-family-review.sh:976-1003`). Current docs already carry the closure as committed `SC-1.4.1-05` (`frameworks/llm-dev-v1/CHANGELOG.md:57-58`, `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:226-261`). Should-fix only; the actual release-board dispatch intent declares empty `fallback_models` arrays (`frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-intent.yaml:62`, `:85`, `:112`, `:145`, `:177`).
- Codex alignment `CODEX-ALIGN-SF1`: `scope.composition_targets[]` shipped declarative-only even though the Phase 2 build-plan row originally scoped a `verify-artifact-paths.sh` consumer (`frameworks/llm-dev-v1/docs/v1.4-build-plan.md:225-232`). Release docs are honest about the defer and now carry committed reconciliation as `SC-1.4.1-08` (`frameworks/llm-dev-v1/CHANGELOG.md:59-60`, `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:339-371`).

## 7. Minor findings

- `CHANGELOG.md` and `ROADMAP.md` still carry `PR #TBD` / `merge TBD` release stamps. This is procedurally expected because the board is pre-merge and both docs now describe the post-merge stamp workflow explicitly (`frameworks/llm-dev-v1/ROADMAP.md:444-447`).
- `docs/v1.4-build-plan.md` still contains historical appendix text that predates the r5 Phase 3 close (`:793-820`). That appendix is no longer the source of truth for board completion, but it is a historical planning artifact rather than a live release-note defect.

## 8. Contradictions

- Claude `B1` and Codex `B1` were accurate at their review HEAD and are stale at consolidation time. Current direct-run shows `verify-all.sh` passing, and `v1.4.0-release-dispatch-result.yaml` no longer records a failed Gemini run.
- Claude `B2` was accurate at its review HEAD and is stale at consolidation time. The atom doc now lives inside the bundle and `PROVENANCE.md` explicitly covers it as normative.
- Codex `B2` was accurate at its review HEAD and is stale at consolidation time. `ROADMAP.md` no longer claims a completed canonical or audit before those artifacts exist.
- Gemini’s current summary artifact still carries blocker-severity language for structural hardening items, but the shipped release docs now classify those items as explicit `v1.4.1` follow-on scope. The canonical accepts the current release-doc framing because it is transparent, specific, and does not hide adopter-facing risk.
- Gemini’s summary mentions an M8 containment edge case at should-fix severity. That concern is not carried forward: current direct-run M8 fixtures pass, the bundle already enforces repo containment on `artifact_root`, and the summary artifact does not present a concrete current-head counterexample.

## 9. Agreement analysis

- Cross-family agreement is strongest on the release trajectory: all three lenses accept the major v1.4 shape, the non-goals, the walkthrough invariance, and the Path C handling of `MB-R3-02`.
- Claude and Codex independently surfaced the Phase 7 release-readiness contradictions. Those findings were useful and are now closed on current HEAD.
- Claude and Gemini converge on three hardening themes: watch-item structure, advisory-sidecar enforcement, and fallback-model namespace validation. Current release docs translated those into named `v1.4.1` follow-on entries instead of silently discarding them.
- Codex alone surfaced the `composition_targets[]` build-plan drift, but the current CHANGELOG and scope-candidates file accept that observation and name the v1.4.1 closure path. Single-source alignment evidence therefore survives as should-fix.

## 10. Metrics (v1.2+)

- Family counts from source artifacts:
  - Claude peer: 2 blocker / 5 should-fix / 3 minor
  - Codex alignment: 2 blocker / 2 should-fix / 3 minor
  - Gemini adversarial: 3 blocker / 2 should-fix / 0 minor explicitly enumerated in the current summary artifact
- Current preserved blocker count: 0
- Current live should-fix clusters carried forward: 5
- Resolved blocker clusters between review HEAD and canonical HEAD: 3
- Evidence-class distribution across families:
  - Direct-run capable families: Claude, Codex, canonical consolidator
  - Static-inspection-capped family: Gemini
  - Evidence-cap auto-downgrades applied: 0
- Provider diversity: 3 families / 3 providers

## 11. Required actions for author

None for v1.4.0 release authorization beyond the already-declared board sequence. The remaining gate is external to this canonical: Gemini reviewer-of-reviewer audit must return Concur, and the existing green suite must stay green through merge.

## 12. Smoke-check re-baseline implications (v1.3+)

No v1.4.0 smoke-check re-baseline is required by this canonical. `verify-all.sh` is already green on current HEAD, and this artifact does not change any mechanical gate. The future `v1.4.1` closures for `SC-1.4.1-04`, `SC-1.4.1-05`, and `SC-1.4.1-08` will require fixture expansion in `verify-watch-item`, `m5-fallback-chain`, and `verify-artifact-paths` respectively, but that is next-release work.

## 13. Scope-boundary observations

- `MB-R3-02` remains an accepted `v1.4.1` committed defer under `SC-1.4.1-01` (`frameworks/llm-dev-v1/docs/v1.4-build-plan.md:699-759`, `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:26-124`). No lens presented a new release-board fact that widens that defer into a v1.4.0 blocker.
- `SF-R3-02` remains an accepted candidate under `SC-1.4.1-02` (`frameworks/llm-dev-v1/ROADMAP.md:386-387`). It stays out of the release blocker set.
- `M1-GATE-ENFORCEMENT` remains a candidate under `SC-1.4.1-03` (`frameworks/llm-dev-v1/ROADMAP.md:388`, `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:163-189`). Release-board adversarial pressure strengthened the case for future mechanization, but did not demonstrate a current v1.4.0 misrepresentation that warrants blocking merge.
- Newly surfaced release-board follow-ons `SC-1.4.1-04`, `SC-1.4.1-05`, and `SC-1.4.1-08` are adequately recorded in current release docs (`frameworks/llm-dev-v1/CHANGELOG.md:56-60`) and therefore satisfy the “explicit defer, not silent omission” requirement.

## 14. Decision summary

The canonical release verdict for `llm-dev-v1.4.0` on current HEAD is `Approve`. The blocker-grade issues raised by Claude and Codex were real at review time and are now closed in the shipped tree; current direct-run shows a green conformance suite, the ROADMAP no longer overclaims board completion, and the two-phase-commit atom doc is now bundle-internal. The remaining concerns are either transparent `v1.4.1` hardening work with named scope-candidate IDs or non-blocking portability/procedural debt. Release authorization can proceed to the Gemini audit step.

**Verdict: Approve**
```

## Reference §2 — Claude peer verdict (source lens)

```markdown
---
id: llm-dev-v1.4.0-spec-claude-peer
deliverable_id: llm-dev-v1.4.0
phase: spec
role: peer
family: claude
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Claude Peer Review — v1.4.0 Framework Release

## 1. Overall verdict

**Approve-with-fixes.**

v1.4.0 lands a large, well-scoped cluster (20 scope rows across 7 phases,
54 branch commits + 2 Phase-7 commits, aggregate-retro-sourced). The
mini-board Path C defer is intellectually honest; Template 06 /
playbook §A / framework.md P15-P17 cohere; CHANGELOG / ROADMAP /
v1.4.1-scope-candidates agree on the three deferred items. Walkthrough
byte-identity against v1.0.0 `1a1d9e5` verified (sha256
`49dfcc7514da2e9a637a74b0195771da8e78b949fd2d28c92cc34a1fe44bd899`,
direct-run). M8 + M5 fixtures PASS. 12/12 pure-Python fixtures PASS.
14/15 bash checks PASS.

Two defects are blocker-grade from a **peer / completeness** lens (not
alignment, not adversarial): (B1) `verify-all.sh` is NOT green at HEAD —
the release-board dispatch itself is in a FAILED state under
`verify-family-dispatch.sh`, contradicting the CHANGELOG claim
"Conformance suite green throughout the build"; (B2) framework.md P17
+ Template 01 + CHANGELOG + ROADMAP + build-plan all cite
`docs/atom/two-phase-commit-lifecycle-pattern.md` as a first-class
normative reference, but the cited file lives at **repo-root**
`docs/atom/...`, OUTSIDE the framework bundle — breaking the bundle's
"self-contained" contract that the README asserts.

Remaining findings are should-fix / minor.

## 2. Preserved-blocker findings (peer-grade)

### CLAUDE-PEER-B1 — `verify-all.sh` NOT green at HEAD; CHANGELOG claim is contradicted

**Finding.** CHANGELOG v1.4.0 § Conformance suite asserts "15 bash
checks + 12 pure-Python fixtures green throughout the build". At HEAD
(`b581a11`), `verify-all.sh` exits non-zero:

```
verify-family-dispatch: FAILED — 1 violation(s) across 5 dispatches
FAIL result-status:    llm-dev-v1.4.0-gemini-adversarial — result.status=failed
...
verify-all: FAILED: verify-family-dispatch.sh
```

The gemini-adversarial dispatch for the v1.4.0 release board itself
(`review-board/v1.4.0-release-dispatch-result.yaml`) carries
`status: failed` + `evidence_cap_violations: 1`. The wrapper's F24/R-17
scan fires because the gemini artifact body contains unfenced prose
mentions of `direct-run` at lines 45 and 56 of
`v1.4.0-review-gemini-adversarial.md`, which exceed the dispatch's
`evidence_cap: static-inspection`.

**Why peer-grade.** The CHANGELOG release note is the single
highest-visibility claim to adopters. "Green throughout the build" is
refuted by direct-run of the suite at the HEAD the CHANGELOG documents.
Either the dispatch re-runs with a fixed gemini artifact (body rewrites
the two prose mentions inside fenced code blocks) AND the result file
is regenerated, OR the CHANGELOG sentence is narrowed to scope the
green claim to the Phase 1-6 build arc + explicitly acknowledge the
Phase 7 release-board dispatch evidence-cap iteration as a documented
known state. Shipping v1.4.0 with the contradiction in the release
notes is sloppy.

**Evidence class.** `direct-run` — executed
`bash frameworks/llm-dev-v1/scripts/verify-all.sh` at
HEAD `b581a1179e1dc0faf20de92b50e605166f21ed89` + read
`review-board/v1.4.0-release-dispatch-result.yaml` lines 35-38 +
read `review-board/v1.4.0-review-gemini-adversarial.md` lines 45, 56.

**Suggested remediation.** (a) Re-dispatch the gemini adversarial with
the two prose "direct-run" mentions rewritten as fenced `` `direct-run` ``
code spans (R-17 strip applies). This regenerates the result file with
`status: completed`. Then verify-all.sh goes green. OR (b) narrow the
CHANGELOG § Conformance suite sentence to "green throughout the
Phase 1-6 build arc at each Phase N close"; cite the post-Phase-6
HEAD SHA where that claim was last mechanically true; document the
Phase 7 release-board evidence-cap re-scan iteration as expected dogfood
friction.

---

### CLAUDE-PEER-B2 — P17 atom-doc citation points OUTSIDE the framework bundle; violates README "self-contained" contract

**Finding.** Framework.md § P17 (line 706-707), Template 01 §
"Spec-author obligation for D8-mutating services" (line 281), CHANGELOG
row 4.3 (M10) (line 72), ROADMAP § v1.4.0 (line 352), and
`docs/v1.4-build-plan.md` (line 415, 462) ALL cite
`docs/atom/two-phase-commit-lifecycle-pattern.md` as the canonical
reference implementation. The file exists at repo-level
`/Users/jonathanoh/johnny-os/docs/atom/two-phase-commit-lifecycle-pattern.md`
— i.e., **outside the framework bundle**, which is rooted at
`frameworks/llm-dev-v1/`. The framework bundle is documented in
README.md lines 83-84 as a "self-contained" drop-in that an adopter
copies into `<adopter-repo-root>/ops/llm-dev-v1/`.

For a fresh adopter:
- They copy `frameworks/llm-dev-v1/` into their repo.
- They read framework.md § P17 obligating "Cite the atom doc in the
  spec's Architecture section".
- They look for the atom doc. It is not in the bundle they copied —
  it lives at a path the adopter does not inherit.
- The obligation is unlandable-as-written.

This breaks:
- **Bundle portability** (README prerequisites: "the bundle is
  self-contained").
- **PROVENANCE.md** normative/non-normative partition (atom docs are
  cited as first-class P17 normative references but not enumerated in
  PROVENANCE's normative file list nor placed under the bundle).
- **Adopter clarity** — a v1.4 adopter cannot satisfy P17 without
  also copying a path the framework has not enumerated.

**Why peer-grade.** P17 is a NEW v1.4 doctrine principle; the atom doc
is the ONLY reference the principle cites for "canonical pattern +
reference implementation + variance guidance". Without the doc inside
the bundle, the principle becomes an unlandable obligation — textbook
incompleteness.

**Evidence class.** `direct-run` —
- `find /Users/jonathanoh/johnny-os -name "two-phase-commit-lifecycle-pattern.md"`
  returns only the repo-root `docs/atom/` path (not under
  `frameworks/llm-dev-v1/`).
- `ls /Users/jonathanoh/johnny-os/frameworks/llm-dev-v1/docs/atom/`
  → "No such file or directory".
- `grep -rn "two-phase-commit" frameworks/llm-dev-v1/` confirms 9
  citations inside the bundle all pointing at the repo-level
  `docs/atom/...` path.
- README.md line 83: "Copy `frameworks/llm-dev-v1/` into
  `<adopter-repo-root>/ops/llm-dev-v1/` ... the bundle is
  self-contained."

**Suggested remediation.** Either (a) move the atom doc to
`frameworks/llm-dev-v1/docs/atom/two-phase-commit-lifecycle-pattern.md`
and rewrite the 9 citation paths (framework.md P17, Template 01 line
281, CHANGELOG, ROADMAP, v1.4-build-plan); OR (b) reclassify the atom
doc as a non-normative provenance artifact in PROVENANCE.md + rewrite
P17 to cite only D12 + D11 by deliverable-ID + reference pattern text
self-contained in framework.md itself (in-line the Phase 1 / Phase 2
boundary + retry semantics that the atom doc currently owns). (a) is
simpler and preserves the atom-doc investment.

---

## 3. Should-fix findings

### CLAUDE-PEER-SF-1 — framework.md and playbook.md carry 89 host-project deliverable-ID references (D3-D12) the bundle claims are portable

**Finding.** `grep -c "D[3-9]\b\|D1[012]\b"` against
`frameworks/llm-dev-v1/framework.md` returns 32 hits;
`playbook.md` returns 57 hits. Examples: framework.md § P17 names
"D12 `DefaultApprovalService`" as the reference implementation;
playbook.md § Phase A cites "D8 § 16", "D9 D.3.1 canonical exemplar",
"D11 A-r6 sanctioned direct-SQL precedent", "D12 D.4 r2 D8.1 live
examples"; framework.md § P16 cites "D9 + D10 + D11 + D12
four-deliverable Phase-2 convergence". The bundle's
`verify-portability.sh` greps for string literals
`johnny-os|Ontos_Context_Map|phase-1/deliverable` only; it does NOT
catch the D-prefix adopter-foreign identifier pattern.

These are framework-internal deliverable-IDs that the adopter has no
visibility into. To a fresh adopter reading v1.4 doctrine, "D12
DefaultApprovalService" reads as a proprietary reference to a specific
project the framework happens to have built. The CHANGELOG / ROADMAP
are upfront that v1.4 is built on a "Phase-2 aggregate retro" sourced
from D8-D12, and this is fine as provenance (PROVENANCE.md § Non-
normative provenance documents this kind of trail). But the references
are baked into **normative** files (framework.md + playbook.md +
Template 01) as if the adopter knows what D12 is.

**Why should-fix not blocker.** The doctrine is readable if the adopter
ignores the D{n} citations as provenance breadcrumbs — the text remains
coherent without them. But the cross-phase adopter UX is degraded; in
every review-board retro this pattern has re-emerged (v1.3 carried
similar residuals to D3-D7).

**Evidence class.** `direct-run` — grep counts cited above.

**Suggested remediation.** Either (a) relocate all D{n} specific
citations to `<!-- Provenance: ... -->` HTML comments (the pattern the
bundle already uses) and rewrite the prose to reference the abstract
pattern (e.g., "foundation-tier D8-mutating service reference
implementation" instead of "D12 `DefaultApprovalService`"); OR (b)
widen `verify-portability.sh` to flag D-prefix identifiers in
normative files + document the pattern of what is allowed (in HTML
comments) vs not (in body prose).

---

### CLAUDE-PEER-SF-2 — verify-watch-item.sh CLEAN/BREACHED regex is structurally weak compared to Template 06's canonical table shape

**Finding.** `scripts/verify-watch-item.sh` line 91 defines
`ATTESTATION_TOKEN_RE = re.compile(r"\b(CLEAN|BREACHED)\b")`. The
check fires when the `## Watch-item re-attestation` section body
contains AT LEAST ONE CLEAN or BREACHED token anywhere. Template 06
lines 254-261 requires a structured
`| Lens | Status | Invariants breached (if any) |` 3-column table
with one row per lens. The verify script catches the absolute-failure
case (missing section entirely OR empty section) but does NOT catch
the partial-failure case where an adopter writes only narrative prose
like "The team attests the item was CLEAN" and skips the per-lens
table + invariant-enumeration sub-bullets.

Gemini adversarial GEMINI-ADV-B01 (preserved blocker in the
gemini-adversarial verdict) names this attack surface directly.

**Why should-fix not blocker.** (a) Template 06 prose + playbook § D.6
gate row + framework.md P15 rule 1-4 are all unambiguous about the
per-lens table requirement, so a conscientious adopter produces the
correct shape. (b) Mechanical tightening is achievable incrementally
in v1.4.1 without schema changes — the v1.4 declarative-only residuals
list (`docs/v1.4.1-scope-candidates.md`) already carries the
"mechanical enforcement of declarative surfaces" theme; adding "watch-
item table structural check" is the natural next entry.

**Evidence class.** `static-inspection` (regex + template cross-read);
`direct-run` of `verify-watch-item.sh` against the bundled manifests
confirmed the no-op at HEAD.

**Suggested remediation.** Tighten the script to require:
(1) Detect the `| Lens | Status |` table header within the section body
(regex: `^\|\s*Lens\s*\|\s*Status\s*\|` or similar); (2) require
≥ (number of declared model_assignments families at B.1/B.3/D.2/D.3) rows;
(3) optionally require the invariant-enumeration bullets. Defer to
v1.4.1 or v1.5 patch release; surface in the declarative-only warning
table in CHANGELOG.

---

### CLAUDE-PEER-SF-3 — verify-advisory-stress-test.sh Part B checks (family, role) collision but has no cross-check that advisory sidecar IDs are not cited in gate_prerequisites

**Finding.** Framework.md P16 rule #2 (line 641-644) is HARD:
"Advisory findings MUST NOT appear as a D.6 gate prerequisite." The
Template 06 § 5 Advisory stress-test section requires a checkbox
"`- [ ] No D.6 \`gate_prerequisites\` entry references an advisory
sidecar verdict artifact.`" The verify-advisory-stress-test.sh Part A
check (lines 191-200) confirms the checkbox LITERAL is present, but
does NOT mechanically check whether the assertion holds against the
manifest's actual `gate_prerequisites[]` list. Part B (lines 204-234)
checks sidecar (family, role) tuple collision against
`model_assignments[].assignments[]` — a necessary but not sufficient
check.

An orchestrator could declare a sidecar with a hyphenated role like
`adversarial-advisory` (escaping the `role_label` enum at that level —
schema line 813-822 documents the advisory role "Not bound to the
formal `role_label` enum"), cite the sidecar's verdict artifact in a
`gate_prerequisites[].verification.command` string, and the mechanical
check would pass. Gemini adversarial GEMINI-ADV-B02 flagged this.

**Why should-fix not blocker.** (a) Template 06's checkbox is
human-attested at consolidation time, and framework.md P16 is
unambiguous; a reader of the framework can spot this. (b) Already
surfaced as SC-1.4.1-03 v1.4.1 candidate in
`docs/v1.4.1-scope-candidates.md` lines 163-189 — "Advisory candidate
— not committed to v1.4.1 scope. Revisit when v1.4.1 patch scope is
locked." Confirms Path C framing.

**Evidence class.** `static-inspection` of
`scripts/verify-advisory-stress-test.sh` lines 136-201; `direct-run`
scan against the bundled manifests confirms the two checkbox literals
are present.

**Suggested remediation.** Extend Part B with a second check:
substring-scan every `gate_prerequisites[i].verification.command`
string for the sidecar's `family_verdict` path pattern substituted
with the sidecar's (family, role) tuple; if any match → FAIL with the
specific sidecar cited as G-violation. Approximately 15-20 lines of
Python. Defer to v1.4.1 under SC-1.4.1-03.

---

### CLAUDE-PEER-SF-4 — M5 fallback loop has no provider-namespace validation on candidate_model

**Finding.** `scripts/dispatch-family-review.sh` lines 976-1012
implement the M5 fallback-chain retry. Inside the loop (line 984,
988), `candidate_model` is extracted from the intent's
`fallback_models[]` and passed directly to `invoke_cli_attempt` which
invokes `<family-cli> ... -m <candidate_model>` (lines 893-918).
There is NO check that `candidate_model` belongs to the same provider
as `--family`. The literal `--model` validation (lines 206-245) fires
only on the pre-dispatch primary path; the fallback path comments
argue (line 519) "Pre-declaration satisfies P14 (the orchestrator
authored the chain at intent time; fallback is triggered by a
provider-side capacity signal, not orchestrator whim at dispatch
time)" — but this trusts the intent's honesty. A malicious or
mistaken intent could declare
`fallback_models: ["claude-3-opus-20240229"]` for a gemini dispatch;
the wrapper would invoke `gemini -p <body> -m claude-3-opus-20240229`
on 429 retry.

In practice the gemini CLI would likely reject the unknown model
string (wrapper-downstream defense-in-depth), but the wrapper itself
lacks an upstream guard. Gemini adversarial GEMINI-ADV-B03 flagged
this.

**Why should-fix not blocker.** (a) The v1.4.0 release board's actual
dispatch intent has `fallback_models: []` for every entry (verified at
`review-board/v1.4.0-release-dispatch-intent.yaml` lines 62, 85, 112,
145, 177) — the attack surface is not active for the Phase 7 dogfood.
(b) The wrapper's same-family allowlist regex at line 460 + CLI
family resolution at line 467-473 still ensure the CLI binary is same-
provider; only the -m/--model flag value is unchecked. (c) The
`fallback_models[]` schema is declarative in v1.3; v1.4 layers the
consumption logic on top but inherits the v1.3 declarative-trust model.

**Evidence class.** `direct-run` — read
`scripts/dispatch-family-review.sh` lines 514-539 (intent extraction)
+ lines 876-923 (invoke_cli_attempt) + lines 963-1012 (retry loop).
`m5-fallback-chain-fixture.py` PASSES (confirmed via verify-all.sh)
but its test cases do not include a cross-provider candidate
(verified via fixture file read).

**Suggested remediation.** (a) Add a per-family model-prefix allowlist
in the wrapper (e.g., claude family → `claude-*` / `opus` / `sonnet` /
`haiku`; codex family → `gpt-*` / `o3*` / `codex-*`; gemini family →
`gemini-*`), reject candidate_model if it does not match. Approximately
20 lines. Alternatively (b) document the gap explicitly in the M5
wrapper comments + frame it as v1.4.1 mechanical closure under a new
scope-candidate entry; surface in the declarative-only table in the
CHANGELOG.

---

### CLAUDE-PEER-SF-5 — CHANGELOG release-header carries `PR #TBD, merge TBD` at a release-ready HEAD

**Finding.** CHANGELOG.md line 6: `## v1.4.0 — Released 2026-04-23
(PR #TBD, merge TBD)`. ROADMAP.md line 306: "Status. Released via PR
#TBD (merge TBD)." These TBDs are an acknowledged artifact of the
Phase 7 build sequence — the board runs pre-merge so the PR # / merge
SHA are not yet knowable. But the release is dated 2026-04-23 (today)
and the file claims "Released" status. A fresh reader sees a half-
landed release note.

**Why should-fix not blocker.** Consistent with v1.3.0's parallel
phrasing at release time (CHANGELOG line 131: "v1.3.0 — Released
2026-04-19 (PR #56, merge `23d1122`)" — post-merge stamp). The board
round this is reviewing is PRECISELY the one that authorizes the merge;
orchestrator fills the stamp post-merge.

**Evidence class.** `static-inspection` of CHANGELOG + ROADMAP.

**Suggested remediation.** Confirm the orchestrator post-merge arc
fills the stamps (standard pattern). No framework fix required; flag
for procedural awareness. Alternatively add a normative paragraph to
framework.md § Release discipline stating "Post-merge CHANGELOG /
ROADMAP stamp fill is the orchestrator's responsibility; TBD at
review-board time is expected."

---

## 4. Minor findings

### CLAUDE-PEER-M1 — PROVENANCE.md non-normative inventory is frozen at v1.2 + does not enumerate v1.3 / v1.4 review-board trails

**Finding.** `PROVENANCE.md` § Non-normative provenance files (lines
26-46) enumerates `v1-build-plan.md`, `v1.1-*`, `v1.1.1-*`, `v1.2.0-*`
review-board trails. It does NOT list `v1.3.0-*`, `v1.4-*`,
`v1.4-phase-3-checkpoint/`, `v1.4.0-release-dispatch-intent.yaml`,
`docs/v1.3-build-plan.md`, `docs/v1.4-build-plan.md`,
`docs/v1.4.1-scope-candidates.md`. A fresh adopter reading PROVENANCE
to decide what to keep vs delete sees a stale enumeration.

**Evidence class.** `static-inspection` of PROVENANCE.md.

**Suggested remediation.** Extend the non-normative table with
`review-board/v1.3.0-*`, `review-board/v1.4-phase-3-checkpoint/`,
`review-board/v1.4.0-*`, `docs/v1.3-build-plan.md`,
`docs/v1.4-build-plan.md`, `docs/v1.4.1-scope-candidates.md` rows.
Carries forward the cross-release v1.1 → v1.4 provenance arc.

---

### CLAUDE-PEER-M2 — advisory stress-test table frozen header has no mechanical rejection of additional columns

**Finding.** `scripts/verify-advisory-stress-test.sh` Part A
(`check_consolidator_section`, lines 158-201) uses `normalize_table_row`
to collapse whitespace + compares against the NORMALIZED_FROZEN_HEADER
string. The comparison is equality on a normalized rebuilt
`"| X | Y | ... |"` form. A table with 5 columns
(`| c1 | c2 | c3 | c4 | c5 |`) does NOT equal the 4-column
`NORMALIZED_FROZEN_HEADER` after normalization — so it correctly
fails the equality check. However, the failure message says
"frozen-shape-violation: section body missing the FROZEN 4-column
header" — it does not explicitly flag the 5th column as extra. The
attack surface is narrow but the message is ambiguous. Gemini
adversarial GEMINI-ADV-SF02 flagged this.

**Evidence class.** `static-inspection` of
`scripts/verify-advisory-stress-test.sh` lines 158-201.

**Suggested remediation.** Extend the failure message to include a
column-count diagnostic ("expected 4 columns, got N"). 2-line fix.

---

### CLAUDE-PEER-M3 — Phase 6 verify-self-review-caveat.sh no-op message is correct but framework.md P13 was downgraded from MUST to SHOULD in v1.3 + the mechanical gate now enforces MUST-style frontmatter

**Finding.** `framework.md § P13` says `self_review: true` frontmatter
is SHOULD (per v1.3 R-32 doctrine narrowing that accommodated the
enforcement gap). Phase 6 `verify-self-review-caveat.sh` is the
mechanical closure that enforces the frontmatter declaration as a MUST
whenever `self_review_caveats[]` is declared + on-disk artifact matches
(script lines 207-228: FAIL if `self_review_caveats[]` + matching
artifact lacks `self_review: true`). This is the v1.4 promotion of the
v1.3 SHOULD to a MUST under a narrow condition. Neither framework.md §
P13 nor CHANGELOG § 6.2 explicitly calls out the MUST-reinstatement
under the caveat-declared condition — the release reader is left to
infer it from the mechanical check.

**Evidence class.** `static-inspection` of framework.md § P13 (line
358+) + `scripts/verify-self-review-caveat.sh` lines 1-46.

**Suggested remediation.** Add a sentence to framework.md § P13 or
CHANGELOG § 6.2: "Phase 6 `verify-self-review-caveat.sh` re-promotes
the frontmatter attestation to MUST whenever the manifest declares
`self_review_caveats[]`." 1-sentence clarification.

---

## 5. Reachability gaps

None. For each new v1.4 validation rule:

| Rule | Triggering input citation |
|------|---------------------------|
| `verify-watch-item.sh` section-presence | `manifest/example-manifest.yaml` line 353 `watch_item:` triggers the script's manifest-scan; `d8-runtime-state` dispatch artifacts under `review-board/.prompts/d8-runtime-state-B.1-*` are candidate review artifacts (not currently co-located with watch-item declaration but the pattern is reachable with a v1.4-shaped deliverable manifest + review artifacts). |
| `verify-watch-item.sh` CLEAN/BREACHED token | `examples/verify-watch-item-fixture.py` contains 10 cases incl. section-present-no-token FAIL case (verified via direct-run green). |
| `verify-self-review-caveat.sh` Part A | `examples/verify-self-review-caveat-fixture.py` 11 cases incl. caveat-without-frontmatter FAIL (direct-run PASS). |
| `verify-advisory-stress-test.sh` Part A section | `manifest/example-manifest.yaml` lines 363-367 declare `advisory_sidecars[]`; the script's Part-B manifest-level check fires (no-op verified). Fixture: `examples/verify-advisory-stress-test-fixture.py` 15 cases incl. missing-checkbox FAIL (direct-run PASS). |
| `verify-advisory-stress-test.sh` Part B | Same fixture covers sidecar-in-model-assignments collision. |

All four new rules are reachable end-to-end via the bundled fixtures.
Rule reachability holds.

---

## 6. Positive observations

- **Phase 3 mini-board discipline.** 5 rounds to Approve (r1 Needs-
  fixes → F1-F4 → r2 Needs-fixes → F5-F8 → r3 Needs-fixes + Path C
  directive + F9-F13 → r4 cross-lens split → F14 → r5 Approve) with
  14 fix-commits is well-paced, diminishing-returns-signal explicit
  at r5 (`verdict-r5.md` lines 109-118: "the severity of findings
  decreased monotonically across rounds. By r4, codex's blockers were
  1-line textual items. By r5, zero blockers from either lens.
  Stopping signal confirmed."). Path C defer framing for MB-R3-02 is
  intellectually honest — not silent omission, but explicit scoped
  defer with 3-surface documentation (scope-candidates + build-plan
  + template callout).

- **Walkthrough byte-identity discipline holds.** `sha256sum` of
  `examples/walkthrough-mini-deliverable.md` at HEAD equals
  `git show 1a1d9e5:frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md`
  — the 5-release (v1.0.0 → v1.4.0) byte-unchanged claim is directly
  verifiable. Direct-run confirmed.

- **Phase 3 / Phase 6 co-evolution.** Template 06 `## Watch-item
  re-attestation` heading literal at line 242 matches
  `HEADING_RE = r"^## Watch-item re-attestation\b"` at
  `verify-watch-item.sh` line 89; the S5-frozen 4-column header at
  Template 06 line 354 matches the
  `FROZEN_COLUMN_HEADER` literal at `verify-advisory-stress-test.sh`
  line 102. Template + script co-evolve correctly.

- **Schema additivity holds across 6 bundle versions.**
  `verify-schema.sh` OK at HEAD; both bundled example manifests (v1.0
  shape + v1.1 user-facing shape) validate under the v1.4 schema
  unchanged. `verify-version-bump.sh` OK: v1.4.0 is in the manifest_
  version enum, all 6 prior versions preserved.

- **CHANGELOG declarative-only warning table is honest.** Lines 27-43
  explicitly enumerate `composition_targets[]` +
  `Template 20 injection_readiness` + `Template 15
  clarification_artifacts[].injection_ready` as declarative-only with
  "mechanical consumer is v1.4.1 scope" explicit. The three known
  limits (SC-1.4.1-01 / -02 / -03) cross-reference correctly between
  CHANGELOG + ROADMAP + `docs/v1.4.1-scope-candidates.md`.

- **Atom doc itself is well-authored** (separate from B2 location
  concern). `docs/atom/two-phase-commit-lifecycle-pattern.md` is
  80+ lines of structured canonical-pattern prose with Phase 1 /
  Phase 2 separation + retry semantics. Self-contained reading
  holds; B2 is only about its location within bundle, not its
  content quality.

- **Phase 5 S8 anchor-parity.** Opt-in `anchor_parity_strict:` field
  is a clean pattern — default false preserves v1.0-v1.3 behavior;
  true enables mechanical §11/§18 set-equality; "heuristic drift
  without breaking legacy compatibility" framing correctly described
  by gemini-adversarial GEMINI-ADV positive observation.

- **Phase 5 S13 token catalog extensions** land under Category 4
  Tooling with orchestrator-only annotation — follows v1.1.1 C-2
  pattern (orchestrator-only suppression) correctly.

---

## 7. Review evidence log

**Commands run (direct-run):**
- `git rev-parse HEAD` → `b581a1179e1dc0faf20de92b50e605166f21ed89`.
- `git log --oneline main..frameworks/llm-dev-v1.4 | wc -l` → 54 +
  2 Phase-7 = 56 commits.
- `bash frameworks/llm-dev-v1/scripts/verify-all.sh` → **FAILED** at
  `verify-family-dispatch.sh` step (CLAUDE-PEER-B1 evidence).
- `shasum -a 256 frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md`
  → `49dfcc7514da2e9a637a74b0195771da8e78b949fd2d28c92cc34a1fe44bd899`
  matches `git show 1a1d9e5:...` (byte-identity confirmed).
- `find /Users/jonathanoh/johnny-os -name "two-phase-commit-lifecycle-pattern.md"`
  → only `/Users/jonathanoh/johnny-os/docs/atom/...` result
  (CLAUDE-PEER-B2 evidence).
- `grep -rn "two-phase-commit" frameworks/llm-dev-v1/` → 9 citations
  pointing at repo-level `docs/atom/...`.
- `grep -c "D[3-9]\b\|D1[012]\b" frameworks/llm-dev-v1/framework.md`
  → 32; `playbook.md` → 57. (CLAUDE-PEER-SF-1 evidence.)

**Files read (static-inspection):**
- `CHANGELOG.md`, `ROADMAP.md`, `README.md`, `PROVENANCE.md`,
  `framework.md` lines 480-736 (P15/P16/P17), `playbook.md` (grep
  for D8/D9/D11/D12 references + § Phase A direct-read / anchor
  sections).
- `templates/06-meta-consolidator.md` (Watch-item section 242-299 +
  Advisory stress-test section 330-410), `templates/20-d31-scope-
  refinement.md`, `templates/22-dn1-mini-escalation.md`,
  `templates/23-d31-review.md`, `templates/01-worker-session-
  contract.md` (M10 obligation lines 275-300).
- `manifest/deliverable-manifest.schema.yaml` (v1.4 additions
  lines 71-91 + advisory_sidecars lines 778-834 + watch_item
  lines 729-751 + sibling_deliverable_ids maxItems verification
  lines 562-590).
- `manifest/example-manifest.yaml` (watch_item line 353 +
  advisory_sidecars lines 363-367).
- `scripts/verify-watch-item.sh`, `scripts/verify-self-review-
  caveat.sh`, `scripts/verify-advisory-stress-test.sh`,
  `scripts/dispatch-family-review.sh` (M5 fallback lines 514-
  1012).
- `docs/v1.4.1-scope-candidates.md` (all three SC entries).
- `docs/atom/two-phase-commit-lifecycle-pattern.md` (first 80
  lines).
- `review-board/v1.4.0-release-dispatch-intent.yaml`,
  `review-board/v1.4.0-release-dispatch-result.yaml`,
  `review-board/v1.4.0-review-gemini-adversarial.md`.
- `review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-
  verdict-r5.md` (mini-board closing verdict for intellectual
  honesty / Path C framing assessment).

**Evidence class per finding:**
- CLAUDE-PEER-B1: direct-run (verify-all.sh execution).
- CLAUDE-PEER-B2: direct-run (find + grep + ls).
- CLAUDE-PEER-SF-1: direct-run (grep counts).
- CLAUDE-PEER-SF-2: static-inspection (regex + template read) +
  direct-run (verify-watch-item.sh at HEAD).
- CLAUDE-PEER-SF-3: static-inspection (script + template read).
- CLAUDE-PEER-SF-4: direct-run (wrapper code path + fixture read).
- CLAUDE-PEER-SF-5: static-inspection (CHANGELOG / ROADMAP read).
- CLAUDE-PEER-M1: static-inspection (PROVENANCE).
- CLAUDE-PEER-M2: static-inspection (script read).
- CLAUDE-PEER-M3: static-inspection (framework.md + script read).

**Blocker-threshold note.** Per prompt rule ("anything ambiguous →
should-fix; err toward should-fix"), the two blockers above are
unambiguous:
- B1 is a direct-run contradiction of a load-bearing CHANGELOG
  claim; the mechanical check fails at HEAD.
- B2 is a landable-obligation contradiction — P17 cannot be
  satisfied by a fresh adopter as-written.

The four should-fixes (SF-1 through SF-4) are genuine partial-
enforcement gaps documented as v1.4.1 candidates; Path C framing
holds (confirms `docs/v1.4.1-scope-candidates.md` intellectual
honesty).

**Scope-discipline note.** MB-R3-02 Path C defer is an accepted
known limit (SC-1.4.1-01, committed v1.4.1 closure); I do NOT
re-litigate it. SF-R3-02 privacy-signal residuals (SC-1.4.1-02)
and M1-GATE-ENFORCEMENT (SC-1.4.1-03) are candidate-only v1.4.1
defers + surfaced as SF-3 above only where a new mechanical-
enforcement observation holds.
```

## Reference §3 — Codex alignment verdict (source lens)

```markdown
---
id: llm-dev-v1.4.0-spec-codex-alignment
deliverable_id: llm-dev-v1.4.0
phase: spec
role: alignment
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# Codex Alignment Review — v1.4.0 Framework Release

## 1. Overall verdict

`Needs-fixes`

The largest claim-vs-reality gap is release readiness: the release docs already say the conformance suite is green and the cross-family release board is complete, but the branch under review does not satisfy either claim. There is also one approved-build-plan drift (`composition_targets`) and a smaller audit-trail overcount in the Phase 3 mini-board summary.

## 2. Per-alignment-check table

| # | Check | Status | Evidence |
|---|---|---|---|
| 1 | CHANGELOG-to-commit alignment | PARTIAL | The v1.4 commit chain cleanly maps the shipped rows (`abe665c`, `5271e95`, `3f0d9b0`, `ac54fe0`, `b73c519`, `6e4eb90`, `3e08858`, `83a4691`, `2f9bf63`, `1809727`, `4093c59`, `ef1d094`, `fcfff1d`, `2b6ca47`, `725c7e2`, `df40f62`, `b3d3456`, `6b99ef0`, `308ff50`, `ef7beef`, `b581a11`), matching the CHANGELOG’s row IDs at `frameworks/llm-dev-v1/CHANGELOG.md:61-89`. Two file-surface claims drift: row 3.4 cites `playbook.md` and row 4.2 cites `templates/07-final-approval-gate.md`, but the row commits do not touch those files (see evidence log `git show --name-only ...`). |
| 2 | ROADMAP-to-build-plan alignment | PASS | `frameworks/llm-dev-v1/docs/v1.4-build-plan.md:87-95` and `frameworks/llm-dev-v1/ROADMAP.md:316-370` both reconcile to 20 items across 7 phases with the same phase decomposition. |
| 3 | Schema-to-CHANGELOG alignment | PASS | CHANGELOG claims the enum widen at `frameworks/llm-dev-v1/CHANGELOG.md:91-95`; the schema includes `"1.4.0"` at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:174-187`; `frameworks/llm-dev-v1/scripts/verify-version-bump.sh:42-103` passes on this branch (see evidence log). |
| 4 | Build-plan-to-files alignment | FAIL | Approved build-plan row 2.3 requires `verify-artifact-paths.sh` to honor `composition_targets[]` semantics at `frameworks/llm-dev-v1/docs/v1.4-build-plan.md:225-232`, but the shipped release notes explicitly say no such consumer ships in v1.4 at `frameworks/llm-dev-v1/CHANGELOG.md:32-35`, and `frameworks/llm-dev-v1/scripts/verify-artifact-paths.sh:1-106` contains no `composition_targets` handling. |
| 5 | Deferred-list alignment | PASS | The deferred categories line up across `frameworks/llm-dev-v1/CHANGELOG.md:120-129`, `frameworks/llm-dev-v1/ROADMAP.md:396-406`, `frameworks/llm-dev-v1/docs/v1.4-build-plan.md:669-679`, and the aggregate retro’s first-cut scope envelope at `docs/retros/phase-2-build-retro.md:1122-1175`. The scoped MB-R3-02 carry-forward is explicitly tracked in `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:26-124`. |
| 6 | Backward-compat claim | PASS | CHANGELOG non-goals at `frameworks/llm-dev-v1/CHANGELOG.md:18-24` match the bundled example manifests staying at `frameworks/llm-dev-v1/manifest/example-manifest.yaml:16` and `frameworks/llm-dev-v1/manifest/example-user-facing-manifest.yaml:18`. `bash frameworks/llm-dev-v1/scripts/verify-schema.sh --manifest ...` passes for both examples (see evidence log). |
| 7 | Walkthrough byte-unchanged claim | PASS | The claim appears at `frameworks/llm-dev-v1/CHANGELOG.md:21-24`. Direct-run diff from `1a1d9e5` to the working tree was empty (`git show 1a1d9e5:frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md | diff - frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md`). |
| 8 | `verify-all.sh` green claim | FAIL | CHANGELOG claims the conformance suite is green at `frameworks/llm-dev-v1/CHANGELOG.md:97-106`, and ROADMAP repeats that at `frameworks/llm-dev-v1/ROADMAP.md:376-378`, but `bash frameworks/llm-dev-v1/scripts/verify-all.sh` exits 1 on this branch. The failing cause is the release-board dispatch result: `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml:31-38` records `evidence_cap_violations: 1` and `status: failed`, which `frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh:560-562,733-753` treats as a hard failure. |
| 9 | Phase 3 mini-board trail claim | PARTIAL | The trail exists, and the closing r5 meta verdict is `Approve` at `frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-verdict-r5.md:1-15`. The round files on disk cover r1–r5 progression, including codex r5 and final meta r5. But the artifact-count/location claim at `frameworks/llm-dev-v1/CHANGELOG.md:108-118` is overstated: direct-run counted 16 files in `review-board/v1.4-phase-3-checkpoint/`, 9 prompts in `review-board/.prompts/`, and 18 raw captures in `review-board/.raw/`, not “21 verdict artifacts + 9 ... prompts + 20 raw ... captures” under the checkpoint directory. |
| 10 | MB-R3-02 defer framing | PASS | Path C framing is consistent across `frameworks/llm-dev-v1/CHANGELOG.md:45-55,108-118`, `frameworks/llm-dev-v1/ROADMAP.md:341-345,380-388`, `frameworks/llm-dev-v1/docs/v1.4-build-plan.md:699-759`, and `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md:26-124`: same residual, same declarative-only window, same committed 5-step `verify-p3.sh` closure for v1.4.1. |
| 11 | M8 dogfood claim for Phase 7 | PASS | The dispatch intent carries explicit `artifact_root:` at `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-intent.yaml:34-43`, and the produced result entry reflects that root via `prompt_path`, `raw_output_path`, and `artifact_path` at `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml:22,29,36`. The verifier’s M8 handling is wired at `frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh:392-425,820-855`. |
| 12 | Rule reachability — `watch_item` | PASS | Schema entry documents the field and its mechanical consumer at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:729-749`; `frameworks/llm-dev-v1/scripts/verify-watch-item.sh:5-8,147-148,185-203` resolves and enforces it. |
| 13 | Rule reachability — `advisory_sidecars` | PASS | Schema entry documents the field and its mechanical consumer at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:778-803`; `frameworks/llm-dev-v1/scripts/verify-advisory-stress-test.sh:5-27,252-258` resolves it and `:263-280` enforces the consolidator-side checks. |
| 14 | Rule reachability — `composition_targets` | PARTIAL | The schema documents `composition_targets` as declarative-only in v1.4 at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:266-294`, and `frameworks/llm-dev-v1/scripts/verify-schema.sh:17-45` validates its shape. But no live semantic validator consumes it, matching the declarative-only note at `frameworks/llm-dev-v1/CHANGELOG.md:32-35`. |
| 15 | Rule reachability — `anchor_parity_strict` | PASS | Schema entry is at `frameworks/llm-dev-v1/manifest/deliverable-manifest.schema.yaml:753-776`; the live consumer is `frameworks/llm-dev-v1/scripts/verify-p3.sh:572-655`. |

## 3. Preserved-blocker findings

### CODEX-ALIGN-B1 — Release docs claim a green conformance suite, but the branch’s suite is red

`frameworks/llm-dev-v1/CHANGELOG.md:97-106` states the v1.4 conformance suite is green, and `frameworks/llm-dev-v1/ROADMAP.md:376-378` says the suite stayed green through Phase 6 close. Direct-run evidence contradicts that on HEAD: `bash frameworks/llm-dev-v1/scripts/verify-all.sh` exits non-zero because `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml:31-38` records a failed Gemini adversarial release-board dispatch (`evidence_cap_violations: 1`, `status: failed`), and `frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh:560-562,733-753` treats that as a hard FAIL.

This is merge-blocking. A release document cannot claim a green mechanical gate while the gate is observably red.

### CODEX-ALIGN-B2 — ROADMAP “Exit criteria met” claims a completed release board that does not yet exist on disk

`frameworks/llm-dev-v1/ROADMAP.md:408-415` claims the full 3-family board completed, the canonical verdict exists at `v1.4.0-spec-verdict.md`, and the reviewer-of-reviewer audit exists at `v1.4.0-gemini-audit.md`. But the release dispatch intent still marks the codex alignment, canonical consolidator, and gemini audit dispatches as pending at `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-intent.yaml:74-99,134-191`, while the result file only contains a single failed Gemini adversarial entry at `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml:1-38`.

Direct-run directory inspection shows only:

- `v1.4.0-release-dispatch-intent.yaml`
- `v1.4.0-release-dispatch-result.yaml`
- `v1.4.0-review-claude-peer.md`
- `v1.4.0-review-gemini-adversarial.md`

No `v1.4.0-spec-verdict.md` or `v1.4.0-gemini-audit.md` exists yet. This is merge-blocking because the ROADMAP currently asserts release authorization that has not happened.

## 4. Should-fix

### CODEX-ALIGN-SF1 — `composition_targets[]` shipped below the approved build-plan acceptance bar without plan reconciliation

The approved build plan says Phase 2 row 2.3 should land semantic handling in `verify-artifact-paths.sh` at `frameworks/llm-dev-v1/docs/v1.4-build-plan.md:225-232`. The shipped release explicitly downgrades the field to declarative-only at `frameworks/llm-dev-v1/CHANGELOG.md:32-35`, and the script has no such handling at `frameworks/llm-dev-v1/scripts/verify-artifact-paths.sh:1-106`.

Because the release notes are honest to adopters about the declarative-only status, this is not a preserved blocker. But the approved build plan and shipped release should be reconciled before merge.

### CODEX-ALIGN-SF2 — Phase 3 mini-board trail counts and locations are overstated in the CHANGELOG

`frameworks/llm-dev-v1/CHANGELOG.md:108-113` says the trail is preserved at `review-board/v1.4-phase-3-checkpoint/` with “21 verdict artifacts + 9 wrapper-canonical prompts + 20 raw stdout/stderr captures.” Direct-run counts on this branch show 16 files in the checkpoint directory, 9 prompts in `review-board/.prompts/`, and 18 raw captures in `review-board/.raw/`.

The trail itself is real, but the count/location prose should be corrected so the audit trail description is exact.

## 5. Minor

### CODEX-ALIGN-M1 — Release stamping is still placeholdered

Both release surfaces still say `PR #TBD` / `merge TBD` while marked Released: `frameworks/llm-dev-v1/CHANGELOG.md:6` and `frameworks/llm-dev-v1/ROADMAP.md:308,416`. If these docs stay pre-stamped during review-board work, they should not also assert final release authorization.

### CODEX-ALIGN-M2 — Two CHANGELOG file-surface citations drift from the actual commit/file trail

Row 3.4 at `frameworks/llm-dev-v1/CHANGELOG.md:69` cites `playbook.md`, but the M1 row commit is `2f9bf63` and the advisory doctrine lives in `framework.md` / Template 06, not the playbook. Row 4.2 at `frameworks/llm-dev-v1/CHANGELOG.md:71` cites `templates/07-final-approval-gate.md`, but the M7 row commit is `4093c59` and the anchor-coverage implementation lives in `playbook.md` / `templates/13-implementation-author.md`.

### CODEX-ALIGN-M3 — The build-plan appendix’s Phase 3 trail note is stale against the preserved r5 close

`frameworks/llm-dev-v1/docs/v1.4-build-plan.md:793-820` still narrates the mini-board as three rounds with r4 pending, while the preserved trail now closes at r5 Approve (`frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint/v1.4-phase-3-checkpoint-verdict-r5.md:1-15`).

## 6. Positive observations

- The scope-count reconciliation is solid: the build plan and ROADMAP both land on the same 20 items across 7 phases.
- The schema-version widen is correct and mechanically verified; `verify-version-bump.sh` passed and the enum preserves all historical released versions.
- The backward-compat examples held: both bundled example manifests validate, and the walkthrough diff against `1a1d9e5` is empty.
- MB-R3-02 is not silently omitted. The residual, risk, and v1.4.1 closure path are documented consistently across the build plan, CHANGELOG, ROADMAP, and `v1.4.1-scope-candidates.md`.

## 7. Review evidence log

- Context / branch:
  - `ontos map`
  - `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`
  - Result: branch `frameworks/llm-dev-v1.4`, HEAD `b581a1179e1dc0faf20de92b50e605166f21ed89`
- Approved-doc reads:
  - `sed -n '1,260p' frameworks/llm-dev-v1/docs/v1.4-build-plan.md`
  - `sed -n '1,260p' docs/proposals/2026-04-23_v1.4-framework-build-scope.md`
  - `sed -n '1,320p' docs/retros/phase-2-build-retro.md`
  - `sed -n '1,320p' frameworks/llm-dev-v1/CHANGELOG.md`
  - `sed -n '1,320p' frameworks/llm-dev-v1/ROADMAP.md`
- Commit-chain checks:
  - `git log --oneline --reverse 9610fc8..HEAD -- frameworks/llm-dev-v1`
  - `git show --name-only --format='format:%H %s' --stat=0 abe665c ee4e517 5271e95 3f0d9b0 ac54fe0 b73c519 6e4eb90 3e08858 83a4691 2f9bf63 1809727 4093c59 ef1d094 fcfff1d 2b6ca47 725c7e2 df40f62 b3d3456 6b99ef0 308ff50 ef7beef b581a11`
- Mechanical verification:
  - `bash frameworks/llm-dev-v1/scripts/verify-version-bump.sh` → PASS
  - `bash frameworks/llm-dev-v1/scripts/verify-schema.sh --manifest frameworks/llm-dev-v1/manifest/example-manifest.yaml` → PASS
  - `bash frameworks/llm-dev-v1/scripts/verify-schema.sh --manifest frameworks/llm-dev-v1/manifest/example-user-facing-manifest.yaml` → PASS
  - `bash frameworks/llm-dev-v1/scripts/verify-all.sh` → FAIL on `verify-family-dispatch.sh`
- Walkthrough invariant:
  - `git show 1a1d9e5:frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md | diff - frameworks/llm-dev-v1/examples/walkthrough-mini-deliverable.md` → empty output
- Release-board state:
  - `ls -1 frameworks/llm-dev-v1/review-board/v1.4.0-*`
  - `nl -ba frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-intent.yaml | sed -n '1,220p'`
  - `nl -ba frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml | sed -n '1,120p'`
- Phase 3 trail counts:
  - `find frameworks/llm-dev-v1/review-board/v1.4-phase-3-checkpoint -maxdepth 1 -type f | wc -l` → `16`
  - `find frameworks/llm-dev-v1/review-board/.prompts -maxdepth 1 -type f | rg 'v1\\.4-phase-3-checkpoint' -n -c` → `9`
  - `find frameworks/llm-dev-v1/review-board/.raw -maxdepth 1 -type f | rg 'v1\\.4-phase-3-checkpoint' -n -c` → `18`
```

## Reference §4 — Gemini adversarial verdict (source lens)

```markdown
I have completed the Adversarial Review for the `llm-dev-v1.4.0` framework bundle release.

The verdict artifact has been written to the required path:
`frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md`

### Summary of the Adjudication
- **Verdict:** `Needs-fixes`
- **Blockers (GEMINI-ADV-B01 to B03):** Discovered mechanical check bypasses for both `verify-watch-item.sh` (regex token-smuggling) and `verify-advisory-stress-test.sh` (shape checking drift and prose-attested non-cardinality bypass).
- **Should-fixes (GEMINI-ADV-SF01 to SF02):** Identified edge cases for M5 fallback-chain provider smuggling and M8 containment directory traversal.
- **Scope-Boundary (SC-1.4.1-01):** Treated the D.3.1 injection-readiness defer exactly as expected for a candidate window (v1.4 gap acknowledged leading to a mechanical closure in v1.4.1).
- **Strict Evidence Labeling:** Every occurrence of labels (`static-inspection` and `direct-run`) strictly adheres to backtick-fencing to guarantee clean downstream validation runs (F21 scan), and the artifact operates cleanly within the `static-inspection` evidence cap.

The review is now concluded and the file is securely positioned for the Phase 7 release board pipeline without requiring any direct repository mutations.
```

## Reference §5 — Fix-pass response doc

```markdown
---
id: llm-dev-v1.4.0-spec-verdict-response
deliverable_id: llm-dev-v1.4.0
phase: spec
role: fix-author-response
family: claude
responds_to:
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-claude-peer.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md (r1 quarantined; r2 at current artifact path)
status: fix-pass-r1-landed
---

# v1.4.0 Release Review Board Response — Phase 7 Fix-Pass r1

Orchestrator-authored fix-pass response doc per v1.3 precedent
(`frameworks/llm-dev-v1/review-board/v1.3.0-spec-verdict-response.md`
shape). Tables the Wave 1 lens findings, the fix-pass r1 disposition
per finding, and the commit SHAs closing each accepted blocker /
should-fix.

## Wave 1 verdict summary

| Lens | Family | Verdict | Blockers | Should-fix | Minor |
|------|--------|---------|----------|------------|-------|
| Peer | claude (Agent-tool dispatch) | Approve-with-fixes | 2 | 5 | 3 |
| Alignment | codex (wrapper dispatch) | Needs-fixes | 2 | 2 | 3 |
| Adversarial | gemini (wrapper dispatch, r1 cap-violation quarantined; r2 re-dispatched post-fix) | Needs-fixes (r1) | 4 | 2 | 1 |

**Dispatch provenance note.** Claude peer dispatch used Agent-tool
(subagent_type=Explore) instead of `scripts/dispatch-family-review.sh`
because the hardened wrapper's binary-basename allowlist
(`^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$`)
rejects the local Claude CLI install's versioned native binary
(`/Users/jonathanoh/.local/share/claude/versions/2.1.119` — basename
`2.1.119` has no `claude` stem). v1.3.0 precedent established the
Agent-tool dispatch path for Claude family (v1.3.0 dispatch intent
line 25-26: "Claude re-review for remediation scope is a separate
session — family: claude stays on Agent-tool dispatch and does NOT
flow through this wrapper file"). Framework friction captured as
potential future tightening (wrapper allowlist widen OR Claude CLI
install path normalization); NOT blocking v1.4.0 release.

## Per-finding closure table

### Preserved blockers (4 distinct; 1 cross-lens convergent)

| ID | Lens | Finding | Disposition | Closure commit / action |
|----|------|---------|-------------|-------------------------|
| **CLAUDE-PEER-B1** ≡ **CODEX-ALIGN-B1** | Peer + Alignment (cross-lens) | `verify-all.sh` not green at HEAD — Gemini r1 dispatch status=failed + evidence_cap_violations=1 contradicts CHANGELOG "green throughout the build" claim | **ACCEPTED — FIX-PASS** | Quarantine Gemini r1 artifacts (`review-board/_invalidated/v1.4.0-review-gemini-adversarial-cap-violation-r1.*` + result-entry moved to `_invalidated/v1.4.0-gemini-adversarial-cap-violation-r1.yaml`); update Gemini prompt with R-17 backtick convention for evidence-class literals in recommendation phrasing (SC-1.4.1-06 candidate); re-dispatch Gemini r2. Post-fix: `verify-all.sh` green. Commit: fix-pass r1 (this commit). |
| **CLAUDE-PEER-B2** | Peer | Framework.md P17 atom-doc citation points OUTSIDE the framework bundle (`docs/atom/two-phase-commit-lifecycle-pattern.md` at repo-root); breaks bundle self-contained contract (README line 83-84) | **ACCEPTED — FIX-PASS** | `git mv docs/atom/two-phase-commit-lifecycle-pattern.md frameworks/llm-dev-v1/docs/atom/two-phase-commit-lifecycle-pattern.md`. PROVENANCE.md normative list extended to include `docs/atom/*.md` as v1.4+ bundle-internal normative path. 9 existing in-bundle citations (framework.md P17 line 706 + 736, Template 01 line 281, CHANGELOG row 4.3, ROADMAP v1.4.0 §, v1.4-build-plan.md lines 415 + 462) resolve bundle-relative post-move; no citation rewrites required. Commit: fix-pass r1. |
| **CODEX-ALIGN-B2** | Alignment | ROADMAP v1.4.0 "Exit criteria met" section claims completed board + canonical + audit that don't yet exist on disk | **ACCEPTED — FIX-PASS** | Rewrote ROADMAP v1.4.0 § "Exit criteria met" → "Exit criteria (post-merge stamp workflow)" with Wave 1 / Phase 7.3 fix-pass r1 / Wave 2 canonical / Wave 3 audit progression + explicit merge gate language + post-merge stamp workflow section. Commit: fix-pass r1. |
| **GEMINI-ADV-B01** ≡ **CLAUDE-PEER-SF-2** | Adversarial + Peer (cross-lens) | Watch-item mechanical regex is structurally weak — passes section with bare `CLEAN` prose token, skips per-lens table + invariant enumeration | **DEFERRED — SC-1.4.1-04 committed** | New committed v1.4.1 scope candidate (cross-lens convergence → strong signal): tighten `verify-watch-item.sh` to require `\| Lens \| Status \|` table header + row count ≥ model_assignments family count + optional invariant-bullet check. ~20-30 lines Python + 3-5 fixture cases. v1.4 mechanical surface holds as minimum-viable; v1.4.1 adds structural enforcement on top of v1.4's declarative/template foundation. Known-limits table entry added to CHANGELOG. |
| **GEMINI-ADV-B02** | Adversarial | Advisory-sidecar cardinality laundering via role-name mutation (`adversarial-advisory` sidecar vs `adversarial` formal seat passes Part B tuple check) | **DEFERRED — SC-1.4.1-03 (extended)** | Already committed as v1.4.1 candidate (SC-1.4.1-03: M1-GATE-ENFORCEMENT advisory-sidecar four-OR entry gate mechanical verification). Cross-lens convergence with Claude peer SF-3 strengthens signal. CHANGELOG known-limit entry cross-references. |
| **GEMINI-ADV-B03** ≡ **CLAUDE-PEER-SF-4** | Adversarial + Peer (cross-lens) | M5 fallback-chain lacks provider-namespace validation on `candidate_model`; orchestrator can declare cross-provider model in `fallback_models[]` | **DEFERRED — SC-1.4.1-05 committed** | New committed v1.4.1 scope candidate (cross-lens convergence): per-family model-prefix allowlist in dispatch wrapper with fallback-retry rejection. ~20 lines + 3 fixtures. P14-adjacent closure. Known-limits table entry added to CHANGELOG. |
| **GEMINI-ADV-B04** | Adversarial | `sibling_deliverable_ids[]` maxItems: 2 applied globally retroactively invalidates compliant v1.2 manifests with 3 siblings | **DISMISSED — factually unreachable** | `sibling_deliverable_ids[]` is a v1.3+ field (schema description line 554: "v1.3+"). Pre-v1.3 manifests (v1.0 / v1.1 / v1.1.1 / v1.2) never had the field and therefore never had the field with ≥3 entries. A v1.2 manifest stamped `manifest_version: "1.2.0"` validates cleanly under v1.4 schema because optional absent fields are ignored. No backward-compat break. |

### Should-fix findings (10 across lenses; dispositioned per evidence-weight)

| ID | Lens | Finding | Disposition | Closure commit / action |
|----|------|---------|-------------|-------------------------|
| CLAUDE-PEER-SF-1 | Peer | framework.md + playbook.md carry 89 host-project D{n} deliverable-ID references (32 + 57) in normative files; verify-portability.sh doesn't flag them | **DEFERRED — v1.5 candidate** | Aligns with v1.5 spinoff-prep boundary audit (ROADMAP v1.5 § Cluster A "Boundary audit of the framework bundle for cross-references to paths/files/concepts outside the framework subdirectory"). D{n} references convert to abstract-pattern prose + HTML-comment provenance breadcrumbs during v1.5 extraction. Not blocking v1.4.0. |
| CLAUDE-PEER-SF-2 | Peer | Watch-item structural check weakness | **DEFERRED — SC-1.4.1-04 (see B01 above)** | Cross-lens convergent with Gemini B01. |
| CLAUDE-PEER-SF-3 | Peer | Advisory Part B lacks gate_prerequisites cross-check | **DEFERRED — SC-1.4.1-03 (extended)** | Cross-lens convergent with Gemini B02. |
| CLAUDE-PEER-SF-4 | Peer | M5 provider-namespace validation gap | **DEFERRED — SC-1.4.1-05 (see B03 above)** | Cross-lens convergent with Gemini B03. |
| CLAUDE-PEER-SF-5 | Peer | CHANGELOG / ROADMAP carry TBD stamps while marked "Released" | **PROCEDURAL — consistent with v1.3 precedent** | v1.3.0 CHANGELOG pattern: review-board runs pre-merge, stamps are post-merge. Claude peer acknowledges this is consistent with prior precedent; no framework fix required. Optional future v1.4.1+: narrow framework.md § Release discipline to explicitly document TBD-at-review-board-time as expected pattern. ROADMAP rewrite (B2 closure) additionally includes explicit "post-merge stamp workflow" subsection. |
| CODEX-ALIGN-SF1 | Alignment | `composition_targets[]` build-plan drift — v1.4 ships declarative-only when plan §2.3 specified mechanical consumer in verify-artifact-paths.sh | **DEFERRED — SC-1.4.1-08 committed** | New committed v1.4.1 scope candidate: extend verify-artifact-paths.sh to honor composition-target semantics. v1.4 declarative surface is the foundation v1.4.1 mechanical enforcement lands on top of. CHANGELOG known-limits table entry added. |
| CODEX-ALIGN-SF2 | Alignment | Phase 3 mini-board trail counts overstated in CHANGELOG (claimed 21/9/20; actual 16/9/18 per direct-run enumeration) | **ACCEPTED — FIXED** | CHANGELOG Phase 3 mini-board paragraph corrected (21 → 16; 20 → 18; directory locations clarified as checkpoint-dir vs `.prompts/` vs `.raw/`). |

### Minor findings (6 across lenses)

| ID | Lens | Finding | Disposition |
|----|------|---------|-------------|
| CLAUDE-PEER-M1 | Peer | PROVENANCE.md non-normative inventory frozen at v1.2 + missing v1.3 / v1.4 trails | **ACCEPTED — FIXED** — extended non-normative table with `v1.3-build-plan.md`, `review-board/v1.3.0-*`, `v1.4-build-plan.md`, `v1.4.1-scope-candidates.md`, `review-board/v1.4-phase-3-checkpoint/`, `review-board/v1.4.0-*`. |
| CLAUDE-PEER-M2 | Peer | Advisory-stress-test table frozen-header failure message ambiguous on extra columns | **DEFERRED — v1.4.1 minor polish** — 2-line diagnostic improvement; not worth a scope-candidate slot; batch with SC-1.4.1-03/04 extensions. |
| CLAUDE-PEER-M3 | Peer | framework.md P13 downgrade (MUST→SHOULD) vs Phase 6 mechanical re-promotion to MUST under `self_review_caveats[]` condition not explicitly called out | **DEFERRED — v1.4.1 doc clarification** — 1-sentence framework.md § P13 or CHANGELOG § 6.2 addition. Not blocking. |
| CODEX-ALIGN-M1 | Alignment | TBD stamps while marked Released | **PROCEDURAL — see CLAUDE-PEER-SF-5** — ROADMAP rewrite (B2 closure) documents post-merge stamp workflow explicitly. |
| CODEX-ALIGN-M2 | Alignment | CHANGELOG row 3.4 + row 4.2 file-surface citation drifts | **ACCEPTED — FIXED** — Row 3.4 removed `playbook.md` (M1 commit `2f9bf63` touched templates/06 + framework.md only). Row 4.2 removed `templates/07-final-approval-gate.md` (M7 commit `4093c59` touched playbook.md + templates/13-implementation-author.md). |
| CODEX-ALIGN-M3 | Alignment | v1.4-build-plan.md appendix narrates mini-board as r3/r4 pending; preserved trail closed at r5 | **ACCEPTED — build plan is historical at Commit 0.3** — appendix narrative predates Phase 3 completion; trail artifact at `v1.4-phase-3-checkpoint-verdict-r5.md` is the current close-state source of truth. Not rewriting historical build plan. |

## New v1.4.1 scope candidates surfaced

Five new candidates added to
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`:

- **SC-1.4.1-04 (Committed)** — Watch-item structural table verification
- **SC-1.4.1-05 (Committed)** — M5 fallback-chain provider-namespace validation
- **SC-1.4.1-06 (Candidate)** — Wrapper F21 cap-scan + reviewer-prompt backtick convention
- **SC-1.4.1-07 (Candidate)** — Bundle self-containment verify-portability path-leakage check
- **SC-1.4.1-08 (Committed)** — `scope.composition_targets[]` mechanical consumer

The three `Committed` items (04, 05, 08) represent cross-lens
convergent declarative-to-mechanical tightening that should land
in v1.4.1 patch. The two `Candidate` items (06, 07) are framework-
friction observations that may bundle with v1.4.1 or defer to v1.5.

## Re-dispatch provenance

**Gemini adversarial r1 (quarantined).**
- Artifact: `review-board/_invalidated/v1.4.0-review-gemini-adversarial-cap-violation-r1.md`
- Raw stdout: `review-board/_invalidated/v1.4.0-review-gemini-adversarial-cap-violation-r1.raw.txt`
- Raw stderr: `review-board/_invalidated/v1.4.0-review-gemini-adversarial-cap-violation-r1.stderr.txt`
- Dispatch-result entry: `review-board/_invalidated/v1.4.0-gemini-adversarial-cap-violation-r1.yaml`
- Reason: `evidence_cap_violations: 1` from unfenced prose mentions of
  `direct-run` in SF01 + M01 recommendation phrasing (wrapper's F21
  scan correctly fired on prose; Gemini's intent was recommendation,
  not evidence claim).

**Gemini adversarial r2 (re-dispatch post-fix).**
- Prompt update: backtick-fenced evidence-class literal convention
  added (R-17 scan strips fenced code spans; prose label mentions in
  recommendations must use backticks).
- Dispatch-id reused: `llm-dev-v1.4.0-gemini-adversarial` (same
  intent entry; fresh result entry appended after quarantine).
- Expected artifact: `review-board/v1.4.0-review-gemini-adversarial.md`
  (fresh).
- Post-r2 dispatch-result: status=completed + evidence_cap_violations=0
  (verified by verify-family-dispatch.sh).

## Canonical verdict + audit cadence

On fix-pass r1 commit land + `verify-all.sh` green:

1. **Wave 2 canonical consolidator** — dispatch Codex (direct-run)
   to author `review-board/v1.4.0-spec-verdict.md` per Template 06
   (meta-consolidator). Consumes all 3 lens verdicts + this response
   doc + the accepted fixes. Expected verdict: Approve (2 blockers
   closed + 4 scope-deferred + 4 text-fixes landed).
2. **Wave 3 reviewer-of-reviewer audit** — dispatch Gemini (static-
   inspection) to author `review-board/v1.4.0-gemini-audit.md` per
   audit contract (7 axes). Expected: Concur.
3. **Merge gate** — Approve + Concur + `verify-all.sh` green →
   `gh pr create` + `gh pr merge` (new PR per memory
   `feedback_create_pr_means_new_pr`).
4. **Post-merge** — CHANGELOG + ROADMAP + retro stamps updated with
   actual PR# / merge SHA; `ontos log -e "v1-4-0-release"` archive.

## Scope-discipline attestation

- Path C defer framing for MB-R3-02 (SC-1.4.1-01) HELD across Wave 1 —
  all three lenses accept declarative-only window with v1.4.1 closure
  commitment; no lens demanded pulling mechanical enforcement forward.
- Gemini B04 (sibling_ids maxItems) dismissed on direct-run factual
  grounds, NOT hidden under defer framing. Intellectual honesty
  preserved — a dismissed finding is marked dismissed, not silently
  accepted.
- New scope candidates (SC-1.4.1-04 / -05 / -06 / -07 / -08) all
  surfaced at this review board; each is traceable to a specific lens
  finding with evidence citation. No scope creep from fix-pass.
- 10 should-fix + 6 minor findings dispositioned explicitly — 4
  ACCEPTED-FIXED (SF2 + M1 + M2 + [Wave-1 closures]), 6 DEFERRED with
  named scope-candidates, 6 PROCEDURAL / minor-polish.
```

## Reference §6 — Release context

- **CHANGELOG.md v1.4.0 entry:** see
  `frameworks/llm-dev-v1/CHANGELOG.md` top-of-file v1.4.0 section.
- **ROADMAP.md v1.4.0 Released section:** see
  `frameworks/llm-dev-v1/ROADMAP.md`.
- **Build plan scope-lock:**
  `frameworks/llm-dev-v1/docs/v1.4-build-plan.md` § Scope summary.
- **Known limits / accepted defers:**
  `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md` (SC-1.4.1-01
  committed; SC-1.4.1-02 + SC-1.4.1-03 candidates).

These context files are cited by the canonical verdict; you DO NOT
have access to them. Your audit judges the canonical against the
source lens verdicts only. If a canonical disposition rests on a
claim about a context file you cannot verify, either (a) accept the
citation if the source lenses agree, or (b) flag it as "requires
orchestrator direct-run confirmation" — do not attempt to verify
without repo access.

---

# Authoring instructions — closing notes

Your audit verdict is the final gate before merge. Be rigorous but
respect the ACCEPTED defer framing (SC-1.4.1-01/02/03). A Dissent
should be actionable — name the specific axis failure + what the
fix-pass must close.

Output strict frontmatter + body. Do NOT include `execution_provider`.
Do NOT run git commit. Do NOT write outside the allowed path. Exit
after writing.
