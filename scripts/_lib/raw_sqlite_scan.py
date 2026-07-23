#!/usr/bin/env python3
"""raw_sqlite_scan.py — code-aware scanner for unauthorized raw SQLite connects.

V2-I125 / EH-15-C mechanical guard helper. Finds raw SQLite *connection
construction* call sites and reports any that are not on an explicit,
purpose-justified allowlist.

WHY AST (not grep): the shared ``scripts/grep-code-only.sh`` engine deliberately
*force-counts* Python docstrings, ordinary string literals and shell here-doc
bodies as code ("when in doubt, COUNT it"), which is correct for scope-lock
gates but the OPPOSITE of what this guard needs — a mention of
``sqlite3.connect`` in a docstring, string, comment or Markdown file must NOT
fire. Parsing to a Python AST gives that for free: docstrings/strings/comments
are never ``Call`` nodes, so they are ignored without an allowlist workaround.

EXACT SYNTACTIC COVERAGE (documented, deterministic — this is NOT full Python
dataflow analysis):

  Detected raw-connect call forms, via AST ``Call`` matching:
    1. ``sqlite3.connect(...)``                         (module attribute)
    2. ``import sqlite3 as A``  then ``A.connect(...)``  (import alias)
    3. ``from sqlite3 import connect``     then ``connect(...)``
    4. ``from sqlite3 import connect as C`` then ``C(...)``
    5. a simple local alias the code binds directly:
         ``x = sqlite3.connect`` (or ``x = <connect-name>``) then ``x(...)``

  Sources scanned (git-tracked, or every file under --root when not a git repo):
    * every ``*.py`` file  -> parsed as a Python module.
    * every ``*.sh``/``*.bash`` file -> embedded Python is EXTRACTED and parsed:
        - here-docs whose opener line invokes ``python``/``python3``
          (``python3 - <args> <<'PY' ... PY``, ``python3 <<PY ... PY``);
        - single-line ``python3 -c '...'`` / ``python3 -c "..."``.
      This closes the "move the call into a heredoc" bypass (the production
      read-only ``immutable=1`` connect lives in a shell here-doc).

  NOT covered (documented limitations — no semantic guessing):
    * indirection beyond the single direct alias above (``f = g; g = sqlite3
      .connect``), attribute chains (``self.mod.connect``), ``getattr`` /
      ``importlib`` dynamic access, or connects built from runtime strings;
    * ``.connect`` on any object that is not the ``sqlite3`` module / a tracked
      alias (``socket.connect``, ``pool.connect`` etc. are intentionally NOT
      matched — this keeps false positives at zero);
    * embedded Python assembled from shell variables, base64, or piped into
      ``python`` without ``python`` on the here-doc opener line. When an
      extracted shell snippet cannot be parsed, the scanner falls back to a
      comment-stripped textual match on that snippet (fail-toward-firing for
      the here-doc bypass vector only).

ALLOWLIST (``manifest/raw-sqlite-connect-allowlist.tsv``): a strict, dependency
-free, tab-separated policy. Any malformed/short/unknown-class/wildcard/blank
entry makes the scanner FAIL CLOSED (non-zero). Classes:
    production_authorized  — supported production connect site (exact path).
    negative_fixture       — intentional-injection test fixture (NON-production;
                             may never be cited as a production precedent).
    archived_excluded      — archived, non-shipping artifact (e.g. a review-board
                             adjudication repro), exact path.

Exit codes:
    0 — every detected connect is on the allowlist and every self-check passed.
    1 — a violation, a malformed policy, or a self-check failure (fail closed).
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys

ALLOWED_CLASSES = ("production_authorized", "negative_fixture", "archived_excluded")

# here-doc opener: capture optional `-` dash-mode and the delimiter word.
_HEREDOC_RE = re.compile(r"<<(-?)\s*([\"']?)([A-Za-z_][A-Za-z0-9_]*)\2")
# `python` / `python3` / `python3.12` token on a line.
_PYTHON_TOKEN_RE = re.compile(r"(?<![\w./-])python[0-9.]*(?![\w])")
# `-c 'code'` or `-c "code"` single-line form.
_DASH_C_RE = re.compile(r"-c\s+('([^']*)'|\"((?:[^\"\\]|\\.)*)\")")
# textual fallback for un-parseable snippets (comment tails stripped first).
_FALLBACK_RE = re.compile(
    r"(?<![\w.])sqlite3\s*\.\s*connect\s*\(|(?<![\w.])connect\s*\(",
)


class PolicyError(Exception):
    """Raised when the allowlist policy is malformed (fail closed)."""


# --------------------------------------------------------------------------- #
# Allowlist policy
# --------------------------------------------------------------------------- #
def load_allowlist(path):
    """Parse the strict TSV allowlist. Raise PolicyError on any malformation."""
    if not os.path.isfile(path):
        raise PolicyError(f"allowlist not found: {path}")
    entries = {}  # path -> class
    justifications = {}  # path -> justification
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = fh.read()
    except OSError as exc:  # pragma: no cover - unreadable policy fails closed
        raise PolicyError(f"cannot read allowlist {path}: {exc}") from exc
    for lineno, line in enumerate(raw.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != 3:
            raise PolicyError(
                f"{path}:{lineno}: expected 3 tab-separated fields "
                f"(class, path, justification), got {len(fields)}"
            )
        klass, entry_path, justification = (f.strip() for f in fields)
        if klass not in ALLOWED_CLASSES:
            raise PolicyError(
                f"{path}:{lineno}: unknown class {klass!r}; "
                f"allowed: {', '.join(ALLOWED_CLASSES)}"
            )
        if not entry_path:
            raise PolicyError(f"{path}:{lineno}: empty path field")
        if "*" in entry_path or "?" in entry_path or entry_path.endswith("/"):
            raise PolicyError(
                f"{path}:{lineno}: path {entry_path!r} looks like a glob/"
                f"directory; only exact file paths are allowed"
            )
        if not justification:
            raise PolicyError(
                f"{path}:{lineno}: empty justification for {entry_path!r}"
            )
        if entry_path in entries:
            raise PolicyError(f"{path}:{lineno}: duplicate entry {entry_path!r}")
        if klass == "production_authorized" and entry_path.startswith("review-board/"):
            raise PolicyError(
                f"{path}:{lineno}: production_authorized entry {entry_path!r} "
                f"is under review-board/ — archived repros must never be "
                f"production exceptions"
            )
        entries[entry_path] = klass
        justifications[entry_path] = justification
    return entries, justifications


# --------------------------------------------------------------------------- #
# Python AST scanning
# --------------------------------------------------------------------------- #
def _connect_bindings(tree):
    """Return (sqlite_module_names, connect_names) for a parsed module."""
    module_names = {"sqlite3"}  # the literal name is always a sqlite3 reference
    connect_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "sqlite3":
                    module_names.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module == "sqlite3":
                for alias in node.names:
                    if alias.name == "connect":
                        connect_names.add(alias.asname or "connect")
    # one pass of simple local aliasing: x = <mod>.connect | x = <connect-name>
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            val = node.value
            bound = (
                isinstance(val, ast.Attribute)
                and val.attr == "connect"
                and isinstance(val.value, ast.Name)
                and val.value.id in module_names
            ) or (isinstance(val, ast.Name) and val.id in connect_names)
            if bound:
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        connect_names.add(tgt.id)
    return module_names, connect_names


def scan_python(source, rel_path, line_offset=0):
    """Yield (line, form) for each raw-connect call in a Python source string.

    line_offset maps snippet-relative line numbers back onto the containing
    file (0 for a real .py file; the file line of the snippet's first line - 1
    for embedded shell Python).
    """
    tree = ast.parse(source, filename=rel_path)
    module_names, connect_names = _connect_bindings(tree)
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        form = None
        if (
            isinstance(func, ast.Attribute)
            and func.attr == "connect"
            and isinstance(func.value, ast.Name)
            and func.value.id in module_names
        ):
            form = (
                "sqlite3.connect"
                if func.value.id == "sqlite3"
                else f"{func.value.id}.connect (import-alias)"
            )
        elif isinstance(func, ast.Name) and func.id in connect_names:
            form = f"{func.id}(...) (from-import/local-alias)"
        if form:
            hits.append((node.lineno + line_offset, form))
    return hits


# --------------------------------------------------------------------------- #
# Shell embedded-Python extraction
# --------------------------------------------------------------------------- #
def _strip_hash_comments(text):
    """Best-effort strip of #-comment tails for the textual fallback only."""
    out = []
    for line in text.splitlines():
        in_s = in_d = False
        cut = None
        for i, ch in enumerate(line):
            if ch == "'" and not in_d:
                in_s = not in_s
            elif ch == '"' and not in_s:
                in_d = not in_d
            elif ch == "#" and not in_s and not in_d:
                cut = i
                break
        out.append(line[:cut] if cut is not None else line)
    return "\n".join(out)


def _scan_snippet(source, rel_path, line_offset, kind, diagnostics):
    """Parse a shell-embedded Python snippet; fall back to text on parse error."""
    try:
        return scan_python(source, rel_path, line_offset)
    except SyntaxError:
        diagnostics.append(
            f"{rel_path}: shell-embedded Python ({kind}) near "
            f"line {line_offset + 1} did not parse; using textual fallback"
        )
        hits = []
        for i, line in enumerate(_strip_hash_comments(source).splitlines(), start=1):
            if _FALLBACK_RE.search(line) and "sqlite3" in line:
                hits.append((i + line_offset, "sqlite3.connect (heredoc fallback)"))
        return hits


def scan_shell(text, rel_path, diagnostics):
    """Extract embedded Python from a shell script and scan it."""
    hits = []
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        # here-doc fed to python
        m = _HEREDOC_RE.search(line)
        if m and _PYTHON_TOKEN_RE.search(line):
            dash, _q, delim = m.groups()
            body = []
            start_file_line = i + 2  # first body line is 1-based (i+1)+1
            j = i + 1
            while j < n:
                cur = lines[j]
                candidate = cur.lstrip("\t") if dash == "-" else cur
                if candidate == delim:
                    break
                body.append(cur)
                j += 1
            snippet = "\n".join(body)
            hits.extend(
                _scan_snippet(
                    snippet, rel_path, start_file_line - 1, "heredoc", diagnostics
                )
            )
            i = j + 1
            continue
        # python -c '...' / "..."
        if _PYTHON_TOKEN_RE.search(line):
            cm = _DASH_C_RE.search(line)
            if cm:
                code = cm.group(2)
                if code is None:
                    code = (cm.group(3) or "").encode().decode("unicode_escape")
                hits.extend(
                    _scan_snippet(code, rel_path, i, "python -c", diagnostics)
                )
        i += 1
    return hits


# --------------------------------------------------------------------------- #
# File enumeration
# --------------------------------------------------------------------------- #
def list_source_files(root):
    """Return git-tracked .py/.sh/.bash paths (rel to root), or a tree walk."""
    try:
        out = subprocess.run(
            ["git", "-C", root, "ls-files", "--", "*.py", "*.sh", "*.bash"],
            capture_output=True,
            text=True,
            check=True,
        )
        files = [p for p in out.stdout.splitlines() if p]
        if files:
            return sorted(files)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    # non-git fallback: walk the tree
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        if ".git" in dirnames:
            dirnames.remove(".git")
        for fn in filenames:
            if fn.endswith((".py", ".sh", ".bash")):
                rel = os.path.relpath(os.path.join(dirpath, fn), root)
                files.append(rel)
    return sorted(files)


def scan_python_file(text, rel_path):
    """Layer A: scan a ``.py`` source file for raw connects.

    A thin wrapper around ``scan_python`` so the .py-file layer can be disabled
    independently of the shell-embedded-Python layer in defense-in-isolation
    tests (``scan_shell`` uses ``scan_python`` directly, not this wrapper).
    """
    return scan_python(text, rel_path)


def scan_repo(root, diagnostics):
    """Scan all source files under root; return sorted list of (path, line, form).

    Two independent detection layers dispatch here: ``scan_python_file`` for
    ``*.py`` (layer A) and ``scan_shell`` for ``*.sh``/``*.bash`` (layer B).
    """
    results = []
    for rel in list_source_files(root):
        abs_path = os.path.join(root, rel)
        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        try:
            if rel.endswith(".py"):
                for line, form in scan_python_file(text, rel):
                    results.append((rel, line, form))
            else:
                for line, form in scan_shell(text, rel, diagnostics):
                    results.append((rel, line, form))
        except SyntaxError as exc:
            # a .py file that does not parse: report but do not silently pass
            diagnostics.append(f"{rel}: could not parse as Python: {exc}")
    return sorted(results)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv=None):
    parser = argparse.ArgumentParser(description="Raw SQLite connect guard scanner.")
    parser.add_argument("--root", default=".", help="repo root to scan")
    parser.add_argument(
        "--allowlist",
        default=None,
        help="allowlist path (default: <root>/manifest/raw-sqlite-connect-allowlist.tsv)",
    )
    parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="output format"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list every detected connect with its classification and exit 0",
    )
    args = parser.parse_args(argv)

    root = os.path.abspath(args.root)
    allowlist_path = args.allowlist or os.path.join(
        root, "manifest", "raw-sqlite-connect-allowlist.tsv"
    )

    diagnostics = []
    detected = scan_repo(root, diagnostics)

    # In --list mode we do not require the policy (used for inventory).
    if args.list:
        try:
            entries, _just = load_allowlist(allowlist_path)
        except PolicyError:
            entries = {}
        rows = [
            {"path": p, "line": ln, "form": form, "class": entries.get(p, "UNLISTED")}
            for (p, ln, form) in detected
        ]
        if args.format == "json":
            print(json.dumps({"detected": rows, "diagnostics": diagnostics}, indent=2))
        else:
            for r in rows:
                print(f"{r['path']}:{r['line']}: {r['form']} [{r['class']}]")
            for d in diagnostics:
                print(f"# note: {d}", file=sys.stderr)
        return 0

    try:
        entries, justifications = load_allowlist(allowlist_path)
    except PolicyError as exc:
        print(f"raw-sqlite-scan: FAIL CLOSED — malformed policy: {exc}", file=sys.stderr)
        return 1

    allowed_paths = set(entries)
    detected_paths = {p for (p, _l, _f) in detected}

    violations = [(p, ln, form) for (p, ln, form) in detected if p not in allowed_paths]

    # Self-check: no allowlist rot — every allowlisted path must exist and must
    # actually contain a detected raw connect.
    rot = []
    for p in sorted(allowed_paths):
        if not os.path.isfile(os.path.join(root, p)):
            rot.append(f"allowlisted path does not exist: {p}")
        elif p not in detected_paths:
            rot.append(f"allowlisted path has no detected raw connect (stale): {p}")

    ok = not violations and not rot

    if args.format == "json":
        print(
            json.dumps(
                {
                    "ok": ok,
                    "violations": [
                        {"path": p, "line": ln, "form": form}
                        for (p, ln, form) in violations
                    ],
                    "rot": rot,
                    "allowed": sorted(allowed_paths),
                    "diagnostics": diagnostics,
                },
                indent=2,
            )
        )
    else:
        for d in diagnostics:
            print(f"raw-sqlite-scan: note: {d}", file=sys.stderr)
        if violations:
            print(
                "raw-sqlite-scan: FAIL — raw SQLite connect outside the "
                "authorized allowlist:",
                file=sys.stderr,
            )
            for p, ln, form in violations:
                print(f"  {p}:{ln}: {form}", file=sys.stderr)
        if rot:
            print("raw-sqlite-scan: FAIL — allowlist rot:", file=sys.stderr)
            for r in rot:
                print(f"  {r}", file=sys.stderr)
        if ok:
            print(
                f"raw-sqlite-scan: PASS — {len(detected)} raw connect(s), "
                f"all on the {len(allowed_paths)}-path authorized allowlist."
            )

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
