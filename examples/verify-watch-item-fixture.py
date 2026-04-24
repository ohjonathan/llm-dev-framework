"""Phase 6 (v1.4+) fixture — verify-watch-item.sh logic port.

Reproduces the section-presence + per-lens attestation-row checks
in scripts/verify-watch-item.sh so a regression in the heading
anchor or body-row tolerance surfaces as a fixture FAIL under
verify-all.sh (S8 / r24 / r25 / r26 / m5 / m8 precedent).

Cases:

  case 1: manifest without `watch_item:` → check_artifact MUST NOT
          fire (no-op path; v1.0.0–v1.3.0 backward-compat).

  case 2: B.1 review artifact carrying valid section with 3 lens
          rows + CLEAN attestation → PASS (None reason).

  case 3: B.1 artifact missing the heading entirely → FAIL with
          reason `missing-section`.

  case 4: D.4 artifact with the heading but zero attestation rows
          (heading immediately followed by next `##`) → FAIL with
          reason `empty-section`.

  case 5: phase-allowlist filter — derive_candidates substitutes
          <phase> with each of B.1 / B.3 / D.2 / D.3 / D.4 / D.5;
          phases outside this set (A.1 / B.2 / C / D.1) MUST NOT
          appear in the candidate enumeration, even when on-disk
          files exist with those phase tokens.

  case 6: heading-variant tolerance — the trailing `(v1.4+)`
          annotation in the canonical Template 06 heading MUST be
          accepted (anchor = prefix + word boundary). Negative:
          a near-miss `Watch item re-attestation` (space instead of
          hyphen) MUST be rejected.

  case 7: BREACHED attestation alone (no CLEAN) → PASS. Both tokens
          satisfy the per-lens-row requirement; downstream
          consolidator semantics (BREACHED is blocker-grade) are
          enforced separately, not by section-presence.

  case 8: artifact-glob derivation from manifest.artifacts.family_verdict
          template — substitute <phase> + wildcards correctly enumerate
          on-disk artifacts. Verifies the glob pattern construction.

Pure-logic fixture — no subprocess, no tmp files. Ports the
verify-watch-item.sh check function + glob derivation directly into
Python and asserts the same semantics.

Runs as a self-test under verify-all.sh.
"""

import re
import sys

# ---- Logic ports (mirror verify-watch-item.sh exactly) ---------------

REVIEW_PHASES = ("B.1", "B.3", "D.2", "D.3", "D.4", "D.5")
HEADING_RE = re.compile(r"^## Watch-item re-attestation\b", re.MULTILINE)
NEXT_H2_RE = re.compile(r"^## ", re.MULTILINE)
ATTESTATION_TOKEN_RE = re.compile(r"\b(CLEAN|BREACHED)\b")


def check_artifact(text):
    """Return None on PASS or a short reason string on FAIL."""
    m_head = HEADING_RE.search(text)
    if not m_head:
        return "missing-section"
    body_start = m_head.end()
    m_next = NEXT_H2_RE.search(text, body_start)
    body = text[body_start:(m_next.start() if m_next else len(text))]
    if not ATTESTATION_TOKEN_RE.search(body):
        return "empty-section"
    return None


def derive_candidate_phases(family_verdict_tpl):
    """Return list of phase tokens that the substitution would target.
    Used to verify the script enumerates only the six review phases.
    """
    if not family_verdict_tpl:
        return []
    phases = []
    for phase in REVIEW_PHASES:
        if "<phase>" in family_verdict_tpl:
            phases.append(phase)
    return phases


def derive_glob_pattern(family_verdict_tpl, phase):
    """Return the glob pattern produced by template substitution
    for a given phase. Mirrors the script's <phase> + <*> substitution.
    """
    pat = family_verdict_tpl.replace("<phase>", phase)
    pat = re.sub(r"<[^>]+>", "*", pat)
    return pat


# ---- Test cases ------------------------------------------------------

def main():
    failures = []

    # case 1: no watch-item declared → no enforcement.
    # Logic: when manifest.watch_item is absent/empty, the script
    # `continue`s before calling check_artifact. Validate by simulation:
    # call the no-op decision predicate.
    no_watch = {"watch_item": None}
    if (no_watch.get("watch_item") or "").strip():
        failures.append("case 1: empty watch_item should no-op")
    no_watch_2 = {"watch_item": ""}
    if (no_watch_2.get("watch_item") or "").strip():
        failures.append("case 1: empty-string watch_item should no-op")
    # Manifest with watch_item set but no artifacts.family_verdict
    # template → also no-op.
    no_tpl = {"watch_item": "x", "artifacts": {}}
    artifacts = no_tpl.get("artifacts") or {}
    if (artifacts.get("family_verdict") or "") or (artifacts.get("canonical_verdict") or ""):
        failures.append("case 1: missing artifacts templates should no-op")

    # case 2: valid B.1 artifact with section + 3 lens rows.
    artifact_valid = """---
family: codex
role: peer
---

# B.1 peer review

## Findings

Some content here.

## Watch-item re-attestation (v1.4+)

| Lens | Status | Invariants breached (if any) |
|------|--------|------------------------------|
| codex Peer | CLEAN | none |
| gemini Alignment | CLEAN | none |
| claude-sonnet Adversarial | CLEAN | none |

## Verdict

Approve.
"""
    reason = check_artifact(artifact_valid)
    if reason is not None:
        failures.append(f"case 2 (valid 3-lens): expected None, got {reason!r}")

    # case 3: section missing entirely.
    artifact_missing = """---
family: codex
role: peer
---

# B.1 peer review

## Findings

No watch-item section was authored.

## Verdict

Approve.
"""
    reason = check_artifact(artifact_missing)
    if reason != "missing-section":
        failures.append(f"case 3 (missing section): expected 'missing-section', got {reason!r}")

    # case 4: heading present but body has no CLEAN/BREACHED row.
    artifact_empty = """---
family: codex
role: peer
---

## Watch-item re-attestation (v1.4+)

## Verdict

Approve.
"""
    reason = check_artifact(artifact_empty)
    if reason != "empty-section":
        failures.append(f"case 4 (empty section): expected 'empty-section', got {reason!r}")

    # case 4b: heading present but body has prose without the literal
    # CLEAN/BREACHED tokens → also empty-section.
    artifact_proseonly = """## Watch-item re-attestation (v1.4+)

The watch-item invariants were not breached this round.

## Verdict
"""
    reason = check_artifact(artifact_proseonly)
    if reason != "empty-section":
        failures.append(f"case 4b (prose-only): expected 'empty-section', got {reason!r}")

    # case 5: phase allowlist — derive_candidate_phases enumerates only
    # the six review phases. Confirm the constant doesn't accidentally
    # include B.2 / D.1 / A / C / E.
    out_of_scope = ("A", "A.1", "B.2", "C", "D.1", "D.6", "E")
    phases_seen = derive_candidate_phases("docs/reviews/curr-<phase>-<family>-<role>.md")
    for oos in out_of_scope:
        if oos in phases_seen:
            failures.append(f"case 5: out-of-scope phase {oos} appeared in candidates")
    if set(phases_seen) != set(REVIEW_PHASES):
        failures.append(
            f"case 5: candidate phases {sorted(phases_seen)} != "
            f"REVIEW_PHASES {sorted(REVIEW_PHASES)}"
        )

    # case 6a: trailing (v1.4+) annotation accepted.
    artifact_with_annotation = """## Watch-item re-attestation (v1.4+)

| Lens | Status |
|------|--------|
| codex Peer | CLEAN |
"""
    reason = check_artifact(artifact_with_annotation)
    if reason is not None:
        failures.append(f"case 6a (annotation): expected None, got {reason!r}")

    # case 6b: heading without the (v1.4+) annotation also accepted —
    # some adopters strip version annotations.
    artifact_no_annotation = """## Watch-item re-attestation

| Lens | Status |
|------|--------|
| codex Peer | CLEAN |
"""
    reason = check_artifact(artifact_no_annotation)
    if reason is not None:
        failures.append(f"case 6b (no annotation): expected None, got {reason!r}")

    # case 6c: near-miss with space instead of hyphen → rejected.
    artifact_typo_space = """## Watch item re-attestation (v1.4+)

| Lens | Status |
|------|--------|
| codex Peer | CLEAN |
"""
    reason = check_artifact(artifact_typo_space)
    if reason != "missing-section":
        failures.append(f"case 6c (Watch space item): expected 'missing-section', got {reason!r}")

    # case 6d: near-miss with no hyphen in re-attestation → rejected.
    artifact_typo_concat = """## Watch-item reattestation (v1.4+)

| Lens | Status |
|------|--------|
| codex Peer | CLEAN |
"""
    reason = check_artifact(artifact_typo_concat)
    if reason != "missing-section":
        failures.append(f"case 6d (reattestation): expected 'missing-section', got {reason!r}")

    # case 7: BREACHED-only attestation passes the section check.
    # Downstream consolidator enforces blocker-grade semantics; section
    # presence alone is what verify-watch-item asserts.
    artifact_breached = """## Watch-item re-attestation (v1.4+)

| Lens | Status | Invariants breached (if any) |
|------|--------|------------------------------|
| codex Peer | BREACHED | imports requests at line 42 |
| gemini Alignment | CLEAN | none |
| claude-sonnet Adversarial | BREACHED | duplicate of peer finding |
"""
    reason = check_artifact(artifact_breached)
    if reason is not None:
        failures.append(f"case 7 (BREACHED only): expected None, got {reason!r}")

    # case 8: glob derivation from family_verdict template — substitute
    # <phase> + wildcards. The script also globs canonical_verdict for
    # B.3 / D.3 (consolidator phases).
    tpl = "docs/reviews/widget-<phase>-<family>-<role>.md"
    g_b1 = derive_glob_pattern(tpl, "B.1")
    if g_b1 != "docs/reviews/widget-B.1-*-*.md":
        failures.append(f"case 8a (B.1 glob): expected 'docs/reviews/widget-B.1-*-*.md', got {g_b1!r}")
    g_d4 = derive_glob_pattern(tpl, "D.4")
    if g_d4 != "docs/reviews/widget-D.4-*-*.md":
        failures.append(f"case 8b (D.4 glob): expected 'docs/reviews/widget-D.4-*-*.md', got {g_d4!r}")
    # Single-token templates substitute too.
    tpl2 = "docs/reviews/widget-<phase>-verdict.md"
    g_b3 = derive_glob_pattern(tpl2, "B.3")
    if g_b3 != "docs/reviews/widget-B.3-verdict.md":
        failures.append(f"case 8c (canonical B.3): expected 'docs/reviews/widget-B.3-verdict.md', got {g_b3!r}")

    # case 9: section heading at end-of-file (no trailing ## next-heading)
    # — body extends to end of text. Confirm the body slice handles
    # missing NEXT_H2 cleanly.
    artifact_eof_section = """# Verdict body

## Watch-item re-attestation

| Lens | Status |
|------|--------|
| codex Peer | CLEAN |
"""
    reason = check_artifact(artifact_eof_section)
    if reason is not None:
        failures.append(f"case 9 (EOF section): expected None, got {reason!r}")

    # case 10: section before another ## section — body slice must NOT
    # absorb the next section's CLEAN/BREACHED text. Negative: heading
    # present, body empty, next ## section happens to mention CLEAN
    # in prose → still empty-section.
    artifact_clean_in_next = """## Watch-item re-attestation

## Some other section

This section mentions CLEAN in passing but it's not in the watch-item body.
"""
    reason = check_artifact(artifact_clean_in_next)
    if reason != "empty-section":
        failures.append(
            f"case 10 (CLEAN in next section): expected 'empty-section', "
            f"got {reason!r}"
        )

    if failures:
        print("verify-watch-item-fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("verify-watch-item-fixture: OK (10 cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
