"""Shared YAML-frontmatter extraction (engineering-health EH-7).

Single home for the frontmatter parse that previously existed four
times (awk in verify-frontmatter.sh + three embedded-python variants).
Forward-only by doctrine (framework.md, "Shared shell/frontmatter
helpers"): NEW consumers import this module (or invoke it as
``python3 scripts/_lib/frontmatter.py FILE``, which prints the
frontmatter as JSON); EXISTING parsers migrate only when a deliverable
already touches them. verify-frontmatter.sh's awk stays — it IS the
frontmatter verifier and is self-contained.

Intentionally stdlib+pyyaml only (pyyaml is a hard framework
requirement; it is imported LAZILY inside ``load_frontmatter`` so
``extract_frontmatter_text`` stays importable with zero dependencies). Fail-closed: malformed or absent frontmatter returns
None / exits 1 — callers decide whether that is an error.
"""

import json
import sys


def extract_frontmatter_text(text):
    """Return the raw YAML between the leading '---' fence pair, or None.

    The document must BEGIN with a '---' line (leading blank lines are
    not tolerated — same rule as the awk in verify-frontmatter.sh); the
    frontmatter ends at the next '---' line. No closing fence → None.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i])
    return None


def load_frontmatter(path):
    """Return the frontmatter mapping for ``path``, or None.

    None when the file has no frontmatter fence pair, when the YAML is
    malformed, or when the frontmatter is not a mapping — every
    degenerate shape fails closed to None rather than raising.
    """
    import yaml

    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return None
    raw = extract_frontmatter_text(text)
    if raw is None:
        return None
    try:
        doc = yaml.safe_load(raw)
    except yaml.YAMLError:
        return None
    return doc if isinstance(doc, dict) else None


def main(argv):
    if len(argv) != 1:
        print("usage: frontmatter.py FILE", file=sys.stderr)
        return 2
    doc = load_frontmatter(argv[0])
    if doc is None:
        print(f"frontmatter.py: no valid frontmatter in {argv[0]}", file=sys.stderr)
        return 1
    json.dump(doc, sys.stdout, ensure_ascii=False, sort_keys=True, default=str)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
