# i150-token Phase C mutation evidence

Date: 2026-07-17

Target: the uncommitted Phase C implementation tree derived from contract commit
`83cbca68`. This is implementation evidence, not review or certification
evidence.

## Pristine boundary and protocol

The tokenizer was copied before the scored sequence and hashed with the host
tool required by the contract:

```text
cp scripts/_lib/strip_comments.py /tmp/i150-strip-comments.pristine.py
shasum -a 256 scripts/_lib/strip_comments.py /tmp/i150-strip-comments.pristine.py
adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723  scripts/_lib/strip_comments.py
adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723  /tmp/i150-strip-comments.pristine.py
```

Each mutation used the same two commands:

```text
bash examples/grep-code-only-comment-aware-fixture.sh
python3 examples/strip-comments-invariant-fixture.py
```

After each run the tokenizer was restored with `cp` from the pristine copy,
never with Git, and checked with `shasum -a 256`. Every restoration produced
the same `adbcd3dc...eeb723` digest. Both fixture exits are recorded below. A
FAIL not named as a primary is collateral and is not scored.

## M-A shell carried-state removal

Mutation: `_BASH_LIKE["multiline_quotes"] = set()`.

Exits: E2E `1`; pins `1`.

Required primary FAIL lines:

```text
FAIL [i150] A1 shell multi-line double-quote body # octokit is string content (counts)
FAIL [i150] A3 shell multi-line single-quote body counts; backslash stays literal
FAIL [i150] A5 shell multi-line backtick body # octokit counts
FAIL [i150] A37 shell shebang directive is counted but seeds no quote state; the real string body counts
FAIL [i150] P1 shell config carries the three delimiters
FAIL [i150] P37 shell shebang: count_region==full directive, seed_region empty, trace F,F,T,T
```

Required controls stayed green: A7, A17, A23, A25, and P23. Collateral
failures were A6, A19, P5, P9, and P19.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-B JS carried-state removal

Mutation: `_JS_LIKE["multiline_quotes"] = set()`.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A7 JS template literal body // octokit is string content (counts)
FAIL [i150] A38 node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts
FAIL [i150] P2 js/ts route to backtick-only config
FAIL [i150] P38 node hashbang: count_region==full directive, seed_region empty, trace F,F,T,T
```

Required control A1 stayed green. Collateral failure: A9.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-C sticky-predicate disable

Mutation: the shared `_sticky_trigger` predicate returned `False`.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A18 JS nested template interpolation goes sticky; inner-open body line counts
FAIL [i150] A21 embedded command substitution in an open double quote goes sticky
FAIL [i150] A22 parameter expansion in an open double quote goes sticky
FAIL [i150] A24 sticky trigger force-counts its own physical line
FAIL [i150] A28 unrecognized heredoc introducer goes sticky
FAIL [i150] P13 JS interpolation yields sticky state that never clears
FAIL [i150] P17 dq sticky triggers fire unescaped and stay inert escaped
FAIL [i150] P18 backtick-region substitution trigger fires
FAIL [i150] P22 corrected trigger-line one-liner force-counts line 1
FAIL [i150] P27 unrecognized heredoc forms sticky; here-strings excluded
```

Required controls A1 and A7 stayed green. No unscored collateral FAIL was
observed.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-D one-sided single-quote divergence

Mutation: only the `_scan_code_regions` shell single-quote branch reverted to
escaped behavior; the carried-state scanners were unchanged.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A19 aligned shell single-quote semantics: the codex reproduction counts
FAIL [i150] P14 bash comment-strip treats backslash in single quotes as literal
FAIL [i150] P19 codex repro force-count trace F,F,T,T
```

Required controls A1, A7, and P16 stayed green. No unscored collateral FAIL
was observed.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-E count-as-seed poisoning

Mutation: the `precompute_line_states` consumer assigned
`seed_region = count_region` after the single scan.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A30 unterminated block tail counts but never seeds
FAIL [i150] A36 python shebang directive is counted but seeds no triple state; the real docstring body counts
FAIL [i150] A37 shell shebang directive is counted but seeds no quote state; the real string body counts
FAIL [i150] A38 node hashbang ending in a template delimiter is counted but seeds no template state; the real template body counts
FAIL [i150] A45 sqlite .print client command cannot poison the following SELECT
FAIL [i150] A46 psql backslash meta-command cannot poison the following SELECT
FAIL [i150] A47 mysql delimiter client command cannot poison the following SELECT
FAIL [i150] P21 block-tail backtick counts but never seeds (A30 direct pin)
FAIL [i150] P36 python shebang: count_region==full directive, seed_region empty, trace F,F,T,T
FAIL [i150] P37 shell shebang: count_region==full directive, seed_region empty, trace F,F,T,T
FAIL [i150] P38 node hashbang: count_region==full directive, seed_region empty, trace F,F,T,T
```

Required controls A34, A35, P34, P35, P45, P46, and P47 stayed green. No
unscored collateral FAIL was observed.

The first pre-score probe exposed that SQL block state was not consumed from
the seed channel and therefore could not kill A45-A47. Phase C corrected that
implementation boundary, reran the green baseline, created the pristine
digest above, and then restarted the complete scored sequence. The failed
probe is diagnostic history, not scored mutation evidence.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-F revert Python-triple-aware scanning (B-C1)

Mutation: only the Python-triple branch in `_scan_code_regions` was disabled.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A34 closed same-line triple containing a hash does not seed phantom state; the later real docstring body counts
FAIL [i150] A35 same-line triple content holding the token is retained, not truncated at the hash
FAIL [i150] P34 B-C1 four-line: both regions equal the complete line; complete-line CLOSED vs shipped-region OPEN; retained seed CLOSED; trace F,F,T,T
FAIL [i150] P35 same-line triple content retained in both channels; token survives
```

Required controls A30/P21, A36/P36, A37/P37, and A38/P38 stayed green. No
unscored collateral FAIL was observed.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-G C/C++ header-name shielding OFF (Q14-B)

Mutation: `_scan_cpp_header_name` returned `None` without changing routing,
block handling, ordinary scanning, or SQL behavior.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A39 c header-name /* does not open a phantom block; later genuine hit counts
FAIL [i150] A40 c header-name // is inert; same-line header-name token is retained and counts
FAIL [i150] A41 %: preprocessing introducer shields the header name identically
FAIL [i150] A42 legacy ??= trigraph introducer shields the header name identically
FAIL [i150] A43 direct include-like angle operand is shielded in an inactive group
FAIL [i150] P41 (a4) unterminated recognized operand goes AMBIGUOUS_OPEN: row counts, block_open False
FAIL [i150] P43 (a4) recognized set is exactly include/include_next/embed + __has_include/__has_include_next/__has_embed via #, %:, ??=
```

Required controls P39, P40, P42, A44/P44, A45-A49, and P45-P49 stayed green.
No unscored collateral FAIL was observed.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## M-H SQL client-line classification OFF (Q14-B)

Mutation: `_classify_sql_client_line` returned `None` without changing C/C++
header-name handling or ordinary SQL block behavior.

Exits: E2E `1`; pins `1`.

```text
FAIL [i150] A45 sqlite .print client command cannot poison the following SELECT
FAIL [i150] A46 psql backslash meta-command cannot poison the following SELECT
FAIL [i150] A47 mysql delimiter client command cannot poison the following SELECT
FAIL [i150] A48 sqlite column-zero # client comment is dropped and cannot poison the SELECT
FAIL [i150] P45 (a5) sqlite dot command: count_region==full line, seed_region empty, block_open False
FAIL [i150] P46 (a5) psql backslash meta-command: count_region==full line, seed_region empty, block_open False
FAIL [i150] P47 (a5) mysql delimiter (ASCII-case-insensitive + ws/EOL): same triple; indented delimiter NOT classified
FAIL [i150] P48 (a5) sqlite column-zero # client comment: count_region empty, seed_region empty, block_open False
```

Required controls A49/P49 and A39-A44/P39-P44 stayed green. No unscored
collateral FAIL was observed.

Restore digest: `adbcd3dc809493193b715d20f8b541195a2edc8fccfe9d7b82e0feff70eeb723`.

## Final result

All eight scored mutations were killed by every named primary, every named
non-dependent control stayed green, and the final tokenizer bytes equal the
pristine Phase C bytes at the recorded digest. This evidence does not upgrade
the incomplete B.1 board and does not establish certification.
