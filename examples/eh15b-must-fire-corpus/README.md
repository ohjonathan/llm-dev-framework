# EH-15-B shared must-fire corpus

This directory records the EH-15-B corpus-scope rule and its first runnable
controls.

Scope is by guard class touched, not by deliverable class. A board exercises the
control for each fail-closed-critical construct the diff adds or modifies:

- `comparator/equality`
- `fail-closed input guard`
- `verify-* gate vacuity`
- `reimplemented-unit`

Docs-only and spec-only slices are exempt by construction when they touch none
of those guards. This keeps the rule mechanically inspectable from the diff
without maintaining a static exemption list.

`fixture.py` exercises the first EH-15-B fail-closed input controls folded into
the C4 shadow-equivalence helper: type/orderability checks for ordering and
recovery-state use, plus selected-field string checks before canonical JSON
serialization, plus extra-delta shape checks before caller-supplied diagnostic
deltas are appended, plus `compare_run` store-surface checks before the helper
touches `shadow_projection`, `events`, or `read_only_query`. `corpus.py`
records the trigger mapping and references the existing C4 and EH-15-A controls
that already cover the other classes.
