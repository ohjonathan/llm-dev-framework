# Phase Dispatch Handoff — V2-I94 fixture (non-compliant)

_A handoff-preamble fragment that carries the sibling-object hardening
register but DROPS the Phase-C refinement section — exactly the #94
silent-drop failure mode. `scripts/check-handoff.sh --handoff-doc <this>`
MUST fail closed (exit 1)._

### Scope lock

```
Allowed paths:      scripts/example.py
Forbidden symbols:  none
Cardinality checks: none
```

### Sibling-object hardening register (V2-I94)

| Governed object | This slice's verb | Sibling verb(s) writing the same object | Hardening obligation carried across the handoff |
| --- | --- | --- | --- |
| `.llm-dev/example.yaml` | `write_example` | none — sole writer | none — sole writer |

### Smoke checks to run before completion

```
bash -n scripts/example.py
```
