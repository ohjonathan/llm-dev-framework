activate ontos

You are running Phase D.2 alignment review for the full llm-dev-v1 lifecycle.

Role:
- Phase: D.2 (Code Review)
- Round: r1
- Role: alignment reviewer
- Family: codex
- Deliverable ID: framework-integrity-remediation
- Workspace: /private/tmp/johnny-os-framework-amendment
- Branch: codex/framework-amendment-cycle (parent commit 381c3c4 plus uncommitted Phase C edits)
- Artifact under review: the CURRENT WORKTREE STATE of `frameworks/llm-dev-v1/` (the Phase C implementation candidate; do NOT normalize back to commit 381c3c4 — `git status` shows the uncommitted edits + new files that constitute the candidate).
- Approved spec (the contract you align against):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md
- Phase B canonical verdict (the entry gate that authorized Phase C):
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md
- Output path:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-codex-alignment.md

Round-1 context (this is the first D.2 round):
- Phase C is complete. The implementation lands one new file
  (`scripts/verify-lifecycle-claim.sh`, ~506 LoC), eleven new fixtures
  (10 `examples/lifecycle-claim-*.md` + 1 `examples/d6-gate-fixture-failed.md`),
  and modifies fifteen existing files (README.md, framework.md,
  playbook.md, manifest schema + example-user-facing-manifest, tokens.md,
  scripts/verify-all.sh, templates/{00,02,08,09,13}-*.md, plus the
  spec itself + AGENTS.md + Ontos_Context_Map.md).
- The B.3 r9 canonical verdict (link above) closed Phase B with zero
  preserved blockers. SPEC-1..SPEC-8 closures are recorded as `Closed`;
  the B.3 r9 round downgraded one new gemini finding (SPEC-6-UNHANDLED-
  ROLE) to should-fix per the gemini evidence cap. Three should-fix
  items remain (P-1 P18 wording polish, P-2 Template 19 frontmatter
  wording polish, SPEC-6-UNHANDLED-ROLE clarification). None are
  blocker-grade in Phase D unless the IMPLEMENTATION reproduces them
  in a more dangerous shape.
- Your alignment lens compares the IMPLEMENTATION against the SPEC
  the implementation claims to satisfy. You are NOT re-reviewing the
  spec (B.3 already approved it); you are re-reviewing whether the
  shipped code matches the spec.

Hard requirements:
- Use the full llm-dev-v1 framework and Template 04 alignment-review shape.
- This is review only. Do NOT edit any spec, fixture, schema, template,
  doctrine, or script file. Do NOT implement code. Do NOT consolidate
  verdicts. Do NOT commit anything.
- The implementation author family was claude-opus; you are a distinct
  reviewer family. Author-family exclusion (P3) is satisfied.
- This deliverable is framework-only and not user-facing; do not add a
  Product-lens review.
- Ground blocker findings in file:line citations to the SPEC AND to
  the IMPLEMENTATION file you claim does not match the spec.
- Your evidence_cap is `direct-run`. Allowed labels: `direct-run`,
  `orchestrator-preflight`, `static-inspection`, `not-run`. Direct-run
  permits grep/diff/test invocation against the worktree.

Read these before reviewing:
1. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/templates/04-review-board-alignment.md
2. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/framework.md
3. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/playbook.md
4. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/docs/framework-integrity-remediation-spec-v1.0.md  (the contract)
5. /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-B.3-r9-verdict.md  (entry gate)

Then audit each implementation surface against the spec:

Focus (in order):
- **Surface 1 — `scripts/verify-lifecycle-claim.sh` semantics.** Compare
  the on-disk script (~506 LoC) against spec §4.9 pseudocode + §10.2
  state machine. Check that:
  (1) the role-set walk produces `missing-role` for ANY role-set
      missing one or more of {peer, alignment, adversarial} — including
      `{peer, peer, alignment}` with adversarial absent (SPEC-6 r8→r9
      normalized semantics; verify the script's actual logic, not just
      the comment);
  (2) `duplicate-role` is reserved for the case where all three
      required roles are present AND one or more roles are duplicated
      (`{peer, peer, alignment, adversarial}` shape);
  (3) the adversarial-provider distinctness check fires AFTER the
      role-set walk passes (i.e., only when missing_required is empty);
  (4) `§validate-FL-product` author-family-exclusion sub-step fires
      unconditionally on user-facing FL retros — NO `--manifest`
      required (SPEC-8 r7 closure); the script's `validate_FL` body
      should call this check inside the `if user_facing:` branch but
      not gate it on `manifest is not None`;
  (5) `info-product-verdict-cardinality-skipped` is emitted when
      `--manifest` is absent on `user_facing: true` retros (DB-2
      narrowing) — verify the print statement actually emits the line
      to stderr;
  (6) the FORBIDDEN_PHRASES tuple matches spec §4.2's six entries
      EXACTLY (`framework discipline`, `lightweight framework`,
      `shortcut mode`, `framework-aware build`, `framework-guided
      implementation`, `framework execution discipline`);
  (7) HOLLOW_VALUES set covers the six values the spec names (`""`,
      `tbd`, `todo`, `<todo>`, `none`, `n/a`) — case-insensitive +
      whitespace-tolerant;
  (8) the OFW disclaimer regex matches the canonical wording in
      `lifecycle-claim-outside-framework.md`;
  (9) the `provider()` function splits on the FIRST hyphen only
      (so `claude-opus` → `claude`, `claude-sonnet` → `claude`,
      `codex` → `codex`, `gemini` → `gemini`); confirm there is no
      lowercasing of input (P14 mention) but case is preserved on
      both sides of the comparison;
  (10) `verify-d6-gate.sh` is invoked as a subprocess with one
       positional argument (the D.6 path) and propagates the exit
       code via `r.returncode` into the diagnostics — i.e., NOT a
       reimplementation;
  (11) the script's exit codes are: 0 PASS, 1 FAIL, 2 SKIP (deps
       missing), 64 usage error — match spec §4.9.

- **Surface 2 — Ten fixtures + helper.** Confirm `examples/lifecycle-
  claim-*.md` enumerates the exact ten fixtures the spec §4.10 table
  names plus the `examples/d6-gate-fixture-failed.md` helper. Spot-check
  at least four fixtures by reading them: `happy-path`, `author-family-
  bypass`, `missing-role`, `same-provider-adversarial`. Each fixture
  must:
  - Carry a top-of-file frontmatter that the verifier can parse;
  - Carry a `## Lifecycle backing artifacts` section with valid YAML
    body (or a fenced ```yaml block);
  - Reference real or `lifecycle-claim-fixtures/`-relative sibling
    files when needed (e.g., the happy-path fixture must cite a
    Phase A spec, Phase B canonical verdict, three Phase B family
    verdicts, the D.6 gate file — all resolvable from the fixture's
    own directory).

- **Surface 3 — `verify-all.sh` wiring.** Confirm the new fixture-
  regression block (lines ~74–123 per spec §4.11):
  - Does NOT add `verify-lifecycle-claim.sh` to the generic
    `checks=( ... )` array (DB-1 closure);
  - Iterates exactly the ten fixtures from §4.10 with the expected
    exit codes from §4.10 + §6;
  - Includes a no-arg invocation expected to exit 64 (DB-1 follow-on);
  - Routes SKIP via a `lifecycle_skip` accumulator (not `lifecycle_fail`);
  - Reports clearly per fixture (PASS / FAIL / SKIP).

- **Surface 4 — Schema additions.** Confirm
  `manifest/deliverable-manifest.schema.yaml`:
  - `manifest_version` enum has the SIX existing entries
    `["1.0.0","1.1.0","1.1.1","1.2.0","1.3.0","1.4.0"]` UNCHANGED in
    order plus `"1.4.1"` appended (no reordering);
  - `lifecycle_mode` is an OPTIONAL top-level property with the three
    enum values `["framework lifecycle","outside-framework direct
    implementation","product-recovery review"]` and default
    `framework lifecycle`;
  - No new `required:` invariants are added;
  - Confirm `manifest/example-user-facing-manifest.yaml` demonstrates
    the new field (probably `lifecycle_mode: framework lifecycle`).

- **Surface 5 — Doctrine + template prose.** Confirm:
  - `framework.md` has a new `## Canonical lifecycle mode labels`
    section AND a new `### P18 — Lifecycle-backing integrity (v1.4.1+)`
    principle appended after the existing P17. P18 carries the
    self-authored-incident attestation paragraph + the user-facing
    extension paragraph (both per spec §4.1).
  - `playbook.md` has a new `## Mode-label discipline (v1.4.1+)`
    subsection + extended Failure-mode catalog row (`Process
    substitution`) + halt-class references (`process-substitution`
    + `mode-substitution`).
  - `templates/00-orchestrator-runbook.md` charter + halt class.
  - `templates/02-phase-dispatch-handoff.md` `**Mode:**` preamble
    field + transitions table + new `MODE_LABEL` token.
  - `templates/08-retrospective.md` `## Lifecycle backing artifacts`
    section + halt condition + outside-framework disclaimer.
  - `templates/09-incident-postmortem.md` `## Tier B transcript-
    evidence durability` + `## Self-attestation status` sections +
    matching halt conditions.
  - `templates/13-implementation-author.md` `mode-substitution` halt
    class.
  - `tokens.md` `MODE_LABEL` token under Category 9 (or wherever
    runtime tokens live).
  - `README.md` verification-table row + status note.
  - Provenance comments cite the remediation report + spec.

- **Surface 6 — §11 contract-enumeration coverage.** Confirm every
  spec §11 row whose `Anchor type` column is `function`, `cli-flag`,
  `schema-field`, or `test` resolves to a concrete on-disk surface
  (the verifier function, the CLI flag, the schema field, the
  fixture-regression entry). `(deferred)` rows MUST link to spec §9
  per Template-12 rules — confirm the spec's §9 enumerates each
  Cluster D file the implementation actually touches.

Output requirements:
- Write the final alignment review to:
  /private/tmp/johnny-os-framework-amendment/frameworks/llm-dev-v1/review-board/framework-integrity-remediation-D.2-codex-alignment.md
- Frontmatter must include `phase: D.2`, `role: alignment`, `family: codex`,
  `evidence_labels_used: [...]`, `status: completed | halted`.
- Use the template's required structure and frontmatter (Template 04 §1–§10).
- If you find blockers, make them explicit and actionable.
- If you approve, say so clearly using the verdict enum: `Approve | Needs Fixes | Re-scope`.
- Do NOT run `git commit`. Write only the verdict file at the named output path; no other files.
