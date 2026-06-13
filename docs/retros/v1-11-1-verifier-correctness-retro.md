# Retro — v1-11-1-verifier-correctness (Phase E)

- **Deliverable:** `manifest/v1.11.1-verifier-correctness.yaml`
- **Author family:** claude (Fable 5 orchestrating session)
- **Outcome:** shipped on `feat/v1-11-1-verifier-correctness`;
  D.6 `framework_lifecycle_complete; strict P3 not certified;
  merge_authority: recommendation_only`.

## What shipped

Four verifier-correctness fixes (A1 strict-mode migration, A2/ADV-R2-1/
ADV-R3-1 provider-equivalence hardening, A3 hollow-phase fail-closed,
A7 pre-A schema gating) + four fixtures (26 assertions after all
rounds), all version-gated for additive compatibility.

## What worked

1. **The board caught real bugs the author missed — four times.** The
   round-1 adversarial lens found two concrete bypasses of the slice's
   own fixes (empty-family hollow evasion; case-variant equivalence
   evasion), each with an executed reproduction. Rounds 2 and 3 then
   each escalated a *fresh* bypass adjacent to the fix
   (direct-assignment case variants; whitespace-stem padding). The
   fix → narrow-closure-recheck loop converged at round 4 (Approve, no
   new findings). This is the strongest dogfood evidence yet that the
   adversarial lens earns its dispatch cost on verifier-surface
   changes.
2. **Byte-pinned fixtures as compat canaries.** gate-env-fixture
   caught an output-format regression within minutes of the Slice-1
   edit; the same mechanism kept every D.4 round honest about
   pre-1.11.1 behavior (explicit pre/post `git stash` probes).
3. **Wrapper guards did their jobs.** Template-provenance flags,
   receipt immutability (`--round` bump), prompt-artifact-path drift
   detection, and the F35 shape contract each fired exactly once and
   each rejection was correct.

## What hurt (queued for R2/R3/v1.12.0)

1. **AGY ↔ F35 collision.** The v1.10.1+ norm says new Gemini-family
   intents should declare `expected_cli: agy`, but AGY streams tool
   narration to stdout before the artifact, so any verdict-shaped
   dispatch through AGY fails shape validation on this host. The
   documented `--expected-cli gemini` override is the workaround
   (provenance recorded in the dispatch result). **Follow-up:** either
   the wrapper learns to strip AGY narration preamble (risky — the
   contract exists to prevent exactly this kind of munging), or the
   guidance for verdict-shaped dispatches should explicitly bless the
   Gemini-direct override. Candidate for the R3 docs-truth slice or
   v1.11.2.
2. **`--append-receipt` flag discovery by failure.** Three wrapper
   preconditions (template flags, round bump, prompt-path citation)
   were each discovered by a failed dispatch. The error messages were
   excellent; the docs are not — the playbook's dispatch recipe does
   not mention `--phase/--template-id/--template-version/--round`.
   Candidate for the R3 docs-truth slice.
3. **Three normalization helpers now exist** (`_norm_provider_stem`,
   `_norm_stem` in verify-p3.sh, plus the un-normalized
   `same_provider()` in verify-lifecycle-claim.sh and the
   PROVIDER_EQUIVALENCE copies in verify-lifecycle.sh). The v1.12.0
   `_lib/provider_equivalence.py` consolidation is now urgent rather
   than nice-to-have — this slice demonstrated the duplication
   actively breeds drift (ADV-R2-1 existed precisely because one copy
   was fixed and another wasn't).
4. **Unicode-lookalike stems** (fullwidth `ＧＰＴ`) remain
   identity-class unknown vendors (ruled non-blocker in rounds 2–3).
   The v1.12.0 `_lib` module should decide once whether to NFKC-fold
   stems before classification.

## Deferred / out of scope

- B-track (verify-live-docs, tag parity) → `v1-11-1-release-integrity`.
- Docs truth (README, spec dedup, tokens grammar, dispatch-recipe
  receipt flags) → `v1-11-1-docs-truth`.
- `_lib` consolidation + NFKC decision + fixture harness →
  v1.12.0.
- CHANGELOG v1.11.1 entry → written at release assembly when the three
  R-slices land together.
