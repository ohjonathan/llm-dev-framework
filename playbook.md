---
id: playbook
version: 1.0.0
role: operator-guide
audience: [human-operator, orchestrator]
---

# Playbook — How to Run the Framework

This is the operator-facing guide. If you are the orchestrator LLM, you
primarily read `00-orchestrator-runbook.md`; this playbook is the human's
wiring map and the failure-mode catalog. Read it once end to end before
your first deliverable.

---

## 10-minute adoption

1. Copy `frameworks/llm-dev-v1/` into your repo (or git-submodule it).
2. Copy `tokens.md` to `tokens.local.md`. Fill in every "Example fill"
   column with your project's real values. Commit it.
3. Read `framework.md`. It's short. Principles P1–P12 are what your
   orchestrator and workers enforce.
4. Pick your starting point (next section).
5. Dispatch.

---

## Entry points — which template do I start from?

| Situation                                             | Start here                                  |
|------------------------------------------------------|---------------------------------------------|
| New direction / approach to validate before specifying | `16-proposal-review.md` (pre-A.proposal)    |
| Pile of findings / backlog to triage before specifying | `17-triage.md` (pre-A.triage)               |
| Deployed code to observe under a real-world run        | `18-validation-run.md` (pre-A.validation)   |
| New deliverable, nothing written yet                  | Draft a manifest (see `manifest/example-manifest.yaml`), then dispatch via `02-phase-dispatch-handoff.md` for phase A |
| Manifest already drafted, need to run a phase         | `02-phase-dispatch-handoff.md` — the orchestrator wraps it around the role template |
| A worker halted mid-phase                             | `11-continuation-prompt.md`                 |
| Need a review board on an artifact someone else wrote | `03`, `04`, `05` (+ `19` for user-facing) in parallel, then `06` to consolidate |
| Final sign-off before merge                           | `07-final-approval-gate.md`                 |
| Post-merge learnings                                  | `08-retrospective.md`                       |
| Incident in tooling / infra during a run              | `09-incident-postmortem.md`                 |
| Setting up the control-plane host                     | `10-infra-bootstrap.md`                     |
| Need to coordinate cross-deliverable continuity / release-line / halt-resume / stale-assumption / architectural fork | `24-meta-orchestrator-kickoff.md` (Meta Orchestrator pilot, v1.4.2+) |

---

## Composition — how templates stack

Every worker dispatch is a single prompt composed of four layers:

```
┌─────────────────────────────────────────────────────────┐
│ Dispatch preamble (from 02)                              │
│   ┌─────────────────────────────────────────────────────┐│
│   │ Worker session contract (from 01, inlined verbatim) ││
│   │   ┌─────────────────────────────────────────────────┘│
│   │   │ Role-specific wrapping (03–11)                    │
│   │   │   - Role definition                               │
│   │   │   - Lens / stance                                 │
│   │   │   - Output schema                                 │
│   │   │   - Role halt conditions                          │
│   │   └───────────────────────────────────────────────────┘
│   └─────────────────────────────────────────────────────┘
│ Runtime facts (branch, worktree, CLI drift, preflight)   │
└─────────────────────────────────────────────────────────┘
```

The orchestrator (loaded with `00-orchestrator-runbook.md`) does this
composition per dispatch. In v1 by hand; in v2 the manifest generator
emits each composed prompt.

---

## Phase 0 scope-audit (v1.3+)

Before dispatching Phase A, the orchestrator runs a **scope audit** to
catch scope-miss failures at manifest-draft time rather than at B / D
review time. This mechanizes the "manifest scope authoring
under-samples the real surface" pattern: folio slice 2 SCOPE-1
(provenance.py missed), slice 6a F-047 (cross-cutting regression files
missed), slice 6b.1 F-056 (gate-command paths typoed) — 3 slices of
the same root cause.

**Audit procedure.** For every primary identifier the deliverable
introduces or modifies (field name, function name, class name, error
code, CLI flag, schema key, env var, table name, ...):

```bash
# Full-repo grep for the identifier:
git grep -nE '<identifier>' -- . ':!docs/reviews/' ':!docs/retros/'

# Count callers / consumers / co-occurrences:
git grep -lE '<identifier>' | wc -l
```

Each hit is categorized:

- **In-scope.** Add to `scope.allowed_paths` in the manifest (or assert
  it is already covered by an existing pattern).
- **Out-of-scope but touched.** Add to `scope.forbidden_paths` so
  Phase C workers cannot silently modify it. Document the decision
  in the manifest's `summary` or `references`.
- **Latent / pre-existing.** Hit is unrelated to this deliverable;
  note in the tracker so reviewers do not flag it as a surface gap.

Persist the audit output as a tracker row (phase `0`, owner
`orchestrator`, evidence `direct-run`) before Phase A dispatches.
Reviewers at B.1 / D.2 consult the audit output when the review-lens
rubric asks "what else does this touch?" — the audit is the
authoritative answer, not the spec's prose.

**When to skip.** Lean renames (e.g., folio PROV-1) where every hit is
mechanically identical still benefit from the audit as a sanity check,
but the "categorize each hit" step collapses to a single row. Only
truly isolated deliverables with zero cross-file surface (a single
new module, no touched callers) can skip safely — and those are
rare.

Evidence: folio M-3 (promoted from B-1 on 3-slice recurrence);
folio §4 Pattern 3 (manifest scope authoring under-samples); D7
FL-gate-spec-scope (similar pattern on the review-gate side, covered
separately in Phase 5.5).

---

## Phase A — D8-publication-gap resolution (v1.4+, M4)

When a downstream deliverable's Phase-A spec needs to consume a
surface that an upstream foundation-tier deliverable (conventionally
"D8" — the first foundation-tier deliverable in a phase) did not
publish, the orchestrator MUST select ONE of three named resolution
paths. Selecting a fourth ad-hoc path is a framework violation:
each of the three paths was validated live in Phase 2 of JohnnyOS
across D9 / D11 / D12, and the taxonomy exists to prevent future
downstream deliverables from either re-inventing a fourth path or
defaulting to the heaviest.

### Three-branch decision tree

```
downstream deliverable needs an upstream-owned surface that
upstream did not publish in its frozen contract
 │
 ├── Path (a) — D.3.1 scope-refinement
 │     Condition: the ACCEPTANCE RULE in the downstream spec
 │     references an upstream surface that either does not exist
 │     or cannot be satisfied under strict reading. The spec text
 │     is the source of the gap — NOT the code, NOT the upstream
 │     deliverable's surface.
 │
 │     Action: orchestrator authors a D.3.1 scope-refinement artifact
 │     (Template 20) under user authorization at D.5 r1 halt-trigger-#8.
 │     The spec wording is clarified; no code moves; no upstream
 │     surface expands. See playbook § D.5 verifier halt for the
 │     full path-(a) decision tree.
 │
 │     Evidence: D9 D.3.1 canonical exemplar — § 8 wording required
 │     D9 to consume a D8-published factory that D8 § 16 did not
 │     publish; acceptance rule clarified to permit consuming D8-
 │     owned Default* implementations where D8 publishes no
 │     Protocol-returning factory.
 │
 ├── Path (b) — Downstream-compose (Template 21)
 │     Condition: the upstream deliverable HAS PUBLISHED sufficient
 │     primitives for the downstream to compose; the gap is that
 │     the downstream spec's current prose does not cite the
 │     narrow-composition precedent. The upstream's existing
 │     surface is adequate under a narrower reading.
 │
 │     Action: downstream spec adds a composition_targets[] entry
 │     (v1.4 schema; M9 commit 2.3) + a Template 21
 │     downstream-compose-rationale artifact citing the upstream's
 │     existing precedent. No upstream surface change; no D.3.1;
 │     no acceptance-rule change. The downstream composes narrowly
 │     with a single-line citation to the upstream's already-
 │     published shape.
 │
 │     Evidence: D11 A-r6 sanctioned direct-SQL precedent — D11
 │     needed to read job_runs.status='running' for lease reclaim;
 │     upstream (D8) had not published a Protocol-returning factory
 │     for this read. Instead of requesting a D8 surface change OR
 │     clarifying the acceptance rule, D11's A-r6 composed narrowly
 │     by citing D8 § 7.3's existing sanctioned direct-SQL precedent.
 │     No new D8 surface; no D.3.1.
 │
 └── Path (c) — D8.1 mini-escalation (Template 22)
       Condition: the upstream deliverable must publish a minimal
       new surface (a re-export, a one-line factory, a narrow
       boundary widening) because no existing upstream primitive
       suffices AND no narrower downstream reading satisfies the
       acceptance rule. The GAP is genuinely in upstream's surface.

       Action: upstream publishes a narrow surface addition under
       a D8.1 mini-escalation — a sanctioned, bounded D8-owned
       additive-only change. Authorized via the downstream
       manifest's scope.allowed_paths carve-out PLUS a one-line
       scope.forbidden_paths comment explaining the carve-out's
       scope. Template 22 captures the rationale + boundary +
       authorization.

       Evidence: D12 D.4 r2 D8.1 mini-escalation first live
       instance — D12 needed policy/__init__.py to re-export
       AuthorityAction; D8 had not published this. D8.1 added
       one-line re-export + manifest scope carve-out; no wider
       D8 rewrite.
```

### Selection rule (HARD)

1. **Prefer (b) over (c) where both satisfy.** Path (c) is
   inherently heavier — it changes upstream's surface. Path (b)
   leaves upstream unchanged and composes narrowly. If a narrow
   composition against existing upstream primitives suffices, take
   it. Only promote to (c) when narrow composition demonstrably
   cannot satisfy the acceptance rule.
2. **Prefer (a) only when spec wording is the source of the
   disagreement, not the code.** D.3.1 is a reading-clarification
   path. If the code is the problem (wrong implementation, missing
   upstream surface, etc.), D.3.1 is the WRONG path; return to (b)
   or (c) as appropriate.
3. **Do not invent a fourth path.** If none of (a), (b), or (c)
   satisfies, the deliverable's scope or upstream contract needs
   re-scoping at the project level — not a one-deliverable
   workaround. **HALT** and escalate to the user.

### Cross-references

- Path (a) full mechanics: playbook § D.5 verifier halt +
  Template 20 (`templates/20-d31-scope-refinement.md`) + retro §5 M2.
- Path (b) manifest declaration: schema
  `scope.composition_targets[]` (v1.4+; commit 2.3 b73c519) +
  Template 21 (`templates/21-downstream-compose-rationale.md`).
- Path (c) manifest authorization: downstream manifest
  `scope.allowed_paths` carve-out + `scope.forbidden_paths` comment
  + Template 22 (`templates/22-dn1-mini-escalation.md`).
- Retro §5 M4 + §9 guard-rails #7 / #11 / #16.

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M4 three-class D8-publication-gap taxonomy; D9 D.3.1 + D11 A-r6 + D12 D.4 r2 D8.1 live examples; v1.4 Phase 3 commit 3.3 (M4) -->

---

## Phase A — Direct-read discipline (v1.4+, M6)

Any A-round (spec author) or D.4 fix-author edit that references a
concrete downstream artifact MUST be accompanied by a direct-read
citation before the edit lands. The rule binds:

- Phase A spec-author workers (Template 12 wrapping Template 01).
- Phase D.4 fix-author workers (Template 14 wrapping Template 01).
- Orchestrator inline-edits of A-round or D.4 artifacts (the
  orchestrator is bound by its own prior-round authorization;
  inline edits inherit the authoring role's discipline).

### What counts as a downstream artifact

Every concrete reference to code or data committed elsewhere. The
canonical examples (from Phase 2 friction):

- Schema column or field name (e.g., `notifications.reason`).
- Enum value on a published contract (e.g.,
  `ApprovalStatus.PENDING`).
- Repository method signature or class constructor shape.
- Ops-file path, config path, or log-sink path.
- Substrate byte-budget or cardinality limit.
- Dispatched-CLI flag name.
- Module-export path, test-anchor name, or artifact path.
- Any other named citation to external committed state.

If the reference is purely internal to the edit's own file (same
spec section, same D.4 fix-summary), direct-read preflight is
not required (self-citation is tautological). The rule targets
cross-artifact references.

### Citation shape: the `cites:` block

Citations appear in ONE of two places:

1. **A-round note** for Phase A edits — append a `cites:` block to
   the A-round rationale prose. Reviewers at B.1 consult the
   `cites:` block during review.
2. **Commit message** for D.4 + orchestrator inline edits — embed
   a `cites:` block in the commit message body (after the summary
   paragraph, before the Co-Authored-By trailer).

Canonical shape:

```
cites:
  - file: <path>
    line: <line-number>
    claim: "<one-sentence paraphrase of what this citation supports>"
  - file: <path>
    line: <line-number>
    claim: "<...>"
```

The `claim:` field is load-bearing: it tells reviewers what the
citation is supposed to prove, so they can verify the cited
text actually supports it. A citation without a `claim` is
structurally incomplete; a citation with a `claim` that the
cited text does NOT support is a reviewer catch at B.1 or D.2.

### What to do when direct-read fails

If the referenced artifact does not exist yet (the file has not
been authored; the symbol is being added elsewhere in a parallel
deliverable; the substrate measurement cannot be obtained in
your environment): **HALT** and escalate to the orchestrator.
Do NOT write the reference from memory.

Writing from memory is the pattern that forced D10 to lose 3
A-rounds to `notifications.reason` column fiction + `boot.log`
path fiction + callback-byte-budget miss (D10 retro line 135+).
D8's `[REDACTED]` vs `<REDACTED:{kind}>` marker invention (D9
retro line 58) is the same shape. D11 A-r9 sed-shape prose edit
treating occurrences as localized rather than scanning ALL
"ONE direct-read" / "two sanctioned direct reads" phrasings is
the same shape surfacing at prose level.

### Orchestrator inline-edit authority

Orchestrators frequently make small inline edits to A-round spec
text between worker dispatches (typo fixes, cross-reference
updates, wording adjustments per reviewer feedback). The
direct-read discipline applies to these edits: if the inline
change introduces or modifies a reference to a concrete
downstream artifact, the orchestrator's commit message MUST
carry the `cites:` block. The orchestrator is NOT exempt — the
D10 3-round cost above was substantially orchestrator-authored
inline edits, not worker output.

### Enforcement surface (declarative in v1.4)

v1.4 ships this as doctrine + Template 01 halt condition +
playbook prose. A mechanical commit-message lint that rejects
edits touching spec §5 / §6 / §16 sections without a `cites:`
block is a v1.4.1 or adopter-side candidate (tracked in
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md` if the
mechanical check becomes a v1.4.1 commitment; otherwise
adopter-local `.pre-commit-config.yaml` extension).

Evidence: aggregate retro §5 M6 — D9 Rec #7 + D10 Rec #1
(D10's HIGHEST priority — "direct-run before spec edit") + D11
A-r9 prose-level manifestation + D8 redaction-marker invention.
Four-deliverable cross-convergent high-cost friction.

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M6 direct-read discipline; D9 Rec #7 + D10 Rec #1 (HIGHEST) + D11 A-r9 + D8 redaction-marker; v1.4 Phase 4 commit 4.1 (M6) -->

---

## Phase C — Anchors-at-first-commit (v1.4+, M7)

The Phase C implementation-author MUST land **all** spec § 18
test anchors on the **initial** C-close commit. D.4 back-filling
of spec-declared anchors is a symptom, not a pattern to
normalize: a healthy Phase C closes with every § 18 entry
resolving to concrete code + tests; a D.4 round then cleans up
reviewer findings, not anchor-coverage debt.

### The standard

Every anchor named in the spec's § 18 (test anchors / contract
enumeration) MUST be one of three states at C-close:

1. **Resolved to concrete code.** Anchor maps to a file:line
   citation — a test assertion, a symbol export, a
   configuration entry, whatever § 11 / § 18 specify. Evidence
   label: `direct-run`.
2. **Explicitly deferred with justification.** Anchor cannot
   land at this C-close (depends on a future deliverable's
   surface, requires a substrate unavailable in this
   environment, the contract bifurcates across v1.4 / v1.4.1
   scope). Justification appears in the C-close handoff note
   with a named reason + expected landing round.
3. **In-C-round correction.** Anchor was missed during initial
   code authoring + re-added within the same C-round before
   final commit. This is the natural "fix-before-ship" path;
   counts as resolved but flagged for retro.

**Forbidden state:** anchor listed in spec § 18 + silently
absent from the Template 13 § 11 Contract-enumeration table
at C-close. This is the D8 FL-C-under-tested pattern: 38 tests
at C-close grew to 831 by D.4 via back-filling because the
C-author chose "minimum-viable Phase C" over anchor coverage.
That trade ate 6 D.4 iterations (D8 retro). D9 hit the same
shape at smaller magnitude (79 → 88 tests across D.4; 9
back-filled). D10 hit an adjacent shape via command-surface
extrapolation (C-author added `/history` branch + no-arg
`/notification` list without spec authorization).

### Orchestrator enforcement at C-close

Before authorizing B.3 / D.2 review rounds, the orchestrator
reviews the C-close Template 13 § 11 Contract-enumeration
anchor-coverage table against spec § 18:

- Every § 18 anchor MUST appear in the table with state
  `resolved` or `deferred`.
- Deferrals MUST cite a reason + expected landing round.
- Silent omissions (anchor in § 18, absent from table) HALT
  the Phase C close. Orchestrator dispatches a Phase C
  continuation round to cover the gap before B.3 opens.

### D.6 pre-gate anchor-coverage metric

At D.6 gate evaluation, the gate runner SHOULD compute the
anchor-coverage ratio (anchors resolved at C-close + anchors
added in D.4 via back-filling, as a percentage of spec § 18
total). The metric is a **friction-log row, not a blocker gate**
— Phase C under-coverage does not fail D.6 directly, but it is
surfaced in the retro for the framework-learnings section and
in the orchestrator's D.6 report for future Phase C discipline
calibration.

```
## D.6 Anchor-coverage friction metric (v1.4+ M7)
- Spec § 18 total anchors: N
- Resolved at C-close:     M_initial
- Added via D.4 back-fill: M_d4
- Resolved ratio at C-close: M_initial / N
- Healthy threshold: ≥ 0.9 (heuristic; D9 was 0.90, D11 was ~1.0)
```

The metric tracks the quality of Phase C closure. Low ratios
(D8 ≈ 0.05 at C-close) correlate with multi-iteration D.4
loops. The ratio is a retro signal, not a pass/fail gate.

### Exception path

A Phase C deliverable genuinely cannot land all spec § 18
anchors when the anchor depends on a surface the deliverable
does not own + that surface is not yet published (the M4
three-class D8-publication-gap cluster handles the upstream-
surface cases). In these situations:

- Template 13 § 11 table carries the anchor with state
  `deferred` + justification prose.
- C-close handoff note enumerates deferred anchors + their
  landing plan (which round; which upstream dependency; if
  the upstream is an in-flight D8.1 mini-escalation, cite
  Template 22 artifact).
- D.2 reviewers verify deferral justifications are real (the
  upstream surface truly does not exist; the deliverable
  cannot be blamed for the gap).

Silent deferrals without documented justification are forbidden:
they masquerade as anchor coverage, breaking the metric.

Evidence: aggregate retro §5 M7 three-deliverable convergence
(D8 FL-C-under-tested 38→831, D9 79→88 D.4 back-fill, D10
`/history` extrapolation). D8 retro line 42+: "The implementation
author (claude-opus) made a conscious trade: ship a minimum-
viable Phase C to enable review, defer the full test-strategy
to D.4. That trade ate 6 D.4 iterations of test-anchor back-
filling."

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M7 Phase C anchors-at-first-commit; D8 Rec #5 + D9 79→88 back-fill + D10 command extrapolation; v1.4 Phase 4 commit 4.2 (M7) -->

---

## Phase A — Anchor-to-file stability (v1.4+, S8)

**Anchor-to-file mapping is FROZEN at B.3 Approve.** The set of
test anchors named in spec § 11 (contract-enumeration checklist)
and spec § 18 (test-anchor enumeration) MUST be identical at
B.3 close — every § 11 entry resolves to a § 18 entry and vice
versa. After B.3 Approve, renaming, adding, or removing anchors
requires one of the M4 three-class D8-gap resolution paths
(D.3.1 scope-refinement for acceptance-rule ambiguity, path (b)
downstream-compose, or a D8.1 mini-escalation) + a handoff note
recording the authority.

### Rule (binding)

- Between A-r1 and B.3 Approve, anchor-set drift (new anchors,
  renames, deletions) is a normal Phase A iteration and lands
  via standard A-r N+1 rounds.
- At B.3 Approve, the anchor set LOCKS. Phase C implementation
  consumes the locked anchor-to-file mapping (Template 13 § 11
  Contract-enumeration anchor coverage + § 18 test-anchor
  enumeration both reference the same set).
- Any post-B.3 anchor-set mutation is an authorized escalation
  via M4 paths or a spec-update pass with orchestrator /
  user authority citation in the handoff note.

### D8 renamed-anchor friction pattern

D8 retro: "Several anchors were renamed across r1–r5 without
corresponding spec-side updates... Anchor-to-file mapping needs
a spec invariant at A-close." Without a named freeze rule, A-
rounds renamed anchors implicitly + Phase C ended up with a
moving target. Freezing at B.3 Approve converts the normal A-
round drift into a visible state transition.

### Mechanical cross-check (verify-p3.sh extension, opt-in)

`scripts/verify-p3.sh` gains an opt-in spec-anchor-parity
check (v1.4+ S8). Adopters declare `anchor_parity_strict: true`
at the manifest top level; verify-p3.sh then reads the
`artifacts.spec` file + extracts anchor tokens from spec
§ 11 + § 18 + cross-checks set-equality. Mismatch → FAIL
with the specific anchor IDs that differ.

The heuristic parses identifier-shaped tokens in markdown
tables under headings matching `^## § ?11` and `^## § ?18`
(case + whitespace tolerant). Adopters whose spec shape
differs should leave `anchor_parity_strict: false` (default)
and rely on playbook-level discipline + B.3 reviewer-driven
enforcement.

Opt-in preserves backward-compat: existing v1.0.0–v1.3.0
manifests without the field continue to validate unchanged;
new v1.4 adopters who want the mechanical backstop opt in.

<!-- Provenance: docs/retros/phase-2-build-retro.md § 6 S8; D8 Rec #6 (anchors renamed r1-r5 without spec-side updates); v1.4 Phase 5 commit 5.3 (S8) -->

---

## v1.7.1+ adopter-path & evidence hygiene checklist

Before final approval (D.6), the orchestrator MUST also confirm:

1. **Containment.** Every artifact path resolves inside the adopter
   repo and (in adopter mode) does NOT resolve under the framework
   submodule. The v1.7.1 dispatcher pre-flight rejects bad paths
   before dispatch — if you saw a `adopter-root containment: refusing`
   diagnostic, fix the manifest / CLI flag rather than papering over.
2. **Gemini cwd.** Gemini dispatches inherit `cd "$repo_root"` from
   the wrapper. If you previously had Gemini misroute its workspace
   inside `<adopter>/.llm-dev/framework`, the v1.7.1 wrapper fixes it
   transparently — no manifest change needed.
3. **Receipt-pinned hygiene.** If a receipt-pinned artifact fails a
   hygiene gate (trailing whitespace, final-newline, mixed EOL),
   choose ONE: (a) preserve bytes + add an exact
   `hygiene_exemptions[]` entry with the
   `{artifact_path, artifact_sha256, receipt_path_or_item_id, gate_rule, reason, final_approval_disposition}`
   tuple (see [`framework.md`](framework.md) §"Receipt-safe artifact
   hygiene"); (b) redispatch and generate a new receipt; (c)
   supersede the artifact with a later canonical artifact. Never
   silently fix bytes that a receipt has bound.
4. **Strict-P3 phase clarity.** Manifest stamps
   `manifest_version: "1.7.1"` so the verifier emits per-phase named
   diagnostics. Confirm B.1 + D.2 + D.5 are populated in
   `model_assignments` before invoking `verify-lifecycle.sh --mode
   strict-p3`. B.3/D.3 absence is permitted only under
   `consolidation_mode: fast-path`; D.6 is separate from family-
   dispatch evidence.
5. **Staging verifier.** Run `scripts/llm-dev verify-staging
   --expect <path> ...` (or `bash scripts/verify-staging.sh`) BEFORE
   commit. The default forbid list rejects any file staged under
   `.llm-dev/framework/**` for submodule installs.

<!-- Provenance: v1.7.1 adopter path + evidence integrity hardening (Issues #10, #11); handoff at docs/handoffs/2026-05-21-v1.7.1-adopter-path-evidence-integrity-orchestrator-prompt.md -->

## Running a phase — orchestrator's fixed loop

1. Read the tracker row for the current phase.
2. Verify exit criteria for the **previous** phase are met.
3. Set up worktree + branch for the **current** phase.
4. Compose the dispatch (preamble + contract + wrapping).
5. Invoke the worker CLI. Wait for final report or halt report.
6. Run the phase's gate validation commands (`direct-run` evidence).
7. Write the tracker row for the phase outcome.
8. Advance, loop, or halt.

The orchestrator never authors the deliverable. If step 4 requires the
orchestrator to write the artifact's content, the deliverable has collapsed
into orchestration (P1 violation) — halt and escalate.

**Clean-boundary continuation (v1.4.1+).** A clean phase boundary does
not require a fresh user routing decision when the lifecycle already
authorizes the next phase. After unanimous Approve, clean
fast-path consolidation, clean verifier output, or routine
fresh-session rollover, the orchestrator records the boundary in the
tracker and continues to the next lifecycle step. Halt only for a real
decision boundary: Needs-Fixes with preserved blockers, architecture
choice, spec-deviation authority, destructive repository operation,
provenance contamination, cross-provider model-pin exception, or an
explicit scope question. Advisory-only wrapper artifacts and provider
flakiness with a clean retry/supersession path are recorded without
derailing forward motion.

## Mode-label discipline (v1.4.1+)

Every deliverable runs under exactly one of three canonical mode labels:
`framework lifecycle`, `outside-framework direct implementation`, or
`product-recovery review` (`framework.md § Canonical lifecycle mode
labels`). Discipline:

- The orchestrator's first action on a new deliverable is to declare a
  canonical mode label in the dispatch preamble (see
  `templates/02-phase-dispatch-handoff.md § BEGIN DISPATCH PREAMBLE`)
  and record it in the tracker's first row.
- Forbidden phrases as substitutes for `framework lifecycle`:
  `framework discipline`, `lightweight framework`, `shortcut mode`,
  `framework-aware build`, `framework-guided implementation`,
  `framework execution discipline`. The verifier
  `scripts/verify-lifecycle-claim.sh` enforces this list with
  NFKC-normalized, word-boundary-anchored regex over retros, archive
  logs, and postmortems. Quoting any of these phrases in
  spec / framework / playbook prose is permitted (the verifier targets
  retros and incident logs, not normative doctrine); operator-authored
  archive logs that use them as execution wording fail the verifier.
- Mid-deliverable mode change requires HALT + user authorization. An
  orchestrator may not silently downgrade a `framework lifecycle`
  deliverable to `outside-framework direct implementation` after Phase
  A has dispatched.
- Archive logs that use framework-execution wording MUST cite the
  deliverable's Phase B canonical verdict, Phase D.3 canonical verdict,
  Phase D.5 verifier output, and Phase D.6 final-approval-gate paths.
  A log without those citations either runs under `outside-framework
  direct implementation` and says so explicitly, or it fails
  `verify-lifecycle-claim.sh --archive-log <path>` and must be
  rewritten before commit.

---

## Code-fix-then-lifecycle (user-gated) (v1.11.0+)

The default sequencing is spec-first: Phase A spec, then review, then
implementation. `implementation_sequencing.mode: code-first-user-gated`
(manifest, v1.11.0+; `framework.md § Implementation sequencing`)
inverts that order for a narrow case while keeping every phase intact.

**When to use.** Small, locally verifiable changes where the
~15-dispatch review fanout would otherwise critique hypothetical code.
The strongest adopter review outcomes came from boards inspecting
concrete code plus deterministic gates, not spec prose about code that
does not exist yet. If the change is large, exploratory, or cannot be
verified locally before review, stay spec-first.

**The user gate.** Before the B.1 fanout the orchestrator MUST capture
explicit user authorization to run the lifecycle on the verified diff,
recorded in the manifest as
`implementation_sequencing.user_gate_ref` (a `docs/logs/` path,
decision id, or PR comment ref) plus
`implementation_sequencing.implementation_ref` (the commit / branch /
diff the boards review). Both fields are schema-required when the mode
is `code-first-user-gated`; an unauditable gate fails manifest
validation before any dispatch.

**Per-phase semantics.**

| Phase    | `code-first-user-gated` semantics                                |
|----------|------------------------------------------------------------------|
| A        | Unchanged — the spec is still authored and approved              |
| B.1      | Reviews the spec + the real implemented diff (`implementation_ref`) |
| B.2      | Re-reviews after the spec incorporates B.1 findings              |
| C        | Reconciliation pass: implemented diff vs approved spec; spec deltas applied as ordinary C work |
| D.* / E  | Unchanged                                                        |

**Reviewer-side rule.** Every B.1 / B.2 / D.2 dispatch preamble names
`implementation_ref` and states that the artifact under review is the
resolved, runnable implementation (Template 02 § Code-first sequencing
context). A reviewer must never discover mid-review that the "spec" it
was handed is already implemented code.

**Retro representation.** The retro's lifecycle backing block
(Template 08) mirrors the manifest declaration via
`implementation_sequencing` +
`implementation_sequencing_user_gate_ref`;
`scripts/verify-lifecycle-claim.sh` enforces the mirror for
`manifest_version >= 1.11.0` manifests (diagnostics:
`sequencing-mirror-missing`, `sequencing-user-gate-unattested`).

**What this is NOT.** Not a phase waiver — every phase runs. Not
`outside-framework direct implementation` — the deliverable is still
`framework lifecycle` and declares that label. No relaxation of P3,
P9, or P10, and no reduction in strict-P3 receipt requirements.

<!-- Provenance: issue #64 item 5; company-os pr3b2 retro ("implementing + verifying before ~15 dispatches meant B.1/B.2/D.2 reviewed real, runnable code") -->

---

## Meta-orchestrator role — framework continuity (v1.4.2+ pilot)

The **Meta Orchestrator** is a framework-native pilot role added in
v1.4.2 that owns continuity work that does **not** belong inside any
single deliverable's lifecycle: closeout cycles spanning ≥2
deliverables, release-line stamping that touches a reserved slot,
resumption after a session-spanning halt, stale-assumption audits
across cycles, and architectural-fork escalations.

Full role definition: `frameworks/llm-dev-v1/docs/meta-orchestrator-role-spec-v1.0.md`.
Roles-table row: `framework.md § Roles`. Kickoff template: Template
`24-meta-orchestrator-kickoff.md`.

### When to invoke (T1–T5)

A Meta Orchestrator session is invoked **only** when one or more
triggers fire:

- **T1.** Closeout cycle spanning ≥2 prior or concurrent deliverables.
  Example: the v1.4.1 patch-line closeout cycle reconciled
  `framework-integrity-remediation` plus PR #68 Gemini wrapper
  maintenance plus public release surfaces into a single coherent
  v1.4.1 narrative.
- **T2.** Release-line stamping (e.g. choosing v1.4.x patch vs
  v1.5.0 minor) when the decision spans deliverables or interacts
  with a reserved release slot.
- **T3.** Resumption after a session-spanning halt (parked branch
  state a later session must safely resume).
- **T4.** Stale-assumption audit when a new session inherits a prompt
  or plan that may carry falsified assumptions from a prior cycle.
- **T5.** Architectural-fork escalation. Tightened: a real
  architectural fork requires (1) decision affects ≥2 architectural
  layers, (2) decision touches a layer-boundary contract or framework
  doctrine principle, (3) decision cannot be solved inside any one
  deliverable's spec. Subjective / convenience escalations do NOT
  qualify; route back to the per-deliverable Orchestrator(s).

### When NOT to invoke (non-triggers N1–N6)

- **N1.** Clean per-deliverable cycle. Orchestrator handles its own
  Phase 0 → Phase E close.
- **N2.** Routine reviewer rotation within an existing review board.
- **N3.** Single-phase artifact authoring (a Worker role suffices).
- **N4.** Unanimous-Approve advancement between phases (clean-boundary
  continuation; no halt needed).
- **N5.** Routine dependency bumps or typo fixes inside one
  deliverable.
- **N6.** Side-effect updates to a per-deliverable tracker row when a
  closeout cycle crosses it. Tracker writes belong to the per-
  deliverable Orchestrator that owns the tracker; the Meta
  Orchestrator session **routes** the work, it does not edit the
  tracker row directly.

### Decision procedure (Q1/Q2/Q3)

Before opening a Meta Orchestrator session, walk this procedure:

```
Q1. Does the planned work touch ≥2 distinct deliverables, OR a
    release-line decision that spans deliverables, OR a parked
    halt-state from a prior session, OR an architectural fork that
    exceeds a single deliverable's scope, OR a stale-assumption
    audit?
    NO  → not a Meta Orchestrator session. Continue with regular
          Orchestrator work in the active deliverable's lifecycle.
    YES → proceed to Q2.

Q2. Is the per-deliverable Orchestrator able to handle the work
    inside its own Phase 0–E lifecycle without crossing M-NA1
    (halting another deliverable's lifecycle), M-NA2 (authoring
    another deliverable's per-phase artifacts), or M-NA3 (issuing
    another deliverable's D.6 verdict)?
    YES → not a Meta Orchestrator session. Route to the per-
          deliverable Orchestrator(s).
    NO  → proceed to Q3.

Q3. Is the work bounded to **meta-cycle artifacts only** (proposal /
    handoff / closeout / kickoff / cross-deliverable verification
    ledger / cross-deliverable scope-lock manifest) — NOT
    per-deliverable product code or per-phase artifacts?
    NO  → re-scope. Meta Orchestrator MUST NOT author per-deliverable
          product artifacts.
    YES → open the Meta Orchestrator session with **Template 24**.
```

### Template 24 mandate (normative)

When Q3 returns YES, the Meta Orchestrator session **MUST** be opened
with `templates/24-meta-orchestrator-kickoff.md`. Opening a
meta-cycle with any other template (00, 02, 11, etc.) is a P1
anti-collapse violation and a halt-trigger. Mechanical enforcement
remains a known-limit (see spec §11 O-I 1; future v1.4.x patch
candidate); doctrinal enforcement comes from the Template 24
self-check, this playbook section, and Phase E P18 backing.

### Standard outputs (O1–O7)

A Meta Orchestrator session produces one or more of:

- **O1.** Meta-cycle proposal under `docs/proposals/`.
- **O2.** Meta-cycle handoff under `docs/handoffs/`.
- **O3.** Meta-cycle kickoff document instantiated from Template 24.
- **O4.** Cross-deliverable verification ledger.
- **O5.** Cross-deliverable scope-lock manifest (allowlist spans paths
  owned by ≥2 deliverables).
- **O6.** Release-line decision artifact.
- **O7.** (v1.5.x+) One-shot implementation-orchestrator handoff
  prompt — a Template-02-style prompt the user can paste into a fresh
  implementation session to carry a deliverable end-to-end through
  Phase E. The prompt MUST satisfy the Worktree Isolation section plus
  the 10-field handoff checklist
  defined at `templates/24-meta-orchestrator-kickoff.md § 10.5`:
  deliverable id, user goal, exact artifact list through Phase E,
  strict-provider path, provider-limited fallback path, stop-only
  path, validation commands, commit/tag/push/merge/issue-closure
  policy, final response status language, and lifecycle ownership/role
  split. The default is: the implementation orchestrator owns the
  slice lifecycle end-to-end, including external board dispatch as
  lifecycle dispatcher/operator; Meta Orchestrator remains
  control-plane unless the slice explicitly delegates execution. The
  prompt MUST distinguish lifecycle dispatcher/operator,
  implementation author/fix-author, and external
  review/verifier/final-approval seats, and MUST carry the guard:
  "The implementation orchestrator may run external board dispatches
  as dispatcher, but must not count its own family as a review/verifier
  seat." **D.6 and E continuation is not optional under
  provider-limited fallback** — "do not fabricate evidence" is a
  labeling rule, not a stop condition.
  Mechanical verification: `scripts/check-meta-orchestrator-handoff.sh`
  plus the fixture pair under `examples/meta-orchestrator-handoff/`
  (wired into `scripts/verify-all.sh`).

**Strict-P3 transition cleanup (v1.10.1).** When a deliverable moves
from provider-limited fallback back to strict-P3, delete stale fallback
blocks instead of leaving them as harmless-looking history in the live
handoff or manifest. Remove `provider_limited_review_exception`,
`fallback_evidence_mode: provider_limited_fallback`,
`harness_blocked_*`, `re_adjudication_queue`, fallback disclosure prose,
and any copied "warning-only / strict-P3 not certified" status text unless
the current verification mode still depends on them. If the old fallback
artifacts are still useful for audit, move them under
`review-board/.pre-strict-p3/` and cite that archive from the session log
instead of keeping the stale blocks in live strict-P3 artifacts. Historical
logs may keep the old fallback narrative; live artifacts for the strict-P3
run must not.

The session does **not** produce per-deliverable product
implementation, per-phase reviews, verifier outputs, D.6 verdicts,
or per-deliverable retrospectives.

### Stop conditions (S1–S7)

A Meta Orchestrator session must halt at:

- **S1.** Falsified inherited assumption (halt at the assumption
  line; do not bridge).
- **S2.** Scope violation (would-be edit outside the active
  scope-lock allowlist; F-1..F-4 forbidden-paths constraint enforced
  at manifest commit time, before any edit).
- **S3.** Architectural fork (decision branches the architecture;
  routes to the user).
- **S4.** Provenance contamination.
- **S5.** Cross-provider model-pin exception (per P14: any-family
  Meta Orchestrator must not hardcode model versions for another
  provider's CLI; if a CLI returns a model-deprecation error or
  persistent 429, halt — same-family fallback via
  `dispatch-family-review.sh` `fallback_models[]` is permitted).
- **S6.** Destructive repository operation requested or implied.
- **S7.** Crossed authority line (M-NA1 / M-NA2 / M-NA3 / M-NA4 /
  M-NA5 violation; halts immediately with a self-incident log entry).

### Resumption / cleanup / stale-assumption entrypoint

Meta Orchestrator is the **canonical entrypoint** for:

- **Resumption** of session-spanning halts. Template 24's
  `<PRIOR_HALT_STATE_REF?>` token captures the parked branch + commit;
  the kickoff document references (does not author) any Template 11
  continuation prompt the meta-cycle routes back to the per-
  deliverable Orchestrator.
- **Cleanup** of stale-assumption inheritance from prior cycles. Per
  `feedback_halt_at_falsified_assumption` and
  `feedback_verify_halt_plans`, the Meta Orchestrator halts at the
  assumption line on detection, surfaces to user, and resumes only
  with explicit re-routing.
- **Closeout** of release-line patches that span multiple
  deliverables (e.g. v1.4.1 closeout pattern).

### Authority limits

Meta Orchestrator authority is **framework-native by role within
invocation-trigger scope**. It is bounded by scope, not by user
delegation per invocation. Meta Orchestrator MUST NOT halt sibling
Meta Orchestrator sessions directly — sibling halts route through
user routing. Meta Orchestrator's own meta-cycle is itself subject
to the playbook's circuit-breaker (3-round limit on the same
`(meta-cycle-id, role, family)` tuple).

For the full normative authority surface (M-A1..M-A4 / M-NA1..M-NA5)
and the scope-lock manifest forbidden-paths constraint
(F-1..F-4), see spec §3.2 and §3.5.1.

### Family-rotation preflight (P3 alignment)

Before opening a Meta Orchestrator session, the orchestrator MUST
preflight family rotation: a Meta Orchestrator session MUST NOT be
authored by the same family that authored the meta-cycle's primary
input artifact (the spec being closed out, the deliverable that
parked the halt-state, the deliverable whose architectural fork is
being escalated, etc.). If the preflight detects a family conflict,
the orchestrator halts the kickoff and re-routes to a different
family. Same-family rotation across consecutive meta-cycles is not
required, but same-family authorship of the primary input AND the
meta-cycle session in the same cycle is forbidden. (Per spec §3.2
family rotation rule.)

This preflight applies to the **Meta Orchestrator session only**. It
does not constrain the family of a downstream per-deliverable
Orchestrator parent session opened by the kickoff. Downstream family
rotation resumes at the roles the framework names explicitly (Phase A
spec author, Phase B / D.2 reviewers, D.5 verifiers, etc.).

### Kickoff / dispatch guardrails

When a Meta Orchestrator session emits a downstream prompt packet:

- Use only framework-defined or explicitly user-stated halts. Do not
  add safety-belt halts for imagined edge cases.
- Verify the exact scope of any cited framework rule before using it as
  authority in a kickoff or dispatch.
- Keep a single canonical next-session prompt surface. If a standalone
  prompt file exists, the kickoff should point to it or embed
  byte-identical text, never a conflicting variant.
- Do not include merge / push / PR-merge authority unless the user has
  explicitly granted it in the current task. Otherwise halt or surface
  at the relevant repository gate.

---

## Review board — strict three-lens composition

The normative cardinality rule is `framework.md § Principles § P3 —
Model diversity (strict)`; this section is its operator-side reading.
v1 requires **at least four model families configured**: one author family
plus three distinct non-author families for every review board, with no
degraded modes (the full enumeration is P3's). If only three families
are available, one of
them can be split into a second variant (e.g., `claude-opus` +
`claude-sonnet`) so long as the variants are independent CLI invocations.
If fewer than four distinct families/variants can be configured, v1 is
not the right tool for the project.

Do not describe same-provider variants as provider diversity. A
`claude-opus` / `claude-sonnet` split can only be recorded as
same-provider family evidence; it does not satisfy any provider-distinct
claim, including the P3 adversarial provider invariant. If the real
environment cannot produce the required strict-P3 proof, halt unless the
user explicitly authorizes `provider-limited-review-exception` by name.
That exception is warning-only and must preserve the strict-P3 gap in the
final report and retrospective.

The `manifest/deliverable-manifest.schema.yaml` invariant rejects
`model_assignments` entries for phases `B` and `D.2` that do not satisfy
these constraints. The orchestrator confirms the constraint at dispatch
time and halts on failure.

**User-facing addendum (v1.1).** When the manifest declares
`user_facing: true`, Phase B.1 / B.2 / D.2 boards add a Product reviewer
(Template `19`). The Product family may overlap one of the three engineering
families, provided the Product review runs in a separate worker session
under P10. `verify-p3.sh` enforces both the 3-engineering-family floor AND
the Product-presence requirement on user-facing deliverables. See
`framework.md` § P3 for the full rule.

**B.3 cardinality re-baseline (v1.1.1).** Before the meta-consolidator
emits an `Approve` verdict on B.3, the manifest's `cardinality_assertions`
list must be re-baselined against the finalized Phase A spec. Phase A
often narrows scope; assertions drafted at manifest time can go stale.
Stale assertions surface as false D.6 failures (F-026, F-027 in the
v1.1 adoption friction log). Template `06-meta-consolidator.md` prescribes
the re-baseline as a normative B.3 step.

**Orchestrator consolidation fast-path (v1.2+ manifests only).** The
normative rule — eligibility predicate included — lives in
`framework.md § Principles § P3 Fast-path exception`; this section
carries only the dispatch mechanics (v1.11.1: the predicate wording
had drifted between the two documents; framework.md § P3 is now the
single normative home). Mechanics: the canonical artifact still uses
Template 06's output scaffolding (frontmatter, family verdict table,
preserved blockers, metrics, decision summary), but the orchestrator
writes it in-session and tags the frontmatter with
`consolidation_mode: fast-path`. Any disagreement between lenses
(including a lens raising a finding a peer rejected) requires the full
meta-consolidator family dispatch so P5 + cross-family contradiction
handling runs with its own reviewer. Template 06 §3 consolidation
workflow notes the fast-path; the body of the template (input
inventory, consolidation rules, contradiction section) runs on the
split-verdict path.

**Version gate (v1.2+ only).** Pre-v1.2 manifests — v1.0.0, v1.1.0,
v1.1.1 — retain the mandatory meta-consolidator dispatch from
`framework.md § Artifact contracts`; the orchestrator MUST NOT author
the canonical verdict directly regardless of lens unanimity. This gate
prevents older manifests silently inheriting the ownership change when
run under the v1.2+ bundle. `framework.md § P3` documents the
v1.2+ exception in the canonical-verdict ownership row.

This streamlines the unanimous case that folio.love's B.2 and D.3
rounds hit repeatedly — dispatching a 4th family session just to
rubber-stamp unanimous Approve burned meaningful time (folio F-023,
F-028, F-029). Split-verdict rounds continue to use the full
consolidator dispatch; no acceptance loss.

**Adversarial closure-round discipline (v1.11.1, from the
`v1-11-1-release-integrity` 11-round board).** Two patterns keep
fix-and-recheck loops honest AND terminating:

1. *Two-rounds-same-class trigger.* When two consecutive closure
   rounds produce findings of the same CLASS (e.g., successive
   evasions of the same guard via different syntax), stop per-vector
   patching: either invert the check so the adversarial case fails on
   its own evidence, or replace the pattern-matching with a real
   parser. Guards whose contract references rendered/semantic content
   over a rich syntax (Markdown, HTML, shell) do not converge under
   regex patching — an adversarial lens will out-enumerate any patch
   series.
2. *Severity-capped queue ruling.* When a finding class is
   severity-capped below blocker by the reviewers' own scope
   statements, the orchestrator MAY record an explicit ruling in the
   D.4 fix summary: further same-class vectors are reported as
   `queued-hardening` with reproductions attached (landing in a named
   backlog), and the round verdict turns only on closure-holding and
   findings OUTSIDE the capped class. The ruling must name its
   rationale and destination; the lens keeps probing honestly while
   the loop terminates by construction rather than exhaustion.

**Fast-path audit trail (v1.4.1+).** Every fast-path canonical verdict
MUST include `consolidation_mode: fast-path` in frontmatter and a
`## Fast-path rationale` body section naming: (1) the manifest version
that permits fast-path, (2) the exact verdict set consumed, (3) the
absence of cross-lens blocker conflicts, (4) the dispatch-verification
command/output path when external CLI dispatch was used, and (5) the
orchestrator commit that authored the verdict. A fast-path verdict
without this audit trail is incomplete and must be amended before D.6.

## When the Product lens applies

Trigger: the artifact touches a **user-facing surface**. Examples:

- UI copy, error messages, empty-state strings
- UX flows (step count, cognitive load, failure visibility)
- Public API signatures that external users compose against
- Pricing or billing surfaces (including free-tier bounds)
- Marketing claims, landing-page promises, onboarding copy
- Accessibility surfaces (contrast, keyboard nav, screen-reader hints,
  localization hooks)

Product review is **not** applicable for internal-only code (build scripts,
test harnesses, CI glue, infra) unless that code produces artifacts the
user will read. When unsure, mark `user_facing: true` — an unused Product
reviewer is cheap; a user-facing regression caught post-ship is not.

## External family dispatch (v1.3+)

The provider-distinctness doctrine this section operationalizes —
the v1.2+ adversarial-family invariant and v1.6+ vendor equivalence
(`PROVIDER_EQUIVALENCE`, ADR 0007 §4) — is normative in
`framework.md § Strict-P3 hardening surface`; do not restate it here.

**The Agent tool runs Claude only.** Spawning an Agent-tool subagent
with `family: gemini` or `family: codex` labels produces a Claude
execution with foreign labels — zero provider-diversity signal. P3
(adversarial family MUST differ on provider) is violated silently.
The v1.3.0 Phase 7 incident burned ~457K tokens before this was
detected; two fake Gemini verdicts carrying `family: gemini` labels
were committed, and Codex was asserted to have run without a
file on disk.

**For any family whose CLI is not `claude`, dispatch via the external
wrapper:**

1. Write `<DELIVERABLE_ID>-dispatch-intent.yaml` (schema in
   `02-phase-dispatch-handoff.md` § Dispatch provenance contract).
   One entry per dispatch (per lens, not per family — peer /
   alignment / adversarial / meta-consolidator is its own
   `dispatch_id`).
2. Commit the intent file BEFORE launching workers.
   `scripts/verify-family-dispatch.sh --allow-pending` tolerates
   pending entries so verify-all stays green during the dispatch
   window.
3. Run `bash scripts/dispatch-family-review.sh --family <fam> ...`
   for each dispatch. The wrapper invokes the real CLI (realpath-
   resolved against the allowlist `{codex, gemini, claude}`),
   captures stdout to `review-board/.raw/`, hashes artifacts,
   and appends the result entry atomically. Workers may not
   hand-author result entries; orchestrators commit the wrapper-
   produced file but may not compose it from memory.

   **Receipt-bound dispatches (v1.11.1 documentation of existing
   wrapper guards).** When appending a strict-P3 receipt
   (`--append-receipt <inventory>`), the wrapper REQUIRES template
   provenance: `--phase <B.1|B.2|D.2|D.5>` (only receipt-bound phases
   are accepted, fail-fast — D.3/D.6 artifacts are orchestrator
   artifacts, not receipts), `--template-id`, and `--template-version`.
   The wrapper validates the provenance flags for PRESENCE only (use
   the template's `NN-template-name` id and its frontmatter `version:`
   by convention; nothing cross-checks them against the template file).
   Re-dispatching the same (phase, role, family) requires `--round <n>`
   — receipts are immutable per round; this guard fires at receipt
   APPEND time, after the dispatch completes, not at argument parsing —
   and a round-2+ prompt MUST cite its own `--artifact-path` in the
   prompt body (prompt-artifact-path drift guard, checked before
   dispatch). This paragraph exists so operators meet these guards on
   the first dispatch instead of discovering them serially.

   **Provider-limited fallback receipts (v1.8+ / issue #190).** If a
   required family/provider is declared blocked in
   `harness_blocked_families[]` or `harness_blocked_providers[]`, do
   not hand-author the fallback receipt. Run
   `scripts/llm-dev record-fallback-receipt --manifest <path> --inventory <path> --phase <phase> --role <role> --family <family> --from-failed-dispatch <dispatch-result.yaml> --dispatch-id <id>`.
   The generator recomputes `blockage_evidence_sha256`, verifies that
   the supplied failed `external-cli` result row is bound to the same
   blockage evidence at generation time, writes a dispatch intent/result bundle with both
   the preserved failed attempt and the
   `provider-limited-fallback-complete` row, appends a
   `provider_limited_fallback: true` receipt, and refuses
   `strict_p3_candidate` claims. The existing verifier validates the
   generated receipt's evidence path/sha self-consistency; this issue
   does not change the read-only verifier contract. Mutated evidence
   hashes, missing blockage declarations, or non-`failed`/exit-zero dispatch rows fail
   before fallback artifacts are written.
4. Before consolidation (B.3 / D.3), run
   `bash scripts/verify-family-dispatch.sh --require-complete`.
   Template 06 halts on any mismatch, pending entry, or
   evidence-cap violation.

For Phase B, D.2, and D.5 lifecycle proof, the wrapper bundle itself is
part of the required evidence. Run `verify-family-dispatch.sh
--require-complete` for those bundles before writing B.3, D.3, or final
proof. Pending results, failed non-advisory results, advisory-only
entries without completed superseders, non-substantive stdout, wrapper
frontmatter, and local prose are not lifecycle role proof.

**Evidence caps are enforced at verification, not at consolidation
(v1.3+).** A family declared `evidence_cap: static-inspection` in
`cli_capability_matrix` (or in the dispatch-intent entry) cannot
ship a verdict citing `direct-run` evidence — the wrapper fails
the dispatch and `verify-family-dispatch.sh` fails the bundle
check. Template 06 still auto-downgrades over-cap evidence for
pre-v1.3 artifacts (no breaking change); v1.3+ verdicts fail hard
at the verification layer. The policy is: fail at verify, not
silently downgrade at consolidate.

**Claude family continues to use Agent-tool dispatch unchanged.**
The external wrapper is for provider-diverse families (codex,
gemini) whose CLIs are not the Agent tool. v1.3 ships doctrine +
tooling; adopter-side `external_cli: true` flagging in the
capability matrix is a v1.4 schema-enforcement concern, not a v1.3
blocker.

### Artifact-root scope (v1.4+, M8)

By default the wrapper and `verify-family-dispatch.sh` treat the
bundle's `review-board/` as the boundary for expected_artifact,
dispatch-result, `.prompts/`, and `.raw/` paths — matching v1.3
behavior. Deliverable reviews that live outside the bundle (under
an adopter-owned path like `docs/.project-internal/reviews/`) can
opt into that root by:

1. Declaring `artifact_root: <repo-relative path>` as an optional
   top-level field in `<DELIVERABLE_ID>-dispatch-intent.yaml`.
2. Optionally passing a matching `--artifact-root <path>` to
   `scripts/dispatch-family-review.sh` (intent's declaration is
   authoritative; any CLI/intent mismatch exits 64).

All F19 / F22 / F23 / F25 / F26 / F27 boundary + symlink +
traversal + `_invalidated/` checks apply identically under the
configured root. The wrapper writes `.prompts/` and `.raw/` under
the configured root rather than the bundle's `review-board/`. When
`artifact_root` is absent from both intent and CLI, legacy v1.3
behavior is preserved (bundle `review-board/` is the boundary).

### Fallback via new intent entry (not intent mutation)

When the P3 reviewer-family unavailability ladder triggers (primary
family fails `1h retry → ≤24h halt → documented fallback`, per
`framework.md § P3`), the orchestrator resolves the fallback by
**appending a new dispatch-intent entry** (new `dispatch_id`, new
`family`, new row). The original pending entry is NEVER mutated. For
same-family/model-chain fallback, the wrapper may consume
`fallback_models[]` on the original entry; for cross-family
substitution, append a new intent entry with `expected_model: auto`.

The dispatch-intent file is append-only — rewriting an existing
entry's `family` / `expected_model` / `expected_artifact` would
break the wrapper's `prompt_sha256` / `artifact_sha256`
reproducibility, break the `verify-family-dispatch.sh` cross-check
(intent-vs-result entry matching), and corrupt the attestation
history. Intent-file immutability is a framework invariant
(`templates/02-phase-dispatch-handoff.md § Ownership invariants`);
the orchestrator owns the intent but may only append to it, never
overwrite prior entries.

Concretely, a fallback dispatch looks like this: the original
intent entry keeps `status: pending` (or `status: halted` if the
orchestrator explicitly marks the retry ladder exhausted); a new
entry is appended with a distinct `dispatch_id` (e.g.,
`<orig-id>-fallback-<substitute-family>`), the substitute family's
`family` + `expected_provider` + `expected_cli`, and
`expected_model: auto`. The wrapper invocation uses the new
`dispatch_id`. The result file accumulates entries for both the
original (if it attempted) and the fallback; a canonical
consolidation reads the fallback verdict as the authoritative
family input.

If the original entry produced a contaminated or failed wrapper result
that must remain for audit, mark it `advisory_only: true` with
`advisory_reason` and `superseded_by_dispatch_id` naming the clean
replacement. Same-family supersession remains strict: the replacement
must match family, role, provider, CLI, model selector, evidence cap,
and dispatch method.

For cross-family substitution after real provider failure, the failed
entry additionally declares
`supersession_mode: cross_family_substitution`,
`provider_failure_class`, `substitution_authority`,
`substitution_reason`, and `substitution_scope: single_dispatch`.
The substitute is a separate non-advisory `external-cli` entry with
`expected_model: auto`, the same role, an evidence cap no higher than
the failed attempt's cap, a different family/provider, a matching
substitute back-link, and distinct prompt/raw/artifact paths. The failed
result must stay `status: failed` with prompt/raw evidence preserved and
class-specific failure evidence; the authority must resolve to a
`docs/logs/` or `docs/decisions/` path, or recorded decision id, whose
file names the failed or substitute dispatch, and the reason must name
the failed dispatch id. The substitute result must be
`status: completed`. The verifier reports the failed entry as superseded
by authorized cross-family substitution, not as absent or clean. This is
a one-dispatch authority path, not a blanket provider waiver.

This rule is addressed by R-21 (PEER-1, gemini peer) — the
v1.3 doctrine was ambiguous on whether fallback rewrites the
existing entry or appends a new one.

### Declarative-only v1.3 schema fields

The following fields are **declarative in v1.3** — no
`scripts/verify-*.sh` consumer enforces behavior gating. Adopter
orchestrators apply the behavior per template prose; mechanical
consumers land in v1.4 (R-30 / issue #36). Do not rely on these
fields to gate behavior in v1.3 adopter code:

- `writes_files_non_interactively` — Template 02 stdout-to-file
  prose is the contract.
- `consolidation_mode` — Template 06 prose is the contract.
- `scope.allowed_path_patterns` — worker-side scope-lock per
  Template 01 is authoritative.
- `sibling_deliverable_ids[]` — partial: `check-handoff.sh` emits
  an informational note; full reciprocity enforcement deferred to
  v1.3.1.

`reviewer_family_substitutes[]` is **fully mechanical** in v1.3 via
verify-p3 (primary ≠ substitute, primary-referenced, adversarial-
substitute provider-distinct). It is NOT in the declarative-only set.

This clarification addresses R-22 (PEER-2, gemini peer).

### Model selection for external families

The orchestrator writes dispatch-intents. It does NOT choose models
for other providers. If you find yourself typing a specific model
name for a family that is not your own, stop. You are structurally
conflicted on this decision; the framework removes you from it.

This is [framework.md § P14](framework.md#p14--model-selection-exclusion-v13).
Mechanical enforcement:

- `scripts/dispatch-family-review.sh --model auto` (default) — the
  wrapper delegates model selection to the target CLI's own default
  configuration, records the resolved model post-dispatch, and
  attests the selection rule + candidate list in the dispatch-result
  entry.
- `scripts/dispatch-family-review.sh --model <literal>` — rejected
  with exit 64 unless `--orchestrator-family` is declared and equals
  `--family` (same-family self-selection only).
- `scripts/verify-family-dispatch.sh` — FAILs any dispatch-intent
  entry where `expected_model` is a literal (not `auto`) AND the
  intent's top-level `authoring_session_family` differs from the
  dispatch's family. No phase-in period (R-3 is not a WARN→FAIL
  ramp).

The v1.3.0 incident (2026-04-17/18) is the evidence. A Claude
orchestrator pinned `o3` for Codex and `gemini-2.5-flash` for
Gemini — both ~12–14 months stale — while self-selecting the
latest Claude. The orchestrator had the probe tooling, had the
retro evidence that the pattern was broken, and shipped the fix
into the framework without applying it to its own dispatch-intents.
The framework now removes the decision from the orchestrator.
`docs/proposals/2026-04-18_model-integrity-proposal.md` has the
full record.

## v1.7.0 strict-P3 hardening — operator guidance

v1.7.0 layered four hardening features on the dispatch + receipt
path (Issues #16, #17, #18). All four are doctrine + tooling
additions; no existing workflow regresses. This subsection is the
operator cheat-sheet — see `framework.md` § Strict-P3 hardening
surface for the full doctrine.

### Coordinating a strict-P3 sibling-slot wave (F37, Issue #16)

When the three B.1 / B.2 / D.2 / D.5 reviewers run as a coordinated
parallel wave (the normal case), every sibling dispatch MUST share a
single `--dispatch-batch-id`. The orchestrator generates one stable
id (typically `<deliverable>-<phase>-r<round>-<utc-yyyymmdd>`) and
passes it identically to every sibling:

```bash
batch_id="$DELIVERABLE_ID-B.1-r1-$(date -u +%Y%m%d-%H%M%S)"
for fam in claude-sonnet codex gemini; do
  bash scripts/dispatch-family-review.sh \
    --family "$fam" --lens <peer|alignment|adversarial> \
    --prompt-file "..." --dispatch-id "..." \
    --artifact-path "..." \
    --intent-file "..." --result-file "..." \
    --append-receipt "..." --phase B.1 \
    --template-id "..." --template-version "..." \
    --dispatch-batch-id "$batch_id" &
done
wait
```

**Prefer the canonical parent command.** The loop above is the pre-#246
hand-assembled form: it backgrounds each sibling, which is necessary but
not sufficient, because nothing in the resulting receipts distinguishes it
from three sequential runs that happened to share an id. Use
`scripts/dispatch-wave.sh run --plan <plan.yaml> --ledger <ledger.yaml>`
instead — it validates every child intent before the first provider call,
starts every eligible seat before awaiting any, and authors a hash-bound
ledger carrying the launch barrier that makes an early-awaiting parent
deadlock rather than pass. Then
reconcile with `scripts/verify-dispatch-wave.sh --ledger <ledger>
--receipts <inventory>`.

**Read the two halves of that result separately.** The verifier reports
overlap as PROVEN — receipt-bound against independently written receipts —
and launch-all-before-await as ATTESTED, parent-authored and not
independently witnessed, because both barrier operands come from the same
process that decides when to fork, await and release. The barrier stops a
conforming launcher getting the ordering wrong by accident; it does not
stop a dishonest ledger asserting it.

For **every supported manifest version at or above 1.7.0** (not just
1.7.0 — that exact-version condition was the #246 defect),
`scripts/verify-lifecycle.sh --mode strict-p3` requires every sibling
phase with more than one engineering-role receipt to satisfy ONE of:
(a) all receipts share one non-empty `dispatch_batch_id`, or (b)
every receipt carries an explicit `sequential_dispatch_caveat`.
Failure mode is `parallelism-attestation-missing`. Multi-verifier D.5
(two or more families carrying `role: verifier`) is included in the
attestation scope alongside B.1 / B.2 / D.2; a single-verifier D.5
is never subject to the check.

### When to use `--allow-sequential`

When a provider is capacity-exhausted (Gemini 429 cluster), a
substrate is temporarily unavailable, or you're rerunning one
specific reviewer slot after a fix, dispatching the siblings
sequentially is allowed — but the receipts MUST record the
authorization explicitly:

```bash
bash scripts/dispatch-family-review.sh \
  ... (existing flags) ... \
  --allow-sequential "gemini provider 429-exhausted for >2h; sequential one-slot retry authorized by operator-<date>"
```

The receipt records `sequential_dispatch_caveat: {reason, timestamp}`.
Use this honestly — `--allow-sequential` is NOT a way to launder a
sloppy coordination workflow. The reason text lands in adopter retros
and PR descriptions for transparency.

### Reading `--explain-recovery` output

When `scripts/verify-lifecycle.sh --mode strict-p3` fails, re-run with
`--explain-recovery` to get a structured classification:

```bash
scripts/llm-dev verify-lifecycle --explain-recovery manifest/<deliverable>.yaml
```

Each unresolved problem is tagged with one of eight recovery classes
plus an exact next action. The flag is diagnostic-only — no
artifacts, receipts, or dispatch results are mutated; exit code is
unaffected. The eight classes:

| Class | What it means | What to do |
|---|---|---|
| `missing-receipt` | An expected (phase, role, family) tuple has no receipt. | Re-dispatch the missing tuple with `--append-receipt`. |
| `failed-dispatch-raw-verdict-candidate-available` | The artifact is missing but the raw transcript might contain a verdict. | Re-run the dispatch; F36 will promote the raw transcript if it's verdict-shaped. |
| `receipt-present-artifact-frontmatter-invalid` | Hash or frontmatter mismatch between receipt and artifact. | Re-dispatch, or correct the artifact and update `output_artifact_sha256`. |
| `stderr-throttle-valid-artifact` | Recoverable Gemini stderr-429 with verdict-shaped stdout. | No action; review the `gemini_429_caveat` for transparency. |
| `artifact-summary-stub` | The worker emitted a summary stub ("I wrote it to X.md") instead of the artifact body. | Fix the worker output per Template 02 § GPT/Gemini contracts, re-dispatch. |
| `true-no-evidence` | No recorded evidence; likely manifest/inventory misconfiguration. | Investigate the manifest + inventory before re-dispatching. |
| `dispatch-attestation-failed` | Intent/result verification failed. | Run `scripts/verify-family-dispatch.sh --require-complete` for the precise diagnostic. |
| `parallelism-attestation-missing` | F37 sibling-slot attestation absent. | Coordinate with `--dispatch-batch-id <id>` or authorize with `--allow-sequential <reason>`. |

### Recovering a verdict from a raw transcript (F36)

The wrapper's F36 raw-transcript promotion path runs automatically
when:

1. The dispatch CLI exited 0, AND
2. The expected artifact at `--artifact-path` is missing or
   shape_invalid (failed the F35 predicate), AND
3. The raw transcript at `<artifact-root>/.raw/<dispatch-id>.raw.txt`
   is itself verdict-shaped per the F35 predicate.

When all three hold, the wrapper atomic-writes the raw transcript to
the artifact path and records provenance on both
`dispatch-result.yaml` and (with `--append-receipt`) the lifecycle
receipt:

- `artifact_source: raw_transcript_promoted`
- `raw_transcript_sha256` + `promoted_artifact_sha256` (both
  computed; equal unless the artifact is further edited)
- `recovery_caveat` naming the prior failure mode

Non-verdict raw content fails closed — the wrapper does NOT
fabricate. If raw promotion does NOT fire for an artifact you expect
to be recoverable, inspect the raw transcript manually: it likely
lacks the canonical frontmatter (the worker emitted a summary or
prompt echo). Fix the prompt contract per Template 02 § GPT/Gemini
output contracts and re-dispatch.

### Dispatch identity split (F34) in dispatch intents

For `manifest_version: "1.7.0"` deliverables, prefer the explicit
identity fields in the dispatch intent rather than relying on the
legacy `authoring_session_family` proxy:

```yaml
# v1.7.0 dispatch intent — explicit identity split
authoring_session_family: codex  # legacy alias; back-compat only
meta_orchestrator_family: gpt     # who is routing this dispatch
deliverable_author_family: claude-opus  # who actually authored the artifact
# OR for multi-author deliverables:
deliverable_author_families: [claude-opus, codex]

dispatches:
  - dispatch_id: ...
    family: gpt          # the REVIEWER family
    ...
```

With the explicit fields set, `verify-family-dispatch.sh` B8.5
hard-fails on reviewer-family overlap with the deliverable-author
set, and exempts cross-family substrate routing (Claude-authored
artifact reviewed by GPT through Codex under a GPT meta-orchestrator
session no longer trips B8.5 just because the orchestrator session
is GPT). Without the explicit fields, the legacy proxy continues to
fire as an advisory check for backward compatibility.

## Pre-A entry-point selection

Pick a pre-A variant instead of entering Phase 0 directly when:

- **Proposal Review (`-A.proposal`, Template `16`)** — you have an approach
  to validate, not a pile of findings. Multiple proposed directions; the
  team needs to converge before committing to a spec. Verdict set: Proceed
  to A / Revise / Split / Abandon. Per playbook §13, this uses a 2-reviewer
  board (Adversarial+Product, Alignment+Technical); strict P3 does not
  apply (see `framework.md` § P3 pre-A carve-out).

- **Triage (`-A.triage`, Template `17`)** — an audit, bug report, or
  discovery phase surfaced multiple findings that need categorization before
  a release. Each finding is classified In-Scope / Deferred / Rejected. The
  board is the standard 3-lens (Peer / Alignment / Adversarial); P3 holds.
  Fast-patch branch: a triage verdict with only trivial findings may jump
  straight to C-direct (fix + regression test, skipping A and B) —
  generator-spec invariant 17 enforces this.

- **Validation Run (`-A.validation`, Template `18`)** — there is deployed
  or runnable code and you need a structured observation report (field
  test, performance benchmark, corpus run, pre-release acceptance). Per
  playbook §15.3 Validation/Observation Runs, this is a gate protocol, not a review board; no P3
  floor. Verdict set: Run clean (proceed to A) / Run inconclusive (re-run) /
  Run exposed defect (escalate to hotfix or incident).

If none of the above applies, enter at Phase 0 as before.

## Halt circuit breaker

If a worker halts three times on the same
`(deliverable, phase, role, family)` tuple, the orchestrator must
escalate — do not dispatch a fourth time. Escalation paths:

- Scope-violation loops → return to phase 0 (re-scope the manifest).
- Capability-mismatch loops → reassign to a different family.
- Spec-defect loops → return to phase A with a spec-update worker.
- Framework-defect loops → record the defect against the bundle version
  and stop; do not patch templates from an in-flight deliverable.

This implements the source playbook's one-revision cap.

**Mode-discipline halt classes (v1.4.1+).** Two halt classes pair with
the mode-label discipline above and the framework-integrity-remediation
amendment (P18):

- `process-substitution` (orchestrator-side; Template 00) — the
  orchestrator notices framework wording on work that has not produced
  lifecycle backing. Remediation: halt; relabel the deliverable to
  `outside-framework direct implementation` (with user authorization)
  or freeze and dispatch the missing phases.
- `mode-substitution` (worker-side; Template 13) — the dispatch
  preamble's mode does not match the deliverable's tracker-declared
  mode, OR the worker is asked to produce framework-labeled artifacts
  under a non-`framework lifecycle` mode. Remediation: halt and report.

## D.5 verifier halt — external-family disagreement (v1.4+, M2)

When two external-family D.5 verifiers produce divergent verdicts
(e.g., codex `Needs-fixes` vs gemini `Approve` on the same
round) — informally "halt-trigger-#8" after the D9 canonical
exemplar — the orchestrator MUST triage the disagreement into one
of two distinct resolution paths BEFORE dispatching D.5 r2. The
triage determines whether the problem is in the code or in the
spec; misclassifying either direction is load-bearing.

### Decision tree

```
halt-trigger-#8 fires (D.5 r1 external-family disagreement)
 │
 ├── Path (a) — D.3.1 scope-refinement
 │     Condition: the disagreement is traceable to an ambiguous or
 │     literally-impossible acceptance rule (spec wording gap).
 │     The finding is strictly correct under the spec's text but
 │     the spec's text makes the rule impossible to satisfy OR
 │     admits multiple incompatible readings.
 │
 │     Action: orchestrator authors
 │       <REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-scope-refinement.md
 │     from templates/20-d31-scope-refinement.md. The artifact:
 │       - preserves D.3 verdict text (does NOT rewrite D.3);
 │       - adds a binding clarification of the acceptance rule;
 │       - cites the user directive that authorized the
 │         clarification (D.3.1 requires user authorization — it
 │         is NOT an orchestrator override path).
 │
 │     **Disjoint-lens review** (v1.4+ MB-02 fix). Before injection,
 │     the orchestrator dispatches a disjoint-lens review of the
 │     D.3.1 artifact **under Template 23
 │     (`templates/23-d31-review.md`)** — the canonical prompt for
 │     the d31-reviewer role. Ad-hoc reviewer prompts are
 │     prohibited (v1.4+ MB-02-R2 fix): Template 23 applies the
 │     strict-reading validation criteria + Non-fix-clause
 │     enforcement + halt conditions normatively.
 │
 │     The reviewing family MUST differ from:
 │       (a) the orchestrator's authoring family, AND
 │       (b) EVERY D.5 r1 halt-trigger-#8 losing-verifier family
 │           (plural-aware — when >1 verifier returned Needs-fixes
 │           at D.5 r1, all losing families are excluded from
 │           reviewing the disagreement; not just one of them).
 │           v1.4+ MB-R3-03 fix F10.
 │     Evidence cap: direct-run or orchestrator-preflight. The review
 │     artifact lands at
 │       <REVIEWS_DIR>/<DELIVERABLE_ID>-D.3.1-review.md
 │     and MUST return Approve for the D.3.1 to become injectable.
 │     The disjoint-review artifact path + reviewer family + verdict
 │     + review_template (= `templates/23-d31-review.md`) are recorded
 │     in the D.3.1 artifact's `disjoint_review:` frontmatter.
 │
 │     **Orchestrator injection-readiness attestation** (v1.4+
 │     MB-02-R2 fix). After the disjoint-lens review returns
 │     Approve AND BEFORE D.5 r2 injection, the orchestrator MUST
 │     attest (via the D.3.1 artifact's `injection_readiness:`
 │     frontmatter, 4 boolean fields) that:
 │       (i)   the cited disjoint_review.review_artifact path
 │             exists on disk;
 │       (ii)  that artifact's verdict frontmatter == "Approve";
 │       (iii) that artifact's family frontmatter ==
 │             disjoint_review.reviewer_family;
 │       (iv)  that artifact's id frontmatter derives from
 │             `23-d31-review` (canonical template).
 │     Self-certified non-fix attestations in Template 20's entry-
 │     criteria checklist are necessary-but-NOT-sufficient; the
 │     disjoint-lens review + injection-readiness attestation are
 │     the independent structural checks. Self-certification is
 │     greppable in v1.4; v1.4.1 ships verify-p3.sh extension that
 │     cross-checks the attestation booleans mechanically.
 │
 │     Exit: D.5 r2 is re-dispatched with verifier prompts injecting
 │     the D.3.1 artifact via Template 15's `clarification_artifacts:`
 │     frontmatter list. Each `clarification_artifacts[]` entry
 │     MUST cite the D.3.1 path AND the disjoint_review artifact
 │     path AND `injection_ready: true` (Template 15 example-shape
 │     documents the object schema).
 │
 └── Path (b) — D.4 re-round
       Condition: the finding is a real code defect — one verifier
       has direct-run capacity the other doesn't (static-inspection
       cap), or the defect is visible only via direct inspection.
       The spec wording is unambiguous; the code does not meet it.

       Action: re-enter D.4 with a fix-author round. D.3.1 is NOT
       used. D.5 r2 is re-dispatched against the fixed code under
       the original spec.
```

### Non-fix clause (HARD)

**D.3.1 MUST NOT be used as orchestrator override of legitimate D.5
findings.** If the finding is a real code defect (path (b)), the
correct path is D.4 re-round. Authoring a D.3.1 scope-refinement to
"explain away" a real defect is a framework violation: it rewrites
acceptance-rule intent post-hoc to match broken code. D.3.1 exists
solely for genuine spec ambiguities that were not apparent at spec
freeze.

### Entry criteria checklist (before authoring a D.3.1 artifact)

Orchestrator MUST verify all four:

1. External-family D.5 verifiers disagree on the same round.
2. Codex direct-run inspection of the code confirms the verifier is
   reading the spec clause strictly.
3. The strict reading produces an acceptance criterion that is
   either impossible to satisfy OR admits multiple incompatible
   readings of the same clause.
4. The user has explicitly authorized the scope-refinement (cite
   the directive in the D.3.1 artifact's `authorization:` field).

If any of the four fails → path (b) D.4 re-round. Do not author
D.3.1.

### Evidence

- **D9 canonical exemplar (path (a)):** D.5 r1 codex `Needs-fixes`
  vs gemini `Approve` on ALIGN-D9-D2-001; the § 8 wording required
  D9 to consume a D8-published factory that D8 § 16 did not
  publish, reducing the strict reading to "D9 cannot consume D8 at
  all." User-authorized D.3.1 clarified the acceptance rule. D.5
  r2 consensus Approve under clarified rule.
- **D12 counter-exemplar (path (b)):** D.5 r1 divergent, but the
  codex finding traced to a real code defect (AuthorityActionLike
  workaround + duck-typed acceptance). D.3.1 NOT used; D.4 r2
  fixed the code; D.5 r2 Approve under original spec.

Together D9 and D12 prove the taxonomy is load-bearing — same
trigger, different root causes, different resolution paths.

<!-- Provenance: docs/retros/phase-2-build-retro.md § 5 M2 + § 9 (do not collapse halt-trigger-#8 resolution into a single path); docs/.project-internal/reviews/d9-cli-surface-D.3.1-scope-refinement.md (exemplar); v1.4 Phase 3 commit 3.2 (M2) -->

## Merge safety (P8 clarification)

For the final merge, use a **fresh non-local clone** (not a worktree).
Worktrees share the parent clone's `.git`; if the origin state is
poisoned or tampered with, a worktree inherits the poison. For routine
per-phase dispatch, a worktree remains acceptable. The final-merge step
alone requires the fresh clone.

## D.6 Final-approval gate (v1.2+)

The D.6 gate is structural: one `FAILED` row fails the gate. Template
`07-final-approval-gate.md` produces the gate artifact with a
machine-readable table — columns `#`, `Prerequisite`, `Result`,
`Evidence class`, `Reproduction`. Result tokens are exact
`PASSED`/`FAILED`; Evidence class uses the allowed tag set defined in
Template 07.

**Primary mechanism (v1.2+).** `scripts/verify-d6-gate.sh
<final-approval-path>` parses the gate table and asserts every row is
`PASSED` with an allowed Evidence-class tag (`test-pass`,
`file-exists`, `grep-empty`, etc. — see Template 07 for the
definitive list). The script emits row-level diagnostics on failure
and exits non-zero. This is the default D.6 gate for v1.2+
deliverables; adopters run it against their deliverable's
final-approval artifact before invoking the merge sequence.

**Reviewer-dispatched alternative (edge cases only).** For
deliverables whose final-approval shape diverges from the standard
(multi-deliverable merges, specialized post-merge audits, manual
overrides), dispatch a reviewer family using Template 07 directly.
The reviewer produces the same artifact shape; the orchestrator
inspects the Gate outcome line manually. This path is deprecated for
routine deliverables — keep it available, but prefer the script for
reproducibility.

**Fixture regression.** `scripts/verify-all.sh` runs
`verify-d6-gate.sh` against `examples/d6-gate-fixture.md` on every
invocation as a regression guard. If the script's parser or the gate
schema drifts, the fixture check fails before any adopter's
deliverable run does.

**Strict-P3 lifecycle receipts (v1.6+, issue #5).** Pass `--strict-p3`
to enforce one additional row: Prerequisite `Strict-P3 lifecycle
receipts verified`, Evidence class `command-exit-0`, Reproduction
`scripts/llm-dev verify-lifecycle <manifest>`. When `--manifest <path>`
is supplied (or the artifact's frontmatter declares
`deliverable_manifest_path`), `verify-d6-gate.sh` delegates directly to
`scripts/verify-lifecycle.sh <manifest> --mode strict-p3` to confirm
that every required `(phase, role, family)` tuple in `model_assignments`
over `{B.1, B.2, D.2, D.5}` is backed by a hash-bound execution receipt.
The Reproduction cell is **never** executed via shell — the manifest
path comes from the CLI flag or the artifact's frontmatter, not from a
parsed table cell (security boundary).

`verify-adopter.sh` is **manifest conformance only**: it does not prove
lifecycle execution. To prove that real multi-family review + verifier
dispatch happened, adopters run `scripts/llm-dev verify-lifecycle
<manifest>`. Self-attested D.6 PASSED (an author family assembling a
green gate table without real Claude / Codex / Gemini review receipts)
fails strict-P3 verification by construction.

Forbidden under strict mode: D.6 PASSED claims, merge sequences, issue
closure, and "llm-dev complete" marketing language unless either
(a) `verify-lifecycle.sh --mode strict-p3` exits 0 with status
`strict_p3_review_complete`, or (b) the manifest invokes the named
`provider-limited-review-exception` with cited user authorization,
preserved strict-P3 gap, and warning-only caveat rendered verbatim in
the final report. Local receipts are consistency-bound but unsigned;
HMAC + GitHub attestation is the CI hardening path (future work — do
not overclaim).

**Release-action split (v1.5.x+, mandatory section in every D.6 gate
artifact).** `templates/07-final-approval-gate.md § Release-action
split (v1.5.x+)` defines a 5-row table — `git commit`, `git tag`,
`git push`, GitHub release, issue closure — that every D.6 gate
artifact MUST include. The table answers a different question than
the gate prerequisites: "did the session execute the release
operations, or are they deferred to the maintainer?" D.6 PASSED means
the lifecycle / session gate passed; it does NOT mean release
operations have happened. A row flipping to "Performed in session?
yes" requires explicit user authorization recorded in the manifest,
tracker, or one-shot handoff prompt (O7). The default for every row
is `Deferred to maintainer? yes`.

---

## Parallel execution (v1.3+, expert mode)

Parallel execution is running **two or more deliverables concurrently**
on distinct feature branches. Each deliverable retains its own
manifest, tracker, review board, and final-approval gate. Validated
at n=2 with zero merge conflicts, zero doc-index-map races, zero
scope-lock near-misses. A second adopter explicitly recommends
codifying as **expert mode** with disjointness gates before n≥3.
This section codifies the protocol.

<!-- Provenance: validated at n=2 on johnny-os D5+D6 ∥ D7 (2026-04-17); folio.love retro §7 expert-mode guidance -->

**Worktree isolation boundary.** Parallel execution requires one active
slice/session per dedicated git worktree. The shared/root checkout is
meta/control-plane only while sibling sessions are live; it is not an
implementation, board-dispatch, provider-fallback, rebase, push, or
lifecycle-verification workspace. Do not run `git checkout` or `git switch`
in a shared/root checkout used by another active session. If a slice
worktree is missing, create or request it with `git worktree add` rather
than continuing in the root checkout. Lock files may help coordinate
operators, but dedicated worktrees are the actual concurrency boundary.

**When parallel execution is permissible.** Disjointness across all
four axes MUST hold — if any axis fails, run sequentially.

1. **Code surface.** The deliverables' `scope.allowed_paths` sets
   are non-overlapping. Reciprocal `scope.forbidden_paths` entries
   list the sibling's `allowed_paths`, so each worker halts if it
   would touch the other's surface.
2. **Review surface.** Neither deliverable's review verdicts / retros
   reference the other's artifacts. Review-board independence holds
   (each deliverable runs its own 3-family board).
3. **Upstream learning.** Neither deliverable's manifest / spec
   depends on the other's lifecycle output. If the retro of A would
   meaningfully change the scope of B, they must run sequentially
   so A's retro lands before B's Phase 0.
4. **CLI dispatch budget.** Parallel runs double (or triple) the
   CLI-family dispatch rate. Adopter must have headroom on the
   flakiest family's provider-side capacity (typically Gemini).
   If a fall-through model list (`cli_capability_matrix.<FAMILY>.fallback_models[]`)
   is empty, parallel is not safe.

**Core protocol.**

- **Worktree isolation (execution boundary).** Each active deliverable/slice
  runs from a dedicated worktree under the adopter's worktree root. Before
  long-running board dispatch, provider-limited fallback, rebase, push/
  force-push, or lifecycle verification, the orchestrator runs
  `git status --short --branch` from that worktree and confirms the expected
  branch/head. A missing worktree routes to `git worktree add` (or a user
  request to create it), never to the shared/root checkout.
- **Doc-index hygiene (single-touch).** Each deliverable runs the
  project's `<DOC_INDEX_ACTIVATION?>` command exactly once at session
  START and `<DOC_INDEX_ARCHIVE?>` exactly once at session END. No
  mid-lifecycle regeneration. Any shared doc-index state file (the
  auto-generated context map, the AI-agent conventions file) is
  touched only by the orchestrator, never by mid-lifecycle workers —
  Template 01 implicit logs-path prohibition covers `<LOGS_DIR>`; the
  shared doc-index files should also appear in each deliverable's
  `scope.forbidden_paths`.
- **Shared-sequencing files use TBD stamps.** `CHANGELOG.md` and
  `ROADMAP.md` accrue `TBD` placeholder stamps during each
  deliverable's lifecycle; the orchestrator replaces TBDs with real
  merge SHAs post-merge, one deliverable at a time.
- **Manifest declares siblings.** Each manifest lists the concurrent
  deliverables in `sibling_deliverable_ids[]` (v1.3+ schema). The
  orchestrator verifies **reciprocal declaration** at 0-setup
  (`check-handoff.sh` can be extended to check both manifests as
  a pair; currently the orchestrator does this manually).
- **Orchestrator-gated merge.** Each deliverable halts at D.6 PASSED
  and awaits explicit merge authorization. The orchestrator chooses
  merge order (typically "whichever was ready first") and runs
  merges serially. Post-merge: the second deliverable rebases onto
  the new main state BEFORE running verify-all.sh again, and
  invokes `scripts/post-rebase-tracker-restamp.sh <tracker-path>`
  to rewrite pre-rebase SHAs in the tracker's Evidence column.
- **Rebase-clean policy.** The post-rebase `verify-all.sh` must
  remain green. If the rebase introduces conflicts on non-generated
  files, halt — do NOT auto-resolve; the sibling's merge has
  changed semantics that the second deliverable must consciously
  adopt.
- **Scoped cleanliness gates (v1.11.0+).** Parallel deliverables MUST
  NOT use repo-wide `git status --porcelain` expect-empty branch
  gates — a sibling session's legitimate in-flight files fail them
  spuriously. Declare `scope.cleanliness {pathspecs[],
  exclude_pathspecs[]}` and gate via
  `scripts/clean-tree-scoped.sh --manifest <path>`, with
  `review-board` in `pathspecs` and `review-board/.external/` in
  `exclude_pathspecs` so wrapper-capture noise from sibling sessions
  is excluded. `scripts/verify-cleanliness-scope.sh` enforces this
  for `manifest_version >= 1.11.0` manifests with non-empty
  `sibling_deliverable_ids[]`.

**Parallel-execution context in the deliverable handoff (S-16).** When
a deliverable is part of a parallel run, its orchestration handoff
document (`docs/handoffs/YYYY-MM-DD_<slug>-<version>-orchestration.md`)
carries a top-level "Parallel execution context" section with:

1. **Sibling deliverable IDs.** Each concurrent deliverable named by
   `id` and branch.
2. **Merge-order policy.** "First to D.6 merges first" / "Deterministic
   order per manifest" / etc. Explicit so the orchestrator's gated-merge
   step doesn't race.
3. **Shared-file TBD-stamp list.** Which files will carry TBD stamps
   and which the post-merge stamp pass will rewrite.
4. **Coordination checkpoints.** Named tracker rows where each
   deliverable pauses to confirm the sibling's state (typically at
   0-setup, C, D.5, D.6 entrance, pre-merge).
5. **Worktree isolation.** The root checkout path marked
   meta/control-plane only, the dedicated slice worktree path, and the
   pre-long-running-operation `git status --short --branch` checkpoint.

This structure is mandatory when `sibling_deliverable_ids[]` is
non-empty in the manifest. A handoff that declares siblings without
the context section is malformed (belt-and-suspenders; verify-adopter
could be extended to check this at 0-setup).

**Known limits (n=2 proven).** At n=2 with disjoint code surfaces and
adequate CLI budget the protocol is clean. Unknowns carried forward:
- n≥3 behavior — needs empirical test before scaling past 2.
- Non-disjoint code-surface pairs — not tested; assume sequential
  until tested.
- Failure-mode: orchestrator forgets one of two `ontos log -e`
  calls. Currently no recovery step; Rec for v1.4 — a post-merge
  ontos-log completeness check.

**Tracker-SHA re-stamp after rebase.** `scripts/post-rebase-tracker-restamp.sh
<tracker-path>` walks the tracker's Evidence column, matches
pre-rebase SHAs by commit message (via `git log --format='%H %s'` on
the post-rebase branch), and rewrites to the post-rebase SHAs.
Addresses D7 §What-broke #6 (tracker SHA staleness observed after
the D7 rebase onto post-D5+D6 main). Run as the first post-rebase
step; commit as its own small tracker-only commit.

Evidence: D5+D6 Rec #7 + D7 Rec #5 (cross-deliverable recommendation
to codify); D7 Rec #12 (tracker re-stamp helper); folio §7 (codify
as expert mode with disjointness requirements, 4 axes above).

---

## Failure-mode catalog (observed → framework remediation)

| Failure mode                                                   | What goes wrong                                     | Framework remediation                                                              |
|---------------------------------------------------------------|-----------------------------------------------------|------------------------------------------------------------------------------------|
| **Hardcoded smoke assertions drift**                          | Copied prompts carry stale cardinality (`len==16` when actual is 64) | P12 + manifest is source of truth; generator (v2) substitutes assertions from manifest |
| **Tool CLI drifts during a run**                              | Docs say `tool health`; CLI now exposes only `tool doctor`  | Dispatch preamble's "CLI drift notes" captures live divergence; orchestrator substitutes in `<DOC_INDEX_TOOL>` calls |
| **Workers cannot execute shell / git / tests**                | Worker claims a result it cannot verify              | P2 evidence labels (`direct-run` vs `static-inspection`); orchestrator runs gates and labels `orchestrator-preflight` |
| **Generated files conflict on merge**                         | Context maps, lockfiles, indexes regenerated per branch | P7: regenerate from target; halt only on non-generated conflict                    |
| **Tracker ownership violations**                              | Worker edits an orchestrator-only row                | P11 + tracker has explicit `owner` column; orchestrator reverts unauthorized writes |
| **Approvals without evidence**                                | "Looks good" with no file:line                        | P5 + meta-consolidator downgrades unsupported blockers to should-fix               |
| **Scope creep**                                               | Worker edits `migrations/` while doing `src/currency/` | P6 + dispatch preamble inlines no-touch paths; worker halts on no-touch violation  |
| **Stale identifiers in copied prompts**                       | Phase / deliverable names left over from a prior run  | P12 + v2 generator emits per-deliverable prompts from a single manifest            |
| **Final approval is a vibe**                                  | "Overall looks good" verdict without checklist        | P9 + `07-final-approval-gate.md` is a yes/no table; one `no` fails                 |
| **Role fatigue**                                              | One session carries Peer AND Adversarial and becomes neither | P10 one-role-per-session; contract identity block names the single role            |
| **Author family reviews its own artifact**                    | Model bias blind spot                                 | P3 + manifest generator rejects assignments where author family appears as reviewer in the same phase |
| **Worker halts because of missing tooling**                   | E.g., no `rg` on the worker host                      | Halt classification `capability-mismatch` → orchestrator reassigns or supplies preflight |
| **Process substitution (framework lifecycle claimed without gates)** | Orchestrator describes the deliverable as framework-governed while skipping Phase B / D.3 / D.5 / D.6 | P18 + `templates/02` `**Mode:**` field + `scripts/verify-lifecycle-claim.sh` (orchestrator-side halt class `process-substitution`; worker-side halt class `mode-substitution`) |

---

## Guardrails that consistently paid off

- **Evidence labels on every claim.** Cheap to require; makes
  consolidation mechanical.
- **Scope lock as runnable asserts.** `rg` patterns with expected exit
  codes beat prose policies.
- **Canonical artifact protection.** Only the meta-consolidator writes the
  unsuffixed verdict. No race, no overwrite, clean audit.
- **No-fast-forward merges.** Branch history preserves the full review
  trail, including downgraded blockers.
- **Structured final-approval gate.** A `no` on any row forces a specific
  remediation, not a general "do better."

---

## When to skip v2 and stay on v1

The manifest generator (v2) is worth building when you run the framework
on more than a handful of deliverables per quarter and the prompt-cloning
cost becomes real. For a single deliverable or a one-off experiment, hand-
composing prompts from the templates is fine. v1 is usable as-is; v2 is
an ergonomic upgrade, not a correctness upgrade.

---

## Known limits of v1.1

- Requires at least four model-family CLIs (one author + three non-author
  reviewers). Projects with fewer cannot use v1.x; there are no degraded
  modes. See README "Prerequisites" for the exact rule. User-facing
  deliverables may reuse one of those four families as the Product reviewer
  in a separate P10 session (no raised floor).
- Manifest generator is spec-only; hand-composition is the v1 workflow.
  Implementation ships in v2 (see `ROADMAP.md` and
  `manifest/generator-spec.md`).
- The `infra-bootstrap` template is opt-in and intentionally
  hardware-agnostic; project-specific infra details live in your local
  `tokens.local.md`, not the template body.
- Pre-A Validation Run (Template `18`) observes a run; it does not *drive*
  one. Workers that need to execute deployed code depend on the orchestrator
  (or host-project CI) to produce the run; the template consumes the run's
  output.

---

## Review board for the framework itself

Before declaring v1.0.0 stable, run the framework on itself:

1. Treat the bundle as a deliverable. Manifest it.
2. Dispatch a three-lens review board across the core artifacts
   (`framework.md`, every template, `generator-spec.md`).
3. Meta-consolidate. Fix blockers. Bump to v1.0.0.

This is the intended first use of the framework in the host project.

## Framework-slice self-receipting (v1.9.5+) — operator guidance

When you are authoring a *framework slice* (a deliverable that
modifies the framework bundle itself rather than user-facing code),
you have two honest paths at D.6:

1. **Receipts-only path (default).** The slice produces canonical
   B.1 / D.2 / D.5 receipts only. D.6 narrates D.3 / D.4 / D.6
   prose without mechanical hash-binding.
   `scripts/verify-lifecycle.sh` exits `review_pending` because the
   receipts side does not cover D.3 / D.4 / D.6. This is the v1.9.4-
   and-earlier default and is still permitted.

2. **Self-receipting path (v1.9.5+).** The slice produces canonical
   B.1 / D.2 / D.5 receipts AND declares
   `lifecycle_receipt_inventory_path` pointing at a v3 inventory
   that ALSO carries `orchestrator_artifacts[]` for D.3 / D.4 / D.6.
   `scripts/verify-lifecycle.sh --mode provider-limited-fallback`
   exits `provider_limited_fallback_complete` instead of
   `review_pending` because the convention discharges the
   orchestrator-authored decision artifacts via hash-binding.
   **Note (PR #36 round-2):** `schema_version: 3` REQUIRES a
   non-empty `orchestrator_artifacts[]` list. A v3 inventory
   without it fails closed with
   `orchestrator-artifact-required-under-v3` at both the schema
   layer and the verifier layer — there is no "v3-shaped but
   convention-opted-out" inventory. If you want receipts-only
   proof, stay on `schema_version: 2`.

**When to adopt the self-receipting path.**

- The slice's D.5 verifier family is DISTINCT from the orchestrator's
  author family (no dogfood overlap). Then `orchestrator_artifacts[]`
  validate without triggering the re-adjudication rule.
- The slice's D.5 verifier family OVERLAPS the orchestrator's author
  family (common dogfood case — both claude). Then each D.3 / D.6
  orchestrator_artifact MUST declare a `re_adjudication_ref` that
  resolves in `manifest.re_adjudication_queue[]`. Add the queue
  entry at Phase D.5 / D.6 once the actual artifact paths exist
  (the `artifact_under_judgment` field requires a concrete path).
  v1.9.5 itself defaults to **fixture-only proof** with the dogfood
  pass deferred to v1.9.6 — adopt this same pattern when you hit the
  same overlap.

**What `orchestrator_artifacts[]` cannot do.**

- Discharge a missing receipt tuple. The receipts side at
  B.1 / B.2 / D.2 / D.5 remains the sole proof of independent
  review / verifier execution. Orchestrator artifacts are
  lifecycle-ADJACENT, not lifecycle-REPLACEMENT.
- Certify strict-P3. The defensive constant
  `counts_toward_strict_p3: false` is verifier-enforced — setting it
  to `true` fires `orchestrator-artifact-strict-p3-claim-rejected`
  and hard-fails regardless of mode. Self-receipting is a
  `provider_limited_fallback`-mode discharge mechanism only.

**D.6 mechanical-backing rule.** The slice's D.6 gate file body
MUST cite every D.3 and D.4 `orchestrator_artifacts[].output_artifact_sha256`
verbatim (D.6's own sha cannot self-cite; the regression guard
skips the self-row). This converts the v1.9.5 acceptance criterion
#5 "D.6 wording becomes mechanically backed" from prose into a
grep-checkable assertion. See the v1.9.5 manifest's
`RG-v195-d6-cites-orchestrator-artifact-sha` regression guard for
the canonical check.

See
[docs/specs/v1.9.5-framework-slice-self-receipting-spec.md](docs/specs/v1.9.5-framework-slice-self-receipting-spec.md)
§ 2 for the full Phase A answers and § 6 for the fixture catalog.
