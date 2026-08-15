# Provenance

This bundle contains two categories of files:

1. **Normative** — the framework's shipping contract. Adopters copy these
   into their repos and depend on their stability across versions.
2. **Non-normative provenance** — historical artifacts and proposed research
   kept in-tree for transparency. Adopters do **not** need to carry them; they
   can be deleted from a downstream copy without affecting the framework's
   behavior.

## Normative files

Everything in the bundle EXCEPT the paths listed in the next section:

- `framework.md`, `playbook.md`, `README.md`, `ROADMAP.md`, `CHANGELOG.md`,
  `tokens.md`, `PROVENANCE.md`, `LICENSE`, `.gitignore`
- `templates/*.md`
- `manifest/*.yaml`, `manifest/generator-spec.md`, `manifest/*.sql` (v2; the
  `run-state.ddl.sql` normative DDL frozen with the v2 state contracts —
  `run-state.schema.yaml`, `coverage-manifest.schema.yaml`,
  `capability-record.schema.yaml` are already covered by `manifest/*.yaml`)
- `examples/*.md`, `examples/*.sh` (v1.5.0+; previously the only
  bundle `.sh` under `examples/` was `day-one.sh`, now joined by
  `install-adopter-fixture.sh`). v1.5.x (issue #3) adds the
  `examples/meta-orchestrator-handoff/` directory shipping a
  good/bad fixture pair for the Meta Orchestrator one-shot handoff
  checker; the directory is normative regression coverage for
  Template 24 § 10.5 and is wired into `scripts/verify-all.sh`.
- `examples/llm-dev-config.example.yaml` (v1.5.0+) — documented
  `.llm-dev/config.yaml` example used by `scripts/install-adopter.sh`
  and the README one-prompt install section.
- `scripts/*.sh` and `scripts/llm-dev` (v1.5.0+; the wrapper has no
  `.sh` extension because it is invoked as `scripts/llm-dev` in
  adopter repos by convention).
- `scripts/_lib/verdict_shape.py` (v1.7.0+; F35 — shared strict-P3
  verdict-shape predicate). Single source of truth used by
  `scripts/dispatch-family-review.sh` (pre-receipt gate + Gemini
  stderr-429 shape-gating + raw-transcript promotion candidacy) and
  `scripts/verify-lifecycle.sh` (`--explain-recovery` classification).
  Located via the framework `bundle` path (NOT the adopter
  `repo_root`) so it resolves correctly under both the self-test and
  `.llm-dev/framework/` adopter layouts. Adopters MUST NOT fork the
  predicate; file an issue if a new edge case needs handling.
- `scripts/_lib/provider_equivalence.py` (v1.12.0+; C1 — single source
  of truth for the ADR 0007 §4 `PROVIDER_EQUIVALENCE` table and both
  predicate tiers: the historical literal-stem tier and the v1.11.1+
  normalized tier with NFKC folding). Consumed by `verify-p3.sh`,
  `verify-lifecycle.sh`, and `verify-lifecycle-claim.sh`. Adopters
  MUST NOT fork.
- `scripts/_lib/semver.py` (v1.12.0+; C1 — strict and loose
  version-tuple parsers; strict collapses unparseable values to
  `(0, 0, 0)` so version gates stay opt-in). Consumed by
  `verify-p3.sh` and `scripts/llm-dev verify-live-docs`. Adopters
  MUST NOT fork.
- `scripts/_lib/visible_text.py` (v1.12.0+; C1 — rendered-text
  approximation for Markdown banner lines: block stripping,
  span/bracket scanners, the three-layer
  selection/matching/raw-line contract from the v1.11.1 R2 board).
  Consumed by `scripts/llm-dev verify-live-docs`; unit-pinned by
  `examples/lib-primitives-fixture.py`. Adopters MUST NOT fork.
- `scripts/_lib/route_trust.py`, `scripts/_lib/route_redaction.py`,
  and `scripts/_lib/route_attestation.py` (v1.14.0+; model-routing
  trust boundary). Single sources of truth for route trust-tier
  derivation/clamping, endpoint/secret redaction and audit checks, and
  named route-attestation sidecar validation. Consumed by
  `scripts/verify-family-dispatch.sh`, `scripts/verify-lifecycle.sh`,
  and the model-routing fixtures. Adopters MUST NOT fork.
- `manifest/route-profile.schema.yaml`,
  `scripts/verify-route-profile.sh`, and
  `scripts/verify-route-profile.py` (v1.14.0+; RPUX-1a route-profile
  contract). Define and validate `.llm-dev/routes.yaml` as an
  operator-owned route profile. Route profiles are configuration, not
  strict-P3 evidence, and cannot replace dispatch receipts.
- `scripts/model-capability-assess.py` (v1.14.0+; RPUX-2 advisory
  route-capability harness). Reconciles Neuralwatt/OpenCode catalogs,
  runs role-shaped probes when the operator chooses live mode, writes
  raw transcripts under `.llm-dev/capability-runs/`, and writes
  redacted summaries under `docs/reports/model-capability/` as an
  operator-reviewed commit surface, not raw-output storage. Capability scores
  are recommendations only and cannot write receipts or promote strict-P3
  eligibility.
- `examples/lifecycle-receipt-fixtures/manifest-parallel-batch-happy.yaml`
  + `receipts-parallel-batch-happy.yaml`,
  `manifest-parallel-batch-missing.yaml` +
  `receipts-parallel-batch-missing.yaml`,
  `manifest-parallel-sequential-caveat.yaml` +
  `receipts-parallel-sequential-caveat.yaml` (v1.7.0+; F37 — parallel
  sibling-slot dispatch attestation). Three fixture pairs exercise the
  `manifest_version: "1.7.0"` attestation rule: shared `dispatch_batch_id`
  passes, missing attestation fails with
  `parallelism-attestation-missing`, and per-receipt
  `sequential_dispatch_caveat` passes. Reuse the existing strict-happy
  artifact set under `artifacts/lifecycle-strict-happy-fixture-*.md`
  for byte-stable hash binding; the three new manifests therefore use
  the same `id: lifecycle-strict-happy-fixture`. Registered in
  [`scripts/verify-all.sh`](scripts/verify-all.sh)'s
  `lifecycle_receipt_fixtures` array.
- `examples/verdict-shape-predicate-fixture.py` (v1.7.0+; F35
  regression coverage). Exercises the canonical predicate truth
  table (8 inputs + status/role/case-insensitivity / vocabulary
  spot-checks). Pure-logic fixture; no subprocess.
- `examples/f36-wrapper-integration-fixture.py` (v1.7.0+; F36
  regression coverage). Wrapper integration test covering the four
  hardening recovery paths: Gemini stderr-429 shape-gated recovery,
  Gemini stderr-429 empty-stdout fail, Codex/GPT raw-transcript
  promotion happy, Codex/GPT promotion fail-closed. Uses synthetic
  CLI binaries via `--test-mode` + `--cli-binary`.
- `examples/explain-recovery-fixture.py` (v1.7.0+; Issue #17 §E
  regression coverage). Runs `verify-lifecycle.sh --explain-recovery`
  against four exercised failure classes and asserts the classifier
  emits the expected `recovery_class:` strings + next-action hints.
  Also asserts the diagnostic-only invariant (inventory mtime
  unchanged).
- v1.11.0 adopter-retro-ergonomics scripts (v1.11.0+; issue #64).
  `scripts/clean-tree-scoped.sh` (scoped-cleanliness branch gate
  driven by `scope.cleanliness`), `scripts/verify-cleanliness-scope.sh`
  (rejects unscoped repo-wide porcelain expect-empty gates on
  `manifest_version >= 1.11.0` manifests with declared siblings, and
  declared-but-unlinked cleanliness blocks),
  `scripts/verify-gate-environment.sh` (`gate_env[]` validation +
  `gate-env-reserved-name` denylist),
  `scripts/grep-forbidden-symbols.sh` (manifest-driven
  forbidden-symbol grep honoring
  `scope.forbidden_symbol_exemptions[]` with printed, declared
  suppression), `scripts/verify-dispatch-shape.sh` (F35
  expected-shape lint backing `scripts/llm-dev lint-artifact`),
  `scripts/review-seats.sh` (review-seat roster + `--check`), and
  `scripts/append-supplemental-review.sh` (receipt-inventory
  `supplemental_reviews[]` appender, schema_version 4). All fall
  under the blanket `scripts/*.sh` entry above; enumerated here
  because each carries dedicated fixture coverage (next bullet).
- v1.11.0 fixtures (v1.11.0+; issue #64 regression coverage).
  `examples/clean-tree-scoped-fixture.sh`,
  `examples/gate-env-fixture.sh`,
  `examples/grep-forbidden-symbols-fixture.sh`,
  `examples/verify-dispatch-shape-fixture.py`, and
  `examples/review-seats-fixture.sh` exercise the new scripts;
  the four supplemental-review pairs
  `examples/lifecycle-receipt-fixtures/manifest-supplemental-happy.yaml`
  + `receipts-supplemental-happy.yaml`,
  `manifest-supplemental-claims-strict.yaml` +
  `receipts-supplemental-claims-strict.yaml`,
  `manifest-supplemental-cross-provider.yaml` +
  `receipts-supplemental-cross-provider.yaml`, and
  `manifest-supplemental-shadows-tuple.yaml` +
  `receipts-supplemental-shadows-tuple.yaml` (schema_version 4
  inventory rules) plus the new product artifact
  `examples/lifecycle-receipt-fixtures/artifacts/lifecycle-strict-happy-fixture-B.1-claude-sonnet-product.md`
  exercise the supplemental same-provider review surface; and
  `examples/lifecycle-claim-code-first-happy.md` +
  `examples/lifecycle-claim-code-first-missing-gate.md` +
  `examples/lifecycle-claim-fixtures/manifest-code-first.yaml`
  exercise the implementation-sequencing retro mirror. All
  registered in [`scripts/verify-all.sh`](scripts/verify-all.sh).
- v1.14.0 model-routing fixtures. `examples/model-routing-contract-
  gates-fixture.py`, `examples/model-routing-redaction-fixture.py`,
  `examples/model-routing-opencode-fixture.py`,
  `examples/model-routing-neuralwatt-opencode-live-probe.py`,
  `examples/model-routing-claude-code-router-fixture.py`,
  `examples/model-routing-claude-code-router-live-probe.py`,
  `examples/model-routing-strict-p3-attestation-fixture.py`,
  `examples/route-profile-fixture.py`, and
  `examples/model-capability-assess-fixture.py` exercise the route identity,
  redaction, OpenCode advisory substrate, Neuralwatt/Qwen/GLM dogfood,
  Claude Code Router exploration, named GLM/Neuralwatt/OpenCode
  attestation, `.llm-dev/routes.yaml` profile contract, and RPUX-2
  advisory capability wall. All are
  registered in [`scripts/verify-all.sh`](scripts/verify-all.sh);
  optional live probes skip unless operator-owned credentials are
  present.
- `docs/atom/*.md` (v1.4+) — bundle-internal atom docs cited normatively by framework.md principles (e.g., P17 two-phase commit pattern). Moved inside the bundle at v1.4.0 so the bundle stays self-contained; adopter copies of `frameworks/llm-dev-v1/` inherit atom docs without separate copy.

Breaking changes to any normative file bump the bundle major version.

## Release-line split (v1.5.0 update)

`v1.4.x` remains the **feature** patch line for additive doctrine /
playbook / template work that does not break existing contracts.
`v1.5.0` was previously reserved for an abstract "spinoff /
extraction prep" wishlist (boundary audit, ADOPTERS.md registry,
tag convention, subtree-safety). v1.5.0 now consumes that slot
with the **operational** form of the same goal: industrialized
adopter onboarding. Concretely, v1.5.0 ships
`scripts/install-adopter.sh`, the repo-local `scripts/llm-dev`
wrapper, the `.llm-dev/config.yaml` adopter-side config, and the
managed AGENTS.md activation block (markers
`<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->`).
Remaining wishlist items (ADOPTERS.md registry, subtree-safety) are
deferred to v1.5.x or v1.6 and are NOT carried by v1.5.0. Additive
doctrine / playbook / template features still ship on v1.4.x
patches, not by consuming v1.5.0's slot. This split is mirrored in
ROADMAP.md.

The Meta Orchestrator pilot (v1.4.2) was the prior application of
the split — it deliberately shipped as v1.4.2 on the patch line so
that v1.5.0 stayed clean for an adopter-industrialization cut.

## v1.5.0 public interfaces (load-bearing)

The following adopter-side paths are part of v1.5.0's public
interface; renaming any of them is a breaking change that requires
a major bump:

- `.llm-dev/config.yaml` — adopter-side framework config.
- `.llm-dev/framework` — default adopter-side framework checkout.
- `scripts/llm-dev` — adopter-side wrapper (copied verbatim from
  the bundle's `scripts/llm-dev` by `scripts/install-adopter.sh`).
- `<!-- llm-dev-framework:start -->` / `<!-- llm-dev-framework:end -->`
  — managed AGENTS.md block markers.

The bundle-side files `scripts/install-adopter.sh` and
`scripts/llm-dev` (and the documented config example
`examples/llm-dev-config.example.yaml`) are likewise normative;
their command surfaces and the keys they read/write in
`.llm-dev/config.yaml` cannot change without a major bump.

## Templates inventory (v1.4.2)

The bundle ships **25 normative templates** as of v1.4.2:
`templates/00-orchestrator-runbook.md` through
`templates/24-meta-orchestrator-kickoff.md` (numbered 0-indexed; 25
files inclusive). Adopter copies inherit all 25 templates by
directory glob; PROVENANCE need only enumerate this count when a
release adds a new template (v1.4.2 added Template 24 — the Meta
Orchestrator kickoff).

## Non-normative provenance files

These historical and proposed artifacts capture how framework releases were
built, reviewed, and closed, and how future designs were researched. They are
useful for understanding framework decisions but are not part of the contract.

| Path                              | What it is                                                                 |
|-----------------------------------|----------------------------------------------------------------------------|
| `docs/v1-build-plan.md`          | The internal build plan approved before v1.0.0 drafting began.              |
| `docs/v1.1-build-plan.md`        | The v1.1 build plan drafted at end of the v1.0.0 release session.           |
| `docs/v1.1-doctrine-decisions.md`| Annex capturing four doctrine resolutions that shaped v1.1 execution.       |
| `docs/v3/v3-proposal.md`         | Proposed v3 Program Mode umbrella decision; non-normative until a reviewed release lifecycle explicitly adopts it. |
| `docs/v3/v3-field-evidence.md`   | Exact-coordinate research and evidence limits supporting the v3 proposal; non-normative. |
| `docs/v3/v3-wave-0-charter.md`   | Proposed v3 Wave 0 mechanics and fixture backlog; non-normative until separately reviewed and adopted. |
| `review-board/v1.0.0-spec-verdict.md` | Canonical review verdict that triggered the v1.0.0 revision cycle.       |
| `review-board/v1.0.0-review-*.md` | Family verdicts (Claude, Codex, Gemini teams) that fed the canonical verdict. |
| `review-board/_baselines/*.md`   | Baseline comparisons for the review itself.                                 |
| `review-board/v1.0.0-spec-verdict-response.md` | The fix-summary response addressing every blocker (added in the v1.0.0 revision). |
| `review-board/v1.0.0-rereview-dispatch.md` | The focused re-review dispatch run after the v1.0.0 revision.         |
| `review-board/v1.0.0-rereview-*.md` | v1.0.0 re-review family verdicts and consolidated re-review verdict.       |
| `review-board/v1.1.0-*`          | v1.1.0 review-board artifacts (canonical verdict, family verdicts, response doc). Produced during Phase 7 of the v1.1 build plan. |
| `review-board/v1.1.1-*`          | v1.1.1 review-board artifacts (canonical verdict + 2-family review + Gemini reviewer-of-reviewer). Focused patch-release review; 5 fixes cherry-picked from `folio.love#51` merge `ab4bc2735660`. |
| `review-board/v1.2.0-*`          | v1.2.0 review-board artifacts (full 3-family board per minor-release policy). First v1.x release to merge cross-run findings from two independent adopter retros (johnny-os D3 + folio.love v1.1 5-slice adoption). See `docs/v1.2-build-plan.md` for the scope synthesis. |
| `docs/v1.2-scope-proposal.md`    | v1.2 scope synthesis from the D3 Manifest Spec retro — 14 findings split across v1.1.1 and v1.2. Authored before `v1.2-build-plan.md`. |
| `docs/v1.2-build-plan.md`        | v1.2 build plan merging johnny-os + folio.love findings by evidence weight. Drove this release. |
| `docs/v1.3-build-plan.md`        | v1.3 build plan: 6-source evidence-weight merge (maintainer v1.2-retro + D3/D4/D5+D6/D7 retros + folio.love cross-run) synthesizing 34 scope rows across 5 phases. |
| `review-board/v1.3.0-*`          | v1.3.0 review-board artifacts (full 3-family board per minor-release policy, including the post-remediation replacement reviews + Gemini reviewer-of-reviewer + Phase 4.1 symmetric 3-lens Codex closure under the signal-density lens-scaling doctrine first dogfood). |
| `docs/v1.4-build-plan.md`        | v1.4 build plan: single-source aggregate-retro-driven synthesis (`docs/retros/phase-2-build-retro.md` merge `e97873c`). 20 scope rows across 7 phases. |
| `docs/v1.4.1-scope-candidates.md`| v1.4.1 patch-scope candidates surfaced during v1.4 build + Phase 3 mini-board (SC-1.4.1-01 committed MB-R3-02 closure; SC-1.4.1-02 + SC-1.4.1-03 candidate + additional v1.4.0-release-board-surfaced candidates). Authored during v1.4 build so deferrals are auditable at the point of decision. |
| `review-board/v1.4-phase-3-checkpoint/` | Phase 3 coupled-cluster mini-board trail (5 rounds to Approve; 14 fix-commits; 21 verdict artifacts + 9 wrapper-canonical prompts + 20 raw stdout/stderr captures). First formalized v1.4 mini-board discipline. |
| `review-board/v1.4.0-*`          | v1.4.0 release-board artifacts (3 external family lens verdicts + Codex-authored canonical verdict + Gemini reviewer-of-reviewer audit + dispatch intent/result). First dogfood of Phase 1 M8 `--artifact-root` wrapper at release scale. |
| `docs/framework-integrity-remediation-build-plan.md` | v1.4.1 framework-integrity-remediation build plan. Historical scope record for P18 lifecycle-backing integrity; not an adopter contract. |
| `docs/framework-integrity-remediation-spec-v1.0.md` | v1.4.1 framework-integrity-remediation Phase A spec. Historical implementation spec; not required in downstream copies. |
| `review-board/framework-integrity-remediation-*` | v1.4.1 framework-integrity-remediation review-board, dispatch, verifier, fix-summary, and D.6 gate artifacts. Historical release evidence; not part of the normative framework contract. |
| `docs/external-review-provenance-hardening-spec-v1.0.md` | Phase A spec for provider-limited-review-exception and strict-P3 provenance hardening. Historical implementation spec; not required in downstream copies. |

**What a downstream adopter does with these.**

- **Keep them if** the adopter wants an audit trail of framework
  decisions, e.g., for a security review or a regulated environment.
- **Delete them if** the adopter wants the minimum bundle. No template
  references them; removing the `docs/` and `review-board/` directories
  does not change any template's behavior.

**What the framework maintainer does with these.**

- Keeps them as part of the repo history.
- Adds new entries (per-minor-version review verdicts, retrospectives)
  as the framework evolves. These land under `review-board/` with a
  version prefix so they are mechanically distinguishable from
  downstream review artifacts produced by deliverables using the
  framework.

## Hygiene-exemption audit trail (v1.7.1+)

v1.7.1 introduces the receipt-safe artifact hygiene policy. Receipt-
pinned artifact bytes are immutable evidence: once
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
writes a `lifecycle-receipts.yaml` entry binding
`output_artifact_sha256` to `output_artifact_path`, the orchestrator
MUST NOT silently rewrite those bytes to fix a hygiene gate failure.
When the bytes drift from the bound sha256 the receipt is invalidated;
the only valid recoveries are redispatch (new receipt, fresh dispatch
bundle) or supersession (later canonical artifact recorded as
historical evidence debt).

The new optional manifest field `hygiene_exemptions[]` is the
mechanism by which an orchestrator records the third recovery option:
preserve the bytes exactly and exempt them from a single named hygiene
gate. Each exemption is a six-field tuple — `artifact_path`,
`artifact_sha256`, `receipt_path_or_item_id`, `gate_rule`,
`reason`, `final_approval_disposition` — and is enforced
mechanically by
[`scripts/verify-hygiene-exemptions.sh`](scripts/verify-hygiene-exemptions.sh)
plus the manifest schema's structural constraints (globs / directories
/ rule wildcards rejected; closed enum for `gate_rule`; sha256 pattern
enforced).

The audit contract: every exemption must be auditable from receipt to
final approval. Reviewers reading a manifest with
`hygiene_exemptions[]` can trace each entry back to a specific
receipt via `receipt_path_or_item_id`, confirm the bytes on disk
match the recorded sha256, confirm the receipt's
`output_artifact_sha256` agrees with the exemption, and read the
`reason` + `final_approval_disposition` to understand why D.6
accepted the carry. The optional `disposable_after_merge: true`
flag signals that the exemption may be removed once the deliverable
lands (supersession at next dispatch is expected); otherwise the
exemption persists as historical evidence debt and remains in the
manifest.

Local exemption records are consistency-bound only — the receipt's
sha256 ties the exemption to bytes, but the manifest itself is
unsigned. HMAC / GitHub attestation of manifests remains future work;
the local-only audit-trail is honest provenance, not tamper-proof.
Do not market hygiene exemptions as cryptographic guarantees of
disposition.

## Honest-provenance note: v1.8.0 implementation lifecycle

v1.8.0 was implemented as a single-session framework-lifecycle slice
under the v1.5.1 warning-only `p3_exception` form. The v1.8.0 schema
fields (`harness_blocked_families[]`, `provider_limited_review_exception`,
`re_adjudication_queue[]`, `fallback_evidence_mode`) ARE what this
slice adds, so the v1.8 manifest itself cannot opt into them
(bootstrap); the manifest at
[`manifest/v1.8-provider-limited-fallback.yaml`](manifest/v1.8-provider-limited-fallback.yaml)
stamps `manifest_version: "1.7.1"` and discloses the lifecycle's own
state via the v1.5.1 `p3_exception` block. Codex-exec was harness-blocked
(FW-DEFICIENCY-001); Gemini was not invoked in this lifecycle. Author
family was claude-opus throughout. The implementation slice does NOT
claim strict-P3 certification — mechanical verifiers (verify-all.sh,
shellcheck, schema validation, and the v1.8.0 fixture matrix) cover
correctness of the wrapper / verifier / schema changes; no canonical
B.1/D.2/D.5 multi-family review board attests to the implementation
choices. The contract v1.8.0 enforces (provider-limited fallback as
first-class non-certified outcome, hash-bound blockage evidence,
honest receipt categorization, re-adjudication queue) IS strict-P3
adjacent hardening for adopters; the implementation OF that contract
is single-session fallback. Future releases that touch the v1.8.0
fields can dogfood them once a real multi-family board is reachable.

## Honest-provenance note: v1.7.1 implementation lifecycle

v1.7.1 was implemented under the handoff's allowed "outside-framework
direct implementation" override, not via a framework strict-P3
lifecycle. The implementation slice itself therefore does NOT carry
strict-P3 certification; reviewers should read
`docs/handoffs/2026-05-21-v1.7.1-adopter-path-evidence-integrity-orchestrator-prompt.md`
("Framework Mode" section) for the maintainer authorization and treat
the v1.7.1 commits the same way they treat any direct-implementation
patch — mechanical verifiers (verify-all.sh, shellcheck, schema
validation) cover correctness of the wrapper / verifier / schema
changes, but no B.1/D.2/D.5 family-dispatch review attests to the
implementation choices. The contract v1.7.1 enforces (containment,
Gemini cwd, hygiene exemptions, phase clarity, staging) IS strict-P3
hardening for adopters; the implementation OF that contract is direct.

## License

v1.1 ships the bundle under Apache License 2.0. The canonical text is
at `LICENSE` (bundle root); see also `README.md` § License.

Apache 2.0 was chosen for maximum compatibility with downstream projects
(permissive, patent-grant clause, compatible with common commercial and
open-source licenses). Adopters copying this bundle into their repos
inherit the license and must include `LICENSE` in the downstream copy.
If the downstream project is under a different license, Apache 2.0's
permissive terms allow the bundle to be redistributed as-is or
relicensed per Apache 2.0 §4.

`LICENSE` is normative: changing the license text is a breaking change
and bumps the bundle major.
