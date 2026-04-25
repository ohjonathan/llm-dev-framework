---
id: framework-integrity-remediation-B.1-r5-gemini-adversarial
deliverable_id: framework-integrity-remediation
phase: B.1
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---

# Adversarial Review — framework-integrity-remediation / B.1 / gemini

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |
|------------|------------------------|-----------------|
| Verifier detects hollow verdicts. | §4.9 only checks frontmatter and paths, missing the body content entirely. | Hollow files easily bypass the core integrity check. |
| NFKC normalization stops bypasses. | NFKC preserves zero-width spaces (U+200B) and markdown tags split regex matches. | Forbidden phrases can be trivially hidden. |
| Families are trustworthy. | The script doesn't validate `family:` strings against a known enum. | Arbitrary strings bypass the ≥3 distinct families check. |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |
|---------|----------------|-------------------|
| Product round catch-22 | Halted B.1 rounds must be listed for cardinality, but verifier rejects `status: halted`. | Valid frameworks fail verifier. |
| Missing Tier B check | §4.9 `--postmortem` mode omits the Tier B transcript durability check altogether. | Non-compliant postmortems are promoted. |

## 3. Diagram completeness attack
Mismatches found: §8 Risk #2 mitigation claims the verifier checks verdict files for canonical body fields, but §4.9's verifier design omits this entirely. §4.7 claims Tier B durability is mechanically enforced, but §4.9 `--postmortem` mode lacks this check. Mismatches are **blocking**.

## 4. Edge case inventory
- Zero-width spaces inside forbidden phrases (e.g. `frame<ZWS>work`).
- Markdown comments inside forbidden phrases (e.g. `framework<!-- --> discipline`).
- Halted user-facing product rounds.
- Case-sensitivity of YAML strings (`Claude-Opus` vs `claude-opus`).
- Fake family names (`family: fake-1`).

## 5. Security surface
The verifier uses string equality on unvalidated YAML frontmatter fields (`family`) from untrusted files. This permits label laundering where an orchestrator mints arbitrary distinct family names to bypass P3.

## 6. Blind-spot identification
The author missed the interaction between the cardinality requirement (list every executed round) and the Template 19 strict status validation (reject `halted`), making it impossible to pass validation if a Product review round legitimately halted and was retried.

## 7. Risk-assessment override
The risk level of HIGH is correct. However, the claimed mitigations are incomplete, particularly for Risk #2 where the verifier lacks the actual logic to parse verdict bodies.

## 8. Issues found

### Blocking (Critical)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| X-1 | Hollow-artifact bypass remains open: §8 claims the verifier parses verdict bodies for canonical fields (blockers, evidence), but §4.9 omits this entirely. | §4.9 / §8 | static-inspection | Orchestrator creates an empty `phase-b-canonical-verdict.md` with only frontmatter. Verifier passes it. | Observed verifier lacks verdict body checks; expected body parsing for canonical sections. | Add explicit step in §4.9 to parse cited verdict files' bodies for required canonical headers. |
| X-2 | Tier B durability mechanical enforcement is missing: §4.7 claims mechanical downgrade if transcripts aren't preserved, but §4.9 `--postmortem` mode omits this check. | §4.7 / §4.9 | static-inspection | Orchestrator promotes a postmortem citing unpreserved Tier B evidence. Verifier passes it. | Observed §4.9 lacks Tier B checks; expected §4.9 to assert durability before allowing `governing_input: true`. | Add a step to §4.9 `--postmortem` mode to parse the Tier B durability section and snapshot path. |
| X-3 | Forbidden-phrase scanner Unicode/Markdown bypass: NFKC normalization does not remove zero-width spaces (U+200B), and scanning raw markdown allows comment tags to split words. | §4.9 / §5.3 | static-inspection | Orchestrator uses zero-width spaces or `framework<!-- --> discipline`. Regex fails to match. | Observed raw markdown regex allows bypasses; expected scanner to strip formatting and zero-width chars. | Strip markdown tags/comments and remove zero-width characters before regex matching. |
| X-4 | Label laundering via unvalidated family names: The ≥3 distinct families check doesn't validate families against an enum, allowing arbitrary fake families. | §4.9 | static-inspection | Orchestrator fabricates verdicts with `family: fake-1`, `fake-2`, `fake-3`. Verifier counts 3 distinct, non-author families. | Observed unvalidated string comparison; expected validation against known project model families. | Validate every extracted `family:` string against a strict enum of configured model families. |
| X-5 | User-facing Product verdict status catch-22: Legitimately halted Product rounds must be cited for cardinality, but will fail the strict `status: completed` check. | §4.6 / §4.9 | static-inspection | Product review halts (B.1), then passes in B.1-r2. Retro cites both. Verifier fails the run on the halted entry. | Observed `status: completed` mandated for all entries; expected allowance for prior halted rounds. | Relax check so non-final rounds may carry `status: halted`, provided ≥1 round is `completed`. |
| X-6 | Author-family exclusion case-sensitivity bypass: The `family == author_family` check can be bypassed via case manipulation in YAML strings. | §4.9 | static-inspection | Set author `claude-opus` in retro, but `Claude-Opus` in the fake verdict file. Case-sensitive equality fails. | Observed case-sensitive comparison; expected case-insensitive and normalized check. | Downcase and strip strings before comparing `family` to `author_family`. |

### Should-fix (Major)

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| S-1 | Missing validation of Product `family` exclusion exception: The spec allows Product reviewers to overlap with engineering families, but this exception's boundary is loosely defined. | §4.9 | static-inspection | Verify if Product family counts towards the ≥3 engineering families unintentionally. | N/A | Ensure Product families are strictly separated from engineering cardinality math. |

### Minor

| ID | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |
|----|-------------|----------|----------|--------------|----------------------|------------------|
| M-1 | Redundant wording in `## 5. Security surface` | N/A | static-inspection | N/A | N/A | N/A |

## 9. Verdict
Needs Fixes

## 10. Notes
The verifier's reliance on self-reported, unvalidated strings (like `family`) and simplistic string matching (regex on raw markdown) severely undermines the framework's mechanical integrity. The most critical issue is the discrepancy between what §8 claims the verifier does (checking body contents for canonical fields) and what §4.9 actually instructs Phase C to implement.
