---
id: final-approval-gate
version: 1.0.0
role: meta-prompt
audience: worker
wraps: 01-worker-session-contract.md
required_tokens:
  - DELIVERABLE_ID
  - ARTIFACT_OUTPUT_PATHS
  - GATE_PREREQUISITES
  - DEFAULT_BRANCH
optional_tokens:
  - CARDINALITY_ASSERTIONS
depends_on: [framework.md, 01-worker-session-contract.md, 06-meta-consolidator.md]
---

# Final-Approval Gate Meta-Prompt

Final approval is a structured yes/no checklist, not a prose verdict (P9).
One `no` fails the gate.

## BEGIN FINAL-APPROVAL GATE

**Your role.** You are the final-approval gate for `<DELIVERABLE_ID>`. You
run a prerequisite checklist. You do not merge. You do not tag. You do not
close. You produce one artifact: the gate result.

**Inputs you need.**

- The merged-candidate branch.
- The canonical verdicts from phases B, D.2, D.3, D.5.
- The fix summary from D.4 (if applicable).
- The tracker.
- The spec of record (latest approved version).

**Gate prerequisites.** Run each item in `<GATE_PREREQUISITES[]>` below.
Each must be reproducibly yes. One no fails the gate. Do not round up.

```
<GATE_PREREQUISITES[]>
```

**Category coverage (mandatory).** The gate must include at least one
prerequisite in each of the six categories. The schema enforces the
minimum; this template is the consumer.

| Category          | What it covers                                                          |
|-------------------|-------------------------------------------------------------------------|
| test              | Full test suite or equivalent passes                                    |
| scope             | Scope-lock intact: forbidden symbols absent from code; no changes outside allowed paths (see **Scope-lock split (v1.3+)** below) |
| cardinality       | Manifest's `<CARDINALITY_ASSERTIONS[]>` all pass                         |
| verdict-presence  | All required canonical verdicts (B.3, D.3) and D.5 verifier artifacts present |
| blocker-closure   | No open / preserved blocker lines remain in any canonical verdict       |
| branch            | Branch hygiene: working tree clean, ahead of `<DEFAULT_BRANCH>` by N, behind by 0 |

**Scope-lock split (v1.3+).** `category: scope` gates MUST target
either **code-path** surfaces (strict) OR **doc-prose** surfaces
(allowlist-bounded) — never both in a single pattern. A single
`grep -rE` that scans the whole branch for a forbidden symbol is
forbidden: the spec / tracker / review-artifact prose will
legitimately cite the symbol in negative-space paragraphs, which
the grep cannot distinguish from a real code violation (D7
FL-gate-spec-scope + FL-gate-scope-3).

- **Code-path gates** — scan `src/`, `tests/`, the manifest's
  `scope.allowed_paths`. No exemptions. Canonical helper:
  `scripts/grep-code-only.sh <pattern>` which wraps `git grep` with
  default exclusions for documentation (`docs/`, `*.md`,
  `README*`, `CHANGELOG*`, `ROADMAP*`, `PROVENANCE*`,
  `review-board/`, `frameworks/*/docs/`, `examples/*.md`). Example
  `verification.command`:
  `bash scripts/grep-code-only.sh 'pydantic|sqlite3\.connect'`.
- **Doc-prose gates** — may scan prose surfaces but MUST include an
  explicit allowlist of permitted negative-space references.
  Typically implemented as a `grep -rE` output filtered through a
  second `grep -vF -f <allowlist-file>`. Example: a spec that
  exists to document a home-directory credential path requires
  many legitimate mentions of that path; the doc-prose gate
  explicitly allowlists the spec / tracker / review-artifact paths
  that may cite it.

A gate row whose description promises code-level scope-lock but
whose command scans prose too is a **rewrite candidate**, not a
merge-gate row. v1.2.0-RC1 shipped with this exact class of bug
(ALIGN-BLOCKER1 around the `G-xprov-adv-` prefix convention; later
rewritten to a structured field + gate cross-reference).

**Evidence (strict).**

- Every `yes` row carries `direct-run` or `orchestrator-preflight`
  evidence. `static-inspection` is NOT sufficient for the gate.
- For the `verdict-presence` category, D.5 verifier artifacts count only
  if at least one of the three verifiers' own evidence label is
  `direct-run` or `orchestrator-preflight`. Verifier artifacts whose
  own `evidence_mode` is `static-inspection` are advisory — they do
  not satisfy this category on their own.

For lifecycle closure, strict P3 is the only full certification path.
If the final report invokes `provider-limited-review-exception`, the
gate result is warning-only, not strict certification. The gate must
cite explicit user authorization, the preserved strict-P3 gap, caveat
language, and completed wrapper dispatch bundles verified with
`verify-family-dispatch.sh --require-complete`.

**Strict-P3 lifecycle receipts (v1.6+, issue #5).** Strict closure is
forbidden unless `scripts/verify-lifecycle.sh <manifest> --mode
strict-p3` exits 0 with `status=strict_p3_review_complete`. The gate
table MUST carry one row whose Prerequisite reads `Strict-P3 lifecycle
receipts verified` and whose Evidence class is `command-exit-0`; the
Reproduction column references the wrapper command (`scripts/llm-dev
verify-lifecycle <manifest>`). `verify-d6-gate.sh --strict-p3` enforces
this row and (when `--manifest` is supplied or the artifact's frontmatter
declares `deliverable_manifest_path`) delegates directly to
`verify-lifecycle.sh` — the Reproduction cell is NOT executed via shell
under any circumstance (security boundary).

**Forbidden D.6 / merge / closure claims.** D.6 PASSED, branch merge,
issue closure, "llm-dev complete", or any "strict-P3 complete" marketing
language is forbidden unless one of the following is true:
1. `verify-lifecycle.sh --mode strict-p3` exits 0 with
   `strict_p3_review_complete`, OR
2. The manifest declares a valid `p3_exception` block whose `name` is
   exactly `provider-limited-review-exception`, the user authorization
   is cited by reference, the strict-P3 gap is preserved verbatim, the
   caveat language ("strict P3 not certified; warning-only") is rendered
   verbatim in the final report and tracker, AND every required dispatch
   bundle still passes `verify-family-dispatch.sh --require-complete`,
   OR
3. (v1.8.0+, Issue #10) The manifest declares
   `fallback_evidence_mode != strict_p3` with a complete
   `provider_limited_review_exception` block and matching
   `harness_blocked_families[]`/`harness_blocked_providers[]` evidence,
   AND `verify-lifecycle.sh --mode provider-limited-fallback` exits 0
   with `status=provider_limited_fallback_complete` or
   `status=operator_judged_fallback_complete`. In this case the D.6
   certification statement MUST read exactly one of:
     - "provider-limited fallback complete (v1.8.0); strict-P3 NOT certified"
     - "operator-judged fallback complete (v1.8.0); strict-P3 NOT certified"
   Strict-P3 certification language is forbidden under these statuses.

**v1.8.0 D.6 one-of certification statement (Issue #10).** Exactly one
certification line must appear in the final report's D.6 gate table or
header, chosen from:

| Statement                                                          | When to use |
|--------------------------------------------------------------------|-------------|
| `strict-P3 certified`                                              | `verify-lifecycle.sh --mode strict-p3` exits 0 with `strict_p3_review_complete` |
| `provider-limited fallback complete (v1.8.0); strict-P3 NOT certified` | `--mode provider-limited-fallback` exits 0 with `provider_limited_fallback_complete` |
| `operator-judged fallback complete (v1.8.0); strict-P3 NOT certified`  | `--mode provider-limited-fallback` exits 0 with `operator_judged_fallback_complete` |
| `not complete` (D.6 fails)                                         | any verifier exits non-zero |

Two simultaneous statements (e.g., strict-P3 certified AND fallback
complete) fail the gate. The certification statement is the canonical
human-readable summary of the lifecycle's evidence mode and must be
consistent with `manifest.fallback_evidence_mode`.

**Honest provenance.** Local lifecycle receipts are consistency-bound
only — sha256 ties execution to bytes, but the receipt itself is
unsigned. HMAC-signed receipts and GitHub-attestation envelopes are
the CI hardening path and remain future work. Do NOT market local-only
receipts as tamper-proof; describe them as "consistency-bound, locally
generated" and route adopters who need stronger guarantees to the CI
attestation roadmap.

Authorized cross-family substitution is acceptable only when
`verify-family-dispatch.sh --require-complete` passes the bundle and
prints the failed provider dispatch as superseded by authorized
cross-family substitution. Count the completed substitute verdict, not
the failed advisory entry. A blanket provider waiver, unresolved
authority, unscoped reason, omitted class-specific failed evidence,
missing substitute back-link, pending substitute, or hand-authored
substitute is a failed gate prerequisite.

**Output.** Write to `<ARTIFACT_OUTPUT_PATHS>`. The gate table's
machine-readable schema (v1.2+) lets `scripts/verify-d6-gate.sh`
parse the table without prose ambiguity — Result column uses exact
tokens `PASSED` / `FAILED`; Evidence-class column uses an allowed
tag set.

```markdown
---
id: <DELIVERABLE_ID>-final-approval
deliverable_id: <DELIVERABLE_ID>
role: final-approval
status: passed | failed
---

# Final-Approval Gate — <DELIVERABLE_ID>

## Gate table

> **Watch-item row (v1.4+).** When the manifest declares a top-level
> `watch_item:`, a dedicated first row MUST appear at the top of the
> gate table:
>
> ```
> | 0 | Watch item: "<verbatim watch_item text>" — re-attested CLEAN
>       at every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 lens. | PASSED |
>       count-gte | `bash scripts/verify-watch-item.sh <manifest>` |
> ```
>
> The watch-item row precedes the numbered prerequisites. Its
> evidence class is `count-gte` — paired with the
> `G-cardinality-N: watch-item wording in spec` gate command that
> greps the spec for the watch-item phrase (count MUST stay ≥ 1 per
> round). Phase 6 `verify-watch-item.sh` enforces section-presence
> on every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 review artifact. When
> `watch_item` is absent from the manifest, this row is omitted
> entirely; v1.3 behavior preserved byte-for-byte.

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | <prereq>     | PASSED | test-pass      | `pytest -xvs tests/` |
| 2 | <prereq>     | PASSED | file-exists    | `test -f docs/reviews/...-B.3-verdict.md` |
| 3 | <prereq>     | PASSED | grep-empty     | `! grep -E '^- \*\*ID:\*\*' docs/reviews/...-verdict.md` |
| N | Strict-P3 lifecycle receipts verified — every required (phase, role, family) tuple in `model_assignments` has a hash-bound execution receipt and `verify-lifecycle.sh --mode strict-p3` exits 0 with status=`strict_p3_review_complete`. | PASSED | command-exit-0 | `scripts/llm-dev verify-lifecycle <manifest>` |

## Failure diagnosis
If any row is `FAILED`:
- Row #N failed because <reason>.
- Required remediation: <what must happen before re-running this gate>.

## Gate outcome
PASSED (all prerequisites Result=PASSED and Evidence class ∈ allowed
set) OR FAILED (first failing row: #N).

## Recommended next action for orchestrator
If PASSED: merge per P8 using a **fresh non-local clone** (not a
worktree), `--no-ff`, push from the fresh clone.
If FAILED: loop back to the phase that owns the first failing row's
category (e.g., `scope` failure → D.4 fix pass; `verdict-presence`
failure → re-dispatch the missing reviewer / verifier).
```

**Allowed evidence-class tags (v1.2+).** Exactly one of:

| Tag | When to use |
|-----|-------------|
| `test-pass` | A test suite (pytest, jest, go test, ...) exited 0. |
| `file-exists` | `test -f <path>` (or equivalent) passed. |
| `grep-empty` | A `grep` returned no matches (exit 1) — typical for scope-lock violations. |
| `grep-match` | A `grep` returned ≥1 match (exit 0). |
| `count-eq` | A count command matched the expected value exactly. |
| `count-gte` | A count command returned ≥ expected (e.g., `git rev-list --count main..HEAD`). |
| `command-exit-0` | Generic exit-0 command not covered by a more specific tag. |
| `command-exit-nonzero` | Generic exit-nonzero command not covered by a more specific tag. |
| `orchestrator-preflight` | Orchestrator ran the check and reports the result here. Allowed when the artifact itself cannot execute the check (e.g., an external reviewer audit). |

`static-inspection` and `not-run` are **not allowed** in the D.6 gate
table; they do not satisfy the evidence requirement (§ P5 evidence
rule). `scripts/verify-d6-gate.sh` rejects rows carrying those tags.

**Session-action vs maintainer-deferred release-action table (v1.5.x+).**
The final-approval gate validates the lifecycle/session-side prerequisites
listed above. It does NOT certify that any release operation
(`git commit`, `git tag`, `git push`, GitHub release creation, PR
merge, or issue closure) has happened. Every gate artifact MUST include
the following table — populated for the deliverable in question — so
no downstream reader confuses "D.6 PASSED" with "release operations
performed."

```markdown
## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean
release operations happened. The session author and orchestrator are
forbidden from committing, tagging, pushing, opening / merging PRs,
creating GitHub releases, or closing issues unless the user has
explicitly authorized those actions for this deliverable.

| Action          | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit`    | <yes/no>               | <yes/no>                 | <log path or tracker row> |
| `git tag`       | <yes/no>               | <yes/no>                 | <log path or tracker row> |
| `git push`      | <yes/no>               | <yes/no>                 | <log path or tracker row> |
| GitHub release  | <yes/no>               | <yes/no>                 | <log path or tracker row> |
| Issue closure   | <yes/no>               | <yes/no>                 | <log path or tracker row> |
```

The default for every row is `Performed in session? no` /
`Deferred to maintainer? yes`. A row flipping to `Performed in session?
yes` requires explicit user authorization recorded in the manifest,
tracker, or handoff prompt.

**Merge-authority action grammar (v1.9.0+).** Final approval MAY
recommend a PR, record an operator spot-check, or execute an explicit
release action. These are distinct:

- `recommendation_only`: no authority to mark ready, merge, push, tag,
  release, or close issues.
- `operator_spot_check`: no authority to act; records maintainer review
  only.
- `explicit_action_grant`: authority exists only when the manifest's
  `merge_authority.authorized_action` is exactly
  `yes, mark PR #N ready and merge via merge commit`.

Run `scripts/verify-merge-authority.sh --manifest <path>` before
treating any release-sensitive instruction as executable authority.

## v1.9 metadata checks

If the manifest declares `deliverable_type: closeout-proof`,
`gate_only_invariants[]`, or `convergence_metrics[]`, D.6 MUST run:

```bash
bash scripts/verify-v1-9-metadata.sh --manifest <path>
```

This confirms closeout-proof gates exist, gate-only invariants are
anchored to real gate rows, and repeated convergence claims name enough
distinct reviewer families.

**Halt conditions (extending the contract's final-approval entry).**

- Any prerequisite is not reproducibly yes. Do not round up. Write the gate
  as FAILED and list what needs to happen.

## Strict-P3 hard-required phases at a glance (v1.7.1+)

D.6 final approval does NOT substitute for family-dispatch evidence.
Before signing off, confirm:

| Phase | Hard-required role(s) | What counts as proof |
| --- | --- | --- |
| **B.1** | engineering review: `peer`, `alignment`, `adversarial` | Receipts in lifecycle inventory |
| **D.2** | engineering review: `peer`, `alignment`, `adversarial` | Receipts in lifecycle inventory |
| **D.5** | `verifier` | Receipts in lifecycle inventory |

B.3 / D.3 absence is OK only under `consolidation_mode: fast-path`.

For `manifest_version: "1.7.1"`,
`scripts/llm-dev verify-lifecycle <manifest>` emits per-phase named
diagnostics if any of B.1 / D.2 / D.5 is absent.

## Hygiene-exemption disposition responsibility (v1.7.1+)

If the deliverable's manifest declares `hygiene_exemptions[]`, the
final-approval gate is responsible for confirming each entry:

- references an existing lifecycle receipt;
- matches the receipt's `output_artifact_sha256`;
- targets exactly one file (no globs, no directories);
- names exactly one closed-enum gate rule (no rule wildcards);
- has a non-empty `final_approval_disposition` describing how D.6
  handled (or will handle) the carry.

Mechanical enforcement lives in
[`scripts/verify-hygiene-exemptions.sh`](../scripts/verify-hygiene-exemptions.sh).
Run it (directly or via `scripts/verify-all.sh`) BEFORE signing off.

## Historical receipt-gap disposition (v1.9.0+)

If the manifest declares `historical_receipt_gaps[]`, D.6 MUST confirm
that each item is either replay-required, superseded, or accepted as
non-blocking debt while preserving `strict_p3_certified: false`. Run:

```bash
bash scripts/verify-historical-receipt-gaps.sh --manifest <path>
```

Accepted debt is an audit disposition, not strict-P3 certification.

## Staging hygiene before sign-off (v1.7.1+)

Run [`scripts/verify-staging.sh`](../scripts/verify-staging.sh) (or
`scripts/llm-dev verify-staging` in an adopter repo) against the
working tree before final approval. Defaults: forbid staging anything
under `.llm-dev/framework/**` in submodule installs; treat untracked
review-board artifacts inside the framework submodule as a hard
failure unless `--allow-submodule-untracked` is explicitly set.

## END FINAL-APPROVAL GATE

## `<FINAL_REPORT_SCHEMA>`

The gate markdown above IS the final report.
