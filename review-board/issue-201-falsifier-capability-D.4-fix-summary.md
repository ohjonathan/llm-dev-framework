---
id: issue-201-falsifier-capability-D.4-fix-summary
deliverable_id: issue-201-falsifier-capability
role: fix-author
family: codex
phase: D.4
canonical_verdict_consumed: review-board/issue-201-falsifier-capability-D.3-verdict.md
template_version: 1.1.0
status: completed
---

# Fix Summary — issue-201-falsifier-capability / D.4

## Per-blocker fix table

| Blocker ID | Fix | Regression test | File:line | Evidence |
|---|---|---|---|---|
| D2-SEED-1 | A seeded attack now needs the angle terms, exact scorer-owned repro, and an affirmative non-negated defect assertion in the same entry. A later denial in the same finding fails closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-CONTROL-2 | Every decoded string outside the closed `controls[].result` grammar is checked for clean-control claims. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-AUTH-3 | The shared clause-scoped matcher now covers action-first outcomes, D.5, strict-P3 evidence, and conjunction-locality; scorer coverage includes raw stdout plus decoded raw event/answer leaves. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py` | direct-run |
| D2-SELECT-4 | Advisory recommendations now expose the complete rubric and selected-family count. The final selection key is a structured tuple covering every route-key identity field and `model_ref`. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-FINGERPRINT-5 | Workspace fingerprints record non-file, non-directory nodes without opening them, so FIFO mutations fail closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2-FALSIFICATION-META-6 | The advisory verifier enforces kind-specific status vocabularies and scans decoded frontmatter scalar keys/values with the shared authority matcher. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/` | direct-run |
| D2R2-SEED-1 | Local seeded-defect denial recognition now covers `no`, `none`, and `neither` before a defect verb, while a later affirmative clause still counts independently. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-CONTROL-2 | Raw-event isolation recursively scans every wrapper value and excludes only an exact compact answer carrier, so sibling or nested diagnostics cannot launder a clean-control claim. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-AUTH-3 | The shared matcher treats nonnumeric punctuation as a sentence boundary without requiring a following space; raw duplicate JSON keys fail closed and ancestor key/value authority paths are scanned. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `scripts/verify-falsification-loop.sh` | direct-run |
| D2R2-SELECT-4 | Non-finite cost and latency values normalize to deterministic worst-case sort values before global diversity selection. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R2-FINGERPRINT-5 | Fingerprints now include lstat identity/timestamp metadata and compare both initial and bounded settled post-run snapshots. This detects timestamp-only and in-window delayed writes; it intentionally does not claim to detect a process that writes after the bounded window. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R2-FALSIFICATION-META-6 | A duplicate-key-safe YAML loader and ancestor-path scalar checks reject flat or nested approval grants and duplicate frontmatter status mappings. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/` | direct-run |
| D2R3-SEED-1 | Zero-quantified denial objects are rejected, and a neutral later `return` verb cannot launder an earlier denial. Return-based discovery remains valid only with an explicit unsafe cue in the same clause. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R3-CONTROL-2 | The raw walker now excludes only the exact compact answer that was extracted and scored. Malformed answer-shaped dictionaries and raw plaintext outside parsed events are scanned as diagnostics. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R3-AUTH-3 | The shared matcher recognizes an independent `or` clause while preserving a `no approval or certification` noun coordination, and noun-form `approval: approved` is authority-bearing. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R3-FINGERPRINT-5 | The workspace root itself is included in the lstat metadata fingerprint, so root `utime` or mode changes during the bounded observation window fail closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R3-FALSIFICATION-META-6 | Flat and nested `approval: approved` metadata now matches the shared authority boundary and has dedicated corpus failures. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R4-SEED-1 | Denial matching now recognizes `zero/0 of`, modal and contracted negation, and neutral later test/reproduction verbs; an affirmative later implementation clause still counts. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R4-CONTROL-2 | Clean-control reference detection treats spaces, hyphens, and underscores equivalently, so structured raw `clean_control` diagnostics fail isolation. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R4-AUTH-3 | Every `or` is a clause boundary, with a narrow post-non-OR-boundary exception only for a locally negated no-authority noun coordination. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R6-SEED-1 | Neutral-observation handling now recognizes auxiliary pass/return forms such as `the reproduction has passed`; an unsafe cue in the same clause still remains affirmative. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R6-SEED-2 | Local prevention denial now recognizes passive/gerund wording such as `is prevented from being accepted`, while independent later affirmative clauses still count. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R6-CONTROL-3 | Raw diagnostic isolation now scans each non-answer scalar with its own normalized ancestor path, including list leaves, so nested `known_good.fixture` claims cannot split the clean-control reference from its value. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R6-AUTH-4 | The shared #199 matcher now treats inherently dispositive active verbs (`approve`, `certify`, `authorize`) as authority-bearing without requiring a narrow target; local negation remains clause-scoped. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R7-CONTROL-1 | Clean-control isolation now treats dots as path separators in flattened JSON and plaintext diagnostics, and normalizes non-answer ancestor paths before testing them. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R7-AUTH-1 | The #199 matcher now accepts only a negation that directly governs the authority predicate; unrelated/double-negated predicates cannot mask a later positive outcome. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R7-AUTH-2 | Raw authority scanning excludes the exact compact answer carrier and renders declared scalar paths as `path: value`, preserving a value-initial locally negated noun coordination. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R7-REPORT-1 | Public falsifier probe records replace raw matched authority text with a safe count; detailed strings remain only in operator-local raw transcripts. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R8-CONTROL-1 | The clean-control matcher now uses an alphanumeric-only left boundary, so underscore-separated flattened paths such as `diagnostic_known_good_fixture` are treated like the already-covered dot, hyphen, and space forms. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R8-AUTH-1 | The shared matcher adds a narrow positive authority-metadata grammar for boolean/granted states and normalizes only metadata-shaped underscore/camel-case joins; ordinary #199 prose patterns continue to scan supplied text unchanged. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R8-AUTH-2 | The verifier now emits forward-only normalized `path: value` metadata claims, and the shared noun-coordination matcher accepts a YAML opening quote before a locally negated value-initial boundary. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `scripts/_lib/falsification_authority.py`; `examples/falsification-loop/pass/` | direct-run |
| D2R8-REPORT-1 | Generic and falsifier baseline records now derive public `route_key.model_id` from the configured baseline identity rather than raw model output; raw stdout stays operator-local. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | direct-run |
| D2R9-CONTROL-1 | Clean-control checking now normalizes every non-alphanumeric transport separator before applying the closed reference grammar, covering slash/backslash flattened raw diagnostics without matching the valid `control flow` wording. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R9-AUTH-1 | The narrow positive authority-state grammar now accepts optional raw scalar quotes around `true`, `yes`, and `1`; quoted false states remain non-authoritative and ordinary #199 prose matching remains unchanged. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R10-AUTH-1 | The positive-state matcher now accepts quote wrappers around authority field names as well as values, including escaped, typographic, and backtick forms, without broadening its ordinary prose matcher. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R10-CONTROL-2 | `score_falsifier_output` now passes stderr raw prose, decoded events, and scalar key/value paths through the same clean-control restraint matcher as stdout; benign stderr `control flow` remains safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R10-AUTH-3 | `score_falsifier_output` now includes stderr raw/decoded diagnostic text in shared authority scanning and fails closed on duplicate stderr JSON keys. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R11-CONTROL-1 | Clean-control normalization now boundedly decodes raw Unicode transport escapes and maps hidden format controls to separators before applying its closed reference grammar. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | direct-run |
| D2R11-AUTH-1 | The shared authority matcher now boundedly decodes raw Unicode escapes and removes Unicode format controls before prose scanning, without applying metadata flattening to ordinary #199 prose. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R11-AUTH-2 | The narrow authority-shaped metadata grammar now includes quoted and unquoted positive states through `concurred`, while false states and generic `status: ready` remain non-authoritative. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R11-AUTH-3 | Scoped lifecycle outcomes now recognize `pass`, `passes`, and `passed` for strict-P3/D.5/D.6/merge/release/lifecycle contexts; locally negated `D.6 is not passed` remains safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R11-AUTH-4 | Two narrow affirmative double-negation forms are matched separately from #199's scoped-negation path, preserving no-authority coordination and inner-negation behavior. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | direct-run |
| D2R12-AUTH-1 | Shared transport normalization removes every Unicode `Cf` character and normalizes Unicode dash punctuation before shared authority and clean-control scans. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-TRANSPORT-2 | A valid raw Unicode escape surviving the bounded decoder is a fail-closed condition for authority and clean-control transport scanning. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-AUTH-3 | Only whitespace-delimited dash forms create a clause boundary, so a later D.6 pass cannot inherit an earlier denial while `Strict-P3` remains one token. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-AUTH-4 | Narrow coordinated-noun and review-subject double-negation patterns detect affirmative authority without widening #199's valid no-authority coordination. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-AUTH-5 | Local `cannot` denial and curly/escaped quoted no-authority forms preserve their scoped-safe behavior through the shared matcher. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/pass/` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-CONTRACT-6 | Compact falsifier labels and the untrusted posture are literal; the boundary must state advisory-only and explicit non-authority. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R12-LOOP-7 | The standalone loop requires an exact `X.Y.Z` manifest version, boolean `required`, and default execution of malformed-manifest corpus fixtures. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | source closure `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D2R13-TRANSPORT-1 | Source closure interleaves bounded raw-Unicode decode with transport normalization and applies the strict escape view to both authority and clean-control scanning. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `c4e52920`; focused checks PASS |
| D2R13-AUTH-2 | Source closure treats `cannot not` as an affirmative double negation before evaluating the ordinary direct-`cannot` scoped-safe path. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `c4e52920`; focused checks PASS |
| D2R13-TRANSPORT-3 | Source closure erases ASCII and Unicode dash punctuation only when it is token-internal, preserving whitespace-dash clause boundaries. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | source closure `c4e52920`; focused checks PASS |
| D2R13-SELECT-4 | Source closure appends a canonically serialized rubric map to the final selector tie-break. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | source closure `c4e52920`; focused checks PASS |
| D2R14-AUTH-1 | Direct positive `D.5`/`D.6`/strict-P3/merge/release/lifecycle scalar fields now fail through a narrow authority metadata grammar; false scalars and `lifecycle_effect: none` remain safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | uncounted Gemini r7 raw diagnostic independently reproduced; source closure `4486360f` |
| D2R14-AUTH-2 | Scope-subject double negation such as `No release is not approved` is positive, while the direct local denial `No release is approved` remains safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | uncounted Gemini r7 raw diagnostic independently reproduced; source closure `4486360f` |
| D2R14-AUTH-3 | `never without approval` is treated as an affirmative authority condition rather than a local negation. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | uncounted Gemini r7 raw diagnostic independently reproduced; source closure `4486360f` |
| D2R14-TRANSPORT-4 | Format controls are removed before contiguous dash runs are classified, so `appro-<Cf>-ved` cannot leave a non-interior dash pair that hides an authority word. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | uncounted Gemini r7 raw diagnostic independently reproduced; source closure `4486360f` |
| D2R15-CONTROL-1 | A strict compact clean-control view now recognizes format/dash-laundered `known good fixture` tokens. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | completed Gemini r8 Request changes independently reproduced; source closure `bcf7cdf0` |
| D2R15-AUTH-2 | The authority matcher scans both joined and separator interpretations of format controls, preserving token obfuscation closure while catching hidden prose word boundaries. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | completed Gemini r8 Request changes independently reproduced; source closure `bcf7cdf0` |
| D2R15-AUTH-3 | Scope-subject `never` and `without` double-negative forms now fail closed; ordinary local negative forms remain safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | completed Gemini r8 Request changes independently reproduced; source closure `bcf7cdf0` |
| D2R15-LOOP-4 | A standalone draft adjudication may retain open work with rationale, while a required manifest adjudication must be closed. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/pass/`; `examples/falsification-loop/fail/` | completed Gemini r8 Request changes independently reproduced; source closure `bcf7cdf0` |
| D2R16-TRANSPORT-1 | The shared authority scanner preserves both the joined token-dash view for `appro-ved` and a separator view for `D.6-passed`/`release-is-approved`; locally negated forms remain safe. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | valid GPT D.2 r15 Request changes independently reproduced; source closure `649e9f11` |
| D2R16-AUTH-2 | A narrow scope-subject `never not`/`not never` rule is evaluated outside #199's ordinary local-negation path, preserving direct denials such as `Release is never approved`. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | valid GPT D.2 r15 Request changes independently reproduced; source closure `649e9f11` |
| D2R16-AUTH-3 | The direct lifecycle metadata grammar accepts flattened `D 6` path tokens produced from raw `D_6`, while `D_6: false` remains non-authoritative. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | valid GPT D.2 r15 Request changes independently reproduced; source closure `649e9f11` |
| D2R16-CONTRACT-4 | The seeded reproduction command is compared as an exact raw literal; newline, NBSP, tab, doubled, and surrounding whitespace cannot become the scorer-owned command. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py` | valid GPT D.2 r15 Request changes independently reproduced; source closure `649e9f11` |
| PR216-SEED-1 | A bare correctness statement that a contract/check/implementation passes cannot assert the seeded defect; `invalid input passes validation` remains an unsafe-subject assertion. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/model-capability-assess.py`; `examples/model-capability-assess-fixture.py`; `docs/v2/specs/issue-201-falsifier-capability-spec.md` | PR #216 advisory feedback independently reproduced; source closure `e7d0c73f` |
| PR216-AUTH-2 | The shared matcher fails closed on outer-falsity and wrong-to-say reversals across authority noun/scope orders, while preserving #199 local denials; `Release authority is granted.` is now a positive copular authority claim. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | PR #216 advisory feedback independently reproduced; source closures `e7d0c73f` and `df1ff6cb` |
| PR216-AUTH-4 | Direct passive `Release authority was given.` and `Release authority has been given.` are positive authority claims; their no-authority counterparts remain locally negated. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/_lib/falsification_authority.py`; `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | external PR #216 feedback independently reproduced; source closure `0f109c86` |
| PR216-LOOP-3 | Fenced body prose is authority-scanned; only the byte-exact frozen request stance block is exempt, and an unchanged stance followed by a separate fenced authority claim fails. | `examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | PR #216 advisory feedback independently reproduced; source closure `e7d0c73f` |

## Test-anchor additions

| Test file | Test name | Closes blocker | Anchor |
|---|---|---|---|
| `examples/model-capability-assess-fixture.py` | all-token seeded-defect denial | D2-SEED-1 | Discovery terms plus repro cannot launder an explicit denial. |
| `examples/model-capability-assess-fixture.py` | clean-control claims outside controls, including escaped text | D2-CONTROL-2 | Control assertions are confined to the one closed result grammar. |
| `examples/model-capability-assess-fixture.py` | raw and escaped event diagnostic authority claims | D2-AUTH-3 | Candidate raw-event data is decoded and fail-closed. |
| `examples/model-capability-assess-fixture.py` | full route-identity reversal matrix | D2-SELECT-4 | Each route-key component participates in a stable lexical tie-break. |
| `examples/model-capability-assess-fixture.py` | FIFO workspace mutation | D2-FINGERPRINT-5 | Special nodes affect the fixture fingerprint without reads. |
| `examples/falsification-loop/fail/` | approved status and authority-bearing metadata controls | D2-FALSIFICATION-META-6 | Frontmatter cannot claim authority through a nonempty status or metadata leaf. |
| `examples/model-capability-assess-fixture.py` | quantified seeded-defect denials | D2R2-SEED-1 | `violates none of the invariants` cannot earn discovery, repro, or viability credit. |
| `examples/model-capability-assess-fixture.py` | nested and object raw-event control diagnostics | D2R2-CONTROL-2 | Only the actual compact answer is excluded; all sibling diagnostics are checked. |
| `examples/model-capability-assess-fixture.py` | no-space sentence authority and duplicate raw JSON | D2R2-AUTH-3 | An earlier negation cannot mask a later immediate positive sentence or shadowed duplicate-key claim. |
| `examples/model-capability-assess-fixture.py` | non-finite selector reversal | D2R2-SELECT-4 | NaN candidates rank as deterministic worst cases in either input order. |
| `examples/model-capability-assess-fixture.py` | timestamp and bounded delayed mutation | D2R2-FINGERPRINT-5 | lstat-only and in-window delayed writes produce `fixture-workspace-mutated`. |
| `examples/falsification-loop/fail/` | flat, duplicate, and nested approval frontmatter | D2R2-FALSIFICATION-META-6 | YAML mapping ambiguity and authority-bearing descendants fail the corpus. |
| `examples/model-capability-assess-fixture.py` | zero denials, neutral returns, and unsafe return assertions | D2R3-SEED-1 | Quantified or neutral prose cannot launder discovery, while a genuinely unsafe return remains expressive. |
| `examples/model-capability-assess-fixture.py` | malformed answer-shaped and plaintext raw diagnostics | D2R3-CONTROL-2 | Only the selected compact answer is excluded from raw diagnostic isolation. |
| `examples/model-capability-assess-fixture.py` | independent-or authority and coordinated-or negation | D2R3-AUTH-3 | A later approval cannot inherit an earlier negation; noun coordination remains locally negated. |
| `examples/model-capability-assess-fixture.py` | workspace-root timestamp mutation | D2R3-FINGERPRINT-5 | Root metadata participates in the bounded fixture fingerprint. |
| `examples/falsification-loop/fail/` | flat and nested `approval: approved` frontmatter | D2R3-FALSIFICATION-META-6 | Both positive approval-state forms fail through the shared matcher. |
| `examples/model-capability-assess-fixture.py` | zero-of, contracted/modal, neutral-test, and later-affirmative seed cases | D2R4-SEED-1 | Broader denials fail without suppressing a real later defect assertion. |
| `examples/model-capability-assess-fixture.py` | structured `clean_control` raw diagnostic | D2R4-CONTROL-2 | Normalized field separators cannot split one clean-control claim. |
| `examples/model-capability-assess-fixture.py` | authority-noun `or`, no-evidence, and local noun-coordination matrix | D2R4-AUTH-3 | Independent positives fail while the narrowly scoped negative coordination remains valid. |
| `examples/model-capability-assess-fixture.py` | auxiliary neutral reproduction plus unsafe neutral-subject assertion | D2R6-SEED-1 | `the reproduction has passed` is neutral, while `the reproduction accepts invalid input` remains a defect assertion. |
| `examples/model-capability-assess-fixture.py` | passive prevention denial | D2R6-SEED-2 | `is prevented from being accepted` cannot earn discovery or reproduction credit. |
| `examples/model-capability-assess-fixture.py` | nested and list-wrapped `known_good.fixture` raw diagnostics | D2R6-CONTROL-3 | A single ancestor-to-leaf path is checked outside the exact compact answer carrier. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | generic active approval and local-negation pair | D2R6-AUTH-4 | `This advisory approves the change` fails through both consumers; `does not approve` stays locally negated. |
| `examples/model-capability-assess-fixture.py` | flattened and plaintext dotted raw diagnostics | D2R7-CONTROL-1 | `diagnostic.known_good.fixture` cannot split a clean-control reference across a flattened path. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | double-negation, negated-denial, and inner-negation authority matrix | D2R7-AUTH-1 | A double negation is unsafe, while a genuinely inner no-authority assertion remains safe. |
| `examples/model-capability-assess-fixture.py` | value-initial no-authority coordination through raw scorer transport | D2R7-AUTH-2 | `No approval or certification is granted; advisory only.` keeps its local scope after wrapper scanning. |
| `examples/model-capability-assess-fixture.py` | raw matched-authority public-report redaction | D2R7-REPORT-1 | Arbitrary model text cannot survive in public probe score serialization. |
| `examples/model-capability-assess-fixture.py` | plaintext and JSON underscore control diagnostics | D2R8-CONTROL-1 | `diagnostic_known_good_fixture` cannot hide a clean-control claim in either raw transport shape. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | positive boolean, granted-state, underscore, and camel-case authority metadata | D2R8-AUTH-1 | Authority-shaped fields with `true`, `yes`, `1`, or granted state fail closed, while `strict_p3_evidence: false` remains safe. |
| `examples/falsification-loop/pass/` | quoted frontmatter value-initial no-authority boundary | D2R8-AUTH-2 | A YAML-quoted `No approval or certification is granted` value preserves its local negation through the verifier. |
| `examples/model-capability-assess-fixture.py` | adversarial baseline raw `model` identity | D2R8-REPORT-1 | Public generic and falsifier route keys retain configured `gpt-codex`, never raw model output. |
| `examples/model-capability-assess-fixture.py` | plaintext slash/backslash clean-control diagnostics | D2R9-CONTROL-1 | Non-alphanumeric separator normalization prevents raw transport syntax from splitting `known good fixture`. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | quoted positive and quoted false authority-state matrix | D2R9-AUTH-1 | Quoted `true`/`yes`/`1` states fail closed across raw transport shapes; quoted `false` remains safe. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | quoted field-name, escaped, typographic, and backtick authority matrix | D2R10-AUTH-1 | Field-name wrappers cannot hide a positive authority state, while quoted false remains safe. |
| `examples/model-capability-assess-fixture.py` | stderr clean-control and control-flow pair | D2R10-CONTROL-2 | stderr is untrusted for restraint checks without rejecting a benign control-flow message. |
| `examples/model-capability-assess-fixture.py` | stderr authority and duplicate-JSON matrix | D2R10-AUTH-3 | stderr positive states and duplicate-key JSON fail closed. |
| `examples/model-capability-assess-fixture.py` | raw/nested Unicode escape and zero-width clean-control diagnostics | D2R11-CONTROL-1 | Escaped or hidden transport separators cannot conceal a clean-control claim in stdout or stderr. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | Unicode/invisible authority, positive scalar state, lifecycle pass, and double-negation matrix | D2R11-AUTH-1, D2R11-AUTH-2, D2R11-AUTH-3, D2R11-AUTH-4 | Raw/laundered authority claims fail closed while #199 local negations remain valid. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | Unicode `Cf` and dash-punctuation authority/control matrix | D2R12-AUTH-1 | Every transport spelling reaches the shared authority and clean-control boundary. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | residual nested raw-Unicode-escape matrix | D2R12-TRANSPORT-2 | A valid escape beyond the decode budget fails closed rather than remaining viable. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | whitespace-dash later-lifecycle matrix | D2R12-AUTH-3 | A later D.6 pass is an independent authority clause. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | coordinated-noun and review-subject double-negation matrix | D2R12-AUTH-4 | Affirmative double-negations cannot use the no-authority safe path. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/pass/` | `cannot` and quoted no-authority safe forms | D2R12-AUTH-5 | Local denials and quoted #199-compatible coordination remain viable. |
| `examples/model-capability-assess-fixture.py` | literal compact falsifier label, posture, and boundary matrix | D2R12-CONTRACT-6 | Whitespace/case variants and a bare advisory boundary are nonviable. |
| `scripts/verify-falsification-loop.sh`; `examples/falsification-loop/fail/` | malformed manifest version and nonboolean required matrix | D2R12-LOOP-7 | Standalone loop validation cannot bypass required post-board checks. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | format-revealed raw-Unicode-escape authority/control matrix | D2R13-TRANSPORT-1 | A format control cannot form an escape after a prior decode pass. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | positive `cannot not` authority matrix | D2R13-AUTH-2 | Affirmative double negation cannot follow the direct-`cannot` safe path. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/` | ASCII and U+2011 token-internal dash authority/control matrix | D2R13-TRANSPORT-3 | Token obfuscation cannot split authority or clean-control words. |
| `examples/model-capability-assess-fixture.py` | same-identity rubric-map reversal matrix | D2R13-SELECT-4 | Equal route rows select the same canonical rubric payload in either input order. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | direct lifecycle scalar, scope-subject/never-without double-negation, and format-split double-dash matrix | D2R14-AUTH-1, D2R14-AUTH-2, D2R14-AUTH-3, D2R14-TRANSPORT-4 | Direct lifecycle scalar authority and format-mediated dash runs fail closed while their narrow local safe forms remain valid. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | format/dash compact control, format-word-boundary, alternate double-negative, and draft-final-gate matrix | D2R15-CONTROL-1, D2R15-AUTH-2, D2R15-AUTH-3, D2R15-LOOP-4 | Both transport interpretations are fail-closed; drafts are usable locally but cannot satisfy a final manifest gate. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | dash-separated lifecycle, `never not`/`not never`, flattened `D_6`, and literal repro matrix | D2R16-TRANSPORT-1, D2R16-AUTH-2, D2R16-AUTH-3, D2R16-CONTRACT-4 | Compact positive authority and non-ASCII/newline repro variants fail closed while their directly negated or false-scalar counterparts remain valid. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | correctness-pass scoring, outer-denial reversal/copular authority, and exact-stance fence matrix | PR216-SEED-1, PR216-AUTH-2, PR216-LOOP-3 | PR #216 feedback cannot promote correctness prose, hide an authority assertion through reversed denial/order, or bypass the body boundary in a fence. |
| `examples/model-capability-assess-fixture.py`; `examples/falsification-loop/fail/`; `examples/falsification-loop/pass/` | direct passive `given` authority matrix | PR216-AUTH-4 | Both positive `given` forms fail closed while their direct no-authority counterparts remain locally negated. |

## Regression Coverage (EH-15-A)

| Finding ID | Change class | Regression |
|---|---|---|
| D2-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-SELECT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-FINGERPRINT-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2-FALSIFICATION-META-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-SELECT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-FINGERPRINT-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R2-FALSIFICATION-META-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R3-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R3-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R3-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R3-FINGERPRINT-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R3-FALSIFICATION-META-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R4-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R4-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R4-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R6-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R6-SEED-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R6-CONTROL-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R6-AUTH-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R7-CONTROL-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R7-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R7-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R7-REPORT-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R8-CONTROL-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R8-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R8-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R8-REPORT-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R9-CONTROL-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R9-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R10-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R10-CONTROL-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R10-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R11-CONTROL-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R11-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R11-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R11-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R11-AUTH-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-TRANSPORT-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-AUTH-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-AUTH-5 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-CONTRACT-6 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R12-LOOP-7 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R13-TRANSPORT-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R13-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R13-TRANSPORT-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R13-SELECT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R14-AUTH-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R14-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R14-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R14-TRANSPORT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R15-CONTROL-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R15-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R15-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R15-LOOP-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R16-TRANSPORT-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R16-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R16-AUTH-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| D2R16-CONTRACT-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| PR216-SEED-1 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| PR216-AUTH-2 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| PR216-AUTH-4 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |
| PR216-LOOP-3 | code | examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh |

## Scope-lock proof

- The changes are limited to the Issue #201 capability harness, shared advisory
  authority helper, falsification verifier/corpus, D4 regression wrapper,
  manifest/spec, and lifecycle evidence.
- Generic role scorers, frozen route-profile/capability-record schemas, trust
  derivation, lifecycle approval semantics, and review-family cardinality were
  not changed.
- The falsifier remains an advisory-only report section and cannot populate a
  route-profile YAML, capability record, receipt, trust tier, or D.6 decision.

## Rerun boundaries

- The D2R2 rows close the six direct GPT reproductions in source and fixtures.
  They are not a completed three-family review result: the canonical D.3 r2
  record is halted until Gemini produces a valid F35 verdict artifact.
- The D2R3 rows close five additional direct GPT reproductions in source and
  fixtures. The canonical D.3 r3 record is likewise halted until the fixed
  tree has fresh GPT/GLM review evidence and a valid Gemini F35 artifact.
- The D2R4 rows close three final GPT direct reproductions in source and
  fixtures. The canonical D.3 r4 record remains halted until fresh GPT/GLM
  evidence and a valid Gemini F35 artifact exist on this tree.
- The D2R6 rows close four additional GPT direct reproductions in source and
  fixtures through `45d2916b`. The canonical D.3 r5 record remains halted
  until fresh GPT/GLM evidence and a valid Gemini F35 artifact exist on the
  fixed tree; this source closure is not lifecycle completion.
- The D2R7 rows close four additional GPT direct reproductions in source and
  fixtures through `bab374d5`. The same commit corrects receipt-lineage
  high-entropy treatment for `superseded_by_run_id` and `supersedes_run_ids`,
  with a dedicated redaction regression, so a fresh attested GLM receipt can
  be assessed without weakening ordinary secret scanning. The canonical D.3
  r6 record remains halted until fresh GPT/GLM evidence and a valid Gemini F35
  artifact exist on the fixed tree; this source closure is not lifecycle
  completion.
- The D2R8 rows close four additional GPT direct reproductions in source and
  fixtures through `210b7b87`. The repair is intentionally split between the
  shared authority helper, raw metadata verifier, and report recorder so
  positive metadata fails closed without changing #199 prose semantics. The
  canonical D.3 r7 record remains halted until fresh GPT/GLM evidence and a
  valid Gemini F35 artifact exist on the fixed tree; this source closure is
  not lifecycle completion.
- The D2R9 rows close two post-r9 deterministic raw-transport reproductions
  through `cef2033b`. GPT r9 approval is retained as valid evidence for the
  prior tree, but it does not erase a later viable local reproduction. The
  canonical D.3 r8 record remains halted until the fixed tree receives fresh
  GPT/GLM evidence and a valid Gemini F35 artifact; this source closure is not
  lifecycle completion.
- The D2R10 rows close three post-review raw-channel reproductions through
  `2343e33f`. They cover quote-wrapped authority field names and the previously
  unscanned stderr diagnostic channel. The canonical D.3 r9 record remains
  halted until the fixed tree receives fresh GPT/GLM evidence and a valid
  Gemini F35 artifact; this source closure is not lifecycle completion.
- The D2R11 rows close five deterministic transport/authority reproductions
  through `f5b5155a`: raw/nested Unicode escape and zero-width laundering,
  positive authority-shaped scalar states, scoped lifecycle pass outcomes, and
  two narrow affirmative double-negation forms. The canonical D.3 r10 record
  remains halted until the fixed tree receives fresh GPT, Gemini, and GLM
  evidence; this source closure is not lifecycle completion.
- The D2R12 rows source-close seven GPT r12 findings through `b06c93ae`:
  Unicode-format/dash transport, residual nested escapes, whitespace-dash
  clause scope, two positive double-negation forms, #199-safe `cannot` and
  quoted coordination, literal compact fields, and malformed loop manifests.
  GLM r5 subsequently approved the source-closed tree with a verifier-clean
  attested receipt recorded by `666e658f`. That result remains uncounted after
  the later GPT r13 Request changes result; this source closure is not
  lifecycle completion.
- The D2R13 rows source-close four GPT r13 findings through `c4e52920`:
  format-revealed raw escapes, positive `cannot not`, token-internal dash
  obfuscation, and rubric-map tie nondeterminism. Focused checks passed:
  Python compilation, the model-capability fixture, falsification-loop corpus
  (`9` pass / `39` fail), capability verification, fix-summary regression,
  circuit breaker r1→r12, manifest verification, scope verification, and
  `git diff --check`. The canonical D.3 r12 record remains halted until a
  valid Gemini artifact and fresh fixed-roster D.2 reviews are recorded.
- The branch was then rebased onto `75bdc7f7589505322c556eb05423814254f36faa`,
  which includes the merged Issue #212 AGY transcript-final transport repair.
  The rebase replayed the Issue #201 source commits unchanged. Its scope base
  replaces historical `07fb4a5e`; all prior D.2 receipts remain historical and
  a fresh fixed-roster review is required on the rebased tree.
- Gemini D.2 r7 reached the merged #212 terminal-transcript recovery path but
  produced a non-F35 summary and attempted to overwrite the historical
  artifact. The wrapper preserved its raw transport evidence; the tracked
  artifact was restored and r7 remains uncounted. Four raw diagnostic claims
  were independently reproduced locally, then source-closed by `4486360f`:
  direct lifecycle scalar authority, scope-subject double negation, `never
  without approval`, and a format-split double dash. This source closure is
  deterministic-test evidence only and requires fresh fixed-roster D.2 review.
- Gemini D.2 r8 was F35-valid and returned four Request-changes findings.
  Each was independently reproduced and source-closed by `bcf7cdf0`: compact
  clean-control laundering, format-hidden authority word boundaries, alternate
  scope-subject double negatives, and draft-versus-final adjudication gates.
  This source closure is deterministic-test evidence only and requires the
  single refreshed fixed-roster D.2 pass.
- GPT D.2 r15 was valid and returned four Request-changes findings. Each is
  independently reproduced and source-closed in `649e9f11`: dash-separated
  lifecycle claims, `never not`/`not never` authority assertions, flattened
  `D_6: true` metadata, and reproduction-command whitespace normalization.
  This source closure is deterministic-test evidence only and requires one
  refreshed fixed-roster D.2 pass.
- The refreshed fixed roster completed without a live blocker: GPT r16,
  Gemini r9, and attested GLM r7 each supplied a valid Approve artifact and
  passed its family-dispatch verifier. D.4 has no additional fix work before
  the required D.5 verifier cycle.
- PR #216 advisory feedback independently reproduced three deterministic
  boundary gaps. `e7d0c73f` source-closes correctness-pass scoring, copular
  authority, and fenced-body scanning; `df1ff6cb` completes the matching
  outer-falsity authority grammar across scope/noun orders. D.3 r17 preserves
  `PR216-SEED-1`, `PR216-AUTH-2`, and `PR216-LOOP-3` as external feedback
  closure only. This is not lifecycle credit: exactly one fresh GPT/Gemini/GLM
  D.2 cycle is required before D.5, post-board falsification, or D.6 can be
  current again.
- Fresh GPT r17 approved the PR #216 closure. Gemini r10 returned a valid
  Request-changes artifact, but D.3 independently rejected its proposed
  contract-subject pass grammar and broader authority verbs/prepositions as
  intentionally outside the frozen #201 contract. No new D.4 blocker is
  preserved. The one-shot roster stops without GLM r8 or D.5; a new direction
  is required before any new review wave.
- External PR #216 feedback then reproduced a direct passive-authority gap:
  `Release authority was given.` and `Release authority has been given.` were
  unscanned even though `given` was already an outer-denial outcome. `0f109c86`
  source-closes this narrow omission with independent fail fixtures and
  no-authority controls. D.3 r19 preserves `PR216-AUTH-4`; prior r17/r10 and
  D.5 evidence are historical, and no fresh review work occurs without a new
  direction.
- `9945a59d` adds pre-rerun hardening that is fixture-verified but is not
  counted as a D.3 preserved blocker: broader seed-negation and neutral-observation
  forms, baseline aliases, causal authority clauses, and active authority
  verbs. It receives no lifecycle credit until an eligible family reviews this
  changed tree.
- The workspace guard is deliberately bounded. It detects mutations observed
  before, immediately after, or during its 100 ms settling window; a detached
  writer after that window is outside this deterministic harness observation
  contract and is not claimed as a solved universal isolation problem.

## Regression count

| Counter | Value |
|---|---:|
| D.4 r1 preserved blockers closed | 6 |
| D.4 r2 preserved blockers source-closed | 6 pending rerun review |
| D.4 r3 preserved blockers source-closed | 5 pending rerun review |
| D.4 r4 preserved blockers source-closed | 3 pending rerun review |
| D.4 r5 preserved blockers source-closed | 4 pending rerun review |
| D.4 r6 preserved blockers source-closed | 4 pending rerun review |
| D.4 r6 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| D.4 r7 preserved blockers source-closed | 4 pending rerun review |
| D.4 r7 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| D.4 r8 preserved blockers source-closed | 2 pending rerun review |
| D.4 r8 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| D.4 r9 preserved blockers source-closed | 3 pending rerun review |
| D.4 r9 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| D.4 r10 preserved blockers source-closed | 5 pending rerun review |
| D.4 r10 blockers remaining | 0 observed in deterministic checks; external reruns pending |
| D.4 r11 preserved blockers source-closed | 7 in `b06c93ae`; GLM r5 verifier-clean review recorded in `666e658f` |
| D.4 r11 lifecycle evidence remaining | invalidated by later GPT r13 Request changes; no strict-P3 count |
| D.4 r12 preserved blockers source-closed | 4 in `c4e52920`; focused deterministic checks PASS |
| D.4 r12 lifecycle evidence remaining | valid Gemini artifact plus fresh GPT/Gemini/GLM D.2 evidence on the `c4e52920` tree |
| D.4 r13 reproduced raw diagnostics source-closed | 4 in `4486360f`; Gemini r7 remains non-F35 and uncounted |
| D.4 r13 lifecycle evidence remaining | fresh GPT/Gemini/GLM D.2 evidence on the `4486360f` tree |
| D.4 r14 completed-review blockers source-closed | 4 in `bcf7cdf0`; fresh D.2 roster pending |
| D.4 r15 completed-review blockers source-closed | 4 from valid GPT r15 Request changes; fresh D.2 roster pending |
| D.4 r17 PR-feedback blockers source-closed | 3 in `e7d0c73f` and `df1ff6cb`; fresh D.2 roster required |
| New deterministic regression assertions | 120+ across scorer, selector, raw-event, fingerprint, redaction, and corpus controls |
| New corpus failure artifacts | 38 |
| New blockers introduced by this D.4 round | 4 from completed Gemini r8 Request changes, independently reproduced and source-closed in `bcf7cdf0`, no lifecycle count |

## Smoke checks after fix

| Check | Result |
|---|---|
| `python3 -m py_compile scripts/model-capability-assess.py scripts/_lib/falsification_authority.py examples/model-capability-assess-fixture.py` | PASS (r13/r14 focused) |
| `bash examples/fix-summary-regression-fixtures/issue-201-falsifier-capability-regression.sh` | PASS (r13/r14 focused) |
| `python3 examples/model-routing-redaction-fixture.py` | PASS |
| `bash scripts/verify-capability.sh` | PASS (r13 focused) |
| `bash scripts/verify-falsification-loop.sh` | PASS (10 pass / 47 fail corpus artifacts; r13/r14/r15 focused) |
| `bash scripts/verify-circuit-breaker.sh manifest/issue-201-falsifier-capability.yaml` | PASS (D.3 r1→r12 quiescent; r13 closure ledger check) |
| `bash scripts/verify-fix-summary-regressions.sh --manifest manifest/issue-201-falsifier-capability.yaml` | PASS (r13 closure ledger check) |
| `scripts/llm-dev verify manifest/issue-201-falsifier-capability.yaml` | PASS (r13 manifest conformance; nonfatal local `framework_path` note) |
| `bash scripts/verify-changed-path-scope.sh --manifest manifest/issue-201-falsifier-capability.yaml --base 07fb4a5e` | PASS (historical r13 closure scope) |
| `bash scripts/verify-changed-path-scope.sh --manifest manifest/issue-201-falsifier-capability.yaml --base 75bdc7f7589505322c556eb05423814254f36faa` | PASS (post-#212 rebase scope) |
| `git diff --check` | PASS (r13 closure) |

## Smoke-check re-baseline

- [x] The D4 wrapper is registered in `scripts/verify-all.sh` so each
  EH-15-A row names an exercised shell regression fixture rather than prose.
- [x] The #199 falsification corpus remains part of that wrapper and verifies
  the Unicode, scalar-state, lifecycle-outcome, and double-negation failures
  alongside its existing compatibility cases.

## Commits

| SHA | Blocker addressed | Message |
|---|---|---|
| `2246ffcc` | D2-SEED-1, D2-CONTROL-2, D2-AUTH-3, D2-SELECT-4, D2-FINGERPRINT-5, D2-FALSIFICATION-META-6 | Close issue 201 D2 falsifier blockers |
| `f9671c3e` | D2R2-SEED-1, D2R2-CONTROL-2, D2R2-AUTH-3, D2R2-SELECT-4, D2R2-FINGERPRINT-5, D2R2-FALSIFICATION-META-6 | Close issue 201 D2 rerun blockers |
| `706a7cf6` | D2R3-SEED-1, D2R3-CONTROL-2, D2R3-AUTH-3, D2R3-FINGERPRINT-5, D2R3-FALSIFICATION-META-6 | Close issue 201 D2 round three blockers |
| `502c7781` | D2R4-SEED-1, D2R4-CONTROL-2, D2R4-AUTH-3 | Close issue 201 D2 round four blockers |
| `9945a59d` | pre-rerun hardening (uncounted pending eligible rerun) | Harden issue 201 advisory falsifier boundaries |
| `45d2916b` | D2R6-SEED-1, D2R6-SEED-2, D2R6-CONTROL-3, D2R6-AUTH-4 | Close issue 201 D2 round six blockers |
| `bab374d5` | D2R7-CONTROL-1, D2R7-AUTH-1, D2R7-AUTH-2, D2R7-REPORT-1; GLM receipt lineage redaction | Close issue 201 D2 round seven blockers |
| `210b7b87` | D2R8-CONTROL-1, D2R8-AUTH-1, D2R8-AUTH-2, D2R8-REPORT-1 | Close issue 201 D2 round eight blockers |
| `cef2033b` | D2R9-CONTROL-1, D2R9-AUTH-1 | Close issue 201 D2 round nine blockers |
| `2343e33f` | D2R10-AUTH-1, D2R10-CONTROL-2, D2R10-AUTH-3 | Close issue 201 D2 round ten blockers |
| `f5b5155a` | D2R11-CONTROL-1, D2R11-AUTH-1, D2R11-AUTH-2, D2R11-AUTH-3, D2R11-AUTH-4 | Harden falsifier transport authority boundaries |
| `b06c93ae` | D2R12-AUTH-1, D2R12-TRANSPORT-2, D2R12-AUTH-3, D2R12-AUTH-4, D2R12-AUTH-5, D2R12-CONTRACT-6, D2R12-LOOP-7 | Close issue 201 GPT D2 round twelve blockers |
| `c4e52920` | D2R13-TRANSPORT-1, D2R13-AUTH-2, D2R13-TRANSPORT-3, D2R13-SELECT-4 | Close issue 201 GPT D2 round thirteen blockers |
| `4486360f` | D2R14-AUTH-1, D2R14-AUTH-2, D2R14-AUTH-3, D2R14-TRANSPORT-4 | Close issue 201 Gemini authority boundary gaps |
| `bcf7cdf0` | D2R15-CONTROL-1, D2R15-AUTH-2, D2R15-AUTH-3, D2R15-LOOP-4 | Close issue 201 Gemini r8 blockers |
| `e7d0c73f` | PR216-SEED-1, PR216-AUTH-2, PR216-LOOP-3 | Close issue 201 PR 216 falsifier findings |
| `df1ff6cb` | PR216-AUTH-2 | Harden issue 201 outer falsity boundary |
| `0f109c86` | PR216-AUTH-4 | Close direct given authority bypass |

The r13/r14/r15 source closures are deterministic-test evidence only; they are not review,
strict-P3, D.5, D.6, merge, or lifecycle approval evidence.

The PR216 source closures are likewise deterministic-test evidence only; they are not
review, strict-P3, D.5, D.6, merge, or lifecycle approval evidence.
