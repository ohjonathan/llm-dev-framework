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
import subprocess
import sys
import tempfile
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
YAML = sc.lang_for_path("x.yaml")

# --- language routing ---
check("'.sh' routes to a shell config (word-boundary hash)", BASH is not None and BASH.get("shell_hash") is True)
check("'.py' routes to a python config (hash always comments)", PY is not None and PY.get("shell_hash") is False)
check("'.ts' routes to a C-like config (// line comments)", C is not None and C.get("line") == ["//"])
check(
    "'.yaml' keeps the shell word-boundary rule without shell quote tracking",
    YAML is not None
    and YAML.get("shell_hash") is True
    and YAML.get("heredoc") is False
    and YAML.get("multiline_quotes") == set(),
)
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


def states_for(suffix, text):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / ("case" + suffix)
        path.write_text(text, encoding="utf-8")
        return sc.precompute_line_states(str(path), sc.lang_for_path(str(path)))


def run_filter(row, pattern="octokit", files=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, text in (files or {}).items():
            (root / name).write_text(text, encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(HERE.parent / "scripts" / "_lib" / "strip_comments.py"), "--pattern", pattern],
            cwd=root,
            input=row,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        return proc.returncode, proc.stdout


# i150-token v1.8 direct-import contract (exactly 49 pins).
check("[i150] P1 shell config carries the three delimiters", BASH.get("multiline_quotes") == {"'", '"', "`"})
check("[i150] P2 js/ts route to backtick-only config", all(sc.lang_for_path("x" + ext).get("multiline_quotes") == {"`"} and sc.lang_for_path("x" + ext).get("shebang_aware") is True for ext in (".js", ".ts")))
check("[i150] P3 go/java/rs keep empty quote sets", all(sc.lang_for_path("x" + ext).get("multiline_quotes") == set() and not sc.lang_for_path("x" + ext).get("shebang_aware") for ext in (".go", ".java", ".rs")))
check("[i150] P4 yaml flags (hash rule; no heredoc/quotes; shebang aware)", YAML.get("shell_hash") is True and YAML.get("heredoc") is False and YAML.get("multiline_quotes") == set() and YAML.get("shebang_aware") is True)
check("[i150] P5 dq opens and persists at EOL", sc.detect_open_multiline_quote('msg="open', "", BASH) == '"')
check("[i150] P6 escaped dq/backtick delimiters do not close", sc.scan_multiline_quote_close(r'a \" still', '"', BASH)[0] == '"' and sc.scan_multiline_quote_close(r'a \` still', "`", sc.lang_for_path("x.js"))[0] == "`")
check("[i150] P7 shell plain single-quote is literal", sc.scan_multiline_quote_close(r"x\' tail", "'", BASH)[0] == "")
check("[i150] P8 comment-tail quote does not seed", sc.detect_open_multiline_quote(sc._scan_code_regions('echo ok # "', BASH, False)[1], "", BASH) == "")
check("[i150] P9 real unclosed opener seeds", sc.detect_open_multiline_quote(sc._scan_code_regions('msg="', BASH, False)[1], "", BASH) == '"')
check("[i150] P10 comment triple fragment cannot invert", [states_for(".py", '# note: \"\"\" fragment\nDOC = \"\"\"\n# octokit\n\"\"\"')[i][0] for i in range(1, 5)] == [False, False, True, True])
check("[i150] P11 comment heredoc text does not seed", not states_for(".sh", "echo hi # <<EOF\n# octokit\nEOF")[2][0])
check("[i150] P12 close-scan returns exact tail index", sc.scan_multiline_quote_close('end" tail', '"', BASH) == ("", 4))
check("[i150] P13 JS interpolation yields sticky state that never clears", sc.detect_open_multiline_quote('${ inner', "`", sc.lang_for_path("x.js")) == sc.AMBIGUOUS_OPEN)
check("[i150] P14 bash comment-strip treats backslash in single quotes as literal", "octokit" not in code_region(r"echo 'x\' # octokit", BASH))
check("[i150] P15 python/yaml single-quote behavior unchanged", "octokit" in code_region(r"x='a\' # octokit", PY) and "octokit" in code_region(r"x='a\' # octokit", YAML))
opens_after, amb_after = sc._scan_heredoc_openers(r"echo 'x\' <<EOF")
opens_inside, amb_inside = sc._scan_heredoc_openers("echo 'x <<EOF'")
check("[i150] P16 heredoc detection follows the literal single-quote rule; no backtick context", opens_after == [("EOF", False)] and not amb_after and opens_inside == [] and not amb_inside and sc._scan_heredoc_openers("echo `cat <<EOF`")[0] == [("EOF", False)])
check("[i150] P17 dq sticky triggers fire unescaped and stay inert escaped", all(sc.detect_open_multiline_quote(token, '"', BASH) == sc.AMBIGUOUS_OPEN for token in ("`", "$(x)", "${x}")) and all(sc.detect_open_multiline_quote("\\" + token, '"', BASH) == '"' for token in ("`", "$(x)", "${x}")))
check("[i150] P18 backtick-region substitution trigger fires", sc.detect_open_multiline_quote("$(x)", "`", BASH) == sc.AMBIGUOUS_OPEN)
trace19 = states_for(".sh", "echo 'x\\' # real comment contains \"\nmsg=\"real\n# octokit is real string content\n\"")
check("[i150] P19 codex repro force-count trace F,F,T,T", [trace19[i][0] for i in range(1, 5)] == [False, False, True, True])
trace20 = states_for(".py", 'DOC = \"\"\"\nbody\n\"\"\" # note: \"\"\" fragment\nX = \"\"\"\n# octokit real docstring body\n\"\"\"')
check("[i150] P20 close-tail fragment does not reopen; body line force-counts", trace20[5][0] is True)
count21, seed21, block21 = sc._scan_code_regions("const a=1; /* octokit opens ` here", sc.lang_for_path("x.js"), False)
trace21 = states_for(".js", "const a=1; /* octokit opens ` here\nstill comment\n*/ code();\n// octokit only comment")
check("[i150] P21 block-tail backtick counts but never seeds (A30 direct pin)", "`" in count21 and "`" not in seed21 and block21 and trace21[2] == (False, True) and trace21[4][0] is False)
check("[i150] P22 corrected trigger-line one-liner force-counts line 1", states_for(".js", "const s = `a ${ `b // octokit inside inner template` }`;")[1][0] is True)
ansi_count = sc._scan_code_regions(r"msg=$'first \' # octokit", BASH, False)[0]
check("[i150] P23 ANSI-C state opens and honors escapes in scanners and stripper", sc.detect_open_multiline_quote("msg=$'first", "", BASH) == "$'" and sc.scan_multiline_quote_close(r"x\' still", "$'", BASH)[0] == "$'" and "octokit" in ansi_count)
check("[i150] P24 triple-close backslash parity (odd inert, even closes)", sc.scan_triple_close(r'prefix \""" still', '\"\"\"')[0] == '\"\"\"' and sc.scan_triple_close(r'prefix \\""" tail', '\"\"\"')[0] == "")
exact_plain = states_for(".sh", "cat <<EOF\nbody\n EOF\n# octokit\nEOF")
exact_dash = states_for(".sh", "cat <<-EOF\n\t# octokit\n\tEOF\n# comment")
check("[i150] P25 heredoc terminator exactness (col-0; tabs-only for dash form)", exact_plain[4][0] is True and exact_dash[2][0] is True and exact_dash[4][0] is False)
check("[i150] P26 heredoc queue closes in order", sc._scan_heredoc_openers("cat <<A <<B") == ([("A", False), ("B", False)], False) and states_for(".sh", "cat <<A <<B\nbody\nA\n# octokit\nB")[4][0] is True)
check("[i150] P27 unrecognized heredoc forms sticky; here-strings excluded", sc._scan_heredoc_openers("cat <<$v")[1] and sc._scan_heredoc_openers("cat <<2")[1] and sc._scan_heredoc_openers("cat <<<x") == ([], False))
rc28, out28 = run_filter("missing.sh:1:# octokit\n")
check("[i150] P28 missing file force-counts (subprocess)", rc28 == 0 and "octokit" in out28)
rc29, out29 = run_filter("case.sh:nope:# octokit\n", files={"case.sh": "# octokit\n"})
check("[i150] P29 nonnumeric line number force-counts (subprocess)", rc29 == 0 and "octokit" in out29)
rc30, out30 = run_filter("case.sh:99:# octokit\n", files={"case.sh": "# octokit\n"})
check("[i150] P30 out-of-range line number force-counts (subprocess)", rc30 == 0 and "octokit" in out30)
check("[i150] P31 same-line escaped backtick not stripped by comment-strip", "octokit" in code_region(r"const s = `prefix \` // octokit still template`;", sc.lang_for_path("x.js")))
projection_line = "before /* comment */ after // tail"
scan32 = sc._scan_code_regions(projection_line, sc.lang_for_path("x.js"), False)
check("[i150] P32 wrapper equals the scan projection", sc.find_code_region(projection_line, sc.lang_for_path("x.js"), False) == (scan32[0], scan32[2]))
opener33 = r'DOC = """prefix \""" still inside'
check("[i150] P33 opener-line escaped triple stays open; body line force-counts", sc.detect_open_triple(opener33, "") == '\"\"\"' and states_for(".py", opener33 + '\n# octokit\n"""')[2][0] is True)
line34 = 'DOC = """text " # inside"""'
c34, s34, _b34 = sc._scan_code_regions(line34, PY, False)
trace34 = states_for(".py", line34 + '\nX = """\n# octokit real docstring body\n"""')
check("[i150] P34 B-C1 four-line: both regions equal the complete line; complete-line CLOSED vs shipped-region OPEN; retained seed CLOSED; trace F,F,T,T", c34 == line34 and s34 == line34 and sc.detect_open_triple(line34, "") == "" and sc.detect_open_triple('DOC = """text " ', "") == '\"\"\"' and sc.detect_open_triple(s34, "") == "" and [trace34[i][0] for i in range(1, 5)] == [False, False, True, True])
line35 = 'DOC = """text " # octokit inside"""'
c35, s35, _b35 = sc._scan_code_regions(line35, PY, False)
check("[i150] P35 same-line triple content retained in both channels; token survives", c35 == line35 and s35 == line35 and sc.detect_open_triple(s35, "") == "")
def shebang_pin(suffix, text):
    lang = sc.lang_for_path("x" + suffix)
    count, seed, block = sc._scan_code_regions(text.splitlines()[0], lang, False)
    trace = states_for(suffix, text)
    return count == text.splitlines()[0] and seed == "" and not block and [trace[i][0] for i in range(1, 5)] == [False, False, True, True]
check("[i150] P36 python shebang: count_region==full directive, seed_region empty, trace F,F,T,T", shebang_pin(".py", '#!/usr/bin/env python """\nDOC = """\n# octokit\n"""'))
check("[i150] P37 shell shebang: count_region==full directive, seed_region empty, trace F,F,T,T", shebang_pin(".sh", '#!/usr/bin/env bash "\nmsg="\n# octokit\n"'))
check("[i150] P38 node hashbang: count_region==full directive, seed_region empty, trace F,F,T,T", shebang_pin(".js", '#!/usr/bin/env node `\nconst x = `\n// octokit\n`;'))
check("[i150] P39 (a4) routing split: cpp_header_names True only for .c/.h/.cc/.cpp/.hpp; .go/.java/.rs False", all(sc.lang_for_path("x" + ext).get("cpp_header_names") is True for ext in (".c", ".h", ".cc", ".cpp", ".hpp")) and all(not sc.lang_for_path("x" + ext).get("cpp_header_names") for ext in (".go", ".java", ".rs")))
arbitrary40 = "if (a < x/*octokit> y) return;"
check("[i150] P40 (a4) arbitrary <...> outside a recognized operand is NOT shielded (byte-identical to shipped)", sc._scan_cpp_header_name(arbitrary40, 0) is None and sc._scan_code_regions(arbitrary40, sc.lang_for_path("x.c"), False)[2] is True)
c41, s41, b41 = sc._scan_code_regions("#include <x/*", sc.lang_for_path("x.c"), False)
check("[i150] P41 (a4) unterminated recognized operand goes AMBIGUOUS_OPEN: row counts, block_open False", c41 == "#include <x/*" and s41 == sc.AMBIGUOUS_OPEN and b41 is False)
check("[i150] P42 (a4) in_block True on entry: no shielding; open C block stays authoritative", sc._scan_code_regions("#include <x/*>", sc.lang_for_path("x.c"), True) == ("", "", True))
recognized43 = ["#include <x>", "#include_next <x>", "#embed <x>", "#if __has_include(<x>)", "#if __has_include_next(<x>)", "#if __has_embed(<x>)", "%:include <x>", "??=include <x>"]
check("[i150] P43 (a4) recognized set is exactly include/include_next/embed + __has_include/__has_include_next/__has_embed via #, %:, ??=", all(sc._scan_cpp_header_name(text, 0) and sc._scan_cpp_header_name(text, 0)[0] == "closed" for text in recognized43) and sc._scan_cpp_header_name("#import <x>", 0) is None)
check("[i150] P44 (a4) after the closing > ordinary scanning resumes: a following /* opens a block", sc._scan_code_regions("#include <x/*> /* opener", sc.lang_for_path("x.c"), False)[2] is True)
def sql_pin(text):
    return sc._scan_code_regions(text, sc.lang_for_path("x.sql"), False) == (text, "", False)
check("[i150] P45 (a5) sqlite dot command: count_region==full line, seed_region empty, block_open False", sql_pin(".print /*"))
check("[i150] P46 (a5) psql backslash meta-command: count_region==full line, seed_region empty, block_open False", sql_pin(r"\echo /*"))
check("[i150] P47 (a5) mysql delimiter (ASCII-case-insensitive + ws/EOL): same triple; indented delimiter NOT classified", sql_pin("DeLiMiTeR /*") and sc._classify_sql_client_line("delimiter") == "executable" and sc._classify_sql_client_line(" delimiter /*") is None)
check("[i150] P48 (a5) sqlite column-zero # client comment: count_region empty, seed_region empty, block_open False", sc._scan_code_regions("# octokit /*", sc.lang_for_path("x.sql"), False) == ("", "", False))
sql_lang = sc.lang_for_path("x.sql")
check("[i150] P49 (a5) in_block True: no classification; ordinary -- and /* */ SQL behavior byte-identical to shipped", sc._scan_code_regions(".print /*", sql_lang, True) == ("", "", True) and sc.find_code_region("SELECT 1 -- octokit", sql_lang, False)[0].strip() == "SELECT 1" and sc._scan_code_regions("/* opener", sql_lang, False)[2] is True)

# Post-D.5 advisory pins. Keep these outside the frozen P1-P49 contract:
# they prove SQL string state is carried and forces both client-marker and
# ordinary-comment-shaped body lines to count.
sql_hash_states = states_for(".sql", "INSERT INTO docs(body) VALUES ('\n# octokit data\nmore text\n');\n# octokit comment")
sql_dash_states = states_for(".sql", "INSERT INTO docs(body) VALUES ('\n-- octokit data\nmore text\n');\n-- octokit comment")
check("[post-D.5] SQL single-quote state is carried", sql_lang.get("multiline_quotes") == {"'"})
check("[post-D.5] SQL string-body # and -- lines force-count, then state closes", sql_hash_states[2] == (True, False) and sql_dash_states[2] == (True, False) and sql_hash_states[5] == (False, False) and sql_dash_states[5] == (False, False))

if failures:
    print(f"strip-comments-invariant-fixture: FAIL ({len(failures)} assertion(s) failed)")
    sys.exit(1)
print("strip-comments-invariant-fixture: PASS")
