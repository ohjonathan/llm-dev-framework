---
id: eh-6-fallback-enum-drift-pins-light-review
item_id: EH-6
role: light-review
tier: fixture-review
status: reviewed
date: 2026-07-03
---

# EH-6 Light Review - fallback enum drift pins

## Scope

Reviewed `examples/fallback-enum-drift-fixture.py` at the register's fixture-review tier. The fixture extracts the fallback reason-code enum from `scripts/dispatch-family-review.sh` and `scripts/verify-family-dispatch.sh`, compares the two live sources, and checks that the canonical fallback contract spec names each enum member.

## Findings

| ID | Severity | Finding | Disposition |
|---|---:|---|---|
| EH6-LR-001 | Info | The fixture uses live source extraction instead of copying the enum, so drift is mechanically detected. | Reviewed |
| EH6-LR-002 | Info | No module-level finding surfaced in this light review. | Reviewed |

## Evidence

- `python3 examples/fallback-enum-drift-fixture.py` passed.
- `scripts/verify-all.sh` registers `fallback-enum-drift-fixture.py`.

## Verdict

Reviewed
