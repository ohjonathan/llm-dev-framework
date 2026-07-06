---
id: log_20260705_v2-i96-goal-card-pr-feedback-hardening
type: log
status: active
event_type: fix
source: codex
branch: v2/v2i96-goalcard
created: 2026-07-05
---

# V2-I96 goal-card PR feedback hardening

## Summary

Reviewed the latest PR feedback for V2-I96 goal cards and used it to harden
the persisted-card boundary verifier. The feedback identified concrete bypasses
in the regex guard for comma/run-on punctuation, YAML frontmatter smuggling, and
asymmetric claim ordering for merge/release/review/evidence language.

## Root Cause

`scripts/verify-goal-card.sh` only scanned the rendered body, allowed arbitrary
extra frontmatter keys, treated only spaced periods as clause breaks, and used
some order-dependent claim patterns. A persisted card could therefore preserve
the required metadata while adding custom status-like frontmatter or phrasing a
positive authority claim in a reverse order that the verifier did not match.

## Fix Applied

The verifier now treats persisted-card frontmatter as a closed four-key block,
scans raw frontmatter text as well as body text, handles run-on periods,
dash/parenthetical separators, and comma-separated independent positive claims,
and uses symmetric patterns for review/evidence and merge/release authority
language. A second feedback pass also fixed protective negation at the boundary
between the prefix and claim span, so operator-authored lines such as "Never
approve release until review passes" remain valid while positive authority
claims still fail closed. A third feedback pass tightened comma-list handling
so negated boundary lists cannot hide independent status assertions, added
bounded wrapped-line scanning for manually split claims, and narrows path-token
masking so claim-like basenames are still inspected while ordinary command/path
references remain valid. A fourth feedback pass extended the same boundary to
non-comma separators, auxiliary/adverb assertion forms such as "has been
approved", and manually split claims across one blank/header separator or a
status-looking terminal continuation. A fifth pass addressed the repeated
pattern directly by broadening separator coverage, keeping non-path slash claim
phrases visible to the scanner, and scanning wrapped claims across multiple
blank/thematic separators. A sixth pass closed the same separator/connector
family for phrasing such as "coupled with" and "remains approved", while
allowing narrow human operator decision text like "review, then approve or halt"
when it does not mention card/evidence/strict-P3/D.6/merge/release claim
context. A seventh pass accepted Gemini's structural critique of the
separator/connector loop: wrapped claim scans now chain ordinary content lines
instead of stopping at three lines, and protected spans fail closed when they
embed an independent status assertion such as "D.6 represents approved status",
even if the separator phrase itself is unknown. The operator-review exemption
was also narrowed so "review is approval" is treated as a claim, while ordinary
operator workflow wording remains valid. An eighth pass closed the verb-less
variant of the same shape, so an embedded assertion such as "D.6 approved" or
"merge ready" fails even without a linking verb, while nominal protected lists
such as "D.6 approval" and "merge readiness" remain valid. A ninth pass closed
the pre-target connector variant, so subject-first claims such as "we have merge
authority" and "operators have release authority" fail even when they appear
after an unknown separator phrase in otherwise protected text. A tenth pass
generalized that subject-first scan beyond a fixed actor list, so phrases such
as "framework has merge authority" and "you have merge authority" fail while
nominal boundary lists remain valid. The fixture suite includes the PR repros
plus path/command false-positive coverage, and docs now state that persisted-card
frontmatter must not carry ordinary status/context fields.

## Testing

- `bash -n scripts/verify-goal-card.sh`
- `python3 -m py_compile scripts/emit-goal-card.py`
- `bash examples/goal-card-fixture.sh`
- `bash scripts/verify-goal-card.sh`
- `git diff --check`
- `bash scripts/verify-frontmatter.sh`
- `bash scripts/verify-portability.sh`
- `bash scripts/verify-shellcheck.sh`
- `XDG_DATA_HOME=<fresh-temp-dir> bash scripts/verify-all.sh`
