# v2 Wave 0 Board D — verify-all.sh registration note

Board D ships one verifier (`scripts/verify-capability.sh`) plus two
fail-closed fixtures. This note gives the orchestrator the exact
`scripts/verify-all.sh` snippets to hand-merge. **Do NOT edit
`verify-all.sh` from a worker worktree** — the orchestrator merges these.

All three deliverables already pass from the worktree root:

```
python3 examples/v2-wave0-capability-no-promote-fixture.py   # exit 0
python3 examples/v2-wave0-identity-lookup-fixture.py         # exit 0
bash    scripts/verify-capability.sh                         # exit 0
```

## 1. Register `verify-capability.sh` in the `checks=( ... )` array

`verify-capability.sh` honors the verify-all exit-2 = skip contract (it
exits 2 when `python3` / `check-jsonschema` is absent), so it belongs in
the top-of-file `checks=()` array that the `for c in "${checks[@]}"` loop
runs. Add it alongside the other schema/firewall verifiers, e.g. right
after `"verify-schema.sh"`:

```bash
checks=(
  "verify-schema.sh"
  "verify-capability.sh"   # v2 Wave 0 Board D — capability firewall (schema + SC-2/SC-9 fixtures)
  "verify-tokens.sh"
  # ... existing entries unchanged ...
)
```

No further block is needed for the verifier itself — the array loop
already prints `::: verify-capability.sh :::` and routes exit 2 to
`skipped` and any other non-zero to `failed`.

## 2. Register the two `.py` fixtures as `:::` body blocks

The fixtures are also run directly (the same dual-coverage pattern used by
`route-profile-fixture.py` and `model-routing-strict-p3-attestation-fixture.py`,
which appear both behind their `.sh` and as standalone `:::` blocks).
Place these two new blocks next to the existing model-routing fixture
blocks (e.g. immediately after the `route-profile-fixture.py` block near
line ~969), following the established body-block shape:

```bash
echo "::: v2-wave0-capability-no-promote-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-capability-no-promote-fixture.py"; then
  :
else
  failed+=("v2-wave0-capability-no-promote-fixture.py")
fi
echo

echo "::: v2-wave0-identity-lookup-fixture.py :::"
if python3 "$bundle/examples/v2-wave0-identity-lookup-fixture.py"; then
  :
else
  failed+=("v2-wave0-identity-lookup-fixture.py")
fi
echo
```

## Notes for the merge

- These fixtures are FAIL-CLOSED: each exits nonzero if the capability
  firewall is broken (verified by mutating a throwaway copy of
  `scripts/_lib/route_trust.py` to promote tiers — both fixtures failed
  as expected; the real engine was never touched).
- `verify-capability.sh` re-runs both fixtures internally, so the array
  entry alone covers them; the two standalone `:::` blocks are the
  belt-and-suspenders direct-run coverage that matches house convention.
  The orchestrator may register only the array entry if it prefers single
  coverage, but the existing pattern registers both.
- No engine, schema, or `verify-all.sh` edits were made by this worker.
