---
id: pr-63-v1-10-3-pr160-remediation-D.2-claude-opus-alignment
deliverable_id: pr-63-v1-10-3-pr160-remediation
phase: D.2
role: alignment
family: claude-opus
evidence_labels_used: [direct-run, static-inspection]
reference_documents_consulted:
  - framework.md
  - CHANGELOG.md
  - README.md
  - manifest/deliverable-manifest.schema.yaml
  - manifest/lifecycle-receipt-inventory.schema.yaml
  - templates/02-phase-dispatch-handoff.md
  - templates/04-review-board-alignment.md
  - templates/07-final-approval-gate.md
  - templates/08-retrospective.md
  - templates/12-spec-author.md
  - templates/13-implementation-author.md
  - templates/15-verifier.md
  - templates/24-meta-orchestrator-kickoff.md
  - docs/logs/2026-06-04_v1-10-3-pr160-remediation.md
  - scripts/verify-version-bump.sh
  - "company-os PR #160 retro: docs/reports/company-os-phase2-plus-adopter-retro-for-llm-dev-framework.md (branch docs/adopter-retro-phase2-llm-dev-framework)"
status: completed
---

# Alignment Review — pr-63-v1-10-3-pr160-remediation / D.2 / claude-opus

Lens: "Does this match approved docs?" This artifact is strict-P3 alignment
evidence (no provider-limited fallback flags set; absence is the strict
default per `templates/04` v1.5.x guidance).

**Attestation.** `git branch --show-current` = `codex/v1-10-3-pr160-remediation`;
`git rev-parse HEAD` = `e4791423f73c638744a4b82ce33dfa45c76f9c51`;
`git merge-base main HEAD` = `0e189d8`. Change set: 27 files, +1323/−82
(`git diff --stat main...HEAD`, direct-run). The current worktree IS the PR
head.

**Requirements source.** company-os PR #160 is OPEN/unmerged (verified via
`gh pr view 160`; head branch `docs/adopter-retro-phase2-llm-dev-framework`).
It is a docs-only adopter retro adding one report. I fetched that report from
the PR branch via `gh api …/contents/…?ref=…` (direct-run) and used its
findings A1–A7, B1–B4, C1–C5, D1–D3, E1–E4 and the §2 backlog table as the
authoritative gap list. The retro explicitly "asserts no disposition on
existing issues — the framework session decides those" (retro §intro, lines
34–35), so the framework slice legitimately selects its own remediation scope.

---

## 1. Architecture compliance

The PR is a hardening **implementation slice**, not a spec; it introduces no
new doctrine principle and no module-layer boundary change. Each new contract
maps onto an existing framework.md principle rather than inventing a parallel
structure:

- `authorship.*` (manifest) + `actual_executed_family` (receipts/orchestrator
  artifacts) serve the **P3** author-family-exclusion model
  (`framework.md:159-184`, "The author family is excluded from reviewing its
  own artifact"). `verify-lifecycle.sh` now treats
  `authorship.deliverable_author_families[]` as authoritative for the author
  set and falls back to `model_assignments[A/C/D.4]` for legacy manifests
  (diff hunk at `scripts/verify-lifecycle.sh` ~L994-1057, static-inspection).
  This is doctrine-consistent: it refines *who counts as author* without
  weakening the exclusion.
- The GPT literal-pin inference and the mixed-provider-pin FAIL align with
  **P14** (`framework.md:564-621`). P14's prohibition is that an orchestrator
  may not pick *another provider's* model. The new code only (a) infers
  `gpt` family when the dispatch entry is itself `family: gpt` with a `gpt-*`
  literal — self-evident same-provider attestation, not cross-provider
  selection — and (b) the cross-provider FAIL at
  `verify-family-dispatch.sh` (the `auth_provider != fam_provider` branch)
  is preserved verbatim. P14's "orchestrator out of the selection loop for
  non-self families" invariant is intact.
- The `gated`/`withheld` D.6 path and the post-D.6 scope gate operate within
  **P9 (structured final-approval gate)** and the F-series strict-P3 surface;
  they add honest terminal states and a drift gate, not a bypass.

No layer/import violation. Compliant.

## 2. Diagram-architecture cross-reference

Not applicable. The change set contains no architecture diagrams; the
modified templates (02, 07, 08, 12, 13, 15, 24) are prose meta-prompts.
`git diff --name-only main...HEAD` (direct-run) shows no diagram or image
assets. No mismatch possible.

## 3. Roadmap alignment

The "roadmap" for this slice is the PR #160 retro's finding list + §2 backlog
table. I built the gap→remediation matrix and verified each claimed
remediation corresponds to a real retro gap, with direct-run anchors:

| Retro finding (severity) | Remediation in PR | Anchor (verified) |
|---|---|---|
| A1 Gemini H1 at dispatch (P1) | `require-h1` mode + `_H1_HEADING` | `verdict_shape.py` `_has_h1_heading`; `dispatch-family-review.sh` sets `require-h1` for `family==gemini` at artifact/receipt shape gates |
| A2 verdict first-line bare word (P1) | named diagnostic `verdict-line-labeled` | `verdict_shape.py` (rule pre-existing; diagnostic new) |
| A3 `Verified` brittle (P2) | `verdict-verified-rejected` + template 15 | `verdict_shape.py`; `templates/15-verifier.md` |
| A4 GPT literal pin needs family (P1) | infer `gpt` from `family:gpt`+`gpt-*` | `verify-family-dispatch.sh` `effective_authoring_session_family` |
| A5 mixed literal pins (P2) | `p14-model-pin-mixed-bundle` FAIL | `verify-family-dispatch.sh` `literal_pin_providers` |
| A6 claude preamble (P2) | `strip_bounded_leading_preamble` + caveat | `verdict_shape.py`; dispatch `strip-preamble` + `raw_transcript_promoted_after_bounded_preamble` |
| A7 re-review vs original artifact (P2) | **not addressed; no documented deferral** | (file-existence attestation §6) |
| B1 D.6 grammar published (P1) | status/halt_reason/manifest-path documented | `templates/07-final-approval-gate.md` |
| B2 gated D.6 explicit (P2) | `--allow-gated` + `status: gated|withheld` | `verify-d6-gate.sh`; `templates/07` |
| B3 post-D.6 normative gate (P1) | `verify-post-d6-scope.sh` | new script + schema enum |
| B4 dispatched final-approval pattern (P2) | **not addressed; no documented deferral** | (file-existence attestation §6) |
| C1 code-scoped match (P1) | `token-scope` subcommand | `verify-authoring-constraints.py` |
| C2 proximity scan (P0) | `proximity` subcommand | `verify-authoring-constraints.py` |
| C3 AC-03 scanner (P0) | `ac-impl-detail` subcommand | `verify-authoring-constraints.py` |
| C4 `--explain-regex` + portability docs (P1) | flag + case-insensitive content match | `check-meta-orchestrator-handoff.sh` |
| C5 concurrency envelope + executable cleanup tests (P1) | schema field + template 12/13 prose | `concurrency_envelope` (schema); `templates/12`,`templates/13` step 12 |
| D1 orchestrator roles excluded from author set (P1) | `authorship.*` split | `manifest schema`; `verify-lifecycle.sh` |
| D2 429 ≠ provider-limited (P1) | `wrapper_429_classification` gating of `receipt_fallback` | `dispatch-family-review.sh` |
| D3 `actual_executed_family` + break-point check (P0) | field + B.3/D.3/D.6 executor-overlap fail | schema + `verify-lifecycle.sh` `orchestrator-artifact-breakpoint-executor-overlap` |
| E1 adopter-clean verify-all (P2) | `--adopter-mode --manifest` | `verify-all.sh` |
| E2 `__pycache__` gitignore (P2) | already present pre-PR (`.gitignore:2`) | direct-run; not re-added (correct) |
| E3 handoff base staleness (P1) | `verify-handoff-base.sh` | new script; `templates/24` |
| E4 F37 batch ergonomics (P2) | auto batch-id for B.1/B.2/D.2/D.5 | `dispatch-family-review.sh` |

22 of 24 retro findings are remediated with verified anchors. The two
exceptions (A7, B4) are the lowest-priority (P2) items and are discussed in
§6/§7/§8. Every P0 (C2, C3, D3) and every P1 except A7's group-mate is fully
landed. Roadmap alignment is strong.

## 4. Constraint verification

| Constraint | Source (doc:lines) | Verified? | Evidence |
|---|---|---|---|
| Patch bump obeys the two release invariants (enum widening; SHA stamp) | `framework.md:1081-1105` | Yes | `verify-version-bump.sh` OK; enum includes `1.10.3`; all 13 historical preserved (direct-run) |
| `manifest_version` enum widened to include the released string | `framework.md:1086-1099` | Yes | schema enum diff adds `"1.10.3"` (static-inspection); `verify-version-bump.sh` passes (direct-run) |
| New manifest fields are additive (not in `required`) | P3/back-compat (review brief) | Yes | root `required` unchanged; `authorship`/`concurrency_envelope`/`post_d6_change_disposition` absent from `required`; `authorship` has no required sub-fields (direct-run python) |
| New receipt field additive | back-compat | Yes | `actual_executed_family` in no `required` array anywhere in receipt-inventory schema (direct-run python) |
| Existing manifests still validate under widened schema | back-compat | Yes | `verify-schema.sh` OK, 2 manifests validated (direct-run) |
| P14 cross-provider prohibition preserved | `framework.md:564-621` | Yes | cross-provider FAIL branch unchanged in `verify-family-dispatch.sh`; inference only relaxes same-provider attestation (static-inspection) |
| P3 author-family exclusion still enforced (now `actual_executed_family`-aware) | `framework.md:159-184` | Yes | `actual-executed-family-in-review` + adversarial provider-distinct now keyed on `actual_executed_family` (static-inspection) |
| Gated D.6 cannot certify strict-P3 | `framework.md:998+` / `templates/07` | Yes | `verify-d6-gate.sh`: `status in {gated,withheld}` + `strict_p3` → exit 1; requires `halt_reason`; rejects PASSED rows (static-inspection); fixture PASS (direct-run) |
| Verdict canonical vocabulary unchanged | F35 / `verdict_shape.py` | Yes | `VERDICT_VOCAB` untouched; only diagnostics + `require_h1` added (static-inspection) |
| Three new CLIs enumerated across changelog/README/wrapper | contract-enumeration discipline | Yes | each of the 3 CLIs present in CHANGELOG.md, README (description + command table), `scripts/llm-dev` (dispatch+usage+notes) (direct-run grep) |

## 5. Backward compatibility

No breaking change identified; all surfaces are additive.

- **Schema (deliverable manifest).** Enum *widened* (superset). New fields
  `authorship`, `concurrency_envelope`, `post_d6_change_disposition` are
  optional and absent from the root `required` list (root `required`
  byte-identical to prior). Direct-run: existing example manifests validate.
  Note: root `additionalProperties: False` is **pre-existing**; old manifests
  validate because they omit the new keys, and the new keys are now defined.
- **Schema (receipt inventory).** No `schema_version` bump (correctly — the
  doc header states "v1.10.3: no schema-version bump").
  `actual_executed_family` is optional with documented fallback to `family`.
  Verifier honors the fallback (`r.get("actual_executed_family") or fam`), so
  legacy v1/v2/v3 inventories are unaffected.
- **CLI flags / exit codes.** New flags are purely additive:
  `verify-d6-gate.sh --allow-gated`, `verify-all.sh --adopter-mode
  --manifest`, `check-meta-orchestrator-handoff.sh --explain-regex`. Default
  (no-flag) invocations are unchanged. Three new subcommands on `scripts/llm-dev`.
  No existing flag removed or repurposed.
- **One behavioral change to flag (additive-tightening, correctly scoped).**
  Gemini receipts/artifacts now require an H1 heading at promotion/append time
  (`require-h1`). This *tightens* acceptance for the gemini family only and
  exactly matches the bundle-verify rule that `verify-family-dispatch.sh`
  already enforced — i.e., it closes a gap where dispatch passed but bundle
  verify failed (retro A1). Template 02 is updated to state "an H1 heading
  (`# ...`)" so the template contract matches the code. Not a silent break.
- **429 receipt classification change (D2).** A recovered same-family 429 now
  yields a strict receipt with a throttle caveat instead of
  `provider_limited_fallback: true`. This is a semantic change to *new*
  receipts only; it does not rewrite historical receipts and aligns with the
  retro's explicit "keep strict-P3 receipts clean" ask. Documented in
  CHANGELOG and README. Acceptable and flagged.

## 6. Consistency check

No silent override of a prior decision detected. The changes *extend* prior
F-series decisions rather than reverse them:

- **F35 verdict-shape predicate** is extended (`require_h1` param + named
  diagnostics), not redefined. The bare `## Verdict` heading requirement and
  the canonical `{Approve|Request changes|Reject|Concur}` vocabulary are
  **unchanged** (the docstring already specified `## Verdict` pre-PR; the diff
  adds `require_h1` + diagnostics only). Per the review brief's accuracy
  guard, I do **not** report the bare-`## Verdict` rule as a PR-introduced
  regression — it is pre-existing.
- **F34 dispatch-identity split** is the prior basis for the new
  `authorship.*` fields; the new fields are additive precedence
  ("explicit fields take precedence", template 02), consistent with the
  existing `deliverable_author_family`/`deliverable_author_families` design.
- **F37 sibling attestation** is extended with an auto batch-id default for
  B.1/B.2/D.2/D.5; the explicit batch-id/`sequential_dispatch_caveat` paths
  remain valid. No reversal.

**File-existence attestation for the two "not addressed" findings** (run
before asserting absence): branch `codex/v1-10-3-pr160-remediation`, HEAD
`e479142`. `git grep -lniE "re-review protocol|against the
(original|restored|pre-revision)|snapshot the reviewed artifact"` over
`templates/* playbook.md framework.md docs/*` returned **no match** → retro
**A7** (re-run a revised-artifact review against the *original/restored*
artifact) is genuinely undocumented. `git grep` for the B4 pattern
("dispatched final-approval … defers authoritative proof to post-commit
verify-d6-gate") returned **no match** → retro **B4** is undocumented. Neither
omission contradicts a prior decision; they are simply uncovered backlog items.

## 7. Deviation report

| Divergence | Authority cited? | Authority source | Severity |
|---|---|---|---|
| v1.10.3 is a **patch** bump despite adding 3 public CLIs + 3 manifest fields | Yes (implicit, doctrine + precedent) | `framework.md:1081-1105` enumerates "patch / minor / major" with the only two mechanical invariants = enum-widen + SHA-stamp; **no rule** forces minor for additive surfaces. Precedent: v1.10.1 and v1.10.2 were both patch bumps that added new CLIs (`repair-redispatch`) + new schema fields. CHANGELOG.md:4 "Versioning is bundle-scoped." | Not a deviation (honest under approved docs) |
| Retro A7 (re-review-against-original protocol) not documented and not explicitly deferred | No | retro §2 P2 row "Promotion parser tolerance + protocols (A3,A5,A6,A7)" acceptance names "a re-review protocol [is] documented/handled" | should-fix |
| Retro B4 (dispatched final-approval / post-commit verify-d6-gate as the expected pattern) not documented and not explicitly deferred | No | retro B4 (P2; not in §2 backlog table) | minor |
| `concurrency_envelope` schema field is declared but not machine-validated by any script | Yes | retro C5 asked for a "template field" + "a D.2 rule," satisfied by `templates/12`+`templates/13` prose; no script *claims* to enforce it, so no template-says-X-code-does-Y mismatch | minor (transparency note) |

The patch-vs-minor question (raised in the review brief) resolves to **not a
deviation**: the framework's own release discipline and its immediate v1.10.x
precedent treat additive CLIs + additive optional schema fields as patch-class
work. Reporting it as blocking would contradict `framework.md:1081-1105`.

## 8. Issues found

### Blocking

None. No approved-document violation rises to blocker grade. All P0/P1 retro
findings with mechanical acceptance criteria are landed with verified anchors;
schema changes are additive and backward-compatible (direct-run proof); P3 and
P14 doctrine are preserved; the three new CLIs satisfy the
contract-enumeration discipline (changelog + README + wrapper anchors).

### Should-fix

| ID | Description | Authority violated | Artifact location | Evidence | Suggested action |
|----|-------------|--------------------|-------------------|----------|------------------|
| A-1 | Retro finding **A7** (after a revision, re-review must run against the *original/restored* artifact; re-runs renumber findings) is neither implemented nor recorded as a documented deferral. The §2 backlog row that groups A7 (with A3/A5/A6) has acceptance "a re-review protocol [is] documented/handled"; A3/A5/A6 landed but the A7 protocol did not, so that named backlog row is only partially satisfied without a noted scope-down. | retro §2 P2 row "Promotion parser tolerance + protocols (A3,A5,A6,A7)" (PR160 retro `docs/reports/…phase2-plus-adopter-retro…md`, §2 table) | absent — `git grep` over `templates/* playbook.md framework.md docs/*` returns no match (file-existence attestation, §6) | direct-run (git grep) + static-inspection | Add one paragraph to `templates/16`/`playbook.md` (re-review protocol: snapshot the reviewed artifact, run the lens against the restored pre-revision version, reconcile renumbered citations), OR add an explicit "A7 deferred to a follow-up slice" line in `docs/logs/2026-06-04_v1-10-3-pr160-remediation.md`. |

### Minor

| ID | Description | Authority | Artifact location | Evidence | Suggested action |
|----|-------------|-----------|-------------------|----------|------------------|
| A-2 | Retro finding **B4** (a dispatched final-approval counts its own in-flight dispatch as pending, so D.6 verifies the strict row from B.1/D.2/D.5 receipts and defers authoritative proof to the post-commit `verify-d6-gate.sh` — "worth documenting as the expected pattern") is not documented and not explicitly deferred. P2; not in the §2 backlog table. | retro B4 (PR160 retro, §B) | absent — `git grep` returns no match (§6) | direct-run + static-inspection | Add a one-line note to `templates/07-final-approval-gate.md` describing the deferred-authoritative-proof pattern, or note B4 as out-of-scope in the remediation log. |
| A-3 | `concurrency_envelope` (manifest schema) is a declaration-only field with no consuming verifier (`grep concurrency_envelope scripts/` → none), whereas the parallel `post_d6_change_disposition` field IS consumed by `verify-post-d6-scope.sh`. This is consistent with retro C5 (which asked for a field + a template D.2 rule, both delivered) and is not a template-vs-code contradiction, but the asymmetry is worth a one-line schema comment so future readers do not expect mechanical enforcement. | retro C5 acceptance (field + rule, not gate) | `manifest/deliverable-manifest.schema.yaml` `concurrency_envelope` (~L470-488) | direct-run grep | Optionally add "declaration-only; enforced by Phase-A/D.2 review discipline, not a verifier" to the field description. |

### Accuracy notes (not findings — recorded to prevent mis-report)

- The bare `## Verdict` heading requirement is **pre-existing** (F35); this PR
  did not change that regex. Not a regression.
- `verify-version-bump.sh` reports CHANGELOG "latest" as `1.9.2` because its
  regex keys on the older `## vX.Y.Z — Released DATE` heading form, while the
  v1.10.x entries use `## vX.Y.Z — Title (released DATE)`. This heading style
  is **pre-existing since v1.10.0** (confirmed via `git show
  main:CHANGELOG.md`), not introduced by this PR, and the check still PASSES
  because enum membership (the actual invariant) holds. Out of scope per the
  accuracy guard; flagged only so it is not mistaken for a PR regression.

## Verdict

Approve

Rationale (alignment lens only — "does this match approved docs?"):

1. **Doctrine fidelity.** Every new contract maps onto an existing framework
   principle. The `authorship.*` / `actual_executed_family` work refines P3's
   author-family exclusion without weakening it (and the lifecycle verifier
   now keys the adversarial provider-distinct check and the B.3/D.3/D.6
   break-point check on the *actually-executed* family — exactly retro D3/D1).
   The GPT-pin inference stays inside P14: it relaxes only same-provider
   attestation and preserves the cross-provider prohibition verbatim
   (`framework.md:564-621`). F34/F35/F37 are extended, not overridden.

2. **Versioning is honest.** The patch bump is correct under
   `framework.md:1081-1105` (which imposes no minor-for-additive-surface rule)
   and matches the v1.10.1/v1.10.2 precedent of patch bumps that added CLIs +
   schema fields. The enum-widening invariant is satisfied and
   `verify-version-bump.sh` passes (direct-run).

3. **Backward-compatible.** All new manifest/receipt fields are optional and
   absent from every `required` list; existing example manifests validate
   under the widened schema (direct-run `verify-schema.sh`). The only
   tightening (Gemini H1 at dispatch; 429 reclassification) is additive,
   family-scoped, documented in CHANGELOG/README/template 02, and closes the
   exact dispatch-vs-bundle gap the retro named.

4. **Contract-enumeration discipline met.** The three new CLIs are anchored in
   CHANGELOG, README (description + command table), and the `scripts/llm-dev`
   wrapper (dispatch + usage + notes); template-documented contracts (gated
   D.6 in template 07; concurrency envelope in template 12; verdict-word in
   template 15; authorship in template 08) match what the scripts enforce.
   There is no spec artifact in this slice, so the template-12 §11 spec
   checklist does not bind; the implementation-side anchor check passes.

The two open items (A-1/A7 should-fix, A-2/B4 minor) are the lowest-priority
(P2) retro findings, do not contradict any approved document, and the retro
itself delegates scope selection to the framework session — so they are
documentation-completeness gaps, not alignment violations. They do not block
approval; they warrant a one-line deferral note or a short protocol paragraph
in a follow-up.

## 10. Notes

- Evidence labels used: `direct-run` (git attestation, `gh` PR/API fetches,
  `verify-version-bump.sh`, `verify-schema.sh`, both v1.10.3 fixtures, `git
  grep` file-existence attestations, schema `required`-list introspection) and
  `static-inspection` (reading the diff hunks for `verify-lifecycle.sh`,
  `dispatch-family-review.sh`, `verify-family-dispatch.sh`, `verdict_shape.py`,
  `verify-d6-gate.sh`). No `orchestrator-preflight` or `not-run` labels used.
- Requirements source caveat: company-os PR #160 is unmerged; the retro report
  was read from the PR branch (`docs/adopter-retro-phase2-llm-dev-framework`)
  via `gh api …/contents`. The mapping in §3 is against that exact text.
- Direct-run fixtures: `examples/v1_10_3-pr160-hardening-fixture.py` → all 8
  cases PASS (exit 0); `examples/verdict-shape-predicate-fixture.py` → all 3
  cases PASS (exit 0).
