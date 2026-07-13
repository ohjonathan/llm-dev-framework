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
- Classify a whole-line local open-denial **stderr** signature whose path is **exactly this
  capture's generated `XDG_DATA_HOME/opencode/log/opencode.log` spelling** — built from
  `re.escape()` of its lexical and realpath forms, with the captured path never lowercased and
  compared exactly, and case-insensitivity applied only to the diagnostic words. It ranks after
  the existing strong Bun/SQLite migration class and before HTTP, auth, timeout, and generic
  output failures. Bare `FileSystem.open`, an adjacent-name path such as `notopencode`, a
  `.bak` suffix, another file, cross-line tokens, stdout/upstream prose, plain stderr prose,
  and a **foreign root** must not match. **Per attempt, before M5**: raw Bun/SQLite first, then
  the raw capture-bound stderr signature, bind the local class, sanitize, then the unchanged
  generic classes. **Either local class suppresses wrapper fallback**; otherwise existing
  fallback behavior is unchanged.
- Give every OpenCode capture one private writable runtime root (Python `tempfile.mkdtemp`
  under a validated absolute temp parent, mode 0700, identity recorded) with distinct
  `XDG_DATA_HOME` and `XDG_STATE_HOME` children. **Scope them to the OpenCode version probe
  and every EXISTING primary/fallback attempt for that capture**; one capture owns one root,
  reused across its existing bounded attempts, never across captures.
- **Supervise** the version probe and each existing attempt in a fresh process group/session,
  with the Bash-visible supervisor **backgrounded and an interruptible wait** (a foreground child
  makes Bash defer its traps). On a catchable signal, latch and forward the first
  `HUP`/`INT`/`TERM`; send `TERM`, then a bounded `KILL`, to the child process group.
- **"Proven quiescence" is withdrawn.** Two states are defined, and **neither proves tree-wide
  descendant termination**:
  - **`managed-group-drained`** — the original process group returns `ESRCH`.
  - **`capture-stable`** — all four of: the supervisor's stdout/stderr pipes have reached **EOF**;
    the **direct child has been reaped**; the **nonce acknowledgement matched**; and the original
    process group returns **`ESRCH`**.
  An **escaped descendant retaining a capture pipe prevents EOF**, so `capture-stable` is never
  reached and the wrapper **fails closed**. A **detached descendant that closes the capture pipes
  but retains an XDG path** is an **explicit residual risk, not a solved condition**.
- **Capture spool handling — defense in depth, NOT a same-UID boundary.** The child is given **no
  capture pathname**. The supervisor creates **mode-0600, non-inheritable** temporary spool
  descriptors that are **either never linked or unlinked before child spawn** (`st_nlink == 0` at
  spawn), carry **`FD_CLOEXEC`**, and are **non-inheritable**. **No spool descriptor is inherited.**
  Among capture-storage descriptors, only the **stdout/stderr pipe write ends** are passed;
  **existing stdin handling remains unchanged**. **No spool pathname enters argv or the
  environment.** Spool fds are **closed promptly after their final processing read** (hygiene only —
  **not** claimed to defeat `ptrace` or a prior hostile duplicate). Behavior is **not gated on
  `/proc` denial**: an optional Linux probe may report host policy and **either outcome is
  acceptable**. This removes ordinary pathname-based reopen
  and accidental descriptor inheritance — **it is defense in depth, NOT a same-UID security
  boundary**. On hosts permitting cross-process descriptor discovery/duplication (`/proc/<pid>/fd`,
  `pidfd_getfd`, `ptrace`, subject to host policy), **a hostile same-UID escaped descendant may still
  reach an open spool descriptor**. Cross-process-FD access and hostile same-UID
  supervisor-memory/process tampering are **explicit residual risks outside Move-1**, and
  **`capture-stable` does not attest spool integrity against them**. No cgroups, prctl/ptrace
  policy, process-tree enumeration, privilege separation, sandboxing, or platform-specific
  containment is added. **Classify, sanitize, and persist only after `capture-stable`**; after it,
  processing uses **one wrapper-owned post-capture snapshot**, every **capture-derived** persisted
  surface — and every hash, metadata field, and diagnostic derived from it — derives **only from the
  sanitized snapshot**, and **the spool is not reread for persistence**. **rev11.4 (R4.6):**
  **ONLY model-written `worker_file` / F38 bytes are not run through the capture-runtime-root
  sanitizer.** **ALL EXISTING artifact acceptance/rejection gates REMAIN UNCHANGED and still apply**
  (F35/frontmatter, schema/shape/family/role, existing secret scans, F36/F38 rules, verifier
  re-scan) — i205 adds **no new** generated-root-specific sanitizer or rejection predicate. The exact
  integrity bindings (`artifact_sha256`, F38 promoted hash, receipt output-artifact hash,
  `live_probe` artifact hash) bind the **FINAL ACCEPTED on-disk artifact bytes**. **F36 is
  CAPTURE-DERIVED** (it promotes raw stdout): it stays **INSIDE** the sanitizer boundary and is
  **sanitized before downstream use**. **rev11.5 adds:** the **bounded R3 local-class DECISION provenance** is the **SOLE** exception to
  snapshot-only derivation (R4.7) — the raw snapshot may be read **only** to choose a **closed-enum**
  member, **only that enum value persists**, and **no raw byte, generated-root spelling, path,
  excerpt, diagnostic, or pre-sanitization hash may persist**. **F36's MECHANICS are unchanged while
  it consumes the SANITIZED snapshot, but for ROOT-BEARING captures its persisted bytes and hashes
  INTENTIONALLY DIFFER (R4.8)** — the rev11.4 promise of "no F36 product behavior changes" is
  **WITHDRAWN**.
- **Cleanup is identity-checked, fd-rooted, no-follow, BEST-EFFORT** — not "safe". **Abort cleanup
  and leave residue** on ambiguity, **repopulation**, or a **non-empty directory**. Add **no**
  projection, transaction, or rollback subsystem.
- **Temporal/failure semantics (exact):** a caught signal, or a failure to reach `capture-stable`,
  **before the first persistence write** ⇒ **no capture-derived persistence**. **`SIGKILL` to the
  wrapper is uncatchable**; if it arrives **after persistence begins**, **no rollback is promised**
  and a **sanitized prefix may remain**. A **supervisor-issued `SIGKILL` to the child process
  group** is distinct, and processing **may continue** after `capture-stable`. The wrapper-created
  root **starts at mode 0700**, but residue is **left as-is** and may subsequently be **renamed or
  chmodded**: say **"best-effort residue may remain"**, never "private mode-0700 residue
  preserved". **No result/artifact transaction semantics change.**
- Keep attempt stdout/stderr ephemeral until the local classifier has run and every spelling of
  the generated root (lexical, realpath, JSON-escaped, `file://`, and the bare sentinel) has
  been replaced by a fixed marker. **Scrub, before persistence, exactly these surfaces:** the
  wrapper-owned stdout/stderr captures, **the OpenCode `--version` probe output**, **the supervisor
  diagnostics**, raw sidecars, stderr tails, result/receipt metadata, wrapper logs, and
  **route-attestation evidence — sanitized *before* persistence**. **Every hash of a surface in this
  boundary is derived from sanitized bytes**; **rev11.4 (R4.6):** **ONLY model-written `worker_file` / F38 bytes are not run through the capture-runtime-root
  sanitizer.** **ALL EXISTING artifact acceptance/rejection gates REMAIN UNCHANGED and still apply**
  (F35/frontmatter, schema/shape/family/role, existing secret scans, F36/F38 rules, verifier
  re-scan) — i205 adds **no new** generated-root-specific sanitizer or rejection predicate. The exact
  integrity bindings (`artifact_sha256`, F38 promoted hash, receipt output-artifact hash,
  `live_probe` artifact hash) bind the **FINAL ACCEPTED on-disk artifact bytes**. **F36 is
  CAPTURE-DERIVED** (it promotes raw stdout): it stays **INSIDE** the sanitizer boundary and is
  **sanitized before downstream use**. **rev11.5 adds:** the **bounded R3 local-class DECISION provenance** is the **SOLE** exception to
  snapshot-only derivation (R4.7) — the raw snapshot may be read **only** to choose a **closed-enum**
  member, **only that enum value persists**, and **no raw byte, generated-root spelling, path,
  excerpt, diagnostic, or pre-sanitization hash may persist**. **F36's MECHANICS are unchanged while
  it consumes the SANITIZED snapshot, but for ROOT-BEARING captures its persisted bytes and hashes
  INTENTIONALLY DIFFER (R4.8)** — the rev11.4 promise of "no F36 product behavior changes" is
  **WITHDRAWN**. The serialized result, receipt, and
  route-attestation documents **are themselves sanitized surfaces**. **Best-effort residue may remain**; there is **no absolute "no stranded
  output" guarantee**, and **no claim** that arbitrary adopter files written by the external CLI
  are cleaned or scrubbed.
- **Environment (exact statement):** *The only child-environment rebinding is `XDG_DATA_HOME` and
  `XDG_STATE_HOME`, as chartered. The wrapper does not set, clear, or rebind `HOME`,
  `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`; existing argv and configuration-discovery inputs remain
  unchanged.* The wrapper never deletes, relocates, or directly writes the real HOME/config/cache,
  and makes **no claim** that the externally configured OpenCode process never touches its own
  config tree.
- **Producer/verifier (exact statement):** *Producer MUST emit both exact redacted markers on
  every newly produced OpenCode result and appended receipt. Verifier enforces only pair
  atomicity/exact values when either key is present; rows with neither remain
  historical-compatible because no age discriminator. No discriminator added.* The markers are
  `XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"`. **No `artifact_source`
  predicate and no F38 key rejection.** Never persist the generated path in YAML, raw captures,
  stderr tails, receipts, route-attestation evidence, or logs.
- **Preserve unchanged**, and do NOT add: the existing OpenCode argv, config discovery, prompt,
  and model fallback; **`worker_file` and F38 promotion semantics**; **F36's ALGORITHMS**
  (eligibility, precedence, F35 shape checks, fence/preamble normalization, the promotion algorithm,
  artifact-source semantics, schemas, verifier algorithms); artifact/result/receipt
  locks; schemas; and route attestation. **BUT rev11.5.1 R4.8 REQUIRES Phase-C work: F36 MUST be fed
  the SANITIZED stdout snapshot** (the frozen code feeds it **raw** stdout), so for **root-bearing**
  captures the persisted **outputs, hashes, and even otherwise-unchanged gate outcomes MAY
  INTENTIONALLY DIFFER**. **This is authorized, not a regression.** **Preserve all unrelated and historical verifier
  behavior unchanged, EXCEPT for the two declared additions: acceptance of the new
  `sandbox-filesystem-denied` enum member, and the both-or-neither XDG redacted-marker
  validation** (a new result/receipt presenting either XDG key must present both, exactly
  `<redacted>`; rows with neither are untouched). In particular this slice adds **no**
  `--pure`, `--agent`, config/agent preflights, permission policies,
  `OPENCODE_DISABLE_PROJECT_CONFIG`, tool/MCP/skill checks, read-only or stdout-only claims,
  cutover artifact-source rules, or F38 key rejection. Official OpenCode v1.17.18 source
  falsifies a read-only guarantee under a real `XDG_CONFIG_HOME`: custom tool modules execute
  **before** permission filtering, `debug agent` exposes no origins, `--pure` does not disable
  tools/MCP/skills/global config, and there is no built-in `list` tool.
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
- `scripts/_lib/opencode_capture.py` — the **narrow process-supervisor helper** that makes
  identity-checked, fd-rooted, no-follow, best-effort runtime-root and capture cleanup after
  `capture-stable`. Not a projection, transaction, result, receipt, lock,
  or policy coordinator. Added to the Phase C allowlist and compile checks (smoke and G-test);
  **not implemented in Phase A**.

The Phase 0 manifest may additionally allow only this slice's spec, tracker,
manifest, handoff reference, review/prompts/captures/receipts, D.6, retro, and
Ontos log. Do not change `route_attestation.py`, route-attestation profiles,
receipt schemas, `strict_p3_core`, AGY health code, historical evidence, or
`scripts/verify-all.sh`.

The deterministic fixture must prove (exact per-prefix counts are pinned in the manifest and
mechanically validated against the spec's enumeration):

- **Classifier** (`PASS wrapper …`): the observed capture-bound signature and three further
  positives resolve to `sandbox-filesystem-denied`; a strong Bun/SQLite collision remains
  `local-cli-error`; and **nine** near misses — another file, bare `FileSystem.open`, an
  adjacent directory name (`notopencode`), a `.bak` suffix, cross-line tokens, stdout prose, a
  stderr upstream envelope, plain stderr prose, and a **foreign root** — do not resolve to the
  new class.
- **`PASS local-class:` (6)** — per attempt and **before M5**: raw Bun/SQLite first, then the
  raw capture-bound stderr signature, **bind the CLOSED-enum value — and ONLY that fixed enum value
  may persist (no raw capture byte, generated-root spelling, path, excerpt, diagnostic, or
  pre-sanitization hash, R4.7)** — then **sanitize before generic classification and before every
  downstream CONTENT use**, then the unchanged generic
  classes; **either local class suppresses wrapper fallback**, and otherwise existing fallback
  behavior is unchanged.
- **`PASS supervisor:` (10)** — a fresh process group/session per version probe and per existing
  primary/fallback attempt; backgrounded supervisor with an interruptible wait; first catchable
  signal latched/forwarded, then `TERM` and a bounded `KILL` to the child group;
  **`managed-group-drained`** = original PGID `ESRCH`; **`capture-stable`** = pipe EOF +
  direct-child reap + matched nonce acknowledgement + original-PGID `ESRCH`; **neither state
  proves tree-wide descendant termination**; an **escaped descendant retaining a capture pipe
  prevents EOF** so the wrapper **fails closed**; a **detached descendant that closes the pipes but
  retains an XDG path is an explicit residual risk**; the temporal semantics (no capture-derived
  persistence before the first write; **no rollback promised** and a **sanitized prefix may
  remain** after a wrapper `SIGKILL` during persistence; a supervisor `SIGKILL` to the child group
  is distinct); and **best-effort residue may remain** — with **no result/artifact transaction
  changes**.
- **`PASS xdg-isolation:` (17)** — per-capture runtime root reused across the version probe and
  the capture's existing bounded attempts; the **only** child-environment rebinding is
  `XDG_DATA_HOME`/`XDG_STATE_HOME`; **no capture pathname is supplied to the child**; spool fds are
  **0600, `FD_CLOEXEC`, non-inheritable, and `st_nlink == 0` before spawn**; **no spool descriptor is
  inherited** — among capture-storage descriptors only the **pipe write ends** are passed and
  **existing stdin handling is unchanged** — with **no spool pathname in argv/env**; an **exec'd child
  finds no fd matching the spool** by `(st_dev, st_ino)`; **where a creation pathname existed it is
  absent before spawn and reopening fails, and a never-linked spool has no creation pathname**; spool
  fds are
  **closed promptly after final read**; behavior is **not gated on `/proc` denial**; the contract **does not claim same-UID FD
  isolation** and **records the cross-process-FD residual**; persisted surfaces and hashes derive
  from the **sanitized post-capture snapshot** (capture-derived surfaces only — **ONLY model-written
  `worker_file`/F38 bytes are outside the boundary**, and **F36 is capture-derived and stays INSIDE
  it**, rev11.4 R4.6; **rev11.5: the bounded R3 local-class DECISION provenance is the SOLE
  exception — only the closed-enum value persists, never a raw byte (R4.7); and F36's mechanics are
  unchanged while consuming the sanitized snapshot, with root-bearing bytes/hashes INTENTIONALLY
  differing (R4.8)**) and **the spool is not reread**; the sanitizer
  boundary includes the **`--version` probe output** and the **supervisor diagnostics**, with
  **route evidence sanitized before persistence** and **every capture-derived hash derived from
  sanitized bytes**, while the **exact artifact integrity bindings still bind the FINAL ACCEPTED
  on-disk artifact bytes** and **ALL EXISTING artifact acceptance/rejection gates remain unchanged
  and still apply**;
  the producer emits **both exact markers on a newly produced result AND receipt** (the fixture
  generates both), the verifier enforces **pair atomicity/exact values when either key is
  present**, and a **historical-neither** row stays compatible with **no discriminator added**; and
  cleanup is **best-effort**, aborting and leaving residue on ambiguity, **repopulation**, or a
  **non-empty directory**.
- **`PASS historical-compat:` (4)** — the existing argv, config discovery, prompt, and model
  fallback are unchanged; **`worker_file`/F38 promotion semantics are unchanged**, and **F36's
  ALGORITHMS are unchanged** (eligibility, precedence, F35, fence/preamble normalization, promotion,
  artifact-source semantics, schemas, verifier algorithms) — **but Phase C MUST feed F36 the
  SANITIZED stdout snapshot, so for root-bearing captures its outputs/hashes and otherwise-unchanged
  gate outcomes MAY INTENTIONALLY DIFFER (R4.8)**, and the fixture asserts that difference rather
  than byte-equality; there is **no
  `artifact_source` predicate and no F38 key rejection**; locks, schemas, and route attestation
  are unchanged, and verifier behavior is unchanged for all unrelated/historical behavior (the
  only declared additions being the new enum member and the both-or-neither XDG marker
  validation); and historical rows with **neither** XDG key are byte-for-byte unchanged.
- The **live GLM probe** completes with a completed receipt, no failure class, and a valid S6a
  sidecar.
- Existing classification fixtures remain unchanged and green.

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
- Rounds 1 and 2 are **superseded history**, preserved byte-identically. Round 2 returned
  2 approve / 1 request-changes and is **not** the gate.
- Round 3 is **superseded history** (2 Approve / 1 Request changes), preserved unchanged:
  `B.1.r3-dispatch-intent.yaml`, `B.1.r3-dispatch-result.yaml`, `.r3` prompts/verdicts, and
  `docs/reviews/i205-sboxfs-B.1-*.r3.md`.
- Round 4 **executed and FAILED its gate** (1 of 3 counted seats). Preserved failed/non-countable:
  `B.1.r4-dispatch-intent.yaml`, `B.1.r4-dispatch-result.yaml`, `.r4` prompts and captures, the
  GLM `.r4` artifact/sidecar/receipt, and the **F35-invalid Gemini `.r4` artifact bytes**.
- Round 5 **completed mechanically (3/3, require-complete exit 0) but was NOT unanimous**
  (2 Approve / 1 Reject-on-evidence). Preserved complete/non-certifying:
  `B.1.r5-dispatch-intent.yaml`, `B.1.r5-dispatch-result.yaml`, `.r5` prompts and captures, and
  **all three** `.r5` artifacts/receipts — including the codex Reject, whose copies under
  `docs/reviews/i205-sboxfs-B.1-*.r5.md` are **retained**.
- Round 6 **EXECUTED and FAILED / did not complete its gate.** The **codex** peer seat completed
  with **genuine direct-run** evidence and returned **Request changes** on one **real contract
  defect** (accepted; fixed by **rev11.4**). The **gemini** alignment seat completed a valid static
  review and returned **Approve**. The **GLM adversarial seat was NEVER DISPATCHED** — the launch
  command wrongly supplied `--orchestrator-family claude` with the cross-family literal
  `--model glm-5.2` and the wrapper refused it at its **P14** guard with **rc 64**, before any
  provider call, capture, artifact, result row, receipt, or S6a attestation. **Round 6 was NEVER
  two approvals and NEVER a completed three-seat board.** `require-complete` exits **1**. Preserved
  failed/incomplete: `B.1.r6-dispatch-intent.yaml`, `B.1.r6-dispatch-result.yaml`, the `.r6` prompts
  and captures, and the **two** `.r6` artifacts/receipts (codex, gemini). **No GLM `.r6` artifact,
  receipt, or review copy exists, and none may be created.** See
  `docs/reviews/i205-sboxfs-B.1-r6-failed-gate-adjudication.md`.
- Round 7 **EXECUTED. It was MECHANICALLY VALID but NON-CERTIFYING.** All three seats landed,
  `require-complete` exited **0**, all three artifacts are F35-valid, three R7 receipts carry the auto
  batch and no sequential caveat, and the GLM S6a sidecar binds the same artifact — but the board was
  **2 Approve (gemini, attested GLM) / 1 Request changes (codex, direct-run)**. **Mechanical
  completeness is NOT unanimity and NOT certification.** **Both codex findings are ACCEPTED as real**
  and are corrected by **rev11.5** (R4.7 + R4.8), **as precision-corrected by the CURRENT
  rev11.5.1**. Preserved non-certifying:
  `B.1.r7-dispatch-intent.yaml`, `B.1.r7-dispatch-result.yaml`, the `.r7` prompts and captures, and
  **all three** `.r7` artifacts/receipts — including the codex **Request changes**, whose copies under
  `docs/reviews/i205-sboxfs-B.1-*.r7.md` are **retained**. See
  `docs/reviews/i205-sboxfs-B.1-r7-gate-adjudication.md`.
- **Round 8 EXECUTED and was UNANIMOUS — 3 Approve / 0 dissent. B.1 CERTIFIES. PHASE C IS OPEN.**
  It was a full fresh concurrent three-seat board against the **rev11.5.1 corrected control commit**
  `c94e883731fd3683374d0952618c118da037825d`; packet
  `319039b10212fae0052f025316c14477bf0a6994` (direct child of the target); evidence
  `8de470484b2f60b06c5ca5c4d798309f2a2458fb` (direct child of the packet). One concurrent wave at
  **18:54:52Z**, batch `auto-i205-sboxfs-B.1-round-8`; `require-complete` exit **0**.
  **Round 8 is COMPLETE — do NOT rerun it and do NOT create any new R8 file.** Its paths, now
  **historical evidence**:
  - `review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml`
  - `review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml`
  - `review-board/i205-sboxfs/prompts/B.1-codex-peer.r8.prompt.md`
  - `review-board/i205-sboxfs/prompts/B.1-gemini-alignment.r8.prompt.md`
  - `review-board/i205-sboxfs/prompts/B.1-glm-adversarial.r8.prompt.md`
  - `review-board/i205-sboxfs/B.1-codex-peer.r8.md`
  - `review-board/i205-sboxfs/B.1-gemini-alignment.r8.md`
  - `review-board/i205-sboxfs/B.1-glm-adversarial.r8.md`
  - `docs/reviews/i205-sboxfs-B.1-codex-peer.r8.md`
  - `docs/reviews/i205-sboxfs-B.1-gemini-alignment.r8.md`
  - `docs/reviews/i205-sboxfs-B.1-glm-adversarial.r8.md`
  - `docs/reviews/i205-sboxfs-B.1-r7-gate-adjudication.md` (immutable R7 record)
  - `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md` (immutable R8 record — **B.1 certifies**)
- `review-board/i205-sboxfs/B.1-dispatch-intent.yaml`
- `review-board/i205-sboxfs/B.1-dispatch-result.yaml`
- `review-board/i205-sboxfs/prompts/B.1-codex-peer.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-gemini-alignment.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-glm-adversarial.prompt.md`
- `review-board/i205-sboxfs/B.1-codex-peer.md`
- `review-board/i205-sboxfs/B.1-gemini-alignment.md`
- `review-board/i205-sboxfs/B.1-glm-adversarial.md`
- **Superseded** round-2 evidence (retained byte-identical; NOT the gate) uses
  `B.1.r2-dispatch-intent.yaml`,
  `B.1.r2-dispatch-result.yaml`, `.r2` prompt/verdict paths, the same three
  dispatch IDs, and wrapper-owned `--round 2` supersession links. Seed the r2
  result from the byte-identical r1 result snapshot; only the r2 copy may gain
  result-row backlinks.
- Byte-identical copies of the **superseded** r2 and **r3** verdicts under
  `docs/reviews/i205-sboxfs-B.1-*.r2.md` and `docs/reviews/i205-sboxfs-B.1-*.r3.md`. Round 4
  **routed and failed its gate**; only its **valid GLM** verdict is copied
  (`docs/reviews/i205-sboxfs-B.1-glm-adversarial.r4.md`) — the F35-invalid Gemini artifact is **not**
  copied and Codex produced none. The **`.r5`** copies and the **two valid `.r6`** copies (codex
  Request-changes, gemini Approve) are **HISTORICAL** — **none of them is the normative final set**.
  **No GLM `.r6` copy exists and none may be created.** All **three `.r7`** copies (codex **Request
  changes**, gemini **Approve**, attested GLM **Approve**) are **retained and HISTORICAL**: Round 7
  was **mechanically valid but NON-CERTIFYING**, so **they are NOT the normative final set either**.
  **Round 8 landed UNANIMOUSLY (3 Approve / 0 dissent), so the three `.r8` copies under
  `docs/reviews/i205-sboxfs-B.1-*.r8.md` ARE the NORMATIVE verdict set.** **B.1 CERTIFIES.**
  (Overall strict-P3 and **final certification remain PENDING D.2, D.5, the post-board falsification
  adjudication, and D.6**.)
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`

Phase C product implementation:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `templates/02-phase-dispatch-handoff.md`
- `CHANGELOG.md`
- `scripts/_lib/opencode_capture.py` — the **narrow process-supervisor helper** that makes
  identity-checked, fd-rooted, no-follow, best-effort runtime-root and capture cleanup after
  `capture-stable`. Not a projection, transaction, result, receipt, lock,
  or policy coordinator. Added to the Phase C allowlist and compile checks (smoke and G-test);
  **not implemented in Phase A**.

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
  append/supersession index; **the wrapper — and ONLY the wrapper — may add r2–r8 backlinks
  (through the active R8 round) to prior rows**, meaning the wrapper-owned supersession fields
  `superseded_by_run_id`, `superseded_at`, and `supersession_reason`. **Operators must never edit any
  receipt row manually.**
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

## 3b. B.1 round-8 supersession procedure — EXECUTED / HISTORICAL / NON-ACTIONABLE

> **DO NOT EXECUTE. DO NOT RERUN. DO NOT CREATE ANY NEW R8 FILE. DO NOT CALL ANY PROVIDER.**
>
> **Round 8 has ALREADY EXECUTED and was UNANIMOUS (3 Approve / 0 dissent). B.1 CERTIFIES and PHASE C
> IS OPEN.** Everything in this section is retained **solely as provenance** — a record of the order
> that was actually executed. **It confers NO authority to create an R8 packet, dispatch a seat, or
> re-run any part of the wave.** See `docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md`.
> The live, current instruction is the **Phase C open** section above.

Rounds 1, 2, and **3** are **superseded history**. Round 3 returned **2 Approve / 1 Request
changes** and is **not** the gate; its artifacts are preserved unchanged.

**Round 4 EXECUTED AND FAILED ITS GATE.** Only **1 of 3** counted seats landed (attested GLM).
Codex hit an account usage limit (exit 1, empty stdout, **no artifact and no receipt** — none
fabricated). Gemini's CLI exited 0 but the wrapper recorded **failed**: two planner-narration lines
preceded the frontmatter, so **F35 lint fails** and its bytes are **not countable evidence**
(preserved unrepaired in `review-board/` only). `require-complete` on the R4 pair **exits 1**.
**Round 4 is preserved FAILED and NON-COUNTABLE — not pending, not final-success-capable.** See
`docs/reviews/i205-sboxfs-B.1-r4-failed-gate-adjudication.md`. **No provider-limited fallback is
claimed or authorized.**

**Round 5 EXECUTED.** It completed mechanically — all three seats exited 0, all three artifacts are
F35-valid, all three receipts appended, and `require-complete` exits **0** (3 completed / 0
pending) — but it is **NOT UNANIMOUS**: **2 Approve (gemini, attested GLM) / 1 Reject (codex)**. The
codex Reject is an **evidence failure, not a contract-defect finding**: its shell could not start
(missing `codex-code-mode-host`), so no repository command ran and the frozen tree was never
reached. **No contract defect is adjudicated.** Round 5 is preserved **complete but non-unanimous
and non-certifying**; see `docs/reviews/i205-sboxfs-B.1-r5-gate-adjudication.md`.

**Round 6 EXECUTED and FAILED / did not complete its gate.** The codex seat ran with **genuine
direct-run** evidence (the host precondition held) and returned **Request changes** on one **real
contract defect**, which is **ACCEPTED** and corrected by **rev11.4** (**R4.6** — the
sanitized-snapshot/hash guarantees are scoped to **capture-derived** surfaces; **ONLY model-written
`worker_file`/F38 bytes are not run through the capture-runtime-root sanitizer**, **ALL EXISTING
artifact acceptance/rejection gates remain unchanged and still apply**, the exact integrity bindings
bind the **FINAL ACCEPTED on-disk artifact bytes**, and **F36 is capture-derived and stays INSIDE
the sanitizer boundary**). The gemini seat returned **Approve** on a valid static
review. The **GLM seat was NEVER DISPATCHED** (P14 refusal, **rc 64**, orchestrator authoring defect
in the launch command — **not** a provider, host, or contract failure). **Round 6 was never two
approvals and never a completed three-seat board.** See
`docs/reviews/i205-sboxfs-B.1-r6-failed-gate-adjudication.md`.

**Round 7 EXECUTED. It was MECHANICALLY VALID but NON-CERTIFYING.** All three seats landed and
`require-complete` exited **0** (3 completed / 0 pending), all three artifacts are F35-valid, three
R7 receipts carry the auto batch `auto-i205-sboxfs-B.1-round-7` with no sequential caveat and no
fallback, and the GLM S6a sidecar binds the same artifact — but the board was **2 Approve (gemini,
attested GLM) / 1 Request changes (codex, direct-run)**. **Mechanical completeness is NOT unanimity
and NOT certification.** **Both codex findings are ACCEPTED as real** and corrected by **rev11.5**
(**as precision-corrected by the CURRENT rev11.5.1**):
**R4.7** (the bounded R3 local-class **DECISION** provenance is the **SOLE** exception to
snapshot-only derivation — **only the closed-enum value persists, never a raw byte**) and **R4.8**
(F36's **mechanics** are unchanged while consuming the **sanitized** snapshot, but for
**root-bearing** captures its persisted **bytes and hashes INTENTIONALLY differ**; the "no F36
product behavior changes" promise is **withdrawn**). See
`docs/reviews/i205-sboxfs-B.1-r7-gate-adjudication.md`.

**Round 8 EXECUTED and was UNANIMOUS — 3 Approve / 0 dissent. B.1 CERTIFIES. PHASE C IS OPEN.**

All three counted seats landed in ONE concurrent wave (started **18:54:52Z**, batch
`auto-i205-sboxfs-B.1-round-8`); `require-complete` exits **0** (3 completed / 0 pending); all three
artifacts are **F35-valid** and **secret-scan clean**; **24 result rows (3 R8)** and **21 receipts
(3 R8)**, all `strict_p3_candidate: true`, with **no sequential caveat, no fallback, and no
result-row batch field**. Post-wave host pins re-verified **exact**; the **XDG runtime root was
removed** and the **GLM lock is absent**. Codex reviewed the frozen target
`c94e883731fd3683374d0952618c118da037825d` (rev11.5.1) — **not** packet HEAD or the current worktree
— with commit-scoped commands; GLM passed **S6a** binding. GLM's two wording observations are
**NON-BLOCKING**: **R4.8 explicitly qualifies them**, and **no contract change is required**. See
`docs/reviews/i205-sboxfs-B.1-r8-gate-adjudication.md`.

**The NORMATIVE verdict copies are the three `.r8` ones** under
`docs/reviews/i205-sboxfs-B.1-*.r8.md`. Rounds 1–7 and their procedure remain **historical** and are
preserved unchanged.

**PHASE C IS OPEN**, authorized to a **FRESH Claude implementation-author session**. **Phase C scope
is UNCHANGED and EXACT** — implement the **rev11.5.1** contract, **including the mandatory R4.8
work: F36 MUST be fed the sanitized post-capture stdout snapshot** (the frozen code feeds it **raw**
stdout), preserving F36's algorithms, with **root-bearing bytes, hashes, and gate outcomes
INTENTIONALLY differing**.

**OVERALL STRICT-P3 AND FINAL CERTIFICATION REMAIN PENDING D.2, D.5, the post-board falsification
adjudication, and D.6.** **B.1 certifying is not the deliverable certifying.** The immutable R8
intent's `strict_p3_certified: false` is **unchanged**.

**§ 3b below is EXECUTED / HISTORICAL / NON-ACTIONABLE — DO NOT RERUN.** It is retained **solely as
provenance** of the R8 wave that already ran: Step 0, the five-file packet, the dispatch commands,
the GLM lock, and the Codex provenance binding. **It authorizes NO command, NO provider call, and NO
file creation.** **Round 8 already executed and was UNANIMOUS; B.1 CERTIFIES and PHASE C IS OPEN.**
(For the record, its supersession was codex **R7 → R8**, gemini **R7 → R8**, glm **R7 → R8** — all
three advanced together.)

**Preserve byte-identically** every r1–**r7** **intent, result, prompt, capture, artifact, and
sidecar** — including the two **failed** R4 rows, the F35-invalid R4 Gemini artifact, the **R5 codex
Reject**, the **R6 codex Request-changes** and **R6 gemini Approve**, and **all three R7 artifacts
(codex Request changes, gemini Approve, attested GLM Approve) with the R7 S6a sidecar**. **No R6 GLM
artifact, receipt, or review copy exists, and none may be created.** Never overwrite, rename,
repurpose, or repair any of them for round 8.

**The SHARED LIVE receipt inventory is the ONE exception, and demanding byte-identity of it is
IMPOSSIBLE.** `lifecycle-receipts.yaml` is a **single shared append/supersession index**: the wrapper
**must** mutate the **R7 receipt rows** to supersede them **before** it appends the R8 rows. The rule
is therefore:

- **The committed historical BYTES are immutable Git evidence.** The inventory as committed at
  `dd7bbed9` (and every earlier evidence commit) is preserved **in history** and must never be
  rewritten there.
- **NO MANUAL EDIT of any receipt row is permitted — ever.**
- **ONLY the wrapper may mutate the live shared inventory, and ONLY to add R7 receipt-row
  supersession fields** — `superseded_by_run_id`, `superseded_at`, and `supersession_reason` — before
  **appending** the R8 rows. **No other field, and no other row, may change.**
- **The RESULT rule is unchanged and stricter:** only the **R8 copy** is mutated; **the R7 result
  stays byte-immutable.**

**Historical record of the order executed; do not execute.**

**Step 0 (HISTORICAL — already performed) — capture the review target before creating any R8 file.**

The reviewers must target the **corrected control commit**, *not* the packet or evidence HEAD. So,
on a **clean tree**, **before** authoring any R8 file:

```bash
review_target_commit="$(git rev-parse HEAD)"   # full 40-char corrected-control-commit SHA
```

Write that **full 40-character** value into the intent field **`review_target_commit`** (this is the
established field name — **there is no `review_target_sha`**). **All three fresh prompts must repeat
that exact full SHA** and require review of **that commit**. The **packet commit must be the direct
child of `review_target_commit`**.

1. **(HISTORICAL — already done)** Create `review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml`. **§ 3b was the SINGLE
   EXECUTABLE AUTHORITY, so the FULL intent contract is frozen here — not merely the paths.**

   **Top level (exact):**

   ```yaml
   manifest_version: "2.1.0"
   authoring_session_family: claude
   meta_orchestrator_family: codex
   deliverable_author_family: claude
   deliverable_author_families: [claude]
   artifact_root: review-board/i205-sboxfs
   deliverable_id: i205-sboxfs
   strict_p3_claim: true
   review_target_commit: <the exact full 40-char $review_target_commit from Step 0>
   review_board_classification:
     mode: i205_sboxfs_b1_r8_strict_p3
     strict_p3_capable_evidence: true
     strict_p3_certified: false
     merge_authority: recommendation_only
     rationale: <consistent with rev11.5.1; records the R7 non-certifying outcome; states that NO
                 R7 approval carries over, no cross-round stitching, and no same-round retry>
   ```

   **The three rows (exact).** Same dispatch IDs, and **every** row carries `phase: B.1`,
   `review_mode: spec-review`, `dispatch_method: external-cli`, `status: pending`,
   `fallback_models: []`, and `.r8` prompt/expected-artifact paths
   (`prompts/B.1-<seat>.r8.prompt.md`, `B.1-<seat>.r8.md`):

   | dispatch_id | family / role | expected_provider / expected_cli / expected_model | evidence_cap | template |
   |---|---|---|---|---|
   | `i205-sboxfs-b1-codex-peer` | codex / peer | codex / codex / `auto` | `direct-run` | `03-review-board-peer` @ `1.0.0` |
   | `i205-sboxfs-b1-gemini-align` | gemini / alignment | gemini / agy / `auto` | `static-inspection` | `04-review-board-alignment` @ `1.0.0` |
   | `i205-sboxfs-b1-glm-adv` | glm / adversarial | glm / opencode / `glm-5.2` | `direct-run` | `05-review-board-adversarial` @ `1.1.0` |

   **The GLM row additionally carries all ten route fields, exactly:**

   ```yaml
   serving_provider: neuralwatt
   wire_protocol: openai-compatible
   opencode_provider_id: neuralwatt
   opencode_model_ref: neuralwatt/glm-5.2
   opencode_base_url_env: NEURALWATT_BASE_URL
   opencode_api_key_env: NEURALWATT_API_KEY
   endpoint_origin_label: neuralwatt
   evidence_trust_tier: attested-third-party
   route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
   advisory_only: false
   ```

   **No `dispatch_batch_id` field. No sequential or fallback authorization.**

2. **(HISTORICAL — already done)** Seed `review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml` as a **byte-identical copy** of
   the **committed post-R7** result. Its initial sha256 **MUST** equal
   `7410c66193e55da934170fe154f551f9817cfbc860df34bef589fa3da429cf50`:

   ```bash
   cp review-board/i205-sboxfs/B.1.r7-dispatch-result.yaml \
      review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml
   cmp review-board/i205-sboxfs/B.1.r7-dispatch-result.yaml \
       review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml   # must be byte-identical
   ```

   **Only the r8 copy may gain wrapper-owned r8 supersession backlinks.** The r7 result stays
   immutable. Supersession will be **codex R7 → R8**, **gemini R7 → R8**, and **glm R7 → R8** — all
   three logical dispatch ids advance **R7 → R8**, and **the wrapper owns every backlink**.

3. **(HISTORICAL — already done)** Author the three fresh `.r8` prompts. Each named **rev11.5.1** and repeated the **exact full
   40-char `review_target_commit`**. No cross-round stitching.

**Step 3b (HISTORICAL — already performed) — commit and audit the five-file packet before any provider call.**

The packet is exactly **five files** — the intent, the seeded result, and the three prompts:

```bash
git status --short          # the diff must contain EXACTLY those five files, nothing else
git commit ...              # commit the five-file packet

# FAIL-CLOSED gates — these must ENFORCE, not merely print:
test -z "$(git status --short)"                                   # tree MUST be clean
test "$(git rev-parse HEAD^)" = "$review_target_commit"           # packet MUST be its direct child
```

**An independent packet audit must return DISPATCH before any provider is called.** No provider call
may precede that verdict.

4. **(HISTORICAL — already dispatched; DO NOT RE-DISPATCH)** Dispatch every row with `--round 8`, against the `.r8` intent/result pair, letting the
   wrapper own every supersession link and receipt backlink. Operators must not hand-edit,
   normalize, or repair any row, artifact, or receipt. Launch **all three seats concurrently as one
   fresh wave**. **There is NO same-round retry of ANY seat** (see the **B.1 Round 8 override** in § 5)
   and **no cross-round stitching**.

   **Batch rules — ALL THREE seats.** Pass **no explicit `--dispatch-batch-id`** (that is the real
   flag; **there is no `--batch-id`**) and **no `--allow-sequential`**. `fallback_models` is `[]` on
   every row and **no fallback invocation may occur**.

   **Acceptance must match ACTUAL wrapper behavior.** The wrapper auto-fills `dispatch_batch_id`
   **only while appending receipts**; it writes the **result rows first**, and **R6 proves the result
   rows carry no batch field at all**. Therefore require exactly:

   - all three **successful R8 RECEIPTS** contain **`auto-i205-sboxfs-B.1-round-8`**;
   - **no receipt** carries a **sequential caveat**;
   - **DO NOT require — and NEVER hand-add — `dispatch_batch_id` on result rows.**

   **Codex — bind provenance to that wrapper process only:**

   ```bash
   env -u CODEX_CODE_MODE_HOST_PATH \
     PATH="/opt/homebrew/opt/ripgrep/bin:/Applications/ChatGPT.app/Contents/Resources:$PATH" \
     bash scripts/dispatch-family-review.sh \
       --family codex --expected-cli codex --model auto --round 8 ...
   ```

   **Before AND after the whole wave**, require all of:

   - CLI sha256 `e48ce8a0455b97ba25aa6b373f694ad7788f960c4bfc311f68b6d5bf7121f2f4`
   - adjacent host sha256 `3b7a1a7b4652d7e3cb905f3c0ffe4604db242dd3dc59d7ea6b65c58140352713`
   - **strict** signatures, team `2DC432GLL2`
   - resolved executable `/Applications/ChatGPT.app/Contents/Resources/codex`
   - version `codex-cli 0.144.0-alpha.4`
   - `CODEX_CODE_MODE_HOST_PATH` **unset**

   **Abort on any change.** This is **per-process same-family executable distribution selection —
   NOT fallback**, and not provider or model substitution.

   **GLM — the named attested-literal exception.** **OMIT `--orchestrator-family` ENTIRELY.** Do
   **not** pass `claude`, do **not** pass `codex`, and do **not** falsely claim `glm`. The R6 GLM leg
   was never dispatched precisely because `--orchestrator-family claude` was supplied together with
   the cross-family literal model, and the wrapper's **P14** guard refused it (**rc 64**). Dispatch
   with exactly:

   ```
   --family glm --expected-cli opencode --model glm-5.2 --round 8
   ```

   Serialize on the exact **atomic `mkdir`** lock, in a **scoped subshell whose `EXIT` trap always
   runs** — **no `flock`, no `.d` alternate, no recursive deletion**. The fresh outer XDG root is
   bound to **this pre-Phase-C GLM wrapper process only**:

   ```bash
   (
     set -euo pipefail                       # a failed mktemp/chmod/mkdir MUST NOT continue

     lock=/tmp/llm-dev-glm-dispatch.lock     # exact atomic mkdir lock
     until mkdir "$lock" 2>/dev/null; do sleep 2; done
     trap '
       rm -f "$lock/holder"
       rmdir "$lock"
     ' EXIT                                  # always runs; NON-RECURSIVE; never rm -rf the lock
     echo "i205-sboxfs:b1-glm-adv:r8 $$" > "$lock/holder"

     # Private GLM-only outer XDG root — bound to THIS pre-Phase-C wrapper process only.
     XR="$(mktemp -d)"; chmod 700 "$XR"; mkdir -p "$XR/data" "$XR/state"
     XDG_DATA_HOME="$XR/data" XDG_STATE_HOME="$XR/state" \
       bash scripts/dispatch-family-review.sh \
         --family glm --expected-cli opencode --model glm-5.2 --round 8 ...

     # Best-effort cleanup of the private root, with the SAME discipline used after R6:
     # remove it ONLY when identity/ownership is unambiguous and NO live process owns it;
     # otherwise PRESERVE and REPORT the residue. Never recursively delete the lock.
   )
   ```

5. **(HISTORICAL — already committed at `8de47048`)** Commit the r8 evidence promptly once the round lands, before any further mutation — whether
   it passes or fails. **All r1–r7 evidence remains unchanged**, including the failed R4 rows, the
   F35-invalid R4 Gemini bytes, the R5 codex Reject, the R6 codex Request-changes, **and ALL THREE R7
   artifacts (codex Request changes, gemini Approve, attested GLM Approve), the R7 result, the R7
   receipts, and the R7 S6a attestation sidecar**. **The ONLY authorized mutation of the live shared
   receipt inventory is the WRAPPER-OWNED supersession of the R7 receipt rows**
   (`superseded_by_run_id`, `superseded_at`, `supersession_reason`) **before the R8 rows are
   appended.** **No manual edit of any row, artifact, result, or receipt is permitted.**

6. **(HISTORICAL — already verified, exit 0)** Verify the r8 pair:

   ```bash
   bash scripts/verify-family-dispatch.sh --require-complete \
     --manifest manifests/i205-sboxfs.yaml \
     --intent review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml \
     --result review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml \
     --adopter-root "$PWD"
   ```

**Phase C opened when all three counted r8 seats approved and the r8 bundle verifier exited 0 — and
that CONDITION IS NOW SATISFIED. PHASE C IS OPEN.** This sentence is **consumed history**, not a
pending condition.
R5 exited 0 mechanically but was 2 Approve / 1 Reject; R6 never even reached three seats
(`require-complete` exit 1) — mechanical completeness is necessary, not sufficient, and an
**incomplete board can never certify**.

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

**(HISTORICAL — the B.1 board is COMPLETE; this instruction is consumed and authorizes no new
dispatch.)** Before Phase C, the B.1 GLM dispatch was wrapped in a fresh **operator-owned outer**
writable `XDG_DATA_HOME`/`XDG_STATE_HOME` workaround — **not** the wrapper-owned per-capture root,
which remains **Phase-C product work**. After Phase C, do not externally
supply XDG paths: the implementation must prove wrapper ownership. Serialize
every GLM/OpenCode seat with the atomic mkdir mutex:

**(HISTORICAL / CONSUMED.)** For B.1 Round 8, § 3b was the controlling block — **but the B.1 board
is COMPLETE, so DO NOT USE IT AND DO NOT RERUN IT.** It authorizes no dispatch. Every **other**
GLM/OpenCode seat (for example at D.2 or D.5) must use an equally **trap-safe scoped** block; a plain
acquire/run/remove sequence leaks the lock on any error or signal and is **not acceptable**:

```bash
(
  set -euo pipefail
  lock=/tmp/llm-dev-glm-dispatch.lock
  until mkdir "$lock" 2>/dev/null; do sleep 30; done
  trap '
    rm -f "$lock/holder"
    rmdir "$lock"
  ' EXIT                                   # always runs; NON-RECURSIVE; never rm -rf the lock
  echo "i205-sboxfs:$dispatch_id $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$lock/holder"

  # Run exactly one OpenCode dispatch here.
)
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

> ### B.1 ROUND 8 OVERRIDE — CONSUMED / HISTORICAL (R8 PASSED; NO RERUN)
>
> **NON-ACTIONABLE.** **Round 8 already executed and PASSED unanimously.** This override is
> **consumed history**. **It authorizes NOTHING**: do **not** create any new R8 file, do **not**
> dispatch any R8 seat, and do **not** call any provider under it.
>
> *(Historical text, as it applied before the wave.)* This override superseded the generic
> "same-family retries first" guidance below for B.1
> Round 8. For R8 there was **NO same-round retry of ANY seat** — not codex, not gemini, not GLM —
> and **no same-family retry, no fallback invocation, and no `fallback_models`** (every row was
> `[]`).
>
> **Had any R8 seat failed, the failed wave was to be PRESERVED exactly as produced** — every
> byte, including failed rows, invalid artifacts, and external diagnostics — **committed, and
> HALTED.** No re-invoke, repair, normalize, or substitute. The only
> remedy is a **later, full, fresh three-seat round** with new authorization.
>
> This is not theoretical: R4 was retried into R5, R5 into R6, and R6's GLM leg was never dispatched
> at all. **An incomplete board can never certify.**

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
python3 -m py_compile examples/model-routing-opencode-fixture.py examples/model-routing-neuralwatt-opencode-live-probe.py scripts/_lib/opencode_capture.py
python3 examples/model-routing-opencode-fixture.py
bash scripts/verify-schema.sh --manifest manifests/i205-sboxfs.yaml
bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main
bash scripts/verify-frontmatter.sh
git diff --check
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r8-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r8-dispatch-result.yaml --adopter-root "$PWD"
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
