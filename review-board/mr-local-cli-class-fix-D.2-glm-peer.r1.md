---
phase: D.2
role: peer
family: glm
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Peer Review — point-fix correctness and completeness

## Findings

| id | location (qualitative) | severity | authority | checklist |
|----|------------------------|----------|-----------|-----------|
| F1 | The probe's `FAILURE_CLASSES` set, the classifier branch in the wrapper, the wrapper's shell case allowlist, the verifier's `OPENCODE_FAILURE_CLASSES` frozenset | — | confirmed | #1 |
| F2 | The classifier's first `if re.search(...)` branch (local sqlite/migration signatures) ahead of every numeric HTTP-status pattern | — | confirmed | #2 |
| F3 | The probe's `run_probe` exit paths; the `is_s6a_attested` tuple predicate | — | confirmed | #3 |
| F4 | `fetch_catalog_model_ids` fail-open returns; the advisory-only catalog consultation guard | — | confirmed | #4 |
| F5 | The brief's "Known residuals" section vs. the actual diff | — | confirmed | #5 |

### F1 — class literal spelling identical everywhere

The new member is spelled `local-cli-error` (hyphenated, lowercase) in all four homes:

- The probe's `FAILURE_CLASSES` set (alongside `missing-auth`, `server-5xx`, `timeout`, `malformed-output`).
- The wrapper classifier's `print(...)` for the local-signature branch.
- The wrapper's post-classifier `case` allowlist, where it appears between `server-5xx` and `timeout` — so an unrecognized class still collapses to `malformed-output` rather than vanishing.
- The verifier's `OPENCODE_FAILURE_CLASSES` frozenset, with a defining comment.

No site uses a variant (`local_cli_error`, `local-cli`, `cli-error`). Checklist 1 holds.

### F2 — local signature precedes every HTTP pattern and is plausibly local-only

The classifier concatenates stdout+stderr, lowercases, then evaluates the local-signature regex as the **first** `if`. The signature list — `sqliteerror`, `bun:sqlite`, `databasemigrations`, `localmigrations`, `failed to run database migrations`, `no such column`, `no such table`, `database is locked`, `database disk image is malformed` — is sqlite/migration-shaped; none of these tokens would appear in a genuine upstream HTTP error body (generic upstream `server-5xx` bodies say `server error` / `bad gateway` / `internal error`, none of which match the local regex). The subsequent branches (`rate-limit-429`, `auth-401-403`, `not-found-404`, `server-5xx`, `timeout`, `missing-auth`) are ordered with their numerics word-bounded, so a real upstream `502 bad gateway` still resolves to `server-5xx` unchanged. The ordering rationale in the comment (local stack dumps carry line/byte offsets that collide with the numeric patterns) is sound and matches the captured defect. Checklist 2 holds.

### F3 — framework-side violations stay fatal on both legs; only provider-side outcomes soften, only on advisory legs; attested tuple is exact

In `run_probe`, every framework-side contract violation returns `"fail"` **unconditionally** (no `if advisory` guard):

- no result file produced;
- result row count != 1;
- failed result whose `failure_class` is not in `FAILURE_CLASSES`;
- completed result that carries a `failure_class`;
- on the attested leg, S6a sidecar path missing / not a file / hash not `sha256:`-prefixed;
- verifier rejecting a completed receipt.

Only two provider-side paths soften, and both gate on `advisory` (`= not s6a_attested`):

- `subprocess.TimeoutExpired` → `advisory-warn` only when `advisory`, else `fail`;
- a failed result with a **valid** failure class → `advisory-warn` only when `advisory`, else `fail` (and the attested leg's `local-cli-error` case emits the fresh-`XDG_DATA_HOME` hint).

The attested predicate is exact: `family == "glm" and model_id == "glm-5.2"` — both conjuncts required, so an operator-overridden glm model or a non-glm family never claims strict-P3 status. Checklist 3 holds.

### F4 — catalog preflight fails open and is advisory-only

`fetch_catalog_model_ids` returns `None` on any `OSError`/`ValueError` (network unreachable, TLS failure, non-JSON, non-dict payload) and on an empty id set. The sole consumer is the guard `if advisory and catalog is not None and model_id not in catalog` — so a `None`/garbage catalog short-circuits *past* the SKIP and proceeds to a normal dispatch; the dispatch itself then classifies any real provider failure. The guard is conjunctive on `advisory`, so the attested glm leg never consults the catalog and never SKIPs, preserving its hard-fail semantics. The fail-open direction is correct: unreachable catalog can only lead to a real dispatch attempt, never a spurious failure. Checklist 4 holds.

### F5 — residuals honestly scoped

The brief's four residuals are consistent with the diff:

- *Bare "Unexpected server error" without a local signature → `server-5xx`*: the local regex requires sqlite/migration tokens, which the bare wrapper message lacks; the `server-5xx` branch's `server error` token then wins. Conservative-by-design, matches the classifier.
- *Advisory qwen leg no longer hard-gates*: by construction (`advisory-warn`), and the S6a leg's gating is untouched — confirmed in F3.
- *`model-capability-assess.py` separate taxonomy untouched*: no edits to that file in the diff.
- *worktrees rc=65 adopter-root containment*: pre-existing environment behavior, not introduced or touched here.

No element of the diff contradicts the residuals, and none of them is a hidden new blocker. Checklist 5 holds.

## Verdict

Approve
