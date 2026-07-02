"""Unit fixture for scripts/_lib/strip_comments.py (engineering-health EH-5).

Direct-import pins for the comment-aware gate filter behind
scripts/grep-code-only.sh (issue #91 / Board F). Until now the module
was only black-box tested through the shell wrapper. The single hard
invariant pinned here (Board F charter, ABSOLUTE): comment/prose can
NEVER suppress a genuine code-only gate hit — every ambiguity resolves
toward KEEPING the line (fail toward firing).

Pins codify CURRENT behavior read from source (2026-07-01); board
review ratifies them (docs/trackers/engineering-health.md).
"""

import re
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts" / "_lib"))

import strip_comments as sc  # noqa: E402

failures = []


def check(label, cond):
    if cond:
        print(f"  PASS {label}")
    else:
        print(f"  FAIL {label}")
        failures.append(label)


def code_region(content, lang, in_block=False):
    region, _open_after = sc.find_code_region(content, lang, in_block)
    return region


BASH = sc.lang_for_path("x.sh")
PY = sc.lang_for_path("x.py")
C = sc.lang_for_path("x.ts")

# --- language routing ---
check("'.sh' routes to a shell config (word-boundary hash)", BASH is not None and BASH.get("shell_hash") is True)
check("'.py' routes to a python config (hash always comments)", PY is not None and PY.get("shell_hash") is False)
check("'.ts' routes to a C-like config (// line comments)", C is not None and C.get("line") == ["//"])
check("'.yaml' shares the shell word-boundary rule", sc.lang_for_path("x.yaml") is BASH or sc.lang_for_path("x.yaml") == BASH)
check("unknown extension has no comment syntax (whole line is code)", sc.lang_for_path("x.xyz") is None)
check("no-lang code region is the full line", code_region("anything # TOKEN", None) == "anything # TOKEN")

# --- shell: unambiguous trailing comments are stripped ---
check(
    "shell: trailing comment after whitespace is stripped",
    "TOKEN" not in code_region("echo hi # TOKEN", BASH),
)
check(
    "shell: the code before the comment survives",
    "echo hi" in code_region("echo hi # TOKEN", BASH),
)

# --- shell: every ambiguous '#' stays code (fail toward firing) ---
check(
    "shell: '#' inside double quotes is code",
    "TOKEN" in code_region('color="#TOKEN"', BASH),
)
check(
    "shell: parameter-length expansion ${#var} is code",
    "#var" in code_region('n="${#var}" && echo TOKEN', BASH),
)
check(
    "shell: mid-word '#' is code (x=y#TOKEN)",
    "TOKEN" in code_region("x=y#TOKEN", BASH),
)
check(
    "shell: '#' after an UNTERMINATED quote stays code (safe rule)",
    "TOKEN" in code_region('echo "a # TOKEN', BASH),
)
check(
    "shell: shebang line is code (strict substring — no tautology fallback)",
    "#!/usr/bin/env bash" in code_region("#!/usr/bin/env bash", BASH),
)

# --- python: '#' comments strip regardless of word boundary ---
check(
    "python: trailing '#' comment is stripped",
    "TOKEN" not in code_region("x = 1  # TOKEN", PY),
)
check(
    "python: '#' inside a string literal is code",
    "TOKEN" in code_region('x = "a#TOKEN"', PY),
)

# --- C-like: line + block comments ---
check(
    "c-like: trailing // comment is stripped",
    "TOKEN" not in code_region("call(); // TOKEN", C),
)
check(
    "c-like: closed inline block comment content is removed, code after survives",
    (lambda r: "TOKEN" not in r and "after" in r)(code_region("before(); /* TOKEN */ after();", C)),
)
check(
    "c-like: line starting inside an open block keeps code AFTER the closer",
    (lambda r: "TOKEN" not in r and "code()" in r)(code_region("still comment TOKEN */ code();", C, in_block=True)),
)
check(
    "c-like: line fully inside an open block with no closer is all comment",
    "TOKEN" not in code_region("just comment TOKEN", C, in_block=True),
)
check(
    "c-like: '//' inside a string literal is code",
    "TOKEN" in code_region('url = "http://TOKEN";', C),
)

# --- engine parity: the re-test engine is grep -E (POSIX ERE), not Python re ---
grep_argv = sc._resolve_grep()
check("a grep -E engine resolves on this host", grep_argv is not None)
check(
    "POSIX bracket class matches under the gate engine ([[:space:]])",
    sc.ere_matches(grep_argv, "foo[[:space:]]bar", "foo bar") is True,
)
with warnings.catch_warnings():
    # Python re parses [[:space:]] as a nested char set and warns; that
    # dialect gap is exactly what this pin documents.
    warnings.simplefilter("ignore", FutureWarning)
    _py_re_disagrees = re.search(r"foo[[:space:]]bar", "foo bar") is None
check(
    "the same POSIX class does NOT behave in Python re (the dialect gap the module bridges)",
    _py_re_disagrees,
)
check(
    "non-matching pattern returns False (rc 1)",
    sc.ere_matches(grep_argv, "zzz-never", "foo bar") is False,
)
check(
    "a leading-dash pattern is not mistaken for an option",
    sc.ere_matches(grep_argv, "-{2}token", "--token") is True,
)


def raises(fn):
    try:
        fn()
        return False
    except Exception:
        return True


# Portability note: the invalid ERE must error on EVERY engine the gate
# may resolve — BSD grep treats "a{" as a literal (rc 1), so use an
# unbalanced bracket, which is rc>=2 on BSD, GNU, and ugrep alike.
check(
    "grep error (invalid ERE '[') RAISES so the caller keeps the line (never drops on error)",
    raises(lambda: sc.ere_matches(grep_argv, "[", "text")),
)
check(
    "missing grep engine RAISES (safe rule upstream keeps the line)",
    raises(lambda: sc.ere_matches(None, "x", "x")),
)

# --- multi-line region detection primitives ---
check(
    "heredoc opener is detected (<<EOF)",
    sc._HEREDOC_RE.search("cat <<EOF") is not None,
)
check(
    "quoted heredoc opener is detected (<<'EOF')",
    sc._HEREDOC_RE.search("cat <<'EOF'") is not None,
)

if failures:
    print(f"strip-comments-invariant-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("strip-comments-invariant-fixture: PASS")
