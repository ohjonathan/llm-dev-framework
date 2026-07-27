---
id: phase-dispatch-handoff
version: 1.0.0
role: meta-prompt
audience: orchestrator
required_tokens:
  - DELIVERABLE_ID
  - PHASE_ID
  - ROLE
  - FAMILY
  - WORKSPACE
  - DEFAULT_BRANCH
  - BRANCH_CONVENTION
  - WORKTREE_ROOT
  - ARTIFACT_OUTPUT_PATHS
  - SCOPE_LOCK_PATHS
  - NO_TOUCH_PATHS
  - SMOKE_CHECKS
optional_tokens:
  - DOC_INDEX_ARCHIVE
  - FORBIDDEN_SYMBOLS
  - CARDINALITY_ASSERTIONS
  - COMMIT_PREFIX
  - CLI_DRIFT_NOTES
  - PREFLIGHT_EVIDENCE
  - RUN_ORDER_NOTES
  - REFERENCE_DOCS
  - ARTIFACT_UNDER_REVIEW
  - HALT_CATALOG_BLOCK
  - MODE_LABEL
  - CLI_AGY_DISABLE
  - CLI_AGY_TIMEOUT
  - IMPLEMENTATION_SEQUENCING_NOTE
  - GOVERNED_OBJECT
  - THIS_SLICE_VERB
  - SIBLING_VERBS_OR_NONE
  - HARDENING_OBLIGATION
  - REFINEMENT_ID
  - PRE_PIVOT
  - POST_PIVOT
  - RATIONALE
  - DOWNSTREAM_IMPACT
depends_on: [00-orchestrator-runbook.md, 01-worker-session-contract.md]
---

# Phase Dispatch Handoff (Meta-Prompt)

The orchestrator emits one instance of this prompt per worker dispatch. It
composes with `01-worker-session-contract.md` (inlined) and the role-specific
reviewer/author template. Inject **runtime facts** (branch name, worktree
path, live CLI notes, corrected smoke checks, preflight evidence) so workers
do not rely on stale defaults.

## Orchestrator preflight (B.1 / D.2 launches, v1.2+)

Before dispatching the **first** worker on a B.1 or D.2 review round,
the orchestrator enumerates every model-assignments entry for the phase
and confirms all are scheduled. This catches the folio Slice-4 DC-1 /
F-045 failure mode: silently-missing review-family dispatches that
leave B.3 consolidation short a lens.

```bash
# Run at the top of a B.1 / D.2 launch (python3 + pyyaml; v1.3+ —
# replaces the v1.2 `yq` preflight, which was an undocumented
# adopter dependency per v1.2-build-retro #14):
python3 -c '
import sys, yaml
m = yaml.safe_load(open(sys.argv[1]))
for e in m.get("model_assignments", []) or []:
    if e.get("phase") == sys.argv[2]:
        print(yaml.safe_dump(e, default_flow_style=False, sort_keys=False))
' <manifest-path> <PHASE_ID>
```

Count the entries. Record each as "pending dispatch" in the tracker
with the family, role, and lens. Explicit checkpoint: **"Confirm all
assignments dispatched. Proceed?"** — halt if the dispatch queue
count does not match the python3-reported count. Only after this
checkpoint does the orchestrator start emitting per-worker
BEGIN-DISPATCH-PREAMBLE instances below.

This preflight is orchestrator-side and not inlined into worker
prompts. Workers see only the BEGIN DISPATCH PREAMBLE block that
follows.

## Provider-capacity fall-through (v1.4.1+)

`fallback_models[]` on a dispatch-intent entry is mechanically
consumed only as a **same-family/model-chain** fallback. The wrapper
tries at most two declared candidates when the primary returns a
provider-capacity signal. It now treats Gemini headless `-p`
`exit_code: 0` plus 429-pattern stderr plus non-verdict stdout as
a failed provider-capacity signal, not a clean success. A Gemini
`exit_code: 0` plus 429-pattern stderr plus verdict-shaped stdout is
classified as a recovered internal retry and does not trigger wrapper
fallback. Long prompt echoes or provider error pages are never enough
to satisfy the recovered-429 check without verdict frontmatter and a
heading. Completed Gemini external-cli results also require
verdict-shaped stdout when no 429 marker appears; empty or non-verdict
exit-0 stdout is failed evidence, not a completed review.

This does not authorize cross-family model literals. Passing a
concrete fallback model to a different provider remains rejected under
P14. Cross-family substitution still uses a new intent entry with
`expected_model: auto` as described below.

**Operational fallback under v1.3 (R-21 doctrine — see
`playbook.md § External family dispatch`).** When the P3 reviewer-
family ladder triggers (primary family fails `1h retry → ≤24h halt
→ documented fallback` per `framework.md § P3`), the orchestrator
resolves the fallback by **appending a new dispatch-intent entry**
with a distinct `dispatch_id`, the substitute family's `family` /
`expected_provider` / `expected_cli`, and `expected_model: auto`.
The original pending entry is NEVER mutated. The wrapper delegates
model selection to the substitute family's CLI default per
`framework.md § P14` Enforcement rule 1. If no substitute family
can respond, escalate per `framework.md § P3` (documented 3-lens
fallback + supplementary round).

Fall-through also applies **during** a dispatch: if the worker
reports a provider-side capacity error mid-run and same-family
wrapper fallback is absent, exhausted, or inappropriate, the
orchestrator appends a new intent entry for the substitute family
with `expected_model: auto` and re-dispatches via the wrapper. The
original entry's status records the ladder position; the substitute
entry carries the canonical verdict.

Absent `fallback_models[]` -> no same-family wrapper fallback.
Provider-side capacity errors hard-fail unless the orchestrator
authors a substitute-family intent entry.

**Retry identity rule.** A substitute-family fallback gets a new
`dispatch_id`. A same-intent redispatch may keep the same
`dispatch_id`, but every wrapper execution gets a distinct
`capture_id`; prompt, stdout, and stderr captures are named by
`capture_id`, not by bare `dispatch_id`. Do not reuse an internal
prompt target, raw-output target, stderr target, or artifact path from
a failed Gemini dispatch: headless Gemini may honor the prompt's write
target independently of the wrapper's stdout capture, and shared paths
can mutate earlier artifacts.

**Gemini stdout-first prompt rule.** Gemini dispatch prompts SHOULD ask
the reviewer to stream the final markdown report to stdout and SHOULD
explicitly say not to call `write_file`. The wrapper materializes the
artifact from raw stdout and records `artifact_source: raw_stdout`.
If a Gemini tool-written artifact already exists at the target path,
the wrapper overwrites it with stdout-canonical content and records
artifact-divergence diagnostics. For current Gemini external-cli
results, `verify-family-dispatch.sh` requires
`artifact_source: raw_stdout`, the wrapper capacity/divergence fields,
artifact bytes that match normalized raw stdout, and completed raw stdout
with frontmatter, a heading, and a `## Verdict` section naming
`Approve`, `Request changes`, `Reject`, or `Concur`. The legacy carveout
is limited to verifier-allowlisted historical result keys: result file
path, dispatch id, artifact hash, and raw-output hash must all match.

**`scripts/model-availability-probe.sh` (pre-P14 legacy).** The
probe script remains available for **same-family** capacity
checking (e.g., a Claude orchestrator probing its own fallback
aliases). Cross-provider use of the probe — passing a concrete
competitor model to the competitor CLI — violates P14 and is
rejected by `dispatch-family-review.sh`. The probe is not the v1.3
fallback mechanism; R-21 + `--model auto` is.

**v(N+1) scope.** Mechanical cross-provider fall-through (auto-
append intent entry + auto-dispatch via wrapper + per-family
availability signal) is tracked as a future item under the signal-
density lens-scaling doctrine's external-work list.

## Parallel-execution context (v1.3+)

If the dispatching deliverable declares `sibling_deliverable_ids[]`
in its manifest (v1.3+ schema field), the dispatch preamble's
Runtime-facts section MUST include a short "Parallel-execution
context" note summarizing:

- Sibling deliverable IDs + their branches
- Dedicated worktree path for this slice/session, plus the root checkout
  path marked meta/control-plane only
- Merge-order policy ("first to D.6 merges first" / explicit order)
- Shared-file TBD-stamp list for this deliverable
- Coordination checkpoint the worker should pause at (if any)

Full structural definition lives in `playbook.md § Parallel
execution`. The context note is adopter-authored per dispatch;
the orchestrator inlines it into Runtime facts so the worker can
reason about sibling state without reading the sibling's manifest.

When `sibling_deliverable_ids[]` is empty or absent, this section
is omitted from the preamble entirely.

## Lifecycle concurrency / fan-in matrix (V2-I246 / #246)

The desired shape is **parallel fan-out inside an independent wave, followed by
deterministic fan-in before the next dependent stage**. Concurrency is not a
performance preference here: a wave that is claimed concurrent and ran
sequentially is a false evidence claim, which is why the claim is now
mechanically adjudicated rather than labelled.

### Fan OUT — launch every eligible seat before awaiting any

| Stage | Seats that fan out concurrently |
|---|---|
| `-A.proposal` | the proposal-review lenses |
| `-A.triage` | peer, alignment and adversarial lenses |
| `B.1` | all non-author engineering reviewers, plus the separate Product seat when `user_facing: true` |
| `B.2` | same composition as B.1, when B.2 is declared |
| `D.2` | all non-author engineering reviewers, plus Product when required |
| `D.5` | every declared non-author verifier seat |
| Cross-deliverable Phase C | independent slices only, and only when the four-axis disjointness and dedicated-worktree rules pass |

For the strict-P3 receipt surface the mechanically governed sibling phases are
**B.1, B.2, D.2 and multi-verifier D.5**. Pre-A waves get the same orchestrator
instruction even though they are not strict-P3 receipt phases.

### Fan IN — dependent boundaries that must NOT be parallelized

| Boundary | Why it serializes |
|---|---|
| A spec authoring -> B review | B reviews a frozen artifact |
| B sibling wave -> `B.3` consolidation | consolidation reads every sibling verdict |
| approved spec -> `C` | implementation follows the reviewed design |
| `D.2` -> `D.3` | consolidation reads every D.2 verdict |
| `D.3` -> `D.4` | fixes answer preserved blockers |
| fixed target frozen -> `D.5` | verification needs an immutable target |
| terminal `D.5` -> post-board falsification | falsification attacks the terminal head |
| post-board adjudication -> `D.6` | D.6 records an adjudicated state |
| dependency / merge order across deliverables | existing ordering rules |

### The substrate mutex, and its limit

A bounded mutex may serialize seats sharing **one constrained substrate** (for
example several OpenCode/GLM calls). It MUST NOT prevent unrelated Codex,
AGY/Gemini, Claude or other independently runnable seats from starting. It is
acquired **inside the child, after launch** — never by the parent before
forking, because a parent holding the lock before backgrounding would serialize
the *launch* and destroy the property the wave exists to establish. In the usual
one-GLM-per-wave composition the mutex is never contended.

### What is never sufficient as a concurrency claim

A shared `dispatch_batch_id`; matching `(deliverable, phase, round)` labels;
overlapping prose in a verdict artifact; or a parent's own `launched_at` and
`await_started_at` stamps alone. A parent may launch A, poll A while in flight,
then launch B before A ends and satisfy every timestamp comparison. The
load-bearing evidence is the launch barrier recorded by
`scripts/dispatch-wave.sh` and adjudicated by `scripts/verify-dispatch-wave.sh`.

## Code-first sequencing context (v1.11.0+)

When the dispatching deliverable's manifest declares
`implementation_sequencing.mode: code-first-user-gated` (with
`user_gate_ref`, `implementation_ref`, and `rationale`), every
B.1 / B.2 / D.2 dispatch preamble MUST include a Runtime-facts note
(`<IMPLEMENTATION_SEQUENCING_NOTE?>`) naming `implementation_ref` and
carrying the sentence: "The artifact under review is the resolved,
runnable implementation at <implementation_ref>; review the real
diff, not only spec/override inputs."

This is SEQUENCING, not phase-skipping: every phase still runs. B.1
reviews the spec plus the implemented diff; B.2 re-reviews after the
spec incorporates B.1; Phase C becomes a reconciliation pass; D/E are
unchanged. The mode does NOT relax P3 / P9 / P10 / strict-P3.
`verify-lifecycle-claim.sh` enforces the Template-08 retro mirror
(`implementation_sequencing` + `implementation_sequencing_user_gate_ref`)
for >= 1.11.0 manifests (diagnostics: `sequencing-mirror-missing`,
`sequencing-user-gate-unattested`). Adopter evidence: company-os
pr3b2 (code-fix-then-lifecycle user-gated sequencing).

When `implementation_sequencing` is absent or `mode: spec-first`, the
note is omitted from the preamble entirely.

## Verdict-file verification (v1.3+ family-dispatch phases)

Before invoking the meta-consolidator (B.3 / D.3), the orchestrator MUST
mechanically verify that every expected family verdict exists on disk
with a matching dispatch-result entry. Orchestrator assertions like
"Codex family verdict landed" do not substitute for the filesystem
check. Run:

```bash
bash scripts/verify-family-dispatch.sh --require-complete \
  --manifest <path-to-deliverable-manifest> \
  --intent   review-board/<DELIVERABLE_ID>-dispatch-intent.yaml \
  --result   review-board/<DELIVERABLE_ID>-dispatch-result.yaml
```

`--manifest` is REQUIRED here (not optional): it activates the R30-B
`writes_files_non_interactively` ↔ receipt `artifact_source` cross-check
(v1.13.0+). Omitting it silently skips that mechanical consumer.

Any FAIL (missing artifact, provider mismatch, hash drift, pending
entry, evidence-cap violation, R30-B capability↔receipt mismatch) → HALT
the consolidation and re-dispatch the bad family. Template 06 encodes the
same check as a precondition.

**R-13 blind-review isolation (v1.13.0+).** Whenever any dispatch declares
typed `prompt_inputs` (see the Dispatch provenance contract below), the
same pre-consolidation gate MUST ALSO run `verify-blind-review.sh` — the
mechanical consumer for `prompt_inputs` is not otherwise wired into the
gate, so skipping it would leave the typed inputs declarative:

```bash
bash scripts/verify-blind-review.sh \
  --intent review-board/<DELIVERABLE_ID>-dispatch-intent.yaml \
  --result review-board/<DELIVERABLE_ID>-dispatch-result.yaml
```

An `exit 64` (reasoning laundering: an unlabelled free-form block, an
`author_reasoning` input to a non-author family, a relabelled-input hash
mismatch, or a declared block absent from the dispatched prompt) → HALT.
Passing `--result` binds each verified prompt to its receipt
`prompt_sha256`; without it the verifier emits a binding-UNVERIFIED NOTE.

Phase B, D.2, and D.5 dispatch bundles MUST pass
`verify-family-dispatch.sh --require-complete` before consolidation or
final proof. A pending result, failed non-advisory result, advisory-only
entry without a completed clean superseder, 429/non-substantive stdout,
or wrapper/intent frontmatter alone is not lifecycle role proof.

Rationale (v1.3.0 incident): the orchestrator session asserted "Codex
verdict landed" with no file on disk, and the next-phase consolidator
proceeded on that assertion. `verify-family-dispatch.sh` is the
mechanical gate that blocks this failure mode.

**Independent verification (v1.3+ R-10, P14 corollary).** The
orchestrator MUST NOT be the sole verifier of its own dispatch
integrity. Before B.3 / D.3 canonical consolidation, the output of
`verify-family-dispatch.sh --require-complete` must be confirmed by
a **non-orchestrator** agent (a Codex or Gemini session, or the
human user). The canonical verdict frontmatter records the
attestation:

```yaml
verify_family_dispatch_verified_by:
  family:                <codex | gemini | human-user>   # MUST NOT equal orchestrator family
  session_id:            <session identifier or user name>
  at:                    <ISO 8601 UTC timestamp>
  command_output_sha256: <sha256 of the captured verify-family-dispatch output>
```

Template 06 encodes the full halt-condition catalog. The field is
required whenever `dispatch-intent.yaml` is present. If
`verify_family_dispatch_verified_by.family` equals the orchestrator's
own family → HALT (self-verification does not satisfy P14's
structural-conflict remediation). Mechanical enforcement of the
halt is a v1.4 scope item; v1.3 ships the prose contract.

## Stdout-to-file redirect (v1.3+)

Some family CLIs in headless mode write the worker's final report to
stdout instead of the path named in `<ARTIFACT_OUTPUT_PATHS>` (e.g.,
gemini `-p` emits verdict text wrapped in ``` fences on stdout;
claude and codex write per the worker's explicit file-write instructions).
When the manifest declares
`cli_capability_matrix.<FAMILY>.writes_files_non_interactively: false`,
the orchestrator captures the family's stdout and redirects to the
worker's declared artifact path on the worker's behalf:

```bash
# When writes_files_non_interactively: false for <FAMILY>:
<CLI_family> "<prompt>" > "<ARTIFACT_OUTPUT_PATHS>.raw"
# Strip leading/trailing ``` fences if present:
sed -e '1{/^```/d;}' -e '${/^```$/d;}' "<ARTIFACT_OUTPUT_PATHS>.raw" \
  > "<ARTIFACT_OUTPUT_PATHS>"
rm "<ARTIFACT_OUTPUT_PATHS>.raw"
```

Workers continue to write their artifact per contract; the orchestrator
only intervenes when the family's CLI cannot write non-interactively.
Absorbs folio B-4 (stdout-worker adapter): pre-declaring the capability
on the manifest lets the dispatcher handle the redirect mechanically,
eliminating the ad-hoc sed-extract workaround observed across folio
F-015 and F-061 (2 slices).

## Dispatch provenance contract (v1.3+ — normative schema reference)

External family dispatches (any family whose CLI is NOT the Agent tool
— in practice, anything other than `claude`) require two attestation
files co-located with the deliverable's review-board:

- `<DELIVERABLE_ID>-dispatch-intent.yaml` — orchestrator writes and
  commits BEFORE any worker launches. Declarative schema:

  ```yaml
  # v1.3+ R-3 (P14): authoring_session_family documents the
  # orchestrator session's own family. Required at top level whenever
  # any dispatch carries a literal expected_model (non-'auto'). The
  # orchestrator's family MUST match the dispatch's family for any
  # literal expected_model; otherwise verify-family-dispatch.sh FAILs.
  #
  # v1.7.0+ F34 (Issue #18): authoring_session_family is now a
  # back-compat alias for ≤v1.6.2 intents. New v1.7.0 intents SHOULD
  # declare the explicit identity fields below; B8.5 hard-fails on
  # reviewer overlap with the explicit author set, while the legacy
  # proxy stays advisory-only. Setting BOTH is permitted (the explicit
  # fields take precedence).
  authoring_session_family: <codex | gemini | claude | gpt>   # optional if all expected_model are 'auto'; family:gpt + gpt-* literal may be inferred

  # v1.7.0+ F34: dispatch identity split (Issue #18). These three
  # fields separate the four identities that overload the legacy
  # `authoring_session_family` proxy:
  #   - meta_orchestrator_family — family of the orchestrator session
  #     authoring or selecting this dispatch intent. Distinct from the
  #     deliverable author (which may be a different family) and from
  #     the reviewer (dispatches[].family). MUST NOT be used as a
  #     self-review proxy.
  #   - deliverable_author_family — family of the worker that
  #     authored the artifact under review. Single-author case.
  #   - deliverable_author_families — list form for multi-author
  #     deliverables (rare; M5 fallback chain, fix-author overlap).
  #     When set, takes precedence over the single field; both may be
  #     declared for explicitness.
  # B8.5 self-review check compares dispatches[].family against the
  # union of {deliverable_author_family} ∪ deliverable_author_families.
  # Overlap → P13 Rule 2 self_review caveat required; reviewer
  # overlap with meta_orchestrator_family alone is NOT self-review.
  meta_orchestrator_family: <codex | gemini | claude> | null    # v1.7.0 optional
  deliverable_author_family: <codex | gemini | claude | claude-opus | gpt> | null  # v1.7.0 optional
  deliverable_author_families: []                               # v1.7.0 optional list of family ids

  # v1.10.3: literal expected_model pins may not span multiple
  # providers in one dispatch bundle. Split GPT/Claude/Gemini literal
  # pins into provider-specific bundles, or use expected_model: auto.

  # v1.4+ M8 (optional): repo-relative path naming the boundary root
  # for this intent's expected_artifact / dispatch-result / .prompts /
  # .raw paths. When absent, the legacy default <bundle>/review-board
  # is used (v1.3 behavior preserved). When set (e.g., deliverable
  # reviews under docs/.project-internal/reviews), all F19 / F22 / F23
  # / F25 / F26 / F27 boundary + symlink + traversal checks apply
  # identically under the configured root. The wrapper accepts a
  # matching --artifact-root CLI flag; any mismatch between CLI flag
  # and intent.artifact_root is rejected (exit 64). Intent declaration
  # is authoritative.
  artifact_root: <repo-relative path>                   # optional; see v1.4 M8 build plan
  # v1.9.2+ optional model policy copied from
  # manifest.cli_capability_matrix.<family>.model_restrictions.
  # `denied_models[]` rejects explicit fallback candidates before CLI
  # invocation. `allowed_models[]`, when non-empty, narrows explicit
  # fallback/model provenance to that exact set. Any restriction policy
  # requires a concrete primary model before provider invocation; opaque
  # delegated defaults such as `cli-default-unknown` cannot prove either
  # allow-list or deny-list compliance. Policy objects accept only
  # `denied_models` and `allowed_models`; typoed keys fail closed.
  # S1 contract gate: top-level keys remain family/provider-stem keys
  # only. Do not key model_restrictions by `serving_provider`,
  # `execution_cli`, or `wire_protocol`.
  model_restrictions:
    gemini:
      denied_models: [gemini-2.5-flash]
      allowed_models: []

  dispatches:
    - dispatch_id: <stable-id, e.g., llm-dev-v1.3.0-gemini-peer>
      family:            <codex | gemini | claude | gpt>
      role:              <exact role label; wrapper --lens MUST match this value>
      review_mode:       <focused-adversarial | full-3-lens | meta-consolidation>
      expected_provider: <codex | gemini | claude | gpt>  # native: equals family
      expected_cli:      <codex | gemini | claude | agy>  # CLI binary name; for family=gpt this MUST be 'codex' (ADR 0007 §4 substrate); for new Gemini-family work use 'agy'
      legacy_execution_cli_override_reason: <required non-empty string when manifest_version >= 1.10.1 intentionally uses expected_cli: gemini>
      expected_model:    auto                        # v1.3+ default under P14 (see below); for family=gpt MUST be a gpt-* literal
      expected_artifact: <path relative to repo root>
      evidence_cap:      <direct-run | orchestrator-preflight | static-inspection>
      prompt_mode:       <auto | full | agentic-lean>  # v2-I87 (i87-lean), OPTIONAL. auto (the default when the field is present) DERIVES the execution-envelope shape from the RESOLVED route: agentic-lean iff family=gemini + execution_cli=agy + effective evidence_cap=static-inspection, else full. full / agentic-lean force the shape. Absent = legacy behavior (no rendering, no recorded prompt_mode). When set, the dispatched prompt MUST be produced by scripts/_lib/prompt_render.py (it carries the inert renderer stamp the wrapper binds to prompt_mode_applied). Shapes only the ASK; never changes evidence cap, trust tier, countability, or certification.
      dispatch_method:   <external-cli | orchestrator-consolidation>  # default external-cli
      # v1.13.0+ R-13 (optional): typed prompt-input declaration for
      # blind-review isolation. When present on a dispatch to a NON-author
      # family, scripts/verify-blind-review.sh asserts the dispatched
      # prompt is covered by exactly these declared blocks — preventing
      # reasoning laundering (orchestrator-authored analysis passed to
      # another family's CLI under that family's name). Omit for
      # back-compat (the check is opt-in). kind: author_reasoning is
      # DISALLOWED on a dispatch to a non-author family (hard refuse,
      # exit 64). STRUCTURAL isolation only — semantic re-expression of
      # laundered reasoning is out of scope (framework.md § P3 / R-13
      # honest residual).
      prompt_inputs:
        - kind: review_input          # the diff/artifact under review (allowed)
          path: <repo-rel path to the bytes embedded verbatim in the prompt>
          sha256: sha256:<hash of those bytes>
        - kind: task_instruction      # the rubric/role prompt (allowed)
          template_id: "05"           # resolved under templates/<id>-*.md; or use `path:`
          sha256: sha256:<hash of the resolved template/rubric bytes>
        # Every large block in the prompt MUST map to a declared
        # review_input/task_instruction sha256; an unlabelled residual
        # block over --max-residual-bytes is refused as possible
        # reasoning laundering.
      # v1.4+ M5 (optional): pre-authorized substitute model chain
      # used by dispatch-family-review.sh on a detected 429 from the
      # primary invocation. Bounded at 2 fallback attempts (3 total
      # invocations including primary). Absent/empty → no fallback
      # triggers; v1.3 behavior preserved. The chain SHOULD mirror
      # the manifest's cli_capability_matrix.<family>.fallback_models
      # declaration for the dispatch's family (manifest documents;
      # intent authorizes per-dispatch). Candidates MUST be same-family
      # model literals; cross-family substitution uses a separate
      # intent entry with expected_model: auto. Candidates also MUST
      # satisfy top-level and per-dispatch `model_restrictions`.
      fallback_models: []
      # v1.9.2+ optional per-dispatch narrowing policy with the same inner shape
      # as `model_restrictions.<family>` above.
      model_restrictions:
        denied_models: []
        allowed_models: []
      # v1.4.1+ advisory/non-gating retention. Use only for contaminated
      # or failed dispatch records kept for audit after a clean replacement
      # exists. The verifier still hard-checks role identity plus provider,
      # model, executable, prompt/raw/artifact path+hash provenance, and
      # Gemini stdout-canonicality. Only terminal status/exit-code,
      # evidence-cap, and documented contamination symptoms are non-gating.
      advisory_only: false
      advisory_reason: <required when advisory_only: true>
      superseded_by_dispatch_id: <completed clean dispatch_id; required when advisory_only: true>
      # v1.4.x+ provider-unavailability substitution. Omit these
      # fields for normal and same-family advisory supersession; the
      # verifier fails same-family advisory entries that carry them.
      # Missing supersession_mode defaults to same_family for legacy
      # advisory entries. When cross-family substitution is authorized
      # after real wrapper failure, the failed entry stays advisory-only
      # and records:
      supersession_mode: same_family | cross_family_substitution
      provider_failure_class: 429_exhausted | fallback_exhausted | non_verdict_stdout | provider_cli_error | provider_unavailable | operator_aborted_after_provider_failure
      substitution_authority: <docs/logs or docs/decisions path, or recorded decision id, whose file names the failed or substitute dispatch_id>
      substitution_reason: <narrow reason naming the failed dispatch_id; not a blanket provider waiver>
      substitution_scope: single_dispatch
      # The substitute entry MUST carry at least one matching back-link:
      substituted_for_dispatch_id: <failed dispatch_id>
      failed_dispatch_ids: [<failed dispatch_id>, ...]
      status: pending
  ```

  **Role/lens invariant.** `dispatches[].role` is authoritative and
  `dispatch-family-review.sh --lens` must match it exactly. The wrapper
  refuses a dispatch before provider execution when the values differ.

  **`expected_model` discipline (v1.3+ R-2/R-3/R-9, P14).** The
  `expected_model` field should be `auto` for every cross-provider
  dispatch. Under framework.md § P14, the orchestrator may not specify
  model versions for other provider families. A literal
  `expected_model` (e.g., `o3`, `gemini-3.5-flash`) is permitted only
  when the dispatch's family equals the intent's
  `authoring_session_family` — same-family self-selection.
  `verify-family-dispatch.sh` FAILs any cross-provider literal
  (R-3, no phase-in period). The dispatch wrapper's `--model auto`
  delegates selection to the target CLI at dispatch time and records
  the resolved model post-hoc (see result schema below).

- `<DELIVERABLE_ID>-dispatch-result.yaml` — dispatch wrapper writes
  AFTER each dispatch completes. New rows are keyed by
  `(dispatch_id, capture_id)`: multiple rows may share a `dispatch_id`
  only when each has a unique `capture_id` and capture-level
  supersession leaves at most one active row. Dispatch-result rows
  supersede by `capture_id`; lifecycle receipts supersede separately
  by receipt `run_id`. Workers MAY NOT hand-author this file;
  orchestrators commit the file but MAY NOT compose its contents from
  memory. Schema (wrapper-produced fields, see
  `scripts/dispatch-family-review.sh`):

  ```yaml
  results:
    - dispatch_id:                   <matches intent>
      capture_id:                    <wrapper-generated per-execution id>
      round:                         <review round; defaults to 1 for legacy rows>
      family:                        <fam>
      actual_executed_family:        <fam>              # v1.10.3; the family that actually ran, not a predeclared fallback label
      role:                          <role>
      execution_provider:            <fam>              # MUST equal intent.expected_provider
      execution_cli:                 <cli>              # MUST equal intent.expected_cli; for family=gpt this is 'codex' (substrate)
      serving_provider:              <anthropic|google|openai|...> | null  # S1 optional: compliance/data-boundary metadata only; never cardinality
      wire_protocol:                 <anthropic-native|google-native|openai-compatible|...> | null  # S1 optional transport metadata; never cardinality
      evidence_trust_tier:           <first-party-native|attested-third-party|self-asserted-router|legacy-unattested> | null  # S1 optional stored tier; verifier derives/clamps effective tier
      route_attestation_profile_id:  <profile-id> | null  # S6a optional; verifier-matched named profile for attested-third-party only
      route_attestation_evidence:    {live_probe: {...}} | null  # S6a optional; dispatcher-produced sidecar evidence binding profile/model/hash metadata
      command_env_redacted:          {OPENAI_API_KEY: <redacted:env>, ...} | null  # S2 optional parsed env snapshot; secret keys require explicit redaction markers
      provider_config_redacted:      {...} | null  # S2 optional parsed config snapshot; verifiers reject secret-shaped values and raw secret-bearing URLs
      endpoint_origin_redacted:      true | null   # S2 default for non-first-party/router origins; raw endpoint is not stored
      endpoint_origin_hash:          sha256:<hash> | null  # S2 binds the original origin without revealing tenant/internal/region/secrets
      endpoint_origin_label:         <coarse-token> | null  # S2 coarse audit label, not a raw hostname, tenant, or region
      endpoint_origin_public:        true | null   # S2 explicit opt-out only for public non-secret HTTPS origins
      endpoint_origin_public_url:    https://<public-origin> | null  # S2 public opt-out URL; no userinfo/query/fragment/private host
      resolved_executable:           <absolute path on dispatch host>
      resolved_executable_realpath:  <symlink-resolved; basename matches wrapper allowlist regex; stem == execution_provider EXCEPT v1.6.1 F30 gpt-via-codex (stem=codex with execution_provider=gpt)>
      cli_version:                   <from --version>
      provider_probe_hash:           sha256:<hash of version/help output>
      model_id:                      <value passed to --model, or 'auto'>
      # R-9 (v1.3+): auditable selection evidence. Required whenever
      # intent.expected_model == 'auto'. Optional but recommended for
      # literal self-selection. Verifier cross-checks presence +
      # non-empty when intent expected_model: auto.
      resolved_model:                <actual model used, parsed post-dispatch; for claude, the alias passed (e.g., 'opus')>
      model_probe_command:           <exact command or description used to resolve>
      model_candidate_list:          [<candidates>]     # wrapper records full list; 'cli-config-default' for delegated
      model_selection_rule:          <claude-cli-alias-strongest | cli-config-default+post-dispatch-banner-parse | cli-config-default+post-dispatch-best-effort | same-family-literal>
      model_selection_rule_version:  v1.3.0
      command_argv_redacted:         [...]              # prompt content elided
      prompt_path:                   review-board/.prompts/<capture-id>.md    # bundle-rel (v1.3 legacy) OR <artifact_root>/.prompts/<capture-id>.md (v1.4 M8)
      prompt_sha256:                 sha256:<hash>
      stdin_path:                    review-board/.prompts/<capture-id>.md | null  # codex stdin delivery only; AGY @file delivery is null. Same frame as prompt_path.
      stdin_sha256:                  sha256:<hash> | null                         # codex stdin delivery only; AGY @file delivery is null
      exit_code:                     <0 on success>
      started_at:                    <iso-8601 UTC>
      ended_at:                      <iso-8601 UTC>
      raw_output_path:               review-board/.raw/<capture-id>.raw.txt   # bundle-rel (legacy) OR <artifact_root>/.raw/<capture-id>.raw.txt (v1.4 M8)
      stderr_path:                   review-board/.raw/<capture-id>.stderr.txt  # route-aware wrappers may use <capture-id>.stderr.redacted.txt
      # v1.4+ M5 provider-capacity fallback provenance. These fields are
      # always present. fallback_attempts[] always includes the
      # primary attempt; fallback_reason is "none" when no fallback was
      # triggered and the primary attempt succeeded. Downstream verifiers
      # hard-check these fields against the intent's same-family
      # fallback_models[] chain, require fallback attempts to be justified
      # by primary 429 stderr evidence plus primary failure or Gemini
      # stdout_substantive=false evidence, require attempt order to match
      # fallback_models[] by index without exceeding the declared chain,
      # require successful fallback attempts to carry stdout_substantive=true,
      # require matching wrapper_429_classification, and still validate
      # prompt/raw hashes against raw_output_path etc. above.
      primary_model_requested:       <model passed to primary invocation or null for CLI-default>
      model_used:                    <final model that produced the canonical raw_output_path — same as resolved_model when no fallback fired>
      fallback_candidate_chain:      [<model>, ...]                            # copy of intent.dispatches[].fallback_models
      fallback_attempts:             [{attempt, mode: primary|fallback, model_requested, exit_code, started_at, ended_at, detected_429, stderr_tail_200, stdout_substantive}]
      fallback_reason:               none | 429_on_primary_<model> | 429_no_fallback_models | 429_exhausted_after_<N>_fallbacks
      wrapper_429_classification:    none | recovered-internal-retry | failed-nonzero | failed-exit0-non-substantive | recovered-by-wrapper-fallback | failed-fallback-exhausted
      # Required when an advisory failed entry uses
      # provider_failure_class: operator_aborted_after_provider_failure.
      # aborted_by must be a stable operator id; aborted_at must be an
      # ISO-8601 timestamp within 24h of the failed attempt; reason must
      # name the failed dispatch_id.
      operator_abort_record:          {aborted_by, aborted_at, reason}
      # Optional supplemental provider-unavailable proof. When present,
      # source must be status_page|monitoring_dashboard|cli_stderr,
      # evidence_url must be http(s), and detail must name the failed
      # dispatch_id plus a concrete provider-unavailable phrase;
      # otherwise provider_unavailable must be backed by primary
      # fallback_attempts[].stderr_tail_200 evidence.
      provider_failure_evidence:      {source, detail, evidence_url}
      artifact_source:               raw_stdout | worker_file | raw_transcript_promoted  # v1.7.0 F36 adds raw_transcript_promoted
      artifact_write_conflict:       <bool; true when a pre-existing artifact differed from stdout-canonical content>
      artifact_prewrite_sha256:      sha256:<hash before stdout overwrite> | null
      raw_output_hash:               sha256:<hash>
      stderr_hash:                   sha256:<hash>
      evidence_cap:                  <cap or null>
      evidence_labels_used:          [<labels from verdict frontmatter + body>]
      evidence_cap_violations:       <int; MUST be 0 or verify-family-dispatch fails>
      prompt_mode:                   <auto | full | agentic-lean | null>  # v2-I87 (i87-lean): requested mode carried from the intent; null/absent on legacy rows
      prompt_mode_applied:           <full | agentic-lean | null>  # v2-I87: shape the wrapper derived from the resolved route and bound to the transmitted prompt's renderer stamp. ADVISORY dispatch provenance ONLY — never an evidence label, trust tier, or certification input. Absent on legacy rows.
      prompt_mode_reason:            <auto-gemini-agy-static-inspection | auto-default-full | override-full | override-agentic-lean | null>
      artifact_path:                 <matches intent.expected_artifact>
      artifact_sha256:               sha256:<hash>
      status:                        <completed | failed | shape_invalid>  # v1.7.0 F35 adds shape_invalid
      dispatch_method:               <external-cli | orchestrator-consolidation>
      test_mode:                     <bool; R-8; true only when --cli-binary + --test-mode were used>
      # v1.7.0 F36 (optional; emitted only on raw-transcript promotion).
      # When the expected artifact was missing or shape_invalid AND the
      # raw transcript was itself verdict-shaped, the wrapper atomic-
      # writes raw → artifact and records:
      raw_transcript_sha256:         sha256:<hash of raw transcript at promotion>
      promoted_artifact_sha256:      sha256:<hash of artifact post-promotion>
      recovery_caveat:               "raw_transcript_promoted: <reason summary>"
      # v1.7.0 F36 (optional; emitted whenever stderr matched a 429
      # marker and the dispatch ultimately completed with a verdict-
      # shaped artifact). Captures both Gemini's own internal-retry
      # success and the v1.7.0 shape-gated stderr-throttle recovery.
      gemini_429_caveat:             "stderr_throttle_warning"
      # v1.7.0 F37 (optional; emitted when --dispatch-batch-id or
      # --allow-sequential were passed to the wrapper).
      dispatch_batch_id:             <stable id for coordinated sibling wave> | absent
      sequential_dispatch_caveat:    {reason, timestamp} | absent
      # v1.10.1+ Issue #61: populated when a later capture supersedes
      # an older row for the same dispatch_id.
      superseded_by_capture_id:      <later capture_id> | absent
      supersedes_capture_ids:        [<older capture_id>, ...] | absent
      supersession_reason:           <human-readable reason> | absent
      superseded_at:                 <iso-8601 UTC> | absent
  ```

  **Issue #61 redispatch evidence rule (v1.10.1+).** Prompt and raw
  stdout bytes are immutable per execution; route-aware wrappers may
  record sanitized stderr artifacts instead of raw secret-like stderr.
  The wrapper always copies the prompt to `.prompts/<capture-id>.md`,
  writes stdout/stderr evidence to `.raw/<capture-id>.*`, and records
  `capture_id`, `round`, `stderr_path`, and `stderr_hash` in the result row. Legacy
  rows without `capture_id` remain valid and are interpreted as
  `capture_id == dispatch_id`, but duplicate active rows for one
  `dispatch_id` are rejected. A `superseded_by_capture_id` row must
  point at an existing capture for the same dispatch id, the target
  must back-link via `supersedes_capture_ids`, and supersession chains
  must not cycle.

  **F35 (v1.7.0) shape-invalid status.** `status: shape_invalid` is a
  new dispatch-result enum value distinct from `failed`. It signals
  that the artifact exists (or was written) but fails the shared
  strict-P3 verdict-shape predicate at
  `scripts/_lib/verdict_shape.py` — typically a summary stub
  ("I wrote the verdict to X.md"), missing frontmatter, an unsupported
  verdict vocabulary, a code-fenced wrapper, or postscript prose
  outside the artifact body. `--append-receipt` refuses to write a
  strict-P3 receipt for a shape_invalid result; the wrapper exits
  non-zero and prints the predicate's missing-fields diagnostic.

  **F36 (v1.7.0) raw-transcript promotion.** When the artifact at
  `expected_artifact` is missing or shape_invalid AND the raw
  transcript is itself verdict-shaped per the F35 predicate, the
  wrapper atomic-writes the raw transcript to the artifact path and
  records `artifact_source: raw_transcript_promoted` plus the four
  provenance fields above. This is honest recovery, not fabrication:
  the bytes on disk after promotion equal the raw transcript bytes,
  both hashes are recorded, and the recovery_caveat names the prior
  failure mode. Non-verdict raw content fails closed.

  **F37 (v1.7.0) parallel sibling-slot attestation.** When the
  orchestrator passes `--dispatch-batch-id <id>` to coordinate a
  strict-P3 sibling-slot wave (e.g., the three B.1 reviewers running
  concurrently against one spec), or `--allow-sequential <reason>` to
  authorize a sequential run, the wrapper records the corresponding
  receipt field. For `manifest_version: "1.7.0"`,
  `scripts/verify-lifecycle.sh --mode strict-p3` requires each
  strict-P3 sibling phase with more than one engineering-role receipt
  to satisfy ONE of (a) shared `dispatch_batch_id`, or (b) explicit
  `sequential_dispatch_caveat` on every receipt. Legacy ≤v1.6.2
  manifests get an informational note at most.

  **R-9 audit fields (v1.3+).** When `intent.expected_model: auto`,
  `verify-family-dispatch.sh` requires the five audit fields
  (`resolved_model`, `model_probe_command`, `model_candidate_list`,
  `model_selection_rule`, `model_selection_rule_version`) to be
  populated and non-empty. These are the auditable evidence trail
  that the wrapper delegated selection mechanically and observed the
  outcome — not a claim the orchestrator could fabricate after the
  fact. A future reviewer comparing the candidate list + selection
  rule + resolved model can reproduce the selection or identify
  drift. The `model_selection_rule_version` is bumped when the rule
  body changes so adopters can pin to a specific version's behavior.

### Ownership invariants (do not violate)

- **F34 — dispatch identity split is doctrine (v1.7.0+, Issue #18).**
  Four distinct identities ride on every dispatch and the framework
  treats them separately:
  1. `meta_orchestrator_family` — the orchestrator session authoring
     or selecting this intent. Routes dispatches. NEVER a self-review
     proxy: a Claude-authored artifact routed for review through a
     GPT-family meta-orchestrator session is NOT a self-review.
  2. `deliverable_author_family` (or `deliverable_author_families[]`)
     — the worker family that actually produced the artifact under
     review. This is the identity B8.5 compares against for true
     self-review detection.
  3. `dispatches[].family` — the reviewer/verifier family.
  4. `authoring_session_family` — legacy ≤v1.6.2 alias that
     overloaded the first two identities. Preserved as a back-compat
     proxy only; v1.7.0+ intents SHOULD declare the explicit fields.
  True self-review is `dispatches[].family ∈ {deliverable_author_family,
  *deliverable_author_families}` and requires `self_review: true` in
  the verdict frontmatter plus a matching manifest
  `self_review_caveats[]` entry. The verifier hard-fails when explicit
  identity fields are declared; legacy-only intents stay advisory so
  pre-v1.7.0 fixtures remain unchanged.
- **Orchestrator owns intent.** Writes and commits `dispatch-intent.yaml`
  before any dispatch. Never writes `dispatch-result.yaml`.
- **Wrapper writes result; verifier checks consistency (v1.3).**
  `scripts/dispatch-family-review.sh` atomically appends one entry per
  dispatch — probe hashes, argv, R-9 audit fields, file hashes, atomic
  append. `scripts/verify-family-dispatch.sh` cross-checks intent ↔
  result ↔ artifact for schema + file-hash consistency. What the
  v1.3 framework cannot mechanically prove is **provenance** — whether
  the wrapper (vs. a careful hand author) wrote a given result entry.
  A hand-authored entry with internally consistent sha256 values and
  realistic probe fields passes `--require-complete`. This is a
  consistency checker, not a cryptographic non-repudiation system.
  Tamper-evident provenance (bot-owned commit identity, signed result
  YAML, HMAC / session-key cryptographic signing) is tracked as
  R-28 / R-29 (GitHub issues #34 / #35) for v1.3.1; R-19 narrowing
  (v1.3) corrects the claim, R-28 + R-29 will close the class.

  **Residual risk (accepted for v1.3):** an orchestrator that
  controls the shell can author a `dispatch-result.yaml` entry that
  the verifier cannot distinguish from a wrapper-produced one. The
  v1.3 contract is "the result file is schema-consistent"; adopters
  should not read it as "the result file is cryptographically
  attributed to the wrapper."
- **Advisory-only dispatches remain auditable.** An intent entry may
  declare `advisory_only: true` only with a non-empty
  `advisory_reason` and `superseded_by_dispatch_id` naming a completed
  clean dispatch. `verify-family-dispatch.sh --require-complete`
  treats terminal status, exit code, evidence-cap, and documented
  contamination symptoms as non-gating for that advisory entry. It still
  hard-checks role identity, provider, CLI, model, executable, probe
  hash, prompt path/hash, raw path/hash, artifact path/existence/hash,
  Gemini raw-stdout canonicality, and result-method provenance.
  The superseding dispatch must have the same intended family, role,
  provider, CLI, model selector, evidence cap, and dispatch method; use a
  new non-advisory intent entry if the replacement relation really needs
  to change one of those dimensions. The superseding dispatch must also
  use distinct expected artifact, prompt, raw-output, and artifact result
  paths after canonical repo-relative resolution; advisory-only is not a
  waiver for lexical path aliases or path reuse.
  Advisory status is not a way to launder a fabricated provider record
  or corrupted artifact.
- **Cross-family substitution is a named provider-failure path.** Use
  `supersession_mode: cross_family_substitution` only after a real
  wrapper-dispatched provider attempt has a failed result entry with
  prompt/raw evidence and an explicit `provider_failure_class`; every
  allowed class has class-specific evidence requirements. The failed
  entry must carry `substitution_authority` that resolves to a
  `docs/logs/` or `docs/decisions/` path, or recorded decision id, whose
  file names the failed or substitute dispatch id; `substitution_reason`
  must name the failed dispatch id; and the entry must carry
  `substitution_scope: single_dispatch`.
  The substitute must be a separate non-advisory `external-cli`
  dispatch with `expected_model: auto`, a completed result, the same
  role and an evidence cap no higher than the failed attempt's cap, a
  different family/provider, at least one matching back-link to the
  failed dispatch, and distinct prompt/raw/artifact paths.
  Adversarial substitutions must also declare `authoring_session_family`
  so the provider-distinct invariant can fail closed. `verify-family-dispatch.sh
  --require-complete` reports the failed entry as superseded by
  authorized cross-family substitution; it does not hide the failure.
  This is not a permanent provider waiver and must not carry into later
  deliverables.
- **Provider/family/model-variant claims stay separate.** Provider is the
  service/product owner segment (`claude`, `gemini`, `codex`); family is
  the lifecycle label; model variant is the provider-local model/SKU.
  Same-provider variants may be recorded honestly as same-provider
  evidence, but they are not provider diversity and must not be counted
  as provider-distinct strict-P3 proof.
- **Generated intent family is canonical.** New/generated dispatch
  intents use canonical `family` values (`codex`, `gemini`, `claude`,
  `gpt`). Do not write `family: agy` (AGY is `execution_cli: agy` under
  `family: gemini`), and do not encode model/SKU variants in
  `intent.family`; put them in `expected_model` or the receipt-side
  variant field when the wrapper is invoked with `--family-as`.
- **S1 route metadata is eligibility metadata, not diversity.**
  `execution_provider` remains the wrapper-owned dispatch/provider
  contract checked against intent. Optional `serving_provider` names a
  data/compliance boundary, optional `wire_protocol` names transport
  shape, and optional `evidence_trust_tier` is verifier-derived or
  clamped for strict-P3 eligibility. Missing legacy fields display as
  `legacy-unattested` only. `serving_provider`, `execution_cli`, and
  `wire_protocol` never count for family/provider cardinality and never
  key model restrictions.
- **S2 redaction and endpoint-origin audit.** Secret-bearing env/config
  snapshots are stored only as parsed redacted structures. Accepted
  positive markers are `<redacted>`, `<redacted:env>`,
  `<redacted:secret>`, and `<secret-redacted>`; empty strings, nulls,
  omitted fields, `***`, or informal words such as `hidden` are not
  proof of redaction when a secret-bearing key is present. Non-first-
  party/router-compatible route metadata must preserve auditability
  through `serving_provider`, `endpoint_origin_label`, and
  `endpoint_origin_hash` while omitting raw endpoint origins by default.
  Operators may intentionally disclose a public non-secret endpoint only
  with `endpoint_origin_public: true`, a safe HTTPS
  `endpoint_origin_public_url`, a hash, and a coarse label.
  File-byte redaction scans are intentionally scoped to dispatch/result
  rows and receipts that carry explicit S2 route/redaction metadata, or
  whose derived route trust requires endpoint-origin audit; legacy
  evidence without S2 metadata is not retroactively scanned because
  historical review prompts may contain illustrative secret examples.
- **Round-2+ prompt artifact-path preflight.** Any redispatch with
  `--round 2` or higher must cite the current `--artifact-path` in the
  canonical prompt before dispatch. `scripts/dispatch-family-review.sh`
  fails early with `prompt-artifact-path-drift` when a later-round prompt
  still points at a stale prior-round artifact.
- **Canonical redispatch recovery.** Re-run the wrapper with
  `--round N`; verify the dispatch and lifecycle inventory; run
  `scripts/llm-dev repair-redispatch --manifest <path> --old-run-id <id>
  --new-run-id <id> --reason <text> --issue-ref <ref>
  --freeze-new-captures` only for pre-fix/shared-path histories that
  need explicit supersession and capture freezing. Do not invent hashes
  for old overwritten bytes: mark those rows/receipts superseded
  historical evidence.
- **Worker owns verdict body + verdict frontmatter.** MAY NOT write
  `execution_provider` in verdict frontmatter — that field is reserved
  for wrapper-injected provenance (v1.4). In v1.3, it must be absent.
  `verify-family-dispatch.sh` FAILS on ANY presence of
  `execution_provider` in verdict frontmatter, whether or not the
  self-reported value matches the wrapper's record. The worker's
  contract is to leave the field absent and to produce valid YAML
  mapping frontmatter; malformed or non-mapping verdict frontmatter is a
  hard verification failure, not an empty-map fallback. Leading
  whitespace before the opening `---` does not hide malformed
  frontmatter; parsing uses the same boundary accepted by the Gemini
  verdict-shape gate. The verifier
  enforces that contract without a warn-only branch.
- **Result portability.** The wrapper records repo-relative paths for
  `prompt_path`, `stdin_path` when present, `raw_output_path`, and `stderr_path` —
  prompts are copied into `review-board/.prompts/<capture-id>.md`,
  stdout/stderr land in `review-board/.raw/`, and the committed
  `dispatch-result.yaml` re-hashes identically on any checkout (CI,
  reviewer host, etc.). `resolved_executable_realpath` is host-local
  by definition; `verify-family-dispatch.sh` enforces only portable
  checks on it (basename regex + stem) by default, with `--host-audit`
  opting into a same-host file-exists audit.
- **No simulation.** The Agent tool executes Claude, period. Spawning
  an Agent subagent with `family: gemini` or `family: codex` labels
  produces Claude output with foreign labels — zero provider-diversity
  signal. `dispatch-family-review.sh` refuses `--family gemini` when
  `command -v gemini` resolves to a wrapper whose basename is not
  `gemini`.

### Executable resolution — consistency, not provenance (v1.3)

Scope-accurate doctrine for the CLI-resolution layer (R-18
narrowing of CX-B1 / ADV-01):

The wrapper confirms a **provider-named executable on PATH** by:

1. Resolving the CLI via `command -v <family>`.
2. Canonicalizing via `os.path.realpath` to strip symlinks.
3. Matching the realpath basename against the
   `{codex, gemini, claude}` allowlist regex (F1).
   Version-manager installs whose provider-named executable points at
   a version-numbered realpath (for example Claude Code) may instead
   satisfy the allowlist with the provider-named executable basename;
   the versioned realpath is still recorded.
4. Asserting the accepted basename stem equals `--family` (F1 / symlink-
   provider-mismatch).

This is **consistency-verified**, not **provenance-authenticated**.
The wrapper proves that *a binary with a provider-shaped name
resolved by PATH ran*. It does NOT prove that the binary was the
genuine provider CLI. A malicious or stale shell-script shim named
`gemini` earlier on `PATH` — emitting a plausible `--version` and
a `model:` stderr line — passes every v1.3 check.

**Residual risk (accepted for v1.3):** the class of same-name-shim
PATH bypass (Codex CX-B1 direct-run; Gemini ADV-01 static-inspection)
remains open. The v1.3 contract says "provider-named executable
ran"; it does NOT say "the real provider CLI ran." Adopters should
not over-read the attestation.

**v1.3.1 closure (tracked as R-27, issue #33):** mechanical provider
authentication beyond basename. Candidates: per-family `--version`
signature check against a pinned regex in `cli_capability_matrix`,
trusted executable-path policy, signed CI dispatch attestations.
Until R-27 lands, the attestation is consistency-only and adopters
relying on the diversity signal must treat PATH hygiene as
out-of-band adopter responsibility.

### Wrapper invocation

```bash
bash scripts/dispatch-family-review.sh \
  --family       <fam>                     \
  --lens         <exact intent.role>        \
  --prompt-file  <path>                    \
  --model        <model-id>                \
  --dispatch-id  <matches intent>          \
  --artifact-path <path>                   \
  --intent-file  review-board/<DELIVERABLE_ID>-dispatch-intent.yaml \
  --result-file  review-board/<DELIVERABLE_ID>-dispatch-result.yaml
```

The wrapper resolves the CLI via `command -v`, checks the realpath
basename against the allowlist `{codex, gemini, claude}`, probes the
version, invokes the CLI, captures raw output, hashes everything,
scans the verdict for evidence-cap violations, and appends the result
entry atomically. It refuses provider mismatch (e.g., `--family gemini`
when the resolved binary basename is `claude`).

For Gemini, stdout is the canonical artifact source. The prompt should
avoid "write exactly one file" language and should not ask Gemini to
use `write_file`; the wrapper writes the artifact from raw stdout
after the CLI exits and records any collision with a pre-existing
tool-written artifact. The streamed markdown must include verdict
frontmatter, an H1 heading (`# ...`), and a `## Verdict` section; completed Gemini
reviews with empty or non-verdict stdout are failed evidence.

### v1.7.0 wrapper flags (F37 — parallel sibling-slot attestation)

```bash
bash scripts/dispatch-family-review.sh \
  ... (existing flags) ... \
  --dispatch-batch-id <stable-id>          # F37 (Issue #16) — required for
                                           # `manifest_version: "1.7.0"`
                                           # strict-P3 sibling phases with
                                           # >1 engineering-role slot
                                           # unless --allow-sequential is
                                           # used.
  --allow-sequential <reason>              # F37 — opt-in authorization
                                           # for sequential execution or
                                           # a one-slot retry. Records
                                           # `sequential_dispatch_caveat:
                                           # {reason, timestamp}` on the
                                           # receipt.
```

Orchestrators coordinating a strict-P3 sibling wave (e.g., the three
B.1 reviewers running concurrently against one spec) pass the same
`--dispatch-batch-id <id>` to every sibling invocation. The wrapper
records the id on both `dispatch-result.yaml` and (when
`--append-receipt`) the lifecycle receipt; `verify-lifecycle.sh
--mode strict-p3` for v1.7.0 manifests requires either a shared batch
id across all sibling receipts OR an explicit
`sequential_dispatch_caveat` on every one. **DOCS-TRUTH CORRECTION (V2-I246 / #246).** v1.10.3 receipts used to
auto-fill a *deterministic* batch id `auto-<deliverable>-<phase>-round-<n>`
for B.1/B.2/D.2/D.5 when neither flag was present. That id was
**byte-identical across separate sequential invocations**, so two
independent sequential runs collided on one batch id and falsely
satisfied this very attestation. PR #259 replaced it with a
**per-invocation wave nonce**, so an auto id can no longer link separate
invocations. Only an explicit parent-supplied `--dispatch-batch-id` links
true siblings.

**Use the canonical parent command.** `scripts/dispatch-wave.sh`
(`seal` -> `preflight` -> `launch` -> `finalize`) allocates the shared batch
id, validates every child intent before the first provider call, starts
every eligible seat before awaiting any, and authors one hash-bound
wave ledger that `scripts/verify-dispatch-wave.sh` adjudicates. Prefer it
over hand-assembled background shell commands: a hand-assembled wave can
prove overlap at best, never launch-all-before-await.

### GPT (Codex substrate) final-message contract (F36, v1.7.0)

GPT-family dispatches run through the Codex CLI substrate (ADR 0007
§4) with `--output-last-message <artifact-path>`. When the local Codex
CLI advertises `code_mode_host` (0.143+), the wrapper adds `--disable
code_mode_host` before the normal non-interactive flags; older supported
CLIs predate that host and retain the prior argv. Disabling the
asynchronous host prevents it from racing the final-message artifact.
The final assistant message MUST BE the markdown artifact body itself
— not a summary, not a path announcement, not surrounding
meta-commentary. The wrapper treats anything else as a summary stub
and rejects it under the F35 shape gate (artifact_status: shape_invalid)
before any strict-P3 receipt is appended.

✅ Acceptable final assistant message:
```markdown
---
id: <dispatch-id>
deliverable_id: <DELIVERABLE_ID>
phase: B.1
role: adversarial
family: gpt
status: completed
---

# Adversarial review — <DELIVERABLE_ID> B.1 (gpt)

## Summary
...

## Verdict
Approve
```

❌ Rejected: "I wrote the verdict to `review-board/...md`." (summary stub)
❌ Rejected: backtick-fenced wrapper around the artifact
❌ Rejected: explanatory prose before or after the artifact

If the assistant final message is a summary stub but the raw
transcript itself contains a verdict-shaped artifact, the wrapper's
F36 raw-transcript promotion path will atomic-write the raw
transcript to the artifact path and record provenance fields
(`artifact_source: raw_transcript_promoted`, `raw_transcript_sha256`,
`promoted_artifact_sha256`, `recovery_caveat`). Non-verdict raw
content fails closed — the wrapper does NOT fabricate.

### Gemini stdout-only contract (F36, v1.7.0)

Gemini dispatches must stream the markdown artifact to stdout only.
The prompt MUST forbid:

- `write_file` or any other tool/file write (the wrapper writes the
  artifact from stdout; a tool-written artifact will conflict);
- code fences wrapping the artifact (the wrapper strips a single
  opening ```lang fence and a trailing ``` fence at the
  stdout-to-artifact write step; nested fences inside the artifact
  body are preserved);
- unsupported verdict vocabulary outside {`Approve`,
  `Request changes`, `Reject`, `Concur`};
- postscript commentary outside the artifact body.

A verdict-shaped Gemini stdout passes even when stderr contains a
recoverable 429 marker — the wrapper records
`gemini_429_caveat: stderr_throttle_warning` and proceeds (F36
stderr-throttle shape-gating). Empty stdout, prompt echoes, fenced-
only meta-commentary, or missing frontmatter still fail closed.

### Verdict artifact shape contract (F35) — canonical (v1.11.0+)

The expected-shape contract is owned by
`verdict_shape.expected_shape_contract()` in
`scripts/_lib/verdict_shape.py`. The six requirements, quoted
verbatim (callers number them):

1. leading YAML frontmatter fenced by --- lines
2. frontmatter keys phase, role, family, deliverable_id, status
   (non-empty strings)
3. status is completed or approved
4. at least one ATX heading (# ...) outside frontmatter
   [with require_h1 (Gemini): at least one H1 heading (# ...)
   outside frontmatter]
5. a ## Verdict heading
6. first non-blank line under ## Verdict is the BARE verdict word:
   Approve | Request changes | Reject | Concur — no label prefix,
   no punctuation, no Verified

Two retro-derived prompt-author MUSTs (company-os Phase E retros):

- Gemini prompts MUST instruct the worker to stream FRONTMATTER +
  H1 + body to stdout — a bare `# Title` without frontmatter is
  rejected as `shape_invalid` (one adopter re-dispatch lost to
  exactly this).
- Every review prompt MUST pin the `## Verdict` heading's first
  non-blank line to a bare verdict word — labeled lines
  (`Verdict: Approve`) and `Verified` are rejected by name (one
  B.1 codex re-dispatch lost).

Preflight a candidate artifact (or stdout via `-`) with
`scripts/llm-dev lint-artifact [--family <fam>] [<path>|-]` before
re-dispatch; `--family gemini` implies the require-h1 variant. The
dispatch wrapper prints this contract block on every `shape_invalid`
failure and a one-line expected-shape note at dispatch start.

### Gemini-via-AGY substrate exception (Slice 1 of v1.10.0)

AGY (Antigravity) is an execution CLI substrate for Gemini-family
work — it is **not** a separate review family. A Gemini-family
dispatch routed through AGY records `execution_cli: agy` on its
result while keeping `family: gemini` and
`provider_equivalence_class: google`. Strict-P3 diversity is counted
by family/provider, so AGY and the Gemini CLI cannot double-count as
two separate Google-family providers. This mirrors the GPT-via-Codex
substrate contract above.

Post-cutoff operational note: after June 18, 2026, new
consumer/free Google-family work should use AGY. Gemini CLI remains
valid for legacy, enterprise, paid, and API-key entitled contexts,
but it is no longer general consumer/free fallback guidance.

Ordinary Gemini-family dispatch remains Gemini-default through Slice
3; the default flip from Gemini CLI to AGY lands in Slice 4 only
after the F1–F17 fixture matrix and direct AGY probes are complete.
Slice 1 makes AGY visible (probe row, manifest schema branch,
operator tokens), not preferred.

Intent — Gemini-family dispatch opting into AGY substrate:

```yaml
dispatches:
  - dispatch_id: <DELIVERABLE_ID>-D.2-gemini-adversarial
    family: gemini
    expected_provider: gemini
    expected_cli: agy
    expected_model: auto
```

Wrapper-produced result:

```yaml
results:
  - dispatch_id: <DELIVERABLE_ID>-D.2-gemini-adversarial
    family: gemini
    execution_provider: gemini
    execution_cli: agy
    resolved_executable_realpath: /path/to/agy
    cli_version: <observed stable AGY version; 1.1.1+ required>
    credential_class: consumer
```

Wrapper-owned argv only. Operators do not pass arbitrary AGY flags
through the dispatch interface; the wrapper supplies `--sandbox`,
`--print-timeout <value>`, and `--print @<canonical-prompt-file>`
(from `<CLI_AGY_TIMEOUT?>`) with stdin detached.
The wrapper rejects `--dangerously-skip-permissions`, prompt-mode
aliases (`--prompt`, `--prompt-interactive`), and background or
task-resume modes (architecture § 5).

Kill switch: `LLM_DEV_AGY_DISABLE=1` (`<CLI_AGY_DISABLE?>`) forces
Gemini CLI for Google-family dispatch even when AGY is healthy. F14
proves the switch in Slice 1; Slice 4 re-executes it against the
post-flip default-resolution code path.

Version-signature: AGY-routed dispatches use
`cli_capability_matrix.gemini.execution_clis.agy.expected_version_regex`
under the R-27 lookup. The family-level Gemini CLI regex is not a
valid AGY fallback; an AGY-routed dispatch without an AGY regex
branch fails closed with `cli-version-signature-mismatch`.

Credential provenance: AGY records non-secret observation metadata
only (`credential_class`, `observable`, `source`, `secrets_stored:
false`). Tokens, account identifiers, refresh tokens, and email
addresses are never stored. When `model_restrictions` are active for
this family.execution_cli, `credential_class: unknown` fails closed
with `credential-class-unobservable-under-restrictions` before
dispatch (F16).

### Gemini-via-AGY dispatch contract (Slice 2 of v1.10.0)

Slice 2 wires the explicit AGY dispatch path into
`scripts/dispatch-family-review.sh` and the narrow substrate
exception into `scripts/verify-family-dispatch.sh`. Operator
interface and result-field contract for AGY-routed dispatches:

```
bash scripts/dispatch-family-review.sh \
  --family gemini --expected-cli agy \
  --lens <role> --dispatch-id <id> \
  --prompt-file <path> --intent-file <path> --result-file <path> \
  --artifact-path <path>
```

Without `--expected-cli agy`, `--family gemini` continues to select
Gemini CLI. AGY is opt-in in Slice 2; the default flip is Slice 4.
With `--expected-cli agy`, the wrapper:

- constructs argv itself as `agy [--log-file review-board/.raw/<capture-id>.agy.log]
  --sandbox --print-timeout <duration> --print @<canonical-prompt-file>
  </dev/null`; it requires stable AGY `1.1.1+`, passes no prompt body in
  argv, and operators may set `<CLI_AGY_TIMEOUT?>` via
  `LLM_DEV_AGY_TIMEOUT` (default `10m`);
- refuses `--dangerously-skip-permissions`, interactive prompt
  flags, background/task-resume modes, and operator argv that
  removes `--sandbox`, `--print`, or `--print-timeout`;
- treats AGY as `writes_files_non_interactively: false` — stdout is
  captured and the verdict artifact is written through the existing
  wrapper-controlled path;
- scans **both** stdout and stderr for timeout, rate-limit, auth-
  broken, sandbox-refused, interactive-prompt, and non-verdict
  shapes, hard-failing the dispatch even when AGY exits 0;
- halts with `expected-cli-unavailable` when intent declares
  `expected_cli: agy` and AGY is missing, broken, or kill-switched
  (`LLM_DEV_AGY_DISABLE` non-empty) — silent fallback to Gemini CLI
  is refused for an `expected_cli: agy` intent;
- halts with `credential-class-unobservable-under-restrictions` when
  active `model_restrictions` declare a denied/allowed set and AGY
  cannot observe a concrete credential class.

AGY result entries record, in addition to the legacy dispatch-
provenance fields:

| Field | Meaning |
| --- | --- |
| `execution_cli: agy` | substrate (with `family: gemini`) |
| `gemini_via_agy_substrate: true` | wrapper attestation that the AGY substrate path ran |
| `prompt_path` / `prompt_sha256` | canonical payload provenance bound to `--print @<prompt_path>` |
| `stdin_path` / `stdin_sha256` | null for AGY file-reference delivery because stdin is detached |
| `credential_class` | `consumer` \| `enterprise` \| `unknown` (no secrets) |
| `intent_model_restrictions` | merged policy snapshot keyed by `family.execution_cli` |
| `raw_stdout_normalized_path` | DC-19 canonical-stdout path (present only when normalization changed content) |
| `raw_stdout_normalized_sha256` | hash of the normalized stdout (paired with the path) |
| `agy_transcript_final_*` | Issue #212 terminal-sidecar provenance, present only for a verified multiplexed AGY transport recovery |
| `agy_dispatch_fatal_class` | `timeout` \| `rate-limit` \| `auth-or-sandbox-or-interactive` when a fatal class fired |

`resolved_model` is recorded as `cli-default-unknown` because AGY
1.0.x does not banner a stable model identifier. Under active
`model_restrictions`, the verifier rejects `cli-default-unknown`
per `model_restriction_problem`; before Slice 4, ordinary AGY
dispatch must use `--model auto` and intents that need a concrete
model must declare it in `allowed_models` so the pre-invocation
preflight can refuse the opaque default.

#### DC-19 canonical stdout-path rule

When the F35/F36 single-outer-Markdown-fence normalization strips
content, the wrapper writes the normalized output to
`raw_stdout_normalized_path` and keeps the unchanged raw bytes at
`raw_stdout_path`. Receipts retain **both** paths. The verdict-
shape gate reads `raw_stdout_normalized_path` when present;
otherwise it reads `raw_stdout_path`. Receipt and artifact hashes
bind the wrapper-written artifact produced from the canonical
verdict content. Raw AGY stdout and raw Gemini CLI stdout do NOT
need byte-for-byte hash equivalence across execution CLIs (F12).

#### Issue #212 transcript-final sidecar rule

AGY may multiplex planner narration and a final model response in one print
stream. The wrapper keeps that raw stdout unchanged. It may set
`artifact_source: agy_transcript_final` only after a wrapper-owned AGY log
binds a conversation, a fresh no-symlink `transcript_full.jsonl` exactly
reconstructs raw stdout, and its sole terminal tool-call-free model response
passes F35 plus exact intent frontmatter binding. The wrapper writes that
terminal response to a hash-bound `.raw` sidecar and copies those exact bytes
to the verdict artifact. The verifier replays the raw/sidecar suffix relation
without reading host state. This is not a preamble strip; any missing,
ambiguous, stale, malformed, mismatched, or non-F35 evidence fails closed.

#### Verifier exception (G-scope-1.5)

`scripts/verify-family-dispatch.sh` widens the executable allowlist
to include `agy` only to support the narrow
`is_gemini_via_agy_substrate` predicate. The predicate requires the
dispatch to HONESTLY pre-declare the cross-substrate combination in
BOTH intent (`family: gemini`, `expected_provider: gemini`,
`expected_cli: agy`) AND result (`family: gemini`,
`execution_provider: gemini`, `execution_cli: agy`), AND the
realpath stem must be exactly `agy`. Any other stem/family/provider
combination is rejected. `family: agy` is rejected at the top of
the dispatch loop regardless of other fields (F8b). AGY and Gemini
CLI never count as separate strict-P3 provider families. G-scope-1
is retired for v1.10.0 and replaced by G-scope-1.5: future verifier
edits must cite a named substrate exception schema and fixture
matrix (F8a/F8b are the current pair).

### OpenCode advisory route substrate (S3/S4a/S4)

OpenCode is supported only as an advisory OpenAI-compatible
execution CLI substrate. It is never a review family, never a
strict-P3 lineage slot, and never a provider-cardinality source.
Do not write `family: opencode`, `family: neuralwatt`,
`expected_provider: opencode`, or `cli_capability_matrix.opencode`.
Capability overrides belong under
the real model family, for example
`cli_capability_matrix.glm.execution_clis.opencode` or
`cli_capability_matrix.qwen.execution_clis.opencode`.

The accepted S3 GLM/Z.ai regression tuple is:

```yaml
family: glm
expected_provider: glm
expected_cli: opencode
expected_model: <logical-glm-model-id>
advisory_only: true
advisory_mode: route
serving_provider: <zai|neuralwatt|...>
wire_protocol: openai-compatible
evidence_trust_tier: self-asserted-router
opencode_model_ref: <provider/model>
endpoint_origin_label: <coarse-token>
```

The accepted S4a Neuralwatt/Qwen advisory tuple is (model id must be a
CURRENTLY SERVED catalog entry — the NeuralWatt catalog is dynamic and
has retired earlier pins such as `Qwen/Qwen3-Coder-480B-A35B-Instruct`;
keep this example synchronized with the live-probe default):

```yaml
family: qwen
expected_provider: qwen
expected_cli: opencode
expected_model: qwen3.5-397b
advisory_only: true
advisory_mode: route
serving_provider: neuralwatt
wire_protocol: openai-compatible
evidence_trust_tier: self-asserted-router
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/qwen3.5-397b
opencode_base_url_env: NEURALWATT_BASE_URL
opencode_api_key_env: NEURALWATT_API_KEY
endpoint_origin_label: neuralwatt
```

The accepted S4 Neuralwatt/GLM advisory tuple is:

```yaml
family: glm
expected_provider: glm
expected_cli: opencode
expected_model: glm-5.2
advisory_only: true
advisory_mode: route
serving_provider: neuralwatt
wire_protocol: openai-compatible
evidence_trust_tier: self-asserted-router
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/glm-5.2
opencode_base_url_env: NEURALWATT_BASE_URL
opencode_api_key_env: NEURALWATT_API_KEY
endpoint_origin_label: neuralwatt
```

The accepted S6a Neuralwatt/GLM attested tuple is deliberately narrower
than the S4 advisory tuple:

```yaml
family: glm
expected_provider: glm
expected_cli: opencode
expected_model: glm-5.2
serving_provider: neuralwatt
wire_protocol: openai-compatible
evidence_trust_tier: attested-third-party
route_attestation_profile_id: neuralwatt-opencode-glm-5-2-v1
opencode_provider_id: neuralwatt
opencode_model_ref: neuralwatt/glm-5.2
opencode_base_url_env: NEURALWATT_BASE_URL
opencode_api_key_env: NEURALWATT_API_KEY
endpoint_origin_label: neuralwatt
```

S6a does not promote generic OpenAI-compatible routes. A stored
`evidence_trust_tier: attested-third-party` is strict-P3 eligible only
when the verifier matches `route_attestation_profile_id` against
`manifest/route-attestation-profiles.yaml`, validates the exact tuple,
checks redacted Neuralwatt env/config metadata, and binds
`route_attestation_evidence.live_probe` to an adopter-root-relative
live-probe sidecar by path/hash. The sidecar is produced by
`dispatch-family-review.sh` during the same completed capture; the
sidecar and row must both bind the same producer, status, profile id,
family, model id, artifact source, captured_at, prompt hash, and
artifact hash. This is local
hash-consistency evidence, not a signed attestation envelope. Claude
Code Router remains lower-trust unless a future named profile explicitly
attests it.

The wrapper owns argv and invokes:

```text
opencode run --model <provider/model-id> --dir <repo-root> <prompt>
```

It passes isolated inline `OPENCODE_CONFIG_CONTENT` for the selected
provider/model. Config values must reference env vars such as
`OPENCODE_BASE_URL`/`OPENCODE_API_KEY` for generic fixtures or
`NEURALWATT_BASE_URL`/`NEURALWATT_API_KEY` for the S4a/S4 Neuralwatt
route; receipts may record only redacted env/config metadata plus
endpoint hash/label audit data. Raw API keys, bearer tokens,
secret-bearing endpoint URLs, stderr leaks, raw-output leaks, prompt
leaks, or artifact leaks fail closed.

`opencode_model_ref` is `<provider>/<model-id>`. The provider segment
must match `opencode_provider_id`; the model id must match the declared
family lineage. S4a accepts safe slash-separated Neuralwatt Qwen model
ids after the provider prefix (the historical
`neuralwatt/Qwen/Qwen3-Coder-480B-A35B-Instruct` form — that specific
model has since left the catalog; current flat ids look like
`neuralwatt/qwen3.5-397b`). S4 GLM accepts the
provider/model wrapper `neuralwatt/glm-5.2`, but the GLM model segment
itself must remain a clean GLM id without slash-separated provider or
family laundering.

OpenCode stdout is captured and promoted through the existing
verdict-shape gate. Non-verdict stdout fails closed even if the
process exits 0. Failed S3/S4a/S4 dispatches must classify into one of:
`missing-auth`, `auth-401-403`, `not-found-404`, `rate-limit-429`,
`server-5xx`, `local-cli-error`, `sandbox-filesystem-denied`,
`timeout`, or `malformed-output`. The enum is CLOSED: an unknown class
fails the verifier closed, and the producer collapses an unrecognized
value to `malformed-output`.

`local-cli-error` marks a LOCAL OpenCode CLI/runtime fault (for
example a corrupt local opencode data dir failing sqlite migrations at
startup) and takes precedence over the HTTP-status classes, so a local
fault is never misattributed to the upstream provider as `server-5xx`.

`sandbox-filesystem-denied` (issue #205) marks the other LOCAL substrate
fault: OpenCode was denied opening **its own** `opencode.log` inside this
capture's `XDG_DATA_HOME` and died before any upstream request existed. It
is claimed **only** by a whole-line open-denial signature on the child's
**stderr** whose path is **exactly this capture's generated**
`XDG_DATA_HOME/opencode/log/opencode.log` spelling (lexical or resolved,
compared exactly — case-insensitivity applies only to the diagnostic words).
The line grammar is structurally local, portable, and fixed:

```
[ label ":" ] FileSystem.open ( <this capture's exact literal> ) [ (ws|":") errno-phrase ]
```

The optional label is `unknown`, `error`, `fatal`, or a POSIX errno name, and
must be **colon-delimited** (a label concatenated to `FileSystem.open` is not
accepted). The optional trailing errno phrase is exactly one of five fixed,
case-insensitive phrases — `permission denied`, `operation not permitted`,
`read-only file system`, `access denied`, `no such file or directory` — and
nothing else, separated from the closing paren by **at least one horizontal
whitespace character or an optionally-spaced colon** (a phrase concatenated
directly to the paren does not match). The vocabulary is **not** derived from the host's errno/strerror
table, so the classifier is not OS-dependent and never admits a
network/provider phrase such as `connection refused`. A bare `FileSystem.open`,
another file, an adjacent directory name, a `.bak` suffix, cross-line tokens,
stdout prose, an HTTP/JSON envelope on the same line (before **or after** the
closing paren), a bare errno name after the paren, a valid phrase followed by
extra words, arbitrary trailing prose, plain stderr prose, and a **foreign
root** all keep their existing class — an
`… (…/opencode.log) HTTP 503 service unavailable` line stays `server-5xx`.
Precedence, per attempt and before the 429/capacity retry decision:
strong Bun/SQLite markers (`local-cli-error`) first, then this signature,
then the unchanged generic classes:

1. `local-cli-error`
2. `sandbox-filesystem-denied`
3. `rate-limit-429`
4. `auth-401-403`
5. `not-found-404`
6. `server-5xx`
7. `timeout`
8. `missing-auth`
9. `malformed-output`

**Either** local class suppresses wrapper fallback, **per attempt**: a bound
class on the primary opens no chain, and a class bound on a fallback attempt can
never be accepted as success — not even when that attempt exits 0 with
verdict-shaped stdout — and stops every later fallback attempt. Otherwise the
existing fallback behavior, and the existing `fallback_reason` codes, are
unchanged.

### OpenCode capture runtime root (issue #205)

Every OpenCode capture gets ONE private, wrapper-owned, writable runtime root
(`tempfile.mkdtemp` under a validated absolute temp parent, mode `0700`,
identity recorded) holding distinct `XDG_DATA_HOME` and `XDG_STATE_HOME`
children. It is scoped to the OpenCode `--version` probe and every existing
primary/fallback attempt of that capture, reused across them, and never shared
across captures. The **only** child-environment rebinding is `XDG_DATA_HOME`
and `XDG_STATE_HOME`: the wrapper does not set, clear, or rebind `HOME`,
`XDG_CONFIG_HOME`, or `XDG_CACHE_HOME`, and the existing argv, inline config,
prompt, and model fallback are unchanged.

Each invocation is supervised in a fresh process group/session by
`scripts/_lib/opencode_capture.py`. Two states are defined, and **neither
proves tree-wide descendant termination**: `managed-group-drained` (the
original process group returns `ESRCH`) and `capture-stable` (pipe EOF +
direct-child reap + matched nonce acknowledgement + `ESRCH`). Classification,
sanitization, and persistence happen **only after** `capture-stable`, from one
wrapper-owned post-capture snapshot; an escaped descendant retaining a capture
pipe prevents EOF, so the wrapper **fails closed** with no capture-derived
persistence. A detached descendant that closes the pipes but retains an XDG
path is an explicit residual risk. Spool handling (unlinked before spawn, mode
`0600`, `FD_CLOEXEC`, non-inheritable, no pathname in argv or the environment)
is **defense in depth, not a same-UID boundary**: on hosts permitting
cross-process descriptor access a hostile same-UID escaped descendant may still
reach an open spool descriptor. Runtime cleanup is identity-checked, fd-rooted,
no-follow, and **best-effort** — it aborts and leaves residue on ambiguity,
repopulation, or a non-empty directory, and best-effort residue may remain.

Before persistence, every spelling of the generated root (lexical, realpath,
JSON-escaped, `file://`, and the bare sentinel) is replaced with
`<redacted:runtime-root>` across the captures, the `--version` probe output,
the supervisor diagnostics, raw sidecars, stderr tails, result/receipt
metadata, wrapper logs, and route-attestation evidence; every capture-derived
hash is computed over the sanitized bytes. The raw snapshot is read **only** to
choose the closed-enum failure class, and **only that enum value** persists —
never a raw byte, root spelling, path, excerpt, diagnostic, or
pre-sanitization hash. Model-written `worker_file`/F38 artifact bytes stay
OUTSIDE the capture sanitizer and keep their exact-byte integrity bindings;
F36 is capture-derived, so it consumes the **sanitized** stdout snapshot and
for root-bearing captures its persisted bytes and hashes **intentionally
differ**.

The producer emits both exact redacted markers —
`XDG_DATA_HOME: "<redacted>"` and `XDG_STATE_HOME: "<redacted>"` — in
`command_env_redacted` on every newly produced OpenCode result and appended
receipt. `scripts/verify-family-dispatch.sh` enforces pair atomicity and exact
values whenever either key is present, on **result rows and on appended receipt
rows alike**: receipt rows are read from the manifest-declared
`lifecycle_receipt_inventory_path` when `--manifest` is supplied (the strict
lifecycle call path always supplies it) and are scoped to the dispatch ids of the
bundle under verification. Once the manifest **declares** that path the check
**fails closed** — an inventory that does not resolve to an existing file, that
cannot be read or parsed, whose root is not a mapping, or that carries no
`receipts` list is a violation, never a skip. Without `--manifest`, or without
the field, behavior is unchanged. Rows carrying neither key remain
historical-compatible (no age discriminator exists and none is added). The
generated path is never persisted in YAML, raw captures, stderr tails, receipts,
route-attestation evidence, or logs.

`scripts/verify-family-dispatch.sh` widens the executable allowlist
to include `opencode` only for the named
`opencode_advisory_route` predicate: intent/result must declare
`family: glm` or `family: qwen`,
`expected_cli`/`execution_cli: opencode`,
`advisory_mode: route`, `wire_protocol: openai-compatible`,
`evidence_trust_tier: self-asserted-router`, endpoint audit
metadata, and a realpath stem of exactly `opencode`. Qwen routes must
also declare `serving_provider: neuralwatt`,
`opencode_provider_id: neuralwatt`, `opencode_base_url_env:
NEURALWATT_BASE_URL`, and `opencode_api_key_env:
NEURALWATT_API_KEY`. GLM routes claiming Neuralwatt must also declare
`serving_provider: neuralwatt`, `opencode_provider_id: neuralwatt`,
`opencode_base_url_env: NEURALWATT_BASE_URL`, `opencode_api_key_env:
NEURALWATT_API_KEY`, `endpoint_origin_label: neuralwatt`, and matching
`provider_config_redacted` metadata. Any
`first-party-native` OpenCode receipt, missing trust tier, missing
endpoint audit, non-advisory strict entry, `family: opencode`, or
`family: neuralwatt` fails closed.

### Gemini-via-AGY default flip (Slice 5 of v1.10.0)

Slice 5 lands the v1.10.0 default flip from Gemini CLI to AGY for
ordinary Google-family dispatch under the narrow AGY → Gemini intent
fallback contract documented in
[`docs/specs/v1.10.0-agy-fallback-contract-spec.md`](../docs/specs/v1.10.0-agy-fallback-contract-spec.md).
The contract closes Finding F-FALLBACK from PR #46 (Slice 4) by adding
an optional dispatch-intent block (`execution_cli_fallback`) and five
result-side fields (`preferred_execution_cli`,
`fallback_from_execution_cli`, `fallback_policy_applied`,
`fallback_reason_code`, `fallback_reason_detail`) that let the
verifier mechanically distinguish a policy-authorized fallback from an
undeclared mismatch.

**Resolution chain (Slice 5).**

```text
kill switch forced Gemini ->
  healthy AGY ->
    policy-authorized Gemini fallback ->
      halt expected-cli-unavailable | no-google-family-cli-available
```

**Current behavior (intent-driven).**

- The wrapper consults `intent.expected_cli` first. When the intent
  declares `expected_cli: agy`, the AGY substrate is selected even
  without `--expected-cli agy` on the command line. For
  `manifest_version: "1.10.1"` and newer, generated Gemini-family
  dispatch intent entries MUST declare `expected_cli: agy`. Intentional
  direct Gemini CLI dispatch must declare `expected_cli: gemini` plus a
  non-empty `legacy_execution_cli_override_reason`; omitting
  `expected_cli` or using Gemini-direct without the reason fails with
  `legacy-gemini-without-override`.
- Legacy pre-v1.10.1 intents that declare `expected_cli: gemini` (or
  omit the field entirely) continue to dispatch through Gemini CLI under
  the legacy path. After June 18, 2026, this preserves schema/runtime
  compatibility but only remains operational for legacy, enterprise,
  paid, or API-key entitled Gemini CLI contexts.
- Explicit `--expected-cli agy` runs AGY when healthy. When AGY is
  unhealthy and the dispatch intent declares an
  `execution_cli_fallback` policy that permits `gemini` and the
  classified reason code, the wrapper falls back to Gemini CLI and
  emits the five fallback-tracking fields. Without policy, the wrapper
  halts `expected-cli-unavailable` (legacy Slice 1–4 behavior).
- `LLM_DEV_AGY_DISABLE=1` (`<CLI_AGY_DISABLE?>`) routes default
  Gemini-family dispatch to Gemini CLI with
  `fallback_reason_code: agy-disabled` when intent policy permits the
  code, otherwise halts `expected-cli-unavailable`. Use this as an
  entitled legacy rollback control, not a consumer/free post-cutoff
  fallback.
- AGY + Gemini CLI continue to count as one google/gemini provider
  slot. There is no `family: agy`, no `cli_capability_matrix.agy`.
  Antigravity plugins, plugin install/import inventory, skill
  activation, hook output, and runtime overlay artifacts (Slice 3)
  remain `evidence_role: none`.

**Intent shape with fallback policy.**

```yaml
dispatches:
  - dispatch_id: <deliverable>-D.2-gemini-adversarial
    family: gemini
    expected_provider: gemini
    expected_cli: agy
    expected_model: auto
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

For intentional Gemini-direct dispatch on new AGY-aware work:

```yaml
manifest_version: "1.10.1"
dispatches:
  - dispatch_id: <deliverable>-B.1-gemini-peer
    family: gemini
    expected_provider: gemini
    expected_cli: gemini
    legacy_execution_cli_override_reason: "Pinned legacy Gemini CLI for <narrow reason>."
```

**Result shape under fallback.**

```yaml
results:
  - dispatch_id: <deliverable>-D.2-gemini-adversarial
    family: gemini
    execution_provider: gemini
    execution_cli: gemini             # actual CLI that ran
    expected_cli: agy                 # mirrors intent.expected_cli
    preferred_execution_cli: agy
    fallback_from_execution_cli: agy
    fallback_policy_applied: true
    fallback_reason_code: agy-missing
    fallback_reason_detail: "command -v agy returned empty"
```

**Operational guidance.**

- When `result.fallback_policy_applied: true` AND `intent` declares no
  `execution_cli_fallback` policy, the verifier rejects the receipt
  (no laundering forged receipts into the new contract).
- Active `model_restrictions` continue to fail closed under fallback.
  The `intent_model_restrictions` snapshot is keyed on the intent's
  `expected_cli` (the preferred CLI), so a restricted AGY context is
  not laundered into an unrestricted Gemini result. F25 fixture
  exercises this guard.
- `allowed_reason_codes` is a closed enum
  (`agy-missing`, `agy-flag-drift`, `agy-auth-unobservable`,
  `agy-disabled`, `agy-unhealthy`); unknown codes fail verifier
  validation.
- `allowed_clis` must be exactly `[gemini]` under v1.10.0. Cross-
  provider fallback (codex, claude, gpt, or `family: agy`) is
  rejected at intent-parse time. F23 fixture exercises this guard. A
  Gemini fallback record is honest provenance; it does not make
  retired consumer/free Gemini CLI credentials serve requests after
  June 18, 2026.

**Fixture coverage.** F18 (AGY default happy path), F19 (AGY unhealthy
with policy), F20 (AGY unhealthy without policy halts), F21 (kill
switch with policy), F22 (explicit legacy Gemini), F23 (forged cross-
provider fallback rejected), F24 (reason-code mismatch), F25 (active
restrictions fail closed under fallback). F4 (`gemini-fallback`) is
reframed to prove the explicit `--expected-cli gemini` override path;
F14 (`agy-kill-switch`) is re-executed against the Slice 5 post-flip
code path; F17 (`expected-cli-unavailable`) is narrowed to halts that
occur only when intent declares no fallback policy.

### Wrapper rejection diagnostics (F35, v1.7.0)

When the wrapper rejects an artifact at the F35 shape gate or refuses
to append a strict-P3 receipt, it prints the predicate's
missing-fields diagnostic — e.g.:

```
dispatch-family-review: refusing --append-receipt — F35 shape gate:
  artifact at review-board/foo-B.1-gpt-adversarial.md is not
  verdict-shaped (missing opening `---` frontmatter fence | missing
  `## Verdict` section | first non-blank line under `## Verdict` is
  not in vocabulary {Approve | Request changes | Reject | Concur})
    Strict-P3 receipts attest verdict-shaped evidence only. Fix the
    worker output (Template 02 § GPT/Gemini output contracts) and
    re-dispatch, or use scripts/llm-dev verify-lifecycle
    --explain-recovery for raw-transcript-promotion candidacy.
```

The predicate lives in `scripts/_lib/verdict_shape.py` and is the
single source of truth used by the dispatcher (pre-receipt gate +
raw-transcript promotion + Gemini 429 shape-gating) and by
`verify-lifecycle.sh --explain-recovery` (failure classification).
Adopters MUST NOT fork the predicate; if a new edge case needs
handling, file an issue and extend the shared module.

### Orchestrator-consolidation entries (exception to wrapper-owned rule)

Family consolidation verdicts MAY be produced by the orchestrator
directly (no separate CLI dispatch) when the family has only a single
lens or when the orchestrator assembles the family verdict from
already-verified lens artifacts. Such entries declare
`dispatch_method: orchestrator-consolidation` in both intent and
result. The result entry for orchestrator-consolidation is
orchestrator-authored (not wrapper-produced) but still atomic —
append via file edit with a commit message citing the lens artifacts
consumed. `verify-family-dispatch.sh` skips provider/CLI/executable
checks on orchestrator-consolidation entries but still enforces
artifact presence + hash match.

This schema is the **normative reference** for dispatch provenance
fields. The manifest schema (`manifest/deliverable-manifest.schema.yaml`)
validates adopter manifests, not verdict artifacts; the
dispatch-intent/result structure is schema-by-convention anchored
here. `verify-family-dispatch.sh` is the mechanical enforcement.

## BEGIN DISPATCH PREAMBLE

**Deliverable:** `<DELIVERABLE_ID>`
**Phase:** `<PHASE_ID>`
**Role:** `<ROLE>`
**Family:** `<FAMILY>`
**Mode:** `<MODE_LABEL>`   <!-- one of: framework lifecycle | outside-framework direct implementation | product-recovery review -->

### Runtime facts (orchestrator-verified)

- Workspace: `<WORKSPACE>`
- Worktree: `<WORKTREE_ROOT>/<DELIVERABLE_ID>/<ROLE>-<FAMILY>`
- Branch: `<BRANCH_CONVENTION>` (off `<DEFAULT_BRANCH>`, clean working tree verified)
- Commit prefix: `<COMMIT_PREFIX>`
- CLI drift notes: `<CLI_DRIFT_NOTES?>`
- Preflight evidence already in the tracker: `<PREFLIGHT_EVIDENCE?>`
- Run-order notes for this dispatch: `<RUN_ORDER_NOTES?>`
- Implementation-sequencing note (v1.11.0+; required when the manifest
  declares `implementation_sequencing.mode: code-first-user-gated` —
  see § Code-first sequencing context): `<IMPLEMENTATION_SEQUENCING_NOTE?>`

### Worktree isolation

If any other slice/session may be active, do not use the shared/root
checkout for implementation or board execution. The root checkout
`<WORKSPACE>` is meta/control-plane only for this slice. Use this dedicated
slice worktree:

```
<WORKTREE_ROOT>/<DELIVERABLE_ID>/<ROLE>-<FAMILY>
```

- Do not run `git checkout` or `git switch` in the shared/root checkout.
- Before long-running board dispatch, provider-limited fallback, rebase,
  push/force-push, or lifecycle verification, run
  `git status --short --branch` and confirm this worktree is on the expected
  branch/head (`<BRANCH_CONVENTION>`).
- If the expected worktree does not exist, halt or create/request it with
  `git worktree add`; do not substitute the shared/root checkout.
- Lock files may help coordinate operators, but dedicated worktrees are the
  concurrency boundary.

### Read before acting (in order)

1. `framework.md` (doctrine; skim principles P1–P12)
2. `01-worker-session-contract.md` (inlined below)
3. The role-specific wrapping template, picked from `<ROLE>`:
   - `03` peer (B/D)  ·  `04` alignment (B/D)  ·  `05` adversarial (B/D)
   - `06` meta-consolidator (B.3, D.3)  ·  `07` final-approval gate (D.6)
   - `08` retrospective (E)  ·  `09` incident postmortem (ad hoc)
   - `11` continuation prompt (resume after halt)
   - `12` spec author (A)  ·  `13` implementation author (C)
   - `14` fix-summary author (D.4)  ·  `15` verifier (D.5)
   - **v1.1 additions:** `16` proposal reviewer (`-A.proposal`) ·
     `17` triage author (`-A.triage`) ·
     `18` validation-run author (`-A.validation`) ·
     `19` product reviewer (B.1 / B.2 / D.2 when `user_facing: true`)
   - **v1.3 additions:** external family dispatch requires a
     `<DELIVERABLE_ID>-dispatch-intent.yaml` committed before worker
     launch (see § Dispatch provenance contract above) and MUST be
     invoked via `scripts/dispatch-family-review.sh`. Agent-tool
     dispatch remains Claude-only.
4. Approved reference documents: `<REFERENCE_DOCS?>`
5. Artifact under review or spec under implementation: `<ARTIFACT_UNDER_REVIEW?>`

### Allowed writes (exclusive)

```
<ARTIFACT_OUTPUT_PATHS>
```

### No-touch paths

```
<NO_TOUCH_PATHS>
```

### Scope lock

```
Allowed paths:      <SCOPE_LOCK_PATHS>
Forbidden symbols:  <FORBIDDEN_SYMBOLS>
Cardinality checks: <CARDINALITY_ASSERTIONS>
```

### Sibling-object hardening register (V2-I94)

_(Carries the sibling-object hardening scope that #94 identified as
silently dropped across slice handoffs. The "governed object" is the
file/field/schema this slice writes; a **sibling verb** is any OTHER
operation — in this slice or a sibling slice — that writes the SAME
governed object. Selection state without this register is what let
one slice harden a write path while a sibling verb re-opened it.)_

For each governed object this slice writes, list the sibling verbs that
write the same object and the hardening obligation each inherits. If the
slice writes no shared governed object, state `none — sole writer` so the
absence is a recorded decision, not a dropped section.

| Governed object | This slice's verb | Sibling verb(s) writing the same object | Hardening obligation carried across the handoff |
| --- | --- | --- | --- |
| `<GOVERNED_OBJECT>` | `<THIS_SLICE_VERB>` | `<SIBLING_VERBS_OR_NONE>` | `<HARDENING_OBLIGATION>` |

- If a sibling verb lives in another slice's worktree, name the slice's
  `deliverable_id` so the reciprocal register can be cross-checked at
  0-setup (see § Parallel-execution context above).
- A `none — sole writer` row is only valid when the scope lock proves
  exclusivity; if a forbidden-path or cardinality assertion would be
  violated by a sibling verb, that verb belongs in this register.

### Phase-C refinement section (V2-I94)

_(Carries mid-build Phase-C architectural pivots that #94 identified as
silently dropped across slice handoffs. A Phase-C author who refines the
approach after Phase A/B — a changed interface, a dropped sub-approach, a
narrowed scope — must record the pivot here so the downstream reviewer
and any sibling/continuation slice inherit the CURRENT design, not the
pre-pivot spec.)_

Record every mid-build refinement to the Phase-A/B design that survives
into the shipped implementation. If Phase C implemented the spec without
deviation, state `none — implemented as specified` so the absence is a
recorded decision, not a dropped section.

| Refinement | Pre-pivot design (spec/plan) | Post-pivot design (as shipped) | Why the pivot | Downstream impact |
| --- | --- | --- | --- | --- |
| `<REFINEMENT_ID>` | `<PRE_PIVOT>` | `<POST_PIVOT>` | `<RATIONALE>` | `<DOWNSTREAM_IMPACT>` |

- A pivot that changes a reviewed interface or a scope-lock path MUST
  cite the tracker row that authorizes it; an unauthorized mid-build
  pivot is a scope transition, not a refinement (see § Allowed mode
  transitions below).
- The **route-state carryover** (consuming `route_resolution` records so
  selection state survives the handoff) is **Wave 3** and is explicitly
  NOT part of this section; do not add a route-state row here.

### Smoke checks to run before completion

```
<SMOKE_CHECKS>
```

### Halt conditions for `<ROLE>`

`<HALT_CATALOG_BLOCK>`

(The orchestrator or generator substitutes this token with the exact
subsection text from `01-worker-session-contract.md`'s role-specific
halt-condition catalog, keyed by `<ROLE>`. If the role is not present in
the catalog, dispatch is invalid — the catalog must be updated in a
separate pass first; do not mutate templates at dispatch time.)

### Allowed mode transitions

The dispatch preamble's `**Mode:**` field is the canonical mode label for
this dispatch. Mid-deliverable mode changes follow these rules
(framework.md § Canonical lifecycle mode labels + § P18):

- `framework lifecycle` → `outside-framework direct implementation`:
  requires HALT + user authorization. The orchestrator records the
  authorization in the tracker as `orchestrator-preflight` evidence
  with the user's directive quoted verbatim.
- `outside-framework direct implementation` → `framework lifecycle`:
  requires HALT + Phase A re-dispatch. Pre-existing code/tests do not
  satisfy Phase A's "spec authored under Template 12" requirement; a
  new spec must run.
- `product-recovery review` is its own track. Transitions in or out
  require HALT + user authorization with explicit recovery-plan
  citation.

`MODE_LABEL` defaults to `framework lifecycle` for v1.4.1+ adopters when
the orchestrator does not declare it explicitly; legacy adopters see
this default rather than a hard break. The default is documentation-only
— the verifier still requires the retro / archive-log / postmortem to
declare its `mode_label` directly in the body schema.

`verify-lifecycle-claim.sh --allow-warn` is available only for
`provider-limited-review-exception`. The lifecycle block must name that
exception, set `certification: warning-only`, cite explicit user
authorization, preserve the strict-P3 gap, include caveat text that
strict P3 is not certified, and cite completed wrapper dispatch bundles.
Non-exception warnings remain failures.

### Evidence-label guidance

- `direct-run` — you executed the check in this session.
- `orchestrator-preflight` — the orchestrator executed it (see runtime facts).
- `static-inspection` — you inferred from the artifact, did not run.
- `not-run` — the check was not performed.

Blocking findings (if your role produces findings) require `direct-run` or
`orchestrator-preflight` with file:line citation and reproduction.

When prompt prose discusses evidence-label names as labels rather than
claiming evidence, fence the literal label names in inline code spans.
For example, write "`static-inspection` cap; `direct-run` not
permitted." The wrapper and verifier strip inline code spans before
body-label scanning; unfenced higher-cap label tokens in a reviewer
artifact still count as evidence claims.

### Provider-behavior monitoring

When a Gemini headless dispatch triggers the W1 recurrence pattern
(429/capacity exhaustion, stdout/artifact divergence, or repeated
non-verdict stdout), capture full stderr, raw stdout, wrapper
result entry, artifact bytes/hash, dispatch timing, effective auth
tier, and any available `/stats model` output before relying on Gemini
for another gating review. Open a tooling investigation first; a clean
superseding dispatch may proceed only after the contaminated entry is
marked advisory-only with the fields above.

### Session archive

At session end, run `<DOC_INDEX_ARCHIVE>` if defined, then emit the final
report per the wrapping template's `<FINAL_REPORT_SCHEMA>`.

---

## Inlined worker session contract

_(Verbatim paste of `01-worker-session-contract.md`'s BEGIN/END block with
tokens substituted.)_

---

## Wrapping template body

_(Paste the body of the role-specific template per the picker in
"Read before acting" §3 above. v1.0 reviewer/consolidator/gate
templates: `03`, `04`, `05`, `06`, `07`, `08`, `09`, `11`. v1.0
end-to-end author templates: `12`, `13`, `14`, `15`. v1.1 pre-A and
Product templates: `16`, `17`, `18`, `19`.)_

## END DISPATCH PREAMBLE

---

## Strict-P3 hard-required phases at a glance (v1.7.1+)

The strict-P3 receipt contract requires hash-bound proof for THREE
phases and three roles. Confirm before dispatching:

| Phase | Hard-required role(s) | What counts as proof |
| --- | --- | --- |
| **B.1** | engineering review: `peer`, `alignment`, `adversarial` | One receipt per `(B.1, role, family)` tuple |
| **D.2** | engineering review: `peer`, `alignment`, `adversarial` | One receipt per `(D.2, role, family)` tuple |
| **D.5** | `verifier` | One receipt per family with `role: verifier` |

- **B.3 / D.3 absence** is permitted only when the manifest declares
  `consolidation_mode: fast-path` (orchestrator consolidates directly
  on unanimous rounds; see [`playbook.md`](../playbook.md) §
  Orchestrator consolidation fast-path).
- **D.6 final approval is separate** from family-dispatch evidence. The
  D.6 gate confirms the receipts exist and pass; it cannot substitute
  for them.
- The receipt schema restricts the `phase` field to
  `{B.1, B.2, D.2, D.5}` ([`manifest/lifecycle-receipt-inventory.schema.yaml`](../manifest/lifecycle-receipt-inventory.schema.yaml));
  B.2 is genuinely optional.

For `manifest_version: "1.7.1"`, `verify-lifecycle.sh --mode strict-p3`
emits per-phase named diagnostics naming exactly which phase is
absent (B.1 / D.2 / D.5) and what receipt category satisfies it.

## Orchestrator checklist before sending

- [ ] All tokens substituted. No unresolved angle-bracket placeholders remaining except
      `<FINAL_REPORT_SCHEMA>` placeholders explicitly carried forward.
- [ ] Branch, worktree, and workspace state verified clean.
- [ ] Worktree isolation section present when any sibling slice/session may
      be active: root checkout meta/control-plane only, dedicated slice
      worktree named, `git checkout` / `git switch` forbidden in the shared
      checkout, and `git status --short --branch` required before long-running
      board/fallback/rebase/push/lifecycle verification.
- [ ] Role-specific halt-condition entry inlined.
- [ ] Smoke checks reflect the **current** scope lock and cardinality, not
      defaults copied from a prior phase (prompts are software — P12).
- [ ] Approved reference documents exist at the cited paths.
- [ ] Tracker row for this dispatch exists with `orchestrator` owner and
      phase `<PHASE_ID>`.
- [ ] (v1.7.1+) Manifest stamps `manifest_version: "1.7.1"` and the
      B.1 / D.2 / D.5 phases are declared in `model_assignments` (see
      "Strict-P3 hard-required phases at a glance" above).
- [ ] (v1.7.1+) Artifact paths in the dispatch intent / CLI flags
      resolve inside the adopter repo and (in adopter mode) NOT under
      the framework submodule. The dispatcher pre-flight enforces this
      automatically; if you see a `adopter-root containment: refusing`
      diagnostic, fix the manifest rather than papering over.
- [ ] (v1.11.0+) gate_env preflight green:
      `bash scripts/verify-gate-environment.sh --manifest <m>`
      (required vars exported or defaults accepted).
- [ ] (v1.11.0+) Before the D.6 dispatch:
      `scripts/llm-dev gate-preflight <m>` run by the orchestrator;
      scope-category grep gates green (unit tests do not execute
      manifest gate greps).
