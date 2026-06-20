"""Provider-equivalence primitives — the single source of truth.

v1.12.0 consolidation (C1). Before this module, the
``PROVIDER_EQUIVALENCE`` table and its predicates were duplicated in
``verify-p3.sh``, ``verify-lifecycle.sh``, and
``verify-lifecycle-claim.sh`` — and the v1.11.1 R1 board demonstrated
the duplication actively breeds drift: finding ADV-R2-1 existed
precisely because one copy gained normalization and another did not.

Two predicate tiers, BOTH preserved deliberately:

* the literal-stem tier (``provider_of`` / ``same_provider``) is the
  historical behavior every shipped v1.0–v1.10 receipt validates
  against — case-sensitive, whitespace-naive, byte-stable;
* the normalized tier (``norm_provider_stem`` /
  ``same_provider_normalized``) is the v1.11.1+ hardened comparison:
  NFKC-folded (fullwidth lookalikes such as ``ＧＰＴ`` resolve to their
  ASCII vendor class — v1.12.0 decision closing the v1.11.1 R1 round-2
  open question), lowercased, all whitespace removed before stem
  extraction. Callers version-gate WHICH tier applies; this module
only guarantees the two tiers themselves never drift again.

Adopters MUST NOT fork this module (same contract as
``verdict_shape.py``).

S1 contract-gate note: GLM-style names collapse only to the GLM family
lineage. This is a family-lineage alias, not a serving-provider or
vendor-equivalence mapping; do not map ``glm`` to ``zai`` here.
"""

import unicodedata

# Distinct families MAY share an underlying vendor (ADR 0007 §4):
# codex and gpt are distinct dispatch paths on the OpenAI substrate
# and must not double-count as cross-provider diversity.
PROVIDER_EQUIVALENCE = {
    "codex": "openai",
    "gpt": "openai",
    "claude": "anthropic",
    "gemini": "google",
}

FAMILY_LINEAGE_ALIASES = {
    "glm4": "glm",
    "glm4.5": "glm",
    "glm45": "glm",
    "glm_4_5": "glm",
    "glm5": "glm",
    "glm5.2": "glm",
    "glm52": "glm",
    "glm_5_2": "glm",
}


def lineage_stem(stem):
    """Collapse known family-lineage aliases without changing vendor."""
    if not stem:
        return ""
    return FAMILY_LINEAGE_ALIASES.get(stem, stem)


def provider_of(family):
    """Literal first-hyphen-segment stem (historical, case-sensitive)."""
    if not family:
        return ""
    return str(family).split("-", 1)[0]


def equivalence_class(stem):
    """Vendor class for a stem; unknown stems are their own class."""
    if not stem:
        return ""
    stem = lineage_stem(stem)
    return PROVIDER_EQUIVALENCE.get(stem, stem)


def same_provider(a, b):
    """Literal-stem vendor comparison (historical tier)."""
    return equivalence_class(provider_of(a)) == equivalence_class(provider_of(b))


def norm_provider_stem(family):
    """Normalized stem: NFKC fold, lowercase, ALL whitespace removed
    before stem extraction (v1.11.1 hardening tier; whitespace
    collapse per ADV-R3-1, NFKC per the v1.12.0 lookalike decision —
    no legitimate family name contains whitespace or non-ASCII)."""
    if not family:
        return ""
    folded = unicodedata.normalize("NFKC", str(family)).lower()
    collapsed = "".join(folded.split())
    return collapsed.split("-", 1)[0]


def norm_equivalence_class(family):
    return equivalence_class(norm_provider_stem(family))


def same_provider_normalized(a, b):
    """Normalized vendor comparison (v1.11.1+ gated tier)."""
    return norm_equivalence_class(a) == norm_equivalence_class(b)
