"""Phase 6 (v1.4+) fixture — verify-self-review-caveat.sh logic port.

Reproduces the frontmatter parser + self_review attestation check
from scripts/verify-self-review-caveat.sh. Mirrors the verify-
family-dispatch.sh `parse_verdict_frontmatter` shape with explicit
parse-error returns so the caller distinguishes
missing-frontmatter from malformed-frontmatter.

Cases:

  case 1: manifest without self_review_caveats[] (empty array) →
          no checks fire; no_op_count increments. Backward-compat
          with v1.0.0–v1.3.0 manifests.

  case 2: caveat for (claude, [B.1]) + B.1 artifact carrying
          `self_review: true` frontmatter → PASS.

  case 3: same caveat + B.1 artifact carrying `self_review: false`
          → FAIL with explicit-false reason.

  case 4: same caveat + B.1 artifact with no `self_review:` key in
          frontmatter at all → FAIL with missing-key reason.

  case 5: caveat for (claude, [B.1]) + artifact for (codex, B.1) →
          glob does NOT match (template substitutes <family> with
          'claude' literal); artifact frontmatter not inspected.
          Defense-in-depth: even if glob accidentally matched, the
          frontmatter-family-disagreement skip path covers it.

  case 6: caveat for (claude, [B.1]) + artifact for (claude, D.4) →
          glob does NOT match the D.4 artifact (template substitutes
          <phase> with 'B.1' literal). Other-phase artifact untouched.

  case 7: frontmatter parser robustness — artifact with malformed
          frontmatter (missing closing `---`) → returns parse_err
          string. Script reports FAIL via parse_err branch (does not
          crash on YAMLError).

  case 8: frontmatter parser robustness — artifact with non-mapping
          YAML body (e.g., a bare string between `---` markers) →
          parse_err non-None.

  case 9: glob template substitution — derive_caveat_globs replaces
          <phase> + <family> with caveat literals + other tokens
          with wildcards. Verify the produced glob shape.

  case 10: glob substitution — empty / missing family_verdict
          template returns empty list (no-op).

Pure-logic fixture — no subprocess, no tmp files.

Runs as a self-test under verify-all.sh.
"""

import os
import re
import sys

import yaml


# ---- Logic ports (mirror verify-self-review-caveat.sh exactly) -------


def parse_frontmatter(text):
    """Return (frontmatter_dict, parse_error_or_None)."""
    if not text.startswith("---"):
        return ({}, "no leading `---` delimiter")
    end = text.find("\n---", 3)
    if end < 0:
        return ({}, "missing closing `---` delimiter")
    try:
        fm = yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError as e:
        return ({}, f"yaml parse error: {e}")
    if not isinstance(fm, dict):
        return ({}, f"frontmatter is not a mapping: {type(fm).__name__}")
    return (fm, None)


def derive_caveat_globs(family_verdict_tpl, family, phases, repo_root="."):
    """Substitute <phase> + <family> as literals; <role>/<*> as wildcards."""
    if not family_verdict_tpl:
        return []
    out = []
    for phase in phases:
        pat = family_verdict_tpl
        pat = pat.replace("<phase>", phase)
        pat = pat.replace("<family>", family)
        pat = re.sub(r"<[^>]+>", "*", pat)
        if not os.path.isabs(pat):
            pat = os.path.join(repo_root, pat)
        out.append((phase, pat))
    return out


def attestation_outcome(text, expected_family):
    """Return ("pass", None) | ("skip", reason) | ("fail", reason).

    Mirrors the script's per-artifact decision branches:
      - parse_err non-None → fail
      - frontmatter family disagrees with caveat family → skip
      - self_review == True → pass
      - self_review absent → fail (missing-key)
      - self_review present but not True → fail (explicit-false)
    """
    fm, parse_err = parse_frontmatter(text)
    if parse_err is not None:
        return ("fail", f"parse-error: {parse_err}")
    fm_family = fm.get("family")
    if fm_family is not None and fm_family != expected_family:
        return ("skip", f"frontmatter family={fm_family!r} != caveat family={expected_family!r}")
    sr = fm.get("self_review")
    if sr is True:
        return ("pass", None)
    if "self_review" not in fm:
        return ("fail", "missing-key")
    return ("fail", f"explicit-false: self_review={sr!r}")


# ---- Test cases ------------------------------------------------------

def main():
    failures = []

    # case 1: empty caveats[] no-op decision predicate.
    m_no_caveats = {"self_review_caveats": []}
    if m_no_caveats.get("self_review_caveats"):
        failures.append("case 1a: empty caveats list should be falsy")
    m_missing = {}
    if m_missing.get("self_review_caveats") or []:
        failures.append("case 1b: missing key should be falsy")

    # case 2: PASS — self_review: true present.
    art_pass = """---
family: claude
role: alignment
self_review: true
phase: D.2
---

# D.2 alignment review
"""
    outcome, reason = attestation_outcome(art_pass, "claude")
    if outcome != "pass":
        failures.append(f"case 2 (self_review:true): expected pass, got {outcome}/{reason}")

    # case 3: FAIL — self_review: false explicit.
    art_false = """---
family: claude
role: alignment
self_review: false
---
"""
    outcome, reason = attestation_outcome(art_false, "claude")
    if outcome != "fail" or "explicit-false" not in (reason or ""):
        failures.append(
            f"case 3 (self_review:false): expected fail/explicit-false, "
            f"got {outcome}/{reason}"
        )

    # case 4: FAIL — self_review key absent entirely.
    art_missing_key = """---
family: claude
role: alignment
phase: D.2
---
"""
    outcome, reason = attestation_outcome(art_missing_key, "claude")
    if outcome != "fail" or reason != "missing-key":
        failures.append(
            f"case 4 (missing key): expected fail/missing-key, "
            f"got {outcome}/{reason}"
        )

    # case 5: SKIP — frontmatter family disagrees with caveat family.
    art_codex = """---
family: codex
role: alignment
self_review: true
---
"""
    outcome, reason = attestation_outcome(art_codex, "claude")
    if outcome != "skip":
        failures.append(
            f"case 5 (family disagreement): expected skip, "
            f"got {outcome}/{reason}"
        )

    # case 6: glob substitution does NOT match other-phase artifact.
    # Verify by inspecting the produced pattern.
    tpl = "docs/reviews/curr-<phase>-<family>-<role>.md"
    globs = derive_caveat_globs(tpl, "claude", ["B.1"], repo_root="")
    if len(globs) != 1:
        failures.append(f"case 6a: expected 1 glob entry for [B.1], got {len(globs)}")
    elif globs[0] != ("B.1", "docs/reviews/curr-B.1-claude-*.md"):
        failures.append(
            f"case 6a: expected ('B.1', 'docs/reviews/curr-B.1-claude-*.md'), "
            f"got {globs[0]}"
        )
    # The pattern uses 'B.1' literal — D.4 would not match this glob.
    if "D.4" in globs[0][1]:
        failures.append("case 6b: D.4 should not appear in B.1-substituted glob")

    # case 7: malformed frontmatter — missing closing `---`.
    art_unclosed = """---
family: claude
role: alignment
self_review: true
"""  # no closing ---
    outcome, reason = attestation_outcome(art_unclosed, "claude")
    if outcome != "fail" or "parse-error" not in (reason or ""):
        failures.append(
            f"case 7 (unclosed frontmatter): expected fail/parse-error, "
            f"got {outcome}/{reason}"
        )

    # case 8: non-mapping body (bare scalar between `---` markers).
    art_scalar = """---
just a string
---

body
"""
    outcome, reason = attestation_outcome(art_scalar, "claude")
    if outcome != "fail" or "parse-error" not in (reason or ""):
        failures.append(
            f"case 8 (scalar fm): expected fail/parse-error, "
            f"got {outcome}/{reason}"
        )

    # case 8b: invalid YAML inside frontmatter.
    art_bad_yaml = """---
family: claude
role: alignment
self_review: : :
---
"""
    outcome, reason = attestation_outcome(art_bad_yaml, "claude")
    if outcome != "fail" or "parse-error" not in (reason or ""):
        failures.append(
            f"case 8b (bad yaml): expected fail/parse-error, "
            f"got {outcome}/{reason}"
        )

    # case 9: glob shape with multiple <family>/<phase> tokens.
    tpl_multi = "docs/<family>/<phase>/<role>-<family>.md"
    globs = derive_caveat_globs(tpl_multi, "codex", ["D.5"], repo_root="")
    if len(globs) != 1:
        failures.append(f"case 9a: expected 1 glob, got {len(globs)}")
    elif globs[0] != ("D.5", "docs/codex/D.5/*-codex.md"):
        failures.append(
            f"case 9a: expected ('D.5', 'docs/codex/D.5/*-codex.md'), "
            f"got {globs[0]}"
        )

    # case 10: empty / missing template returns empty list.
    if derive_caveat_globs("", "codex", ["D.5"]) != []:
        failures.append("case 10a: empty tpl should return []")
    if derive_caveat_globs(None, "codex", ["D.5"]) != []:
        failures.append("case 10b: None tpl should return []")
    # Multiple phases produce one entry per phase.
    multi_phases = derive_caveat_globs(
        "docs/<phase>-<family>.md", "claude", ["B.1", "D.2", "D.5"]
    )
    if [p for p, _ in multi_phases] != ["B.1", "D.2", "D.5"]:
        failures.append(f"case 10c: phase enumeration order: {multi_phases}")

    # case 11: text with no leading `---` returns empty fm + parse_err.
    art_no_fm = """# A bare markdown file

No frontmatter at all.
"""
    fm, err = parse_frontmatter(art_no_fm)
    if fm != {} or err is None:
        failures.append(f"case 11 (no fm): expected ({{}}, err), got ({fm}, {err})")

    if failures:
        print("verify-self-review-caveat-fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("verify-self-review-caveat-fixture: OK (11 cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
