---
id: i205-sboxfs-B.3-canonical-verdict
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: completed
---

# B.3 Canonical Verdict — i205-sboxfs

Normative round: **B.1 round 2**. Round 1 is retained as superseded audit
evidence at `docs/reviews/i205-sboxfs-B.3-canonical-verdict.r1.md` and under
`review-board/i205-sboxfs/*.r1.*`; its consolidation is void because it rejected
the codex precedence finding as charter-bound, and the maintainer subsequently
accepted that finding and corrected the canonical contract.

## Round-2 board cardinality

Three counted non-author families, all external, all wrapper-dispatched with
`--round 2` on the round-1 dispatch ids, so every supersession link is
wrapper-owned. Receipts in
`review-board/i205-sboxfs/lifecycle-receipts.yaml`.

| Family | Role | CLI / model | Result | Verdict |
|---|---|---|---|---|
| codex | peer | codex / auto | completed | **Request changes** |
| gemini | alignment | AGY / auto | completed | Approve |
| glm | adversarial | OpenCode / `glm-5.2`, attested `neuralwatt-opencode-glm-5-2-v1` | completed | Approve |

The Claude author family holds no counted seat.

`verify-family-dispatch --require-complete` on the r2 pair exits 0 (3 completed,
0 pending). The round-1 GLM route-redaction failure (a secret-bearing
`Signature:` key label in the artifact body) is fixed; the r2 GLM artifact and
captures scan clean.

## Canonical disposition

**Request changes.** The board is not unanimous. Phase C is **locked**.

Codex preserved three blockers. Gemini and GLM approved with no substantiated
defect — but both reviewed a spec that still carried the pathname-ownership and
signal-handling models codex refuted, and neither surfaced those, so their
approvals do not overturn the blockers. All three are adjudicated **real and
accepted**.

### CX-1 — pathname freshness is not ownership. ACCEPTED.

The absence-snapshot model is race-prone and is **withdrawn**, not patched:

- a third party can create the path after the snapshot, so cleanup would delete a
  file the wrapper never created;
- a dangling symlink reads as absent under a follow-through `-e` test;
- a **pre-existing** expected artifact was deliberately not registered, yet its
  pathname was still handed to the child, so the child could truncate it and write
  unsanitized bytes that a signal then stranded — cleanup neither owned nor
  deleted it. This was the sharpest form of the defect: the design protected the
  case it owned and left the case it disowned wide open.
- re-opening an F38 source *by pathname* after the scrub permits a symlink or
  inode swap between scanning and promotion.

Replaced by an **exclusive lease + quarantine contract at the UNCHANGED canonical
paths**: a stable per-artifact lease; a same-filesystem
`<artifact-root>/.inflight/<capture-id>/`; `renameat` quarantine of any
pre-existing canonical entry (never opened, followed, or deleted) followed by an
`O_CREAT|O_EXCL|O_NOFOLLOW` **reservation** of a wrapper-owned inode at the
prompt-named path; `fstat`-pinned fd-stable bytes for every consumer; atomic
restore of predecessors on failure/signal; atomic replace with sanitized bytes only
after validation; and F38 narrowed to a **closed pre-reserved set** with arbitrary
announced paths failing closed.

### CX-2 — the wrapper-only signal fixture proved less than claimed. ACCEPTED.

Bash **defers a trapped signal while waiting on a synchronous foreground child**,
so observing exit `143` proves nothing about prompt trap execution — the status
would appear even if the wrapper had merely waited for the child to finish. And a
handler that exits while the child is still alive lets the child recreate an owned
file *after* the one-shot cleanup.

The wrapper now tracks the child's **process group**, waits interruptibly, and on
`HUP`/`INT`/`TERM` performs: TERM the group → bounded grace → KILL if needed →
reap descendants → clean owned resources → exit `129`/`130`/`143`. The fixture
keeps the child **blocked**, signals the wrapper, requires termination within a
**bounded deadline** (the assertion that actually proves promptness, since the
stub would otherwise block forever), attempts a post-signal write, and proves no
descendants or files survive.

### CX-3 — byte-identical upstream imitation. ACCEPTED as an explicit bound.

An upstream multiline payload can place its envelope on one line and reproduce an
accepted local-diagnostic line byte-for-byte on the next. This is a syntactic rule
over a single undifferentiated stderr stream; the wrapper has no provenance
channel, and OpenCode does not tag its own diagnostics.

Per meta adjudication, the rule is **explicitly bounded rather than
strengthened**: such a payload **will** classify as `sandbox-filesystem-denied`,
and the spec states this limit plainly instead of inventing unobservable
provenance. The requested precedence and the narrow whole-line grammar are
retained unchanged. The exposure is bounded — the class is a substrate-health
diagnostic that promotes, attests, and authorizes nothing; the leg has already
failed. The rule is further bound to **this capture's generated XDG log path**, so
an upstream imitation must reproduce the random wrapper root it cannot know; only
an exact reproduction remains, and that is the irreducible, explicitly accepted
limit.

## Implementation-feasibility corrections (meta-directed, folded into the spec)

Successive independent architecture reviews found two earlier drafts unimplementable.
Corrections, all applied:

1. **Prompt rewriting is FORBIDDEN — the earlier "execution-prompt snapshot" is
   withdrawn.** R-13 blind review binds `intent.prompt_path` bytes directly to
   `result.prompt_sha256`, and
   `docs/logs/2026-06-21_opencode-output-location-contract.md` explicitly **rejected
   dispatcher-level prompt injection** ("would break blind-review for `prompt_inputs`
   dispatches"). **The executed prompt bytes remain byte-identical to the canonical
   prompt.** The child keeps writing to the canonical, prompt-named path; the wrapper
   makes that safe by owning the *inode behind it* via lease + quarantine +
   `O_CREAT|O_EXCL|O_NOFOLLOW` reservation. (OpenCode indeed has no `--artifact-path`
   flag — that is a wrapper argument — which is exactly why the path cannot be
   redirected and must instead be reserved.)
2. **The staging area must live inside `--dir`.** Staging under the XDG runtime
   root in `/tmp` would sit outside the repo OpenCode was pointed at, and OpenCode
   may refuse model-tool writes there — **recreating the exact filesystem denial
   this slice removes**. `.inflight/<capture-id>/` is created exclusively on the
   **same filesystem** as the artifact root (so `renameat` is atomic), and
   creation/ownership failure **refuses the dispatch**.
2b. **F38 narrows to a closed, pre-reserved bounded set** (deliberate compatibility
   hardening). An arbitrarily announced write-message path cannot be owned before the
   child names it, so it now **fails closed** — the same posture already taken for an
   outside-root write. A **new per-artifact lease lock** reuses existing stale-owner
   semantics and is registered with the single cleanup owner.
2c. **The classifier is bound to THIS capture's generated XDG log path.** The matched
   path must string-equal the lexical or realpath form of
   `<this capture's XDG_DATA_HOME>/opencode/log/opencode.log` (data home only — no
   observed layout justifies the state home). Checkable because classification runs on
   raw stderr before the scrub. An upstream imitation must now reproduce the random
   wrapper root; a grammatically perfect denial with a foreign root is a **near
   miss**.
3. **F38 "preserved source" cannot live in a directory that gets deleted.** The
   in-flight source does not survive teardown, and the spec no longer pretends it
   does. A **sanitized durable copy** is atomically published to
   `…/.raw/<capture-id>.opencode-written.md`, and the existing
   `opencode_promoted_artifact_path`/`_sha256` fields and all downstream evidence
   bind to that copy. No unsanitized private source persists anywhere.
4. **Directory mode is not identity.** `0700` does not stop a same-user race, so
   `O_CREAT|O_EXCL`, `O_NOFOLLOW`, `lstat`, and `fstat`-pinned quarantined bytes are
   retained at every open. Atomic promotion **replaces a destination symlink
   itself** rather than following it; parent-containment and symlink preflight
   remain.
5. **No `setsid(1)` on macOS; honest OS boundary.** Process-group creation uses an
   inline Python supervisor with `Popen(start_new_session=True)`. The wrapper reaps
   its **direct child** only — POSIX forbids `wait()` on non-child descendants — and
   *proves* the ordinary child group is gone via `kill(-pgid, 0)` → `ESRCH`. Named
   residuals, absent an OS sandbox: an arbitrary hostile same-UID writer, `SIGKILL`
   to the wrapper, and a descendant that deliberately daemonizes into a new session.
   Guarantees cover **framework-cooperating concurrency** only. Signals arriving
   before PGID publication are handled explicitly, and a PGID of `0` is never
   signalled (it would hit the wrapper's own group).
6. **CX-3 overclaim removed.** The earlier text said the raw capture disambiguates
   a byte-identical upstream imitation. It does not — the bytes are identical, so
   inspection cannot separate them either. The spec now states only the true
   bounded consequence: the diagnostic **label** on an already-failed dispatch may
   be wrong; nothing is promoted, attested, or authorized; evidence is preserved.

## Required before Phase C

The spec, manifest assertions, and tracker are revised to the above. A fresh
**B.1 round 3** must be dispatched to the same three counted families, with no
fallback, and all three seats must approve before Phase C opens.

## Verdict

Request changes

## Current revision disposition (rev 6; appended — past reviews are NOT rewritten)

The canonical disposition above remains **Request changes** from the round-2 board,
preserved verbatim; the r1 and r2 consolidations are retained as `.r1`/`.r2` copies.

Rev 6 corrects a **proven confidentiality blocker** in rev 5 and tightens four
contracts:

- **The transaction root moves OUTSIDE the worktree.** A real OpenCode 1.17.18 probe
  showed that with `read`+`glob`+`grep`/`list` allowed, a **broad glob/grep returns an
  in-tree quarantined file's path and content even when path-specific `read`/`list`
  denies exist**. Rev 5 put the lease, journal, quarantined predecessor, and failed
  attempt leaves *adjacent to the expected artifact* — i.e. in-tree — which would have
  **broken blind review and let failed-primary bytes seed a fallback**. They now live in
  a deterministic identity-checked mode-0700 transaction root under a wrapper-validated
  **same-filesystem sibling control root beneath `adopter_root.parent`**, keyed by
  `sha256(real adopter root + NUL + normalized expected path)`, with `st_dev` equality
  validated before any mutation. If no outside-adopter same-device location can be
  created, the wrapper **fails closed and never falls back in-tree**. Only the
  reservation and the published artifact are ever in-tree, and the attested
  `external_directory` **deny covers the transaction root**.
- **The result linearization point is corrected.** It is the **durable completed-result
  atomic rename + result-dir `fsync`**, not the later journal write. Rev 5's "before
  `RESULT_COMMITTED` may roll back" wording dangerously included the
  result-committed-but-journal-not-yet-written window. Cleanup is now blocked/deferred
  across that critical section, and after the durable rename the artifact is **never**
  rolled back.
- **Foreign identity at the expected leaf is untouchable.** A symlink/dir/special entry
  or an unrecognized inode is neither mutated nor restored over; the predecessor and
  transaction are preserved for manual recovery. Probed: OpenCode 1.17.18 **preserves the
  precreated reservation inode** on write.
- **The marker predicate is exact and honest.** Attempt detection includes the literal
  `--agent` flag; `command_argv_redacted` must be a `list[str]` beginning
  `["opencode","run"]` with exactly one `--pure` and one `--agent` followed by
  `llm-dev-review`, and no `--auto`. `opencode_promoted_artifact_*` is rejected by **key
  presence**, even null/empty. Marker validity runs **without `--manifest`**; only the
  capability exception is manifest-aware; a manifest
  `writes_files_non_interactively: false` still forbids constrained `worker_file`.
  Complete marker emission is a stated **wrapper trust assumption** — total marker
  removal is indistinguishable from history. All **124** current OpenCode rows carry zero
  marker components and are mechanically historical. No claim is made about historical F38
  *receipt schema* validity (a pre-existing schema/verifier inconsistency is out of i205
  scope).
- **Config attestation** pins the **global** model as well as the agent model and attests
  **effective baseline+global+agent last-match semantics**, not a minimal permission array.
  The only active generated external allow is the lexical
  `XDG_DATA_HOME/opencode/tool-output/*`.
- **The `fsync`-failure window.** If the result `os.replace` succeeds but the
  result-parent `fsync` fails, the visible result may already bind the artifact. That
  state is **ambiguous**: preserve the transaction, **no rollback**, manual recovery.
  Cancellation is checked immediately before the critical section, and an in-memory
  `committed` flag is set after a successful `fsync` before any further fallible
  operation. **The absence of `RESULT_COMMITTED` never authorizes a rollback.** A
  catchable signal before commit may roll back after quiescence; one during or after
  linearization completes the commit and returns the signal status **without rollback**.
- **`mkdir`'s `EEXIST` is the exclusivity primitive** (there is no `mkdir` `O_EXCL`).
  Transaction teardown is an identity-checked **closed set** of `unlink`/`rmdir` calls,
  never recursive. An unsupported `fsync` or an `EXDEV` rename **fails pre-mutation**;
  there is **no copy fallback**.
- **`ESRCH` proves only the original process group is gone**; a descendant that detaches
  into a new session is an explicit residual.
- **Honest cleanup wording:** the preflight raw config never touches disk (bounded process
  memory; buffers discarded by parser/process exit — **no cryptographic zeroization** is
  claimed), and **`SIGKILL` can strand** the private runtime root and transaction root,
  which then need manual cleanup.

**Phase C remains locked.** The gate is unanimity of B.1 **round 3**, dispatched against
the frozen contract commit once the maintainer audits and freezes it. No round-3 prompts,
intent, or result exist.
