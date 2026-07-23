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

  Detected raw-connect call forms, via AST ``Call`` matching (both ``connect``
  and the ``Connection`` constructor are covered):
    1. ``sqlite3.connect(...)`` / ``sqlite3.Connection(...)`` (module attribute)
    2. ``import sqlite3 as A``  then ``A.connect(...)``  (import alias)
    3. ``from sqlite3 import connect|Connection``     then ``connect(...)``
    4. ``from sqlite3 import connect as C`` then ``C(...)``
    5. simple local aliases, via LEXICAL SCOPE- and ORDER-AWARE resolution:
       ``x = sqlite3.connect`` (or ``x = <connect-name>``, plain or annotated
       ``x: T = ...``) then ``x(...)``, including FORWARD multi-hop chains.
  Binding is scope- and order-aware (NOT full type/value dataflow): the module
  name is recognized ONLY from an actual ``import sqlite3`` / ``import sqlite3 as
  A`` (incl. comma imports) in the enclosing lexical scope, and a name is KILLED
  when rebound to a non-connect value, shadowed by a function parameter /
  comprehension target, or reused as a def/class name. Consequently a rebound
  name (``sqlite3 = SomeClient(); sqlite3.connect()``), a parameter shadow
  (``def f(sqlite3): sqlite3.connect()``), and a BACKWARD/reordered alias
  (``g = f`` before ``f = sqlite3.connect``, where ``g`` captured the old ``f``)
  do NOT fire — preserving zero benign-corpus hits.

  Sources scanned (git-tracked, or every file under --root when not a git repo):
    * every ``*.py`` file  -> parsed as a Python module.
    * every ``*.sh``/``*.bash`` file -> embedded Python is EXTRACTED and parsed:
        - here-docs whose opener line invokes ``python``/``python3``
          (``python3 - <args> <<'PY' ... PY``, ``python3 <<PY ... PY``);
        - single-line ``python3 -c '...'`` / ``python3 -c "..."``.
      This closes the "move the call into a heredoc" bypass (the production
      read-only ``immutable=1`` connect lives in a shell here-doc).
  A tracked source file that cannot be READ or PARSED is a BLOCKING error (fail
  closed) — an unauthorized connect must not escape behind an unparseable file.

  NOT covered (documented limitations — no semantic guessing, no dataflow):
    * attribute chains (``self.mod.connect``), ``getattr`` / ``importlib`` /
      ``__import__("sqlite3").connect`` dynamic access, or connects built from
      runtime strings (``exec("... sqlite3.connect ...")``);
    * ``.connect``/``.Connection`` on any object that is not the ``sqlite3``
      module / a tracked alias (``socket.connect``, ``pool.connect`` are
      intentionally NOT matched — this keeps false positives at zero);
    * embedded Python assembled from shell variables, base64, or piped into
      ``python`` without ``python`` on the here-doc opener line. When an
      extracted shell snippet cannot be parsed, the scanner falls back to a
      comment-stripped textual match (all matches per line) on that snippet
      (fail-toward-firing for the here-doc bypass vector only);
    * cross-function ``global`` / ``nonlocal`` connect bindings (each function is
      analyzed with the enclosing scope captured at def-time), and comprehension
      first-generator-iter subtleties — rare, and erring toward not-firing.

ALLOWLIST (``manifest/raw-sqlite-connect-allowlist.tsv``): a strict, dependency
-free, tab-separated policy. Each entry is FOUR fields —
``<class>\t<exact-path>\t<expected_connect_count>\t<justification>``. Any
malformed / wrong-arity / unknown-class / wildcard / non-integer-count / blank
entry makes the scanner FAIL CLOSED (non-zero). The expected count binds the
allowlist to the exact number of connects in that file, so an ADDED or REMOVED
connect (a count drift) fails closed rather than being laundered through an
existing file-level justification. This is COUNT-DRIFT ONLY: a same-count MOVE or
replacement WITHIN an already-authorized file is not distinguished (the guard
binds count, not per-site identity). Classes:
    production_authorized  — supported production connect site (exact path).
    negative_fixture       — intentional-injection test fixture (NON-production;
                             may never be cited as a production precedent).
    archived_excluded      — archived, non-shipping artifact (e.g. a review-board
                             adjudication repro), exact path.

Exit codes:
    0 — every detected connect is on the allowlist and every self-check passed.
    1 — a violation, a malformed policy, a count drift, an unreadable/unparseable
        source, or any other self-check failure (fail closed).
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
# `python` / `python3` / `python3.12` token on a line — path-safe: only an
# identifier char before/after disqualifies (so `/usr/bin/python3` matches, but
# `mypython` does not).
_PYTHON_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])python[0-9.]*(?![A-Za-z0-9_])")
# `-c 'code'` or `-c "code"` single-line form.
_DASH_C_RE = re.compile(r"-c\s+('([^']*)'|\"((?:[^\"\\]|\\.)*)\")")
# textual fallback for un-parseable snippets (comment tails stripped first).
_FALLBACK_RE = re.compile(
    r"(?<![\w.])sqlite3\s*\.\s*(?:connect|Connection)\s*\("
    r"|(?<![\w.])(?:connect|Connection)\s*\(",
)


class PolicyError(Exception):
    """Raised when the allowlist policy is malformed (fail closed)."""


# --------------------------------------------------------------------------- #
# Allowlist policy
# --------------------------------------------------------------------------- #
def load_allowlist(path):
    """Parse the strict TSV allowlist. Raise PolicyError on any malformation.

    Each non-comment line has EXACTLY four tab-separated fields:
        <class>\t<exact-path>\t<expected_connect_count>\t<justification>
    The expected count binds the allowlist to the exact number of raw connects
    in that file, so a newly-added or moved connect (a count drift) fails closed
    rather than being laundered through an existing file-level justification.
    Returns (entries, justifications) where entries[path] = (class, count).
    """
    if not os.path.isfile(path):
        raise PolicyError(f"allowlist not found: {path}")
    entries = {}  # path -> (class, expected_count)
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
        if len(fields) != 4:
            raise PolicyError(
                f"{path}:{lineno}: expected 4 tab-separated fields "
                f"(class, path, expected_count, justification), got {len(fields)}"
            )
        klass, entry_path, count_str, justification = (f.strip() for f in fields)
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
        if not (count_str.isdigit() and int(count_str) >= 1):
            raise PolicyError(
                f"{path}:{lineno}: expected_count {count_str!r} for {entry_path!r} "
                f"must be a positive integer"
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
        entries[entry_path] = (klass, int(count_str))
        justifications[entry_path] = justification
    return entries, justifications


# --------------------------------------------------------------------------- #
# Python AST scanning
# --------------------------------------------------------------------------- #
_CONNECT_ATTRS = ("connect", "Connection")  # both construct a raw connection
_SCOPE_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)

# Binding resolution is LEXICAL SCOPE- and ORDER-AWARE (NOT full type/value
# dataflow). Per scope, in statement order, we track a `state` dict name -> kind
# where kind is "module" (an `import sqlite3[/as]`) or "connect" (a
# `from sqlite3 import connect|Connection` name, or a local alias thereof). A name
# is KILLED (removed) when it is rebound to a non-connect value, is a function
# parameter / comprehension target / def/class name (shadowing), or is deleted.
# This makes rebinding (`sqlite3 = SomeClient()`), parameter shadowing
# (`def f(sqlite3): ...`), and temporal/backward aliasing
# (`g = f` before `f = sqlite3.connect`) NOT fire — preserving the zero-benign-hit
# promotion bar — while still covering forward multi-hop / annotated alias chains.


def _param_names(args):
    names = set()
    for group in (getattr(args, "posonlyargs", []), args.args, args.kwonlyargs):
        for a in group:
            names.add(a.arg)
    if args.vararg:
        names.add(args.vararg.arg)
    if args.kwarg:
        names.add(args.kwarg.arg)
    return names


def _comp_targets(node):
    names = set()
    for gen in node.generators:
        for t in ast.walk(gen.target):
            if isinstance(t, ast.Name):
                names.add(t.id)
    return names


def _rhs_is_connect(value, state):
    """True iff ``value`` evaluates to the sqlite3 connect/Connection callable."""
    if (
        isinstance(value, ast.Attribute)
        and value.attr in _CONNECT_ATTRS
        and isinstance(value.value, ast.Name)
        and state.get(value.value.id) == "module"
    ):
        return True
    return isinstance(value, ast.Name) and state.get(value.id) == "connect"


def _call_form(func, state):
    if (
        isinstance(func, ast.Attribute)
        and func.attr in _CONNECT_ATTRS
        and isinstance(func.value, ast.Name)
        and state.get(func.value.id) == "module"
    ):
        return (
            f"sqlite3.{func.attr}"
            if func.value.id == "sqlite3"
            else f"{func.value.id}.{func.attr} (import-alias)"
        )
    if isinstance(func, ast.Name) and state.get(func.id) == "connect":
        return f"{func.id}(...) (from-import/local-alias)"
    return None


def _flag_expr(node, state, hits):
    """Flag connect-calls within an expression subtree, entering lambda /
    comprehension sub-scopes with their own (parameter/target-killed) state and
    NOT crossing into def/class bodies (analyzed separately as statements)."""
    if isinstance(node, ast.Call):
        form = _call_form(node.func, state)
        if form is not None:
            hits.append((node.lineno, form))
    for child in ast.iter_child_nodes(node):
        if isinstance(child, _SCOPE_DEFS):
            continue
        if isinstance(child, ast.Lambda):
            for d in list(child.args.defaults) + [x for x in child.args.kw_defaults if x]:
                _flag_expr(d, state, hits)  # defaults evaluate in the enclosing scope
            inner = dict(state)
            for p in _param_names(child.args):
                inner.pop(p, None)
            _flag_expr(child.body, inner, hits)
            continue
        if isinstance(child, _COMPS):
            inner = dict(state)
            for name in _comp_targets(child):
                inner.pop(name, None)  # comprehension targets shadow
            _flag_expr(child, inner, hits)
            continue
        _flag_expr(child, state, hits)


def _bind(name, is_connect, state):
    if is_connect:
        state[name] = "connect"
    else:
        state.pop(name, None)  # rebinding to a non-connect value kills the alias


def _kill_targets(target, state):
    for t in ast.walk(target):
        if isinstance(t, ast.Name):
            state.pop(t.id, None)


def _analyze_stmts(stmts, state, hits):
    for stmt in stmts:
        _analyze_stmt(stmt, state, hits)


def _analyze_stmt(stmt, state, hits):
    if isinstance(stmt, ast.Import):
        for alias in stmt.names:
            if alias.name == "sqlite3":
                state[alias.asname or "sqlite3"] = "module"
            elif alias.asname:
                state.pop(alias.asname, None)
        return
    if isinstance(stmt, ast.ImportFrom):
        if stmt.module == "sqlite3":
            for alias in stmt.names:
                if alias.name in _CONNECT_ATTRS:
                    state[alias.asname or alias.name] = "connect"
                else:
                    state.pop(alias.asname or alias.name, None)
        return
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for dec in stmt.decorator_list:
            _flag_expr(dec, state, hits)
        for d in list(stmt.args.defaults) + [x for x in stmt.args.kw_defaults if x]:
            _flag_expr(d, state, hits)  # defaults evaluate in the enclosing scope
        state.pop(stmt.name, None)  # the def binds a function object, not a connect
        inner = dict(state)
        for p in _param_names(stmt.args):
            inner.pop(p, None)  # parameters shadow enclosing bindings
        _analyze_stmts(stmt.body, inner, hits)
        return
    if isinstance(stmt, ast.ClassDef):
        for dec in stmt.decorator_list:
            _flag_expr(dec, state, hits)
        for base in stmt.bases:
            _flag_expr(base, state, hits)
        state.pop(stmt.name, None)
        inner = dict(state)
        _analyze_stmts(stmt.body, inner, hits)
        return
    if isinstance(stmt, ast.Assign):
        _flag_expr(stmt.value, state, hits)
        is_c = _rhs_is_connect(stmt.value, state)
        for tgt in stmt.targets:
            if isinstance(tgt, ast.Name):
                _bind(tgt.id, is_c, state)
            else:
                _kill_targets(tgt, state)  # tuple/attr/subscript targets
        return
    if isinstance(stmt, ast.AnnAssign):
        if stmt.value is not None:
            _flag_expr(stmt.value, state, hits)
            if isinstance(stmt.target, ast.Name):
                _bind(stmt.target.id, _rhs_is_connect(stmt.value, state), state)
        return
    if isinstance(stmt, ast.AugAssign):
        _flag_expr(stmt.value, state, hits)
        if isinstance(stmt.target, ast.Name):
            state.pop(stmt.target.id, None)
        return
    if isinstance(stmt, (ast.For, ast.AsyncFor)):
        _flag_expr(stmt.iter, state, hits)
        _kill_targets(stmt.target, state)
        _analyze_stmts(stmt.body, state, hits)
        _analyze_stmts(stmt.orelse, state, hits)
        return
    if isinstance(stmt, (ast.With, ast.AsyncWith)):
        for item in stmt.items:
            _flag_expr(item.context_expr, state, hits)
            if item.optional_vars is not None:
                _kill_targets(item.optional_vars, state)
        _analyze_stmts(stmt.body, state, hits)
        return
    if isinstance(stmt, ast.If):
        _flag_expr(stmt.test, state, hits)
        _analyze_stmts(stmt.body, state, hits)
        _analyze_stmts(stmt.orelse, state, hits)
        return
    if isinstance(stmt, ast.While):
        _flag_expr(stmt.test, state, hits)
        _analyze_stmts(stmt.body, state, hits)
        _analyze_stmts(stmt.orelse, state, hits)
        return
    if isinstance(stmt, ast.Try):
        _analyze_stmts(stmt.body, state, hits)
        for handler in stmt.handlers:
            _analyze_stmts(handler.body, state, hits)
        _analyze_stmts(stmt.orelse, state, hits)
        _analyze_stmts(stmt.finalbody, state, hits)
        return
    if isinstance(stmt, ast.Delete):
        for tgt in stmt.targets:
            if isinstance(tgt, ast.Name):
                state.pop(tgt.id, None)
        return
    # any other statement (Expr, Return, Raise, Assert, Global, Nonlocal, ...):
    # flag connect-calls in its expressions using the current state.
    _flag_expr(stmt, state, hits)


def scan_python(source, rel_path, line_offset=0):
    """Return [(line, form)] for each raw sqlite connect/Connection call.

    Uses lexical scope- and order-aware binding resolution (see the notes above
    _param_names). line_offset maps snippet line numbers back onto the containing
    file (0 for a real .py; the 0-based file index of the snippet's first line for
    embedded shell Python).
    """
    tree = ast.parse(source, filename=rel_path)
    hits = []
    _analyze_stmts(tree.body, {}, hits)
    if line_offset:
        hits = [(ln + line_offset, form) for (ln, form) in hits]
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
    """Parse a shell-embedded Python snippet; fall back to text on parse error.

    The textual fallback counts EVERY match on a line (finditer), so multiple
    connects on one physical line are not collapsed into one; it also covers the
    ``Connection`` constructor. It is fail-toward-firing and used only for a
    snippet the AST could not parse.
    """
    try:
        return scan_python(source, rel_path, line_offset)
    except SyntaxError:
        diagnostics.append(
            f"{rel_path}: shell-embedded Python ({kind}) near "
            f"line {line_offset + 1} did not parse; using textual fallback"
        )
        hits = []
        for i, line in enumerate(_strip_hash_comments(source).splitlines(), start=1):
            if "sqlite3" in line:
                for _mo in _FALLBACK_RE.finditer(line):
                    hits.append((i + line_offset, "sqlite3.connect (heredoc fallback)"))
        return hits


def scan_shell(text, rel_path, diagnostics):
    """Extract embedded Python from a shell script and scan it.

    Handles one OR MORE here-docs opened on a line that invokes python
    (``python3 <<'A' <<'B'`` — Bash stacks the bodies in source order and feeds
    the last to stdin; we scan them all), including the ``<<-`` tab-stripping form
    (leading tabs are removed from body lines and the terminator, as Bash delivers
    them); and single-line ``python3 -c '...'`` / ``"..."``. The python token is
    recognized path-safely (``/usr/bin/python3`` counts).
    """
    hits = []
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if _PYTHON_TOKEN_RE.search(line):
            openers = list(_HEREDOC_RE.finditer(line))
            if openers:
                j = i + 1
                for m in openers:
                    dash = m.group(1)
                    delim = m.group(3)
                    body = []
                    body_start = j  # 0-based index of this body's first line
                    while j < n:
                        cur = lines[j]
                        term = cur.lstrip("\t") if dash == "-" else cur
                        if term == delim:
                            j += 1
                            break
                        body.append(cur.lstrip("\t") if dash == "-" else cur)
                        j += 1
                    hits.extend(
                        _scan_snippet(
                            "\n".join(body), rel_path, body_start, "heredoc", diagnostics
                        )
                    )
                i = j
                continue
            # python -c '...' / "..."
            cm = _DASH_C_RE.search(line)
            if cm:
                code = cm.group(2)
                if code is None:
                    # double-quoted -c: undo shell double-quote escaping only
                    # (\" \\ \$ \`) — NOT unicode_escape, which would mangle
                    # legitimate backslashes / non-ASCII in the snippet.
                    code = re.sub(r"\\([\"\\$`])", r"\1", cm.group(3) or "")
                hits.extend(_scan_snippet(code, rel_path, i, "python -c", diagnostics))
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


def scan_repo(root, diagnostics, scan_errors=None):
    """Scan all source files under root; return sorted list of (path, line, form).

    Two independent detection layers dispatch here: ``scan_python_file`` for
    ``*.py`` (layer A) and ``scan_shell`` for ``*.sh``/``*.bash`` (layer B).

    A tracked source file that cannot be READ or PARSED is a BLOCKING scan error
    (appended to ``scan_errors``), never a silent skip — an unauthorized connect
    must not escape enforcement behind an unreadable/unparseable file. Pass a
    list as ``scan_errors`` to observe them; callers that only need detections
    (e.g. layer-isolation probes over known-good corpora) may omit it.
    """
    if scan_errors is None:
        scan_errors = []
    results = []
    for rel in list_source_files(root):
        abs_path = os.path.join(root, rel)
        try:
            with open(abs_path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            scan_errors.append(f"{rel}: could not read source file (fail closed): {exc}")
            continue
        try:
            if rel.endswith(".py"):
                for line, form in scan_python_file(text, rel):
                    results.append((rel, line, form))
            else:
                for line, form in scan_shell(text, rel, diagnostics):
                    results.append((rel, line, form))
        except SyntaxError as exc:
            # a .py file that does not parse fails closed (not a silent skip)
            scan_errors.append(f"{rel}: could not parse as Python (fail closed): {exc}")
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
    scan_errors = []
    detected = scan_repo(root, diagnostics, scan_errors)

    # In --list mode we do not require the policy (used for inventory).
    if args.list:
        try:
            entries, _just = load_allowlist(allowlist_path)
        except PolicyError:
            entries = {}
        rows = [
            {
                "path": p,
                "line": ln,
                "form": form,
                "class": entries[p][0] if p in entries else "UNLISTED",
            }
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
    detected_counts = {}
    for (p, _l, _f) in detected:
        detected_counts[p] = detected_counts.get(p, 0) + 1

    violations = [(p, ln, form) for (p, ln, form) in detected if p not in allowed_paths]

    # Self-check: no allowlist rot — every allowlisted path must exist, must
    # contain a detected raw connect, and its detected count must match the
    # policy's expected_count (a count drift = a new/moved connect to re-justify).
    rot = []
    for p in sorted(allowed_paths):
        _klass, expected = entries[p]
        if not os.path.isfile(os.path.join(root, p)):
            rot.append(f"allowlisted path does not exist: {p}")
            continue
        actual = detected_counts.get(p, 0)
        if actual == 0:
            rot.append(f"allowlisted path has no detected raw connect (stale): {p}")
        elif actual != expected:
            rot.append(
                f"allowlisted path {p}: policy expects {expected} raw connect(s), "
                f"found {actual} (count drift — a connect was added or removed; "
                f"re-justify the count)"
            )

    ok = not violations and not rot and not scan_errors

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
                    "scan_errors": scan_errors,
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
        if scan_errors:
            print(
                "raw-sqlite-scan: FAIL — unreadable/unparseable source (fail closed):",
                file=sys.stderr,
            )
            for e in scan_errors:
                print(f"  {e}", file=sys.stderr)
        if ok:
            print(
                f"raw-sqlite-scan: PASS — {len(detected)} raw connect(s), "
                f"all on the {len(allowed_paths)}-path authorized allowlist."
            )

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
