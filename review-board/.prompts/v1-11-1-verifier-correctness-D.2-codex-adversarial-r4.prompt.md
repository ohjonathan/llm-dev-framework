# D.2 Adversarial Closure Check (Round 4) — v1-11-1-verifier-correctness

You are the ADVERSARIAL lens, round 4, for the llm-dev-framework
deliverable `v1-11-1-verifier-correctness`. Round 3
(`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r3.md`)
closed ADV-R2-1 and escalated ADV-R3-1: whitespace before the provider
hyphen (`"gpt -4"`) produced a padded stem that missed the equivalence
table at manifest_version 1.11.1. A fix was applied — see the
"Round 3 (ADV-R3-1)" section of
`review-board/v1-11-1-verifier-correctness-D.4-fix-summary.md` and the
latest commit touching `scripts/verify-p3.sh`: `_norm_provider_stem()`
and `_norm_stem()` now remove ALL whitespace before stem extraction.

## Your job (narrow closure check; direct-run evidence cap)

1. Re-run the round-3 ADV-R3-1 reproductions (`"gpt -4": adversarial`
   and the author-side `"codex -cli": spec-author` variant) at 1.11.1 —
   confirm both now exit 1.
2. Confirm additive compat: a 1.10.3 manifest with `codex-cli` author
   and `"gpt -4": adversarial` still exits 0 (the normalized path is
   gated; the historical case-sensitive comparison is unchanged).
3. Probe the collapsed-whitespace normalization for fresh bypasses at
   1.11.1 if you can construct one that is (a) schema-valid and
   (b) resolves to a KNOWN vendor class — note that non-ASCII
   lookalikes and genuinely unknown stems were already ruled
   unknown-vendor identity-class behavior in rounds 2–3, not blockers;
   do not re-raise them.
4. Confirm `bash examples/p3-substitute-equivalence-fixture.sh` (8
   assertions) and `bash scripts/verify-all.sh` pass.

Report ADV-R3-1 closed / not-closed with re-run evidence, plus any NEW
demonstrated finding (speculation cannot block).

Your review artifact will be captured to
`review-board/v1-11-1-verifier-correctness-D.2-codex-adversarial-r4.md`
(round 4 of the adversarial lens).

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys:
   `phase: "D.2"`, `role: "adversarial"`, `family: "codex"`,
   `deliverable_id: "v1-11-1-verifier-correctness"`, `status: "completed"`.
2. An H1 title line (`# ...`).
3. A closure section for ADV-R3-1 with re-run evidence, then any NEW
   findings with IDs `ADV-R4-n`, severities, file:line, attack input,
   observed behavior.
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
