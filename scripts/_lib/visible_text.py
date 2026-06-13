"""Rendered-text approximation for Markdown lines — single source of truth.

v1.12.0 consolidation (C1), extracted verbatim-in-behavior from the
``verify-live-docs`` banner guard after the v1.11.1 R2 board drove it
through eleven adversarial rounds. The three-layer contract the guard
converged on (all anchored to one line number):

1. SELECTION — ``first_visible_line`` returns the first line whose
   rendered text is non-empty, after block-level stripping of HTML
   comments and script/style elements (bodies included) and skipping
   of link-reference definitions;
2. MATCHING — callers match against ``visible_text`` of the selected
   line (inline hidden syntax stripped);
3. RAW-LINE rules — callers apply token-level invariants to the RAW
   source line returned alongside (e.g. verify-live-docs'
   conflicting-version-token rule).

All stripping is fail-closed: unbalanced/unterminated constructs strip
to end of line/file — content that cannot be proven visible does not
count. The scanners deliberately approximate CommonMark, not implement
it; the R2 board's recorded scope statement governs what counts as a
finding against this module.

v1.12.0 also closes the v1.11.1 R2 queued-hardening item: footnote
REFERENCE labels (``[^v1.2.3]``) render as superscript markers, not
text, and are now stripped.

Adopters MUST NOT fork this module.
"""

import re

_RAW_BLOCK_RX = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1\s*>", re.IGNORECASE | re.DOTALL
)
_RAW_BLOCK_OPEN_RX = re.compile(r"<(script|style)\b", re.IGNORECASE)
_COMMENT_BLOCK_RX = re.compile(r"<!--.*?-->", re.DOTALL)
_REF_DEF_RX = re.compile(r"^\[(?:[^\]\\]|\\.)*\]:")
_REF_TITLE_CONT_RX = re.compile(r"^\s*([\"'(]).*[\"')]\s*$")
_REF_LABEL_RX = re.compile(r"\]\[(?:[^\]\\]|\\.)*\]")
_FOOTNOTE_REF_RX = re.compile(r"\[\^(?:[^\]\\]|\\.)*\]")


def strip_blocks(text):
    """Strip content that renders as nothing at BLOCK level: HTML
    comments (possibly multi-line) and script/style elements INCLUDING
    their bodies. Unterminated blocks strip to end of input
    (fail-closed). Replacements preserve newline counts so reported
    line numbers stay meaningful."""

    def _keep_newlines(m):
        return "\n" * m.group(0).count("\n")

    text = _COMMENT_BLOCK_RX.sub(_keep_newlines, text)
    m = re.search(r"<!--", text)
    if m:
        text = text[: m.start()]
    text = _RAW_BLOCK_RX.sub(_keep_newlines, text)
    m = _RAW_BLOCK_OPEN_RX.search(text)
    if m:
        text = text[: m.start()]
    return text


def consume_paren_span(text, k):
    """Consume a CommonMark ``(...)`` destination+title span starting
    just after the opening paren; returns the index past the closing
    paren. Handles paren depth, quoted titles, backslash escapes, and
    a leading pointy-bracket destination ``<...>`` that may contain a
    literal ``)``. Unbalanced input consumes to end (fail-closed)."""
    n = len(text)
    depth, in_quote = 1, ""
    if k < n and text[k] == "<":
        k += 1
        while k < n:
            if text[k] == "\\":
                k += 2
                continue
            if text[k] == ">":
                k += 1
                break
            k += 1
    while k < n and depth:
        c = text[k]
        if c == "\\":
            k += 2
            continue
        if in_quote:
            if c == in_quote:
                in_quote = ""
        elif c in "\"'":
            in_quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        k += 1
    return k


def consume_bracket(text, k):
    """Consume an escape-aware ``[...]`` body starting just after the
    opening bracket; returns the index past the closing bracket, or
    ``len(text)`` when unterminated (fail-closed)."""
    n = len(text)
    while k < n:
        if text[k] == "\\":
            k += 2
            continue
        if text[k] == "]":
            return k + 1
        k += 1
    return n


def strip_image_spans(text):
    """Remove whole image spans ``![alt](dest)`` / ``![alt][ref]`` —
    alt text is not rendered title text when the image displays."""
    out, i, n = [], 0, len(text)
    while i < n:
        j = text.find("![", i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        k = consume_bracket(text, j + 2)
        if k < n and text[k] == "(":
            k = consume_paren_span(text, k + 1)
        elif k < n and text[k] == "[":
            k = consume_bracket(text, k + 1)
        i = k
    return "".join(out)


def strip_link_spans(text):
    """Remove inline link ``](...)`` spans (destination + title)."""
    out, i, n = [], 0, len(text)
    while i < n:
        j = text.find("](", i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i : j + 1])
        i = consume_paren_span(text, j + 2)
    return "".join(out)


def strip_html_tags(text):
    """Remove raw HTML tag spans honoring quoted attribute values;
    inline HTML comments close at ``-->`` (not the first ``>``).
    Unterminated constructs strip to end of line (fail-closed)."""
    out, i, n = [], 0, len(text)
    while i < n:
        j = text.find("<", i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        if text.startswith("<!--", j):
            end = text.find("-->", j + 4)
            i = end + 3 if end >= 0 else n
            continue
        k, in_quote, closed = j + 1, "", False
        while k < n:
            c = text[k]
            if in_quote:
                if c == in_quote:
                    in_quote = ""
            elif c in "\"'":
                in_quote = c
            elif c == ">":
                closed = True
                k += 1
                break
            k += 1
        i = k if closed else n
    return "".join(out)


def visible_text(line):
    """Approximate the RENDERED text of a Markdown line.

    Strips (accumulated across the v1.11.1 R2 rounds): whole image
    spans (alt text is not rendered); inline link destination+title
    spans; the second label of full reference-style links (only the
    first bracket's text displays — standalone shortcut references DO
    render and are kept); footnote reference labels (``[^...]`` —
    v1.12.0, closing the queued R2 item); raw HTML tags and inline
    comments. Fail-closed throughout."""
    text = strip_image_spans(line)
    text = strip_link_spans(text)
    text = _REF_LABEL_RX.sub("]", text)
    text = _FOOTNOTE_REF_RX.sub("", text)
    return strip_html_tags(text)


def first_visible_line(text):
    """First line whose RENDERED text is non-empty.

    Returns ``(line_no, stripped_line, raw_line)``: ``stripped_line``
    comes from the block-stripped text and feeds the visible-text
    matcher; ``raw_line`` is the original source line at the same line
    number and feeds raw-line token rules. Block stripping preserves
    newline counts and only truncates trailing content, so the
    line-number mapping is exact. Link-reference definitions
    (escaped-bracket labels included) and their optional indented
    title continuations are skipped; any remaining line whose
    ``visible_text`` is empty cannot be the banner line."""
    raw_lines = text.splitlines()
    after_ref_def = False
    for line_no, line in enumerate(strip_blocks(text).splitlines(), 1):
        stripped = line.strip()
        if not stripped:
            after_ref_def = False
            continue
        if _REF_DEF_RX.match(stripped):
            after_ref_def = True
            continue
        if after_ref_def and _REF_TITLE_CONT_RX.match(line):
            after_ref_def = False
            continue
        after_ref_def = False
        if not visible_text(stripped).strip():
            continue
        raw_line = (
            raw_lines[line_no - 1].strip()
            if line_no <= len(raw_lines)
            else stripped
        )
        return line_no, stripped, raw_line
    return 0, "", ""
