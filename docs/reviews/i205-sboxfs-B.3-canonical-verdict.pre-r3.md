---
id: i205-sboxfs-B.3-canonical-verdict-pre-r3
deliverable_id: i205-sboxfs
phase: B.3
role: meta-consolidator
family: claude
status: superseded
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

## Revision history of the Phase-A contract (appended; past reviews are NOT rewritten)

The normative body above — the **round-2 board's `Request changes`** — stands verbatim.
The r1 and r2 consolidations are preserved byte-identically as
`docs/reviews/i205-sboxfs-B.3-canonical-verdict.r1.md` and `.r2.md`, and all
`review-board/i205-sboxfs/` r1/r2 evidence is unchanged.

### Rev 7 (`11e189a3`) — REJECTED / NO-ROUTE

Two independent audits rejected rev 7 on two grounds:

1. **Unresolved state machines** — projection identity, Git-template handling,
   publication no-clobber, locking, signal ordering, and durability were not closed.
2. **Scope expansion, which is the more serious finding.** Revisions **3 through 7**
   grew this slice far beyond the Phase 0 charter: synthetic committed-source
   projections, adopter artifact leases/quarantines/reservations, a worker-file
   transaction, an R30-B receipt discriminator, a result/receipt linearization refactor,
   a new publication/recovery state machine, and new result fields. Issue #205 asked for
   a failure class and a writable log directory.

Rev 7 is **not** patched forward. It is **reset**.

### Rev 8 — scope reset (current)

Rev 8 is bounded by `origin/main`'s Phase 0 charter and issue #205:
add `sandbox-filesystem-denied`; classify the **capture-bound** log-open signature after
strong Bun/SQLite and before the generic classes; create **wrapper-owned per-capture XDG
data/state**; sanitize the generated-root spellings before persistence; add the two
redacted env markers; fixtures; live probe; Template 02; CHANGELOG.

Everything from revs 3–7 listed above is **deleted**. Result/receipt **locks**, **F38
historical semantics**, **schemas**, `route_attestation.py`, `strict_p3_core`,
`verify-all.sh`, and **existing result fields** are untouched.

The two preserved round-2 codex blockers are closed **narrowly**:

- **CX-1** is closed by **removing the file-write channel**, not by transacting around
  it. Every new OpenCode capture runs a pinned `llm-dev-review` primary agent under a
  duplicated top-level+agent **read-only** policy (default deny; allow only
  read/grep/glob/list; deny edit/write-equivalent, bash/shell, task, custom/MCP, and
  external_directory), with global and agent model pinned, `plugin` emptied, and
  formatter/LSP/snapshot/share/autoupdate disabled — attested by fail-closed preflights
  before model launch. The model runs in the **normal adopter worktree**, returns
  **stdout only**, and prompts stay **byte-identical** while explicitly saying *do not
  write files*. A claimed or written-file recovery path is a **failure, never an F38
  promotion**; unmarked historical F38 rows and verifier behavior are preserved, and **no
  R30-B discriminator is invented**.
- **CX-2** is closed by a **small supervisor contract**: each probe, preflight, and model
  run is a supervised child in a fresh process group/session; the Bash-visible supervisor
  is backgrounded with an interruptible wait; the first HUP/INT/TERM is latched and
  forwarded; TERM then bounded KILL; **proven quiescence is required before reading or
  sanitizing captures and before deleting the runtime root**; on unproved quiescence no
  capture-derived result is persisted and the mode-0700 runtime is preserved. **Artifact,
  result, and receipt transaction semantics are not modified.**

`scripts/_lib/opencode_capture.py` remains only a **narrow helper/test seam** for
runtime-root ownership and portable process-group supervision — not a projection,
transaction, result, receipt, or lock coordinator — declared and **not implemented**.

**Phase C remains locked** pending a fresh **unanimous B.1 round 3**. Rev 8 is **not**
authorization to build prompts or route.

### Rev 9 — bounded correction of rev 8 (current)

The reduced rev-8 architecture is **accepted in principle**; rev 9 is a **bounded
correction**. **No projection and no artifact transaction is reintroduced.**

- **Exact, mechanically attestable invocation.** argv is pinned to
  `opencode run --pure --agent llm-dev-review --model <exact opencode_model_ref> --dir <repo-root> <prompt>`,
  with `--pure` exactly once, `--agent`/`--model`/`--dir` exactly once each, and no `--auto`
  or `--auto=*`. `OPENCODE_DISABLE_PROJECT_CONFIG=1`. Permission maps are **ordered** (`"*"`
  deny first, then only read/grep/glob/list allow) and **duplicated** at top level and agent.
- **Threat model bounded to a trusted operator-owned global config**, since
  HOME/XDG_CONFIG_HOME must stay real. Ambiguity still fails closed: `--pure` mandatory,
  `plugin: []`, MCP empty, no project config, no active custom tools/skills, and the effective
  enabled-tool **inventory and origins must be the four built-ins only** — refusing a
  recognized custom-tool/skill root or any resolved tool/MCP entry, **including a name
  collision with read/grep/glob/list**. The spec no longer claims `--pure` alone disables all
  custom tools.
- **Cleanup corrected.** XDG state is nested, so "closed set, never recursive" was impossible
  and is withdrawn. After proven quiescence only: identity- and boundary-checked, **fd-rooted,
  no-follow postorder recursive** deletion (`O_DIRECTORY|O_NOFOLLOW`, symlinks unlinked never
  followed), aborting and preserving on ambiguity. Private residue is **permitted** on
  `SIGKILL` or unproved quiescence, and the "no stranded raw bytes" claim is deleted.
- **Preflight output is exceptional**: `debug config` may expand secrets, so its stdout **and**
  stderr go only to a bounded in-memory parser with an explicit **byte ceiling** — overflow
  kills/drains the child and fails closed. Never written to captures, logs, diagnostics,
  result, or receipt. Only model-run streams use runtime temp captures.
- **Forward-only cutover predicate** over fields this slice already introduces (no schema
  field): partial tuples fail; a full-tuple completed row requires `raw_transcript_promoted`;
  a full-tuple failed row requires **`worker_file`**. *This corrects the audit's stated
  preference for `raw_stdout`:* `raw_stdout` is set only in the Gemini branch
  (`dispatch-family-review.sh:3587`) and is restricted to Gemini by
  `verify-family-dispatch.sh:4000`, so it is **not verifier-valid for OpenCode**; all **41**
  failed OpenCode corpus rows carry `worker_file`. `opencode_written_file_promoted` and every
  `opencode_promoted_artifact_*` key are rejected **by key presence**, including null/empty.
  Historical rows with zero cutover components are untouched.
- **Supervisor strengthened without expanding scope**: a status code alone is **not**
  quiescence proof — a nonce/pipe-bound acknowledgement **plus** direct-child reap **plus**
  original-PGID `ESRCH` are required, covering signal-before-PGID-publication, normal-exit
  descendants, and supervisor death. No proof ⇒ preserve runtime, persist nothing
  capture-derived.
- **No wrapper fallback or retry**: `fallback_models: []` exactly, non-empty rejected
  pre-launch, exactly one model attempt per capture.

**Phase C remains locked** pending a fresh unanimous B.1 round 3. Rev 9 is **not**
authorization to route.

### Rev 9 — REJECTED / NO-ROUTE (premise falsified by official source)

Official **OpenCode v1.17.18 source** falsified rev 9's tool-origin / read-only premise:

- **custom tool modules execute BEFORE permission filtering**, so a permission map cannot
  contain them;
- **`debug agent` exposes no origins**, so the "tool-origin inventory" attestation rev 9
  depended on is not obtainable;
- **`--pure` does not disable tools, MCP, skills, or global config** — it disables external
  plugins only;
- **there is no built-in `list` tool**, so the "four built-ins" allowlist was wrong on its face.

A read-only guarantee is therefore **not enforceable** with a real `XDG_CONFIG_HOME`, which
this route requires. The security predicate is **not patched** — the entire unauthorized
read-only design is **removed**.

### Rev 10 — return to the user's exact Move-1 scope (current)

Product behavior added by i205 is **only**: the `sandbox-filesystem-denied` enum/classifier;
wrapper-owned per-capture `XDG_DATA_HOME`/`XDG_STATE_HOME`; generated-root sanitization and the
redacted env metadata; focused fixtures, live probe, and docs. The narrow **process-supervisor
helper** is kept solely to make runtime-root/capture cleanup safe.

**Preserved unchanged** (and explicitly not added): the existing OpenCode **argv**, **config
discovery**, **prompt**, and **model fallback**; **`worker_file`**, **F36**, **F38**;
**artifact/result/receipt locks**; **schemas**; **route attestation**; and **verifier
behavior** — where "verifier behavior unchanged" means all **unrelated and historical** behavior.
This slice makes exactly **two** declared verifier additions: the new `sandbox-filesystem-denied`
**enum member**, and the **both-or-neither XDG marker validation**. Nothing else changes, and rows
with neither XDG key are untouched. No `--pure`, no `--agent`, no preflights, no permission
policies, no `OPENCODE_DISABLE_PROJECT_CONFIG`, no tool/MCP/skill checks, no read-only or
stdout-only claims, no cutover artifact-source rules, and no F38 key rejection.

#### Round-2 CX-1 — re-adjudicated

CX-1 attacked a **voluntarily expanded** promise: that the wrapper would sanitize and transact
around **model-created files** in the adopter tree. **That promise is no longer part of this
issue.** The attack therefore has no target, and every lease / quarantine / reservation /
transaction / projection mechanism built to satisfy it is **withdrawn**.

Rev 10 sanitizes and governs **only** wrapper-owned OpenCode **stdout/stderr captures** and
**wrapper-derived** metadata/evidence. Existing external-CLI **worker-file and F38 side effects
and promotion semantics are unchanged and out of this slice**. The spec makes **no claim** that
arbitrary adopter files written by the external CLI are cleaned or scrubbed.

#### Round-2 CX-2 — kept, narrowly

CX-2 survives only as it applies to **wrapper-owned temp captures and runtime cleanup**: the
version probe and each **existing** primary/fallback attempt is supervised in a fresh process
group/session; one capture owns one runtime root reused across its existing bounded attempts;
on a catchable signal the active group is terminated and drained, and cleanup happens **only
after proven quiescence** (a status code alone is **not** proof — a nonce/pipe-bound
acknowledgement, direct-child reap, and original-PGID `ESRCH` are required); on unproved
quiescence or `SIGKILL`, private mode-0700 residue is **preserved** for manual cleanup.
**No result/artifact transaction changes.**

**Phase C remains locked** pending a fresh unanimous B.1 round 3. Rev 10 is **not** route
authorization.

### Rev 10.1 — control-defect corrections (current)

Four bounded control fixes; **no product-behavior change**:

1. An **executable B.1 round-3 supersession procedure** is added to the kickoff (§ 3b): preserve
   r1/r2 byte-identically; create `B.1.r3-dispatch-intent.yaml` with the same three dispatch IDs,
   `.r3` prompt/expected-artifact paths, `status: pending`, and `fallback_models: []` per the
   strict board contract; **seed** `B.1.r3-dispatch-result.yaml` from a byte-identical copy of the
   r2 result **before the first r3 dispatch** (only the r3 copy may gain wrapper-owned r3
   supersession backlinks); dispatch every row with `--round 3`; commit evidence promptly; then
   verify the r3 pair with `--require-complete`. The exact r3 prompt/verdict/result paths are in
   the artifact list, the validation command now targets the **r3** pair, the shared-receipt bullet
   covers **r2 and r3**, and the helper compile is in the exact validation command.
2. Spec **R3's quiescence cross-reference corrected from R6 to R5**.
3. The **top kickoff charter** now qualifies user state exactly as spec R4 does: the wrapper never
   deletes, relocates, or directly writes the real HOME/config/cache, and **no claim** is made that
   the externally configured OpenCode process never touches its own config tree.
4. The kickoff's **deterministic-fixture bullets are reconciled** with the spec and manifest —
   foreign-root negative; per-attempt raw local-before-M5 and local-class fallback suppression; all
   eight supervisor/quiescence cases; nested no-follow cleanup and private residue; both-or-neither
   env markers; and historical compatibility — with the **exact prefix counts aligned** (classifier
   1+3+1+9; local-class 6; supervisor 8; xdg-isolation 8; historical-compat 4).

Additionally, **"verifier behavior unchanged" is qualified everywhere** as unrelated/historical
behavior, the two declared additions being the new enum member and the both-or-neither XDG marker
validation; and the spec's acceptance sentence now reads "**exists in the active rev10 contract**"
rather than "exists anywhere", because the living B.3 and tracker intentionally **retain rejected
design history** as audit evidence.

**Phase C remains locked.** Not route authorization.
