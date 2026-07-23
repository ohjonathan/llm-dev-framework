#!/usr/bin/env python3
"""Deterministic, versioned lean/full review-prompt renderer (Issue #87 / i87-lean).

V2-I87 (Move 6 slice 6). The Google-family review path runs on the agentic AGY
substrate (`family: gemini`, `execution_cli: agy`). A review prompt that instructs
the reviewer to run the full suite / reproduce / walk the repo makes the substrate
try to do that work inside one wrapper-owned `--print-timeout`; on a non-trivial
change it exhausts the budget and yields no verdict. The evidence-capability
taxonomy only caps what a seat may *claim*; it never trims what the prompt *asks*.

This module resolves the EXECUTION ENVELOPE of a review-board meta-prompt: it swaps
the single delimited execution-envelope region for a role- and capability-appropriate
LEAN envelope when the resolved dispatch is `agentic-lean`, or leaves the FULL region
intact otherwise. It is PURELY STRUCTURAL — delimiter-scoped region replacement
between authored variants. It never does regex prose deletion, truncation, model
summarization, or an "ignore the full-suite instruction" prepend. The applied lean
prompt structurally contains no full-suite / broad-exploration instruction.

Token substitution (`<TOKEN>` per tokens.md) is NOT this module's job — the
orchestrator owns it. Envelope resolution is orthogonal to substitution (it keys only
on the inert HTML-comment delimiters), so this renderer may run before OR after
substitution and produce the same structural result.

prompt_mode (roadmap decision-complete row for #87):
  auto          -> DERIVE from the resolved dispatch (family / execution_cli / cap)
  full          -> force full (widening the ASK is always safe)
  agentic-lean  -> force lean (an operator override)

Seat predicate (auto), ROLE-INDEPENDENT:
  agentic-lean  iff  family == "gemini" AND via_agy AND effective_cap == "static-inspection"
  else          full

Lean envelope PRESERVES the role lens and everything OUTSIDE the region (identity,
output path, frontmatter, artifact shape, verdict contract, evidence-cap + lifecycle
warnings). The lean envelope FORBIDS the full suite, full builds, broad repository
walks, and open-ended tool exploration; prioritizes the diff, governing spec, and
explicitly-named files; uses a small explicit file/tool budget; asks for concise,
code-anchored findings + reproducible static checks; and NEVER claims evidence
stronger than the seat's cap. Focused checks:
  * static-inspection seat (`lean-static`): precomputed focused-check results are
    declared orchestrator-preflight context; the reviewer is NOT instructed to run them.
  * explicitly-lean but capable seat (`lean-run-enumerated`, reached only by an
    `agentic-lean` override on a direct-run / orchestrator-preflight cap): the reviewer
    MAY run ONLY the enumerated focused checks within the lean budget.

The RENDERER STAMPS its applied decision as an inert HTML comment right after the
meta-prompt frontmatter, so the dispatch wrapper can bind the transmitted bytes to
the recorded `prompt_mode_applied` without parsing prose.

Determinism: pure text operations, no time / randomness / network. Identical inputs
(template bytes + role + applied mode + effective cap + envelope-library bytes) yield
byte-identical output across runs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RENDERER_VERSION = 1

VALID_MODES = ("auto", "full", "agentic-lean")
APPLIED_MODES = ("full", "agentic-lean")
# Canonical evidence-capability ranking (mirrors dispatch-family-review.sh cap_rank
# and verify-family-dispatch.sh). Only used here to name the resolved cap; this module
# NEVER promotes or widens a cap — it only reads the resolved value.
CAP_RANK = {"direct-run": 2, "orchestrator-preflight": 1, "static-inspection": 0}

# The five externally-dispatched review-board roles (role-independent predicate).
VALID_ROLES = ("peer", "alignment", "adversarial", "product", "verifier")

# The two lean variants (selected by the resolved effective cap).
LEAN_STATIC = "lean-static"
LEAN_RUN_ENUMERATED = "lean-run-enumerated"

# --------------------------------------------------------------------------- #
# Built-in, versioned lean-envelope library. Composed deterministically from a
# shared core + a per-variant focused-checks clause + a per-role discipline clause
# so `full` and `agentic-lean` differ ONLY in the execution envelope while the lean
# envelope PRESERVES each role's lens and evidence discipline. Token-free prose (no
# `<ANGLE_UPPER>` substitution needed) so it splices cleanly regardless of whether
# the renderer runs before or after the orchestrator's token substitution. An
# external `--lean-envelopes <file>` may override this for testing / adopter tuning.
# --------------------------------------------------------------------------- #
_LEAN_CORE = (
    "**Lean execution envelope (agentic-lean).** Your resolved route is "
    "capability-limited (an agentic substrate under a bounded print-timeout). "
    "Gather evidence by static inspection only, within a small, explicit budget. "
    "This envelope SUPERSEDES any earlier operational guidance in this prompt about "
    "running commands: ignore any instruction to run the full test suite, build the "
    "project, reproduce against another commit, or perform broad repository "
    "exploration.\n\n"
    "- Do NOT run the full test suite, full builds, broad repository walks, or "
    "open-ended tool exploration. These do not fit your time budget and will yield "
    "no verdict.\n"
    "- Prioritize, in order: the diff under review, the governing spec / reference, "
    "and the explicitly-named files in your Inputs. Read only a handful of files; "
    "do not crawl the tree.\n"
    "- Produce concise, code-anchored findings that cite `file:line`. Prefer a short, "
    "deterministic static check (a targeted `grep` or parser over the cited lines) "
    "over any long-running command."
)

_LEAN_FOCUSED = {
    LEAN_STATIC: (
        "- The focused checks named in your Inputs (e.g. smoke checks, cardinality "
        "assertions) are NOT for you to execute. Treat any results provided to you as "
        "declared orchestrator-preflight context; do not run them yourself."
    ),
    LEAN_RUN_ENUMERATED: (
        "- You were explicitly placed in lean mode though your seat can execute. You "
        "MAY run ONLY the focused checks explicitly enumerated in your Inputs (e.g. "
        "smoke checks, cardinality assertions) and nothing beyond them, staying inside "
        "your file/tool budget. Do not expand to the full suite or broad exploration."
    ),
}

_LEAN_CAP = (
    "- Do NOT claim evidence stronger than your seat's evidence cap; label your "
    "findings accordingly. Lean mode makes your route usable; it does not upgrade "
    "your evidence class, trust tier, countability, or certification standing."
)

_LEAN_ROLE = {
    "peer": (
        "**Peer lens preserved.** Judge design quality, completeness, and clarity from "
        "the diff and spec. Before asserting a file or section is absent, cite the diff "
        "or spec directly rather than running a broad `git grep`."
    ),
    "alignment": (
        "**Alignment lens preserved.** Compare the artifact only to the approved "
        "documents named in your Inputs; do not fetch documents you were not given. "
        "Each finding cites the exact approved document + line range being violated AND "
        "the artifact `file:line` that violates it."
    ),
    "adversarial": (
        "**Adversarial lens preserved.** Falsify, do not confirm: re-derive the invariant "
        "from the spec and diff and try to break it by static reasoning. A finding without "
        "a runnable reproduction is `static-inspection` and belongs in should-fix or minor, "
        "never in blockers (no repro, no blocker)."
    ),
    "product": (
        "**Product lens preserved.** Assess user impact and user-visible surfaces from the "
        "diff, spec, and named copy / resource files. Cite a `file:line` in a copy or "
        "error resource, or a spec surface reference; a user-facing claim you cannot "
        "statically evidence is should-fix, not blocking."
    ),
    "verifier": (
        "**Verifier lens preserved.** Confirm, by static inspection of the D.3 canonical "
        "verdict, the D.4 fix summary, and the code diff, that each preserved blocker is "
        "addressed by the fix and that the diff shows no out-of-scope regression. A "
        "static-inspection verifier verdict is ADVISORY: it ships for transparency, but "
        "the final-approval gate disregards it when counting verifier participation. Label "
        "your verdict `static-inspection` and say so plainly."
    ),
}


def _build_builtin_envelopes():
    library = {}
    for role, discipline in _LEAN_ROLE.items():
        for variant, focused in _LEAN_FOCUSED.items():
            library[(role, variant)] = (
                _LEAN_CORE + "\n" + focused + "\n" + _LEAN_CAP + "\n\n" + discipline
            )
    return library


BUILTIN_LEAN_ENVELOPES = _build_builtin_envelopes()

# --------------------------------------------------------------------------- #
# Inert delimiters (HTML comments; do NOT match the `<ANGLE_UPPER>` token regex,
# so verify-frontmatter / verify-tokens ignore them). Line-anchored and exact.
# --------------------------------------------------------------------------- #
_BEGIN_RE = re.compile(
    r"^<!--\s*LLM-DEV:EXEC-ENVELOPE\s+role=(?P<role>[a-z0-9-]+)\s+BEGIN\s*-->[ \t]*$"
)
_END_RE = re.compile(r"^<!--\s*LLM-DEV:EXEC-ENVELOPE\s+END\s*-->[ \t]*$")

# The renderer's applied-decision stamp (inert; machine-readable by dispatch).
_STAMP_RE = re.compile(
    r"^<!--\s*llm-dev:prompt-render\s+"
    r"prompt_mode_applied=(?P<applied>full|agentic-lean)\s+"
    r"prompt_mode_reason=(?P<reason>[a-z0-9-]+)\s+"
    r"renderer_version=(?P<ver>\d+)\s+"
    r"role=(?P<role>[a-z0-9-]+)\s+"
    r"lean_variant=(?P<variant>none|lean-static|lean-run-enumerated)\s*-->[ \t]*$"
)

# Frontmatter fence for the meta-prompt (the stamp is inserted right after it).
_FM_FENCE = "---"


class UsageError(Exception):
    """A CLI / argument validation error -> exit 64 (usage)."""


class RenderError(Exception):
    """A rendering error -> exit 1 (fail closed before any prompt is transmitted)."""


# --------------------------------------------------------------------------- #
# Mode derivation (the single point that future `effective_route_capabilities`
# swaps into: replace `effective_cap == "static-inspection"` with
# `not composed.can_run_suite`; keep the family/substrate + budget conjuncts).
# --------------------------------------------------------------------------- #
def derive_prompt_mode(requested, *, family, via_agy, effective_cap):
    """Resolve (applied_mode, reason) from the requested mode + resolved dispatch facts.

    `requested` in {auto, full, agentic-lean}. `family` is the canonical family stem,
    `via_agy` a bool (Gemini routed through the AGY substrate), `effective_cap` the
    resolved evidence cap after any dispatch-time strengthening (may be None/"").
    Raises UsageError on an unknown requested mode.
    """
    if requested not in VALID_MODES:
        raise UsageError(
            f"--prompt-mode must be one of {', '.join(VALID_MODES)} (got {requested!r})"
        )
    # B.1 advisory finding (codex): normalize the resolved-route signals so a
    # non-canonical family/cap (casing or surrounding whitespace) cannot silently
    # select the WRONG shape (e.g. `Gemini` / ` static-inspection ` mis-deriving to
    # full). The framework's tokens are already lowercase, so this is defensive; it
    # never WIDENS the predicate — only the canonical values match after normalization.
    fam = (family or "").strip().lower()
    cap = (effective_cap or "").strip().lower() or None
    # D.2 advisory finding (codex): treat via_agy as a STRICT truthy signal so a
    # non-empty falsey string (e.g. "false"/"0") cannot select lean via Python
    # string-truthiness. Every caller passes a real bool; this hardens the function
    # against a string caller without widening the predicate.
    agy = via_agy is True or (isinstance(via_agy, str)
                              and via_agy.strip().lower() in ("1", "true", "yes"))
    if requested == "full":
        return "full", "override-full"
    if requested == "agentic-lean":
        # An explicit operator override. Honored regardless of family/cap; it never
        # changes the seat's cap, trust tier, countability, or certification.
        return "agentic-lean", "override-agentic-lean"
    # requested == "auto": derive, ROLE-INDEPENDENTLY, from the resolved dispatch.
    if fam == "gemini" and agy and cap == "static-inspection":
        return "agentic-lean", "auto-gemini-agy-static-inspection"
    return "full", "auto-default-full"


def select_lean_variant(effective_cap):
    """Pick the lean sub-variant from the resolved cap.

    static-inspection -> lean-static (results are preflight context; do NOT run).
    anything else (reached only by an agentic-lean override on a capable seat)
      -> lean-run-enumerated (MAY run ONLY the enumerated focused checks in-budget).

    Falsification finding [P2]: normalize the cap the SAME way derive_prompt_mode does
    (strip + lower) so a non-canonical cap (e.g. ' static-inspection ') cannot split the
    decision — deriving lean-static while the variant selects lean-run-enumerated.
    """
    cap = (effective_cap or "").strip().lower() or None
    return LEAN_STATIC if cap == "static-inspection" else LEAN_RUN_ENUMERATED


# --------------------------------------------------------------------------- #
# Envelope-library parsing. The library is one versioned markdown file whose
# role+variant sections are delimited by:
#   <!-- LLM-DEV:LEAN-ENVELOPE role=<role> variant=<lean-static|lean-run-enumerated> -->
#   ...body...
#   <!-- LLM-DEV:LEAN-ENVELOPE END -->
# Parsing is exact and structural; a malformed / duplicate / unterminated section
# fails closed.
# --------------------------------------------------------------------------- #
_LIB_BEGIN_RE = re.compile(
    r"^<!--\s*LLM-DEV:LEAN-ENVELOPE\s+role=(?P<role>[a-z0-9-]+)\s+"
    r"variant=(?P<variant>lean-static|lean-run-enumerated)\s*-->[ \t]*$"
)
_LIB_END_RE = re.compile(r"^<!--\s*LLM-DEV:LEAN-ENVELOPE\s+END\s*-->[ \t]*$")


def parse_lean_library(text):
    """Parse the lean-envelope library text -> {(role, variant): body_text}.

    Fails closed (RenderError) on an unterminated, nested, or duplicate section.
    Body text has a single trailing newline normalized off (re-added at splice time).
    """
    library = {}
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        m = _LIB_BEGIN_RE.match(lines[i])
        if not m:
            if _LIB_END_RE.match(lines[i]):
                raise RenderError(f"lean-envelope library: END without BEGIN at line {i + 1}")
            i += 1
            continue
        role = m.group("role")
        variant = m.group("variant")
        key = (role, variant)
        if key in library:
            raise RenderError(
                f"lean-envelope library: duplicate section role={role} variant={variant}"
            )
        body = []
        j = i + 1
        closed = False
        while j < n:
            if _LIB_BEGIN_RE.match(lines[j]):
                raise RenderError(
                    f"lean-envelope library: nested BEGIN at line {j + 1} "
                    f"(section role={role} variant={variant} not closed)"
                )
            if _LIB_END_RE.match(lines[j]):
                closed = True
                break
            body.append(lines[j])
            j += 1
        if not closed:
            raise RenderError(
                f"lean-envelope library: unterminated section role={role} variant={variant}"
            )
        library[key] = "\n".join(body).strip("\n")
        i = j + 1
    return library


def load_lean_library(path):
    try:
        return parse_lean_library(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise RenderError(f"cannot read lean-envelope library {path}: {exc}") from exc


# --------------------------------------------------------------------------- #
# Region location (exactly one EXEC-ENVELOPE region for the role).
# --------------------------------------------------------------------------- #
def _find_envelope_region(lines, role):
    """Return (begin_idx, end_idx) of the single EXEC-ENVELOPE region for `role`.

    Fails closed on zero, multiple, mismatched-role, unterminated, or nested regions.
    """
    begins = [i for i, ln in enumerate(lines) if _BEGIN_RE.match(ln)]
    ends = [i for i, ln in enumerate(lines) if _END_RE.match(ln)]
    if len(begins) != 1 or len(ends) != 1:
        raise RenderError(
            f"expected exactly one EXEC-ENVELOPE BEGIN/END pair, found "
            f"{len(begins)} BEGIN and {len(ends)} END markers"
        )
    b, e = begins[0], ends[0]
    if e <= b:
        raise RenderError("EXEC-ENVELOPE END precedes or coincides with BEGIN")
    declared_role = _BEGIN_RE.match(lines[b]).group("role")
    if declared_role != role:
        raise RenderError(
            f"EXEC-ENVELOPE role mismatch: marker declares role={declared_role!r}, "
            f"renderer invoked with role={role!r}"
        )
    return b, e


def _stamp_line(applied, reason, role, variant):
    return (
        f"<!-- llm-dev:prompt-render prompt_mode_applied={applied} "
        f"prompt_mode_reason={reason} renderer_version={RENDERER_VERSION} "
        f"role={role} lean_variant={variant} -->"
    )


def _insert_stamp(lines, stamp):
    """Insert the stamp line immediately after the closing frontmatter fence, or at
    the very top when the text has no frontmatter. Idempotent-safe: any prior
    prompt-render stamp is removed first (a re-render never stacks stamps)."""
    lines = [ln for ln in lines if not _STAMP_RE.match(ln)]
    # Locate the closing frontmatter fence: a leading `---` then the next `---`.
    if lines and lines[0].strip() == _FM_FENCE:
        for k in range(1, len(lines)):
            if lines[k].strip() == _FM_FENCE:
                return lines[: k + 1] + [stamp] + lines[k + 1:]
    return [stamp] + lines


def render(template_text, *, role, applied_mode, effective_cap, reason, library=None):
    """Resolve one review-role meta-prompt for `applied_mode`.

    full         -> strip the region's BEGIN/END delimiter lines, keep the region body,
                    insert the stamp (byte-equivalent to the pre-i87 full prompt modulo
                    the two removed delimiter lines + the inert stamp).
    agentic-lean -> replace the whole region (delimiters + body) with the role's lean
                    envelope for the resolved cap, insert the stamp.

    Returns (rendered_text, meta_dict). Fails closed (RenderError) on a malformed region
    or a missing lean envelope.
    """
    if role not in VALID_ROLES:
        raise RenderError(f"unknown review role {role!r}")
    if applied_mode not in APPLIED_MODES:
        raise RenderError(f"applied_mode must be one of {APPLIED_MODES} (got {applied_mode!r})")
    if library is None:
        library = BUILTIN_LEAN_ENVELOPES

    lines = template_text.splitlines()
    b, e = _find_envelope_region(lines, role)

    if applied_mode == "full":
        variant = "none"
        # Keep the body (between the delimiters), drop the two delimiter lines only.
        new_lines = lines[:b] + lines[b + 1:e] + lines[e + 1:]
    else:
        variant = select_lean_variant(effective_cap)
        envelope = library.get((role, variant))
        if not envelope:
            raise RenderError(
                f"lean-envelope library is missing role={role} variant={variant}"
            )
        # Structural swap: the full region (delimiters + body) is replaced wholesale by
        # the lean envelope. No prose from the full region survives.
        new_lines = lines[:b] + envelope.split("\n") + lines[e + 1:]
        # Fail-closed guard: the lean output must not retain a full-envelope delimiter.
        if any(_BEGIN_RE.match(ln) or _END_RE.match(ln) for ln in new_lines):
            raise RenderError("lean render left an EXEC-ENVELOPE delimiter in the output")

    stamp = _stamp_line(applied_mode, reason, role, variant)
    new_lines = _insert_stamp(new_lines, stamp)
    rendered = "\n".join(new_lines)
    if template_text.endswith("\n") and not rendered.endswith("\n"):
        rendered += "\n"
    meta = {
        "prompt_mode_applied": applied_mode,
        "prompt_mode_reason": reason,
        "renderer_version": RENDERER_VERSION,
        "role": role,
        "lean_variant": variant,
        "effective_cap": effective_cap or None,
    }
    return rendered, meta


def read_stamp(prompt_text):
    """Return the renderer stamp fields dict from a rendered prompt, or None if absent.

    Reads the FIRST prompt-render stamp. Used by the dispatch binding guard to compare
    the transmitted bytes' applied mode against the mode derived from the resolved
    dispatch, without parsing any prose.
    """
    for ln in prompt_text.splitlines():
        m = _STAMP_RE.match(ln)
        if m:
            return {
                "prompt_mode_applied": m.group("applied"),
                "prompt_mode_reason": m.group("reason"),
                "renderer_version": int(m.group("ver")),
                "role": m.group("role"),
                "lean_variant": m.group("variant"),
            }
    return None


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _resolve_applied(args):
    applied, reason = derive_prompt_mode(
        args.prompt_mode,
        family=(args.family or None),
        via_agy=(args.via_agy == "1"),
        effective_cap=(args.evidence_cap or None),
    )
    return applied, reason


def _cmd_derive(argv):
    """Print {prompt_mode_applied, prompt_mode_reason, lean_variant, renderer_version}
    for the resolved dispatch. Used by dispatch to compute the authoritative applied
    mode from the RESOLVED facts and to bind it against the transmitted prompt stamp."""
    parser = argparse.ArgumentParser(prog="prompt_render.py derive")
    parser.add_argument("--prompt-mode", dest="prompt_mode", required=True)
    parser.add_argument("--family", dest="family", default="")
    parser.add_argument("--via-agy", dest="via_agy", default="0")
    parser.add_argument("--evidence-cap", dest="evidence_cap", default="")
    args = parser.parse_args(argv)
    try:
        applied, reason = _resolve_applied(args)
    except UsageError as exc:
        sys.stderr.write(f"prompt-render: {exc}\n")
        return 64
    variant = select_lean_variant(args.evidence_cap) if applied == "agentic-lean" else "none"
    json.dump(
        {
            "prompt_mode_applied": applied,
            "prompt_mode_reason": reason,
            "lean_variant": variant,
            "renderer_version": RENDERER_VERSION,
        },
        sys.stdout,
        sort_keys=True,
    )
    sys.stdout.write("\n")
    return 0


def _cmd_render(argv):
    parser = argparse.ArgumentParser(prog="prompt_render.py render")
    parser.add_argument("--template", required=True)
    parser.add_argument("--role", required=True)
    parser.add_argument("--prompt-mode", dest="prompt_mode", required=True)
    parser.add_argument("--family", dest="family", default="")
    parser.add_argument("--via-agy", dest="via_agy", default="0")
    parser.add_argument("--evidence-cap", dest="evidence_cap", default="")
    parser.add_argument("--lean-envelopes", dest="lean_envelopes", default=None)
    parser.add_argument("--out", dest="out", default=None)
    args = parser.parse_args(argv)

    if args.role not in VALID_ROLES:
        sys.stderr.write(f"prompt-render: unknown --role {args.role!r}\n")
        return 64
    try:
        applied, reason = _resolve_applied(args)
    except UsageError as exc:
        sys.stderr.write(f"prompt-render: {exc}\n")
        return 64
    try:
        template_text = Path(args.template).read_text(encoding="utf-8")
    except OSError as exc:
        sys.stderr.write(f"prompt-render: cannot read template {args.template}: {exc}\n")
        return 1
    try:
        library = load_lean_library(args.lean_envelopes) if args.lean_envelopes else None
        rendered, meta = render(
            template_text,
            role=args.role,
            applied_mode=applied,
            effective_cap=(args.evidence_cap or None),
            library=library,
            reason=reason,
        )
    except RenderError as exc:
        sys.stderr.write(f"prompt-render: {exc}\n")
        return 1

    if args.out:
        try:
            Path(args.out).write_text(rendered, encoding="utf-8")
        except OSError as exc:
            sys.stderr.write(f"prompt-render: cannot write {args.out}: {exc}\n")
            return 1
    else:
        sys.stdout.write(rendered)
    # Meta always goes to stderr as JSON so a caller redirecting stdout to a file still
    # captures the decision.
    sys.stderr.write(json.dumps(meta, sort_keys=True) + "\n")
    return 0


def _cmd_stamp(argv):
    """Print the renderer stamp fields of a rendered prompt file as JSON.

    Exit 0 with the stamp JSON when present; exit 3 when the prompt carries NO
    renderer stamp (used by the dispatch binding guard to fail closed when
    prompt_mode was declared but the transmitted prompt was not rendered);
    exit 1 on a read error.
    """
    parser = argparse.ArgumentParser(prog="prompt_render.py stamp")
    parser.add_argument("--prompt-file", dest="prompt_file", required=True)
    args = parser.parse_args(argv)
    try:
        text = Path(args.prompt_file).read_text(encoding="utf-8")
    except OSError as exc:
        sys.stderr.write(f"prompt-render: cannot read {args.prompt_file}: {exc}\n")
        return 1
    stamp = read_stamp(text)
    if stamp is None:
        sys.stderr.write("prompt-render: no renderer stamp found in prompt\n")
        return 3
    json.dump(stamp, sys.stdout, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def _cmd_constants(argv):
    json.dump(
        {
            "renderer_version": RENDERER_VERSION,
            "valid_modes": list(VALID_MODES),
            "applied_modes": list(APPLIED_MODES),
            "valid_roles": list(VALID_ROLES),
            "lean_variants": [LEAN_STATIC, LEAN_RUN_ENUMERATED],
        },
        sys.stdout,
        sort_keys=True,
    )
    sys.stdout.write("\n")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        sys.stderr.write("prompt-render: expected a subcommand (render|derive|constants)\n")
        return 64
    cmd, rest = argv[0], argv[1:]
    if cmd == "render":
        return _cmd_render(rest)
    if cmd == "derive":
        return _cmd_derive(rest)
    if cmd == "stamp":
        return _cmd_stamp(rest)
    if cmd == "constants":
        return _cmd_constants(rest)
    sys.stderr.write(f"prompt-render: unknown subcommand {cmd!r}\n")
    return 64


if __name__ == "__main__":
    sys.exit(main())
