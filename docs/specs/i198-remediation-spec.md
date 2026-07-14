---
id: i198-remediation-spec
type: spec
status: in_progress
deliverable_id: i198-remediation
phase: A
role: spec-author
family: claude
depends_on:
  - i198-remediation-tracker
  - issue-198-agy-health-classification-spec
---

# i198-remediation — Design and Acceptance Contract (Phase A)

## 1. Authority and freeze

- Controlling authority: the maintainer ruling dated 2026-07-13 and shared-control
  commit `b738687b43855204f73f0fbfb7e75a47394a8c6f`; kickoff control commit
  `095fa50e`, routed to this branch as commit
  `89b98067b0302a14b65c6d29737a5dbd19083e38`.
- **Changed-path base.** The routed base remains exactly
  `5bdace4daf36ddb510cca20c65209dafc80f41fd` (`origin/main`). The first strict
  B.1 review target is the child commit that contains the completed Phase-C
  implementation, this corrected contract, and the separately authorized
  receipt-source parity prerequisite. Its exact full commit id is frozen in the
  B.1 intent created in the immediately following packet commit; the packet
  commit itself is not the review target. The governed blobs at the routed base
  are:

  | Governed path | Role | Blob at `5bdace4d` |
  |---|---|---|
  | `scripts/_lib/agy-health.sh` | shared AGY classifier (root cause) | `3a854e352d0445f42514d730e44baf2b9789a978` |
  | `scripts/dispatch-family-review.sh` | production dispatch wrapper | `d40ae22667e11584a4d965e8d1e44f1058ec5cd1` |
  | `scripts/verify-family-dispatch.sh` | production dispatch verifier | `14f4bd5c2d2730f7f3fa911f1bcbb8f1b1b84078` |
  | `examples/v1_10_0-agy-substrate-fixture.py` | executable AGY substrate harness | `03e63a640b46c9a62a39610e67c862fc7b03e5dd` |
  | `scripts/verify-all.sh` | sequential fixture registry | `43d246db92bdc51839f71ca7eb596a8ab156b418` |
  | `scripts/cli-probe.sh` | read-only regression surface | `2a91e58b88732556ec9532536e56b84acf80e846` |

  The blob column is recorded for provenance; the mechanical gate is
  `G-target-1`-style `git diff` against `5bdace4d`, which is what the manifest's
  `gate_prerequisites` and `cardinality_assertions` actually run.
- Historical issue-198 and i198-readj evidence is immutable diagnostic input.
  It is not restamped, edited, appended to, superseded in place, or counted.
- Author family: Claude. Any later counted B.1/D.2/D.5 seat excludes Claude and
  requires Codex/GPT via the Codex CLI, Gemini via AGY, and attested GLM via
  OpenCode/NeuralWatt. No fallback, substitution, or reduced roster is authorized.
- On 2026-07-13 the maintainer selected the held strict-provider path after
  Codex, AGY, and attested GLM readiness all passed. The maintainer also
  authorized exactly the previously defined parity correction from
  `6a96fdee19dd6d47d62bfc315e40d99a03669af1`: add only
  `agy_transcript_final` and `opencode_written_file_promoted` to the closed
  receipt `artifact_source` enum, with deterministic positive/negative fixtures
  and sequential `verify-all.sh` registration. No other runtime/schema
  expansion or historical receipt edit is permitted.

## 2. Reproduced root cause

At the routed base, `scripts/_lib/agy-health.sh:168-169`:

```bash
if agy_text_matches_auth_unavailable "$stdout_text" \
   || agy_text_matches_auth_unavailable "$stderr_text"; then
  printf 'auth-unavailable'
```

`agy_classify_streams` scans a **completed** dispatch's stdout for startup-auth
vocabulary. For an AGY review dispatch, stdout *is* the transported review. A
valid review that discusses the strings `auth unavailable` or `auth-unavailable`
therefore self-classifies as `agy_dispatch_fatal_class: auth-unavailable` — even
with empty stderr, an ordered-recovered wrapper log, and a completed response
stream. That is the shipped false positive preserved by the i198-readj Round-1
Gemini/AGY seat.

The defect is in **which inputs are admitted**, not in the vocabulary. The auth
patterns, the numbered class precedence (listener > sandbox > auth), the ordered
log-recovery rule, and the auth-login guidance semantics are all correct and are
preserved verbatim.

## 3. Design — completed-response provenance boundary

**Principle.** A stream *proven by the wrapper* to be the completed model
response is not startup-diagnostic input for auth classification. Genuine
startup-diagnostic channels remain fully eligible.

**Where the decision is made.** The production wrapper decides from facts it
owns and passes the decision **explicitly** into the shared classifier:

- `agy_classify_streams` gains a fourth positional argument,
  `stdout_provenance`. It defaults to `startup-diagnostic`. Only the exact
  literal `completed-response` makes stdout ineligible as auth-diagnostic input.
  Any other, unknown, or absent value keeps the pre-existing behavior, so the
  boundary is fail-closed by construction and every existing 3-argument caller
  (notably `scripts/cli-probe.sh` and the AGY preflight in
  `dispatch-family-review.sh`) is byte-for-byte unchanged in behavior.
- `dispatch-family-review.sh` computes the value in `agy_stdout_provenance()`
  from two facts it owns:
  1. the CLI attempt's **exit code is 0**; and
  2. the captured stdout passes the **existing** F35 completed-response /
     verdict-shape boundary, `is_substantive_raw_output` — the same predicate
     the wrapper already uses for the M5 429 recovery path (frontmatter with
     phase/role/family/deliverable_id/status at byte zero, an ATX H1, and a
     `## Verdict` section).

  Both conditions must hold. Nothing else grants provenance.

**What this explicitly does not do.**

- It does not trust a model-authored claim of completeness. The predicate is a
  deterministic classification of bytes the wrapper captured itself; a model
  saying "my output is complete" grants nothing.
- It does not create an ambient environment bypass. There is no env var; the
  value is a wrapper-computed argument.
- It does not silently suppress an error-shaped stdout that has **not** passed
  the completed-response/verdict-shape boundary. A startup auth failure cannot
  produce an exit-0, F35-verdict-shaped stdout, so such a stream keeps its
  existing eligibility and remains fatal.
- It does not delete, narrow, or special-case the literal phrases
  `auth unavailable` / `auth-unavailable`. `AGY_AUTH_UNAVAILABLE_PATTERN` and
  `AGY_AUTH_PATTERN` are unchanged.
- It does not alter class precedence. `local-listener-blocked` and
  `sandbox-filesystem-denied` continue to be evaluated over the combined
  stdout+stderr+log text exactly as before, so the global #198 precedence rule
  is untouched. (A completed review whose prose discusses a *listener or sandbox*
  denial would still classify on those classes. That is out of this charter's
  two named fixes, is fail-closed rather than fail-open, and is recorded here as
  an observation, not a change.)
- The legacy generic auth matcher `is_agy_auth_or_sandbox_or_interactive`, which
  `agy_dispatch_fatal_class` consults after the startup classifier, honors the
  same provenance decision for stdout. Otherwise a completed response could be
  re-classified `auth-or-sandbox-or-interactive` through the same defect. Its
  stderr eligibility is unchanged.
- Timeout and rate-limit classification are untouched.

### Acceptance criteria — provenance

- **AC-1.** A completed F35-valid AGY review response whose prose contains both
  `auth unavailable` and `auth-unavailable`, with empty stderr and an
  ordered-recovered wrapper log, completes: result `status: completed`, no
  `agy_dispatch_fatal_class`, wrapper exit 0. It is not reclassified by the
  legacy generic auth matcher.
- **AC-2.** The artifact for AC-1 is written from that response and still
  contains both literal phrases; its provenance fields (raw capture path, hashes,
  wrapper-owned log path) bind the completed stream.
- **AC-3.** A genuine startup auth failure whose diagnostic appears **only on
  stdout**, at exit 0, with empty stderr — i.e. an error-shaped stdout that never
  passed the verdict-shape boundary — still yields
  `agy_dispatch_fatal_class: auth-unavailable` and a failed dispatch.
- **AC-4.** A startup auth failure on **stderr** still yields `auth-unavailable`
  even when stdout is a completed F35 verdict (stderr is never suppressed by
  stdout provenance).
- **AC-5.** An unrecovered auth failure in the **wrapper-owned log** still yields
  `auth-unavailable`; the ordered keyring→silent-auth recovery rule is unchanged.
- **AC-6.** The AGY preflight classifier and `scripts/cli-probe.sh` are
  unchanged and fail-closed: a broken `agy auth status` still halts before
  dispatch with the existing `auth-unavailable` diagnostic and the existing
  `agy auth login` remediation guidance, and no env var bypasses it.

## 4. Design — forward review-target integrity guard

The i198-readj Round-1 intents cited `75a37e3fa5c3e73168758bc3a9e0901c82df6d84`,
a 40-hex value that does not exist; only its 8-character prefix matches the real
commit `75a37e3f891e1595b8f86714754a14b291d7e06a`. Nothing rejected it, because
nothing validated `review_target_commit` at all.

The trap is concrete and is why the guard cannot be naive: in a real repository,
a **bare** `git rev-parse <nonexistent-40-hex>` exits 0 and echoes the value back
unchanged. Only `git rev-parse --verify --quiet <sha>^{commit}` fails, and its
output must additionally be compared for equality.

`scripts/verify-family-dispatch.sh` therefore validates any **present**
intent-level `review_target_commit`, at intent scope, before per-dispatch work:

1. require the exact full 40-hex form (an abbreviated or prefix citation is
   refused outright);
2. resolve it as a **commit** in the detected adopter repository (`repo_root`,
   the same root the verifier already uses for artifact resolution, honoring
   `--adopter-root`);
3. reject a nonexistent lookalike rather than silently resolving its prefix;
4. accept a real full commit; and
5. preserve omission compatibility — a legacy intent that never declared the
   field verifies exactly as before.

Historical i198-readj bytes are not edited or restamped. The guard makes that
Round-1 citation mechanically rejectable **when that intent is explicitly
verified**; that historical failure is intentional and preserved. No committed
board swept by `verify-all.sh` declares `review_target_commit` (the production
strict-P3 delegation there is `issue-5-lifecycle-receipts`, which omits it), so
omission compatibility keeps the suite green.

### Acceptance criteria — target guard

- **AC-7.** An intent citing a real full 40-hex commit in the adopter repository
  verifies (exit 0).
- **AC-8.** An intent citing the nonexistent lookalike
  `75a37e3fa5c3e73168758bc3a9e0901c82df6d84`, whose short prefix matches a real
  commit, is rejected with a diagnostic naming the review-target guard, and is
  **not** silently resolved through its prefix.
- **AC-9.** An intent citing an abbreviated commit (e.g. `75a37e3f`) is rejected:
  the full 40-hex form is required.
- **AC-10.** An intent that omits `review_target_commit` verifies exactly as
  before (legacy compatibility).
- **AC-11.** The guard is exercised through the **production verifier**
  (`scripts/verify-family-dispatch.sh`) against a wrapper-produced intent/result
  pair. It does not implement a duplicate test-only oracle, and it is registered
  sequentially in `scripts/verify-all.sh`.

## 5. Test contract

The mandatory bidirectional cases are added to the existing executable AGY
substrate harness `examples/v1_10_0-agy-substrate-fixture.py` and run through its
production entry path (`scripts/dispatch-family-review.sh`), not a copied
classifier or text-only stub:

| Case | Stub mode | Asserts |
|---|---|---|
| Self-referential regression pin (AC-1, AC-2) | `completed_review_prose_auth_terms` | wrapper exit 0; `status: completed`; no `agy_dispatch_fatal_class`; artifact content contains both literals; artifact/raw/log provenance bound; ordered-recovered log persisted; empty stderr capture |
| Genuine startup auth failure, stdout-only, exit 0 (AC-3) | `auth_startup_stdout_only` | non-zero wrapper exit; `agy_dispatch_fatal_class: auth-unavailable`; failed dispatch. The case must **isolate stdout**: it asserts empty stderr and a wrapper-owned log that is non-empty but clean of auth vocabulary, then re-runs the production classifier over the same captures — auth-unavailable with stdout eligible, and **no class at all** with stdout eligibility withdrawn. Without that isolation an unrecovered auth line in the log would satisfy the class through log classification and the case would prove nothing. |
| Startup auth on stderr with a completed stdout (AC-4) | `auth_stderr_after_log_recovery` (existing) | `auth-unavailable` retained |
| Unrecovered auth in the wrapper log (AC-5) | `auth_failure_after_success` (existing) | `auth-unavailable` retained |
| Preflight remediation unchanged (AC-6) | `auth_broken`, `auth_stdout_unauth` (existing) | preflight halt; `auth-unavailable`; no env bypass |

`examples/i198-remediation-target-commit-fixture.py` covers AC-7..AC-11. It
reuses the same AGY substrate harness to produce a real wrapper-attested
intent/result pair, then rewrites only the intent's `review_target_commit` and
runs the production verifier for each case.

## 6. Out of scope

Auth vocabulary/pattern constants, direct-Gemini retirement, AGY fallback policy,
rate-limit/timeout semantics, listener/sandbox precedence, OpenCode
classification, strict-P3 core, provider-equivalence rules, route
trust/redaction, GLM grandfathering, historical receipts, and every issue-198 /
i198-readj artifact. `scripts/cli-probe.sh` is a read-only regression surface
and stays byte-unchanged. The sole schema exception is the separately authorized
closed-enum receipt parity correction named in §1; it changes no wrapper or
verifier runtime and admits exactly the two already-emitted provenance values.
No other runtime or schema expansion is authorized.

## 7. Lifecycle status

Phase A does not claim a passed B.1 gate. Phase C was completed under the
maintainer's original substrate exception. The maintainer subsequently selected
the strict-provider path after fresh readiness checks proved Codex, AGY, and
attested GLM available; B.1 is now authorized but remains unpassed until one
fresh coordinated three-family wave is mechanically complete and adjudicated.
D.2, D.5, post-board falsification, and D.6 remain closed by phase order, strict
P3 is not certified, and #198 remains open.
