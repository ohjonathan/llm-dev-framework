---
id: r3-release-prep-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-06
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-0-batch-kickoffs
  - v2-implementation-tracker
  - review-harness-hardening-proposal
---

# R3 Release-Prep Kickoff — Re-stamp v2.0.0 to the Full (Spine + Batch) Scope

> **Final routed step before the tag.** The R1/R2 batch merged into v2.0.0 (durable-state spine
> **plus** the review-harness-hardening work), but the release docs still say **"spine complete"**
> (from #171, when 2.0.0 was spine-only). Re-stamp them to the actual scope + author the batch
> retro. **The retro MUST be routed (M-NA2) — the Meta Orchestrator does not author it.** Author
> family **codex/openai**. Light review (honest free-text certification — NOT a strict-P3 board;
> this is docs/retro). Never merge; **never cut the tag** (maintainer-only).

## What v2.0.0 now contains (verify each against `main` before writing)

- **Spine:** C1 durable run-state store · C3 state-bug closures · C4 shadow-equivalence capstone.
- **Review-harness hardening batch (folded into 2.0.0):**
  - **EH-14** — Template-05 adversarial-slot asymmetry (operational/substantive split; falsification
    stance + hunt-list; repro-required) — PR #180.
  - **EH-15-A** — Template-14 mandatory Regression-Coverage field + `verify-d6-gate` strict conjunct
    — PR #179.
  - **EH-15-B** — shared must-fire negative-controls corpus (guard-class-scoped) + the C4
    `run_id`/`recovery_states` fail-closed input-validation fix — PR #182.
  - **V2-I96** — non-gating goal-card adapter (`scripts/llm-dev goal-card`; structural boundary
    verifier) — PR #177.

## Scope (docs + retro only)

1. **Re-stamp `CHANGELOG.md`, `README.md`, `ROADMAP.md`:** replace the spine-only framing
   ("v2.0.0 — spine complete") with the true scope — the durable-state spine **plus** the
   review-harness-hardening batch (EH-14/EH-15-A/EH-15-B + the folded-in C4 fail-closed fix) **plus**
   the V2-I96 goal-card adapter. Enumerate the merged PRs above. **Keep the honesty walls:** state
   plainly what is **still deferred** — EH-15-C (opportunistic anti-pattern lints, unbuilt),
   Move-6 remainder, and the V2-I95 Artifact Library (implemented but **unmerged** on
   `wip/preserve-v2i95-v2i125-move6`). Do NOT claim any of those done.
2. **Author the batch retro** (extend `docs/v2/retros/v2-spine-retrospective.md` or add a
   `v2-review-harness-hardening-retrospective.md`): the arc worth recording — the falsification
   charter catching a real C4 fail-closed bug the 9/9 board missed; the multi-round
   **Codex/ChatGPT** falsification of V2-I96's boundary verifier (with **Claude**'s initial
   negation-bypass find + formal review, and **Gemini**'s structural pivot to a byte-fixed
   disclaimer) converging on a structural (not heuristic) boundary; the multi-round **GLM**
   hardening of **EH-15-B**'s C4 fail-closed input-validation fix; EH-15-B threading
   under-validation vs over-validation; the guard-class corpus-scope rule. **Attribute each arc to
   the families that actually did the work — verify family footprint against the PR trail + formal
   review artifacts, do NOT invent participation.** Must pass **V2-I90** retro shape (no
   `## Verdict` requirement; "What hurt" + "Carry-forward").
3. **Verify:** `verify-version-bump.sh` (2.0.0 is already in the manifest enum from #171; tag-parity
   correctly defers to the post-merge tag — `verify-all` runs it with `--allow-untagged-newest`);
   `git diff --check`, `verify-frontmatter.sh`, `verify-portability.sh`, `verify-all.sh`
   (credential-free). No overclaim.

## Boundaries + halt
- **Docs/retro ONLY** — no code, no template, no verifier, no manifest-schema change (2.0.0 is
  already enumerated in the enum; do not re-touch it).
- **Do NOT** mark EH-15-C, Move-6, or V2-I95 as done; **do NOT** cut the tag or edit git tags;
  **do NOT** restamp historical receipts.
- **HALT + surface** if re-stamping would require asserting a deliverable that is not actually merged
  on `main`, or if the version-bump gate is red for any reason other than the known untagged-newest
  window.

## After this merges → the tag
The Meta Orchestrator hands the maintainer a ready-to-cut tag proposal
(`git tag -a v2.0.0 -m '...' <release-commit> && git push origin v2.0.0`); **the maintainer executes
it — never in-session.** Post-tag, `verify-version-bump` passes bare. **EH-15-C is opportunistic and
does NOT block the tag** — recommend deferring it to post-2.0.
