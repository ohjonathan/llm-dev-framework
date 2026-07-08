---
id: issue-188-worktree-isolation-D.2-claude-peer
deliverable_id: issue-188-worktree-isolation
phase: D.2
role: peer
family: claude
evidence_labels_used: [direct-run]
status: completed
---

# Peer Review - issue-188-worktree-isolation / D.2 / claude

Reviewed the pre-D.4 implementation commit `d3d47293` only (`git diff main...d3d47293`,
`git show d3d47293:...`, plus a temp `git archive` of the tree). All checker runs are
against the committed `d3d47293` version, not the working tree.

## 1. Completeness check

All seven issue #188 acceptance criteria are present in the prose:

| AC | Requirement | Where covered (at d3d47293) | Verdict |
|----|-------------|-----------------------------|---------|
| 1 | Worktree Isolation section in impl-orchestrator templates | templates/00 (runbook), 01 (worker contract), 02 (`### Worktree isolation` heading + checklist row), 13 (author), 24 (`§ 10.5` mandatory section) | ✓ |
| 2 | one active slice/session = one dedicated worktree | 00, 01, 02, playbook, execution-plan | ✓ |
| 3 | meta/root checkout = control-plane only when parallel active | 00, 01, 02, 13, 24, playbook | ✓ |
| 4 | forbid `git checkout`/`git switch` in shared checkout used by other sessions | 00, 01, 02, 13, 24, playbook | ✓ |
| 5 | verify slice worktree + branch/head before board dispatch / fallback / rebase / force-push / lifecycle verification | all templates via `git status --short --branch` | ✓ |
| 6 | missing worktree → `git worktree add`, not shared root | all templates + playbook | ✓ |
| 7 | lock files secondary; dedicated worktrees the real boundary | 00, 01, 02, 24, playbook | ✓ |

Documentation coverage is complete and consistent. The canonical operator command
(`git status --short --branch`) and the operation list (board dispatch, provider-limited
fallback, rebase, push/force-push, lifecycle verification) are phrased identically across
templates, which is good for operator muscle memory. Template 24's checklist, the fixture
README, and the checker header comment were all updated in lockstep — no stale references.

## 2. Diagram-prose cross-reference

No diagrams are added or touched by this change (docs-and-lint only). N/A.

## 3. Quality assessment

The prose is high quality and internally consistent. The mechanical enforcement, however,
has two demonstrable gaps that the shipped fixtures do not exercise:

- The new `check_field_section W` reuses `extract_section_by_marker`, whose semantics
  ("anchor on the **first** line matching the marker, stop at the next heading") interact
  badly with a change made in this **same commit**: templates/02 now *mandates* an earlier
  runtime-facts "Parallel-execution context" bullet that names the "**Dedicated worktree**
  path for this slice/session". That earlier phrase matches the section marker, so the
  extractor anchors on the runtime-facts bullet — not the real `## Worktree Isolation`
  heading — and the content checks run against the wrong (short) region. Result: a
  template-faithful handoff **false-fails**. See S1.
- Content markers for the W section are independent presence checks, so a section that
  *inverts* every rule but keeps the tokens still passes. See S2. Field 10 received explicit
  polarity / inversion / token-scatter negative tests in this same fixture; the W section
  received none.

## 4. UX review

Operator ergonomics of the *documentation* are strong: one command, one rule set, repeated
verbatim everywhere an orchestrator or worker will look. The failure is in the *tooling* UX:
templates tell the Meta Orchestrator to "run the checker against their draft before emitting
it" (Template 24 § 10.5, README), yet a draft built faithfully from the updated Template 02
(which now requires the earlier "Dedicated worktree path" bullet) fails the checker. An
operator hitting that will most likely "fix" it by deleting the mandated runtime-facts
bullet to appease the linter — degrading the very handoff the checker is meant to protect.

## 5. Issues found

### Blocking
| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| — | None. No path in this change allows direct branch/worktree corruption on the canonical path; the good fixture and template-authored prose are correct. | — | — | — | — |

### Should-fix
| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| S1 | **False failure** on a compliant handoff. `extract_section_by_marker` anchors on the *first* match of `dedicated[ -]?(git )?worktree`. Template 02 (same commit) now mandates an earlier runtime-facts bullet: "Dedicated worktree path for this slice/session, plus the root checkout path marked meta/control-plane only". That bullet is matched first, the section truncates at the next heading, and the real `## Worktree Isolation` section is never scanned → 8 W content markers fail. This misfires *exactly* when Worktree Isolation applies (siblings active ⇒ Parallel-execution context note is also mandatory). | `scripts/check-meta-orchestrator-handoff.sh` (`check_field_section W` + `extract_section_by_marker`); interaction with `templates/02-phase-dispatch-handoff.md` runtime-facts bullet | direct-run: injected the mandated earlier bullet into `good-full-checklist.md` → checker exits 1 ("section present but content marker missing" ×8). Base fixture only passes because its first `dedicated worktree` mention happens to sit inside the section. | `awk`-insert a "## Parallel-execution context" note with the Template-02 "Dedicated worktree path…" bullet ahead of `## Worktree Isolation` in `good-full-checklist.md`, run the checker → exit 1 | Anchor the W section on a heading-only marker (e.g. `^#{1,6}[[:space:]]+.*worktree[ -]?isolation`), or iterate over *all* marker-matched sections and pass if any one satisfies the content markers. Add a positive fixture that includes the earlier runtime-facts "Dedicated worktree path" bullet so verify-all guards this shape. |
| S2 | **False pass** on an inverted section. W content markers are independent presence checks and the AC4 forbid marker matches negations. A section reading "we do **not forbid** git checkout in shared/root — feel free", "you **need not** run git status --short --branch before board dispatch / fallback / rebase / push / lifecycle verification", "there is **no need** for git worktree add" still exits 0. Violates AC4/AC5/AC6 while passing. Field 10 got inversion/polarity negatives; W got none. | `scripts/check-meta-orchestrator-handoff.sh` `check_field_section W`; `examples/v1_10_3-pr160-hardening-fixture.py` (no W-inversion test) | direct-run: `hollow.md` with a token-complete but semantically inverted W section → "OK (Worktree Isolation + 10/10 fields detected)", exit 0 | Build a handoff with all 10 fields + a W section whose sentences negate each rule but keep the tokens → checker exits 0 | Add polarity guards to the forbid marker (reject "do not forbid" / "need not … git status"), and add W negative fixtures mirroring the existing "inverted own-family guard polarity" / "token scatter outside section" tests for Field 10. |

### Minor
| ID | Description | Location | Evidence | Reproduction | Suggested action |
|----|-------------|----------|----------|--------------|------------------|
| M1 | The op-verb marker `push/force-push\|force-push\|push` collapses to bare `push`, and `rebase` / `board dispatch` / `lifecycle verification` are bare literals. Within a scoped section the blast radius is small, but it is what makes S2 cheap. | checker `check_field_section W` content args | inspection | — | Tighten to require the verbs in the same clause as `git status --short --branch`, or bind them to the "before … run git status" sentence. |
| M2 | AC5 is under-enforced: the checker requires `git status --short --branch` and each operation token to be *present*, not that the check is required *before* those operations. Prose is correct; the lint does not assert the association. | checker W markers 5–10 | inspection | — | Optionally require a "before … `git status --short --branch`" ordering marker. |
| M3 | AC3's "**when parallel slice sessions are active**" conditional is not part of content marker #2 (it only checks shared/root + control-plane proximity). Templates state the conditional; the lint does not. | checker W content marker #2 | inspection | — | Nit — accept as-is or add an "active/parallel/sibling" proximity token. |

## 6. Positive observations

- All seven acceptance criteria land in prose across every implementation-orchestrator
  touchpoint (00/01/02/13/24) plus `playbook.md` and the execution-plan tracker — genuinely
  complete, not just the minimum surface.
- Wording is identical across templates; an operator sees the same rule and the same
  `git status --short --branch` command everywhere. Low cognitive load.
- The change is self-consistent at the doc layer: Template 24 § 10.5 mandatory section,
  the checklist row in Template 02, the README, and the checker header comment were all
  updated together — no dangling "10-field" references left behind.
- A real negative test was added ("handoff checker rejects missing Worktree Isolation
  section") and the full hardening fixture stays green.

## Verdict
Request changes

Rationale: no blocking (nothing here corrupts a branch/worktree on the canonical path), but
S1 is a **reproducible false failure of the checker against a handoff built faithfully from
this same commit's templates**, and it triggers precisely in the parallel-sessions scenario
the feature exists for. S2 plus the absent W-section adversarial fixtures compound it. These
are mechanical-enforcement fixes to a docs deliverable whose prose is otherwise ready.

## 8. Notes

- Severity framing follows the dispatch instruction: checker false-pass/false-fail that does
  not enable "direct branch/worktree corruption in the canonical path" is preserved as
  should-fix, not blocking.
- S1 is the priority: the base `good-full-checklist.md` passes only because its first
  `dedicated worktree` mention sits inside the section — the fixtures never model the
  earlier runtime-facts "Dedicated worktree path" bullet that Template 02 now requires, so
  verify-all is green while the tool misfires on real handoffs. Fixing S1 should include a
  fixture of that realistic shape.
- The prose deliverable itself satisfies all 7 ACs; if the checker mis-anchor and the missing
  W-inversion fixtures are addressed, this is an approve.
