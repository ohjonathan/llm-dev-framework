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
- Classify a strong same-line `FileSystem.open .../opencode/log/opencode.log`
  stderr signature after the existing strong Bun/SQLite migration class and
  before HTTP, auth, timeout, and generic output failures. Require slash
  boundaries plus an `opencode.log` word boundary; bare `FileSystem.open`, an
  adjacent-name path such as `notopencode`, a `.bak` suffix, another file, or
  stdout/upstream prose mentioning `opencode.log` must not match.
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
- **Close CX-1 by removing the file-write channel, not by transacting around it.** argv is
  exactly `opencode run --pure --agent llm-dev-review --model <exact opencode_model_ref>
  --dir <repo-root> <prompt>` — `--pure` exactly once; `--agent`/`--model`/`--dir` exactly
  once each with the stated following values; **no `--auto` and no `--auto=*`**. Set
  `OPENCODE_DISABLE_PROJECT_CONFIG=1`. Pin `default_agent: llm-dev-review`, `mode: primary`,
  and **both global and agent model**, with **ordered, duplicated** permission maps at top
  level and on the agent: `"*"` **deny first**, then **only** `read`/`grep`/`glob`/`list`
  allow; every other tool (`edit`/write-equivalent, `bash`/shell, `task`, custom, MCP,
  `external_directory`) stays denied. **Fail-closed preflights attest the resolved config and
  the exact primary agent before model launch.** The model runs in the **normal adopter
  worktree**, can **only return stdout**, and prompts remain **byte-identical** while
  explicitly saying **do not write files**.
- **Threat model is bounded to a trusted, operator-owned global config**, because
  `HOME`/`XDG_CONFIG_HOME` must remain real. Still fail closed on ambiguity: `--pure`
  mandatory; `plugin: []` and MCP empty; no project config; no active custom tools/skills; and
  the **exact effective enabled-tool inventory and origins must be the four built-ins only**.
  **Refuse** a recognized user custom-tool/skill root or any resolved tool/MCP entry —
  **including a name collision with `read`/`grep`/`glob`/`list`**. **Do not claim `--pure`
  alone disables all custom tools.** The same-UID / detached-descendant residual stands.
- **Config/agent preflight output is exceptional.** `debug config` may expand secrets, so its
  **stdout AND stderr** are consumed **only by a bounded in-memory parser** — never written to
  runtime capture files, logs, diagnostics, the result, or the receipt. An explicit **byte
  ceiling** applies; **overflow kills and drains** the supervised child and **fails closed**.
  Only **constant pass/fail diagnostics** are emitted. Model-run stdout/stderr alone use the
  runtime temp captures.
- **Forward-only cutover predicate (no schema field).** A result attempts the new contract when
  `execution_cli: opencode` **and** either `command_env_redacted` XDG key is present, or any of
  `--pure`/`--agent`/`llm-dev-review` appears. **Partial tuples fail.** The full tuple requires
  **both** XDG keys exactly `<redacted>`, the exact argv/config tuple above, and **no
  written-file keys**. A full-tuple **completed** row requires `artifact_source` exactly
  `raw_transcript_promoted`; a full-tuple **failed** row requires exactly **`worker_file`**
  (the producer's existing sanitized-stdout failure value — `raw_stdout` is Gemini-only and is
  **not** verifier-valid for OpenCode), with no promoted-artifact keys and a class from the
  closed enum. `opencode_written_file_promoted` and every `opencode_promoted_artifact_*` key
  are rejected **by KEY PRESENCE**, including `null`/empty. Rows with **zero** cutover
  components retain existing verifier behavior. This is a **narrow forward-only verifier
  rule**, not rev7's projection R30-B.
- **For new OpenCode captures, a claimed or written-file recovery path is a FAILURE,
  never an F38 promotion.** Accept only the existing **stdout / raw-transcript**
  promotion path, after quiescence and sanitization. **All unmarked historical F38 rows
  and existing verifier behavior are preserved**, and **no R30-B receipt discriminator
  is invented**.
- **Close CX-2 with a small supervisor contract.** Each OpenCode `--version` probe,
  config/agent preflight, and model run is a **supervised child in a fresh process
  group/session**. The Bash-visible supervisor is **backgrounded with an interruptible
  wait** (a foreground child would defer Bash traps). The **first** `HUP`/`INT`/`TERM`
  is **latched and forwarded**; then `TERM`, then a **bounded `KILL`**. **A status code alone
  is NOT quiescence proof:** proof requires a **nonce/pipe-bound acknowledgement**, **direct-child
  reap**, and **original-PGID `ESRCH`**, with the leader kept unreaped while destructive group
  signals are issued where supported. Cover **signal before PGID publication**,
  **normal-exit descendants**, and **supervisor death**. **Reaped / proven quiescence is required
  before reading or sanitizing the temp captures and before deleting the runtime root**, and
  **catchable-signal cleanup happens only after proven quiescence** (there is no unconditional
  signal cleanup). If **proof is unavailable**, persist **no capture-derived result** and
  **preserve the private mode-0700 runtime**; **private residue there is permitted** on
  `SIGKILL` or unproved quiescence. **Artifact/result/receipt transaction semantics are NOT
  modified.** Detached/new-session descendants remain an explicit residual.
- **Cleanup.** Arbitrary XDG state is **nested**, so a "closed set, never recursive" rule is
  impossible and is withdrawn. After **proven quiescence only**, perform an identity- and
  boundary-checked, **fd-rooted, no-follow postorder recursive** deletion of the exact private
  mode-0700 runtime root: open directories `O_DIRECTORY|O_NOFOLLOW`; unlink
  non-directories/symlinks **without following**; `rmdir` children then the root; **abort and
  preserve** on any identity/boundary ambiguity.
- **XDG scope** = the `--version` probe, the config/agent preflights, and **exactly one model
  attempt**. There is **no wrapper fallback and no wrapper retry** — no "primary/fallback"
  attempts and no "bounded retries" — and **no "no stranded raw bytes" claim**.
- **Local failure precedence is per quiescent attempt and BEFORE M5**: raw Bun/SQLite,
  then the raw capture-bound sandbox stderr signature, **bind the local class**,
  sanitize, then the generic 429/auth/HTTP/timeout/output classes. **Either local class
  is terminal and suppresses retry.** The sandbox match is **structurally local** and
  must **equal this capture's generated
  `XDG_DATA_HOME/opencode/log/opencode.log` spelling**; a byte-identical upstream
  imitation is an **explicit irreducible diagnostic-label bound**.
- **All i205 board intents use `fallback_models: []` exactly.** For the new read-only
  OpenCode path, a **non-empty list is rejected before launch**, so the existing
  `model_to_use` bug cannot create **false fallback metadata**. **One wrapper model
  attempt per capture**; a redispatch is a **new capture**. Generic non-OpenCode
  fallback is **not redesigned**.
- **Persist only sanitized** stdout/stderr and the derived hashes/tails/results/receipts.
  `command_env_redacted` gains exactly `XDG_DATA_HOME` and `XDG_STATE_HOME` set to
  `<redacted>`. `command_argv_redacted` may honestly include `--pure` and
  `--agent llm-dev-review` but **gains no new public contract marker**. **Existing
  schemas remain unchanged.**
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
- `scripts/_lib/opencode_capture.py` — a **narrow allowed internal helper / test seam**
  for **runtime-root ownership and portable process-group supervision only**. It is
  **not** a projection, transaction, result, receipt, or lock coordinator. It is added to
  the Phase C allowlist and compile checks and is **not implemented in Phase A**.

The Phase 0 manifest may additionally allow only this slice's spec, tracker,
manifest, handoff reference, review/prompts/captures/receipts, D.6, retro, and
Ontos log. Do not change `route_attestation.py`, route-attestation profiles,
receipt schemas, `strict_p3_core`, AGY health code, historical evidence, or
`scripts/verify-all.sh`.

The deterministic fixture must prove:

- the observed exact signature and a collision containing HTTP/auth markers
  resolve to `sandbox-filesystem-denied`, while a collision with a strong
  Bun/SQLite migration marker remains `local-cli-error`;
- near misses for another path, an adjacent directory name, a `.bak` suffix,
  bare `FileSystem.open`, cross-line tokens, and stdout/upstream prose-only
  `opencode.log` do not resolve to the new class;
- the verifier accepts the new enum for generic OpenCode, NeuralWatt GLM, and
  NeuralWatt Qwen failed rows, while unknown classes still fail closed;
- two captures receive different writable XDG homes, caller XDG variables are
  preserved outside the child, stub writes succeed, and runtime roots are
  removed afterward without erasing existing lock cleanup; use a unique
  sentinel plus lexical and realpath aliases to prove no generated root bytes
  survive on any persisted surface;
- result and receipt YAML contain fixed redaction markers and no generated
  path fragments; and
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
- Rounds 1 and 2 are **superseded history**, preserved byte-identically
  (`B.1.r1-*`/`B.1.r2-*` pairs, `.r1`/`.r2` prompts and verdicts, and the
  `docs/reviews/i205-sboxfs-B.1-*.r1.md` / `*.r2.md` copies). Round 2 returned
  2 approve / 1 request-changes and is **not** the gate.
- **Round 3 is the normative final B.1 round, and its unanimity is the Phase-C gate**:
  `review-board/i205-sboxfs/B.1.r3-dispatch-intent.yaml`,
  `B.1.r3-dispatch-result.yaml`, `.r3` prompts and verdicts, and
  `docs/reviews/i205-sboxfs-B.1-*.r3.md`.
- `review-board/i205-sboxfs/B.1-dispatch-intent.yaml`
- `review-board/i205-sboxfs/B.1-dispatch-result.yaml`
- `review-board/i205-sboxfs/prompts/B.1-codex-peer.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-gemini-alignment.prompt.md`
- `review-board/i205-sboxfs/prompts/B.1-glm-adversarial.prompt.md`
- `review-board/i205-sboxfs/B.1-codex-peer.md`
- `review-board/i205-sboxfs/B.1-gemini-alignment.md`
- `review-board/i205-sboxfs/B.1-glm-adversarial.md`
- Final round-2 evidence uses `B.1.r2-dispatch-intent.yaml`,
  `B.1.r2-dispatch-result.yaml`, `.r2` prompt/verdict paths, the same three
  dispatch IDs, and wrapper-owned `--round 2` supersession links. Seed the r2
  result from the byte-identical r1 result snapshot; only the r2 copy may gain
  result-row backlinks.
- Byte-identical normative copies of the final r2 verdicts under
  `docs/reviews/i205-sboxfs-B.1-*.r2.md`.
- `docs/reviews/i205-sboxfs-B.3-canonical-verdict.md`

Phase C product implementation:

- `scripts/dispatch-family-review.sh`
- `scripts/verify-family-dispatch.sh`
- `examples/model-routing-opencode-fixture.py`
- `examples/model-routing-neuralwatt-opencode-live-probe.py`
- `templates/02-phase-dispatch-handoff.md`
- `CHANGELOG.md`
- `scripts/_lib/opencode_capture.py` — a **narrow allowed internal helper / test seam**
  for **runtime-root ownership and portable process-group supervision only**. It is
  **not** a projection, transaction, result, receipt, or lock coordinator. It is added to
  the Phase C allowlist and compile checks and is **not implemented in Phase A**.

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
bash scripts/verify-family-dispatch.sh --require-complete --manifest manifests/i205-sboxfs.yaml --intent review-board/i205-sboxfs/B.1.r2-dispatch-intent.yaml --result review-board/i205-sboxfs/B.1.r2-dispatch-result.yaml --adopter-root "$PWD"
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
