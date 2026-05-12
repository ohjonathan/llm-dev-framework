---
id: issue-5-lifecycle-receipts-D.2-claude-sonnet-peer-r2
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: peer
family: claude-sonnet
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 2) — issue-5-lifecycle-receipts D.2 (claude-sonnet)

## Summary

**Approve.** The D.4 fix-pass commit 97fb6f8 addresses every r1 blocker from this reviewer (F-1 hollow operator precedence, F-2 mkdir/lock ordering, F-3 verify-all delegation gap) and every cross-family blocker codex and gemini flagged. The hash-binding to the cited `dispatch_result.yaml` entry (codex CODE-ALIGN-1 / ALIGN-BLOCKER-1+2 / gemini SPEC-ADV-3) is the single most-important soundness gain: a strict-P3 candidate now cannot point at an unrelated passing bundle. The XOR enforcement on `strict_p3_candidate` / `provider_limited_fallback` closes the "unknown" loophole (ALIGN-BLOCKER-3), the env-guard on `--skip-dispatch-verification` (CODE-ADV-3 / SPEC-ADV-1) prevents silent leakage into adopter CI, and the multi-author exclusion (SPEC-ADV-5) is conceptually correct. `bash scripts/verify-all.sh` exits 0 with the new strict-P3 fixture loop (9 lifecycle-receipt cases + the negative env-guard case + 5 d6-strict cases) all PASSED. Remaining findings are craft polish; none rise to blocker.

## Findings

### F-1, F-2, F-3 (r1 blockers) — resolved

- F-1 hollow operator-precedence: `verify-lifecycle.sh` 597-608 now flattens to `if field not in r → missing-field; elif field in SPECIAL_TYPED_FIELDS → continue; elif is_hollow → hollow-field`. Hollow values like `output_artifact_path: tbd` now produce diagnostics.
- F-2 mkdir/lock ordering: `dispatch-family-review.sh:1848` issues `mkdir -p "$(dirname "$append_receipt")"` before the `acquire_inv_lock` call at 1867. New inventory directories no longer fail with "could not acquire lock".
- F-3 verify-all delegation gap: `verify-all.sh:227` adds `examples/d6-strict-fixture-passing.md|--strict-p3 --skip-dispatch-verification --manifest examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml|0` which actually exercises the `verify-d6-gate.sh → verify-lifecycle.sh` delegation.

### F-4, F-5, F-6 (r1 should-fix) — resolved

- F-4 strict-p3-without-manifest: `verify-d6-gate.sh:330-332` now `exit 1` with a clear advisory citing `--manifest` and `deliverable_manifest_path` frontmatter alternatives. The footgun is closed.
- F-5 `--round` flag: `dispatch-family-review.sh:177` accepts `--round <n>`, validated `^[1-9][0-9]*$` at 228-231, defaults to 1, and the inventory uniqueness check at 1965-1980 includes round in the key. Multi-round deliverables can now append receipts mechanically.
- F-6 prompt/input-artifact SHA regex: `verify-lifecycle.sh:617-626` runs `normalize_sha` against `prompt_sha256` / `input_artifact_sha256` / `output_artifact_sha256`. Single-digit placeholders are rejected with `invalid-sha256`.

### F-7 (r1 should-fix) — NOT addressed (residual)

`verify-lifecycle.sh:968-980` still drops `p3_exc_problems` silently when `problems` is also non-empty. The `if fallback_seen and not p3_exc_problems and allow_warn: pass` block is a no-op — it neither emits the p3_exception diagnostics nor sets a flag for downstream output. An operator with a hash mismatch AND an invalid `p3_exception` block sees only the hash error, fixes it, then re-runs and sees the p3_exception error. Two-stage diagnostics on a known dual-failure shape.

### F-8 (r1 should-fix) — NOT addressed (residual)

`verify-lifecycle.sh:38` still reads `set -uo pipefail` (no `-e`) with no inline comment explaining the omission. The omission is internally consistent (all exits go through `sys.exit` from the Python heredoc), but a reader scanning siblings (which use `-euo pipefail`) is left guessing whether the diff is intentional.

### F-9 — Should-fix: `dispatch-family-review.sh` `--help` does not surface the issue-5 receipt flags

The script's `usage()` function (line 154) extracts the header comment block with `sed -n '2,60p' "$0" | sed 's/^# \{0,1\}//'`. The issue #5 `--append-receipt` documentation begins at line 141 — well outside the printed range. Running `bash scripts/dispatch-family-review.sh --help` produces zero mention of `--append-receipt`, `--phase`, `--template-id`, `--template-version`, or `--round`. An adopter trying to wire the strict-P3 receipt path learns of these flags only by reading the source. Either widen the `sed` range to cover the receipt-append section, or move the receipt-append docs into the printed band, or add a dedicated "Strict-P3 receipt append (issue #5):" stanza inside the header comment range.

### F-10 — Should-fix: `detect_repo_root` heuristic can mis-anchor for adopters whose manifest sits beside a `scripts/` directory

`verify-lifecycle.sh:270-285` walks up to 8 levels looking for any of `.git`, `manifest`, `scripts` as anchor markers. For an adopter manifest at `adopter-repo/manifests/foo.yaml`, the walk hits `adopter-repo/` first (which has `.git`) and anchors there — correct. But for an adopter manifest in a sub-project layout like `monorepo/projects/foo/manifest.yaml` where `monorepo/projects/foo/scripts/` exists (project-local scripts), the walker stops at `foo/`, not at the monorepo root. Receipts that legitimately reference `../../shared/artifacts/...` get jailed out as escapes. Prefer `git rev-parse --show-toplevel` (with the heuristic as a fallback for non-git checkouts) — that's the authoritative repo root.

### F-11 — Observation: in-flight multi-round dispatch produces a transient `dispatch-verify-failed` on otherwise-valid earlier-round receipts

Running `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3 --allow-warn` on the current branch (this PR, mid-r2-dispatch) reports `dispatch-verify-failed` for all three bundles because the r2 intent entries (e.g., `issue-5-lifecycle-receipts-B.1-claude-sonnet-peer-r2`) have no matching result entry yet. This is structurally correct — `verify-family-dispatch.sh --require-complete` legitimately objects to a pending entry — but the r1 receipts citing the same bundle pair are not themselves wrong. Two mitigations worth considering: (a) have `verify-lifecycle.sh` invoke `verify-family-dispatch.sh` per-entry rather than per-bundle, or (b) document the "freeze the bundle before strict-P3 declaration" workflow in `playbook.md` so adopters know to land r2 results before re-running the verifier. Not a blocker — strict-P3 closure is supposed to happen after all in-flight dispatches land.

### F-12 — Observation: `is_under` uses `.resolve()` which dereferences symlinks before the jail check

`verify-lifecycle.sh:308-313` resolves both `path` and `anchor` before the containment test. This is correct for traversal detection but means a symlink at `<repo_root>/review-board/foo.md → /etc/passwd` would be jail-rejected at resolve time. That's the desired behavior — the receipt's path field should name a real file inside the repo, not a symlink out. Worth a one-line confirmation in the function docstring that the jail rejects symlinks-out by design (currently the docstring talks about absolute-path escapes only).

### F-13 — Observation: adversarial waiver match uses `artifact in cmd` substring match

`verify-lifecycle.sh:445` runs `any(artifact in cmd for cmd in verdict_presence_citations)`. A loose substring match means a `gate_prerequisites` command like `wc -l review-board/<artifact>.bak` satisfies the waiver for `review-board/<artifact>`. The spec calls for "cites the artifact"; substring is a defensible reading. If the team wants tighter semantics, compare token-split or require an exact path appearance preceded/followed by whitespace or end-of-line. Not blocking — the same-provider-adversarial waiver is also gated by `cross_provider_adversarial_passes` entry presence, so loose matching alone can't fabricate a waiver.

### F-14 — Observation: inventory schema declares `additionalProperties: false` but `verify-lifecycle.sh` does not enforce it

`manifest/lifecycle-receipt-inventory.schema.yaml:40` and `:86` set `additionalProperties: false`. The verifier (`verify-lifecycle.sh`) checks required-field presence + types but does not reject extra unrecognized fields. The schema is enforced at adopter-side by `verify-schema.sh` if they wire it in, but the strict-P3 verifier itself does not. Low risk — extra fields can't fake required ones — but it's a subtle gap between schema documentation and runtime semantics worth flagging.

## Verdict

Approve

## Blockers

None.

## Should-fix

- **PEER-R2-1** — F-7: emit `p3_exc_problems` even when `problems` is non-empty. The current `if fallback_seen and not p3_exc_problems and allow_warn: pass` block at `verify-lifecycle.sh:972-977` is a no-op; merge the two lists before iterating diagnostics or append the p3_exception diagnostics with a header line.
- **PEER-R2-2** — F-8: add a one-line comment at `verify-lifecycle.sh:38` explaining the deliberate `-e` omission ("all error exits go through `sys.exit` in the Python heredoc; bash `-e` would prematurely terminate before we can emit a structured status line").
- **PEER-R2-3** — F-9: `dispatch-family-review.sh` `--help` output omits the entire `--append-receipt` / `--phase` / `--template-id` / `--template-version` / `--round` flag family. Widen `usage()`'s `sed` range or move the receipt-append documentation into the printed band so `--help` surfaces the strict-P3 receipt flow.
- **PEER-R2-4** — F-10: replace the `detect_repo_root` heuristic at `verify-lifecycle.sh:270` with `git rev-parse --show-toplevel` (and keep the marker-walk as a fallback for non-git checkouts). The current heuristic can mis-anchor monorepo project sub-trees that have their own `scripts/`.
- **PEER-R2-5** — F-11: document in `playbook.md` that strict-P3 verification expects the dispatch bundle to be frozen (all pending intent entries have matching results) at the moment of verification; or refactor the per-receipt subprocess to use a single-entry check rather than `--require-complete` on the whole bundle.
- **PEER-R2-6** — F-13: tighten the adversarial-waiver substring match at `verify-lifecycle.sh:445` to require a path-bounded match (e.g., split on whitespace or use a regex that requires the path to appear at a token boundary) rather than open substring containment.
- **PEER-R2-7** — F-14: either drop `additionalProperties: false` from the inventory schema (`manifest/lifecycle-receipt-inventory.schema.yaml:40,86`) so it accurately documents the verifier's looseness, or add an explicit extra-field check to `verify-lifecycle.sh` so runtime semantics match the schema declaration.
