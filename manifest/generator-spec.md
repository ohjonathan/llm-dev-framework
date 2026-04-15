---
id: generator-spec
version: 1.0.0
role: specification
status: draft (v1: spec only; implementation deferred to v2)
---

# Deliverable-Manifest Generator — Specification

The generator consumes a deliverable manifest (YAML, validated against
`deliverable-manifest.schema.yaml`) and emits a complete orchestration-run
package: populated prompt suite, tracker rows, validation plan, branch map,
and dispatch preambles per phase. It eliminates prompt hand-cloning (P12)
and the resulting drift (hardcoded smoke assertions, stale identifiers).

**v1 ships the spec only.** No implementation. A future pass (or another
agent) implements a generator that conforms to this spec.

---

## Inputs

1. A manifest file: `deliverable-manifest.yaml` (validated against the
   schema).
2. A bundle root: path to `frameworks/llm-dev-v1/`.
3. A project-local token fill: `tokens.local.md` (or equivalent YAML).
4. An output directory.

## Outputs

The generator creates, under the output directory:

```
<out>/
├── prompts/
│   ├── phase-A-author-<family>.md           # full dispatch, tokens substituted
│   ├── phase-B-peer-<family>.md
│   ├── phase-B-alignment-<family>.md
│   ├── phase-B-adversarial-<family>.md
│   ├── phase-B-consolidate-<family>.md
│   ├── phase-C-author-<family>.md
│   ├── phase-D.2-peer-<family>.md
│   ├── phase-D.2-alignment-<family>.md
│   ├── phase-D.2-adversarial-<family>.md
│   ├── phase-D.3-consolidate-<family>.md
│   ├── phase-D.4-author-<family>.md
│   ├── phase-D.5-verifier-<family>.md       # one per verifying family
│   ├── phase-D.6-final-approval.md
│   └── phase-E-retro.md
├── tracker.md                                # initial tracker with rows keyed per phase
├── branch-map.md                             # branch + worktree plan per phase/role
├── validation-plan.sh                        # executable; one function per gate
├── dispatch-index.md                         # order and dependencies between prompts
└── manifest.resolved.yaml                    # manifest with tokens resolved, checked in for provenance
```

Each `prompts/*.md` is a dispatchable prompt: the relevant wrapping template
(03–11) composed with `02-phase-dispatch-handoff.md` and
`01-worker-session-contract.md`, with every token substituted from the
manifest and the project-local fill. A substitution pass must leave zero
`<ANGLE_UPPER>` strings remaining in a prompt, except `<FINAL_REPORT_SCHEMA>`.

---

## Substitution algorithm

1. Load manifest; validate against schema. Abort on schema error with a
   human-readable diagnostic pointing to the offending path + expected type.
2. Load token fill (project-local).
3. Build a token-resolution map:
   - Scalars from the token fill.
   - Derived tokens from the manifest (e.g., `<SCOPE_LOCK_PATHS>` ←
     `scope.allowed_paths` joined by comma).
   - Per-phase, per-role, per-family tokens (e.g., `<ARTIFACT_OUTPUT_PATHS>`
     ← `artifacts.verdict` with `<phase>`, `<family>`, `<role>` filled).
4. For each entry in `model_assignments`:
   a. Pick the wrapping template per role.
   b. Inline `01-worker-session-contract.md` into `02-phase-dispatch-handoff.md`.
   c. Append the wrapping template's body.
   d. Substitute tokens.
   e. Emit.
5. Enforce P3 (model diversity): fail if the same family holds two roles in
   one phase, or if the author family is also a reviewer in the same phase.
6. Assemble the tracker: one row per dispatched prompt, plus orchestrator
   rows for gate runs.
7. Assemble the branch map per `branch_map` plus defaults.
8. Emit `validation-plan.sh`: one shell function per `gate_prerequisites`
   item, sourced by the orchestrator at phase-close time.

---

## Invariants the generator enforces

| # | Invariant                                                                 | Failure action                      |
|---|--------------------------------------------------------------------------|-------------------------------------|
| 1 | Manifest validates against schema                                         | abort                                |
| 2 | Every required token is defined in the fill                               | abort with missing-token list        |
| 3 | No orphan tokens remain after substitution                                | abort with orphan-token list         |
| 4 | Model-diversity rule (P3) holds for every phase                           | abort with conflict report           |
| 5 | Author family does not review its own artifact (P3)                       | abort                                |
| 6 | `gate_prerequisites` has ≥10 items (P9)                                   | abort                                |
| 7 | `cli_capability_matrix` has an entry for every family used in assignments | abort                                |
| 8 | `scope.cardinality_assertions` are shell-runnable (dry-run parse OK)      | warn (does not abort)                |
| 9 | Every artifact output path is inside the project                          | abort                                |

---

## What the generator does NOT do

- Execute dispatches. The orchestrator (human or LLM loaded with
  `00-orchestrator-runbook.md`) drives the dispatches.
- Mutate the manifest. The manifest is input; `manifest.resolved.yaml` is
  a derived snapshot.
- Run tests. The validation plan is emitted as a script; the orchestrator
  runs it.
- Call LLM APIs. The generator is pure text transformation.

---

## Implementation notes (for the v2 author)

- Prefer a language with robust YAML + templating (Python + Jinja2 is a
  pragmatic default; Rust + askama also reasonable).
- Keep the templating engine strict: unknown tokens raise, not silently
  stringify.
- Unit-test with `example-manifest.yaml`: resolving it must produce the
  full output tree, and every emitted prompt must contain zero
  `<ANGLE_UPPER>` strings beyond the allowed placeholder set.
- Provide a `--dry-run` that reports the substitution plan without writing.
- Exit non-zero on any invariant violation; never partially emit.

---

## Versioning coupling

The generator targets `manifest_version: 1.0.0`. A manifest with a higher
version is rejected with a message indicating the generator version gap.
Breaking changes to the manifest schema bump the bundle to `llm-dev-v2/`
and the generator follows.
