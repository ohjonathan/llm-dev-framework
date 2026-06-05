---
id: pr-63-v1-10-3-pr160-remediation-D.2-gemini-adversarial
deliverable_id: pr-63-v1-10-3-pr160-remediation
phase: D.2
role: adversarial
family: gemini
evidence_labels_used: ["static-inspection"]
status: completed
---

# Adversarial Review — pr-63-v1-10-3-pr160-remediation / D.2 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|---|---|---|
| `verify-post-d6-scope.sh` correctly isolates the disposition marker to the file's metadata. | `grep -qiE "$allow_marker" "$file"` checks the entire file body indiscriminately. | Authors can bypass the D.6 scope gate by simply mentioning `post_d6_change_disposition: re_reviewed` inside a comment or prose without actually declaring it in the YAML frontmatter. |
| `token-scope` region selection securely bounds token searches. | If `start_regex` is not found, `select_region` returns an empty string `""`. | A `token-scope --expect absent` constraint silently passes on `""`. Authors can evade the check entirely by renaming the target markdown heading. |
| Token `proximity` safely identifies keyword adjacency. | Normalization `re.sub(r"[^a-z0-9]+", " ", value.lower())` combined with substring matching (`token in norm`) matches partial words. | A required `expect: present` token (e.g., `engine`) will falsely pass if a longer word (e.g., `engineering`) is present, spoofing constraint compliance. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---|---|---|
| GPT cross-provider literal pin bypass | `verify-family-dispatch.sh` silently infers `authoring_session_family="gpt"` when it's omitted on a `family: gpt` + `gpt-*` intent. | No. A Gemini orchestrator can spoof GPT authorship to illegally draft a GPT literal model pin, completely bypassing the P14 explicit-attestation check. |
| Gated D.6 artifact accepts passing rows | `verify-d6-gate.sh` parses `r"\|\s*PASSED\s*\|"` without `re.IGNORECASE` when rejecting gate table rows for `status: gated`. | No. An author can write `\| passed \|` in lowercase and the script will exit 0, creating an ambiguous honest-state record that contains passing rows. |
| Setext headings evade AC scanner | `cmd_ac_impl_detail` relies purely on ATX heading syntax `^(#{1,6})\s+` to locate Acceptance Criteria blocks. | No. Authors using `===` or `---` underlines for AC headings completely drop off the scanner's radar. |

## Fresh attack-surface
| Attack surface | In scope? | Evidence attempted | Result |
|---|---|---|---|
| `cmd_token_scope` missing region bounds | Yes | Renaming a markdown heading to evade `start_regex` | Silently passes `expect: absent` due to empty string return. |
| `verify-post-d6-scope.sh` marker placement | Yes | Adding disposition marker in HTML comment | Bypasses gate without YAML frontmatter. |
| `cmd_proximity` token normalization | Yes | Substring match (`engine` in `engineering`) | False passes for `expect: present`. |
| `verify-d6-gate.sh` passing rows check | Yes | Using lowercase `passed` in table | Bypasses `r"\|\s*PASSED\s*\|"` check. |
| `verify-family-dispatch.sh` model pin inference | Yes | Gemini orchestrator omitting `authoring_session_family` for GPT intent | Bypasses cross-provider literal pin rule. |

## Tier-fallthrough (T-FT) probe
| Tier | Structural match | Per-tier reject | Looser tier silently backs? | Terminal? (honest) |
|---|---|---|---|---|
| verdict-shape classification (`_split_frontmatter`) | First `---` fence found | Parses YAML, missing required fields | No, does not search for a second `---` | Yes |
| raw-transcript recovery (`strip_bounded_leading_preamble`) | Frontmatter fence within 8 lines | Preamble > 500 chars or contains `#` / ` ``` ` | No, downstream `classify_verdict_shape` sees original non-empty preamble and rejects | Yes |
| receipt lookup (`verify-lifecycle.sh`) | `valid_receipts[-1]` selected for `(phase, role, family)` | Fails `actual_executed_family in author_families` | No, appends problem and fails | Yes |

## 4. Edge case inventory
- `actual_executed_family` set to an empty string `""` masks the missing executor identity but correctly emits an `invalid-field` terminal error, failing the run.
- `verify-family-dispatch.sh` model prefix inference `exp_model.lower().startswith("gpt-")` misses valid OpenAI model variants like `o1` or `o3`.
- In `verify-authoring-constraints.py`, code blocks inside Acceptance Criteria are not stripped before `DEFAULT_IMPL_DETAIL_RE` is run, which will falsely flag standard code snippets as implementation details.

## 5. Security & spoofing surface
- **Authorship/executor identity**: `verify-family-dispatch.sh` incorrectly infers `authoring_session_family="gpt"` if it is omitted and `family=gpt` with a `gpt-*` model. This destroys the intent attestation boundary. A Gemini orchestrator can spoof GPT authorship to emit cross-provider literal model pins.
- **D.6 gated/withheld**: `verify-d6-gate.sh` only checks for uppercase `PASSED` rows. An author can spoof an honest gated state by using lowercase `\| passed \|`, injecting passing rows into a blocked artifact.
- **Raw-transcript promotion bounds**: Works correctly. `strip_bounded_leading_preamble` strictly aborts if markdown artifacts are found, and `classify_verdict_shape` enforces empty-preamble invariants if the strip is bypassed.

## 6. Blind-spot identification
- `verify-post-d6-scope.sh` blindly trusts `grep` on the full file body instead of properly parsing the YAML frontmatter.
- `verify-authoring-constraints.py token-scope` silently passes on an empty string when `start_regex` fails to match the document layout.
- `verify-authoring-constraints.py proximity` checks `token in norm` using simple substring search rather than word-boundary checks.

## 7. Risk-assessment override
The PR author did not declare a risk level, likely treating these as low-risk adopter scripts. I rate this **Major**. The new authoring gates (token-scope, proximity, D.6 post-edit) introduce multiple silent-bypass vectors. The GPT model-pin inference allows orchestrator spoofing to bypass P14 cross-provider constraints entirely.

## 8. Issues found

### Blocking (Critical)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|---|---|---|---|---|---|---|
| X-1 | GPT orchestrator spoofing allows cross-provider literal pins | `scripts/verify-family-dispatch.sh` lines 1508-1510 | `effective_authoring_session_family` inference | Create Gemini intent for `family: gpt`, omit `authoring_session_family`, use `expected_model: gpt-4`. | Passes P14 cross-provider check | Remove the inference `effective_authoring_session_family = "gpt"`, require explicit declaration. |
| X-2 | `token-scope` silently passes when `start_regex` misses | `scripts/verify-authoring-constraints.py` lines 136-140 | `select_region` returns `""` if `start_regex` fails | Run `token-scope --start-regex "nonexistent" --expect absent`. | Returns `OK (0 hits)`, silently passing | Fail and exit non-zero if `start_regex` is provided but not found. |
| X-3 | `verify-post-d6-scope.sh` marker bypass via file body | `scripts/verify-post-d6-scope.sh` line 68 | `grep -qiE "$allow_marker" "$file"` | Add `<!-- post_d6_change_disposition: re_reviewed -->` to markdown | Gate is bypassed without YAML field | Parse frontmatter explicitly, or restrict grep to the top 20 lines/first `---` block. |

### Should-fix (Major)
| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|---|---|---|---|---|---|---|
| X-4 | `proximity` substring match allows false passes | `scripts/verify-authoring-constraints.py` line 52 | `all(token in norm for token in tokens)` | Run proximity with `--expect present --tokens engine` on text `engineering`. | Tool reports `engine` is present | Pad `norm` and `token` with spaces (`f" {token} " in f" {norm} "`) or use regex word boundaries. |
| X-5 | Gated D.6 check allows lowercase `passed` | `scripts/verify-d6-gate.sh` line 165 | `re.search(r"\|\s*PASSED\s*\|", text)` | Write `\| passed \|` in a gated D.6 artifact table | Check passes and exits 0 | Use `re.IGNORECASE` for the `PASSED` search. |
| X-6 | `ac-impl-detail` ignores Setext headings | `scripts/verify-authoring-constraints.py` line 75 | `heading_re = re.compile(r"^(#{1,6})\s+(.+?)\s*$")` | Use `Acceptance Criteria\n====` | Section is not scanned | Add support for Setext heading syntax. |

### Minor
| ID | Description | Location | Evidence | Suggested action |
|---|---|---|---|---|
| X-7 | `actual_executed_family` exact match inconsistency | `scripts/verify-lifecycle.sh` line 1672 | `if actual_executed_family in author_families:` | `_validate_orchestrator_artifact` uses `same_provider` but receipt check uses exact family match. Align them if provider exclusion is intended. |
| X-8 | `gpt` inference misses `o1`/`o3` | `scripts/verify-family-dispatch.sh` line 1509 | `exp_model.lower().startswith("gpt-")` | Add `o1` and `o3` prefix checks or rely strictly on explicit `authoring_session_family`. |

## Verdict
Request changes
The remediation implements valuable strictness, but introduces critical bypass vectors in its new enforcement mechanisms. The inference of `authoring_session_family` critically breaks P14 constraints by enabling orchestrator spoofing. Furthermore, the `token-scope` and `verify-post-d6-scope.sh` checks fail open silently when regular expressions miss or markers are improperly injected.

## 10. Notes
The tier-fallthrough logic correctly prevents downstream bleeding for failed raw transcripts and malformed verdict frontmatter. The outstanding issues rest purely in string matching and regular expression scoping boundaries.
