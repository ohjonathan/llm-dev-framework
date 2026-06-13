---
phase: "D.2"
role: "peer"
family: "codex"
deliverable_id: "v1-12-0-lib-consolidation"
status: "completed"
---
# Peer Review — v1.12.0 Lib Consolidation

## Findings

### PEER-1 — blocker — scripts/append-supplemental-review.sh:218

A provider-equivalence table still lives outside `scripts/_lib/`, so the consolidation acceptance criterion is false. The script embeds its own `PROVIDER_EQUIVALENCE`, `provider_of`, `_equivalence_class`, and `same_provider` copy at lines 214-239, explicitly described as replicated from `verify-lifecycle.sh`.

Evidence: I ran `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts --include='*.sh'` and it returned `scripts/append-supplemental-review.sh`. The broader manifest gate `grep -rl 'PROVIDER_EQUIVALENCE = {' scripts | wc -l | tr -d ' '` returns `2`, not the expected `1`. `bash scripts/verify-all.sh` passes, which means the suite currently misses this manifest/spec cardinality failure.

### PEER-2 — nit — examples/_fixture_lib.py:16

`examples/_fixture_lib.py` introduces a shared fixture helper surface, but no fixture imports or exercises it yet. `examples/lib-primitives-fixture.py` pins the three `_lib` modules well, but the new harness helpers (`bundle_root`, `sha256_file`, `run_expect`) remain unpinned.

Evidence: `rg 'from _fixture_lib|import _fixture_lib' examples` returns no consumers, while existing fixtures still carry duplicate local root/hash helpers. This is not a behavior blocker, but one tiny self-test or first consumer would make the new fixture API concrete.

## Verdict

Request changes
