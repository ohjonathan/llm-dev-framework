---
id: move-6-backlog-close-retrospective
deliverable_id: move-6-backlog-close
deliverable_id_note: "synthetic cycle-rollup id; not a registered slice (rollup of the seven Move 6 slice deliverables i94-route, eh9-eh12, i123-tele, i124-fb, i129-capture, i87-lean, and i125-eh15c)"
phase: E
role: retrospective
family: claude
status: completed
artifact_class: retro
retro_shaped: true
date: 2026-07-23
author_family: claude-opus
depends_on:
  - v2-implementation-tracker
---

# Retrospective — Move 6 (post-v2.0.2 backlog-close cycle, Phase E)

Phase-E retrospective (Template 08, `retro_shaped` per V2-I90 — NOT verdict-bearing).
This is a **cycle rollup** across the seven Move 6 slices, not a per-slice retro; the
per-slice implementation/closeout logs remain the authoritative slice records.

## Lifecycle backing artifacts

```yaml
mode_label: framework lifecycle (advisory / provider-limited across the cycle)
user_facing: false
author_family: claude   # every Move 6 slice self-authored by Claude; excluded from all certifying seats
implementation_sequencing: strict one-slice-at-a-time (maintainer ruling 2026-07-12); no cross-move parallelism
slices:
  - {id: i94-route,    issue: "#94",  pr: 239, squash: 662b7566, cert: HELD, rounds: 0}
  - {id: eh9-eh12,     issue: "#138 / EH-12", pr: 241, squash: 664998a6, cert: HELD, rounds: "provider-limited INCOMPLETE"}
  - {id: i123-tele,    issue: "#123", pr: 243, squash: a5bb81f8, cert: "not certified (light/advisory)", rounds: 0}
  - {id: i124-fb,      issue: "#124", pr: 245, squash: 6746e256, cert: HELD, rounds: "2 of 3"}
  - {id: i129-capture, issue: "#129", pr: 248, squash: a67f42a,  cert: HELD, rounds: "3 of 3 (ceiling)"}
  - {id: i87-lean,     issue: "#87",  pr: 250, squash: ee0aab1,  cert: HELD, rounds: "3 of 3 (ceiling)"}
  - {id: i125-eh15c,   issue: "#125 / EH-15-C", pr: 253, squash: 67c4d376, source_head: ecd477eb, cert: HELD, rounds: "3 of 3 (ceiling) + PR-review P1-P5"}
strict_p3_certified: false   # cycle-wide: quorum never reached (see What broke #1)
p3_exception: "certification HELD every slice; >=3 route-ready non-author certifying families never simultaneously available"
merge_authority: explicit maintainer merge authority per slice (recommendation_only manifests; maintainer merged)
harness_blocked_families:
  - "gemini via AGY — version-gated (AGY 1.0.8 < certifying 1.1.1) the entire cycle"
  - "glm via NeuralWatt/OpenCode — intermittent auth-401-403 / 429 / OpenCode tool-permission (route-ready by i125-eh15c D.2/D.5)"
re_adjudication_queue_open_items:
  - "strict-P3 certification of every HELD slice pending AGY >= 1.1.1 + reliable GLM route"
post_d6_change_disposition: "i125-eh15c had one post-board maintainer PR-review falsification pass (P1-P5), addressed as local corrections; NOT a Round 4"
```

## Context (2 sentences)

The post-v2.0.2 backlog-close cycle drove Moves 0–6 strictly one slice at a time; Move 6 shipped the seven remaining implementation slices, closing issues #94, #138, #123, #124, #129, #87, and #125 and completing EH-12 and EH-15-C. Every Move 6 board ran advisory / provider-limited and **certification was HELD** on every slice — no slice claimed strict-P3 certification.

## Metrics

- **Phases executed:** A → B.1 → C → D.2 → D.5 → D.6 per slice (light slices ran a reduced advisory arc); D.6 universal.
- **Slices merged:** 7 of 7 (PRs #239/#241/#243/#245/#248/#250/#253). Move 6 COMPLETE.
- **Issues closed:** 7 (#94, #138, #123, #124, #129, #87, #125). EH-12 + EH-15-C complete.
- **External review rounds:** 0 (i94-route, i123-tele) to 3 (i129-capture, i87-lean, i125-eh15c) per slice; **hard ceiling 3, never a Round 4** on any slice.
- **Strict-P3 certifications:** **0** — quorum never reached; every slice certification **HELD**.
- **Real defects caught pre-merge (i125-eh15c board + PR-review):** codex B.1 (4 P2), D.2 (1 P2), maintainer PR-review (5 P2 / P1–P5) — all fixed and re-verified before/at merge.
- **verify-all.sh:** PASSED at every merged head (shellcheck + opt-in NeuralWatt probe skipped by environment).

## What worked (with evidence)

- **Strict one-slice-at-a-time sequencing.** *Evidence:* the 2026-07-12 maintainer ruling (`post-v2.0.1-sequencing-roadmap.md`) held for all 7 slices; no cross-move parallelism, no concurrent boards, clean per-slice immutable targets. *Generalizable?* Yes — it made every board target and every closeout unambiguous.
- **Advisory-but-honest boards under provider limits.** *Evidence:* every slice ran the real dispatch harness (`dispatch-family-review.sh` / verbatim `.raw` captures), never simulated a provider, and recorded truthful HELD outcomes (i129-capture, i87-lean, i125-eh15c). *Generalizable?* Yes — the three-outcome feasibility model (addendum-3) let work proceed with certification explicitly held rather than faking a quorum.
- **AST over grep for the raw-connect guard (i125-eh15c).** *Evidence:* `scripts/grep-code-only.sh`/`strip_comments.py` force-count docstrings/strings; the AST scanner eliminated that false-positive class and closed the shell-heredoc bypass. *Generalizable?* Yes — prose-tolerant guards should parse, not grep.

## What broke (with evidence)

- **Strict-P3 quorum was never reachable this cycle.** *Evidence:* gemini/AGY was version-gated (AGY 1.0.8 < certifying 1.1.1) throughout; GLM/NeuralWatt was intermittently auth/429/permission-blocked; codex was the only consistently route-ready certifying family. *Root cause:* provider capability + credentials, not framework logic. *Mitigation applied:* certification HELD on every slice; feasibility recorded per seat. *Framework update:* the fresh continuation prompt freezes AGY ≥ 1.1.1 as the certifying-Gemini gate and names credential provisioning as a cycle prerequisite.
- **A promoted guard's binding model was initially unsound (i125-eh15c).** *Evidence:* the maintainer PR-review (P3) reproduced parameter-shadow / backward-alias / post-import-rebind false positives from a module-wide monotonic fixpoint. *Root cause:* the fixpoint ignored lexical scope + statement order. *Mitigation:* replaced with scope- and order-aware resolution; negative controls added. *Framework update:* a promoted global lint must have zero benign-corpus hits — verify against a scope/shadowing adversary before promotion.
- **Doc-of-record drift between trackers.** *Evidence:* `implementation.md` Status Summary lagged the roadmap (stopped at #124); `CHANGELOG.md` Unreleased never listed the Move 6 PRs. *Root cause:* per-slice closeouts updated the slice tracker + roadmap but not the summary prose / CHANGELOG. *Mitigation:* this cycle closeout reconciles all four. *Framework update:* add the CHANGELOG + Status-Summary to the per-slice closeout checklist.

## Surprises

- **A single route-ready family (codex) still produced a high-value adversarial arc.** *Evidence:* codex's i125-eh15c arc (Request changes → Request changes → Approve) plus the maintainer PR-review caught 10 real P1/P2 defects. *Implication:* advisory-but-real review has genuine defect-finding value even when quorum (and therefore certification) is out of reach.
- **The maintainer PR-review falsification pass out-found the board on the final slice.** *Evidence:* 5 fresh reproducible defects on a head two families had already approved. *Implication:* a human falsification pass remains a load-bearing net even after an advisory board approves; it is explicitly NOT a lifecycle round.

## Framework learnings (v1.3+ — 7 subsections, required)

### 1. Token-fill friction
None material this cycle. Manifest schema `2.1.0` was stable across all 7 slices; `verify-frontmatter`/`verify-tokens` stayed green. Minor: the `manifests/` (deliverable) vs `manifest/` (schema/policy) directory split is a recurring first-authoring stumble — documented, not a token issue.

### 2. Template gaps
None observed this run. Template 08 (retro), Template 24 (meta-orchestrator kickoff), and the 2.1.0 manifest carried all seven slices. The advisory / provider-limited posture was expressible via existing frontmatter (`merge_authority.mode: recommendation_only`, feasibility records) without a template change.

### 3. Multi-family dispatch friction
**The dominant friction of the cycle.** Across all 7 slices, a ≥3 route-ready non-author certifying quorum was never simultaneously available: gemini/AGY version-gated (1.0.8 < 1.1.1), GLM/NeuralWatt intermittently auth-401-403 / HTTP-429 / OpenCode-tool-permission-blocked, codex the lone reliable certifying seat (and occasionally timed out on heavy prompts — the #87 failure mode the i87-lean lean-prompt mode addresses). Every board was therefore advisory and every certification HELD.

### 4. Verify-script accuracy
`grep-code-only.sh`/`strip_comments.py` force-count docstrings/strings/heredoc bodies (correct for scope-lock, wrong for a prose-tolerant guard) — i125-eh15c moved to an AST scanner. The EH-12 `python_fixtures=()` runner has a hardcoded `expected_order` coupling in `examples/eh12-runner-order-fixture.sh`; the EH-15-B `checks=()` wrapper model avoids it. `verify-changed-path-scope.sh` flags untracked working-tree files (e.g. a regenerated `Ontos_Context_Map.md`) — clean the tree before the gate.

### 5. Manifest / schema ergonomics
Adequate. The exact-path scope lock (`allowed_paths` + `allowed_path_patterns` + `forbidden_paths` + frozen-surface `git diff --quiet` cardinality assertions) worked well for keeping each slice inside its boundary. One ergonomic gap: `G-verdict-1`-style gates that only `test -f` the spec/tracker are vacuous — bind them to a substantive artifact (i125-eh15c's now `grep`s `board_outcome: HELD`).

### 6. Concrete v(N+1) recommendations (ranked)
1. **Target: provider capability (operational).** Change: provision **AGY ≥ 1.1.1** and reliable GLM/NeuralWatt (or attested-GLM) credentials before the next certifying board. Rationale: the single largest lever — it converts every HELD slice's advisory board into a possible strict-P3 quorum and directly unblocks #150/#207, the #205 completion, and the #149/#153 grandfather board.
2. **Target: per-slice closeout checklist (`framework.md`/playbook).** Change: add "reconcile CHANGELOG Unreleased + implementation.md Status Summary" to the closeout steps. Rationale: this cycle accumulated doc-of-record drift that the cycle closeout had to sweep.
3. **Target: EH-15-C promotion discipline (`review-harness-hardening-proposal.md`).** Change: require a promoted global lint to pass a scope/shadowing adversarial pass (parameter shadow, rebind, backward alias) with zero benign hits before promotion. Rationale: i125-eh15c's first binding model false-positived on all three.
4. **Target: `docs/specs` round-ceiling wording.** Change: state the per-cycle review-round ceiling as an explicit standing constraint in the orchestrator prompt (done here). Rationale: the ceiling is a cycle convention (`i150-token` ran to Round 4 in an earlier cycle), not a framework constant.

### 7. Parallel-execution friction (v1.3+)
Sequential run; N/A. The maintainer's strict one-slice-at-a-time ruling was in force for the whole cycle — no parallel worktrees, no concurrent boards. (Multiple worktrees existed for isolation, but only one slice was ever in flight.)

## Recommended framework updates

1. **`framework.md` / playbook closeout checklist** — add CHANGELOG-Unreleased + implementation.md Status-Summary reconciliation to every slice closeout (see learning #2/#6).
2. **`review-harness-hardening-proposal.md` (EH-15-C bar)** — add "zero benign hits under a scope/shadowing adversary" to the promotion bar (learning #6.3).
3. **Orchestrator prompt standing constraints** — freeze the explicit 3-round ceiling + AGY ≥ 1.1.1 certifying gate as prose (done in the superseding prompt).

## Recommended manifest inheritance

- Carry the exact-path scope lock + frozen-surface `git diff --quiet` cardinality assertions + the credential-free `env -u NEURALWATT_API_KEY -u NEURALWATT_BASE_URL bash scripts/verify-all.sh` gate into every future slice manifest — they held cleanly all cycle.
- Carry the advisory / provider-limited posture fields (feasibility record + empty `lifecycle_receipt_inventory_path` when quorum is unmet) so HELD outcomes stay truthful.

## Open items

- **11 scoped issues remain open/deferred** — see the Move 6 cycle closure report (`docs/v2/handoffs/2026-07-23_move-6-cycle-closure-report.md`) for the full audit + classification. Summary: design-only #66/#208/#214; maintainer-deferred #126/#149/#153/#206; merged-but-open (cert HELD) #150/#205/#207; blocked-on-shipped-defect #198.
- **Certification debt:** every Move 6 slice merged HELD; converting HELD → certified is gated on provider capability (AGY ≥ 1.1.1 + GLM route). Tracked as re-adjudication.
- **Board debt (V2-I127)** flagged in the roadmap risks remains for a future cycle.
