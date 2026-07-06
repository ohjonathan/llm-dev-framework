---
id: v2-0-batch-kickoffs
type: handoff
role: handoff
status: active
date: 2026-07-05
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - review-harness-hardening-proposal
  - v2-goal-mode-integration-proposal
  - engineering-health-proposal
  - v2-implementation-tracker
  - v2-continuation-meta-orchestrator-prompt
---

# v2.0.0 Release Batch — Implementation Kickoffs (EH-15-A · V2-I96 · EH-14 spec)

> **Post-spine backlog folded into the v2.0.0 release.** The proposals #170 (EH-14/EH-15
> review-harness hardening) and #172 (V2-I96 goal-mode) are merged; this batch implements them
> **before the v2.0.0 tag is cut** (the tag is HELD). The Meta Orchestrator ROUTES this work and
> never authors the slices/specs/boards (M-NA2/M-NA3); each session below is a fresh
> per-deliverable Orchestrator+Author. **Author family = codex/openai** (maintainer's choice).
>
> **Entry state (verified 2026-07-05, `main` @ `109c7c0f`):** #170 merged (proposal
> `review-harness-hardening-proposal`, tracker rows EH-14/EH-15, `falsification-review-charter`
> active); #172 merged (`v2-goal-mode-integration-proposal`, tracker row V2-I96). Spine complete
> (C1 ✓ C3 ✓ C4 ✓). Release docs currently say "spine complete" — they will be **re-stamped at
> the end of this batch** (routed) to include EH-14/EH-15/V2-I96 before the tag.
>
> **The one hard consequence of author = codex.** `verify-p3` requires ≥3 distinct **non-author**
> families on B.1/D.2/D.5 and bars the author family. With openai as author, the only valid
> strict-P3 roster is **gemini + claude + glm** (there is no 4th family). The **GLM leg is the
> practical critical path** — it runs on the shared OpenCode substrate, which the **operator must
> serialize by convention** (`mkdir /tmp/llm-dev-glm-dispatch.lock` — an advisory lock the harness
> does **not** create or check; no `verify-*` enforces it). gemini + claude legs run concurrently.
> See `docs/v2/v2-0-batch-plan.md` for the parallelization map.

## Shared rules (all three sessions)

- **Role:** per-deliverable Orchestrator **and** Author (Phase A→D end-to-end for your one
  deliverable). You are **not** the Meta Orchestrator; you own exactly the deliverable named in
  your session block and nothing else. Compose `templates/01-worker-session-contract.md`.
- **Author family = codex/openai.** You author the artifact; you therefore sit on **no** review
  seat and **no** D.3 consolidator (self-review prohibition / verify-p3).
- **Walls verbatim** (`docs/v2/v2-proposal.md` §11/§13): receipts are the sole evidence ledger;
  no new evidence path is created; `strict_p3_core` accept/reject meaning never changes; trust
  tiers are never raised by these slices; historical receipts are never restamped; family is the
  sole strict-P3 cardinality axis. These slices harden *how review is prompted* / *what is
  emitted* — never the certification predicate.
- **Worktrees fresh from `origin/main`**; assert `git merge-base --is-ancestor origin/main HEAD`.
  The primary checkout may sit on an unrelated branch — do not build from it.
- **Validation (every PR):** `git diff --check`, `bash scripts/verify-frontmatter.sh`,
  `bash scripts/verify-portability.sh`, plus your deliverable's own verifier(s) and
  `bash scripts/verify-all.sh` before you report. **Note the coverage boundary:**
  `verify-frontmatter` scans only `templates/*.md` and `verify-portability` excludes `docs/` —
  so a **docs-only** change (e.g. the EH-14 spec) is *not* exercised by those two; for docs prose
  the real checks are `git diff --check`, `verify-all`'s `llm-dev verify-live-docs` (a
  stale-phrase/banner sweep, not frontmatter validation), and manual `depends_on` id-resolution.
- **Never auto-merge; never cut a tag.** Surface the PR for maintainer merge authorization with an
  honest risk summary and the exact machine status strings (never a loose "certified").
- **Report** per Template 24 §11 (routing/return report): what changed, the verifier status
  strings, board cardinality (if strict-P3), and any halt surfaced.

## Board roster — strict-P3 sessions (EH-15-A now; EH-14 impl later)

Forced by author = codex/openai. Three distinct non-author families on **each** of B.1, D.2, D.5.
**B.1 + D.2 use the three engineering *lenses* below (one per family); D.5 is different — every
family sits as `verifier` (see the D.5 note under the table).**

| Seat (B.1 + D.2) | Family | Dispatch | Notes |
|---|---|---|---|
| **Adversarial** | **claude** | `--family claude --model opus` | version-manager carve-out is accepted by the wrapper **and** `verify-family-dispatch.sh` since v1.12.x; `-p` mode doesn't banner the model → the pre-dispatch model-attestation path handles it. Claude Code CLI is shell-capable → it **runs the repro**. |
| **Alignment** | **gemini** | **via AGY** — `--expected-cli agy` (or omit; AGY is the proven norm — **171/172 merged gemini legs used AGY**) with a **frontmatter-first verdict prompt** (emit the verdict frontmatter FIRST so AGY's tool-use narration cannot precede the artifact and trip F35) | `evidence_cap: static-inspection` → gemini blockers downgrade unless another lens corroborates. **Do NOT use gemini-direct casually:** at `manifest_version ≥1.10.1`, `--expected-cli gemini` is **REFUSED (exit 64)** unless the intent also carries a non-empty `legacy_execution_cli_override_reason` (`dispatch-family-review.sh:967-993`). Gemini-direct is the exceptional path, not the default. |
| **Peer** | **glm** | `--family glm --model glm-5.2 --expected-cli opencode` | **load-bearing 3rd family.** Intent fields: `evidence_trust_tier: attested-third-party`, `route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1`, `advisory_only: false` + same-capture live-probe sidecar. Fresh throwaway `XDG_DATA_HOME` per dispatch; **serialize across ALL sessions by operator convention** (`mkdir /tmp/llm-dev-glm-dispatch.lock` — advisory, not harness-enforced). The true contended resource is the shared **OpenCode substrate** (XDG/SQLite), used by glm *and* qwen — keep this one lock name so every opencode-routed dispatch mutually excludes (do not rename it, or two names race). Verdict to stdout, first char `-`, no ``` fence, no file-write, no tokens >24 chars. |

- **D.5 uses the `verifier` ROLE, not the engineering lenses.** All three non-author families
  (claude + gemini + glm) sit at D.5 as `role: verifier` — **not** peer/alignment/adversarial.
  `verify-lifecycle.sh --mode strict-p3` hard-requires ≥1 D.5 verifier (shape:
  `manifest/example-manifest.yaml` D.5). A peer/alignment/adversarial mapping at D.5 **passes
  `verify-p3` but fails `verify-lifecycle`** with *"D.5 hard-required for strict-P3 (verifier role)"*.

- **`deliverable_id` lowercase and short (≲15 chars) — a well-founded hedge, with the correct
  reason.** Attested route-redaction (GLM legs only) flags a token only when it is ≥32 chars **AND**
  Shannon entropy ≥4.2 — **length alone never trips.** But entropy *rises* with length + character
  variety, so even a purely descriptive slug can graze the gate:
  `v2-wave4-c4-shadow-equivalence-B.1-glm-peer` (43 chars) measures **H=4.20 → tripped**, while
  `eh-2-route-attestation-pins-B.1-glm-peer` (40 chars, H=3.90) is safe and certifies on `main`.
  Keeping the deliverable_id ≲15 chars keeps the derived `dispatch_id` (`<id>-<phase>-<family>-<role>`)
  **under 32 = hard-safe** (the scanner returns before the entropy test). The other real risk is a
  random/base64/hex blob in the id. **Pre-flight the exact dispatch_id:**
  `python3 -c "import sys;sys.path.insert(0,'scripts/_lib');from route_redaction import scan_text_for_secrets as s;print(s('<full-dispatch-id>','x',context_key='dispatch_id'))"`.
  Commit the `.raw/` + `.route-attestation/` + `.prompts/` sidecars; `--result-file` ends
  `-dispatch-result.yaml`; round-2 = **reset** receipts/artifacts then rerun fresh (do not accumulate).
- **GLM re-probe at session start.** First-fail `local-cli-error`/5xx ⇒ suspect the local
  OpenCode SQLite fault (fresh `XDG_DATA_HOME`), **never delete** the user's `opencode.db`. If GLM
  is genuinely unwireable ⇒ **HALT and surface** — this batch is full strict-P3; do not ship
  provider-limited without a user decision.
- **Certify:** `scripts/verify-lifecycle.sh <manifest> --mode strict-p3` ⇒ status
  `strict_p3_review_complete`; `scripts/verify-d6-gate.sh --strict-p3 --manifest <m> <artifact>`
  exit 0; per-bundle `scripts/verify-family-dispatch.sh --require-complete --manifest <board>`
  (R30-B); `scripts/verify-p3.sh`.

---

## Session 1 — EH-15-A · mandatory Regression field + certification gate · `eh15a-regfield`

> You are the **per-deliverable Orchestrator+Author for EH-15-A**, `deliverable_id: eh15a-regfield`,
> author family **codex/openai**. You author the slice **and** run its strict-P3 board (roster +
> discipline in the shared "Board roster" block above). Target release: **v2.0.0 (tag held)**.
> **Read FIRST:** `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md` (this doc, shared rules +
> board roster); `docs/v2/review-harness-hardening-proposal.md` **§5 tier A** (your scope), **§6**
> (non-goals), **§7** (sequencing); the EH-15 row of `docs/trackers/engineering-health.md`;
> `templates/14-fix-summary.md`; `scripts/verify-d6-gate.sh`; `scripts/verify-all.sh` (~line 118
> registration pattern); `examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py`
> (`_known_divergent_pair` — an **on-main** must-fire negative-control precedent; note the `V2-I125`
> `verify-defense-in-isolation.sh` lint is NOT yet on main — it is unmerged WIP on
> `wip/preserve-v2i95-v2i125-move6`, so do not try to read it from main). **SPECIFY + IMPLEMENT (tier A ONLY, forward-only):** (1) add a **required
> `Regression` field** to `templates/14-fix-summary.md` naming the fixture(s) that now fail-closed
> for the fixed defect; (2) add enforcement — a `verify-*` check **or** a `verify-d6-gate`
> conjunct — asserting *if a `<id>-D.4-fix-summary.md` exists, its `Regression` field must name a
> fixture that (a) exists and (b) is exercised by the suite*; (3) the **escape hatch required by
> §5**: a non-code finding (prose / claim-precision fix, no runnable repro) may declare
> "no fixture — documented" and pass — do **not** force fixtures for prose fixes; nail this
> code-vs-prose boundary; (4) **two fixtures, both mandatory** — a passing case AND a **must-fail
> negative control** (fix-summary naming an absent/unrun fixture ⇒ gate FAILS). Per `V2-I125`
> vacuity doctrine, prove the control genuinely fires: neuter the gate ⇒ the control must go green
> ⇒ revert. A gate that cannot fail is vacuous and does not discharge this slice. (5) Register the
> fixture(s) in `verify-all.sh`; update the EH-15 tracker row to `implemented — board pending`.
> **DO NOT TOUCH:** `strict_p3_core`, trust-tier/evidence machinery, receipt schemas, any frozen
> contract, historical receipts, or any template other than 14. **HALT + surface** if the gate
> design cannot cleanly separate code-vs-prose fixes (that boundary is the load-bearing decision —
> do not ship it fuzzy). Board = strict-P3 (gemini + claude + glm). This is the **first v2-workstream
> use of the claude review seat** — watch the model-attestation path and report it worked.

---

## Session 2 — V2-I96 · goal-card command (non-gating) · `v2i96-goalcard`

> You are the **per-deliverable Orchestrator+Author for V2-I96**, `deliverable_id: v2i96-goalcard`,
> author family **codex/openai**. This is a **non-gating adapter/user-surface slice** — like its
> `V2-I95` precedent it is **not part of the strict-P3 certification core**, so it takes a **light
> review, NOT the ≥3-family strict-P3 board** and needs **no GLM leg** (it is off the critical
> path — land it early). **Read FIRST:** `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md`
> (shared rules); `docs/v2/goal-mode-integration-proposal.md` (your full spec — §2 definition, §4
> command surface, §5 card shape, §8 non-goals, §9 acceptance); the `V2-I95` precedent
> `docs/v2/artifact-library-proposal.md` and its boundary-verifier pattern (a dedicated
> `verify-*` enforcing `lifecycle_effect: none`); the V2-I96 tracker row in
> `docs/v2/trackers/implementation.md`; `scripts/llm-dev` (the subcommand dispatch pattern near the
> bottom `case` + the `cmd_fw_script` helper). **IMPLEMENT (per §7 acceptance §9):** (1)
> `scripts/llm-dev goal-card <kind>` for kinds `orchestrator | worker | continuation | verify`,
> emitting **plain text by default** with `--surface plain|codex|claude|agy` optional wrappers,
> `--max-chars` budget, and **point-to-file when oversized** (never emit an oversized inline
> goal); (2) a small framework script that derives cards from existing manifest / handoff /
> halt-report / tracker context — **prefer structured inputs; never invent lifecycle facts from
> prose**; (3) a **boundary verifier** (`verify-goal-card.sh` or equivalent, registered in
> `verify-all.sh`) that rejects any persisted card not declaring `lifecycle_effect: none`,
> `evidence_effect: none`, `operator_owned: true`; (4) human-orchestrator usage docs + examples
> **outside** `templates/00`–`24`. **THE BOUNDARY IS LOAD-BEARING (§8):** a goal card MUST NOT
> create evidence, certify review, change verdict/authority semantics, add lifecycle
> phases/gates, or claim strict-P3 / D.6 / merge / release. **Review:** a boundary verifier
> (mechanical) + **one independent adversarial review by a non-author family** (claude or gemini —
> NOT codex) to attack the boundary; ship non-gating (honest free-text certification, no invented
> verifier status string). **HALT + surface** if implementing any kind would require touching
> templates `00`–`24`, dispatch semantics, worker-session contracts, receipts, or the D.6 gate —
> that is a scope violation, not a goal card.

---

## Session 3 — EH-14 · adversarial-slot asymmetry **SPEC** (design-first) · `eh14-spec`

> You are the **per-deliverable spec author for EH-14**,
> `docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md` (deliverable_id `eh14-spec`) — Phase
> A, `templates/12-spec-author.md`, **docs-only**. **A spec SPECIFIES — no template/renderer/
> verifier/fixture changes; the implementing EH-14 slice ships code against your frozen spec in a
> later kickoff.** **Read FIRST:** `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md`;
> `docs/v2/review-harness-hardening-proposal.md` **§4** (EH-14 mechanism), **§7**, and **§8** (the
> six review questions ARE your intended attack surface — answer them in the spec);
> `docs/v2/falsification-review-charter.md` (the un-structured counterpart EH-14 complements);
> `templates/03-review-board-peer.md`, `templates/04-review-board-alignment.md`,
> `templates/05-review-board-adversarial.md` (the templates the future slice edits); read
> `scripts/dispatch-family-review.sh` **only to scope** how preflight facts are injected — do not
> propose edits to it in the spec. **SPECIFY:** (1) the **operational vs substantive preflight
> line** as a crisp, encodable boundary test — resolve §8.1 ("is 'the suite passed' operational or
> substantive?") with a decision rule a template slot can enforce; (2) the **Template-05
> structure change**: an operational-preflight slot + a `{diff}`/`{spec}` slot and **no
> substantive-facts slot** (03/04 keep theirs); (3) the fixed **falsification stance** + standing
> **bug-class hunt-list** (empty/null/falsy collections in fail-closed guards, vacuous negative
> controls, boundary inputs, ordering/normalization) — generic, not deliverable-specific; (4)
> **repro-required-per-finding** + how the consolidator (Template 06) uses it as the noise filter
> (§8.2); (5) **forward-only** scope (new boards only). (6) **Resolve the meta-recursion AND the
> author-family wrinkle (§8.6):** at *runtime* the adversarial seat is codex (shell-capable, runs
> repros), but on **EH-14's own certification board codex is the author (barred)** so **claude**
> runs adversarial — the spec MUST separate "runtime adversarial-family config" from "this slice's
> reviewer roster," and state whether EH-14's own board uses the new Template 05. **Frontmatter
> conventions:** `status: active` (freeze state lives in the register/tracker row, not the doc);
> `id` = `deliverable_id` = `eh14-spec`; `depends_on` uses declared doc ids, not filename stems;
> every normative claim about an existing template/contract must cite a slot/field that EXISTS
> (grep it). **Review → freeze:** Template-12 authoring → a cross-provider docs review round (≥2
> non-author families — **not codex**; no GLM leg required for a docs freeze-review) → tracker row
> `authored · PR #N · freezes at merge` → **frozen on the maintainer-authorized merge**. **HALT +
> surface** if the operational/substantive line cannot be made crisp (that fuzziness is the whole
> risk) or if any provision would change `strict_p3_core` or add an evidence path. Update ONLY the
> EH-14 spec doc + its tracker row.

---

## Sequencing, parallelism, and the freeze/tag gate (Meta Orchestrator holds these)

- **Round 1 (launch all three now):** EH-15-A + V2-I96 + EH-14-spec author in parallel. Only
  EH-15-A touches GLM in R1 (V2-I96 is non-gating; the EH-14 spec is board-free) — so EH-15-A's
  GLM legs run uncontended. V2-I96 lands first.
- **Round 2 (after EH-15-A merges + EH-14 spec freezes):** EH-14 **implementation** (a later
  kickoff, against the frozen spec) + EH-15-B author in parallel; their strict-P3 boards
  **interleave on the GLM mutex** (fire the next GLM leg the instant the mutex frees). EH-15-B
  depends on EH-15-A's conventions.
- **Round 3 (release):** EH-15-C opportunistic (ship the promotion-bar convention + any crisp lint;
  must not block the tag); **release-doc re-stamp (routed)** so CHANGELOG/README/ROADMAP/retro
  reflect the EH-14/EH-15/V2-I96 scope; final integration `verify-all` on `main`; **maintainer
  cuts the v2.0.0 tag** (never in-session).
- **GLM is serial across ALL sessions by operator convention** (this batch and any other) — one
  opencode-substrate dispatch at a time via the advisory `mkdir` lock (the harness does not enforce
  it). Keep it saturated; minimize D.4 fix-round re-dispatches with first-pass vacuity discipline.
- Freeze gate: **EH-14 spec must freeze before EH-14 implementation opens.** The tag is held until
  all batch slices merge + docs re-stamp + integration `verify-all` is green.

## Stop conditions (all sessions — surface, don't improvise)

Any provision changing `strict_p3_core` accept/reject meaning or weakening a §11/§13 wall; any new
evidence path or trust-tier raise; a non-gating card (V2-I96) that claims strict-P3/D.6/merge/
release or touches templates `00`–`24`; a vacuous gate/control that cannot fail (EH-15-A); the
author (codex) family appearing on any review seat or consolidator; GLM faked cardinality when
down; code/schema/fixture changes smuggled into the EH-14 spec PR; the circuit breaker (3 halts on
the same `(deliverable, phase, role, family)` tuple). Never auto-merge; issue/PR closure is
proposed only.
