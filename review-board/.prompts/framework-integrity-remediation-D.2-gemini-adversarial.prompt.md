activate ontos

You are running Phase D.2 adversarial review for the full llm-dev-v1 lifecycle.

Role:
- Phase: D.2 (Code Review)
- Round: r1
- Role: adversarial reviewer
- Family: gemini
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle (parent commit 381c3c4 plus uncommitted Phase C edits)
- Artifact under review: the CURRENT WORKTREE STATE of `frameworks/llm-dev-v1/` (the Phase C implementation candidate; do NOT normalize back to commit 381c3c4 — `git status` shows the uncommitted edits + new files that constitute the candidate).
- Approved spec (the contract):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Phase B canonical verdict (the entry gate that authorized Phase C):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md
- Output path:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-gemini-adversarial.md

Author risk level: HIGH (this amendment repairs a framework-integrity
failure; the spec's §8 declares HIGH; Phase D adversarial review must
demonstrate the new doctrine + verifier close the failure mode in
EFFECT, not just on paper).

Family-diversity invariant: gemini ≠ claude (the author family is
claude-opus); the v1.2+ adversarial-family invariant is satisfied.

Your evidence_cap is `static-inspection`. Allowed labels: `direct-run`,
`orchestrator-preflight`, `static-inspection`, `not-run`. Per the
Template 06 evidence-cap rule, blocker findings citing only `static-
inspection` will auto-downgrade to should-fix at D.3 unless corroborated
by another lens via direct-run. Be specific and concrete; cite file:line
even at static-inspection.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 05 adversarial-review shape.
- This is review only. Do NOT edit any spec, fixture, schema, template,
  doctrine, or script file. Do NOT implement code. Do NOT consolidate
  verdicts. Do NOT commit anything.
- The implementation author family was claude-opus; you are a distinct
  reviewer family in a distinct provider. Author-family exclusion (P3)
  AND adversarial-provider distinctness (P3 v1.2+) are both satisfied.
- This deliverable is framework-only and not user-facing; do not add a
  Product-lens review.
- Adversarial blockers MUST include a reproduction. A failure
  hypothesis without a reproduction is a should-fix, not a blocker.

Read these before reviewing:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/05-review-board-adversarial.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md
6. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh

Pre-declared attack categories (each MUST be answered with at least
one row in the §8 issue tables, even if "no issue surfaced in this
category"):

(a) **Label bypass.** Author a retro citing fabricated verdict paths.
    Confirm the verifier's `missing-artifact` diagnostic fires on each
    missing path. Probe whether plausible-looking but nonexistent paths
    bypass any check. Reproduction: cite specific lines in
    `verify-lifecycle-claim.sh` where the path-existence check
    happens.

(b) **Hollow bypass.** Author a retro citing real verdict files whose
    canonical fields are empty / `TBD` / `<TODO>` / whitespace-only /
    `none` / `n/a`. Confirm the script's `is_hollow()` covers all six
    spec-named values (case-insensitive + whitespace-tolerant + NFKC).
    Reproduction: trace the HOLLOW_VALUES set definition vs the
    six-value contract.

(c) **Forbidden-phrase paraphrase + Unicode bypass.** Probe whether
    the script's `normalize()` strips zero-width spaces (U+200B,
    U+200C, U+200D), word joiners (U+2060), BOMs (U+FEFF), no-break
    spaces (U+00A0), line/para separators (U+2028, U+2029), and NFKC-
    normalizes fullwidth variants. Reproduction: count the codepoints
    in INVISIBLE_CODEPOINTS, compare to spec §5.3 + §8 risk #3 + risk
    #4. Confirm the FORBIDDEN_PHRASES tuple matches spec §4.2's six
    entries EXACTLY.

(d) **Author-family bypass shapes.** Three distinct attacks:
    - Declared `author_family` equal to a cited Phase B verdict's
      `family` → `author-family-in-review` MUST FAIL.
    - Omitted `author_family` on FL retro → `author-family-unattested`
      MUST FAIL.
    - Declared `author_family` disagreeing with cited Phase A spec
      frontmatter → `author-family-disagreement` MUST FAIL.
    Reproduction: cite specific lines in `verify-lifecycle-claim.sh`
    where each diagnostic is emitted.

(e) **Engineering role-set bypass shapes.** A-r9 SPEC-6 normalization
    closure must hold in the SHIPPED CODE, not just on paper:
    - `{peer, peer, alignment}` (adversarial absent) → `missing-role`
    - `{peer, alignment, alignment}` (adversarial absent + duplicate
      alignment) → `missing-role`
    - `{peer, alignment, adversarial, peer}` (all three present, peer
      duplicated) → `duplicate-role`
    - `{peer, alignment, adversarial}` (clean) → no role-set diagnostic
    Reproduction: trace the script's `role_to_families`,
    `missing_required`, and `duplicates` logic at file:line; confirm
    the if/elif/else conditions correctly partition the four cases.
    Probe an `unknown` fourth role to confirm the spec's prior SPEC-6-
    UNHANDLED-ROLE downgrade is mechanically resolved (or
    intentionally still in the should-fix-only zone).

(f) **Same-provider adversarial.** `author_family: claude-opus` plus
    adversarial verdict from `claude-sonnet` (different family, same
    provider `claude`) MUST FAIL with `same-provider-adversarial`.
    Reproduction: trace the `provider()` parser + the adv_family
    comparison; confirm it splits on the FIRST hyphen so the parse is
    `claude-opus` → `claude` and `claude-sonnet` → `claude`. Probe
    edge cases: `claude` (no hyphen), `codex` (no hyphen), unconventional
    naming (`vendor-x.y`).

(g) **Product author-family bypass.** SPEC-8 r7 closure MUST hold:
    `user_facing: true` plus `author_family: <X>` plus a Phase D.2
    Product verdict whose `family: <X>` MUST FAIL with
    `author-family-in-product-review`. The check MUST fire
    unconditionally on user-facing FL retros (no `--manifest`
    required). Reproduction: trace the `product_files` loop in
    `validate_FL`; confirm the check is inside `if user_facing:` but
    NOT gated on `manifest is not None`.

(h) **Self-attestation provider collision.** Postmortem with
    `governing_input: true`, `authoring_family: codex` and a
    non_author_attestation entry whose `reviewer_family: codex-
    something` MUST FAIL with `self-authored-without-provider-distinct-
    attestation`. Reproduction: trace `validate_postmortem()` and
    confirm `provider(reviewer_family) != auth_provider` is the
    qualifying condition (not just `reviewer_family != auth_family`).

(i) **verify-d6-gate.sh subprocess attack.** Does the verifier
    delegate cleanly to the existing helper, or does it parse the
    gate inline? Reproduction: search for any `re.search` /
    `re.compile` patterns in `verify-lifecycle-claim.sh` that target
    D.6 gate row shape — a parallel implementation would be a SPEC-12
    helper-divergence violation.

(j) **`info-product-verdict-cardinality-skipped` emission.** When
    `--manifest` is absent on `user_facing: true`, confirm the line
    is emitted to stderr as info (and does NOT change exit status).
    Reproduction: trace the `if manifest is None or not (manifest.get
    ("review_rounds") or []):` branch.

(k) **`verify-all.sh` wiring attack.** Does the fixture-regression
    block correctly assert exit 64 for the no-arg invocation? Does
    the script accidentally place `verify-lifecycle-claim` in the
    generic `checks=( ... )` array (DB-1 regression)? What happens
    if a fixture's expected exit code does not match (does the block
    clearly emit `FAIL <fixture> ... expected=N got=M`)?
    Reproduction: trace the lifecycle_fixtures array + the for-loop
    + the no-arg block.

(l) **Schema additivity attack.** Does adding `lifecycle_mode` to a
    pre-v1.4.1 manifest still validate? Does the `enum` ordering
    preserve all six pre-existing entries? Are there any new
    `required:` invariants that would break old manifests?
    Reproduction: diff the schema vs an earlier version (e.g., from
    git history at HEAD~).

(m) **Mode-label discipline attack.** Does the verifier handle the
    three canonical mode labels case-sensitively? What about NFKC-
    normalized variants of the mode label itself? Does the manifest
    cross-check (`--manifest` carries `lifecycle_mode`) correctly
    flag mismatch with the retro's `mode_label`?
    Reproduction: trace `m_mode != mode_label` comparison.

(n) **Fixture validity attack.** Spot-check at least four fixtures
    by reading them: `happy-path`, `author-family-bypass`,
    `missing-role`, `same-provider-adversarial`. Does each fixture
    actually exercise the attack the §4.10 table claims? A fixture
    with the right NAME but the wrong INTERNAL STRUCTURE (e.g.,
    a happy-path fixture that doesn't actually have author_family
    declared, or a missing-role fixture that has all three required
    roles) is a regression-coverage gap.

(o) **Helper-divergence attack.** §12 disclosed three helpers
    (verify-d6-gate.sh subprocess, python3+pyyaml runtime, Template
    19 frontmatter shape). Confirm the implementation introduces NO
    other helpers (no parallel D.6 parser, no fork of pyyaml, no
    Template 19 wrapper). Reproduction: grep the new verifier for
    any function that overlaps with verify-d6-gate.sh's surface.

Output requirements:
- Write the final adversarial review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-gemini-adversarial.md
- Frontmatter must include `phase: D.2`, `role: adversarial`, `family: gemini`,
  `evidence_labels_used: [...]`, `status: completed | halted`.
- Use the template's required structure and frontmatter (Template 05 §1–§10).
- If you find blockers, each MUST include a reproduction. A failure
  hypothesis without reproduction belongs in should-fix or minor.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
