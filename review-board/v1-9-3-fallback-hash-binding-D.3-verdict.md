---
id: v1-9-3-fallback-hash-binding-D.3-verdict
deliverable_id: v1-9-3-fallback-hash-binding
phase: D.3
role: consolidator
family: claude
status: completed
date: 2026-05-23
target_release: v1.9.3
consolidation_mode: external
self_review_caveat: claude orchestrator consolidating single-family codex D.2 verdicts (v1.9.0 precedent)
---

# D.3 canonical verdict — v1.9.3 fallback hash-binding

## Consolidation scope

Three D.2 codex single-family verdicts were consolidated:

- [D.2 codex peer](v1-9-3-fallback-hash-binding-D.2-codex-peer.md) — verdict: **reject**.
- [D.2 codex alignment](v1-9-3-fallback-hash-binding-D.2-codex-alignment.md) — verdict: **approve-with-fixes**.
- [D.2 codex adversarial](v1-9-3-fallback-hash-binding-D.2-codex-adversarial.md) — verdict: **reject** (operator-executed reproduction per the codex-prompt + operator-executed caveat declared in the manifest's `self_review_caveats`).

## Findings inventory

| Finding | Source lens | Severity | Category | Disposition |
|---|---|---|---|---|
| F1-PEER / F1-ADV | peer + adversarial (same root cause) | **blocker** | hash-binding correctness | preserved for D.4 fix |
| F2-PEER | peer | should-fix | error-handling robustness | preserved for D.4 fix |
| F3-PEER | peer | should-fix | lookup consistency | **deferred to v1.9.3** with retro note |
| F1-ALIGN | alignment | blocker | manifest cardinality_assertion stale | preserved for D.4 fix |
| F2-ALIGN | alignment | blocker | live-doc loop identifier typo | preserved for D.4 fix |
| F2-ADV | adversarial | should-fix | extra-entry ordering precedence | **deferred to v1.9.3** with retro note |

## Per-finding consolidation

### F1-PEER + F1-ADV (BLOCKER → D.4) — Missing-field silent bypass

Both peer and adversarial lenses surfaced the same structural defect: the v1.9.3 hash-binding guard pattern

```python
if r_artifact_hash and e_artifact_hash and r_artifact_hash != e_artifact_hash:
    problems.append(...)
```

silently short-circuits when `normalize_sha(dispatch-result-side)` returns `None` — which happens for missing fields, empty strings, non-string YAML values (e.g., int-coerced numeric hashes), and shapes that don't match `SHA_RE`. The adversarial reproduction confirmed this is exploitable: removing `artifact_sha256` entirely from the D.5 dispatch-result entry, while leaving status `completed` and keeping `artifact_path` aligned, still certifies `provider_limited_fallback_complete` (exit 0, no diagnostic). **This is a P1-class regression of the very class of bug v1.9.3 was supposed to close.** The slice cannot pass D.6 without this fix.

**D.4 fix direction:** when the receipt has a binding field (`prompt_sha256`, `output_artifact_sha256`), the dispatch-result side MUST present a normalizable counterpart. Missing / empty / non-string / non-hex values surface `dispatch-entry-not-found` (reusing the existing diagnostic). The artifact_path check needs the same treatment (`isinstance(value, str)` plus non-empty after `.strip()`). Apply to both the expected-loop block (`~:1563`) and the covering-loop block (`~:2290`).

### F2-PEER (SHOULD-FIX → D.4) — Non-string YAML scalar `.strip()` AttributeError

A YAML value like `status: 1` (int) or `status: ~` (None) reaches `(matching_fp.get("status") or "").strip()`. The `or ""` rescue catches None but NOT int / float / bool — `int(1).strip()` raises `AttributeError`. Currently the verifier would crash on such inputs instead of producing a `dispatch-entry-not-found` diagnostic. This is fixed organically when F1 lands (the F1 fix introduces an `isinstance(..., str)` gate that subsumes F2).

**D.4 fix direction:** factor a small `_safe_str_scalar(value)` helper that returns `value if isinstance(value, str) else ""`, then use it for `status_value`, `artifact_path`, etc. F2 closes as a side effect of F1.

### F1-ALIGN (BLOCKER → D.4) — Stale `cardinality_assertion`

`manifest/v1.9.3-fallback-hash-binding.yaml:50` greps for `fallback-dispatch-artifact-hash-mismatch | fallback hash-binding (v1.9.3)`. Neither string exists in the implementation: per spec §4 / §8, v1.9.3 reuses existing diagnostic names (`dispatch-artifact-hash-mismatch`, etc.) and the comment phrase doesn't include `fallback hash-binding (v1.9.3)`. The assertion returns `0` and currently fails its own cardinality check.

**D.4 fix direction:** update the assertion's grep pattern to match `dispatch-artifact-hash-mismatch.*covering receipt|hash-binding for COVERING receipts` — strings that DO appear in the implementation. Validate by running the grep command and confirming `gte:1`.

### F2-ALIGN (BLOCKER → D.4) — Doc loop identifier typo

Live docs (`CHANGELOG.md`, `ROADMAP.md`, `framework.md`, `docs/specs/v1.8-provider-limited-fallback-spec.md`) reference `v1.9.x_fallback_fixtures` (with dots) while the implementation uses `v1_9x_fallback_fixtures` (with underscore). This is a literal-string drift; a future automated check that greps for the loop name in docs vs implementation would fail.

**D.4 fix direction:** rename doc occurrences to `v1_9x_fallback_fixtures` to match the bash array name, OR rephrase as the human-readable "v1.9.x fallback fixture loop." Both pass any future grep gate.

### F3-PEER (DEFERRED to v1.9.4)

Lookup-order inconsistency between expected-loop (`exact → family/role`) and covering-loop (`exact → legacy-prefix → family/role`). Real but low-impact: in practice both loops select correct entries for v1.9.x fixtures because dispatch_ids match the run_id-sans-role pattern. Refactor to a shared lookup helper is a v1.9.4 candidate; would also subsume F2-ADV.

### F2-ADV (DEFERRED to v1.9.4)

Extra-entry ordering: appending a wrong (family, role) entry after the correct one doesn't break correctness because first-match wins, but it's fragile. Tied to F3-PEER's refactor — the shared lookup helper should prefer hash-matching entries when there are multiple (family, role) candidates. v1.9.4 candidate.

## D.4 fix scope (canonical)

D.4 MUST:

1. **Close F1-PEER / F1-ADV** in both `scripts/verify-lifecycle.sh` blocks (expected at `~:1563`, covering at `~:2290`). Require dispatch-result-side fields to normalize / be non-empty string when the receipt has the corresponding field; surface `dispatch-entry-not-found` otherwise. Apply same fix to the path check.
2. **Close F2-PEER** organically via `isinstance(..., str)` gates introduced by the F1 fix.
3. **Close F1-ALIGN** by updating the manifest's `cardinality_assertion` grep pattern to match strings that appear in the implementation.
4. **Close F2-ALIGN** by renaming `v1.9.x_fallback_fixtures` to `v1_9x_fallback_fixtures` (or the human-readable form) across CHANGELOG / ROADMAP / framework.md / v1.8 spec amendment.
5. **Add a new adversarial fixture** — `manifest-v18-fallback-missing-artifact-sha.yaml` — that exercises the F1-PEER / F1-ADV vector (d) directly. Wire it into the `v1_9x_fallback_fixtures` loop. This is the regression pin: without it, a future change could re-introduce the silent bypass.
6. **Re-run the full adversarial vector matrix** post-fix and quote the post-fix results in the D.4 fix summary. Vector (d) MUST flip from EXIT=0 to EXIT=1 with a `dispatch-entry-not-found` diagnostic.

D.4 MAY defer F3-PEER and F2-ADV to v1.9.3; document the deferral in the v1.9.3 retro.

## D.4 acceptance criterion for D.6 promotion

D.6 will re-run the full adversarial matrix as part of its gate prerequisites. Vector (d) (missing `artifact_sha256`) MUST fail with `dispatch-entry-not-found`. If it still passes, D.6 cannot certify and the slice goes back to D.4.

## Verdict

**Reject for D.4 fixes.** Two blockers (F1-PEER / F1-ADV same root + F1-ALIGN + F2-ALIGN) preserved. Two should-fixes deferred to v1.9.3 with retro note. After D.4 closes these and the adversarial matrix is re-run post-fix, D.5 can verify and D.6 can promote.
