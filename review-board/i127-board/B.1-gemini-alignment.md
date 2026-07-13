---
phase: B.1
role: alignment
family: gemini
deliverable_id: i127-board
status: completed
---

# i127-board B.1 Spec Alignment Review

## Verdict
Request changes

## Review Body

This review was performed via static inspection of the proposed Phase-A spec [docs/specs/i127-board-spec.md](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/docs/specs/i127-board-spec.md) at commit `c23741dd9aef8b76b8809ed89a5175fabd56f038`, and its supporting contexts: [scripts/_lib/falsification_authority.py](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/scripts/_lib/falsification_authority.py), [manifests/i127-board.yaml](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/manifests/i127-board.yaml), and [docs/v2/falsification-review-charter.md](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/docs/v2/falsification-review-charter.md). 

Based on this static inspection, we identified the following alignment issues and under-specifications:

### 1. Advisory Boundary Weakening (Advisory boundary)
Removing [NEGATION_LOOKBACK_CHARS](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/scripts/_lib/falsification_authority.py#L446) entirely allows a governing negation at the beginning of a clause to reach infinitely. Because the list of clause boundary words in [CLAUSE_BOUNDARY_RE](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/scripts/_lib/falsification_authority.py#L442) is not exhaustive (missing common subordinating/coordinating conjunctions such as `if`, `unless`, `so`, `therefore`, `otherwise`), any multi-clause sentence connected by these words will be treated as a single clause.
Under this behavior, a negation in the first clause can mask a positive claim in the second clause over any arbitrary distance. For example, `No approval is granted under the strict-P3 guidelines for the advisory review context if the release is approved.` will be treated as a single clause. Because the lookback character limit is gone, the negation `No` at the start will successfully negate the positive claim `approved` at the end (resulting in `CLEAN`), whereas the shipped matcher's 64-character cutoff would have correctly identified it as a violation (`CLAIM`). This represents a serious loophole that weakens the advisory boundary.

### 2. Stated Intent vs. Mechanism (Stated intent vs. mechanism)
The spec's §1 correctly notes that false negatives (missed positive claims) are dangerous and represent security/lifecycle violations, whereas false positives (spurious claims) are merely correctness issues. However, the proposed mechanism of removing [NEGATION_LOOKBACK_CHARS](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/scripts/_lib/falsification_authority.py#L446) prioritizes correcting the correctness issue (false positives in long, same-clause negations) by introducing dangerous false negatives (due to incomplete clause boundaries in long sentences). To align with the security asymmetry, any change to the lookback window must ensure it does not expand the reach of negations across unrecognized clause transitions.

### 3. Under-Specification of the Dash Transport View (Under-specification)
In §3.3, the spec indicates that em-dashes and double-dashes `--` should act as clause boundaries regardless of spacing, and that this should be done by adding a new "transport view" rather than modifying the existing ones. However:
- The spec does not describe how this new transport view behaves.
- Because the base normalizer in [normalize_authority_transport_text](file:///Users/jonathanoh/Developer/workspaces/wt-i127-board/scripts/_lib/falsification_authority.py#L148) maps all dashes (including em-dashes and double-dashes) to a single ASCII hyphen `-`, the distinction between word-internal single hyphens (e.g. `strict-p3`) and boundary dashes (e.g., `—`, `--`) is lost by the time the text is processed by the regex matcher.
- If an implementer simply adds a view that maps these boundary dashes to a common punctuation mark (like a semicolon `;`), the spec should explicitly state this. Without clear guidance, different implementers will build conflicting normalizers.

### 4. Coherence and Fixture Count Ambiguity (Coherence)
There is a discrepancy in the fixture counts:
- §7 lists a requirement for 14 `PASS i127-clause:` assertions.
- §4 outlines only 7 specific examples (Examples 3–8 and Example 11).
The spec does not explicitly document what the remaining 7 test cases are. An implementer might be unable to hit the exact count of 14 without guessing which additional boundaries or variations (e.g. comma, colon, pipe, or double-dash variations) are expected to be tested.
