---
phase: D.2
role: adversarial
family: codex
deliverable_id: mr-local-cli-class-fix
status: completed
---

# D.2 Adversarial Review

| id | location | severity | authority |
|---|---|---:|---|
| D2-CX-006 | `examples/model-routing-neuralwatt-opencode-live-probe.py:121` | blocker | Checklist 4; brief contract that catalog fetch is fail-open and partial/malformed catalog must not fail a leg |

## Verdict

Request changes

D2-CX-006: `fetch_catalog_model_ids()` can still hard-fail the probe on malformed catalog shape. `json.load()` may succeed, but if the payload is `{"data": 123}`, the set comprehension iterates a non-iterable integer and raises `TypeError`, escaping `fetch_catalog_model_ids()` before either leg runs. I reproduced this directly against the function.

Required action: treat non-list/non-iterable `data` as unparseable and return `None`, or broaden the parser guard/catch so malformed catalog schema fails open. The catalog path must not turn advisory model-discovery into a hard verify-all failure.

Checks run: `bash -n` passed for both shell scripts, `git diff --check` passed, `py_compile` passed. The full opencode fixture hit the documented `.claude/worktrees` containment failure.
