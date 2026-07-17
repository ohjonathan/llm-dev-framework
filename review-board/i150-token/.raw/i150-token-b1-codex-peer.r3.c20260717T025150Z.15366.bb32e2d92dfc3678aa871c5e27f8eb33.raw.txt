---
id: i150-token-B.1-codex-peer-r3
deliverable_id: i150-token
phase: B.1
role: peer
family: codex
evidence_labels_used: [direct-run]
status: completed
---

# B.1 Codex Peer Review (Round 3)

## 1. Completeness check

The contract is structurally comprehensive, but its behavioral coverage is incomplete. Sections 1–12 define scope, algorithms, compatibility boundaries, tests, mutations, risks, diagrams, and row-level enumeration. Direct counting confirmed 33 A-cases, 33 P-pins, 12 S-tests, five mutations, and matching §11 rows.

A blocking Python triple-string boundary is untested. Sections 4.1.2(a), 4.1.3, and 4.1.4 require future triple state to be derived from `seed_region`, require that region to equal the shipped-compatible `count_region` except for the unterminated-block case, and allow only three count-semantic corrections. A valid same-line triple string containing an ordinary quote before a hash leader can therefore be truncated before triple detection, seed phantom state, consume the next genuine opener as a closer, and suppress a genuine body hit. A1–A33 and P1–P33 do not exercise this interaction.

## 2. Diagram-prose cross-reference

| Diagram component | In prose | Prose component | In diagrams |
|---|---|---|---|
| POSIX ERE gate pattern | Yes | §§1, 4.1.3, 7 | Yes |
| Read-only `grep-code-only.sh` entry point | Yes | §§2, 3.1, 7, 9 | Yes |
| `git grep -nE` row producer | Yes | §§4.0–4.1 | Yes |
| `strip_comments.py` under Python | Yes | §§4.1–4.1.4 | Yes |
| Filesystem-backed state precomputation | Yes | §4.1.3 | Yes |
| Triple, block, shell, ANSI-C, template, and heredoc states | Yes | §§4.1.1–4.1.3 | Yes |
| Triple odd/even close parity | Yes | §4.1.2(c) | Yes |
| FIFO heredoc queue and exact terminators | Yes | §4.1.2(d) | Yes |
| Sticky `AMBIGUOUS_OPEN` and `_sticky_trigger` | Yes | §4.1.2(b) | Yes |
| Current-line and subsequent-line force counting | Yes | §§4.1.2(b), 4.1.3 | Yes |
| Count/seed regions and projection wrapper | Yes | §4.1.2(a) | Yes |
| Close-tail re-entry into code context | Yes | §§4.1.2(c), 4.1.3 | Yes |
| Unavailable or malformed state paths | Yes | §4.1.3 | Yes |
| `grep -E` code-region retest | Yes | §§4.1.3, 7 | Yes |
| Three-way tokenizer exit behavior | Yes | §§4.1.3, 7 | Yes |
| End-to-end fixture and host-parser checks | Yes | §§4.2, 6.1 | Yes |
| Direct-import fixture and subprocess pins | Yes | §§4.3, 6.2 | Yes |
| Five mutations and hash-verified restoration | Yes | §§6.4–6.5 | Yes |
| Issue-187 fixture and EH-15-A registration | Yes | §§4.4–4.5, 6.3, 7 | Yes |
| `rg`/`grep` selection, inventory, existence check, and self-tests | Yes | §§4.4–4.5, 6.3 | Yes |

No diagram-only or prose-only component was found. The blocking defect is shared by the prose and diagrams rather than being a cross-reference omission.

## 3. Quality assessment

I reviewed commit `6fa28e02d1c62cbdaf1c5d042d5f03dd66451bd1`, not the later branch tip. I ran the branch/HEAD/path attestation, target-scoped `git show`, `git grep`, `git rev-parse <target>:<path>`, and `git archive`. I read the target versions of the spec, manifest, kickoff, tokenizer, both tokenizer fixtures, issue-187 fixture, wrapper, EH-15-A table, and round-1 halt record. Earlier-round findings were treated only as chronology.

Direct checks verified all eight §3.1 blob hashes, the kickoff hash, manifest schema exit zero, matrix and enumeration counts, 14 guards, 39 exact-label `-eq 1` clauses, and duplicate-label rejection. A target archive reproduced A24, A31, A32, and A33 as parser-valid, shipped code-only rc=1, and legacy rc=0. A19 was bash-valid, failed through shipped code-only, appeared in legacy mode, and independently traced `[false, false, true, true]`.

The issue-187 inventory contained 50 existing entries, including 15 active v2 specs after exactly three exclusions. Both `rg` and `grep` returned clean status with zero inventory matches. An included boundary plant fired under both backends, while an excluded-handoff plant stayed clean. Despite this strong mechanical work, the triple-seeding contradiction makes the design unsafe and not implementable while preserving all stated invariants.

## 4. UX review

The fixture labels are specific and the issue-187 diagnostics distinguish match, clean, backend failure, and truthful SKIP outcomes. Exact cardinalities and per-label guards should make gate regressions easy to localize.

The existing end-to-end `assert` helper reports the label, actual and expected rc, and raw output, but not whether failure came from a missing required substring or an unexpected forbidden substring. With 33 added cases, naming the failed assertion dimension would materially improve operator diagnosis.

## 5. Issues found

### Blocking (Critical)

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| B-C1 | The sole-divergence rule makes triple-state seeding unsound. For valid `DOC = """text " # inside"""`, shipped-compatible comment scanning yields `DOC = """text " `, while triple detection on the complete line is closed and detection on the retained region is open. Seeding exclusively from that region creates phantom triple state; the following real opener is consumed as a closer, leaving the genuine body hit non-forced and stripped as a comment. This directly breaches the watch item. | Spec §§4.1.2(a), 4.1.3, 4.1.4 at lines 320–337, 422–429, and 443–451; target tokenizer lines 272–434 | direct-run | In a target archive, the four-line file compiled and shipped code-only correctly emitted line 3. Direct import showed complete-line state closed, retained-region state open, and retained text truncated before the hash. Executing the specified region-seeding flow produced `[false, true, false, false]`; the hit line had an empty count region and was not force-counted. | Add an explicit triple-aware seed channel or structured state events that do not depend on the shipped count text. Relax the claimed sole divergence accordingly, and add a non-vacuous end-to-end case, direct pin, exact-label guard, mutation coverage if appropriate, and recalibrated totals. |

### Should-fix (Major)

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| — | No independent major finding beyond the blocking design contradiction. | — | direct-run | — | — |

### Minor

| Finding id | Description | Location | Evidence label | Reproduction | Suggested action |
|---|---|---|---|---|---|
| B-M1 | End-to-end failures do not identify whether rc, required-output, or forbidden-output validation failed. | `examples/grep-code-only-comment-aware-fixture.sh`, lines 187–204 | direct-run | Direct inspection of the target helper shows one combined `ok` flag and a generic failure message. | Print the failed assertion dimensions while preserving existing PASS labels. |
| B-M2 | The dependency list omits the explicitly diagrammed `shasum` executable even though mutation restoration requires SHA-256 verification. | Spec §3 lines 243–244, §6.4 lines 641–647, §10.1 lines 750–752 | direct-run | Target-scoped search found the executable name in the diagram/self-review but not the §3 host-tool list. | Declare `shasum` or a portable `shasum`/`sha256sum` fallback and its exact invocation. |

## 6. Positive observations

The contract does several difficult things well:

- Sticky ambiguity has one predicate, current-line protection, terminal behavior, escaped-form negatives, and a meaningful shared mutation.
- A24, A31, A32, and A33 are non-vacuous shipped failures with valid host syntax and legacy controls.
- Heredoc exactness, FIFO behavior, unavailable-state handling, and alignment exceptions are clearly separated and directly pinned.
- The issue-187 inventory is explicit, clean at the target, and correctly distinguishes active surfaces from truthful historical records.
- Manifest cardinalities, row-level enumeration, target hashes, kickoff prohibition, and exact-label guards are mechanically coherent.

## Watch-item re-attestation

> "Comment or prose can never suppress a genuine code-only gate hit: ambiguous tokenization counts the row; a matched line starting inside an open multiline shell string or JS/TS template literal counts as code; and the issue-187 sweep fails toward firing — a missing path or backend error is never a clean scan."

| Lens | Status | Invariants |
|---|---|---|
| codex Peer | BREACHED | The no-suppression invariant is breached by B-C1 because valid same-line triple content can seed phantom state and suppress a later genuine triple-body hit. |

## Verdict

Reject

Round 3 is the absolute ceiling, and B-C1 is an executed, watch-item-level blocking contradiction. The contract cannot proceed to implementation as written.

## Notes

Ontos activation completed with warnings and loaded `v2-implementation-tracker`, `v2-master-proposal`, `v2-execution-plan`, `v1.10.0-antigravity-cli-migration-proposal`, and `v2-addendum-1-post-wave-1`.
