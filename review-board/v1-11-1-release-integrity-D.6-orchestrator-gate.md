---
id: v1-11-1-release-integrity-D.6-orchestrator-gate
deliverable_id: v1-11-1-release-integrity
deliverable_manifest_path: manifest/v1.11.1-release-integrity.yaml
phase: D.6
role: final-approval
author_family: claude
status: passed
certification_statement: framework_lifecycle_complete
strict_p3_certified: false
merge_authority_mode: recommendation_only
captured_at: 2026-06-12T18:30:00Z
queued_to_v1_12_0:
  - versionless-footnote-label-smuggling (r11 queued-hardening; visible-text module)
---

# D.6 Final-Approval Gate — v1.11.1 Release Integrity

## Certification statement

**`framework_lifecycle_complete; strict P3 not certified;
merge_authority: recommendation_only`** per the R1/v1.9.x
framework-slice precedent (two distinct non-author families on this
host).

| Slot | Family | Notes |
|---|---|---|
| Author (A / C / D.4 / E) | claude (Fable 5) | orchestrating session |
| D.2 peer / alignment | codex | real `codex exec` dispatches, round 1 |
| D.2 adversarial | codex | rounds 1–11 (closure loop) |
| D.3 meta-consolidator | codex | real `codex exec` dispatch |
| D.5 verifier | gemini | Gemini-direct per intent-declared `legacy_execution_cli_override_reason` (R1 AGY/F35 incident); Approve, all five ACs |

## Blocker closure record (11 adversarial rounds)

| Finding | Round | Class | Disposition |
|---|---|---|---|
| D3-1 banner evasion (HTML-comment mask, prerelease substring) | r1, promoted by D.3 | stale-title | fixed r2-fixes; re-verified r2 |
| D3-2 eager derivation broke policy override | r1 (peer+alignment consensus) | correctness | fixed; re-verified r2 |
| D3-3 banner paths escaped the repo | r1 | containment | fixed (incl. symlink probe); re-verified r2 |
| D3-4 heading-regex variants dropped from parity | r1 | tag parity | fixed at all 4 sites; re-verified r2 |
| ADV-R2-1 dotted-token prefix evasion | r2 | stale-title | fixed; re-verified r3 |
| ADV-R3-1 hidden-Markdown-syntax evasions | r3 | stale-title | fixed + **structural closure: conflicting-version-token rule** (r6); reopen attempts failed in r7, r8 |
| ADV-R4-1/2, ADV-R5-1/2, ADV-R6-1/2/3 | r4–r6 | stripping-parser gaps | fixed; scanners replaced regexes |
| ADV-R7-1 reference-link labels, ADV-R8-1 image alt | r7–r8 | versionless (scope-capped should-fix) | fixed; **queue ruling recorded** for further same-class vectors |
| ADV-R9-1 script-line selected as banner | r9 | stale-title (selection-side) | fixed + **structural closure: rendered-text line selection** |
| ADV-R10-1 token rule scanned stripped line | r10 | invariant regression | fixed: three-layer contract anchored to one line (rendered-text selection / visible-text matcher / RAW-line token rule) |
| r11 | — | — | **Approve**; only a queued-class hardening note (footnote labels), queued to v1.12.0 per the standing ruling |

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | Full conformance gate passes including the R2 fixtures and the wired live-docs stage. | PASSED | command-exit-0 | `bash scripts/verify-all.sh` |
| 2 | B1 — live-docs fixture (31 assertions) passes. | PASSED | command-exit-0 | `bash examples/live-docs-version-fixture.sh` |
| 3 | B2 — tag-parity fixture (6 assertions) passes. | PASSED | command-exit-0 | `bash examples/tag-parity-fixture.sh` |
| 4 | A4 — installer fixture green under the EXIT traps. | PASSED | command-exit-0 | `bash examples/install-adopter-fixture.sh` |
| 5 | Enum + tag parity green locally (9 grandfathered named; newest exempt). | PASSED | command-exit-0 | `bash scripts/verify-version-bump.sh` |
| 6 | The fixed checker caught the real README staleness BEFORE the banner fix (fix-the-checker-first evidence). | PASSED | count-gte | `grep -c 'stale-version-banner: README.md:1' review-board/v1-11-1-release-integrity-B1-pre-fix-catch-evidence.txt` |
| 7 | verify-live-docs passes on the real repo post-fix. | PASSED | command-exit-0 | `scripts/llm-dev verify-live-docs` |
| 8 | Sibling R1 verifiers untouched. | PASSED | grep-empty | `git diff feat/v1-11-1-verifier-correctness..HEAD -- scripts/verify-p3.sh scripts/verify-lifecycle.sh scripts/verify-gate-commands.sh \| wc -l \| tr -d ' '` |
| 9 | Blocker closure: final adversarial round (r11) verdict is a bare Approve. | PASSED | command-exit-0 | `awk '/^## Verdict/{found=1; next} found && NF {print; exit}' review-board/v1-11-1-release-integrity-D.2-codex-adversarial-r11.md` |
| 10 | Working tree clean within deliverable scope. | PASSED | command-exit-0 | `bash scripts/clean-tree-scoped.sh --manifest manifest/v1.11.1-release-integrity.yaml` |
| 11 | D.3 canonical verdict exists. | PASSED | file-exists | `test -f review-board/v1-11-1-release-integrity-D.3-verdict.md` |
| 12 | All intent dispatches verified complete (15 dispatches, hash-bound). | PASSED | command-exit-0 | `bash scripts/verify-family-dispatch.sh --intent review-board/v1-11-1-release-integrity-dispatch-intent.yaml --result review-board/v1-11-1-release-integrity-dispatch-result.yaml --require-complete` |

## Queued debt (recorded)

- Versionless footnote-label smuggling (r11) → v1.12.0 shared
  visible-text module, per the D.4 round-8 queue ruling.
- v1.10.3 tag exists locally only — `verify-version-bump.sh --remote`
  intentionally fails until the user pushes it (program Slice 0).
