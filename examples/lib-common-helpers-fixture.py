"""Unit fixture for the EH-7 shared helpers (common.sh + frontmatter.py).

Pins the contracts of scripts/_lib/common.sh (die / skip / require_cmd
with the 0-1-2 exit convention; anchor) and scripts/_lib/frontmatter.py
(fence extraction, fail-closed loading, JSON CLI) so NEW consumers have
ratified semantics to build on. Forward-only doctrine: existing scripts
migrate opportunistically only (framework.md).
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BUNDLE / "scripts" / "_lib"))

import frontmatter as fm  # noqa: E402

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def bash(snippet):
    """Run a snippet in a bash that sources common.sh; return the process."""
    common = BUNDLE / "scripts" / "_lib" / "common.sh"
    return subprocess.run(
        ["bash", "-c", f'source "{common}"\n{snippet}'],
        capture_output=True,
        text=True,
        check=False,
    )


# --- common.sh: exit-code convention 0/1/2 ---
p = bash('llm_dev_die "boom"')
check("die exits 1", p.returncode == 1)
check("die writes the message to stderr", "boom" in p.stderr)
check("die writes nothing to stdout", p.stdout == "")

p = bash('llm_dev_skip "tool missing"')
check("skip exits 2 (verify-all skip convention)", p.returncode == 2)
check("skip labels the message SKIP:", "SKIP: tool missing" in p.stderr)

p = bash('llm_dev_require_cmd bash "always present"; echo reached')
check("require_cmd passes through for a present command", p.returncode == 0 and "reached" in p.stdout)

p = bash('llm_dev_require_cmd definitely-not-a-command-xyz "why text"')
check("require_cmd exits 2 for a missing command", p.returncode == 2)
check("require_cmd carries the why text", "why text" in p.stderr)

# --- common.sh: anchor sets here/bundle relative to the CALLER ---
with tempfile.TemporaryDirectory() as tmp:
    caller = Path(tmp) / "probe.sh"
    caller.write_text(
        "#!/usr/bin/env bash\n"
        f'source "{BUNDLE / "scripts" / "_lib" / "common.sh"}"\n'
        "llm_dev_anchor\n"
        'echo "here=$here"\n'
        'echo "bundle=$bundle"\n',
        encoding="utf-8",
    )
    p = subprocess.run(["bash", str(caller)], capture_output=True, text=True, check=False)
    got = dict(
        line.split("=", 1) for line in p.stdout.splitlines() if "=" in line
    )
    # Compare via realpath: macOS tempdirs live behind /var -> /private/var.
    check(
        "anchor: here = the calling script's directory",
        "here" in got and Path(got["here"]).resolve() == Path(tmp).resolve(),
    )
    check(
        "anchor: bundle = the caller's parent directory",
        "bundle" in got and Path(got["bundle"]).resolve() == Path(tmp).resolve().parent,
    )

# --- frontmatter.py: fence extraction ---
check(
    "extract: plain fence pair yields the YAML body",
    fm.extract_frontmatter_text("---\nid: x\n---\nbody") == "id: x",
)
check(
    "extract: document not STARTING with --- has no frontmatter",
    fm.extract_frontmatter_text("intro\n---\nid: x\n---\n") is None,
)
check(
    "extract: unterminated fence has no frontmatter (fail closed)",
    fm.extract_frontmatter_text("---\nid: x\nbody") is None,
)
check("extract: empty document has no frontmatter", fm.extract_frontmatter_text("") is None)

# --- frontmatter.py: fail-closed loading ---
with tempfile.TemporaryDirectory() as tmp:
    good = Path(tmp) / "good.md"
    good.write_text("---\nid: sample\ndepends_on:\n  - a\n---\n# T\n", encoding="utf-8")
    doc = fm.load_frontmatter(str(good))
    check("load: valid frontmatter parses to a mapping", doc == {"id": "sample", "depends_on": ["a"]})

    bad_yaml = Path(tmp) / "bad.md"
    bad_yaml.write_text("---\nid: [unclosed\n---\nbody\n", encoding="utf-8")
    check("load: malformed YAML fails closed to None", fm.load_frontmatter(str(bad_yaml)) is None)

    scalar = Path(tmp) / "scalar.md"
    scalar.write_text("---\njust-a-string\n---\nbody\n", encoding="utf-8")
    check("load: non-mapping frontmatter fails closed to None", fm.load_frontmatter(str(scalar)) is None)

    check("load: missing file fails closed to None", fm.load_frontmatter(str(Path(tmp) / "nope.md")) is None)

    # --- frontmatter.py: CLI contract ---
    p = subprocess.run(
        [sys.executable, str(BUNDLE / "scripts" / "_lib" / "frontmatter.py"), str(good)],
        capture_output=True,
        text=True,
        check=False,
    )
    check("cli: valid file exits 0 and emits JSON", p.returncode == 0 and json.loads(p.stdout)["id"] == "sample")
    p = subprocess.run(
        [sys.executable, str(BUNDLE / "scripts" / "_lib" / "frontmatter.py"), str(bad_yaml)],
        capture_output=True,
        text=True,
        check=False,
    )
    check("cli: malformed file exits 1", p.returncode == 1)

# --- against a REAL repo doc (the helper agrees with house frontmatter) ---
real = fm.load_frontmatter(str(BUNDLE / "docs" / "v2" / "README.md"))
check("real doc: docs/v2/README.md frontmatter id is v2-home", real is not None and real.get("id") == "v2-home")

if failures:
    print(f"lib-common-helpers-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("lib-common-helpers-fixture: PASS")
