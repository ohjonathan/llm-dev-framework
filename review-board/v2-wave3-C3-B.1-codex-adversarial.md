---
phase: B.1
role: adversarial
family: codex
deliverable_id: v2-wave3-c3
status: completed
---

# v2-wave3-c3 B.1 Adversarial Design Review

| ID | Severity | Dimension | Finding |
|---|---:|---|---|
| B1-1 | Blocker | §4.4 retrieval spine rule | The writer-side spine rule is only exposed as `check_chain_event_spine()` in [run_state_retrieval.py](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_retrieval.py:67); the actual public gated writer [append_event](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_store.py:768) can still admit a chain-participating `fallback_selected` without `dispatch_id`, after which retrieval silently drops it. |
| B1-2 | Blocker | §4.3 posture read-only / never silent-green | [assess_store_path](/Users/jonathanoh/Developer/workspaces/wt-c1-state/scripts/_lib/run_state_posture.py:121) opens via `RunStateStore(path)`, which creates a missing SQLite store and reports `PASS (0 run(s))`. That is neither read-only nor a safe observable posture for a missing/non-opened store. |
| OK-1 | None | §4.5 #88/#89 | #88 retrieval direction is content-hash receipt → `route_resolutions` → dispatch chain, not prompt text or `run_id`; #89 registry classifies all `run_ids()`, not just newest. |
| OK-2 | None | §4.1/§4.2 | Four-state classifier covers the tested cases, including mid-cancel crash as `recoverable-open`; forced cancel appends attempt-scoped cancel then run-terminal cancel without attempt-row restamp. |
| OK-3 | None | #93 / walls | W0-L5 check is read-only and creates no root `.framework-version`; frozen run-state schema/DDL/triggers and `route_trust.py` showed no diff; `scripts/verify-run-state.sh` passed. |

## Verdict

Request changes

Reproduction for B1-1:

```sh
python3 - <<'PY'
import sys
sys.path.insert(0, 'scripts/_lib')
from run_state_store import RunStateStore, compute_route_resolution_sha256
from run_state_retrieval import retrieve_chain
# Seeds run/dispatch/attempt/resolution, then appends fallback_selected without dispatch_id.
# Observed output:
# append_event accepted spine-less fallback_selected at sequence=2
# retrieved chain event types=['dispatch_created']
PY
```

Observed: the public writer accepts the spine-less `fallback_selected`, and retrieval drops it from the dispatch-filtered chain.  
Expected: a chain-participating `fallback_selected` / `retry_scheduled` without `dispatch_id` + `attempt_id` is rejected by the writer path, never silently admitted.

Reproduction for B1-2:

```sh
tmp=$(mktemp -u /tmp/c3-missing-posture.XXXXXX.sqlite3)
PYTHONPATH=scripts/_lib python3 scripts/_lib/run_state_posture.py "$tmp"
ls -l "$tmp"
rm -f "$tmp"
```

Observed: `posture[PASS] ... (0 run(s))` and a new SQLite file is created.  
Expected: posture assessment is read-only; a missing store must not be created or reported as complete/verified.

The aggregate verifier passing is useful regression evidence, but it currently misses these two design failures.
