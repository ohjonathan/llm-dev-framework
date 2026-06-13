"""Semver-tuple helpers — the single source of truth.

v1.12.0 consolidation (C1). Two historical parsing styles existed
across the verifiers; BOTH are preserved as named functions so each
consumer keeps its exact behavior while the implementations stop
drifting:

* ``version_tuple`` — strict dot-split used by the version-gating
  verifiers (``verify-p3.sh``, ``verify-lifecycle.sh``): unparseable
  values collapse to ``(0, 0, 0)`` so gates stay strict opt-ins.
* ``loose_version_tuple`` — digit-extraction used by
  ``verify-live-docs``: tolerates a leading ``v`` and prose context,
  pads to three components.

Adopters MUST NOT fork this module.
"""

import re


def version_tuple(value):
    """Strict dot-split; unparseable -> (0, 0, 0) (gates stay opt-in)."""
    try:
        return tuple(int(x) for x in str(value).strip().split("."))
    except (ValueError, AttributeError):
        return (0, 0, 0)


def loose_version_tuple(value):
    """First three digit groups; tolerates 'v' prefixes and prose."""
    text = str(value or "").strip()
    text = text[1:] if text.startswith("v") else text
    nums = [int(x) for x in re.findall(r"\d+", text)[:3]]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)
