#!/usr/bin/env python3
"""i87-lean (issue #87): substrate-aware prompt-mode renderer + dispatch-binding fixture.

Deterministic and network-free. Drives the REAL production entry points:

  * scripts/_lib/prompt_render.py     — derive_prompt_mode / render / read_stamp
    (the full derive matrix across the five review roles, structural full/lean
    swap, the `derive` CLI seam the wrapper calls, determinism, fail-closed);
  * scripts/dispatch-family-review.sh — real dispatch producer path with a
    synthetic first-party `claude` CLI, exercising: legacy no-op (intent omits
    prompt_mode), auto/full/agentic-lean recording on the dispatch-RESULT row,
    prompt_sha256 binding of the transmitted rendered bytes, malformed mode →
    exit 64 BEFORE provider execution, and the stamp binding guard (unrendered
    prompt → exit 1; stamp/derivation mismatch → exit 1).

Complete matrix (maintainer ruling): every role under a matching Gemini/AGY
static-inspection dispatch resolves agentic-lean; changing only family, connector
(AGY substrate), or cap resolves full; explicit overrides win; the lean prompt
carries NO run-the-suite directive; focused checks are preflight-context for a
static-inspection seat and run-only-enumerated for an explicitly-lean capable seat.

Non-vacuity: production-mutation controls copy the REAL prompt_render.py, apply a
one-line mutation (asserting the anchor exists first — guards production drift),
and prove the fixture's own PASS assertions FLIP to FAIL on the mutant (derivation
neutered to always-full; envelope swap neutered to a no-op).

Exit convention for scripts/verify-all.sh: 0 = pass, 2 = honest skip
(python3/pyyaml unavailable), any other = failure.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
except ImportError:
    print("i87-lean-fixture: SKIP (pyyaml missing)")
    sys.exit(2)

from _fixture_lib import bundle_root  # noqa: E402

ROOT = bundle_root(__file__)
LIB = ROOT / "scripts" / "_lib"
DISPATCH = ROOT / "scripts" / "dispatch-family-review.sh"
# V2-I228 (#228), D.2 board correction: a review dispatch MUST name the
# manifest governing its review-cycle budget. Post-board P1-A: that manifest
# must also be IDENTITY-BOUND — its `id` must equal this dispatch's
# deliverable_id — so this names the per-deliverable manifest under
# examples/cb-gate-manifests/ rather than a manifest shared across fixtures.
CB_GATE_MANIFEST = ROOT / "examples" / "cb-gate-manifests" / "i87lean.yaml"
PR_SRC = LIB / "prompt_render.py"
TEMPLATES = ROOT / "templates"

sys.path.insert(0, str(LIB))
import prompt_render as pr  # noqa: E402

FAILURES: list[str] = []


def ck(cond, label):
    print(("  PASS " if cond else "  FAIL ") + label)
    if not cond:
        FAILURES.append(label)
    return bool(cond)


_MUTANT_SEQ = [0]


def load_mutant(workdir, mutations):
    src = PR_SRC.read_text(encoding="utf-8")
    for old, new in mutations:
        if old not in src:
            raise AssertionError(f"production drift? mutation anchor absent: {old!r}")
        src = src.replace(old, new, 1)
    _MUTANT_SEQ[0] += 1
    modname = f"prompt_render_mutant_{_MUTANT_SEQ[0]}"
    mpath = Path(workdir) / f"{modname}.py"
    mpath.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(modname, mpath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ROLE_TEMPLATES = {
    "peer": "03-review-board-peer.md",
    "alignment": "04-review-board-alignment.md",
    "adversarial": "05-review-board-adversarial.md",
    "product": "19-review-board-product.md",
    "verifier": "15-verifier.md",
}

# Run-the-suite / broad-exploration DIRECTIVES that live inside each role's fenced
# execution-envelope region and therefore MUST be absent from the lean rendering.
RUN_DIRECTIVES = {
    "peer": ["git branch --show-current", "git grep -nE"],
    "alignment": ["Every finding carries an evidence label. An alignment blocker"],
    "adversarial": ["git branch --show-current", "git grep -nE"],
    "product": ["git branch --show-current"],
    "verifier": [
        "git show <pre-sha>",
        "pytest <test-file> -xvs --cache-clear",
        "Reproduce the original failure against the pre-fix",
    ],
}

LEAN_HDR = "Lean execution envelope (agentic-lean)"
SUPERSEDE = "This envelope SUPERSEDES any earlier operational guidance"
ROLE_DISCIPLINE = {
    "peer": "Peer lens preserved",
    "alignment": "Alignment lens preserved",
    "adversarial": "Adversarial lens preserved",
    "product": "Product lens preserved",
    "verifier": "Verifier lens preserved",
}
FOCUSED_STATIC = "declared orchestrator-preflight context; do not run them yourself"
FOCUSED_RUN = "MAY run ONLY the focused checks explicitly enumerated in your Inputs"


def resolve_and_render(role, template_text, requested, family, via_agy, cap):
    applied, reason = pr.derive_prompt_mode(
        requested, family=family, via_agy=via_agy, effective_cap=cap
    )
    rendered, meta = pr.render(
        template_text, role=role, applied_mode=applied, effective_cap=cap, reason=reason
    )
    return rendered, meta, applied, reason


# --------------------------------------------------------------------------- #
# Section A — renderer module: derive matrix, structural swap, determinism,
# fail-closed, and the `derive` CLI seam the wrapper invokes.
# --------------------------------------------------------------------------- #
def section_module():
    print("--- [module] derive matrix (role-independent predicate) ---")
    # (family, via_agy, cap, requested) -> (applied, reason)
    D = pr.derive_prompt_mode
    ck(D("auto", family="gemini", via_agy=True, effective_cap="static-inspection")
       == ("agentic-lean", "auto-gemini-agy-static-inspection"),
       "[A-derive] auto + gemini + AGY + static-inspection -> agentic-lean")
    ck(D("auto", family="gemini", via_agy=True, effective_cap="direct-run")
       == ("full", "auto-default-full"),
       "[A-derive] auto + gemini + AGY + direct-run -> full (cap change flips)")
    ck(D("auto", family="gemini", via_agy=False, effective_cap="static-inspection")
       == ("full", "auto-default-full"),
       "[A-derive] auto + gemini + NON-AGY + static-inspection -> full (connector change flips)")
    ck(D("auto", family="codex", via_agy=False, effective_cap="static-inspection")
       == ("full", "auto-default-full"),
       "[A-derive] auto + codex -> full (family change flips)")
    ck(D("auto", family="gemini", via_agy=True, effective_cap=None)
       == ("full", "auto-default-full"),
       "[A-derive] auto + gemini + AGY + absent cap -> full (safe default)")
    ck(D("full", family="gemini", via_agy=True, effective_cap="static-inspection")
       == ("full", "override-full"),
       "[A-derive] override full wins over would-be-lean")
    ck(D("agentic-lean", family="gemini", via_agy=True, effective_cap="static-inspection")
       == ("agentic-lean", "override-agentic-lean"),
       "[A-derive] override agentic-lean (static seat)")
    ck(D("agentic-lean", family="codex", via_agy=False, effective_cap="direct-run")
       == ("agentic-lean", "override-agentic-lean"),
       "[A-derive] override agentic-lean wins on a capable seat")
    try:
        D("banana", family="gemini", via_agy=True, effective_cap="static-inspection")
        ck(False, "[A-derive] malformed mode raises UsageError")
    except pr.UsageError:
        ck(True, "[A-derive] malformed mode raises UsageError")
    # B.1 advisory finding (codex): non-canonical family/cap (casing / surrounding
    # whitespace) must NOT silently mis-derive to full — normalization still selects lean.
    ck(D("auto", family="Gemini", via_agy=True, effective_cap=" static-inspection ")
       == ("agentic-lean", "auto-gemini-agy-static-inspection"),
       "[A-derive] B.1-fix: non-canonical family/cap (casing+whitespace) still derives lean")
    # D.2 advisory finding (codex): via_agy must be a STRICT truthy signal — a falsey
    # string must NOT select lean via Python string-truthiness; a "1"/"true" string does.
    ck(D("auto", family="gemini", via_agy="false", effective_cap="static-inspection")
       == ("full", "auto-default-full"),
       "[A-derive] D.2-fix: truthy STRING via_agy ('false') does NOT select lean")
    ck(D("auto", family="gemini", via_agy="1", effective_cap="static-inspection")
       == ("agentic-lean", "auto-gemini-agy-static-inspection"),
       "[A-derive] D.2-fix: string via_agy '1' selects lean (strict truthy)")

    ck(pr.select_lean_variant("static-inspection") == "lean-static"
       and pr.select_lean_variant("direct-run") == "lean-run-enumerated"
       and pr.select_lean_variant(None) == "lean-run-enumerated",
       "[A-variant] lean-static for static-inspection; lean-run-enumerated otherwise")
    # P2 (falsification): a non-canonical cap must select — and RENDER + STAMP — lean-static,
    # not split (derive lean-static while the variant/prompt says lean-run-enumerated "MAY run").
    ck(pr.select_lean_variant(" static-inspection ") == "lean-static"
       and pr.select_lean_variant("Static-Inspection") == "lean-static",
       "[A-variant] P2-fix: non-canonical cap (casing/whitespace) normalizes to lean-static")
    _p2_txt, _p2_meta = pr.render(
        (TEMPLATES / ROLE_TEMPLATES["verifier"]).read_text(encoding="utf-8"),
        role="verifier", applied_mode="agentic-lean",
        effective_cap=" static-inspection ", reason="auto-gemini-agy-static-inspection")
    ck(pr.read_stamp(_p2_txt)["lean_variant"] == "lean-static"
       and _p2_meta["lean_variant"] == "lean-static"
       and FOCUSED_STATIC in _p2_txt and FOCUSED_RUN not in _p2_txt,
       "[A-lean:verifier] P2-fix: non-canonical cap RENDERS lean-static (preflight, not run-enumerated)")

    print("--- [module] structural full/lean swap for every review role ---")
    for role, fname in ROLE_TEMPLATES.items():
        template_text = (TEMPLATES / fname).read_text(encoding="utf-8")

        # FULL (auto on a capable non-gemini seat): byte-equivalent to the template
        # minus the two delimiter lines, plus the inert stamp; no lean content.
        full_txt, _m, applied_f, _r = resolve_and_render(
            role, template_text, "auto", "codex", False, "direct-run")
        stamp_f = pr.read_stamp(full_txt)
        ck(applied_f == "full" and stamp_f and stamp_f["prompt_mode_applied"] == "full"
           and stamp_f["role"] == role and stamp_f["lean_variant"] == "none",
           f"[A-full:{role}] resolves full + stamp(full, variant=none)")
        ck("EXEC-ENVELOPE" not in full_txt, f"[A-full:{role}] delimiters stripped")
        ck(LEAN_HDR not in full_txt, f"[A-full:{role}] no lean envelope in full")
        expect_full = "\n".join(
            ln for ln in template_text.splitlines() if "EXEC-ENVELOPE" not in ln)
        got_full = "\n".join(
            ln for ln in full_txt.splitlines() if "llm-dev:prompt-render" not in ln)
        ck(got_full == expect_full,
           f"[A-full:{role}] full == template minus delimiters (modulo stamp)")
        for d in RUN_DIRECTIVES[role]:
            ck(d in full_txt, f"[A-full:{role}] run-directive present in full: {d!r}")

        # LEAN-STATIC (auto on gemini/AGY/static-inspection — the headline #87 case).
        lean_txt, _m2, applied_l, reason_l = resolve_and_render(
            role, template_text, "auto", "gemini", True, "static-inspection")
        stamp_l = pr.read_stamp(lean_txt)
        ck(applied_l == "agentic-lean" and reason_l == "auto-gemini-agy-static-inspection"
           and stamp_l and stamp_l["prompt_mode_applied"] == "agentic-lean"
           and stamp_l["lean_variant"] == "lean-static",
           f"[A-lean:{role}] auto gemini/AGY/static -> agentic-lean (lean-static)")
        ck("EXEC-ENVELOPE" not in lean_txt, f"[A-lean:{role}] delimiters stripped")
        ck(LEAN_HDR in lean_txt and SUPERSEDE in lean_txt
           and ROLE_DISCIPLINE[role] in lean_txt,
           f"[A-lean:{role}] lean envelope + superseding clause + role lens preserved")
        for d in RUN_DIRECTIVES[role]:
            ck(d not in lean_txt,
               f"[A-lean:{role}] NO run-the-suite directive in lean: {d!r}")
        ck(FOCUSED_STATIC in lean_txt and FOCUSED_RUN not in lean_txt,
           f"[A-lean:{role}] focused checks are preflight-context (not run) for static seat")
        # everything OUTSIDE the region is preserved (output contract survives).
        ck("<ARTIFACT_OUTPUT_PATHS>" in lean_txt,
           f"[A-lean:{role}] output-path contract preserved in lean")

        # LEAN-RUN-ENUMERATED (agentic-lean override on a capable seat).
        cap_txt, _m3, applied_c, reason_c = resolve_and_render(
            role, template_text, "agentic-lean", "codex", False, "direct-run")
        ck(applied_c == "agentic-lean" and reason_c == "override-agentic-lean"
           and pr.read_stamp(cap_txt)["lean_variant"] == "lean-run-enumerated",
           f"[A-lean:{role}] override on capable seat -> lean-run-enumerated")
        ck(FOCUSED_RUN in cap_txt and FOCUSED_STATIC not in cap_txt,
           f"[A-lean:{role}] capable-seat lean may run ONLY enumerated focused checks")

        # Determinism: identical inputs -> identical bytes.
        lean_txt2, _m4, _a4, _r4 = resolve_and_render(
            role, template_text, "auto", "gemini", True, "static-inspection")
        ck(lean_txt == lean_txt2, f"[A-det:{role}] lean render is deterministic")

    print("--- [module] fail-closed on malformed / missing / duplicate regions ---")
    good = (TEMPLATES / ROLE_TEMPLATES["verifier"]).read_text(encoding="utf-8")
    # Missing region.
    no_region = "\n".join(ln for ln in good.splitlines() if "EXEC-ENVELOPE" not in ln)
    try:
        pr.render(no_region, role="verifier", applied_mode="agentic-lean",
                  effective_cap="static-inspection", reason="override-agentic-lean")
        ck(False, "[A-failclosed] missing EXEC-ENVELOPE region raises")
    except pr.RenderError:
        ck(True, "[A-failclosed] missing EXEC-ENVELOPE region raises")
    # Two regions (duplicate) -> refuse.
    two = good + "\n<!-- LLM-DEV:EXEC-ENVELOPE role=verifier BEGIN -->\nx\n<!-- LLM-DEV:EXEC-ENVELOPE END -->\n"
    try:
        pr.render(two, role="verifier", applied_mode="full",
                  effective_cap=None, reason="auto-default-full")
        ck(False, "[A-failclosed] duplicate EXEC-ENVELOPE region raises")
    except pr.RenderError:
        ck(True, "[A-failclosed] duplicate EXEC-ENVELOPE region raises")
    # Role mismatch on the marker.
    try:
        pr.render(good, role="peer", applied_mode="full",
                  effective_cap=None, reason="auto-default-full")
        ck(False, "[A-failclosed] role/marker mismatch raises")
    except pr.RenderError:
        ck(True, "[A-failclosed] role/marker mismatch raises")

    print("--- [module] `derive` CLI seam (exactly what the wrapper invokes) ---")
    proc = subprocess.run(
        [sys.executable, str(PR_SRC), "derive", "--prompt-mode", "auto",
         "--family", "gemini", "--via-agy", "1", "--evidence-cap", "static-inspection"],
        capture_output=True, text=True)
    ok = proc.returncode == 0 and json.loads(proc.stdout)["prompt_mode_applied"] == "agentic-lean"
    ck(ok, "[A-cli] derive CLI: gemini/AGY/static -> agentic-lean")
    bad = subprocess.run(
        [sys.executable, str(PR_SRC), "derive", "--prompt-mode", "banana",
         "--family", "gemini", "--via-agy", "1", "--evidence-cap", "static-inspection"],
        capture_output=True, text=True)
    ck(bad.returncode == 64, "[A-cli] derive CLI: malformed mode -> exit 64")


# --------------------------------------------------------------------------- #
# Section B — real dispatch producer path (synthetic claude CLI, temp repo).
# --------------------------------------------------------------------------- #
DELIVERABLE_ID = "i87lean"
DISPATCH_ID = "i87lean-B.1-peer"
ARTIFACT_REL = "review-board/artifacts/i87lean-B.1-peer.md"

CLAUDE_STUB = """#!/usr/bin/env bash
case "${1:-}" in
  --version) echo "claude fake 1.0"; exit 0 ;;
  --help) echo "'opus'"; echo "'sonnet'"; exit 0 ;;
esac
cat > "$FIXTURE_ARTIFACT_ABS" <<'ART'
---
phase: B.1
role: peer
family: claude
deliverable_id: i87lean
status: completed
evidence_labels_used:
  - static-inspection
---

# i87-lean fixture verdict

## Verdict

Approve
ART
exit 0
"""


_OMIT = object()  # sentinel: OMIT the prompt_mode key (distinct from a present None/false/0)


def _intent_yaml(prompt_mode, evidence_cap):
    d = {
        "manifest_version": "1.13.0",
        "authoring_session_family": "codex",
        "meta_orchestrator_family": "codex",
        "deliverable_author_family": "codex",
        "artifact_root": "review-board",
        "deliverable_id": DELIVERABLE_ID,
        "lifecycle_receipt_inventory_path": "review-board/receipts.yaml",
        "dispatches": [{
            "dispatch_id": DISPATCH_ID,
            "family": "claude",
            "role": "peer",
            "review_mode": "phase-b-spec-review",
            "expected_provider": "claude",
            "expected_cli": "claude",
            "expected_model": "auto",
            "expected_artifact": ARTIFACT_REL,
            "prompt_path": "review-board/.prompts/p.md",
            "evidence_cap": evidence_cap,
            "dispatch_method": "external-cli",
            "status": "pending",
        }],
    }
    if prompt_mode is not _OMIT:
        d["dispatches"][0]["prompt_mode"] = prompt_mode
    return yaml.safe_dump(d, sort_keys=False)


def _build_repo(repo: Path, prompt_bytes: bytes, prompt_mode, evidence_cap):
    (repo / "review-board" / ".prompts").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / "artifacts").mkdir(parents=True, exist_ok=True)
    (repo / "bin").mkdir(parents=True, exist_ok=True)
    (repo / "review-board" / ".prompts" / "p.md").write_bytes(prompt_bytes)
    stub = repo / "bin" / "claude"
    stub.write_text(CLAUDE_STUB, encoding="utf-8")
    stub.chmod(0o755)
    (repo / "review-board" / "i87lean-dispatch-intent.yaml").write_text(
        _intent_yaml(prompt_mode, evidence_cap), encoding="utf-8")


def _run_dispatch(repo: Path):
    artifact_abs = repo / ARTIFACT_REL
    env = {**os.environ, "FIXTURE_ARTIFACT_ABS": str(artifact_abs)}
    cmd = [
        "bash", str(DISPATCH),
        "--family", "claude", "--lens", "peer", "--phase", "B.1", "--round", "1",
        "--template-id", "03-review-board-peer", "--template-version", "1.0.0",
        "--prompt-file", str(repo / "review-board" / ".prompts" / "p.md"),
        "--model", "auto",
        "--dispatch-id", DISPATCH_ID,
        "--artifact-path", ARTIFACT_REL,
        "--intent-file", str(repo / "review-board" / "i87lean-dispatch-intent.yaml"),
        "--result-file", str(repo / "review-board" / "i87lean-dispatch-result.yaml"),
        "--artifact-root", "review-board", "--adopter-root", str(repo),
        "--circuit-breaker-manifest", str(CB_GATE_MANIFEST),
        "--cli-binary", str(repo / "bin" / "claude"), "--test-mode",
    ]
    return subprocess.run(cmd, cwd=str(repo), env=env, capture_output=True, text=True, check=False)


def _result_row(repo: Path):
    p = repo / "review-board" / "i87lean-dispatch-result.yaml"
    if not p.is_file():
        return None
    doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    rows = [r for r in (doc.get("results") or []) if r.get("dispatch_id") == DISPATCH_ID]
    return rows[-1] if rows else None


def _rendered(role_template, applied, cap, reason):
    text = (TEMPLATES / role_template).read_text(encoding="utf-8")
    rendered, _m = pr.render(text, role="peer", applied_mode=applied,
                             effective_cap=cap, reason=reason)
    return rendered.encode("utf-8")


def section_dispatch(work: Path):
    peer_tpl = ROLE_TEMPLATES["peer"]

    print("--- [dispatch] legacy: intent omits prompt_mode -> no prompt_mode fields ---")
    r = work / "legacy"
    _build_repo(r, b"Review please.\n", prompt_mode=_OMIT, evidence_cap="static-inspection")
    proc = _run_dispatch(r)
    row = _result_row(r)
    ck(proc.returncode == 0 and row is not None, "[B-legacy] dispatch completes")
    ck(row is not None and "prompt_mode_applied" not in row and "prompt_mode" not in row,
       "[B-legacy] result row carries NO prompt_mode fields (byte-compatible)")

    print("--- [dispatch] P1-fix: a PRESENT falsey/non-string prompt_mode -> exit 64 (not silently legacy) ---")
    for badval in (False, 0, None, "banana", ""):
        r = work / f"present-bad-{str(badval)!r}".replace("/", "_").replace(" ", "")
        _build_repo(r, b"Review please.\n", prompt_mode=badval, evidence_cap="direct-run")
        proc = _run_dispatch(r)
        ck(proc.returncode == 64 and _result_row(r) is None,
           f"[B-P1b] present prompt_mode={badval!r} -> exit 64 before provider execution (no result row)")

    print("--- [dispatch] P1-fix: stale render (variant mismatch after cap tightened) -> exit 1 ---")
    r = work / "stale"
    # Render agentic-lean for a DIRECT-RUN seat -> stamp lean_variant=lean-run-enumerated
    # ('MAY run ONLY ...'); dispatch with prompt_mode=agentic-lean but evidence_cap tightened
    # to static-inspection WITHOUT re-rendering -> derived variant=lean-static != stamped
    # lean-run-enumerated -> the full-shape bind fails closed before provider execution.
    body = _rendered(peer_tpl, "agentic-lean", "direct-run", "override-agentic-lean")
    _build_repo(r, body, prompt_mode="agentic-lean", evidence_cap="static-inspection")
    proc = _run_dispatch(r)
    ck(proc.returncode == 1,
       "[B-P1a] stale render (stamped lean-run-enumerated vs derived lean-static) fails closed on the full-shape bind")

    print("--- [dispatch] auto -> full recorded; prompt_sha256 binds rendered bytes ---")
    r = work / "autofull"
    body = _rendered(peer_tpl, "full", "direct-run", "auto-default-full")
    _build_repo(r, body, prompt_mode="auto", evidence_cap="direct-run")
    proc = _run_dispatch(r)
    row = _result_row(r)
    ck(proc.returncode == 0 and row is not None, "[B-autofull] dispatch completes")
    ck(row and row.get("prompt_mode") == "auto"
       and row.get("prompt_mode_applied") == "full"
       and row.get("prompt_mode_reason") == "auto-default-full",
       "[B-autofull] records prompt_mode=auto / applied=full / reason=auto-default-full")
    want = "sha256:" + hashlib.sha256(body).hexdigest()
    ck(row and row.get("prompt_sha256") == want,
       "[B-autofull] prompt_sha256 binds the transmitted rendered bytes")

    print("--- [dispatch] agentic-lean override -> recorded; lean bytes transmitted ---")
    r = work / "leanoverride"
    body = _rendered(peer_tpl, "agentic-lean", "direct-run", "override-agentic-lean")
    _build_repo(r, body, prompt_mode="agentic-lean", evidence_cap="direct-run")
    proc = _run_dispatch(r)
    row = _result_row(r)
    ck(proc.returncode == 0 and row is not None, "[B-lean] dispatch completes")
    ck(row and row.get("prompt_mode") == "agentic-lean"
       and row.get("prompt_mode_applied") == "agentic-lean"
       and row.get("prompt_mode_reason") == "override-agentic-lean",
       "[B-lean] records applied=agentic-lean / reason=override-agentic-lean")
    committed = (r / "review-board" / ".prompts" / "p.md").read_bytes()
    want = "sha256:" + hashlib.sha256(committed).hexdigest()
    ck(row and row.get("prompt_sha256") == want,
       "[B-lean] prompt_sha256 binds the committed lean bytes")
    committed_txt = committed.decode("utf-8")
    ck(LEAN_HDR in committed_txt
       and all(d not in committed_txt for d in RUN_DIRECTIVES["peer"]),
       "[B-lean] transmitted prompt is lean: NO run-the-suite directive")

    print("--- [dispatch] malformed prompt_mode -> exit 64 BEFORE provider execution ---")
    r = work / "malformed"
    _build_repo(r, b"Review please.\n", prompt_mode="banana", evidence_cap="static-inspection")
    proc = _run_dispatch(r)
    ck(proc.returncode == 64, "[B-malformed] dispatch exits 64 on malformed prompt_mode")
    ck(_result_row(r) is None, "[B-malformed] no dispatch-result row written (fail before execution)")

    print("--- [dispatch] binding guard: prompt_mode set but prompt unrendered -> exit 1 ---")
    r = work / "nostamp"
    _build_repo(r, b"Review please (unrendered).\n", prompt_mode="auto", evidence_cap="direct-run")
    proc = _run_dispatch(r)
    ck(proc.returncode == 1, "[B-nostamp] dispatch fails closed when the prompt has no renderer stamp")

    print("--- [dispatch] binding guard: stamp/derivation mismatch -> exit 1 ---")
    r = work / "mismatch"
    # Prompt rendered agentic-lean (stamp=agentic-lean) but auto on claude derives full.
    body = _rendered(peer_tpl, "agentic-lean", "direct-run", "override-agentic-lean")
    _build_repo(r, body, prompt_mode="auto", evidence_cap="direct-run")
    proc = _run_dispatch(r)
    ck(proc.returncode == 1, "[B-mismatch] dispatch fails closed on stamp/derivation mismatch")

    print("--- [dispatch] D.2-fix (codex): a stamped prompt that QUOTES the delimiter is NOT false-rejected ---")
    r = work / "quoted-delim"
    # A correctly full-rendered prompt (stamp=full) whose reviewed CONTENT legitimately
    # quotes the delimiter string (e.g. a review OF this slice). The B.1 byte-grep guard
    # was REVERTED at D.2 because it false-failed exactly this case; dispatch must now
    # complete and record full. (The stamp-vs-derived binding + prompt_render.render()'s
    # own fail-closed-on-surviving-delimiter remain the guards.)
    body = _rendered(peer_tpl, "full", "direct-run", "auto-default-full")
    body += b"\nReviewed content quoting the marker: `<!-- LLM-DEV:EXEC-ENVELOPE role=peer BEGIN -->`.\n"
    _build_repo(r, body, prompt_mode="auto", evidence_cap="direct-run")
    proc = _run_dispatch(r)
    row = _result_row(r)
    ck(proc.returncode == 0 and row is not None and row.get("prompt_mode_applied") == "full",
       "[B-D2fix] a stamped prompt legitimately quoting the delimiter is NOT false-rejected (buggy byte-grep reverted)")


# --------------------------------------------------------------------------- #
# Section E — non-vacuous production-mutation controls.
# --------------------------------------------------------------------------- #
def section_mutation(work: Path):
    print("--- [mutation] neutering derivation or the envelope swap FLIPS a PASS ---")
    verifier_tpl = (TEMPLATES / ROLE_TEMPLATES["verifier"]).read_text(encoding="utf-8")

    # M1: derivation neutered to always-full. The headline lean derivation collapses.
    m1 = load_mutant(work, [(
        'if fam == "gemini" and agy and cap == "static-inspection":\n'
        '        return "agentic-lean", "auto-gemini-agy-static-inspection"',
        'if False:\n'
        '        return "agentic-lean", "auto-gemini-agy-static-inspection"',
    )])
    applied_m1, _r = m1.derive_prompt_mode(
        "auto", family="gemini", via_agy=True, effective_cap="static-inspection")
    ck(applied_m1 == "full",
       "[E-M1] mutant (derivation neutered) resolves full where production resolves lean")
    ck(applied_m1 != "agentic-lean",
       "[E-M1] non-vacuous: the auto-gemini-agy-static-inspection PASS flips under mutation")

    # M2: envelope swap neutered to a no-op (lean keeps the full region body).
    m2 = load_mutant(work, [(
        "new_lines = lines[:b] + envelope.split(\"\\n\") + lines[e + 1:]",
        "new_lines = lines[:b] + lines[b + 1:e] + lines[e + 1:]",
    )])
    rendered_m2, _meta = m2.render(
        verifier_tpl, role="verifier", applied_mode="agentic-lean",
        effective_cap="static-inspection", reason="auto-gemini-agy-static-inspection")
    leaked = [d for d in RUN_DIRECTIVES["verifier"] if d in rendered_m2]
    ck(len(leaked) > 0,
       "[E-M2] mutant (envelope swap neutered) LEAKS run-the-suite directives into lean")
    # Production must NOT leak them (the assertion the mutant flips).
    prod_rendered, _m = pr.render(
        verifier_tpl, role="verifier", applied_mode="agentic-lean",
        effective_cap="static-inspection", reason="auto-gemini-agy-static-inspection")
    ck(all(d not in prod_rendered for d in RUN_DIRECTIVES["verifier"]),
       "[E-M2] non-vacuous: production strips the run-the-suite directives the mutant leaks")


def main():
    print("== i87-lean fixture (issue #87 — substrate-aware prompt-mode) ==")
    with tempfile.TemporaryDirectory(prefix="i87lean-fixture-") as td:
        work = Path(td)
        section_module()
        section_dispatch(work)
        section_mutation(work)
    if FAILURES:
        print(f"\ni87-lean-fixture: FAIL ({len(FAILURES)} assertion(s))")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("\ni87-lean-fixture: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
