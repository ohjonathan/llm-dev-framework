# Provenance

This bundle contains two categories of files:

1. **Normative** — the framework's shipping contract. Adopters copy these
   into their repos and depend on their stability across versions.
2. **Non-normative provenance** — historical artifacts kept in-tree for
   transparency. Adopters do **not** need to carry them; they can be
   deleted from a downstream copy without affecting the framework's
   behavior.

## Normative files

Everything in the bundle EXCEPT the paths listed in the next section:

- `framework.md`, `playbook.md`, `README.md`, `ROADMAP.md`, `CHANGELOG.md`,
  `tokens.md`, `PROVENANCE.md`, `LICENSE`, `.gitignore`
- `templates/*.md`
- `manifest/*.yaml`, `manifest/generator-spec.md`
- `examples/*.md`
- `scripts/*.sh`
- `docs/atom/*.md` (v1.4+) — bundle-internal atom docs cited normatively by framework.md principles (e.g., P17 two-phase commit pattern). Moved inside the bundle at v1.4.0 so the bundle stays self-contained; adopter copies of `frameworks/llm-dev-v1/` inherit atom docs without separate copy.

Breaking changes to any normative file bump the bundle major version.

## Release-line split (v1.4.2+ reaffirmation)

`v1.4.x` is the **feature** patch line for additive doctrine /
playbook / template work that does not break existing contracts.
v1.5.0 is the **spinoff / extraction prep** cut tracked in
`project_v1_5_spinoff_prep` (boundary audit, README,
LICENSE+CONTRIBUTING, ADOPTERS.md, tag convention, subtree-safety,
extraction execution). This deliverable (Meta Orchestrator pilot)
ships as v1.4.2 on the patch line, not by consuming v1.5.0. The
release-line split is also recorded in ROADMAP.md and was a
load-bearing input to the v1.4.2 deliverable's pre-A canonical
verdict.

## Templates inventory (v1.4.2)

The bundle ships **25 normative templates** as of v1.4.2:
`templates/00-orchestrator-runbook.md` through
`templates/24-meta-orchestrator-kickoff.md` (numbered 0-indexed; 25
files inclusive). Adopter copies inherit all 25 templates by
directory glob; PROVENANCE need only enumerate this count when a
release adds a new template (v1.4.2 added Template 24 — the Meta
Orchestrator kickoff).

## Non-normative provenance files

These capture how v1.0.0 through v1.4.2 were built, reviewed, and
closed. They are useful for understanding framework decisions but
are not part of the contract.

| Path                              | What it is                                                                 |
|-----------------------------------|----------------------------------------------------------------------------|
| `docs/v1-build-plan.md`          | The internal build plan approved before v1.0.0 drafting began.              |
| `docs/v1.1-build-plan.md`        | The v1.1 build plan drafted at end of the v1.0.0 release session.           |
| `docs/v1.1-doctrine-decisions.md`| Annex capturing four doctrine resolutions that shaped v1.1 execution.       |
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
