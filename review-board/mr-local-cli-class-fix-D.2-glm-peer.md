---
phase: D.2
role: peer
family: glm
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Peer Review — point-fix correctness and completeness

| id | location (qualitative) | severity | authority |
|----|------------------------|----------|-----------|
| C1-class-spelling | the wrapper's python classifier print, the wrapper's shell case allowlist immediately below it, the verifier enum near the OpenCode failure-class frozenset, and the probe's local FAILURE_CLASSES set | — | confirmed: the literal `local-cli-error` is spelled identically in all four locations; the fixture stub matrices and the handoff template prose also carry the identical literal |
| C2-precedence-local-first | first branch of the wrapper's if/elif classifier, ahead of the rate-limit / auth / 404 / 5xx / timeout / missing-auth branches | — | confirmed: the local-signature branch is the first `if`; on a hit it prints the class and every subsequent HTTP-status `elif` is skipped, so a local "Unexpected server error" capture cannot fall through to `server-5xx` |
| C2b-signature-locality | the wrapper classifier's local regex alternation | — | confirmed plausibly local-only: the alternation matches the bun/JS exception class name (`sqliteerror`), the bun sqlite module tag (`bun:sqlite`), and the OpenCode migration exit-code enum names (`databasemigrations` / `localmigrations`) plus the explicit "failed to run database migrations" phrase. Bare SQL phrases (`no such column/table`, `database is locked`) are NOT matched here; the comment block states the rationale, and a negative-control fixture case (upstream 500 carrying bare SQL phrases asserts `server-5xx`) is present |
| C3-framework-fatal-both-legs | the probe's `run_probe` exit paths after the result is parsed | — | confirmed: every framework-side violation returns `"fail"` unconditionally of leg tier — missing result file, row count != 1, failed result with a failure class outside the allowed set, completed result carrying any failure class, S6a sidecar missing/malformed, verifier rejecting a completed receipt on either leg. Softening to `advisory-warn` happens ONLY for (a) `subprocess.TimeoutExpired` with `advisory` true and (b) a `status==failed` row on an advisory leg AFTER its receipt has passed `verify-family-dispatch.sh` rc=0 (D2-CX-003). The attested-failed branch does not consult the verifier and returns `"fail"` with the local-cli-error hint as applicable. The attested tuple check is exact: `family == "glm" and model_id == "glm-5.2"` |
| C4-catalog-fail-open | the probe's `fetch_catalog_model_ids` and its single call site in `run_probe` | — | confirmed fail-open: `fetch_catalog_model_ids` returns `None` on any `OSError`/`ValueError`, on missing base URL, on missing `data` key, and on an empty/id-less payload (falsy `ids or None`). The gating predicate is `if advisory and catalog is not None and model_id not in catalog`, so a `None` catalog never skips and never fails any leg. The attested leg is structurally excluded because the predicate requires `advisory` (not attested). A garbage/unreachable catalog therefore routes to a normal dispatch on every leg |
| C5-residuals-honest | brief's "Known residuals" section vs. the current file states | — | confirmed: the classifier's local regex is intentionally narrow (process-local markers only), so a bare "Unexpected server error" without a local signature still reaches the `server-5xx` branch — consistent with the stated residual. The advisory qwen leg is non-gating by design via the `advisory-warn` path — consistent with the stated residual. No diff touches `model-capability-assess.py`'s `cli-error` taxonomy — consistent with the stated separate-taxonomy residual. The worktree-env rc=65 residual is environmental and unrelated to the diff |

## Verdict

Approve
