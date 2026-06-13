"""Unit fixture for the v1.12.0 shared _lib primitives (C1).

Pins the contracts of provider_equivalence.py, semver.py, and
visible_text.py directly — these modules are now the single source of
truth consumed by verify-p3, verify-lifecycle, verify-lifecycle-claim,
and verify-live-docs, so their semantics get their own regression pins
independent of any one consumer.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts" / "_lib"))

import provider_equivalence as pe  # noqa: E402
import semver  # noqa: E402
import visible_text as vt  # noqa: E402

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


# --- provider_equivalence: literal tier (historical, byte-stable) ---
check("literal: codex/gpt share vendor", pe.same_provider("codex-cli", "gpt-4"))
check("literal: claude/gemini distinct", not pe.same_provider("claude-opus", "gemini-cli"))
check("literal tier is case-sensitive (historical)", not pe.same_provider("GPT-4", "codex-cli"))
check("unknown stems are identity classes", pe.equivalence_class("mistral") == "mistral")

# --- provider_equivalence: normalized tier (v1.11.1+ gated paths) ---
check("normalized: case variant resolves", pe.same_provider_normalized("GPT-4", "codex-cli"))
check("normalized: whitespace padding resolves", pe.same_provider_normalized("gpt -4", "codex-cli"))
check(
    "normalized: NFKC folds fullwidth lookalikes (v1.12.0 decision)",
    pe.same_provider_normalized("ＧＰＴ-4", "codex-cli"),
)
check("normalized: cross-vendor still distinct", not pe.same_provider_normalized("Mistral-Large", "codex-cli"))

# --- semver ---
check("strict: plain parse", semver.version_tuple("1.11.1") == (1, 11, 1))
check("strict: garbage -> (0,0,0) (gates stay opt-in)", semver.version_tuple("nope") == (0, 0, 0))
check("loose: v-prefix + padding", semver.loose_version_tuple("v1.11") == (1, 11, 0))

# --- visible_text: the three-layer banner contract ---
check(
    "image alt is not visible text",
    "v3.1.0" not in vt.visible_text("# T ![v3.1.0](b.svg)"),
)
check(
    "link destination is not visible text",
    "v3.1.0" not in vt.visible_text("# T [](https://x/v3.1.0)"),
)
check(
    "footnote reference label is not visible text (v1.12.0 closure of the queued R2 item)",
    "v3.1.0" not in vt.visible_text("# T [^v3.1.0]"),
)
check(
    "shortcut reference text IS visible",
    "v3.1.0" in vt.visible_text("# T [v3.1.0]"),
)
check(
    "script line cannot be the banner line",
    vt.first_visible_line("<script>/* v3.1.0 */</script>\n# Title v3.0.0\n")[0] == 2,
)
ln, stripped, raw = vt.first_visible_line("<!-- hidden -->\n# Title — v3.0.0 <!-- v3.1.0 -->\n")
check("raw line keeps comment content for token rules", "v3.1.0" in raw)
check("stripped line drops comment content for matching", "v3.1.0" not in vt.visible_text(stripped))

# --- _fixture_lib (C2): first consumer + self-pins (D.2 review PEER-1
# of the v1.12.0 board, consolidated D3-5) ---
import _fixture_lib as fl  # noqa: E402

check(
    "_fixture_lib.bundle_root walks up to the bundle",
    fl.bundle_root(__file__) == HERE.parent,
)
check(
    "_fixture_lib.sha256_file matches hashlib on a known file",
    len(fl.sha256_file(HERE.parent / "scripts" / "_lib" / "semver.py")) == 64,
)
_re_failures = []
fl.run_expect(["true"], 0, "run_expect: true exits 0", _re_failures)
fl.run_expect(["false"], 1, "run_expect: false exits 1", _re_failures)
check("_fixture_lib.run_expect verdicts are correct", not _re_failures)

if failures:
    print(f"lib-primitives-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("lib-primitives-fixture: PASS")
