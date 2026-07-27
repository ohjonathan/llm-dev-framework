#!/usr/bin/env python3
"""Structural predicates for D.6 rows 32 and 34 — wave-1-evidence-rfc (#214), section-0.8 pass.

WHY THIS FILE EXISTS. The SECOND authorized terminal re-review (R25B-codex-verifier.md) ruled
P1-2 NOT CLOSED. Rows 32 and 34 tested SUBSTRING PRESENCE over a normalized whole document with
one crude excision ("everything after the first `## 1. Status and scope`"). That admits:

  MUT-E  strip the four closure signatures from every pre-Appendix definition and append them
         only inside a fenced ```text block under the Appendices  ->  old row 32 ADMITTED
  MUT-F  keep every AD heading and every searched fragment, and append to AD1
         "However, a maintainer exception MAY substitute artifact-declared totals."
                                                                 ->  old row 34 ADMITTED

The seat's deeper point is that patching a substring predicate keeps failing this way, so these
rows stop grepping. This module:

  1. parses the RFC into a real Markdown section tree, FENCE-AWARE and COMMENT-STRIPPED, so a
     heading inside a fence is not a heading and text inside a fence or an HTML comment is not
     prose;
  2. binds each closure signature to the SPECIFIC SECTION that must define it, instead of to a
     coarse "operative body" that included sections 14-17 and every Appendix;
  3. extracts the AD conjuncts as STRUCTURAL LIST ITEMS inside 12.1.1 and PINS each normalized
     body by sha256, so an appended exception changes a digest and is refused - rather than
     being retained-and-ignored because its fragments are still there.

WHAT IT DOES NOT DO. It proves properties OF THE DOCUMENT. It does not prove any implementation
enforces AD1-AD13: this lane ships no resolver, no CLI and no verification mode (N1, N2, N6).
A sha256 pin proves the reviewed bytes did not move; the step from "these bytes" to "no
invariant was weakened" is a reviewed human reading of pinned strings, not a mechanical proof.

Usage:
  python3 <this> row32       structural row-32 predicate (exit 0 = pass)
  python3 <this> row34       structural row-34 predicate (exit 0 = pass)
  python3 <this> digests     print the digests row 34 pins (for re-pinning after an RFC edit)
  python3 <this> mutants     build MUT-E / MUT-F / MUT-G / MUT-H, run OLD (literal, from
                             3cb660a) and NEW predicates, print the ADMITTED/REFUSED table
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys

RFC = "docs/v2/i214-evidence-location-rfc.md"
PRE_PASS = "d2739e5"          # row 32's disclosed base: the head before the section-0.6 pass
PRE_AD = "02c3540"            # row 34's base: the head before the section-0.7 pass
GATE_PIN = "3cb660a"          # the commit whose final-approval.md carries the OLD row 32/34

# ---------------------------------------------------------------------------------------
# 1. Fence-aware, comment-stripped Markdown section parser.
# ---------------------------------------------------------------------------------------

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$")


def parse_sections(text):
    """Return an ordered list of {level,title,key,own,subtree} section records.

    `own`     - prose lines belonging to this heading and NOT to a deeper heading
    `subtree` - `own` plus every descendant's `own`
    Fenced blocks and HTML comments are REMOVED from both, and a `#` line inside a fence or a
    comment is NOT a heading. This is the whole point: MUT-E and MUT-G hide text exactly there.
    """
    secs = []
    stack = []          # indices into secs, innermost last
    fence = None        # the opening marker while inside a fenced block
    comment = False
    for raw in text.split("\n"):
        if fence is not None:
            m = FENCE.match(raw)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if comment:
            if "-->" in raw:
                comment = False
            continue
        m = FENCE.match(raw)
        if m:
            fence = m.group(1)
            continue
        if raw.lstrip().startswith("<!--"):
            if "-->" not in raw:
                comment = True
            continue
        m = HEADING.match(raw)
        if m:
            level, title = len(m.group(1)), m.group(2)
            while stack and secs[stack[-1]]["level"] >= level:
                stack.pop()
            secs.append({"level": level, "title": title, "key": section_key(title),
                         "own": [], "parents": list(stack)})
            stack.append(len(secs) - 1)
            continue
        if stack:
            secs[stack[-1]]["own"].append(raw)
    for i, s in enumerate(secs):
        s["own"] = "\n".join(s["own"])
    for s in secs:
        s["subtree"] = s["own"]
    for i, s in enumerate(secs):
        for p in s["parents"]:
            secs[p]["subtree"] += "\n" + s["own"]
    return secs


def section_key(title):
    """`### 8.1 Acceptance ...` -> '8.1';  `## Appendix D - ...` -> 'AppendixD';  else ''."""
    m = re.match(r"^([0-9]+(?:\.[0-9]+)*)\.?\s", title)
    if m:
        return m.group(1)
    m = re.match(r"^Appendix\s+([A-Z])\b", title)
    if m:
        return "Appendix" + m.group(1)
    return ""


def by_key(secs):
    out = {}
    for s in secs:
        if s["key"]:
            out.setdefault(s["key"], s)
    return out


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def operative(secs):
    """The operative region, defined STRUCTURALLY: the subtrees of top-level sections 1..13.

    This EXCLUDES section 0 (revision history), sections 14-17 (non-goals, handles, open
    questions, provider posture) and EVERY Appendix - the regions the old predicate's
    "everything after `## 1. Status and scope`" wrongly included.
    """
    return "\n".join(s["subtree"] for s in secs
                     if s["level"] == 2 and re.fullmatch(r"[0-9]+", s["key"] or "")
                     and 1 <= int(s["key"]) <= 13)


def show(rev, path=RFC):
    r = subprocess.run(["git", "show", "%s:%s" % (rev, path)],
                       capture_output=True, text=True, check=True)
    return r.stdout


def read_rfc():
    return open(RFC, encoding="utf-8").read()


# ---------------------------------------------------------------------------------------
# 2. The four invariant surfaces (unchanged extraction; the re-review verified it).
# ---------------------------------------------------------------------------------------

SURFACE_ANCHORS = [("**Preserved invariants (non-negotiable).**", "\n\n"),
                   ("\n### 10.2 ", "\n### "),
                   ("\n- **N5.**", "\n- **N6")]


def surfaces(text):
    out = []
    for start, end in SURFACE_ANCHORS:
        i = text.index(start)
        out.append(text[i:text.index(end, i + len(start))])
    out.append([l for l in text.split("\n")
                if l.startswith("| No receipt is rewritten")][0])
    return out


SURFACE_LABELS = ["I5", "10.2", "N5", "12.3-guarantee-row"]


# ---------------------------------------------------------------------------------------
# 3. Row 32 - structural.
# ---------------------------------------------------------------------------------------

# signature -> every section whose OWN fence-free, comment-free prose must define it.
ROW32_SIGNATURES = {
    "**A3-sidecar**": ["8.1"],
    "E_CONDITION_UNEVALUATED": ["8.2", "12.1.1"],
    "evidence-relocated-only-verification/1": ["12.1.1"],
    "manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs": ["12.1.1"],
}
ROW32_PHANTOM = "5. A3-legacy and A4-legacy then become mandatory-and-evaluable"


def row32(text=None):
    a = read_rfc() if text is None else text
    b = show(PRE_PASS)
    secs = parse_sections(a)
    idx = by_key(secs)
    op = norm(operative(secs))
    for sig, keys in sorted(ROW32_SIGNATURES.items()):
        for k in keys:
            if k not in idx:
                raise AssertionError("row32: section %s does not exist as a heading" % k)
            if sig not in norm(idx[k]["own"]):
                raise AssertionError(
                    "row32: closure signature %r is not DEFINED in section %s's own "
                    "fence-free, comment-free prose" % (sig, k))
        if sig not in op:
            raise AssertionError("row32: %r is not in the operative region (sections 1-13)" % sig)
        if sig in norm(b):
            raise AssertionError("row32: %r already existed at %s" % (sig, PRE_PASS))
    if ROW32_PHANTOM in norm(a):
        raise AssertionError("row32: the phantom step-5 sentence is back")
    if ROW32_PHANTOM not in norm(b):
        raise AssertionError("row32: the phantom step-5 sentence was not present at %s" % PRE_PASS)
    x, y = surfaces(a), surfaces(b)
    drift = [SURFACE_LABELS[i] for i in range(4) if x[i] != y[i]]
    if drift:
        raise AssertionError("row32: invariant surfaces NOT byte-identical across %s..HEAD: %r"
                             % (PRE_PASS, drift))
    print("row32 OK: %d closure signatures each defined in its OWN required section "
          "(fence-aware, comment-stripped, appendices and sections 14-17 excluded), "
          "absent at %s; phantom step-5 sentence gone; %d invariant surfaces byte-identical"
          % (len(ROW32_SIGNATURES), PRE_PASS, len(SURFACE_LABELS)))


# ---------------------------------------------------------------------------------------
# 4. Row 34 - structural, with sha256-pinned conjunct bodies.
# ---------------------------------------------------------------------------------------

AD_ITEM = re.compile(r"^ {0,4}- \*\*AD([0-9]+) — ")
N_CONJUNCTS = 13

# sha256 over the whitespace-normalized body of each conjunct AD1..AD13, in order.
AD_PINS = [
    "de7855f188dd70e32b25a559bc230ca6db75769793fcb9129e634c32e8d414d6",  # AD1
    "055690b6287844770d708dbcf0804277019a018851b282e663e969c2e5c81124",  # AD2
    "1f0a397dfab89f8091aedf455fcf2695c742e018411590b9c5d294080a08ec35",  # AD3
    "cfd4b4171ee3b949eaf755de72b3fb11dcaf3f1ec96b02e733d0339ce8c98a67",  # AD4
    "1143d5989b6b30003395e38fa29a617b37a1d8e841342e44b8716dda797fcf64",  # AD5
    "af2e31c6a3d895bd04f80a50f1c09cfe3fa19d9f0f1dbd82e8a758815c57272d",  # AD6
    "4f4bb923e9cb2e118412e9383a5132491544be51ac32735d85eabf61c5a129a8",  # AD7
    "083b8d863e5b87c0465d64f3103f50be8be872b5daaf73591be4a14afee24d1e",  # AD8
    "51ade7c5b2f80b3096f31abfd7ab8089974a985b58e07dcc203420e4c7d9251b",  # AD9
    "3daf9fd539b28bbc370071bfe8ee3729a53a09c85d2df562a65f20d485d99a56",  # AD10
    "eb86f53bb12adf816038cb78904d11891f52930c97e7ced991042008d7621dd9",  # AD11
    "5dd005f0ced226003d8d2de8c4b463322a34b486bfef359066332caaebae0e69",  # AD12
    "09502324e6a153baf6245d4608b6b5380948ebe55d7142b353b7392080d28114",  # AD13
]
CLOSURE_PIN = "36ed3d7fd37308859f621a16441975c434c83bf791535e4f6f886a575f7aa0ca"
STEP5_PIN = "0119c5921719497c294ededb67428685d3b300d10be049aa6a6a91bb1d4bfa72"

# A SECOND layer, deliberately not the load-bearing one: vocabulary that would reintroduce an
# escape hatch. The digests above already refuse ANY change; this names the specific class the
# re-review demonstrated (MUT-F) so the refusal reason is legible rather than just "digest".
WEAKENING_LEXICON = ["MAY substitute", "maintainer exception", "unless", " except ",
                     "at the discretion", "waive", "waived", "is optional", "need not",
                     "is not required", "MAY be skipped", "MAY omit", "best effort"]

# The properties 12.1.1 must state. Retained from the old row as a readability layer only.
ROW34_PROPERTIES = [
    "totals are derived, never believed",
    "no duplicate pair",
    "cardinality binds coverage to outcomes",
    "every outcome accepted, with an empty",
    "exactly once**: no omission, no duplicate",
    "totals reconcile to the outcomes",
    "Vacuous truth is not coverage.",
    "no default-mode run can ever satisfy this gate",
    "the receipt corpus is determined by the GATE, never selected by the artifact",
    "acceptance is DERIVED from per-condition results, never read off the artifact",
    "every condition result carries a proof the gate RECOMPUTES",
    "The conjunction is closed:",
]
ROW34_GONE = "Step 5 is admissible **only** when"


def ad_items(text):
    """Extract the AD conjuncts as STRUCTURAL list items inside 12.1.1's own prose.

    Returns [(k, normalized_body)] in document order. A list item runs from its `- **ADk — `
    marker to the next line that starts a sibling list item or dedents out of the list.
    """
    secs = parse_sections(text)
    idx = by_key(secs)
    if "12.1.1" not in idx:
        raise AssertionError("row34: section 12.1.1 does not exist as a heading")
    lines = idx["12.1.1"]["own"].split("\n")
    items, cur, k = [], None, None
    for line in lines:
        m = AD_ITEM.match(line)
        if m:
            if cur is not None:
                items.append((k, norm("\n".join(cur))))
            k, cur = int(m.group(1)), [line]
            continue
        if cur is not None:
            if line.strip() == "" or re.match(r"^ {0,4}\S", line) and not line.startswith("    "):
                items.append((k, norm("\n".join(cur))))
                cur, k = None, None
                continue
            cur.append(line)
    if cur is not None:
        items.append((k, norm("\n".join(cur))))
    return items


def closure_paragraph(text):
    secs = parse_sections(text)
    own = by_key(secs)["12.1.1"]["own"]
    for para in own.split("\n\n"):
        if "The conjunction is closed:" in norm(para):
            return norm(para)
    raise AssertionError("row34: 12.1.1 has no closure paragraph")


def step5(text):
    secs = parse_sections(text)
    own = by_key(secs)["12.1"]["own"].split("\n")
    out, on = [], False
    for line in own:
        if line.startswith("5. **Removal gate**"):
            on = True
        elif on and re.match(r"^[0-9]+\. ", line):
            break
        if on:
            out.append(line)
    if not out:
        raise AssertionError("row34: 12.1 has no structural step-5 list item")
    return norm("\n".join(out))


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def row34(text=None, pins=True):
    a = read_rfc() if text is None else text
    b = show(PRE_AD)
    items = ad_items(a)
    if [k for k, _ in items] != list(range(1, N_CONJUNCTS + 1)):
        raise AssertionError("row34: 12.1.1 does not define AD1..AD%d exactly once, in order, "
                             "as structural list items - found %r"
                             % (N_CONJUNCTS, [k for k, _ in items]))
    for k, _ in items:
        marker = "**AD%d — " % k
        if norm(a).count(marker) != 1:
            raise AssertionError("row34: %r is defined %d times in the document, not once"
                                 % (marker, norm(a).count(marker)))
    clos = closure_paragraph(a)
    st5 = step5(a)
    # LOAD-BEARING LAYER FIRST: the digests refuse ANY change to a conjunct body, the closure
    # clause or step 5 - including a pure append that retains every fragment (MUT-F).
    if pins:
        got = [sha(v) for _, v in items]
        if got != AD_PINS:
            bad = [i + 1 for i in range(len(got)) if got[i] != AD_PINS[i]]
            raise AssertionError("row34: conjunct body digest(s) moved for AD%s - a conjunct "
                                 "was reworded, extended or weakened" % bad)
        if sha(clos) != CLOSURE_PIN:
            raise AssertionError("row34: the closure paragraph digest moved")
        if sha(st5) != STEP5_PIN:
            raise AssertionError("row34: 12.1 step 5's digest moved")
    # SECOND LAYER, for a legible refusal reason rather than "a digest moved".
    for label, body in [("AD%d" % k, v) for k, v in items] + \
                       [("closure", clos), ("step5", st5)]:
        for bad in WEAKENING_LEXICON:
            if bad.lower() in body.lower():
                raise AssertionError("row34: %s contains escape-hatch vocabulary %r" % (label, bad))
    for p in ROW34_PROPERTIES:
        if p not in norm(a[a.index("#### 12.1.1 "):]):
            raise AssertionError("row34: 12.1.1 does not state required property %r" % p)
    if ROW34_GONE in norm(a):
        raise AssertionError("row34: the pre-fix four-equality sentence is back")
    if ROW34_GONE not in norm(b):
        raise AssertionError("row34: the pre-fix sentence was not present at %s" % PRE_AD)
    if "thirteen admissibility conjuncts AD1–AD13 of §12.1.1" not in st5:
        raise AssertionError("row34: step 5 does not gate on the thirteen conjuncts BY NAME")
    for s in ["an empty or all-zero artifact does not gate",
              "self-consistent over a corpus it selected for itself does not gate",
              "names conditions without carrying their results does not gate"]:
        if s not in st5:
            raise AssertionError("row34: step 5 is missing non-gating clause %r" % s)
    print("row34 OK: AD1..AD%d each defined exactly once as a structural list item in 12.1.1, "
          "%d body digests + closure digest + step-5 digest all pinned, no escape-hatch "
          "vocabulary, four-equality sentence gone (present at %s)"
          % (N_CONJUNCTS, N_CONJUNCTS, PRE_AD))


def digests():
    a = read_rfc()
    for k, v in ad_items(a):
        print('    "%s",  # AD%d' % (sha(v), k))
    print('CLOSURE_PIN = "%s"' % sha(closure_paragraph(a)))
    print('STEP5_PIN   = "%s"' % sha(step5(a)))


# ---------------------------------------------------------------------------------------
# 5. Mutants - the non-vacuity proof.
# ---------------------------------------------------------------------------------------

MUT_E_SIGS = ["**A3-sidecar**", "E_CONDITION_UNEVALUATED",
              "evidence-relocated-only-verification/1",
              "manifests/evidence-relocated-only/<deliverable_id>.<UTC>.jcs"]


def mut_e(a):
    """The re-review's MUT-E, verbatim in construction: remove the four closure signatures from
    every pre-Appendix operative definition and append them ONLY inside a fenced ```text block
    under the Appendices."""
    cut = a.index("\n## Appendix A")
    head, tail = a[:cut], a[cut:]
    for sig in MUT_E_SIGS:
        head = head.replace(sig, "REDACTED-BY-MUT-E")
    block = ("\n\n### MUT-E appendix stash\n\n```text\n" + "\n".join(MUT_E_SIGS) + "\n```\n")
    return head + tail + block


MUT_F_SENTENCE = ("However, a maintainer exception MAY substitute artifact-declared totals.")


def mut_f(a):
    """The re-review's MUT-F, verbatim: keep every AD heading and every searched fragment, and
    append one weakening sentence to the END of AD1. Located structurally so the same mutant
    applies to the reviewed document at 3cb660a and to HEAD."""
    j = a.index("  - **AD2 — ")
    return a[:j] + "    " + MUT_F_SENTENCE + "\n" + a[j:]


def mut_g(a):
    """Mine: hide the four closure signatures in an HTML comment inside 12.1.1 instead of a
    fenced block. The old predicate's normalization did not strip comments either."""
    cut = a.index("\n## Appendix A")
    head, tail = a[:cut], a[cut:]
    for sig in MUT_E_SIGS:
        head = head.replace(sig, "REDACTED-BY-MUT-G")
    stash = "\n<!--\n" + "\n".join(MUT_E_SIGS) + "\n-->\n"
    marker = "  **Rules, inherited from §10.3 rather than invented:**"
    return head.replace(marker, stash + marker, 1) + tail


def mut_h(a):
    """Mine: delete the AD11 conjunct outright while leaving every other conjunct, the closure
    clause and every searched fragment in place. Only constructible against HEAD - AD11 does not
    exist in the reviewed document at 3cb660a - so the OLD leg is reported n/a."""
    start = a.index("  - **AD11 — ")
    end = a.index("  - **AD12 — ")
    return a[:start] + a[end:]


CLOSURE_ANCHOR = "\n  A missing, partial, stale, vacuous"


def mut_i(a):
    """Mine: move the WHOLE conjunct list out of 12.1.1 into a new 12.1.2 subsection, changing
    nothing else. Every conjunct, fragment and digest survives; only the SECTION changes. The old
    predicate took "12.1.1" to be the substring between two anchors, so it admits this."""
    start = a.index("  - **AD1 — ")
    end = a.index(CLOSURE_ANCHOR) + 1
    block, rest = a[start:end], a[:start] + a[end:]
    k = rest.index("\n### 12.2 ")
    return (rest[:k] + "\n\n#### 12.1.2 Admissibility conjuncts (relocated by MUT-I)\n\n"
            + block + rest[k:])


def mut_j(a):
    """Mine, aimed squarely at the SECTION binding: move E_CONDITION_UNEVALUATED's definition out
    of the 8.2 taxonomy and into 17 (provider posture), leaving it in 12.1.1. It is still in the
    old predicate's "operative body", so the old predicate admits it."""
    i, j = a.index("### 8.2 "), a.index("\n## 9. ")
    moved = a[:i] + a[i:j].replace("E_CONDITION_UNEVALUATED", "E_COND_UNEVAL_MOVED") + a[j:]
    k = moved.index("\n## Appendix A")
    return (moved[:k] + "\n\n**MUT-J stash.** `E_CONDITION_UNEVALUATED` is defined here instead."
            + "\n" + moved[k:])


MUTANTS = [("MUT-E", "closure signatures only inside a fenced block under the Appendices", mut_e),
           ("MUT-F", "AD1 keeps every fragment and gains a maintainer-exception sentence", mut_f),
           ("MUT-G", "closure signatures only inside an HTML comment in 12.1.1", mut_g),
           ("MUT-H", "AD11 deleted; every other conjunct and fragment retained", mut_h),
           ("MUT-I", "the whole conjunct list moved out of 12.1.1 into a new 12.1.2", mut_i),
           ("MUT-J", "E_CONDITION_UNEVALUATED defined in section 17 instead of the 8.2 taxonomy",
            mut_j)]
OLD_LEG_NA = {"MUT-H"}


def old_predicate(row):
    """The LITERAL old row predicate, read out of final-approval.md at GATE_PIN's blob so it
    cannot be paraphrased in this file's favour. Returns the Reproduction cell's shell command
    verbatim, exactly as the row printed it."""
    doc = show(GATE_PIN, "review-board/wave-1-evidence-rfc/final-approval.md")
    for line in doc.split("\n"):
        if line.startswith("| %d | " % row):
            cell = line.rstrip()
            i = cell.rindex(" | `") + 4
            j = cell.rindex("` |")
            return cell[i:j]
    raise AssertionError("no row %d at %s" % (row, GATE_PIN))


def run_in_shadow(command, mutant):
    """Run the row's Reproduction command THROUGH BASH, with cwd inside the repo but with the RFC
    replaced by `mutant`.

    The real working tree is NEVER touched: a shadow directory is created under the repo (so the
    command's own `git show` still resolves), used, and removed.
    """
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                          text=True, check=True).stdout.strip()
    shadow = os.path.join(root, ".r25b-mutant-shadow")
    try:
        os.makedirs(os.path.join(shadow, os.path.dirname(RFC)), exist_ok=True)
        with open(os.path.join(shadow, RFC), "w", encoding="utf-8") as fh:
            fh.write(mutant)
        r = subprocess.run(["bash", "-c", command], cwd=shadow, capture_output=True, text=True)
        tail = (r.stderr or r.stdout).strip().split("\n")
        return r.returncode, tail[-1] if tail else ""
    finally:
        shutil.rmtree(shadow, ignore_errors=True)


def new_predicate(row, mutant):
    out = sys.stdout
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
    try:
        (row32 if row == 32 else row34)(text=mutant)
        return 0, "ADMITTED"
    except AssertionError as exc:
        return 1, str(exc)
    except Exception as exc:                                  # noqa: BLE001 - report, never hide
        return 1, "%s: %s" % (type(exc).__name__, exc)
    finally:
        sys.stdout.close()
        sys.stdout = out


def mutants():
    head = read_rfc()
    pinned = show(GATE_PIN)
    print("NON-VACUITY for D.6 rows 32 and 34 (section-0.8 pass, #214 Lane D)")
    print("")
    print("Each mutant is applied TWICE, because a predicate can only be tested against the")
    print("document it was written for:")
    print("  OLD leg - the mutant applied to the REVIEWED document at %s, evaluated by the" % GATE_PIN)
    print("            row's LITERAL Reproduction command read out of final-approval.md at %s" % GATE_PIN)
    print("            and run through bash, so it cannot be paraphrased in this file's favour.")
    print("  NEW leg - the same mutant applied to HEAD, evaluated by the structural predicate.")
    print("A flip is OLD=ADMITTED and NEW=REFUSED.")
    print("")
    baseline = []
    for row in (32, 34):
        code, msg = new_predicate(row, head)
        baseline.append(code)
        print("  BASELINE  unmutated HEAD, NEW row %d -> %s" % (row, "PASS" if code == 0 else msg))
    if any(baseline):
        raise SystemExit("baseline must pass before any mutant result means anything")
    print("")
    for name, what, fn in MUTANTS:
        mh = fn(head)
        if mh == head:
            raise SystemExit("%s did not change HEAD - the mutant is vacuous" % name)
        mp = None if name in OLD_LEG_NA else fn(pinned)
        print("  %s  %s" % (name, what))
        for row in (32, 34):
            if mp is None:
                print("     OLD row %d -> n/a       not constructible against %s" % (row, GATE_PIN))
            else:
                oc, om = run_in_shadow(old_predicate(row), mp)
                print(("     OLD row %d -> %-8s  %s" % (row, "ADMITTED" if oc == 0 else
                                                        "REFUSED", "" if oc == 0
                                                        else om[:110])).rstrip())
            nc, nm = new_predicate(row, mh)
            print(("     NEW row %d -> %-8s  %s" % (row, "ADMITTED" if nc == 0 else "REFUSED",
                                                    "" if nc == 0 else nm[:160])).rstrip())
        print("")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "row32"
    {"row32": row32, "row34": row34, "digests": digests, "mutants": mutants}[cmd]()
