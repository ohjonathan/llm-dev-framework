---
id: framework-integrity-remediation-D.2-claude-sonnet-peer
deliverable_id: framework-integrity-remediation
phase: D.2
role: peer
family: claude-sonnet
evidence_labels_used: [direct-run, static-inspection]
status: completed
---

# Peer Review — framework-integrity-remediation / D.2 / claude-sonnet

## File-existence attestation (Template 03 v1.3+ requirement)

```
git branch --show-current  →  codex/framework-amendment-cycle
git rev-parse HEAD         →  381c3c423d0f905e0abd1c5ea824c610554e8923
git ls-files frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh  →  (empty — new untracked Phase C file, confirmed present on disk via direct-run)
git ls-files frameworks/llm-dev-v1/scripts/verify-all.sh              →  frameworks/llm-dev-v1/scripts/verify-all.sh (tracked, modified)
```

All new Phase C files (`scripts/verify-lifecycle-claim.sh`, `examples/lifecycle-claim-*.md`,
`examples/d6-gate-fixture-failed.md`, `examples/lifecycle-claim-fixtures/`) are untracked
because Phase C edits are uncommitted. Every file was confirmed present on disk by
direct-run invocation below.

---

## 1. Completeness check

**Surface 1 — `verify-lifecycle-claim.sh` completeness.** The script covers all
five required FL validation paths (hollow-field, missing-artifact, role-set, same-provider
adversarial, D.6 gate) and all three mode-label branches (FL, OFW, PRR). The postmortem
branch is implemented and exercisable. No mandatory-validation surface identified in the
spec is absent from the implementation.

**Surface 2 — Fixtures.** Ten fixtures cover the ten spec-named attack shapes plus the
`d6-gate-fixture-failed.md` helper. The `examples/lifecycle-claim-fixtures/` directory
contains 15 stub files covering peer/alignment/adversarial, product, canonical verdict,
and spec stubs for two author families. The fixture complement matches `spec §4.10`'s
enumerated list.

**Surface 3 — `verify-all.sh` wiring.** The new block is placed immediately after the
`verify-d6-gate.sh(fixture)` block (lines 68–123), which is the sibling-pattern placement
specified in the dispatch prompt. Eleven test cases run (ten fixtures + no-arg usage error).
All pass in direct-run.

**Surface 4 — Schema + tokens.** `manifest/deliverable-manifest.schema.yaml` gains
`lifecycle_mode` at line 783. `tokens.md` gains `<MODE_LABEL?>` at line 232. The
`"1.4.1"` enum entry is present at line 192. `manifest/example-user-facing-manifest.yaml`
shows `lifecycle_mode: framework lifecycle` at line 31. All four additions are present.

**Surface 5 — Doctrine + templates.** `framework.md` gains the Canonical lifecycle mode
labels block and P18. `playbook.md` gains the Mode-label discipline subsection. Templates
08 and 09 gain the required sections. No identified gap in spec-mandated prose additions.

**Surface 6 — UX.** Diagnostic messages are machine-readable (`↳ <code>: <detail>`);
the `--help` flag prints concise usage; the `--allow-warn` flag provides a transitional
window. Dependency messaging at SKIP exit correctly names the missing package.

**One completeness gap noted (should-fix):** No fixture covers the
`engineering-cardinality-floor` validation path (all 3 engineering roles present from
fewer than 3 distinct non-author families). The code path is implemented and reachable
(confirmed by direct-run below in §5), but no entry in the `lifecycle_fixtures[]` array
exercises it. This leaves the cardinality check untested by the regression suite.

---

## 2. Diagram-prose cross-reference

The spec §10.1 describes the internal architecture in prose but does not include an
explicit box diagram. The implementation does not introduce diagrams. The spec §10.1
names 13 internal check functions and 3 external surfaces; all 13 functions are present
in the script (`normalize`, `is_hollow`, `parse_frontmatter`, `extract_section`,
`parse_lifecycle_yaml`, `provider`, `resolve_path`, `scan_forbidden`, `validate_postmortem`,
`validate_archive_or_retro`, `validate_OFW`, `validate_PRR`, `validate_FL`) and the 3
external surfaces (`verify-d6-gate.sh` subprocess, `pyyaml` import, `python3` interpreter)
are correctly referenced. No prose-diagram mismatches found.

| Spec §10.1 component | In implementation? | Notes |
|----------------------|--------------------|-------|
| `normalize` | yes | line 132 |
| `is_hollow` | yes | line 137 |
| `parse_frontmatter` | yes | line 145 |
| `extract_section` | yes | line 160 |
| `parse_lifecycle_yaml` | yes | line 172 |
| `provider` | yes | line 200 |
| `resolve_path` | yes | line 206 |
| `scan_forbidden` | yes | line 225 |
| `validate_postmortem` | yes | line 254 |
| `validate_archive_or_retro` | yes | line 281 |
| `validate_OFW` | yes | line 313 |
| `validate_PRR` | yes | line 326 |
| `validate_FL` | yes | line 341 |
| `verify-d6-gate.sh` subprocess | yes | line 477 |
| `pyyaml` dependency | yes | line 80 |
| `python3` dependency | yes | line 76 |

---

## 3. Quality assessment

**Clarity.** The seven named Python helpers (`normalize`, `is_hollow`, `parse_frontmatter`,
`extract_section`, `parse_lifecycle_yaml`, `provider`, `resolve_path`, `scan_forbidden`)
are single-responsibility and clearly named. A mid-level engineer encountering the script
could follow the call chain from the bash argument parser through the Python heredoc into
the mode-router and individual validation functions without documentation gaps. The bash
shim is minimal (arg parsing + dep check + single python3 call). The Python heredoc is
self-contained and could be extracted to a standalone script with no changes. Overall
clarity is high.

**Subprocess hygiene.** The `verify-d6-gate.sh` invocation (lines 477–484) uses
`subprocess.run(..., capture_output=True, text=True)`, which captures both stdout and
stderr. stderr lines are propagated individually as `d6: <line>` problem entries, which
is diagnostically useful. One gap: when `verify-d6-gate.sh` exits 2 (its own SKIP code,
e.g., file-not-readable), the current code appends a `d6-gate-failed: ... exited 2`
problem and the retro FAILs with a `d6-gate-failed` diagnostic. In practice, since the
outer script already asserted python3 availability, `verify-d6-gate.sh` can only exit 2
if the D.6 path is a directory rather than a regular file (the `[[ ! -r "$target" ]]`
guard in the sibling script). The diagnostic message `d6-gate-failed: ... exited 2` would
then be misleading — an operator would read it as a gate failure rather than a
path-accessibility error. The spec does not explicitly require SKIP propagation from the
subprocess, but the diagnostic confusion is a UX quality gap. Classified as
should-fix (see P-3).

**Implementability gaps — FORBIDDEN_PHRASES false-positives.** The `scan_forbidden`
function uses word-boundary-anchored regex over the full retro/archive body. The regex
correctly avoids triggering on substrings (confirmed: `framework disciplines` does not
match `framework discipline`). However, it fires on any occurrence of the forbidden phrase
regardless of whether it appears as quoted/cited prose in the body of the document. Direct-
run test: a retro that writes `this work did NOT use "shortcut mode" — it ran the full
framework lifecycle. The phrase framework discipline is documented as a forbidden
substitute in playbook § Mode-label discipline` triggers three `forbidden-phrase` hits
at the body lines that name the forbidden phrases (exit 1). An operator writing a
compliant retro that references the spec's or playbook's list of forbidden phrases in
the "notes" section — e.g., to document that the deliverable explicitly avoided them —
would have their retro rejected. The playbook itself acknowledges this partial exemption
(`Quoting any of these phrases in spec / framework / playbook prose is permitted`), but
the verifier has no such exemption for retro/archive prose that quotes or cites them.
This is a design-quality gap. Classified as should-fix (see P-2).

**`parse_lifecycle_yaml` fallback.** When the `## Lifecycle backing artifacts` section
has no fenced YAML block and contains malformed YAML in the fallback path, the function
returns `None`, and the caller (`validate_archive_or_retro`) immediately FAILs with
`could not parse YAML body`. This is the correct behavior. When the frontmatter itself
is malformed YAML (confirmed by direct-run: `malformed: [this is: broken yaml`), the
`parse_frontmatter` function silently assigns `fm = {}` and continues with the body
parsing — so a retro with malformed frontmatter is not rejected on that basis but may
still pass or fail based on the body content. This is acceptable and consistent with the
verifier's documented scope (it validates the body's YAML section, not the frontmatter
structure).

**Test-blessed divergence audit.** `git grep` across `*.py` and `*.sh` for suspicious
comment patterns (`does NOT raise`, `accept.*despite`, `TODO.*spec`, `XXX`, `HACK`,
`FIXME`, `assertNotRaises`, etc.) found no hits within the scope of this deliverable's
new files. The single hit (`tests/runtime/test_boot.py:144: does NOT raise`) is in the
host-project test suite, not in this deliverable's new code.

---

## 4. UX review

**Operator failure-triage UX.** When the verifier FAILs, each problem is printed on
its own `  ↳ <code>: <detail>` line. The codes (`hollow-field`, `missing-artifact`,
`missing-role`, `same-provider-adversarial`, `author-family-in-review`, `d6-gate-failed`,
`forbidden-phrase`) are grep-friendly and self-explanatory. D.6 stderr lines are piped
through as `d6: <line>`, giving the operator the gate's own row-level diagnostic
without needing to re-run the gate separately. An operator can triage from the output
alone in the common cases.

**`lifecycle_mode` self-service.** The schema description (lines 784–799) names all three
modes and explains each in two to three lines. An operator encountering `lifecycle_mode`
in the manifest can pick the right mode from the description alone without reading P18
first, for the two clear-cut cases (`framework lifecycle` / `outside-framework direct
implementation`). The `product-recovery review` entry's description ("retroactive review
of work originally produced under a non-framework process") is accurate but does not give
a quick signal for when to prefer it over `outside-framework direct implementation`. A
single differentiating parenthetical ("use when work existed before the framework and is
now being assessed retroactively") would reduce the ambiguity, but this is a minor UX
gap, not a blocking one.

**`verify-all.sh` SKIP surfacing.** When pyyaml is missing, the entire lifecycle-claim
fixture block is collectively tagged as skipped, with a `SKIP` message per failing fixture.
The operator receives `SKIP lifecycle-claim-fixture-name (deps missing; exit=2)` but not
the specific install command (`pip install pyyaml`). The parallel `verify-d6-gate.sh`
SKIP message reads `verify-d6-gate: python3 is required` and similarly does not provide
the install path. Documenting the install command in the SKIP message is a minor UX
improvement.

**No-arg ergonomics.** The `--help` text is clear and compact. The `verify-all.sh`
comment accurately explains why the verifier is NOT in the `checks=( ... )` generic
array (the per-deliverable mode flag requirement). An adopter who is confused why
`verify-lifecycle-claim.sh` is absent from the generic array can find the answer in the
comment.

---

## 5. Issues found

### Blocking (Critical)

None.

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-1 | No regression fixture covers the `engineering-cardinality-floor` validation path (all 3 engineering roles present, but < 3 distinct non-author families — e.g., `{codex: peer, gemini: alignment, gemini: adversarial}`). The code path is implemented and reachable but unexercised by any `lifecycle_fixtures[]` entry in `verify-all.sh`. | `scripts/verify-lifecycle-claim.sh:427–429`; `scripts/verify-all.sh:75–86` | direct-run: constructed 3-verdict fixture with codex/peer + gemini/alignment + gemini/adversarial → `engineering-cardinality-floor: 2 distinct non-author engineering families cited; ≥3 required` (exit 1); no matching fixture in the array. | Create stubs: `codex-peer.md` (role: peer, family: codex), `gemini-alignment.md` (role: alignment, family: gemini), `gemini-adversarial.md` (role: adversarial, family: gemini). Point a fixture retro at them with author_family: claude-opus. Expected: exit 1. Confirm cardinality check fires. | Add `lifecycle-claim-cardinality-floor.md` to `examples/` and wire it into `verify-all.sh`'s `lifecycle_fixtures[]` as `exit=1`. |
| P-2 | `scan_forbidden` fires on quoted or cited occurrences of forbidden phrases in retro body prose. A compliant retro that documents "this work did NOT use shortcut mode" or cites the playbook's forbidden-phrase list in a notes section is rejected with `forbidden-phrase` diagnostics. The playbook acknowledges that normative doctrine (`spec / framework / playbook`) is exempt, but the verifier applies no such quote/cite-context exemption to retro bodies. | `scripts/verify-lifecycle-claim.sh:225–233`; `playbook.md:549–554` | direct-run: test fixture with `this work did NOT use "shortcut mode"` and `framework discipline is documented as a forbidden substitute` in retro body → three `forbidden-phrase` hits, exit 1. | Write a retro that uses a forbidden phrase in a clearly-disclaiming or citing context (e.g., `The team explicitly avoided "framework-aware build" language throughout.`) and run the verifier. Expect exit 1. | Either add inline-quote/context detection (hard), or narrow the verifier's scan to lines that appear to use the phrase as a standalone execution-mode label rather than in quotation marks or negative-disclaimer context. A practical mitigant: add a line to the verifier's `--help` / diagnostics warning that forbidden phrases must not appear in retro prose even when cited, and add a note to Template 08 that operators should paraphrase rather than quote forbidden phrases. If a full quote-detection is too complex for a patch release, documenting the limitation in the verifier's usage text is the minimum bar. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| P-3 | When `verify-d6-gate.sh` exits 2 (e.g., the D.6 path is a directory rather than a regular file — the only remaining way to trigger exit 2 after the outer script has already asserted python3 availability), the diagnostic is `d6-gate-failed: verify-d6-gate.sh <path> exited 2`. An operator reading this would interpret it as "the gate has a FAILED row" rather than "the gate file was not accessible". | `scripts/verify-lifecycle-claim.sh:478–480` | static-inspection: `verify-d6-gate.sh` line 31 exits 2 when `[[ ! -r "$target" ]]`; the caller at line 478 treats any non-zero return as `d6-gate-failed`. | Run `verify-lifecycle-claim.sh --retro` against a fixture whose `phase_d6_final_approval_path` points to a directory. | Distinguish `returncode == 2` as `d6-gate-skip: verify-d6-gate.sh <path> returned skip (2)` rather than `d6-gate-failed`. Alternatively, add a `p.is_dir()` check before the subprocess call and emit `d6-path-is-directory` instead. |
| P-4 | The fixture named `lifecycle-claim-hollow-artifact.md` exercises "D.6 gate has a FAILED row", while `lifecycle-claim-label-bypass.md` exercises "all path fields are hollow values". The term "hollow-artifact" in the first fixture's name more naturally describes the second fixture's content (hollow field values). This naming inconsistency makes the fixture set harder to navigate for a new contributor. | `examples/lifecycle-claim-hollow-artifact.md`; `examples/lifecycle-claim-label-bypass.md` | static-inspection: the fixture's own body confirms it tests the D.6 FAILED path (`d6-gate-fixture-failed.md`); the spec at line 1029 is consistent with this naming, confirming the naming is spec-intentional. | Read both fixture files back-to-back and try to predict which one the name refers to. | Consider renaming `lifecycle-claim-hollow-artifact.md` to `lifecycle-claim-d6-gate-failed.md` in a follow-on clarity pass. This is a low-priority cosmetic change; the spec would need a corresponding update. |
| P-5 | The `verify-all.sh` SKIP message for the lifecycle-claim block does not include the install instruction for the missing dependency (`pyyaml`). An operator who sees `SKIP lifecycle-claim-happy-path.md (deps missing; exit=2)` must consult the README or run the verifier manually with `--help` to learn the fix. The parallel `verify-d6-gate.sh` SKIP has the same gap. | `scripts/verify-all.sh:99–100`; `scripts/verify-lifecycle-claim.sh:81–82` | static-inspection: the SKIP diagnostic reads `SKIP <name> (deps missing; exit=2)` with no install hint. | Run `verify-all.sh` without pyyaml installed and observe the SKIP output. | Add `(install: pip install pyyaml)` to the SKIP message inside `verify-lifecycle-claim.sh`, or add a post-SKIP echo to the `verify-all.sh` block. |

### Reachability gaps (Template 03 v1.3+ rule-reachability audit)

The following new validation rules are implemented and reachable end-to-end, with
confirming direct-run trigger cases:

| Rule | Trigger case | Confirmed reachable? |
|------|-------------|----------------------|
| `hollow-field` | `lifecycle-claim-label-bypass.md` (TBD/empty/whitespace) | yes (direct-run, exit 1) |
| `missing-artifact` | `lifecycle-claim-missing-artifact.md` | yes (direct-run, exit 1) |
| `missing-role` | `lifecycle-claim-missing-role.md` ({peer, peer, alignment}) | yes (direct-run, exit 1) |
| `duplicate-role` | none (no fixture; role-set with all 3 + a 4th duplicate peer) | NOT triggered by any fixture |
| `same-provider-adversarial` | `lifecycle-claim-same-provider-adversarial.md` | yes (direct-run, exit 1) |
| `author-family-in-review` | `lifecycle-claim-author-family-bypass.md` | yes (direct-run, exit 1) |
| `engineering-cardinality-floor` | constructed test (codex/peer + gemini/alignment + gemini/adversarial) | yes (direct-run, exit 1) — NO fixture in suite |
| `d6-gate-failed` | `lifecycle-claim-hollow-artifact.md` (via d6-gate-fixture-failed.md) | yes (direct-run, exit 1) |
| `missing-product-verdict` | `lifecycle-claim-missing-product-verdict.md` | yes (direct-run, exit 1) |
| `forbidden-phrase` | test case with "framework discipline" in body | yes (direct-run, exit 1) — NO fixture in suite |
| `author-family-unattested` | requires author_family absent from YAML; not directly covered | reachable but not in suite |
| `author-family-disagreement` | mismatched retro vs spec frontmatter | reachable, indirect test by swapping author_family |
| outside-framework disclaimer check | `lifecycle-claim-outside-framework.md` | yes (direct-run, exit 0) |
| PRR commit/disclaim checks | no fixture in suite | reachable but untested |

Key gaps (not separately tabulated as findings because they are of lower risk or scope):
the `duplicate-role` path has no fixture; `forbidden-phrase` has no fixture; PRR mode
has no fixture. The should-fix P-1 covers the cardinality-floor gap as the most
consequential untested path. The others are minor additional coverage opportunities.

---

## 6. Positive observations

**Well-structured Python heredoc.** The implementation chose a single-file bash + python3
heredoc pattern (matching sibling verifiers `verify-family-dispatch.sh`,
`check-handoff.sh`), which is the right pattern for this codebase. The Python layer is
cleanly separated from the bash shim and carries no unnecessary bash state. A follow-on
implementer patching a single check would know exactly where to look.

**NFKC normalization is applied correctly and early.** `normalize()` strips Unicode
lookalike characters and invisible codepoints before any pattern matching, which closes
the Unicode bypass vector the spec identified as the primary risk. The `INVISIBLE_CODEPOINTS`
set is explicit and auditable.

**`resolve_path` is a real contribution.** The dual-resolution strategy (input-file-parent
first, cwd fallback) handles both bundled-fixture relative paths and adopter-repo-root-
relative invocations without requiring the operator to change directories. This is
non-obvious and well thought-out.

**Fixture complement is comprehensive for the primary attack shapes.** The ten fixtures
cover the spec's named failure modes in a single-attack-shape-per-fixture structure.
Each fixture's `## Context (2 sentences)` section names the attack shape and expected
exit code, making the suite self-documenting.

**`verify-all.sh` block placement and style are consistent with sibling blocks.** The
new lifecycle-claim block immediately follows the `verify-d6-gate.sh(fixture)` block,
uses the same `skipped+=` / `failed+=` pattern, and preserves the existing exit-2-as-
skip convention. The pipe-delimited `"name|flag|exitcode"` format for the fixture array
is compact and grep-friendly for a small fixed set of entries.

**The schema `lifecycle_mode` description is operationally accurate.** It names all three
canonical values, explains their semantics at a level that allows correct selection, and
cross-references the framework principle (`framework.md § P18`). The `manifest_version`
enum widening at `"1.4.1"` is correctly additive.

**P18 prose in `framework.md` has clear rule / why / how-to-apply structure.** The principle
leads with the rule (what it rejects), enumerates the rejection conditions, and names the
mechanical enforcement point (`verify-lifecycle-claim.sh`). The user-facing extension
paragraph is clearly flagged and distinct from the non-user-facing baseline. The provenance
comment is present and accurate.

**The mode-label discipline subsection in `playbook.md` is operator-ready.** The
forbidden-phrase list is inline (not cross-referenced), the enforcement scope (`retros,
archive logs, postmortems` — not `spec / framework / playbook`) is stated plainly, and
the mid-deliverable HALT requirement for mode changes is unambiguous. An orchestrator
reading this section has enough information to act without consulting the principle or
verifier source.

---

## 7. Verdict

**Needs Fixes**

The implementation is functionally complete and all ten regression fixtures pass. The
design is clear, the subprocess handling is safe for the primary paths, and the
diagnostic output is grep-friendly and operator-readable. Two should-fix issues warrant
attention before merge:

- **P-1** (should-fix): The `engineering-cardinality-floor` validation path has no
  regression fixture, leaving a real check unexercised by the suite.
- **P-2** (should-fix): `scan_forbidden` fires on quoted/cited occurrences of forbidden
  phrases in retro bodies, producing false-positive FAILs for compliant retros that
  document their avoidance of the phrases.

Neither is blocking. P-1 is a missing fixture (low cost to add); P-2 is a
design trade-off that warrants either a code mitigant or at minimum a clear documentation
note so operators know to paraphrase rather than quote. Both are fixable within the
current implementation without architecture changes.

Three minor issues (P-3 through P-5) are low-priority cleanup items.

---

## 8. Notes

**Boundary note — PRR mode coverage.** The `product-recovery review` mode branch in
`validate_PRR` (lines 326–338) has no regression fixture. The function exercises two
checks (SHA-or-path presence and framework-disclaimer presence). This is not elevated to
should-fix because PRR mode is the least common operational path and the function's
logic is simple, but a follow-on coverage pass should add at least a happy-path PRR
fixture.

**Boundary note — `duplicate-role` path.** The `duplicate-role` diagnostic (line 419)
fires when all three required roles are present AND one or more is duplicated (e.g.,
{peer, peer, alignment, adversarial}). No fixture exercises this exact shape. Since
the primary risk shape was `missing-role` ({peer, peer, alignment} missing adversarial),
which IS covered, the `duplicate-role` path is lower priority.

**Alignment/adversarial boundary.** Several of the coverage gaps above (no PRR fixture,
no duplicate-role fixture, no forbidden-phrase fixture) are marginal-coverage questions
rather than design or completeness defects. Whether the suite needs 100% code-path
coverage is a Alignment question (spec §4.10 prescribes exactly ten fixtures); these
notes are informational for the consolidator.

**Observation: `scan_forbidden` scope vs. playbook exemption.** The playbook says forbidden
phrases are permitted in `spec / framework / playbook prose` but not in operator-authored
archive logs. The implementation applies the scan to `body` (post-frontmatter text of
the retro/archive). The playbook exemption covers the framework's own files, not retro
bodies. This is architecturally consistent. The P-2 finding is about a different case:
a retro body that QUOTES a forbidden phrase to document avoidance. Whether that use case
needs accommodation is a product judgment, not a framework violation.
