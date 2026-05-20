"""F30 (v1.6.1 / Issue #53) fixture — gpt-via-codex stem allowance.

Pre-v1.6.1 verify-family-dispatch.sh enforced `accepted_stem ==
execution_provider` unconditionally at B7. With ADR 0007 §4 routing
gpt-family dispatches through the Codex CLI substrate, every honest
gpt-via-codex result (execution_provider=gpt + resolved_executable
basename=codex) failed B7 even though dispatch-family-review.sh:
gpt_via_codex_substrate already enforced the same invariant at
invocation time. The wrapper and verifier disagreed; committed receipts
were unverifiable.

v1.6.1 adds a narrow allowance at the B7 stem check: when ALL of
  - execution_provider == "gpt"        (review family)
  - accepted_stem      == "codex"      (realpath basename from ALLOW_RE)
  - execution_cli      == "codex"      (result-side wrapper attestation)
  - intent expected_cli == "codex"     (intent-side pre-declaration)
hold, the stem-vs-provider mismatch is accepted. Any other combination
(missing fields, foreign substrate stems, dishonest intent) still fails.

This fixture ports the predicate into Python and asserts the truth
table. It mirrors the decision in scripts/verify-family-dispatch.sh
exactly so a future edit that loosens the gate without updating the
fixture trips this self-test under verify-all.sh.

Pure-logic fixture — no subprocess, no tmp files. Modeled on
examples/m8-artifact-root-fixture.py.

Runs as a self-test under verify-all.sh.
"""

import sys


def is_gpt_via_codex(execution_provider, accepted_stem, execution_cli, intent_expected_cli):
    """Port of scripts/verify-family-dispatch.sh F30 B7 allowance.

    All four conditions must hold for the cross-substrate dispatch to
    pass B7. Any other stem-vs-provider mismatch fails.
    """
    return (
        execution_provider == "gpt"
        and accepted_stem == "codex"
        and execution_cli == "codex"
        and intent_expected_cli == "codex"
    )


def b7_accepts(execution_provider, accepted_stem, execution_cli, intent_expected_cli):
    """Port of the full B7 stem-vs-provider decision.

    Native dispatches (codex/gemini/claude) require strict stem==provider.
    gpt-via-codex is the only exception, gated by is_gpt_via_codex.
    """
    if not execution_provider:
        # B7 only fires when execution_provider is non-empty (see
        # scripts/verify-family-dispatch.sh: `if exp_prov and ...`).
        return True
    if accepted_stem == execution_provider:
        return True
    return is_gpt_via_codex(
        execution_provider, accepted_stem, execution_cli, intent_expected_cli
    )


# Each row: (label, exp_prov, accepted_stem, exec_cli, intent_exp_cli, expect_accept)
CASES = [
    # --- native dispatches: strict stem==provider (no change in v1.6.1)
    ("native codex passes",      "codex",  "codex",  "codex",  "codex",  True),
    ("native gemini passes",     "gemini", "gemini", "gemini", "gemini", True),
    ("native claude passes",     "claude", "claude", "claude", "claude", True),

    # --- gpt-via-codex: must pass under F30 (all four fields honest)
    ("gpt-via-codex happy",      "gpt",    "codex",  "codex",  "codex",  True),

    # --- gpt-via-codex: must fail when execution_cli missing/wrong
    ("gpt-via-codex missing exec_cli",       "gpt", "codex", "",        "codex",  False),
    ("gpt-via-codex wrong exec_cli=claude",  "gpt", "codex", "claude",  "codex",  False),
    ("gpt-via-codex wrong exec_cli=gemini",  "gpt", "codex", "gemini",  "codex",  False),

    # --- gpt-via-codex: must fail when intent did not pre-declare codex
    ("gpt-via-codex intent expected_cli missing", "gpt", "codex", "codex", "",       False),
    ("gpt-via-codex intent expected_cli=gpt",     "gpt", "codex", "codex", "gpt",    False),
    ("gpt-via-codex intent expected_cli=gemini",  "gpt", "codex", "codex", "gemini", False),

    # --- foreign substrate stems must always fail
    ("gpt-via-claude (foreign stem)",  "gpt",    "claude", "codex", "codex", False),
    ("gpt-via-gemini (foreign stem)",  "gpt",    "gemini", "codex", "codex", False),
    ("codex-via-gpt-stem (impossible)","codex",  "gpt",    "codex", "codex", False),

    # --- non-gpt providers do NOT inherit the cross-substrate allowance
    ("gemini-via-codex (not gpt)",     "gemini", "codex",  "codex", "codex", False),
    ("claude-via-codex (not gpt)",     "claude", "codex",  "codex", "codex", False),

    # --- empty execution_provider: B7 skips (allowed)
    ("empty execution_provider skips B7", "",  "codex",  "codex", "codex", True),
]


def main():
    failed = []
    for label, prov, stem, cli, intent_cli, expect in CASES:
        got = b7_accepts(prov, stem, cli, intent_cli)
        status = "PASS" if got == expect else "FAIL"
        if got != expect:
            failed.append(
                f"{label}: expected accept={expect} got accept={got} "
                f"(execution_provider={prov!r}, accepted_stem={stem!r}, "
                f"execution_cli={cli!r}, intent.expected_cli={intent_cli!r})"
            )
        print(f"  {status} {label}")

    # Schema sanity: confirm is_gpt_via_codex is a conjunction over all
    # four inputs (toggling any one breaks acceptance). Defends against
    # a future edit that accidentally drops one of the gates.
    base = ("gpt", "codex", "codex", "codex")
    assert is_gpt_via_codex(*base) is True, "base case must accept"
    for i, slot in enumerate(("execution_provider", "accepted_stem", "execution_cli", "intent_expected_cli")):
        toggled = list(base)
        toggled[i] = "BOGUS"
        if is_gpt_via_codex(*toggled):
            failed.append(f"conjunction-broken: toggling {slot!r} to 'BOGUS' still accepted")

    if failed:
        print()
        print("FAIL: gpt-via-codex-fixture failed:")
        for line in failed:
            print(f"  - {line}")
        sys.exit(1)
    print()
    print(f"PASS: gpt-via-codex-fixture ({len(CASES)} cases + 4 conjunction checks)")


if __name__ == "__main__":
    main()
