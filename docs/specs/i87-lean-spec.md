---
id: i87-lean-spec
type: spec
status: active
source: claude
created: 2026-07-22
---

# i87-lean specification — substrate-aware lean-prompt mode (V2-I87 / #87)

## Context / problem

The Google-family review path runs on the agentic AGY substrate (`family: gemini`,
`execution_cli: agy`). Review-board meta-prompts instruct the reviewer to run the
full suite (`bash scripts/verify-all.sh`), reproduce failures, `git show`
loader-swap, and walk many files. AGY tries to actually do that work inside one
wrapper-owned `--print-timeout` (default `10m`); on a non-trivial change it exhausts
the budget, exits non-zero, and yields no verdict — silently losing a cross-provider
adversarial diversity lane. The evidence-capability taxonomy
(`direct-run` > `orchestrator-preflight` > `static-inspection`) only caps what a seat
may *claim* post-hoc; it never trims what the prompt *asks*. Adopters recover by
hand-narrowing the prompt (an unprincipled, undocumented, recurring fix).

## Authoritative target

Roadmap decision-complete row for `i87-lean`: *"Implement `prompt_mode:
auto|full|agentic-lean`; auto selects lean for Gemini/AGY static-inspection seats,
allows override, and records `prompt_mode_applied`. Board C."* SC-5
(`docs/v2/v2-proposal.md`): *"Lean-prompt is route-derived, not flag-driven"* — so
`auto` (the default) DERIVES the shape; the flag only overrides. The full v2
`effective_route_capabilities` engine is Wave 1+ and unbuilt, so `auto` derives from
today's resolved-dispatch signals. The Move-6 tracker row is the implementation
authority for this slice.

## Solution (frozen scope)

A versioned, deterministic **renderer** resolves the EXECUTION ENVELOPE of a
review-role meta-prompt, and the dispatch wrapper DERIVES + BINDS + RECORDS the mode.

### 1. `prompt_mode` semantics

- `prompt_mode` is an OPTIONAL dispatch-intent field: `auto | full | agentic-lean`.
- `auto` (default when present) is **route-derived**, ROLE-INDEPENDENTLY:
  `agentic-lean` **iff** the validated resolved dispatch is `family == gemini` **and**
  `execution_cli == agy` **and** effective `evidence_cap == static-inspection`;
  otherwise `full`.
- `full` forces the full rendering; `agentic-lean` forces the lean rendering. Both the
  requested (`prompt_mode`) and applied (`prompt_mode_applied`) modes are observable.
- Overrides never change the seat's evidence cap, trust tier, countability, or
  certification. A Gemini/AGY `static-inspection` verifier stays advisory / non-
  countable — lean makes the route *operationally usable*; it does not upgrade
  evidence.

### 2. Renderer — `scripts/_lib/prompt_render.py` (versioned, deterministic)

- `derive_prompt_mode(requested, family, via_agy, effective_cap) -> (applied, reason)`
  is the single derivation seam. `reason` is a closed enum:
  `auto-gemini-agy-static-inspection` | `auto-default-full` | `override-full` |
  `override-agentic-lean`.
- `render(template_text, role, applied_mode, effective_cap, reason)` performs a
  **structural** swap: it locates the single delimited `EXEC-ENVELOPE` region for the
  role and, for `full`, keeps the region body and drops only the two delimiter lines;
  for `agentic-lean`, replaces the whole region with the role- + capability-
  appropriate lean envelope. It inserts an inert `prompt_mode_rendered` /
  `renderer_version` stamp after the frontmatter. This is NOT regex prose deletion,
  truncation, model summarization, or an "ignore the suite" prepend.
- The five externally-dispatched review-role templates each carry ONE inert
  `EXEC-ENVELOPE role=<role>` delimiter pair (HTML comments, invisible to the token
  scanner) around their existing evidence-gathering block: `03` peer, `04` alignment,
  `05` adversarial, `19` product, `15` verifier. The FULL render is byte-identical to
  the pre-slice template (minus the two comment lines); legacy/non-renderer assembly
  is unchanged.
- The lean envelope PRESERVES the role lens, output path, frontmatter, artifact
  shape, verdict contract, and evidence-cap semantics. It FORBIDS the full suite,
  full builds, broad repository walks, and open-ended tool exploration; prioritizes
  the diff, governing spec, and explicitly-named files; imposes a small explicit
  file/tool budget; asks for concise, code-anchored findings + reproducible static
  checks; and supersedes any earlier operational guidance about running commands.
  **The applied lean prompt contains no instruction to run the full suite.**
- Focused checks: for a `static-inspection` seat (`lean-static`) the named focused
  checks' precomputed results are declared orchestrator-preflight context and the
  reviewer is NOT instructed to run them; for an explicitly-lean but capable seat
  (`lean-run-enumerated`, reached only by an override) the reviewer MAY run ONLY the
  enumerated focused checks within budget.
- Determinism: pure text ops, no time/randomness/network. Identical inputs yield
  byte-identical output. Fail-closed (RenderError → exit 1) on a missing / duplicate /
  role-mismatched / malformed region; UsageError → exit 64 on a malformed mode.

### 3. Dispatch — `scripts/dispatch-family-review.sh`

Reads the optional intent `prompt_mode` (same intent-file lookup pattern as
`evidence_cap`), distinguishing **key absence** from **key presence** (falsification
finding [P1]): an absent key is the byte-for-byte legacy no-op, while a *present* key
whose value is falsey / non-string (`false`, `0`, `null`, `[]`, `{}`, `""`) is NOT
silently treated as absent — it flows to enum validation and **fails closed (exit 64)
before provider execution**, like any non-enum value. When present: validates the enum
(exit 64 on malformed); derives the applied mode from the **resolved** route via
`prompt_render.py derive`; reads the transmitted canonical prompt's stamp
(`prompt_render.py stamp`) and **fails closed (exit 1) before provider execution** on a
missing stamp OR any mismatch of the **full rendered shape** — `prompt_mode_applied`,
`prompt_mode_reason`, `renderer_version`, and `lean_variant` (derived vs stamped) plus
`role` (stamped vs the dispatch lens). Comparing only `prompt_mode_applied` is
insufficient ([P1]): a stale render (e.g. `lean_variant=lean-run-enumerated` rendered for
a `direct-run` seat, then the intent tightened to `static-inspection` without
re-rendering) would otherwise keep `applied` matching while the transmitted "MAY run"
variant contradicts the static-seat contract and re-opens the #87 mismatch. It then
records `prompt_mode` / `prompt_mode_applied` / `prompt_mode_reason` on the
dispatch-**result** row. The transform runs before the canonical copy's `prompt_sha256`
is computed, so the recorded hash binds the applied (lean-or-full) bytes the provider
sees. Intents omitting `prompt_mode` are a byte-for-byte no-op (legacy result rows
unchanged; historical dispatches never reinterpreted). `verify-family-dispatch.sh`
gains a field-presence-gated B9.1 enum validation of the three fields.

### 4. Firewall

`prompt_mode` is ADVISORY dispatch provenance. It appears on the dispatch-result row
only — never on the lifecycle receipt and never in the evidence-label scan. It never
changes evidence cap, trust tier, countability, or certification. The capability /
trust / receipt / run-state / route schemas and verifiers are byte-unchanged vs base
(frozen-surface gate).

## Verification

Deterministic, network-free fixture `examples/i87-lean-fixture.py` (registered once
via the EH-12 `python_fixtures` array + mirror row):

- **Module:** the full derive matrix (each role under gemini∧AGY∧static-inspection →
  agentic-lean; changing only family / connector / cap → full; overrides win;
  malformed → UsageError); structural full/lean swap for all 5 roles (FULL byte-equal
  to template-minus-delimiters; lean removes the run-directives, carries the lean
  envelope + superseding clause + role lens, preserves the output contract);
  lean-static vs lean-run-enumerated focused-checks; determinism; fail-closed on
  missing/duplicate/mismatched regions; the `derive` CLI seam.
- **Dispatch (real producer, synthetic CLI, temp repo):** legacy no-op (no
  prompt_mode fields); auto→full and agentic-lean-override recording; `prompt_sha256`
  binds the transmitted rendered bytes; malformed prompt_mode → exit 64 with no
  result row; the stamp binding guard's unrendered-prompt and mismatch fail-closed
  cases.
- **Non-vacuous production mutations:** neutering the derivation (always-full) or the
  envelope swap (no-op) flips a PASS to FAIL.

Plus `verify-schema.sh` (manifest), `verify-p3.sh`, `verify-frontmatter.sh` /
`verify-tokens.sh` / `verify-portability.sh`, `verify-family-dispatch.sh`,
`verify-capability.sh` (green — firewall untouched), the EH-12 order fixture,
`bash -n` / `py_compile`, ShellCheck (or honest environmental skip), the changed-path
scope gate, the frozen-surface byte-equality gate, `git diff --check`, aggregate
`verify-all.sh`, and an Ontos link-check (target 0 branch-introduced).

## Honest limitations

`auto` derives from the intent's resolved `evidence_cap` (which the orchestrator
populates per the framework-default cap doctrine). A seat that is `static-inspection`
only by framework default and whose intent omits `evidence_cap` resolves to `full`
(safe — the pre-#87 status quo, no regression); the operator sets `prompt_mode:
agentic-lean` to force lean, or declares the cap explicitly. This is a proxy for the
future composed `can_run_suite` signal; `derive_prompt_mode` is the single function
the Wave-1 `effective_route_capabilities` engine swaps its inputs into, with
`agentic-lean` mapping to the spec's canonical `prompt_shape: lean` and no schema
break.

## Review posture

Full verifier **Board C**. Author family Claude excluded from every countable
certifying seat. Maintainer authorized external transmission 2026-07-22; the advisory, provider-limited
board ran the full lifecycle **B.1 → D.2 → D.5 (3 of 3 rounds; ceiling reached, no Round
4)**. Only codex produced advisory verdicts (arc `Request changes` → `Request changes` →
`Approve`); glm route-blocked (`auth-401-403`) and gemini/AGY version-gated (1.0.8 < 1.1.1)
throughout → strict-P3's ≥3-family quorum never reached → certification **HELD**; none
claimed. All advisory findings fixed (F1/F1b) or resolved (F2→F2b) between rounds and
D.5-verified. Hard round ceiling = 3; never a Round 4. See `review-board/i87-lean/` +
`docs/reviews/i87-lean-{B.1,D.2,D.5}-advisory-verdict.md`.
