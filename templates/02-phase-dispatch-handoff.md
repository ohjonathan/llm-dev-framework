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

## Provider-capacity fall-through (v1.3+)

Before invoking a worker, the orchestrator resolves the target model
for the family's dispatch. If the manifest declares
`cli_capability_matrix.<FAMILY>.fallback_models[]`, the orchestrator
tries each candidate in order and uses the first that responds:

```bash
# Pick the first responsive model from the fallback list (python3 +
# pyyaml; v1.3+ — replaces the v1.2-draft `yq -r` one-liner):
bash scripts/model-availability-probe.sh <family> \
  $(python3 -c '
import sys, yaml
m = yaml.safe_load(open(sys.argv[1]))
fam = (m.get("cli_capability_matrix") or {}).get(sys.argv[2]) or {}
for x in fam.get("fallback_models", []) or []:
    print(x)
' <manifest-path> <family>)
```

On 429 / "no capacity" / model-not-available errors during the probe,
the script falls through to the next candidate and emits the chosen
identifier to stdout. The orchestrator then invokes the family's
canonical CLI with that model (e.g., `-m <chosen-model>` for Gemini,
`--model <chosen-model>` for Codex / Claude). If no candidate
responds (exit 1), escalate per `framework.md § P3` (1h retry →
≤24h halt → documented 3-lens fallback + supplementary round).

Fall-through also applies **during** a dispatch: if the worker reports
a provider-side capacity error mid-run (Template 15 halt class
"provider-side capacity error"), the orchestrator re-runs the probe,
picks the next responsive model, and re-dispatches from the last
quiescent phase state. This converts what was a hard-blocking failure
under v1.2.0's stricter P3 (D7 FL-gemini-capacity) into graceful
degradation.

Absent `fallback_models` → no fall-through; provider-side capacity
errors hard-fail as before.

## Parallel-execution context (v1.3+)

If the dispatching deliverable declares `sibling_deliverable_ids[]`
in its manifest (v1.3+ schema field), the dispatch preamble's
Runtime-facts section MUST include a short "Parallel-execution
context" note summarizing:

- Sibling deliverable IDs + their branches
- Merge-order policy ("first to D.6 merges first" / explicit order)
- Shared-file TBD-stamp list for this deliverable
- Coordination checkpoint the worker should pause at (if any)

Full structural definition lives in `playbook.md § Parallel
execution`. The context note is adopter-authored per dispatch;
the orchestrator inlines it into Runtime facts so the worker can
reason about sibling state without reading the sibling's manifest.

When `sibling_deliverable_ids[]` is empty or absent, this section
is omitted from the preamble entirely.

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

## BEGIN DISPATCH PREAMBLE

**Deliverable:** `<DELIVERABLE_ID>`
**Phase:** `<PHASE_ID>`
**Role:** `<ROLE>`
**Family:** `<FAMILY>`

### Runtime facts (orchestrator-verified)

- Workspace: `<WORKSPACE>`
- Worktree: `<WORKTREE_ROOT>/<DELIVERABLE_ID>/<ROLE>-<FAMILY>`
- Branch: `<BRANCH_CONVENTION>` (off `<DEFAULT_BRANCH>`, clean working tree verified)
- Commit prefix: `<COMMIT_PREFIX>`
- CLI drift notes: `<CLI_DRIFT_NOTES?>`
- Preflight evidence already in the tracker: `<PREFLIGHT_EVIDENCE?>`
- Run-order notes for this dispatch: `<RUN_ORDER_NOTES?>`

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

### Evidence-label guidance

- `direct-run` — you executed the check in this session.
- `orchestrator-preflight` — the orchestrator executed it (see runtime facts).
- `static-inspection` — you inferred from the artifact, did not run.
- `not-run` — the check was not performed.

Blocking findings (if your role produces findings) require `direct-run` or
`orchestrator-preflight` with file:line citation and reproduction.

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

## Orchestrator checklist before sending

- [ ] All tokens substituted. No unresolved angle-bracket placeholders remaining except
      `<FINAL_REPORT_SCHEMA>` placeholders explicitly carried forward.
- [ ] Branch, worktree, and workspace state verified clean.
- [ ] Role-specific halt-condition entry inlined.
- [ ] Smoke checks reflect the **current** scope lock and cardinality, not
      defaults copied from a prior phase (prompts are software — P12).
- [ ] Approved reference documents exist at the cited paths.
- [ ] Tracker row for this dispatch exists with `orchestrator` owner and
      phase `<PHASE_ID>`.
