---
id: i150-token-B.1-codex-peer-r4
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 4)

## 1. Completeness check

All required top-level sections exist. The matrix contains 49 unique A rows, 49 unique P rows, 12 unique S rows, and 8 unique mutation rows; §11 individually enumerates every A/P/S/M label, and the manifest and diagrams use the same current totals.

The contract is nevertheless incomplete in four material respects:

- The two new manifest pin guards cannot match the exact P39–P49 labels enumerated by §11.
- M-G has an impossible primary-failure oracle.
- The claimed two-item count/seed divergence inventory omits SQL executable client lines.
- The row-level enumeration combines three language configurations in one row, and the C header helper lacks a complete caller/return protocol for distinguishing non-recognition from unterminated recognition.

## 2. Diagram-prose cross-reference

| Diagram component | In prose | Prose component | In diagrams |
|---|---|---|---|
| POSIX-ERE gate and read-only `grep-code-only.sh` | Yes | §§1, 2, 3, 7, 9 | Yes |
| `git grep -nE` matched-row stream | Yes | §§3, 4.0, 4.1 | Yes |
| `strip_comments.py` and `precompute_line_states` | Yes | §§4.1, 4.1.3 | Yes |
| Count/seed scan and projection wrapper | Yes | §4.1.2(a) | Yes |
| Python-triple-aware branch | Yes | §4.1.2(a2) | Yes |
| Shebang count/no-seed branch | Yes | §4.1.2(a3) | Yes |
| C/C++ header-name branch, resume, block authority, and ambiguity fallback | Yes | §4.1.2(a4) | Yes |
| SQL client-line branch and both return triples | Yes | §4.1.2(a5) | Yes |
| Carried triple, heredoc, block, shell, ANSI, and template states | Yes | §§4.1.2(c–d), 4.1.3 | Yes |
| Sticky triggers and current-line force-count | Yes | §4.1.2(b) | Yes |
| Missing file, bad line number, absent state, regex failure, and unknown-language count paths | Yes | §§4.1.3–4.1.4 | Yes |
| End-to-end, direct-pin, and mutation flows | Yes | §§4.2–4.3, 6.1–6.4 | Yes |
| Issue-187 backend selection, inventory, self-tests, and operational-error path | Yes | §§4.4–4.5, 6.3 | Yes |
| Host parser and mutation-restoration tools | Yes | §§0.1.1, 3, 4.2, 6.4 | Yes |

No architecture/state-machine component is absent in the prose or vice versa. The defects below concern executable gate bindings and contract completeness, not a diagram-only behavior.

## 3. Quality assessment

I reviewed commit `5e95a59875f44b074d4a1abc9df6cc7030e6814e`, not the later branch tip. I read the target versions of the spec, manifest, kickoff, tracker, scope-halt adjudication, tokenizer, all three governed fixtures, `grep-code-only.sh`, and the EH-15-A registration in `verify-all.sh`. I also inspected the controlling commits `7557989a` and `9fb05e9e`. The initial branch/HEAD/tracked-path attestation was run before any absence claim.

Executed checks included target-scoped `git show`, `git grep`, blob-ID comparisons, and a `git archive` extraction. In the archive, manifest schema validation, manifest conformance, grep-gate validation, and all three shipped fixtures returned zero. The eight governed/read-only blobs and kickoff blob matched the declared base hashes exactly. Fresh A34–A49 reproductions matched the stated shipped statuses, including A34’s preservation result, A35–A43/A45–A47 failures, A42’s C11/gnu11 split, A48’s wrong shipped output, and the non-vacuous A44/A49 controls. Python, Bash, Node, Clang, and SQLite checks succeeded as claimed; psql failed for lack of a usable server and mysql was absent, matching the disclosure.

Two exploratory shell pipelines initially failed after a zsh tied variable inadvertently replaced command lookup, and an archive-local forbidden-symbol gate could not use Git metadata. I reran the inspections successfully with corrected variables and ran the equivalent commit-scoped forbidden-symbol search from the repository; it returned no matches. Direct-run evidence is therefore available, but it establishes two independent critical contradictions: the new exact-label guards are unsatisfiable, and M-G cannot satisfy its mandatory primary oracle.

## 4. UX review

The proposed fixture labels are descriptive, cardinality output is straightforward, and the issue-187 design gives useful backend-specific operational diagnostics. The preservation controls also have observable line-level expectations rather than merely checking an exit code.

Gate ergonomics are currently broken by the duplicated direct-pin prefix: a correct implementation following §11 would still fail both new manifest pin guards. The end-to-end `assert` helper also reports only actual and expected exit status plus raw output; it does not identify whether the exit, required-output, or forbidden-output dimension failed.

## 5. Issues found

### Blocking (Critical)

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| B4-CX-01 | All eleven Q14-B direct-pin guard needles contain `PASS [i150] [i150] P…`, while §11 requires fixture calls labeled `[i150] P…` and the unchanged `check()` helper prepends only `PASS `. A conforming fixture therefore emits `PASS [i150] P…`; making the guards pass would require violating the exact fixture-label contract. This makes the required regression-gate set mechanically unsatisfiable. | Manifest lines 271–275; spec lines 1705–1715; invariant fixture lines 28–33 | direct-run | A frozen-tree auditor compared all 65 literal `grep -cF` guard needles with the enumerated fixture output: 54 matched and exactly 11, P39–P49, mismatched. Every mismatch was the duplicated prefix. | Hard-halt B.1. Correcting either the guards or fixture labels changes the frozen contract, and no further review round is authorized; return to the maintainer for disposition. |
| B4-CX-02 | M-G disables only `_scan_cpp_header_name` but requires P39, P40, and P42 to fail. P39 tests configuration routing, which the mutation explicitly leaves unchanged. P40 tests shipped behavior outside a recognized operand, where the helper must never fire. P42 tests an `in_block=True` path where the helper must never fire. These primaries must remain green under the specified mutation, contradicting the global requirement that every named primary fail. | Spec lines 1176–1180 and 1218–1247; tracker line 50 | direct-run | Direct import of the target tokenizer confirmed the P40 negative and P42 block-authority behavior already hold on shipped code. The A44 shipped control also returned only its post-close code hit. Disabling a new helper cannot invalidate those helper-independent properties without exceeding M-G’s stated scope. | Hard-halt B.1. Redesign M-G’s primary/control sets before implementation; P39/P40/P42 belong outside its mandatory-failure set. Any revised target requires maintainer disposition because round 4 is the ceiling. |

### Should-fix (Major)

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| B4-MJ-01 | The contract says count and seed have exactly two divergences, but executable SQL client lines return the full line for counting and an empty seed. That is a third divergence. The same omission makes M-E’s “ALL text-seeding divergences” framing inaccurate and omits A45–A47/P45–P47 from its disclosed count-as-seed effects. | Spec lines 689–706, 895–898, 1238–1247 | direct-run | Frozen-text analysis found the two-divergence assertion alongside three distinct unequal-channel rules: unterminated block tail, recognized shebang directive, and executable SQL client line. | Describe all three divergences and disclose the SQL collateral or primary coverage under M-E. |
| B4-MJ-02 | The row-level enumeration combines `_PY_LIKE`, `_C_LIKE`, and `_SQL_LIKE.multiline_quotes` into one row, despite requiring each config value to have its own anchor row. | Spec line 1534 | direct-run | The §11 parser found complete individual A/P/S/M rows but one combined row for three separate §4.1.1 config values. | Split the combined entry into three independently anchored rows. |
| B4-MJ-03 | `_scan_cpp_header_name(text, i) -> end_index \| None` does not define what `i` indexes or how the caller distinguishes “not a recognized operand” from “recognized operand but unterminated/spliced,” although only the latter must enter `AMBIGUOUS_OPEN`. | Spec lines 828–863 and 1538–1544 | static-inspection | The declared return union has no ambiguity result, while both `None` and sticky fallback are assigned to unsuccessful recognition paths without a specified call-site precondition. | Specify the call precondition and index semantics, or add an explicit result kind for unrecognized versus ambiguous-incomplete operands. |

### Minor

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| B4-MN-01 | End-to-end assertion failures do not identify which assertion dimension failed. | E2E fixture lines 187–205; spec lines 264–267 | direct-run | Inspection confirmed the helper collapses exit, required-output, and forbidden-output failures into one boolean and prints only exit values plus raw output. | Print separate failed-dimension diagnostics. |
| B4-MN-02 | The Phase-C mutation protocol requires SHA-256 restoration through `shasum`, and the diagram names it, but §3’s host-tool inventory omits it. | Spec lines 588–589, 1249–1255, 1424–1427 | static-inspection | Frozen-text comparison showed `shasum` in the diagram and restoration protocol but not the dependency inventory. | Add the required hash utility to §3, including its exact invocation or portable fallback. |

## 6. Positive observations

The target stays within Q14-B’s bounded authority. It adds no implementation path, parser dependency, runtime/client integration, provider behavior, or read-only verifier edit. The kickoff is forbidden in the manifest, and all declared frozen blob hashes matched first-hand.

The host-evidence disclosures are unusually precise. A34 is correctly distinguished as shipped-pass preservation; A36 is correctly separated from prospective A37/A38; A42 is limited to legacy trigraph mode; and A46/A47 do not overclaim unavailable client execution.

A44/P44 and A49/P49 are non-vacuous controls. The fresh shipped runs suppressed the block bodies and emitted the post-close hits, directly exercising the behavior each control is intended to preserve.

The sticky-state, unavailable-state, block-authority, routing, and dangerous-direction rules are otherwise described clearly in both diagrams and prose. The current cardinality totals and individual A/P/S/M enumeration agree.

## Watch-item re-attestation

> “Comment or prose can never suppress a genuine code-only gate hit: ambiguous tokenization counts the row; a matched line starting inside an open multiline shell string or JS/TS template literal counts as code; and the issue-187 sweep fails toward firing — a missing path or backend error is never a clean scan.”

| Reviewer | Status | Invariants breached |
|---|---|---|
| codex Peer | CLEAN | none |

## Verdict

Reject

Two independently reproduced critical contract defects make the Phase-C acceptance system impossible to satisfy as written. Under the controlling authority, unresolved critical findings hard-halt advancement, and round 4 permits no retry, substitution, fallback, or round 5.

## Notes

The target’s authoring-time freeze and subsequent-board statements were evaluated under the supplied temporal rule and are not findings. Later worktree state and all earlier-round substantive evidence were excluded from this judgment.
