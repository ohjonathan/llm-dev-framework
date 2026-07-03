# Phase Dispatch Handoff — V2-I94 fixture (compliant)

_A minimal handoff-preamble fragment that carries BOTH #94 point-fix
sections. `scripts/check-handoff.sh --handoff-doc <this>` MUST exit 0._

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

### Phase-C refinement section (V2-I94)

| Refinement | Pre-pivot design (spec/plan) | Post-pivot design (as shipped) | Why the pivot | Downstream impact |
| --- | --- | --- | --- | --- |
| R-1 | inline write | none — implemented as specified | n/a | none |
