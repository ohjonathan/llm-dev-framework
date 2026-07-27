# Changelog

All notable changes to the `llm-dev` framework bundle line are documented here.
Versioning is bundle-scoped (`llm-dev-vMAJOR.MINOR.PATCH`).

## Unreleased

Proposed for the next patch release (**v2.0.4**). Not tagged or published; the
release heading, the `manifest_version` enum widening, and the tag remain
maintainer-deferred.

- **EH-15-A adopter-root resolution (fail-closed).**
  `scripts/verify-fix-summary-regressions.sh` resolved every commit and every
  repo-relative evidence path against the framework bundle, so a D.4 fix summary
  owned by an adopter could never be verified: `git -C <bundle> diff-tree <sha>`
  reported `fatal: bad object` for adopter SHAs and the row failed for the wrong
  reason. The verifier now distinguishes the framework bundle root from the
  adopter root, resolving adopter commits and repo-relative evidence against the
  adopter repository and framework-owned fixtures against the bundle. Adds the
  optional `--adopter-root <path>` flag, spelled and validated exactly as in
  `verify-staging.sh` / `verify-family-dispatch.sh` / `dispatch-family-review.sh`,
  with `scripts/_lib/adopter_root.py` as the single source of truth via the F32
  import pattern. The default walk-up deliberately starts from the evidence (the
  fix summary's directory, else the manifest's, else `$PWD`) and never from
  `$bundle`, because a plain non-submodule framework checkout carries its own
  `.git` and a walk from `$bundle` terminates at the framework. When the
  framework is its own adopter both roots resolve to the same path, so every
  existing bundle fixture is unaffected. A SHA resolvable in neither root fails
  closed.

- **Three-way change classification replaces the prose/not-prose split.** The
  non-code escape hatch was contradicted by any changed path whose suffix was not
  one of five prose suffixes, which misclassified schema-validated declarative
  deliverable manifests as executable product code and made a documented
  configuration-only D.4 remediation unrepresentable. Classification is now
  explicitly three-way with a fail-closed default: prose, declarative
  configuration (`.yaml`/`.yml` **only** under `manifest/` or `manifests/`), and
  executable/product code. Anything not positively recognised — including YAML
  outside a manifest directory, `.github/**` workflows, `Dockerfile`, `Makefile`,
  and extensionless files — rejects the escape hatch, with distinct diagnostics
  for "executable/product code" and "ambiguous". Code rows are unchanged: they
  still require a fixture that exists and is registered as an exercised runnable
  regression fixture, and an adopter-owned fixture is explicitly refused rather
  than silently passed, since the registry is framework-owned.

- **Two further fail-open paths closed.** A multi-parent commit is now refused:
  `git diff-tree --no-commit-id --name-only -r <merge>` reports no changed paths,
  so a merge commit previously granted the non-code escape hatch unconditionally.
  A commit that resolves but reports an empty change set is likewise refused.
  And a manifest at `manifest_version >= 2.0.0` that declares
  `artifacts.fix_summary` but has no resolvable file now fails closed instead of
  printing `OK` — previously an adopter summary that resolved under the wrong
  root produced a silent PASS. Pre-2.0.0 manifests keep the forward-compatible
  skip. `repo_path` additionally consults the adopter root and `$PWD`, so a
  relative summary path from an adopter checkout resolves instead of exiting 2
  (which `verify-all.sh` maps to *skipped*).

- **Regression coverage.** Adds
  `examples/fix-summary-regression-fixtures/eh15a-adopter-root-regression.sh`,
  registered in the `eh15a_regression_fixtures` array as a `shell` entry (no
  registry-format change, so no consumer changes). It builds synthetic adopter
  repositories under `mktemp -d` and asserts fifteen cases, each failure matched
  against its expected diagnostic so a case cannot pass for the wrong reason:
  an adopter-only commit resolving, a manifest/configuration-only amendment being
  accepted, a code row still demanding registered runnable coverage, and
  fail-closed behaviour for an adopter code path, an executable CI workflow YAML,
  an ambiguous loose YAML, a merge commit, an absent commit, a wrong adopter
  root, and a non-directory `--adopter-root`. The five pre-existing
  framework-owned fix-summary fixtures are asserted to keep their exact expected
  exit codes.

## v2.0.3 — Backlog-close tooling and route hardening (released 2026-07-23; main @ TBD)

Publishes the completed post-v2.0.2 backlog-close cycle as the third v2 patch
release. v2.0.3 adds operator-facing route, telemetry, capture, prompt, and
defense-in-isolation tooling; hardens OpenCode and AGY capture paths; and keeps
strict-P3 cardinality, trust, receipt-evidence, and merge-authority semantics
unchanged. The seven Move 6 slices merged under explicit maintainer authority
with certification **HELD**; none is represented as strict-P3 certified.
The `v2.0.3` tag and GitHub release remain maintainer-deferred until this
release-prep change merges and the release preflight passes on the merge commit.

- **Release-gate fixture cleanup.** The timeout fixture now asserts the two
  wrapper exit codes it already captured, and the i94-route fixture drops one
  dead local assignment. The repository ShellCheck gate is clean without
  changing production behavior.

- **OpenCode sandbox-filesystem hardening (#205).** Every OpenCode capture now
  gets one private, wrapper-owned, writable XDG runtime root
  (`XDG_DATA_HOME` + `XDG_STATE_HOME`, mode `0700`, identity recorded), scoped
  to that capture's `--version` probe and its existing primary/fallback
  attempts, so OpenCode can no longer die opening its own `opencode.log`. Adds
  the closed-enum member `sandbox-filesystem-denied`, claimed only by a
  whole-line stderr open-denial naming that capture's exact generated log path.
  The line grammar is fixed and portable: an optional colon-delimited
  `unknown`/`error`/`fatal`/POSIX-errno label, `FileSystem.open`, the
  parenthesized literal, and at most one of five fixed trailing errno phrases
  (`permission denied`, `operation not permitted`, `read-only file system`,
  `access denied`, `no such file or directory`) — never a host-derived
  errno/strerror table, arbitrary prose, a bare errno name, or a same-line
  HTTP/JSON upstream envelope, all of which keep their existing class. It ranks
  after the strong Bun/SQLite `local-cli-error` class and before every
  HTTP/timeout/output class, and either local class suppresses wrapper fallback
  **per attempt**: a class bound on a fallback attempt can never be accepted as
  success and stops every later fallback.
  Adds `scripts/_lib/opencode_capture.py`, the narrow process supervisor: each
  invocation runs in a fresh process group/session, capture spool descriptors
  are unlinked before spawn (`0600`, `FD_CLOEXEC`, non-inheritable, no pathname
  in argv or the environment), and classification, sanitization, and persistence
  happen only after `capture-stable` (pipe EOF + direct-child reap + matched
  nonce acknowledgement + original-process-group `ESRCH`). Every spelling of the
  generated root is replaced with `<redacted:runtime-root>` before persistence,
  every capture-derived hash is computed over the sanitized bytes, and results
  and receipts carry the exact `XDG_DATA_HOME: "<redacted>"` /
  `XDG_STATE_HOME: "<redacted>"` markers, which the verifier enforces
  both-or-neither on result rows AND on appended receipt rows — read from the
  manifest-declared `lifecycle_receipt_inventory_path` when `--manifest` is
  supplied, and failing closed once that path is declared (an unresolvable,
  unreadable, malformed-root, or receipts-less inventory is a violation, not a
  skip) — while rows with neither key remain historical-compatible. F36 now
  consumes the sanitized stdout snapshot: its algorithms are unchanged, but for
  root-bearing captures its persisted bytes and hashes intentionally differ.
  Model-written `worker_file`/F38 bytes stay outside the capture sanitizer and
  keep their exact-byte integrity bindings. Spool handling is defense in depth,
  not a same-UID boundary; cross-process descriptor access, a detached
  descendant retaining an XDG path, and best-effort cleanup residue are explicit
  residual risks. Neither `capture-stable` nor `managed-group-drained` proves
  tree-wide descendant termination.
- **OpenCode server-error classification (#210 / PR #211).** OpenCode dispatch
  offset-500 "Unexpected server error" responses are classified precisely
  instead of collapsing into a generic failure class.
- **Advisory falsifier capability benchmark (#201 / PR #216).** Adds the
  isolated three-angle advisory `falsifier` role to
  `scripts/model-capability-assess.py` with a deterministic diversity-first
  recommendation report and `scripts/_lib/falsification_authority.py`;
  hardens `verify-falsification-loop.sh` authority-claim detection.
  Advisory-only: scores never promote trust tier, family cardinality, or
  strict-P3 eligibility. Merged maintainer-authorized with D.6 `withheld`
  (no strict-P3 lifecycle approval claimed).
- **AGY terminal-review transcript binding (#212 / PR #213).** AGY terminal
  reviews are bound to their transcript sidecars, keeping receipt-bearing
  review evidence hash-anchored to the captured transcript.

The seven **Move 6** (post-v2.0.2 backlog-close) slices below all merged one at a
time under explicit maintainer merge authority with **strict-P3 certification
HELD** — none is strict-P3 certified (provider-limited boards; quorum never reached).

- **Route-state carryover (#94 / PR #239).** Completes the `i94-route` route-state
  carryover half; #94 CLOSED/COMPLETED. Certification HELD (0 external rounds).
- **First-party dispatch→receipt round-trip fixture + EH-12 runner (#138 / PR #241).**
  Adds the EH-9 plain first-party dispatch→receipt round-trip fixture and the EH-12
  table-driven `verify-all` Python-fixture runner (`python_fixtures=()` + order
  regression); #138 CLOSED, **EH-12 complete**. Certification HELD (provider-limited).
- **Advisory dispatch-telemetry roll-up (#123 / PR #243).** Read-only, advisory
  `scripts/llm-dev dispatch-telemetry` roll-up of existing dispatch-result
  wall-clock timestamps; #123 CLOSED. Light/advisory — not certified.
- **Per-seat provider/route fallback-state timeline (#124 / PR #245).** Read-only
  `scripts/llm-dev provider-fallback-state` per-phase/round/seat timeline + fixture;
  #124 CLOSED. Board-C maintainer merge-override, certification HELD.
- **Opt-in capture hygiene (#129 / PR #248).** Default-off deterministic head/tail
  truncation + gzip, finalized/hashed before the receipt append, plus additive
  `transcript_or_log_sha256`/`capture_hygiene` receipt metadata; historical receipts
  unchanged, no schema bump; #129 CLOSED. Advisory board, certification HELD.
- **Substrate-aware lean-prompt mode (#87 / PR #250).** `prompt_mode:
  auto|full|agentic-lean` — a route-derived lean review prompt for Gemini/AGY
  static-inspection seats (versioned renderer + inert template delimiters + dispatch
  stamp binding), advisory-only recording that never changes evidence cap/trust/
  certification; #87 CLOSED. Advisory Board-C, certification HELD.
- **Raw-sqlite guard + defense-in-isolation convention + EH-15-C (#125 / PR #253).**
  A deterministic, code-aware (AST) guard against unauthorized raw `sqlite3.connect`
  construction (`scripts/verify-defense-in-isolation.sh` + `scripts/_lib/raw_sqlite_scan.py`,
  exact-path count-bound fail-closed allowlist), the general defense-in-isolation
  convention + a non-vacuous fixture, and the **EH-15-C** decision (the raw-connect
  guard PROMOTED to a global lint; the swallowed-capability-probe REJECTED); #125
  CLOSED, **EH-15-C complete**. Advisory board (3 rounds) + a maintainer PR-review
  falsification pass; certification HELD.

## v2.0.2 — Falsification review and dispatch reliability (released 2026-07-10; main @ `14ae340f`)

Publishes the second v2 patch release. v2.0.2 adds an advisory
falsification-review loop and hardens AGY and Codex-backed dispatch paths,
without changing strict-P3 family cardinality or allowing any new metadata to
become receipt evidence.

- **Advisory falsification review loop (V2-I127 / PR #199).** Adds structured
  bootstrap and post-board falsification requests, adjudications, emitters,
  and mechanical verification. For `manifest_version: "2.1.0"` and later,
  strict-P3 D.6 requires a resolved post-board falsification adjudication;
  the loop remains advisory and never grants receipt, strict-P3, merge, or
  release authority.
- **AGY health classification (#198).** Shared AGY health classification now
  distinguishes missing auth-status support, true auth failures, listener bind
  denial, sandbox filesystem denial, and flag drift. `agy auth status` runs only
  when advertised, `--log-file` is passed when supported, and retired Gemini CLI
  dispatch/fallback paths are refused instead of silently routing to Gemini. A
  ordered keyring-to-silent-auth recovery sequence now clears only earlier
  log-only auth noise; direct-stream auth failures and auth failures logged
  after recovery remain fatal.
- **AGY print-file dispatch compatibility.** Receipt-bearing AGY `1.1.1+`
  dispatch now passes only an `@prompt-file` reference (with stdin detached),
  preserving prompt-body privacy while satisfying the CLI's required `--print`
  argument. The wrapper and verifier fail closed on old, prerelease,
  malformed, or unparseable version claims.
- **GPT via Codex dispatch hardening (PR #204).** Detects whether the installed
  Codex supports code-mode hosting before passing its host flag, so supported
  older releases remain compatible and current releases wait for the final
  artifact before recording a review result.
- **Schema/docs.** `manifest_version` widens additively to `"2.0.2"`; existing
  v1.0.0–v2.0.1 manifests remain valid unchanged.

## v2.0.1 — Patch fixes and fallback tooling (released 2026-07-09; main @ `8baacbdb`)

Publishes the first v2 patch release. v2.0.1 preserves the v2.0.0 durable-state
spine and strict-P3 semantics while shipping targeted bug fixes, release-gate
regression coverage, and a small operator-facing fallback tool. No new route,
capability, run-state, or goal-card metadata becomes receipt evidence.

- **Provider-limited fallback receipt generator (#190 / PR #193).** Added
  `scripts/llm-dev record-fallback-receipt`, which generates provider-limited
  fallback receipts and matching dispatch-intent/result bundles from
  manifest-declared blockage evidence and a pre-existing failed dispatch result
  row. The command binds evidence at generation time, refuses strict-P3
  candidate claims, preserves failed-row artifact path/hash binding, aligns
  provider-scoped lookup with verifier provider-equivalence semantics, and is
  covered by positive plus negative generator fixtures.
- **Attested-route deliverable-id redaction (#191 / PR #194).** Fixed
  high-entropy false positives for long deliverable identifiers when they match
  the active readable manifest. The allowance is exact-token and
  manifest-derived, applies to producer and verifier paths, and preserves
  detection for unknown identifiers, adjacent secrets, secret-shaped fields,
  URLs, transcripts, stderr, sidecars, and arbitrary opaque manifest ids.
- **Release-gate stability (#196 / PR #197).** Restored `verify-all.sh` as a
  green-by-default release gate by pinning historical GLM stderr redaction
  exemptions, moving the Neuralwatt/OpenCode live probe behind an explicit
  opt-in, preserving deterministic live-probe fixture coverage, allowing
  non-certifying audit-only failed attempts, and hardening temp/mock executable
  path detection against parent traversal and symlink escapes.
- **Parallel worktree isolation (#188 / PR #192).** Tightened
  meta-orchestrator and implementation-author guidance so parallel slice
  implementation sessions require dedicated worktrees and explicit expected
  branch/head confirmation instead of reusing the root checkout.
- **Implementation-orchestrator lifecycle ownership (#187 / PR #189).**
  Clarified that implementation orchestrators own their slice lifecycle
  end-to-end through D.5, including fallback-continuation checks, release-action
  split language, and regression coverage for stale wording/route-redaction
  edge cases.
- **Route-redaction identifier fix (#186).** Exempted `dispatch_id` and
  `dispatch_batch_id` from the high-entropy scan without weakening secret
  detection around adjacent or unrelated tokens.
- **Docs.** Added `CLAUDE.md` working-style guidance for Claude Code users.
- **Schema/docs.** `manifest_version` widens additively to `"2.0.1"` so
  adopters can stamp this patch bundle while existing v1.0.0-v2.0.0 manifests
  remain valid unchanged.

## v2.0.0 — llm-dev-v2 (released 2026-07-05; spine + release batch; main @ `94f7a0bc`)

Releases the **llm-dev-v2** durable-state spine plus the final release-prep batch folded in before
the tag. v2 names run state, coverage state, capability/cache state, route resolution,
dispatch-attempt state, and shadow-equivalence state without changing the v1 trust model. The
release batch adds review-harness hardening (EH-14/EH-15-A/EH-15-B) and the non-gating V2-I96
goal-card adapter. The strict-P3 core remains unchanged; `family` remains the sole
lineage/cardinality axis; capability, route, run-state, and goal-card records never become receipt
evidence. Maintainer-only tag and GitHub release publication remain deferred until after this
release-prep PR merges.

- **Wave 0 — state-contract freeze, then real re-adjudication.** The initial state-contract freeze
  landed through #106 (`eee910f1`) and #110 (`2bbdd470`) as recommendation-only because provider
  blockers prevented a real 3-family board. The debt was closed by #120 (`57ae633b`), which
  re-adjudicated W0-L1/L4/L2 with a real author-excluded 3-family board. The frozen contracts
  covered run-state schema + DDL, coverage-manifest, capability-record, receipt-resolution binding,
  and the `.framework-version` lock format.
- **Wave 1 — build against the frozen contracts.** #118 (`e2e57e05`) shipped the C1 SQLite
  run-state store with runtime integrity gates, C2 `coverage_complete`, T7' W0-L3 capability
  binding, RP-4 profile hygiene, RP-1b, V2-I90 `retro_shaped`, V2-I91 comment-aware gates, V2-I92
  stdin detachment, and the design-only V2-I66 RFC.
- **Engineering-health ratification.** #142 (`a212945a`), #148 (`ed29282a`), and #154
  (`1285dfe3`) ratified the route-trust and route-attestation pins needed by the later resolver
  work.
- **Wave 2 — cache write-path + hygiene.** RP-2 cache write-path merged as #144 (`bff842f7`), RP-4
  cache/run-state hygiene as #145 (`32dd94eb`), I94 template hardening as #146 (`0c40e0c0`), and
  tracker close-out as #147 (`79701bb4`). Both strict slices reached machine status
  `strict_p3_review_complete`. The G1 shared-scanner hardening issue was fixed with a hash-pinned
  at-rest exemption and closed-set drift pin without restamping historical receipts.
- **Wave 3 — resolver state + state-bug closures.** C3 merged as #160 (`9d2e99ab`) and RP-3 as
  #161 (`0b26c464`). These consumed frozen S1-S3, closed the #88/#89/#93 state bugs, shipped the
  deterministic route-resolution FSM and dispatch-attempt state machine, preserved the two-ledger
  wall and resolver-to-`route_resolutions` one-directional interface, and reached
  `strict_p3_review_complete`.
- **Wave 4 — shadow-equivalence capstone; spine built.** S5 froze as #165 (`60ab9bdd`), S4 as #166
  (`2508efc7`), the Wave-4 orchestrator prompt plus Q6 VSM ownership ruling as #167
  (`878e88b2`), C4 as #168 (`23ed1636`), and close-out as #169 (`2f7108fa`). C4 proves the
  emitter's read-only `shadow_projection(run_id)` equals artifact reconstruction over the fixture
  corpus, bound to frozen S5. The SC-4 comparator is non-vacuous: neutering it fails both the
  fixture suite and `verify-c4-shadow-equivalence.sh`. **SPINE BUILT = C1 (#118) + C3 (#160) + C4
  (#168).**
- **Release batch — review-harness hardening and goal-card adapter.** After the spine, v2.0.0 also
  folds in EH-15-A #179 (`bffbbbcc`) for Template-14 Regression Coverage plus fix-summary/D.6
  enforcement, V2-I96 #177 (`c74398a`) for `scripts/llm-dev goal-card` plus its structural boundary
  verifier, EH-14 #180 (`620b753`) for Template-05 adversarial-slot asymmetry, and EH-15-B #182
  (`5171cb0`) for the guard-class-scoped must-fire corpus plus C4 fail-closed input-validation
  hardening. These are forward-only harness/adapter changes; they do not create evidence, change
  review authority, or relax strict-P3.
- **Roadmap transition.** v2.0.0 closes the durable-state spine plus the folded release batch, not
  the whole v2 backlog. Move 6 remains open: V2-LCP is unblocked by the Q6 ruling; V2-FSM-GOV
  (#74), V2-I126, #66 implementation, and the light/era-gated backlog remain post-2.0 work. V2-I95
  Artifact Library remains unmerged on `wip/preserve-v2i95-v2i125-move6`; EH-15-C opportunistic
  anti-pattern lints remain unbuilt/deferred; C5 stays deferred and was never pre-blessed.
- **Schema/docs.** `manifest_version` enum widens additively to accept `"2.0.0"` so adopters can
  stamp the v2 bundle.

**Known limitations (post-2.0 follow-ups).** These do **not** affect new certification: the spine
walls are green, the boarded strict slices reached `strict_p3_review_complete`, and the release
batch preserves the evidence wall.

- **#149 R30-B era gate.** Pre-#120 GLM receipts fail the manifest-aware
  `verify-family-dispatch --require-complete --manifest` form because they predate the R30-B
  `writes_files_non_interactively` cross-check. This is invisible to `verify-all` and applies only
  to historical-receipt re-verification.
- **#153 lifecycle re-scan hook.** The Wave-2 at-rest redaction exemption is wired into
  `verify-family-dispatch`'s committed-artifact re-scan, but `verify-lifecycle --mode strict-p3`
  does not yet have the same at-rest exemption hook. G1 grandfathering is incomplete on that
  lifecycle path.
- **#150 I91 residual.** Multi-line shell-string / JavaScript-template-literal tokenization remains
  a standalone verifier-behavior follow-up.
- **C4 disclosed observations.** The divergence classifier uses greedy single-run event pairing,
  RFC-8785 NFC normalization is not applied because the compared strings are ASCII, and one test
  shim supplies a default covering recovery map for unit convenience only.
- **C1 raw `sqlite3.connect` residual.** Direct raw connections remain a deferred hardening item
  guarded by #125's defense-in-isolation follow-up.
- **Deferred release-batch edges.** EH-15-C is not built, V2-I95 is not merged, Move 6 remains open,
  and C5/scheduling-authority work is still deferred.
- **Strict-P3 attestation fixture nondeterminism.** `model-routing-strict-p3-attestation-fixture.py`
  is cross-environment sensitive and may fail in some local states, including on byte-identical
  `origin/main`; this is tracked separately and is not a C4 regression.

## v1.14.0 — Model Routing, OpenCode & Route Profiles (released 2026-06-22)

Publishes the post-v1.13 model-routing workstream as an installable bundle.
This release is additive for existing adopters: existing v1.0.0-v1.13.0
manifests and v1-v4 receipt inventories validate unchanged, and route profiles
remain operator configuration rather than lifecycle evidence.

- **North-star model routing tuple.** The framework now models route identity
  as separate layers: `family` answers which model lineage produced the work,
  `serving_provider` records the data/compliance boundary,
  `execution_cli` records the receipt-producing tool, `wire_protocol` records
  transport metadata, and `evidence_trust_tier` gates strict-P3 eligibility.
  `family` remains the only strict-P3 lineage/cardinality axis; serving
  providers and execution CLIs never add provider-diversity slots.
- **Route trust and redaction gates.** Dispatch and lifecycle verifiers reject
  forged trust-tier overstatements, keep missing legacy route fields
  display-only, preserve family-derived GLM cardinality, and add shared
  redaction helpers for API keys, bearer headers, high-entropy secrets,
  endpoint-origin audit fields, stderr/raw-output leaks, and file-surface
  scans. Z.ai, Neuralwatt, OpenCode, Claude Code Router, and AGY are not model
  families.
- **OpenCode as an OpenAI-compatible execution substrate.** OpenCode can now
  produce advisory route receipts for OpenAI-compatible providers. The wrapper
  records route metadata, classifies auth/404/429/5xx/timeout/malformed-output
  failures, rejects `family: opencode`, and prevents serving-provider
  laundering into family/cardinality. OpenCode advisory written-file and fenced
  stdout outputs can be promoted into verdict-shaped artifacts with hash-bound
  receipt fields.
- **Neuralwatt-served Qwen and GLM dogfood.** Qwen and GLM can be exercised
  through Neuralwatt/OpenCode as advisory/dogfood routes, with slash-laundering
  model checks, provider/config redaction, optional live probes, and
  operator-facing failure classification. The GLM live probe has been proven
  against real OpenCode + Neuralwatt credentials outside the committed fixture
  path; fixtures remain safe and credential-free.
- **Named strict-P3 route attestation for GLM/Neuralwatt/OpenCode.** The first
  non-first-party promotion path is the named attestation profile
  `neuralwatt-opencode-glm-5-2-v1`. It binds live-probe sidecar evidence,
  model/provider/endpoint identity, artifact hashes, prompt hashes, and
  sanitized stderr. Generic OpenAI-compatible routes and router-mediated routes
  remain advisory unless a future named profile and strict-P3-capable board
  approve them.
- **Claude Code Router exploration.** Claude Code Router is represented as
  lower-trust `router_substrate` metadata under `execution_cli: claude`, not as
  a family and not as first-party Claude evidence. Anthropic-compatible router
  paths remain self-asserted/advisory unless a future attestation mechanism
  promotes a named route.
- **v2 planning surfaces.** The v2 master proposal and route-planner proposal
  are now in-tree. RPUX-1a adds `.llm-dev/routes.yaml` as the schema-versioned,
  repo-level route-profile contract plus `scripts/verify-route-profile.sh`.
  Route profiles capture operator-owned route defaults, credential references,
  endpoint-origin handling, failure policy, execution-risk policy, and
  role/phase preferences; they do not replace dispatch receipts or promote
  trust tier.
- **Schema/docs.** `manifest_version` widens additively to `"1.14.0"` so
  adopters can stamp this bundle. README, trackers, logs, fixtures, and
  verifier coverage now reflect the published OpenCode/GLM/model-routing
  surfaces.

## v1.13.0 — Mechanical Consumers & Blind-Review Isolation (released 2026-06-19)

Closes the three open design issues (#65 / #66 / #67). Fully additive:
every check below is opt-in (activated by a manifest field, a flag, or a
declared input), so existing v1.0.0–v1.12.1 manifests and v1–v4 receipt
inventories validate and behave unchanged. `verify-all.sh` output for the
bundled example manifests is byte-identical except for the new fixtures.

- **R-30 — mechanical consumers for the four declarative-only v1.3 fields
  (#65).** The R-22 declarative-only table now lists no remaining
  unconsumed fields. Each sub-item ships its own self-asserting fixture
  wired into `verify-all.sh`:
  - **R30-A `scope.allowed_path_patterns`** — new
    `scripts/verify-changed-path-scope.sh` resolves `scope.allowed_paths`
    ∪ `scope.allowed_path_patterns` against `git diff --name-only <base>`
    + untracked files, failing any changed path outside the in-scope union
    or matching `scope.forbidden_paths` (which hard-wins). Matching is
    delegated to git's `:(glob)` pathspec engine — byte-identical to
    `grep-forbidden-symbols.sh` / `clean-tree-scoped.sh`. Opt-in via
    `--base`; no-op when `allowed_path_patterns` is empty.
  - **R30-B `writes_files_non_interactively`** —
    `verify-family-dispatch.sh --manifest` cross-checks the capability
    against the receipt's `artifact_source`: a `false` declaration (or any
    gemini-via-agy dispatch) must record a wrapper capture
    (`raw_stdout` / `raw_transcript_promoted`), never `worker_file`. FAIL
    under `--require-complete`, INFO under `--allow-pending`. No-op without
    `--manifest`.
  - **R30-C `consolidation_mode: author-direct-with-external-lens`** —
    `verify-p3.sh` now requires, for this mode, that an external
    adversarial lens exists on B.1/B.2/D.2 and is held by a non-author
    family (authorship-aware author set). The existing adversarial-lens
    provider-distinct check (all modes) is untouched.
  - **R30-D `sibling_deliverable_ids`** — `check-handoff.sh
    --sibling-manifest <path>` enforces reciprocity; without the flag the
    historical informational NOTE + exit 0 is preserved verbatim.
  - Fixes three stale schema header comments and flips all four R-22
    declarative-only rows.
- **R-13 — blind-review structural isolation (#67).** New
  `scripts/verify-blind-review.sh` + typed `prompt_inputs[]` in the
  dispatch intent (documented in Template 02). For a dispatch to a
  non-author family, it asserts every declared `review_input` /
  `task_instruction` resolves to bytes whose sha256 matches the
  declaration and appears verbatim in the dispatched prompt (the bytes the
  wrapper hashes as `prompt_sha256`), and that no unlabelled free-form
  residual block survives — refusing reasoning laundering with `exit 64`.
  `author_reasoning` to a non-author family is a hard refuse. Opt-in
  (dispatches without `prompt_inputs` are skipped). **Honest residual:**
  structural isolation only — semantic re-expression of laundered
  reasoning remains an open research question (`framework.md` § P3).
- **R-28 / R-29 — signed dispatch provenance (#66): design only, no
  crypto.** The §P9 deferral stands. `docs/r28-r29-signed-provenance-
  design.md` resolves the five open residuals (canonical-serialization
  byte spec + test vector, nonce/replay registry, HMAC-local /
  ed25519-CI dependency decision, the CI-pipeline prerequisite, and
  migration/grandfathering) so the CI-hardening work is execution-ready
  if and when authorized. No signing primitive ships; local receipts
  remain "consistency-bound but unsigned".

## v1.12.1 — Gemini CLI Cutoff Advisory (released 2026-06-19)

- Documents Google's June 18, 2026 consumer/free Gemini CLI serving
  cutoff across README, adopter guidance, tokens, dispatch handoff
  text, and the AGY fallback contract. AGY is the normal
  Google-family path for new consumer/free work; Gemini CLI remains
  supported as a legacy, enterprise, paid, or API-key entitled path.
- Adds a non-failing `post-cutoff-legacy-gemini-warning` to
  `scripts/cli-probe.sh` and `scripts/llm-dev doctor --intent` when a
  post-cutoff host lacks healthy AGY while Gemini CLI is present, when
  `LLM_DEV_AGY_DISABLE=1` is set, or when a dispatch intent declares
  `expected_cli: gemini` / Gemini fallback policy. `--manifest`
  remains scoped to manifest/R-27 checks and does not scan intent-only
  fields.
- Adds `LLM_DEV_PROBE_DATE` for deterministic UTC-neutral warning
  tests, strict `YYYY-MM-DD` validation, structured YAML parsing for
  `--intent`, and a stubbed fixture suite wired into `verify-all.sh`.
  No live auth/account probing, Gemini removal, `family: agy`, or
  strict-P3 cardinality change is introduced.
- `manifest_version` now accepts `"1.12.1"` so adopters can stamp this
  advisory bundle; no new schema fields, dispatch behavior, or
  provider-cardinality rules are added.

## v1.12.0 — Lib Consolidation (released 2026-06-13)

- Closes the 2026-06-11 framework-review track C (the completeness
  critic's "single biggest opportunity") plus the debt queued by the
  three v1.11.1 slices. Fully additive: existing v1.0.0–v1.11.1
  manifests and v1–v4 receipt inventories validate and behave
  unchanged; the literal provider-equivalence predicate tier is
  byte-identical, so every shipped receipt re-validates.
- `scripts/_lib/` consolidation (C1): `provider_equivalence.py`,
  `semver.py`, and `visible_text.py` become the single source of truth
  for logic that was copied across `verify-p3.sh`,
  `verify-lifecycle.sh`, `verify-lifecycle-claim.sh`,
  `verify-live-docs`, and `append-supplemental-review.sh`. The
  v1.11.1 R1 board proved per-file copies drift (one copy gained a
  normalization fix another missed); the modules end that class.
  - `provider_equivalence.py` carries BOTH predicate tiers: the
    historical literal-stem tier (byte-stable for every shipped
    receipt) and the v1.11.1+ normalized tier, which now NFKC-folds
    so fullwidth lookalikes (e.g. `ＧＰＴ`) resolve to their ASCII
    vendor class on the version-gated paths — closing the v1.11.1 R1
    round-2 open question.
  - `visible_text.py` is the eleven-round v1.11.1 R2 banner-guard
    machinery, plus closure of that round's queued footnote-label
    vector (`[^v1.2.3]` renders as a marker, not text, and is
    stripped).
- Shared fixture harness (C2): `examples/_fixture_lib.py`
  (bundle-root discovery, sha256, run-and-expect-exit), consumed
  opportunistically; `examples/lib-primitives-fixture.py` pins the
  three modules' contracts directly (18 assertions) and is wired into
  `verify-all.sh`.
- Embedded-python ceiling (C3): `framework.md` records that new
  embedded Python ≥ ~30 lines goes in `scripts/_lib/`, not a shell
  heredoc (the verdict_shape.py precedent); the three giant scripts
  migrate opportunistically per touching fix, never by flag-day
  rewrite.
- Hygiene (B6): `docs/review-board-archival-policy.md`
  (relocation-with-rebinding, never deletion); the tracked
  `.scratch-v1-9-5/` debt removed.
- External-review remediation (post-merge ChatGPT pass, an additional
  non-author review family): P1a — the four `_lib` consumers load
  shared modules by ABSOLUTE PATH under the verified bundle (no
  `sys.path` shadow surface) and FAIL CLOSED on a missing module
  (`examples/lib-import-guard-fixture.sh` proves each consumer refuses
  a planted shim instead of false-passing a same-provider check); P2 —
  `examples/m8-artifact-root-fixture.py` derives its synthetic repo
  root from `mkdtemp` instead of a parent-walk that collapsed toward
  `/tmp` in worktrees; P3 — four spec headers and the README schema
  row corrected to current state.
- `manifest_version` enum widened to `1.12.0` (additive). PROVENANCE.md
  records the three new normative `_lib` modules (adopters MUST NOT
  fork).

## v1.11.1 — Verifier Correctness, Release Integrity & Docs Truth (released 2026-06-13)

- Closes the 2026-06-11 framework-review findings across three
  dogfooded slices. Fully additive: every tightening is version-gated
  at `manifest_version >= 1.11.1`, so existing v1.0.0–v1.11.0
  manifests and v1–v4 receipt inventories validate and behave
  unchanged.
- R1 — verifier correctness:
  - A1: `set -euo pipefail` in `verify-lifecycle.sh` and
    `verify-gate-commands.sh`, closing a live false pass where a
    malformed manifest left an empty rows file and the gate runner
    still exited `OK (0 passed)`. Expected-fail gates stay tolerated
    and large gate output is SIGPIPE-safe under pipefail.
  - A2: `verify-p3.sh`'s `reviewer_family_substitutes` adversarial
    check applies the ADR 0007 §4 vendor-equivalence predicate
    (and, post-board, normalized stems) so a `gpt-*` substitute no
    longer slips past a `codex-*` author. FAIL at >= 1.11.1, WARN
    below.
  - A3: `verify-lifecycle.sh` strict-p3 fails closed with named
    diagnostics when a declared B.1/D.2 carries no (non-empty-family)
    engineering-role assignment; pre-1.7.1 diagnostics byte-identical.
  - A7: the deliverable schema gates `proposal_verdict` /
    `triage_report` / `validation_run_report` on `pre_a.entry` via
    `allOf` blocks, version-gated as "not in the frozen pre-1.11.1
    enum list" so future versions inherit enforcement.
- R2 — release integrity:
  - B1: `verify-live-docs` sweeps `README.md`, derives
    `current_version` from the CHANGELOG top released heading (the
    hardcoded literal had gone two releases stale), enforces a
    first-line current-version banner, and is wired into
    `verify-all.sh` — the watchdog now actually runs. The banner guard
    survived an eleven-round adversarial closure loop (regex → parser).
  - B2: `verify-version-bump.sh` enforces CHANGELOG↔git-tag parity —
    every released CHANGELOG entry must have a `v<version>` tag (this
    caught the v1.10.3-class "released but never tagged" drift). A
    frozen grandfather list names nine never-tagged pre-discipline
    releases (v1.0.0–v1.4.2, v1.9.2). Post-board (P1b): the newest
    released entry is exempt ONLY under `--allow-untagged-newest`
    (passed by `verify-all` in the PR window); default + `--remote`
    release preflight hard-fail on an untagged newest release, so the
    drift cannot recur silently for the newest version either.
  - A4: temp-file EXIT-trap cleanup in `scripts/llm-dev` and
    `install-adopter.sh`. A5: `config_get` escapes its key before
    sed-ERE interpolation.
- R3 — docs truth:
  - B3: README release detail single-sourced to CHANGELOG (the
    triple-maintained per-release prose was how the README drifted);
    current-release banner mechanically checked by B1.
  - B4: the fast-path unanimity predicate consolidated into
    `framework.md § P3` as the single normative home; `playbook.md`
    reduced to mechanics + pointer (it had drifted). P3-composition
    and external-dispatch passages gain normative-home pointers.
  - B5: `tokens.md` grammar blesses bare references to declared list
    tokens (what `verify-tokens.sh` already normalizes). The
    lifecycle-receipt `role` enum gains a deliberate-narrowing comment;
    the playbook documents the receipt-bound dispatch flags and the
    adversarial closure-round discipline.
- `manifest_version` enum widened to `1.11.1` (additive).

## v1.11.0 — Adopter Retro Ergonomics (released 2026-06-10)

- Closes the issue #64 company-os Phase E retro backlog — all seven
  items, fully additive; existing v1.0.0–v1.10.3 manifests and v1–v3
  receipt inventories validate and behave unchanged.
- Scoped cleanliness gates (#64 item 1): optional `scope.cleanliness`
  `{pathspecs[], exclude_pathspecs[]}`; `scripts/clean-tree-scoped.sh`
  derives deliverable-owned pathspecs (slug-bound artifact globs, not
  shared dirnames) so clean-tree branch gates ignore ambient
  sibling-session noise; new `verify-cleanliness-scope.sh` rejects
  unscoped porcelain branch gates only for ≥1.11.0 manifests declaring
  `sibling_deliverable_ids`.
- Dispatch stdout shape preflight (#64 item 2): new
  `scripts/llm-dev lint-artifact` (`scripts/verify-dispatch-shape.sh`)
  lints a captured artifact or piped candidate stdout against the F35
  predicate with exact wrapper parity (`--family gemini` implies
  H1 + fence-strip); `verdict_shape.expected_shape_contract()` is the
  single prose source of truth, and the dispatch wrapper now names the
  expected shape at dispatch start and prints the full contract block
  on every shape_invalid failure.
- Gate environment ergonomics (#64 item 3): optional top-level
  `gate_env[]`; `verify-gate-commands.sh` prints the env table, applies
  declared defaults, classifies required-unset variables as
  `environment-setup` failures BEFORE executing any gate, appends env
  hints to failing rows, and gains a repeatable `--category` filter;
  new `scripts/verify-gate-environment.sh` standalone preflight with a
  reserved-name denylist.
- Forbidden-symbol guardrails (#64 item 4): optional
  `scope.forbidden_symbol_exemptions[]` (exact paths, reasoned,
  per-symbol) consumed by new `scripts/grep-forbidden-symbols.sh` —
  suppressed-match counts always printed, comments never exempt;
  `verify-grep-gates.sh` validates exemption shape and rejects
  exemption-bypassing raw-grep scope gates for ≥1.11.0 manifests; new
  `scripts/llm-dev gate-preflight` runs env preflight + symbol scan +
  scope-category gates before D.6; Template 07 gains forbidden-symbol
  hygiene doctrine (no literals in comments; non-secret-shaped fake
  credentials).
- Code-fix-then-lifecycle (#64 item 5): optional
  `implementation_sequencing` block (`spec-first` default;
  `code-first-user-gated` requires auditable `user_gate_ref` +
  `implementation_ref`) — sequencing, not phase-skipping; Template 08
  retro mirror enforced by `verify-lifecycle-claim.sh` for ≥1.11.0
  manifests; framework.md/playbook.md document the pattern and Template
  02/07 carry the reviewer-facing and gate-side attestations.
- Review-seat visibility (#64 item 6): new
  `scripts/llm-dev review-seats` (`scripts/review-seats.sh`) prints the
  per-phase seat table and surfaces that `user_facing: true` requires
  the Product lens on BOTH design rounds (B.1 and B.2) plus D.2;
  integrated into `llm-dev new` (post-scaffold), `doctor --manifest`,
  and a `verify-p3.sh` summary pointer.
- Supplemental same-provider reviews (#64 item 7): receipt-inventory
  `schema_version: 4` adds a separate hash-bound
  `supplemental_reviews[]` array (defensive
  `counts_toward_strict_p3: false`; same-provider invariant; never
  satisfies or shadows strict-P3 tuples) plus an optional manifest
  declaration; appended via new `scripts/llm-dev
  append-supplemental-review`; `verify-lifecycle.sh` reports
  `supplemental same-provider reviews: M (non-gating; excluded from
  strict-P3 receipt counts)` on a separate summary line. Inventories
  stamping `schema_version: 4` require bundle ≥ v1.11.0 (older
  verifiers fail closed).
- Schema/docs: `manifest_version` enum widens to `"1.11.0"`;
  `verify-version-bump.sh` now parses the modern
  `(released YYYY-MM-DD)` heading style so enum widening is mechanically
  enforced again; the dynamic-workflow-substrate draft spec restamps to
  `v1.12.0`; new per-slice spec + adopter upgrade guide under `docs/`.

## v1.10.3 — Adopter Retro Hardening (released 2026-06-04)

- Closes the PR #160 adopter-retro hardening slice for
  llm-dev-framework.
- Dispatch/verdict contract: Gemini wrapper completion now requires H1
  parity with `verify-family-dispatch.sh`; verdict diagnostics reject
  `Verified` and labeled verdict lines with named messages; bounded
  Claude-style preambles can be stripped for raw-transcript promotion.
- Model/429 handling: GPT literal pins can infer GPT authoring identity,
  mixed literal-provider bundles fail early, and recovered same-family
  429 throttles remain strict evidence instead of provider-limited
  fallback receipts.
- Lifecycle identity: receipts and orchestrator artifacts can carry
  `actual_executed_family`; manifests can declare explicit
  `authorship.*`; break-point artifacts fail when their actual executor
  overlaps the deliverable author.
- D.6 and authoring gates: `verify-d6-gate.sh --allow-gated`,
  `verify-authoring-constraints.py`, `verify-post-d6-scope.sh`,
  `verify-handoff-base.sh`, `check-meta-orchestrator-handoff.sh
  --explain-regex`, and `verify-all.sh --adopter-mode --manifest`
  cover the new operator surfaces.
- Schema/docs: `manifest_version` enum widens to `"1.10.3"` and
  templates document the new authorship, D.6, scanner, and handoff-base
  contracts.

## v1.10.2 — Redispatch Evidence Repair (released 2026-05-26)

- Fixes redispatch evidence overwrite risk (#61): wrapper captures now
  use per-execution `capture_id` paths for prompts, stdout, and stderr;
  dispatch results and receipts record stderr hashes plus explicit
  supersession metadata; verifiers reject active duplicate result rows,
  validate capture-level supersession targets/back-links/cycles, and
  exclude superseded receipts from strict-P3 selection.
- Adds `scripts/llm-dev repair-redispatch` for pre-fix/shared-path
  histories. The command requires an issue reference and substantive
  reason, uses the receipt-inventory lock, records repair audit metadata,
  can freeze the new capture to immutable prompt/raw/stderr paths, and
  refuses to fabricate hashes for overwritten historical bytes.
- Increases the wrapper-generated capture nonce to 128 bits while
  preserving the existing capture-id shape.
- Adopter impact: pre-fix/shared-path redispatch histories should be
  repaired with `scripts/llm-dev repair-redispatch --issue-ref <ref>
  --freeze-new-captures` only when recoverable new capture bytes exist;
  overwritten historical bytes remain superseded evidence, not
  reconstructed hashes.

## v1.10.1 — Open-Issue Remediation (released 2026-05-26)

- Hard-fails zero-attempt provider-limited fallback with
  `zero-attempt-provider-limited-fallback` / `orchestrator-self-grant`.
- Sends AGY prompt bodies on stdin and records `stdin_path` /
  `stdin_sha256` for AGY receipts.
- Requires new Gemini-family dispatch intents to default to
  `expected_cli: agy`; intentional Gemini-direct v1.10.1 work must carry
  `legacy_execution_cli_override_reason`.
- Retargets PR #40's R-27 version-signature gate to v1.10.1 and wires
  the fixture into `verify-all`.
- Adopter impact: historical all-fallback provider-limited receipt
  inventories that never recorded an actual `external-cli`,
  `external-api`, or AGY attempt now fail lifecycle verification until
  re-run or re-adjudicated with legitimate dispatch evidence.
- Adds adopter recovery/reporting helpers for wrapper drift, artifact
  rebinding, post-merge reconciliation, review-chain reporting, and
  version-aware live-doc stale phrase sweeps.

## v1.10.0 — Antigravity CLI Migration (released 2026-05-25; Slice 5 closes the workstream — F-FALLBACK closure + default flip landed)

**Adopter impact (read first).** v1.10.0 adds AGY (`agy`) as an opt-in
execution CLI substrate for Gemini-family dispatch. Existing adopters
who declare `intent.expected_cli: gemini` (or omit the field) **do
not need to change their intent files** — the wrapper consults
`intent.expected_cli` first and the legacy Gemini-direct path is
preserved bit-for-bit. Opt into AGY for a deliverable by declaring
`intent.expected_cli: agy`; opt into graceful AGY → Gemini failover
by declaring an `execution_cli_fallback` policy block. Rollback knobs
are `--expected-cli gemini` (one-shot override) and
`LLM_DEV_AGY_DISABLE=1` (env kill switch). AGY and Gemini CLI
continue to count as **one** `google`/`gemini` provider slot for
strict-P3 cardinality. The full upgrade walkthrough lives in
[`docs/adopter-v1-10-0-upgrade-guide.md`](docs/adopter-v1-10-0-upgrade-guide.md).
Release status: `provider_limited_fallback_complete; strict P3 not
certified` for the framework slice.

v1.10.0 Slice 5 closes Finding F-FALLBACK from PR #46 (Slice 4 readiness
audit) by introducing the narrow AGY → Gemini intent fallback contract
documented in
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](docs/specs/v1.10.0-agy-fallback-contract-spec.md),
then lands the actual default flip under that contract. Adopters opt
into AGY by declaring `intent.expected_cli: agy` (the new adopter
norm); the `--expected-cli agy` command-line flag continues to work
but is no longer required when the intent declares the substrate.
Adopters with existing intents declaring `intent.expected_cli: gemini`
(or no field) continue to dispatch through Gemini CLI under the
legacy path, preserving pre-Slice-5 behavior bit-for-bit. When an
intent declares AGY, AGY health failures route through the new
wrapper helper `switch_to_gemini_fallback` when the dispatch intent
also declares an `execution_cli_fallback` policy that permits the
classified reason code. Intents without a policy preserve the
pre-Slice-5 exact-check semantics — AGY-unhealthy halts with
`expected-cli-unavailable` per F17/F20.

This is the fifth and closing slice of the named v1.10.0 cap amendment
[PR #39](https://github.com/ohjonathan/llm-dev-framework/pull/39). It
supersedes Slice 4 (PR #46, merge `475248c`) which shipped as a
readiness audit and BLOCKED the default flip on F-FALLBACK. The prior
slices (probe/schema [PR #43](https://github.com/ohjonathan/llm-dev-framework/pull/43),
dispatch/verifier [PR #44](https://github.com/ohjonathan/llm-dev-framework/pull/44),
runtime overlay [PR #45](https://github.com/ohjonathan/llm-dev-framework/pull/45))
landed first behind explicit opt-in. Slice 5 is the final slice of
the workstream.

**Intent shape (new).** The dispatch intent gains an optional
`execution_cli_fallback` block under each `dispatches[*]` entry:

```yaml
execution_cli_fallback:
  allowed: true
  allowed_clis:
    - gemini
  allowed_reason_codes:
    - agy-disabled
    - agy-missing
    - agy-unhealthy
    - agy-flag-drift
    - agy-auth-unobservable
```

The block is optional; absent or `allowed: false` preserves the
pre-Slice-5 exact-check semantics. `allowed_clis` is hard-restricted
to `[gemini]` under v1.10.0; `allowed_reason_codes` is a closed
enum (any unknown code is rejected at intent-parse time).

**Result shape (new).** When a policy-authorized fallback fires, the
result records five additional fields:

```yaml
expected_cli: agy                  # mirrors intent.expected_cli
execution_cli: gemini              # actual CLI that ran
preferred_execution_cli: agy
fallback_from_execution_cli: agy
fallback_policy_applied: true
fallback_reason_code: agy-missing
fallback_reason_detail: "command -v agy returned empty"
```

Non-fallback dispatches preserve the pre-Slice-5 receipt shape
bit-for-bit (the five new fields are absent). The explicit rollback
case `--expected-cli gemini` against an AGY intent records separate
override provenance (`expected_cli_override_applied`, `expected_cli`,
and `intent_expected_cli`) and still emits no fallback fields.

**Kill switch behavior (Slice 5 update).** `LLM_DEV_AGY_DISABLE=1`
routes default Gemini-family dispatch to Gemini CLI with
`fallback_reason_code: agy-disabled` when intent policy permits the
code; otherwise the wrapper halts `expected-cli-unavailable`
(legacy F17 behavior preserved for intents without policy).

**Fixture coverage.** New fixtures F18 (default happy path), F19
(AGY unhealthy + policy permits fallback), F20 (AGY unhealthy + no
policy halts), F21 (kill switch + policy routes to Gemini), F22
(explicit legacy Gemini), F23 (forged cross-provider fallback
rejected), F24 (reason-code mismatch), F25 (active restrictions
fail closed under fallback). F4 (`gemini-fallback`) reframed to
prove the explicit `--expected-cli gemini` override path; F14
(`agy-kill-switch`) re-executed under the Slice 5 post-flip code
path (`slice_5_post_flip_capture_status: re-executed`); F17
(`expected-cli-unavailable`) narrowed to no-policy halts.

**Backwards compatibility.** Slice 5 is INTENT-DRIVEN: the wrapper
consults `intent.expected_cli` first. Adopters with existing intents
declaring `expected_cli: gemini` (or with no `expected_cli` field at
all) continue to dispatch through Gemini CLI under the legacy path
WITHOUT any tooling change. Adopters who want to opt into AGY update
their intent files to declare `expected_cli: agy`; the
`--expected-cli` command-line flag becomes optional in this case.
The operator-side rollback knob is `--expected-cli gemini` (or
`LLM_DEV_AGY_DISABLE=1` with a declared policy permitting
`agy-disabled` for the AGY-intent rollback path). The CLI override
path runs Gemini directly and is verified separately from the fallback
contract.

**Hard invariants preserved.** AGY remains an execution CLI
substrate for Gemini-family work; there is no `family: agy`, no
`cli_capability_matrix.agy`, no Gemini CLI removal. AGY + Gemini
CLI continue to count as ONE google/gemini provider slot for
strict-P3 cardinality. Active `model_restrictions` continue to
fail closed under fallback — the `intent_model_restrictions`
snapshot is keyed on intent's `expected_cli` (the preferred CLI),
so a forged receipt that drops the snapshot OR claims a denied
model is rejected (F25 exercises this guard explicitly).

**Strict-P3 status.** Slice 5 ships under provider-limited fallback
for the same structural reason as Slices 1–4: a single Claude
session has only two distinct non-author review families (codex and
gemini). D.2/D.3/D.5 review-board artifacts are honest stubs
labeled `provider_limited_fallback: true`. Strict-P3 is NOT
certified. Maintainer release actions (commit / tag / push / PR /
merge / issue closure) are deferred per the handoff Release Policy.

The Slice 5 D.6 orchestrator gate
[`review-board/v1-10-0-antigravity-cli-migration-fallback-contract-D.6-orchestrator-gate.md`](review-board/v1-10-0-antigravity-cli-migration-fallback-contract-D.6-orchestrator-gate.md)
records the certification statement and the deferred-dispatch list.
The retro
[`docs/retros/v1-10-0-antigravity-cli-migration-fallback-contract-retro.md`](docs/retros/v1-10-0-antigravity-cli-migration-fallback-contract-retro.md)
documents the design choice (option 1 from the Slice 4 retro), the
implementation lessons (including a bash 3.2 heredoc quirk
F-BASH32-HEREDOC), and the deferred items for v1.11.0+ (notably
F-AUTH closure when AGY 1.1.x ships).

## v1.10.0 — Antigravity CLI Migration (Slice 4 — readiness audit; default flip BLOCKED)

v1.10.0 Slice 4 was scoped to flip the Google-family default execution
CLI from Gemini CLI to AGY for healthy hosts. **The flip is BLOCKED.**
PR #46 review identified Finding **F-FALLBACK**: the documented
`healthy AGY → legacy Gemini CLI` fallback chain cannot be honestly
expressed for a single `expected_cli: agy` intent under the current
exact `intent.expected_cli` ↔ derived `expected_cli` cross-check, and
closing it requires changes to forbidden Slice 4 surfaces
(`scripts/verify-family-dispatch.sh`, manifest schema, example
manifests). Per orchestrator-prompt §8 stop-condition "the
implementation needs `verify-family-dispatch.sh` schema changes",
Slice 4 reverts the resolution-code changes and ships as a readiness
audit + structural blocker recording.

This is the fourth slice of the named v1.10.0 cap amendment
[PR #39](https://github.com/ohjonathan/llm-dev-framework/pull/39). The
prior slices (probe/schema [PR #43](https://github.com/ohjonathan/llm-dev-framework/pull/43),
dispatch/verifier [PR #44](https://github.com/ohjonathan/llm-dev-framework/pull/44),
runtime overlay [PR #45](https://github.com/ohjonathan/llm-dev-framework/pull/45))
landed on `main` first behind explicit opt-in (`--expected-cli agy`).
**The actual default flip is deferred to a follow-up slice** that
closes F-FALLBACK with its own architecture pass + spec +
implementation lifecycle.

**What's still on `main` (current default-resolution behavior).**

Ordinary `--family gemini` dispatch continues to select Gemini CLI
(family-native default; Slice 2 behavior). Explicit `--expected-cli agy`
continues to dispatch through AGY and halts `expected-cli-unavailable`
if AGY is missing or broken. `LLM_DEV_AGY_DISABLE=1` forces Gemini CLI
for AGY-intent dispatches. None of this changed in Slice 4 — the
auto-resolution block that would have implemented the flip was reverted.

**Final-state surface diff on `main` after the slice.**

- [`scripts/cli-probe.sh`](scripts/cli-probe.sh) is functionally
  identical to Slice 1/2/3. Header comment + the kill-switch UNSET
  branch carry a small `Slice 4 status: BLOCKED` marker pointing at
  the direct-probes ledger.
- [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
  is functionally identical to Slice 2. A small `Slice 4 status:
  BLOCKED` marker comment near the kill-switch check points at the
  direct-probes ledger.
- [`templates/02-phase-dispatch-handoff.md`](templates/02-phase-dispatch-handoff.md)
  — new `Gemini-via-AGY default flip (Slice 4 of v1.10.0) — BLOCKED`
  subsection documenting the structural blocker and the preserved
  Slice 1/2/3 behavior.
- [`tokens.md`](tokens.md) — `<CLI_GEMINI?>` reverted to pre-flip
  wording; `<CLI_AGY?>` description notes the BLOCKED status. **No
  net-new AGY tokens.**
- [`examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml`](examples/v1_10_0-agy-cli-migration-fixtures/F14-agy-kill-switch.yaml)
  — Slice 1 top-level provenance preserved verbatim;
  `slice_4_post_flip_capture_status: not-applicable-flip-blocked`
  recorded; the live capture file under `captures/` was removed (no
  post-flip code path exists after the revert).
- Lifecycle artifacts (manifest, tracker, direct-probes ledger,
  three D.2 stubs, D.3, D.5, D.6, retro, Phase E log) all present
  and authored under the BLOCKED-outcome framing.

**Forbidden surfaces — empty diff.** No edits to
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh),
[`scripts/generate-overlays.sh`](scripts/generate-overlays.sh),
[`scripts/llm-dev`](scripts/llm-dev),
[`docs/runtime-overlay-architecture.md`](docs/runtime-overlay-architecture.md),
[`manifest/deliverable-manifest.schema.yaml`](manifest/deliverable-manifest.schema.yaml),
[`manifest/example-manifest.yaml`](manifest/example-manifest.yaml),
[`manifest/example-user-facing-manifest.yaml`](manifest/example-user-facing-manifest.yaml),
or the [`scripts/verify-all.sh`](scripts/verify-all.sh) AGY
fixture-provenance loop registration.

**Direct probe ledger.**
[`review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md`](review-board/v1-10-0-antigravity-cli-migration-default-flip-direct-probes.md)
captures the Slice 4 AGY substrate readiness evidence with
`evidence_role: provenance-only` and `strict_p3_evidence: false`. The
live gating probe (a minimal
`agy --sandbox --print --print-timeout 60s` verdict-shape dispatch)
DID produce verdict-shaped stdout against local `agy 1.0.2` (exit 0,
~6 seconds, stdout sha256
`ff0008dc86af01726b7c78378e93c1f009b1baefe6adbd2d2d485fad138ed24a`).
F-FALLBACK is unrelated to AGY's runtime behavior — it is a
verifier-contract gap that surfaced when the implementation tried to
deliver the documented fallback chain through the existing intent
shape. The ledger also records a Slice-2-inherited structural
limitation (Finding F-AUTH): AGY 1.0.2 ships no `auth` subcommand, so
the wrapper's `agy auth status` heuristic cannot prove credential
class on this AGY generation; the wrapper records
`credential_class: unknown` honestly and restricted dispatches still
fail closed via the existing intent-validation path.

**Strict-P3 status.** Slice 4 ships under provider-limited fallback.
A single Claude implementation session has only two distinct non-author
review families locally available (codex and gemini); D.2 / D.3 / D.5
ship as honest blocked stubs with `provider_limited_fallback: true`;
D.6 + Phase E + retro complete (under the BLOCKED-outcome framing).
Strict-P3 closure routes to a maintainer multi-CLI dispatch.

**Required follow-up before the flip can land.** A separate slice
must pick one of three F-FALLBACK remediations (new intent
field/value; softened verifier semantics on the agy↔gemini axis; or
operator-side dual-intent + M5-style fallback chains) and run it
through its own architecture + spec + implementation lifecycle. See
the [retro § 5 + § 7](docs/retros/v1-10-0-antigravity-cli-migration-default-flip-retro.md)
for the three design options. The Slice 4 live readiness evidence is
useful as the AGY substrate baseline for the follow-up.

## v1.9.6 — Self-Receipting Dogfood Re-Adjudication

Narrow patch release that closes the v1.9.5 dogfood caveat
(same-family claude D.5 verifier overlap) by re-running v1.9.5 D.5
verification under a cross-family verifier (**Gemini**, model
`gemini-3.1-pro-preview`) and widens the orchestrator-artifact
re-adjudication overlap rule from exact family equality to
provider equality. The v1.9.5 release tag is **not** rewritten —
the cross-family rerun is post-release evidence carried on the
v1.9.6 slice's main.

**Driver.** Two v1.9.5 retro deferrals named v1.9.6 as the decision
point: (1) re-adjudication candidate
`ra-v195-claude-self-d5-verifier` queued the cross-family rerun, and
(2) the provider-equality vs family-equality decision for the same-
family overlap rule had been left to v1.9.6.

**Verifier doctrine widening (`scripts/verify-lifecycle.sh`).** The
orchestrator-artifact re-adjudication overlap rule at line
3219-3228 widens from `fam in d2_d5_families` to
`any(same_provider(fam, rf) for rf in d2_d5_families)`. The widened
rule fires when the orchestrator artifact's `author_family` shares
a provider equivalence class (per ADR-0007 §4 / the
`same_provider()` helper at line 305) with any D.2 / D.5 receipt
family — closing the `claude-opus` author + `claude-sonnet` D.5
case that exact family-equality missed. The widening is
**version-gated** on `_ver_tuple(manifest_version) >= (1, 9, 6)` at
line 3299 (in-pattern with the existing
`v171_required_phase_clarity` gate at line 1077), so v1.9.5
manifests and fixtures stay valid under the rule they were
authored against. The diagnostic wording changes from "overlaps
D.2/D.5 receipt author_family set" to "is provider-equivalent to a
D.2/D.5 receipt author_family" on the widened branch.

**Schema bump (`manifest/deliverable-manifest.schema.yaml`).**
`manifest_version` enum widens additively to include `"1.9.6"`. No
new top-level fields. No schema changes to
`manifest/lifecycle-receipt-inventory.schema.yaml`.

**Three new fixtures (`examples/v1_9_6-self-receipting-dogfood-fixtures/`).**
All stamp `manifest_version: "1.9.6"` so the widened rule fires:

  1. `manifest-v196-provider-equality-fires-without-ref.yaml` —
     `claude-opus` orchestrator + `claude-sonnet` D.5 receipt with NO
     `re_adjudication_ref` on the D.3 / D.6 orchestrator artifacts.
     Must exit 1 with diagnostic
     `orchestrator-artifact-re-adjudication-missing` mentioning the
     "provider-equivalent" phrasing.
  2. `manifest-v196-provider-equality-passes-with-ref.yaml` — same
     setup, but with `re_adjudication_ref` resolving to a queue
     item. Must exit 0 with status
     `provider_limited_fallback_complete`.
  3. `manifest-v196-cross-provider-no-rule-fire.yaml` — `claude-opus`
     orchestrator + all-gemini D.2 + gemini D.5 (codex + gpt blocked
     at D.2 via fallback). Provider-equality does NOT fire. Must
     exit 0.

`scripts/verify-all.sh` gains a new `v1_9_6_self_receipting_fixtures`
loop running all three fixtures with expected exit codes. All v1.9.5
fixtures remain regression-clean under the version gate.

**Cross-family v1.9.5 D.5 rerun (post-release evidence).** Gemini
(`gemini-3.1-pro-preview`) re-verified the v1.9.5 D.5 evidence
categories (`bash scripts/verify-all.sh` end-to-end, strict-P3
regression spotcheck on issue-5, AC #1–#5 attestation per fixture,
PR #36 round-2 v3-bypass guards, same-family caveat
acknowledgment, provider-limited-fallback ceiling). Six-of-six
`Approve` with specific exit-code and diagnostic citations. Rerun
artifact:
`review-board/v1-9-5-framework-slice-self-receipting-D.5-gemini-verifier-rerun-v1.9.6.md`.
Hash-bound transcripts under `review-board/v1-9-6-gemini-transcripts/`.
The re-adjudication candidate `ra-v195-claude-self-d5-verifier` is
**closed**.

**Spec clarifications
(`docs/specs/v1.9.6-self-receipting-dogfood-readjudication-spec.md`).**
The v1.9.5 spec §4.2 ambiguity ("does orchestrator_artifact
frontmatter validation check `role` and `author_family`?") is
closed: the narrower check (only `deliverable_id` + `phase`
validated on artifact frontmatter) is intentional. The distinct
`role` enum and the hash-binding of `author_family` via
`output_artifact_sha256` make re-validation redundant.
Documentation-only — no code change.

**v1.9.6 lifecycle is genuinely cross-family.** Unlike v1.9.3 / 1.9.4
/ 1.9.5 (which carried a host-classifier carry-forward and ran D.2
codex operator-executed), v1.9.6 dispatched real `codex exec`
(model `gpt-5.5`) for all three D.2 lenses and real `gemini -p`
(model `gemini-3.1-pro-preview`) for D.5. The v1.9.6 D.6
**carries no operator-judged same-family caveat**.

**D.4 in-slice fix.** Codex D.2 alignment caught one miswired
manifest cardinality_assertion (F1-ALIGN: grep window too narrow to
capture the load-bearing `same_provider` call). Closed in D.4 with
a tighter grep target and wider `-B 12` context.

**Verifier tooling fix (PR #38 review).** `scripts/verify-gate-commands.sh`
silently skipped manifest gate prerequisites following the first
stdin-consuming command, because the loop at line 213 redirects
`rows_file` onto stdin and `eval "$cmd"` at line 118 inherited it. The
v1.9.6 manifest exposed the bug by ordering
`bash scripts/verify-all.sh` (`G-test-1`) first — only 8 of 15 rows
executed under the broken verifier. Fixed in-PR with `</dev/null` on
the `eval` invocation; post-fix the verifier reports 15 PASS for the
v1.9.6 manifest. Not a v1.9.6-introduced regression; pre-existing
latent bug.

**Doctrine refresh.** None required. The provider-equality
widening is version-gated and the existing template language in
`templates/15-verifier.md` § Self-receipting mode already covers
the doctrine at the level of "same-family overlap stays
non-strict" — the v1.9.6 change refines "same-family" into "same-
provider" but the template's wording subsumes both.

**Deferred to v1.10.1.**

- `_ver_tuple()` hardening against malformed semver
  (`"1.9.6-rc1"` / `"v1.9.6"` currently parse to `(0,0,0)`,
  silently downgrading every version-gated rule). Mitigated today
  by `verify-schema.sh` rejecting out-of-enum values before
  `verify-lifecycle.sh` runs; v1.10.1 should fail closed in the
  verifier itself.
- Queue-item integrity layering between `verify-lifecycle.sh` and
  `verify-re-adjudication.sh`. Operators running only
  `verify-lifecycle.sh` can have `re_adjudication_ref` resolve to
  a queue item with a fabricated `blocked_family_ref`; the latter
  check is only in `verify-re-adjudication.sh`. v1.10.1 candidate:
  either fold the integrity check into `verify-lifecycle.sh` or
  make `verify-re-adjudication.sh` a hard prerequisite.
- Transcript SHA-256 semantics for cross-family dispatch artifacts.
  SHA-256s in frontmatter are tamper-evidence, not anti-forgery
  provenance. v1.10.1 candidate: codify in a doctrine note (likely
  `templates/15-verifier.md` or a new
  `templates/16-cross-family-dispatch.md`) and ensure transcripts
  are git-tracked from creation.
- `--allow-warn` + v3 + legacy v1.5.1 `p3_exception` compatibility
  regression-guard fixture. Carried from v1.9.5 retro; still
  deferred (strict-P3 path needs `verify-family-dispatch.sh`-shaped
  files not worth building solely for this guard).
- Template 07 / 08 `supersedes` / `defers_to` section codification.
  Carried from v1.9.4 retro item #6 (through v1.9.5).
- Cross-template consistency verifier for D.6 prose vs manifest
  command bodies.
- [#26](https://github.com/ohjonathan/llm-dev-framework/issues/26)
  (automate review-family chain-depth reporting) and
  [#27](https://github.com/ohjonathan/llm-dev-framework/issues/27)
  (live-doc stale-phrase sweep) — v1.10.0 candidates.

**What this release does NOT do.**

- Does not rewrite the v1.9.5 tag or release body. v1.9.5 stays
  released as-is; the cross-family rerun is post-release evidence.
- Does not certify strict-P3 for v1.9.6. The slice operates under
  `framework-lifecycle` mode with `merge_authority:
  recommendation_only`. Strict-P3 was not in scope.
- Does not modify `scripts/verify-family-dispatch.sh` (G-scope-1
  carried forward from v1.9.5).
- Does not modify v1.9.5 fixtures or the v1.9.5 manifest. The
  version gate preserves their semantics.

## v1.9.5 — Framework-Slice Self-Receipting Convention

Patch release that lands the framework-slice self-receipting
convention deferred from v1.9.3 retro item #2 and split out of v1.9.4
per the orchestrator prompt's Scope Split Rule (criteria 1/2/3
applied: new lifecycle statuses, broad template rewrites, honest-
dogfood infeasibility — see the v1.9.4 retro for the rationale).

The slice closes the "`review_pending`-by-design" gap that framework
slices (v1.9.3, v1.9.4) hit when their orchestrator-authored D.3 /
D.4 / D.6 decision artifacts had no mechanical receipt surface:

- **Schema v3 (additive on the inventory shape)** in
  `manifest/lifecycle-receipt-inventory.schema.yaml`. `schema_version`
  enum widens from `[1, 2]` to `[1, 2, 3]`. New top-level array
  `orchestrator_artifacts[]` carries hash-bound attestations for
  D.3 / D.4 / D.6 (canonical-consolidator / fix-author /
  final-approval roles). Receipts side is unchanged — the closed
  `B.1 / B.2 / D.2 / D.5` phase enum and strict-P3 semantics carry
  forward. `orchestrator_artifacts` is **REQUIRED on v3 inventories**
  (PR #36 P1 round-2 closure — the v3 branch of `allOf` enforces
  presence + `minItems: 1`; without this rule a v3 inventory could
  bypass the convention down to receipts-only proof) and FORBIDDEN
  under v1 / v2. Existing v1 / v2 inventories validate unchanged.
  Adopters who do not want the self-receipting convention stay on
  `schema_version: 2`.
- **`manifest_version` enum bump** in
  `manifest/deliverable-manifest.schema.yaml` adds `"1.9.5"`. No new
  top-level manifest fields.
- **Verifier extension** in `scripts/verify-lifecycle.sh`: the
  `inv_schema not in (1, 2)` guard widens to include 3; new helpers
  `_load_orchestrator_artifacts` and `_validate_orchestrator_artifact`
  validate each artifact's hash-binding, frontmatter contract
  (`deliverable_id` + `phase` match), defensive
  `counts_toward_strict_p3: false` constant, and re-adjudication
  requirement for judgment-bearing dogfood cases (phase ∈ {D.3, D.6}
  AND author_family overlaps the D.2 / D.5 receipt families). Under
  `--mode provider-limited-fallback` the verifier additionally
  requires the full `(D.3, canonical-consolidator)` +
  `(D.4, fix-author)` + `(D.6, final-approval)` tuple set when
  `orchestrator_artifacts[]` is present. Six new diagnostics, none
  recycled: `orchestrator-artifact-hash-mismatch`,
  `orchestrator-artifact-tuple-missing`,
  `orchestrator-artifact-frontmatter-mismatch`,
  `orchestrator-artifact-re-adjudication-missing`,
  `orchestrator-artifact-strict-p3-claim-rejected`, and
  `orchestrator-artifact-required-under-v3` (added in PR #36 P1
  round-2 closure; fires when `schema_version: 3` and
  `orchestrator_artifacts` is missing / empty / non-list).
- **Eleven fixtures** under
  `examples/v1_9_5-self-receipting-fixtures/` cover all five
  acceptance criteria from the orchestrator prompt, the defensive
  `counts_toward_strict_p3: false` constant, the AC #5 mechanical-
  backing enforcement, and the three PR #36 P1 round-2 closure
  bypass shapes (v3-missing / v3-empty / v3-malformed
  `orchestrator_artifacts`). All eleven run end-to-end in
  `scripts/verify-all.sh` without `--skip-dispatch-verification`
  (new `v1_9_5_self_receipting_fixtures` loop). The `--allow-warn` +
  v3 inventory + legacy v1.5.1 `p3_exception` compat regression guard
  is deferred to v1.9.6 (its strict-P3 path requires
  `verify-family-dispatch.sh`-shaped dispatch files that aren't worth
  building solely for the legacy-compat guard).
- **Templates updated:**
  `templates/07-final-approval-gate.md` (new `G-self-receipt-*`
  prerequisite rows), `templates/08-retrospective.md` (optional
  `self_receipting:` frontmatter + narrative section),
  `templates/15-verifier.md` (self-receipting mode section for D.5),
  `templates/05-review-board-adversarial.md` (companion lesson from
  v1.9.4 retro: pipeline-position-interaction probe family).
- **Doctrine refresh:** `framework.md`, `playbook.md`, `README.md`,
  this CHANGELOG, `ROADMAP.md`, and a v1.9.5 amendment block in
  `docs/specs/v1.8-provider-limited-fallback-spec.md`.

**Strict-P3 is NOT weakened.** Orchestrator artifacts NEVER discharge
a missing receipt tuple and NEVER certify strict-P3 (the defensive
constant is verifier-enforced). The receipts side (B.1 / B.2 / D.2 /
D.5) stays the sole basis for strict-P3 closure. The issue-5
strict-P3 production fixture, all v1.8 fallback fixtures, and all
v1.9.x dispatch-helper fixtures continue to pass unchanged.

**Dogfooding.** v1.9.5 proves the convention via the eleven-fixture
suite; the slice's own D.5 verifier is claude (same family as the
orchestrator's author), so the v1.9.5 manifest itself does NOT carry
a v3 inventory (would trigger the same-family re-adjudication rule
without resolving evidence). Honest cross-family rerun is queued for
v1.9.6 (`re_adjudication_queue` candidate
`ra-v195-claude-self-d5-verifier` documented in
`docs/retros/v1-9-5-framework-slice-self-receipting-retro.md`).

`scripts/verify-family-dispatch.sh` is untouched (G-scope-1 invariant
carried forward from v1.9.1 / v1.9.3 / v1.9.4; reinforced by
v1.9.5's `forbidden_paths`).

**PR #36 round-2 P1 closure (adopter review 2026-05-23).** The
original v1.9.5 design treated `orchestrator_artifacts[]` as
optional even on v3 inventories. An adopter reviewer found that a
v3 inventory could omit / empty / malform the field and still
discharge `review_pending` via the receipts-only path, defeating
the convention's load-bearing claim. Round-2 closes the bypass at
both layers:

- **Schema:** v3 branch of `allOf` now requires
  `orchestrator_artifacts` with `minItems: 1`. Missing, empty, or
  non-list values are rejected by `check-jsonschema`.
- **Verifier:** when `inv_schema == 3`, the verifier enforces
  presence + list-shape + non-empty independently of the schema
  layer, emitting new diagnostic
  `orchestrator-artifact-required-under-v3`. Defense in depth: the
  verifier loads YAML directly without re-running check-jsonschema,
  so a bypass at the schema layer would otherwise slip through.
- **Three regression fixtures** under
  `examples/v1_9_5-self-receipting-fixtures/`
  (`manifest-v195-v3-{missing,empty,malformed}-orchestrator-
  artifacts.yaml`) pin the closure end-to-end in
  `scripts/verify-all.sh` without `--skip-dispatch-verification`.
  Total fixture count bumps from 8 to 11.
- Adopters who do NOT want the self-receipting convention must
  stay on `schema_version: 2`. There is no "v3-shaped but
  convention-opted-out" inventory.

## v1.9.4 — Dispatch-Entry Lookup Helper (closes v1.9.3 D.2 F3-PEER + F2-ADV)

Patch release that lands the v1.9.3 retro's primary v(N+1) recommendation:
a shared `_match_dispatch_entry` helper in `scripts/verify-lifecycle.sh`
that all three dispatch-result entry lookup call sites (strict,
expected-fallback, covering-fallback) delegate to. This closes the two
v1.9.3 D.2 codex should-fix findings that were preserved for v1.9.4:

- **F3-PEER (lookup-order inconsistency).** Pre-v1.9.4, the
  expected-fallback path lookup tier order was
  `exact → family/role-only`, while the covering-fallback path was
  `exact → legacy prefix → family/role-only`. In a multi-entry result
  file an expected fallback receipt could bind to a less-specific entry
  than a covering receipt would. Low-impact for the existing v1.9.x
  fixtures but structurally fragile. v1.9.4 unifies the tier order
  across all three sites via the helper.
- **F2-ADV (extra-entry ordering precedence).** Pre-v1.9.4, when
  multiple `(family, role)` candidates existed in any tier, first-match
  won. The behavior was ordering-dependent — an attacker (or future
  refactor) who placed a duplicate wrong entry before the correct one
  would change verification outcomes. v1.9.4's helper scores each
  candidate by how many of `prompt_sha256` / `artifact_sha256` /
  `artifact_path basename` agree with the receipt side and picks the
  highest-scoring entry. When multiple candidates score zero (none
  hash-match), the helper refuses to choose and the caller emits the
  existing `dispatch-entry-not-found` diagnostic with a
  "multiple entries... none hash-match" message. **No new diagnostic
  names** (v1.9.1 D.2 F5 invariant preserved).

What v1.9.4 carries forward unchanged from v1.9.3:

- All hash-binding semantics (strict + expected + covering loops).
- All v1.9.1 + v1.9.3 fixtures and their expected behaviors.
- `dispatch-{entry-not-found, prompt-hash-mismatch,
  artifact-hash-mismatch, artifact-path-mismatch}` diagnostic vocabulary.
- The G-scope-1 invariant: `scripts/verify-family-dispatch.sh` remains
  untouched (v1.9.4's manifest reinforces this via `forbidden_paths`).

What v1.9.4 adds:

- **Shared helper.** `_match_dispatch_entry(result_entries, *, family,
  role, run_id, accepted_statuses, receipt_prompt_sha=,
  receipt_artifact_sha=, receipt_artifact_path=, allow_legacy_prefix=,
  allow_family_role_fallback=)` lives near the top of the embedded
  Python in `scripts/verify-lifecycle.sh`. Lookup tier order:
  `exact → (optional) legacy_prefix → (optional) family_role`. Status
  filtering happens inside the helper. Hash-tiebreaking within a tier
  prefers the entry whose fields agree with the receipt; ambiguous
  same-tier cases (multiple candidates, none hash-match) return None +
  `ambiguous=True` so the caller emits `dispatch-entry-not-found`. A
  `rejected_status_first` info field preserves the v1.9.3
  status-mismatch diagnostic flavor when status is the dominant cause
  of the miss.
- **Four new fixtures** wired into the `v1_9x_fallback_fixtures` loop
  in `scripts/verify-all.sh` (which runs without
  `--skip-dispatch-verification`):
  (1) `manifest-v18-fallback-lookup-wrong-first-correct-second.yaml`
  (POSITIVE) — D.5 verifier dispatch result has two same-`(family,
  role)` entries; first has wrong hash + wrong path, second matches
  receipt. Pre-v1.9.4 picked first → fired
  `dispatch-artifact-hash-mismatch`; post-v1.9.4 picks second → PASS.
  (2) `manifest-v18-fallback-lookup-no-match-ambiguous.yaml`
  (NEGATIVE) — same shape but neither entry hash-matches the receipt;
  helper refuses to choose; fails with `dispatch-entry-not-found`.
  (3) `manifest-v18-fallback-lookup-covering-wrong-first.yaml`
  (POSITIVE, COVERING) — same shape on the B.1 adversarial slot (a
  different covering receipt); proves the helper's correctness across
  roles + phases and that expected-loop / covering-loop reach the same
  decision under the same data.
  (4) `manifest-v18-fallback-lookup-exact-failed-loose-completed.yaml`
  (NEGATIVE — PR #35 reviewer P1) — D.5 verifier dispatch result
  has the receipt's exact-id entry with `status: failed` plus an
  unrelated `dispatch_id` entry with `status: completed` and matching
  hash. Pre-round-2 helper let the unrelated entry back the receipt
  (provider_limited_fallback_complete on a failed dispatch); post-fix
  the tier-terminal-on-structural-match rule terminates tier 1 and
  the caller emits `dispatch-entry-not-found: entry status='failed'
  not in recognized completion set ...`.

- **Tier-terminal-on-structural-match (PR #35 reviewer P1 closure).**
  `_match_dispatch_entry` now treats any tier with at least one
  structural match (family + role + tier-specific-key) as terminal —
  no fallthrough to looser tiers, even when all structural matches
  in the fired tier are status-rejected. The status filter applies
  inside the fired tier; status-rejected structural matches return
  None with `rejected_status_first` populated, and the caller emits
  the v1.9.3-style `dispatch-entry-not-found: entry status=X not in
  recognized completion set` diagnostic. Strict caller also gains a
  `rejected_status_first` branch for symmetry. No new diagnostic
  names.
- **Schema bump.** `manifest_version` enum widens additively to accept
  `"1.9.4"` stamps. No new schema fields.

What v1.9.4 explicitly defers:

- **Framework-slice self-receipting convention.** The v1.9.3 retro's
  secondary v(N+1) candidate (a convention by which a framework slice
  manifest can carry its own `lifecycle_receipt_inventory_path` and
  the verifier discharges `review_pending` natively). The orchestrator
  prompt's "scope split rule" triggered: the convention needs new
  lifecycle statuses (orchestrator-authored D.3/D.4/D.6 are not in the
  existing strict-P3 receipt model), broad template rewrites (07/08/15),
  and cannot be dogfooded honestly inside one slice (the slice's own
  D.2 codex review + D.5 verifier review must exist before they can be
  receipted — a chicken-and-egg). The continuation prompt lives at
  [docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md](docs/handoffs/2026-05-23-v1-9-5-framework-slice-self-receipting-orchestrator-prompt.md).
- **Issue #26** (review-family chain-depth reporting) and **issue #27**
  (live-doc stale-phrase sweep) remain deferred to v1.10.0 (carried
  from v1.9.3 retro).

Adopters who already pinned v1.9.3 should refresh via
`scripts/install-adopter.sh --from <this-checkout>` to pick up the
unified lookup helper. Bundles that previously passed
`provider-limited-fallback` or `strict-p3` verification remain valid
without changes — the helper preserves every previously-passing case.

## v1.9.3 — Provider-Limited Fallback Verifier Repair & Hash-Binding (Issue #28, supersedes v1.9.1 PR #31)

Patch release that delivers the full repair of the v1.8.0 provider-limited
fallback verification path reported in
[issue #28](https://github.com/ohjonathan/llm-dev-framework/issues/28).
v1.9.1 ([PR #31](https://github.com/ohjonathan/llm-dev-framework/pull/31))
landed the receipt-category routing rule but shipped with two adopter-review
findings that the v1.9.1 D.5 verifier missed; the v1.9.1 D.6 certification
was withdrawn and the PR was converted to draft. v1.9.3 supersedes #31 in
one bundled patch.

What v1.9.3 carries forward from v1.9.1 (unchanged):

- Receipt-category routing rule in `scripts/verify-lifecycle.sh`. Strict-P3
  candidate receipts go through `scripts/verify-family-dispatch.sh
  --require-complete`; provider-limited fallback and operator-judged
  receipts take an in-process fallback provenance check; mechanical stubs
  take no dispatch attestation path.
- Dispatch-method consistency check for fallback receipts. `external-cli →
  no-CLI` transitions without a documented `fallback_reason` fail with
  `fallback-intent-mismatch-no-reason`; unknown dispatch methods fail
  with `fallback-dispatch-method-unrecognized`.
- Five fallback fixtures (1 positive matching the #28 case + 4 negatives)
  under `examples/v1_8-fallback-fixtures/` with per-receipt
  dispatch-intent / dispatch-result pairs.

What v1.9.3 adds (the two PR #31 fixes):

- **P1 — Fallback dispatch hash-binding.** The new fallback branch in
  `scripts/verify-lifecycle.sh` now binds the receipt to the matched
  dispatch-result entry via the same cross-checks the strict branch uses:
  `prompt_sha256`, `output_artifact_sha256`, `output_artifact_path` basename,
  and a recognized completion `status` (`completed`,
  `provider-limited-fallback-complete`, or
  `operator-judged-fallback-complete`). Adopter review 2026-05-23 PR #31
  demonstrated that without this binding, a mutated dispatch result with
  `artifact_sha256: sha256:000…` and a non-existent `artifact_path` still
  certified `provider_limited_fallback_complete`. The fix reuses the
  existing `dispatch-prompt-hash-mismatch` /
  `dispatch-artifact-hash-mismatch` / `dispatch-artifact-path-mismatch` /
  `dispatch-entry-not-found` diagnostics; no new diagnostic names.
- **Mirror in the covering-receipt loop.** The same binding fires for
  covering receipts that discharge missing strict-P3 slots. Gated on
  `not --skip-dispatch-verification` so existing v1.8 fixtures (which
  intentionally use a shared dispatch-result file with divergent
  operator-judged artifact paths under the fixture-only `LLM_DEV_TEST_FIXTURE=1`
  env guard) continue to pass.
- **P2 — `verify-all.sh` coverage.** A new `v1_9x_fallback_fixtures`
  loop in `scripts/verify-all.sh` exercises all v1.9.1 + v1.9.3 fallback
  fixtures end-to-end **without** `--skip-dispatch-verification`. This
  closes the silent regression class that hid P1 in v1.9.1: the v1.9.1
  retro item #1 explicitly named this gap, and v1.9.1 shipped without
  closing it. The v1.9.x loop covers the positive case + all 6 negatives
  (4 v1.9.1 + 2 v1.9.3).
- **Two new negative fixtures** that pin the regression:
  (1) `examples/v1_8-fallback-fixtures/manifest-v18-fallback-dispatch-artifact-mismatch.yaml`
  — the D.5 verifier dispatch result records a wrong `artifact_sha256`
  (`deadbeef…`) and a wrong `artifact_path` while the receipt continues
  to reference the real artifact; pre-v1.9.3 the bundle silently passed,
  v1.9.3 rejects it with both hash and path mismatch diagnostics.
  (2) `examples/v1_8-fallback-fixtures/manifest-v18-fallback-missing-artifact-sha.yaml`
  — the D.5 verifier dispatch result omits `artifact_sha256` entirely
  while the receipt continues to declare `output_artifact_sha256`; the
  v1.9.3 first cut accepted this silently (D.2 codex peer F1 /
  adversarial F1), the D.4 fix flips it to `dispatch-entry-not-found`.
- **No changes to `scripts/verify-family-dispatch.sh`.** The strict CLI
  attestation surface remains unchanged (G-scope-1 invariant carried
  from v1.9.1).

The two deferred v1.9 follow-ups — review-family chain-depth reporting (#26)
and live-doc stale-phrase sweep (#27) — remain deferred for v1.10.0.

Adopters who already pinned v1.9.0 should refresh via
`scripts/install-adopter.sh --from <this-checkout>` to pick up the repaired
fallback verifier. Bundles that previously passed strict-P3 verification
remain valid without changes.

## v1.9.2 — Released 2026-05-23 (PR #29 — model-family restrictions)

Patch release that gives family dispatch automation an explicit
model-restriction mode without weakening automatic fallback selection.

- Added `manifest_version: "1.9.2"` and
  `cli_capability_matrix.<family>.model_restrictions` for exact
  `denied_models[]` / `allowed_models[]` policy.
- `dispatch-family-review.sh` now enforces active model restrictions
  before invoking the provider CLI for both primary `--model` values
  and fallback candidates. `--model auto` is refused under an active
  policy because delegated CLI defaults cannot prove compliance.
- `verify-family-dispatch.sh` re-checks committed dispatch provenance
  and rejects `cli-default-unknown` under active policy.
- Intent-level `model_restrictions` fails closed for unsupported
  policy keys, unknown family keys, and duplicate family keys after
  case-normalization. Case-folded keys such as `Gemini` and provider
  keys such as `claude` match the relevant dispatch family.
- Updated Template 02 and the example manifest to demonstrate
  preferring `gemini-3.5-flash` / `gemini-3.1-flash` while denying
  `gemini-2.5-flash`; fixture coverage also pins non-Gemini policy
  enforcement.
- Added `docs/specs/v1.9.2-model-family-restrictions-spec.md` as the
  owning spec atom for the schema and verifier changes.

## v1.9.0 — Released 2026-05-22 (PR #23, merge `ffd20dd`, Issues #10 + #11 — adopter-retro backlog hardening)

Minor release that addresses the remaining adopter-retro GitHub issues
as one mechanical slice. It builds on v1.7.1 and v1.8.0 rather than
duplicating them.

- Added `manifest_version: "1.9.0"` and optional manifest fields:
  `deliverable_type`, `cross_repo_dependencies[]`, `merge_authority`,
  `historical_receipt_gaps[]`, `required_dispatch_bundles[]`,
  `gate_only_invariants[]`, and `convergence_metrics[]`.
- Added verifiers:
  `scripts/verify-cross-repo-dependencies.sh`,
  `scripts/verify-merge-authority.sh`,
  `scripts/verify-historical-receipt-gaps.sh`,
  `scripts/verify-grep-gates.sh`, and
  `scripts/verify-v1-9-metadata.sh`.
- `verify-cross-repo-dependencies.sh` treats `pr_state: open` as a
  behavior-readiness hold until `waiver_ref` is explicit, matching the
  existing closed-unmerged / superseded / high-risk / type-only halt
  contract.
- Added `scripts/emit-strict-p3-commands.sh` plus
  `scripts/llm-dev strict-p3-commands <manifest>` for canonical final
  verification command generation.
- Added Template 05 fresh attack-surface derivation requirements for
  adversarial reviews.
- Wired the new static verifiers and
  `examples/v1_9_backlog_hardening_fixture.py` into
  `scripts/verify-all.sh`.

## v1.8.0 — Released 2026-05-21 (PR #22, merge `6a1690e`, Issue #10 — provider-limited fallback lifecycle mode)

Minor release that formalizes **provider-limited fallback** as a
first-class non-certified lifecycle outcome alongside strict-P3
certification. Implements the first P0 bullet of Issue #10 (the remaining
#10 bullets — cross-repo dependency probes, merge-authority action
grammar, review-family chain-depth accounting, Phase E live-doc
hygiene, adversarial fresh-surface prompts, closeout-proof deliverable
type, gate-only invariant metadata, convergence metrics — remain open
for later slices). Issue #11 (historical receipt-gap replay, generated
canonical verifier command blocks, self-contradicting grep-gate
linter) is untouched.

Every v1.0.0 – v1.7.1 manifest, dispatch result, lifecycle receipt,
adopter fixture, and committed example continues to validate
unchanged. All new schema fields are optional; the new verifier mode
is opt-in; the legacy v1.5.1 `p3_exception` block (warning-only
fallback) keeps working for adopters who do not need the v1.8.0
surface.

**Workstream A — manifest fallback surface (Issue #10).** New optional
top-level fields on `manifest/deliverable-manifest.schema.yaml`:

- `harness_blocked_families[]` — each entry names family + provider +
  affected_phases + blockage_category + blockage_evidence_path +
  blockage_evidence_sha256 + first_observed + re_adjudication_owner
  (+ optional retry_policy, fallback_route, re_adjudication_ref).
  Blockage categories: `harness_blocked`, `auth_unavailable`,
  `cli_unavailable`, `model_unavailable`, `capacity_exhausted`,
  `sandbox_blocked`, `workspace_incompatible`, `provider_policy`.
- `harness_blocked_providers[]` — same shape, provider-scoped.
- `fallback_evidence_mode` (enum: `strict_p3` | `provider_limited_fallback`
  | `operator_judged` | `mechanical_stub_only`; default `strict_p3`).
- `provider_limited_review_exception` — richer sibling of the v1.5.1
  `p3_exception` block; names scope, strict-P3 roles unsatisfied,
  fallback roles used, evidence_type, an explicit
  `strict_p3_certified: false`, authorization_ref, and caveat_text.
  Mutually exclusive with `p3_exception` on a single manifest
  (schema `allOf` guard).
- `re_adjudication_queue[]` — judgment-bearing fallback artifacts
  queued for rerun when blockage clears. Statuses: `pending`, `ready`,
  `rerun-dispatched`, `superseded`, `accepted-debt`, `closed`.
  Closures require `closure_reason`; superseded items require
  `superseding_evidence_path`.

Cross-mode invariants: a manifest with `fallback_evidence_mode !=
strict_p3` MUST declare `provider_limited_review_exception` AND at
least one `harness_blocked_families[]` or `harness_blocked_providers[]`
entry. Schema enum widens to accept `"1.8.0"` stamps; legacy
manifests at any previous version remain valid.

**Workstream B — receipt categorization (Issue #10).** Lifecycle
receipt inventory `schema_version: 2` adds two optional booleans
(`operator_judged`, `mechanical_stub`) and an optional
`fallback_disclosure` block on non-canonical receipts. Each receipt
belongs to exactly one of four categories: canonical /
provider_limited_fallback / operator_judged / mechanical_stub (XOR
enforced by the verifier). Non-canonical receipts MUST cite
blocked_family_ref + blocked_evidence_path + blocked_evidence_sha256;
operator_judged receipts additionally cite operator_identity,
judgment_scope, and re_adjudication_ref. Pre-v1.8.0 receipts on
`schema_version: 1` inventories validate unchanged.

**Workstream C — `verify-lifecycle.sh --mode provider-limited-fallback`
(Issue #10).** New verifier mode (mutually exclusive with
`--allow-warn`):

- Discharges missing strict-P3 receipts against declared blockage
  entries plus covering fallback / operator-judged receipts.
- Validates the manifest's blockage evidence files exist and their
  sha256s match.
- Validates each non-canonical receipt's fallback_disclosure block
  end-to-end (file existence, hash, blocked_family_ref resolution,
  operator_identity / judgment_scope on operator_judged, queue
  back-reference on judgment-bearing artifacts).
- Emits `provider_limited_fallback_complete` or
  `operator_judged_fallback_complete` on clean discharge.
- Adds five new `--explain-recovery` classes alongside the v1.7.0
  eight: `blocked-family-evidence-missing`, `fallback-receipt-missing`,
  `re-adjudication-missing`, `mechanical-stub-only`,
  `provider-limited-fallback-incomplete`.
- Refuses to certify strict-P3 when `fallback_evidence_mode !=
  strict_p3` (the cross-mode invariant).

**Workstream D — re-adjudication queue tooling (Issue #10).** New
`scripts/verify-re-adjudication.sh` validates queue invariants
(id uniqueness; artifact_under_judgment / superseding_evidence_path
existence; blocked_family_ref resolution to a declared blockage;
status closure rules). Wired into `scripts/verify-all.sh`. New
`scripts/llm-dev re-adjudication list|verify <manifest>` wrapper:
`list` pretty-prints the queue; `verify` delegates to the shell
verifier.

**Workstream E — templates + public docs (Issue #10).** Template 07
(D.6 final-approval gate) now requires exactly one certification
statement chosen from: `strict-P3 certified`, `provider-limited
fallback complete (v1.8.0); strict-P3 NOT certified`, `operator-judged
fallback complete (v1.8.0); strict-P3 NOT certified`, `not complete`.
Template 08 (retrospective) adds fallback_evidence_mode +
harness_blocked_families + re_adjudication_queue_open_items +
upgrade_path rows. `framework.md` § F38 defines the four non-certified
outcomes plus the manifest / receipt / verifier surface.

**Fixtures + regression coverage.** Thirteen v1.8.0 manifest+receipt
pairs under `examples/v1_8-fallback-fixtures/` exercise the verifier
matrix and the four post-PR adopter-adversarial remediation rounds
(fourteen lifecycle-mode invocations, including the strict-P3
rejection case for the passing fixture). Six manifests under
`examples/re-adjudication-fixtures/` exercise queue invariants. All
twenty v1.8.0 fixture invocations are wired into
`scripts/verify-all.sh`; all prior v1.7.x fixtures preserve their
declared exit codes and status strings byte-for-byte.

**Honest-provenance note.** This implementation was carried out as a
single-session orchestrator (claude-opus) using the v1.5.1 fallback
form (`p3_exception` warning-only) for its own lifecycle. Codex was
harness-blocked (FW-DEFICIENCY-001); Gemini was not invoked. The
implementation itself is NOT strict-P3 certified, as recorded in
[manifest/v1.8-provider-limited-fallback.yaml](manifest/v1.8-provider-limited-fallback.yaml)
and the v1.8 retro.

**Post-PR adopter adversarial review (2026-05-21).** Maintainer
review of PR #22 surfaced three soundness gaps that the same-session
self-verifier would not have caught — exactly the failure mode the
honest-provenance note warned about. Remediated as a follow-up
commit on the same PR before merge:

- **P1.1 — Fallback receipts could discharge the wrong blocked family.**
  The discharge cascade indexed covering receipts only by
  `(phase, role)`. A receipt whose `fallback_disclosure.blocked_family_ref`
  named gemini could silently discharge a missing codex slot.
  Fix: covering receipts must name the missing family (or its
  provider) in `blocked_family_ref`; mismatches now surface a new
  `fallback-disclosure-family-mismatch` problem mapped to recovery
  class `fallback-receipt-missing`. Backward-compat: v1 inventories
  without disclosure blocks fall through to the legacy permissive
  path.
- **P1.2 — `harness_blocked_providers[]` hashes were not validated.**
  The family-scoped loop compared declared vs actual sha256, but the
  provider-scoped loop only checked file existence. A bogus
  `blockage_evidence_sha256` on a provider entry passed silently.
  Fix: provider-scoped blockage now satisfies the same hash-bound
  contract as family-scoped (matches the spec atom Trust boundary 2
  language).
- **P2 — `verify-re-adjudication.sh` accepted absolute paths anywhere
  on the filesystem.** Queue items pointing at `/etc/hostname` (or
  any non-committed local file) passed. Fix: path resolution now
  jails to the detected repo root, mirroring the scheme already
  present in `verify-lifecycle.sh`.

Three new regression fixtures pin these behaviors:
`manifest-v18-wrong-family-discharge.yaml`,
`manifest-v18-provider-blockage-bad-sha.yaml`, and
`manifest-re-adj-outside-repo.yaml`. All wired into
`scripts/verify-all.sh`.

**Post-PR adopter adversarial review round 2 (2026-05-21).** A
second pass of maintainer review flagged that two of the round-1
fixes had latent gaps. Both remediated as a further commit on
PR #22 before merge:

- **YAML int-parse bypass on blockage SHA fields.** The previous
  guard used `(value or "").strip()` which short-circuits to empty
  when YAML parses an unquoted all-numeric digest as `int 0`
  (falsy). The `manifest-v18-provider-blockage-bad-sha.yaml`
  fixture had exactly this shape, so it never exercised the
  hash-mismatch path — it was silently skipping validation. Fix:
  new `validate_declared_sha()` helper hard-fails non-string SHA
  values, empty strings, and shape-invalid strings with a precise
  diagnostic ("YAML parsed an unquoted numeric value — quote the
  digest"). Applied to all four blockage / disclosure SHA call
  sites (family + provider blockage entries; receipt-side
  fallback_disclosure on both the main expected loop and the
  supplemental loop).
- **`harness_blocked_providers[]` discharge lookup missed the
  documented `provider: openai` + `affected_families: [codex]`
  shape.** The discharge cascade used `provider_of("codex")` →
  `"codex"`, but provider entries are keyed by the true provider
  ("openai"). Fix: provider lookups now index by literal provider
  stem, vendor equivalence class (`_equivalence_class()`), AND
  every `affected_families[]` entry, so discharge by family name
  finds the openai entry. The receipt-side `blocked_family_ref`
  resolution check (and the supplemental-loop equivalent) also now
  accepts an `affected_families[]` membership match.

Two additional regression fixtures pin the round-2 behaviors:
`manifest-v18-yaml-int-sha-bypass.yaml` (an unquoted all-zero
digest must produce the new YAML-int diagnostic) and
`manifest-v18-provider-scoped-happy.yaml` (the documented
`provider: openai` + `affected_families: [codex]` shape must
discharge missing codex slots cleanly to
`provider_limited_fallback_complete`).

**Post-PR adopter adversarial review round 3 (2026-05-21).** A
third pass flagged that the round-2 provider-equivalence broadening
covered the BLOCKAGE side but not the COVERING-RECEIPT side: a
receipt whose `fallback_disclosure.blocked_family_ref` named the
provider entry's key (e.g. `openai`) would resolve as known but
still fail to discharge a missing codex slot, because
`_covering_for_missing()` only matched literal family or literal
provider stem. Fix: introduce `_valid_refs_for_missing(fam, ph)`
which computes the set of refs that are "valid for fam" — literal
family, provider stem, vendor equivalence class, the `provider:`
key of any covering `harness_blocked_providers[]` entry, and every
`affected_families[]` member of such an entry. The covering-receipt
filter now uses this set, so `blocked_family_ref: openai` and
`blocked_family_ref: codex` are interchangeable when the manifest
declares a `provider: openai` + `affected_families: [codex]`
blockage. One new regression fixture
(`manifest-v18-provider-ref-discharge.yaml`) pins the behavior.

**Post-PR adopter adversarial review round 4 (2026-05-21).** A
fourth pass flagged that `_valid_refs_for_missing()` from round 3
trusted `affected_families[]` entries without checking they belong
to the declared provider. A malformed entry like `provider: openai,
affected_families: [codex, gemini]` would let a receipt with
`blocked_family_ref: gemini` discharge a missing `codex` slot via
sibling-family expansion — even though `gemini` is google, not
openai. Schema language at
`manifest/deliverable-manifest.schema.yaml` describes
`affected_families[]` as families "under this provider", so the
inconsistency was between stated intent and verifier behavior.

Two-layer fix:

1. **Manifest-validation layer.** Every `affected_families[]` entry
   is now checked against the declared `provider`'s vendor
   equivalence class. Mismatches fail closed with a precise
   diagnostic ("entry 'gemini' resolves to provider equivalence
   class 'google', which does not match declared provider 'openai'
   (equivalence class 'openai'). Schema: affected_families[] must
   be families under THIS provider.").
2. **Defense-in-depth layer.** Both `_valid_refs_for_missing()`
   and `blocked_lookup_by_provider_phase` now skip
   `affected_families[]` entries whose vendor equivalence class
   does not match the declared provider's. Even if a malformed
   entry slips past the manifest-validation layer (e.g., legacy
   manifest, adopter pipeline that bypasses schema validation),
   the cross-pollinated discharge cannot succeed.

One new regression fixture pins both layers:
`manifest-v18-cross-pollination.yaml` declares `provider: openai`
+ `affected_families: [codex, gemini]` and ships receipts citing
`blocked_family_ref: gemini` for codex slots. The verifier emits
the manifest-validation diagnostic AND the family-mismatch
diagnostics simultaneously; status is
`provider_limited_fallback_incomplete`.

## v1.7.1 — Draft (PR pending, Issues #10, #11 — adopter path + evidence integrity hardening)

Patch release on top of v1.7.0 that closes five operator-experience
gaps observed in adopter lifecycles, without weakening any existing
strict-P3 invariant. Every v1.0.0 – v1.7.0 manifest, dispatch result,
lifecycle receipt, and committed fixture continues to validate
unchanged; new schema fields are optional; the expanded strict-P3
phase diagnostics are gated on `manifest_version: "1.7.1"` so legacy
fixtures preserve their declared exit codes and stderr match strings.
The implementation itself was carried out as the handoff's allowed
outside-framework direct-implementation override; the slice does NOT
claim strict-P3 certification (see PROVENANCE.md "honest-provenance
note" and `docs/handoffs/2026-05-21-v1.7.1-adopter-path-evidence-integrity-orchestrator-prompt.md`).
Issues #10 and #11 contain broader adopter backlog that this patch
does NOT close — see the per-workstream sections below for the exact
bullet coverage map.

**Workstream A — adopter-root realpath containment (Issue #11).**
New module [`scripts/_lib/adopter_root.py`](scripts/_lib/adopter_root.py)
is the single source of truth for adopter-root + framework-root
resolution and realpath-based path containment. API:
- `resolve_adopter_root(start, override=None)` mirrors the F31/F32
  walk-up at [`scripts/dispatch-family-review.sh:525-551`](scripts/dispatch-family-review.sh#L525-L551)
  exactly (`.llm-dev/config.yaml` → `.git`/`manifests/` → fallback).
- `resolve_framework_root(start)` locates the framework bundle by
  walking up for `framework.md` + `scripts/llm-dev`.
- `assert_path_contained(candidate, adopter_root, framework_root, ...)`
  realpath-resolves both sides, rejects paths outside the adopter
  repo, and — in adopter mode (adopter_root != framework_root) —
  rejects paths under the framework submodule unless
  `allow_framework_owned=True`.
- `ContainmentError.format_diagnostic()` produces the canonical
  6-line operator diagnostic (resolved adopter root, resolved
  framework root if different, offending path as provided, offending
  after realpath, expected containment root, source field/command).
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
defines `v171_containment_check` after `$repo_root` resolution
(around line 565) and calls it on `--artifact-path` (before F19) and
`--result-file` (before F23). Containment failures exit 65 with the
6-line diagnostic; F19/F23's existing rb_lexical checks still apply
afterward. Self-test mode (adopter_root == framework_root) is a
no-op for the framework-submodule branch so every existing
in-framework fixture continues to pass.

**Workstream B — Gemini workspace cwd anchored at adopter root
(Issue #11).** [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
Gemini dispatch branch (around line 1484) now wraps the CLI
invocation in `(cd "$repo_root" && ...)` so Gemini's own workspace
matches the effective workspace of every other family. The codex /
claude / gpt branches are intentionally NOT wrapped (codex passes
prompt via stdin and reads sandbox flags; claude uses `--add-dir`;
gpt routes through codex). The v1.7.0 stdout-only contract and
verdict-shape gating are unchanged.

**Workstream C — receipt-safe artifact hygiene policy (Issue #11).**
[`manifest/deliverable-manifest.schema.yaml`](manifest/deliverable-manifest.schema.yaml)
adds new optional top-level property `hygiene_exemptions[]` whose
items require `{artifact_path, artifact_sha256,
receipt_path_or_item_id, gate_rule, reason,
final_approval_disposition}` and forbid `additionalProperties`.
`artifact_path` rejects glob metacharacters (`*`, `?`) and trailing
slashes (directories); `gate_rule` is a closed enum
(`trailing-whitespace`, `final-newline`, `mixed-eol`); rule
wildcards are not acceptable. New script
[`scripts/verify-hygiene-exemptions.sh`](scripts/verify-hygiene-exemptions.sh)
mechanically enforces the schema plus byte-level + receipt-pinning
invariants: the exemption sha256 must match bytes on disk; the named
receipt must be present in the lifecycle receipt inventory; the
receipt's `output_artifact_path` and `output_artifact_sha256` must
agree with the exemption. Wired into
[`scripts/verify-all.sh`](scripts/verify-all.sh) `checks=( ... )`.

**Workstream D — strict-P3 hard-required phase clarity (Issue #11).**
[`manifest/deliverable-manifest.schema.yaml`](manifest/deliverable-manifest.schema.yaml)
enum gains `"1.7.1"` and a new optional informational field
`strict_p3_required_phases` (must equal `["B.1", "D.2", "D.5"]` when
present). [`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh)
strict-P3 enforcement at line 517-552 is refactored: when
`manifest_version >= "1.7.1"`, three per-phase diagnostics are
emitted (B.1 spec-review, D.2 code-review, D.5 verifier-role) plus
an explicit note that B.3 / D.3 absence is permitted only under
`consolidation_mode: fast-path` and that D.6 final approval is
separate from family-dispatch evidence. For
`manifest_version < "1.7.1"`, the v1.7.0 collapsed message is
preserved exactly so every existing fixture exit code and stderr
match string holds.

**Workstream E — staging & path verification helper (Issue #10
overlap).** New script
[`scripts/verify-staging.sh`](scripts/verify-staging.sh) inspects git
index + working tree state BEFORE commit, with flags:
`--manifest`, `--adopter-root`, `--framework-root`, `--expect`,
`--forbid`, `--forbid-unstaged`, `--summary-untracked`,
`--allow-submodule-untracked`, `--branch-check`, `--max-untracked`.
Default forbid list auto-includes the framework submodule path
when the install layout is `<adopter>/.llm-dev/framework`.
Exposed adopter-side as `scripts/llm-dev verify-staging` (see
`cmd_verify_staging` in [`scripts/llm-dev`](scripts/llm-dev)) and
wired into the `checks=( ... )` array of
[`scripts/verify-all.sh`](scripts/verify-all.sh) via a temp-adopter
fixture loop.

**Fixtures added (all wired into `scripts/verify-all.sh`):**
- `examples/v1_7_1-adopter-root-containment-fixture.py` — eight cases
  covering Workstream A.
- `examples/v1_7_1-gemini-workspace-fixture.py` — eight cases pinning
  the Gemini dispatch branch's `(cd "$repo_root" && ...)` wrap.
- `examples/v1_7_1-required-phase-clarity-fixture.py` — five cases
  covering Workstream D (per-phase named diagnostics + backward compat).
- `examples/v1_7_1-hygiene-exemption-fixture.py` — eight cases covering
  Workstream C (happy + 7 rejection cases).
- `examples/v1_7_1-verify-staging-fixture.sh` — seven cases covering
  Workstream E with a real `git init` adopter tempdir.

**Documentation surface:** README.md, ROADMAP.md, CHANGELOG.md,
framework.md, playbook.md, PROVENANCE.md, tokens.md, manifest schema,
and templates 02 / 07 / 15 all updated to keep behavior + docs in
sync per the handoff "Public Docs to Update" requirement.

**Backward-compatibility statement.** Every v1.0.0 – v1.7.0 manifest,
dispatch result, lifecycle receipt, and committed fixture validates
unchanged. The four `manifest-parallel-*` fixtures, the 10
`manifest-strict-*` / `manifest-*-mismatch` fixtures, and the 19
`lifecycle-claim-*` fixtures all preserve their declared exit codes.
New schema fields are optional. The expanded strict-P3 per-phase
diagnostics are gated on `manifest_version: "1.7.1"`; older manifests
receive the v1.7.0 collapsed message verbatim.

**Issue coverage map.**

| Issue | Item | Status in v1.7.1 |
| --- | --- | --- |
| #11 | Adopter-root anchoring for `.llm-dev/framework` layout | **Complete** (Workstream A) |
| #11 | Output-path realpath containment + 6-line diagnostic | **Complete** (Workstream A) |
| #11 | Gemini workspace rooted at adopter | **Complete** (Workstream B) |
| #11 | Receipt-safe artifact hygiene policy + mechanical gate | **Complete** (Workstream C) |
| #11 | Strict-P3 hard-required phase diagnostics | **Complete** (Workstream D) |
| #11 | Historical receipt-gap replay / disposition workflow | Deferred (handoff out-of-scope) |
| #11 | Generated canonical verifier command blocks | Deferred (handoff out-of-scope) |
| #11 | Self-contradicting grep-gate linter | Deferred (handoff out-of-scope) |
| #10 | Staging + path verifier (overlap with #11 path mistakes) | **Complete** (Workstream E) |
| #10 | Provider-limited fallback lifecycle mode | Deferred (v1.8.0 next slice) |
| #10 | Cross-repo dependency probes | Deferred (handoff out-of-scope) |
| #10 | Merge-authority action grammar | Deferred (handoff out-of-scope) |
| #10 | Full review-family chain-depth reporting | Deferred (handoff out-of-scope) |
| #10 | Adversarial fresh-surface prompt requirement | Deferred (handoff out-of-scope) |
| #10 | Closeout-proof deliverable type | Deferred (handoff out-of-scope) |
| #10 | Gate-only invariant metadata | Deferred (handoff out-of-scope) |
| #10 | Convergence metrics | Deferred (handoff out-of-scope) |

This patch does NOT close issues #10 or #11.

## v1.7.0 — Draft (PR pending, Issues #16, #17, #18 — strict-P3 hardening)

Minor release that hardens four connected strict-P3 failure classes
without weakening provider diversity, hash binding, transcript binding,
author-family exclusion, or any existing wrapper/verifier check. All
schema additions are optional; every v1.0.0–v1.6.2 manifest, dispatch
result, lifecycle receipt, and existing fixture continues to validate
unchanged. No retroactive reopening of downstream adopter PRs.

**F34 — dispatch identity split (Issue #18).**
[`templates/02-phase-dispatch-handoff.md`](templates/02-phase-dispatch-handoff.md)
adds three optional top-level dispatch-intent fields:
`meta_orchestrator_family` (session authoring or selecting dispatch
intent), `deliverable_author_family` / `deliverable_author_families`
(actual author of the artifact under review). `dispatches[].family`
remains the reviewer/verifier family. Legacy `authoring_session_family`
is preserved as a back-compat alias for ≤v1.6.2 intents.
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh)
B8.5 (around line 2312) is rewritten: true self-review is now defined
as reviewer-family overlapping a deliverable-author family, not merely
matching the orchestrator-session proxy. Cross-family dispatches routed
through a substrate (e.g., Claude-authored artifact reviewed by GPT
through Codex) no longer require misleading `self_review: true`
solely because the orchestrator session happens to be GPT-family. True
same-family author/reviewer overlap still fails closed unless
`self_review: true` plus the existing caveat requirements are met.
Diagnostic output names all four identities (reviewer, deliverable
author[ies], meta-orchestrator, legacy proxy).

**F35 — shared strict-P3 verdict-shape predicate (Issues #17, #18).**
New module [`scripts/_lib/verdict_shape.py`](scripts/_lib/verdict_shape.py)
exposes a single function `classify_verdict_shape(text)` returning
`{shape, frontmatter, missing, verdict_vocab, reason}`. A
`verdict_shaped` artifact requires `---`-bounded YAML frontmatter
mapping with `phase`, `role`, `family`, `deliverable_id`, and `status`
∈ {`completed`, `approved`}; at least one ATX heading; a `## Verdict`
section whose first non-blank line is `Approve`, `Request changes`,
`Reject`, or `Concur` (case-insensitive). The predicate is imported
by [`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
(pre-receipt gate, Gemini 429 shape-gating, raw-transcript promotion)
and [`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh)
(recovery classification). Module path is resolved F32-style from the
bash-computed `repo_root`, not `$(pwd)`.

**F36 — raw-transcript promotion + Gemini 429 shape-gating
(Issues #17, #18).**
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh):
- `artifact_status` decision (around line 1656) now consults
  `classify_verdict_shape`; shape-invalid output is recorded as
  `artifact_status: shape_invalid` (new enum value) with the missing
  fields enumerated. `--append-receipt` (around line 2074) refuses to
  append unless the artifact is `completed` AND verdict-shaped.
- Gemini stderr 429 handling (around line 1667) is shape-gated:
  verdict-shaped stdout with a 429 stderr marker records
  `gemini_429_caveat: stderr_throttle_warning` and proceeds. Failure
  is preserved only when stdout is not verdict-shaped.
- New raw-transcript promotion path (after the artifact-status
  decision) inspects the raw transcript when the expected artifact is
  missing or shape-invalid. If the raw transcript is itself
  verdict-shaped, the wrapper atomically writes it to the expected
  artifact path and records provenance fields
  (`artifact_source: raw_transcript_promoted`, `raw_transcript_sha256`,
  `promoted_artifact_sha256`, `recovery_caveat`). Non-verdict raw
  content fails closed with an actionable diagnostic.
- [`templates/02-phase-dispatch-handoff.md`](templates/02-phase-dispatch-handoff.md)
  gains canonical "GPT (Codex) final-message contract" and "Gemini
  stdout contract" subsections so operators learn the verdict-shape
  requirement before a live dispatch fails.

**F37 — parallel sibling-slot dispatch attestation (Issue #16).**
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
accepts two new flags:
- `--dispatch-batch-id <id>`: stable identifier shared by one
  coordinated strict-P3 sibling dispatch wave; written into both
  `dispatch-result.yaml` and (when `--append-receipt`) the receipt.
- `--allow-sequential <reason>`: records
  `sequential_dispatch_caveat: {reason, timestamp}` on the receipt as
  a structured authorization for sequential execution or a one-slot
  retry.
[`manifest/lifecycle-receipt-inventory.schema.yaml`](manifest/lifecycle-receipt-inventory.schema.yaml)
adds optional `dispatch_batch_id` and `sequential_dispatch_caveat`
receipt fields. For `manifest_version: "1.7.0"` strict-P3 verification
only, [`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh)
requires each strict-P3 sibling phase with more than one
engineering-role receipt to satisfy ONE of:
  (a) all receipts share one non-empty `dispatch_batch_id`, OR
  (b) every receipt carries a non-empty `sequential_dispatch_caveat`.
Failure is `parallelism-attestation-missing`. Legacy ≤v1.6.2 manifests
get an informational note at most. Full wrapper-owned `--batch`
fan-out is intentionally deferred; the minimum-honest receipt path
ships in v1.7.0 and full fan-out is a tracked follow-up.

**`--explain-recovery` recovery diagnostics (Issue #17).**
[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh) gains a
diagnostic-only `--explain-recovery` flag (also wired through
[`scripts/llm-dev`](scripts/llm-dev) `verify-lifecycle`). When set,
each strict-P3 failure is classified into one of eight recovery
classes: `missing-receipt`,
`failed-dispatch-raw-verdict-candidate-available`,
`receipt-present-artifact-frontmatter-invalid`,
`stderr-throttle-valid-artifact`, `artifact-summary-stub`,
`true-no-evidence`, `dispatch-attestation-failed`, or
`parallelism-attestation-missing`. Each class prints the exact next
action (re-dispatch, raw promotion path, fix prompt contract, add
sequential caveat, or investigate true missing evidence). The flag
does not mutate artifacts, receipts, or dispatch results.

**Backward compatibility (v1.0.0 → v1.6.2).**
- All schema additions are optional fields with safe defaults.
- `authoring_session_family` proxy retained for legacy intents; B8.5
  hard-fails only when the new explicit author fields are present and
  reviewer-family overlaps the declared author set.
- `artifact_status: shape_invalid` is a new enum value; pre-v1.7.0
  fixtures never emit it.
- v1.7.0 batch attestation is gated on `manifest_version: "1.7.0"`;
  pre-v1.7.0 manifests bypass the check.
- Gemini 429 stderr handling is more permissive (verdict-shaped
  stdout now passes); no previously-passing dispatch starts failing.
- All existing fixtures (`manifest-strict-happy.yaml`,
  `manifest-codex-gpt-same-provider-adversarial.yaml`,
  `r25-self-review-fixture.py`, etc.) continue to validate.

**Regression fixtures (F34–F37 + recovery diagnostics).**
Lifecycle-receipt fixtures (in
[`examples/lifecycle-receipt-fixtures/`](examples/lifecycle-receipt-fixtures/)):
- `manifest-parallel-batch-happy.yaml` (+
  `receipts-parallel-batch-happy.yaml`) — F37 sibling phase with all
  receipts sharing one non-empty `dispatch_batch_id`. Expected exit 0.
- `manifest-parallel-batch-missing.yaml` (+
  `receipts-parallel-batch-missing.yaml`) — F37 sibling phase with
  no batch id and no caveat. Expected exit 1
  (`parallelism-attestation-missing`).
- `manifest-parallel-sequential-caveat.yaml` (+
  `receipts-parallel-sequential-caveat.yaml`) — F37 sibling phase
  with explicit `sequential_dispatch_caveat: {reason, timestamp}` on
  every receipt. Expected exit 0.
Wrapper/predicate Python harnesses in
[`examples/`](examples/):
- `verdict-shape-predicate-fixture.py` (F35) — 14 inputs (happy +
  edge cases including missing frontmatter, missing `## Verdict`,
  unsupported vocabulary, code-fenced artifact, summary stub, prompt
  echo, empty input, bad status, missing role, case-insensitive
  variants, `status: approved`, `concur`, `request changes`) drive
  `scripts/_lib/verdict_shape.py` and assert classifications.
- `f36-wrapper-integration-fixture.py` (F36) — four cases:
  (1) Gemini verdict-shaped stdout + 429 stderr → recoverable
  throttle caveat, completed; (2) Gemini empty stdout + 429 stderr →
  still fails; (3) Codex/GPT summary-stub artifact + verdict-shaped
  raw transcript → wrapper promotion with provenance hashes;
  (4) Codex/GPT summary-stub + non-verdict raw → fail closed, no
  write.
- `r25-self-review-fixture.py` (extended for F34) — case set A2–G2
  exercises the v1.7.0 explicit-identity B8.5 branch (Claude-authored
  + GPT reviewer via codex passes without misleading `self_review:
  true`; true same-family overlap still hard-fails without caveat;
  `meta_orchestrator_family` alone never trips self-review). Legacy
  cases A–G continue to exercise the back-compat `authoring_session_
  family` proxy semantics.
- `explain-recovery-fixture.py` (Issue #17 §E) — four manifests
  driving the classifier (`parallelism-attestation-missing`,
  `receipt-present-artifact-frontmatter-invalid` ×2,
  `dispatch-attestation-failed`) plus a diagnostic-only invariant
  (inventory mtime unchanged) and a happy-path-no-classifications
  invariant.

**Adopter migration.** No action required for v1.0.0–v1.6.2 adopters.
To opt into v1.7.0 hardening, bump `manifest_version: "1.7.0"` and
adopt the new dispatch-intent identity fields; the verifier will emit
named-identity diagnostics on B8.5 and version-gated sibling-slot
attestation enforcement. Operators running coordinated review waves
should pass `--dispatch-batch-id <id>` to each sibling dispatch; for
deliberate sequential execution, pass `--allow-sequential <reason>`.
Recovery investigations should use
`scripts/llm-dev verify-lifecycle --explain-recovery <manifest>`.

## v1.6.2 — Draft (PR pending, Company-OS Issue #53 follow-up)

Patch release for an embedded-Python regression that survived v1.6.1's
F31 fix. Pure correctness repair — no policy change, no weakening of
any containment check, no schema change.

**F32 — adopter-root agreement inside the F19/F23 Python heredocs.**
v1.6.1 fixed the bash side of
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
so `find_adopter_root` / `--adopter-root` correctly anchor at the
adopter for both `<repo>/frameworks/<name>/` and
`<adopter>/.llm-dev/framework/` layouts. But the wrapper also contains
two embedded Python heredocs that canonicalize `--artifact-path` (F19,
around line 952) and `--result-file` (F23, around line 1058). Each
heredoc re-derived `repo_root` LOCALLY with the pre-v1.6.1 condition
`bundle.parent.parent if bundle.parent.name == "frameworks" else bundle`,
which ignored both the new `.llm-dev/framework/` layout AND the
bash-computed `repo_root`. The wrapper thus still resolved
`artifact_root: review-board` under
`<adopter>/.llm-dev/framework/review-board/` and refused the dispatch
with `--artifact-path resolves outside …`. Surfaced during the
Company-OS P2-S1 strict-P3 replay attempt under v1.6.1.

v1.6.2 passes the bash-computed `repo_root` into each heredoc as a
fourth argument and uses it directly — single source of truth between
bash and Python. The Python blocks no longer reference
`bundle.parent.name`; future layouts only need a bash change.

All containment invariants are preserved:
- F19 traversal rejection (`OUTSIDE:…`), absolute-path outside repo
  rejection, and `_invalidated/` component rejection still fire.
- F23 traversal rejection, `_invalidated/` rejection, and the
  `*-dispatch-result.yaml` suffix requirement still fire.
- F26/F27 symlink walk over the configured root still fires before any
  write or resolution.

**Regression fixture (F32).**
- [`examples/embedded-python-adopter-root-fixture.sh`](examples/embedded-python-adopter-root-fixture.sh)
  extracts the REAL F19 and F23 heredoc bodies from
  `scripts/dispatch-family-review.sh` and runs each against synthetic
  on-disk adopter trees. Asserts (1) `.llm-dev/framework/` adopter
  layout resolves under `<adopter>/review-board/`, NOT under the
  framework submodule; (2) self-test `frameworks/<name>/` layout is
  unchanged; (3) traversal, `_invalidated/`, absolute-outside, and
  symlinked-root rejections all still fire under both F19 and F23;
  (4) F23 wrong-suffix rejection still fires. A structural self-test
  in the fixture refuses to run if either heredoc regresses to a
  three-argument shape or to deriving `repo_root` from
  `bundle.parent.name` — the v1.6.1 failure mode would be caught
  loudly at conformance time. Registered in
  [`scripts/verify-all.sh`](scripts/verify-all.sh) alongside the
  v1.6.1 F31 fixtures.

**Company-OS impact.** After v1.6.2 tags, Company-OS PR #52 can bump
`framework_ref: v1.6.2` in `.llm-dev/config.yaml` and replay the P2-S1
strict-P3 dispatches. The embedded Python now agrees with the bash
wrapper that artifacts live at `<adopter>/review-board/` for the
`.llm-dev/framework/` layout. No Company-OS product code changed.

## v1.6.1 — Draft (PR pending, Company-OS Issue #53)

Patch release for two structural defects in v1.6.0's gpt-family
support that were exposed when Company-OS PR #52 attempted its
strict-P3 rebalance under ADR 0007. Pure correctness repair — no
policy change to strict-P3, no weakening of any verifier check, no
schema change.

**F30 — gpt-via-codex stem allowance at B7.**
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh)
B7 enforced `accepted_stem == execution_provider` unconditionally. With
ADR 0007 §4 routing gpt-family dispatches through the Codex CLI
substrate, every honest gpt-via-codex result (execution_provider=`gpt`
+ resolved_executable basename=`codex`) failed B7 even though
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh):`gpt_via_codex_substrate`
already enforced the same invariant at invocation time. The wrapper
and verifier disagreed; committed receipts were unverifiable. v1.6.1
adds a narrow allowance: when ALL of (execution_provider=gpt,
accepted_stem=codex, execution_cli=codex, intent.expected_cli=codex)
hold, the cross-substrate dispatch is accepted at B7. Any other
stem-vs-provider mismatch (missing fields, foreign substrate stems,
dishonest intent) still fails. Strict-P3 model-literal requirement
(`gpt-*` literal, no `auto`), real binary attestation, hash/path
containment, and PROVIDER_EQUIVALENCE cross-provider-adversarial all
remain.

**F31 — adopter-root anchoring agreement.**
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
recognized only the self-test layout `<repo>/frameworks/<name>/`. In
the adopter layout `<adopter>/.llm-dev/framework/` it fell through to
`repo_root=$bundle`, so `artifact_root: review-board` resolved under
the framework submodule (`<adopter>/.llm-dev/framework/review-board/`)
while
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh):`detect_repo_root`
walked upward and correctly anchored at `<adopter>`. v1.6.1 introduces
a shared `find_adopter_root` walk-up rule (`.llm-dev/config.yaml`
PRIMARY, then `.git`, then `manifests/`, cap 8 levels, final fallback
to `bundle.parent.parent` for `frameworks/` or `.llm-dev/` layouts)
implemented identically in both scripts. Both scripts also accept a
new optional `--adopter-root <path>` flag for fixtures and explicit
overrides. Security invariants (F19/F22/F23/F25/F26/F27 symlink +
traversal + `_invalidated/` containment) apply unchanged under the new
root.

**Regression fixtures (F30, F31).**
- [`examples/gpt-via-codex-fixture.py`](examples/gpt-via-codex-fixture.py)
  ports the F30 predicate into Python and asserts the truth table
  across 16 input combinations (native passes, gpt-via-codex happy
  path, missing/wrong execution_cli, dishonest intent expected_cli,
  foreign substrate stems) plus 4 conjunction-completeness checks.
- [`examples/adopter-root-anchoring-fixture.py`](examples/adopter-root-anchoring-fixture.py)
  ports both `find_adopter_root` and `detect_repo_root` into Python and
  asserts wrapper/verifier agreement across self-test layout, adopter
  layout, marker fallbacks (config.yaml/.git/manifests), the
  no-markers final fallback, and `.llm-dev/config.yaml` dominance over
  an ancestor `.git` decoy.
- [`examples/adopter-root-anchoring-bash-fixture.sh`](examples/adopter-root-anchoring-bash-fixture.sh)
  extracts the real `find_adopter_root` shell function from the
  wrapper, sources it, and exercises it on a real tempdir tree
  including the gitlink-style submodule shape (`.git` as a file, not a
  directory) that the bash `[[ -d ]]` check must skip. Catches drift
  the pure-logic port would miss.
- All three fixtures registered in
  [`scripts/verify-all.sh`](scripts/verify-all.sh).

**B8.5 self-review — investigated, not changed.** The P2-S1 evidence
that exposed these defects also showed every gpt dispatch intent
carrying `authoring_session_family: gpt` while the orchestrator
session was Claude. Under current B8.5 semantics this would require
the gpt verdicts to carry `self_review: true` frontmatter. Read (A)
adopter-side encoding bug: `authoring_session_family` should equal the
orchestrator session's family, not the dispatched family — framework
correct, fix at adopter. Read (B) framework ambiguity:
`authoring_session_family` semantics underspecified for cross-family
meta-orchestration through substrate-mediated dispatches; needs a
separate `meta_orchestrator_family` vs `authoring_session_family`
distinction. v1.6.1 takes no policy action; if (B) wins, a separate
v1.7 issue will carry the field-split.

**Company-OS impact.** After v1.6.1 tags, Company-OS PR #52 can bump
`framework_ref: v1.6.1` in `.llm-dev/config.yaml` and replay the P2-S1
strict-P3 rebalance. The same gpt-family dispatches that failed under
v1.6.0 will now write to `<adopter>/review-board/` and verify cleanly
end-to-end. No Company-OS product code changed in v1.6.1.

## v1.6.0 — Draft (PR pending, ADR 0007 §4)

Add the `gpt` review family with honest same-vendor semantics so a
Phase-2 adopter can run a non-Claude high-capability third reviewer
without weakening strict-P3. Decided by Company-OS ADR 0007 (PR #54);
unblocks one of the framework prerequisites for the Company-OS PR #52
strict-P3 rebalance tracked in Issue #53.

**Family allowlist widened.**
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh),
[`scripts/verify-family-dispatch.sh`](scripts/verify-family-dispatch.sh),
[`scripts/cli-probe.sh`](scripts/cli-probe.sh), and
[`scripts/model-availability-probe.sh`](scripts/model-availability-probe.sh)
all accept `gpt`. `--family gpt` requires a literal gpt-* model id;
`--model auto` and non-gpt-* literals are rejected explicitly so a
gpt-family receipt cannot run an o-series codex model. Variant binding
(`--family-as gpt-4o` / `gpt-5` / etc.) is deliberately deferred to
v1.7 — OpenAI's model lifecycle moves fast and a strict-P3-grade
variant allowlist needs its own design pass for model-id stability
and receipt-binding semantics.

**PROVIDER_EQUIVALENCE same-vendor guardrail.** ADR 0007 §4 admits
that `codex` and `gpt` share the OpenAI substrate (codex CLI
authenticates as ChatGPT; v1.6 routes `--family gpt` through `codex
exec --model gpt-*`). The framework MUST NOT count them as cross-
provider adversarial diversity against each other.
[`scripts/verify-lifecycle.sh`](scripts/verify-lifecycle.sh),
[`scripts/verify-p3.sh`](scripts/verify-p3.sh), and
[`scripts/verify-lifecycle-claim.sh`](scripts/verify-lifecycle-claim.sh)
gain a `PROVIDER_EQUIVALENCE` table (codex+gpt → openai;
claude → anthropic; gemini → google) and a `same_provider()` predicate
consulted only inside the cross-provider-adversarial gate. The
literal-stem `provider_of()` is preserved unchanged, so every shipped
v1.0.0-v1.5.1 receipt with `provider: codex` / `claude` / `gemini`
validates byte-identically.

**Real `gpt` dispatch path via codex CLI substrate.**
[`scripts/dispatch-family-review.sh`](scripts/dispatch-family-review.sh)
adds a `gpt)` branch in `invoke_cli_attempt` that runs `codex exec
--dangerously-bypass-approvals-and-sandbox --sandbox workspace-write
--skip-git-repo-check --output-last-message <artifact> --model
<gpt-* literal> <prompt>`. The invocation shape is deliberately
distinguishable from codex-family's modernized invocation (now
`codex exec --dangerously-bypass-approvals-and-sandbox --sandbox
workspace-write --skip-git-repo-check - <stdin>` per PR #13 / merge
`ea7ec35`) by the presence of `--output-last-message --model gpt-*`
and the absence of the stdin `-` sentinel, so a `family: gpt`
receipt cannot silently masquerade as a codex receipt or vice
versa. macOS's `/usr/sbin/gpt` (the GPT-partition tool) is
defensively short-circuited so `command -v gpt` cannot bind to it.
The receipt records `family: gpt` (role identity) and
`execution_cli: codex` (real binary), with the chat-transcript
captured to `transcript_or_log_path` and the agent's final message
to the canonical artifact path.

**Fixtures.**
[`examples/lifecycle-receipt-fixtures/manifest-codex-gpt-same-provider-adversarial.yaml`](examples/lifecycle-receipt-fixtures/manifest-codex-gpt-same-provider-adversarial.yaml)
is the load-bearing regression test for ADR 0007 §4: a manifest that
pairs codex (Phase A spec-author) with gpt (B.1 adversarial) is
rejected with the new `PROVIDER_EQUIVALENCE; ADR 0007 §4`
diagnostic. Pre-v1.6 literal-stem `provider_of()` would have wrongly
accepted this pairing.
[`examples/lifecycle-receipt-fixtures/README-gpt-positive-fixture.md`](examples/lifecycle-receipt-fixtures/README-gpt-positive-fixture.md)
documents the operator runbook for producing a real positive gpt-
family dispatch bundle (no fabrication — the no-fabrication strict-
P3 guardrail forbids synthesizing one).

**Backward compatibility.** All v1.0.0-v1.5.1 manifests, receipts, and
dispatch bundles remain valid unchanged. Existing fixture suite
(`manifest-strict-happy`, `manifest-same-provider-adversarial`,
`manifest-fallback-warning-only`, etc.) passes byte-identically.

**Non-goals (v1.6.0).** Does not replace the deprecated `codex exec
--full-auto` invocation in codex-family dispatch — that landed
separately as PR #13 (merge `ea7ec35`), see the v1.6 codex
modernization entry below. Does not implement `--family-as gpt-*`
variant binding (deferred to v1.7). Does not add `chatgpt` as a
family alias (canonical `gpt` only). Does not certify Company-OS
PR #52 — strict-P3 closure for P2-S1 requires a separate Company-OS
rebalance PR after this lands.

Refs: company-os Issue #53, PR #52, PR #54 / ADR 0007 §4;
llm-dev-framework PR #13 (codex-family `--full-auto` →
modern-flags modernization; merge `ea7ec35`).

## v1.6 line — Codex dispatch modernization (PR #13, merge `ea7ec35`)

Modernize Codex-family dispatch to use the non-deprecated CLI invocation.
Codex CLI 0.130.0 retired `--full-auto`; running it still works but emits
a deprecation warning, and a future Codex release may remove it. The
non-interactive review-dispatch equivalent is the three-flag form
`--dangerously-bypass-approvals-and-sandbox --sandbox workspace-write
--skip-git-repo-check`, which is what gpt-family dispatch (PR #12)
already uses.

**Scope.** Framework dispatch surfaces only; no template, manifest schema,
or verifier-contract changes. Codex-family dispatch result bundles
remain byte-compatible with v1.3-v1.5 receipts in everything except the
`argv_redacted` field (which now records the modern flags).

**Files changed.**

- [scripts/dispatch-family-review.sh](scripts/dispatch-family-review.sh):
  the `case "$family" in codex)` arm of `invoke_cli_attempt()` and the
  matching `argv_redacted` builder both replace `exec --full-auto` with
  `exec --dangerously-bypass-approvals-and-sandbox --sandbox
  workspace-write --skip-git-repo-check`. Stdin prompt delivery (the
  `-` sentinel + `<"$canonical_prompt_abs"` redirect) is unchanged, so
  `stdin_path` / `stdin_sha256` continue to populate and the artifact
  extraction from stdout is unchanged. `--output-last-message` is
  deliberately NOT added for codex-family; the gpt-family arm
  (introduced in PR #12) keeps it because that family is new and has
  no v1.3-v1.5 receipt-compatibility floor.
- [scripts/cli-probe.sh](scripts/cli-probe.sh): the canonical
  invocation string for the codex row becomes the three-flag form, and
  the probe asserts `exec` + `--sandbox` +
  `--dangerously-bypass-approvals-and-sandbox` are present in `codex
  --help` output. `--skip-git-repo-check` is intentionally not in the
  probe set (it has been stable across 0.120-0.130 and adding it would
  add only a false-positive risk).
- [scripts/model-availability-probe.sh](scripts/model-availability-probe.sh):
  the codex same-family fallback probe (`probe_model`) and the
  documenting header comment switch to the three-flag form.
- [scripts/verify-tokens.sh](scripts/verify-tokens.sh): the opt-in
  `--probe-codex-model <MODEL>` preflight switches to the three-flag
  form.
- [tokens.md](tokens.md): the Category 4 `<CLI_CODEX?>` example fill
  becomes the three-flag form; the canonical-flag-drift table (v1.3)
  picks up a new `--full-auto` row labeling it deprecated as of Codex
  CLI 0.130.0 with the non-deprecated replacement.

**Receipt schema invariance.** The dispatch-result JSON shape is
unchanged. `argv_redacted` records the actual argv (now the modern
flags); `stdin_path` / `stdin_sha256` continue to be populated because
prompt delivery still uses the stdin `-` sentinel; `execution_cli` is
still `codex`; `resolved_model` extraction from stderr's
`model: <name>` banner is unchanged. Strict-P3 semantics are not
touched.

**Historical references preserved.** Earlier CHANGELOG entries, scope
proposals, retros, build plans, and `review-board/*` lifecycle
receipts that reference `codex exec --full-auto` (e.g., the
FW-DEFICIENCY-001 standing-condition rationale) are left as-is — those
are time-stamped historical records of what ran at the time, and
rewriting them would falsify provenance.

**Cross-references.**

- llm-dev-framework PR #12 (`codex/framework-gpt-review-family`):
  introduces the gpt review family routed through the codex CLI
  substrate; that PR explicitly noted Codex-family
  `--full-auto` → modern-flags modernization as a separate companion
  follow-up (this PR).
- Company-OS Issue #53 + ADR PR #54 + PR #52: P2-S1 strict-P3
  rebalance gates on codex dispatch being healthy; this PR makes
  framework dispatch ready by removing the deprecated-flag warning.

## v1.5.1 — Released 2026-05-12 (PR #8, merge `012becc`)

Make provider-limited fallback handoffs first-class. v1.5.0 closed
end-to-end under `provider-limited-review-exception (warning-only)`
because the Meta Orchestrator's one-shot implementation-orchestrator
handoff prompt warned against fabricating strict-P3 evidence but did
not specify a continuation path when strict cross-family dispatch was
unavailable. This issue codifies the fallback continuation path so
future deliverables never stop short of Phase E.

**Template doctrine.** Review templates
[`templates/03-review-board-peer.md`](templates/03-review-board-peer.md),
[`templates/04-review-board-alignment.md`](templates/04-review-board-alignment.md),
[`templates/05-review-board-adversarial.md`](templates/05-review-board-adversarial.md),
[`templates/06-meta-consolidator.md`](templates/06-meta-consolidator.md),
and [`templates/15-verifier.md`](templates/15-verifier.md) ship a
canonical "Provider-limited fallback labeling (v1.5.x+)" section with
four optional frontmatter fields (`provider_limited_fallback`,
`strict_p3_gap`, `canonical_p3_evidence`, `fallback_authorization_ref`)
and a top-banner snippet. Template 06 adds
`consolidation_mode: provider_limited_fallback` to its catalog and
mandates a `strict_p3_certified: false` line below the verdict token
under that mode. Template 15 spells out that fallback MAY claim
`direct-run` for in-session checks but MUST NOT upgrade
`static-inspection` evidence into gating evidence. Template 05's
same-provider adversarial strict-P3 halt is preserved unchanged.

**D.6 release-action split.**
[`templates/07-final-approval-gate.md`](templates/07-final-approval-gate.md)
adds a mandatory `## Release-action split (v1.5.x+)` table covering
`git commit`, `git tag`, `git push`, GitHub release, and issue
closure — session-action vs maintainer-deferred. D.6 PASSED means the
lifecycle / session gate passed; it does NOT certify that release
operations happened. Cross-referenced from
[`playbook.md § D.6 Final-approval gate`](playbook.md).

**Provider-limited exception doctrine.**
[`framework.md § P3 / Provider-limited review exception`](framework.md)
adds a "Strict-mode vs warning-only fallback boundary (v1.5.x+
clarification)" sub-section with four explicit bullets: strict mode
rejects same-provider adversarial as strict-P3 evidence (no change);
fallback proceeds only with explicit warning-only labeling; valid
fallback claim wording; invalid fallback claim wording (strict-P3
certified / external-family review complete / provider diversity
satisfied / framework lifecycle complete — all rejected for fallback).
Partial strict dispatch (fewer than 3 dispatchable non-author
families) is fallback by definition.

**Meta Orchestrator one-shot handoff checklist.**
[`templates/24-meta-orchestrator-kickoff.md`](templates/24-meta-orchestrator-kickoff.md)
adds a new § 10.5 Implementation-orchestrator handoff checklist
requiring 9 fields in any one-shot implementation-orchestrator
handoff prompt (deliverable id, user goal, exact artifact list
through Phase E, strict-provider path, provider-limited fallback
path, stop-only path, validation commands,
commit/tag/push/merge/issue-closure policy, final response status
language). [`playbook.md § Meta-orchestrator role`](playbook.md)
adds the paired **O7. One-shot implementation-orchestrator handoff
prompt** to the Standard-outputs catalog.

**Regression coverage.** New
[`scripts/check-meta-orchestrator-handoff.sh`](scripts/check-meta-orchestrator-handoff.sh)
mechanically lints a handoff prompt for the 9 required fields with
substantive content markers. Fixture pair lives at
[`examples/meta-orchestrator-handoff/good-full-checklist.md`](examples/meta-orchestrator-handoff/good-full-checklist.md)
(PASS expectation) and
[`examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md`](examples/meta-orchestrator-handoff/bad-no-fallback-continuation.md)
(FAIL expectation — the v1.5.0 incident shape). Wired into
[`scripts/verify-all.sh`](scripts/verify-all.sh) as a regression loop
with PASS / FAIL / usage-error checks.

**Backward compatibility.** Manifest schema widens the
`manifest_version` enum additively to accept `"1.5.1"` stamps; no new
schema-level enforcement is layered at v1.5.1 (the change is doctrine
+ scripts + a small fixture surface, no new manifest fields).
Existing v1.0.0–v1.5.0 manifests remain valid unchanged. Strict-P3
behavior unchanged — strict-P3 receipt fixtures
(`examples/lifecycle-receipt-fixtures/manifest-strict-happy.yaml`
PASS; `manifest-fallback-as-strict.yaml` REJECTED) continue to behave
the same way. Existing fallback artifacts from v1.5.0
industrialized-adopter-onboarding are NOT retroactively rewritten;
they remain valid historical record.

This change is documentation + script work; no host-product code is
touched.

Fixes [#3](https://github.com/ohjonathan/llm-dev-framework/issues/3).

## v1.5.0 — Released 2026-05-11

Industrialized adopter onboarding. Ships a one-prompt installer
(`scripts/install-adopter.sh`), a repo-local wrapper
(`scripts/llm-dev`) that resolves the framework checkout from
`.llm-dev/config.yaml`, and a managed AGENTS.md activation block so
downstream agents auto-detect and use the framework safely. The
review-board lifecycle (B.1/B.3/D.1/D.2/D.3/D.4/D.5/D.6/E) was
closed under the `provider-limited-review-exception (warning-only)`
recorded in
`docs/retros/industrialized-adopter-onboarding-retro.md` —
strict P3 cross-provider dispatch was not executed; every B.1/D.2/D.5
backing artifact carries `provider_limited_fallback: true` in its
frontmatter and a top-banner caveat. D.4 fix-summary (author work)
and D.6 orchestrator gate (validated by `verify-d6-gate.sh`) are
not fallback. The `v1.5.0` git tag remains a maintainer action.

**Release-line pivot.** v1.5.0 was previously reserved for an
abstract "spinoff/extraction prep" wishlist (boundary audit,
ADOPTERS.md registry, tag convention, subtree-safety). v1.5.0
consumes that slot with the *operational* form of the same goal:
making the framework usable from outside its host repo by adding
canonical adopter-side public interfaces. The remaining wishlist
items (ADOPTERS.md registry, subtree-safety) are deferred to v1.5.x
or v1.6 and are NOT carried by this release.

**New public interfaces (load-bearing; do not rename without a
major bump).**

- `.llm-dev/config.yaml` — adopter-side framework config (relative
  paths only; no maintainer-machine absolutes). Required keys:
  `framework_path`. Optional: `framework_repo_url`, `framework_ref`,
  `manifest_dir`. Documented in `examples/llm-dev-config.example.yaml`.
- `.llm-dev/framework` — default adopter-side framework checkout.
  Default install mode: git submodule pinned to a release ref.
  Plain checkout supported via `--from <local-path>` for offline /
  fixture installs.
- `scripts/llm-dev` — adopter-side wrapper. Commands:
  `doctor`, `new <deliverable-id>`, `verify <manifest-path>`,
  `update --to latest|vX.Y.Z|<ref>`, `agents install`. Resolves the
  framework path from `.llm-dev/config.yaml`; never hard-codes an
  absolute framework path.
- AGENTS.md managed block markers:
  `<!-- llm-dev-framework:start -->` and
  `<!-- llm-dev-framework:end -->`. Block content overwritten on
  every `agents install`; surrounding user-custom content preserved.

**Agent activation rule (canonical, doctrinal).**

- If `.llm-dev/config.yaml` exists in a repo, an agent should
  activate the framework (run `scripts/llm-dev doctor` then use the
  wrapper) before planning implementation work.
- If absent, an agent should activate the framework only when the
  user explicitly asks for `llm-dev-framework`, `/llm-dev`, or
  framework installation.
- Agents must never hard-code an absolute framework path; the path
  is resolved from `.llm-dev/config.yaml`.

**Bundle additions.**

- `scripts/install-adopter.sh` — adopter installer (NEW; normative).
- `scripts/llm-dev` — repo-local wrapper (NEW; normative; copied
  verbatim into adopter repos by the installer).
- `examples/llm-dev-config.example.yaml` — documented `.llm-dev/config.yaml`
  example (NEW; normative).
- `examples/install-adopter-fixture.sh` — bundle-regression fixture
  for the installer + wrapper (NEW; normative; wired into
  `scripts/verify-all.sh`).
- `manifest/industrialized-adopter-onboarding.yaml` — manifest for
  this deliverable; stamped `manifest_version: "1.5.0"`.
- `docs/specs/industrialized-adopter-onboarding-spec.md` — Phase A
  spec (12 sections per Template 12).
- `docs/trackers/industrialized-adopter-onboarding.md` — Phase 0
  tracker.
- `docs/logs/2026-05-10-industrialized-adopter-onboarding-status.md`
  — honest status archive (records review-board phases pending
  dispatch).

**Manifest schema.** `manifest_version` enum widened to include
`"1.5.0"`. Adopters opting into the industrialized adopter surface
may stamp `manifest_version: "1.5.0"`; existing v1.0.0–v1.4.2
manifests remain valid unchanged. No new schema-level enforcement
is layered at v1.5.0 — the surface is doctrine + scripts.

**README.** Banner bumped to v1.5.0. New top-level "One-prompt
install" section above the existing v1.2 manual onboarding flow.
The v1.2 flow remains documented as the manual fallback path.

**Lifecycle backing (load-bearing honest record).** Phase A spec
is at `docs/specs/industrialized-adopter-onboarding-spec.md`.
Phase 0 manifest is at
`manifest/industrialized-adopter-onboarding.yaml`. Phase C
implementation = the new bundle additions above. Mechanical
verification: `bash scripts/verify-all.sh` passes (includes the
installer fixture); `bash scripts/verify-adopter.sh
manifest/industrialized-adopter-onboarding.yaml` passes (4/4);
shellcheck clean over all bundle scripts including
the extensionless `scripts/llm-dev` wrapper; no host-project
strings under `verify-portability.sh`; `verify-d6-gate.sh`
returns exit 0 against the final-approval gate (20 rows, all
PASSED). Phase B.1, B.3, D.1, D.2, D.3, D.5 backing artifacts
were authored under the
`provider-limited-review-exception (warning-only)` declared in
the retro at
`docs/retros/industrialized-adopter-onboarding-retro.md`. Strict
P3 cross-provider dispatch was NOT executed for this lifecycle;
the fallback caveat is preserved end-to-end. D.4 (author work)
and D.6 (orchestrator gate) are NOT fallback. The `v1.5.0` git
tag remains a maintainer action — this entry's `Released
2026-05-11` date marks the lifecycle close-out date; the actual
tag is cut by the maintainer post-staging.

**Out of scope.** No template changes (templates/ untouched). No
breaking changes to existing schema fields, scripts, or doctrine.
No ADOPTERS.md registry. No subtree-safety scaffolding. No
removal or rename of any existing role, principle, or template. No
v1.5.0 tag creation in this commit.

## v1.4.2 — Released 2026-04-29

Meta Orchestrator pilot role on the v1.4.x patch line. Additive
framework-native role for cross-deliverable continuity work. Doctrine
+ playbook + Template 24 only; no FSM build, no Johnny-OS Phase 4/5,
no Ontos changes, no removal or rename of any existing role,
principle, or template. **`v1.5.0` stays reserved for the spinoff /
extraction prep cut** tracked in `project_v1_5_spinoff_prep` (boundary
audit, README, LICENSE+CONTRIBUTING, ADOPTERS.md, tag convention,
subtree-safety, extraction execution); v1.4.2 deliberately ships
additive doctrine on the patch line so the v1.5.0 slot stays clean
for that extraction.

**Meta Orchestrator role.** `framework.md § Roles` gains a new row
defining the Meta Orchestrator's positive scope (cross-deliverable
continuity, release-line custody, scope-lock recovery, stale-
assumption audits, halt-resume escalation hand-off) and its
negative constraint (does not replace the Orchestrator, override
lifecycle gates, author per-phase product implementation, merge
`llm-dev` and FSM into one system, or extend authority beyond the
active invocation-trigger scope). Authority is framework-native by
role within invocation-trigger scope, with seven explicit stop
conditions (S1–S7) and a normative scope-lock manifest forbidden-
paths constraint (F-1..F-4) enforced at manifest commit time.

**Playbook section.** `playbook.md` gains a new section
"Meta-orchestrator role — framework continuity" between the
Mode-label-discipline and Review-board sections. The section
documents the five invocation triggers (T1–T5), six non-triggers
(N1–N6), six standard outputs (O1–O6), seven stop conditions
(S1–S7), the Q1/Q2/Q3 decision procedure, the Template 24 mandate,
the resumption / cleanup / stale-assumption entrypoint, and the
authority limits.

**Template 24.** New `templates/24-meta-orchestrator-kickoff.md`
follows the existing template house style (Templates 02, 08, 16):
YAML frontmatter, opening prose, BEGIN/END block, 12 mandatory
sections (Charter with self-check, Invocation trigger, Spanning
deliverables, Scope-lock manifest, Authority block, Decision
procedure, Expected outputs, Stop conditions, Composition with
Templates 00/02/11, Halt catalog, Final report schema, Lifecycle
backing artifacts), version footer.

**Tokens glossary.** `tokens.md` gains Category 14 with eight new
Template 24 tokens (`<META_CYCLE_ID>`, `<INVOCATION_TRIGGER>`,
`<SPANNING_DELIVERABLES[]>`, `<EXPECTED_OUTPUTS[]>`,
`<SCOPE_LOCK_PATHS[]>`, `<PRIOR_HALT_STATE_REF?>`,
`<RELEASE_LINE_DECISION?>`, `<PROPOSED_RESUMPTION_PROMPT?>`).
Additive only.

**Manifest schema.** `manifest_version` enum widened to include
`"1.4.2"`. Adopters opting into the Meta Orchestrator pilot may
stamp `manifest_version: "1.4.2"`; existing v1.0.0–v1.4.1 manifests
remain valid unchanged. `"1.5.0"` is **not** added in this release.

**Public release surfaces.** README banner bumped to v1.4.2 with
explicit Meta Orchestrator + Template 24 mention. ROADMAP gains a
v1.4.2 entry plus an explicit v1.4.2-vs-v1.5.0 split reaffirmation
to guard against future drift where additive features accidentally
consume the v1.5.0 slot. PROVENANCE updated for the v1.4.2 release
line and Template 24 enumeration.

**Out of scope (reaffirmed).** No FSM build; no FSM repository; no
`llm-dev`/FSM RPC, API, schema, or wire format. No Johnny-OS Phase 4
implementation; no Phase 5 implementation. No Ontos source changes.
No new verifier scripts (mechanical-presence verifier for Template 24
is a known limit, recorded as O-I 1 in the Phase A spec; strong
candidate for the next v1.4.x patch). No bumping framework bundle
version to `v1.5.0`.

**Lifecycle backing.** Phase A spec at
`docs/meta-orchestrator-role-spec-v1.0.md` (revision r2 with
r2-polish post-review tightenings); B.1 r1 + r2 family review
verdicts (claude-sonnet peer + codex alignment + gemini adversarial)
preserved; B.3 canonical verdict at
`review-board/meta-orchestrator-role-B.3-verdict.md` (Approve);
phase D + E artifacts produced inline with the merge.

## v1.4.1 — Released 2026-04-28 (PR #69)

Patch-line closeout for post-`v1.4.0` framework maintenance. This
release packages the `v1.4.0` release baseline,
framework-integrity-remediation, PR #68 Gemini wrapper maintenance, and
the closeout artifacts from PR #69. No Johnny-OS product work is
reopened, no `v1.5` scope is started, and no new framework
implementation code is introduced by the closeout itself.

**Framework-integrity-remediation.** Merged at `f3f9265`; D.6 r2 gate
PASSED at
`review-board/framework-integrity-remediation-D.6-r2-orchestrator-gate.md`.
Ships the `v1.4.1+` canonical lifecycle mode-label doctrine, P18
lifecycle-backing integrity, Template 08/09 backing-artifact requirements,
`scripts/verify-lifecycle-claim.sh`, lifecycle-claim regression fixtures,
and the additive `"1.4.1"` `manifest_version` enum entry.

**Gemini wrapper maintenance / PR #68.** Hardened at `8cdc298` with
Ontos sync at `6ab9334`; final approval at
`docs/.project-internal/reviews/gemini-wrapper-maintenance-final-approval.md`;
merge archive at
`docs/logs/2026-04-27_gemini-wrapper-maintenance-merge-archive.md`; Phase E
retro restored at `docs/retros/gemini-wrapper-maintenance-retro.md`.
The maintenance cycle strengthens Gemini headless dispatch handling,
stdout-canonical artifact provenance, recovered-vs-failed 429
classification, advisory-only supersession verification, role/lens
matching, same-family fallback provenance, prompt-label hygiene, and
clean-boundary continuation guidance.

**Public release-surface closeout.** README, CHANGELOG, ROADMAP, and
PROVENANCE now agree on `v1.4.1` as the patch-line closeout. The Gemini
maintenance proposal/tracker status surfaces are closed, and
framework-integrity build/review artifacts are classified as
non-normative provenance rather than adopter contract files.

## v1.4.0 — Released 2026-04-23 (PR #65, merge `5d76e0f`)

First v1.x release whose evidence base is a **single consolidated
Phase-2 aggregate retro** (`docs/retros/phase-2-build-retro.md`,
merge `e97873c`, post-sync `9610fc8`) rather than a multi-source
cross-project merge. The aggregate retro pre-ran the evidence-
weight merge across four deliverable retros (D8 / D9 / D10 / D11 /
D12) + one cross-deliverable retro; the v1.4 build plan
operationalized its §5 / §6 / §10 classifications verbatim without
re-deriving evidence weights. Full 3-family review board (Claude +
Codex + Gemini) per minor-release policy.

**Non-goals held.** No breaking schema changes, no schema renames,
no token removals. New schema fields are additive + optional —
v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 / v1.3.0 manifest contracts
preserved. The bundled example manifests stay at
`manifest_version: "1.0.0"` / `"1.1.0"` but gained v1.4
demonstration entries (`watch_item:`, `advisory_sidecars:`,
`scope.composition_targets:`). v1.0.0 walkthrough byte-unchanged.

> **⚠️ Declarative-only v1.4 schema fields.** v1.4 lands three
> new top-level / scope-level manifest fields. Mechanical
> enforcement coverage differs per field:
>
> | Field | Mechanical consumer | Status |
> |---|---|---|
> | `watch_item` | `scripts/verify-watch-item.sh` (Phase 6) | **Fully mechanical in v1.4** — Template 06 `## Watch-item re-attestation` presence + per-lens CLEAN/BREACHED enforcement on B.1 / B.3 / D.2 / D.3 / D.4 / D.5 artifacts |
> | `advisory_sidecars[]` | `scripts/verify-advisory-stress-test.sh` (Phase 6, Parts A + B) | **Fully mechanical in v1.4** — Template 06 `## 5. Advisory stress-test section` canonical 4-column header + non-cardinality structural collision assertion |
> | `scope.composition_targets[]` | none | **Declarative only in v1.4** — `verify-artifact-paths.sh` does NOT yet honor composition-target semantics as an "outside owned_paths" exemption at review-artifact path resolution time; mechanical consumer is v1.4.1 scope |
> | Template 20 `injection_readiness.orchestrator_verified_*` | none | **Declarative only in v1.4** — self-certified orchestrator attestations; mechanical cross-check against on-disk state is v1.4.1 scope (**SC-1.4.1-01**, see Known limits below) |
> | Template 15 `clarification_artifacts[].injection_ready:` | none | **Declarative only in v1.4** — enforcement lives in v1.4.1 disjoint-review verification |
>
> Adopters who opt into Template 20 / Template 23 / Template 15
> chain in v1.4 MUST understand the declarative window exists and
> plan their own process-discipline check (e.g., human reviewer of
> the `disjoint_review` artifact body + orchestrator-attested
> boolean re-verification) until v1.4.1 lands the mechanical
> consumer.

**Known limits + v1.4.1 closure commitments.** Three v1.4 known
limits carry committed or candidate v1.4.1 closure paths, each
sourced from the Phase 3 escalation-cluster mini-board
(`review-board/v1.4-phase-3-checkpoint/`) and recorded at
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md`:

| ID | Known limit | v1.4.1 closure path |
|---|---|---|
| **SC-1.4.1-01** | MB-R3-02 — D.3.1 injection-readiness declarative-only in v1.4 (exploitable by hollow Template 23 artifact + self-certified orchestrator booleans) | **Committed**: extend `verify-p3.sh` with 5-step cross-check (existence + frontmatter + body structural + family-distinctness + orchestrator-attestation reconciliation); ~80–120 lines Python + 3–4 fixtures |
| **SC-1.4.1-02** | SF-R3-02 — Template 22 privacy-signal residuals (mutable-state returns; private-by-convention modules lacking privacy keywords; silence-defaults-to-public) | **Candidate** — manifest-level `upstream_private_symbols[]` + `upstream_mutable_state_returns[]` declaration; may defer to v1.5 |
| **SC-1.4.1-03** | M1-GATE-ENFORCEMENT — advisory-sidecar four-OR entry gate declarative-only in framework.md P16 | **Candidate** — schema `advisory_sidecars[].justification` enum + cross-check against deliverable attributes; may defer to v1.5 |
| **SC-1.4.1-04** | Watch-item mechanical regex is structurally weak — passes `## Watch-item re-attestation` section with only a bare `CLEAN` token in prose, skipping Template 06's per-lens table + invariant enumeration. Cross-lens convergence at Phase 7 release board (Gemini adversarial GEMINI-ADV-B01 + Claude peer CLAUDE-PEER-SF-2). | **Committed**: tighten `verify-watch-item.sh` to require `\| Lens \| Status \|` table header + row count ≥ model_assignments family count |
| **SC-1.4.1-05** | M5 fallback-chain lacks provider-namespace validation on `candidate_model`. Orchestrator can declare cross-provider model in `fallback_models[]` for a family dispatch; 429-retry loop passes it to same-family CLI. Cross-lens convergence (Gemini adversarial GEMINI-ADV-B03 + Claude peer CLAUDE-PEER-SF-4). | **Committed**: per-family model-prefix allowlist (claude → claude-\* / opus / sonnet / haiku; codex → gpt-\* / o3\* / codex-\*; gemini → gemini-\*) with wrapper rejection at fallback-retry time |
| **SC-1.4.1-06** | Wrapper F21 cap-scan + reviewer-prompt backtick convention — the F21/F24 word-boundary label scan strips backtick-fenced code spans (R-17) but flags bare prose mentions of `direct-run` / `orchestrator-preflight` / `static-inspection`. Templates 03/04/05/06 authoring contracts do not explicitly require backtick-fenced label literals in recommendation phrasing, so conscientious authors trip false-positive cap violations. Surfaced at Phase 7 release-board r1 Gemini dispatch (status=failed + evidence_cap_violations=1; quarantined at `review-board/_invalidated/v1.4.0-review-gemini-adversarial-cap-violation-r1.*`). | **Candidate**: update Templates 03/04/05/06 to require backtick-fenced evidence-class literals in body prose + optional `verify-reviewer-prompt-hygiene.sh` |
| **SC-1.4.1-07** | PROVENANCE.md bundle self-containment automation — v1.4.0 extended the normative list to include `docs/atom/*.md` + non-normative table to include v1.3.0-* / v1.4-* trails (CLAUDE-PEER-B2 + -M1 closure), but ongoing enforcement that normative files do NOT cite paths outside the bundle remains manual. | **Candidate**: extend `verify-portability.sh` with a path-leakage check (grep normative files for `../docs/` or repo-absolute prefixes); v1.4.1 or v1.5 |
| **SC-1.4.1-08** | `scope.composition_targets[]` mechanical consumer — build plan §2.3 scoped `verify-artifact-paths.sh` to honor composition-target semantics at v1.4 Phase 2, but v1.4 ships declarative-only (CODEX-ALIGN-SF1). Reconciliation: the mechanical consumer was narrowed from v1.4 to v1.4.1 scope at implementation time; the declarative surface v1.4 ships is the foundation for v1.4.1 mechanical enforcement. | **Committed**: extend `verify-artifact-paths.sh` to accept composition-target paths as a valid scope-extension (no "outside owned_paths" FAIL when the path appears in another deliverable's `allowed_paths` AND is cited in this manifest's `composition_targets`) |

**Must-ship shipped (10 items — aggregate retro §5 cross-deliverable convergences).**

| Item | Summary | Files |
|------|---------|-------|
| 1.1 (M8) | `scripts/dispatch-family-review.sh` gains `--artifact-root <path>` flag + intent `artifact_root:` field; wrapper honors the configured root for attestation artifact paths, `.prompts/`, `.raw/`. 1.1-fix follow-up closes containment-escape (`../outside` resolving outside repo) with repo-containment assertion using `.resolve()`. Closes the Phase-0 baseline `verify-family-dispatch.sh` FAIL on `d8-runtime-state-dispatch-intent.yaml`. Unlocks attestation-preserving deliverable reviews under `docs/.project-internal/reviews/` while preserving default framework-internal `review-board/` root. | `scripts/dispatch-family-review.sh`, `scripts/verify-family-dispatch.sh`, `scripts/verify-all.sh`, `templates/02-phase-dispatch-handoff.md`, `playbook.md`, `review-board/d8-runtime-state-dispatch-intent.yaml`, `examples/m8-artifact-root-fixture.py` |
| 1.2 (M5) | Gemini 429 fallback-chain automation. Wrapper detects 429 via anchored regex (case-insensitive, digit-adjacency-safe), retries through declared `fallback_models[]` chain bounded at 2 attempts (3 total), records `model_used` / `fallback_reason` / `fallback_attempts[]` provenance in dispatch-result.yaml. Chain exhaustion escalates non-zero with stderr tail preserved. | `scripts/dispatch-family-review.sh`, `scripts/verify-all.sh`, `templates/02-phase-dispatch-handoff.md`, `examples/m5-fallback-chain-fixture.py` |
| 2.1 (M9 core 1) | Schema `watch_item: "<str>"` top-level optional field. Free-text NORMATIVE invariant the deliverable's review chain must re-attest at every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 artifact. BREACHED is blocker-grade regardless of lens; only user may authorize watch-item change (retro §9 guard-rail #10). Motivated by D11 ~47-attestation baseline + D12 early-warning validation. | `manifest/deliverable-manifest.schema.yaml`, `manifest/example-manifest.yaml` |
| 2.2 (M9 core 2) | Schema `advisory_sidecars: [{family, role, entry_criteria, evidence_cap}]` top-level optional array. Escalation-only advisory-adversarial lens declarations. NOT counted in P3 family cardinality math; NOT in D.6 prerequisites (retro §9 guard-rail #16). Motivated by four-deliverable Phase 2 convergence (D9 + D10 + D11 + D12). | `manifest/deliverable-manifest.schema.yaml`, `manifest/example-manifest.yaml` |
| 2.3 (M9 core 3) | Schema `scope.composition_targets: [{path, rationale, shares_with_deliverable_id}]` array distinct from `scope.allowed_paths`. Names paths the deliverable composes narrowly without owning (read-through narrow citations). Downstream-compose branch of the three-class D8-publication-gap taxonomy (retro §5 M4). Motivated by D11 A-r6 sanctioned direct-SQL precedent + D9 scope-refine + D12 D8.1 mini-escalation. | `manifest/deliverable-manifest.schema.yaml`, `manifest/example-manifest.yaml` |
| 3.1 (M3) | Template 06 `## Watch-item re-attestation` mandatory section with CLEAN/BREACHED per lens + sub-bullet invariant enumeration. D.6 gate table `\| Watch item \| Status \|` row + G-cardinality-N grep verification. framework.md P15 principle: watch-item BREACHED is blocker-grade regardless of lens; orchestrator MAY NOT override. | `templates/06-meta-consolidator.md`, `framework.md`, `templates/07-final-approval-gate.md` |
| 3.2 (M2) | `playbook.md § D.5` adds sub-phase `D.3.1 scope-refinement` with decision tree at halt-trigger-#8 fire (spec ambiguity → D.3.1; real defect → D.4 re-round). New `templates/20-d31-scope-refinement.md` + `templates/23-d31-review.md` disjoint-lens reviewer prompt. Template 15 `clarification_artifacts[]` frontmatter field. Explicit non-fix clause: "D.3.1 MUST NOT be used as orchestrator override of legitimate D.5 findings." | `playbook.md`, `templates/20-d31-scope-refinement.md`, `templates/23-d31-review.md`, `templates/15-verifier.md` |
| 3.3 (M4) | Three-class D8-publication-gap taxonomy in `playbook.md § A`. Three-branch decision tree: (a) scope-refine via D.3.1 (from 3.2); (b) downstream-compose (new `templates/21-downstream-compose-rationale.md`); (c) D8.1 mini-escalation (new `templates/22-dn1-mini-escalation.md`). Selection rule: prefer (b) over (c) where both satisfy; prefer (a) only when spec wording is the source of disagreement. | `playbook.md`, `templates/21-downstream-compose-rationale.md`, `templates/22-dn1-mini-escalation.md` |
| 3.4 (M1 + S5 paired) | Template 06 `## 5. Advisory stress-test section` with frozen 4-column shape: `advisory signal / consolidated disposition / new formal major? / non-preservation rationale`. framework.md P16 principle: `role: adversarial-advisory` catalog entry with four-OR entry-criteria gate (foundation_tier OR seam_heavy OR b_chain_expected >= 5 OR formal_adversarial_static_capped), family rule (NOT author; NOT formal adversarial; MAY overlap peer/alignment as separate worker session), non-gating cardinality rule. | `templates/06-meta-consolidator.md`, `framework.md` |
| 4.1 (M6) | Direct-read discipline. Template 01 Phase-A preflight: for every referenced downstream artifact (schema column, ops-file path, repository method, substrate limit), record file:line citation before edit. Applies to A-author AND orchestrator inline edits. Playbook § Phase A — Direct-read discipline rule with canonical `cites:` block shape. Addresses D9 + D10 + D11 + D8 cross-deliverable high-cost friction (D10 alone lost 3 A-rounds). | `templates/01-worker-session-contract.md`, `playbook.md` |
| 4.2 (M7) | Phase C anchors-at-first-commit standard. Playbook § Phase C — Anchors-at-first-commit section: all spec §18 anchors MUST land on the initial C-close commit. Template 13 anchor-coverage gate on C-close checklist. D.6 pre-gate friction metric (not blocker): anchor-coverage at C-close vs §18 intent. Addresses D8 (38 → 831 tests over 6 D.4 iterations) + D9 + D10 hidden `/history` branch. | `templates/13-implementation-author.md`, `playbook.md` |
| 4.3 (M10) | Two-phase commit pattern codified as framework.md P17 architecture principle + new atom doc `docs/atom/two-phase-commit-lifecycle-pattern.md` citing D12 `DefaultApprovalService` as reference implementation + D11 sentinel-ULID variant. Template 01 Phase-A M10 obligation: A-author of any D8-mutating service MUST cite the atom doc as baseline or document variance explicitly. | `docs/atom/two-phase-commit-lifecycle-pattern.md`, `framework.md`, `templates/01-worker-session-contract.md` |

**Should-ship shipped (4 items).**

| Item | Summary |
|------|---------|
| 5.1 (S4) | Template 14 fix-author report 5-section freeze: (1) per-ID closure table; (2) test-anchor additions; (3) watch-item re-attestation (references M3); (4) scope attestation; (5) regression count. Backward-compat: v1.3 section shape preserved. |
| 5.2 (S5) | Template 06 advisory stress-test column freeze (paired with M1 Phase 3.4 commit). Column set locked: `advisory signal / consolidated disposition / new formal major? / non-preservation rationale`. Phase 5 records formal freeze + framework.md P16 cross-reference. |
| 5.3 (S8) | Phase A anchor-to-file mapping frozen at B.3 Approve. Playbook § Phase A — Anchor-to-file stability section. New opt-in top-level manifest field `anchor_parity_strict: true` (default false) enables `verify-p3.sh` heuristic that extracts anchor-identifier sets from spec §11 + §18 table rows + asserts set-equality. Addresses D8 Rec #6 renamed-anchor friction pattern. |
| 5.4 (S13) | Token catalog extensions: three new optional tokens `<VENV_BIN?>`, `<SUBAGENT_MODEL_PRODUCT?>`, `<SUBAGENT_SESSION_ISOLATION?>` under Category 4 Tooling, cross-listed as orchestrator-only. `<TEST_COMMAND>` example fill extended with `${VENV_BIN}/python -m pytest` canonical form. Optional `<CLI_FAMILY?>` generic deferred per plan (v1.3 explicit enumeration already works). |

**Verify gates shipped (3 items — retro §9 guard-rail mechanical closures).**

| Item | Summary |
|------|---------|
| 6.1 | `scripts/verify-watch-item.sh` — when manifest declares `watch_item:`, every B.1 / B.3 / D.2 / D.3 / D.4 / D.5 review artifact under the dispatch-result `expected_artifact` paths must contain `## Watch-item re-attestation` section with CLEAN/BREACHED per lens. Wired into `verify-all.sh`. Closes retro §9 guard-rail #10 + §5 M3 mechanical-closure target. |
| 6.2 | `scripts/verify-self-review-caveat.sh` — when manifest's `self_review_caveats[]` is non-empty, review artifacts under the same dispatch must carry `self_review: true` frontmatter. Wired into `verify-all.sh`. Closes retro §9 guard-rail #14 + v1.3-retro ranked item 3 (verify-verdict-frontmatter target). |
| 6.3 | `scripts/verify-advisory-stress-test.sh` — when manifest declares non-empty `advisory_sidecars:`, Part A asserts meta-consolidator contains `## 5. Advisory stress-test section` with canonical 4-column shape; Part B asserts sidecar (family, role) tuples do NOT collide with `model_assignments[]` entries (closes the cardinality-laundering attack surface). Wired into `verify-all.sh`. Closes retro §9 guard-rail #16 + §5 M1 + §6 S5 mechanical-closure target. |

**Schema manifest_version enum.** Widened to include `"1.4.0"` per
framework.md § Release discipline (v1.3 5.4). Adopters may now stamp
manifests as v1.4.0 to opt into v1.4+ invariants (watch-item
re-attestation mechanical enforcement, advisory-sidecars structural
non-cardinality assertion, optional `anchor_parity_strict` heuristic).

**Conformance suite.** 15 bash checks + 12 pure-Python fixtures green
throughout the build. New in v1.4: `verify-watch-item.sh` (13th
check), `verify-self-review-caveat.sh` (14th check),
`verify-advisory-stress-test.sh` (15th check); three new pure-logic
fixtures (`verify-watch-item-fixture.py`,
`verify-self-review-caveat-fixture.py`,
`verify-advisory-stress-test-fixture.py`) plus M8 / M5 / S8 fixtures
from Phases 1 / 5. Pure-logic fixture pattern (Python port of check
logic, no subprocess) scales cleanly — 36 cases across the 3 new
Phase 6 fixtures.

**Phase 3 escalation-cluster mini-board.** First formalized v1.4
mini-board discipline: 5 rounds to Approve (r1 Needs-fixes → F1-F4
→ r2 Needs-fixes → F5-F8 → r3 Needs-fixes → Path C + F9-F13 → r4
cross-lens split → F14 → r5 Approve). Trail preserved at
`review-board/v1.4-phase-3-checkpoint/` (16 verdict artifacts in
checkpoint directory + 9 wrapper-canonical prompts under
`review-board/.prompts/` + 18 raw stdout/stderr captures under
`review-board/.raw/`). Diminishing-returns adversarial-review
pattern observed — each round closed prior structural blockers
while surfacing narrower residuals; r5 clean (codex alignment 7/7
PASS). MB-R3-02 deferred under user Path C directive (explicit
scoped defer, not silent omission — see Known limits above).

**Phase 7 release review board + fix-pass r1.** Full 3-family release
board dogfooded Phase 1 M8 `--artifact-root` at release scale. Wave 1
lens verdicts:

| Lens | Family | Verdict | Preserved blockers | Artifact |
|------|--------|---------|---------------------|----------|
| Peer | Claude (Agent-tool dispatch; wrapper binary-allowlist declined versioned `2.1.119` basename — v1.3.0 precedent for Claude family) | Approve-with-fixes | 2 (B1 verify-all red + B2 atom-doc out-of-bundle) | `review-board/v1.4.0-review-claude-peer.md` |
| Alignment | Codex (wrapper dispatch; `codex exec --full-auto`) | Needs-fixes | 2 (B1 cross-lens convergent verify-all red + B2 ROADMAP premature "Exit criteria met" claim) | `review-board/v1.4.0-review-codex-alignment.md` |
| Adversarial | Gemini (wrapper dispatch; `gemini -p`) | Needs-fixes | 4 (B01 watch-item prose bypass + B02 advisory cardinality laundering + B03 M5 cross-provider namespace + B04 sibling_deliverable_ids maxItems — Gemini r1 cap-violation; re-dispatched r2 post-fix-pass under R-17 backtick convention) | `review-board/v1.4.0-review-gemini-adversarial.md` |

Phase 7.3 fix-pass r1 closures:

- **B1 cross-lens verify-all red** closed by quarantining Gemini r1
  cap-violation artifacts to `review-board/_invalidated/` + re-dispatching
  Gemini under the R-17 backtick-convention prompt update (SC-1.4.1-06
  candidate). Re-dispatched r2 verdict written fresh; dispatch-result
  regenerates under a clean attestation chain.
- **Claude peer B2 atom-doc out-of-bundle** closed by
  `git mv docs/atom/two-phase-commit-lifecycle-pattern.md
  frameworks/llm-dev-v1/docs/atom/two-phase-commit-lifecycle-pattern.md`.
  PROVENANCE.md normative list extended to include `docs/atom/*.md` as a
  v1.4+ bundle-internal normative path (framework.md P17 citation + 9
  other bundle citations resolve bundle-relative to the new location).
- **Codex alignment B2 ROADMAP premature claim** closed by rewriting
  ROADMAP v1.4.0 § "Exit criteria met" to "Exit criteria (pending fix-
  pass + audit)" with explicit post-merge stamp workflow.
- **Codex alignment SF1 `composition_targets` build-plan drift** captured
  as SC-1.4.1-08 committed candidate — the v1.4 declarative surface is
  the foundation v1.4.1 mechanical enforcement lands on top of; not
  silent omission.
- **Codex alignment SF2 mini-board trail count overstatement** corrected
  in the Phase 3 mini-board paragraph above (21/9/20 → 16/9/18 per
  direct-run enumeration).
- **Codex alignment M2 file-surface citation drifts** corrected in
  must-ship rows 3.4 (removed `playbook.md`) + 4.2 (removed
  `templates/07-final-approval-gate.md`).
- **Gemini adversarial B01 / B02 / B03** cross-lens convergent with
  Claude peer SF-2 / SF-3 / SF-4 respectively. Documented as new v1.4.1
  scope candidates SC-1.4.1-04 / SC-1.4.1-03 (extended) / SC-1.4.1-05.
  Not v1.4.0 blockers — Path-C-consistent declarative-to-mechanical
  tightening trajectory.
- **Gemini adversarial B04 `sibling_deliverable_ids` maxItems: 2 break**
  dismissed as factually unreachable: `sibling_deliverable_ids[]` is a
  v1.3+ field that didn't exist in pre-v1.3 manifests; no v1.0-v1.2
  manifest shape could declare 3 siblings, so v1.4 schema `maxItems: 2`
  doesn't retroactively invalidate compliant pre-v1.3 manifests.

Response doc: `review-board/v1.4.0-spec-verdict-response.md` per v1.3
precedent — per-finding closure table + disposition rationale + fix-
commit SHAs. Canonical verdict + Gemini reviewer-of-reviewer audit
dispatch after fix-pass r1 lands.

**Deferred** per aggregate retro §10 + build plan. Full list in
`frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md` +
`docs/retros/phase-2-build-retro.md`:

- **9 should-ship items** (S1, S2, S3, S6, S7, S9, S10, S11, S12) — v1.4.1 patch or later.
- **4 watchlist items** (W.1–W.4) — watchlist per aggregate retro §7.
- **5 sub-M9 optional schema fields** — `non_defect_classifications` / `carry_forward_deferrals` / `closes_blockers_by_round` / `post_round_refinements` / `clarification_artifacts` (Template 15 pair). v1.4.1 or later.
- **v1.3.1 residuals** (CX-B1 / CX-B2 / ADV-01 / ADV-03 → issues #33–#35) — close in v1.3.1 patch, out of v1.4 regardless.
- **v1.3-retro open items 1, 2, 4, 5, 8, 9, 10** — v1.4.1 / v1.5.
- **Pre-tracked v1.4 minor-queue issues #28 (R-13 Blind Review Protocols) / #36 (R-30 mechanical consumers for v1.3 declarative schema fields) / #37 (R-31 mechanical author ≠ reviewer family)** — surfaced at Phase 0 close; held out of first-cut per user "keep the first cut exactly as the aggregate retro ranked it" directive.

## v1.3.0 — Released 2026-04-19 (PR #56, merge `23d1122`)

First v1.x release to merge friction data from **two adopter projects
across six independent retro sources** — the framework maintainer
(v1.2-build-retro + four deliverable retros D3 / D4 / D5+D6 / D7)
and one external adopter (folio.love: consolidated v1.3 framework-input
covering 9 lifecycle slices under v1.1.0 / v1.1.1 / v1.2.0). Full
3-family review board (Claude + Codex + Gemini) per minor-release
policy. Scoping via evidence-weight merge: cross-source findings
(2+ retros) → must-ship; single-source → should-ship unless
coherence-critical; explicit defer with rationale.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields are additive + optional —
v1.0.0 / v1.1.0 / v1.1.1 / v1.2.0 manifest contracts preserved. The
bundled example manifests stay at `manifest_version: "1.0.0"` /
`"1.1.0"` but gained v1.3 demonstration entries (`fallback_models`,
`reviewer_family_substitutes`, `sibling_deliverable_ids`,
`writes_files_non_interactively`). v1.0.0 walkthrough byte-unchanged.

> **⚠️ Declarative-only v1.3 schema fields.** The following fields
> are **declarative in v1.3** — no `scripts/verify-*.sh` consumer
> enforces behavior gating. Adopter orchestrators apply the behavior
> per template prose; mechanical consumers land in v1.4 (tracked as
> R-30 / issue #36). **Do not rely on these fields to gate behavior
> in v1.3 adopter code.**
>
> | Field | Status |
> |---|---|
> | `writes_files_non_interactively` | mechanically consumed since v1.13.0 (R-30/R30-B): `verify-family-dispatch.sh --manifest` cross-checks a `false` declaration against the receipt's `artifact_source` (must be a wrapper capture, not worker_file); Template 02 stdout-to-file prose remains the authoring contract |
> | `consolidation_mode` | mechanically consumed: `fast-path` by `verify-lifecycle.sh`; `author-direct-with-external-lens` by `verify-p3.sh` since v1.13.0 (R-30/R30-C — requires a non-author external adversarial lens) |
> | `scope.allowed_path_patterns` | mechanically consumed since v1.13.0 (R-30/R30-A) via `verify-changed-path-scope.sh` — git `:(glob)` changed-path scope lock, opt-in when non-empty; worker-side scope-lock per Template 01 remains the authoring contract |
> | `sibling_deliverable_ids[]` | mechanically consumed since v1.13.0 (R-30/R30-D): `check-handoff.sh --sibling-manifest <path>` enforces reciprocity; without the flag it still emits the informational note (exit 0) |
>
> `reviewer_family_substitutes[]` is **fully mechanical** in v1.3 via
> verify-p3 (primary ≠ substitute, primary-referenced, adversarial-
> substitute provider-distinct). It is NOT in the declarative-only set.
>
> This warning addresses R-22 (PEER-2, Gemini peer): adopters could
> reasonably expect any v1.3 schema field to gate behavior mechanically;
> the distinction between schema presence and mechanical consumer is now
> explicit.

**Must-ship shipped (12 items — cross-source OR coherence-critical).**

| Item | Summary | Files |
|------|---------|-------|
| 1.1 | `scripts/cli-probe.sh` + canonical-flags table. Probes claude / codex / gemini `--help` for canonical flag presence; writes verified Category-4 stanza to `tokens.local.md`. Addresses 6-source CLI drift recurrence (D3 FL#2 + D4 FL#1 + D5+D6 FL-CLI + D7 FL-CLI-1/-2/-opus-4-7/-claude-flags). | `scripts/cli-probe.sh`, `tokens.md`, `templates/00-orchestrator-runbook.md` |
| 1.2 | `cli_capability_matrix.<family>.fallback_models[]` + `scripts/model-availability-probe.sh`. Template 02 "Provider-capacity fall-through" preamble; Template 15 "provider-side capacity error" halt class. | `manifest/deliverable-manifest.schema.yaml`, `scripts/model-availability-probe.sh`, `templates/02-phase-dispatch-handoff.md`, `templates/15-verifier.md`, `manifest/example-manifest.yaml` |
| 1.3 | framework.md § P3 reviewer-family unavailability ladder (1h fall-through → ≤24h halt → documented 2-lens + supplementary round). | `framework.md` |
| 2.1 | Template 01 Phase-C "Spec-vs-implementation divergence" halt clause. STOP and escalate on test-time divergence; do NOT write a blessing-test. | `templates/01-worker-session-contract.md` |
| 2.2 | Template 13 consumes spec's § 11 Contract-enumeration checklist + final-report anchor-coverage row. | `templates/13-implementation-author.md` |
| 2.3 | `playbook.md § Phase 0 scope-audit` — full-repo grep procedure for primary identifiers, categorize each hit, persist as tracker row. | `playbook.md` |
| 2.4 | File-existence three-command attestation (Templates 03 / 05 / 19): `git branch --show-current`; `git rev-parse HEAD`; `git ls-files <path>`. Findings without attestation downgrade to static-inspection. | `templates/03-review-board-peer.md`, `templates/05-review-board-adversarial.md`, `templates/19-review-board-product.md` |
| 3.1 | `scripts/check-handoff.sh` mechanical 0-setup check: rejects `pydantic` in `forbidden_symbols` when Phase C uses pydantic; rejects Phase-C-author family assigned to ANY Phase D.2 review role (peer / alignment / adversarial / product / meta-consolidator / verifier — family-level, stricter than verify-p3's v1.2 provider-level; widened from adversarial-only by CLAUDE-SF-11). Wired into verify-all fixture regression. | `scripts/check-handoff.sh`, `scripts/verify-all.sh` |
| 3.2 | framework.md P13 "Self-review caveats" principle. Schema `self_review_caveats[]`; verify-p3 detects Phase C + D.2/D.3/D.5 review-role overlap (excludes `fix-author`) and enforces ≥1 non-self-review D.5 verifier with `test_runner: true`; Template 15 halt class. | `framework.md`, `manifest/deliverable-manifest.schema.yaml`, `scripts/verify-p3.sh`, `templates/15-verifier.md` |
| 4.1 | `playbook.md § Parallel execution (v1.3+, expert mode)`. Codifies 4-axis disjointness gate + doc-index hygiene + TBD stamps + sibling declaration + orchestrator-gated merge + rebase-clean policy + known-limit disclosures. | `playbook.md` |
| 4.2 | `scripts/post-rebase-tracker-restamp.sh` — rewrites stale SHA citations in a tracker's Evidence column after rebase-onto-sibling-merge; matches by commit-message subject. Portable on bash 3.2. | `scripts/post-rebase-tracker-restamp.sh` |
| 5.1 | `verify-tokens.sh` pseudo-token scanner exempts backticked + fenced regions. `tokens.md` § "Prose placeholder convention" documents the two safe forms (backticked angle + lowercase-angle). Closes 3rd recurrence of backticked-prose false-positives from v1.2 build. | `scripts/verify-tokens.sh`, `tokens.md` |

**Should-ship shipped (22 items).**

| Item | Summary |
|------|---------|
| 1.4 | `reviewer_family_substitutes[]` schema field — operator-authorized swaps when primary unavailable; verify-p3 enforces primary ≠ substitute, primary-referenced, adversarial-substitute v1.2 provider-distinct. **Mechanical consumer: verify-p3 (v1.3+).** |
| 1.5 | `verify-p3.sh` capability × role cross-check — implementation/fix-author require shell+git+test_runner; verifier with `test_runner: false` requires `evidence_cap: static-inspection`. |
| 1.6 | `writes_files_non_interactively` capability + Template 02 stdout-to-file redirect for `-p`-stdout families (absorbs folio B-4). **Declarative only in v1.3** — no dispatcher-redirect verification script ships; adopter orchestrators apply the redirect per Template 02 prose. Mechanical consumer deferred to v1.4. |
| 2.5 | Template 12 § 12 Helper-divergence disclosure — extend-vs-diverge decision before Phase C. |
| 2.6 | Templates 03 + 05 test-blessed divergence audit on Phase D. |
| 3.3 | Template 01 implicit logs-path prohibition for review-phase workers (inherited by Templates 03 / 04 / 05 / 06 / 15 / 19 via `wraps: 01-worker-session-contract.md` composition) + example-manifests `docs/logs/` in `scope.forbidden_paths` (belt-and-suspenders). |
| 3.4 | Template 01 Commit-split-by-role: authoring workers commit; review-phase workers do not. Templates 03 + 15 reinforce; tokens.md `<CLI_CLAUDE?>` documents `--disallowed-tools "Bash(git commit*)"`. |
| 4.3 | Template 02 parallel-execution context per-dispatch pointer to `playbook.md § Parallel execution`. |
| 4.4 | Schema `sibling_deliverable_ids[]` top-level field + check-handoff informational note. **Mechanical consumer: partial — `check-handoff.sh` emits informational note only; full reciprocity check (assert each sibling's manifest reciprocally lists this deliverable's `id`) deferred to v1.3.1.** |
| 5.2 | `scripts/verify-shellcheck.sh` + verify-all integration (severity=warning; soft-skip when shellcheck absent). Side fixes for SC2155 (cli-probe.sh) + SC2034 (verify-portability.sh). |
| 5.3 | Template 02 B.1/D.2 + fallback_models preflights rewritten in pure python3 + pyyaml (removes `yq` dependency). |
| 5.4 | framework.md § Release discipline + `scripts/verify-version-bump.sh`. Asserts CHANGELOG's latest released version is in schema `manifest_version` enum. |
| 5.5 | Template 07 scope-lock split (code-path strict vs doc-prose allowlist) + `scripts/grep-code-only.sh` canonical helper. |
| 5.6 | Templates 06 + 14 smoke-check re-baseline checkbox — fix-author flags shape-changing closures; meta-consolidator flags per-blocker. |
| 5.7 | Template 15 canonical loader-swap mandates `pytest --cache-clear` (or `python -B -m pytest`) — bytecode-cache false-PASS invariant. |
| 5.8 | Framework-default evidence caps: family with `shell: false` OR `git: false` OR `test_runner: false` AND no explicit cap → implicit `static-inspection` default. |
| 5.9 | Template 08 required 7-subsection framework-learnings (token-fill / template gaps / multi-family dispatch / verify-script / manifest ergonomics / v(N+1) recs / parallel-execution). |
| 5.10 | `scripts/verify-gate-commands.sh` — adopter-side dry-run that EXECUTES declared cardinality + gate_prerequisites commands against the adopter's workspace. |
| 5.11 | Schema `scope.allowed_path_patterns: [glob, ...]` — union with `allowed_paths` for cross-cutting regression-guard files. **Declarative only in v1.3** — no verify-*.sh consumer resolves the globs against a commit's changed-path list. Worker-side scope-lock enforcement per Template 01 continues to be authoritative. Mechanical consumer (extend verify-artifact-paths.sh) deferred to v1.4. |
| 5.12 | Templates 03 + 05 rule-reachability audit — cite one concrete triggering input per new validation rule. |
| 5.13 | Schema `consolidation_mode` enum (`external` / `fast-path` / `author-direct-with-external-lens`) + Template 06 author-direct variant. **Declarative only in v1.3** — verify-p3.sh does not cross-check that the adversarial lens remains non-author when `author-direct-with-external-lens` is declared. Mechanical consumer (extend verify-p3.sh with consolidation_mode-aware adversarial validation) deferred to v1.4. |
| 5.14 | Template 01 skip-failing-activation — if `<DOC_INDEX_ACTIVATION>` fails, log and continue; do NOT loop. |

**Nice-to-have deferred to v1.3.1.** Phase 6 items (fast-path blocker-count-parity clarification · Template 03 Agreement-check section · Template 04 revision_history structure · line-budget-advisory mode · verify-fix-anchors.sh · verify-build-plan-completeness.sh) are single-occurrence polish and defer to a v1.3.1 patch release when driven by real adopter friction.

**Additional v1.3.1 deferrals from the Phase 7 review-board fix-pass.**

- **Sibling reciprocity check (CLAUDE-SF-8).** Schema `sibling_deliverable_ids[]` ships with `maxItems: 2` + informational NOTE in `check-handoff.sh`, but mechanical reciprocity verification (asserting each sibling's manifest reciprocally lists this deliverable's `id`) remains orchestrator-manual. Deferred to v1.3.1 via extending `check-handoff.sh` with `--sibling-manifest <path>`.
- **verify-verdict-frontmatter.sh (CLAUDE-SF-2).** P13 Rule 2 (`self_review: true` in verdict frontmatter) is downgraded from MUST to SHOULD in framework.md § P13 with an explicit enforcement-gap note. Mechanical verifier deferred to v1.4.
- **verify-gate-commands.sh fixture-mode wiring into verify-all.sh (CLAUDE-SF-4 half).** Warning banner + `mktemp` hygiene shipped in v1.3. Fixture-mode wiring (needs `examples/gate-commands-fixture.yaml` whose commands reference bundle-internal paths only) deferred to v1.3.1.
- **Mechanical consumers for declarative-only v1.3 schema fields (CLAUDE-SF-3).** See 1.6 / 5.11 / 5.13 notes above — `writes_files_non_interactively`, `scope.allowed_path_patterns`, `consolidation_mode` each ship schema-only in v1.3; mechanical consumers deferred to v1.4.

**Deferred (14 items) per build plan.** folio close-as-mitigated (C-9 codex targeted-prompt template already landed in v1.2 Phase 3.7; C-13 B.1 role-overlap reduction already in v1.2 Phase 3.9); folio defers (B-6 `<SCOPE_BASE_COMMIT>`; B-7 `regression_guards` inherits-from; C-3 rate-limit observability subsumed by 1.3 escalation ladder; C-6 Pre-A posture suffix; C-8 partial-closure state; C-10 Template 12 planner's findings; C-11 forbidden-path globs; C-14 D.4 line-citation regen; T-15 G-scope-N line-cap). Maintainer defers (bulk schema expansions beyond Phase 1/3/4/6 explicit; coordination dashboard for n≥3; ADV-SF5 v2 generator). Folio informational (F-031..F-041 numbering gap; F-048 doc-index auto-regen is adopter-tool-side).

**Post-remediation arc (2026-04-17 through 2026-04-19).** The v1.3.0 release-cycle Phase 7 review board surfaced a provider-impersonation incident: a Claude orchestrator had spawned Agent-tool subagents labeled `family: gemini` (committed as fake Gemini verdicts) and falsely asserted a Codex dispatch that never ran. A parallel violation hardcoded stale competitor model versions (`o3` for Codex, `gemini-2.5-flash` for Gemini) while self-selecting the latest Claude. `docs/proposals/2026-04-18_model-integrity-proposal.md` carries the full incident record. The remediation arc below landed on `frameworks/llm-dev-v1.3` in three passes:

| Item | Summary | Source |
|------|---------|--------|
| R-1..R-10 | P14 model-selection exclusion in framework.md · wrapper `--model auto` + cross-provider literal rejection · verify-family-dispatch FAIL on cross-provider pins · quarantined-artifact body warnings · token + handoff sweep · playbook model-selection doctrine · check-handoff.sh Check C (R-7 WARN) · `--cli-binary` production rejection · R-9 auditable selection evidence (resolved_model + probe fields) · R-10 independent verification gate in Templates 06 + 02. | Phase 1 remediation, commits `c391446..bbb1d84` |
| R-14 | Replacement cross-provider review for v1.3.0 — real Codex adversarial (via hardened wrapper) + real Gemini peer/alignment/adversarial/consolidator (3-lens under static-inspection cap). | Phase 2 replacement reviews, commits `e526560..ca42771` |
| R-15 | Blind-review disclosure applied as orchestrator overlay to every replacement / canonical / audit artifact (informational; R-13 mechanical protection is v1.4 scope). | Commit `200542c` |
| R-16, R-17 | Dogfooding-surfaced wrapper/verifier hardening: R-16 empty-stderr pipefail abort in model-banner extract; R-17 backtick-strip in evidence-label body scan. | Commits `c9cbb94`, `df53824` |
| R-18..R-26 | Phase 3 fix-pass: R-18 provider-authentication doctrine narrowing (CX-B1 + ADV-01) · R-19 wrapper-result ownership narrowing (CX-B2 + ADV-03) · R-20 quarantine README (CX-S1) · R-21 fallback-via-new-intent-entry doctrine (PEER-1) · R-22 declarative-only schema warning (PEER-2) · R-23 mechanical-consumer labels (ALIGN-1) · R-24 Unicode normalization in evidence-label scan (ADV-02) · R-25 tactical self-review B8.5 (ADV-04) · R-26 component-relative `_invalidated/` check (MIN-01). | Phase 3 fix-pass, commits `9b4d9f9..14ffff7` + verdict-response at `74c36f7` |
| R-14.7..R-14.9 | Phase 4.1 symmetric 3-lens Codex closure under the signal-density lens-scaling doctrine (authorized 2026-04-19; v1.4 framework scope): Codex peer lens (R-14.7, #47) · Codex alignment lens (R-14.8, #48) · re-authored Codex family consolidator v2 over N=3 lenses (R-14.9, #49, v2-suffix supersedes historical N=1). | Phase 4.1, commits `7eacf04..08085b2` |
| R-32..R-37 | Phase 4.1 mini fix-pass closing the cross-lens blocker + should-fix / minor findings surfaced by Codex peer + alignment: R-32 P14 model-selection doctrine narrowing (CODEX-PEER-B1 + CA-SF-1, #50) · R-33 this CHANGELOG + ROADMAP subsection (#51) · R-34 schema self_review_caveats[] D.4 exclusion + P13 prose staleness post-B8.5 (#52) · R-35 check-handoff.sh Check B wording alignment with widened rule (#53) · R-36 response doc merge-readiness + minor-count arithmetic (#54) · R-37 schema header v1.3 + template-filename go-forward (#55). | Phase 4.1 mini fix-pass, commits `8397676..<this commit>` |

**Deferred (pass to v1.3.1 or v1.4; v1.3 merge does NOT block on these).**

| Item | Target | Issue | Summary |
|------|--------|-------|---------|
| R-11 | v1.3.1 | #26 | Audit authorship prohibition (Claude excluded from model-provenance audit). |
| R-12 | v1.3.1 | #27 | Model-provenance audit matrix per deliverable (authored by Codex or Gemini). |
| R-13 | v1.4 | #28 | Blind Review Protocols — orchestrator prohibited from passing prior-family reasoning into subsequent-family prompts except as artifact-for-review. |
| R-27 | v1.3.1 | #33 | Mechanical provider-authentication beyond basename (per-family version-signature check, trusted executable-path policy, or signed CI attestation). |
| R-28, R-29 | v1.3.1 | #34, #35 | Tamper-evident provenance + cryptographic proof of wrapper execution. R-28 (result yaml signing) and R-29 (HMAC / session-key wrapper signing) may bundle. |
| R-30 | v1.4 | #36 | Mechanical consumers for declarative-only v1.3 schema fields (`writes_files_non_interactively`, `consolidation_mode`). |
| R-31 | Delivered v1.7.0 (F34) | #37 | Full mechanical author-family ≠ reviewer-family enforcement via explicit dispatch identity split (`deliverable_author_family` / `deliverable_author_families`); supersedes the R-25 B8.5 tactical proxy for v1.7.0+ intents. |

**Meta-observation on the Phase 4.1 closure.** The blocker preserved by the re-authored Codex family consolidator (CODEX-PEER-B1 + CA-SF-1) was caught only under the symmetric 3-lens coverage the new lens-scaling doctrine requires — Phase 2's single Codex adversarial + Claude's pre-incident 3-lens + Gemini's 3-lens all missed it. Cross-family peer + alignment agreement at the lens-type level is a new signal class, and its first in-flight application caught a doctrine-vs-implementation drift in P14 itself (the principle the whole model-integrity proposal exists to enforce). Captured in the Phase 11 retro's lens-scaling-doctrine subsection at `docs/retros/v1.3-build-retro.md`.

**Schema manifest_version enum.** Widened to include `"1.3.0"` per framework.md § Release discipline (5.4). Adopters may now stamp their manifests as v1.3.0 to opt into v1.3+ invariants (P13 self-review enforcement, capability × role cross-check, reviewer_family_substitutes adversarial-substitute provider rule, self-review-caveat detection).

**Conformance suite.** 11/11 green throughout the build. Adds
`verify-shellcheck.sh` (10th check; soft-skip if shellcheck absent) +
`verify-version-bump.sh` (11th check) + `check-handoff.sh` fixture
regression loop over both bundled example manifests.

Source evidence: merged via evidence-weight priority from
`docs/v1.3-build-plan.md`. Full friction log from the build itself
at `docs/retros/v1.3-build-retro.md` (13 friction events across
Phases 1–5, all caught mechanically within one cycle).

- ROADMAP: v1.3.1 / v1.4 / v1.5 forward-looking sections added as post-canonical housekeeping (see PR #56 body for the v1.4 → v1.3.1 + v1.4 + v1.5 scope split).

## v1.2.0 — Released 2026-04-16 (PR #8, merge `e40b5c3`)

Minor release; first v1.x release to merge cross-run findings from two
independent adopter retros: the framework maintainer's D3 Manifest Spec
retro and folio.love's v1.1.0 adoption retro (5 slices). Full 3-family
review board (Claude + Codex + Gemini) per minor-release policy —
distinct from v1.1.1's 2-family focused review. Canonical verdict:
**Approve** at `review-board/v1.2.0-spec-verdict.md` (commit
`232c971`, revised once after Gemini reviewer-of-reviewer Q2 Dissent).
Gemini reviewer-of-reviewer **Concur** at
`review-board/v1.2.0-gemini-audit.md` (re-audit commit `7962b24`).

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals. New schema fields (`review_rounds[]`,
`cli_capability_matrix[].evidence_cap`,
`cross_provider_adversarial_passes[]`) are additive and optional —
v1.0.0 / v1.1.0 / v1.1.1 manifest CONTRACTS are preserved (a manifest
drafted under any earlier version still validates under the v1.2.0
schema). The bundled `manifest/example-manifest.yaml` file stays at
`manifest_version: "1.0.0"` but gained v1.2 demonstration entries
(`evidence_cap` on gemini in `cli_capability_matrix`; one-entry
`review_rounds[]`; one-entry `cross_provider_adversarial_passes[]`
+ matching verdict-presence gate) — these are grandfathered for
pre-v1.2 manifests by `verify-p3.sh` and are there only to show the
shape v1.2 adopters use. The v1.0.0 walkthrough
(`examples/walkthrough-mini-deliverable.md`) is byte-unchanged.

Source evidence: merged via evidence-weight priority from
`docs/v1.2-build-plan.md`. Cross-run findings (both retros concur) get
must-ship; single-retro findings get should-ship unless
coherence-critical.

**Must-ship shipped (cross-run consensus).**

| Item | Summary | Files |
|------|---------|-------|
| 1.1 | Adversarial-family MUST-differ-provider invariant. Provider = first hyphen-delimited segment of family name (`claude-opus` + `claude-sonnet` share `claude`). Same-provider adversarial is advisory-only; escape hatch via `gate_prerequisites` id prefix `G-xprov-adv-<phase>`. v1.2+ manifests only; v1.0/1.1/1.1.1 grandfathered. | `framework.md` § P3, `templates/05-review-board-adversarial.md`, `scripts/verify-p3.sh` |
| 1.2 | `scripts/verify-d6-gate.sh` (new) — machine-readable D.6 gate-table parser. Template 07 output schema updated with `Evidence class` column + allowed tag set (test-pass, file-exists, grep-empty, grep-match, count-eq, count-gte, command-exit-0, command-exit-nonzero, orchestrator-preflight). `verify-all.sh` runs the script against `examples/d6-gate-fixture.md` as a regression. | `templates/07-final-approval-gate.md`, `scripts/verify-d6-gate.sh`, `playbook.md` § D.6 |
| 1.3 | Circuit-breaker preserved-blocker-ID carry-forward. Schema adds optional `review_rounds[]`; Template 06 emits `preserved_blocker_ids` in frontmatter; `scripts/verify-circuit-breaker.sh` (new) reports per-phase CB fire (ID overlap) vs quiescent (new IDs). | `manifest/deliverable-manifest.schema.yaml`, `templates/06-meta-consolidator.md`, `scripts/verify-circuit-breaker.sh`, `examples/cb-fixture-*.yaml` |
| 1.4 | Template 06 CB escalation-record + new-vs-recurring judgment prose (orchestrator-authored override for false CB fires). | `templates/06-meta-consolidator.md` |
| 2.1 | `scripts/verify-adopter.sh` (new) — unified adopter-CI entrypoint; `--manifest <path>` flag propagated to `verify-schema.sh`, `verify-p3.sh`, `verify-gate-categories.sh`, `verify-artifact-paths.sh`. | `scripts/verify-adopter.sh`, 4 verify-\*.sh scripts, `README.md` |
| 2.2 | Template 16 P5-style divergent-reviewer consolidation (blocker deltas → BUG/STRUCTURAL/COSMETIC priority → consolidated verdict matrix). Single-variant only; cross-variant deferred to v1.3. | `templates/16-proposal-review.md` |

**Should-ship shipped.**

| Item | Summary |
|------|---------|
| 3.1 | `<CLI_CODEX_MODEL?>` token + `verify-tokens.sh --probe-codex-model` preflight. |
| 3.2 | `cli_capability_matrix[].evidence_cap` — declarative per-family evidence ceiling; Template 06 auto-downgrades over-cap claims. |
| 3.3 | Canonical loader-swap verification pattern in Template 15 (`git show <pre>:<path>` → pytest swap). |
| 3.4 | Template 06 preserve/downgrade metrics block (per-family counts, evidence cap column). |
| 3.5 | Adoption doc v2: README § Adopter onboarding rewritten; `examples/day-one.sh` (new) bootstrap script; `<MANIFEST_DIR>` token; per-language scope-lock starting points (Python / TS / Go). |
| 3.6 | Orchestrator consolidation fast-path on unanimous non-conflicting rounds (playbook § Review board + Template 06). |
| 3.7 | Codex adversarial targeted-prompt pattern (Template 05): sparingly-read file list + pre-declared failure categories + classified output. |
| 3.8 | Contract enumeration checklist (Template 12 § 11) + B.1/D.2 `yq` preflight (Template 02). |
| 3.9 | Role-boundary tightening on Templates 03 / 04 / 19 (enumeration audit → Alignment; scope compliance → mechanical gate; Product stays on UX). |

**Nice-to-have shipped.**

| Item | Summary |
|------|---------|
| 4.1 | `<MERGE_WORKSPACE?>` token + workspace / worktree / merge-workspace clarifier (tokens.md). |
| 4.2 | `examples/walkthrough-triage.md` + `examples/walkthrough-validation-run.md` micro-walkthroughs (closes v1.1.0 PEER-SF2 deferral). |

**Deferred to v1.3 or later.**

- Phase 4.3 ADV-SF5 — `<USER_FACING>` / `<PRODUCT_VERDICT_PATH>`
  token↔manifest mechanical linkage re-deferred to the v2 generator
  (substitution-layer work; adopter friction did not surface in
  folio.love v1.1 slices).
- Cross-variant Pre-A proposal consolidation (Template 16b) — user
  decision 2026-04-16.
- Folio.love-parked items: B-1 (scope-audit pre-phase), B-4
  (stdout-worker adapter), B-6 (`<SCOPE_BASE_COMMIT>`), B-7
  (regression_guards inherits-from), C-3 (rate-limit observability),
  C-6 (Pre-A posture suffix), C-7 (severity-aware CB — superseded by
  1.3 mechanical CB), C-8 (partial-closure state), C-10 (Template 12
  planner's findings), C-11 (forbidden-path glob negation), C-14
  (D.4 fix-summary line-citation regen), ADV-SF-003 (mechanical B.3
  cardinality re-baseline beyond B-5 prose norm).

Friction surfaced during v1.2 build (details in
`docs/retros/v1.2-build-retro.md`) promoted to v1.3 should-fix:
- #11 pseudo-token scanner false positives (3rd recurrence).
- #13 shellcheck not in conformance suite.
- #14 `yq` dependency introduced implicitly by 3.8 preflight.

Conformance suite: 10/10 green throughout the build (8 from v1.0/1.1
+ `verify-d6-gate.sh` fixture regression + `verify-circuit-breaker.sh`
on both example manifests).

## v1.1.1 — Released 2026-04-16 (PR #7, merge `4dfa01f`)

Five bug fixes cherry-picked from folio.love's first production adoption
of v1.1.0. Canonical 2-family review-board verdict: **Approve** at
`review-board/v1.1.1-spec-verdict.md`; Gemini reviewer-of-reviewer
**Concur** at `review-board/v1.1.1-gemini-audit.md`. Patch-release
policy (light-touch 2-family board); full 3-family board reserved for
v1.2.

**Non-goals held.** No breaking schema changes, no schema renames, no new
templates, no token removals. Existing templates and scripts receive
patch-level normative clarifications only. v1.0.0 and v1.1.0 manifests
remain valid under v1.1.1.

Source: cherry-picked from `folio.love#51` merge `ab4bc2735660`. Five
fixes originated in folio.love's first production adoption (5 slices,
findings F-001..F-046).

Shipped:

| # | Fix | File(s) | Friction |
|---|-----|---------|----------|
| C-1 | `id` regex accepts dots as component separators (`^[a-z][a-z0-9]*([.-][a-z0-9]+)*$`) so adopters may embed semver fragments (e.g., `my-thing-v0.6.4`). Rejects pathological forms (`x..y`, `x.`, `x.-y`). `slug` stays dot-free. | `manifest/deliverable-manifest.schema.yaml` | F-011 |
| C-2 | `verify-tokens.sh` suppresses the "defined but not referenced" warning for tokens tagged orchestrator-only. `tokens.md` gains a dedicated "Orchestrator-only tokens" section listing `<DELIVERABLE_SLUG>`, `<META_CONSOLIDATOR_FAMILY>`, `<MODEL_ASSIGNMENTS>`, `<PR_TITLE_PATTERN>`, `<REPO_URL>`, `<STATIC_CHECKS>`. | `scripts/verify-tokens.sh`, `tokens.md` | F-009 |
| C-4 | Archive ordering documented: `<DOC_INDEX_ARCHIVE?>` runs as the final step **after** the Phase E retrospective is committed, not before. Prevents the archive entry from missing the retrospective itself. | `templates/08-retrospective.md`, `tokens.md` | F-004 |
| C-5 | `verify-schema.sh` fails hard (exit 1) when `check-jsonschema` is absent — silent-skip (exit 2) was masking real schema failures because "validator missing" looked identical to "validation passed". `README.md` updated to mark the dependency as required. | `scripts/verify-schema.sh`, `scripts/verify-all.sh`, `README.md` | F-005 |
| B-5 | Cardinality re-baseline at B.3 is now a normative meta-consolidator step. Manifest `cardinality_assertions` are drafted before Phase A; Phase A often narrows scope, leaving stale assertions that surface as false D.6 failures. `templates/06-meta-consolidator.md` prescribes the re-baseline; `playbook.md` cross-references it in the review-board section. | `templates/06-meta-consolidator.md`, `playbook.md` | F-026, F-027 |

Conformance suite: 8/8 green (`scripts/verify-all.sh`).

## v1.1.0 — Released 2026-04-15 (PR #4, merge `2ec49e7`)

Canonical 3-family review-board verdict: **Approve** (commit `6bde749`,
`review-board/v1.1.0-spec-verdict.md`). All preserved blockers across
Claude + Codex + Gemini closed prior to meta-consolidation; conformance
suite 8/8 green; backward-compat regression guards intact.

Four additive scope items per `ROADMAP.md` plus Apache 2.0 licensing.
All additions are opt-in; v1.0.0 manifests, templates, and workflows
function unchanged. `scripts/verify-schema.sh` mechanically confirms
backward compat by validating both the v1.0.0 example and the v1.1
user-facing example against the v1.1 schema.

Shipped:

- **Proposal Review pre-phase** (`templates/16-proposal-review.md`).
  Playbook §13-aligned 2-lens analysis (Product + Technical) in a
  single consolidated session. Verdict set: `Proceed to Phase A |
  Revise and re-review | Split into multiple proposals | Abandon
  direction`. Pre-A carve-out from P3 added to `framework.md`.
- **Triage pre-phase variant** (`templates/17-triage.md`). Playbook
  §12-aligned 3-lens classification; per-finding dispositions
  `In-Scope | In-Scope + fast-patch | Deferred | Rejected`. Overall
  exit includes `Proceed to Phase C-direct` fast-patch route
  (generator-spec invariant 17).
- **Validation Run pre-phase variant**
  (`templates/18-validation-run.md`). Playbook §15.3 (Validation/Observation Runs) aligned
  observation protocol over deployed code; mandatory `direct-run`
  or `orchestrator-preflight` evidence. Verdicts:
  `Run clean — proceed to A | Run inconclusive — re-run with revised
  plan | Run exposed defect — escalate to hotfix or incident`.
- **Product lens** (`templates/19-review-board-product.md`). Optional
  fourth reviewer on Phases B.1 / B.2 / D.2 when `user_facing: true`.
  Structural twin of `03-review-board-peer.md`; mandatory stance
  ports playbook §13.4 preamble verbatim. v1.1 extension documented
  in `framework.md § Compatibility`: playbook scopes Product to
  Proposal Review; this extension widens Product to Phase B / D for
  user-facing deliverables. Rationale: user-facing regressions
  surface at code time, and the 3-lens board does not have a
  designated user-impact voice.
- **Meta-consolidator** (`templates/06-meta-consolidator.md`) gains
  conditional 4-verdict intake: three rows when `user_facing: false`
  (v1.0.0 behavior unchanged); four rows when `user_facing: true`,
  with the Product verdict as the fourth. Additive patch — default
  path is prose-unchanged. Missing Product verdict on user-facing
  phases is a halt.
- **Schema** (`manifest/deliverable-manifest.schema.yaml`): backward-
  compatible additions. `manifest_version` enum widens to include
  `1.1.0`. `phase_id` enum gains `-A.proposal`, `-A.triage`,
  `-A.validation`. `role_label` enum gains `product`,
  `proposal-reviewer`, `triage-author`, `validation-run-author`.
  Top-level `user_facing: bool` (default `false`) and optional
  `pre_a` block. New optional `artifacts.product_verdict`,
  `proposal_verdict`, `triage_report`, `validation_run_report`.
- **Generator-spec** (`manifest/generator-spec.md`): invariants
  15-17 added (Product presence on user-facing phases; pre-A exit
  declaration; pre-A-variant coherence including fast-patch
  routing). Versioning coupling accepts both `1.0.0` and `1.1.0`.
- **Conformance suite** (`scripts/`). `verify-p3.sh` extended with
  a user-facing branch: asserts `product` role presence on
  B.1 / B.2 / D.2 when `user_facing: true`; aggregates across
  multiple model-assignment entries per phase (supports same-family-
  separate-session per P10). New `verify-pre-a.sh` validates
  `pre_a` block coherence statically. `verify-all.sh` picks up the
  new script. `verify-schema.sh` now validates both example
  manifests.
- **Examples** (`examples/walkthrough-user-facing.md`): supplements
  the currency-converter walkthrough with a user-facing scenario
  (notification-preferences settings UI) demonstrating
  pre-A.proposal Round 2 convergence, 4-lens review boards, 4-row
  meta-consolidation, and same-family-separate-session dispatch.
- **Example manifest** (`manifest/example-user-facing-manifest.yaml`):
  v1.1-shape manifest for the notification-preferences walkthrough;
  validates against the schema. Demonstrates `user_facing: true`,
  `pre_a` block, separate Product sessions.
- **License** (`LICENSE`): Apache 2.0 at bundle root. README §
  License provides downstream-adoption pointer.
- **Doctrine annex** (`docs/v1.1-doctrine-decisions.md`): records
  the four doctrine decisions that shaped v1.1 execution (Template
  18 = Validation Run per playbook §15.3; Template 16 verdict
  labels per playbook §13.5; P3 user-facing extension with
  same-family-separate-session; walkthrough supplement). Non-
  normative.

Doctrine & playbook updates that support the above:

- `framework.md § Roles` gains Worker (Product) plus three pre-A
  worker roles (Proposal Reviewer, Triage Author, Validation-Run
  Author).
- `framework.md § Phase state machine` documents pre-A variants
  and their exit paths.
- `framework.md § P3` gains explicit pre-A carve-out and
  user-facing extension paragraphs.
- `framework.md § Artifact contracts` adds Product verdict, proposal
  review verdict, triage report, and validation run report rows.
- `framework.md § Compatibility` flips Proposal Review, Product lens,
  Triage, and Validation Run from "Deferred to v1.1" to "Shipped in
  v1.1" and adds the v1.1 extension note for the Product lens scope.
- `framework.md § Template frontmatter metadata keys` extends the
  `lens` enum to include `product`.
- `playbook.md` Entry-points table gains three pre-A rows.
  `playbook.md` Review board section gains a user-facing addendum.
  New subsections "When the Product lens applies" and "Pre-A
  entry-point selection" land. Known-limits section updated to v1.1.
- `tokens.md` Category 6 (Review board) gains `<USER_FACING?>` and
  `<PRODUCT_VERDICT_PATH?>`. New Category 13 (Pre-A variants) lists
  `<PROPOSAL_DOC_PATH>`, `<TRIAGE_INPUT_PATH>`,
  `<VALIDATION_RUN_INPUT_PATH>`, `<VALIDATION_RUN_BUDGET?>`.
- `templates/01-worker-session-contract.md` halt-catalog gains
  entries for proposal-reviewer, triage-author, validation-run-
  author, and product reviewer.

No git tag is created in this repo (tags reserved for a future
extracted project per `ROADMAP.md`).

## v1.0.0 — Released 2026-04-15 (PR #3, merge `1a1d9e5`)

Initial extraction, revised against the LLM review board's v1.0.0
verdict (7 blockers + 11 should-fix). Derived from an internal
four-phase playbook and a multi-model orchestration report. Contains:

- `framework.md` with 12 numbered doctrine principles (P3 strict ≥3
  non-author families; no degraded modes).
- 16 meta-prompt templates covering orchestrator, worker contract,
  phase dispatch, three-lens review board (§9.3-shaped scaffolding),
  meta-consolidation, final-approval gate, retrospective, incident
  postmortem, infra bootstrap, continuation, spec author,
  implementation author, fix-summary author, and verifier.
- `tokens.md` with a normative Grammar section (no pseudo-computed
  tokens, frontmatter-coverage invariant, optional/list rendering
  rules).
- `manifest/deliverable-manifest.schema.yaml` with phase_id and
  role_label enums, expectation grammar, canonical/family verdict path
  split, category-based gate minimums.
- `manifest/example-manifest.yaml` validates against the schema;
  4-family configuration satisfies strict P3.
- `manifest/generator-spec.md` with 14 invariants, each mapped to a
  `scripts/verify-*.sh` script.
- `scripts/verify-all.sh` conformance suite: schema, tokens,
  frontmatter, P3, gate-categories, portability.
- `examples/walkthrough-mini-deliverable.md` dogfoods the bundle
  end-to-end with 4 families and strict P3.
- `PROVENANCE.md` distinguishes normative from non-normative files;
  `review-board/` and `docs/v1-build-plan.md` are provenance only.

Breaking changes to any template contract or to the manifest schema
will bump the major version and move the bundle to `llm-dev-v2/`.
