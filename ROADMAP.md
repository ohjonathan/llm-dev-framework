# Roadmap

This is a proposed trajectory, not a committed schedule. Every version after
v1.0.0 depends on what the LLM review board and real deliverables teach us.
Retrospectives (template `08-retrospective.md`) feed this file; update here
rather than in a separate tracker.

Versioning is bundle-scoped: `llm-dev-vMAJOR.MINOR.PATCH`. Breaking changes
to any template contract or the manifest schema bump the major and move the
bundle to `frameworks/llm-dev-vN+1/`.

> **Release-line split (v1.5.0 update; load-bearing).** v1.4.x
> remains the **feature** patch line for additive doctrine /
> playbook / template work that does not break existing contracts.
> v1.5.0 was previously reserved for an abstract "spinoff /
> extraction prep" wishlist (boundary audit, ADOPTERS.md registry,
> tag convention, subtree-safety). v1.5.0 now consumes that slot
> with the **operational** form of the same goal: industrialized
> adopter onboarding (`scripts/install-adopter.sh`,
> `scripts/llm-dev` wrapper, `.llm-dev/config.yaml`, managed
> AGENTS.md activation block). Remaining wishlist items
> (ADOPTERS.md registry, subtree-safety) are deferred to v1.5.x or
> v1.6 and are NOT carried by v1.5.0. Additive doctrine /
> playbook / template features still ship on v1.4.x patches, not
> by consuming v1.5.0's slot. This reaffirmation is mirrored in
> PROVENANCE.md.

---

## v1.9.6 — Self-Receipting Dogfood Re-Adjudication

**Driver.** Two v1.9.5 retro deferrals named v1.9.6 as the decision
point: (1) re-adjudication candidate
`ra-v195-claude-self-d5-verifier` queued a cross-family rerun of
v1.9.5's claude-authored D.5 verifier, and (2) the deferred
provider-equality vs family-equality decision for the same-family
overlap rule needed to land.

**Scope (v1.9.6 — narrow doctrine widening + cross-family rerun).**

- `scripts/verify-lifecycle.sh` widens the orchestrator-artifact
  re-adjudication overlap rule from exact family equality
  (`fam in d2_d5_families`) to provider equality
  (`any(same_provider(fam, rf) for rf in d2_d5_families)`).
  **Version-gated** on `_ver_tuple(manifest_version) >= (1, 9, 6)`
  so v1.9.5 fixtures stay valid under the rule they were authored
  against. Reuses the existing `same_provider()` helper that already
  backs the cross-provider-adversarial guardrail.
- `manifest/deliverable-manifest.schema.yaml` widens
  `manifest_version` enum to include `"1.9.6"`. No new fields.
- `examples/v1_9_6-self-receipting-dogfood-fixtures/` adds three
  rule-testing fixtures (fires-without-ref, passes-with-ref,
  cross-provider-no-fire). `scripts/verify-all.sh` gains a parallel
  `v1_9_6_self_receipting_fixtures` loop.
- `review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`
  is **post-release evidence** authored on the v1.9.6 branch that
  re-verifies v1.9.5's D.5 evidence categories under Gemini
  (`gemini-3.1-pro-preview`). Six-of-six `Approve` with specific
  exit-code citations. The re-adjudication candidate
  `ra-v195-claude-self-d5-verifier` is **closed**.
- `docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md`
  clarifies that orchestrator_artifact frontmatter validation
  intentionally checks only `deliverable_id` + `phase` — the
  distinct `role` enum and `author_family` schema-binding via
  `output_artifact_sha256` make re-validation redundant.
- v1.9.6 lifecycle is genuinely cross-family: real `codex exec`
  (gpt-5.5) for all three D.2 lenses; real `gemini -p`
  (gemini-3.1-pro-preview) for D.5. The v1.9.3 / v1.9.4 / v1.9.5
  host-classifier carry-forward did NOT apply. D.6 carries no
  operator-judged same-family caveat.

**Preserved invariants.** Strict-P3 stays strict; orchestrator
artifacts NEVER discharge a missing receipt tuple and NEVER certify
strict-P3. v1.9.5 fixtures + manifest are untouched. The v1.9.5 tag
and release body are NOT rewritten — the cross-family rerun is
post-release evidence.
`scripts/verify-family-dispatch.sh` is untouched (G-scope-1 carried
forward from v1.9.1 / v1.9.3 / v1.9.4 / v1.9.5).

**Deferred to v1.10.1.**

- `_ver_tuple()` hardening against malformed semver
  (`"1.9.6-rc1"` / `"v1.9.6"` parse to `(0,0,0)`, silently
  downgrading every version-gated rule). Mitigated by
  `verify-schema.sh` rejecting out-of-enum values in the canonical
  pipeline; v1.10.1 should fail closed in the verifier itself.
  Surfaced as F1-ADV in v1.9.6 D.2 codex adversarial.
- Queue-item integrity layering between `verify-lifecycle.sh` and
  `verify-re-adjudication.sh`. F2-ADV.
- Transcript SHA-256 semantics for cross-family dispatch artifacts.
  F3-ADV.
- `--allow-warn` + v3 + legacy v1.5.1 `p3_exception` compat
  regression-guard fixture. Carried from v1.9.5 retro.
- Template 07 / 08 `supersedes` / `defers_to` section codification.
  Carried from v1.9.4 retro item #6 (through v1.9.5).
- Cross-template consistency verifier for D.6 prose vs manifest
  command bodies.

#26 (review-family chain-depth reporting) and #27 (live-doc stale-
phrase sweep) were closed in the v1.10.1 open-issue remediation patch,
outside PR #39's v1.10.0 cap amendment.

---

## v1.9.5 — Framework-Slice Self-Receipting Convention

**Driver.** The framework-slice self-receipting candidate split out
of v1.9.4 per the orchestrator prompt's Scope Split Rule (criteria
1/2/3 applied — see the v1.9.4 retro). v1.9.5 lands the convention
that lets framework slices' orchestrator-authored D.3 / D.4 / D.6
decision artifacts be mechanically hash-bound (instead of relying on
D.6 prose to compensate for the absent receipt surface).

**Scope (v1.9.5 — convention only).**

- `manifest/lifecycle-receipt-inventory.schema.yaml` bumps to v3
  (additive on the inventory shape). New top-level
  `orchestrator_artifacts[]` array, **REQUIRED with `minItems: 1`
  when `schema_version: 3`** (PR #36 P1 round-2 closure). v1 / v2
  inventories validate unchanged; adopters who do not want the
  convention stay on `schema_version: 2`.
- `manifest/deliverable-manifest.schema.yaml` widens
  `manifest_version` enum to include `"1.9.5"`. No new fields.
- `scripts/verify-lifecycle.sh` extended with the
  `orchestrator_artifacts[]` validator: hash-binding, frontmatter
  contract, defensive `counts_toward_strict_p3: false` constant,
  re-adjudication rule for the same-family dogfood case. Five new
  diagnostics, none recycled. Strict-P3 mode is unchanged.
- `scripts/verify-all.sh` gains the `v1_9_5_self_receipting_fixtures`
  loop (11 fixtures end-to-end without `--skip-dispatch-verification`
  — 8 covering AC #1-#5 + defensive constant + AC #5 mechanical
  enforcement, plus 3 round-2 fixtures pinning the v3-bypass closure).
- Templates `05-review-board-adversarial.md`,
  `07-final-approval-gate.md`, `08-retrospective.md`,
  `15-verifier.md` gain optional sections for the convention plus
  the v1.9.4-retro companion lesson (pipeline-position-interaction
  probe family).
- Doctrine refresh: `framework.md`, `playbook.md`, `README.md`,
  `CHANGELOG.md`, this `ROADMAP.md`, and a v1.9.5 amendment block in
  `docs/specs/v1.8-provider-limited-fallback-spec.md`.

**Preserved invariants.** Strict-P3 stays strict; orchestrator
artifacts NEVER discharge a missing receipt tuple and NEVER certify
strict-P3 (defensive constant verifier-enforced).
`scripts/verify-family-dispatch.sh` is untouched (G-scope-1 carried
forward from v1.9.1 / v1.9.3 / v1.9.4).

**Deferred to v1.9.6.**

- Honest cross-family dogfood pass for v1.9.5 itself (re-adjudication
  queue item `ra-v195-claude-self-d5-verifier` queues the rerun).
- `--allow-warn` + v3 inventory + legacy v1.5.1 `p3_exception` compat
  regression-guard fixture.
- v1.9.4 retro item #8 schema candidates (`supersedes:` top-level,
  `supersession` gate category, richer `regression_guards` shape).
- Three v1.9.4 D.2 nits (F2-PEER docstring, F3-PEER `_select`
  comment, F2-ADV `dispatch_method` tiebreak) — not landed in v1.9.5
  to keep the slice focused on the convention.

#26 (review-family chain-depth reporting) and #27 (live-doc stale-
phrase sweep) remain deferred, but they are not included in PR #39's v1.10.0
cap amendment.

---

## v1.9.4 — Dispatch-Entry Lookup Helper (closes v1.9.3 D.2 F3-PEER + F2-ADV)

**Driver.** v1.9.3's D.2 codex peer review (F3-PEER) and adversarial
review (F2-ADV) flagged two should-fix findings that the slice
deferred to v1.9.4 with retro notes:

- **F3-PEER.** Expected-fallback and covering-fallback dispatch-result
  entry lookup paths had inconsistent tier orders
  (`exact → family/role-only` vs. `exact → legacy prefix → family/role-only`).
- **F2-ADV.** When multiple `(family, role)` candidates existed in any
  tier, first-match-wins. Ordering-dependent silent acceptance.

**Scope (v1.9.4 — lookup-helper only).**

- A shared `_match_dispatch_entry` helper inside
  `scripts/verify-lifecycle.sh` that all three lookup call sites (strict,
  expected-fallback, covering-fallback) delegate to. Lookup tier order:
  `exact → (optional) legacy_prefix → (optional) family_role`. Status
  filtering applied inside the helper. Hash-tiebreaking inside a tier
  scores candidates by how many of `prompt_sha256 / artifact_sha256 /
  artifact_path basename` agree with the receipt side and picks the
  highest-scoring entry; when multiple candidates score zero (none
  hash-match), helper returns None + `ambiguous=True` so the caller
  emits the existing `dispatch-entry-not-found` diagnostic with a
  "multiple entries... none hash-match" message. **No new diagnostic
  names.**
- Four new fixtures wired into the `v1_9x_fallback_fixtures` loop in
  `scripts/verify-all.sh`: (1) wrong-first/correct-second (positive,
  D.5 verifier slot); (2) no-match-ambiguous (negative); (3)
  covering-mirror wrong-first/correct-second (positive, B.1
  adversarial slot — proves the helper's correctness across roles +
  phases); (4) PR #35 round-2 reviewer P1: exact-failed-loose-completed
  (negative — exact-id `status: failed` + unrelated `dispatch_id`
  `status: completed` must fail closed via the
  tier-terminal-on-structural-match rule rather than be silently
  backed by the looser entry).
- **Tier-terminal-on-structural-match.** Any tier with at least one
  structural match (family + role + tier-specific-key) is terminal —
  no fallthrough to looser tiers even when all structural matches
  are status-rejected. Status filter applies inside the fired tier;
  status-rejected matches return `rejected_status_first` and the
  caller emits the v1.9.3-style `dispatch-entry-not-found: entry
  status=X not in recognized completion set` diagnostic. Closes PR
  #35 reviewer P1 (a regression I introduced in the first cut of
  v1.9.4 when moving the v1.9.3 status filter from "after lookup" to
  "inside tier loop"). No new diagnostic names.
- Schema enum widened additively to accept `manifest_version: "1.9.4"`.
  No new schema fields.

**Preserved invariants.** All v1.9.3 hash-binding semantics carry
forward unchanged. `scripts/verify-family-dispatch.sh` remains
untouched (v1.9.4's manifest reinforces via `forbidden_paths`).
Strict-P3 stays strict. The G-scope-1 invariant from v1.9.1 holds.

**Deferred (intentionally split out).** **Framework-slice
self-receipting convention** — the v1.9.3 retro's secondary v(N+1)
candidate. The orchestrator prompt's "scope split rule" triggered
because the convention needs new lifecycle statuses
(orchestrator-authored D.3/D.4/D.6 receipts are not in the strict-P3
receipt model), broad template rewrites (07/08/15), and cannot be
dogfooded honestly inside one slice (chicken-and-egg: the slice's own
review evidence must exist before it can be receipted). The
continuation prompt lives at
[docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).
Re-evaluated for v1.9.5.

**Still deferred outside PR #39's cap amendment.**
[#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
(review-family chain-depth reporting) and
[#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
(live-doc stale-phrase sweep) require separate release planning before entering
any v1.10.x slice.

---

## v1.9.3 — Provider-Limited Fallback Verifier Repair & Hash-Binding (Issue #28, supersedes v1.9.1 PR #31)

**Driver.** GitHub issue
[#28](https://github.com/ohjonathan/llm-dev-framework/issues/28) reported
that v1.8.0 `scripts/verify-lifecycle.sh --mode provider-limited-fallback`
routed every receipt through `scripts/verify-family-dispatch.sh
--require-complete`, which only understands strict external-CLI dispatch.
Honest no-CLI fallback bundles could not pass even when fully documented
and hash-bound. v1.9.1 ([PR #31](https://github.com/ohjonathan/llm-dev-framework/pull/31))
addressed the routing but shipped with two adopter-review findings (P1:
fallback hash-binding gap; P2: verify-all coverage gap) that the v1.9.1
D.5 verifier missed. The v1.9.1 D.6 certification was withdrawn and the
PR converted to draft. v1.9.3 supersedes PR #31 in one bundled patch.

**Scope (v1.9.3).**

- All of v1.9.1's receipt-category routing + dispatch-method consistency
  + 5 fallback fixtures, carried forward unchanged.
- New: fallback receipts are hash-bound to their matched dispatch-result
  entry via `prompt_sha256` / `output_artifact_sha256` /
  `output_artifact_path` basename / `status` cross-checks. Mirrors the
  strict branch at `:1438-1462`; reuses its diagnostics.
- New: identical binding in the covering-receipt loop, gated on
  `not --skip-dispatch-verification` so v1.8 fixtures (which use the
  fixture-only env-guard bypass) continue to pass.
- New: one negative fixture
  (`manifest-v18-fallback-dispatch-artifact-mismatch.yaml`) pins the
  P1 regression — D.5 dispatch result records wrong `artifact_sha256`
  + wrong `artifact_path`; rejected with both hash and path mismatch
  diagnostics.
- New: `verify-all.sh` `v1_9x_fallback_fixtures` loop exercises the
  positive case + 5 negatives end-to-end **without**
  `--skip-dispatch-verification`. Closes the silent coverage gap that
  hid P1 in v1.9.1 (the v1.9.1 retro item #1 explicitly named this
  follow-up).

**Preserved invariants.** `scripts/verify-family-dispatch.sh` is
unchanged. Mechanical stubs never satisfy completion alone. Receipt
4-way XOR remains the first line of defense. `fallback_evidence_mode`
cross-mode guard remains. `--allow-warn` remains incompatible with
`--mode provider-limited-fallback`. v1.9.3 strengthens v1.9.1's
binding: fallback receipts are now hash-bound to their dispatch result
on the same terms strict receipts always were.

**Deferred.** [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
(review-family chain-depth reporting) and
[#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
(live-doc stale-phrase sweep) require separate release planning before entering
any v1.10.x slice.

---

## v1.9.2 — Released 2026-05-23 (PR #29 — model-family restrictions)

**Driver.** Keep family fallback automation automatic while giving
adopters a fail-closed way to deny exact model ids, such as
`gemini-2.5-flash` for Gemini or `sonnet` for Claude, when a model is
retired, unavailable, or locally disallowed.

**Scope (v1.9.2).**
- **Workstream A - manifest policy surface.** Add
  `cli_capability_matrix.<family>.model_restrictions` and widen
  `manifest_version` to `"1.9.2"`.
- **Workstream B - dispatch policy surface.** Allow dispatch intents to
  copy policy into `model_restrictions.<family>` or dispatch-local
  `model_restrictions`.
- **Workstream C - wrapper enforcement.** Refuse denied primary models,
  denied fallback candidates, allow-list misses, and opaque `--model
  auto` defaults before provider invocation.
- **Workstream D - verifier enforcement.** Re-check committed
  provenance, fail closed for unknown / mistyped / duplicate policy
  keys, and reject `cli-default-unknown` under active policy.
- **Workstream E - template and fixture coverage.** Update Template 02
  and fixtures to pin the primary, fallback, opaque-default, typo,
  case-folded family-key, and non-Gemini family contracts.

**Version choice.** This is a dedicated v1.9.2 slice, not v1.9.1,
because it mutates the manifest schema and `verify-family-dispatch.sh`.

---

## v1.9.0 — Released 2026-05-22 (PR #23, Issues #10, #11 — adopter retro backlog hardening)

**Driver.** After v1.7.1 closed adopter-root / Gemini cwd / receipt
hygiene / hard-required phase / staging concerns and v1.8.0 closed
provider-limited fallback mode, GitHub issues #10 and #11 shared one
next slice: make adopter-retro backlog items mechanically declarable
before Phase A and mechanically auditable at D.6.

**Scope (v1.9.0).**
- **Workstream A — cross-repo dependency probes.** New
  `cross_repo_dependencies[]` manifest block plus
  `scripts/verify-cross-repo-dependencies.sh`. Open,
  closed-unmerged, superseded, high-risk, or type-only dependencies
  halt unless a waiver is explicit.
- **Workstream B — merge-authority grammar.** New `merge_authority`
  manifest block plus `scripts/verify-merge-authority.sh`.
  Recommendation-only and spot-check language carry no release
  authority; explicit merge action requires the exact phrase
  `yes, mark PR #N ready and merge via merge commit`.
- **Workstream C — historical receipt-gap disposition.** New
  `historical_receipt_gaps[]` manifest block plus
  `scripts/verify-historical-receipt-gaps.sh`. Historical evidence
  can be replay-required, superseded, or accepted as non-blocking debt
  only while recording `strict_p3_certified: false`.
- **Workstream D — canonical verifier commands.** New
  `scripts/emit-strict-p3-commands.sh` and `scripts/llm-dev
  strict-p3-commands <manifest>` emit the strict-P3 final verification
  command block from the manifest.
- **Workstream E — grep-gate self-match linting.** New
  `scripts/verify-grep-gates.sh` rejects negative grep / rg gates
  that scan narrative artifact paths instead of source/test surface.
- **Workstream F — v1.9 metadata verification.** New optional
  `deliverable_type: closeout-proof`, `gate_only_invariants[]`, and
  `convergence_metrics[]` fields plus
  `scripts/verify-v1-9-metadata.sh` make #10 P1/P2 learnings
  first-class and mechanically checked.
- **Workstream G — fresh adversarial surface.** Template 05 requires
  adversarial reviewers to derive fresh attack surfaces from the
  current spec/trust boundary before reading prior findings.

**Deferred follow-ups.** Full automated review-family chain-depth
reporting and live-doc stale-phrase sweeps remain candidates for a
future hardening slice.

---

## v1.7.1 — Released 2026-05-21 (PR #20, Issues #10, #11 — adopter path + evidence integrity hardening)

**Driver.** Adopters running v1.7.0 strict-P3 lifecycles surfaced five
operator-experience gaps that block clean adoption from inside a
`<adopter>/.llm-dev/framework` install layout: (1) artifact paths
under the framework submodule resolve correctly but write inside the
submodule without realpath containment; (2) Gemini external-CLI runs
inherit caller cwd, anchoring its workspace under the submodule when
operators launch from inside the checkout; (3) receipt-pinned artifact
bytes have no documented hygiene-exemption disposition mechanism; (4)
strict-P3 hard-required phases (B.1 / D.2 / D.5) only surface on
failure with a single collapsed diagnostic, so operators learn the
contract by failing; (5) staging / path mistakes are visible only
after commit. v1.7.1 closes all five without weakening any v1.7.0
invariant.

**Scope (v1.7.1).**
- **Workstream A — adopter-root realpath containment.** New module
  `scripts/_lib/adopter_root.py` is the single source of truth for
  adopter-root + framework-root resolution and realpath-based path
  containment. The dispatcher pre-flight rejects paths whose realpath
  escapes the adopter repo, resolves under the framework submodule
  (in adopter mode), or passes through a symlink that escapes the
  tree.
- **Workstream B — Gemini cwd anchored at adopter root.** Gemini
  external-CLI dispatches now run with `cd "$repo_root"` regardless
  of where the wrapper was launched. v1.7.0 verdict-shape +
  stderr-429 semantics unchanged.
- **Workstream C — receipt-safe artifact hygiene policy.** New
  optional manifest field `hygiene_exemptions[]` + new gate
  `scripts/verify-hygiene-exemptions.sh`. Exemptions must name
  exactly one path, exactly one sha256, one named gate rule, and a
  final-approval disposition; globs, directories, and rule wildcards
  are rejected mechanically.
- **Workstream D — strict-P3 hard-required phase clarity.**
  `manifest_version: "1.7.1"` manifests get per-phase named
  diagnostics from `verify-lifecycle.sh` (B.1 spec-review,
  D.2 code-review, D.5 verifier-role) plus an explicit B.3/D.3
  fast-path + D.6 separation note. v1.7.0 manifests preserve the
  collapsed v1.7.0 message.
- **Workstream E — staging & path verifier.** New
  `scripts/verify-staging.sh` (also `scripts/llm-dev verify-staging`)
  catches expected / forbidden / dirty path mistakes BEFORE commit
  and before D.6 final approval; default forbid list auto-includes
  `.llm-dev/framework/**` for submodule installs.

**Deferred from v1.7.1 (handoff out-of-scope).** Provider-limited
fallback lifecycle mode (Issue #10) is the v1.8.0 next slice. Cross-
repo dependency probes, merge-authority action grammar, full review-
family chain-depth reporting, adversarial fresh-surface prompt,
closeout-proof deliverable type, gate-only invariant metadata, and
convergence metrics from #10 are out of scope. Full historical
receipt-gap replay / disposition workflow, generated canonical verifier
command blocks beyond the narrow strict-P3 phase diagnostics, and the
self-contradicting grep-gate linter from #11 are out of scope. This
patch does NOT close issues #10 or #11.

**Out of scope (no v1.7.1 change).** v1.7.0 strict-P3 invariants
(F34/F35/F36/F37) preserved verbatim. Receipt schema unchanged.

---

## v1.8.0 — Released 2026-05-21 (PR #22, merge `6a1690e`)

Provider-limited fallback lifecycle mode (Issue #10).

**Driver.** FW-DEFICIENCY-001 recurred across ten consecutive adopter
lifecycles: codex-exec and other dispatches were harness-blocked,
forcing nominal seats to fall back to Claude-family reviewers. The
existing tooling could not represent the honest blocked state — the
choice was misleading "strict-P3 complete" closure language OR
unprincipled retro narratives. v1.8.0 formalizes provider-limited
fallback as a first-class non-certified lifecycle outcome.

**Scope (implements first P0 bullet of Issue #10).**

- **Workstream A — manifest fallback surface.** Optional
  `harness_blocked_families[]`, `harness_blocked_providers[]`,
  `fallback_evidence_mode`, `provider_limited_review_exception`,
  `re_adjudication_queue[]` fields on
  `manifest/deliverable-manifest.schema.yaml`. `manifest_version`
  enum widens to accept `"1.8.0"`.
- **Workstream B — receipt categorization.** Lifecycle receipt
  inventory `schema_version: 2` adds two optional booleans
  (`operator_judged`, `mechanical_stub`) and an optional
  `fallback_disclosure` block. Four-way receipt categorization:
  canonical / provider_limited_fallback / operator_judged /
  mechanical_stub.
- **Workstream C — verifier mode.** New
  `verify-lifecycle.sh --mode provider-limited-fallback` discharges
  missing strict-P3 receipts against declared blockages + covering
  non-canonical receipts; five new recovery classes layered on top of
  the v1.7.0 eight.
- **Workstream D — re-adjudication queue.** New
  `scripts/verify-re-adjudication.sh` + `scripts/llm-dev
  re-adjudication list|verify`.
- **Workstream E — templates + public docs.** Template 07 mandates
  exactly one D.6 certification statement; template 08 records
  fallback_evidence_mode + blocked families + queue + upgrade path;
  framework.md § F38 + playbook operator path.

**Out of scope for v1.8.0 (deferred to later slices).** Remaining
Issue #10 bullets — cross-repo dependency probes, merge-authority
action grammar, full review-family chain-depth reporting, Phase E
live-doc stale-phrase hygiene gates, adversarial fresh-surface prompt
requirement, closeout-proof deliverable type, gate-only invariant
metadata, convergence metrics. Issue #11 historical receipt-gap
replay / disposition workflow, generated canonical verifier command
blocks, and self-contradicting grep-gate linter.

**Honest-provenance note.** v1.8.0 itself ships under the v1.5.1
warning-only `p3_exception` form because the v1.8.0 schema fields are
what is being added (bootstrap). The implementation is NOT
strict-P3 certified.

---

## v1.7.0 — Draft (PR pending; Issues #16, #17, #18 — strict-P3 hardening)

**Driver.** Adopters running coordinated strict-P3 review waves
surfaced four connected failure classes in the dispatch + receipt path:
(1) the `authoring_session_family` proxy overloaded three distinct
identities and tripped on substrate-routed cross-family dispatches;
(2) the wrapper accepted GPT/Codex summary-stub artifacts as
`completed`, rejected valid Gemini output on stderr 429, and silently
appended receipts for shape-invalid artifacts; (3) GPT/Gemini output
contracts were under-specified so operators learned verdict-shape
constraints by failing live dispatches; (4) strict-P3 sibling slots
were expected to run as one coordinated wave but receipts carried no
attestation of batch coordination or sequential waiver. v1.7.0
hardens all four without weakening any strict-P3 invariant.

**Scope (v1.7.0).**
- **F34 dispatch identity split (Issue #18).** Optional dispatch-intent
  fields `meta_orchestrator_family`, `deliverable_author_family`, and
  `deliverable_author_families` separate the four identities that
  overloaded `authoring_session_family`. `verify-family-dispatch.sh`
  B8.5 hard-fails on reviewer/author overlap when the explicit fields
  are present; legacy intents stay advisory. Cross-family substrate
  routing (e.g., Claude artifact reviewed by GPT-via-codex under a
  GPT-family meta-orchestrator session) is now correctly distinguished
  from true self-review.
- **F35 shared strict-P3 verdict-shape predicate (Issues #17, #18).**
  New module [`scripts/_lib/verdict_shape.py`](scripts/_lib/verdict_shape.py)
  is the single source of truth for "is this artifact strict-P3
  eligible". The dispatcher uses it for the pre-receipt gate and
  Gemini stderr-429 shape-gating; `verify-lifecycle.sh
  --explain-recovery` uses the same predicate's diagnostic surface
  for failure classification.
- **F36 raw-transcript promotion + Gemini stderr-429 shape-gating
  (Issues #17, #18).** When the artifact is missing or shape_invalid
  AND the raw transcript is itself verdict-shaped, the wrapper
  promotes raw → artifact and records provenance fields. Gemini
  stderr-429 markers no longer fail closed when stdout is verdict-
  shaped; a `gemini_429_caveat` is recorded instead. Non-verdict raw
  content fails closed (no fabrication).
- **F37 parallel sibling-slot dispatch attestation (Issue #16).** New
  wrapper flags `--dispatch-batch-id <id>` and `--allow-sequential
  <reason>` record coordinated batch identity / sequential
  authorization on dispatch results and lifecycle receipts. For
  `manifest_version: "1.7.0"` only, `verify-lifecycle.sh` requires
  sibling phases with more than one engineering-role receipt to share
  one batch id OR every receipt to carry a structured sequential
  caveat. Legacy manifests get an informational note at most.
  Full wrapper-owned `--batch` fan-out is intentionally deferred to a
  future v1.8 follow-up; v1.7.0 ships the minimum-honest receipt
  path.
- **`--explain-recovery` recovery diagnostics (Issue #17).**
  `scripts/llm-dev verify-lifecycle --explain-recovery <manifest>`
  classifies each strict-P3 failure into one of eight recovery
  classes plus a next-action hint. Diagnostic-only — no file
  mutation. Adopters can now triage strict-P3 failures without
  re-running individual `verify-*.sh` scripts in isolation.

**Deferred from v1.7.0.**
- Full wrapper-owned `--batch` (parallel fan-out from the wrapper
  itself rather than orchestrator-coordinated concurrent invocations).
- Signed receipts / HMAC attestation (still future work; existing
  honest-provenance language preserved).
- GitHub issues #10 and #11 (broader adopter retros; out of scope per
  handoff).

**Out of scope (no v1.7.0 change).**
- The codex/gpt OpenAI provider-equivalence rule (ADR 0007 §4).
- Retroactive editing of downstream Company-OS evidence.
- Replacing Ontos or changing AGENTS.md ownership policy.

---

## v1.6.1 — Draft (PR pending; Company-OS Issue #53 remediation)

**Driver.** Company-OS PR #52 attempted its strict-P3 rebalance under
v1.6.0 and surfaced two structural defects in the gpt-family + adopter
plumbing introduced in v1.6.0. Pure correctness repair; no policy
change.

**Scope (v1.6.1).**
- F30: B7 stem allowance for gpt-via-codex in
  [`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh).
  Narrow gate requires honest pre-declaration in BOTH the intent
  (`expected_cli: codex`) AND the result (`execution_cli: codex`)
  alongside `execution_provider: gpt` and `accepted_stem: codex`. Any
  other stem-vs-provider mismatch still fails.
- F31: `find_adopter_root` walk-up in
  [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
  mirrored by `detect_repo_root` in
  [`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh).
  Walk-up rules: `.llm-dev/config.yaml` PRIMARY, then `.git`, then
  `manifests/`, 8-level cap, final-fallback `bundle.parent.parent` for
  `frameworks/` and `.llm-dev/` layouts. Both scripts gain optional
  `--adopter-root <path>` for fixtures and explicit overrides.
- Regression fixtures: `examples/gpt-via-codex-fixture.py`,
  `examples/adopter-root-anchoring-fixture.py`,
  `examples/adopter-root-anchoring-bash-fixture.sh` (wired into
  `scripts/verify-all.sh`).
- B8.5 self-review semantics for substrate-mediated dispatches:
  investigated, documented in CHANGELOG, deferred (no behavior
  change).

**Deferred to v1.7.**
- Possible split of `authoring_session_family` into
  `meta_orchestrator_family` + `authoring_session_family` if B8.5
  ambiguity escalates beyond an adopter-side encoding fix.
- Variant binding (`--family-as gpt-*`) per v1.6.0 roadmap.

**Out of scope.**
- Strict-P3 policy. v1.6.1 does not relax model-literal requirement,
  real-binary attestation, hash/path containment, or
  PROVIDER_EQUIVALENCE.
- The Company-OS PR #52 rebalance itself; once v1.6.1 tags, the
  rebalance replays cleanly under it.

---

## v1.6.0 — Draft (PR pending; ADR 0007 §4 framework-side work)

**Driver.** Company-OS ADR 0007 ([PR #54](https://github.com/ohjonathan/company-os/pull/54))
decides that Phase 2 strict-P3 unblocking requires an independent
high-capability non-Claude third review family, with GPT/ChatGPT as
the preferred direction, and explicitly rejects claude-haiku as the
mechanical unlock. The framework-side prerequisites in ADR 0007 §5
land here: family allowlist entry, real dispatch path, verifier
recognition, and honest provider/family semantics.

**Scope (v1.6.0).**
- `gpt` family allowlist in `dispatch-family-review.sh`,
  `verify-family-dispatch.sh`, `cli-probe.sh`,
  `model-availability-probe.sh`.
- `gpt`-family dispatch path via `codex exec` substrate (the only
  OpenAI-family non-interactive CLI available locally; ChatGPT-auth).
  Distinguishable argv shape (`--dangerously-bypass-approvals-and-
  sandbox --sandbox workspace-write --output-last-message --model
  <gpt-* literal>`) vs codex-family's modernized invocation (also
  three-flag now per PR #13 / merge `ea7ec35`, but with stdin `-`
  sentinel and no `--output-last-message --model gpt-*`). macOS
  `/usr/sbin/gpt` defensively bypassed.
- `PROVIDER_EQUIVALENCE` same-vendor guardrail mirrored in the three
  verifier scripts. codex+gpt resolve to `openai`; the cross-provider-
  adversarial gate switches to equivalence-class comparison via
  `same_provider()`. Literal-stem `provider_of()` preserved unchanged
  for receipt back-compat.
- Negative regression fixture
  (`manifest-codex-gpt-same-provider-adversarial.yaml`) and an
  operator runbook README for landing the positive fixture in a
  follow-up commit.

**Deferred to v1.7+.**
- `--family-as gpt-*` variant binding (OpenAI model lifecycle moves
  fast; needs a stable allowlist + receipt-binding design).
- `chatgpt` alias rejection persists (canonical `gpt` only).
- `cli-probe.sh` / `model-availability-probe.sh` deeper integration
  (currently report-only — there is no standalone gpt CLI to probe).

**Out of scope.**
- Replacing the deprecated `codex exec --full-auto` invocation in
  codex-family dispatch — landed as PR #13 (merge `ea7ec35`),
  see the v1.6 codex modernization section below.
- The Company-OS PR #52 rebalance itself. Strict-P3 closure for
  P2-S1 lives in `ohjonathan/company-os`, not the framework.

---

## v1.6 line — Codex dispatch modernization (PR #13, merge `ea7ec35`)

**Status.** Companion follow-up to PR #12 (`codex/framework-gpt-review-family`).
PR #12 added the `gpt` review family routed through the codex CLI
substrate and explicitly noted Codex-family `--full-auto` → modern-flags
modernization as a separate companion. This PR is that companion.

**Scope.** Replace `codex exec --full-auto` (deprecated in Codex CLI
0.130.0; deprecation warning emitted on every invocation) with the
non-deprecated equivalent
`codex exec --dangerously-bypass-approvals-and-sandbox --sandbox
workspace-write --skip-git-repo-check` everywhere framework dispatch
surfaces touch the Codex CLI:
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh),
[`scripts/cli-probe.sh`](scripts/cli-probe.sh),
[`scripts/model-availability-probe.sh`](scripts/model-availability-probe.sh),
[`scripts/verify-tokens.sh`](scripts/verify-tokens.sh), and
[`tokens.md`](tokens.md). The codex-family stdin prompt-delivery path
(the `-` sentinel + redirect) is preserved so the dispatch-result schema
(`stdin_path` / `stdin_sha256`) and existing stdout-driven artifact
extraction are byte-compatible with v1.3-v1.5 receipts.
`--output-last-message` is intentionally NOT added for codex-family;
the gpt-family arm introduced in PR #12 keeps it because that family
is new and has no compatibility floor.

**Why now.** Company-OS Issue #53 + ADR PR #54 + PR #52 gate the P2-S1
strict-P3 rebalance on codex dispatch being healthy from the framework
side. The 0.130.0 deprecation warning is harmless today but would
become a hard failure if a future Codex CLI release removes the flag,
so removing it now keeps the strict-P3 rebalance from inheriting a
known-to-rot dispatch path.

**Out of scope.** Template doctrine, manifest schema, verifier
contracts, and strict-P3 family-diversity semantics are untouched.
The standing FW-DEFICIENCY-001 (Claude Code harness denying
`codex exec --full-auto` at its second safety gate) may or may not be
unblocked by the modernized flags; this PR does not claim it is and
does not delete the FW-DEFICIENCY-001 historical receipts. Resolution
of that condition remains framework-v1.6+ scope and is exercised the
first time an adopter runs a real codex dispatch through the modern
invocation under an unblocked harness.

---

## v1.5.1 — Released 2026-05-12 (PR #8, merge `012becc`)

**Status.** Lifecycle closed under `provider-limited-review-exception
(warning-only)` — see
`docs/retros/issue-3-provider-limited-fallback-handoffs-retro.md`.
Phase A spec, Phase C implementation, and the full B → E review-board
chain are all in the bundle; B.1 / B.3 / D.2 / D.3 / D.5 backing
artifacts carry `provider_limited_fallback: true` in their frontmatter
(strict P3 cross-provider dispatch was NOT executed). D.4 was skipped
(D.3 preserved zero blockers). D.6 (22-row orchestrator gate, validated
by `verify-d6-gate.sh`) is not fallback. Mechanical verification suite
(`verify-all.sh` including the new handoff-checker fixture loop,
`verify-frontmatter.sh`, `verify-d6-gate.sh`, `verify-lifecycle-claim.sh
--allow-warn`, `verify-version-bump.sh`, `git diff --check`) all return
exit 0. Strict P3 is NOT certified for this lifecycle (the deliverable
itself is the doctrine that codifies how to honestly ship under that
disposition).

**Scope as shipped.** Make provider-limited fallback handoffs
first-class:

- **Template doctrine.** `templates/03/04/05/06/15` ship a canonical
  "Provider-limited fallback labeling (v1.5.x+)" section with four
  optional frontmatter fields (`provider_limited_fallback`,
  `strict_p3_gap`, `canonical_p3_evidence`,
  `fallback_authorization_ref`) and a top-banner snippet. Template 06
  adds `consolidation_mode: provider_limited_fallback` to its catalog
  and mandates `strict_p3_certified: false` under that mode. Template
  15 spells out that fallback MAY claim `direct-run` for in-session
  checks but MUST NOT upgrade `static-inspection` evidence into gating
  evidence. Template 05's same-provider adversarial strict-P3 halt is
  preserved unchanged.
- **D.6 release-action split.** `templates/07-final-approval-gate.md`
  + `playbook.md § D.6` add a mandatory `## Release-action split
  (v1.5.x+)` table covering `git commit` / `git tag` / `git push` /
  GitHub release / issue closure (session-action vs maintainer-
  deferred). D.6 PASSED means the lifecycle / session gate passed; it
  does not certify that release operations happened.
- **Provider-limited exception doctrine.** `framework.md § P3 /
  Provider-limited review exception` adds a v1.5.x boundary
  clarification with four explicit bullets: strict mode rejects
  same-provider adversarial as strict-P3 (no change); fallback
  proceeds only with explicit warning-only labeling; valid fallback
  claim wording; invalid fallback claim wording (strict-P3 certified
  / external-family certification / provider diversity / framework
  lifecycle complete — all rejected for fallback). Partial strict
  dispatch (fewer than 3 dispatchable non-author families) is fallback
  by definition.
- **Meta Orchestrator one-shot handoff checklist.** Template 24 §
  10.5 requires 10 fields in any one-shot implementation-orchestrator
  handoff prompt (9 as originally shipped in v1.5.1; the tenth —
  Worktree Isolation — added in v2.0.1, PR #192). `playbook.md § Meta-orchestrator role § Standard
  outputs` adds the paired **O7** entry. Mechanical enforcement via
  `scripts/check-meta-orchestrator-handoff.sh` + fixture pair under
  `examples/meta-orchestrator-handoff/`, wired into
  `scripts/verify-all.sh`.
- **Schema enum widening.** `manifest_version: "1.5.1"` enabled
  (additive; no new schema fields).

**Backward compatibility.** Existing v1.0.0–v1.5.0 manifests + v1.5.0
fallback artifacts remain valid unchanged. Strict-P3 receipt fixtures
unchanged.

**Deferred to a future v1.5.x patch (X-D2-1).** Mechanically reject any
artifact that co-declares `canonical_p3_evidence: true` AND
`provider_limited_fallback: true`. Doctrine ships in v1.5.1; the
companion verifier script is the proposed next-patch addition.

---

## v1.5.0 — Released 2026-05-11

**Status.** Lifecycle closed under
`provider-limited-review-exception (warning-only)` — see
`docs/retros/industrialized-adopter-onboarding-retro.md`. Phase A
spec, Phase C implementation, and the full B → E review-board
chain are all in the bundle; B.1 / B.3 / D.1 / D.2 / D.3 / D.5
backing artifacts carry `provider_limited_fallback: true` in
their frontmatter (strict P3 cross-provider dispatch was NOT
executed). D.4 (author work) and D.6 (orchestrator gate, validated
by `verify-d6-gate.sh`) are not fallback. Mechanical verification
suite (verify-all.sh, install-adopter-fixture.sh, verify-shellcheck.sh,
verify-adopter.sh, verify-portability.sh, verify-version-bump.sh,
git diff --check, verify-d6-gate.sh) all return exit 0. The
`v1.5.0` git tag is a maintainer action and is NOT cut in the
close-out session.

**Scope as designed.** Industrialized adopter onboarding so any
target repo can adopt `llm-dev-framework` through a one-prompt
install:

- `scripts/install-adopter.sh` — adopter-side installer. Adds the
  framework as a git submodule pinned to a release ref under
  `.llm-dev/framework`, writes `.llm-dev/config.yaml` (repo-relative
  paths only), copies the `scripts/llm-dev` wrapper into the
  adopter, and inserts the managed AGENTS.md activation block.
  Supports `--from <local-path>` for offline / fixture installs.
- `scripts/llm-dev` — repo-local wrapper. Resolves the framework
  checkout from `.llm-dev/config.yaml`. Commands: `doctor`,
  `new <deliverable-id>`, `verify <manifest-path>`,
  `update --to latest|vX.Y.Z|<ref>`, `agents install`.
- AGENTS.md managed block — canonical start/end markers
  (`<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->`)
  with a safe auto-detect activation rule (activate when
  `.llm-dev/config.yaml` is present; otherwise activate only on
  explicit user request for the framework).
- `manifest_version` enum widened additively to include `"1.5.0"`.
  All older versions remain valid unchanged.
- README.md gains a new top-level "One-prompt install" section; the
  v1.2 manual onboarding flow remains documented as the fallback.
- `examples/install-adopter-fixture.sh` — bundle-regression fixture
  wired into `scripts/verify-all.sh`.

**Release-line decision.** v1.5.0 was previously a placeholder for
abstract "spinoff prep" items. v1.5.0 now ships the *operational*
form of that goal — making the framework usable from outside its
host repo. Adopters get a canonical install path; the maintainer
gets a public interface that does not depend on copy-paste.
Remaining abstract spinoff-prep items are deferred:

- ADOPTERS.md registry — defer to v1.5.x or v1.6.
- Subtree-safety (`git subtree`) flow — defer; submodule is the
  canonical adopter pin in v1.5.0.

**Lifecycle backing (closed 2026-05-11).** Phase A spec at
`docs/specs/industrialized-adopter-onboarding-spec.md`. Phase 0
manifest at `manifest/industrialized-adopter-onboarding.yaml`.
Phase C implementation = the new scripts/examples listed above.
Mechanical verification: `bash scripts/verify-all.sh` (includes
the installer fixture) → exit 0; `bash scripts/verify-adopter.sh
manifest/industrialized-adopter-onboarding.yaml` → PASSED (4/4);
shellcheck clean (30 scripts); `verify-portability.sh` clean;
`verify-version-bump.sh` clean; `git diff --check` clean;
`verify-d6-gate.sh review-board/industrialized-adopter-onboarding-final-approval.md`
→ OK (20 rows, all PASSED). Phase B.1 / B.3 / D.1 / D.2 / D.3 /
D.5 backing artifacts were authored under
`provider-limited-review-exception (warning-only)` — see the
retro for the canonical record. Maintainer follow-up: stage the
v1.5.0 working-tree diff, commit, `git tag v1.5.0 <commit-sha>`,
push.

---

## v1.4.2 — Released 2026-04-29

**Status.** Released. Adds the **Meta Orchestrator pilot role** as
an additive framework-native role for cross-deliverable continuity.
Doctrine + playbook + Template 24 only; no FSM build, no Johnny-OS
Phase 4/5 work, no Ontos changes, no removal or rename of any
existing role / principle / template.

**Scope as shipped.**

- `framework.md § Roles` — new Meta Orchestrator row (positive
  scope + negative constraint; Authored-by family rotation per
  spec §3.2).
- `playbook.md` — new section "Meta-orchestrator role — framework
  continuity" between Mode-label discipline and Review board
  sections; new entry-points table row pointing at Template 24.
- `templates/24-meta-orchestrator-kickoff.md` — new kickoff
  template (12 mandatory sections; spec §6 schema).
- `tokens.md` — new Category 14 with 8 Meta Orchestrator tokens
  (additive only).
- `manifest/deliverable-manifest.schema.yaml` — `manifest_version`
  enum widened additively with `"1.4.2"`. `"1.5.0"` NOT added.
- `README.md`, `CHANGELOG.md`, `PROVENANCE.md` updated for v1.4.2.

**Release-line decision.** This patch ships as v1.4.2, not v1.5.0,
specifically to preserve the v1.5.0 slot for spinoff/extraction prep.
ROADMAP and PROVENANCE both reaffirm the split:

- `v1.4.x` = additive framework feature patches (this deliverable
  belongs here).
- `v1.5.0` = framework spinoff / extraction prep (per
  `project_v1_5_spinoff_prep`).

This reaffirmation guards against future drift where additive
features accidentally consume the v1.5.0 slot. It was a load-bearing
input to the v1.4.2 deliverable's pre-A canonical verdict.

**Lifecycle backing.** Phase A spec at
`docs/meta-orchestrator-role-spec-v1.0.md` (revision r2); B.1 r1 +
r2 family review verdicts (claude-sonnet peer + codex alignment +
gemini adversarial); B.3 canonical verdict at
`review-board/meta-orchestrator-role-B.3-verdict.md` (Approve).
Mechanical-presence verifier for Template 24 deferred to a later
v1.4.x patch (recorded as O-I 1 in spec §11; doctrinal enforcement
via §3.4.1 self-check + playbook mandate + P18 backing).

---

## v1.0.0 — Released 2026-04-15

**Status.** Released. Merged via PR #3 at commit `1a1d9e5` on 2026-04-15.
No git tag (tags reserved for a future extracted project).

**Scope as shipped.** The bundle as it existed at v1.0.0 merge: doctrine
(P1-P12), 16 meta-prompt templates, manifest schema + example +
generator-spec, playbook, tokens glossary (9 categories), worked
walkthrough, mechanical conformance suite (7 verify scripts), build-plan
archive, and canonical review-board verdict + response doc + focused
re-review round.

**Exit criteria met.** 3-family review board (Claude + Codex + Gemini)
produced canonical verdict; 7 preserved blockers + 11 should-fixes
closed in D.4; focused re-review surfaced two RR-CODEX blockers (both
closed); subtraction-operator pseudo-token gap patched; final-approval
gate (10 rows / 6 categories) passed.

---

## v1.1.0 — Released 2026-04-15

**Status.** Released via PR #4. Canonical 3-family review-board
verdict: **Approve** (commit `6bde749`, `review-board/v1.1.0-spec-verdict.md`).
No git tag (tags reserved for a future extracted project).

**Scope shipped.**

- **Proposal Review pre-phase** — `templates/16-proposal-review.md`
  implements playbook §13 (2-lens, Product + Technical) with pre-A
  carve-out from strict P3.
- **Triage pre-phase variant** — `templates/17-triage.md` implements
  playbook §12 (3-lens categorization) including the fast-patch route
  via `Proceed to Phase C-direct`.
- **Validation Run pre-phase variant** —
  `templates/18-validation-run.md` implements playbook §15.3 Validation/Observation Runs
  observation protocol over deployed code.
- **Product lens** — `templates/19-review-board-product.md` is a 4th
  reviewer on Phase B.1 / B.2 / D.2 when `user_facing: true`.
- **Apache 2.0 licensing** — `LICENSE` at bundle root.
- **Schema + conformance** — `manifest_version` widens to 1.1.0;
  backward-compatible additions for `user_facing`, `pre_a`,
  `product_verdict`. `verify-p3.sh` extended; `verify-pre-a.sh` added.
- **User-facing example + walkthrough** —
  `examples/walkthrough-user-facing.md` and
  `manifest/example-user-facing-manifest.yaml`.

**Non-goals held.** No manifest-generator implementation (still v2). No
breaking schema changes — v1.0.0 manifests validate under v1.1
unchanged (mechanically verified by `scripts/verify-schema.sh`).

**Exit criteria met.** 3-family review board produced canonical verdict
at `review-board/v1.1.0-spec-verdict.md` (**Approve**, commit
`6bde749`); all preserved blockers closed across Batches A-F with
commit references; CHANGELOG stamped; session archived via
`ontos log -e "v1-1-0-release"`. Three rounds of Codex re-review closed
the last mechanics gap (Codex-7). Same playbook as v1.0.0.

> **Note.** End-to-end template coverage (Phase A author, implementation
> author, fix summary, verifier) and the strict ≥3-family P3 policy
> originally planned for v1.1 shipped in v1.0.0 instead, following the
> LLM review board's verdict on the v1.0.0 draft. v1.1 delivers the
> scope items that were deferred *from* v1.0.0 (Proposal Review,
> Product lens, Triage, Validation Run) plus licensing.

---

## v1.1.1 — Released 2026-04-16

**Status.** Released via PR #7 (merge `4dfa01f`). Cherry-picked from
folio.love PR #51 (merge `ab4bc2735660`) — the first production
adopter of v1.1.0 surfaced five backward-compat-safe bug fixes; the
framework maintainer pulled them into the canonical bundle so the two
copies stay byte-equivalent.

**Scope shipped.** Five fixes; patch-level normative clarifications only:

- **C-1** (F-011): `id` regex accepts dot separators for semver
  fragments (`manifest/deliverable-manifest.schema.yaml`). `slug`
  stays dot-free.
- **C-2** (F-009): `verify-tokens.sh` suppresses defined-but-not-used
  warnings for orchestrator-only tokens; `tokens.md` gains a named
  section listing the six affected tokens.
- **C-4** (F-004): Archive ordering — `<DOC_INDEX_ARCHIVE?>` runs after
  the Phase E retrospective is committed. Template 08 adds a normative
  paragraph; `tokens.md` row updated.
- **C-5** (F-005): `verify-schema.sh` hard-fails (exit 1) when
  `check-jsonschema` is absent. Silent-skip looked identical to a
  passing check. README marks the dependency as required.
- **B-5** (F-026, F-027): Cardinality re-baseline at B.3 Approve is
  normative. Template 06 adds a 3-step procedure; `playbook.md`
  cross-references it in the review-board section.

**Non-goals held.** No breaking schema changes, no schema renames, no
new templates, no token removals. Existing templates and scripts
receive patch-level normative clarifications only (Template 06 B.3
cardinality re-baseline; Template 08 archive ordering; verify-schema
exit-semantics; verify-tokens orchestrator-only suppression; `id`
regex widening). v1.0.0 and v1.1.0 example manifests validate under
v1.1.1 unchanged (mechanically confirmed by `scripts/verify-schema.sh`).
`verify-all.sh` remains 8-script / 8 green.

**Exit criteria met.** 2-family review board (Claude + Codex) per
patch-release policy produced canonical **Approve** at
`frameworks/llm-dev-v1/review-board/v1.1.1-spec-verdict.md`
(re-evaluation after stamp-prose residuals fix-pass `1ba23b1`). Gemini
reviewer-of-reviewer **Concur** at
`frameworks/llm-dev-v1/review-board/v1.1.1-gemini-audit.md`. Merged
via PR #7 at `4dfa01f`; CHANGELOG stamped; session archived via
`ontos log -e "v1-1-1-release"`.

---

## v1.2.0 — Released 2026-04-16

**Status.** Released via PR #8 (merge `e40b5c3`). First v1.x minor
release to merge cross-run findings from two independent adopter
retros: the framework maintainer's D3 Manifest Spec retro and
folio.love's v1.1 first-adoption 5-slice retro.

**Scope shipped.** 16 items across 4 build phases (per
`docs/v1.2-build-plan.md`):

- **Phase 1 — must-ship cross-run consensus (4 items).** 1.1
  adversarial-family MUST-differ-provider invariant · 1.2
  `verify-d6-gate.sh` + Template 07 machine-readable emit · 1.3 CB
  `preserved_blocker_ids` carry-forward + `verify-circuit-breaker.sh`
  · 1.4 Template 06 CB escalation-record + new-vs-recurring judgment
  prose.
- **Phase 2 — must-ship folio-only coherence (2 items).** 2.1
  `verify-adopter.sh` + `--manifest` flag propagation · 2.2 Template
  16 P5-style divergent-reviewer consolidation.
- **Phase 3 — should-ship (9 items).** 3.1 `<CLI_CODEX_MODEL?>` +
  probe · 3.2 `evidence_cap` · 3.3 loader-swap pattern · 3.4
  metrics block · 3.5 adoption doc v2 + `day-one.sh` + `<MANIFEST_DIR>`
  · 3.6 orchestrator fast-path · 3.7 Codex targeted-prompt pattern ·
  3.8 contract enumeration checklist + dispatch preflight · 3.9
  role-boundary tightening on T03/T04/T19.
- **Phase 4 — nice-to-have (3 items).** 4.1 `<MERGE_WORKSPACE?>` +
  workspace clarifier · 4.2 walkthroughs for Templates 17 + 18 · 4.3
  ADV-SF5 re-deferred to v2 generator (decision only).

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields (`review_rounds[]`,
`cli_capability_matrix[].evidence_cap`,
`cross_provider_adversarial_passes[]`) are additive and optional;
v1.0.0 / v1.1.0 / v1.1.1 manifest contracts are preserved (any earlier-
version manifest still validates under the v1.2.0 schema). The bundled
`manifest/example-manifest.yaml` gained v1.2 demonstration entries
while keeping `manifest_version: "1.0.0"` — the demo entries are
grandfathered for pre-v1.2 manifests by `verify-p3.sh` and show shape
only. v1.0.0 walkthrough byte-unchanged. Conformance suite 10/10
green throughout the build.

**Exit criteria met.** Full 3-family review board (Claude + Codex +
Gemini) per minor-release policy. Family verdicts: Claude Approve
(0/4/10), Codex Needs-Fixes → Concur on focused RR after 4-commit
fix-pass (closes ALIGN-B1 + ALIGN-BLOCKER1 + 3 SF), Gemini Approve
(0/2/1). Cross-family canonical **Approve** at
`frameworks/llm-dev-v1/review-board/v1.2.0-spec-verdict.md` (commit
`232c971`, revised once after Gemini reviewer-of-reviewer Q2
Dissent). Gemini reviewer-of-reviewer **Concur** at
`frameworks/llm-dev-v1/review-board/v1.2.0-gemini-audit.md` (re-audit
commit `7962b24`). Merged via PR #8 at `e40b5c3`. CHANGELOG stamped;
session archived via `ontos log -e "v1-2-0-release"`.

---

## v1.3.0 — Released 2026-04-19

**Status.** Released via PR #56 (merge `23d1122`). First evidence-
driven v1.x release merging friction data from **two adopter projects
across six independent retro sources** — the framework maintainer
(v1.2-build-retro + four deliverable retros D3 / D4 / D5+D6 / D7)
and one external adopter (folio.love: consolidated v1.3 framework-input
covering 9 lifecycle slices under v1.1.0 / v1.1.1 / v1.2.0).

**Scope shipped.** 34 items across 5 build phases (per
`docs/v1.3-build-plan.md`; Phase 6 nice-to-have deferred to v1.3.1):

- **Phase 1 — dispatch-infrastructure cluster (6 items).** cli-probe.sh
  + canonical-flags table (M-1) · `fallback_models[]` + model-
  availability probe + Template 02/15 (M-2) · framework.md § P3
  reviewer-family unavailability ladder (M-3) · reviewer_family_
  substitutes[] + verify-p3 handling (S-1) · verify-p3 capability ×
  role cross-check (S-2) · writes_files_non_interactively +
  stdout-to-file redirect (S-10).
- **Phase 2 — author-process cluster (6 items).** Phase-C spec-vs-
  implementation escalation clause (M-4) · Template 13 consumes §11
  checklist (M-5) · playbook § Phase 0 scope-audit (M-6) · file-
  existence verification preamble (M-7) · § 12 helper-divergence
  disclosure (S-6) · test-blessed divergence audit (S-8).
- **Phase 3 — self-review + handoff-hygiene cluster (4 items).**
  check-handoff.sh + verify-all regression (M-9) · P13 Self-review
  caveats principle (M-12) · `docs/logs/` mid-lifecycle forbidden
  paths (S-17) · workers-write + orchestrator-commits (S-18).
- **Phase 4 — parallel-execution codification (4 items).** playbook
  § Parallel execution (M-10) · post-rebase-tracker-restamp.sh (M-11)
  · Template 02 parallel-execution context pointer (S-16) ·
  sibling_deliverable_ids[] manifest field.
- **Phase 5 — should-ship tail (14 items).** Pseudo-token scanner
  backtick + fence exemption (M-8, 3rd-recurrence fix) ·
  verify-shellcheck.sh in conformance suite (S-20) · yq →
  python3 + pyyaml rewrite (S-21) · verify-version-bump.sh + §
  Release discipline (S-22) · scope-lock gate split + grep-code-only.sh
  (S-11) · smoke-check re-baseline checkbox (S-12) · `pytest
  --cache-clear` in loader-swap (S-13) · framework-default evidence
  caps (S-14) · 7-subsection learnings in Template 08 (S-19) ·
  verify-gate-commands.sh (S-3) · scope.allowed_path_patterns glob
  (S-4) · rule-reachability audit (S-5) · Template 06 author-direct
  variant + consolidation_mode (S-7) · skip-failing-activation clause
  (S-9).
- **Phase 6 — nice-to-have (0 shipped; 6 deferred to v1.3.1).**
  Fast-path blocker-count-parity clarification · Template 03
  Agreement-check section · Template 04 revision_history structure ·
  line-budget-advisory mode · verify-fix-anchors.sh ·
  verify-build-plan-completeness.sh.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields (`fallback_models[]`,
`reviewer_family_substitutes[]`, `writes_files_non_interactively`,
`self_review_caveats[]`, `sibling_deliverable_ids[]`,
`consolidation_mode`, `scope.allowed_path_patterns[]`) are additive +
optional — v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 manifest contracts
preserved. Schema `manifest_version` enum widened to include
`"1.3.0"`. v1.0.0 walkthrough byte-unchanged. Conformance suite 11/11
green throughout the build.

**Post-remediation arc (2026-04-17 through 2026-04-19).** The review-cycle surfaced a provider-impersonation incident documented at `docs/proposals/2026-04-18_model-integrity-proposal.md`. Three remediation passes landed on `frameworks/llm-dev-v1.3`:

- **Phase 1 (R-1..R-10, 2026-04-18):** P14 model-selection exclusion principle + hardened dispatch wrapper (`scripts/dispatch-family-review.sh` with `--model auto` delegation), cross-provider literal rejection, `verify-family-dispatch.sh` FAIL on cross-provider pins, quarantined-artifact warnings, token + handoff sweep, playbook doctrine, R-7 check-handoff Check C (P14 WARN at authoring time), `--cli-binary` production rejection, R-9 auditable selection evidence, R-10 independent verification gate.
- **Phase 2 (R-14, R-14.1..R-14.6, 2026-04-18/19):** Replacement cross-provider reviews through the hardened wrapper — real Codex adversarial (direct-run), real Gemini peer/alignment/adversarial/consolidator (static-inspection cap). R-15 blind-review disclosures applied as orchestrator overlay on every replacement artifact. R-16 / R-17 wrapper/verifier hardening surfaced during dogfooding.
- **Phase 3 fix-pass (R-18..R-26, 2026-04-19):** Doctrine narrowings (R-18 provider-authentication + R-19 wrapper-result ownership — both close cross-family preserved blockers CX-B1 ≡ ADV-01 and CX-B2 ≡ ADV-03 at v1.3 scope, with R-27 / R-28 / R-29 deferring mechanical closure to v1.3.1) + documentation / schema / script improvements (R-20..R-26).
- **Phase 4.1 symmetric 3-lens Codex closure (R-14.7..R-14.9, 2026-04-19):** First in-flight application of the signal-density lens-scaling doctrine (authorized 2026-04-19 for v1.4 framework scope; applied to v1.3 Phase 4). Added Codex peer lens (#47) + Codex alignment lens (#48) as separate CLI sessions, re-authored Codex family consolidator v2 over N=3 lenses (#49) with v2-suffix supersession because the verifier does not yet recognize a `supersedes:` schema field. Re-verified as 9/9 PASS under `verify-family-dispatch.sh --require-complete`.
- **Phase 4.1 mini fix-pass (R-32..R-37, 2026-04-19):** The symmetric 3-lens closure surfaced a preserved cross-lens blocker (CODEX-PEER-B1 + CA-SF-1) in P14 doctrine itself — the framework text claimed wrapper probes / halts on unknown model, but the v1.3 implementation delegates to CLI defaults. R-32 (#50) narrows the doctrine to match implementation reality (same class as R-18 / R-19). R-33 (#51) is this CHANGELOG + ROADMAP post-remediation subsection. R-34..R-37 (#52..#55) close the should-fix / minor findings.

**Deferred (v1.3.1 / v1.4).**

| # | R-item | Target | Summary |
|---|--------|--------|---------|
| #26 | R-11 | v1.3.1 | Audit authorship prohibition (Claude excluded from model-provenance audit). |
| #27 | R-12 | v1.3.1 | Model-provenance audit matrix per deliverable (Codex / Gemini authored). |
| #28 | R-13 | Delivered v1.13.0 (structural) | Blind Review Protocols — prevent reasoning laundering. Structural isolation shipped (`verify-blind-review.sh` + typed `prompt_inputs[]`); semantic re-expression of laundered reasoning remains an open residual (cryptographic content attestation). |
| #33 | R-27 | v1.3.1 | Mechanical provider-authentication beyond realpath basename. |
| #34 | R-28 | Deferred (§P9; design ready) | Tamper-evident provenance on dispatch-result yaml. Design residuals resolved in `docs/r28-r29-signed-provenance-design.md` (canonical-serialization byte spec + vectors, nonce/replay registry, crypto-dep decision, CI prerequisite, migration); no crypto ships — §P9 deferral stands, implementation contingent on maintainer authorization + a CI dispatch pipeline. |
| #35 | R-29 | Deferred (§P9; design ready) | Cryptographic proof of wrapper execution. Bundled with R-28 in `docs/r28-r29-signed-provenance-design.md` (HMAC local tier / ed25519 CI tier). Deferred pending §P9 authorization + CI. |
| #36 | R-30 | Delivered v1.13.0 (R30-A..D) | Mechanical consumers for declarative-only v1.3 schema fields: scope.allowed_path_patterns (verify-changed-path-scope.sh), writes_files_non_interactively + consolidation_mode + sibling_deliverable_ids (verify-family-dispatch.sh / verify-p3.sh / check-handoff.sh). |
| #37 | R-31 | Delivered v1.7.0 (F34) | Full mechanical author-family ≠ reviewer-family enforcement via explicit dispatch identity split; supersedes the R-25 B8.5 tactical proxy for v1.7.0+ intents. |

**Exit criteria met.** Full 3-family review board (Claude + Codex +
Gemini) per minor-release policy, now also under the signal-density
lens-scaling doctrine's symmetric coverage (Claude 3-lens +
consolidator; Codex 3-lens + consolidator v2; Gemini 3-lens +
consolidator) — Codex v2 supersedes the historical N=1 orchestrator-
consolidated artifact. `verify-family-dispatch.sh --require-complete`:
PASS 9/9 at Phase 4.1 close, 10/10 at Phase 4.2 close, **11/11 at
Phase 4.3 close**. Canonical cross-family **Approve** at
`frameworks/llm-dev-v1/review-board/v1.3.0-spec-verdict.md` (Codex-
authored via hardened wrapper). Gemini reviewer-of-reviewer **Concur**
at `frameworks/llm-dev-v1/review-board/v1.3.0-gemini-audit.md`. Merged
via PR #56 at `23d1122`. CHANGELOG stamped; session archived
via `ontos log -e "v1-3-0-release"`.

---

## v1.3.1 — Model-integrity mechanical closures

**Trigger.** v1.3.0 merged; doctrine-narrowed residuals from
Phase 3/4 fix-passes need mechanical closure before v1.4 work
depends on provenance-authenticated dispatch.

**Scope (5 items, all issue-tracked).**

| # | R-item | Summary |
|---|--------|---------|
| #26 | R-11 | Audit authorship prohibition (Claude excluded from model-provenance audit). |
| #27 | R-12 | Model-provenance audit matrix per deliverable (Codex / Gemini authored). |
| #33 | R-27 | Mechanical provider-authentication beyond realpath basename (closes CX-B1 / ADV-01 mechanically). |
| #34 | R-28 | Tamper-evident provenance on `dispatch-result.yaml` (closes CX-B2 mechanically). |
| #35 | R-29 | Cryptographic proof of wrapper execution (closes ADV-03 mechanically). |

**Shape.** Patch release. 2-family review pattern (Claude + Codex)
per prior v1.1.1 precedent since this is closure work, not new
doctrine.

**Blocks.** v1.4 scoping assumes R-27/R-28/R-29 mechanical
closures land first — otherwise v1.4's review board would still
run under v1.3-era consistency-verified / not-authenticated
doctrine.

---

## v1.4.0 — Released 2026-04-23

**Status.** Released via PR #65 (merge `5d76e0f`). Second evidence-
driven v1.x release; **first** whose evidence base is a **single
consolidated Phase-2 aggregate retro**
(`docs/retros/phase-2-build-retro.md`, merge `e97873c`, post-sync
`9610fc8`) rather than a multi-source cross-project merge. Full
3-family review board (Claude + Codex + Gemini) per minor-release
policy.

**Scope shipped.** 20 items across 7 build phases (per
`frameworks/llm-dev-v1/docs/v1.4-build-plan.md`; Phase 3 closed
under canonical mini-board with 5 rounds to Approve + explicit
Path C defer for MB-R3-02):

- **Phase 1 — dispatch-infrastructure cluster (2 items).** M8
  `--artifact-root` / `--deliverable-mode` wrapper flag +
  intent `artifact_root:` field (closes pre-existing baseline
  FAIL + unlocks attestation-preserving deliverable reviews) ·
  M5 gemini 429 fallback-chain automation (bounded 2-attempt
  retry + explicit `fallback_attempts[]` provenance in
  dispatch-result.yaml).
- **Phase 2 — schema extensions M9 core 3 (3 items).** `watch_item:`
  top-level optional string · `advisory_sidecars:` top-level optional
  array (with hard non-cardinality rule) · `scope.composition_targets:`
  array distinct from `scope.allowed_paths`. All declarative in Phase
  2; mechanical consumers land in Phase 3 / Phase 6.
- **Phase 3 — escalation cluster shipped as coupled unit (4
  items).** M3 watch-item re-attestation consumer (Template 06 section
  + D.6 gate row + framework.md P15) · M2 D.3.1 scope-refinement lane
  + Template 20 + Template 23 disjoint-lens reviewer · M4 three-class
  D8-publication-gap taxonomy (D.3.1 / downstream-compose T21 / D8.1
  mini-escalation T22) · M1 advisory-adversarial escalation-only
  promotion paired with S5 Template 06 advisory stress-test columns
  (frozen 4-column shape) + framework.md P16 with four-OR entry
  criteria. **Canonical mini-board** ran 5 rounds to Approve (r1→r5;
  14 fix-commits F1–F14); trail preserved at
  `review-board/v1.4-phase-3-checkpoint/`. MB-R3-02 (declarative
  enforcement gameable) deferred under user Path C directive to v1.4.1
  (SC-1.4.1-01, not silent omission).
- **Phase 4 — author-discipline cluster (3 items).** M6 direct-read
  discipline (Template 01 preflight + playbook § Phase A — Direct-read
  discipline with `cites:` block) · M7 Phase C anchors-at-first-commit
  (playbook § Phase C — Anchors-at-first-commit + Template 13 anchor-
  coverage gate + D.6 friction metric) · M10 two-phase commit pattern
  (framework.md P17 + new atom doc
  `docs/atom/two-phase-commit-lifecycle-pattern.md` citing D12 reference
  implementation + D11 sentinel-ULID variant).
- **Phase 5 — should-ship first quartet (4 items).** S4 Template 14
  fix-author report 5-section freeze · S5 Template 06 advisory stress-
  test column freeze (documentation stamp over M1 columns) · S8
  Phase A anchor-to-file frozen at B.3 Approve + new opt-in
  `anchor_parity_strict:` field + verify-p3 cross-check · S13 token
  catalog extensions (3 new optional tokens under Category 4 Tooling,
  orchestrator-only).
- **Phase 6 — verify gates (3 items — retro §9 guard-rail mechanical
  closures).** `verify-watch-item.sh` (#10) · `verify-self-review-
  caveat.sh` (#14) · `verify-advisory-stress-test.sh` (#16, Part A
  consolidator section + canonical 4-column header + Part B sidecar
  non-cardinality structural collision assertion). All wired into
  `verify-all.sh`.
- **Phase 7 — release (1 item).** Cross-family release review board
  dogfooding Phase 1 M8 via explicit `--artifact-root` · Codex-
  authored canonical verdict + Gemini reviewer-of-reviewer audit ·
  CHANGELOG + ROADMAP + schema enum widen to `"1.4.0"`.

**Non-goals held.** No breaking schema changes, no schema renames,
no token removals. New schema fields are additive + optional —
v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 / v1.3.0 manifest contracts
preserved. Schema `manifest_version` enum widened to include
`"1.4.0"`. v1.0.0 walkthrough byte-unchanged. Conformance suite
green throughout the build (15 bash checks + 12 pure-Python
fixtures at Phase 6 close).

**Known limits + v1.4.1 closure commitments.** Phase 3 mini-board
surfaced three deferrable items captured at
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`:

| ID | Known limit | v1.4.1 status |
|---|---|---|
| **SC-1.4.1-01** | MB-R3-02 — D.3.1 injection-readiness declarative-only in v1.4 | **Committed** — 5-step `verify-p3.sh` extension (existence + frontmatter + body structural + family-distinctness + orchestrator-attestation reconciliation) |
| **SC-1.4.1-02** | SF-R3-02 — Template 22 privacy-signal residuals (3 specific gaps) | **Candidate** — manifest-level declarative extensions; may defer to v1.5 |
| **SC-1.4.1-03** | M1-GATE-ENFORCEMENT — advisory-sidecar four-OR entry gate declarative-only | **Candidate** — schema `advisory_sidecars[].justification` enum + cross-check; may defer to v1.5 |

Adopters who opt into Template 20 / Template 23 / Template 15 chain in
v1.4 MUST understand the declarative-window exposure (hollow artifact
+ self-certified orchestrator booleans can bypass the structural
check) and plan their own process-discipline backstop until v1.4.1
lands.

**Deferred (v1.4.1 / v1.5).** Per aggregate retro §10 + build plan
§Explicit deferrals:

| Category | Items | Target |
|---|---|---|
| Should-ship (aggregate retro §6) | S1, S2, S3, S6, S7, S9, S10, S11, S12 — 9 items | v1.4.1 patch or later |
| Sub-M9 optional schema fields | `non_defect_classifications` / `carry_forward_deferrals` / `closes_blockers_by_round` / `post_round_refinements` / `clarification_artifacts` (5 fields) | v1.4.1 or later |
| Watchlist (aggregate retro §7) | W.1–W.4 | watchlist |
| Pre-tracked v1.4 minor-queue | #28 (R-13 Blind Review Protocols) / #36 (R-30 mechanical consumers) | Delivered v1.13.0 (R-30 fully; R-13 structural — semantic residual open) |
| v1.3-retro open items | items 1, 2, 4, 5, 8, 9, 10 | v1.4.1 / v1.5 |
| v1.3.1 residuals | CX-B1 / CX-B2 / ADV-01 / ADV-03 (#33–#35) | v1.3.1 patch (out of v1.4 regardless) |

**Exit criteria (post-merge stamp workflow).** Full 3-family release
review board (Claude peer + Codex alignment + Gemini adversarial)
per minor-release policy via the new M8 `--artifact-root` dogfood.

- **Wave 1 lens verdicts (pre fix-pass r1):** Claude peer
  Approve-with-fixes (2 blockers) + Codex alignment Needs-fixes (2
  blockers, 1 cross-lens convergent with Claude B1) + Gemini
  adversarial Needs-fixes (r1 cap-violation; re-dispatched r2 under
  R-17 backtick convention per SC-1.4.1-06).
- **Phase 7.3 fix-pass r1:** closed both cross-lens B1 (verify-all
  red from Gemini r1 status=failed — re-dispatch closes) + Claude
  B2 (atom-doc moved to bundle-internal `docs/atom/` +
  PROVENANCE.md normative list extended) + Codex B2 (this ROADMAP
  section rewritten) + minor text fixes (trail counts; citation
  drifts; build-plan reconciliation note) + 5 new v1.4.1 scope
  candidates surfaced cross-lens (SC-1.4.1-04 / SC-1.4.1-05 /
  SC-1.4.1-06 / SC-1.4.1-07 / SC-1.4.1-08). Per-finding response
  doc at
  `frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict-response.md`.
- **Wave 2 canonical verdict:** Codex-authored at
  `frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md`
  (Codex is not author-family for framework release — framework
  author is Claude-orchestrator; Codex eligible for canonical per
  v1.3.0 precedent). Dispatched post-fix-pass r1.
- **Wave 3 reviewer-of-reviewer audit:** Gemini-authored at
  `frameworks/llm-dev-v1/review-board/v1.4.0-gemini-audit.md`.
  Dispatched post-canonical. Non-canonical-author external family
  (Claude excluded as orchestrator; Codex excluded as canonical
  author). Emits Concur (merge authorized) or Dissent (return to
  fix-pass).
- **Merge gate (SATISFIED 2026-04-23):** canonical Approve + audit
  Concur + `verify-all.sh` green. Merged via new PR #65 at merge
  commit `5d76e0f` (2026-04-24T05:29:59Z). CHANGELOG + ROADMAP
  stamped below with actual PR # + merge SHA. Retro
  `docs/retros/v1.4-build-retro.md` closed with 7-subsection
  framework-learnings. Ontos archive at
  `docs/logs/2026-04-23_v1-4-0-release.md` via
  `ontos log -e "v1-4-0-release"`.

**Post-merge workflow.** CHANGELOG line 6 + ROADMAP stamps updated
post-merge in a narrow stamp commit on `main` (framework.md §
Release discipline convention).

---

## v1.4.1 — Released 2026-04-28

**Status.** Released via PR #69 as the post-`v1.4.0` patch-line
closeout. This section records the patch-line framework maintenance
state; it does not start `v1.5`, reopen Johnny-OS product work, or add
new framework implementation scope.

**Scope shipped.**

- **Framework-integrity-remediation** (`f3f9265`): canonical lifecycle
  mode labels, P18 lifecycle-backing integrity, Template 08/09
  backing-artifact requirements, `verify-lifecycle-claim.sh`,
  lifecycle-claim regression fixtures, and additive schema enum
  `"1.4.1"`. D.6 r2 gate PASSED with `verify-all.sh` green.
- **Gemini wrapper maintenance / PR #68** (`8cdc298`, metadata sync
  `6ab9334`): Gemini stdout-canonical artifacts, recovered-vs-failed
  429 classification, bounded same-family fallback provenance,
  advisory-only supersession verification, role/lens mismatch rejection,
  prompt-label hygiene, W1 monitoring guidance, and clean-boundary
  continuation doctrine. D.6 final approval PASSED, PR #68 merge archive
  committed, and PR #69 restores the dedicated Phase E retro at
  `docs/retros/gemini-wrapper-maintenance-retro.md`.
- **Release-surface closeout:** README status, CHANGELOG entry, ROADMAP
  section, PROVENANCE classification, and Gemini lifecycle statuses now
  agree on the `v1.4.1` patch-line state.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals, no `v1.5` feature planning, no FSM/Ontos implementation
work, and no Johnny-OS product resumption. The schema enum was already
widened by framework-integrity-remediation; this closeout does not
introduce a new `v1.4.2` stamp.

**Exit criteria met.** The closeout branch passed
`bash frameworks/llm-dev-v1/scripts/verify-all.sh`,
`bash frameworks/llm-dev-v1/scripts/verify-d6-gate.sh
docs/.project-internal/reviews/gemini-wrapper-maintenance-final-approval.md`,
`bash frameworks/llm-dev-v1/scripts/verify-lifecycle-claim.sh --retro
docs/retros/gemini-wrapper-maintenance-retro.md`, `git diff --check`,
and Ontos map sync.

---

## v1.5 — Spinoff prep + extraction

**Trigger.** v1.4 ships; framework bundle is self-consistent
enough to audit for boundary cleanliness and extract as a
standalone repo.

**Scope (6 prep items + post-merge execution tasks).**

### Cluster A — Spinoff preparation (6 items, v1.5 must-ship)

- Boundary audit of the framework bundle for cross-references
  to paths/files/concepts outside the framework subdirectory
  (host-project deliverable names, adopter-specific examples
  used as if normative).
- Standalone README rewrite for a reader landing cold on the
  extracted GitHub repo.
- LICENSE + CONTRIBUTING.md audit/add.
- `ADOPTERS.md` migration doc — version-pinning (tags, not SHAs),
  compatibility guarantee, friction-return pattern, current
  adopter list + pin points.
- Post-spinoff git-tag convention in ROADMAP — every minor/patch
  gets a tag after extraction; retroactive tag plan v1.0.0 through
  v1.5.0 at extraction time.
- Subtree-safety discipline during v1.5 dev — clearly-named
  commits for any file renames crossing the framework boundary,
  so `git subtree split` handles them cleanly.

### Cluster B — Post-v1.5-merge extraction (separate work)

Executed after v1.5 merges; tracked here for planning:

- `git subtree split` / `git filter-repo` extraction with
  preserved history.
- Create standalone `vibing-fsm` GitHub repo.
- Retroactive tag cut (v1.0.0 through v1.5.0) at corresponding
  extracted-history commits.
- Standalone CI workflow in the new repo.
- Adopter migration PRs — each adopter repoints from the in-tree
  framework bundle path → the standalone repo at the tagged
  release, and deletes its local copy where applicable.
- Framework-related issue migration/closure across trackers.
- Folder rename/deletion in host projects post-adopter-migration.

### Review board

Full Agent Teams-enhanced board per v1.4 pattern (see v1.4 spec
authoring process). Peer + alignment carry most signal for
extraction-prep work (doc-heavy, boundary-sensitive); adversarial
has less surface to attack.

---

## v1.x — Continuous improvements

**Trigger.** Per-deliverable retrospectives.

**Shape.** Each real deliverable produces a retrospective that may
recommend framework updates. Patch-size changes (typo fixes, clarifications,
new halt-catalog entries) ship as `v1.0.1`, `v1.0.2`, … Feature-size changes
that don't break contracts ship as `v1.2.0`, `v1.3.0`, …

**Likely candidates discovered during v1 authoring but deferred:**

- A token-fill validator script (independent of the full generator).
- A lightweight tracker schema example (currently column-named only).
- Per-language scope-lock patterns (Python / TS / Go) as appendices to
  `framework.md`, not as templates.
- Pattern library for common deliverable shapes: new module, schema
  migration, API endpoint, library-wide refactor.

**Caps.** Stop at `v1.9.x` by default. If we approach `v1.10`, something is
wrong — either a breaking change is overdue (→ v2) or we're over-elaborating v1.
Named exceptions must follow `framework.md` Release discipline cap-amendment
policy.

---

## v1.10.0 — Antigravity CLI Migration (PR #39, merge `a6f206b`)

**Status.** Cap amendment for one named workstream:
`v1.10.0-antigravity-cli-migration-proposal`. This entry was restamped from
`TBD` to PR #39's merge SHA in a separate post-merge commit. That restamping
commit is mechanical-only and may not carry verifier, schema, template, token,
script, or payload changes. The amendment does not authorize unrelated v1.10.x
work.

**Trigger.** Google now positions Antigravity CLI (`agy`) as the preferred
Google-family terminal substrate and encourages Gemini CLI users to migrate.

**Scope.** Add guarded AGY execution for Gemini-family dispatch while preserving
`family: gemini`, `execution_provider: gemini`, provider equivalence class
`google`, and `execution_cli: agy`. Gemini CLI remains the legacy fallback until
the AGY guard fixtures pass.

**Deliverables.**

- AGY probe/token support with a Gemini CLI kill switch.
- AGY-capable dispatch wrapper with synchronous `--sandbox --print` guards.
- Template 02, verifier, manifest-schema, and fixture updates for the narrow
  `gemini` via `agy` substrate exception.
- Runtime overlay target for Antigravity plugins with `evidence_role: none`.

**Non-scope.** No `gemini` family rename, Gemini CLI removal, strict-P3
cardinality change, AGY background-task receipts, or API-backed Google dispatch
substrate.

**Deferred candidates.** Issues #26 and #27 are not included in this cap
amendment; they require separate release planning before entering any v1.10.x
slice.

### Slice 2 — Dispatch / verifier substrate (in progress)

**Status.** Implementation landed on `codex/v1-10-0-agy-dispatch-verifier`
off `main @ 559b6da` (PR #43 merge). Merge SHA: `TBD` (this entry will
be restamped from `TBD` to the Slice 2 PR's merge SHA in a separate
post-merge mechanical-only commit per
[`framework.md` lines 1107-1120](framework.md:1107)). Provider-limited
fallback complete; strict-P3 not certified (single-Claude session has
only two distinct non-author review families available — codex and
gemini); maintainer release actions deferred.

**Scope.** Wire explicit AGY (`--expected-cli agy` under
`--family gemini`) into [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
and the narrow `is_gemini_via_agy_substrate` exception into
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh).
Ship nine Slice-2 fixtures (F3 / F4 / F5 / F6 / F8b / F10 / F11 / F12 / F17).
[Template 02](templates/02-phase-dispatch-handoff.md) documents the
operator contract, the AGY result-field shape, the DC-19 canonical-
stdout-path rule, and the G-scope-1.5 verifier exception note.

**DC-19 closure.** Resolved in this slice. The wrapper computes
`raw_stdout_normalized_path` + `raw_stdout_normalized_sha256` when
F35/F36 normalization changes content; receipts retain both raw and
normalized paths. The verdict-shape gate reads the normalized path
when present, otherwise the raw path. Receipt and artifact hashes
bind the wrapper-written artifact produced from the canonical
content; raw AGY vs raw Gemini CLI byte-equivalence is NOT required.
Documented in F12 and Template 02.

**G-scope-1.5 successor invariant.** G-scope-1 is retired for v1.10.0.
G-scope-1.5 is its successor: future `verify-family-dispatch.sh` edits
must cite a named substrate exception schema and fixture matrix. The
ALLOW_RE widening to include `agy` serves the
`is_gemini_via_agy_substrate` predicate, which is covered by the F8a
(schema-side, Slice 1) + F8b (verifier-side, Slice 2) fixture pair.

**Hard invariants preserved.** No `family: agy`. No
`cli_capability_matrix.agy`. AGY + Gemini-CLI count as a single
google/gemini provider slot (F7, unchanged). Gemini CLI not removed.
Gemini-default behavior preserved — AGY is opt-in only when intent
declares `expected_cli: agy` and operator passes `--expected-cli agy`.
The default flip remains Slice 4.

### Slice 3 — Runtime overlay (in progress)

**Status.** Implementation landed on `codex/v1-10-0-agy-runtime-overlay`
off `main @ 5baa94b` (PR #44 merge). Merge SHA: `TBD` (this entry will
be restamped from `TBD` to the Slice 3 PR's merge SHA in a separate
post-merge mechanical-only commit per
[`framework.md` lines 1107-1120](framework.md:1107)). Provider-limited
fallback complete; strict-P3 not certified (single-Claude session has
only two distinct non-author review families available — codex and
gemini; AGY counts as a gemini substrate); maintainer release actions
deferred.

**Scope.** Add the Antigravity (`agy`) target to the Output B runtime
overlay generator
([`scripts/generate-overlays.sh`](scripts/generate-overlays.sh)) and the
adopter wrapper ([`scripts/llm-dev`](scripts/llm-dev)). Generated AGY
package places `plugin.json` at the package root (matching AGY's
`plugin install` discovery contract) and stamps `evidence_role: none`,
`strict_p3_evidence: false`,
`rendered_prompts_required_for_evidence: true`, and
`hook_output_policy: gate-run-artifact-only`. Ship F15 fixture and
extend [`examples/runtime-overlay-fixture.py`](examples/runtime-overlay-fixture.py)
to cover the positive case, `--target all` (now four targets), wrapper
delegation, four override-attack refusal cases, and the safe-inventory
recording path. Update [`docs/runtime-overlay-architecture.md`](docs/runtime-overlay-architecture.md)
sections 2 / 4 / 7 / 11 to document the AGY target additively.

**AGY package shape.** `<out>/overlays/agy/{plugin.json,
overlay-metadata.yaml, references/, scripts/, skills/}`. `plugin.json`
lives at the package root (not nested under `.agy-plugin/`). When AGY
1.0.2 is locally available, `agy plugin validate <out>/overlays/agy`
reports `[ok]` with 5 skills processed.

**Override-attack refusal.** New `--agy-import-manifest <path>` arg
threads an AGY imported-plugin inventory through the generator's
`validate_agy_imports()` validator. The validator hard-fails (exit 64)
**BEFORE** any overlay file is written when an inventory tries to
override framework-owned evidence fields (`prompt_sha256`,
`evidence_role`, `lifecycle_receipt`, etc.), inject strict-P3 status
language, traverse paths (`../`), or hijack framework path prefixes
(`framework.md`, `templates/`, `manifest/`, `tokens.md`, `playbook.md`),
or include secret keys (`account_id`, `email`, `refresh_token`,
`access_token`, `api_key`, `client_secret`). Refusal stderr matches
`generate-overlays: refused agy import override at <jq-path>: <reason>`.
F15 documents the four required attack classes; the runtime-overlay
fixture asserts the exit code + stderr token + absence of any
`<out>/overlays/` directory after refusal.

**Plugin-import boundary.** `overlays/agy/references/import-inventory.md`
documents the allowed inventory fields (`plugin_name`, `plugin_version`,
`source_runtime`, `import_source`, `observed_at_utc`) and the forbidden
keys / patterns. Safe inventories pass and get recorded as
`overlays/agy/references/import-inventory.recorded.json` with
`evidence_role: none`. Antigravity plugins, plugin imports, skill
activation, and hook output are **never** lifecycle evidence.

**Hard invariants preserved.** No `family: agy`. No dispatch / verifier
/ default-resolution / schema / token / Template-02 / `verify-all.sh`
edits (G-scope-3 attests zero `git diff` on the forbidden surfaces).
AGY + Gemini-CLI count as a single google/gemini provider slot. Lifecycle
receipt schema unchanged. Strict-P3 lifecycle verification behavior
unchanged. The default flip remains Slice 4.

### Slice 4 — Default flip & readiness (BLOCKED — readiness audit landed; flip deferred)

**Status.** Implementation landed on `codex/v1-10-0-agy-default-flip`
off `main @ c8718e1` (PR #45 merge). Merge SHA: `TBD` (this entry will
be restamped from `TBD` to the Slice 4 PR's merge SHA in a separate
post-merge mechanical-only commit per
[`framework.md` lines 1107-1120](framework.md:1107)). **Default flip
NOT performed.** Provider-limited fallback complete under the
readiness-audit framing; strict-P3 not certified; maintainer release
actions deferred. The actual flip is deferred to a follow-up slice
that closes Finding F-FALLBACK (see below).

**Outcome (BLOCKED).** PR #46 review identified Finding **F-FALLBACK**:
the documented `healthy AGY -> legacy Gemini CLI` fallback chain
cannot be honestly expressed for a single `expected_cli: agy` intent
under the current exact `intent.expected_cli` ↔ derived
`expected_cli` cross-check at
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
~line 1153. The reviewer's reproduction (no `agy` on PATH, healthy
stub `gemini`, `intent.expected_cli=agy`) returns exit 1 with
`dispatch-family-review: intent cross-check failed`. Closing the gap
requires either a new intent field/value or softened verifier
semantics on the agy↔gemini axis — both forbidden Slice 4 surfaces
(`scripts/verify-family-dispatch.sh`, manifest schema, example
manifests). Per orchestrator-prompt §8 stop-condition "the
implementation needs `verify-family-dispatch.sh` schema changes",
the slice reverts the resolution-code changes and ships as a
readiness audit + structural blocker recording.

**Surfaces touched (final state on `main` after the slice).**

- [`scripts/cli-probe.sh`](scripts/cli-probe.sh) and
  [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
  are functionally identical to Slice 1/2/3. Each carries a small
  "Slice 4 status: BLOCKED" comment pointing operators at the
  direct-probes ledger so the design gap is discoverable.
- [`templates/02-phase-dispatch-handoff.md`](templates/02-phase-dispatch-handoff.md)
  carries a new "Gemini-via-AGY default flip (Slice 4 of v1.10.0) —
  BLOCKED" subsection documenting the structural blocker and the
  current Slice 1/2/3 behavior preserved.
- [`tokens.md`](tokens.md) `<CLI_GEMINI?>` is reverted to pre-flip
  wording; `<CLI_AGY?>` description notes the BLOCKED status.
- [F14-agy-kill-switch.yaml](examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)
  records `slice_4_post_flip_capture_status: not-applicable-flip-blocked`;
  the post-flip capture file under `captures/` was removed (no
  post-flip code path exists after the revert); Slice 1 top-level
  provenance is preserved verbatim — AGY fixture-provenance loop
  still passes for F14.
- Lifecycle artifacts (manifest, tracker, direct-probes ledger,
  three D.2 stubs, D.3, D.5, D.6, retro, Phase E log) are all
  present and authored under the BLOCKED outcome framing.

**Readiness ledger.** The slice captured live AGY substrate readiness
evidence in
[`review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`](review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md)
with `evidence_role: provenance-only` and
`strict_p3_evidence: false`. Live probes: `agy --version` → `1.0.2`;
`agy --help` advertises `--print` / `--print-timeout` / `--sandbox` /
`--dangerously-skip-permissions`; `bash scripts/cli-probe.sh` (both
readings); **gating** live verdict-shape dispatch via
`agy --sandbox --print --print-timeout 60s` PASSED — stdout sha256
`ff0008dc…`. F-FALLBACK is unrelated to AGY's runtime behavior; this
evidence remains useful as the baseline for the follow-up slice that
closes F-FALLBACK and lands the actual flip. Structural limitations
also recorded: F-AUTH (AGY 1.0.x ships no `auth` subcommand;
credential class unobservable) and F-TRAILING (AGY echoes
`--print-timeout` as a trailing stdout line; cosmetic).

**Minimum AGY version policy.** Observed `1.0.2`; expected version
regex branch `^[0-9]+[.][0-9]+[.][0-9]+`; minimum probed/supported
`1.0.2`; known unsafe behavior — AGY 1.0.x emits timeout-shaped stdout
while exiting 0 (F5 hard-fail load-bearing); older versions unprobed.

**Hard invariants preserved.** No `family: agy`. No
`cli_capability_matrix.agy`. Gemini CLI continues to be the
Google-family default on `main`. AGY + Gemini CLI continue to count as
one google/gemini provider slot. No edits to
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh),
[`scripts/generate-overlays.sh`](scripts/generate-overlays.sh),
[`scripts/llm-dev`](scripts/llm-dev),
[`docs/runtime-overlay-architecture.md`](docs/runtime-overlay-architecture.md),
the manifest schema, example manifests, or the
[`scripts/verify-all.sh`](scripts/verify-all.sh) AGY fixture-provenance
loop registration (forbidden-surface diff vs `main` is empty). Plugin
install / import / skill activation / hook output continue to be
non-evidence. Runtime overlay evidence stays `evidence_role: none`.

**Required follow-up before the flip can land.** A separate slice
must pick one of three F-FALLBACK remediations (new intent
field/value; softened verifier semantics on the agy↔gemini axis; or
operator-side dual-intent + M5-style fallback chains), run it through
its own architecture + spec + implementation lifecycle, then land the
actual flip + post-flip F14 re-execution per Architecture §10 under
that follow-up's name. See
[the retro § 5 + § 7](docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md)
for the three design options.

**Superseded by Slice 5 (`v1-10-0-antigravity-cli-migration-fallback-contract`).**
See the next entry — Slice 5 picked option 1 (new intent field) and
closed F-FALLBACK + landed the default flip under the narrow AGY →
Gemini intent fallback contract documented in
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md).

### Slice 5 — Fallback contract + default flip landed (F-FALLBACK CLOSED)

**Status.** Implementation landed on `codex/v1-10-0-agy-fallback-contract`
off `main @ 475248c` (PR #46 Slice 4 merge). Merge SHA: `765d3c4` (this
entry will be restamped from `TBD` to the Slice 5 PR's merge SHA in a
separate post-merge mechanical-only commit per
[`framework.md` lines 1107-1120](framework.md:1107)). **Default flip
PERFORMED under the new contract.** Provider-limited fallback complete;
strict-P3 not certified (single Claude session, 2 non-author families);
maintainer release actions deferred. Closing slice of the v1.10.0 cap
amendment.

**Contract (new).** Optional dispatch-intent block
`execution_cli_fallback: {allowed, allowed_clis: [gemini],
allowed_reason_codes: [...]}` authorizes the wrapper to fall back from
AGY to Gemini CLI on enumerated AGY health failures. The result records
five new fields (`preferred_execution_cli`, `fallback_from_execution_cli`,
`fallback_policy_applied`, `fallback_reason_code`, `fallback_reason_detail`)
so the verifier can mechanically distinguish a policy-authorized
fallback from an undeclared mismatch. The contract is narrow:
`allowed_clis` is hard-restricted to `[gemini]`, the reason-code enum
is closed (`agy-missing`, `agy-flag-drift`, `agy-auth-unobservable`,
`agy-disabled`, `agy-unhealthy`), and absent policies preserve
pre-Slice-5 exact-check semantics bit-for-bit. See
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md)
for the full spec.

**Default flip.** Slice 5 is INTENT-DRIVEN. The wrapper consults
`intent.expected_cli` first: declaring `intent.expected_cli: agy`
selects the AGY substrate (the new adopter norm) without requiring
`--expected-cli agy` on the command line; declaring
`intent.expected_cli: gemini` (or omitting the field) keeps the
legacy Gemini-direct path. Pre-Slice-5 wrapper-maintenance tooling
and adopter intents continue to work bit-for-bit without change.
The kill switch (`LLM_DEV_AGY_DISABLE=1`) routes default Gemini-family
dispatch back to Gemini CLI with `fallback_reason_code: agy-disabled`
when intent policy permits it; otherwise halts `expected-cli-unavailable`
(F20 + F21 cover both paths). Operators can also pass explicit
`--expected-cli gemini` as a one-shot rollback; if that overrides an
AGY intent, the wrapper records override provenance and emits no
fallback fields.

**Surfaces touched.** Schema additive field
`execution_cli_fallback_supported` on the AGY substrate branch;
amendments to dispatch + capability-schema + architecture specs;
tokens.md BLOCKED-marker scrub; wrapper helper `switch_to_gemini_fallback`
+ AGY-failure halt sites + kill-switch handler + result-write
extension; verifier closed-enum guards + `parse_execution_cli_fallback_policy`
helper + conditional accept branch; cli-probe.sh BLOCKED-marker scrub;
template-02 Slice 5 subsection (replaces Slice 4 BLOCKED subsection);
8 new fixtures F18–F25 + F4/F14/F17 reframes + substrate runner
extension; full lifecycle artifacts (manifest, tracker, D.2×3 / D.3 /
D.5 / D.6 stubs, retro, Phase E log).

**Hard invariants preserved.** No `family: agy`. No
`cli_capability_matrix.agy`. Gemini CLI not removed. AGY + Gemini CLI
remain one google/gemini provider slot. No edits to forbidden
surfaces (`scripts/verify-all.sh`, `scripts/generate-overlays.sh`,
`scripts/llm-dev`, `docs/runtime-overlay-architecture.md`,
`framework.md`, proposal body). Active `model_restrictions` continue
to fail closed under fallback (snapshot keyed on intent's
`expected_cli`; F25 exercises the laundering guard).

**Deferred items.** Maintainer-deferred per the handoff Release
Policy (commit / tag / push / PR / merge / release / issue closure).
D.2 codex / D.3 / D.5 gemini reviews are honest stubs labeled
`provider_limited_fallback: true`. Issue #47 (post-merge
reconciliation feature request) remains out of scope. F-AUTH
re-probing deferred to when AGY 1.1.x ships a real `auth` subcommand.

**Workstream closure (2026-05-25).** Slice 5 is the closing slice of
the v1.10.0 cap amendment. The Slice 5 implementation PR ([PR #48](https://github.com/ohjonathan/llm-dev-framework/pull/48))
merged at `765d3c4`; the ROADMAP restamp PR ([PR #49](https://github.com/ohjonathan/llm-dev-framework/pull/49))
merged at `e834a05`. The release-docs PR
(`codex/v1-10-0-release-docs-and-publish`) carries the adopter-facing
README rewrite + the v1.10.0 upgrade guide and is the immediate
predecessor of the `v1.10.0` tag commit. The Antigravity CLI
Migration workstream is closed at v1.10.0; the next minor (v1.11.0+)
carries the F-AUTH closure work deferred to when AGY 1.1.x ships a
real `auth` subcommand.

**Out-of-scope for v1.10.0 publication.**
[PR #40](https://github.com/ohjonathan/llm-dev-framework/pull/40)
(`v1.10.1 R-27 per-family --version signature gate`) is retargeted to
the v1.10.1 patch line after v1.10.0 publication. The refreshed work
rebases the R-27 gate onto the AGY-aware codebase, updates
release-facing language to `v1.10.1`, and reruns the R-27
validation block before review resumes.

---

## v1.10.1 – v1.14.0 — Released interlude (2026-05-26 → 2026-06-22)

> **Backfill note (2026-07-09).** These nine releases shipped while roadmap
> writing was concentrated in `docs/v2/` planning documents; this consolidated
> section restores the per-release record. Full detail lives in
> [`CHANGELOG.md`](CHANGELOG.md) (each heading below matches a CHANGELOG
> section) — this file carries the one-paragraph "why" per release.

- **v1.10.1 — Open-Issue Remediation (2026-05-26).** Hard-fails zero-attempt
  provider-limited fallback (`orchestrator-self-grant`), moves AGY prompt
  bodies to stdin with receipt-recorded hashes, defaults new Gemini-family
  intents to `expected_cli: agy` (legacy override reason required), and lands
  the retargeted R-27 per-family `--version` signature gate. Closed #26/#27.
- **v1.10.2 — Redispatch Evidence Repair (2026-05-26).** Closes the redispatch
  evidence-overwrite risk (#61): per-execution `capture_id` paths, stderr
  hashes + supersession metadata, duplicate-active-row rejection, and
  `scripts/llm-dev repair-redispatch` for pre-fix histories.
- **v1.10.3 — Adopter Retro Hardening (2026-06-04).** Gemini wrapper H1
  parity, verdict-diagnostic tightening, GPT literal-pin authoring identity,
  `actual_executed_family` receipts, explicit `authorship.*`, and the
  `--allow-gated` / authoring-constraint / post-D.6-scope / handoff-base
  operator surfaces.
- **v1.11.0 — Adopter Retro Ergonomics (2026-06-10).** Closes the issue #64
  Phase E retro backlog (all seven items, additive): scoped cleanliness gates
  (`clean-tree-scoped.sh`), `llm-dev lint-artifact` F35 preflight with wrapper
  parity, and companion ergonomics.
- **v1.11.1 — Verifier Correctness, Release Integrity & Docs Truth
  (2026-06-13).** Closes the 2026-06-11 framework-review findings across three
  dogfooded slices: `set -euo pipefail` in the lifecycle/gate runners (closed
  a live false-pass), vendor-equivalence in `reviewer_family_substitutes`,
  strict-p3 named fail-closed diagnostics, release-integrity and
  `verify-live-docs` docs-truth gates. All tightenings version-gated
  ≥ 1.11.1.
- **v1.12.0 — Lib Consolidation (2026-06-13).** `scripts/_lib/` becomes the
  single source of truth (`provider_equivalence.py`, `semver.py`,
  `visible_text.py`) for logic previously copied across five verifiers —
  ending the copy-drift class the v1.11.1 board proved. Literal predicate
  tier byte-identical; NFKC-folded normalized tier ≥ 1.11.1.
- **v1.12.1 — Gemini CLI Cutoff Advisory (2026-06-19).** Documents Google's
  2026-06-18 consumer/free Gemini CLI serving cutoff; AGY becomes the normal
  Google-family path for new consumer/free work; non-failing
  `post-cutoff-legacy-gemini-warning` probe added.
- **v1.13.0 — Mechanical Consumers & Blind-Review Isolation (2026-06-19).**
  Closes #65/#66/#67 (design tier): R-30 mechanical consumers for the four
  declarative-only v1.3 fields, R-13 blind-review isolation, and the R-28/R-29
  signed-provenance **design** (#66 implementation stays maintainer-gated).
- **v1.14.0 — Model Routing, OpenCode & Route Profiles (2026-06-22).** The
  north-star routing tuple (`family` / `serving_provider` / `execution_cli` /
  `wire_protocol` / `evidence_trust_tier`; `family` stays the only strict-P3
  cardinality axis), route trust + redaction gates, OpenCode as an
  OpenAI-compatible advisory substrate, Neuralwatt-served Qwen/GLM dogfood,
  and the first non-first-party strict-P3 promotion path: named attestation
  profile `neuralwatt-opencode-glm-5-2-v1`. RPUX-1a lands
  `.llm-dev/routes.yaml` + `verify-route-profile.sh`; the v2 master proposal
  and route-planner proposal enter the tree.

---

## v2.0.0 — State layer, route planner & FSM-readiness

> **Scope redefined (2026-06-26).** v2.0.0 was originally scoped as a *manifest
> generator* (Python + Jinja2 emitting prompt suites — now deferred, see end of
> section). The actual v2, per [`docs/v2/v2-proposal.md`](docs/v2/v2-proposal.md), is
> the **state layer beneath v1's evidence layer**: it makes lifecycle state — where a
> run is, what tree a board covered, which framework version a slice is pinned to, and
> which route/connector resolved a dispatch — explicit, durable, and queryable instead
> of reconstructed each run. Slogan: *"v2 names the state; v1 already proved the
> evidence."*

**Planning home.** v2 proposals, trackers, prompts, and logs live under
[`docs/v2/`](docs/v2/): the master proposal
[`docs/v2/v2-proposal.md`](docs/v2/v2-proposal.md), the optimized build plan
[`docs/v2/trackers/v2-execution-plan.md`](docs/v2/trackers/v2-execution-plan.md), the
slice tracker [`docs/v2/trackers/implementation.md`](docs/v2/trackers/implementation.md),
and the route-planner backlog
[`docs/v2/trackers/route-planner.md`](docs/v2/trackers/route-planner.md).

**Three goals.** **G1** — connector + open-model breadth (route planner + capability
assessment); **G2** — resolve the open backlog (#86–#94, #66); **G3** — prepare for FSM
adoption (express the lifecycle as a workflow definition; no engine embedded). All v1
invariants are preserved verbatim (strict-P3 unchanged; `family` the sole cardinality
axis; capability scores never promote trust).

**Release status (v2.0.0 released 2026-07-05 — durable-state spine plus release batch: C1+C3+C4;
EH-14/EH-15-A/EH-15-B; V2-I96; S1-S5 frozen and consumed; Q6 ruled; Move 6 remains open).** Wave 0's five
state contracts are **board-certified**: the originally-codex-only W0-L1/L4/L2 boards
were re-adjudicated as a real ≥3-family board (codex + gemini-via-AGY + attested-GLM,
author excluded) on 2026-06-27 (PR #120); W0-L3 was Concur 3/3 at freeze. **Wave 1
merged to `main` via PR #118** (`e2e57e05`): the C1 SQLite run-state store with
runtime integrity gates, the C2 `coverage_complete` D.6 gate (#86), T7′ W0-L3
capability binding, RP-4 profile-hygiene, and point-fixes #90/#91/#92 + RP-1b + the
design-only #66 RFC. **Wave 2** (capability cache write-path + hygiene) **merged to `main`
2026-07-03**: RP-2 cache write-path (#144 `bff842f7`), RP-4 cache/run-state hygiene (#145
`32dd94eb`), I94 handoff template (#146 `0c40e0c0`), tracker (#147 `79701bb4`) — both strict
slices strict-P3 certified (machine status `strict_p3_review_complete`; codex + gemini-via-AGY
+ attested-GLM, author excluded), T1 on a
B.1-ratified content-addressed file store (`.llm-dev/capability-cache/`, not the C1 SQLite
store; `capability_record_ref` stays advisory). A Meta-adjudicated merge-gating defect (a
shared-scanner hardening un-grandfathering committed historical receipts) was fixed in-slice
with a hash-pinned **at-rest-only** redaction exemption + closed-set drift-pin (§8/§11
restored **through `verify-family-dispatch`'s committed-artifact re-scan**, no historical
receipt modified; hooking the exemption into `verify-lifecycle --mode strict-p3`'s re-scan —
where the historical wave1-RP4 receipts still fail — is follow-up **#153**). Runbook:
[`docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md`](docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md);
closure report [`docs/v2/handoffs/2026-07-03_wave-2-closure-report.md`](docs/v2/handoffs/2026-07-03_wave-2-closure-report.md);
retro [`docs/v2/retros/v2-wave-2-retrospective.md`](docs/v2/retros/v2-wave-2-retrospective.md).
**Wave 3** (RP-3 route-resolution FSM + C3 state) **merged to `main` 2026-07-04**: C3 state-bug
closures (#88/#89/#93 — prior-round artifact rebinding, in-flight dispatch registry,
`.framework-version` lock + a recovery classifier/posture wired into the C1 spine; consumed frozen
S1; #160 `9d2e99ab`) and the RP-3 route-resolution FSM (deterministic resolver + dispatch-attempt
state machine as **three separate mechanisms** — recursive execution-risk wall, derived-trust
certifying halt, certifying-fallback approval predicate + five-key mint shape — with a two-ledger
wall and a one-directional resolver→`route_resolutions` interface; consumed frozen S2+S3; #161
`0b26c464`), tracker (#162 `09436120`) — both strict slices strict-P3 certified (machine status
both `strict_p3_review_complete`, `verify-d6-gate --strict-p3` exit 0; codex + gemini-via-AGY +
attested-GLM, author excluded, B.1+D.2+D.5). The spec-freeze pre-step (author →
adversarial-pre-review → freeze, #156/#157/#158) caught four spec majors before freeze; the post-D.6
cross-provider PR review (on the OPEN PRs, pre-merge) caught two board misses (C3's B.1-preserved B1-2 posture false-green — fixed
fail-closed + the D.6 `G-blocker` gate widened from D.2-only to B.1+D.2; and RP-3's vacuous
Falsifier-B control — hardened into a live non-vacuous control, D.5 re-verified 3-family). C1
integrity g1–g3 intact; two-ledger wall + resolver one-directionality preserved. Runbook:
[`docs/v2/orchestrator-prompts/wave-3-resolver-state.md`](docs/v2/orchestrator-prompts/wave-3-resolver-state.md);
closure report [`docs/v2/handoffs/2026-07-04_wave-3-closure-report.md`](docs/v2/handoffs/2026-07-04_wave-3-closure-report.md);
retro [`docs/v2/retros/v2-wave-3-retrospective.md`](docs/v2/retros/v2-wave-3-retrospective.md).
**Wave 4** (C4 shadow-equivalence capstone) **merged to `main` 2026-07-05 — the spine is built:
C1 (#118) + C3 (#160) + C4 (#168)**. The two-spec pre-step froze first (author →
adversarial-pre-review → freeze): **S4** (VSM transition table,
`v2-wave4-s4-vsm-transition-table-spec`, #166 `2508efc7`) and **S5** (SC-4 shadow-equivalence
protocol, `v2-wave4-s5-sc4-shadow-equivalence-spec`, #165 `60ab9bdd`, the BLOCKING Board-E input).
**V2-C4** is the SC-4 comparison harness proving the emitter's read-only `shadow_projection(run_id)`
== an artifact reconstruction over a fixture corpus, bound to frozen S5; Board E (B.1 + D.2 + D.5,
3-family, author excluded, glm attested) was unanimous Approve → machine status
`strict_p3_review_complete`, `verify-d6-gate --strict-p3` exit 0 (**#168 `23ed1636`**). The Wave-4
orchestrator prompt + the **Q6 ownership ruling** (addendum-2 — llm-dev owns the canonical VSM
definition; the fsm engine consumes it; strict-P3 gate evaluation stays in llm-dev) merged **#167
`878e88b2`**. The SC-4 vacuity fixture discharged that specific application of
V2-I125; #125 remains open for the mechanical raw-`sqlite3.connect` guard and
the general defense-in-isolation convention. Post-D.6 cross-provider PR review
caught one P1 (a `recovery_states={}` fail-closed bypass) — closed pre-merge (now RAISES), D.2/D.5
re-run 3-family (B.1 stood). Frozen contracts byte-unchanged; SC-2 harness wall intact;
reconstruction stays scheduling-authoritative. **C5 stays deferred** (never pre-blessed; needs C4
plus a separate strict-P3-capable board sign-off; not on any critical path). **Move 6 (post-spine
backlog, design-first) remains open** — V2-LCP (additionally unblocked by the Q6 ruling),
V2-FSM-GOV (#74), V2-I126, #66 implementation if maintainer-authorized, and the light/era-gated
backlog (#94/I94 route-state carryover, I122 tactical timeout, #121, #123, #124, #125, #129,
EH-9/#138, EH-12, #149, #150, #153, and #87). V2-I95 Artifact Library is implemented only on
`wip/preserve-v2i95-v2i125-move6` and remains unmerged; EH-15-C opportunistic anti-pattern lints
remain unbuilt/deferred. The **v2.0.0 tag was published 2026-07-06**; Move-6 sequencing now lives
in [`docs/trackers/post-v2.0.1-sequencing-roadmap.md`](docs/trackers/post-v2.0.1-sequencing-roadmap.md).
Runbook: [`docs/v2/orchestrator-prompts/wave-4-shadow-equivalence.md`](docs/v2/orchestrator-prompts/wave-4-shadow-equivalence.md);
closure report [`docs/v2/handoffs/2026-07-05_wave-4-closure-report.md`](docs/v2/handoffs/2026-07-05_wave-4-closure-report.md);
retro [`docs/v2/retros/v2-wave-4-retrospective.md`](docs/v2/retros/v2-wave-4-retrospective.md).
**R3 release-prep batch folded into v2.0.0 before the tag.** EH-15-A merged as #179
(`bffbbbcc`) with Template-14 Regression Coverage plus fix-summary/D.6 enforcement; V2-I96 merged
as #177 (`c74398a`) with `scripts/llm-dev goal-card`, examples, docs, and a structural
goal-card boundary verifier; EH-14 merged as #180 (`620b753`) with Template-05 adversarial-slot
asymmetry, the operational/substantive preflight split, a fixed falsification stance, a standing
hunt-list, and repro-required findings; EH-15-B merged as #182 (`5171cb0`) with a
guard-class-scoped must-fire corpus plus C4 fail-closed input-validation hardening. These are
review-harness and adapter surfaces only: they do not change `strict_p3_core`, trust tiers, receipt
evidence, D.6 authority, merge authority, release authority, or scheduling authority.
A post-Wave-1 pressure test produced
[`docs/v2/v2-addendum-1-post-wave-1.md`](docs/v2/v2-addendum-1-post-wave-1.md)
(amendment-by-addendum convention; Q8 resolved, Q6/Q9/Q10 assigned; execution-risk
policy home; certifying-fallback flow elements; the deferred-spec register **S1–S5**
with freeze-before-consume ordering — S5 defines SC-4's equivalence protocol and
BLOCKS the C4 board), registered post-proposal backlog **#121–#126** (#126 =
strict-P3-board-only), the v1→v2 run-id coexistence spec, and the
**engineering-health workstream**
([`docs/engineering-health-proposal.md`](docs/engineering-health-proposal.md),
EH-1…EH-13; certification-critical fixture pins for `route_trust.py` /
`route_attestation.py` authored, board ratification pending). See
[`docs/v2/trackers/implementation.md`](docs/v2/trackers/implementation.md) for live
slice status and the continuation prompt at
[`docs/v2/handoffs/2026-07-02_v2-continuation-meta-orchestrator-prompt.md`](docs/v2/handoffs/2026-07-02_v2-continuation-meta-orchestrator-prompt.md).

**Why this is a major.** v2 adds a durable state layer + route-resolution surface
beneath the lifecycle; adopters gain new state schemas and a route planner, but the
manifest schema and strict-P3 semantics are preserved.

**Deferred — manifest generator (the original v2.0.0 idea).** Implement
`manifest/generator-spec.md` as a real tool (Python + Jinja2, strict templating)
resolving a manifest + token fill into a prompt suite, tracker rows, branch map, and
`validation-plan.sh`, enforcing the generator-spec invariants. Deferred behind the
state-layer work; revisit as a later v2.x or v3 item.

---

## v2.0.1 — Released 2026-07-09 (patch fixes + fallback tooling)

First v2 patch release; preserves the v2.0.0 durable-state spine and strict-P3
semantics. No new route / capability / run-state / goal-card metadata becomes
receipt evidence.

- **#186** — redaction: `dispatch_id` / `dispatch_batch_id` exempted from the
  high-entropy scan (identifier-slug class, same as `capture_id` / `run_id`).
- **#187 → PR #189** — orchestrator role clarity: implementation orchestrator
  owns the slice lifecycle end-to-end (D.2→D.6); fix-summary regression
  fixtures wired into `verify-all`.
- **#188 → PR #192** — dedicated-worktree isolation required for parallel
  slice implementation orchestrators; Template 24 § 10.5 widened to 10 fields.
- **#190 → PR #193** — `scripts/llm-dev record-fallback-receipt`: mechanical
  generator for the `provider_limited_fallback` receipt that
  `verify-lifecycle --mode provider-limited-fallback` requires (fail-closed:
  failed external-cli row only, blockage-evidence hash-bound, never
  `strict_p3_candidate`).
- **#191 → PR #194** — attested-route redaction no longer false-positives on a
  deliverable's own id slug (exact-token manifest allowlist, producer +
  verifier paths).
- **#196 → PR #197** — `verify-all.sh` release-stable: live probes gated
  behind `LLM_DEV_VERIFY_LIVE_PROBES`; `is_temp_or_mock_exec_path` symlink/
  `/private/tmp` correctness; at-rest exemption drift-pin widened 9→13.

---

## v2.0.2 — Released 2026-07-10 (falsification review + dispatch reliability)

Second v2 patch release (PR #209; `manifest_version` widens additively to
`"2.0.2"`). Ships the post-v2.0.1 merges: **V2-I127** advisory
falsification-review loop (#199 — advisory-only; for
`manifest_version >= 2.1.0` strict-P3 D.6 requires a resolved post-board
falsification adjudication; the slice's own strict-P3 board is still
pending); **#198** AGY health classification + recovery ordering +
print-file dispatch compatibility (#200/#202/#203 — merged
provider-limited; the fresh re-adjudication record merged via PR #222 at
`5bdace4d` after stopping at B.1 and reproducing a shipped
review-prose/input-provenance gap while confirming the numbered precedence and
matched-pattern rules remain correct, so #198 remains open pending a
remediation scope amendment); **GPT-Codex
dispatch host hardening** (#204). Post-tag
work included in v2.0.3: OpenCode offset-500 failure classification
(#210 → PR #211),
AGY terminal-review transcript-sidecar binding (#212 → PR #213), and the
advisory falsifier capability benchmark (#201 → PR #216 — merged
maintainer-authorized, D.6 `withheld`, advisory-only).

---

## v2.0.3 — Released 2026-07-23 (backlog-close tooling + route hardening)

Third v2 patch release, tagged at `66425afb`. Packages the post-v2.0.2 OpenCode/AGY hardening and
advisory falsifier benchmark together with all seven Move 6 backlog-close
slices: route-state carryover; the first-party dispatch→receipt fixture and
EH-12 runner; dispatch telemetry; per-seat fallback-state timelines; capture
hygiene; substrate-aware lean prompts; and the raw-SQLite
defense-in-isolation guard plus EH-15-C.

The release is additive: `manifest_version` widens to `"2.0.3"` while existing
v1.0.0–v2.0.2 manifests remain valid. No capability, route, prompt-mode,
capture, run-state, or fallback metadata becomes receipt evidence or changes
strict-P3 family cardinality. All seven Move 6 slices merged under explicit
maintainer authority with certification **HELD**; the release does not
represent them as strict-P3 certified. The V2-I127 board debt must still clear
before any v2.1.0 tag. This entry is a release candidate record, not a claim
that the remaining board debt is cleared.

---

## v2.0.4 — Release candidate 2026-08-05 (Wave 1 reliability + preflight truth)

Planned fourth v2 patch release. Packages the post-v2.0.3 issue-closure Wave 0
and Wave 1 integration: fence-aware review-stream and AGY transcript recovery
hardening (#198/#217); the canonical transactional review-spend ledger and
partial concurrency evidence (#228/#246); the process-timeout EPERM and
survivor-sentinel repair; the design-only evidence-location RFC and truthful
waiver/control-plane closeout (#214); and `doctor`'s AGY-vs-retired-Gemini
presence inventory correction (PR #272).

The release is additive: `manifest_version` widens to `"2.0.4"` while existing
v1.0.0–v2.0.3 manifests remain valid. Strict-P3 cardinality and receipt
evidence semantics do not change. Provider-limited and waived Wave 1 work
remains certification HELD; #126, #214, and #246 remain open. V2-I127 board
debt still blocks any v2.1.0 tag. This entry is a release candidate record,
not a claim that the v2.0.4 tag or GitHub release already exists.

---

## Next — post-v2.0.2 backlog close (2026-07-11; COMPLETE 2026-07-23)

The backlog-close cycle executed strict Moves 0–6 (preflight, #205 substrate
hardening, restarted/owed boards, verifier correctness, isolated WIP salvage,
design/governance freeze, and the remaining implementation bundle), one slice at a
time. **Move 6 — the remaining implementation bundle — is COMPLETE (seven of
seven):** `i94-route` (#94, PR #239), `eh9-eh12` (#138 / EH-12, PR #241), `i123-tele`
(#123, PR #243), `i124-fb` (#124, PR #245), `i129-capture` (#129, PR #248),
`i87-lean` (#87, PR #250), and `i125-eh15c` (#125 / EH-15-C, PR #253, `main` @
`5d449b2`) all merged and their issues CLOSED/COMPLETED; **EH-12 and EH-15-C are
complete.** Every Move 6 slice merged under **explicit maintainer merge authority
with strict-P3 certification HELD** — provider-limited boards (AGY 1.0.8 <
certifying 1.1.1; intermittent GLM route failures) meant a ≥3-family quorum was
never reached, so **no Move 6 slice is strict-P3 certified.** Each board honored the
hard three-round ceiling (never a Round 4).

**11 scoped issues remain OPEN/deferred** — #66, #126, #149, #150, #153, #198, #205,
#206, #207, #208, #214 — every one with an explicit maintainer disposition
(design-only #66/#208/#214; maintainer-deferred #126/#149/#153/#206; merged-but-open
cert-HELD #150/#205/#207; blocked-on-shipped-defect #198). Earlier Move-5 items
(#208, PR #74, #126, #66, #214) and the Move-3 `grandfather`/`i198-remediation`
slices remain `maintainer_deferred` with evidence preserved; #201 closed via PR #216,
its D.6-withheld residual still on the deferred V2-I127 board.

**Cycle closeout artifacts:** Phase-E retrospective
[`docs/v2/retros/move-6-backlog-close-retrospective.md`](docs/v2/retros/move-6-backlog-close-retrospective.md),
closure report + 11-issue audit
[`docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md`](docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md),
and the superseding continuation prompt
[`docs/v2/handoffs/2026-07-23_post-move-6-meta-orchestrator-prompt.md`](docs/v2/handoffs/2026-07-23_post-move-6-meta-orchestrator-prompt.md)
(freezes the next cycle's order, authority, and three-round ceiling; **no next-cycle
build is authorized by this closeout**). The canonical plan and one-item-per-row
disposition register live in
[`docs/trackers/post-v2.0.1-sequencing-roadmap.md`](docs/trackers/post-v2.0.1-sequencing-roadmap.md).

---

## v3.0.0 — Speculative

**Trigger.** We run the framework across **two or more repos** and
friction from per-repo duplication becomes real. Until then, v3 is a
placeholder and should not be planned for.

**Candidate scope (if the trigger fires).**

- **Cross-repo regression-guard library.** Shared test manifest that any
  project using the framework can inherit from (e.g., "no network calls
  in pure modules," "no secrets in committed files").
- **Standardized tracker tool.** Today the tracker is a markdown table;
  at v3 it might be a sqlite file, a CSV, or an API, with a thin CLI to
  read/write phase rows.
- **Multi-project registry.** A single inventory of manifests across
  repos, used by a dashboard or a scheduling agent.
- **First-class prompt-cache coordination.** If LLM infrastructure exposes
  stable cache keys per template, the generator can warm caches ahead of
  dispatch.

**Default stance:** do not build v3. Solve the concrete friction from two
repos before generalizing.

---

## What is explicitly NOT on the roadmap

- **CLAUDE.md / AGENTS.md auto-activation hooks.** The framework is
  tool-agnostic by design (`framework.md` § "Out of scope"). Projects wire
  activation themselves.
- **Model-specific prompt tuning.** Templates are written to be family-
  portable. If a family needs a tweak, that's a project-local overlay, not
  a framework version.
- **CI/CD pipeline integration.** Orchestrator-driven dispatch assumes a
  human or long-lived agent is present. Pipelines can use the bundle but
  integration wiring is project-local.
- **A GUI.** The framework is a text artifact; any GUI belongs to a
  separate product, not this bundle.

---

## Decision log

How decisions land on this roadmap:

1. Review board or retrospective flags a recommendation.
2. The framework maintainer grades it: `patch`, `minor`, `major`,
   `out-of-scope`.
3. `patch` / `minor` items land in v1.x directly; `major` items queue for
   v2 or v3; `out-of-scope` items are documented above under "What is
   explicitly NOT."
4. Changelog entries cite the retrospective or review that drove the
   change.

This file is updated whenever a version is cut, not continuously.
