---
phase: B.1
role: peer
family: glm
deliverable_id: v2-wave1-i91
status: completed
---

# B.1 Design Review (peer) — v2-wave1-i91

| Aspect | Assessment | Note |
|---|---|---|
| gate's own ERE engine semantics realized | yes | code-region re-test runs under `grep -E` (same engine as `git grep -E`), not Python `re`; POSIX bracket classes evaluate identically to the gate (`strip_comments.py:514-550`) |
| dangerous-direction proof | holds | `--code-only` is a monotone-decreasing post-filter over the gate's own whole-line matches: it only drops a line whose code region provably does NOT match; every ambiguity/error path keeps the line (`:637-641`) |
| scope correct (no Wave-2 surface) | yes | opt-in `--code-only`/`--strip-comments`; no-flag path `exec git grep` unchanged (`grep-code-only.sh:126-134`); `strip_comments.py` stdlib-only, isolated from `visible_text.py`; linter hooks the behavioral fixture and bypasses raw-grep rules for `grep-code-only.sh` callers (`verify-grep-gates.sh:54-60`, `:397`) |
| residual is the known should-fix | confirmed | multi-line shell strings / JS template literals (deep tokenization edge) is the only accepted gap |

## Analysis

The design faithfully realizes both frozen-contract clauses at the design level.

**Engine parity (clause 1).** The decision "does the gate pattern still match the code region?" is delegated to `grep -E` via `ere_matches` — the SAME engine the gate fires under — so POSIX-class patterns (`[[:space:]]`, `[[:alpha:]]`, `[[:digit:]]`, …) cannot be mis-decided by a Python-`re` dialect gap. Any re-test failure (grep missing, OS error, timeout, bad pattern) raises and the caller keeps the line. This is a sound realization of "the gate's own ERE engine semantics."

**Dangerous direction (clause 2).** `--code-only` is a strict post-filter over `git grep -nE`'s own matches: the reported set is a SUBSET of the gate's whole-line matches (never a superset, never a re-discovery). A matched line is dropped ONLY when the code region provably fails to match under `grep -E`; a line whose code region still matches is KEPT, and multi-line string/here-doc/block-comment state is reconstructed from the real file so a token in a string region or an unterminated `/*` is counted (fail toward firing). Thus, measured against the gate's own (whole-line grep) semantics, a real code hit is never suppressed by a comment — the design can only remove provably-comment-only matches, never miss a code hit the gate found.

**Scope.** Comment-awareness is fully opt-in; the legacy no-flag contract is preserved byte-for-byte via `exec`. The parser is walled off in `strip_comments.py` (stdlib-only imports: `argparse, os, re, shutil, subprocess, sys`), leaving the shared Markdown helper `visible_text.py` untouched — no Wave-2 surface, no cross-feature coupling.

**Engagement with codex B1-CX-1 (advisory, non-blocking).** The adversarial B.1 raised a `$`-anchored pattern (`octokit_call\(\)[[:space:]]*$`) whose code region matches but whose whole line does not, so the whole-line preselector returns rc=1 and the gate never fires. This is a real property of the architecture, but it is NOT a suppression introduced by the comment-aware design: plain `git grep -E` on the same line returns rc=1 identically, with or without `--code-only`. It is the gate's own ERE-over-whole-line semantics for an anchored pattern, pre-existing and un-worsened by this slice — outside the charter's token-centric dangerous direction ("if the same token appears in REAL CODE the gate MUST still fire"), which the design satisfies for all token-presence and tolerant-anchor patterns (the shape every actual system gate uses, e.g. `([[:space:]]|$)` anchors). It does not meet the blocker bar of a comment causing a gate that fires on the code to stop firing, and it is distinct from the documented residual. Noted here for traceability; no contract enforcement is missing.

## Verdict

Approve
