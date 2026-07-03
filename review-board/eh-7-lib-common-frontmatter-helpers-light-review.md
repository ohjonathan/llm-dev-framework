---
id: eh-7-lib-common-frontmatter-helpers-light-review
item_id: EH-7
role: light-review
tier: docs-schema-fixture-review
status: reviewed
date: 2026-07-03
---

# EH-7 Light Review - common.sh and frontmatter helpers

## Scope

Reviewed `examples/lib-common-helpers-fixture.py` at the register's docs/schema + fixture-review tier. The fixture pins `scripts/_lib/common.sh` public helper behavior and `scripts/_lib/frontmatter.py` frontmatter extraction/loading/CLI behavior for future forward-only consumers.

## Findings

| ID | Severity | Finding | Disposition |
|---|---:|---|---|
| EH7-LR-001 | Info | The fixture covers the 0/1/2 helper exit convention, caller-relative anchoring, fail-closed frontmatter parsing, and JSON CLI output. | Reviewed |
| EH7-LR-002 | Info | No module-level finding surfaced in this light review. | Reviewed |

## Evidence

- `python3 examples/lib-common-helpers-fixture.py` passed.
- `scripts/verify-all.sh` registers `lib-common-helpers-fixture.py`.

## Verdict

Reviewed
