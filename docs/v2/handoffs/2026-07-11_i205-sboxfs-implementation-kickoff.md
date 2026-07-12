# Issue #205 OpenCode Sandbox-Filesystem Hardening — Implementation-Orchestrator Kickoff

You are a **fresh Claude implementation-orchestrator and implementation-author
session**. Execute this one slice end-to-end. Activate Ontos first, inspect
GitHub issue #205, then read the controlling inputs below. Do not substitute a
subagent for the external family board, hand-author dispatch results, or claim
strict-P3 from fewer than three eligible non-author families.

Controlling inputs:

1. `AGENTS.md` and `Ontos_Context_Map.md`.
2. `docs/v2/handoffs/2026-07-10_post-v2.0.2-meta-orchestrator-prompt.md`.
3. `docs/trackers/post-v2.0.1-sequencing-roadmap.md`, Move 1 and its
   disposition-register row.
4. `docs/specs/issue-198-agy-health-classification-spec.md` and
   `review-board/mr-local-cli-class-fix-review-brief.md` for the prior precise
   local-failure-class precedent.
5. `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`,
   `examples/model-routing-opencode-fixture.py`,
   `examples/model-routing-neuralwatt-opencode-live-probe.py`, and
   `templates/02-phase-dispatch-handoff.md`.
6. Templates 00, 03, 04, 05, 06, 07, 08, 12, 13, 14, and 15.
7. `gh issue view 205`.

The Meta Orchestrator linted this handoff with:

```bash
bash scripts/check-meta-orchestrator-handoff.sh docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md
```

## Worktree Isolation

Shared/root checkout: `/Users/jonathanoh/Developer/workspaces/llm-dev-framework`
— meta/control-plane only. Do not implement, run the board, rebase, or push
there, and do not touch its unrelated untracked files.

Dedicated slice worktree: `/Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs`
on branch `codex/issue-205-opencode-sandbox-fs`, created fresh from the current
`origin/main` after this handoff lands. If it is missing, use:

```bash
git worktree add /Users/jonathanoh/Developer/workspaces/wt-i205-sboxfs -b codex/issue-205-opencode-sandbox-fs origin/main
```

Do not run `git checkout` or `git switch` in the shared/root checkout; those
operations are forbidden there. Before any long-running board dispatch,
provider-limited fallback, rebase, push/force-push, or lifecycle verification,
run `git status --short --branch` in the dedicated worktree and confirm the
expected branch and HEAD. Also run:

```bash
test "$(git branch --show-current)" = "codex/issue-205-opencode-sandbox-fs"
git merge-base --is-ancestor origin/main HEAD
```

Before push, fetch/rebase in this dedicated worktree, repeat the status check,
and require `test "$(git merge-base main HEAD)" = "$(git rev-parse main)"`.
Do not force-push without new explicit authority. If another session owns or
has drifted this branch/worktree/files, halt rather than taking them over.
Lock files such as `/tmp/llm-dev-glm-dispatch.lock` are secondary coordination
aids; the dedicated worktree is the concurrency boundary.

## 1. Deliverable id

deliverable_id: `i205-sboxfs`

Use `manifest_version: "2.1.0"` in `manifests/i205-sboxfs.yaml`. The
deliverable author family is `claude`; the counted non-author families are
`codex`, `gemini`, and `glm`.

## 2. User goal

Restore reliable OpenCode-routed GLM and Qwen execution by preventing OpenCode
from dying while opening its own `opencode.log`, while making any residual
occurrence diagnosable as `sandbox-filesystem-denied` instead of an upstream
HTTP failure or `malformed-output`. Success means each OpenCode dispatch gets
isolated writable wrapper-owned XDG data/state paths, persisted metadata
contains only redacted markers, existing trust/receipt semantics remain
unchanged, deterministic failure/cleanup regressions pass, and the real
attested GLM probe completes with its S6a sidecar.

### Phase 0 implementation charter

Implement only this behavior:

- Extend the closed `opencode_dispatch_failure_class` enum with
  `sandbox-filesystem-denied` in the producer, verifier, deterministic fixture,
  live-probe consumer, Template 02 documentation, and CHANGELOG.
- Classify a whole-line local open-denial stderr signature whose path is **exactly
  this capture's own wrapper-owned log path** — built from `re.escape()` of the
  lexical and realpath forms of `<XDG_DATA_HOME>/opencode/log/opencode.log`, with
  the captured path never lowercased and compared exactly, and `re.IGNORECASE`
  applied only to diagnostic words. It ranks after the strong Bun/SQLite migration
  class and before HTTP, auth, timeout, and generic output failures. Bare
  `FileSystem.open`, an adjacent-name path such as `notopencode`, a `.bak` suffix,
  another file, cross-line tokens, stdout/upstream prose, plain stderr prose, and a
  **foreign root** must not match. Classify SQLite/Bun over raw stdout+stderr
  first, then the capture-bound signature over raw stderr only, then sanitize, then
  run the unchanged generic classes on the sanitized streams.
- Give every OpenCode capture one private writable runtime root with distinct
  `XDG_DATA_HOME` and `XDG_STATE_HOME` children. Scope them only to the
  OpenCode version probe and every primary/fallback attempt for that capture;
  reuse them across bounded retries of that capture, never across captures.
  Clean the root on success, failure, signal, or early exit without breaking
  the wrapper's existing result/receipt lock cleanup. Use one composable
  cleanup owner (cleanup stack or capture-scoped subshell); do not install an
  `EXIT` trap that a later `trap - EXIT` silently erases or that overwrites an
  existing lock cleanup handler.
- Keep attempt stdout/stderr ephemeral until the local stderr classifier has
  run and every lexical/realpath spelling of the generated root has been
  replaced by a fixed marker. Derive raw captures, hashes, stderr tails,
  promotion inputs, results, receipts, logs, and attestation evidence only from
  the sanitized bytes; signals/early exits must not strand unsanitized output.
- Do not override `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`, and never
  modify or delete the user's OpenCode state.
- Extend the existing `command_env_redacted` object with only
  `XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`. Never
  persist the generated path in YAML, raw captures, stderr tails, receipts,
  route-attestation evidence, or logs.
- **Agent-pinned OpenCode boundary (the controlling design).** OpenCode 1.17.18
  **silently falls back** when `--agent` names a missing agent or a subagent, so the
  agent is pinned *and attested*. Inline config sets `default_agent: llm-dev-review`
  AND defines `llm-dev-review` as `mode: primary` with the exact selected
  provider/model and the duplicated restrictive policy. Invocation passes `--pure`
  and `--agent llm-dev-review`, omits `--auto`, sets
  `OPENCODE_DISABLE_PROJECT_CONFIG=1`, and keeps `--dir` at the adopter root.
  Preflight BOTH `opencode debug config --pure` and
  `opencode debug agent llm-dev-review --pure`; any missing/fallback diagnostic,
  wrong mode/model, extra enabled tool, wrong rule order, or mismatch is fail-closed
  **before model launch and before artifact mutation**.
- **Attest the effective agent, not raw config.** OpenCode appends a generated
  `external_directory` allow for its XDG tool-output path; permit **only** that
  wrapper-owned ephemeral runtime path. The claim is narrowed to: *the only
  adopter-tree write permission is the exact expected artifact.* Internal writes
  under the wrapper-owned XDG data/state are allowed and destroyed. Also attest the
  non-permission write controls — inline `plugin: []`, `formatter: false`,
  `lsp: false`, `snapshot: false`, `share: disabled`, `autoupdate: false`, and
  `enabled_providers` limited to the selected provider — subject to local capability
  validation. Pin the **global model** as well as the agent model. Attest **effective
  baseline+global+agent last-match semantics**, not a minimal permission array; the
  only active generated external allow is the lexical
  `XDG_DATA_HOME/opencode/tool-output/*`. `--pure` remains required. If the exact resolved posture cannot be
  proven, refuse before mutation and launch.
- **Never materialize provider secrets during preflight.** `debug config` expands
  `{env:API_KEY}` to the REAL secret on stdout. Run both preflights in the adopter
  repo cwd, with the same private XDG root and config shape but **safe placeholder**
  API-key/endpoint env values; pipe raw stdout/stderr only through bounded process
  memory into a parser emitting constant pass/fail diagnostics; never write, tee,
  shell-trace, echo, or include payload text in an error; destroy buffers
  immediately. Preflight must attest the same cwd/worktree and selected model/policy
  shape as the real run. XDG scope covers the version probe, **both preflights**,
  and all primary/fallback attempts.
- **Path semantics.** OpenCode `edit` patterns are relative to `instance.worktree`,
  not blindly `--dir`: require `git -C <adopter> rev-parse --show-toplevel` and
  realpath equality with the adopter root. Normalize the expected path to POSIX
  repo-relative and reject empty, absolute, `.`/`..` components, control characters,
  and the wildcard metacharacters `*` and `?`; other characters are literal.
- **Removals.** There is **no** adopter-root sentinel scan, sweep, or in-place
  rewrite — unauthorized, and it can corrupt unrelated files. **F38 production is
  disabled** for constrained rows.
- **Mechanical R30-B discriminator — no receipt-schema change.** A constrained row
  is defined entirely from already-valid result fields: `command_env_redacted`
  carries `XDG_DATA_HOME == "<redacted>"` AND `XDG_STATE_HOME == "<redacted>"`, and
  `command_argv_redacted` records `--pure` plus `--agent llm-dev-review` and omits
  `--auto`. `command_argv_redacted` must be a `list[str]` beginning exactly
  `["opencode","run"]` with `count("--pure")==1`, `count("--agent")==1`, the
  immediately following token exactly `llm-dev-review`, and no `--auto`; duplicates and
  the `--agent=<value>` joined form fail. A row presenting **any** marker component —
  either XDG key, `--pure`, the **literal `--agent` flag**, or the `llm-dev-review`
  token — is treated as attempting constrained semantics and must satisfy the
  **complete exact tuple**; partial markers fail. Under active R30-B the constrained
  `artifact_source` must be **explicitly present**. `opencode_promoted_artifact_*` is
  rejected by **key presence/prefix**, even when null/empty; existing truthiness
  behavior is preserved only for unmarked history. An explicit manifest
  `writes_files_non_interactively: false` still forbids a constrained `worker_file`.
  Marker validity and prefix rejection run **even without `--manifest`**; only the
  R30-B capability exception is manifest-aware. Complete marker emission is a **wrapper
  trust assumption** — total marker removal is indistinguishable from history. All
  **124** current OpenCode result rows carry zero marker components and are therefore
  mechanically historical; no claim is made about historical F38 *receipt schema*
  validity, only that verifier behavior for unmarked rows is unchanged. For that tuple only, R30-B allows `artifact_source` of `worker_file`
  or `raw_transcript_promoted`; a constrained row claiming
  `opencode_written_file_promoted` or any `opencode_promoted_artifact_*` field
  fails. Unmarked historical rows retain current R30-B/F38 behavior byte-for-byte.
- **Transaction root OUTSIDE the worktree (proven blocker).** A real OpenCode 1.17.18
  probe showed that with `read`+`glob`+`grep`/`list` allowed, a **broad glob/grep
  returns an in-tree quarantined file's path and content even when path-specific
  `read`/`list` denies exist** — breaking blind review and letting failed-primary bytes
  seed a fallback. The lease, journal, quarantined predecessor, and failed-attempt
  leaves therefore live **outside the real adopter root**, in a deterministic
  identity-checked mode-0700 transaction root under a wrapper-validated
  **same-filesystem sibling control root beneath `adopter_root.parent`**, keyed by
  `sha256(real adopter root + NUL + normalized expected path)`, created with **`mkdir`
  (its `EEXIST` failure IS the exclusivity primitive — there is no `mkdir` `O_EXCL`)**.
  Validate every component no-follow, `owner == euid`, mode 0700, regular directory, and
  `fstat(txn_root).st_dev == fstat(expected_parent).st_dev` **before any mutation**. An
  unsupported directory `fsync` or an `EXDEV` rename **fails pre-mutation**; there is
  **no copy fallback**. Transaction teardown is an **identity-checked CLOSED SET** of
  `unlink`/`rmdir` calls — **never recursive**. If
  no outside-adopter same-device location can be created, **fail closed — never fall
  back in-tree.** The attested final `external_directory` **deny must cover the
  transaction root**; only the reservation and the eventual published expected artifact
  are ever in-tree. Journal+`fsync` the transaction root and parent before the first
  rename and `fsync` affected dirs after every rename.
- **Foreign identity at the expected leaf.** If the leaf becomes a symlink/dir/special
  entry, or an inode whose identity is unrecognized/foreign, **do not mutate or restore
  over it**: preserve the predecessor and the transaction for manual recovery. Only an
  absent leaf or authorized regular capture output (the pinned reservation inode)
  permits normal rollback/commit. Probed: OpenCode 1.17.18 **preserves the precreated
  reservation inode** on write. Symlink (incl. dangling),
  directory, and special entries refuse pre-launch untouched (F19 preserved). The
  original regular predecessor is renamed once capture-wide; each attempt takes a
  fresh `O_EXCL`/no-follow 0600 reservation with dev/inode pinned; a retry removes
  only that attempt's leaf. Rollback restores the **original inode** preserving
  bytes, mode, owner, ACL/xattrs, and mtime — ctime and parent-directory timestamps
  are explicitly excluded.
- **Supervisor and quiescence.** `Popen` under a blocked mask is invalid (the child
  inherits it): spawn via feature-gated
  `os.posix_spawn(setsid=True, setsigmask=(), setsigdef=HUP/INT/TERM)`, failing
  before mutation if the capability is absent. The **supervisor itself** blocks
  HUP/INT/TERM across `posix_spawn` → persist PID/PGID + journal + `fsync` → unblock,
  while the child resets to an empty mask and default dispositions. On spawn/journal
  failure the returned PID's group is **boundedly drained** before rollback. The
  supervisor **never enters a blocking reap** when the leader misses its deadline. Poll `waitid(WNOHANG|WNOWAIT)`; never
  block on `waitid` before `TERM`ing a live child. Keep the leader **unreaped** while
  every destructive group signal is issued; reap only afterwards; then use signal-0
  probes only and never signal that PGID again. `ESRCH` permits artifact consumption;
  any non-`ESRCH` at deadline is a conservative failure — consume, hash, attest, and
  restore **nothing**, leaving the transaction intact. `ESRCH` proves only that the
  **original process group** is gone: a descendant that **detaches into a new session**
  is an explicit residual. Catchable `HUP`/`INT`/`TERM`
  roll back **only after proven quiescence** and preserve 129/130/143. `SIGKILL` to
  wrapper or supervisor is outside automatic rollback: the fsynced lease/journal is
  preserved for manual recovery, the next invocation refuses, and no stale journalled
  PGID is ever signalled. The one shell trap coordinates cancellation and waits and
  **never mutates transaction state inside a trap**.
- **worker_file / F36 branches and the commit boundary.** After quiescence:
  `worker_file` stages from the fstat-pinned reservation; otherwise, if sanitized
  stdout yields a valid verdict, the attempt reservation/output is discarded and
  sanitized normalized stdout is staged, recorded honestly as
  `raw_transcript_promoted`. Both publish staged sanitized bytes atomically; F38 has
  no constrained branch. `RESULT_COMMITTED` is the linearization point: prepare+fsync
  the result temp under the result lock, publish+fsync the artifact, atomically
  rename+fsync the completed result, then journal+fsync `RESULT_COMMITTED`. Before
  it, catchable cleanup may roll back after quiescence; after a durable completed
  result binds capture_id+artifact hash+source, the artifact is **never** rolled
  back. The lease is held through the receipt append; a receipt failure leaves the
  honest artifact and completed result with no receipt (verification fails) and must
  not restore the predecessor. Ambiguous journal/result state fails closed for manual
  recovery.
- **The narrowed provable claim.** No unsanitized runtime-root bytes enter any
  wrapper-controlled artifact or evidence surface; an out-of-policy write fails and
  is reported **without being mutated**. Explicit residuals: hostile replacement
  binary or permission-engine bypass, unmanaged same-UID writers, and writes outside
  the adopter root.
- Preserve the #211 offset-500 classifier, all existing failure precedence,
  advisory/attested distinctions, the S6a same-capture binding, caller
  environment, historical receipt bytes, and existing receipt/schema versions.

Expected classifier order:

1. `local-cli-error` for strong Bun/SQLite migration signatures;
2. `sandbox-filesystem-denied` for the strong local stderr log-path signature;
3. `rate-limit-429`;
4. `auth-401-403`;
5. `not-found-404`;
6. `server-5xx`;
7. `timeout`;
8. `missing-auth`;
9. `malformed-output`.

Primary product allowlist:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `templates/02-phase-dispatch-handoff.md`
- `CHANGELOG.md`

The Phase 0 manifest may additionally allow only this slice's spec, tracker,
manifest, handoff reference, review/prompts/captures/receipts, D.6, retro, and
Ontos log. Do not change `route_attestation.py`, route-attestation profiles,
receipt schemas, `strict_p3_core`, AGY health code, historical evidence, or
`scripts/verify-all.sh`.

The deterministic fixture must prove (exact per-prefix counts are pinned in the
manifest and are mechanically checked against the spec's enumeration):

- the classifier: the observed capture-bound signature and three further positives
  resolve to `sandbox-filesystem-denied`; a strong Bun/SQLite collision remains
  `local-cli-error`; and all nine near misses — another file, bare
  `FileSystem.open`, an adjacent directory name, a `.bak` suffix, cross-line tokens,
  stdout prose, a stderr upstream envelope, plain stderr prose, and a **foreign
  root** — do not resolve to the new class;
- `PASS policy:` (17) — agent pinned and attested via both preflights; fallback /
  wrong mode / wrong model / extra tool / wrong rule order fails closed before launch
  and mutation; effective-agent attestation; only the generated wrapper-owned XDG
  `external_directory` exception; non-permission controls attested; exact expected
  write succeeds while sibling, dynamic, multi-file-patch, external, bash, task,
  custom, and MCP writes are denied; path semantics and metacharacter rejection;
  preflights never materialize provider secrets;
- `PASS xdg-isolation:` (10) — per-capture roots spanning the probe, both preflights,
  and every attempt; caller env preserved; sanitization and sentinel scan; resolved
  config never persisted;
- `PASS supervisor:` (17) — `posix_spawn(setsid, setsigmask=(), setsigdef)`; capability
  absence fails before mutation; `waitid(WNOHANG|WNOWAIT)` ordering; leader kept
  unreaped through every destructive signal; signal-0 probes only after reap; `ESRCH`
  gates consumption; non-`ESRCH` is conservative failure; catchable 129/130/143 after
  proven quiescence; `SIGKILL` leaves fail-closed state;
- `PASS artifact-txn:` (23) — identity-checked transaction directory, component-wise
  no-follow traversal, never auto-reclaimed, journal/fsync ordering, refusals,
  once-capture-wide predecessor rename, original-inode rollback, fresh per-attempt
  reservations, and no fallback contamination;
- `PASS commit:` (12) — worker_file/F36 branches, atomic publication, `RESULT_COMMITTED`
  ordering, no rollback after commit, and the receipt-under-lease rule;
- `PASS r30b:` (11) — partial-marker failures, marked `worker_file` pass, marked F36
  pass, marked F38/provenance fail, unmarked historical F38 pass;
- `PASS no-sweep:` (4) — behavioral: constrained sibling/dynamic writes are denied and
  absent, an unrelated pre-existing sentinel-bearing sibling is byte-unchanged, and no
  adopter-root scan or mutation occurs;
- existing classification fixtures remain unchanged and green.

## 3. Exact artifact list through Phase E

Control-plane input already committed before routing:

- `docs/v2/handoffs/2026-07-11_i205-sboxfs-implementation-kickoff.md`

Phase 0:

- `manifests/i205-sboxfs.yaml`
- `docs/trackers/i205-sboxfs.md`

Phase A:

- `docs/specs/i205-sboxfs-spec.md`

Phase B.1:

- The unsuffixed intent/result/prompts/verdicts below are immutable round-1
  evidence. Preserve byte-identical `.r1` snapshots; do not repurpose the
  unsuffixed paths after the round-1 Codex blocker and GLM route-redaction
  failure.
- `review-board/i205-sboxfs/B.1-dispatch-intent.yaml`
- `review-board/i205-sboxfs/B.1-dispatch-result.yaml`
- `review-board/i205-sboxfs/prompts/B.1-codex-peer.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-gemini-alignment.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-glm-adversarial.prompt.md`
- `review-board/i205-sboxfs/B.1-codex-peer.md`
- `review-board/i205-sboxfs/B.1-gemini-alignment.md`
- `review-board/i205-sboxfs/B.1-glm-adversarial.md`
- Rounds 1 and 2 are **superseded history**, not final. Round 2 returned
  2 approve / 1 request-changes (codex peer), so it is **not** the Phase-C gate.
  Its evidence is preserved immutably: `B.1.r1-*`/`B.1.r2-*` intent and result
  pairs, `.r1`/`.r2` prompt and verdict paths, and byte-identical normative
  copies of both rounds' verdicts under `docs/reviews/i205-sboxfs-B.1-*.r1.md`
  and `docs/reviews/i205-sboxfs-B.1-*.r2.md`.
- **Round 3 is the normative, final B.1 round, and its unanimity is the Phase-C
  gate.** Phase C does not open until all three counted seats approve at r3 and
  the r3 bundle verifier exits 0. Final evidence uses
  `B.1.r3-dispatch-intent.yaml`, `B.1.r3-dispatch-result.yaml`, `.r3`
  prompt/verdict paths, the same three dispatch IDs, and wrapper-owned
  `--round 3` supersession links. Seed each round's result from the previous
  round's byte-identical snapshot; only the newer copy may gain result-row
  backlinks.
- Byte-identical normative copies of the **final r3** verdicts under
  `docs/reviews/i205-sboxfs-B.1-*.r3.md`.
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`

Phase C product implementation:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `templates/02-phase-dispatch-handoff.md`
- `CHANGELOG.md`

Phase D.2 and D.3:

- `review-board/i205-sboxfs/D.2-dispatch-intent.yaml`
- `review-board/i205-sboxfs/D.2-dispatch-result.yaml`
- `review-board/i205-sboxfs/prompts/D.2-codex-adversarial.prompt.md`
- `review-board/i205-sboxfs/prompts/D.2-gemini-peer.prompt.md`
- `review-board/i205-sboxfs/prompts/D.2-glm-alignment.prompt.md`
- `review-board/i205-sboxfs/D.2-codex-adversarial.md`
- `review-board/i205-sboxfs/D.2-gemini-peer.md`
- `review-board/i205-sboxfs/D.2-glm-alignment.md`
- `docs/reviews/i205-sboxfs-D.2-codex-adversarial.md`
- `docs/reviews/i205-sboxfs-D.2-gemini-peer.md`
- `docs/reviews/i205-sboxfs-D.2-glm-alignment.md`
- `docs/reviews/i205-sboxfs-D.3-canonical-verdict.md`

Phase D.4 is conditional, only if D.3 preserves blockers or post-board
falsification reproduces one:

- `docs/reviews/i205-sboxfs-D.4-fix-summary.md`
- new round-suffixed prompts, verdicts, results, and receipts under
  `review-board/i205-sboxfs/`; preserve earlier evidence rather than
  overwriting or relabeling it.

Phase D.5:

- `review-board/i205-sboxfs/D.5-dispatch-intent.yaml`
- `review-board/i205-sboxfs/D.5-dispatch-result.yaml`
- `review-board/i205-sboxfs/prompts/D.5-codex-verifier.prompt.md`
- `review-board/i205-sboxfs/prompts/D.5-gemini-verifier.prompt.md`
- `review-board/i205-sboxfs/prompts/D.5-glm-verifier.prompt.md`
- `review-board/i205-sboxfs/D.5-codex-verifier.md`
- `review-board/i205-sboxfs/D.5-gemini-verifier.md`
- `review-board/i205-sboxfs/D.5-glm-verifier.md`
- `docs/reviews/i205-sboxfs-D.5-codex-verifier.md`
- `docs/reviews/i205-sboxfs-D.5-gemini-verifier.md`
- `docs/reviews/i205-sboxfs-D.5-glm-verifier.md`

Shared dispatch evidence:

- `review-board/i205-sboxfs/lifecycle-receipts.yaml` is the wrapper-owned
  append/supersession index; the wrapper may add r2 backlinks to prior rows,
  but operators must not edit those rows manually.
- wrapper-owned prompts under `review-board/i205-sboxfs/.prompts/`
- raw captures under `review-board/i205-sboxfs/.raw/`
- attestation sidecars under `review-board/i205-sboxfs/.route-attestation/`

Mandatory post-board falsification, after D.5 and before D.6:

- `review-board/i205-sboxfs/post-board-falsification-request.md`
- `review-board/i205-sboxfs/post-board-falsification-review-codex.md`
- `review-board/i205-sboxfs/post-board-falsification-adjudication.md`
- if needed, round-suffixed rerun request/review/adjudication artifacts.

Generate the request and adjudication scaffolds with:

```bash
scripts/llm-dev falsification request post-board --manifest manifests/i205-sboxfs.yaml --out review-board/i205-sboxfs/post-board-falsification-request.md
scripts/llm-dev falsification adjudication --manifest manifests/i205-sboxfs.yaml --stage post_board --out review-board/i205-sboxfs/post-board-falsification-adjudication.md
```

Phase D.6:

- `docs/reviews/i205-sboxfs-D.6-final-approval.md`

Its gate table includes `Advisory falsification blockers resolved`, evidence
class `command-exit-0`, reproducing
`bash scripts/verify-falsification-loop.sh --manifest
manifests/i205-sboxfs.yaml --stage post_board`.

Phase E:

- `docs/retros/i205-sboxfs-retro.md`
- finalized `docs/trackers/i205-sboxfs.md`
- `docs/logs/2026-07-11_i205-sboxfs.md`, produced through
  `ontos log -e "i205-sboxfs"` and completed with Goal, Key Decisions,
  Alternatives Considered, Impacts, and Testing.

The Meta Orchestrator, not this slice, reconciles the shared disposition
register, v2 implementation tracker, and ROADMAP after the PR returns.

## 4. Strict-provider path

Strict-P3 is the required/default path. The fresh Claude author is excluded.
Use exactly these counted seats in every bundle:

| Phase | Family | Role | CLI/model | Template |
|---|---|---|---|---|
| B.1 | codex | peer | codex / auto | `03-review-board-peer@1.0.0` |
| B.1 | gemini | alignment | AGY / auto | `04-review-board-alignment@1.0.0` |
| B.1 | glm | adversarial | OpenCode / `glm-5.2` | `05-review-board-adversarial@1.1.0` |
| D.2 | codex | adversarial | codex / auto | `05-review-board-adversarial@1.1.0` |
| D.2 | gemini | peer | AGY / auto | `03-review-board-peer@1.0.0` |
| D.2 | glm | alignment | OpenCode / `glm-5.2` | `04-review-board-alignment@1.0.0` |
| D.5 | codex | verifier | codex / auto | `15-verifier@1.0.0` |
| D.5 | gemini | verifier | AGY / auto | `15-verifier@1.0.0` |
| D.5 | glm | verifier | OpenCode / `glm-5.2` | `15-verifier@1.0.0` |

Each phase intent contains three rows with `authoring_session_family: claude`,
`meta_orchestrator_family: codex`, `deliverable_author_family: claude`, and
`artifact_root: review-board/i205-sboxfs`. Every GLM row is non-advisory and
declares `family: glm`, `expected_cli: opencode`, `expected_model: glm-5.2`,
`serving_provider: neuralwatt`, `evidence_trust_tier:
attested-third-party`, and `route_attestation_profile_id:
neuralwatt-opencode-glm-5-2-v1`. Gemini uses `--expected-cli agy --model
auto`; Codex uses `--model auto`. `--lens` must equal the intent role exactly.

Run each seat through `scripts/dispatch-family-review.sh` with its exact
prompt, artifact, intent, result, and dispatch id, plus
`--adopter-root "$PWD" --manifest manifests/i205-sboxfs.yaml
--append-receipt review-board/i205-sboxfs/lifecycle-receipts.yaml --phase
B.1|D.2|D.5 --template-id <the table id> --template-version <the table
version>`. Do not hand-author results or receipts. Use frontmatter-first output
for AGY. Pre-scan every GLM prompt/identifier for secrets and constrain GLM
output to verdict bytes only.

Before Phase C, wrap the B.1 GLM dispatch in a fresh outer writable
`XDG_DATA_HOME`/`XDG_STATE_HOME` workaround. After Phase C, do not externally
supply XDG paths: the implementation must prove wrapper ownership. Serialize
every GLM/OpenCode seat with the atomic mkdir mutex:

```bash
lock=/tmp/llm-dev-glm-dispatch.lock
until mkdir "$lock" 2>/dev/null; do sleep 30; done
echo "i205-sboxfs:$dispatch_id $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$lock/holder"
# Run exactly one OpenCode dispatch here.
rm -f "$lock/holder"
rmdir "$lock"
```

Release the mutex immediately after the one wrapper invocation. If held for
more than 30 minutes, inspect its holder and verify no live OpenCode process
owns it before treating it as stale.

After every bundle, use `scripts/verify-family-dispatch.sh
--require-complete` with the exact manifest/intent/result/adopter root. After
D.5 concurrence, run the mandatory independent Codex post-board falsification
review, adjudicate every proposed reproducer, complete any required D.4/rerun,
and only then execute D.6.

Strict acceptance commands include:

```bash
scripts/llm-dev strict-p3-commands manifests/i205-sboxfs.yaml
bash scripts/verify-lifecycle.sh manifests/i205-sboxfs.yaml --mode strict-p3
bash scripts/verify-d6-gate.sh --strict-p3 --manifest manifests/i205-sboxfs.yaml docs/reviews/i205-sboxfs-D.6-final-approval.md
bash scripts/verify-p3.sh --manifest manifests/i205-sboxfs.yaml
```

The lifecycle verifier must report exactly `strict_p3_review_complete` and
strict D.6 must exit 0.

## 5. Provider-limited fallback path

No provider-limited fallback is pre-authorized. Perform bounded diagnosis and
same-family retries first. Fewer than three eligible non-author families is
fallback by definition; 2-of-3 must never be called strict-P3. If a counted
leg remains unavailable, preserve its failed dispatch evidence, stop before
claiming completion, and request **fresh maintainer authorization** explicitly
naming `provider-limited-review-exception` from the Meta Orchestrator.

Only after that authorization, record the authorization reference,
`fallback_evidence_mode`, `harness_blocked_families[]`,
`harness_blocked_providers[]`, and `re_adjudication_queue[]` in the manifest.
Every B.1/B.3/D.2/D.3/D.5 artifact carries the canonical fallback frontmatter
and banner. Generate fallback receipts only with `scripts/llm-dev
record-fallback-receipt --from-failed-dispatch`; D.4 fix-author work and D.6
final approval remain honest non-fallback work. Post-board falsification, D.6,
Phase E, commit, push, and the draft PR remain mandatory.

Authorized fallback finishes only when:

```bash
bash scripts/verify-lifecycle.sh manifests/i205-sboxfs.yaml --mode provider-limited-fallback
bash scripts/verify-d6-gate.sh --manifest manifests/i205-sboxfs.yaml docs/reviews/i205-sboxfs-D.6-final-approval.md
```

reports `provider_limited_fallback_complete`. It may never claim strict-P3.
The exact final response string is:

`provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

If authorization is declined, follow the stop-only path with the failed
bundle; do not fabricate or silently omit evidence.

## 6. Stop-only path

Stop only for a narrow prerequisite or authority failure:

- a referenced spec/helper is absent, the manifest is malformed, or a required
  verifier has been removed;
- the implementation escapes the Phase 0 allowlist;
- a frozen contract or historical receipt would require modification;
- the change reveals an out-of-scope defect in `strict_p3_core`, trust tiers,
  route redaction, receipt provenance, or S6a attestation semantics;
- another active session owns/drifts the branch, worktree, or files;
- maintainer instructions conflict; or
- the same `(deliverable, phase, role, family)` tuple halts three times and the
  circuit breaker forbids a fourth dispatch.

CLI unavailable is NOT a stop condition by itself; it routes to bounded
substrate diagnosis and then the authorization-controlled provider-limited
fallback path. If strict dispatch is impossible and fallback is declined,
halt `capability-mismatch`. Use only Template-00 classes (`input-missing`,
`scope-violation`, `tool-gap`, `spec-defect`, `framework-defect`,
`capability-mismatch`, or `process-substitution`). A halt report says `HALTED`,
names the class/phase/blocker/command/artifact/recovery, and emits no completion
status.

## 7. Validation commands

Run these exact commands on the final slice tip:

```bash
bash -n scripts/dispatch-family-review.sh scripts/verify-family-dispatch.sh
python3 -m py_compile examples/model-routing-opencode-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py
python3 examples/model-routing-opencode-fixture.py
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml
bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main
bash scripts/verify-frontmatter.sh
git diff --check
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r3-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r3-dispatch-result.yaml --adopter-root "$PWD"
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/D.2-dispatch-intent.yaml --result review-board/i205-sboxfs/D.2-dispatch-result.yaml --adopter-root "$PWD"
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/D.5-dispatch-intent.yaml --result review-board/i205-sboxfs/D.5-dispatch-result.yaml --adopter-root "$PWD"
bash scripts/verify-falsification-loop.sh --manifest manifests/i205-sboxfs.yaml --stage post_board
bash scripts/verify-all.sh
```

Run the real post-fix GLM regression while holding the shared mkdir mutex and
without externally supplying XDG homes:

```bash
env -u XDG_DATA_HOME -u XDG_STATE_HOME NEURALWATT_PROBE_FAMILY=glm python3 examples/model-routing-neuralwatt-opencode-live-probe.py
```

Acceptance requires a completed GLM receipt, no failure class, valid S6a
sidecar, all focused and full-suite checks green, the emitted strict-P3 command
block green, literal `strict_p3_review_complete`, and strict D.6 exit 0.

## 8. Commit / tag / push / merge / issue-closure policy

`git commit` is a session action; tag, merge, release, and issue closure are maintainer-deferred.

| Release action | Performed in this session | Maintainer-deferred |
|---|---:|---:|
| `git commit` intentional slice commits | yes | no |
| `git tag` | no | yes |
| `git push` slice branch after merge-base/validation checks | yes | no |
| Open draft PR | yes | no |
| Mark PR ready / merge | no | yes |
| GitHub release | no | yes |
| Close issue #205 | no; propose with evidence | yes |
| Shared tracker/ROADMAP reconciliation | no | Meta Orchestrator |
| Branch/worktree cleanup | no | yes, after merge decision |

The only merge authorization grammar is:
`yes, mark PR #N ready and merge via merge commit`. Do not infer it. Do not
force-push, tag, publish a release, close the issue, or clean the worktree.

## 9. Final response status language

End with exactly one applicable completion string:

- strict path: `strict_p3_review_complete`
- authorized fallback path:
  `provider_limited_fallback_complete; strict P3 not certified; maintainer release actions deferred`

Also report the D.6 command/exit, draft PR URL, branch tip, board cardinality,
live-probe result, validation summary, and deferred actions. A stop-only report
uses `HALTED` plus its exact Template-00 class and evidence trail and must not
emit either completion string.

## 10. Lifecycle ownership and role split

The implementation-orchestrator owns the slice lifecycle end-to-end:
activation and Phase 0 scope lock, Phase A spec, deterministic implementation,
external board dispatch, receipt/artifact collection, canonical consolidation,
finding fixes, redispatch, post-board falsification/adjudication, D.6, Phase E,
commit, push, and draft PR creation. The Meta Orchestrator remains
control-plane and does not run the board or implement this slice unless it
explicitly delegates a named execution role.

- Lifecycle dispatcher/operator: this fresh Claude implementation-orchestrator
  session.
- Implementation author/fix-author: Claude.
- External review/verifier/final-approval seats: counted Codex, Gemini via AGY,
  and attested GLM reviewers/verifiers; D.6 is mechanically executed from their
  receipts and is not a Claude self-review seat.

The implementation orchestrator may run external board dispatches as
dispatcher, but must not count its own family as a review/verifier seat.
Claude must be absent from every counted B.1, D.2, and D.5 row.
