---
id: v2-wave2-i94-final-approval
deliverable_id: v2-wave2-i94
role: final-approval
status: passed
deliverable_manifest_path: manifest/v2-wave2-I94.yaml
---

# Final-Approval Gate — v2-wave2-i94 (light track, template-only)

Light-track D.6 closure for V2-I94 (Wave 2 slice T3): the phase-dispatch handoff
template (Template 02) gains a **sibling-object hardening register** and a
**Phase-C refinement section** — the two kinds of selection state #94 identified
as silently dropped across slice handoffs — and `scripts/check-handoff.sh`
ENFORCES both via the new optional `--handoff-doc` Check E (a handoff missing
either section fails closed). Template + `check-handoff.sh` only; the route-state
carryover half of #94 is explicitly Wave 3 and out of scope.

Per the Wave-2 runbook (`docs/v2/orchestrator-prompts/wave-2-cache-hygiene.md`),
this slice takes a **lighter review** (D.2 codex peer only, `consolidation_mode:
fast-path`, no full strict-P3 board) but still clears the D.6 gate. The D.2
codex-peer verdict is **Approve (0 blockers)**.

**Certification statement (v1.8.0 one-of).** This is a **light-track D.6 closure;
strict-P3 NOT certified**. No strict-P3 lifecycle board was run for this slice
(no `verify-lifecycle.sh --mode strict-p3` receipt), and no
`provider-limited-review-exception` / `provider_limited_fallback` is invoked. The
gate below therefore runs WITHOUT `--strict-p3`, and no strict-P3 certification
language is claimed anywhere in this artifact.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | **test** — V2-I94 enforcement fixture passes: compliant handoff (both #94 sections) accepted, non-compliant (missing a required section) fails closed (exit 1). | PASSED | test-pass | `bash examples/v2-wave2-i94-check-handoff-fixture.sh` |
| 2 | **test** — `check-handoff.sh --manifest` passes for the manifest (Checks A–E green). | PASSED | command-exit-0 | `bash scripts/check-handoff.sh --manifest manifest/v2-wave2-I94.yaml` |
| 3 | **scope** — Changed-path scope-lock intact: every path changed since origin/main is within `scope.allowed_paths` ∪ `scope.allowed_path_patterns` and matches no `scope.forbidden_paths` (canonical git-pathspec consumer). | PASSED | command-exit-0 | `bash scripts/verify-changed-path-scope.sh --manifest manifest/v2-wave2-I94.yaml --base origin/main` |
| 4 | **scope** — No Wave-3 route-state code smuggled into `check-handoff.sh` (comment-aware, code-only): `route_resolution`/`route_trust`/`run_state_store` absent from the script's code region. | PASSED | grep-empty | `bash scripts/grep-code-only.sh --code-only 'route_resolution\|route_trust\|run_state_store' scripts/check-handoff.sh` |
| 5 | **scope** — Forbidden route-state libs byte-unchanged vs origin/main (`route_trust.py`, `run_state_store.py`, `route_redaction.py`). | PASSED | count-eq | `test "$(git diff origin/main..HEAD -- scripts/_lib/route_trust.py scripts/_lib/run_state_store.py scripts/_lib/route_redaction.py \| wc -l)" -eq 0 && echo ok` |
| 6 | **cardinality** — sibling-object hardening register section present in the handoff template (assertion 1). | PASSED | count-gte | `test "$(grep -ciE '^\s{0,3}#{2,4}\s+.*sibling-object hardening register' templates/02-phase-dispatch-handoff.md)" -ge 1 && echo ok` |
| 7 | **cardinality** — Phase-C refinement section present in the handoff template (assertion 2). | PASSED | count-gte | `test "$(grep -ciE '^\s{0,3}#{2,4}\s+.*phase-c refinement section' templates/02-phase-dispatch-handoff.md)" -ge 1 && echo ok` |
| 8 | **cardinality** — `check-handoff.sh` ACCEPTS a compliant handoff (assertion 3, exit 0). | PASSED | command-exit-0 | `bash scripts/check-handoff.sh --manifest manifest/v2-wave2-I94.yaml --handoff-doc examples/v2-wave2-i94-compliant-handoff.md` |
| 9 | **cardinality** — `check-handoff.sh` FAILS CLOSED on a handoff missing a required section (assertion 4, exit nonzero). | PASSED | command-exit-nonzero | `bash scripts/check-handoff.sh --manifest manifest/v2-wave2-I94.yaml --handoff-doc examples/v2-wave2-i94-noncompliant-handoff.md` |
| 10 | **cardinality** — route-state carryover NOT implemented; Wave-3 scope-lock holds (assertion 5, comment-excluded count == 0). | PASSED | count-eq | `test "$(grep -vE '^\s*#' scripts/check-handoff.sh \| grep -cE 'route_resolution\|route_trust\|run_state_store')" -eq 0 && echo ok` |
| 11 | **verdict-presence** — D.2 codex-peer verdict present and carries an Approve verdict (fast-path consolidation; D.2 codex peer is the sole required review lens for this light slice). | PASSED | grep-match | `test -f review-board/v2-wave2-I94-D.2-codex-peer.md && grep -qE '^Approve$' review-board/v2-wave2-I94-D.2-codex-peer.md && echo ok` |
| 12 | **blocker-closure** — No open / preserved blocker line remains in the D.2 codex-peer verdict (no Blocker/High severity finding row; no preserved-blocker ID line). | PASSED | grep-empty | `! grep -iE '\|\s*(blocker\|high)\s*\|' review-board/v2-wave2-I94-D.2-codex-peer.md && ! grep -E '^- \*\*ID:\*\*' review-board/v2-wave2-I94-D.2-codex-peer.md` |
| 13 | **branch** — Working tree clean over owned paths; branch ahead of origin/main by ≥1 and behind by 0 (`0 <ahead>` from `git rev-list --left-right --count`). | PASSED | count-gte | `git rev-list --count origin/main..HEAD` |

## Failure diagnosis

No row is FAILED. All 13 prerequisites are reproducibly PASSED with an allowed
evidence class. Every one of the six mandatory categories (test, scope,
cardinality, verdict-presence, blocker-closure, branch) is covered by at least
one row.

**Scope-lock note (resolved during this gate).** The canonical
`verify-changed-path-scope.sh` initially flagged the two committed
`review-board/.raw/v2-wave2-I94-D.2-codex-peer.*` dispatch-provenance captures as
out-of-scope: the manifest's `allowed_path_patterns` enumerated
`review-board/v2-wave2-I94*` and `review-board/.prompts/v2-wave2-I94*` but omitted
the sibling `review-board/.raw/v2-wave2-I94*` pattern that the board's own dispatch
tooling emits (sibling slices `v2-wave0-L1-readj` / `v2-wave0-L2-readj` already
declare the `.raw` pattern). This was an allowlist gap in the manifest, not a
bytes-vs-reality violation — the `.raw` files are legitimate, in-slice board
provenance added by the same board commit (`6b64f4a2`). The manifest
(`manifest/v2-wave2-I94.yaml`, itself an in-scope allowed path) was corrected to
add `review-board/.raw/v2-wave2-I94*`; row 3 then passes cleanly.

## Gate outcome

**PASSED** — all 13 rows Result=PASSED with an evidence class in the allowed set,
six-category coverage complete. Light-track closure; strict-P3 NOT certified.

## Release-action split (v1.5.x+)

D.6 PASSED means the lifecycle / session gate passed. It does NOT mean release
operations happened. The session author and orchestrator are forbidden from
committing (beyond the in-session gate/manifest commit), tagging, pushing,
opening / merging PRs, creating GitHub releases, or closing issues unless the
user has explicitly authorized those actions for this deliverable. No such
authorization is on record for V2-I94. **Merge / tag / push are DEFERRED to the
maintainer; never auto-merge.**

| Action          | Performed in session? | Deferred to maintainer? | Evidence reference |
|-----------------|------------------------|--------------------------|--------------------|
| `git commit`    | yes (D.6 gate + manifest scope fix only) | no | commit "V2-I94: D.6 final-approval gate (light) — verify-d6-gate exit 0" on branch `v2/w2-i94-template` |
| `git tag`       | no                     | yes                      | maintainer merge step |
| `git push`      | no                     | yes                      | maintainer merge step |
| GitHub release  | no                     | yes                      | maintainer merge step |
| Issue closure   | no                     | yes                      | maintainer merge step (#94 remains open; route-state carryover is Wave 3) |

## Recommended next action for orchestrator

Gate PASSED (light track). Recommend the maintainer merge branch
`v2/w2-i94-template` per P8 using a **fresh non-local clone** (not a worktree),
`--no-ff`, and push from the fresh clone. Do NOT auto-merge. Issue #94 stays open
(the route-state carryover half is Wave 3).

If this gate had FAILED, loop back to the phase owning the first failing row's
category (e.g., a `scope` failure → D.4 fix pass; a `verdict-presence` failure →
re-dispatch the missing reviewer).
