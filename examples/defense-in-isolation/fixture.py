#!/usr/bin/env python3
"""Must-fire / defense-in-isolation fixture for the V2-I125 raw-SQLite guard.

Runnable, non-vacuous fixture for scripts/_lib/raw_sqlite_scan.py (driven in
production by scripts/verify-defense-in-isolation.sh). It exercises the guard's
REAL detection code in-process and proves, executably, that:

  * every supported connect / import-alias form FIRES (must-fire corpus):
    sqlite3.connect, `import sqlite3 as A` -> A.connect, `from sqlite3 import
    connect` -> connect, `from sqlite3 import connect as C` -> C, a simple local
    alias `x = sqlite3.connect` -> x, plus shell-embedded Python in a here-doc
    and in `python3 -c`;
  * negative controls do NOT fire: a comment, a docstring, an ordinary string
    literal, Markdown prose, a bare `import sqlite3`, and a here-doc whose
    embedded Python only mentions connect in a comment/string (code-awareness);
  * each exact allowed production-style boundary PASSES;
  * the policy FAILS CLOSED on malformed exception data (bad arity, unknown
    class, glob path) and on allowlist rot (missing / connect-free entry);
  * NEUTERING the guard's detection lets an unauthorized connect through while
    the real guard rejects it (production-mutation / non-vacuity); and
  * each detection layer fires IN ISOLATION with the masking layer disabled
    (defense-in-isolation): the .py layer alone still catches a .py connect
    while the shell layer is off, and the shell layer alone still catches a
    here-doc connect while the .py layer is off. The expected witnesses are
    hand-authored (derived by construction, not by re-running the scanner).

A guard that still passes after its detection is neutered would be vacuous and
would NOT discharge V2-I125; the mutation test below is what forbids that.

Marker (referenced by the EH-15-B must-fire corpus row):
    raw-sqlite-defense-in-isolation-must-fire
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

MARKER = "raw-sqlite-defense-in-isolation-must-fire"

# --------------------------------------------------------------------------- #
# Import the REAL scanner module (not a copy).
# --------------------------------------------------------------------------- #
_HERE = os.path.dirname(os.path.abspath(__file__))
_BUNDLE = os.path.abspath(os.path.join(_HERE, "..", ".."))
_LIB = os.environ.get("RAW_SQLITE_SCAN_LIB_DIR", os.path.join(_BUNDLE, "scripts", "_lib"))
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)

try:
    import raw_sqlite_scan as scanner  # noqa: E402
except ImportError as exc:  # pragma: no cover - missing dependency
    print(f"defense-in-isolation-fixture: SKIP (cannot import raw_sqlite_scan: {exc})")
    sys.exit(2)


_failures = []
_tmpdirs = []


def check(cond, label):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        _failures.append(label)
    return cond


def mkroot(files):
    """Create a temp root containing {relpath: content} and return its path."""
    root = tempfile.mkdtemp(prefix="raw-sqlite-fixture-")
    _tmpdirs.append(root)
    for rel, content in files.items():
        dest = os.path.join(root, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(content)
    return root


def write_allowlist(root, lines):
    path = os.path.join(root, "allow.tsv")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + ("\n" if lines else ""))
    return path


def run_guard(root, allowlist):
    """Run the real guard in-process; return (rc, parsed_json_or_None, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = scanner.main(["--root", root, "--allowlist", allowlist, "--format", "json"])
    parsed = None
    try:
        parsed = json.loads(out.getvalue())
    except (ValueError, json.JSONDecodeError):
        parsed = None
    return rc, parsed, err.getvalue()


def detect(root):
    """Low-level: return the scanner's raw detections as {(path, line)}."""
    return {(p, ln) for (p, ln, _form) in scanner.scan_repo(root, [])}


EMPTY_ALLOW = ["# empty allowlist for must-fire negative controls"]


# --------------------------------------------------------------------------- #
# 1. Must-fire: every supported form fires, at the hand-authored line.
# --------------------------------------------------------------------------- #
def test_must_fire():
    print("test_must_fire (every supported form fires)")
    cases = {
        "a.py": ("import sqlite3\nsqlite3.connect(\"x\")\n", 2),
        "b.py": ("import sqlite3 as sq\nsq.connect(\"x\")\n", 2),
        "c.py": ("from sqlite3 import connect\nconnect(\"x\")\n", 2),
        "d.py": ("from sqlite3 import connect as co\nco(\"x\")\n", 2),
        "e.py": ("import sqlite3\n_c = sqlite3.connect\n_c(\"x\")\n", 3),
        "f.sh": ("python3 - <<'PY'\nimport sqlite3\nsqlite3.connect(\"x\")\nPY\n", 3),
        "g.sh": ("python3 -c 'import sqlite3; sqlite3.connect(\"x\")'\n", 1),
        # Connection constructor (B.1: glm vector) — same raw-connection risk.
        "h.py": ("import sqlite3\nsqlite3.Connection(\"x\")\n", 2),
        "i.py": ("from sqlite3 import Connection\nConnection(\"x\")\n", 2),
        # FORWARD multi-hop alias chain (B.1: codex F1) — scope/order-aware.
        "j.py": ("import sqlite3\nf = sqlite3.connect\ng = f\ng(\"x\")\n", 4),
        # ANNOTATED assignment in the alias chain (D.2: codex F1).
        "l.py": ("import sqlite3\nf: object = sqlite3.connect\ng = f\ng(\"x\")\n", 4),
        # Connection reached via a local alias (D.2: glm NB1 — witness symmetry).
        "m.py": ("import sqlite3\nx = sqlite3.Connection\nx(\"y\")\n", 3),
        # PR-review P1: path-qualified interpreter is recognized.
        "n.sh": ("#!/usr/bin/env bash\n/usr/bin/python3 <<'PY'\nimport sqlite3\nsqlite3.connect(\"x\")\nPY\n", 4),
        # PR-review P1: stacked heredocs — the real (2nd) body is scanned.
        "o.sh": ("#!/usr/bin/env bash\npython3 <<'DECOY' <<'PY'\npass\nDECOY\nimport sqlite3\nsqlite3.connect(\"x\")\nPY\n", 6),
        # PR-review P2: <<- body tabs are stripped so it parses (two connects here).
        "p.sh": ("#!/usr/bin/env bash\npython3 <<-'PY'\n\timport sqlite3\n\tfirst = sqlite3.connect(\":memory:\"); second = sqlite3.connect(\":memory:\")\nPY\n", 4),
    }
    for rel, (content, expected_line) in cases.items():
        root = mkroot({rel: content})
        allow = write_allowlist(root, EMPTY_ALLOW)
        rc, parsed, _err = run_guard(root, allow)
        got = {(v["path"], v["line"]) for v in (parsed or {}).get("violations", [])}
        check(
            rc == 1 and (rel, expected_line) in got,
            f"{rel} form fires at line {expected_line} (rc={rc})",
        )


# --------------------------------------------------------------------------- #
# 2. Negative controls: prose / comments / strings / bare import never fire.
# --------------------------------------------------------------------------- #
def test_negative_controls():
    print("test_negative_controls (prose/comments/strings do NOT fire)")
    root = mkroot(
        {
            "comment.py": "import sqlite3\n# sqlite3.connect(\"x\")\n",
            "docstring.py": '"""mentions sqlite3.connect(path) here"""\nimport sqlite3\n',
            "string.py": "import sqlite3\ns = \"sqlite3.connect(x)\"\n",
            "bare_import.py": "import sqlite3\nx = 1\n",
            "prose.md": "Call `sqlite3.connect(path)` in Markdown prose.\n",
            "shell_comment.sh": "# sqlite3.connect in a comment\necho hi\n",
            "heredoc_prose.sh": (
                "python3 - <<'PY'\nimport sqlite3\n"
                "# sqlite3.connect(x) in embedded comment\n"
                "s = \"sqlite3.connect(x)\"\nPY\n"
            ),
            # B.1 codex F2: a rebound `sqlite3` name with NO import is not the
            # module -> must not fire (module names are import-derived only).
            "rebound.py": "sqlite3 = object()\nsqlite3.connect()\n",
            # Connection referenced only as a type (isinstance) -> must not fire.
            "isinstance.py": "import sqlite3\ndef f(x):\n    return isinstance(x, sqlite3.Connection)\n",
            # PR-review P3: rebinding an imported `sqlite3` name kills it (order-aware).
            "rebound_after_import.py": "import sqlite3\nsqlite3 = object()\nsqlite3.connect()\n",
            # PR-review P3: a parameter named `sqlite3` shadows the module (scope-aware).
            "param_shadow.py": "import sqlite3\ndef f(sqlite3):\n    return sqlite3.connect()\n",
            # PR-review P3: a BACKWARD alias captured the old (non-connect) binding.
            "backward_alias.py": "import sqlite3\nf = print\ng = f\nf = sqlite3.connect\ng(\"hello\")\n",
            # PR-review P3: REORDERED alias — g bound f BEFORE f became connect.
            "reordered.py": "import sqlite3\ng = f\nf = sqlite3.connect\ng(\"x\")\n",
        }
    )
    allow = write_allowlist(root, EMPTY_ALLOW)
    rc, parsed, _err = run_guard(root, allow)
    ndet = len(detect(root))
    check(ndet == 0, f"zero detections across all negative controls (got {ndet})")
    check(rc == 0, f"guard passes on the benign negative-control corpus (rc={rc})")


# --------------------------------------------------------------------------- #
# 3. Allowed boundary: production-style connects on the allowlist pass.
# --------------------------------------------------------------------------- #
def test_allowed_boundary():
    print("test_allowed_boundary (allowlisted production sites pass)")
    root = mkroot(
        {
            "scripts/_lib/store.py": "import sqlite3\nsqlite3.connect(\"p\")\n",
            "scripts/probe.sh": "python3 - <<'PY'\nimport sqlite3\nsqlite3.connect(\"file:p?mode=ro\", uri=True)\nPY\n",
        }
    )
    allow = write_allowlist(
        root,
        [
            "production_authorized\tscripts/_lib/store.py\t1\tsupported store open",
            "production_authorized\tscripts/probe.sh\t1\tread-only probe in heredoc",
        ],
    )
    rc, _parsed, _err = run_guard(root, allow)
    check(rc == 0, f"allowlisted .py + shell-heredoc connects pass (rc={rc})")


# --------------------------------------------------------------------------- #
# 4. Malformed policy fails closed.
# --------------------------------------------------------------------------- #
def test_malformed_policy():
    print("test_malformed_policy (fail closed on bad exception data)")
    root = mkroot({"x.py": "import sqlite3\nsqlite3.connect(\"x\")\n"})
    cases = {
        "wrong arity (3 fields)": ["production_authorized\tx.py\tjust"],
        "unknown class": ["mystery\tx.py\t1\tjust"],
        "glob path": ["production_authorized\t*.py\t1\tjust"],
        "trailing-slash dir": ["production_authorized\tscripts/\t1\tjust"],
        "non-integer count": ["production_authorized\tx.py\tNaN\tjust"],
        "zero count": ["production_authorized\tx.py\t0\tjust"],
    }
    for label, lines in cases.items():
        allow = write_allowlist(root, lines)
        rc, _parsed, err = run_guard(root, allow)
        check(rc == 1 and "malformed policy" in err, f"{label} -> fail closed (rc={rc})")


# --------------------------------------------------------------------------- #
# 5. Allowlist rot fails closed.
# --------------------------------------------------------------------------- #
def test_allowlist_rot():
    print("test_allowlist_rot (missing / connect-free / count-drift entries fail closed)")
    root = mkroot(
        {
            "real.py": "import sqlite3\nsqlite3.connect(\"x\")\n",  # 1 connect
            "noconnect.py": "import sqlite3\nx = 1\n",  # 0 connects
            "two.py": "import sqlite3\nsqlite3.connect(\"a\")\nsqlite3.connect(\"b\")\n",  # 2
        }
    )
    # (a) entry pointing at a file that does not exist
    allow = write_allowlist(
        root,
        ["production_authorized\treal.py\t1\tok", "production_authorized\tghost.py\t1\tstale"],
    )
    rc, parsed, _err = run_guard(root, allow)
    rot = (parsed or {}).get("rot") or []
    check(
        rc == 1 and any("ghost.py" in r for r in rot),
        f"non-existent allowlisted path -> rot fail (rc={rc}, rot={rot})",
    )
    # (b) entry for an existing file with no detected connect
    allow = write_allowlist(
        root,
        ["production_authorized\treal.py\t1\tok", "production_authorized\tnoconnect.py\t1\tvacuous"],
    )
    rc, parsed, _err = run_guard(root, allow)
    rot = (parsed or {}).get("rot") or []
    check(
        rc == 1 and any("noconnect.py" in r for r in rot),
        f"connect-free allowlisted path -> rot fail (rc={rc}, rot={rot})",
    )
    # (c) count drift (F4): two.py has 2 connects but the policy authorizes 1 —
    # a laundered extra connect must fail, not ride an existing justification.
    allow = write_allowlist(
        root,
        ["production_authorized\treal.py\t1\tok", "production_authorized\ttwo.py\t1\tundercount"],
    )
    rc, parsed, _err = run_guard(root, allow)
    rot = (parsed or {}).get("rot") or []
    check(
        rc == 1 and any("two.py" in r and "count drift" in r for r in rot),
        f"count drift -> rot fail (rc={rc}, rot={rot})",
    )


# --------------------------------------------------------------------------- #
# 5b. Count-binding is COUNT-DRIFT ONLY (PR-review P4 — documented boundary).
#     The allowlist binds the per-file connect COUNT, not per-site identity: an
#     ADDED/REMOVED connect (count drift) fails closed, but a same-count MOVE or
#     replacement WITHIN an already-authorized file is not distinguished. This
#     test pins that honest boundary (matching the spec's narrowed claim).
# --------------------------------------------------------------------------- #
def test_count_move_limitation():
    print("test_count_move_limitation (count-drift only; same-count in-file move not flagged)")
    allow_lines = ["production_authorized\tsite.py\t1\tone authorized connect"]
    root_a = mkroot({"site.py": "import sqlite3\nsqlite3.connect(\"a\")\ndef later():\n    pass\n"})
    rc_a, _p, _e = run_guard(root_a, write_allowlist(root_a, allow_lines))
    check(rc_a == 0, f"one connect at count 1 passes (rc={rc_a})")
    # same file, connect MOVED to a different line — still exactly one connect.
    root_b = mkroot({"site.py": "import sqlite3\ndef later():\n    return sqlite3.connect(\"a\")\n"})
    rc_b, _p, _e = run_guard(root_b, write_allowlist(root_b, allow_lines))
    check(
        rc_b == 0,
        f"DOCUMENTED LIMIT: a same-count in-file move still passes (rc={rc_b}) — "
        f"the guard binds count, not site identity",
    )


# --------------------------------------------------------------------------- #
# 6. Fail closed on an unparseable tracked source file (B.1 codex F3).
# --------------------------------------------------------------------------- #
def test_parse_failure_fail_closed():
    print("test_parse_failure_fail_closed (unparseable tracked .py fails closed)")
    root = mkroot({"broken.py": "def (:\n    pass\n"})  # deliberate syntax error
    allow = write_allowlist(root, EMPTY_ALLOW)
    rc, parsed, _err = run_guard(root, allow)
    scan_errors = (parsed or {}).get("scan_errors") or []
    check(
        rc == 1 and any("broken.py" in e for e in scan_errors),
        f"unparseable .py -> fail closed (rc={rc}, scan_errors={scan_errors})",
    )


# --------------------------------------------------------------------------- #
# 7. Production mutation / non-vacuity: neutering detection lets a bad connect
#    through. The real guard must reject the same input.
# --------------------------------------------------------------------------- #
def test_non_vacuity_mutation():
    print("test_non_vacuity_mutation (neutered guard is vacuous; real guard fires)")
    root = mkroot({"bypass.py": "import sqlite3\nsqlite3.connect(\"x\")\n"})
    allow = write_allowlist(root, EMPTY_ALLOW)

    rc_real, _p, _e = run_guard(root, allow)
    check(rc_real == 1, f"real guard rejects the unauthorized connect (rc={rc_real})")

    saved_py, saved_sh = scanner.scan_python_file, scanner.scan_shell
    try:
        scanner.scan_python_file = lambda *a, **k: []
        scanner.scan_shell = lambda *a, **k: []
        rc_neutered, _p, _e = run_guard(root, allow)
    finally:
        scanner.scan_python_file, scanner.scan_shell = saved_py, saved_sh

    check(
        rc_neutered == 0,
        f"NEUTERED guard vacuously passes the same input (rc={rc_neutered})",
    )
    check(
        rc_real != rc_neutered,
        "detection is load-bearing: removing it flips reject -> pass",
    )


# --------------------------------------------------------------------------- #
# 8. Defense-in-isolation: each layer fires with the other disabled.
# --------------------------------------------------------------------------- #
def test_defense_in_isolation():
    print("test_defense_in_isolation (each layer fires in isolation)")
    root = mkroot(
        {
            "pyA.py": "import sqlite3\nsqlite3.connect(\"x\")\n",  # layer A domain
            "shB.sh": "python3 - <<'PY'\nimport sqlite3\nsqlite3.connect(\"x\")\nPY\n",  # layer B
            "benign.py": "import sqlite3\n# sqlite3.connect only in a comment\n",
            "benign.sh": "# sqlite3.connect only in a comment\necho hi\n",
        }
    )
    # Hand-authored witness (derived by construction, NOT by running the scanner).
    witness = {("pyA.py", 2), ("shB.sh", 3)}

    check(detect(root) == witness, f"both layers together match the witness {sorted(witness)}")

    saved_py, saved_sh = scanner.scan_python_file, scanner.scan_shell

    # Layer A (Python files) in isolation — shell layer B disabled.
    try:
        scanner.scan_shell = lambda *a, **k: []
        a_only = detect(root)
    finally:
        scanner.scan_shell = saved_sh
    check(
        a_only == {("pyA.py", 2)},
        f"layer A fires alone with shell layer disabled (got {sorted(a_only)})",
    )

    # Layer B (shell-embedded Python) in isolation — .py layer A disabled.
    try:
        scanner.scan_python_file = lambda *a, **k: []
        b_only = detect(root)
    finally:
        scanner.scan_python_file = saved_py
    check(
        b_only == {("shB.sh", 3)},
        f"layer B fires alone with .py layer disabled (got {sorted(b_only)})",
    )


def main():
    print(f"defense-in-isolation-fixture ({MARKER})")
    test_must_fire()
    test_negative_controls()
    test_allowed_boundary()
    test_malformed_policy()
    test_allowlist_rot()
    test_count_move_limitation()
    test_parse_failure_fail_closed()
    test_non_vacuity_mutation()
    test_defense_in_isolation()

    for d in _tmpdirs:
        shutil.rmtree(d, ignore_errors=True)

    if _failures:
        print(f"defense-in-isolation-fixture: FAIL ({len(_failures)} check(s))")
        return 1
    print("defense-in-isolation-fixture: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
