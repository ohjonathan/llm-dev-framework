---
id: log_20260617_review-fsm-automation-fit
type: log
status: active
event_type: exploration
source: codex
branch: main
created: 2026-06-17
concepts:
  - fsm
  - adaptive-governance
  - workflow-automation
---

# review-fsm-automation-fit

## Objective
Review the external `ohjonathan/fsm` seed repository as a candidate direction
for automating `llm-dev-framework` lifecycle execution with a finite state
machine.

## Findings
- Ontos activation was usable with warnings; current context map reports 150
  tracked docs.
- The FSM seed implements a small durable workflow kernel: persisted workflow
  instances, transition validation, idempotency keys, retry caps, approval-gate
  waits, dispatch-result recording, and artifact/context references.
- The seed's `vibing_dev_lifecycle` maps closely to the framework's existing
  A/B/C/D/E phase flow and includes `fix_loop`, verification, final approval,
  and retrospective steps.
- The current `v1.12.0-dynamic-workflow-substrate` draft in this repo treats
  automation substrates as non-evidence unless they drive existing
  hash-bound dispatch receipts. That doctrine should govern FSM adoption too.
- The seed intentionally excludes RPC, wire formats, distributed scheduling,
  adapters, UI, and direct `llm-dev-framework` integration, so it should not be
  treated as the automation product yet.

## Conclusions
- The FSM idea is directionally strong as the durable control plane for
  lifecycle automation.
- The next useful step is not a broad rewrite. It is a thin integration slice:
  model framework phases and gates as FSM definitions, bind waits to existing
  manifest/dispatch/receipt/verifier artifacts, and preserve strict-P3 evidence
  semantics outside the FSM itself.
- FSM state should record orchestration progress and references. It should not
  become proof of review, D.5 verification, D.6 approval, or merge authority.

## Next Steps
- Draft an `llm-dev-framework` FSM adoption spec that distinguishes control
  state from evidentiary state.
- Add workflow-definition schema or fixtures for the current phase machine,
  including pre-A variants and code-first sequencing.
- Prototype a local adapter that starts an instance, emits the next
  dispatch/gate action, observes existing dispatch results, and resumes after
  interruption.
- Keep the first pilot read/write-bounded and non-automerge; require existing
  `verify-family-dispatch.sh`, `verify-lifecycle.sh`, and D.6 gates to remain
  authoritative.

## Testing
- Ran `PYTHONPATH=src python3 -m fsm.cli demo --db /tmp/fsm-seed-demo-review.sqlite3`
  in the temporary FSM checkout; the demo reached `completed` /
  `closed_success`.
- Attempted `python -m pytest`, but `python` was unavailable in the shell.
- Attempted `python3 -m pytest`, but `pytest` is not installed in this
  environment.
