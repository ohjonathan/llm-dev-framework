# D.2 alignment review (round 2) — i125-eh15c (V2-I125 / #125, EH-15-C)

You are the independent **alignment** reviewer (family: glm/NeuralWatt). This is
**round 2 (D.2)**. Advisory. Judge whether the implementation aligns with its
declared scope and spec, and whether the round-1 corrections are sound.

**IMPORTANT — static inspection only:** do NOT attempt to run any shell command,
write any file, or use any tool that needs permission — such attempts will be
denied and waste the review. Base your review ENTIRELY on READING the source
files, and you MUST end with the VERDICT block below regardless.

## Reviewed target (read these files in the working directory)
- Reviewed code SHA (D.2 target): `443a7fe744673e9e376deb7971159801ef556aad`.
- `scripts/_lib/raw_sqlite_scan.py` — the AST scanner (five connect/alias forms +
  the `Connection` constructor; module names import-derived; alias fixpoint;
  fail-closed on parse/read; count-bound allowlist).
- `manifest/raw-sqlite-connect-allowlist.tsv` — 4-field policy (class, path,
  expected_count, justification).
- `examples/defense-in-isolation/fixture.py` — must-fire / negative-control /
  fail-closed / non-vacuity / defense-in-isolation fixture.
- `docs/specs/i125-eh15c-spec.md` — scope, boundary, EH-15-C promotion bar, and
  the "External review (B.1) corrections" section.

## Judge, citing file:line
- Does the guard align with the #125 scope (mechanical raw-`sqlite3.connect` guard
  + defense-in-isolation convention + non-vacuous fixtures)? Anything missing?
- Are the B.1 corrections (fixpoint aliasing, import-derived module names,
  fail-closed on parse/read, count-bound allowlist, `Connection` detection) sound
  and internally consistent with the spec's documented coverage/limitations?
- Is the boundary (3 production + 4 negative-fixture + 1 archived) minimal and
  justified, with read-only sites preserved?
- Is the EH-15-C promote/reject decision (promote raw-connect; reject
  swallowed-capability-probe) aligned with the promotion bar?
- Any scope creep, or any run-state/receipt/trust/route/certification/
  schema-version surface touched (must not be)?

## Required output (end verbatim — you MUST produce this)
```
VERDICT: <Approve | Request changes>
FINDINGS:
- [<P1|P2|P3>] <file:line> — <defect> — <why it matters> — <suggested fix>
  (write "none" if no findings)
NON-BLOCKING-NOTES:
- <optional nits>
```
