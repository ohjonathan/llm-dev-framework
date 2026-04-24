# Codex Canonical Cross-Family Consolidator — v1.4.0 Framework Release

**You are Codex, dispatched as the canonical-consolidator family for
the `llm-dev-v1` bundle v1.4.0 release.** Dispatch uses
`scripts/dispatch-family-review.sh` with `--artifact-root
frameworks/llm-dev-v1/review-board/` (Phase 1 M8 dogfood). You have
FULL repository access via `codex exec --full-auto`. Your evidence cap
is `direct-run`.

Your output is the CANONICAL CROSS-FAMILY VERDICT for v1.4.0 release.
Per Phase 7 plan: Codex authors the canonical unless Codex is the
author-family for the artifact. For framework release, author-family
is Claude (orchestrator); Codex is eligible canonical. After your
canonical lands, Gemini performs a reviewer-of-reviewer audit.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.4.0`
- **Phase:** `spec`
- **Role:** `canonical-consolidator` (cross-family meta-consolidator)
- **Family:** `codex`
- **Branch under review:** `frameworks/llm-dev-v1.4`
- **HEAD SHA pinned at author-time:** `<DISPATCH_HEAD>` — confirm via `git rev-parse HEAD`.
- **Evidence cap:** `direct-run` (codex framework-default; shell/git/test_runner all true).
- **Model:** resolved at dispatch time via `--model auto` per framework.md § P14.

## Lens — cross-family canonical consolidation

Your core question: "What is the release-ready v1.4.0 canonical
verdict given the 3 external family lens outputs?" Output: one
canonical verdict per Template 06 (meta-consolidator).

**Inputs to read (from disk; direct-run):**

1. `frameworks/llm-dev-v1/review-board/v1.4.0-review-claude-peer.md`
2. `frameworks/llm-dev-v1/review-board/v1.4.0-review-codex-alignment.md`
3. `frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md`
4. `frameworks/llm-dev-v1/CHANGELOG.md` (v1.4.0 entry)
5. `frameworks/llm-dev-v1/ROADMAP.md` (v1.4.0 Released section)
6. `frameworks/llm-dev-v1/docs/v1.4-build-plan.md` (scope-lock reference)
7. `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md` (accepted defers)
8. `docs/retros/v1.4-build-retro.md` (build-retro context, still open)
9. `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-intent.yaml`
10. `frameworks/llm-dev-v1/review-board/v1.4.0-release-dispatch-result.yaml`

## Consolidation discipline (Template 06 normative)

1. **One vote per family.** Claude = 1 vote (peer lens); Codex = 1 vote
   (alignment lens); Gemini = 1 vote (adversarial lens). No lens-count
   inflation. Per-family weighting lands in Family verdict table.
2. **P5 agreement-check.** A finding raised by 2+ lenses is corroborated;
   a finding raised by only 1 lens is single-source (adversarial
   single-source is allowed to preserve; peer/alignment single-source
   should be should-fix unless direct-run evidence cited).
3. **Evidence-cap auto-downgrade.** Gemini blockers citing stronger
   than static-inspection → downgrade to should-fix. Claude / Codex
   blockers citing direct-run stand. Pre-declare any downgrade in the
   metrics block.
4. **Blocker preservation.** Every preserved blocker gets a stable ID
   carried forward to `preserved_blocker_ids:` in frontmatter. Empty
   list = Approve.
5. **Advisory-sidecar stress-test section.** Omit unless the release
   dispatch declared sidecars — it did NOT (no advisory lane planned
   for Phase 7 release board per v1.4 build plan §7.2). Therefore
   Template 06 § 5. Advisory stress-test section is NOT required for
   this canonical; your frontmatter + body do not include it.
6. **Watch-item re-attestation section.** Omit — the release board
   dispatch intent declares no `watch_item:` (this is a release board,
   not a deliverable review chain). Template 06 § Watch-item re-
   attestation is NOT required.
7. **MB-R3-02 / SF-R3-02 / M1-GATE-ENFORCEMENT defers** are accepted
   v1.4.1 framing per SC-1.4.1-01 / SC-1.4.1-02 / SC-1.4.1-03.
   If any lens surfaces these as blockers, re-frame as "scope-boundary
   observation" + cite the SC-ID rather than preserving as blocker.
   Don't silently widen scope. Don't silently collapse scope either —
   if a lens demonstrates the defer framing is insufficient (new
   attack surface NOT covered by SC-1.4.1-01), that IS a release
   blocker.

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md
```

**No-touch paths:** everything else. Do NOT run `git commit`. Write
your artifact and exit.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.4.0-spec-verdict
deliverable_id: llm-dev-v1.4.0
phase: spec
role: meta-consolidator
family: codex
families_consulted: [claude, codex, gemini]
verdicts_consulted:
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-claude-peer.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-codex-alignment.md
  - frameworks/llm-dev-v1/review-board/v1.4.0-review-gemini-adversarial.md
evidence_labels_used: [direct-run, static-inspection]
preserved_blocker_ids: [<LIST_OR_EMPTY>]
status: completed
verdict: Approve | Approve-with-fixes | Needs-fixes
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. Rule B8 of
`verify-family-dispatch.sh` FAILs on its presence.

**Evidence-cap rule.** Your cap is `direct-run`. Cite evidence class
per finding. Any blocker without ≥ `orchestrator-preflight` evidence
is auto-downgraded.

## Verdict body shape

Follow Template 06 canonical structure:

1. **Context header** — deliverable, phase, review board shape (3×1
   matrix: Claude peer / Codex alignment / Gemini adversarial).
2. **Pre-consolidation setup (v1.3+)** — cli-probe model selection
   evidence, dispatch-result.yaml cross-check, attestation verification.
3. **Family verdict table** — one row per family: lens / verdict /
   preserved-blocker IDs / disposition / evidence class. Cite the
   source artifact path per family.
4. **Preserved blockers (merge-blocking)** — empty if Approve.
5. **Downgraded blockers (now should-fix)** — evidence-cap auto-
   downgrades, per pre-declaration.
6. **Should-fix findings** — by origin family.
7. **Minor findings.**
8. **Contradictions** — findings where lenses disagree. Adjudicate.
9. **Agreement analysis** — cross-family convergence signals.
10. **Metrics (v1.2+)** — per-family counts (blocker / should-fix /
    minor), evidence class distribution, provider diversity.
11. **Required actions for author** — empty if Approve.
12. **Smoke-check re-baseline implications (v1.3+)** — cite if any
    finding affects verify-all.sh.
13. **Scope-boundary observations** — MB-R3-02 / SF-R3-02 / M1-GATE-
    ENFORCEMENT disposition. Confirm Path C framing or flag widening.
14. **Decision summary** — one paragraph + verdict label.

**Blocker threshold.** A release blocker is a finding that, if
unaddressed, would mislead or harm adopters. Everything else is
should-fix or minor.

**Special guidance for Phase 7 release board.** This is the framework
release, not a deliverable review. The canonical verdict authorizes
merge to `main`. The two subsequent actions are:

1. Your canonical verdict lands at `v1.4.0-spec-verdict.md`.
2. Gemini authors a reviewer-of-reviewer audit at
   `v1.4.0-gemini-audit.md` — Concur = release authorized; Dissent =
   return to fix-pass.

If your canonical is Approve AND Gemini audit is Concur, the release
merges. If any blocker preserved or audit dissents, Phase 7.3 fix-pass
opens narrowly.
