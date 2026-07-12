---
id: i205-sboxfs-spec
type: spec
deliverable_id: i205-sboxfs
phase: A
role: spec-author
family: claude
status: completed
---

# Issue 205 OpenCode Sandbox-Filesystem Hardening Spec

## Overview

Issue #205 records that both OpenCode-routed board seats (attested GLM and
advisory Qwen) died identically before producing any model output. Their stderr
sidecars carried a single fatal line:

```
Unknown: FileSystem.open (…/opencode/log/opencode.log)
```

OpenCode was denied opening *its own log file* inside the dispatch sandbox. It
exited before any upstream HTTP request existed, and the wrapper — seeing an
empty capture — classified the result as `malformed-output`. That is both a
liveness defect (every GLM/Qwen seat is unusable) and a diagnosis defect (a
local substrate fault is reported as a model/output fault).

This is the same substrate-health shape as issue #198 (AGY sandbox startup
misclassification). #198's fix pattern applies here: classify the substrate
failure precisely *and* remove its cause by pointing the support file at a
writable framework-owned location. The earlier fresh-`XDG_DATA_HOME`-per-dispatch
workaround for the OpenCode SQLite migration fault (`local-cli-error`, #211) is
the precedent for redirecting per-dispatch OpenCode state; this slice promotes
that manual, externally-supplied workaround into wrapper-owned behavior.

## Requirements

### R1 — Named failure class

Extend the closed `opencode_dispatch_failure_class` enum with exactly one new
member, `sandbox-filesystem-denied`, in every place the enum is stated:

1. the producer, `scripts/dispatch-family-review.sh`;
2. the verifier, `scripts/verify-family-dispatch.sh` (`OPENCODE_FAILURE_CLASSES`);
3. the deterministic fixture, `examples/model-routing-opencode-fixture.py`;
4. the live-probe consumer,
   `examples/model-routing-neuralwatt-opencode-live-probe.py` (`FAILURE_CLASSES`);
5. `templates/02-phase-dispatch-handoff.md`; and
6. `CHANGELOG.md`.

The enum remains closed: an unknown class in a result must still fail the
verifier closed, and the producer must still collapse an unrecognized classifier
output to `malformed-output`.

### R2 — Capture-bound local stderr signature

`sandbox-filesystem-denied` is claimed only by a local open-denial diagnostic line
on the child's stderr **whose path is exactly this capture's own wrapper-owned
OpenCode log path**. Syntactic shape alone is never sufficient.

**Staged classification.**

1. **SQLite/Bun prepass over RAW stdout + stderr.** Strong `bun:sqlite`,
   `databasemigrations`, or `localmigrations` markers ⇒ `local-cli-error`.
2. **Sandbox prepass over RAW stderr only.** The capture-bound exact-path signature
   below ⇒ `sandbox-filesystem-denied`.
3. **Sanitize** both streams (R4).
4. **Generic classes, unchanged, on the SANITIZED streams**, and only if steps 1–2
   produced nothing: `rate-limit-429`, `auth-401-403`, `not-found-404`,
   `server-5xx`, `timeout`, `missing-auth`, `malformed-output`.

The prepasses must read raw bytes: the real log path exists only before the scrub.

**Exact-path patterns, not a path regex.** The wrapper computes the two admissible
literals for **this capture**

```
<XDG_DATA_HOME>/opencode/log/opencode.log            (lexical)
<realpath(XDG_DATA_HOME)>/opencode/log/opencode.log  (resolved)
```

and builds the whole-line patterns from **`re.escape()`** of those literals. There
is no generic, whitespace-forbidding, length-bounded path pattern — that is what
admitted plain prose and foreign roots. Only `XDG_DATA_HOME` is admissible; the
observed OpenCode layout puts the log under the data home.

**Case and spacing.** The captured path is **never lowercased** and is preserved
exactly, including case, spaces, and length; comparison is exact. `re.IGNORECASE`
applies **only** to the diagnostic words (`unknown`, `error`, `fatal`, errno names,
`filesystem.open`, the trailing errno phrase).

**Whole-line grammar** (line-oriented, never spanning a newline; written with
`re.VERBOSE` for legibility — that is the correct flag name): an optional local
diagnostic label and colon; `FileSystem.open`; an open paren; **one of the two
`re.escape`d literals**; a close paren; an optional trailing errno phrase; end of
line. Pre-match normalization is limited to stripping `\r` and normalizing JSON
`\/` escapes to `/`.

**Near misses** (each keeps its existing class): another file; a bare
`FileSystem.open`; an adjacent directory name; a `.bak` suffix; tokens split across
lines; prose on stdout; an HTTP/JSON envelope on the same stderr line; plain stderr
prose; and a **foreign root** — a grammatically perfect denial naming any path that
is not one of this capture's two admissible literals.

**Stated limit.** An upstream payload reproducing an admissible literal *exactly* is
observationally indistinguishable without a provenance channel, and the wrapper has
none. It will classify as `sandbox-filesystem-denied`. The bounded consequence is a
wrong **diagnostic label on an already-failed dispatch**; nothing is promoted,
attested, or authorized. The spec does not claim the raw capture disambiguates it.

### R3 — Classifier precedence (canonical)

1. `local-cli-error` — strong Bun/SQLite migration signatures
   (`bun:sqlite`, `databasemigrations`, `localmigrations`), matched anywhere in
   the capture;
2. `sandbox-filesystem-denied` — the structurally-local stderr signature (R2);
3. `rate-limit-429`;
4. `auth-401-403`;
5. `not-found-404`;
6. `server-5xx`;
7. `timeout`;
8. `missing-auth`;
9. `malformed-output`.

`local-cli-error` stays first because a Bun/SQLite migration marker is direct
evidence of the **root-cause** local fault; a log-open denial appearing beside it
is a secondary logger symptom of that same fault. `sandbox-filesystem-denied`
sits immediately below it and above every HTTP, auth, timeout, and
generic-output class.

Collision semantics:

- **strong Bun/SQLite marker anywhere + sandbox signature ⇒ `local-cli-error`.**
- **genuine local denial line + HTTP/auth/output markers elsewhere in the
  capture (or trailing `permission denied` on the denial line itself) ⇒
  `sandbox-filesystem-denied`.**
- **upstream HTTP/JSON envelope on the *same* stderr line as the quoted path ⇒
  near miss**, keeps its existing upstream/output class.

Ordering below position 2 is unchanged, including the #211 offset-500 behavior.

### R4 — Runtime root and sanitization

**Runtime root.** Created through Python `tempfile.mkdtemp` under a **validated
absolute, no-follow temp parent**, mode `0700`, with its **identity recorded**
(dev/inode). It contains the OpenCode XDG DB/log/state, **the per-attempt
projections**, and the captures — nothing on any adopter-tree path.

`XDG_DATA_HOME` = `<root>/data`, `XDG_STATE_HOME` = `<root>/state`, passed as a
command-prefix assignment to the child only. The caller's environment is never
mutated. **`HOME` and `XDG_CONFIG_HOME` keep their real values** — OpenCode reads
the user's real credentials — and `XDG_CACHE_HOME` is not set.

**XDG scope** covers the `--version` probe, **both policy preflights**, and every
attempt of the capture.

**Deletion is an identity-checked CLOSED SET after proven quiescence — never
recursive.** The runtime root is **preserved** on `SIGKILL` or on **unproved
quiescence**, and then requires manual cleanup. No XDG cleanup is promised on
`SIGKILL`.

**Sanitization.** The scrub replaces, longest-first, every spelling of the runtime
root — realpath, lexical, JSON-escaped, `file://`, and finally the bare **sentinel**
(the root basename) as a fail-closed backstop — with `<redacted:runtime-root>`, then
**asserts the sentinel is absent** and fails the dispatch closed if it is not. The
`--version` probe is sanitized before `cli_version`, `provider_probe_hash`, or the
R-27 gate derive anything from it.

**`command_env_redacted`** gains exactly `XDG_DATA_HOME: "<redacted>"` and
`XDG_STATE_HOME: "<redacted>"`, in both the result row and the receipt.

### R5 — Caller and user state are untouched

The wrapper must not override `HOME`, `XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`, and
must never modify, move, or delete the user's own OpenCode data/state. It only
removes what it created.

### R6 — Sealed committed-source projection

**This supersedes the pre-launch adopter-tree reservation/quarantine of rev 6.** The
model no longer runs against the adopter worktree at all. It runs against a
**private, sealed projection of a frozen Git commit**, built inside the runtime root.

#### R6.1 Freeze the source

- `projection_source_commit = git rev-parse HEAD`, **frozen once at capture/bundle
  start**.
- The **board target surfaces must be committed**, and **HEAD must be unchanged
  through the capture** (revalidated before real mutation, R9.4).
- Each attempt projection is built from **that commit's Git blobs**, never from the
  current dirty worktree bytes.
- **Dirty prior verdict/result/evidence files are intentionally excluded.** This is a
  feature: it preserves **blind sequential review**, because a later seat cannot read
  an earlier seat's uncommitted verdict.
- If **required target content is dirty/uncommitted, the wrapper fails pre-launch.**
  It **never silently snapshots** it.

#### R6.2 Build the projection

One private **synthetic Git root per attempt**, under the mode-`0700` runtime root:

- **NUL-safe enumeration** of the frozen tree.
- Accept **only `100644` / `100755` regular blobs**.
- **Reject** `120000` symlinks, `160000` gitlinks/submodules, special files, control
  characters, `..` path components, **normalization/case collisions**, symlinked
  components, and **any unsupported mode**.
- Copy blob bytes through **no-follow `dirfd` traversal** into **independent inodes**.
- **Omit `.git`** and **omit the exact expected artifact path**.
- Initialize a **local synthetic `.git`** with **templates/system/global config
  disabled**, solely to establish the projection worktree.
- **Revalidate** the source commit/tree and the projection manifest.

**Each attempt gets a fresh projection. No primary output ever enters a retry
projection.**

#### R6.3 Run only there

The model and both preflights run **only inside the projection**:

```
opencode run --pure --agent llm-dev-review --model <exact-primary-ref> \
             --dir <projection-root> <prompt>
```

`--auto` is absent (and the joined `--auto=*` form is rejected).

`command_argv_redacted` must **truthfully** contain the **fixed token
`<review-projection>`** in the `--dir` position — **never the runtime path**. Both
`--dir` and that exact marker are part of the constrained predicate (R8).

**Prompt inspection instructions must be repo-relative.** Absolute adopter paths are
unavailable inside the projection, by construction.

### R7 — OpenCode permission boundary (inside the projection)

Inline config sets `default_agent: llm-dev-review` **and defines** `llm-dev-review`
as `mode: primary` with the exact selected provider/model and the **duplicated**
restrictive permission policy. OpenCode 1.17.18 **silently falls back** when
`--agent` names a missing agent or a subagent, so naming it is not sufficient. The
**global model is pinned too**, not just the agent model.

`OPENCODE_DISABLE_PROJECT_CONFIG=1`.

**Policy** (top level *and* agent): `"*"` deny; `read`/`grep`/`glob`/`list` allow;
`edit` ordered `"*"` deny then the **exact expected-relative path** allow;
`external_directory` deny; all shell/bash/task/custom/MCP denied.

**Two preflights, both fail-closed**, run **inside the projection** with the same
shape as the real run: `opencode debug config --pure` and
`opencode debug agent llm-dev-review --pure`. Any missing/fallback/subagent
diagnostic, wrong mode, wrong model, extra enabled tool, or wrong rule order ⇒
**refuse before model launch and before any mutation**.

**Attest effective `baseline + global + agent` LAST-MATCH semantics**, not a minimal
permission array — a later-matching rule could otherwise silently override it. Also
attest `plugin: []`, `formatter: false`, `lsp: false`, `snapshot: false`,
`share: disabled`, `autoupdate: false`, and `enabled_providers` limited to the
selected provider. **The only active generated external allow** is the lexical
`XDG_DATA_HOME/opencode/tool-output/*`.

#### R7.1 Preflight secrecy — stated narrowly and honestly

`opencode debug config` expands `{env:API_KEY}` to a **real** secret on stdout. The
spec does **not** claim that arbitrary user-provider secrets never enter memory —
that is not achievable. It claims exactly this:

- raw debug output **may transiently contain secrets in bounded parser memory**;
- it is **never written, echoed, teed, or logged**;
- **selected-provider env values are replaced with safe placeholders where
  required**;
- **diagnostics are constant** (pass/fail only, never payload text);
- **parser/process exit discards the buffers**. **No cryptographic zeroization is
  claimed.**

Real `HOME` / `XDG_CONFIG_HOME` behavior is preserved.

### R8 — Constrained-row predicate (R30-B)

No receipt schema is added or changed. The discriminator is defined entirely from
already-valid result fields.

**Attempt detection.** A row is treated as *attempting* constrained semantics if
**any** of these appears: either XDG key, `--pure`, the **literal `--agent` flag**,
the `llm-dev-review` token, **`--dir`**, or the fixed **`<review-projection>`**
marker.

**The complete exact tuple.** `command_argv_redacted` must be a **`list[str]`**
beginning **exactly** `["opencode", "run"]`, with `count("--pure") == 1`;
`count("--agent") == 1` and the **immediately following token exactly
`llm-dev-review`**; `--model` present with the **exact pinned ref**; `--dir` present
with its value the **fixed token `<review-projection>`** (never a runtime path); and
**no `--auto`** (the joined `--auto=*` form is also rejected). Duplicates, the
`--agent=<value>` joined form, and a wrong/missing following token all **fail**. Both
`command_env_redacted.XDG_DATA_HOME` and `.XDG_STATE_HOME` must equal
`"<redacted>"`. **A partial marker fails.**

**Under active R30-B**, `artifact_source` must be **explicitly present** and exactly
`worker_file` or `raw_transcript_promoted`. A constrained row carrying
`opencode_written_file_promoted` or **any** `opencode_promoted_artifact_*` key is
**rejected by KEY PRESENCE / prefix — even when the value is `null` or empty**.
Existing truthiness behavior is preserved **only for unmarked history**.

An explicit manifest `writes_files_non_interactively: false` **still forbids** a
constrained `worker_file`. **Marker validity and prefix rejection run even without
`--manifest`**; only the R30-B **capability exception** is manifest-aware.

**Trust assumption, stated.** Complete marker emission is a **wrapper trust
assumption**: a row from which *every* marker component has been removed is
indistinguishable from history. The predicate defends against *partial or
inconsistent* markers, not against a producer that emits none.

**Corpus (measured at `eaf4be7a` / cutover).** **124** OpenCode result rows carried
**zero** marker components and are therefore mechanically historical. That count is a
**measurement at the cutover commit, not an invariant** — future board rows change it.
No claim is made about historical F38 *receipt schema* validity (a pre-existing
schema/verifier inconsistency is **out of i205 scope**); only **verifier behavior**
for unmarked rows is unchanged.

### R9 — Real transaction, supervisor, and publication

#### R9.1 Supervisor shape

A **background Python supervisor** plus an **interruptible Bash wait**. A
**foreground Python child is forbidden** — Bash defers traps while waiting on a
synchronous foreground child, so the signal would not be observed until the child
exited.

- The child is spawned with
  `os.posix_spawn(setsid=True, setsigmask=(), setsigdef=(HUP, INT, TERM))`: new
  session, **empty mask, default dispositions**. Absent `posix_spawn`/`waitid`
  capability ⇒ **fail before mutation**.
- The **supervisor** blocks `HUP`/`INT`/`TERM` across `posix_spawn` → **persist
  PID/PGID + journal + `fsync`** → unblock. On spawn/journal failure the returned
  PID's group is **boundedly drained** before any rollback.
- The Bash **trap forwards the first catchable signal** over an **authenticated
  control channel or an identity-pinned known PID/PGID**, then **waits for a bounded
  quiescence acknowledgement**. It never mutates transaction state itself.

#### R9.2 Quiescence

Poll `waitid(WNOHANG|WNOWAIT)`; **never block on `waitid` before `TERM`ing a live
child**, and **never enter a blocking reap when the leader misses its deadline**.
Keep the leader **unreaped** while every destructive group signal is issued; reap
only afterwards; then use **signal-0 probes only** and never signal that PGID again.

**`ESRCH` permits consumption** — and proves only that the **original process group**
is gone. **Any non-`ESRCH` at the deadline is a conservative failure**: consume,
hash, attest, and restore **NOTHING**; preserve runtime and transaction.

#### R9.3 Accept the projection leaf

After proven quiescence, accept **only the expected projection leaf**, via
**no-follow + `fstat`**: it must be **regular**, of **stable pinned identity**, and
**`st_nlink == 1`**. Sanitize, validate, and hash it, and **stage it outside the
adopter tree**. **F36 stdout remains available; constrained F38 stays absent.**

`artifact_source: worker_file` means a **worker-created, expected-relative file in
the isolated projection**, sanitized and published **byte-for-byte**.

#### R9.4 The real predecessor

The **real** expected predecessor is inspected **separately**, with **parent and leaf
identity pinned**. Reject a **symlink, directory, special file, or `st_nlink != 1`**.

**It is not mutated or quarantined while the model process exists.**

Before real mutation, **revalidate the frozen HEAD and the predecessor/parent
identity**. A **foreign/unrecognized** leaf identity is **neither mutated nor restored
over**: preserve for manual disposition.

#### R9.5 The real transaction

Same-device, outside the adopter tree. **No model-visible transaction bytes exist
while the covered process group is alive.**

- **Lease aliases:** key by the **pinned expected-parent `(st_dev, st_ino)`** plus a
  conservative `unicodedata.normalize(...).casefold()` **leaf identity** — *not*
  solely by lexical real path. **False serialization is acceptable**; a missed alias
  is not.
- **Pin and journal BOTH** the predecessor **and the staged candidate** identities.
  The staged inode is journalled as a **second authorized identity** — rev 6's
  reservation-inode-only rule is **obsolete**.
- **`EXDEV` on the first real rename, before the source has moved, fails without
  mutation. There is no copy fallback.** **`st_dev` alone is NOT claimed to prove
  rename compatibility** — the first rename is the proof.
- Teardown is an **identity-checked CLOSED SET** of `unlink`/`rmdir` — never
  recursive.

#### R9.6 Successful ordering (explicit)

```
artifact lease
  → result lock
  → prepare result
  → validate candidate/predecessor
  → quarantine predecessor
  → publish staged candidate
  → artifact-dir fsync
  → result replace
  → result-dir fsync        ← LINEARIZATION POINT
  → journal committed
  → release result lock
  → receipt lock / append   (artifact lease held through the receipt outcome)
```

The **linearization point is the durable result rename + result-dir `fsync`**, not the
`RESULT_COMMITTED` journal write. **The absence of `RESULT_COMMITTED` never authorizes
a rollback.** **Receipt failure never rolls back a committed result.**

**Artifact replace success + artifact-dir `fsync` failure is AMBIGUOUS**: preserve the
transaction and runtime, perform **no rollback**, and return a manual-disposition
status.

Cancellation is checked **immediately before** the commit critical section; an
in-memory `committed` flag is set **after a successful `fsync`, before any further
fallible operation and before unblocking**. A catchable signal **before** commit may
roll back after quiescence; one arriving **during or after** linearization **completes
the commit, preserves the artifact, and returns the signal status without rollback**
(129/130/143).

#### R9.7 Terminal-state table

| State | Artifact / predecessor | Result | Runtime + txn |
|---|---|---|---|
| **Preflight failure** (before model launch & before mutation) | untouched | constant/sanitized **failed** result, **no artifact hash** | cleaned |
| **Ordinary failed attempt**, quiescence proven | predecessor **byte- and inode-identical** | durable **failed** result under result lock, sanitized captures/class; lease held through receipt attempt | cleaned |
| **Success** | predecessor quarantined, staged candidate published | completed result (linearized) | cleaned |
| **Quiescence / runtime identity / txn identity UNPROVED** | untouched | **no result derived from moving captures** | **preserved**; fail-closed / manual status |
| **`SIGKILL`** | untouched | none | **preserved**; manual cleanup |

### R10 — Fallback and classification for the constrained route

**No fallback models.** For this constrained OpenCode route, `fallback_models` must be
**empty**; a non-empty list **fails pre-launch**. The wrapper currently ignores
`model_to_use`, and the attested strict GLM route uses no model fallback — so a
recorded fallback would be a **fallback that was never run**, which this contract
forbids. If bounded **same-model transport retries** remain, each uses a **fresh
projection** and the **exact pinned model**.

**Local classes are terminal and suppress retry.** For **every attempt**, in order:

1. **raw** SQLite/Bun preclassification (over raw stdout+stderr);
2. **raw** sandbox-filesystem preclassification (over raw stderr, capture-bound, R2);

both **before any HTTP/429/capacity retry decision and before sanitization**. **Either
local class is terminal and suppresses retry.** Only when **neither** matches may the
generic retry logic run.

The durable **failed result uses the terminal attempt's classification**; earlier
attempt metadata remains **sanitized/redacted**.

### R11 — Explicit residuals

**This is not an OS sandbox.** These remain, and are not claimed to be covered:

- hostile **same-UID** processes;
- **detached / new-session** descendants (`ESRCH` proves only the original group is
  gone);
- direct **runtime compromise**;
- **`SIGKILL`-stranded** mode-`0700` state (runtime root and transaction), requiring
  manual cleanup.

### R12 — Preserved invariants

- the #211 offset-500 classifier, the strong Bun/SQLite `local-cli-error` class and its
  first position, and every existing failure-class precedence;
- advisory vs attested trust tiers; the S6a same-capture binding and sidecar semantics;
- the caller's environment and the user's own OpenCode state;
- historical receipt bytes, **receipt schemas (unchanged)**, manifest schema versions,
  and **historical R30-B / F38 verifier behavior byte-for-byte**;
- the existing F19 containment/symlink refusal;
- **R-13 blind review** and the 2026-06-21 output-location contract — prompt bytes are
  preserved exactly and the executed prompt hash is pinned;
- `scripts/_lib/route_attestation.py`, route-attestation profiles, `strict_p3_core`,
  receipt schemas, `scripts/verify-all.sh`, and all product files **remain out of
  scope**.

### R13 — Implementation / test seam (declared, NOT implemented in Phase A)

`scripts/_lib/opencode_capture.py` is declared as the **allowed future implementation
path** and is the required **coordinator / test seam** for the projection builder, the
supervisor, the syscall adapters, and **fault injection**. It is **not implemented
now**. Its compile/smoke expectation (`python3 -m py_compile`) is added to the
manifest's Phase-C smoke checks.

### R14 — Live-probe consumer

The live probe accepts the new class and distinguishes it from `local-cli-error`, runs
with no externally supplied `XDG_DATA_HOME`/`XDG_STATE_HOME`, and still succeeds.

## Fixture output contract — enumerated; these ARE the manifest counts

`PASS policy:` — **18**
1. inline config sets `default_agent: llm-dev-review` and defines it `mode: primary`
2. the duplicated restrictive policy is present at top level and on the agent
3. the **global model** is pinned as well as the agent model
4. invocation is `opencode run --pure --agent llm-dev-review --model <exact-primary-ref> --dir <projection-root> <prompt>`
5. `--auto` is absent, and the joined `--auto=*` form is rejected
6. `OPENCODE_DISABLE_PROJECT_CONFIG=1`
7. `debug config --pure` attests effective **baseline+global+agent last-match** posture
8. `debug agent llm-dev-review --pure` attests mode/model/tools
9. a missing/subagent/fallback diagnostic, wrong mode/model, extra tool, or wrong rule order fails closed **before launch and before mutation**
10. `plugin: []`, `formatter: false`, `lsp: false`, `snapshot: false`, `share: disabled`, `autoupdate: false`, `enabled_providers` limited
11. permission shape: `"*"` deny; read/grep/glob/list allow; `edit` `"*"` deny then exact expected-relative allow; `external_directory` deny
12. the only active generated external allow is the lexical `XDG_DATA_HOME/opencode/tool-output/*`
13. both preflights run **inside the projection**, with the same shape as the real run
14. preflight secrecy: raw debug output may transiently hold secrets in bounded parser memory but is never written/echoed/teed/logged; selected-provider env replaced with safe placeholders; diagnostics constant; buffers discarded by parser/process exit
15. real `HOME` / `XDG_CONFIG_HOME` behavior preserved
16. the exact expected-relative write inside the projection succeeds
17. sibling, dynamic, multi-file-patch, external, bash, task, custom, and MCP writes are denied
18. an expected path that is empty, absolute, `.`/`..`, control-bearing, or `*`/`?` is rejected pre-launch

`PASS projection:` — **15**
1. `projection_source_commit = git rev-parse HEAD` frozen once at capture/bundle start
2. board target surfaces must be committed; HEAD unchanged through capture (revalidated)
3. the projection is built from that commit's **Git blobs**, not dirty worktree bytes
4. dirty prior verdict/result/evidence files are **intentionally excluded**, preserving blind sequential review
5. required target content that is dirty/uncommitted **fails pre-launch**; never silently snapshotted
6. one private synthetic Git root **per attempt**, under the mode-`0700` runtime root
7. NUL-safe enumeration of the frozen tree
8. only `100644`/`100755` regular blobs are accepted
9. `120000` symlinks, `160000` gitlinks/submodules, specials, control/`..` paths, normalization/case collisions, symlinked components, and unsupported modes are rejected
10. blob bytes are copied through no-follow `dirfd` traversal into **independent inodes**
11. `.git` and the exact expected artifact path are omitted
12. the synthetic `.git` is initialized with templates/system/global config disabled
13. source commit/tree and the projection manifest are revalidated
14. each attempt gets a **fresh** projection; **no primary output enters any retry projection**
15. prompt inspection instructions are **repo-relative**; absolute adopter paths are unavailable

`PASS xdg-isolation:` — **10**
1. the runtime root is created via `tempfile.mkdtemp` under a validated absolute, no-follow temp parent, mode `0700`, identity recorded
2. it holds the OpenCode XDG DB/log/state, the projections, and the captures
3. deletion is an identity-checked **closed set** after proven quiescence — never recursive
4. it is **preserved** on `SIGKILL` or unproved quiescence (manual cleanup)
5. two captures receive distinct runtime roots
6. one runtime root spans the `--version` probe, **both preflights**, and every attempt
7. caller `XDG_DATA_HOME`/`XDG_STATE_HOME` are preserved outside the child
8. the five-spelling scrub plus the fail-closed sentinel assertion hold
9. result and receipt carry the `<redacted>` XDG markers; the sentinel scan is clean
10. no unsanitized runtime-root bytes reach any evidence surface

`PASS supervisor:` — **16**
1. a **background** Python supervisor plus an interruptible Bash wait; a **foreground** Python child is forbidden (Bash defers traps)
2. `posix_spawn(setsid=True, setsigmask=(), setsigdef=HUP/INT/TERM)`: new session, empty mask, default dispositions
3. absent `posix_spawn`/`waitid` capability fails **before mutation**
4. the supervisor blocks HUP/INT/TERM across `posix_spawn` → persist PID/PGID + journal + `fsync` → unblock
5. on spawn/journal failure the returned PID's group is **boundedly drained** before rollback
6. the Bash trap forwards the **first** catchable signal over an authenticated control channel or identity-pinned PID/PGID
7. the trap then waits for a **bounded quiescence acknowledgement**, and never mutates transaction state itself
8. `waitid(WNOHANG|WNOWAIT)` polling; never blocks on `waitid` before `TERM`ing a live child
9. the leader is kept **unreaped** through every destructive group signal
10. the leader is reaped only afterwards; then **signal-0 probes only**; that PGID is never signalled again
11. `ESRCH` permits consumption and proves only the **original** group is gone
12. non-`ESRCH` at deadline ⇒ conservative failure: consume/hash/attest/restore **nothing**
13. the supervisor never enters a **blocking reap** when the leader misses its deadline
14. catchable `HUP`/`INT`/`TERM` return **129/130/143**, deferring to commit state
15. **`kill(wrapper_pid)` while the child blocks** ⇒ bounded completion and **no post-signal write**
16. `SIGKILL` preserves runtime and transaction; the next invocation refuses; no stale PGID is signalled

`PASS artifact-txn:` — **15**
1. the real expected predecessor is inspected **separately**, with parent and leaf identity pinned
2. a symlink, directory, special file, or `st_nlink != 1` predecessor is **rejected**
3. the predecessor is **not mutated or quarantined while the model process exists**
4. the frozen HEAD and the predecessor/parent identity are **revalidated before real mutation**
5. the lease is keyed by pinned expected-parent `(st_dev, st_ino)` plus a conservative `unicodedata.normalize(...).casefold()` leaf identity — not solely by lexical real path
6. false serialization from that keying is acceptable; a missed alias is not
7. the real transaction is same-device and **outside the adopter tree**
8. **no model-visible transaction bytes exist while the covered process group is alive**
9. both the predecessor **and the staged candidate** identities are pinned and journalled
10. the staged inode is journalled as a **second authorized identity** (rev 6's reservation-inode-only rule is obsolete)
11. `EXDEV` on the **first real rename, before the source has moved**, fails **without mutation**; there is **no copy fallback**
12. `st_dev` alone is **not** claimed to prove rename compatibility — the first rename is the proof
13. a foreign/unrecognized leaf identity is **neither mutated nor restored over**
14. teardown is an identity-checked **closed set** of `unlink`/`rmdir` — never recursive
15. after an ordinary failed attempt with proven quiescence, the real predecessor is **byte- and inode-identical**

`PASS commit:` — **13**
1. the ordering is: artifact lease → result lock → prepare result → validate candidate/predecessor → quarantine predecessor → publish staged candidate → artifact-dir `fsync` → result replace → result-dir `fsync` → journal committed → release result lock → receipt lock/append
2. the artifact lease is **held through the receipt outcome**
3. **receipt failure never rolls back a committed result**
4. the **linearization point** is the durable result rename + result-dir `fsync`, **not** the `RESULT_COMMITTED` journal write
5. the **absence of `RESULT_COMMITTED` never authorizes a rollback**
6. artifact replace success + artifact-dir `fsync` failure is **ambiguous**: preserve txn/runtime, **no rollback**, manual disposition
7. cancellation is checked **immediately before** the commit critical section
8. an in-memory `committed` flag is set after a successful `fsync`, **before any further fallible op and before unblocking**
9. a signal **before** commit may roll back after quiescence; one **during/after** linearization completes the commit, preserves the artifact, and returns the signal status **without rollback**
10. **preflight failure** (before model launch and mutation) ⇒ constant/sanitized **failed** result with **no artifact hash**
11. **ordinary failed attempt** with proven quiescence ⇒ durable failed result under the result lock with sanitized captures/class, lease held through the receipt attempt
12. **unproved** quiescence / runtime identity / txn identity ⇒ **no result derived from moving captures**; runtime and txn preserved; fail-closed/manual status
13. `artifact_source: worker_file` means a worker-created **expected-relative file in the isolated projection**, sanitized and published **byte-for-byte**; F36 stdout remains available and constrained F38 stays **absent**

`PASS retry:` — **10**
1. the constrained OpenCode route requires `fallback_models` to be **empty**
2. a non-empty `fallback_models` **fails pre-launch**
3. **no fallback that was not run is ever recorded**
4. bounded same-model transport retries each use a **fresh projection**
5. and the **exact pinned model**
6. for every attempt, **raw** SQLite/Bun preclassification runs first
7. then **raw** sandbox-filesystem preclassification
8. both run **before** any HTTP/429/capacity retry decision **and before sanitization**
9. either local class is **terminal and suppresses retry**; generic retry runs only when neither matches
10. the durable failed result uses the **terminal attempt's** classification, while earlier attempt metadata stays sanitized/redacted

`PASS r30b:` — **14**
1. attempt detection fires on any of: either XDG key, `--pure`, the literal `--agent` flag, the `llm-dev-review` token, `--dir`, or the fixed `<review-projection>` marker
2. `command_argv_redacted` is a `list[str]` beginning exactly `["opencode","run"]`
3. `count("--pure") == 1` and `count("--agent") == 1`
4. the token immediately after `--agent` is exactly `llm-dev-review`
5. `--model` is present with the exact pinned ref
6. `--dir` is present and its value is the fixed token `<review-projection>` — **never the runtime path**
7. `--auto` is absent, and the joined `--auto=*` form is rejected
8. duplicates and the `--agent=<value>` joined form fail
9. both XDG keys equal `"<redacted>"`
10. a **partial marker fails**
11. under active R30-B, `artifact_source` is explicitly present and exactly `worker_file` or `raw_transcript_promoted`
12. `opencode_promoted_artifact_*` is rejected by **key presence/prefix**, even when null/empty
13. a manifest `writes_files_non_interactively: false` still forbids a constrained `worker_file`; marker validity and prefix rejection run even without `--manifest`
14. unmarked historical rows keep current verifier behavior byte-for-byte (**124** measured at `eaf4be7a`/cutover — a measurement, not an invariant)

`PASS no-sweep:` — **4**
1. there is no adopter-root scan, sweep, or in-place rewrite anywhere
2. a constrained sibling/dynamic write is denied and the file is absent
3. an unrelated pre-existing sentinel-bearing sibling is **byte-unchanged**
4. no model-visible transaction bytes exist while the covered process group is alive

Sandbox classifier keeps its `PASS wrapper …` prefix: 1 observed positive, 3 further
positives, 1 `bun:sqlite` ⇒ `local-cli-error`, and **9** near misses.

**Fault-injection coverage required** (via the `scripts/_lib/opencode_capture.py`
seam): pre-PGID signal; absent `waitid`; foreign inode; artifact/result replace +
`fsync` ambiguity; commit-time signal; source HEAD / predecessor change mid-capture;
projection exclusions and distinct inodes; retry isolation; exact-write and
sibling-denial; and `kill(wrapper_pid)`.

## Acceptance Criteria

- `python3 examples/model-routing-opencode-fixture.py` exits 0, emitting exactly the
  counts enumerated above.
- The model runs **only** against a sealed projection of a frozen commit; dirty
  worktree bytes never reach it, and dirty required target content **fails
  pre-launch**.
- Each attempt gets a fresh projection; no primary output enters any retry projection.
- The real predecessor is never mutated or quarantined while the model process exists,
  and is byte- and inode-identical after an ordinary failed attempt.
- `fallback_models` is empty for the constrained route; no unrun fallback is recorded.
- Raw local preclassification precedes every retry decision and every sanitization, and
  a local class is terminal.
- `scripts/_lib/opencode_capture.py` compiles (`python3 -m py_compile`) once
  implemented in Phase C; it is **not implemented in Phase A**.
- `bash scripts/verify-changed-path-scope.sh --manifest manifests/i205-sboxfs.yaml --base main`
  exits 0; `git diff --check` clean; historical evidence byte-unchanged.
- `bash scripts/verify-all.sh` exits 0.
