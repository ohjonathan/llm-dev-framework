---
phase: D.2
role: adversarial
family: codex
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Point-Fix Correctness Review — mr-local-cli-class-fix

| id | location | severity | authority |
|---|---|---:|---|
| D2-CX-008 | `scripts/dispatch-family-review.sh:4305` | blocker | D2-CX-005 invariant: `local-cli-error` must require strong process-local markers only |

## Verdict
Request changes

D2-CX-007 did land: `urllib.request.Request(...)` is inside the `try` in `fetch_catalog_model_ids()`, and malformed base URLs fail open in my repro.

New blocker: the classifier still treats the generic phrase `failed to run database migrations` as a local marker by itself. That is not an OpenCode process-local enum marker like `databaseMigrations` / `localMigrations`, and it can plausibly appear in a genuine upstream 500/502 body. Because this branch runs before `server-5xx`, `500 internal error: failed to run database migrations` classifies as `local-cli-error`.

Required action: remove that generic phrase from the local regex or require it to co-occur with a true local marker, and add a negative-control fixture proving an upstream 5xx body with that phrase stays `server-5xx`.

Checks run: `bash -n` on both shell scripts, `py_compile` for both Python examples, `git diff --check`, targeted classifier repros, and malformed-catalog-base repros.
