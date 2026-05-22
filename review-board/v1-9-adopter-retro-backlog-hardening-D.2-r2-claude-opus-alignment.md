# Alignment Review — v1.9 Adopter-Retro Backlog Hardening (D.2, round 2)

**Reviewer:** claude-opus (Opus 4.7)
**Date:** 2026-05-22
**PR:** #23 @ 0ab9cdf6
**Prior verdict:** review-board/v1-9-adopter-retro-backlog-hardening-D.2-claude-opus-alignment.md
**Template:** templates/04-review-board-alignment.md
**Lens:** Does this match approved docs?

## Verdict
APPROVE

The fix commit `0ab9cdf6` ("Address v1.9 D2 review fixes") resolves all
four round-1 should-fix findings with mechanical evidence: (1) the
Template-05 fresh-surface change is now enumerated as Workstream G /
Scope item 7 across spec, ROADMAP, CHANGELOG, README, and framework
F39; (2) `deliverable_type: closeout-proof` now has a real consumer in
`scripts/verify-v1-9-metadata.sh` plus a Template-07 D.6 anchor; (3)
the spec now contains a § 11 Contract Enumeration table that maps each
new field / verifier / template change to fixture coverage; (4)
`required_dispatch_bundles[]` and the heterogeneous "declarative"
metadata are explicitly named in spec scope; (5) the F39 paragraph is
reorganized into per-workstream paragraphs matching spec scope. The
new verifier is honestly scoped — framework.md, CHANGELOG, and ROADMAP
correctly say it covers "proof, zero-product-code, and live-doc
reconciliation gates" plus invariant anchoring and family-count
consistency, without overclaiming the deferred-work / final-report /
post-merge-hygiene acceptance criteria. Backward compatibility holds:
all new top-level schema fields remain optional. `bash
scripts/verify-all.sh` PASSED at HEAD. Two minor surfaces survive as
nits below, not blocking.

## Round-1 finding disposition

| R1 ID | Category | Title | Status | Evidence |
| --- | --- | --- | --- | --- |
| SF-1 | Should-fix | Template 05 fresh-surface change not anchored in spec scope | PASS | `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:39-40,52` (Scope item 7 + § 11 row); `CHANGELOG.md:24-25` ("Added Template 05 fresh attack-surface derivation requirements"); `ROADMAP.md:65-69` (Workstream G); `README.md:36`; `framework.md:1688-1693` ("Fresh adversarial attack surfaces") |
| SF-2 | Should-fix | `deliverable_type: closeout-proof` has no downstream consumer | PASS | New `scripts/verify-v1-9-metadata.sh:78-86` enforces proof/zero-product-code/live-doc gates when `deliverable_type == "closeout-proof"`; `templates/07-final-approval-gate.md:300-311` adds a D.6 "v1.9 metadata checks" block that names the verifier by command; `manifest/deliverable-manifest.schema.yaml:341-345` description updated from "declarative … enforcement is by manifest gate_prerequisites and D.6 review" to "enforcement lives in scripts/verify-v1-9-metadata.sh plus manifest gate_prerequisites and D.6 review"; fixture `examples/v1_9_backlog_hardening_fixture.py:390-421` exercises closeout-good and closeout-bad shapes |
| SF-3 | Should-fix | Spec lacks § 11 contract enumeration | PASS | `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:42-52` adds a 7-row "§ 11 Contract Enumeration" table mapping each contract → producer (schema field) → consumer/verifier → fixture coverage. Every Scope item (1-7) has a corresponding row |
| SF-4 | Should-fix | `strict_p3_certified` YAML-coercion defense-in-depth | PARTIAL | The fix commit does not change `scripts/verify-historical-receipt-gaps.sh:78` (`is not False` identity check unchanged) and adds no comment about schema-enum validation pre-condition. Schema enum `[false]` at `manifest/deliverable-manifest.schema.yaml:1639-1641` is unchanged; PyYAML resolution still makes the bare `false` literal equivalent. Not a regression and not blocker-grade because the schema enum gate still catches string-quoted values at validate-schema time; alignment surfaced this only as defense-in-depth. Remaining ask: a one-line code comment naming the v1.8.0 YAML-int-parse lesson would close the loop |
| N-1 | Nit | Spec § Scope item 6 phrases heterogeneous "declarative" fields as one workstream | PASS | Spec item 6 now reads "`verify-v1-9-metadata.sh` for `deliverable_type: closeout-proof`, `gate_only_invariants[]`, and `convergence_metrics[]`" — the homogenizing "declarative" label is gone, replaced by naming the verifier. § 11 row 6 reinforces this with explicit producer/consumer mapping |
| N-2 | Nit | `required_dispatch_bundles` listed in CHANGELOG but not in spec scope | PASS | § 11 row 4 ("Canonical strict-P3 commands") names `required_dispatch_bundles[]` and `p3_exception.required_dispatch_bundles[]` as the producers paired with `emit-strict-p3-commands.sh`. Spec Scope item 4 already named the script; § 11 closes the field-level enumeration |
| N-3 | Nit | `framework.md` F39 lists four workstreams; spec lists six | PASS | F39 v1.9 prose is now reorganized into per-paragraph workstreams: "Cross-repo dependency declarations", "Merge-authority grammar", "Historical receipt-gap disposition", "Canonical strict-P3 commands", "Negative grep-gate self-match linting" (existing), plus the rewritten "**v1.9 metadata verification.**" paragraph (lines 1681-1687) and the new "**Fresh adversarial attack surfaces.**" paragraph (lines 1689-1693). Workstream count now matches spec Scope (7 items) |

**Gate-7 note carry-over (from r1 Gate 7).** `docs/logs/2026-05-21_v1-9-adopter-retro-backlog-hardening.md` is still committed despite `scope.forbidden_paths: docs/logs/` in `manifest/v1.9-adopter-retro-backlog-hardening.yaml:33-34`. R1 flagged this as mechanical (not alignment), and r2 reaffirms: alignment surfaces it once for D.6 awareness and does not block.

## New findings introduced by the fix commit

### Blockers
None.

### Should-fix
1. **Cross-repo verifier widened from "closed-unmerged | superseded" to "open | closed-unmerged | superseded" without doc-side enumeration.**
   - Approved-doc anchor: `scripts/verify-cross-repo-dependencies.sh:9` header comment still reads "halt on closed-unmerged, superseded, or type-only dependencies" — it does not name `open`.
   - Artifact anchor: `scripts/verify-cross-repo-dependencies.sh:107` (`if pr_state in {"open", "closed-unmerged", "superseded"} and not has_waiver(dep):`) — `open` is newly added in the fix commit. The spec § 11 row 1 lists fixture coverage as "closed-unmerged, **open**, bad shape, traversal, type-only/symbol paths" so the fixture does exercise this, but neither the script's own header comment, the schema description (`manifest/deliverable-manifest.schema.yaml:1478-1483`), nor `CHANGELOG.md` v1.9.0 entry mention that an open PR now requires a `waiver_ref`. This is a behavior change for adopters who declare `pr_state: open` without a waiver — they will now fail Phase-0.
   - Why it matters: Alignment Gate-2 (deferral honesty) and Gate-6 (version attribution) both require behavior changes to be enumerated in approved docs. The widened `pr_state` set is a stricter contract than the schema description ("halt when a dependency is closed-unmerged, superseded, high-risk, or type-only") implies.
   - Fix suggestion: (a) update the script header comment to include `open`; (b) update schema `cross_repo_dependencies` description at `manifest/deliverable-manifest.schema.yaml:1478-1483` to enumerate `open` alongside closed-unmerged/superseded; or (c) drop `open` from the require-waiver set and document the rationale.

### Nits
1. **Schema permits `merge_authority.pr_number` for any mode, but verifier now forbids it on non-`explicit_action_grant` modes.**
   - Approved-doc anchor: `manifest/deliverable-manifest.schema.yaml:1585-1587` declares `pr_number: { type: integer, minimum: 1 }` as an unconditional property of `merge_authority` (no `if/then` mode restriction).
   - Artifact anchor: `scripts/verify-merge-authority.sh:76-85` now lists `pr_number` in the `forbidden` set for non-`explicit_action_grant` modes (fix commit added this).
   - Why it matters: Schema-validator and shape-validator now disagree on what is acceptable. Not a blocker because the spec § 11 row 2 lists "recommendation-only with PR number" as fixture-covered, signaling that the verifier intent IS to forbid `pr_number` outside `explicit_action_grant`. But the schema should encode the same constraint via `oneOf` / `if-then` so that `verify-schema.sh` and `verify-merge-authority.sh` agree.
   - Fix suggestion: Add a schema `allOf`/`if-then` constraint that `pr_number`, `authorized_action`, `merge_method`, and `authority_grant_ref` are forbidden when `mode != "explicit_action_grant"`.

2. **Closeout-proof acceptance criteria coverage is partial; honestly disclosed but not all listed.**
   - Approved-doc anchor: Issue #10 P1 closeout-proof bullet enumerates five acceptance criteria — proof script, zero product-code, live-doc reconciliation, final report, deferred-work buckets, **post-merge hygiene**.
   - Artifact anchor: `scripts/verify-v1-9-metadata.sh:78-86` enforces three of these (proof / zero-product-code / live-doc). The other two (deferred-work, post-merge hygiene) are not checked; `framework.md:1685-1687` correctly limits the claim to "proof, zero-product-code, and live-doc reconciliation gates". No overclaim.
   - Why it matters: Honest scoping is fine, but spec § Non-Goals does not declare deferred-work and post-merge hygiene gate-shape checks as deferred. Alignment Gate-2 ("deferral honesty") would prefer a spec § Non-Goals line that names the two unenforced Issue-#10 acceptance criteria.
   - Fix suggestion: Add one line to spec § Non-Goals: "closeout-proof verifier checks proof / zero-product-code / live-doc reconciliation gates only in v1.9.0; deferred-work bucket and post-merge hygiene shape checks remain candidates for a later slice."

3. **R1 SF-4 partial close — see disposition row.** The `strict_p3_certified` YAML-coercion defense-in-depth comment was not added. Re-recording as a nit.

## Evidence

```
$ git log --oneline -3
0ab9cdf Address v1.9 D2 review fixes
58c909e v1.9 adopter retro backlog hardening
dfde9d6 Release v1.8.0

$ git status
On branch codex/v1.9-adopter-retro-backlog
Your branch is up to date with 'origin/codex/v1.9-adopter-retro-backlog'.
nothing added to commit but untracked files present (review-board/*)

$ git diff 58c909e0..0ab9cdf6 --stat
 17 files changed, 561 insertions(+), 98 deletions(-)
 # spec +19, CHANGELOG +7, ROADMAP +12, README +3, framework.md +19,
 # templates/07 +13, manifest schema +13, fixture +160,
 # scripts/verify-v1-9-metadata.sh +136 (new),
 # scripts/verify-grep-gates.sh +201/-98 (rewritten),
 # scripts/emit-strict-p3-commands.sh +40 (warning-only emission),
 # scripts/verify-cross-repo-dependencies.sh +11 (open + bad-shape),
 # scripts/verify-merge-authority.sh +5 (pr_number forbid),
 # scripts/verify-all.sh +1 (wire verify-v1-9-metadata).

$ grep -n 'Fresh attack' templates/05-review-board-adversarial.md \
    docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md \
    CHANGELOG.md ROADMAP.md README.md framework.md
docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:39: 7. Template 05 fresh attack-surface derivation
docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:52: | Fresh attack-surface derivation | Template 05 ...
templates/05-review-board-adversarial.md:68: **Fresh attack-surface derivation (v1.9.0+, Issue #10).**
CHANGELOG.md:25: - Added Template 05 fresh attack-surface derivation requirements
ROADMAP.md:67: adversarial reviewers to derive fresh attack surfaces from the
framework.md:1691: adversarial reviewers to derive fresh attack surfaces from the
README.md:36: > strict-p3-commands` and Template 05 fresh attack-surface derivation.
# R1 SF-1 fully closed.

$ grep -n 'closeout-proof' scripts/verify-v1-9-metadata.sh \
    templates/07-final-approval-gate.md docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md
scripts/verify-v1-9-metadata.sh:79: if deliverable_type == "closeout-proof":
templates/07-final-approval-gate.md:302: If the manifest declares `deliverable_type: closeout-proof`,
docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md:36,51: closeout-proof field + § 11 row
# R1 SF-2 fully closed.

$ bash scripts/verify-v1-9-metadata.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
verify-v1-9-metadata: OK (0 metadata item(s) checked)

$ bash scripts/verify-grep-gates.sh --manifest manifest/v1.9-adopter-retro-backlog-hardening.yaml
verify-grep-gates: OK (2 grep/rg gate(s) checked)

$ python3 examples/v1_9_backlog_hardening_fixture.py
v1_9_backlog_hardening_fixture: OK

$ bash scripts/verify-all.sh | tail -2
verify-all: PASSED

$ gh issue view 10 --repo ohjonathan/llm-dev-framework  (re-consulted)
# P1 closeout-proof acceptance criteria: five items.
# Fix commit enforces three (proof / zero-product-code / live-doc).
# Two remain unenforced and undeclared as deferred → new nit #2.

$ gh issue view 11 --repo ohjonathan/llm-dev-framework  (re-consulted)
# P1 Gemini workspace hardening still silently absent from v1.9 spec.
# Open question #4 from r1 still open; not regressed, not addressed.

$ grep -n 'open' scripts/verify-cross-repo-dependencies.sh:9,107
# Line 9 header still says "halt on closed-unmerged, superseded, or
# type-only dependencies" — does not mention "open"; line 107 now
# requires waiver for open PRs → new should-fix #1.

$ git ls-files scripts/verify-v1-9-metadata.sh templates/07-final-approval-gate.md \
    docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md
scripts/verify-v1-9-metadata.sh
templates/07-final-approval-gate.md
docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md
# All present at HEAD.
```

Reference documents consulted:
- `templates/04-review-board-alignment.md` (alignment template lens)
- `docs/specs/v1.9-adopter-retro-backlog-hardening-spec.md` (v1.9 spec atom @ 0ab9cdf6)
- `manifest/v1.9-adopter-retro-backlog-hardening.yaml`
- `manifest/deliverable-manifest.schema.yaml` v1.9.0 additions
- GitHub issues #10 and #11
- `CHANGELOG.md`, `ROADMAP.md`, `README.md`, `framework.md` v1.9.0 sections
- `templates/05-review-board-adversarial.md`, `templates/07-final-approval-gate.md`, `templates/08-retrospective.md`
- `scripts/verify-v1-9-metadata.sh` (new), `scripts/verify-grep-gates.sh` (rewritten), `scripts/verify-cross-repo-dependencies.sh`, `scripts/verify-merge-authority.sh`, `scripts/emit-strict-p3-commands.sh`

## Open questions

1. Is the widened `pr_state in {"open", "closed-unmerged", "superseded"}` waiver requirement intentional, and if so should the script header / schema description / CHANGELOG note name `open` alongside the other states? (See new Should-fix #1.)

2. Are the unenforced closeout-proof acceptance criteria (deferred-work buckets, post-merge hygiene) intentionally deferred, and should spec § Non-Goals declare that explicitly? (See new Nit #2.)

3. R1 open questions 3 (`docs/logs/` forbidden_paths) and 4 (Issue #11 P1 Gemini workspace hardening silent omission) remain open. Neither is regressed by the fix commit; both are deferred to D.6 mechanical scope-gate review and a future slice respectively.
