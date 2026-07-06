Output ONLY the ALIGNMENT review document, filled in. Your reply's VERY FIRST character must be '-' (start of '---'). NOTHING before it.

CRITICAL OUTPUT RULES:
- Do NOT run shell commands. Inspect by reading files only.
- Do NOT create, write, or save any file. Your entire reply is the document streamed to stdout.
- The ONLY evidence label permitted anywhere in your output is exactly: static-inspection.
- Do not write direct-run, orchestrator-preflight, or command-result claims.

You are writing an ALIGNMENT review for EH-14 adversarial-slot asymmetry at phase D.2. Author family = codex/openai, so codex is excluded.

Read these files by static inspection:
- docs/v2/specs/v2-eh14-adversarial-slot-asymmetry-spec.md
- templates/05-review-board-adversarial.md
- examples/eh14-adversarial-slot-asymmetry-fixture.py
- scripts/verify-all.sh
- manifest/eh14-advslot.yaml
- docs/trackers/engineering-health.md
- review-board/eh14-advslot-board-preflight.md
- review-board/eh14-advslot-D.2-dispatch-intent.yaml
- templates/03-review-board-peer.md, templates/04-review-board-alignment.md, templates/06-meta-consolidator.md only to confirm their retained surfaces; do not request edits to them unless EH-14 accidentally modified them.

Alignment lens:
1. Check Template 05 implements the frozen spec's operational/substantive boundary, outcome ban, ambiguous-default rule, no substantive-facts slot, fixed falsification stance, four generic hunt classes, and repro-required-per-finding.
2. Check the fixture covers zero non-whitespace undeclared residue for the clean adversarial sample, catches unsanitized substantive preflight, and asserts Templates 03/04/06 retained their required surfaces.
3. Check the manifest and board artifacts use the required strict-P3 roster and keep dispatch wrappers, Templates 03/04/06, strict-P3 semantics, evidence labels, receipt schemas, and historical artifacts outside implementation scope.
4. Flag any divergence from the frozen spec with doc-section authority and a deterministic static-inspection reproduction.

Output exactly this document shape:
---
phase: D.2
role: alignment
family: gemini
deliverable_id: eh14-advslot
status: completed
evidence_labels_used: [static-inspection]
---

# EH-14 D.2 Alignment Review

## Alignment Findings
| ID | Spec anchor | Finding | Evidence | Disposition |
|----|-------------|---------|----------|-------------|

## Issues Found
| ID | Severity | Location | Evidence | Reproduction | Observed vs expected |
|----|----------|----------|----------|--------------|----------------------|

## Verdict

Approve
