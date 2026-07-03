---
id: eh-5-strip-comments-pins-light-review
item_id: EH-5
role: light-review
tier: lifecycle-light
status: reviewed
date: 2026-07-03
---

# EH-5 Light Review - strip_comments pins

## Scope

Reviewed `examples/strip-comments-invariant-fixture.py` at the register's lifecycle-light tier. The fixture directly imports `scripts/_lib/strip_comments.py` and pins the fail-toward-firing invariant, shell/Python/C-like comment treatment, grep `-E` parity, and error behavior that keeps ambiguous lines rather than suppressing gate hits.

## Findings

| ID | Severity | Finding | Disposition |
|---|---:|---|---|
| EH5-LR-001 | Info | The fixture exercises the intended direct-import surface and fails toward firing on ambiguous comments or grep errors. | Reviewed |
| EH5-LR-002 | Info | No module-level finding surfaced in this light review. | Reviewed |

## Evidence

- `python3 examples/strip-comments-invariant-fixture.py` passed.
- `scripts/verify-all.sh` registers `strip-comments-invariant-fixture.py`.

## Verdict

Reviewed
