---
phase: D.2
role: adversarial
family: codex
deliverable_id: eh-1-route-trust-pins
status: completed
---

## Findings

Request changes: [examples/route-trust-derivation-fixture.py](/Users/jonathanoh/Developer/workspaces/wt-eh-ratification/examples/route-trust-derivation-fixture.py:169) has a weak pin for the overstated `first-party-native` case. The label says the overstated tier “does not become effective”, but the condition allows `effective_tier == "first-party-native"` as long as any problem is present:

```python
overstated["effective_tier"] != "first-party-native" or overstated["problems"]
```

That would pass after a semantic regression where a self-asserted route becomes strict-P3 eligible by effective tier while still emitting a diagnostic. Current `route_trust.py` derives this route as `self-asserted-router`, so the fixture should pin that exact effective tier and ineligibility.

No pin-value mismatch found against current `scripts/_lib/route_trust.py`. The native lineage pins, token discipline, attestation downgrade cases, and closed enum pins match current behavior.

No STOP/escalate module-level trust-predicate concern found. Invalid or missing attestation claims downgrade to `self-asserted-router`, and downstream verifiers check trust problems before strict-P3 acceptance.

`verify-all.sh` registration matches the fixture path and failure label.

Ran:

```sh
python3 examples/route-trust-derivation-fixture.py
```

Result: PASS.

## Verdict

Request changes

EH-1 is close, but D.2 cannot certify the fixture until the overstated stored-tier assertion becomes a real semantic pin instead of allowing `first-party-native` effective tier with problems.
