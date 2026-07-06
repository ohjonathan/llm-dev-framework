---
phase: D.2
role: peer
family: glm
deliverable_id: eh14-advslot
status: completed
evidence_labels_used: [direct-run, static-inspection]
---

# EH-14 D.2 Peer Review

Peer lens applied under the frozen spec
`docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md`, the forced D.2
roster (claude adversarial / gemini alignment / glm peer; codex author-barred),
and the no-wrapper-change boundary declared in
`manifest/eh14-advslot.yaml § scope.forbidden_paths`. All gates below were
executed direct-run in this worktree; template/spec inspection is
`static-inspection`.

## Assessment

| Area | Evidence | Assessment |
|------|----------|------------|
| Template 05 maintainable, complete, scoped to frozen spec | `templates/05-review-board-adversarial.md` v1.1.0 encodes spec §4.1/4.2 (`## EH-14 prompt-input boundary`: operational preflight + `{diff}` + `{spec}`, no `substantive_facts`, "the suite passed" substantive+withheld, ambiguous→substantive), the verbatim §4.5 falsification stance, the four generic §4.5 hunt-list rows, §4.6 repro-required-per-finding, and preserves `evidence_labels_used` / `## 8. Issues found` Reproduction+Observed-vs-expected columns / same-provider halt. `AUTHOR_RISK_LEVEL` removed; `EVIDENCE_CAP` retained (spec §4.2). The "fresh attack-surface derivation"/ageing probes (T-FT, blessing-test, rule-reachability) are orthogonal to EH-14 and left intact — no scope creep. `bash scripts/verify-frontmatter.sh` → OK (exit 0): frontmatter⇔body stays synchronized after the token removal. Maintainer-readable: the boundary section is self-contained and cross-references §4.1 categories. | Pass |
| Fixture clear, deterministic, strong enough for zero-residual blind-review + negative substantive-preflight sample | `python3 examples/eh14-adversarial-slot-asymmetry-fixture.py` → PASS (48 sub-assertions, exit 0). Clean adversarial prompt passes `verify-blind-review.sh --max-residual-bytes 0` (zero non-whitespace undeclared residue). Negative control `assert_clean_review_inputs({"operational": source_preflight,…})` raises on unsanitized "the suite passed" / "prior reviewer approved". Asymmetry proven both ways: fixture-local Template 05 render omits canonical substantive phrases while Template 03/04 fixture intake retains them (`peer_alignment_preflight == source_preflight`). G-verdict-presence (3 sub-cases) and G-blocker-closure (4 sub-cases incl. empty-section accept + missing-heading/missing-verdict fail-closed) exercised. Deterministic: `tempfile.TemporaryDirectory` + sha256, no network/clock. Fixture honestly self-scopes its `render_adversarial_operational_preflight` as a boundary illustration, not a production classifier (docstring L15-18) — no overclaim. | Pass |
| Manifest/board-pending artifacts coherent with forced roster + no-wrapper-change boundary | `bash scripts/verify-p3.sh --manifest manifest/eh14-advslot.yaml` → OK (exit 0). `manifest/eh14-advslot.yaml`: `forbidden_paths` lists `scripts/dispatch-family-review.sh` + Templates 03/04/06; `forbidden_symbols: [strict_p3_core]`; `cardinality_assertions` + `regression_guards` repeat the scope-lock command. `model_assignments` B.1/D.2 map claude→adversarial, gemini→alignment, glm→peer; no codex review seat (spec §4.7 row 3); D.5 = 3× verifier. `authorship.deliverable_author_families: [codex]`. `review-board/eh14-advslot-D.2-dispatch-intent.yaml`: 3 dispatches all `status: pending`, glm carries neuralwatt/opencode route attestation + `evidence_cap: direct-run` + `advisory_only: false`; claude adversarial declares `prompt_inputs` = task_instruction + operational_preflight + diff + spec only (no author_reasoning/substantive). `review-board/eh14-advslot-board-preflight.md`: `status: board-pending`, no completion/merge/tag claimed. `scripts/verify-all.sh` change is a purely additive 9-line fixture-registration block (no existing check altered). EH tracker row: single-line status change `authored…` → `implemented — board pending…`. D.2 dispatch result: claude (3 rounds) + gemini completed; glm leg pending (this artifact). | Pass |
| Templates 03/04/06 and dispatcher untouched | `git diff --name-only origin/main -- scripts/dispatch-family-review.sh templates/03-review-board-peer.md templates/04-review-board-alignment.md templates/06-meta-consolidator.md \| wc -l` = 0. Fixture additionally asserts the unchanged templates still carry `evidence_labels_used`, `## 5./## 8. Issues found`, `Reproduction`, `reference_documents_consulted`, and Template 06 P5 `Preserve supported blockers`/`Downgrade unsupported blockers`/`## Preserved blockers`/`## Downgraded blockers`/`## Agreement analysis` surfaces. | Pass |

## Issues Found

| ID | Severity | Location | Evidence | Reproduction | Observed vs expected |
|----|----------|----------|----------|--------------|----------------------|
| P-1 | Minor | repo state | direct-run | `test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"` → true; `git ls-files manifest/eh14-advslot.yaml` → empty; `git status` shows modified/untracked EH-14 files only | The EH-14 slice is uncommitted at D.2 board time (HEAD==origin/main; edits unstaged, fixture/manifest/artifacts untracked), so the strict-P3 board certifies a mutable working tree rather than a fixed commit. Corroborates adversarial X-1. Not an implementation defect — board-preflight honestly declares `status: board-pending` and no merge/tag is claimed; expected a committed tree-ish before the D.2 board finalizes so verdicts pin a fixed state. |
| — | — | — | — | — | No blockers or should-fix findings on implementation quality, maintainability, or fixture completeness. |

## Verdict

Approve
