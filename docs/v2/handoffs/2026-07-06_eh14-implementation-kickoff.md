---
id: eh14-implementation-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-06
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-0-batch-kickoffs
  - eh14-spec
  - review-harness-hardening-proposal
  - v2-implementation-tracker
---

# EH-14 Implementation Kickoff — Adversarial-Slot Asymmetry (Template 05)

> **R2 slice, highest-stakes in the batch** — it edits the shared review harness
> (`templates/05-review-board-adversarial.md` + `scripts/dispatch-family-review.sh`, the
> renderer that certifies everything). Author family **codex/openai**. **Gated: the EH-14 spec is
> frozen** (`docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md`, merged in #176, main @
> `0b22e5ef`). Implement to that frozen contract, section-by-section; do not re-open its decisions.

## Paste-able kickoff (fresh Codex session)

> You are the **per-deliverable Orchestrator+Author for EH-14**, `deliverable_id: eh14-advslot`,
> author family **codex/openai**. You author the slice **and** run its strict-P3 board. Fresh
> worktree off `origin/main` (`git worktree add ../llm-dev-eh14-impl origin/main -b
> v2/eh14-advslot`); assert `git merge-base --is-ancestor origin/main HEAD`. **Read FIRST:** the
> **FROZEN spec** `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md` (this is your
> contract — implement it, don't re-decide it); `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md`
> **shared rules + Board roster** (note the corrected gemini row — AGY/frontmatter-first — and D.5 =
> verifier); `templates/05-review-board-adversarial.md`, `templates/03-review-board-peer.md`,
> `templates/04-review-board-alignment.md`, `templates/06-meta-consolidator.md`;
> `scripts/dispatch-family-review.sh` (the renderer you edit — scope your change to the Template-05
> rendering path).
>
> **IMPLEMENT to the frozen spec:** (§4.2) rework Template 05 to have an **operational-preflight
> slot + `{diff}` slot + `{spec}` slot and NO substantive-facts slot**; (§4.1) encode the
> operational/substantive boundary — allow-list of operational facts, outcome-ban ("the suite
> passed" and any result is substantive → withheld), **ambiguous defaults to substantive**; (§4.3)
> **Templates 03/04 RETAIN** their substantive intake — do not touch it beyond leaving it intact;
> (§4.5) bake the fixed **falsification stance + standing hunt-list** (empty/null/falsy collections
> in fail-closed guards, vacuous negative controls, boundary inputs, ordering/normalization) into
> Template 05; (§4.6) **repro-required-per-finding** (runnable repro / exact command / explicit
> non-code reason; blockers need repro + file:line + valid evidence class); Template 06 uses its
> existing **P5** preserve/downgrade rules as the noise filter — **no Template 06 edit**; (§4.8)
> **forward-only** — the new Template 05 applies to NEW boards only; existing boards/receipts are
> untouched. Cite only spec/contract surfaces that EXIST (grep them); the spec's §11 checklist and
> §9 exclusion list are binding.
>
> **DO NOT:** change `strict_p3_core` accept/reject meaning, add any evidence path, raise a trust
> tier, edit receipt schemas or historical receipts, or edit any template other than 05 (03/04/06
> stay as-is). **Out of EH-14 scope (spec §9):** do NOT decide EH-15-A's enforcement locus and do
> NOT promote hunt-list classes into global lints (EH-15-C). **HALT + surface** if implementing
> §4.2 would require changing `strict_p3_core`, adding an evidence path, or blurring the
> operational/substantive line.
>
> **Board — strict-P3, roster forced by author=codex/openai** (details in the batch-kickoffs Board
> roster block): B.1 + D.2 = **claude** adversarial · **gemini** alignment (**via AGY,
> frontmatter-first** — gemini-direct is exit-64-refused w/o `legacy_execution_cli_override_reason`)
> · **glm** peer (attested; fresh `XDG_DATA_HOME`; operator lock `/tmp/llm-dev-glm-dispatch.lock`);
> D.5 = **all three as `verifier`**. Codex (author) sits on **no** seat and **no** consolidator.
> **Dogfooding (spec §4.7):** EH-14's own implementation board runs on the **NEW Template 05** (the
> change under review) with **claude** as the adversarial seat — this is the intended
> self-application; report that the new rendering behaved. Preflight the exact `dispatch_id`s with
> `route_redaction` before dispatch.
>
> **Certify:** `verify-lifecycle.sh <manifest> --mode strict-p3` → `strict_p3_review_complete`;
> `verify-d6-gate.sh --strict-p3 --manifest <m> <artifact>` exit 0; per-bundle
> `verify-family-dispatch.sh --require-complete --manifest <board>`; `verify-p3.sh`; and
> `verify-all.sh` (credential-free) before reporting. Add the tests the spec §6 requires. Update the
> EH-14 tracker row to `implemented — board pending`. **Never auto-merge; never cut a tag.** Surface
> the board result + PR for maintainer authorization with the exact machine status strings.

## Meta notes
- **Freeze gate cleared:** EH-14 spec is frozen (#176). This slice is unblocked.
- **Sequencing:** shares the R2 GLM mutex with EH-15-B — serialize the GLM legs (operator lock).
- **Re-review before board authorization:** surface the implementation plan for a light check before dispatching (load-bearing renderer change), then the board runs.
