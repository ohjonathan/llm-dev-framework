#!/usr/bin/env python3
"""v1.10.0 Slice 2 AGY-substrate behavior fixture.

Exercises three runtime behaviors that the AGY structural fixture-
provenance loop does not cover:

  1. AGY stdout-429 + no usable fallback (M5 chain refused under AGY
     substrate). The wrapper must fail closed at the primary attempt
     with fallback_reason='429_no_fallback_for_agy_substrate' and a
     primary attempt entry whose detected_429=true + stderr_tail_200
     carries the matched 429 excerpt.
  2. AGY true auth failure (only when auth status is advertised). The
     wrapper must halt 'expected-cli-unavailable' BEFORE dispatch and
     only this class may suggest auth login.
  3. AGY flag drift (--help omits --print / --print-timeout). Same
     halt behavior as case 2.
  4. AGY prompt-file-reference delivery. AGY receives a canonical
     `@<prompt-path>` argument, never the prompt body; stdin is detached
     and receipts continue to bind the canonical prompt sidecar.
  5. Issue #198 health classes: no auth-status command is unobservable
     but not broken, --log-file is passed when advertised, listener bind
     denial is not auth, sandbox filesystem denial records the log
     mitigation, and transient pre-auth log noise is ignored only after a
     later definitive silent-auth recovery.
  6. Issue #212 transcript-final recovery: a multiplexed AGY print stream
     may recover only from a log-bound, fresh transcript_full terminal model
     response that reconstructs raw stdout exactly and independently passes
     F35 plus intent binding.
  7. Issue #198 review-stream exclusion (AGY stdout provenance). Two cases
     cover it and they are NOT interchangeable — B.1 review finding P2-2
     flagged that conflating them overstates the evidence:
       * LOAD-BEARING fix verifier —
         case_transcript_final_self_referential_authprose. Its stdout IS a
         verdict-shaped review, so it takes the exclusion branch; reverting
         the fix flips it to a failed auth-unavailable dispatch.
       * NEGATIVE over-permissiveness guard — the auth_stdout_only_startup
         stub mode. It passes with or without the fix (an auth-only stdout is
         never F35 verdict_shaped, so the exclusion branch is never taken).
         It guards forward against agy_stdout_is_review_stream() being
         loosened until a real startup failure gets over-recovered.
     Only the first is evidence that the #198 fix works.

The fixture stubs the AGY binary as a small shell script whose
behavior is selected by AGY_FIXTURE_MODE. The wrapper resolves the
stub via --cli-binary so PATH manipulation is unnecessary.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml


def find_bundle_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "dispatch-family-review.sh").is_file():
            return parent
    raise RuntimeError("could not locate llm-dev bundle root")


BUNDLE = find_bundle_root()
ROOT = BUNDLE.parent.parent if BUNDLE.parent.name == "frameworks" else BUNDLE
DISPATCH = BUNDLE / "scripts" / "dispatch-family-review.sh"
# V2-I228 (#228), D.2 board correction: a review dispatch MUST name the
# manifest governing its review-cycle budget.
CB_GATE_MANIFEST = BUNDLE / "examples" / "cb-gate-manifests" / "agy-substrate-fixture.yaml"
CLI_PROBE = BUNDLE / "scripts" / "cli-probe.sh"
VERIFY = BUNDLE / "scripts" / "verify-family-dispatch.sh"
PYTHON_SITE = str(Path(yaml.__file__).resolve().parent.parent)

# V2-I228 (#228) round-3: opportunistic migration to the shared fixture harness
# for the one helper this fixture needs — clearing its own canonical spend ledger.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _fixture_lib import reset_fixture_cb_ledger  # noqa: E402


def load_verdict_shape_module():
    """Load the F35/F36 predicate helper for non-vacuity assertions."""
    path = BUNDLE / "scripts" / "_lib" / "verdict_shape.py"
    spec = importlib.util.spec_from_file_location("_verdict_shape_agy_fixture", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load verdict_shape helper")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


strip_bounded_leading_preamble = load_verdict_shape_module().strip_bounded_leading_preamble


def load_agy_transcript_module():
    """Load the helper directly for deterministic #212 path-race probes."""
    path = BUNDLE / "scripts" / "_lib" / "agy_transcript.py"
    spec = importlib.util.spec_from_file_location("_agy_transcript_fixture", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load agy_transcript helper")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def write_executable(path: Path, text: str) -> None:
    write(path, text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


AGY_STUB = r"""#!/usr/bin/env bash
# AGY behavior stub. Branches on AGY_FIXTURE_MODE.
mode="${AGY_FIXTURE_MODE:-healthy}"
log_file=""
print_value=""
args=()
while [[ "$#" -gt 0 ]]; do
  case "$1" in
    --log-file)
      log_file="${2:-}"
      shift 2
      ;;
    --print)
      print_value="${2:-}"
      args+=("$1" "$print_value")
      shift 2
      ;;
    *)
      args+=("$1")
      shift
      ;;
  esac
done
set -- "${args[@]}"

write_agy_log() {
  [[ -n "$log_file" ]] || return 0
  mkdir -p "$(dirname "$log_file")"
  printf '%s\n' "$*" >>"$log_file"
}

case "$1" in
  --version)
    case "$mode" in
      version_incompatible)    echo "agy fixture-stub 1.1.0" ;;
      version_prerelease)      echo "agy fixture-stub 1.1.1-rc.1" ;;
      version_extra_component) echo "agy fixture-stub 1.1.1.2" ;;
      version_leading_zero)    echo "agy fixture-stub 01.01.01" ;;
      version_dangling_build)  echo "agy fixture-stub 1.1.1+" ;;
      *)                       echo "agy fixture-stub 1.1.1" ;;
    esac
    exit 0
    ;;
  --help)
    case "$mode" in
      flag_drift)
        # --help present but advertises neither --print nor
        # --print-timeout. AGY is treated as flag_drift by preflight.
        echo "Usage: agy [--sandbox] [--help]"
        exit 0
        ;;
      partial_drift)
        # --help advertises --print-timeout but NOT the bare --print
        # flag. A naive substring grep for '--print' would match
        # '--print-timeout' and let preflight pass — the boundary
        # regex must reject this.
        echo "Usage: agy [--sandbox] [--print-timeout <seconds>] [PROMPT]"
        echo "  --sandbox          non-interactive sandbox"
        echo "  --print-timeout    wrapper-owned timeout"
        exit 0
        ;;
      help_broken)
        # --help itself exits non-zero. AGY is treated as broken.
        echo "broken" >&2
        exit 2
        ;;
      auth_broken|auth_stdout_unauth|auth_status_supported|auth_status_recovered|multiplexed_auth_log_isolated|version_incompatible|version_prerelease|version_extra_component|version_leading_zero|version_dangling_build)
        echo "Usage: agy [--log-file <path>] [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --log-file        wrapper-owned diagnostic log"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        echo "Commands:"
        echo "  auth status       stable non-secret auth status"
        exit 0
        ;;
      no_log_file)
        echo "Usage: agy [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        exit 0
        ;;
      *)
        echo "Usage: agy [--log-file <path>] [--sandbox] [--print] [--print-timeout <seconds>] [PROMPT]"
        echo "  --log-file        wrapper-owned diagnostic log"
        echo "  --sandbox         non-interactive sandbox"
        echo "  --print           wrapper-owned print mode"
        echo "  --print-timeout   wrapper-owned timeout"
        exit 0
        ;;
    esac
    ;;
  auth)
    if [[ -n "${AGY_AUTH_STATUS_CALLED_MARKER:-}" ]]; then
      echo "called" >"$AGY_AUTH_STATUS_CALLED_MARKER"
    fi
    if [[ "$2" == "status" ]]; then
      case "$mode" in
        no_auth_status_command)
          echo "auth status should not be called when help does not advertise it" >&2
          exit 77
          ;;
        auth_broken)
          # Exit non-zero + login-required text. The exit-code branch
          # of preflight catches this.
          echo "login required" >&2
          exit 1
          ;;
        auth_stdout_unauth)
          # F17 §2: exit 0 with login-required text still counts as
          # broken. The content branch of preflight must catch this.
          echo "login required to use agy"
          exit 0
          ;;
        auth_status_supported)
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
        auth_status_recovered)
          write_agy_log "error getting token source: You are not logged into Antigravity."
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
        multiplexed_auth_log_isolated)
          # This deliberately looks like a print conversation marker.  The
          # dispatcher must send it to a distinct auth-status log, never the
          # print-dispatch log that transcript-final recovery parses.
          write_agy_log "Created conversation aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
          write_agy_log "Print mode: conversation=aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee, auth status only"
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
        *)
          echo "Authenticated as consumer (Google account)"
          exit 0
          ;;
      esac
    fi
    echo "agy auth: unknown subcommand $2" >&2
    exit 2
    ;;
  --sandbox)
    # Dispatch invocation. The wrapper passes:
    #   agy --sandbox --print-timeout <N> --print @<prompt-file>
    # with stdin detached. The prompt body never appears in argv.
    stdin_payload="$(cat)"
    case "$mode" in
      stdout_429)
        write_agy_log "agy fixture log: stdout_429"
        echo "WARNING: RESOURCE_EXHAUSTED — rate limit hit; not retrying"
        exit 0
        ;;
      listener_blocked)
        write_agy_log "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      sandbox_fs_denied)
        write_agy_log "Failed to redirect output for CLI /Users/example/.gemini/antigravity-cli/logs/agy.log: permission denied"
        echo "Failed to initialize crash reporter /Users/example/.gemini/antigravity-cli/crashes: operation not permitted" >&2
        exit 1
        ;;
      auth_stdout_listener_stderr)
        # Health-class precedence is global, not stream-ordered: a concrete
        # listener denial must win over an auth-shaped stdout line.
        echo "login required"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      sandbox_stdout_listener_stderr)
        # A listener denial must also win over a lower-priority sandbox
        # filesystem signal emitted by a different stream.
        echo "Failed to redirect output for CLI /Users/example/.gemini/antigravity-cli/logs/agy.log: permission denied"
        echo "CLI failed to start - listen tcp 127.0.0.1:0: bind: operation not permitted" >&2
        exit 1
        ;;
      auth_stdout_only_startup)
        # Issue #198 — NEGATIVE OVER-PERMISSIVENESS GUARD (NOT a fix
        # verifier). AGY fails to authenticate at dispatch startup and emits
        # the auth error ONLY on stdout — no stderr, no log auth line, and NO
        # model review. Because stdout is not a recoverable review stream, the
        # fatal-stream scan still reads it and must classify auth-unavailable.
        #
        # HONEST SCOPE (B.1 review finding P2-2): this case passes WITH OR
        # WITHOUT the #198 exclusion applied, so it does not verify the
        # inserted fix. agy_stdout_is_review_stream() requires full F35
        # verdict_shaped and an auth-only stdout is never verdict_shaped, so
        # the exclusion branch is simply never taken for this input and the
        # fatal scan sees the unmodified stdout exactly as it did pre-fix.
        # Its value is FORWARD-looking: it fails if
        # agy_stdout_is_review_stream() is ever loosened (e.g. to a substring
        # or "looks like a review" heuristic) to the point that a genuine
        # stdout-only startup failure gets excluded from the scan and
        # over-recovered. Keep it.
        #
        # The LOAD-BEARING #198 fix verifier is
        # case_transcript_final_self_referential_authprose() — that one does
        # take the exclusion branch and does fail if the fix is reverted.
        write_agy_log "agy fixture log: auth_stdout_only_startup"
        echo "error getting token source: You are not logged into Antigravity."
        echo "login required"
        exit 1
        ;;
      auth_noise_recovered|auth_failure_after_success|auth_stderr_after_log_recovery)
        if [[ "$mode" == "auth_noise_recovered" || "$mode" == "auth_stderr_after_log_recovery" ]]; then
          write_agy_log "error getting token source: You are not logged into Antigravity."
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
        else
          write_agy_log "ChainedAuth: authenticated via keyring (effective: keyring)"
          write_agy_log "Print mode: silent auth succeeded"
          write_agy_log "error getting token source: You are not logged into Antigravity."
        fi
        if [[ "$mode" == "auth_stderr_after_log_recovery" ]]; then
          echo "login required" >&2
        fi
        cat <<'VERDICT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-substrate-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY auth-log ordering fixture verdict

## Verdict

Approve
VERDICT
        exit 0
        ;;
      prompt_file_reference_required|prompt_file_mutates|no_log_file)
        if [[ "$#" -ne 5 || "$2" != "--print-timeout" || "$3" != "10m" || "$4" != "--print" ]]; then
          echo "agy stub: expected prompt-file reference argv, got $# args: $*" >&2
          exit 64
        fi
        if [[ -n "$stdin_payload" ]]; then
          echo "agy stub: AGY stdin must be detached when --print uses a file reference" >&2
          exit 64
        fi
        if [[ "$print_value" != @/* ]]; then
          echo "agy stub: expected absolute @prompt-file print value, got '$print_value'" >&2
          exit 64
        fi
        prompt_file="${print_value#@}"
        if [[ ! -f "$prompt_file" ]] || ! grep -q "Review the AGY fixture" "$prompt_file"; then
          echo "agy stub: expected canonical AGY prompt-file reference" >&2
          exit 64
        fi
        if [[ "$mode" == "prompt_file_mutates" ]]; then
          printf '\nmutated during AGY dispatch\n' >>"$prompt_file"
        fi
        cat <<'VERDICT'
---
phase: B.1
role: peer
family: gemini
deliverable_id: v1-10-1-agy-prompt-file-reference-fixture
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY prompt-file reference fixture verdict

## Verdict

Approve

The stub confirms the dispatch wrapper passes only a canonical @prompt-file
reference, detaches stdin, and keeps the prompt body out of argv. The fixture
body is static text; it exists only to exercise receipt provenance.

The canonical prompt sidecar is copied by the wrapper before dispatch. Its
repo-relative path and pre-dispatch SHA-256 are recorded in the result so a
portable verifier can bind the `@` reference to the exact prompt bytes without
storing an absolute host path or prompt body in command provenance. The stub
does not infer an authority claim from that evidence: it merely returns a
well-shaped deterministic verdict for the dispatch wrapper to capture.

The companion negative case mutates the referenced sidecar after reading its
fixture marker. The wrapper compares the post-dispatch hash with the captured
pre-dispatch hash, marks that dispatch failed, and withholds any strict-P3
lifecycle receipt. This length is intentional: the verifier's Gemini raw
stdout predicate requires a substantive verdict body as well as frontmatter,
heading, and a verdict section.
VERDICT
        exit 0
        ;;
      healthy)
        write_agy_log "agy fixture log: healthy"
        cat <<'VERDICT'
---
id: fixture-agy-verdict
phase: B.1
role: peer
family: gemini
status: completed
evidence_labels_used:
  - static-inspection
---

# AGY fixture verdict

static-inspection only.
VERDICT
        exit 0
        ;;
      multiplexed_*)
        # AGY can multiplex planner progress and a final model response in
        # --print stdout.  The fixture writes the production-shaped full
        # transcript under HOME, because the dispatcher must never use a
        # test-only discovery bypass.
        conversation_id="11111111-2222-4333-8444-555555555555"
        if [[ "$mode" != "multiplexed_missing_marker" ]]; then
          write_agy_log "Created conversation $conversation_id"
        fi
        write_agy_log "Print mode: conversation=$conversation_id, sending message"
        if [[ "$mode" == "multiplexed_self_referential_authprose_narrated_stderr429" ]]; then
          # Issue #198 ROUND-2 finding P1-B — WITHDRAWAL-SCOPE guard. A securely
          # bindable review, but the throttle arrives on STDERR. A successful
          # bind withdraws only the STDOUT contribution from the 429 scan; stderr
          # and the wrapper-owned log are withdrawn from nothing, so the truthful
          # capacity class must still win.
          echo "ERROR: HTTP 429 rate limit exceeded — provider throttled" >&2
        fi
        python3 - "$HOME" "$conversation_id" "$mode" <<'PY'
import json
import pathlib
import sys

home, conversation_id, mode = sys.argv[1:4]
terminal = '''---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-substrate-fixture
status: completed
evidence_labels_used:
  - static-inspection
---
# AGY transcript-final fixture verdict

## Verdict

Approve
'''
if mode == "multiplexed_bad_frontmatter":
    terminal = terminal.replace("role: peer", "role: adversarial")
if mode.startswith("multiplexed_self_referential_authprose"):
    # Issue #198: a COMPLETED self-referential review whose own prose (and
    # agent-loop narration) quote the exact auth-failure shapes it is
    # reviewing. Those strings are review CONTENT, not a provider startup
    # failure. The dispatch must recover this as agy_transcript_final and
    # must NEVER classify it auth-unavailable off its own review stdout.
    terminal = '''---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-substrate-fixture
status: completed
evidence_labels_used:
  - static-inspection
---
# AGY health-classifier review

## Summary

This review covers the auth-unavailable classification path. The classifier
must treat a provider "authentication required" line, a "You are not logged
into Antigravity" line, and "credentials unavailable" as startup failures, and
must keep a "login required" line fatal when it comes from stderr or the log.
This prose deliberately quotes those shapes; it is review content, not a
provider failure, and the wrapper must recover it as a terminal review.

## Verdict

Approve
'''
if mode.endswith("_429"):
    # Issue #198 ROUND-2 finding P1-B: the SAME completed self-referential
    # review, whose prose additionally quotes a rate-limit shape. The 429 text
    # is review CONTENT and is part of the SECURELY BOUND terminal response, so
    # it must not be read as a throttle of this dispatch. Round 1 fixed the
    # auth-prose ordering but left the stdout 429 scan ahead of the
    # transcript-final probe, so this reproduced
    # fallback_reason=429_no_fallback_for_agy_substrate,
    # agy_dispatch_fatal_class=auth-unavailable and
    # agy_transcript_final_path=null on a completed, already-bindable review.
    terminal = terminal.replace(
        'must keep a "login required" line fatal when it comes from stderr or the log.',
        'must keep a "login required" line fatal when it comes from stderr or the log.\n'
        'The capacity path is in scope too: an "HTTP 429 rate limit exceeded" line on\n'
        'stderr or in the wrapper log is a genuine throttle, but this sentence is\n'
        'review prose ABOUT that classifier, not a throttle of this dispatch.',
    )
prefix = [
    "I will inspect the bounded fixture surfaces.",
    "I will validate the final response contract.",
]
if mode == "multiplexed_self_referential_authprose":
    prefix = [
        "I will inspect the auth-unavailable classification path.",
        "I will confirm login required and credentials unavailable stay fatal on stderr and the log.",
    ]
elif mode in (
    "multiplexed_self_referential_authprose_narrated",
    "multiplexed_self_referential_authprose_narrated_429",
    "multiplexed_self_referential_authprose_narrated_stderr429",
):
    # Issue #198 POST-BOARD CORRECTION (maintainer falsification pass,
    # finding P1-B). Identical to the case above in every respect EXCEPT the
    # length of the first planner narration: 65 ordinary lines instead of 2.
    #
    # That single change defeated the bounded-preamble heuristic that
    # agy_stdout_is_review_stream() relied on (64 nonblank lines / 6000
    # chars), so the stdout stopped reading as a "review stream", the AGY
    # fatal-stream scan matched the reviewer's own auth prose, forced
    # exit_code=1, and the `exit_code -eq 0` guard on transcript-final
    # capture suppressed an ALREADY-BINDABLE terminal transcript. The
    # dispatch reported auth-unavailable for a completed review.
    #
    # The fix is an ORDERING change, not a bigger bound: securely bound
    # transcript-final capture is attempted BEFORE the fatal-stream scan, and
    # a successfully bound terminal transcript withdraws stdout from that
    # scan. Recovery therefore no longer depends on preamble size at all.
    #
    # NON-VACUITY vs the COMPANION #217 fix. The #217 correction makes the TEXT
    # predicate structural, so plain long narration is now recoverable by text
    # alone and would no longer isolate the ordering defect. The quoted prior
    # verdict below restores isolation: it gives this stdout TWO independently
    # valid top-level candidate documents, so the text predicate correctly fails
    # CLOSED on ambiguity and CANNOT rescue this stream. Only the STRUCTURED
    # transcript can — it selects the unique tool-call-free MODEL/DONE terminal
    # row by row structure, never by text position — and that is reachable only
    # if capture is attempted BEFORE the fatal-stream scan. This case therefore
    # fails against the pre-correction wrapper for the ORDERING reason alone.
    quoted_prior = '''---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-substrate-fixture
status: completed
evidence_labels_used:
  - static-inspection
---
# Quoted earlier verdict that I am NOT re-issuing

## Verdict

Approve
'''
    narration = [
        f"Step {i:02d}: reading the health-classifier surface and taking notes."
        for i in range(1, 65)
    ]
    prefix = [
        "\n".join(
            ["I will inspect the auth-unavailable classification path."]
            + narration
            + ["For context, the previous round's verdict read:", quoted_prior]
        ),
        "I will confirm login required and credentials unavailable stay fatal on stderr and the log.",
    ]
rows = [
    {"type": "PLANNER_RESPONSE", "source": "MODEL", "status": "RUNNING", "tool_calls": [], "content": prefix[0]},
    {"type": "PLANNER_RESPONSE", "source": "MODEL", "status": "RUNNING", "tool_calls": [], "content": prefix[1]},
    # Production AGY emits MODEL/DONE planner rows for tool actions without a
    # content key. They must be retained for terminal selection but omitted
    # from raw stdout reconstruction.
    {"type": "PLANNER_RESPONSE", "source": "MODEL", "status": "DONE", "tool_calls": [{"name": "view_file"}]},
    {"type": "PLANNER_RESPONSE", "source": "MODEL", "status": "DONE", "tool_calls": [{"name": "list_dir"}]},
    # The production terminal omits tool_calls rather than emitting an empty
    # list. Only the negative tools case adds calls explicitly.
    {"type": "PLANNER_RESPONSE", "source": "MODEL", "status": "DONE", "content": terminal},
]
if mode == "multiplexed_terminal_tools":
    rows[-1]["tool_calls"] = [{"name": "bad"}]
elif mode == "multiplexed_multiple_final_candidates":
    # A completed non-tool response before the actual final response is still
    # ambiguous, even when the final response is F35-shaped and last.
    rows.insert(-1, {
        "type": "PLANNER_RESPONSE",
        "source": "MODEL",
        "status": "DONE",
        "content": "An earlier non-tool completion must not be selected.",
    })
elif mode == "multiplexed_ambiguous_final_candidates":
    # Two independently F35-shaped, tool-call-free MODEL/DONE responses must
    # fail closed rather than choosing one by position or content.
    rows.insert(-1, {
        "type": "PLANNER_RESPONSE",
        "source": "MODEL",
        "status": "DONE",
        "content": terminal.replace(
            "# AGY transcript-final fixture verdict",
            "# AGY alternate transcript-final fixture verdict",
        ),
    })
if mode == "multiplexed_terminal_not_last":
    rows.append({"type": "SYSTEM", "source": "SYSTEM", "status": "DONE", "tool_calls": [], "content": "late bookkeeping"})
transcript = pathlib.Path(home) / ".gemini" / "antigravity-cli" / "brain" / conversation_id / ".system_generated" / "logs" / "transcript_full.jsonl"
transcript.parent.mkdir(parents=True, exist_ok=True)
transcript.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
contents = [row["content"] for row in rows if row.get("type") == "PLANNER_RESPONSE" and row.get("content")]
raw = "\n".join(contents)
if mode == "multiplexed_reconstruction_mismatch":
    raw = "unbound narration\n" + terminal
if mode == "multiplexed_genuine_429_unbindable":
    # Issue #198 ROUND-2 finding P1-B — THE PRESERVATION DIRECTION. A GENUINE
    # provider throttle: the 429 lands in the dispatch stream with NO
    # corresponding planner response, so the securely bound capture's exact raw
    # reconstruction cannot match and the bind FAILS. Nothing withdraws stdout
    # from the 429 scan, and the truthful capacity classification must survive.
    #
    # This is the structural reason the P1-B recovery cannot launder a real
    # throttle into a completed review: a bind is possible only when the 429
    # text is itself part of the model's bound review content.
    raw = raw + "\nERROR: HTTP 429 rate limit exceeded — quota exhausted, not retrying\n"
print(raw)
PY
        exit 0
        ;;
      *)
        echo "agy stub: dispatch invoked under unexpected mode '$mode'" >&2
        exit 2
        ;;
    esac
    ;;
  *)
    echo "agy stub: unhandled args: $*" >&2
    exit 2
    ;;
esac
"""

def make_intent(reviews: Path) -> tuple[Path, Path, Path, Path]:
    prompts = reviews / ".prompts"
    raw = reviews / ".raw"
    artifact = reviews / "agy-fixture-peer.md"
    prompt = prompts / "agy-fixture-peer.md"
    intent = reviews / "agy-fixture-dispatch-intent.yaml"
    result = reviews / "agy-fixture-dispatch-result.yaml"

    write(prompt, "Review the AGY fixture. Static inspection only.\n")
    write(
        artifact,
        """---
id: agy-fixture-peer-placeholder
phase: B.1
role: peer
family: gemini
status: pending
---
""",
    )

    rel_root = reviews.relative_to(ROOT)
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    intent_data = {
        "authoring_session_family": "codex",
        "deliverable_id": "agy-substrate-fixture",
        "artifact_root": str(rel_root),
        "dispatches": [
            {
                "dispatch_id": "agy-substrate-fixture-peer",
                "phase": "B.1",
                "family": "gemini",
                "role": "peer",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "gemini",
                "expected_cli": "agy",
                "expected_model": "auto",
                "expected_artifact": str(rel_artifact),
                "prompt_path": str(rel_prompt),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "AGY substrate behavior fixture.",
                "status": "pending",
            }
        ],
    }
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    return intent, result, prompt, artifact


def make_intent_with_fallback_policy(
    reviews: Path,
    allowed_clis: list[str] | None = None,
    allowed_reason_codes: list[str] | None = None,
) -> tuple[Path, Path, Path, Path]:
    """v1.10.0 Slice 5: intent factory with execution_cli_fallback policy.

    Mirrors make_intent but adds an execution_cli_fallback block under
    the lone dispatch entry. allowed_clis defaults to ['gemini'] and
    allowed_reason_codes defaults to the closed enum from
    docs/specs/v1.10.0-agy-fallback-contract-spec.md §3. Callers
    override either list to exercise scope-creep guards (F23) or
    narrow allowlist behavior (F24/F21 cases).
    """
    if allowed_clis is None:
        allowed_clis = ["gemini"]
    if allowed_reason_codes is None:
        allowed_reason_codes = [
            "agy-disabled",
            "agy-missing",
            "agy-unhealthy",
            "agy-flag-drift",
            "agy-auth-unobservable",
        ]
    intent, result, prompt, artifact = make_intent(reviews)
    intent_data = yaml.safe_load(intent.read_text())
    intent_data["dispatches"][0]["execution_cli_fallback"] = {
        "allowed": True,
        "allowed_clis": allowed_clis,
        "allowed_reason_codes": allowed_reason_codes,
    }
    write(intent, yaml.safe_dump(intent_data, sort_keys=False))
    return intent, result, prompt, artifact


def invoke_wrapper(*, intent: Path, result: Path, prompt: Path, artifact: Path,
                   agy_bin: Path, mode: str,
                   extra_env: dict[str, str] | None = None,
                   model: str = "auto",
                   orchestrator_family: str | None = None,
                   extra_path_dir: Path | None = None,
                   expected_cli: str = "agy",
                   cli_binary: Path | None = None,
                   test_mode: bool = True,
                   use_path_binary: bool = False,
                   extra_args: list[str] | None = None) -> subprocess.CompletedProcess[str]:
    # V2-I228 (#228) round-3: EVERY case in this fixture is an INDEPENDENT scenario
    # that dispatches the same synthetic deliverable, seat and --round 1, so each
    # needs a clean budget. The round-2 anchor gave each case its own ledger for
    # free, because the ledger location followed the per-case intent directory —
    # that accidental isolation WAS the partitioning defect this correction removes.
    # Now the ledger is repository-anchored and shared, so the reset has to be
    # explicit and per-case. See _fixture_lib.reset_fixture_cb_ledger for why this
    # is harness scratch cleanup rather than a gate bypass.
    reset_fixture_cb_ledger(ROOT, "agy-substrate-fixture")
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = mode
    if extra_env:
        env.update(extra_env)
    if extra_path_dir is not None:
        env["PATH"] = f"{extra_path_dir}{os.pathsep}{env.get('PATH', '')}"
    if use_path_binary:
        env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    rel_artifact = artifact.relative_to(ROOT)
    rel_prompt = prompt.relative_to(ROOT)
    rel_intent = intent.relative_to(ROOT)
    rel_result = result.relative_to(ROOT)
    argv = [
        "bash", str(DISPATCH),
        "--family", "gemini",
        "--expected-cli", expected_cli,
        "--lens", "peer",
        "--prompt-file", str(rel_prompt),
        "--model", model,
        "--dispatch-id", "agy-substrate-fixture-peer",
        "--artifact-path", str(rel_artifact),
        "--intent-file", str(rel_intent),
        "--result-file", str(rel_result),
    ]
    if not use_path_binary:
        argv.extend(["--cli-binary", str(cli_binary or agy_bin)])
    if test_mode:
        argv.append("--test-mode")
    if orchestrator_family:
        argv.extend(["--orchestrator-family", orchestrator_family])
    if extra_args:
        argv.extend(extra_args)
    # V2-I228 (#228), D.2 board correction: an invocation that declares --phase
    # or --append-receipt is a REVIEW dispatch and MUST name the manifest
    # governing its review-cycle budget, or the wrapper refuses with exit 64
    # before any provider call. Applied here rather than at each call site so no
    # future review-shaped case in this fixture can reintroduce the bypass.
    if any(a in {"--phase", "--append-receipt"} for a in argv) and not any(
        a in {"--manifest", "--circuit-breaker-manifest"} for a in argv
    ):
        argv.extend(["--circuit-breaker-manifest", str(CB_GATE_MANIFEST)])
    return subprocess.run(
        argv,
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )


def fail(label: str, detail: str, proc: subprocess.CompletedProcess[str] | None = None) -> None:
    print(f"  FAIL {label}: {detail}", file=sys.stderr)
    if proc is not None:
        if proc.stdout:
            print("    stdout:", file=sys.stderr)
            for line in proc.stdout.splitlines()[-30:]:
                print(f"      {line}", file=sys.stderr)
        if proc.stderr:
            print("    stderr:", file=sys.stderr)
            for line in proc.stderr.splitlines()[-30:]:
                print(f"      {line}", file=sys.stderr)
    raise SystemExit(1)


def passed(label: str) -> None:
    print(f"  PASS {label}")


def install_cli_probe_stubs(bin_dir: Path) -> None:
    write_executable(
        bin_dir / "claude",
        """#!/usr/bin/env bash
case "$1" in
  --version) echo "claude fixture 1.0.0"; exit 0 ;;
  --help) echo "Usage: claude --permission-mode bypassPermissions --add-dir ."; exit 0 ;;
esac
echo "claude fixture" >&2
exit 0
""",
    )
    write_executable(
        bin_dir / "codex",
        """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then echo "codex-cli 0.130.0"; exit 0; fi
if [[ "$1" == "exec" && "$2" == "--help" ]]; then
  echo "Usage: codex exec --sandbox workspace-write --dangerously-bypass-approvals-and-sandbox"
  exit 0
fi
if [[ "$1" == "--help" || "$1" == "help" ]]; then
  echo "Usage: codex exec --sandbox workspace-write --dangerously-bypass-approvals-and-sandbox"
  exit 0
fi
echo "codex fixture" >&2
exit 0
""",
    )
    write_executable(
        bin_dir / "opencode",
        """#!/usr/bin/env bash
if [[ "$1" == "--version" ]]; then echo "opencode fixture 1.0.0"; exit 0; fi
if [[ "$1" == "run" && "$2" == "--help" ]]; then
  echo "Usage: opencode run --model provider/model --dir ."
  exit 0
fi
if [[ "$1" == "--help" ]]; then
  echo "Usage: opencode run"
  exit 0
fi
echo "opencode fixture" >&2
exit 0
""",
    )


def case_cli_probe_no_auth_status_command(tmp: Path, agy_bin: Path) -> None:
    marker = tmp / "auth-status-called.marker"
    install_cli_probe_stubs(agy_bin.parent)
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "no_auth_status_command"
    env["AGY_AUTH_STATUS_CALLED_MARKER"] = str(marker)
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    proc = subprocess.run(
        ["bash", str(CLI_PROBE)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if marker.exists():
        fail("cli-probe no-auth-status", "probe invoked agy auth status even though help did not advertise it", proc)
    if "UNOBSERVABLE_NO_STATUS_COMMAND" not in proc.stdout:
        fail("cli-probe no-auth-status state", "expected UNOBSERVABLE_NO_STATUS_COMMAND in probe output", proc)
    if "auth_broken" in combined or "auth broken" in combined.lower():
        fail("cli-probe no-auth-status diagnosis", "unadvertised auth status must not be reported as broken auth", proc)
    passed("cli-probe: absent auth status command is unobservable, not broken")


def case_cli_probe_recovered_auth_status(tmp: Path, agy_bin: Path) -> None:
    """An advertised status command may recover after early AGY log noise."""
    install_cli_probe_stubs(agy_bin.parent)
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "auth_status_recovered"
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    raw_dir = ROOT / "review-board" / ".raw"
    prior_outputs = set(raw_dir.glob("cli-probe-agy-auth-status-*"))
    try:
        proc = subprocess.run(
            ["bash", str(CLI_PROBE)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            env=env,
        )
        combined = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            fail("cli-probe recovered auth status exit", f"expected zero, got {proc.returncode}", proc)
        if "| auth state | OBSERVABLE |" not in proc.stdout:
            fail("cli-probe recovered auth status", "expected OBSERVABLE auth state", proc)
        if "AUTH_UNAVAILABLE" in combined or "agy_status=auth_unavailable" in combined:
            fail("cli-probe recovered auth diagnosis", "recovered log noise must not become auth_unavailable", proc)
        passed("cli-probe: ordered keyring recovery clears only earlier log noise")
    finally:
        for output in raw_dir.glob("cli-probe-agy-auth-status-*"):
            if output not in prior_outputs:
                output.unlink(missing_ok=True)


def case_stdout_429(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "stdout-429" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="stdout_429",
    )
    if proc.returncode == 0:
        fail("stdout-429 wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if not result.exists():
        fail("stdout-429 result file", "result file was not written", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("stdout-429 result count", f"expected 1 result entry, got {len(results)}", proc)
    res = results[0]
    if res.get("status") != "failed":
        fail("stdout-429 status", f"expected status=failed, got {res.get('status')!r}", proc)
    if res.get("fallback_reason") != "429_no_fallback_for_agy_substrate":
        fail(
            "stdout-429 fallback_reason",
            f"expected 429_no_fallback_for_agy_substrate, got {res.get('fallback_reason')!r}",
            proc,
        )
    if res.get("gemini_via_agy_substrate") is not True:
        fail("stdout-429 substrate flag", f"expected gemini_via_agy_substrate=true, got {res.get('gemini_via_agy_substrate')!r}", proc)
    attempts = res.get("fallback_attempts") or []
    if len(attempts) != 1:
        fail("stdout-429 attempt count", f"expected 1 attempt (no fallback), got {len(attempts)}: {json.dumps(attempts)}", proc)
    primary = attempts[0]
    if primary.get("mode") != "primary":
        fail("stdout-429 attempt mode", f"expected mode=primary, got {primary.get('mode')!r}", proc)
    if primary.get("detected_429") is not True:
        fail("stdout-429 primary detected_429", f"expected true, got {primary.get('detected_429')!r}", proc)
    tail = str(primary.get("stderr_tail_200") or "")
    if "RESOURCE_EXHAUSTED" not in tail and "rate" not in tail.lower() and "429" not in tail:
        fail("stdout-429 stderr_tail_200 evidence", f"expected 429 evidence in stderr_tail_200, got {tail!r}", proc)
    passed("stdout-429: refuses M5 fallback + records 429 evidence from stdout")


def case_prompt_file_reference_delivery(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "prompt-file-reference" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="prompt_file_reference_required", test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail("prompt-file-reference wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("prompt-file-reference result count", f"expected 1 result entry, got {len(results)}", proc)
    res = results[0]
    if res.get("status") != "completed":
        fail("prompt-file-reference status", f"expected completed, got {res.get('status')!r}", proc)
    capture_id = str(res.get("capture_id") or "")
    if not capture_id:
        fail("prompt-file-reference capture_id", "expected wrapper-generated capture_id", proc)
    if res.get("stdin_path") is not None or res.get("stdin_sha256") is not None:
        fail(
            "prompt-file-reference stdin provenance",
            "AGY file-reference delivery must leave stdin_path/stdin_sha256 null",
            proc,
        )
    prompt_path = ROOT / str(res.get("prompt_path"))
    raw_path = ROOT / str(res.get("raw_output_path"))
    stderr_path = ROOT / str(res.get("stderr_path"))
    if prompt_path.name != f"{capture_id}.md" or ".prompts" not in prompt_path.parts:
        fail("prompt-file-reference prompt capture path", f"unexpected prompt path {prompt_path}", proc)
    if raw_path.name != f"{capture_id}.raw.txt" or ".raw" not in raw_path.parts:
        fail("prompt-file-reference raw capture path", f"unexpected raw path {raw_path}", proc)
    if stderr_path.name != f"{capture_id}.stderr.txt" or ".raw" not in stderr_path.parts:
        fail("prompt-file-reference stderr capture path", f"unexpected stderr path {stderr_path}", proc)
    if not res.get("stderr_hash") or not stderr_path.is_file():
        fail("prompt-file-reference stderr_hash", "expected hash-bound stderr capture", proc)
    argv = res.get("command_argv_redacted") or []
    if "<prompt-body-redacted>" in argv:
        fail("prompt-file-reference argv redaction", "AGY argv must not include prompt body", proc)
    expected_ref = "@" + str(res.get("prompt_path") or "")
    if len(argv) != 8 or argv[:2] != ["agy", "--log-file"] or argv[3:] != ["--sandbox", "--print-timeout", "10m", "--print", expected_ref]:
        fail("prompt-file-reference argv shape", f"unexpected AGY argv redaction: {argv!r}", proc)
    if str(ROOT) in " ".join(argv) or expected_ref == "@":
        fail("prompt-file-reference portable argv", "AGY argv must bind the repo-relative prompt path without a host path", proc)
    if not str(argv[2]).endswith(".agy.log"):
        fail("prompt-file-reference log argv", f"expected wrapper-owned AGY log path, got {argv[2]!r}", proc)
    if res.get("agy_log_file_supported") is not True:
        fail("prompt-file-reference log support", f"expected agy_log_file_supported=true, got {res.get('agy_log_file_supported')!r}", proc)
    if res.get("agy_log_path") != argv[2]:
        fail("prompt-file-reference log path", f"expected agy_log_path={argv[2]!r}, got {res.get('agy_log_path')!r}", proc)
    if not str(res.get("agy_log_hash") or "").startswith("sha256:"):
        fail("prompt-file-reference log hash", f"expected sha256 log hash, got {res.get('agy_log_hash')!r}", proc)
    if res.get("agy_log_file_mitigated_normal_log_path") is not True:
        fail("prompt-file-reference log mitigation", "expected log-file mitigation flag", proc)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("prompt-file-reference verifier", "new @file provenance must verify", verify_proc)

    legacy_data = yaml.safe_load(yaml.safe_dump(data))
    legacy_entry = legacy_data["results"][0]
    legacy_entry["command_argv_redacted"] = [
        "agy", "--sandbox", "--print", "--print-timeout", "10m",
    ]
    legacy_entry["stdin_path"] = legacy_entry["prompt_path"]
    legacy_entry["stdin_sha256"] = legacy_entry["prompt_sha256"]
    legacy_result = reviews / "agy-fixture-legacy-dispatch-result.yaml"
    write(legacy_result, yaml.safe_dump(legacy_data, sort_keys=False))
    legacy_verify = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(legacy_result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if legacy_verify.returncode != 0:
        fail("prompt-file-reference legacy verifier", "historical AGY stdin receipt must remain valid", legacy_verify)

    bad_data = yaml.safe_load(yaml.safe_dump(data))
    bad_data["results"][0]["command_argv_redacted"][-1] = "@/tmp/foreign-prompt.md"
    bad_result = reviews / "agy-fixture-bad-reference-dispatch-result.yaml"
    write(bad_result, yaml.safe_dump(bad_data, sort_keys=False))
    bad_verify = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(bad_result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if bad_verify.returncode == 0 or "AGY @file receipt reference does not equal @prompt_path" not in bad_verify.stdout:
        fail("prompt-file-reference verifier rejection", "verifier must reject a forged @file reference", bad_verify)
    for bad_version in ("1.1.0", "1.1.1-rc.1", "1.1.1.2", "1.1.1+"):
        bad_version_data = yaml.safe_load(yaml.safe_dump(data))
        bad_version_data["results"][0]["cli_version"] = bad_version
        bad_version_result = reviews / f"agy-fixture-bad-version-{bad_version.replace('.', '_').replace('+', 'plus').replace('-', '_')}.yaml"
        write(bad_version_result, yaml.safe_dump(bad_version_data, sort_keys=False))
        bad_version_verify = subprocess.run(
            [
                "bash", str(VERIFY),
                "--intent", str(intent.relative_to(ROOT)),
                "--result", str(bad_version_result.relative_to(ROOT)),
                "--require-complete",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if (
            bad_version_verify.returncode == 0
            or "AGY @file receipt requires stable cli_version >= 1.1.1"
            not in bad_version_verify.stdout
        ):
            fail(
                "prompt-file-reference verifier version rejection",
                f"verifier must reject unsupported AGY version {bad_version!r}",
                bad_version_verify,
            )
    passed("prompt-file-reference: AGY receives only @prompt-path with detached stdin")


def case_prompt_file_reference_without_log(tmp: Path, agy_bin: Path) -> None:
    """The @file contract does not depend on optional --log-file support."""
    reviews = tmp / "prompt-file-reference-no-log" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="no_log_file",
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail("prompt-file-reference-no-log wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("prompt-file-reference-no-log result count", f"expected one result, got {results!r}", proc)
    entry = results[0]
    expected_ref = "@" + str(entry.get("prompt_path") or "")
    expected_argv = ["agy", "--sandbox", "--print-timeout", "10m", "--print", expected_ref]
    if entry.get("command_argv_redacted") != expected_argv:
        fail("prompt-file-reference-no-log argv", f"expected {expected_argv!r}, got {entry.get('command_argv_redacted')!r}", proc)
    if entry.get("agy_log_file_supported") is not False or entry.get("agy_log_path"):
        fail("prompt-file-reference-no-log provenance", "unadvertised --log-file must not appear in the result", proc)
    if entry.get("stdin_path") is not None or entry.get("stdin_sha256") is not None:
        fail("prompt-file-reference-no-log stdin", "@file delivery must detach stdin", proc)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("prompt-file-reference-no-log verifier", "no-log @file receipt must verify", verify_proc)
    passed("prompt-file-reference-no-log: optional log support does not alter @file delivery")


def case_transient_auth_noise_recovered(tmp: Path, agy_bin: Path) -> None:
    """A recovered AGY log must not turn a valid verdict into auth failure."""
    reviews = tmp / "auth-noise-recovered" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="auth_noise_recovered",
    )
    if proc.returncode != 0:
        fail("auth-noise-recovered wrapper exit", f"expected zero, got {proc.returncode}", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail("auth-noise-recovered result count", f"expected 1 result entry, got {len(results)}", proc)
    entry = results[0]
    if entry.get("status") != "completed":
        fail("auth-noise-recovered status", f"expected completed, got {entry.get('status')!r}", proc)
    if entry.get("agy_auth_state") != "UNOBSERVABLE_NO_STATUS_COMMAND":
        fail(
            "auth-noise-recovered auth state",
            "expected the unsupported status command to remain unobservable",
            proc,
        )
    if entry.get("agy_dispatch_fatal_class") not in (None, ""):
        fail(
            "auth-noise-recovered fatal class",
            f"expected no AGY fatal class, got {entry.get('agy_dispatch_fatal_class')!r}",
            proc,
        )
    log_path = ROOT / str(entry.get("agy_log_path") or "")
    if not log_path.is_file():
        fail("auth-noise-recovered log", f"expected AGY log at {log_path}", proc)
    log_text = log_path.read_text()
    if "not logged into Antigravity" not in log_text or "silent auth succeeded" not in log_text:
        fail("auth-noise-recovered log sequence", "fixture did not persist the recovery sequence", proc)
    passed("auth-noise-recovered: later silent auth clears only earlier log noise")


def case_transcript_path_safety(tmp: Path) -> None:
    """Issue #212 P0: helper reads/writes stay inside no-follow FD chains."""
    agy_transcript = load_agy_transcript_module()
    base = tmp / "transcript-path-safety"
    conversation_id = "11111111-2222-4333-8444-555555555555"
    terminal = """---
phase: B.1
role: peer
family: gemini
deliverable_id: agy-path-safety-fixture
status: completed
---
# AGY transcript path-safety fixture

## Verdict

Approve
"""

    def setup(name: str) -> dict[str, object]:
        root = base / name / "reviews"
        evidence = root / ".raw"
        home = base / name / "home"
        evidence.mkdir(parents=True)
        started_ns = time.time_ns()
        rows = [
            {
                "type": "PLANNER_RESPONSE",
                "source": "MODEL",
                "status": "RUNNING",
                "tool_calls": [],
                "content": "planner narration",
            },
            {
                "type": "PLANNER_RESPONSE",
                "source": "MODEL",
                "status": "DONE",
                "tool_calls": [{"name": "view_file"}],
            },
            {
                "type": "PLANNER_RESPONSE",
                "source": "MODEL",
                "status": "DONE",
                "content": terminal,
            },
        ]
        transcript = (
            home
            / ".gemini"
            / "antigravity-cli"
            / "brain"
            / conversation_id
            / ".system_generated"
            / "logs"
            / "transcript_full.jsonl"
        )
        transcript.parent.mkdir(parents=True)
        transcript.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        raw = evidence / "capture.raw.txt"
        raw.write_bytes(("planner narration\n" + terminal + "\n").encode("utf-8"))
        log = evidence / "capture.agy.log"
        log.write_text(
            f"Created conversation {conversation_id}\n"
            f"Print mode: conversation={conversation_id}, sending message\n",
            encoding="utf-8",
        )
        return {
            "root": root,
            "evidence": evidence,
            "home": home,
            "transcript": transcript,
            "raw": raw,
            "log": log,
            "started_ns": started_ns,
        }

    def capture(paths: dict[str, object], sidecar_name: str = "capture.agy-final.md"):
        evidence = paths["evidence"]
        assert isinstance(evidence, Path)
        return agy_transcript.capture_terminal_sidecar(
            artifact_root=paths["root"],
            evidence_dir=evidence,
            raw_path=paths["raw"],
            agy_log_path=paths["log"],
            sidecar_path=evidence / sidecar_name,
            home=paths["home"],
            started_ns=paths["started_ns"],
            phase="B.1",
            role="peer",
            family="gemini",
            deliverable_id="agy-path-safety-fixture",
        )

    # A normal capture reaches the FD-only sidecar path, and materialization
    # performs an exact same-directory atomic replacement.
    happy = setup("happy")
    happy_result = capture(happy)
    happy_evidence = happy["evidence"]
    happy_root = happy["root"]
    happy_log = happy["log"]
    assert isinstance(happy_evidence, Path) and isinstance(happy_root, Path) and isinstance(happy_log, Path)
    happy_sidecar = happy_evidence / "capture.agy-final.md"
    if not happy_result.get("promoted") or happy_sidecar.read_text() != terminal:
        fail("transcript path-safety happy capture", str(happy_result))
    if happy_result.get("agy_log_sha256") != "sha256:" + hashlib.sha256(happy_log.read_bytes()).hexdigest():
        fail("transcript path-safety capture log hash", str(happy_result))
    artifact = happy_root / "nested" / "artifact.md"
    materialized = agy_transcript.materialize_artifact(
        artifact_root=happy_root,
        source_path=happy_sidecar,
        artifact_path=artifact,
        normalize_gemini_fences=False,
    )
    if not materialized.get("materialized") or artifact.read_bytes() != happy_sidecar.read_bytes():
        fail("transcript path-safety materialize", str(materialized))

    # Freshness is read from the opened transcript descriptor, not a stale
    # pathname stat made before the secure open.
    stale = setup("stale")
    stale_transcript = stale["transcript"]
    stale_started = stale["started_ns"]
    assert isinstance(stale_transcript, Path) and isinstance(stale_started, int)
    os.utime(stale_transcript, ns=(stale_started - 1_000_000, stale_started - 1_000_000))
    stale_result = capture(stale)
    if stale_result.get("reason") != "transcript-stale":
        fail("transcript path-safety stale", str(stale_result))

    # An ancestor symlink below HOME must not be traversed.
    transcript_symlink = setup("transcript-symlink")
    symlink_home = transcript_symlink["home"]
    assert isinstance(symlink_home, Path)
    source_gemini = symlink_home / ".gemini"
    outside_gemini = source_gemini.with_name("outside-gemini")
    os.replace(source_gemini, outside_gemini)
    os.symlink(outside_gemini, source_gemini)
    symlink_result = capture(transcript_symlink)
    if symlink_result.get("reason") != "transcript-symlink":
        fail("transcript path-safety transcript symlink", str(symlink_result))

    # A pre-existing .raw symlink is rejected before raw/log reads and cannot
    # attract the final sidecar outside the artifact root.
    evidence_symlink = setup("evidence-symlink")
    symlink_evidence = evidence_symlink["evidence"]
    assert isinstance(symlink_evidence, Path)
    outside_evidence = symlink_evidence.with_name("outside-raw")
    os.replace(symlink_evidence, outside_evidence)
    os.symlink(outside_evidence, symlink_evidence)
    evidence_result = capture(evidence_symlink)
    if evidence_result.get("reason") != "evidence-dir-symlink":
        fail("transcript path-safety evidence symlink", str(evidence_result))
    if (outside_evidence / "capture.agy-final.md").exists():
        fail("transcript path-safety evidence symlink", "sidecar escaped to symlink target")

    # Materialization applies the same no-follow rule to a destination parent.
    artifact_symlink = setup("artifact-symlink")
    artifact_root = artifact_symlink["root"]
    artifact_evidence = artifact_symlink["evidence"]
    assert isinstance(artifact_root, Path) and isinstance(artifact_evidence, Path)
    source = artifact_evidence / "source.md"
    source.write_text("sidecar bytes", encoding="utf-8")
    outside_artifact = artifact_root / "outside-artifact"
    outside_artifact.mkdir()
    artifact_parent = artifact_root / "nested"
    os.symlink(outside_artifact, artifact_parent)
    bad_materialize = agy_transcript.materialize_artifact(
        artifact_root=artifact_root,
        source_path=source,
        artifact_path=artifact_parent / "artifact.md",
        normalize_gemini_fences=False,
    )
    if bad_materialize.get("materialized") or (outside_artifact / "artifact.md").exists():
        fail("transcript path-safety artifact symlink", str(bad_materialize))

    # Swap the artifact parent after both source and destination directory FDs
    # have been opened. The atomic rename path must revalidate and refuse to
    # write into either the moved directory or the new symlink target.
    artifact_swap = setup("artifact-swap")
    swap_root = artifact_swap["root"]
    swap_evidence = artifact_swap["evidence"]
    assert isinstance(swap_root, Path) and isinstance(swap_evidence, Path)
    swap_source = swap_evidence / "source-for-swap.md"
    swap_source.write_text("sidecar bytes", encoding="utf-8")
    swap_parent = swap_root / "nested"
    swap_parent.mkdir()
    moved_parent = swap_root / "moved-nested"
    external_parent = swap_root / "external-nested"
    external_parent.mkdir()
    original_safe_read = agy_transcript._read_regular_at
    artifact_swap_state = {"done": False}

    def swap_after_source_read(directory, name, max_bytes, **kwargs):
        result = original_safe_read(directory, name, max_bytes, **kwargs)
        if name == "source-for-swap.md" and not artifact_swap_state["done"]:
            os.replace(swap_parent, moved_parent)
            os.symlink(external_parent, swap_parent)
            artifact_swap_state["done"] = True
        return result

    agy_transcript._read_regular_at = swap_after_source_read
    try:
        swapped_materialize = agy_transcript.materialize_artifact(
            artifact_root=swap_root,
            source_path=swap_source,
            artifact_path=swap_parent / "artifact.md",
            normalize_gemini_fences=False,
        )
    finally:
        agy_transcript._read_regular_at = original_safe_read
    if (
        not artifact_swap_state["done"]
        or swapped_materialize.get("materialized")
        or (moved_parent / "artifact.md").exists()
        or (external_parent / "artifact.md").exists()
    ):
        fail("transcript path-safety artifact swap", str(swapped_materialize))
    if swap_parent.is_symlink():
        swap_parent.unlink()
    os.replace(moved_parent, swap_parent)

    # Swap the transcript name only after its descriptor has been opened. The
    # final fstatat identity check must reject it rather than accepting a
    # filename rebound underneath the reader.
    replacement = setup("transcript-replaced")
    replacement_transcript = replacement["transcript"]
    assert isinstance(replacement_transcript, Path)
    replacement_file = replacement_transcript.with_name("replacement.jsonl")
    replacement_file.write_bytes(replacement_transcript.read_bytes())
    transcript_inode = replacement_transcript.stat().st_ino
    original_read = agy_transcript.os.read
    replacement_state = {"done": False}

    def replace_on_transcript_read(fd: int, count: int) -> bytes:
        if not replacement_state["done"] and os.fstat(fd).st_ino == transcript_inode:
            os.replace(replacement_file, replacement_transcript)
            replacement_state["done"] = True
        return original_read(fd, count)

    agy_transcript.os.read = replace_on_transcript_read
    try:
        replaced_result = capture(replacement)
    finally:
        agy_transcript.os.read = original_read
    if (
        not replacement_state["done"]
        or replaced_result.get("reason") != "transcript-replaced-after-open"
    ):
        fail("transcript path-safety replacement", str(replaced_result))

    # Swap .raw after its FD chain is open, but before sidecar creation. The
    # revalidation must fail and writes must stay out of both the moved and
    # external directories.
    evidence_swap = setup("evidence-swap")
    swap_evidence = evidence_swap["evidence"]
    assert isinstance(swap_evidence, Path)
    moved_evidence = swap_evidence.with_name("moved-raw")
    external_evidence = swap_evidence.with_name("external-raw")
    external_evidence.mkdir()
    original_validate = agy_transcript._validate_terminal
    swap_state = {"done": False}

    def swap_before_sidecar(*args, **kwargs):
        if not swap_state["done"]:
            os.replace(swap_evidence, moved_evidence)
            os.symlink(external_evidence, swap_evidence)
            swap_state["done"] = True
        return original_validate(*args, **kwargs)

    agy_transcript._validate_terminal = swap_before_sidecar
    try:
        swap_result = capture(evidence_swap)
    finally:
        agy_transcript._validate_terminal = original_validate
    if (
        not swap_state["done"]
        or swap_result.get("reason") != "sidecar-parent-ancestor-replaced"
        or (moved_evidence / "capture.agy-final.md").exists()
        or (external_evidence / "capture.agy-final.md").exists()
    ):
        fail("transcript path-safety evidence swap", str(swap_result))
    if swap_evidence.is_symlink():
        swap_evidence.unlink()
    os.replace(moved_evidence, swap_evidence)

    passed("transcript-final: fd-relative symlink, stale, replacement, and swap guards fail closed")


def case_transcript_final_sidecar(tmp: Path, agy_bin: Path) -> None:
    """A multiplexed AGY stream may promote only its bound terminal response."""
    reviews = tmp / "transcript-final" / "reviews"
    home = tmp / "transcript-final" / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    receipt = reviews / "receipt-inventory.yaml"
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="multiplexed_final",
        extra_env={"HOME": str(home), "PYTHONPATH": PYTHON_SITE},
        test_mode=False,
        use_path_binary=True,
        extra_args=[
            "--append-receipt", str(receipt.relative_to(ROOT)),
            "--phase", "B.1",
            "--template-id", "03-review-board-peer",
            "--template-version", "v1.10.2",
        ],
    )
    if proc.returncode != 0:
        fail("transcript-final wrapper exit", f"expected zero, got {proc.returncode}", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail("transcript-final result", "expected one result row", proc)
    problems: list[str] = []
    if entry.get("status") != "completed":
        problems.append(f"status={entry.get('status')!r}")
    if entry.get("artifact_source") != "agy_transcript_final":
        problems.append(f"source={entry.get('artifact_source')!r}")
    if entry.get("agy_transcript_final_protocol") != "agy-transcript-final-v1":
        problems.append("protocol missing")
    if entry.get("agy_transcript_final_phase") != "B.1":
        problems.append(f"phase={entry.get('agy_transcript_final_phase')!r}")
    if entry.get("agy_transcript_binding_protocol") != "agy-transcript-binding-v1":
        problems.append("binding protocol missing")
    if entry.get("agy_transcript_planner_response_count") != 5:
        problems.append(f"planner count={entry.get('agy_transcript_planner_response_count')!r}")
    raw_path = ROOT / str(entry.get("raw_output_path") or "")
    final_path = ROOT / str(entry.get("agy_transcript_final_path") or "")
    binding_path = ROOT / str(entry.get("agy_transcript_binding_path") or "")
    log_path = ROOT / str(entry.get("agy_log_path") or "")
    binding_bytes = b""
    binding_doc: dict | None = None
    if not binding_path.is_file() or not str(entry.get("agy_transcript_binding_sha256") or "").startswith("sha256:"):
        problems.append("binding path or hash missing")
    else:
        binding_bytes = binding_path.read_bytes()
        if entry.get("agy_transcript_binding_sha256") != "sha256:" + hashlib.sha256(binding_bytes).hexdigest():
            problems.append("binding hash mismatch")
        try:
            parsed_binding = json.loads(binding_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            problems.append("binding is not UTF-8 JSON")
        else:
            if not isinstance(parsed_binding, dict):
                problems.append("binding is not an object")
            else:
                binding_doc = parsed_binding
                for key, expected in {
                    "protocol": "agy-transcript-binding-v1",
                    "capture_source": "wrapper-owned-agy-log-v1",
                    "intent_phase": "B.1",
                    "receipt_phase": "B.1",
                    "raw_output_path": entry.get("raw_output_path"),
                    "terminal_sidecar_path": entry.get("agy_transcript_final_path"),
                    "agy_log_path": entry.get("agy_log_path"),
                    "capture_log_sha256": entry.get("agy_transcript_capture_log_sha256"),
                }.items():
                    if binding_doc.get(key) != expected:
                        problems.append(f"binding {key}={binding_doc.get(key)!r}")
    if entry.get("agy_transcript_capture_log_sha256") != entry.get("agy_log_hash"):
        problems.append("capture-time AGY log hash differs from binding-time log hash")
    if not log_path.is_file():
        problems.append("AGY log missing")
    if not raw_path.is_file() or not final_path.is_file():
        problems.append("raw or final sidecar missing")
    else:
        raw_bytes = raw_path.read_bytes()
        final_bytes = final_path.read_bytes()
        if not raw_bytes.startswith(b"I will inspect") or not raw_bytes.endswith(final_bytes + b"\n"):
            problems.append("raw/final suffix reconstruction not preserved")
        if artifact.read_bytes() != final_bytes:
            problems.append("artifact was not copied exactly from terminal sidecar")
        if raw_bytes == final_bytes:
            problems.append("raw multiplexed transport was overwritten")
    if not receipt.is_file():
        problems.append("completed terminal-sidecar dispatch did not append receipt")
    if problems:
        fail("transcript-final wrapper", "; ".join(problems), proc)

    # CI must only need committed raw evidence and the sidecar. Remove the
    # host transcript tree before re-verification to prove it is never read.
    shutil.rmtree(home, ignore_errors=True)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("transcript-final verifier", "portable sidecar evidence must verify without HOME transcript", verify_proc)

    # Result tampering must not repurpose an ordinary raw path as a terminal
    # sidecar or evade its independently hash-bound provenance.
    bad = yaml.safe_load(yaml.safe_dump(yaml.safe_load(result.read_text())))
    bad["results"][0]["agy_transcript_final_sha256"] = "sha256:" + ("0" * 64)
    bad_result = reviews / "bad-terminal-hash-result.yaml"
    write(bad_result, yaml.safe_dump(bad, sort_keys=False))
    bad_verify = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent.relative_to(ROOT)), "--result", str(bad_result.relative_to(ROOT)), "--require-complete"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if bad_verify.returncode == 0 or "sidecar hash mismatch" not in bad_verify.stdout:
        fail("transcript-final forged sidecar hash", "verifier must reject a forged terminal hash", bad_verify)

    # The terminal phase is intent-owned. Editing the result alone cannot
    # retarget the F35 contract, even while all captured sidecar bytes remain
    # unchanged and hash-valid.
    phase_bad = yaml.safe_load(yaml.safe_dump(yaml.safe_load(result.read_text())))
    phase_bad["results"][0]["agy_transcript_final_phase"] = "D.5"
    phase_bad_result = reviews / "bad-terminal-phase-result.yaml"
    write(phase_bad_result, yaml.safe_dump(phase_bad, sort_keys=False))
    phase_bad_verify = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent.relative_to(ROOT)), "--result", str(phase_bad_result.relative_to(ROOT)), "--require-complete"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if phase_bad_verify.returncode == 0 or "independently authored dispatch-intent phase" not in phase_bad_verify.stdout:
        fail("transcript-final forged result phase", "verifier must reject result-only phase retargeting", phase_bad_verify)

    # Re-hashing a tampered binding in the result must not permit an unknown
    # binding source/schema. This proves the verifier validates content, not
    # just a result-controlled digest.
    assert binding_doc is not None and binding_bytes
    binding_bad_doc = dict(binding_doc)
    binding_bad_doc["unknown_source_field"] = True
    binding_bad_bytes = (
        json.dumps(binding_bad_doc, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("utf-8")
    binding_path.write_bytes(binding_bad_bytes)
    binding_bad_result_doc = yaml.safe_load(yaml.safe_dump(yaml.safe_load(result.read_text())))
    binding_bad_result_doc["results"][0]["agy_transcript_binding_sha256"] = (
        "sha256:" + hashlib.sha256(binding_bad_bytes).hexdigest()
    )
    binding_bad_result = reviews / "bad-binding-schema-result.yaml"
    write(binding_bad_result, yaml.safe_dump(binding_bad_result_doc, sort_keys=False))
    binding_bad_verify = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent.relative_to(ROOT)), "--result", str(binding_bad_result.relative_to(ROOT)), "--require-complete"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if binding_bad_verify.returncode == 0 or "binding schema is not exact" not in binding_bad_verify.stdout:
        fail("transcript-final unknown binding schema", "verifier must reject a re-hashed unknown binding field", binding_bad_verify)
    binding_path.write_bytes(binding_bytes)

    # The capture-local AGY log is part of the same portable evidence chain.
    # Altering it after capture must fail from its result-bound hash before any
    # host transcript is consulted.
    log_bytes = log_path.read_bytes()
    log_path.write_bytes(log_bytes + b"\nforged post-capture log suffix\n")
    log_bad_result = reviews / "bad-agy-log-result.yaml"
    write(log_bad_result, yaml.safe_dump(yaml.safe_load(yaml.safe_dump(yaml.safe_load(result.read_text()))), sort_keys=False))
    log_bad_verify = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent.relative_to(ROOT)), "--result", str(log_bad_result.relative_to(ROOT)), "--require-complete"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if log_bad_verify.returncode == 0 or "log hash mismatch" not in log_bad_verify.stdout:
        fail("transcript-final forged AGY log", "verifier must reject a mutated capture-local AGY log", log_bad_verify)
    log_path.write_bytes(log_bytes)
    passed("transcript-final: raw transport is preserved and a bound terminal sidecar verifies portably")

    for mode in (
        "multiplexed_missing_marker",
        "multiplexed_reconstruction_mismatch",
        "multiplexed_terminal_tools",
        "multiplexed_terminal_not_last",
        "multiplexed_bad_frontmatter",
        "multiplexed_multiple_final_candidates",
        "multiplexed_ambiguous_final_candidates",
    ):
        bad_reviews = tmp / mode / "reviews"
        bad_home = tmp / mode / "home"
        bad_intent, bad_result, bad_prompt, bad_artifact = make_intent(bad_reviews)
        bad_proc = invoke_wrapper(
            intent=bad_intent,
            result=bad_result,
            prompt=bad_prompt,
            artifact=bad_artifact,
            agy_bin=agy_bin,
            mode=mode,
            extra_env={"HOME": str(bad_home), "PYTHONPATH": PYTHON_SITE},
            extra_args=["--phase", "B.1"],
        )
        data = yaml.safe_load(bad_result.read_text()) if bad_result.is_file() else {}
        row = (data or {}).get("results", [None])[0]
        if bad_proc.returncode == 0 or not isinstance(row, dict) or row.get("status") == "completed":
            fail(f"{mode} fail closed", "invalid transcript must not produce a completed review", bad_proc)
        if row.get("artifact_source") == "agy_transcript_final" or row.get("agy_transcript_final_path"):
            fail(f"{mode} no-promotion", "invalid transcript must not emit a terminal sidecar", bad_proc)
        if mode in {"multiplexed_multiple_final_candidates", "multiplexed_ambiguous_final_candidates"} and "terminal-response-ambiguous" not in bad_proc.stderr:
            fail(f"{mode} ambiguity reason", "multiple terminal candidates must be diagnosed as ambiguous", bad_proc)
    passed("transcript-final: malformed binding/reconstruction/terminal/frontmatter cases fail closed")


def case_transcript_final_self_referential_authprose(
    tmp: Path,
    agy_bin: Path,
    mode: str = "multiplexed_self_referential_authprose",
) -> None:
    """Issue #198 (input-provenance) — THE LOAD-BEARING #198 FIX VERIFIER.

    A COMPLETED self-referential review whose own prose and agent-loop
    narration quote auth-failure shapes must recover as agy_transcript_final
    and never be misclassified auth-unavailable off its own review stdout.
    Before the fix, the AGY fatal-stream scan read the review stdout, matched
    the auth pattern in the reviewer's prose, forced exit_code=1, and
    suppressed the transcript-final recovery — dropping a genuine completed
    review as a provider failure.

    NON-VACUITY: this is the ONLY #198 case that exercises the inserted
    exclusion branch (`_agy_fatal_stdout=""` in dispatch-family-review.sh).
    Its stdout IS a verdict-shaped review stream, so
    agy_stdout_is_review_stream() returns true and the STDOUT contribution is
    dropped from the fatal scan. Revert the fix and
    agy_dispatch_fatal_class becomes "auth-unavailable", the wrapper exits
    non-zero, and the artifact_source assertion below fails.

    Contrast with the auth_stdout_only_startup stub mode, which is a NEGATIVE
    over-permissiveness guard and passes with or without the fix (B.1 review
    finding P2-2). Do not read that case as evidence the fix works.

    POST-BOARD CORRECTION (maintainer falsification pass, finding P1-B): this
    case only ever carried TWO prose-prefix rows, so it passed while recovery
    still depended on the bounded-preamble heuristic. The
    ``multiplexed_self_referential_authprose_narrated`` scope below is the
    non-vacuous companion: 65 narration lines, which the heuristic rejected.
    It fails against the pre-correction wrapper and passes only once
    transcript-final capture is attempted BEFORE the fatal-stream scan.

    ROUND-2 POST-BOARD CORRECTION (maintainer falsification RE-review, finding
    P1-B): round 1 moved the probe ahead of the AUTH/fatal-stream scan only. The
    stdout 429 scan still ran first and the probe's `primary_detected_429` guard
    then returned early, so the ``..._narrated_429`` scope — the SAME securely
    bindable review with one ``HTTP 429 rate limit exceeded`` line added to its
    prose — reported ``fallback_reason=429_no_fallback_for_agy_substrate``,
    ``agy_dispatch_fatal_class=auth-unavailable`` and
    ``agy_transcript_final_path=null``. It fails against the round-1 wrapper and
    passes only once capture is attempted before EVERY stdout-derived
    provider-failure classification. Its preservation twin is
    ``case_genuine_429_unbindable_still_fatal``."""
    scope = "transcript-final-authprose"
    if mode.endswith("_429"):
        scope = "transcript-final-authprose-narrated-429"
    elif mode != "multiplexed_self_referential_authprose":
        scope = "transcript-final-authprose-narrated"
    label = scope
    reviews = tmp / scope / "reviews"
    home = tmp / scope / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode=mode,
        extra_env={"HOME": str(home), "PYTHONPATH": PYTHON_SITE},
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail(f"{label} wrapper exit", f"expected zero, got {proc.returncode}", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail(f"{label} result", "expected one result row", proc)
    problems: list[str] = []
    if entry.get("status") != "completed":
        problems.append(f"status={entry.get('status')!r} (auth-shaped review prose must not fail the review)")
    if entry.get("artifact_source") != "agy_transcript_final":
        problems.append(f"source={entry.get('artifact_source')!r} (expected agy_transcript_final recovery)")
    if entry.get("agy_dispatch_fatal_class") == "auth-unavailable":
        problems.append("review prose was misclassified as an auth-unavailable provider failure")
    if entry.get("agy_dispatch_fatal_class"):
        problems.append(f"unexpected fatal class {entry.get('agy_dispatch_fatal_class')!r} on a completed review")
    if "agy auth login" in proc.stderr:
        problems.append("a completed self-referential review must not recommend auth login")
    # The recovered artifact must be the reviewer's prose (proving a REVIEW was
    # recovered), not an empty/failure surface.
    if artifact.is_file():
        body = artifact.read_text(encoding="utf-8", errors="replace")
        if "authentication required" not in body or "## Verdict" not in body:
            problems.append("recovered artifact is not the self-referential review prose")
        if mode.endswith("_429") and "HTTP 429 rate limit exceeded" not in body:
            problems.append(
                "round-2 P1-B: the recovered artifact does not contain the 429 "
                "prose, so this case is not exercising the 429 path"
            )
    else:
        problems.append("recovered artifact missing")
    if mode.endswith("_429"):
        # ROUND-2 finding P1-B. The 429 shape must be classified as review
        # CONTENT, not as a throttle of this dispatch.
        if entry.get("fallback_reason") not in (None, "none"):
            problems.append(
                f"fallback_reason={entry.get('fallback_reason')!r} — review prose "
                "quoting a 429 must not trigger the capacity path"
            )
        if entry.get("wrapper_429_classification") not in (None, "none"):
            problems.append(
                f"wrapper_429_classification={entry.get('wrapper_429_classification')!r} "
                "on a completed, securely bound review"
            )
        for att in entry.get("fallback_attempts") or []:
            if att.get("detected_429") is True:
                problems.append(
                    "attempt recorded detected_429=true from the reviewer's own "
                    "prose after a successful terminal binding"
                )
        if not entry.get("agy_transcript_final_path"):
            problems.append(
                "agy_transcript_final_path is empty — the securely bound terminal "
                "transcript was not captured"
            )
        # NON-VACUITY: the raw stdout must genuinely match the wrapper's 429
        # pattern, or the row never reaches the scan this fix reorders.
        _raw_rel_429 = str(entry.get("raw_output_path") or "")
        _raw_file_429 = ROOT / _raw_rel_429 if _raw_rel_429 else None
        if not _raw_file_429 or not _raw_file_429.is_file():
            problems.append("429 non-vacuity: raw stdout capture not found")
        elif not re.search(
            r"(^|[^0-9])429([^0-9]|$)|too many requests|rate.?limit|quota.?exceeded|RESOURCE_EXHAUSTED",
            _raw_file_429.read_text(encoding="utf-8", errors="replace"),
            re.IGNORECASE,
        ):
            problems.append(
                "429 non-vacuity: raw stdout does not match the wrapper's "
                "M5_429_PATTERN, so the stdout 429 scan was never reached"
            )
    if mode.endswith("_narrated") or mode.endswith("_narrated_429"):
        # NON-VACUITY (post-board finding P1-B). Two independent properties must
        # hold, or this case stops isolating the ORDERING defect:
        #   1. the leading narration genuinely exceeds the 64-nonblank-line cap
        #      the pre-correction review-stream heuristic depended on; and
        #   2. the TEXT predicate cannot rescue this stdout even after the
        #      companion #217 correction (it is ambiguous by construction), so
        #      the recovery asserted above can only have come from the securely
        #      bound STRUCTURED transcript reached before the fatal-stream scan.
        raw_rel = str(entry.get("raw_output_path") or "")
        raw_file = ROOT / raw_rel if raw_rel else None
        if not raw_file or not raw_file.is_file():
            problems.append("narrated non-vacuity: raw stdout capture not found")
        else:
            raw_text = raw_file.read_text(encoding="utf-8", errors="replace")
            head = raw_text.split("---\n", 1)[0]
            nonblank = len([ln for ln in head.splitlines() if ln.strip()])
            if nonblank <= 64:
                problems.append(
                    "narrated non-vacuity: leading narration must exceed the "
                    f"64-nonblank-line preamble cap (got {nonblank})"
                )
            if strip_bounded_leading_preamble(
                raw_text, max_lines=64, max_chars=6000
            )[1].get("preamble_stripped"):
                problems.append(
                    "narrated non-vacuity: the pre-correction 64/6000 caps "
                    "already accepted this stdout"
                )
            _st, _meta = strip_bounded_leading_preamble(raw_text, require_h1=True)
            if _meta.get("preamble_stripped"):
                problems.append(
                    "narrated non-vacuity: the TEXT predicate still recovers this "
                    "stdout, so the case does not isolate the ordering fix "
                    f"(reason={_meta.get('preamble_strip_reason')!r})"
                )
    if problems:
        fail(label, "; ".join(problems), proc)
    shutil.rmtree(home, ignore_errors=True)
    passed(f"{label}: completed review recovered, not misclassified auth-unavailable")


def case_stderr_429_not_withdrawn(tmp: Path, agy_bin: Path) -> None:
    """Issue #198 ROUND-2 finding P1-B — WITHDRAWAL-SCOPE guard.

    The reviewer's requirement is that a successful terminal binding withdraw
    only STDOUT from the 429 scan, while stderr and the wrapper-owned log keep
    being scanned. This case pins that boundary: the review IS securely bindable
    (same stdout as the ``..._narrated_429`` recovery case, minus the 429 prose)
    but the throttle arrives on STDERR. The truthful capacity class must win and
    nothing may be recovered.

    Mechanically this holds because `attempt_detects_capacity_429` runs on stderr
    BEFORE `agy_probe_transcript_final`, and the probe's `primary_detected_429`
    guard — which at that call site can only have been set from stderr — returns
    early. FORWARD guard, not a fix verifier: it fails if a future change lets a
    bind suppress a stderr- or log-borne throttle.
    """
    label = "stderr-429-not-withdrawn"
    reviews = tmp / label / "reviews"
    home = tmp / label / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="multiplexed_self_referential_authprose_narrated_stderr429",
        extra_env={"HOME": str(home), "PYTHONPATH": PYTHON_SITE},
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", "expected non-zero for a stderr-borne throttle", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail(f"{label} result", "expected one result row", proc)
    problems: list[str] = []
    if entry.get("fallback_reason") != "429_no_fallback_for_agy_substrate":
        problems.append(
            f"fallback_reason={entry.get('fallback_reason')!r} — a stderr 429 must "
            "keep the truthful capacity class even when the review is bindable"
        )
    if entry.get("artifact_source") == "agy_transcript_final":
        problems.append("a stderr-borne throttle was laundered into a recovery")
    if entry.get("agy_transcript_final_path"):
        problems.append(
            f"agy_transcript_final_path={entry.get('agy_transcript_final_path')!r} — "
            "the probe must not run once stderr shows a throttle"
        )
    attempts = entry.get("fallback_attempts") or []
    if not attempts or attempts[0].get("detected_429") is not True:
        problems.append("the stderr 429 was not recorded on the attempt")
    if problems:
        fail(label, "; ".join(problems), proc)
    shutil.rmtree(home, ignore_errors=True)
    passed(f"{label}: a bind withdraws only stdout; stderr throttles still win")


def case_genuine_429_unbindable_still_fatal(tmp: Path, agy_bin: Path) -> None:
    """Issue #198 ROUND-2 finding P1-B — THE PRESERVATION DIRECTION.

    The companion to ``multiplexed_self_referential_authprose_narrated_429``.
    Moving the transcript-final probe ahead of the stdout 429 scan must NOT make
    real throttles recoverable. A GENUINE rate limit — 429 text emitted into the
    dispatch stream with no corresponding planner response — must still fail with
    the truthful capacity class.

    Why it cannot bind, structurally rather than by assertion: the probe
    delegates to scripts/_lib/agy_transcript.py, which reconstructs raw stdout
    from the transcript's planner responses and requires an EXACT match. A
    throttle line that never appears in the transcript breaks that
    reconstruction, so ``agy_transcript_final_probe_ok`` stays 0, nothing
    withdraws stdout from the 429 scan, and the classification survives. A bind
    is possible only when the 429 text is itself part of the model's securely
    bound review content — which is exactly the ``_429`` recovery case.

    This case is NOT a fix verifier — it passes with or without the round-2
    reordering, because the pre-correction order also reached the 429 scan. Its
    value is FORWARD: it fails if the probe is ever allowed to withdraw stdout
    (or stderr, or the log) from the capacity classification without a
    successful secure bind. ``case_stdout_429`` covers the no-transcript
    variant; this one covers the harder shape where a conversation and a
    transcript DO exist, so the probe genuinely runs and genuinely refuses.
    """
    label = "genuine-429-unbindable"
    reviews = tmp / label / "reviews"
    home = tmp / label / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="multiplexed_genuine_429_unbindable",
        extra_env={"HOME": str(home), "PYTHONPATH": PYTHON_SITE},
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", "expected non-zero for a genuine throttle", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail(f"{label} result", "expected one result row", proc)
    problems: list[str] = []
    if entry.get("status") != "failed":
        problems.append(f"status={entry.get('status')!r} (expected failed)")
    if entry.get("fallback_reason") != "429_no_fallback_for_agy_substrate":
        problems.append(
            f"fallback_reason={entry.get('fallback_reason')!r} (expected "
            "429_no_fallback_for_agy_substrate — a genuine throttle must keep the "
            "truthful capacity class)"
        )
    attempts = entry.get("fallback_attempts") or []
    if len(attempts) != 1:
        problems.append(f"expected exactly 1 attempt (no fallback), got {len(attempts)}")
    elif attempts[0].get("detected_429") is not True:
        problems.append(
            f"attempt detected_429={attempts[0].get('detected_429')!r} — the stdout "
            "429 scan must still be in force when no terminal transcript binds"
        )
    if entry.get("artifact_source") == "agy_transcript_final":
        problems.append(
            "a genuine throttle was laundered into an agy_transcript_final recovery"
        )
    if entry.get("agy_transcript_final_path"):
        problems.append(
            f"agy_transcript_final_path={entry.get('agy_transcript_final_path')!r} — "
            "nothing may bind when raw reconstruction mismatches"
        )
    if problems:
        fail(label, "; ".join(problems), proc)
    shutil.rmtree(home, ignore_errors=True)
    passed(f"{label}: genuine throttle still fails with the truthful 429 class")


def case_auth_status_log_isolation(tmp: Path, agy_bin: Path) -> None:
    """Auth-status output cannot pollute print transcript marker evidence."""
    reviews = tmp / "auth-status-log-isolation" / "reviews"
    home = tmp / "auth-status-log-isolation" / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="multiplexed_auth_log_isolated",
        extra_env={"HOME": str(home), "PYTHONPATH": PYTHON_SITE},
        test_mode=False,
        use_path_binary=True,
    )
    if proc.returncode != 0:
        fail("auth-status log isolation wrapper exit", f"expected zero, got {proc.returncode}", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail("auth-status log isolation result", "expected one result row", proc)
    capture_id = str(entry.get("capture_id") or "")
    dispatch_log = ROOT / str(entry.get("agy_log_path") or "")
    auth_log = dispatch_log.parent / f"{capture_id}.agy-auth.log"
    auth_conversation = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
    problems: list[str] = []
    if entry.get("status") != "completed" or entry.get("artifact_source") != "agy_transcript_final":
        problems.append(f"unexpected completed transcript-final result: {entry!r}")
    if entry.get("agy_auth_state") != "OBSERVABLE":
        problems.append(f"auth state={entry.get('agy_auth_state')!r}")
    if not auth_log.is_file():
        problems.append("separate auth-status log was not written")
    elif auth_conversation not in auth_log.read_text(encoding="utf-8"):
        problems.append("auth-status conversation-shaped marker missing from auth log")
    if not dispatch_log.is_file():
        problems.append("print-dispatch log missing")
    else:
        dispatch_text = dispatch_log.read_text(encoding="utf-8")
        if auth_conversation in dispatch_text:
            problems.append("auth-status marker leaked into print-dispatch log")
        if dispatch_text.count("Created conversation ") != 1:
            problems.append("print-dispatch log did not retain exactly one conversation marker")
    if problems:
        fail("auth-status log isolation", "; ".join(problems), proc)

    # Portability still relies only on the print log + sidecar, never HOME or
    # the diagnostic auth-status stream.
    shutil.rmtree(home, ignore_errors=True)
    verify_proc = subprocess.run(
        [
            "bash", str(VERIFY),
            "--intent", str(intent.relative_to(ROOT)),
            "--result", str(result.relative_to(ROOT)),
            "--require-complete",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if verify_proc.returncode != 0:
        fail("auth-status log isolation verifier", "separated print log must verify portably", verify_proc)
    passed("transcript-final: auth-status log is isolated from print conversation markers")


def case_log_replacement_after_capture(tmp: Path, agy_bin: Path) -> None:
    """A log replacement between secure capture and binding fails closed."""
    reviews = tmp / "capture-log-replacement" / "reviews"
    home = tmp / "capture-log-replacement" / "home"
    intent, result, prompt, artifact = make_intent(reviews)
    hook = tmp / "replace-agy-log-after-capture.sh"
    write_executable(
        hook,
        """#!/usr/bin/env bash
set -euo pipefail
target="$1"
replacement="${target}.replacement"
printf '%s\\n' 'Created conversation 99999999-8888-4777-8666-555555555555' >"$replacement"
printf '%s\\n' 'Print mode: conversation=99999999-8888-4777-8666-555555555555, replaced after capture' >>"$replacement"
mv -f "$replacement" "$target"
""",
    )
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="multiplexed_final",
        extra_env={
            "HOME": str(home),
            "PYTHONPATH": PYTHON_SITE,
            "LLM_DEV_TEST_AGY_AFTER_CAPTURE_HOOK": str(hook),
        },
    )
    if proc.returncode == 0:
        fail("capture-log replacement wrapper exit", "replacement must fail closed", proc)
    entry = (yaml.safe_load(result.read_text()) or {}).get("results", [None])[0]
    if not isinstance(entry, dict):
        fail("capture-log replacement result", "expected a failed result row", proc)
    raw_path = ROOT / str(entry.get("raw_output_path") or "")
    binding_path = raw_path.parent / f"{entry.get('capture_id')}.agy-binding.json"
    problems: list[str] = []
    if entry.get("status") == "completed":
        problems.append("replaced log was marked completed")
    if entry.get("agy_transcript_binding_path"):
        problems.append("binding was written after capture-log replacement")
    if binding_path.exists():
        problems.append("binding file exists after capture-log replacement")
    if entry.get("agy_transcript_capture_log_sha256") == entry.get("agy_log_hash"):
        problems.append("result did not preserve distinct capture and later log hashes")
    if "AGY transcript-final dispatch log changed after secure capture" not in proc.stderr:
        problems.append("missing capture-to-binding mismatch diagnostic")
    if problems:
        fail("capture-log replacement", "; ".join(problems), proc)
    passed("transcript-final: replacement between secure capture and binding fails closed")


def case_round2_prompt_artifact_path_drift(tmp: Path, agy_bin: Path) -> None:
    reviews = tmp / "round2-path-drift" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="prompt_file_reference_required",
        extra_args=[
            "--append-receipt", str((reviews / "receipt-inventory.yaml").relative_to(ROOT)),
            "--phase", "B.1",
            "--template-id", "03-review-board-peer",
            "--template-version", "v1.10.1",
            "--round", "2",
        ],
    )
    if proc.returncode != 64:
        fail("round2 artifact-path drift exit", f"expected exit 64, got {proc.returncode}", proc)
    if "prompt-artifact-path-drift" not in proc.stderr:
        fail(
            "round2 artifact-path drift diagnostic",
            "expected prompt-artifact-path-drift in stderr",
            proc,
        )
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if data.get("results"):
            fail("round2 artifact-path drift no-result", "preflight must not append a result", proc)
    passed("round2 prompt preflight: stale artifact paths fail before dispatch")


def case_version_incompatible_preflight(
    tmp: Path,
    agy_bin: Path,
    mode: str,
    label: str,
) -> None:
    """Unsupported stable/prerelease/malformed versions halt before auth/model dispatch."""
    reviews = tmp / mode / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    marker = tmp / f"{mode}-auth-status.marker"
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode=mode,
        extra_env={"AGY_AUTH_STATUS_CALLED_MARKER": str(marker)},
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", "expected non-zero preflight halt", proc)
    if "agy-version-incompatible" not in proc.stderr:
        fail(f"{label} diagnostic", "expected agy-version-incompatible", proc)
    if marker.exists():
        fail(f"{label} auth order", "version preflight must halt before agy auth status", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail(f"{label} no-result", "version preflight must not append a result", proc)
    passed(f"{label}: AGY version preflight halts before dispatch")


def case_cli_probe_version_incompatible(tmp: Path, agy_bin: Path) -> None:
    """The operator probe must expose the same fail-closed version floor."""
    install_cli_probe_stubs(agy_bin.parent)
    marker = tmp / "cli-probe-version-incompatible-auth-status.marker"
    env = os.environ.copy()
    env["AGY_FIXTURE_MODE"] = "version_incompatible"
    env["AGY_AUTH_STATUS_CALLED_MARKER"] = str(marker)
    env["PATH"] = f"{agy_bin.parent}{os.pathsep}{env.get('PATH', '')}"
    proc = subprocess.run(
        ["bash", str(CLI_PROBE)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        fail("cli-probe version-incompatible exit", "expected non-zero halt", proc)
    if "agy-version-incompatible" not in combined or "agy_status=version_incompatible" not in combined:
        fail("cli-probe version-incompatible diagnosis", "expected explicit AGY version floor diagnosis", proc)
    if "| `--print @file` contract | INCOMPATIBLE |" not in proc.stdout:
        fail("cli-probe version-incompatible contract row", "expected incompatible @file contract row", proc)
    if marker.exists() or "NOT_RUN_VERSION_INCOMPATIBLE" not in proc.stdout:
        fail("cli-probe version-incompatible auth order", "incompatible AGY must skip auth status", proc)
    passed("cli-probe: AGY <1.1.1 is version-incompatible")


def case_prompt_file_mutation_rejected(tmp: Path, agy_bin: Path) -> None:
    """A worker-side prompt mutation cannot retain strict-P3 receipt provenance."""
    reviews = tmp / "prompt-file-mutation" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    receipt = reviews / "receipt-inventory.yaml"
    original_sha256 = "sha256:" + hashlib.sha256(prompt.read_bytes()).hexdigest()
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="prompt_file_mutates",
        test_mode=False,
        use_path_binary=True,
        extra_args=[
            "--append-receipt", str(receipt.relative_to(ROOT)),
            "--phase", "B.1",
            "--template-id", "03-review-board-peer",
            "--template-version", "v1.10.1",
        ],
    )
    if proc.returncode == 0:
        fail("prompt-file-mutation wrapper exit", "expected non-zero integrity failure", proc)
    if "canonical prompt changed during AGY dispatch" not in proc.stderr:
        fail("prompt-file-mutation diagnostic", "expected canonical prompt integrity diagnostic", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1 or results[0].get("status") != "failed":
        fail("prompt-file-mutation failed result", f"expected one failed result, got {results!r}", proc)
    if results[0].get("prompt_sha256") != original_sha256:
        fail("prompt-file-mutation pre-dispatch hash", "result must retain the pre-dispatch prompt hash", proc)
    if receipt.exists():
        fail("prompt-file-mutation no-receipt", "failed prompt integrity must not append a lifecycle receipt", proc)
    passed("prompt-file-mutation: changed @file prompt fails and withholds receipt")


def case_forged_snapshot_rejected(tmp: Path) -> None:
    # Construct a minimal intent+result pair with an AGY dispatch and
    # an active model_restrictions policy. The receipt records a
    # snapshot whose denied_models disagrees with the intent's policy.
    # The verifier must reject the snapshot mismatch — presence alone
    # is not enough; the fields must match the recomputed policy.
    reviews = tmp / "forged-snapshot" / "reviews"
    reviews.mkdir(parents=True, exist_ok=True)
    intent_path = reviews / "intent.yaml"
    result_path = reviews / "result.yaml"
    rel_root = reviews.relative_to(ROOT)
    intent = {
        "authoring_session_family": "codex",
        "artifact_root": str(rel_root),
        "model_restrictions": {
            "gemini": {"denied_models": ["gemini-1.5-pro-actually-denied"]},
        },
        "dispatches": [
            {
                "dispatch_id": "forged-snapshot-fixture",
                "family": "gemini",
                "role": "peer",
                "review_mode": "phase-b-spec-review",
                "expected_provider": "gemini",
                "expected_cli": "agy",
                "expected_model": "auto",
                "expected_artifact": str(rel_root / "forged.md"),
                "prompt_path": str(rel_root / ".prompts" / "forged.md"),
                "evidence_cap": "static-inspection",
                "dispatch_method": "external-cli",
                "scope": "Forged-snapshot verifier guard fixture.",
                "status": "pending",
            }
        ],
    }
    write(intent_path, yaml.safe_dump(intent, sort_keys=False))
    forged_result = {
        "results": [
            {
                "dispatch_id": "forged-snapshot-fixture",
                "family": "gemini",
                "execution_provider": "gemini",
                "execution_cli": "agy",
                "model_id": "auto",
                "resolved_model": "cli-default-unknown",
                "status": "completed",
                "dispatch_method": "external-cli",
                "credential_class": "consumer",
                "gemini_via_agy_substrate": True,
                # Snapshot disagrees with intent.model_restrictions:
                # intent denies 'gemini-1.5-pro-actually-denied' but the
                # snapshot claims an empty denied_models list (forged).
                "intent_model_restrictions": {
                    "family": "gemini",
                    "execution_cli": "agy",
                    "denied_models": [],
                    "allowed_models": [],
                    "active": False,
                },
            }
        ],
    }
    write(result_path, yaml.safe_dump(forged_result, sort_keys=False))
    proc = subprocess.run(
        ["bash", str(VERIFY), "--intent", str(intent_path), "--result", str(result_path)],
        cwd=ROOT, capture_output=True, text=True,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        fail("forged-snapshot verifier exit", "expected non-zero, got 0", proc)
    if "intent_model_restrictions.denied_models" not in combined:
        fail("forged-snapshot denied_models diagnostic",
             "expected denied_models mismatch in verifier output", proc)
    if "forged or stale snapshot" not in combined:
        fail("forged-snapshot diagnostic phrase",
             "expected 'forged or stale snapshot' phrase in verifier output", proc)
    passed("forged-snapshot: verifier rejects denied_models mismatch")


def case_expected_cli_gemini_override_for_agy_intent(
    tmp: Path,
    agy_bin: Path,
) -> None:
    # Issue #198: direct Gemini CLI override is retired. The wrapper
    # must refuse before any dispatch/result write.
    reviews = tmp / "expected-cli-gemini-override" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent,
        result=result,
        prompt=prompt,
        artifact=artifact,
        agy_bin=agy_bin,
        mode="healthy",
        expected_cli="gemini",
    )
    if proc.returncode != 64:
        fail("expected-cli-gemini-override wrapper exit",
             f"expected 64, got {proc.returncode}", proc)
    if "gemini-cli-retired" not in proc.stderr:
        fail("expected-cli-gemini-override diagnostic",
             "expected gemini-cli-retired diagnostic", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail("expected-cli-gemini-override no-result",
             "retired direct Gemini refusal must not append result", proc)
    passed("expected-cli-gemini-override: direct Gemini override is retired")


def case_literal_model_rejected(tmp: Path, agy_bin: Path) -> None:
    # AGY ignores -m/--model in v1.10.0 and has no model banner, so a
    # literal --model value cannot be enforced. The wrapper must
    # refuse with --model auto guidance BEFORE any AGY interaction.
    reviews = tmp / "literal-model" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    # --orchestrator-family=gemini lets the literal model pass P14
    # (cross-family model selection) so the test exercises the AGY-
    # specific rejection rather than the upstream P14 gate.
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy", model="gemini-1.5-pro",
        orchestrator_family="gemini",
    )
    if proc.returncode != 64:
        fail("literal-model wrapper exit", f"expected exit 64 (refusing), got {proc.returncode}", proc)
    if "requires --model auto" not in proc.stderr:
        fail("literal-model diagnostic", "expected 'requires --model auto' guidance in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if (data.get("results") or []):
            fail("literal-model no-result invariant", "literal --model refusal must not append a result entry", proc)
    passed("literal-model: refuses non-auto --model before AGY interaction")


def case_preflight_halt(tmp: Path, agy_bin: Path, mode: str, label: str,
                        expected_diag_token: str,
                        extra_env: dict[str, str] | None = None,
                        scope_id: str | None = None) -> None:
    scope = scope_id or mode
    reviews = tmp / f"preflight-{scope}" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode=mode, extra_env=extra_env,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if "expected-cli-unavailable" not in proc.stderr:
        fail(f"{label} diagnostic", "expected 'expected-cli-unavailable' in stderr", proc)
    if expected_diag_token not in proc.stderr:
        fail(f"{label} diagnostic detail", f"expected token {expected_diag_token!r} in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        results = data.get("results") or []
        if results:
            fail(f"{label} no-result invariant",
                 f"preflight halt must not append result entry, found {len(results)}", proc)
    passed(f"{label}: preflight halts before AGY invocation")


def case_dispatch_fatal_class(tmp: Path, agy_bin: Path, mode: str,
                              expected_class: str, label: str) -> None:
    reviews = tmp / f"dispatch-fatal-{mode}" / "reviews"
    intent, result, prompt, artifact = make_intent(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode=mode,
    )
    if proc.returncode == 0:
        fail(f"{label} wrapper exit", f"expected non-zero, got {proc.returncode}", proc)
    if not result.exists():
        fail(f"{label} result", "expected failed dispatch result to be written", proc)
    data = yaml.safe_load(result.read_text()) or {}
    results = data.get("results") or []
    if len(results) != 1:
        fail(f"{label} result count", f"expected 1 result entry, got {len(results)}", proc)
    entry = results[0]
    if entry.get("agy_dispatch_fatal_class") != expected_class:
        fail(
            f"{label} fatal class",
            f"expected {expected_class!r}, got {entry.get('agy_dispatch_fatal_class')!r}",
            proc,
        )
    if "agy auth login" in proc.stderr:
        fail(f"{label} auth guidance", "non-auth AGY startup class must not recommend auth login", proc)
    if expected_class == "sandbox-filesystem-denied":
        if entry.get("agy_log_file_supported") is not True:
            fail(f"{label} log support", "expected agy_log_file_supported=true", proc)
        if entry.get("agy_log_file_mitigated_normal_log_path") is not True:
            fail(f"{label} log mitigation", "expected log mitigation flag", proc)
        if not str(entry.get("agy_log_path") or "").endswith(".agy.log"):
            fail(f"{label} log path", f"expected .agy.log path, got {entry.get('agy_log_path')!r}", proc)
    passed(f"{label}: dispatch records {expected_class}")


def case_fallback_policy_allowed_rejected(tmp: Path, agy_bin: Path, label: str) -> None:
    """Issue #198: active execution_cli_fallback.allowed=true is retired."""
    reviews = tmp / f"slice5-fallback-{label}" / "reviews"
    intent, result, prompt, artifact = make_intent_with_fallback_policy(reviews)
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy",
    )
    if proc.returncode != 64:
        fail(f"{label} wrapper exit", f"expected 64, got {proc.returncode}", proc)
    if "execution_cli_fallback.allowed=true is retired" not in proc.stderr:
        fail(f"{label} diagnostic", "expected retired fallback policy diagnostic", proc)
    if result.exists() and (yaml.safe_load(result.read_text()) or {}).get("results"):
        fail(f"{label} no-result invariant", "policy refusal must not append a result", proc)
    passed(f"{label}: active AGY fallback policy is rejected")


def case_slice5_invalid_policy_rejected(tmp: Path, agy_bin: Path) -> None:
    """Issue #198: any active fallback policy is rejected at arg-time."""
    reviews = tmp / "slice5-invalid-policy" / "reviews"
    intent, result, prompt, artifact = make_intent_with_fallback_policy(
        reviews,
        allowed_clis=["codex"],          # scope-creep
        allowed_reason_codes=["agy-missing"],
    )
    proc = invoke_wrapper(
        intent=intent, result=result, prompt=prompt, artifact=artifact,
        agy_bin=agy_bin, mode="healthy",
    )
    if proc.returncode != 64:
        fail("invalid-policy exit", f"expected 64, got {proc.returncode}", proc)
    if "execution_cli_fallback.allowed=true is retired" not in proc.stderr:
        fail("invalid-policy diagnostic",
             "expected retired fallback diagnostic in stderr", proc)
    if result.exists():
        data = yaml.safe_load(result.read_text()) or {}
        if data.get("results"):
            fail("invalid-policy no-result invariant",
                 "arg-time rejection must not append a result entry", proc)
    passed("invalid-policy: active fallback policy rejected at arg-time")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix=".agy-substrate-fixture-", dir=ROOT))
    try:
        agy_bin = tmp / "bin" / "agy"
        write_executable(agy_bin, AGY_STUB)

        print("::: v1.10.0 AGY substrate behavior fixture :::")
        case_cli_probe_no_auth_status_command(tmp, agy_bin)
        case_cli_probe_recovered_auth_status(tmp, agy_bin)
        case_cli_probe_version_incompatible(tmp, agy_bin)
        case_stdout_429(tmp, agy_bin)
        case_prompt_file_reference_delivery(tmp, agy_bin)
        case_prompt_file_reference_without_log(tmp, agy_bin)
        case_prompt_file_mutation_rejected(tmp, agy_bin)
        case_transient_auth_noise_recovered(tmp, agy_bin)
        case_transcript_path_safety(tmp)
        case_transcript_final_sidecar(tmp, agy_bin)
        # Issue #198 review-stream exclusion — LOAD-BEARING fix verifier.
        # Fails if the exclusion branch in dispatch-family-review.sh is
        # reverted. The paired negative guard (auth_stdout_only_startup, which
        # does NOT verify the fix) is dispatched further down.
        case_transcript_final_self_referential_authprose(tmp, agy_bin)
        # POST-BOARD CORRECTION (finding P1-B), non-vacuous companion: the same
        # completed self-referential review behind 65 narration lines, which the
        # bounded-preamble heuristic rejected. Proves recovery no longer depends
        # on preamble size — capture is attempted BEFORE the fatal-stream scan.
        case_transcript_final_self_referential_authprose(
            tmp, agy_bin, mode="multiplexed_self_referential_authprose_narrated"
        )
        # ROUND-2 POST-BOARD CORRECTION (finding P1-B), the case that matters
        # most: the SAME securely bindable review with one
        # `HTTP 429 rate limit exceeded` line in its prose. Against the round-1
        # wrapper the stdout 429 scan pre-empted the probe and this reported
        # fallback_reason=429_no_fallback_for_agy_substrate /
        # agy_dispatch_fatal_class=auth-unavailable / transcript path null.
        case_transcript_final_self_referential_authprose(
            tmp, agy_bin, mode="multiplexed_self_referential_authprose_narrated_429"
        )
        # Its preservation twin: a GENUINE throttle with a transcript present but
        # unbindable must still fail with the truthful capacity class. FORWARD
        # guard, not a fix verifier — see the case docstring.
        case_genuine_429_unbindable_still_fatal(tmp, agy_bin)
        # And the withdrawal-scope guard: a bind removes only STDOUT from the 429
        # scan — a stderr-borne throttle still wins.
        case_stderr_429_not_withdrawn(tmp, agy_bin)
        case_auth_status_log_isolation(tmp, agy_bin)
        case_log_replacement_after_capture(tmp, agy_bin)
        case_round2_prompt_artifact_path_drift(tmp, agy_bin)
        case_version_incompatible_preflight(tmp, agy_bin, "version_incompatible", "version-incompatible")
        case_version_incompatible_preflight(tmp, agy_bin, "version_prerelease", "version-prerelease")
        case_version_incompatible_preflight(tmp, agy_bin, "version_extra_component", "version-extra-component")
        case_version_incompatible_preflight(tmp, agy_bin, "version_leading_zero", "version-leading-zero")
        case_version_incompatible_preflight(tmp, agy_bin, "version_dangling_build", "version-dangling-build")
        case_preflight_halt(tmp, agy_bin, "auth_broken", "auth-broken preflight",
                            expected_diag_token="auth-unavailable")
        case_preflight_halt(tmp, agy_bin, "auth_stdout_unauth",
                            "auth-stdout-unauth preflight",
                            expected_diag_token="auth-unavailable")
        case_preflight_halt(tmp, agy_bin, "flag_drift", "flag-drift preflight",
                            expected_diag_token="--print")
        case_preflight_halt(tmp, agy_bin, "partial_drift",
                            "partial-drift preflight",
                            expected_diag_token="does not advertise --print")
        case_preflight_halt(tmp, agy_bin, "help_broken", "help-broken preflight",
                            expected_diag_token="--help")
        # Regression guard: the preflight must NOT be bypassable by any
        # ambient env var. Earlier drafts honored LLM_DEV_AGY_SKIP_PREFLIGHT=1
        # which let an inherited environment skip the F17 health check.
        # With the bypass removed, the broken stub still halts even when
        # the legacy var is set.
        case_preflight_halt(tmp, agy_bin, "auth_broken",
                            "no-env-bypass: LLM_DEV_AGY_SKIP_PREFLIGHT ignored",
                            expected_diag_token="auth-unavailable",
                            extra_env={"LLM_DEV_AGY_SKIP_PREFLIGHT": "1"},
                            scope_id="no-env-bypass")
        case_dispatch_fatal_class(
            tmp, agy_bin, "listener_blocked",
            "local-listener-blocked", "listener-bind-denial",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "sandbox_fs_denied",
            "sandbox-filesystem-denied", "sandbox-filesystem-denial",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_stdout_listener_stderr",
            "local-listener-blocked", "auth-stdout-listener-stderr-precedence",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "sandbox_stdout_listener_stderr",
            "local-listener-blocked", "sandbox-stdout-listener-stderr-precedence",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_failure_after_success",
            "auth-unavailable", "auth-failure-after-success",
        )
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_stderr_after_log_recovery",
            "auth-unavailable", "auth-stderr-after-log-recovery",
        )
        # Issue #198 review-stream exclusion — NEGATIVE GUARD (not a fix
        # verifier; see finding P2-2). A startup-auth failure that emits auth
        # text ONLY on stdout and produces no review stream must stay
        # auth-unavailable. This passes with or without the #198 exclusion,
        # because an auth-only stdout is never F35 verdict_shaped and so never
        # takes the exclusion branch. It guards FORWARD against
        # agy_stdout_is_review_stream() becoming over-permissive. The
        # load-bearing fix verifier is
        # case_transcript_final_self_referential_authprose above.
        case_dispatch_fatal_class(
            tmp, agy_bin, "auth_stdout_only_startup",
            "auth-unavailable", "auth-stdout-only-startup",
        )
        case_literal_model_rejected(tmp, agy_bin)
        case_forged_snapshot_rejected(tmp)

        print("::: Issue #198 retired Gemini fallback cases :::")
        case_expected_cli_gemini_override_for_agy_intent(tmp, agy_bin)
        case_fallback_policy_allowed_rejected(tmp, agy_bin, "fallback-policy-retired")
        case_slice5_invalid_policy_rejected(tmp, agy_bin)
    finally:
        if os.environ.get("KEEP_AGY_SUBSTRATE_FIXTURE") != "1":
            shutil.rmtree(tmp, ignore_errors=True)
        # Leave no canonical spend ledger behind: this fixture's deliverable is
        # scratch, and an untracked ledger in .llm-dev/circuit-breaker/ would dirty
        # the working tree. Real deliverables keep theirs — it is committable
        # durable evidence and must survive a fresh clone, so it is NOT gitignored.
        reset_fixture_cb_ledger(ROOT, "agy-substrate-fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
