---
id: log_20260702_mr-local-cli-class-point-fix
type: log
status: active
event_type: implementation
source: claude
branch: model-routing/local-cli-class-qwen-advisory
created: 2026-07-02
---

# Point fix: local-cli-error failure class + advisory qwen probe leg

## Goal

Fix two user-reported, reproduced defects in the NeuralWatt/OpenCode routing surface as one
standalone point-fix PR (explicitly NOT v2 Wave-2 scope), routed through a normal cross-provider
D.2 review round: (1) the live probe's qwen default model left the NeuralWatt catalog, hard-failing
verify-all on an advisory-only leg; (2) a corrupt local opencode data dir was classified
`server-5xx`, misattributing a local CLI fault to the upstream provider.

## Key Decisions

- **Advisory legs never gate verify-all on provider-side outcomes.** The qwen leg is
  `advisory_only` / `self-asserted-router` — evidence that can never count for review cardinality —
  so a hard verify-all gate on its provider behavior enforced nothing and produced false alarms.
  Advisory legs now SKIP when their pinned model is absent from the live catalog and WARN
  (non-gating) on classified dispatch failures/timeouts. Framework-side contract violations
  (missing/duplicated result rows, invalid or misplaced failure class, missing S6a sidecar,
  verifier rejection) stay fatal on EVERY leg, and the S6a-attested tuple (glm/glm-5.2) keeps
  identical hard-fail gating.
- **New qwen default `qwen3.5-397b`** (served; assessed usable in docs/reports/model-capability
  2026-06-24). Live run: the leg completed and verified end-to-end, so the earlier
  malformed-output observation is flaky-model behavior, not a hard incapability — WARN semantics
  cover both.
- **The NeuralWatt catalog is dynamic.** Observed 2026-07-02: a transient 3-model partial listing
  between two 16-model listings moments apart. Therefore the catalog preflight fails open
  (unreachable/garbage → dispatch normally) and absence only ever SKIPs an advisory leg; the
  attested leg never consults it.
- **`local-cli-error` classifies on STRONG process-local markers only** (final state after the
  board's tightening rounds: bun:sqlite plus the camelCase databaseMigrations/localMigrations
  exit-code enum names), checked BEFORE every HTTP-status pattern: the reproduced failure
  carries "Unexpected server error" from the LOCAL opencode server plus stack offsets that can
  collide with numeric 4xx/5xx patterns. Bare SQL phrases, a standalone SQLiteError class name,
  and generic migration prose all stay with their upstream classes (each can appear in a genuine
  upstream error body), and a bare "Unexpected server error" without a local marker intentionally
  stays `server-5xx` (ambiguous wrapper shape). Added in lockstep to the wrapper classifier +
  shell allowlist,
  verifier `OPENCODE_FAILURE_CLASSES`, the probe (with a fresh-XDG_DATA_HOME hint on the attested
  leg), three fixture stub matrices (the local stub carries the 5xx-looking wording AND a
  bun:sqlite frame to pin precedence; three negative controls pin SQL-ish upstream 500 bodies as
  server-5xx), and Template 02 prose.
- **bash 3.2 heredoc hazard re-confirmed:** an apostrophe inside the classifier heredoc (which
  sits inside command substitution) breaks the whole script parse on macOS bash 3.2 — the new
  comment block is written apostrophe-free (same class as the wrapper's existing R-17/R-24
  notes).

## Verification

- Deterministic: opencode fixture suite green (rc=0) in a clean clone at BOTH the base merge
  commit (PR #140) and the fix commit; three new local-cli-error wrapper cases pass
  classification + receipt verification. Credential-free verify-all at the fix commit: every
  fixture green except `model-routing-strict-p3-attestation-fixture.py`, which fails
  IDENTICALLY at the base commit in that clone — its absolute path contains a high-entropy
  (UUID) segment that trips the route-redaction scan; environment artifact, not the diff.
- Live: probe vs corrupt default data dir now FAILs `local-cli-error` with the actionable hint
  (previously `server-5xx`); with a fresh XDG_DATA_HOME the probe PASSes end-to-end (glm attested
  + S6a sidecar; qwen completed + verified).
- Classifier triage on captured outputs: real corrupt-dir capture → local-cli-error; upstream
  "502 bad gateway" → server-5xx; stderr-only UnknownError → server-5xx (conservative).

## Review round (D.2, three non-author lenses; author family anthropic excluded)

Board input: `review-board/mr-local-cli-class-fix-review-brief.md`; receipts:
`review-board/mr-local-cli-class-fix-D.2-dispatch-intent.yaml` /
`...-D.2-dispatch-result.yaml` (recommendation-only; merge authority = user via PR).

Round 1 (on the initial fix commit):

- codex adversarial: **Request changes** — two genuine blockers. D2-CX-001: the local-signature
  regex included bare SQL phrases (no such column/table, database is locked/malformed) that can
  appear in genuine UPSTREAM error bodies, misrouting upstream failures to local-cli-error.
  D2-CX-002: Template 02 still pinned the retired Qwen model in its S4a tuple and
  slash-separated-id example.
- gemini alignment (AGY, static-inspection): Approve (conformance table across substrate
  invariants, §4.3 discipline, taxonomy documentation, evidence doctrine).
- glm peer (attested neuralwatt-opencode-glm-5-2-v1): Approve (confirmed all five checklist
  items; first-try dispatch with the hardened lean prompt, raw_transcript_promoted).

Fix round: classifier tightened to process-local markers only (SQLiteError, bun:sqlite,
databaseMigrations/localMigrations, failed-to-run-migrations — bare SQL phrases dropped);
negative-control stub case added (upstream 500 body containing SQL phrases must stay server-5xx);
Template 02 S4a tuple/example updated to qwen3.5-397b with a dynamic-catalog warning. codex and
gemini re-dispatched on the fix commit (round-1 codex artifact preserved as `.r1.md`); the glm
peer approval stands a fortiori — its precedence/signature finding covered the WIDER regex, and
the fix strictly narrows it while every other reviewed surface is unchanged.

Round 2 (on the D2-CX-001/002 fix commit):

- codex adversarial: **Request changes** — confirmed both round-1 fixes landed, then raised
  D2-CX-003: the probe softened a failed advisory receipt to WARN BEFORE the verifier ran, so a
  malformed failed advisory receipt (wrong route metadata / model lineage) would bypass the
  framework checks that verify-family-dispatch still applies to failed advisory results (it
  hard-fails failed results only when NOT advisory_only). Validated by codex with a synthetic
  bad receipt.
- gemini alignment: Approve (explicitly confirmed both round-1 blockers addressed; re-validated
  the 8-member taxonomy across Template 02 / verifier / wrapper).

Fix round 2 (D2-CX-003): the failed-advisory probe path now runs verify-family-dispatch on the
receipt FIRST and returns fatal on rejection; only a failed receipt that itself passes framework
validation may soften to a non-gating WARN. Validated live both ways: a real failed advisory
receipt (corrupt data dir → local-cli-error) passes the verifier and softens; the attested-leg
corrupt-dir run still fails with the actionable classified message (that path intentionally does
not consult the verifier, which would hard-fail any non-advisory failed result on result-status
alone and bury the classification). All three lenses re-dispatched on the final code; superseded
artifacts preserved with .rN.md suffixes.

Round 3 (on the D2-CX-003 fix commit):

- gemini alignment: Approve (re-checked the advisory-softening axis on the current probe).
- glm peer: Approve (re-confirmed the full checklist on the current file states; first-try
  dispatch again).
- codex adversarial: **Request changes** — confirmed D2-CX-003 landed, then raised D2-CX-004:
  the probe accepted NON-TERMINAL result rows (queued/pending) — such a row skips both status
  branches and the --allow-pending receipt verification reports it as informational, so a
  framework-side bad live receipt printed PASS. Validated by codex with a synthetic queued
  receipt.

Fix round 3 (D2-CX-004): the probe fails closed on any result status other than
completed/failed. codex re-dispatched on the final code (superseded artifact preserved as
.r3.md). The gemini and glm round-3 approvals stand a fortiori: the change adds one fatal path
on an axis both approved (advisory softening becomes strictly stricter); nothing they reviewed
loosens.

Round 4 (on the D2-CX-004 fix commit):

- codex adversarial: **Request changes** — confirmed D2-CX-004 landed (monkeypatched a queued
  advisory receipt, STATUS=fail), then raised D2-CX-005: a standalone SQLiteError class name
  (without OpenCode-local context) still preempted HTTP classes, so an upstream 500 body leaking
  "SQLiteError: database is locked" would misroute to local-cli-error.

Fix round 4 (D2-CX-005): the local-signature regex now requires a STRONG process-local marker
(bun:sqlite / databaseMigrations / localMigrations / failed-to-run-migrations); a standalone
SQLiteError is no longer sufficient ("co-occurrence" reduces to marker-only). The local stub
case gained a bun:sqlite stack frame for fidelity; a second negative control pins the upstream
SQLiteError-leaking 500 as server-5xx. Re-validated live: the corrupt-dir capture (which carries
bun:sqlite frames and the migration exit codes) still classifies local-cli-error.

Round 5 (on the D2-CX-005 fix commit):

- codex adversarial: **Request changes** — confirmed D2-CX-005 landed, then raised D2-CX-006:
  `fetch_catalog_model_ids()` raised TypeError out of the helper on a malformed catalog shape
  ({"data": 123}), turning advisory model-discovery into a hard probe crash — violating the
  fail-open contract.

Fix round 5 (D2-CX-006): non-list catalog `data` now fails open (returns None) like any other
unparseable catalog; unit-checked against data as int/str/dict, non-dict payloads, and non-JSON
bodies.

Round 6 (on the D2-CX-006 fix commit):

- codex adversarial: **Request changes** — confirmed D2-CX-006 landed, then raised D2-CX-007:
  Request construction sat outside the try, so a malformed NEURALWATT_BASE_URL raised
  ValueError before the helper could fail open (repro: not-a-url and an unclosed IPv6 bracket).

Fix round 6 (D2-CX-007): Request construction moved inside the try; malformed base URLs fail
open; unit-checked on both codex repros.

Round 7 (on the D2-CX-007 fix commit):

- codex adversarial: **Request changes** — confirmed D2-CX-007 landed, then raised D2-CX-008:
  the generic prose phrase "failed to run database migrations" remained in the local regex and
  could appear in a genuine upstream 5xx body.

Fix round 7 (D2-CX-008): the phrase is dropped — the local set converges to exactly bun:sqlite
+ the camelCase migration exit-code enum names (prose cannot match them); third negative
control pins an upstream 500 with migration prose as server-5xx. Re-validated on the captured
dump (still local-cli-error) and all upstream controls.

Round 8 (on the D2-CX-008 fix commit) — FINAL:

- codex adversarial: **Request changes** — confirmed D2-CX-008 landed (upstream migration prose
  now server-5xx), then raised D2-CX-009: an upstream 500 body could theoretically leak
  `bun:sqlite` stack text (a provider/proxy implemented with Bun) and preempt server-5xx.

**D2-CX-009 orchestrator adjudication: documented-limitation, operator sign-off requested (not
fixed).** Rationale: (1) the finding indicts the text-marker heuristic itself, not a fixable
defect within it — by the same argument an upstream could leak the camelCase enum names, and
every OTHER class in this taxonomy (auth/404/429/5xx) matches the same combined text with the
same theoretical leak-through; (2) the suggested stream-limiting is unsound on the real capture
(local content appears on BOTH streams: the sqlite dump on stdout, the UnknownError wrapper on
stderr); (3) impact is a diagnostic label on an ALREADY-FAILED dispatch — gating is identical in
both classifications (advisory → WARN either way, attested → FAIL either way; only the hint text
differs); (4) likelihood is far-fetched for an openai-compatible provider whose error bodies are
JSON error shapes; (5) eight prior findings (D2-CX-001..008) were all accepted and fixed —
this is the non-converging adversarial tail the Wave-1 boards documented ("do not chase to
zero; the consolidator adjudicates the diminishing tail as should-fix + documented-limitation
with operator sign-off"). The codex round-8 artifact is committed as the standing record.

Final board state: gemini alignment Approve + glm peer (attested) Approve on the final code;
codex adversarial Request-changes with the single D2-CX-009 residual adjudicated above;
`verify-family-dispatch.sh --require-complete` passes on the intent/result (3/3 completed:
codex raw capture, gemini raw_stdout, glm raw_transcript_promoted + attested-third-party +
live_probe sidecar).

## PR #141 review follow-ups (independent GLM-5.2 review: Approve, 3 non-blocking minors)

- Obs 1 (failed attested receipts skip the verifier — diagnostic gap): **declined with
  rationale.** The verifier's output on any non-advisory failed receipt always contains the
  result-status violation, so surfacing it as supplementary diagnostics would print a
  misleading violation on every legitimate provider failure, and filtering specific violations
  out of its stderr is brittle. The gap is diagnostic-only on a path that is already fatal.
- Obs 2 (D2-CX-009 residual): reviewer concurs with the documented-limitation adjudication —
  no action.
- Obs 3 (single-fetch catalog shared across legs could go stale): **fixed** — the catalog is
  now fetched fresh PER advisory leg (same request count in the default run, which has exactly
  one advisory leg; attested-only runs skip the network call entirely). Re-validated live:
  full probe PASS (glm attested + S6a sidecar, qwen advisory completed + verified).

## Operational learnings

- **Dispatching from a `.claude/worktrees/` checkout requires `--adopter-root <worktree-root>`:**
  the wrapper otherwise resolves the adopter root to the MAIN checkout, treats the worktree as an
  embedded framework submodule, and refuses adopter-owned artifact paths (rc=65,
  "path resolves under framework submodule but deliverable is adopter-owned"). The same rule is
  why the opencode fixture suite cannot run green from inside such a worktree.
- **Do not run redaction-scanned fixtures from a clone whose absolute path contains high-entropy
  segments** (session UUIDs): the S6a require-complete check embeds absolute paths and the scan
  flags them.
