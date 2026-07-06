---
id: eh15b-implementation-kickoff
type: handoff
role: handoff
status: active
date: 2026-07-06
authored_by: meta-orchestrator (claude-opus)
depends_on:
  - v2-0-batch-kickoffs
  - review-harness-hardening-proposal
  - v2-implementation-tracker
---

# EH-15-B Implementation Kickoff — Shared Must-Fire Negative-Controls Corpus (+ folded-in C4 fix)

> **Last R2 slice.** Unblocked: EH-15-A merged (#179) — its `verify-fix-summary-regressions.sh` +
> `examples/fix-summary-regression-fixtures/` conventions are on `main`; build on them, don't
> re-open them. Author family **codex/openai**. Per the maintainer decision, this slice ALSO
> carries the C4 `run_id` fail-closed fix as its first corpus entries.

## Paste-able kickoff (fresh Codex session)

> You are the **per-deliverable Orchestrator+Author for EH-15-B**, `deliverable_id: eh15b-corpus`,
> author family **codex/openai**. Fresh worktree off `origin/main` (`git worktree add
> ../llm-dev-eh15b origin/main -b v2/eh15b-corpus`); assert
> `git merge-base --is-ancestor origin/main HEAD`. **Read FIRST:**
> `docs/v2/review-harness-hardening-proposal.md` **§5 tier B** (your scope) + **§8 Q4** ("Corpus scope") (the open
> question you must resolve: which deliverable classes import the corpus); the merged EH-15-A
> conventions (`scripts/verify-fix-summary-regressions.sh`, `examples/fix-summary-regression-fixtures/`,
> `examples/v2-wave4-c4-shadow-equivalence-fixtures/corpus.py` `_known_divergent_pair` for the
> must-fire pattern); `scripts/_lib/shadow_equivalence.py` (the C4 harness you minimally fix);
> `docs/v2/handoffs/2026-07-05_v2-0-batch-kickoffs.md` **Board roster** (gemini via AGY/frontmatter-first,
> D.5 = verifier); `docs/trackers/engineering-health.md` EH-15 row.
>
> **IMPLEMENT — two parts:**
>
> **(1) §5 tier B — the shared must-fire negative-controls corpus.** A small imported set of
> negative controls every relevant board exercises, generalizing the `V2-I125` defense-in-isolation
> convention: **same-source derivation**, **before==after no-op**, **empty/null/falsy-collection
> fail-closed**, **locally-reimplemented-unit**. Each control MUST fail-closed (fire) when the guard
> it targets is neutered — prove non-vacuity per V2-I125 (neuter → control passes → revert). Register
> the corpus in `scripts/verify-all.sh`. **Resolve §8 Q4 (Corpus scope):** state which deliverable classes MUST
> import the corpus and which are exempt (e.g. docs-only specs) — pick a rule and encode it.
>
> **(2) Folded-in C4 fix (maintainer decision).** In `scripts/_lib/shadow_equivalence.py`, make the
> "never leak a bare `TypeError`" guarantee hold as a **universal property, not a site list** —
> per-site enumeration has NOT converged (adversarial review found five leak paths across both
> public entry points). **The guarantee, stated implementably:** **every PUBLIC callable that
> reaches a hash / sort / set-build / dict-construction — the two comparator entry points
> (`compare_projections`, `compare_run`) AND every public helper the fixtures call directly
> (`canonical_bytes`, `recovery_class_blocker`; audit the module for any others) — MUST validate its
> complete input contract at its OWN entry, BEFORE that op, failing closed to `ShadowEquivalenceError`
> (or a `passed=False` blocker) on any violation.** (Also close the existing gap: `_validate_event_shape`
> currently checks only `sequence`, not `run_id` type.) (`compare_run` hashes `run_id` into a dict at `~:864` *before* it
> delegates, so validating inside `compare_projections` alone is too late — each entry validates its
> own inputs.) **Contract to enforce** (additive; `run_id` string-typing is an L1 fact —
> `manifest/run-state.schema.yaml` `token` def + `v2-wave0-l1-run-state-contract-spec` "run_id is
> token-shaped"): every `run_id` (projection events **and** `compare_run`'s `run_id` argument) is a
> `str`; every `recovery_states` **key** is a `str`; every `recovery_states` **value** is a `str`
> (ideally `in RECOVERY_CLASSES`). **Must-fire controls — one per (entry × malformed input):**
> unhashable-list & `str`+`None` `run_id` (projection); stray non-`str` `recovery_states` key;
> unhashable/non-`str` `recovery_states` value; **`compare_run` with a non-`str` `run_id`**; and the
> two public-helper direct calls — **`canonical_bytes` with mixed-type `run_id`** and
> **`recovery_class_blocker` with a non-`str` `recovery_class`.** These are the corpus's
> **type/orderability fail-closed** entries; they generalize the
> `recovery_states={}` bypass PR #168 caught. **ADDITIVE fail-closed input validation ONLY — no
> `==` / JCS / S5-contract change; the field-equal reading stays byte-for-byte.**
>
> **DO NOT:** re-open EH-15-A's enforcement locus (settled — the `verify-d6-gate` strict conjunct is
> on `main`); implement EH-15-C lints (out of scope); change `strict_p3_core`, add an evidence path,
> raise a trust tier, edit receipt schemas or historical receipts, or alter the C4 `==`/JCS
> comparison semantics or S5 frozen contract. **HALT + surface** if the §8-Q4 corpus-scope rule can't
> be made clean, or if the C4 fix would require touching the comparison semantics rather than just
> adding input validation.
>
> **Board — strict-P3, roster forced by author=codex/openai** (batch-kickoffs Board roster): B.1 +
> D.2 = **claude** adversarial · **gemini** alignment (**via AGY, frontmatter-first**) · **glm** peer
> (attested; fresh `XDG_DATA_HOME`; operator lock `/tmp/llm-dev-glm-dispatch.lock`); D.5 = all three
> as **verifier**. Codex (author) sits on **no** seat and **no** consolidator. The C4 harness is
> strict-P3-certified — the board must confirm the fix is additive and does not regress C4. Preflight
> the exact `dispatch_id`s with `route_redaction`.
>
> **Certify:** `verify-lifecycle.sh <manifest> --mode strict-p3` → `strict_p3_review_complete`;
> `verify-d6-gate.sh --strict-p3 --manifest <m> <artifact>` exit 0; per-bundle
> `verify-family-dispatch.sh --require-complete --manifest <board>`; `verify-p3.sh`; `verify-all.sh`
> (credential-free) + `verify-c4-shadow-equivalence.sh` (confirm C4 still passes with the fix) before
> reporting. Update the EH-15 tracker row to mark **(B) implemented — board pending** (leave (C)
> proposed). **Never auto-merge; never cut a tag.** Surface the board result + PR for authorization.

## Meta notes
- **Last R2 slice** — after this merges, only R3 remains (EH-15-C opportunistic + release-doc re-stamp + tag).
- **GLM mutex** is uncontended now (EH-14 impl merged); still serialize via the operator lock against any other session.
- **Re-review before board:** surface the plan for a light check (the C4-harness touch is the sensitive part), then dispatch.
