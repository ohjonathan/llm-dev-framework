---
phase: D.2
role: adversarial
family: codex
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Point-Fix Correctness Review

| ID | Location | Severity | Authority |
| --- | --- | --- | --- |
| D2-CX-007 | `examples/model-routing-neuralwatt-opencode-live-probe.py:109` | blocker | Brief/checklist: `fetch_catalog_model_ids()` must fail-open on `OSError`/`ValueError`; malformed/partial catalog fetch must not fail a leg. |

## Verdict

Request changes

D2-CX-007: `fetch_catalog_model_ids()` builds `urllib.request.Request(...)` before the `try`, so malformed `NEURALWATT_BASE_URL` values raise `ValueError` before the helper can fail-open. Repro confirmed with `NEURALWATT_BASE_URL=not-a-url` and `http://[::1`: both raise from `Request`, crashing the probe before dispatch/classification.

Required action: move `Request(...)` construction inside the existing `try` or wrap it with the same fail-open handling, returning `None` on `ValueError` so the catalog helper cannot hard-fail advisory legs.

Other checks: D2-CX-006 landed for non-list `data`; enum spelling is consistent; `bash -n`, `py_compile`, and `git diff --check` passed. The fixture run hit the documented `.claude/worktrees` containment behavior.
