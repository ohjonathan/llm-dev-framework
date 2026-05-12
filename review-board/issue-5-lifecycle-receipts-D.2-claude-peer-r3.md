---
id: issue-5-lifecycle-receipts-D.2-claude-peer-r3
deliverable_id: issue-5-lifecycle-receipts
phase: D.2
role: peer
family: claude
status: completed
evidence_labels_used: [direct-run]
---

# Peer review (round 3) — issue-5-lifecycle-receipts D.2 (claude-sonnet)

## Summary

**Approve.** Nothing in `scripts/` or `manifest/` has changed between r2 (commit 97fb6f8) and HEAD (5cd5746 only added review-board artifacts + receipts for the deliverable's own dogfooding pass), so the soundness baseline established in r2 — hash-binding to the cited dispatch_result entry, XOR enforcement on strict_p3_candidate/provider_limited_fallback, env-guarded `--skip-dispatch-verification`, multi-author exclusion, required frontmatter, hash-regex on prompt/input/output SHAs — still holds. `bash scripts/verify-all.sh` exits 0 with all 9 lifecycle-receipt fixtures + 5 d6-strict cases + the negative env-guard test PASSED. The new craft issue this round surfaces (and which only became observable now that real wrapper-attested round-2 claude receipts live alongside reviewer artifacts on disk) is a naming-convention gap between the wrapper's `--family` allowlist stem ('claude') and the reviewer-artifact frontmatter convention ('claude-sonnet'). It is a real interoperability tension worth a follow-up but does not block the framework hardening from landing — the deliverable's own D.6 rides the named provider-limited-review-exception (warning-only), so its closure path is unaffected.

## Findings

### F-r3-1 — Should-fix: receipt `family` allowlist stem vs artifact frontmatter `family` model-variant produce unavoidable mismatch on wrapper-attested claude dispatches

`scripts/dispatch-family-review.sh:305` constrains `--family` to `{codex|gemini|claude}` (the binary-allowlist stem). The receipt-append block at `:1812-1813` writes `"$family"` as the receipt's `family` field — so wrapper-attested claude dispatches always carry `family: claude`. Reviewer artifact frontmatter, by convention used throughout the framework (template 03/04/05, all framework-integrity-remediation artifacts, and this deliverable's own r1 + r2 claude artifacts), uses the full model-variant: `family: claude-sonnet` or `family: claude-opus`. `verify-lifecycle.sh:717-733` requires exact equality between the receipt's `family` and the artifact frontmatter's `family`. So any strict_p3_candidate=true receipt written by the wrapper for the claude family produces a `frontmatter-mismatch: ... output frontmatter family='claude-sonnet' (expected 'claude')` diagnostic.

This is observable on the deliverable's own committed state — `bash scripts/verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` reports `frontmatter-mismatch: receipt ('B.1', 'peer', 'claude') round=2 output frontmatter family='claude-sonnet' (expected 'claude')` plus the same shape for D.2 r2 and D.5 r2. The fixtures don't catch this because they use `family: claude-sonnet` for BOTH receipt and frontmatter — a synthetic shape the wrapper cannot produce.

Three mitigations, in order of least invasive:

1. **Verifier-side normalization** — relax `verify-lifecycle.sh:723-733` to accept artifact frontmatter `family` values that share the receipt's `family` as a prefix (e.g., receipt `claude` matches frontmatter `claude-sonnet` / `claude-opus`). Same-provider stem suffices since author-family exclusion is already enforced separately.
2. **Wrapper-side lens write** — change `dispatch-family-review.sh:1812-1813` to write `$lens` (the full model-variant identifier passed via `--lens claude-sonnet`) instead of `$family` (the stem). Verifier stays strict; receipts carry the model variant. Existing fixtures stay valid because they already use the variant.
3. **Artifact-side convention shift** — adopt receipt-family-stem (`claude`) in reviewer artifact frontmatter going forward. Painful for backfill but consistent with the wrapper's allowlist semantics.

This is a should-fix rather than a blocker because the deliverable's own closure path is via the named provider-limited-review-exception (warning-only, claude receipts marked `provider_limited_fallback=true`) — the strict-P3 mismatch surfaces only for users who attempt wrapper-attested claude reviews + strict-P3 closure on the same host. But the implementation has shipped a strict closure path that no claude-family wrapper user can actually traverse without a verifier patch.

### F-r3-2 — Should-fix: production verify-all strict-P3 invocation (uncommitted in `scripts/verify-all.sh:252-274`) hard-codes exit-0 expectation that the deliverable cannot satisfy

The uncommitted change to `verify-all.sh` adds:
```bash
bash "$here/verify-lifecycle.sh" \
  "$bundle/manifest/issue-5-lifecycle-receipts.yaml" \
  --mode strict-p3 \
  >/dev/null 2>&1 || prod_got=$?
if [[ "$prod_got" -eq 0 ]]; then
  echo "  PASS issue-5-lifecycle-receipts strict_p3_review_complete (no --skip-dispatch-verification)"
```

The deliverable's manifest carries a valid `p3_exception` block with `provider_limited_fallback=true` on the claude receipts. Even setting F-r3-1 aside, the BEST possible status this manifest can emit is `provider_limited_fallback_complete`, which under `--mode strict-p3` without `--allow-warn` exits 1 (`verify-lifecycle.sh:990`). The test as written must therefore always fail. If the intent is to gate on warning-only closure, the invocation needs `--allow-warn`; if the intent is to gate on strict closure, the deliverable cannot close on this host and the test should be deferred until a future PR that lands on a wrapper-compatible host.

### F-r3-3 — Observation: `--append-receipt` has no `--overwrite` or `--force` flag for corrupted entries

If a prior dispatch's receipt landed with a stale hash (e.g., the output artifact was edited post-write) or the wrapper crashed mid-write, the operator must hand-edit the YAML to remove the offending entry before re-dispatching at the same round. The uniqueness check at `dispatch-family-review.sh:1965-1980` refuses the append with `receipt already exists; pass --round <n> to bump or remove the prior entry`. The "remove the prior entry" guidance is correct but unmechanized. A `--overwrite-existing` flag (defaulting off) would close the loop cleanly. Low priority — re-runs are rare in normal flow.

### F-r3-4 — Observation: lock-acquisition diagnostics swallow stderr from the `set -C` write

`dispatch-family-review.sh:1854` runs `( set -C; echo "$$" > "$inventory_lock" ) 2>/dev/null`. Any non-EEXIST error (permission denied on the inventory directory, fs full, NOFOLLOW on a symlinked lockfile path) is silently retried 50 times. If acquisition fails on a permission boundary rather than a stale lock, the operator sees only "could not acquire receipt-inventory lock on <path>" with no underlying cause. Capturing the first attempt's stderr to a buffer and emitting it on exhaustion would shave triage time. Same pattern in the r2 review for in-flight bundle freeze (F-11) — diagnostics are slightly underspecified when the failure mode is exotic.

### F-r3-5 — Observation: `verify-d6-gate.sh --strict-p3` extract-from-frontmatter path uses an unanchored regex

`verify-d6-gate.sh:288` reads `re.search(r"^deliverable_manifest_path:\s*(.+)$", text[3:end], re.MULTILINE)`. The `(.+)` capture is greedy and includes trailing inline-YAML comments (`deliverable_manifest_path: foo.yaml  # comment`). The downstream `strip()` + quote-strip handles surrounding quotes but does not strip ` # comment` suffixes. A frontmatter author who annotates the field gets a path like `foo.yaml  # comment` and the readability check at `:306` fails with "manifest not readable". Should-fix: strip `\s+#.*$` before the surrounding quote strip, or use `[^#\s]+` for the capture.

### Carry-forward from r2 (still extant)

These were should-fix in r2 PEER-R2-1..7 and remain unaddressed in HEAD:

- **PEER-R2-1 / r1 F-7** — `verify-lifecycle.sh:968-980`: `p3_exc_problems` still silently dropped when `problems` is also non-empty.
- **PEER-R2-2 / r1 F-8** — `verify-lifecycle.sh:38`: `set -uo pipefail` still missing inline comment explaining deliberate `-e` omission.
- **PEER-R2-3 / r1 F-9** — `dispatch-family-review.sh:154`: `usage()`'s `sed -n '2,60p'` still misses the issue-5 `--append-receipt` / `--phase` / `--template-id` / `--template-version` / `--round` documentation (which begins at line 141). Confirmed by `bash scripts/dispatch-family-review.sh --help | grep -E 'append|round|template-id'` returning 0 matches.
- **PEER-R2-4 / r1 F-10** — `verify-lifecycle.sh:270-285`: `detect_repo_root` heuristic still walks markers instead of `git rev-parse --show-toplevel`.
- **PEER-R2-5 / r1 F-11** — In-flight multi-round dispatch still surfaces `dispatch-verify-failed` on otherwise-valid earlier-round receipts. Observable today: the r3 intent entries pending in the dispatch bundle (this very review session) make `verify-lifecycle.sh manifest/issue-5-lifecycle-receipts.yaml --mode strict-p3` fail with `no matching result entry` against r1/r2 receipts.
- **PEER-R2-6 / r1 F-13** — `verify-lifecycle.sh:445`: adversarial waiver still uses `artifact in cmd` substring match.
- **PEER-R2-7 / r1 F-14** — `manifest/lifecycle-receipt-inventory.schema.yaml:40,86`: schema declares `additionalProperties: false` but `verify-lifecycle.sh` does not enforce it at runtime.

None of these rises to a blocker. They represent the next layer of polish after the soundness fixes commit 97fb6f8 already landed.

## Verdict

Approve

## Blockers

None.

## Should-fix

- **PEER-R3-1** — F-r3-1: receipt `family` (allowlist stem) vs artifact frontmatter `family` (model-variant) mismatch makes wrapper-attested claude dispatches unverifiable under strict-P3. Pick one of the three mitigations in F-r3-1; verifier-side prefix-match is least invasive.
- **PEER-R3-2** — F-r3-2: the uncommitted `verify-all.sh:252-274` production strict-P3 block expects exit 0 but the deliverable can at best emit `provider_limited_fallback_complete`. Either add `--allow-warn` to the invocation (gate on warning-only closure) or defer the regression to a wrapper-compatible host.
- **PEER-R3-3** — F-r3-3: add `--overwrite-existing` to `dispatch-family-review.sh --append-receipt` so corrupted receipts can be replaced mechanically without hand-editing the inventory YAML.
- **PEER-R3-4** — F-r3-4: capture stderr from the first `set -C` attempt in `acquire_inv_lock` so exotic failure modes (permission denied, fs full) produce diagnosable output instead of generic "could not acquire lock".
- **PEER-R3-5** — F-r3-5: tighten the `deliverable_manifest_path:` extract in `verify-d6-gate.sh:288` to strip inline `# comment` suffixes, or narrow the capture to `[^#\s]+`.
- **PEER-R2-1..7** — All seven r2 should-fix items remain unaddressed in HEAD. Re-listed inline above; no new diagnoses required.
