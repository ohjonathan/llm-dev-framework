# Review brief — mr-local-cli-class-fix (standalone point fix, D.2 board input)

Deliverable id: `mr-local-cli-class-fix`. Author family: **anthropic (claude) — EXCLUDED from review**.
Mode label: framework lifecycle (code-first, user-gated 2026-07-02; the user reported both defects
with reproductions and asked for a standalone point-fix PR routed through the normal review round).
This brief is the board's INPUT; the dispatch intent/result receipts beside it are the evidence a
round actually ran.

## Scope

Two verified defects (observed and reproduced 2026-07-02) in the NeuralWatt/OpenCode routing
surface, fixed as one point-fix diff on branch `model-routing/local-cli-class-qwen-advisory`
(single commit; base = merge of PR #140). NOT v2 Wave-2 scope.

### Defect 1 — live probe qwen leg fails out of the box

`examples/model-routing-neuralwatt-opencode-live-probe.py` pinned
`DEFAULT_MODELS["qwen"] = "Qwen/Qwen3-Coder-480B-A35B-Instruct"`, which is no longer in the
NeuralWatt catalog (live `GET $NEURALWATT_BASE_URL/models` serves qwen3.5-397b, qwen3.6-35b and
fast/flex variants). The qwen leg therefore failed `not-found-404` whenever credentials were
present, hard-failing verify-all on a leg whose dispatch is declared `advisory_only: true` /
`evidence_trust_tier: self-asserted-router` — evidence that can never count for anything.

### Defect 2 — local opencode faults misclassified as upstream server-5xx

With a corrupt LOCAL opencode data dir (default XDG_DATA_HOME; opencode 1.17.9 sqlite migration
failure), `opencode run` fails at startup BEFORE any upstream HTTP request. Captured signature:
stdout carries the local server log including

    SQLiteError: no such column: replacement_seq

plus bun:sqlite stack frames and the opencode exit-code enum names databaseMigrations /
localMigrations; stderr carries

    Error: {"name":"UnknownError","data":{"message":"Unexpected server error. Check server logs for details."}}

The wrapper's failure classifier matched the "server error" wording and emitted `server-5xx`,
misattributing a local fault to the upstream provider (also recorded in the 2026-06-27 wave-1
history: default data dir FAIL server-5xx, fresh XDG_DATA_HOME PASS).

## The change (5 files)

1. `examples/model-routing-neuralwatt-opencode-live-probe.py`
   - `DEFAULT_MODELS["qwen"]` -> `qwen3.5-397b` (served; assessed usable in
     docs/reports/model-capability).
   - New `fetch_catalog_model_ids()` (stdlib urllib, 30s timeout, fail-open None on any
     OSError/ValueError) and `is_s6a_attested()` (exact glm/glm-5.2 tuple). Fix round
     (D2-CX-006, D2-CX-007): a malformed catalog shape (data not a list) and a malformed base
     URL (Request construction inside the try) also fail open — unit-checked against data as
     int/str/dict, non-dict payloads, non-JSON bodies, and malformed NEURALWATT_BASE_URL
     values.
   - `run_probe()` now returns a status string. Advisory legs (any non-S6a tuple) SKIP without
     dispatching when the pinned model is absent from the live catalog, and WARN (non-gating) on
     provider-side outcomes: subprocess timeout, or a failed result carrying a VALID failure
     class. Framework-side contract violations still return "fail" on every leg: missing result
     file, result row count != 1, failed result with missing/invalid failure class, completed
     result carrying a failure class, S6a sidecar missing, verifier rejecting a completed receipt.
   - The attested glm leg never consults the catalog and keeps hard-fail semantics; on
     `local-cli-error` its FAIL message points at the local data dir and the fresh-XDG_DATA_HOME
     workaround.
   - Fix round (D2-CX-004): the probe fails closed on any non-terminal result status — a
     queued/pending row would otherwise skip both status branches and pass the --allow-pending
     receipt verification as informational.
   - Fix round (D2-CX-003): a failed ADVISORY receipt is verifier-validated BEFORE it may soften
     to a WARN — the verifier tolerates status=failed only on advisory_only dispatches while
     still enforcing route metadata, endpoint audit, failed-artifact shape, and model lineage, so
     its rejection is a framework-side violation and stays fatal. Validated live: a real failed
     advisory receipt (corrupt data dir, classified local-cli-error) passes the verifier rc=0; a
     synthetic failed advisory receipt with wrong model lineage is rejected. The attested failed
     path does not consult the verifier (the verifier hard-fails ANY non-advisory failed result
     on result-status alone, which would bury the actionable classification; the leg is already
     fatal there).
   - Rationale for catalog fail-open + advisory-only softening: the catalog is DYNAMIC — observed
     2026-07-02 returning a transient 3-model partial listing between two 16-model listings
     moments apart. Absence can only soften an advisory leg, never fail anything.
2. `scripts/dispatch-family-review.sh` (classifier heredoc + case allowlist)
   - New failure class `local-cli-error`, checked FIRST, before every HTTP-status pattern:

         if re.search(r"(bun:sqlite|databasemigrations|localmigrations)", text):
             print("local-cli-error")

     Ordering rationale: the local failure's stderr contains "server error" wording, and local
     stack dumps carry line/byte offsets that can collide with the numeric 4xx/5xx patterns.
     Fix rounds (D2-CX-001, D2-CX-005, D2-CX-008): only STRONG process-local markers qualify —
     the bun sqlite module tag and the OpenCode migration exit-code enum names (camelCase
     lowercased, no spaces — prose cannot match them). Generic migration prose ("failed to run
     database migrations") was also dropped as upstream-plausible. Bare SQL phrases (no
     such column/table, database is locked/malformed) and even a standalone SQLiteError class
     name were dropped because they can appear in genuine UPSTREAM error bodies ("co-occurrence
     with a strong marker" reduces to the strong-marker-only regex). Recall is preserved: the
     captured corrupt-data-dir dump carries bun:sqlite stack frames and the
     databaseMigrations/localMigrations exit codes alongside the SQLite text (re-validated
     live). A hypothetical local fault emitting ONLY a bare SQLiteError would fall to
     server-5xx — the pre-fix status quo, accepted as the conservative direction.
   - `local-cli-error` added to the shell-side case allowlist next to the existing classes.
3. `scripts/verify-family-dispatch.sh` — `local-cli-error` added to `OPENCODE_FAILURE_CLASSES`
   with a comment defining the class.
4. `examples/model-routing-opencode-fixture.py` — new stub mode `local-cli-error` reproducing the
   captured signature (sqlite line on stdout, UnknownError JSON with "Unexpected server error" on
   stderr — deliberately carrying the server-5xx-looking wording so the case pins precedence), and
   `local-cli-error` added to all three wrapper failure-class matrices (zai-glm, neuralwatt-glm,
   neuralwatt-qwen). Fix rounds (D2-CX-001, D2-CX-005, D2-CX-008): plus three negative-control stub cases —
   upstream 500 bodies containing bare SQL phrases, a standalone SQLiteError class name, or
   generic migration prose must all classify server-5xx, not local-cli-error; the
   local stub case carries a bun:sqlite stack frame for fidelity with the real capture.
5. `templates/02-phase-dispatch-handoff.md` — taxonomy list gains `local-cli-error` plus two
   sentences defining it and its precedence. Fix round (D2-CX-002): the S4a advisory tuple and the
   slash-separated-id example no longer recommend the retired Qwen pin — the tuple now shows
   qwen3.5-397b with a dynamic-catalog warning, and the historical slash form is labeled as
   retired.

## Verification already run (reviewers may re-run)

- Deterministic: `python3 examples/model-routing-opencode-fixture.py` green (rc=0, zero FAIL) in a
  clean clone at BOTH the base merge commit and the fix commit; the three new local-cli-error
  cases pass classification and receipt verification.
- Classifier triage on captured outputs: real corrupt-data-dir capture -> local-cli-error;
  upstream "502 bad gateway" -> server-5xx (unchanged); stderr-only UnknownError without a local
  sqlite signature -> server-5xx (conservative, see residuals).
- Live (credentials set): probe against the corrupt default data dir now FAILs
  `local-cli-error` with the actionable hint (previously `server-5xx`); with a fresh
  XDG_DATA_HOME the probe PASSes end-to-end: glm attested + S6a sidecar, and the qwen leg with
  qwen3.5-397b completed and verified (worker_file).
- `bash -n` on both shell scripts (note: this repo is exercised under bash 3.2, whose command
  substitution scanner rejects apostrophes inside the classifier heredoc — the new comment block
  is written apostrophe-free).

## Known residuals / pre-adjudicated (NOT new blockers)

- A bare "Unexpected server error" WITHOUT any local sqlite/migration signature still classifies
  as `server-5xx`: the shape is ambiguous (the local opencode server wraps internal errors
  generically), so the classifier only claims `local-cli-error` on unambiguous local signatures.
- The advisory qwen leg no longer hard-gates verify-all BY DESIGN — that behavior change is the
  user-requested remedy, not an accident. The S6a-attested leg keeps identical gating.
- `scripts/model-capability-assess.py` has its own separate failure taxonomy (already includes a
  `cli-error` class) and is intentionally untouched.
- Running the opencode fixture suite from inside a `.claude/worktrees/` checkout fails rc=65 on
  adopter-root containment for its nested temp roots — pre-existing environment behavior,
  unrelated to this diff (green in a normal clone at base and fix commits alike).
- No executable-allowlist widening, no strict-P3 cardinality change, no schema file change, no
  trust-tier change: the diff adds one member to the failure-class enum, one classifier branch
  ahead of the existing patterns, and probe-side advisory gating.
