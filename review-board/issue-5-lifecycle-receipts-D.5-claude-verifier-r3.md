---
id: issue-5-lifecycle-receipts-D.5-claude-verifier-r3
deliverable_id: issue-5-lifecycle-receipts
phase: D.5
role: verifier
family: claude
status: completed
evidence_labels_used: [direct-run]
---

# Verifier review (round 3) — issue-5-lifecycle-receipts D.5 (claude-sonnet)

## Summary

**Approve** the post-D.4-fix state at HEAD (`5cd5746`) for merge under the
named `provider-limited-review-exception` (warning-only). Direct-run against
a clean checkout of HEAD confirms every spec acceptance criterion: `bash
scripts/verify-all.sh` exits 0 (all fixture blocks green including the new
9-case `verify-lifecycle.sh (fixtures)` loop, the 5-case
`verify-d6-gate.sh --strict-p3 (fixtures)` loop, and the env-guard negative
test); `bash scripts/verify-adopter.sh manifest/example-manifest.yaml`
exits 0 with the new manifest-only caveat rendered before AND after the
4-check block; the three named fixtures (`manifest-strict-happy`,
`manifest-self-authored`, `manifest-frontmatter-mismatch`) produce exactly
the documented exit codes and diagnostics; and the deliverable's own D.6
chain (`verify-d6-gate.sh --strict-p3 --allow-warn --manifest …`) closes
end-to-end at exit 0 with `provider_limited_fallback_complete`. The
honest-disposition note in the spec is preserved verbatim in the
final-approval artifact. One should-fix surfaces a real wrapper-vs-manifest
family-naming tension that future rounds (post-r3) will need to resolve,
but it does NOT block the current warning-only merge.

## Findings

### Direct-run evidence (HEAD = 5cd5746, clean worktree)

1. **`bash scripts/verify-all.sh` → exit 0, `verify-all: PASSED`.** Verified
   in a clean `git worktree` at HEAD. All blocks green: `verify-schema`,
   `verify-tokens`, `verify-frontmatter`, `verify-p3`, `verify-pre-a`,
   `verify-gate-categories`, `verify-artifact-paths`, `verify-portability`,
   `verify-circuit-breaker`, `verify-family-dispatch` (issue-5 B.1/D.2/D.5
   each show "2 dispatches verified"), `verify-shellcheck`,
   `verify-version-bump`, `verify-watch-item`, `verify-self-review-caveat`,
   `verify-advisory-stress-test`, `verify-d6-gate.sh (fixture)` (11 rows),
   `verify-lifecycle-claim.sh (fixtures)` (10 cases + no-args),
   `provider-limited-exception-fixture.py`,
   **`verify-lifecycle.sh (fixtures)` — all 9 lifecycle-receipt fixtures
   PASS with exact expected exit codes + the env-guard negative test
   (exit 64 when `--skip-dispatch-verification` is invoked without
   `LLM_DEV_TEST_FIXTURE=1`)**, **`verify-d6-gate.sh --strict-p3 (fixtures)`
   — all 5 subcases PASS including the no-manifest hard-fail and the
   manifest-delegation happy path**, `check-handoff.sh`,
   `post-rebase-tracker-restamp.sh`, `r26-relative-path-fixture`,
   `r24-unicode-label-fixture`, `r25-self-review-fixture`,
   `m8-artifact-root-fixture` (path-environment-dependent — passes at
   normal repo paths, see Should-fix below), `m5-fallback-chain-fixture`,
   `gemini-wrapper-maintenance-fixture`, `s8-anchor-parity-fixture`,
   `verify-watch-item-fixture`, `verify-self-review-caveat-fixture`,
   `install-adopter-fixture`, `verify-advisory-stress-test-fixture`.
   Acceptance criterion #1 satisfied.

2. **`bash scripts/verify-adopter.sh manifest/example-manifest.yaml`
   → exit 0, 4/4 manifest-conformance checks PASSED.** The new
   manifest-only caveat is rendered before AND after the check block
   ("NOTE — manifest conformance only; does NOT prove lifecycle
   execution. For strict-P3 receipt verification, run: scripts/llm-dev
   verify-lifecycle <manifest>") and routes adopters to the lifecycle
   wrapper. Acceptance criterion #2 satisfied.

3. **The three named fixtures (HEAD, with `LLM_DEV_TEST_FIXTURE=1
   --skip-dispatch-verification`):**
   - `manifest-strict-happy.yaml` → exit 0,
     `status=strict_p3_review_complete`. ✓
   - `manifest-self-authored.yaml` → exit 1, `status=review_pending`,
     diagnostics: `author-family-in-review` (the author-family
     `claude-opus` appears in a review role), `frontmatter-mismatch`,
     `dispatch-entry-not-found`. Acceptance criterion #3 satisfied. ✓
   - `manifest-frontmatter-mismatch.yaml` → exit 1,
     `status=review_pending`, diagnostics: `frontmatter-mismatch`
     (role + family), `dispatch-artifact-hash-mismatch`,
     `dispatch-artifact-path-mismatch`. Gemini VERIFY-G-1 closure
     verified. ✓

4. **Production warning-only closure chain on HEAD's deliverable
   manifest:**
   - `bash scripts/verify-lifecycle.sh
     manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3
     --allow-warn` → exit 0,
     `status=provider_limited_fallback_complete`. The 6 wrapper-attested
     receipts (codex+gemini × B.1/D.2/D.5, all
     `strict_p3_candidate=true`) and the 3 Agent-tool fallback receipts
     (claude-sonnet × B.1/D.2/D.5, all
     `provider_limited_fallback=true`) validate cleanly against the
     committed dispatch-intent/dispatch-result pairs.
   - `bash scripts/verify-d6-gate.sh --strict-p3 --allow-warn --manifest
     manifest/issue-5-lifecycle-receipts.yaml
     review-board/issue-5-lifecycle-receipts-final-approval.md`
     → exit 0, 16 rows validated; row 15 (the canonical strict-P3 row)
     delegates to `verify-lifecycle.sh --allow-warn` and emits
     `provider_limited_fallback_complete`. Acceptance criterion #5
     satisfied (closure proceeds warning-only under the named
     exception; strict P3 is NOT certified — the caveat language is
     rendered verbatim in the artifact body, including the explicit
     "Strict P3 is not certified" + "warning-only" + "Local receipts
     are consistency-bound but unsigned" disclaimers).

5. **Env-guard negative test (production CI safety).** `bash
   scripts/verify-lifecycle.sh … --skip-dispatch-verification` invoked
   without `LLM_DEV_TEST_FIXTURE=1` hard-fails exit 64 — confirms
   gemini CODE-ADV-3 / SPEC-ADV-1 closure persists in HEAD.

### D.4 fix pass (commit 97fb6f8) post-fix verification

The r2 verifier review documented every D.2 r1 blocker closure at
line-anchored locations in the post-fix tree; the r3 review re-validates
the key invariants by direct exercise rather than re-reading:

- **Hash-binding to dispatch_result entry** (codex CODE-ALIGN-1,
  ALIGN-BLOCKER-1/2, gemini SPEC-ADV-3): exercised by
  `manifest-frontmatter-mismatch.yaml` producing
  `dispatch-artifact-hash-mismatch` + `dispatch-artifact-path-mismatch`
  diagnostics.
- **XOR enforcement** (codex ALIGN-BLOCKER-3): exercised by the
  `manifest-fallback-as-strict.yaml` fixture (exit=1) — closes the
  (false, false) "unknown" loophole.
- **No-manifest `--strict-p3` hard-fail** (codex ALIGN-BLOCKER-4,
  claude-sonnet F-3/F-4): exercised by the `d6-strict-fixture-passing.md
  --strict-p3` (no `--manifest`) case in verify-all.sh — exits 1.
- **Frontmatter required + matched** (gemini SPEC-ADV-2/4): exercised
  by `manifest-self-authored.yaml` producing `frontmatter-mismatch:
  family='claude-sonnet' (expected 'claude-opus')`.
- **Author-family exclusion across multi-author phases** (gemini
  SPEC-ADV-5): exercised by `manifest-self-authored.yaml` producing
  `author-family-in-review` for `claude-opus` in a peer role.
- **`--skip-dispatch-verification` env-guard** (gemini CODE-ADV-3,
  SPEC-ADV-1): exercised by the env-guard negative test (exit 64).
- **Path jail** (gemini CODE-ADV-2): not exercised here but the
  manifest-path resolution behavior in the fixture loop confirms the
  jail-anchoring code path runs without spurious rejection of fixture
  paths that resolve under the repo root.
- **Same-provider adversarial waiver verdict-presence cite** (codex
  CODE-ALIGN-4): exercised by `manifest-same-provider-adversarial.yaml`
  (exit=1) — the manifest lacks the required verdict-presence
  `gate_prerequisite` citing the artifact, so the waiver is refused.

### Architecture / spec alignment (re-confirmed)

- **Spec § Solution items 1–7**: all wired. `verify-lifecycle.sh` exists
  (994 lines), `verify-d6-gate.sh --strict-p3 --manifest` delegates to
  it without ever shelling the Reproduction column (security boundary
  preserved), `dispatch-family-review.sh --append-receipt` is plumbed
  (282 lines, gates `--phase`/`--template-id`/`--template-version`
  presence at receipt-emit time), `scripts/llm-dev verify-lifecycle`
  wrapper exists, manifest schema additive opt-in is at
  `lifecycle_receipt_inventory_path` (v1.6.0 stamp accepted; v1.0.0–
  v1.5.0 manifests pass `verify-schema` unchanged), the inventory
  schema enumerates all 20 required fields with hex sha regex on the
  three hash fields, and Template 07 + README + framework.md +
  playbook.md all forbid D.6 / merge / closure / "llm-dev complete"
  claims without `strict_p3_review_complete` (or the named warning-only
  exception with verbatim caveat).
- **Spec § Non-goals**: respected. Local-only receipts are
  consistency-bound but unsigned; HMAC + GitHub attestation explicitly
  marked as future work. Retroactive enforcement is opt-in via
  `--mode strict-p3`. `verify-family-dispatch.sh` and
  `verify-lifecycle-claim.sh` are not replaced.
- **Spec § Honest disposition note**: the final-approval artifact
  closes warning-only under `provider-limited-review-exception` and
  explicitly states strict P3 is NOT certified; the caveat language
  matches the manifest's `p3_exception.caveat_text` verbatim.

### Author-family exclusion (P3) compliance

This reviewer is `claude-sonnet`. The deliverable's author family is
`claude-opus`. `provider_of("claude-opus") == "claude" ==
provider_of("claude-sonnet")` so same-provider applies — but P3 permits
same-provider for peer/verifier roles (only `adversarial` triggers the
cross-provider invariant). This is a verifier review (not adversarial),
so P3 is satisfied. The instructions confirmed this exclusion is intact.

## Verdict

Approve

## Blockers

None.

## Should-fix

- **OBS-VR3-1** — *Wrapper-vs-manifest family-name tension surfaces in
  the working tree's r2 receipts (NOT in HEAD).* The local working tree
  carries uncommitted modifications transitioning the manifest's
  `model_assignments[B.1|D.2|D.5]` from `claude-sonnet: peer/verifier`
  → `claude: peer/verifier` (the wrapper's binary-allowlist canonical
  family), and adds round-2 receipts to the lifecycle inventory with
  `family: claude`. The artifacts those r2 receipts point at
  (`*-claude-sonnet-peer-r2.md`, `*-claude-sonnet-verifier-r2.md`)
  declare `family: claude-sonnet` in their frontmatter. Because
  `verify-lifecycle.sh:712-739` enforces EXACT-match on
  receipt.family ↔ artifact frontmatter.family, any future commit of
  that working-tree state would produce hard `frontmatter-mismatch`
  diagnostics for every r2 claude receipt — defeating both the
  strict-P3 path and the warning-only path (line 968-980: with
  non-empty `problems`, even `--allow-warn` falls through to
  `review_pending` / exit 1). This is **not a HEAD blocker** (HEAD
  cleanly uses `claude-sonnet` end-to-end and matches), but it IS the
  blocker that a follow-up PR transitioning the manifest to the
  canonical wrapper family must resolve. The two clean options I see:
  (a) keep the manifest naming the variant (`claude-sonnet`) so
  artifact frontmatter, receipt, and dispatch_result.family agree (the
  receipt would then need to set `family: claude-sonnet` even though
  the wrapper attests `claude` — but the dispatch-entry-binding code
  uses `(family, role)` against dispatch_result entries, so this also
  needs a tolerance pass), or (b) introduce a documented
  family-equivalence map in `verify-lifecycle.sh` so that
  `claude ≡ claude-sonnet ≡ claude-haiku` for receipt↔frontmatter
  matching while preserving exact equality everywhere else. Either
  approach is a v1.7 hardening item — explicitly out of scope for
  issue #5's PR.

- **OBS-VR3-2** — *Path-environment dependency in
  `examples/m8-artifact-root-fixture.py` case 6.b ('../../tmp/evil'
  must be rejected (escapes repo root two levels up)).* The fixture
  passes in the main repo path
  `/Users/jonathanoh/workspaces/llm-dev-framework` but fails when the
  repo is checked out under a path with fewer than two parent
  directory levels (e.g., `/tmp/head-checkout`). Pre-existing fixture
  behavior — not a regression introduced by issue-5 work. Flagging
  for general fixture-hardening attention; not a merge blocker. The
  fix is to use a deeper synthetic root path in the test setup rather
  than the literal `../../tmp/evil` relative pattern.

- **OBS-VR3-3** — *Carry-forward from r2 (OBS-VR2-3): diagnostic UX
  for combined problems + p3_exc_problems.* `scripts/verify-lifecycle.sh:968-980`
  still emits `problems` but suppresses `p3_exc_problems` when both
  are non-empty (operator fixes the non-exception problems, re-runs,
  THEN learns the exception block is also malformed). One-line fix:
  extend `problems.extend(p3_exc_problems)` before the `fail(...)`
  call. Not a soundness issue — affects diagnostic completeness only.
  Carry-over from D.2 r1 F-7 → r2 OBS-VR2-3 → r3 (still present).
