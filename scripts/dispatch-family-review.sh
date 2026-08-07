#!/usr/bin/env bash
# dispatch-family-review.sh — minimal wrapper for v1.3+ external family
# dispatch. Reads an intent entry, invokes the real CLI, captures raw
# output, writes a result entry atomically, enforces provider-family
# match and evidence-cap post-run.
#
# This is the wrapper that closes the v1.3.0 incident class: orchestrator
# sessions can no longer hand-author dispatch-result entries or simulate
# provider diversity by spawning Claude subagents with foreign family
# labels. All external-CLI dispatches MUST go through this wrapper.
#
# Usage:
#   bash scripts/dispatch-family-review.sh \
#     --family <codex|gemini|claude|gpt> \
#     --lens <intent.role> \
#     --prompt-file <path> \
#     --model <auto|model-id> \
#     --dispatch-id <id matching intent.dispatches[].dispatch_id> \
#     --artifact-path <path> \
#     --intent-file <path to dispatch-intent.yaml> \
#     --result-file <path to dispatch-result.yaml> \
#     [--manifest <path to deliverable manifest>] \
#     --circuit-breaker-manifest <path to the manifest carrying review_rounds>
#         (REQUIRED on a review dispatch — see below; --manifest satisfies it)
#
# Pre-spend circuit-breaker gate (V2-I228 / #228):
#   --circuit-breaker-manifest <p>  run scripts/verify-circuit-breaker.sh in
#                             --gate mode BEFORE the provider call and REFUSE
#                             to dispatch (exit 3) when the gated scope is
#                             exhausted — the seat's own (phase, role, family)
#                             tuple, or the deliverable-wide treadmill bound.
#                             Defaults to --manifest when that is supplied.
#                             Fails closed on an unreadable or schema-invalid
#                             manifest.
#                             The manifest must also be IDENTITY-BOUND and
#                             HISTORY-BOUND to this dispatch (post-board P1-A):
#                             its `id`/`deliverable_id` must equal the intent's
#                             deliverable_id and the receipt inventory's, and its
#                             review_rounds must not under-report the append-only
#                             receipt history. Refusals are exit 3 with a typed
#                             CB-GATE=unbound / CB-BIND=<reason> token. An
#                             anonymous (id-less) manifest is refused: any
#                             readable file authorizing spend IS the #228 bypass.
#                             On the pass path the gate EMITS the governed budget
#                             report (CB-BUDGET + CB-REPORT); if the verifier
#                             emits no CB-BUDGET line the dispatch is refused
#                             rather than run unreported.
#
#                             MANDATORY on a REVIEW DISPATCH (D.2 board
#                             correction, codex P1). A review dispatch is any
#                             invocation declaring --phase or --append-receipt.
#                             Supplying neither manifest flag on one is a
#                             USAGE ERROR (exit 64, CB-GATE=no-governing-
#                             manifest) raised before the provider call AND
#                             before the provider binary is executed locally.
#                             It used to print CB-GATE=not-enforced and
#                             dispatch anyway, which made the #228 budget
#                             caller-optional — a bound a caller can silently
#                             decline is not a bound.
#
#                             The ONE carve-out is NON-REVIEW-DISPATCH: no
#                             --phase and no --append-receipt (wrapper-
#                             mechanics fixtures, capability/route probes,
#                             non-receipted utility dispatches). It prints
#                             CB-GATE=not-applicable. It cannot be used by a
#                             review dispatch: --append-receipt requires
#                             --phase, and --phase requires a manifest, so no
#                             manifestless invocation can ever emit a
#                             strict-P3 lifecycle receipt.
#
# Variant binding (v1.6+, issue #5 / PR #6 caveat fix):
#   --family-as <variant>     records the variant family (e.g. claude-sonnet,
#                             claude-opus, claude-haiku) in the dispatch
#                             result entry AND the appended receipt while
#                             keeping the binary allowlist tight on --family.
#                             The variant's provider stem MUST equal --family;
#                             --model MUST be a literal that matches the
#                             variant suffix (no --model auto). Without
#                             --family-as, the receipt records the bare
#                             --family value (legacy v1.3+ behavior).
#                             Example for a claude-sonnet peer review from
#                             a claude-opus orchestrator session:
#                               --family claude --family-as claude-sonnet \
#                               --model sonnet --orchestrator-family claude
#
# Strict-P3 receipt append (v1.6+, issue #5):
#   --append-receipt <inventory>  append one strict-P3 receipt entry to the
#                                 named inventory YAML after the dispatch-
#                                 result.yaml write succeeds. The other
#                                 three flags below are REQUIRED when
#                                 --append-receipt is set (strict-P3 has
#                                 no "unknown" loophole for receipt
#                                 provenance):
#   --phase <B.1|B.2|D.2|D.5>     receipt phase; other phases are not
#                                 strict-P3 receipt-bound.
#   --template-id <id>            template the prompt was rendered from
#                                 (e.g. 03-review-board-peer).
#   --template-version <ver>      semver-shaped template version.
#   --round <n>                   (optional, default 1) review round
#                                 number; uniqueness check uses
#                                 (phase, role, family, round).
#   --max-capture-bytes <n>       (Issue #129, optional) opt-in deterministic
#                                 head/tail truncation of the raw transcript +
#                                 stderr captures to at most <n> bytes (incl.
#                                 an explicit marker). Default-off.
#   --gzip-threshold <n>          (Issue #129, optional) opt-in deterministic
#                                 gzip of a finalized capture larger than <n>
#                                 bytes. May be combined with --max-capture-
#                                 bytes; either enables capture hygiene. The
#                                 committed bytes are hashed as stored and the
#                                 result/receipt record additive metadata.
#
# Model selection (v1.3+ R-2, P14):
#   --model auto              (default when --model is omitted) — the
#                             wrapper delegates model choice to the
#                             target CLI's own default configuration
#                             and records the resolved model via post-
#                             dispatch banner parse. For claude, this
#                             expands to the published alias 'opus'
#                             (CLI resolves to latest). For codex and
#                             gemini, the wrapper omits -m/--model and
#                             lets the CLI pick.
#   --model <literal>         requires --orchestrator-family to be
#                             declared AND match --family. Otherwise
#                             the wrapper exits 64 citing P14
#                             (orchestrator cannot specify model for
#                             another provider family).
#
# Optional:
#   --manifest <path>        (v1.10.1+ R-27) deliverable manifest used for
#                             cli_capability_matrix expected_version_regex
#                             checks. For new Gemini-family work,
#                             manifest_version >= 1.10.1 requires AGY by
#                             default; intentional Gemini-direct dispatch
#                             must include
#                             legacy_execution_cli_override_reason.
#   --artifact-root <path>    (v1.4+ M8) repo-relative path naming the
#                             boundary root under which expected_artifact,
#                             --result-file, .prompts/, and .raw/ all
#                             live. When absent, defaults to the intent
#                             file's top-level `artifact_root:` field
#                             if declared, else the legacy
#                             `<bundle>/review-board/` root (v1.3
#                             behavior preserved). If BOTH this flag
#                             and the intent's `artifact_root:` are
#                             given, they MUST match (mismatch →
#                             exit 64). Security invariants (F19 /
#                             F22 / F23 / F25 / F26 / F27 symlink +
#                             traversal + _invalidated/ checks) apply
#                             unchanged under the configured root.
#   --adopter-root <path>     (v1.6.1+ F31) absolute path naming the
#                             adopter repo root used as the anchor for
#                             repo-relative artifact_root resolution.
#                             When absent, the wrapper walks upward from
#                             the framework checkout looking for
#                             `.llm-dev/config.yaml` (primary marker),
#                             then `.git` / `manifests/`. Pre-v1.6.1
#                             dropped this discovery in adopter layouts
#                             (`<adopter>/.llm-dev/framework/`) and
#                             anchored under the framework submodule,
#                             desynchronizing wrapper writes from
#                             verifier reads (Issue #53). Explicit
#                             override is primarily for fixtures.
#
# Provider-capacity fallback (v1.4+ M5):
#   When the dispatch's intent entry declares an optional
#   `fallback_models: [<model>, ...]` list AND the primary CLI
#   invocation returns a non-zero exit with a 429-pattern stderr OR
#   Gemini exits 0 with a 429-pattern stderr and non-verdict stdout
#   (regex: (^|[^0-9])429([^0-9]|$) | too many requests | rate-?limit
#   | quota-?exceeded | RESOURCE_EXHAUSTED, case-insensitive), the
#   wrapper iterates the declared same-family chain bounded at 2
#   fallback attempts (3 total invocations max, including primary).
#   Each fallback invokes the CLI with the literal candidate model
#   (-m / --model) only after same-family validation; cross-family
#   substitution must be represented as a separate intent entry.
#   Success criterion for a fallback attempt: exit_code == 0 AND
#   verdict-shaped stdout AND (stderr does NOT match the 429 pattern
#   OR Gemini recovered internally with verdict-shaped stdout). On
#   success, the candidate's raw_stdout/raw_stderr are promoted to the
#   canonical paths; the result entry records fallback_reason,
#   fallback_candidate_chain, fallback_attempts[] (one entry per
#   attempt with model, exit_code, stderr_tail_200, started_at,
#   ended_at, 429_detected, stdout_substantive, resolved_model). When
#   429 is detected, stderr_tail_200 is a 429-centered excerpt so the
#   persisted result preserves the signal that authorized fallback.
#   On chain exhaustion, the
#   wrapper exits non-zero with fallback_reason='429_exhausted' and
#   prints the last attempt's stderr tail. No silent retry maze; no
#   unbounded loop; no behavior change when fallback_models is absent
#   or when the primary succeeds with verdict-shaped output.
#   Optional `model_restrictions` may appear either at intent top-level
#   keyed by family (`model_restrictions.gemini`) or on a dispatch
#   entry. `denied_models[]` rejects named fallback candidates before
#   CLI invocation. `allowed_models[]`, when non-empty, narrows named
#   fallback candidates to that exact set.
#   --orchestrator-family <f> the orchestrator session's own family.
#                             Required when passing a literal --model
#                             for same-family dispatch; otherwise
#                             ignored. Default (absent) treats any
#                             literal --model as cross-provider and
#                             rejects it — safe default under P14.
#   --cli-binary <path>       override PATH lookup. (v1.3+ R-8):
#                             requires --test-mode; rejected in
#                             production dispatch. Real dispatches
#                             MUST resolve the CLI binary via the
#                             PATH allowlist (codex|gemini|claude
#                             stem allowlist; see F1).
#   --timeout <duration>      (Issue #122) bound each provider-CLI attempt
#                             with a wrapper-owned process-group watchdog.
#                             Accepts seconds or an s/m/h suffix (e.g. 90s,
#                             3m, 1.5h). On the deadline the whole spawned
#                             process group gets SIGTERM, a bounded grace
#                             period, then SIGKILL; the attempt records
#                             exit_code 124 and timed_out: true. Omit to
#                             preserve prior (unbounded) behavior. Covers
#                             the direct-exec families (codex, gemini,
#                             claude, gpt); the OpenCode/glm path keeps its
#                             own process-group supervisor.
#   --test-mode               opt-in test-fixture mode. Required
#                             when --cli-binary is used. Records
#                             test_mode: true in the dispatch-result
#                             entry; verify-family-dispatch.sh
#                             --require-complete refuses result
#                             entries with test_mode: true (they are
#                             not production dispatches).
#   --evidence-cap <label>    override intent.evidence_cap (may only
#                             STRENGTHEN — narrower or equal to intent)
#
# Portability (v1.3 F15): prompt, stdin, and raw-stdout paths are
# normalized to live under review-board/ in the repo; the wrapper
# copies the input prompt to review-board/.prompts/<dispatch-id>.md if
# it is not already there. The dispatch-result.yaml records repo-
# relative paths for all three fields so the committed result is
# portable across checkouts (CI, reviewer machines) — the earlier
# host-local paths would have failed cross-host verification even with
# a correctly-dispatched verdict.
#
# Exit codes:
#   0   — dispatch complete, result entry appended, caps respected
#   1   — dispatch failure (CLI nonzero, provider mismatch, cap violation)
#   2   — prerequisite missing (python3/pyyaml/CLI binary)
#   3   — (V2-I228 / #228) the pre-spend circuit-breaker gate refused this
#         dispatch. NO provider call was made and the provider binary was not
#         executed locally. Escalate; do not re-dispatch. Two classes, both
#         fail-closed, distinguished by their stderr token:
#           CB-GATE=blocked — the governing manifest is bound to this
#             deliverable but its budget is exhausted (or it is unreadable /
#             schema-invalid, which must not default to permitting spend).
#           CB-GATE=unbound — the manifest is not bound to this dispatch at
#             all, with a typed CB-BIND=<reason>: manifest-identity-absent,
#             manifest-identity-mismatch, dispatch-identity-unknown,
#             receipt-inventory-identity-mismatch, receipt-identity-mismatch,
#             history-divergence, history-absent, or a *-unparseable read
#             failure. Post-board P1-A: before this existed, ANY readable
#             manifest authorized spend.
#         See --circuit-breaker-manifest.
#   64  — argument error. Includes (V2-I228 / #228)
#         CB-GATE=no-governing-manifest: a REVIEW dispatch (one declaring
#         --phase or --append-receipt) named no governing breaker manifest.
#         NO provider call was made and the provider binary was not executed
#         locally. Remedy: pass --circuit-breaker-manifest (or --manifest).
#
# References:
#   playbook.md § External family dispatch (v1.3+)
#   templates/02-phase-dispatch-handoff.md § Dispatch provenance contract

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/_lib/agy-health.sh
source "$script_dir/_lib/agy-health.sh"

# ---- defaults / args -------------------------------------------------

family=""
lens=""
prompt_file=""
model=""
dispatch_id=""
artifact_path=""
intent_file=""
result_file=""
manifest_file=""
# V2-I228 (#228): governing manifest for the PRE-SPEND circuit-breaker gate.
# Defaults to --manifest when that is supplied; a separate flag exists because
# the recorded review_rounds history may live in a different file from the
# capability manifest used by the R-27 version gate.
circuit_breaker_manifest=""
cli_binary_override=""
cap_override=""
# Issue #87 (i87-lean): resolved prompt-mode provenance. Empty unless the dispatch
# intent declares prompt_mode; set authoritatively in the resolution/binding block
# after the evidence-cap gate. Kept default-empty so legacy result rows are
# byte-for-byte unchanged.
prompt_mode_requested=""
prompt_mode_applied=""
prompt_mode_reason=""
orchestrator_family=""
artifact_root_arg=""
adopter_root_arg=""
test_mode=0
# Issue #122: wrapper-owned --timeout watchdog. dispatch_timeout holds the
# raw operator value (e.g. 90s / 3m); dispatch_timeout_seconds holds the
# validated numeric seconds. Both empty = no watchdog (prior behavior).
dispatch_timeout=""
dispatch_timeout_seconds=""
# Whether --timeout was supplied at all, so a trailing/empty --timeout is a
# usage error rather than a silent no-watchdog (Issue #122, B.1 finding B3).
timeout_seen=0
# Set by run_dispatch_command from the process_timeout marker: 1 iff the last
# attempt was killed by the watchdog deadline (Issue #122, B.1 finding B2 —
# out-of-band, not exit-code-124 inference).
dispatch_timed_out=0

# Issue #129: opt-in capture hygiene for newly produced raw transcript/stderr
# captures. Both empty = default-off (byte-for-byte prior behavior). A trailing/
# empty value or a duplicate is a usage error (exit 64), mirroring --timeout
# (B3); numeric/range/overflow/unusably-small are delegated to the single source
# of truth in scripts/_lib/capture_hygiene.py. capture_hygiene_enabled is set by
# the validation block once the flags are parsed.
max_capture_bytes=""
gzip_threshold=""
max_capture_bytes_seen=0
gzip_threshold_seen=0
capture_hygiene_enabled=0

# Issue #5: strict-P3 lifecycle receipt append. When --append-receipt is
# set, the wrapper appends one receipt entry to the named inventory
# after the dispatch-result.yaml has been written (and only on
# exit_code=0). The other three append-receipt-* flags (--phase,
# --template-id, --template-version) are required when --append-receipt
# is set — there is no "unknown" loophole; orchestrators MUST attest
# provenance explicitly.
append_receipt=""
receipt_phase=""
receipt_template_id=""
receipt_template_version=""
receipt_round=""

# F37 (v1.7.0, Issue #16): parallel sibling-slot dispatch attestation.
# --dispatch-batch-id <id>  records a stable identifier shared by one
#                           coordinated strict-P3 sibling dispatch wave.
#                           Written to both dispatch-result.yaml and
#                           (when --append-receipt) the receipt.
# --allow-sequential <r>    records an explicit operator authorization
#                           that this dispatch ran sequentially rather
#                           than as part of a parallel batch (or as a
#                           one-slot retry). Captured as
#                           sequential_dispatch_caveat: {reason, timestamp}.
# Either or both may be set; verify-lifecycle.sh enforces that v1.7.0
# strict-P3 sibling phases satisfy ONE of (a) shared batch id, or (b)
# explicit caveat on every receipt.
dispatch_batch_id=""
sequential_dispatch_caveat_reason=""
sequential_dispatch_caveat_timestamp=""
# V2-I246 (#246): per-INVOCATION wave nonce. A genuinely concurrent wave is
# owned by ONE parent that passes a shared --dispatch-batch-id to every
# sibling; the auto-derivation below is only a single-invocation fallback and
# must NEVER masquerade as a cross-invocation concurrency claim. Before #246
# the fallback was `auto-<deliverable>-<phase>-round-<n>`, which is byte-
# identical across separate sequential invocations — two independent runs
# collided on one batch id and falsely satisfied the parallelism attestation.
# The nonce (distinct PID per process + timestamp + entropy) guarantees that
# separate invocations never share an auto batch id; only an explicit parent-
# supplied --dispatch-batch-id links true siblings.
#
# B.1 adversarial P2-5: LLM_DEV_WAVE_NONCE_OVERRIDE used to be honored
# unconditionally, which made it a SILENT production escape hatch — two
# sequential invocations pinned to one value reproduce byte-identical auto
# batch ids, i.e. exactly the collision #246 exists to eliminate. The
# derivation below is now unconditional; the fixture-only override is applied
# after argument parsing and ONLY under --test-mode (see the guard there).
wave_invocation_nonce="$$-${RANDOM}${RANDOM}-$(date -u +%Y%m%d%H%M%S)"
# Issue #5 (PR #6 caveat): family_as is the variant family recorded in
# the receipt + dispatch_result, while --family stays constrained to
# the wrapper's binary allowlist {codex|gemini|claude}. When set, the
# wrapper enforces that --model matches the variant (so the actual
# invoked model can't drift from the declared variant — closes the
# bypass where claude-sonnet is claimed but the CLI default opus runs).
family_as=""

# v1.10.0 Slice 2: explicit AGY execution-CLI substrate for Gemini-
# family work. AGY is selected only when intent declares
# `expected_cli: agy` AND the operator passes `--expected-cli agy`.
# Defaults preserve Gemini-default behavior — ordinary `--family gemini`
# dispatches continue to use Gemini CLI per the dispatch spec §4. The
# default flip is Slice 4, not this slice.
#
# agy_print_timeout (<CLI_AGY_TIMEOUT?>) is the wrapper-owned value
# passed as `--print-timeout`. Override with LLM_DEV_AGY_TIMEOUT.
# Default 10m matches the AGY health-detail block in
# scripts/cli-probe.sh and the architecture §5 example.
expected_cli_override=""
gemini_via_agy_substrate=0
opencode_advisory_route=0
opencode_attested_route=0
agy_print_timeout="${LLM_DEV_AGY_TIMEOUT:-10m}"
agy_log_file_supported=0
agy_dispatch_log_path_rel=""
agy_dispatch_log_path_abs=""
agy_auth_log_path_abs=""
agy_log_file_mitigated_normal_path=false
agy_auth_state=""

# Historical AGY fallback result fields remain defined for schema
# compatibility, but active execution_cli_fallback.allowed=true policies
# are refused and no AGY-to-Gemini switch is available.
fallback_policy_applied=0
fallback_reason_code=""
fallback_reason_detail=""
preferred_execution_cli=""
fallback_from_execution_cli=""
intent_fallback_policy_json='{}'

usage() {
  sed -n '2,60p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --family)              shift; family="${1:-}" ;;
    --lens)                shift; lens="${1:-}" ;;
    --prompt-file)         shift; prompt_file="${1:-}" ;;
    --model)               shift; model="${1:-}" ;;
    --dispatch-id)         shift; dispatch_id="${1:-}" ;;
    --artifact-path)       shift; artifact_path="${1:-}" ;;
    --intent-file)         shift; intent_file="${1:-}" ;;
    --result-file)         shift; result_file="${1:-}" ;;
    --manifest)            shift; manifest_file="${1:-}" ;;
    --circuit-breaker-manifest) shift; circuit_breaker_manifest="${1:-}" ;;
    --artifact-root)       shift; artifact_root_arg="${1:-}" ;;
    --adopter-root)        shift; adopter_root_arg="${1:-}" ;;
    --cli-binary)          shift; cli_binary_override="${1:-}" ;;
    --timeout)             timeout_seen=1; shift; dispatch_timeout="${1:-}" ;;
    --evidence-cap)        shift; cap_override="${1:-}" ;;
    --max-capture-bytes)   max_capture_bytes_seen=$((max_capture_bytes_seen+1)); shift; max_capture_bytes="${1:-}" ;;
    --gzip-threshold)      gzip_threshold_seen=$((gzip_threshold_seen+1)); shift; gzip_threshold="${1:-}" ;;
    --orchestrator-family) shift; orchestrator_family="${1:-}" ;;
    --test-mode)           test_mode=1 ;;
    --append-receipt)      shift; append_receipt="${1:-}" ;;
    --phase)               shift; receipt_phase="${1:-}" ;;
    --template-id)         shift; receipt_template_id="${1:-}" ;;
    --template-version)    shift; receipt_template_version="${1:-}" ;;
    --round)               shift; receipt_round="${1:-}" ;;
    --family-as)           shift; family_as="${1:-}" ;;
    --expected-cli)        shift; expected_cli_override="${1:-}" ;;
    --dispatch-batch-id)   shift; dispatch_batch_id="${1:-}" ;;
    --allow-sequential)
        shift
        sequential_dispatch_caveat_reason="${1:-}"
        if [[ -z "$sequential_dispatch_caveat_reason" ]]; then
          echo "dispatch-family-review: --allow-sequential requires a non-empty reason" >&2
          exit 64
        fi
        sequential_dispatch_caveat_timestamp="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        ;;
    -h|--help)             usage; exit 0 ;;
    *)
      echo "dispatch-family-review: unknown arg: $1" >&2
      usage >&2
      exit 64
      ;;
  esac
  shift || true
done

# V2-I246 (#246), B.1 adversarial P2-5: the wave-nonce override is a
# FIXTURE-ONLY seam. Pinning two invocations to one nonce reproduces the
# byte-identical auto dispatch_batch_id that let separate sequential runs
# masquerade as one concurrent wave — the exact defect #246 removes — so
# production dispatches must not be able to request it, silently or otherwise.
# It is honored only under --test-mode (the wrapper's established fixture-seam
# guard, cf. LLM_DEV_TEST_AGY_AFTER_CAPTURE_HOOK); set without --test-mode it
# is a hard refusal, not a warning.
if [[ -n "${LLM_DEV_WAVE_NONCE_OVERRIDE:-}" ]]; then
  if [[ "$test_mode" -ne 1 ]]; then
    echo "dispatch-family-review: refusing — LLM_DEV_WAVE_NONCE_OVERRIDE is a fixture-only seam and requires --test-mode; honoring it in production would reproduce the auto dispatch_batch_id collision that V2-I246 (#246) exists to eliminate" >&2
    exit 64
  fi
  wave_invocation_nonce="$LLM_DEV_WAVE_NONCE_OVERRIDE"
  echo "dispatch-family-review: WARNING — LLM_DEV_WAVE_NONCE_OVERRIDE honored under --test-mode; the auto dispatch_batch_id is NOT collision-unique in this run (fixture posture)" >&2
fi

# --model is no longer required — omit or pass 'auto' to delegate
# model selection to the target CLI per P14 (R-2).
if [[ -z "$model" ]]; then
  model="auto"
fi

missing=()
[[ -z "$family" ]] && missing+=("--family")
[[ -z "$lens" ]] && missing+=("--lens")
[[ -z "$prompt_file" ]] && missing+=("--prompt-file")
[[ -z "$dispatch_id" ]] && missing+=("--dispatch-id")
[[ -z "$artifact_path" ]] && missing+=("--artifact-path")
[[ -z "$intent_file" ]] && missing+=("--intent-file")
[[ -z "$result_file" ]] && missing+=("--result-file")
if [[ ${#missing[@]} -gt 0 ]]; then
  echo "dispatch-family-review: missing required args: ${missing[*]}" >&2
  exit 64
fi

# Issue #129: validate the opt-in capture-hygiene flags BEFORE any provider
# execution or evidence-dir creation (the evidence mkdir and dispatch happen far
# below). Empty/duplicate are caught here; numeric/range/overflow/unusably-small
# are delegated to scripts/_lib/capture_hygiene.py (single source of truth for
# MARKER_LEN and the minimum usable cap). All failures exit 64 (usage), so an
# invalid value creates NO evidence and NO receipt.
if (( max_capture_bytes_seen > 1 )); then
  echo "dispatch-family-review: --max-capture-bytes given more than once" >&2
  exit 64
fi
if (( gzip_threshold_seen > 1 )); then
  echo "dispatch-family-review: --gzip-threshold given more than once" >&2
  exit 64
fi
if (( max_capture_bytes_seen == 1 )) && [[ -z "$max_capture_bytes" ]]; then
  echo "dispatch-family-review: --max-capture-bytes requires a positive integer of bytes" >&2
  exit 64
fi
if (( gzip_threshold_seen == 1 )) && [[ -z "$gzip_threshold" ]]; then
  echo "dispatch-family-review: --gzip-threshold requires a positive integer of bytes" >&2
  exit 64
fi
if (( max_capture_bytes_seen == 1 )) || (( gzip_threshold_seen == 1 )); then
  capture_hygiene_enabled=1
  ch_validate_args=()
  [[ -n "$max_capture_bytes" ]] && ch_validate_args+=(--max-capture-bytes "$max_capture_bytes")
  [[ -n "$gzip_threshold" ]] && ch_validate_args+=(--gzip-threshold "$gzip_threshold")
  if ! python3 "$script_dir/_lib/capture_hygiene.py" validate "${ch_validate_args[@]}"; then
    exit 64
  fi
fi

# Issue #5: when --append-receipt is set, the three provenance flags must
# also be set. Strict-P3 deliverately rejects an "unknown" loophole here.
if [[ -n "$append_receipt" ]]; then
  receipt_missing=()
  [[ -z "$receipt_phase" ]]            && receipt_missing+=("--phase")
  [[ -z "$receipt_template_id" ]]      && receipt_missing+=("--template-id")
  [[ -z "$receipt_template_version" ]] && receipt_missing+=("--template-version")
  if [[ ${#receipt_missing[@]} -gt 0 ]]; then
    echo "dispatch-family-review: --append-receipt requires: ${receipt_missing[*]}" >&2
    echo "    (strict-P3 receipts must attest template provenance explicitly; see issue #5)" >&2
    exit 64
  fi
  case "$receipt_phase" in
    B.1|B.2|D.2|D.5) ;;
    *)
      echo "dispatch-family-review: --phase must be one of B.1 | B.2 | D.2 | D.5 (got: $receipt_phase)" >&2
      echo "    (other phases are not strict-P3 receipt-bound; only review/verifier dispatches qualify)" >&2
      exit 64
      ;;
  esac
  if [[ -n "$receipt_round" ]]; then
    if ! [[ "$receipt_round" =~ ^[1-9][0-9]*$ ]]; then
      echo "dispatch-family-review: --round must be a positive integer (got: $receipt_round)" >&2
      exit 64
    fi
  else
    receipt_round="1"
  fi
fi

# R-8 (v1.3+): --cli-binary production rejection. Test fixtures may
# pass a synthetic binary path for unit-style testing (e.g., pointing
# at /bin/echo to exercise the wrapper's arg-validation path without
# a real LLM dispatch), but production dispatches MUST resolve the
# CLI via the PATH allowlist. --test-mode is the opt-in flag; absent
# that, --cli-binary is refused.
if [[ -n "$cli_binary_override" && "$test_mode" -ne 1 ]]; then
  cat >&2 <<EOF
dispatch-family-review: refusing — --cli-binary requires --test-mode.

    --cli-binary='$cli_binary_override' (no --test-mode)

    R-8 (v1.3+): production dispatches resolve the CLI binary via
    PATH + the wrapper's stem allowlist (codex|gemini|claude). The
    --cli-binary override is restricted to test fixtures. To run a
    test-mode dispatch, pass --test-mode alongside. The result entry
    will be tagged test_mode: true and will FAIL
    verify-family-dispatch.sh --require-complete. See
    docs/proposals/2026-04-18_model-integrity-proposal.md § --cli-
    binary production rejection.
EOF
  exit 64
fi

# S3 OpenCode advisory route pre-read. The normal intent cross-check still
# runs after CLI resolution; this early read only lets the P14 literal-model
# guard distinguish a declared advisory OpenCode route from an orchestrator
# trying to pin another provider's model.
intent_expected_cli=""
intent_advisory_mode=""
intent_advisory_only="false"
intent_evidence_trust_tier=""
intent_route_attestation_profile_id=""
if [[ -f "$intent_file" ]]; then
  _p14_intent_lookup_out="$(python3 - "$intent_file" "$dispatch_id" 2>/dev/null <<'PY'
import json
import sys
import yaml

try:
    with open(sys.argv[1]) as f:
        intent = yaml.safe_load(f) or {}
    for d in (intent.get("dispatches") or []):
        if d.get("dispatch_id") == sys.argv[2]:
            print(json.dumps({
                "expected_cli": d.get("expected_cli") or "",
                "advisory_mode": d.get("advisory_mode") or "",
                "advisory_only": d.get("advisory_only") is True,
                "evidence_trust_tier": d.get("evidence_trust_tier") or "",
                "route_attestation_profile_id": d.get("route_attestation_profile_id") or "",
            }))
            sys.exit(0)
except Exception:
    pass
print(json.dumps({"expected_cli": "", "advisory_mode": "", "advisory_only": False, "evidence_trust_tier": "", "route_attestation_profile_id": ""}))
PY
)" || _p14_intent_lookup_out=""
  if [[ -n "$_p14_intent_lookup_out" ]]; then
    intent_expected_cli="$(printf '%s' "$_p14_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("expected_cli") or "")' 2>/dev/null || true)"
    intent_advisory_mode="$(printf '%s' "$_p14_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("advisory_mode") or "")' 2>/dev/null || true)"
    intent_advisory_only="$(printf '%s' "$_p14_intent_lookup_out" | python3 -c 'import json,sys; print("true" if json.load(sys.stdin).get("advisory_only") is True else "false")' 2>/dev/null || echo "false")"
    intent_evidence_trust_tier="$(printf '%s' "$_p14_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("evidence_trust_tier") or "")' 2>/dev/null || true)"
    intent_route_attestation_profile_id="$(printf '%s' "$_p14_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("route_attestation_profile_id") or "")' 2>/dev/null || true)"
  fi
fi

# R-2 (P14): cross-provider literal --model rejection. Orchestrator may
# only pass a literal model for same-family dispatch (self-selection).
# Any other case → exit 64 citing P14. No --force / --confirm bypass.
#
# The safe default: when --orchestrator-family is unset and --model is
# a literal (non-auto), the wrapper treats it as cross-provider and
# rejects. This preserves P14 symmetry (a Codex orchestrator must
# explicitly declare --orchestrator-family codex to pass a literal
# --model for codex dispatch).
if [[ "$model" != "auto" ]]; then
  p14_opencode_advisory_literal=0
  p14_opencode_attested_literal=0
  if [[ ( "$family" == "glm" || "$family" == "qwen" ) \
     && ( "$expected_cli_override" == "opencode" || "$intent_expected_cli" == "opencode" ) \
     && "$intent_advisory_mode" == "route" \
     && "$intent_advisory_only" == "true" ]]; then
    p14_opencode_advisory_literal=1
  fi
  if [[ "$family" == "glm" \
     && ( "$expected_cli_override" == "opencode" || "$intent_expected_cli" == "opencode" ) \
     && "$intent_advisory_only" != "true" \
     && "$intent_evidence_trust_tier" == "attested-third-party" \
     && "$intent_route_attestation_profile_id" == "neuralwatt-opencode-glm-5-2-v1" \
     && "$model" == "glm-5.2" ]]; then
    p14_opencode_attested_literal=1
  fi
  if [[ -z "$orchestrator_family" ]]; then
    if [[ "$p14_opencode_advisory_literal" == "1" || "$p14_opencode_attested_literal" == "1" ]]; then
      :
    else
    cat >&2 <<EOF
dispatch-family-review: refusing — literal --model='$model' requires
    --orchestrator-family <family> to be declared (must match --family).

    Framework P14 (model-selection exclusion, v1.3+): no orchestrator
    session may specify model versions for any other provider family.
    Use --model auto to delegate model selection to the target CLI,
    or pass --orchestrator-family=<family> (must equal --family) for
    same-family self-selection. See framework.md § P14 and
    docs/proposals/2026-04-18_model-integrity-proposal.md.
EOF
      exit 64
    fi
  fi
  if [[ -n "$orchestrator_family" && "$orchestrator_family" != "$family" ]]; then
    cat >&2 <<EOF
dispatch-family-review: refusing — cross-provider literal --model.

    orchestrator-family='$orchestrator_family', --family='$family',
    --model='$model' (literal).

    Framework P14 (model-selection exclusion, v1.3+): the orchestrator
    cannot specify a model for another provider family. Pass
    --model auto (the wrapper delegates selection to the target CLI),
    or re-dispatch from a same-family orchestrator. See framework.md
    § P14 and docs/proposals/2026-04-18_model-integrity-proposal.md.
EOF
    exit 64
  fi
fi

case "$family" in
  codex|gemini|claude|gpt|glm|qwen) ;;
  opencode)
    echo "dispatch-family-review: unsupported --family: opencode (OpenCode is execution_cli=opencode under a real model family, never a review family)" >&2
    exit 64
    ;;
  claude-code-router)
    echo "dispatch-family-review: unsupported --family: claude-code-router (Claude Code Router is router_substrate=claude-code-router metadata under a real model family, never a review family)" >&2
    exit 64
    ;;
  neuralwatt)
    echo "dispatch-family-review: unsupported --family: neuralwatt (Neuralwatt is serving_provider=neuralwatt metadata, never a review family)" >&2
    exit 64
    ;;
  *)
    echo "dispatch-family-review: unsupported --family: $family (allowed: codex|gemini|claude|gpt|glm|qwen)" >&2
    exit 64
    ;;
esac

# v1.10.0 Slice 5: pre-read the intent's execution_cli_fallback policy
# once so AGY-failure handlers downstream can consult it without
# re-parsing. The canonical cross-check at ~line 1100 separately
# validates the rest of the intent shape; if the file is malformed at
# this point the policy defaults to empty and the cross-check emits the
# authoritative diagnostic.
intent_manifest_version=""
opencode_model_ref=""
opencode_serving_provider=""
opencode_wire_protocol=""
opencode_evidence_trust_tier=""
opencode_endpoint_label=""
opencode_base_url_env=""
opencode_api_key_env=""
opencode_provider_id=""
route_attestation_profile_id=""
# V2-I94 (Move 6, W0-L4): optional content-addressed route-resolution binding
# read verbatim from the dispatch-intent row (empty => absent/legacy).
intent_route_resolution_sha256=""
if [[ -f "$intent_file" ]]; then
  _intent_lookup_out="$(python3 - "$intent_file" "$dispatch_id" 2>/dev/null <<'PY'
import sys, yaml, json
try:
    with open(sys.argv[1]) as f:
        intent = yaml.safe_load(f) or {}
    for d in (intent.get("dispatches") or []):
        if d.get("dispatch_id") == sys.argv[2]:
            policy = d.get("execution_cli_fallback") or {}
            if not isinstance(policy, dict):
                policy = {}
            opencode = d.get("opencode") or {}
            if not isinstance(opencode, dict):
                opencode = {}
            model_ref = (
                d.get("opencode_model_ref")
                or d.get("route_model_ref")
                or opencode.get("model_ref")
                or ""
            )
            endpoint_label = (
                d.get("endpoint_origin_label")
                or opencode.get("endpoint_origin_label")
                or d.get("serving_provider")
                or ""
            )
            serving_provider = d.get("serving_provider") or ""
            base_url_env = (
                d.get("opencode_base_url_env")
                or opencode.get("base_url_env")
                or ("" if str(serving_provider).lower() == "neuralwatt" else "OPENCODE_BASE_URL")
            )
            api_key_env = (
                d.get("opencode_api_key_env")
                or opencode.get("api_key_env")
                or ("" if str(serving_provider).lower() == "neuralwatt" else "OPENCODE_API_KEY")
            )
            provider_id = (
                d.get("opencode_provider_id")
                or opencode.get("provider_id")
                or (str(model_ref).split("/", 1)[0] if "/" in str(model_ref) else "")
            )
            print(json.dumps({
                "manifest_version": intent.get("manifest_version") or "",
                "expected_cli": d.get("expected_cli") or "",
                "advisory_mode": d.get("advisory_mode") or "",
                "advisory_only": d.get("advisory_only") is True,
                "legacy_execution_cli_override_reason": d.get("legacy_execution_cli_override_reason") or "",
                "fallback_policy": policy,
                "opencode_model_ref": model_ref,
                "opencode_serving_provider": serving_provider,
                "opencode_wire_protocol": d.get("wire_protocol") or "",
                "opencode_evidence_trust_tier": d.get("evidence_trust_tier") or "",
                "opencode_endpoint_label": endpoint_label,
                "opencode_base_url_env": base_url_env,
                "opencode_api_key_env": api_key_env,
                "opencode_provider_id": provider_id,
                "route_attestation_profile_id": d.get("route_attestation_profile_id") or "",
            }))
            sys.exit(0)
    print(json.dumps({"manifest_version": intent.get("manifest_version") or "", "expected_cli": "", "advisory_mode": "", "advisory_only": False, "legacy_execution_cli_override_reason": "", "fallback_policy": {}}))
except Exception:
    print(json.dumps({"manifest_version": "", "expected_cli": "", "advisory_mode": "", "advisory_only": False, "legacy_execution_cli_override_reason": "", "fallback_policy": {}}))
PY
)" || _intent_lookup_out=""
  if [[ -n "$_intent_lookup_out" ]]; then
    intent_manifest_version="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("manifest_version") or "")' 2>/dev/null || true)"
    intent_expected_cli="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("expected_cli") or "")' 2>/dev/null || true)"
    intent_advisory_mode="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("advisory_mode") or "")' 2>/dev/null || true)"
    intent_advisory_only="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print("true" if json.load(sys.stdin).get("advisory_only") is True else "false")' 2>/dev/null || echo "false")"
    intent_fallback_policy_json="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin).get("fallback_policy") or {}))' 2>/dev/null || echo '{}')"
    opencode_model_ref="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_model_ref") or "")' 2>/dev/null || true)"
    opencode_serving_provider="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_serving_provider") or "")' 2>/dev/null || true)"
    opencode_wire_protocol="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_wire_protocol") or "")' 2>/dev/null || true)"
    opencode_evidence_trust_tier="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_evidence_trust_tier") or "")' 2>/dev/null || true)"
    opencode_endpoint_label="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_endpoint_label") or "")' 2>/dev/null || true)"
    opencode_base_url_env="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_base_url_env") or "")' 2>/dev/null || true)"
    opencode_api_key_env="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_api_key_env") or "")' 2>/dev/null || true)"
    opencode_provider_id="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("opencode_provider_id") or "")' 2>/dev/null || true)"
    route_attestation_profile_id="$(printf '%s' "$_intent_lookup_out" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("route_attestation_profile_id") or "")' 2>/dev/null || true)"
  fi
  if [[ -z "$intent_fallback_policy_json" ]]; then
    intent_fallback_policy_json='{}'
  fi
fi

# V2-I94 (Move 6, W0-L4): read + validate the OPTIONAL route_resolution_sha256
# binding from the dispatch-intent row with EXPLICIT key-presence semantics,
# BEFORE any provider invocation:
#   * key ABSENT            -> accepted legacy behavior (stays "");
#   * key present + VALID   -> propagated verbatim (a string matching
#                              ^sha256:[0-9a-f]{64}$);
#   * key present + ANYTHING else (false / 0 / null / "" / [] / {} / int / list /
#     non-string / wrong-shape) -> exit 64 BEFORE the provider runs.
# A present-but-falsey value MUST NOT collapse to "absent" (the earlier `or ""`
# bug). The value is NEVER normalized / stripped / stringified / derived; it is
# read straight from the intent row and, when valid, carried unchanged into the
# dispatch-result row and (only on the existing receipt-append path) the receipt.
intent_route_resolution_sha256=""
if [[ -f "$intent_file" ]]; then
  _rrs_validation_rc=0
  intent_route_resolution_sha256="$(python3 - "$intent_file" "$dispatch_id" <<'PY'
import re, sys, yaml
try:
    intent = yaml.safe_load(open(sys.argv[1], encoding="utf-8")) or {}
except Exception:
    sys.exit(0)  # an unparseable intent is caught by other gates; no binding here
row = None
for d in (intent.get("dispatches") or []):
    if isinstance(d, dict) and d.get("dispatch_id") == sys.argv[2]:
        row = d
        break
if not isinstance(row, dict) or "route_resolution_sha256" not in row:
    sys.exit(0)  # key ABSENT -> legacy (emit nothing)
val = row["route_resolution_sha256"]
if isinstance(val, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", val):
    sys.stdout.write(val)  # present + VALID -> propagate verbatim
    sys.exit(0)
sys.exit(3)  # present but MALFORMED (incl. falsey / non-string) -> fail closed
PY
)" || _rrs_validation_rc=$?
  if [[ "$_rrs_validation_rc" -eq 3 ]]; then
    echo "dispatch-family-review: refusing — intent route_resolution_sha256 is present but not a valid content address (must be a string matching ^sha256:[0-9a-f]{64}\$); it must not reach the provider (W0-L4 V2-I94)." >&2
    exit 64
  elif [[ "$_rrs_validation_rc" -ne 0 ]]; then
    echo "dispatch-family-review: refusing — route_resolution_sha256 validation error (rc=$_rrs_validation_rc, W0-L4 V2-I94)." >&2
    exit 64
  fi
fi

# v1.10.0 Slice 5: validate the fallback policy shape early. Refuses
# scope-creep intents (allowed_clis other than [gemini], unknown reason
# codes) at arg-validation time so downstream halt handlers can trust
# the policy. Allowed reason codes are the closed enum from
# docs/specs/v1.10.0-agy-fallback-contract-spec.md §3.
if [[ "$intent_fallback_policy_json" != "{}" ]]; then
  policy_problem="$(python3 - "$intent_fallback_policy_json" <<'PY'
import sys, json
policy = json.loads(sys.argv[1])
allowed_codes_enum = {
    "agy-missing", "agy-flag-drift", "agy-auth-unobservable",
    "agy-disabled", "agy-unhealthy",
}
if "allowed" in policy and not isinstance(policy["allowed"], bool):
    print("execution_cli_fallback.allowed must be boolean")
    sys.exit(0)
if policy.get("allowed"):
    print("execution_cli_fallback.allowed=true is retired; Gemini-family dispatch must use expected_cli: agy and halt with an AGY health class when AGY is unavailable")
    sys.exit(0)
    clis = policy.get("allowed_clis") or []
    if not isinstance(clis, list) or not clis:
        print("execution_cli_fallback.allowed_clis must be a non-empty list when allowed=true")
        sys.exit(0)
    if clis != ["gemini"]:
        print(f"execution_cli_fallback.allowed_clis must be exactly ['gemini'] under v1.10.0 (got {clis!r})")
        sys.exit(0)
    codes = policy.get("allowed_reason_codes") or []
    if not isinstance(codes, list) or not codes:
        print("execution_cli_fallback.allowed_reason_codes must be a non-empty list when allowed=true")
        sys.exit(0)
    bad = [c for c in codes if c not in allowed_codes_enum]
    if bad:
        print(f"execution_cli_fallback.allowed_reason_codes contains unknown codes: {bad!r}; allowed enum: {sorted(allowed_codes_enum)!r}")
        sys.exit(0)
PY
)"
  if [[ -n "$policy_problem" ]]; then
    echo "dispatch-family-review: refusing — invalid intent.execution_cli_fallback policy" >&2
    echo "    $policy_problem" >&2
    echo "    See docs/specs/v1.10.0-agy-fallback-contract-spec.md §3." >&2
    exit 64
  fi
fi

intent_version_is_v1101_plus="$(python3 - "$intent_manifest_version" <<'PY'
import re
import sys

raw = sys.argv[1].strip()
match = re.search(r"(\d+)\.(\d+)\.(\d+)", raw)
if not match:
    print("false")
    sys.exit(0)
version = tuple(int(x) for x in match.groups())
print("true" if version >= (1, 10, 1) else "false")
PY
)"

# v1.10.0 Slice 2: validate --expected-cli when supplied. The allowed
# substrate combinations are:
#   --family gpt    --expected-cli codex   (ADR 0007 §4 — implicit; flag optional)
#   --family gemini --expected-cli agy     (explicit AGY substrate)
#   --family glm    --expected-cli opencode (S3 advisory or S6a named attested route)
#   --family qwen   --expected-cli opencode (S4a Neuralwatt advisory route)
#   --family <fam>  --expected-cli <fam>   (no-op family-native CLI for codex/claude)
# Any other --expected-cli value is refused.
#
# v1.10.0 Slice 5 default flip: when --expected-cli is absent AND
# --family gemini, the wrapper derives preferred expected_cli=agy (AGY
# substrate is the new ordinary default). Adopters that want to keep
# the legacy Gemini-direct path pass --expected-cli gemini explicitly,
# or declare intent.expected_cli=gemini and pass --expected-cli gemini
# alongside. See docs/specs/v1.10.0-agy-fallback-contract-spec.md §6.
if [[ -n "$expected_cli_override" ]]; then
  case "$family:$expected_cli_override" in
    gpt:codex|codex:codex|claude:claude)
      : ;;
    gemini:gemini)
      cat >&2 <<EOF
dispatch-family-review: refusing — gemini-cli-retired
    Direct Gemini CLI dispatch is retired. Use expected_cli: agy for
    Google-family work; when AGY is unavailable the wrapper halts with
    an AGY health class instead of falling back.
EOF
      exit 64
      ;;
    gemini:agy)
      gemini_via_agy_substrate=1
      ;;
    glm:opencode|qwen:opencode)
      if [[ "$family" == "glm" \
         && "$opencode_evidence_trust_tier" == "attested-third-party" \
         && "$route_attestation_profile_id" == "neuralwatt-opencode-glm-5-2-v1" ]]; then
        opencode_attested_route=1
      else
        opencode_advisory_route=1
      fi
      ;;
    *)
      cat >&2 <<EOF
dispatch-family-review: refusing — --expected-cli '$expected_cli_override'
    is not a recognized substrate for --family '$family'.

    v1.10.0 substrate allowlist:
      --family gpt    --expected-cli codex   (implicit; ADR 0007 §4)
      --family gemini --expected-cli agy     (explicit AGY; docs/specs/v1.10.0-agy-google-dispatch-spec.md §5)
      --family glm    --expected-cli opencode (S3 advisory or S6a named attested route)
      --family qwen   --expected-cli opencode (S4a Neuralwatt advisory route)
      --family <fam>  --expected-cli <fam>   (no-op; family-native CLI)

    family=gemini with execution_cli=agy preserves
    family/provider equivalence (google/gemini) and records
    execution_cli=agy. There is no family=agy in v1.10.0.
EOF
      exit 64
      ;;
  esac
elif [[ "$family" == "gemini" && ( -z "$intent_expected_cli" || "$intent_expected_cli" == "agy" ) ]]; then
  # v1.10.0 Slice 5 default flip: --family gemini without --expected-cli
  # but with intent.expected_cli=agy selects the AGY substrate. The
  # wrapper no longer requires --expected-cli agy on the command line
  # when the intent already declares it; adopters can drop the flag
  # from their tooling and rely on the intent file as the source of
  # truth for the preferred CLI. Intents that declare expected_cli=
  # gemini (or omit the field) continue to select Gemini CLI directly
  # under the legacy path, preserving pre-Slice-5 behavior bit-for-bit
  # for existing wrapper-maintenance fixtures and adopter tooling.
  gemini_via_agy_substrate=1
elif [[ "$family" == "gemini" && "$intent_expected_cli" == "gemini" ]]; then
  cat >&2 <<EOF
dispatch-family-review: refusing — gemini-cli-retired
    intent.expected_cli=gemini selects the retired direct Gemini CLI.
    Update the intent to expected_cli: agy; unhealthy AGY now halts
    with a classified AGY health reason instead of falling back.
EOF
  exit 64
elif [[ "$family" == "gemini" ]]; then
  cat >&2 <<EOF
dispatch-family-review: refusing — invalid Gemini execution CLI
    intent.expected_cli='${intent_expected_cli:-<unset>}' is not supported.
    Gemini-family work must use expected_cli: agy.
EOF
  exit 64
elif [[ ( "$family" == "glm" || "$family" == "qwen" ) && "$intent_expected_cli" == "opencode" ]]; then
  # S3/S6a: OpenCode is an execution CLI substrate for a real model
  # family. Generic routes stay advisory; only the named S6a profile may
  # select attested-third-party.
  if [[ "$family" == "glm" \
     && "$opencode_evidence_trust_tier" == "attested-third-party" \
     && "$route_attestation_profile_id" == "neuralwatt-opencode-glm-5-2-v1" ]]; then
    opencode_attested_route=1
  else
    opencode_advisory_route=1
  fi
fi

if [[ ( "$family" == "glm" || "$family" == "qwen" ) \
   && "$opencode_advisory_route" != "1" \
   && "$opencode_attested_route" != "1" ]]; then
  cat >&2 <<EOF
dispatch-family-review: refusing — --family $family is only accepted for
    OpenCode route dispatch. The intent must declare expected_cli:
    opencode and advisory_mode: route; OpenCode remains tooling, not a
    review family. Strict-P3 promotion is available only through the
    named S6a GLM/Neuralwatt/OpenCode attestation profile.
EOF
  exit 64
fi

if [[ "$opencode_advisory_route" == "1" || "$opencode_attested_route" == "1" ]]; then
  opencode_route_problem="$(python3 - \
    "$family" "$intent_advisory_only" "$intent_advisory_mode" \
    "$opencode_serving_provider" "$opencode_wire_protocol" \
    "$opencode_evidence_trust_tier" "$model" "$opencode_model_ref" \
    "$opencode_endpoint_label" "$opencode_base_url_env" \
    "$opencode_api_key_env" "$opencode_provider_id" \
    "$opencode_attested_route" "$route_attestation_profile_id" <<'PY'
import re
import sys

(
    family,
    advisory_only,
    advisory_mode,
    serving_provider,
    wire_protocol,
    trust_tier,
    model,
    model_ref,
    endpoint_label,
    base_url_env,
    api_key_env,
    provider_id,
    attested_route,
    profile_id,
) = sys.argv[1:15]
token_re = re.compile(r"^[a-z][a-z0-9._-]*$")
model_ref_segment_re = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
env_re = re.compile(r"^[A-Z][A-Z0-9_]*$")
problems = []

def same_family_model(family_value, value):
    family_value = str(family_value or "").strip().lower()
    model_value = str(value or "").strip().lower()
    if not model_value:
        return False
    if family_value == "glm":
        return "/" not in model_value and (model_value == "glm" or model_value.startswith("glm-"))
    if family_value == "qwen":
        parts = model_value.split("/")
        return bool(parts) and all(
            part and re.match(r"^qwen(?:[0-9]+)?(?:[-_.:]|$)", part)
            for part in parts
        )
    return False

def safe_model_ref_model(value):
    parts = str(value or "").split("/")
    return bool(parts) and all(model_ref_segment_re.match(part or "") for part in parts)

if attested_route == "1":
    if advisory_only == "true" or advisory_mode:
        problems.append("S6a attested OpenCode route must not be advisory")
    if profile_id != "neuralwatt-opencode-glm-5-2-v1":
        problems.append("S6a attested OpenCode route requires route_attestation_profile_id=neuralwatt-opencode-glm-5-2-v1")
    if family != "glm":
        problems.append("S6a attested OpenCode route family must be glm")
    if trust_tier != "attested-third-party":
        problems.append("S6a attested OpenCode route requires evidence_trust_tier='attested-third-party'")
    if model != "glm-5.2":
        problems.append("S6a attested OpenCode route requires logical model_id glm-5.2")
else:
    if advisory_only != "true":
        problems.append("advisory_only=true is required")
    if advisory_mode != "route":
        problems.append("advisory_mode='route' is required")
    if trust_tier != "self-asserted-router":
        problems.append("evidence_trust_tier must be 'self-asserted-router'")
if not token_re.match(serving_provider or ""):
    problems.append("serving_provider must be a lowercase metadata token")
if wire_protocol != "openai-compatible":
    problems.append("wire_protocol must be 'openai-compatible'")
if family not in {"glm", "qwen"}:
    problems.append("OpenCode route family must be one of: glm, qwen")
serving_provider_norm = str(serving_provider or "").strip().lower()
provider_id_norm = str(provider_id or "").strip().lower()
endpoint_label_norm = str(endpoint_label or "").strip().lower()
base_url_env_norm = str(base_url_env or "").strip()
api_key_env_norm = str(api_key_env or "").strip()
glm_neuralwatt_route = family == "glm" and (
    serving_provider_norm == "neuralwatt"
    or provider_id_norm == "neuralwatt"
    or base_url_env_norm == "NEURALWATT_BASE_URL"
    or api_key_env_norm == "NEURALWATT_API_KEY"
    or endpoint_label_norm == "neuralwatt"
)
if family == "qwen" and serving_provider != "neuralwatt":
    problems.append("family=qwen OpenCode advisory route requires serving_provider=neuralwatt")
if family == "qwen" and provider_id != "neuralwatt":
    problems.append("family=qwen OpenCode advisory route requires opencode_provider_id=neuralwatt")
if family == "qwen" and base_url_env != "NEURALWATT_BASE_URL":
    problems.append("family=qwen OpenCode advisory route requires opencode_base_url_env=NEURALWATT_BASE_URL")
if family == "qwen" and api_key_env != "NEURALWATT_API_KEY":
    problems.append("family=qwen OpenCode advisory route requires opencode_api_key_env=NEURALWATT_API_KEY")
if glm_neuralwatt_route and serving_provider != "neuralwatt":
    problems.append("family=glm Neuralwatt OpenCode route requires serving_provider=neuralwatt")
if glm_neuralwatt_route and provider_id != "neuralwatt":
    problems.append("family=glm Neuralwatt OpenCode route requires opencode_provider_id=neuralwatt")
if glm_neuralwatt_route and base_url_env != "NEURALWATT_BASE_URL":
    problems.append("family=glm Neuralwatt OpenCode route requires opencode_base_url_env=NEURALWATT_BASE_URL")
if glm_neuralwatt_route and api_key_env != "NEURALWATT_API_KEY":
    problems.append("family=glm Neuralwatt OpenCode route requires opencode_api_key_env=NEURALWATT_API_KEY")
if glm_neuralwatt_route and endpoint_label != "neuralwatt":
    problems.append("family=glm Neuralwatt OpenCode route requires endpoint_origin_label=neuralwatt")
if model == "auto" or not model:
    problems.append(f"expected_model/logical --model must be a concrete {family.upper()} model_id")
elif not same_family_model(family, model):
    problems.append(f"expected_model/logical --model must stay within {family.upper()} lineage")
if not model_ref or "/" not in model_ref:
    problems.append("opencode_model_ref must be provider/model")
else:
    model_ref_provider, model_ref_model = model_ref.split("/", 1)
    if model_ref_provider.strip().lower() != provider_id_norm:
        problems.append("opencode_provider_id must match opencode_model_ref provider prefix")
    if not safe_model_ref_model(model_ref_model):
        problems.append("opencode_model_ref model segment has invalid characters")
    elif not same_family_model(family, model_ref_model):
        problems.append(f"opencode_model_ref model segment must stay within {family.upper()} lineage")
if not token_re.match(endpoint_label or ""):
    problems.append("endpoint_origin_label must be a coarse lowercase token")
for name, label in ((base_url_env, "opencode_base_url_env"), (api_key_env, "opencode_api_key_env")):
    if not env_re.match(name or ""):
        problems.append(f"{label} must name an uppercase environment variable")
if provider_id in {"", "opencode"}:
    problems.append("opencode_provider_id must identify the serving provider, not opencode")
if problems:
    print("; ".join(problems))
PY
)"
  if [[ -n "$opencode_route_problem" ]]; then
    echo "dispatch-family-review: refusing — invalid OpenCode route intent" >&2
    echo "    $opencode_route_problem" >&2
    exit 64
  fi
fi

opencode_route=0
if [[ "$opencode_advisory_route" == "1" || "$opencode_attested_route" == "1" ]]; then
  opencode_route=1
fi

if [[ "$family" == "gemini" && "$intent_version_is_v1101_plus" == "true" ]]; then
  if [[ -z "$intent_expected_cli" ]]; then
    cat >&2 <<EOF
dispatch-family-review: refusing — missing-agy-expected-cli
    manifest_version='$intent_manifest_version' Gemini dispatches must
    declare intent.expected_cli: agy.
EOF
    exit 64
  fi
fi

# v1.10.0 Slice 2 + issue #198: AGY kill switch. LLM_DEV_AGY_DISABLE=1 (or
# any non-empty value) disables AGY for Google-family dispatch.
# Active Gemini fallback is retired, so a disabled AGY substrate always
# halts `expected-cli-unavailable`.
if [[ "$gemini_via_agy_substrate" == "1" && -n "${LLM_DEV_AGY_DISABLE:-}" ]]; then
  cat >&2 <<EOF
dispatch-family-review: halting expected-cli-unavailable
    (LLM_DEV_AGY_DISABLE=${LLM_DEV_AGY_DISABLE} is set; AGY substrate is
    forced off; intent expected_cli=agy cannot be satisfied)

    Options for the operator:
      - unset LLM_DEV_AGY_DISABLE if AGY dispatch is intended;
      - use a non-Google family dispatch if AGY is unavailable.
EOF
  exit 1
fi

# v1.10.0 Slice 2: AGY substrate accepts only --model auto. AGY does
# not honor `-m`/`--model` in --print mode and does not banner the
# model in stderr, so a literal --model value cannot be enforced and
# would otherwise be silently recorded as model_used without any
# wrapper-side proof. Refuse early; the operator must pass --model
# auto (or omit the flag — model defaults to auto upstream) so the
# receipt records resolved_model=cli-default-unknown honestly. The
# pre-dispatch model-restriction preflight downstream catches the
# adjacent case where intent declares active restrictions with
# expected_model=auto.
if [[ "$gemini_via_agy_substrate" == "1" && "$model" != "auto" ]]; then
  cat >&2 <<EOF
dispatch-family-review: refusing — --expected-cli agy requires --model auto
    (got --model='$model'). AGY ignores -m / --model in v1.10.0 and
    does not banner the model in --print mode, so a literal --model
    value would be recorded as model_used without any wrapper-side
    proof. Pass --model auto (or omit --model — it defaults to auto)
    and the receipt will honestly record resolved_model=cli-default-
    unknown. See docs/specs/v1.10.0-agy-google-dispatch-spec.md §7.
EOF
  exit 64
fi

# ADR 0007 §4 + v1.6: gpt-family dispatches MUST use a literal gpt-*
# model identifier. The framework records both `family: gpt` and the
# specific model id so a gpt-family run is distinguishable from a
# codex-family run that happens to share the openai substrate. Variant
# binding (--family-as gpt-4o / gpt-5 etc.) is deferred to v1.7 because
# OpenAI's model lifecycle moves fast and warrants its own design pass.
if [[ "$family" == "gpt" ]]; then
  if [[ "$model" == "auto" ]]; then
    echo "dispatch-family-review: --family gpt requires --model <gpt-* literal> (not 'auto')." >&2
    echo "    GPT-family dispatches must record a specific gpt-* model id to" >&2
    echo "    distinguish from codex-family runs through the same OpenAI substrate." >&2
    echo "    Example: --family gpt --orchestrator-family gpt --model gpt-5" >&2
    exit 64
  fi
  case "$model" in
    gpt|gpt-*) ;;
    *)
      echo "dispatch-family-review: --family gpt --model='$model' is not a gpt-* identifier." >&2
      echo "    GPT-family dispatches must select an OpenAI gpt-* model" >&2
      echo "    (e.g., gpt-5, gpt-4o, gpt-4-turbo). v1.6 rejects non-gpt-* models" >&2
      echo "    so receipts cannot be silently relabeled as gpt while running an" >&2
      echo "    o-series codex model." >&2
      exit 64
      ;;
  esac
fi

# Issue #5 (PR #6 caveat): --family-as <variant> binds the receipt's
# family field to a specific model variant (e.g., claude-sonnet) so a
# receipt can't claim claude-sonnet while the wrapper resolved --model
# auto to claude-opus (== author family). Constraints:
#   - The variant's provider must equal --family (no cross-provider
#     relabeling).
#   - --model must be a literal that matches the variant suffix (no
#     --model auto, since auto would let the CLI default drift away
#     from the claimed variant).
#   - --orchestrator-family must equal --family (P14 same-family
#     self-selection — already enforced for any literal --model).
canonical_family="${family_as:-$family}"
if [[ -n "$family_as" ]]; then
  case "$family_as" in
    claude-opus|claude-sonnet|claude-haiku) variant_provider="claude" ;;
    codex|codex-*) variant_provider="codex" ;;
    gemini|gemini-*) variant_provider="gemini" ;;
    gpt|gpt-*)
      # v1.6: gpt variant binding is deliberately deferred to v1.7.
      # OpenAI's model lifecycle is fast-moving (gpt-4 → gpt-4-turbo
      # → gpt-4o → gpt-5 …) and a strict-P3-grade variant allowlist
      # needs its own design pass for model-id stability + receipt-
      # binding semantics. Use --family gpt --model <gpt-* literal>
      # for v1.6; the bare --family records `family: gpt` in receipts.
      echo "dispatch-family-review: --family-as=$family_as not supported in v1.6.0" >&2
      echo "    (gpt variant binding deferred to v1.7+; use --family gpt --model <gpt-* literal>)" >&2
      exit 64
      ;;
    *)
      echo "dispatch-family-review: --family-as=$family_as is not a recognized variant (claude-opus|claude-sonnet|claude-haiku|codex|codex-*|gemini|gemini-*)" >&2
      exit 64
      ;;
  esac
  if [[ "$variant_provider" != "$family" ]]; then
    echo "dispatch-family-review: --family-as=$family_as resolves to provider '$variant_provider' which does not match --family='$family' (no cross-provider relabeling)" >&2
    exit 64
  fi
  if [[ "$model" == "auto" ]]; then
    echo "dispatch-family-review: --family-as=$family_as requires --model <variant> (not 'auto') so the actual model invoked matches the claimed variant" >&2
    echo "    e.g. --family claude --family-as claude-sonnet --model sonnet --orchestrator-family claude" >&2
    exit 64
  fi
  case "$family_as" in
    claude-opus)
      [[ "$model" == "opus"   || "$model" == claude-opus*   ]] || {
        echo "dispatch-family-review: --family-as=claude-opus requires --model opus (or claude-opus-*); got --model=$model" >&2
        exit 64
      } ;;
    claude-sonnet)
      [[ "$model" == "sonnet" || "$model" == claude-sonnet* ]] || {
        echo "dispatch-family-review: --family-as=claude-sonnet requires --model sonnet (or claude-sonnet-*); got --model=$model" >&2
        exit 64
      } ;;
    claude-haiku)
      [[ "$model" == "haiku"  || "$model" == claude-haiku*  ]] || {
        echo "dispatch-family-review: --family-as=claude-haiku requires --model haiku (or claude-haiku-*); got --model=$model" >&2
        exit 64
      } ;;
  esac
fi

# F18: dispatch_id is interpolated into canonical prompt/raw filenames
# (review-board/.prompts/<dispatch-id>.md etc.). A traversal-unsafe
# value — e.g., '../../playbook' — would resolve outside review-board/
# and could overwrite arbitrary repo files. Reject anything outside the
# safe-basename character set BEFORE any file write. Matches the
# verifier's intent-parse validation.
dispatch_id_re='^[A-Za-z0-9._-]+$'
if [[ ! "$dispatch_id" =~ $dispatch_id_re ]]; then
  echo "dispatch-family-review: --dispatch-id '$dispatch_id' must match $dispatch_id_re" >&2
  echo "    dispatch_id is interpolated into prompt/raw filenames; traversal-unsafe values are refused." >&2
  exit 64
fi

if [[ ! -r "$prompt_file" ]]; then
  echo "dispatch-family-review: --prompt-file not readable: $prompt_file" >&2
  exit 64
fi
if [[ ! -r "$intent_file" ]]; then
  echo "dispatch-family-review: --intent-file not readable: $intent_file" >&2
  exit 64
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
bundle="$(cd "$here/.." && pwd)"

# F31 (v1.6.1 / Issue #53): adopter-root resolution must agree with
# verify-family-dispatch.sh:detect_repo_root. The pre-v1.6.1 wrapper only
# recognized the self-test layout `frameworks/<name>/`; in the adopter
# layout `<adopter>/.llm-dev/framework/` it fell through to repo_root=
# $bundle, so `artifact_root: review-board` resolved under the framework
# submodule (`<adopter>/.llm-dev/framework/review-board/`) while the
# verifier (invoked from the adopter repo) correctly anchored at
# `<adopter>/review-board/`. The two scripts disagreed and committed
# receipts encoded the wrong adopter-relative paths.
#
# Walk-up rules (mirror verify-family-dispatch.sh:detect_repo_root):
#   1) --adopter-root CLI flag wins when given.
#   2) `<bundle>/../<name>` where dir contains `.llm-dev/config.yaml`
#      (PRIMARY adopter marker) — definitive signal.
#   3) `<bundle>/../..` self-test layout where parent dir name is
#      `frameworks` (existing behavior preserved).
#   4) Walk upward from $bundle looking for `.llm-dev/config.yaml` (8
#      levels max), then `.git`, then `manifests/`.
#   5) Final fallback: $bundle (self-tests inside the framework checkout
#      with no parent adopter and no .git).
find_adopter_root() {
  local start="$1" cur parent_name
  cur="$(cd "$start" && pwd -P)"
  for _ in 1 2 3 4 5 6 7 8; do
    if [[ -f "$cur/.llm-dev/config.yaml" ]]; then
      printf '%s\n' "$cur"; return 0
    fi
    if [[ -d "$cur/.git" ]] || [[ -d "$cur/manifests" ]]; then
      printf '%s\n' "$cur"; return 0
    fi
    if [[ "$cur" == "/" ]]; then break; fi
    cur="$(dirname "$cur")"
  done
  # F31: final fallback when no markers are reachable. Mirrors
  # verify-family-dispatch.sh:detect_repo_root's
  # `bundle_path.parent.name in {"frameworks", ".llm-dev"}` branch so the
  # wrapper and verifier agree even in pathological setups (e.g., a
  # bare framework checkout outside any adopter repo). Real adopters
  # always carry .git or .llm-dev/config.yaml; this fallback exists
  # only to keep the two helpers structurally identical.
  parent_name="$(basename "$(dirname "$start")")"
  if [[ "$parent_name" == "frameworks" ]] || [[ "$parent_name" == ".llm-dev" ]]; then
    (cd "$start/../.." && pwd -P)
    return 0
  fi
  printf '%s\n' "$start"
}

if [[ -n "$adopter_root_arg" ]]; then
  if [[ ! -d "$adopter_root_arg" ]]; then
    echo "dispatch-family-review: --adopter-root path does not exist: $adopter_root_arg" >&2
    exit 64
  fi
  repo_root="$(cd "$adopter_root_arg" && pwd -P)"
elif [[ "$(basename "$(dirname "$bundle")")" == "frameworks" ]]; then
  repo_root="$(cd "$bundle/../.." && pwd)"
else
  repo_root="$(find_adopter_root "$bundle")"
fi

# v1.7.1 Workstream A: realpath-based adopter-root containment pre-flight.
# Asserts the candidate path resolves inside $repo_root (the adopter root)
# and — in adopter mode (repo_root != bundle) — NOT under $bundle (the
# framework submodule). Catches the class of bug where a path string-
# contains under adopter_root but realpaths into .llm-dev/framework, /etc,
# or via symlink escape. The existing F19/F23 checks below still apply
# their own rb_lexical containment; this pre-flight runs first and exits
# 65 with the canonical 6-line operator diagnostic the v1.7.1 handoff
# Workstream A requires.
v171_containment_check() {
  local candidate="$1" source_label="$2"
  [[ -n "$candidate" ]] || return 0
  python3 - "$repo_root" "$bundle" "$candidate" "$source_label" <<'PY' || exit $?
import sys
from pathlib import Path
ar, fr, cand, src = sys.argv[1:5]
sys.path.insert(0, str(Path(fr) / "scripts" / "_lib"))
from adopter_root import assert_path_contained, ContainmentError
try:
    assert_path_contained(cand, Path(ar), Path(fr), command_or_field=src)
except ContainmentError as e:
    print(e.format_diagnostic(), file=sys.stderr)
    sys.exit(65)
PY
}

# ---- M8: artifact-root resolution ------------------------------------
#
# Resolve the configured `artifact_root` (repo-relative path) from the
# intent's top-level field and/or the --artifact-root CLI flag. Both
# are OPTIONAL; when both are declared, they MUST match (mismatch →
# exit 64). When neither declares, the default is the legacy
# `<bundle>/review-board` root (v1.3 behavior).
#
# Security invariants preserved under the configured root:
# - F19 / F22 / F23 / F25 / F26 / F27 symlink + traversal + _invalidated/
#   checks apply to the configured root identically.
# - No CLI-flag-provided root is accepted if the intent declares a
#   different root (prevents orchestrator-side override of the intent's
#   declared boundary).
intent_artifact_root="$(python3 - "$intent_file" <<'PY'
import sys, yaml
with open(sys.argv[1]) as f:
    intent = yaml.safe_load(f) or {}
v = intent.get("artifact_root") or ""
print(v.strip().rstrip("/"))
PY
)"
cli_artifact_root="${artifact_root_arg%/}"

# Reconcile.
if [[ -n "$cli_artifact_root" && -n "$intent_artifact_root" ]]; then
  if [[ "$cli_artifact_root" != "$intent_artifact_root" ]]; then
    echo "dispatch-family-review: refusing — --artifact-root='$cli_artifact_root' disagrees with intent.artifact_root='$intent_artifact_root'" >&2
    echo "    (intent's declaration is authoritative; either align the CLI flag or omit it)" >&2
    exit 64
  fi
fi
if [[ -n "$intent_artifact_root" ]]; then
  artifact_root_eff="$intent_artifact_root"
elif [[ -n "$cli_artifact_root" ]]; then
  artifact_root_eff="$cli_artifact_root"
else
  artifact_root_eff=""
fi

# Compute lexical absolute root + relative prefixes used downstream.
if [[ -n "$artifact_root_eff" ]]; then
  # v1.4+ configured root: repo-relative. All expected_artifact /
  # result-file / .prompts / .raw paths live under this root.
  if [[ "${artifact_root_eff:0:1}" == "/" ]]; then
    echo "dispatch-family-review: refusing — artifact_root must be repo-relative, got absolute: '$artifact_root_eff'" >&2
    exit 64
  fi
  # M8 (1.1-fix): reject values that resolve OUTSIDE the repo root.
  # A value like '../outside' or '../../tmp/evil' would otherwise
  # relocate the trusted F19/F23 boundary to an arbitrary filesystem
  # location, defeating the entire overwrite-containment guarantee.
  # Check uses .resolve() (filesystem-aware, follows symlinks) so
  # in-repo symlinks pointing outside are also rejected. Repo_root is
  # resolved too (handles /var vs /private/var on macOS).
  if ! python3 - "$repo_root" "$artifact_root_eff" <<'PY'
import sys
from pathlib import Path
repo_root = Path(sys.argv[1]).resolve()
artifact_root = sys.argv[2]
candidate = (repo_root / artifact_root).resolve()
try:
    candidate.relative_to(repo_root)
except ValueError:
    sys.exit(1)
sys.exit(0)
PY
  then
    echo "dispatch-family-review: refusing — artifact_root='$artifact_root_eff' resolves outside repo root '$repo_root'" >&2
    echo "    (values like '../outside' or in-repo symlinks pointing outside the repo are rejected; artifact_root must stay inside the repo boundary)" >&2
    exit 64
  fi
  rb_lexical_abs="$repo_root/$artifact_root_eff"
  prompts_rel_dir="$artifact_root_eff/.prompts"
  prompts_abs_dir="$repo_root/$prompts_rel_dir"
  raw_rel_dir="$artifact_root_eff/.raw"
  raw_abs_dir="$repo_root/$raw_rel_dir"
else
  # Legacy v1.3 default: bundle/review-board.
  rb_lexical_abs="$bundle/review-board"
  prompts_rel_dir="review-board/.prompts"
  prompts_abs_dir="$bundle/$prompts_rel_dir"
  raw_rel_dir="review-board/.raw"
  raw_abs_dir="$bundle/$raw_rel_dir"
fi

# F27 (1.2-fix): reject a symlinked artifact root or existing parent
# component before creating .prompts/.raw or copying the prompt. The later
# artifact-path checks are too late: mkdir -p would already write through a
# symlinked root.
root_symlink_check="$(python3 - "$rb_lexical_abs" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1])
cur = Path(root.anchor) if root.is_absolute() else Path(".")
parts = root.parts[1:] if root.is_absolute() else root.parts
for part in parts:
    cur = cur / part
    if cur.is_symlink():
        print(f"SYMLINK:{cur}", end="")
        sys.exit(1)
    if not cur.exists():
        break
print("OK", end="")
PY
)" || true
case "$root_symlink_check" in
  OK) ;;
  SYMLINK:*)
    echo "dispatch-family-review: refusing — artifact_root path traverses a symlink before wrapper writes: ${root_symlink_check#SYMLINK:}" >&2
    exit 64
    ;;
  *)
    echo "dispatch-family-review: artifact_root symlink preflight failed: $root_symlink_check" >&2
    exit 1
    ;;
esac

# F15 (v1.3+): canonical prompt + raw dirs under the configured root.
# Both paths are repo-relative OR bundle-relative (legacy) so the
# committed dispatch-result.yaml is portable across checkouts.
# Host-local --raw-dir override was dropped — portability wins over
# flexibility here.
mkdir -p "$prompts_abs_dir" "$raw_abs_dir"

# F22: symlink-safe canonical dirs. A pre-existing symlink at
# review-board/.prompts/ or review-board/.raw/ would redirect every
# subsequent wrapper write (prompt copy, stdout redirect, stderr
# redirect) to wherever the symlink points. The F19 artifact-path
# boundary check does not catch this because .prompts/ and .raw/ are
# the wrapper's OWN write paths, not expected_artifact.
for d in "$prompts_abs_dir" "$raw_abs_dir"; do
  if [[ -L "$d" ]]; then
    echo "dispatch-family-review: refusing — canonical dir is a symlink: $d" >&2
    exit 1
  fi
done

# Issue #61: every wrapper execution gets a capture-specific namespace.
# Earlier versions named prompt/raw/stderr files by bare dispatch_id, so
# a redispatch could overwrite bytes referenced by an older receipt.
dispatch_round="${receipt_round:-1}"
capture_id="$(python3 - "$dispatch_id" "$dispatch_round" "$$" <<'PY'
import datetime as dt
import secrets
import sys

dispatch_id, round_s, pid = sys.argv[1:4]
stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
print(f"{dispatch_id}.r{round_s}.c{stamp}.{pid}.{secrets.token_hex(16)}")
PY
)"

# Always copy to the capture-specific canonical prompt path. Even when
# the caller supplies a prompt already under .prompts/, reusing it would
# make later rounds able to mutate earlier receipt evidence.
prompt_abs_input="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$prompt_file")"
canonical_prompt_abs="$prompts_abs_dir/${capture_id}.md"
# F22: rm -f before cp removes any pre-existing entry (including
# symlinks) at the canonical path. Without this, a symlink planted
# at .prompts/<capture-id>.md → ../../playbook.md would redirect
# cp's write to playbook.md. rm -f deletes the symlink itself, not
# its target; the subsequent cp creates a new regular file.
if [[ "$prompt_abs_input" != "$canonical_prompt_abs" ]]; then
  rm -f "$canonical_prompt_abs"
  cp "$prompt_file" "$canonical_prompt_abs"
fi
prompt_path_rel="$prompts_rel_dir/${capture_id}.md"
# F22: the canonical prompt must end up as a regular file (not a symlink
# the adopter may have pre-placed when passing --prompt-file pointing
# inside .prompts/). Defense-in-depth against the use-as-is branch.
if [[ -L "$canonical_prompt_abs" ]]; then
  echo "dispatch-family-review: refusing — canonical prompt path is a symlink: $canonical_prompt_abs" >&2
  exit 1
fi
raw_output_path_rel="$raw_rel_dir/${capture_id}.raw.txt"
stderr_path_rel="$raw_rel_dir/${capture_id}.stderr.txt"
agy_transcript_final_path_rel="$raw_rel_dir/${capture_id}.agy-final.md"
agy_transcript_binding_path_rel="$raw_rel_dir/${capture_id}.agy-binding.json"

# ---- prerequisite check ---------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
  echo "dispatch-family-review: python3 missing" >&2
  exit 2
fi
if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "dispatch-family-review: python3 pyyaml missing" >&2
  exit 2
fi

# Issue #122: validate/normalize the wrapper-owned --timeout watchdog
# duration BEFORE any provider execution. Accepts a bare number of
# seconds or an s/m/h suffix; anything else (or a value <= 0) is a usage
# error (exit 64), so a bad --timeout fails fast rather than during a
# dispatch attempt.
#
# B.1 finding B3: a supplied-but-empty --timeout (a trailing `--timeout`
# with no value, or `--timeout ''`) must ALSO be a usage error — otherwise
# the watchdog would silently disable and the provider would run unbounded,
# defeating the flag's entire purpose. Distinguish "not supplied" from
# "supplied empty" via timeout_seen.
if [[ "$timeout_seen" == "1" && -z "$dispatch_timeout" ]]; then
  echo "dispatch-family-review: --timeout requires a duration argument (seconds or an s/m/h suffix, e.g. 90s, 3m); refusing to run unbounded" >&2
  exit 64
fi
if [[ -n "$dispatch_timeout" ]]; then
  dispatch_timeout_seconds="$(python3 - "$dispatch_timeout" <<'PY'
import re
import sys

raw = sys.argv[1].strip().lower()
m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)([smh]?)", raw)
if not m:
    raise SystemExit(64)
value = float(m.group(1))
unit = m.group(2) or "s"
factor = {"s": 1, "m": 60, "h": 3600}[unit]
seconds = value * factor
if seconds <= 0:
    raise SystemExit(64)
print(("%f" % seconds).rstrip("0").rstrip("."))
PY
)" || {
    echo "dispatch-family-review: invalid --timeout duration '$dispatch_timeout' (use seconds or an s/m/h suffix, e.g. 90s, 3m)" >&2
    exit 64
  }
fi

# ---- V2-I228 (#228): PRE-SPEND circuit-breaker gate -------------------
#
# This is the enforcement point the #228 bound needs to be real. The B.1
# board established that `rg -n 'verify-circuit-breaker|CB-STATE'` returned
# NO integration in this wrapper: verify-circuit-breaker.sh was a pure
# analyzer, so an EXHAUSTED manifest did not prevent the provider call, and
# the claim "enforced BEFORE provider spend" was not delivered. The gate
# below runs the real verifier and REFUSES to dispatch before
# invoke_cli_attempt — i.e. before any provider spend, and therefore before
# the fallback chain too, since that only runs later.
#
# D.2 board correction 1 (codex P1) — THE GOVERNING MANIFEST IS MANDATORY ON
# A REVIEW DISPATCH. It used to be optional: omitting both flags printed
# `CB-GATE=not-enforced` and continued into the provider attempt, and this
# repo's OWN #246 wrapper fixture reproduced the bypass (its normal
# run_auto_dispatch supplied neither flag and still recorded successful
# provider-backed receipts). Visibility is not enforcement. A bound a caller
# can silently decline is not a bound — deliberately, or through stale
# orchestration that simply never learned the flag. #228/#246 govern every
# later certification wave, so an opt-in control weakens all of them. A
# review dispatch with no governing manifest is now a USAGE ERROR (exit 64)
# raised here, before any provider call.
#
# THE GOVERNED CLASS — "REVIEW DISPATCH": any invocation that declares
# --phase, or that appends a strict-P3 lifecycle receipt via
# --append-receipt. That is the same class this wrapper already calls
# review/verifier dispatches when it restricts --phase to B.1|B.2|D.2|D.5.
#
# THE CARVE-OUT, named and narrow — "NON-REVIEW-DISPATCH": an invocation
# that declares NEITHER --phase NOR --append-receipt (wrapper-mechanics
# fixtures, capability/route probes, non-receipted utility dispatches). It
# has no phase, no round, and no receipt, so there is no review-cycle tuple
# for the #228 budget to bound. It is provably unreachable FROM a review
# dispatch, by a two-step chain with no third door:
#   (1) --append-receipt REQUIRES --phase (exit 64, enforced above at the
#       strict-P3 receipt-provenance check — "no unknown loophole");
#   (2) --phase REQUIRES a governing manifest (exit 64, enforced here).
# Therefore NO manifestless invocation can emit a strict-P3 lifecycle
# receipt or record a receipt phase, so it cannot occupy a review-board
# seat: strict-P3 boards are receipt-bound (scripts/verify-lifecycle.sh).
# Both legs are asserted in examples/circuit-breaker-bound-fixture.sh.
#
# D.2 board correction 2 (codex, capability-probe ordering) — THE GATE PRECEDES
# EVERY LOCAL EXECUTION OF THE PROVIDER BINARY as well as the provider
# round-trip: the `--version` probe, the `claude --help` alias probe, the AGY
# `--help`/`--version`/`auth status` probes, and the R-27 version-signature gate
# all run after it. Previously the gate sat immediately before
# invoke_cli_attempt, so an exhausted seat still executed the untrusted binary
# locally three times first. No prompt and no spend were involved, but "no local
# side effect either" is strictly better and costs nothing. The fixture proves
# the reorder with a SECOND marker the fake CLI touches on `--version`/`--help`.
#
# ROUND-4 (P1/P2-3) REFINEMENT OF THAT ORDERING. The D.2 correction achieved it by
# hoisting the gate ABOVE CLI binary resolution, which also put the pre-spend claim
# above every dependency and usage refusal — so a missing binary or a wrong provider
# stem consumed attempt budget with nothing executed. The gate transaction now sits
# immediately before the FIRST provider binary execution instead, which keeps the
# D.2 property in full (nothing between here and the transaction executes the
# provider binary — `command -v`, `basename`, `realpath` and the allowlist regex do
# not) while making a zero-provider refusal cost nothing. What remains at THIS point
# is only the governing-manifest requirement and manifest readability; see the
# transaction block just above `provider probe`.
#
# Disclosed consequence of the hoist: the gate's role token is the caller's
# --lens, which is validated against the intent entry's `role` LATER (the
# intent cross-check). A mismatched --lens therefore cannot be used to dodge
# a tuple-scoped exhaustion, because the cross-check refuses the dispatch
# before any provider call — but the gate itself sees the unvalidated token,
# and the deliverable-wide treadmill bound (always in gate scope) is what
# actually catches role/family rotation.
#
# Fail-closed: an unreadable manifest, a schema violation (exit 1) or a
# missing dependency (exit 2) all refuse the dispatch — a governing manifest
# we cannot evaluate must not authorize spend.
#
# Honest residual, unchanged by this correction: naming a manifest that
# records no history still clears the gate. That is the already-disclosed
# manifest-honesty boundary (`review_rounds` carries no signature or hash
# chain, so an operator with write access can under-report it), NOT a
# silent decline: the caller must name a file, the path is printed with
# CB-GATE=passed, and the named file is the deliverable's durable evidence.
# Omission — which required no declaration at all — is now impossible.
cb_gate_manifest="$circuit_breaker_manifest"
if [[ -z "$cb_gate_manifest" && -n "$manifest_file" ]]; then
  cb_gate_manifest="$manifest_file"
fi
cb_review_dispatch=0
if [[ -n "$receipt_phase" || -n "$append_receipt" ]]; then
  cb_review_dispatch=1
fi
if [[ "$cb_review_dispatch" -eq 1 && -z "$cb_gate_manifest" ]]; then
  echo "dispatch-family-review: refusing — CB-GATE=no-governing-manifest. This is a REVIEW dispatch (declares${receipt_phase:+ --phase $receipt_phase}${append_receipt:+ --append-receipt}) and a review dispatch MUST name the manifest that governs its #228 review-cycle budget." >&2
  echo "    Pass --circuit-breaker-manifest <path> (or --manifest <path>) naming the manifest that carries this deliverable's review_rounds history." >&2
  echo "    NO provider call was made and the provider binary was not executed locally. The #228 bound is not caller-optional: a dispatch cannot decline to declare its review history (V2-I228 / #228, D.2 codex P1)." >&2
  echo "    The only manifestless class is NON-REVIEW-DISPATCH (no --phase and no --append-receipt), which by construction can never emit a strict-P3 receipt or occupy a review-board seat." >&2
  exit 64
fi
# ---- #228 GATE-AND-CLAIM TRANSACTION: MOVED (ROUND-4 POST-BOARD, P1/P2-3) ----
#
# The identity binding, the atomic gate-and-claim transaction and the budget
# report used to sit HERE, above CLI binary resolution. Round 4 moved them to
# sit IMMEDIATELY BEFORE THE FIRST PROVIDER BINARY EXECUTION, so that every
# side-effect-free validation and every executable-resolution check runs BEFORE
# any attempt budget is consumed. See the block just above `provider probe`.
#
# What REMAINS here is only what must refuse before anything else happens: the
# governing-manifest requirement (a usage error) and the manifest readability
# check. Neither reads the ledger, neither takes the lock, neither claims.
if [[ -n "$cb_gate_manifest" && ! -f "$cb_gate_manifest" ]]; then
  echo "dispatch-family-review: refusing — circuit-breaker manifest not readable: $cb_gate_manifest (pre-spend gate fails closed; no provider call made)" >&2
  exit 3
fi

# ---- CLI binary resolution ------------------------------------------

# ADR 0007 §4 + v1.6: the gpt family has no standalone CLI binary on
# any supported host. The dispatch wrapper routes --family gpt through
# the codex CLI substrate (codex authenticates as ChatGPT and hits the
# OpenAI API). The receipt records family=gpt (the role identity) and
# execution_cli=codex (the real binary), with cross-provider-adversarial
# accounting handled by PROVIDER_EQUIVALENCE in the verifiers. macOS's
# /usr/sbin/gpt is the GPT-partition tool, NOT a ChatGPT CLI; the early
# bypass below ensures command -v gpt is never consulted for --family gpt.
expected_cli="$family"
gpt_via_codex_substrate=0
if [[ "$family" == "gpt" ]]; then
  expected_cli="codex"
  gpt_via_codex_substrate=1
fi

# v1.10.0 Slice 2: when --expected-cli agy was accepted above, override
# expected_cli to 'agy' so the binary lookup, allowlist, and stem guard
# select the AGY binary. The family stays 'gemini' (provider equivalence
# class google), the result entry records execution_cli=agy.
if [[ "$gemini_via_agy_substrate" == "1" ]]; then
  expected_cli="agy"
fi
if [[ "$opencode_route" == "1" ]]; then
  expected_cli="opencode"
fi

if [[ -n "$cli_binary_override" ]]; then
  resolved_exec="$cli_binary_override"
else
  resolved_exec="$(command -v "$expected_cli" 2>/dev/null || true)"
fi

if [[ -z "$resolved_exec" || ! -x "$resolved_exec" ]]; then
  if [[ "$gpt_via_codex_substrate" == "1" ]]; then
    echo "dispatch-family-review: --family gpt requires the codex CLI substrate; codex binary not found on PATH" >&2
    echo "    (ADR 0007 section 4: v1.6 routes gpt-family dispatches through codex exec with a gpt-* model)" >&2
    exit 2
  elif [[ "$gemini_via_agy_substrate" == "1" ]]; then
    echo "dispatch-family-review: halting expected-cli-unavailable" >&2
    echo "    (intent expected_cli=agy but AGY binary not found on PATH;" >&2
    echo "    direct Gemini CLI fallback is retired)" >&2
    exit 1
  else
    echo "dispatch-family-review: CLI binary '$expected_cli' not found on PATH" >&2
    exit 2
  fi
fi

resolved_realpath="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$resolved_exec")"
resolved_exec_base="$(basename "$resolved_exec")"
realpath_base="$(basename "$resolved_realpath")"

# F1: real CLIs resolve to names like `codex-aarch64-apple-darwin`
# (Homebrew binary naming) or `gemini.js` (npm script entrypoint), so strict
# equality against {codex,gemini,claude} rejects the real installed CLIs.
# The regex below allows the stem-name optionally followed by either a
# known script extension (.js/.mjs/.cjs/.py/.exe) or a dash-separated tail
# (arch/version triples etc.). Anchored at both ends.
stem_of_basename() {
  # Leading stem: everything before the first '.' or '-'.
  #   codex                       -> codex
  #   codex-aarch64-apple-darwin  -> codex
  #   gemini.js                   -> gemini
  local b="$1"
  printf '%s' "${b%%[.-]*}"
}

is_known_claude_version_manager_realpath() {
  local fam="$1"
  local exec_path="$2"
  local exec_base="$3"
  local realpath="$4"
  local real_base="$5"
  local version_re='^[0-9]+([.][0-9]+){1,3}([-+][A-Za-z0-9._-]+)?$'

  [[ "$fam" == "claude" ]] || return 1
  [[ "$exec_base" == "claude" ]] || return 1
  [[ "$real_base" =~ $version_re ]] || return 1
  [[ "$exec_path" == "$HOME/.local/bin/claude" ]] || return 1
  [[ "$realpath" == "$HOME/.local/share/claude/versions/$real_base" ]] || return 1
  [[ -x "$realpath" && ! -L "$realpath" ]]
}

allow_re='^(codex|gemini|claude|agy|opencode)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$'
if [[ "$realpath_base" =~ $allow_re ]]; then
  provider_stem_for_check="$(stem_of_basename "$realpath_base")"
  provider_check_source="realpath basename"
elif is_known_claude_version_manager_realpath "$family" "$resolved_exec" "$resolved_exec_base" "$resolved_realpath" "$realpath_base"; then
  # Claude Code's version manager exposes `claude` as the executable while
  # resolving from ~/.local/bin/claude to ~/.local/share/claude/versions/<version>.
  # Keep the exception narrow: arbitrary provider-named PATH entries and
  # /tmp/.../claude/versions/<version> shims must not launder a realpath
  # whose basename fails the provider allowlist.
  provider_stem_for_check="claude"
  provider_check_source="Claude Code version-manager path"
else
  echo "dispatch-family-review: refusing — resolved binary basename '$realpath_base' is not a provider allowlist match, and executable-basename fallback is only allowed for Claude Code version-manager paths (exec basename '$resolved_exec_base')" >&2
  echo "    resolved executable: $resolved_exec" >&2
  echo "    resolved realpath: $resolved_realpath" >&2
  exit 1
fi

if [[ "$gpt_via_codex_substrate" == "1" ]]; then
  # ADR 0007 section 4: gpt-family is explicitly allowed to resolve to
  # the codex binary. Enforce that the substrate IS codex (not some
  # unrelated binary that happens to be on PATH) -- the realpath stem
  # must be exactly codex and the wrapper's expected_cli was already
  # set to codex above.
  if [[ "$provider_stem_for_check" != "codex" ]]; then
    echo "dispatch-family-review: refusing — --family gpt requires the codex substrate, but $provider_check_source stem is '$provider_stem_for_check' (exec basename: '$resolved_exec_base'; realpath basename: '$realpath_base')" >&2
    echo "    resolved executable: $resolved_exec" >&2
    echo "    resolved realpath: $resolved_realpath" >&2
    echo "    v1.6 gpt-family substrate is codex CLI only (ADR 0007 section 4)" >&2
    exit 1
  fi
elif [[ "$gemini_via_agy_substrate" == "1" ]]; then
  # v1.10.0 Slice 2: gemini-family via AGY substrate. Mirror the gpt-
  # via-codex stem guard: the realpath stem must be exactly 'agy', not
  # some unrelated binary that happens to be on PATH. The wrapper's
  # expected_cli was already set to 'agy' above. The receipt records
  # family=gemini + execution_cli=agy; provider equivalence class
  # remains google. There is no family=agy.
  if [[ "$provider_stem_for_check" != "agy" ]]; then
    echo "dispatch-family-review: refusing — --expected-cli agy requires the AGY binary, but $provider_check_source stem is '$provider_stem_for_check' (exec basename: '$resolved_exec_base'; realpath basename: '$realpath_base')" >&2
    echo "    resolved executable: $resolved_exec" >&2
    echo "    resolved realpath: $resolved_realpath" >&2
    echo "    v1.10.0 gemini-family AGY substrate accepts the agy binary only (docs/specs/v1.10.0-agy-google-dispatch-spec.md §5)" >&2
      exit 1
  fi
elif [[ "$opencode_route" == "1" ]]; then
  # OpenCode advisory substrate. The realpath stem must be exactly
  # opencode; the receipt records the real family + execution_cli=opencode.
  if [[ "$provider_stem_for_check" != "opencode" ]]; then
    echo "dispatch-family-review: refusing — --expected-cli opencode requires the OpenCode binary, but $provider_check_source stem is '$provider_stem_for_check' (exec basename: '$resolved_exec_base'; realpath basename: '$realpath_base')" >&2
    echo "    resolved executable: $resolved_exec" >&2
    echo "    resolved realpath: $resolved_realpath" >&2
    echo "    OpenCode advisory routes accept the opencode binary only; family remains $family" >&2
    exit 1
  fi
elif [[ "$provider_stem_for_check" != "$family" ]]; then
  echo "dispatch-family-review: refusing — --family='$family' but $provider_check_source stem is '$provider_stem_for_check' (exec basename: '$resolved_exec_base'; realpath basename: '$realpath_base')" >&2
  echo "    resolved executable: $resolved_exec" >&2
  echo "    resolved realpath: $resolved_realpath" >&2
  echo "    this is the guard against the v1.3.0 incident class (wrapper pointing at wrong provider)" >&2
  exit 1
fi

# ---- AGY health preflight: MOVED (ROUND-4 POST-BOARD, P1/P2-3) -------
#
# The AGY `--help` / `auth status` preflight EXECUTES the provider binary, so it
# now runs AFTER the gate-and-claim transaction rather than before it. It moved
# together with the transaction; see just below the transaction block above the
# provider probe.

# ---- intent cross-check ---------------------------------------------

intent_check="$(python3 - "$intent_file" "$dispatch_id" "$canonical_family" "${preferred_execution_cli:-$expected_cli}" "$model" "$artifact_path" "$lens" "${expected_cli_override:-}" <<'PY'
import sys, yaml
intent_path, did, fam, cli, model, artifact, lens, cli_override = sys.argv[1:9]
# v1.10.0 Slice 5: cli is the wrapper PREFERRED execution CLI, not the
# active execution CLI. Historical fallback fields are no longer
# populated because execution_cli_fallback.allowed=true is retired.
# A non-empty --expected-cli is an operator-side override
# and is allowed to differ from intent.expected_cli; the result writer
# records that mismatch so the verifier can audit it later.
with open(intent_path) as f:
    intent = yaml.safe_load(f) or {}
entries = [d for d in (intent.get("dispatches") or []) if d.get("dispatch_id") == did]
if not entries:
    print(f"ERR no intent entry with dispatch_id={did!r}")
    sys.exit(1)
if len(entries) > 1:
    print(f"ERR multiple intent entries with dispatch_id={did!r}")
    sys.exit(1)
d = entries[0]
problems = []
if d.get("family") != fam:
    problems.append(f"intent.family={d.get('family')!r} != --family={fam!r}")
if cli_override:
    if cli != cli_override:
        problems.append(f"--expected-cli override {cli_override!r} != --family derived cli={cli!r}")
elif d.get("expected_cli") != cli:
    problems.append(f"intent.expected_cli={d.get('expected_cli')!r} != --family derived cli={cli!r}")
if d.get("expected_model") != model:
    problems.append(f"intent.expected_model={d.get('expected_model')!r} != --model={model!r}")
if d.get("expected_artifact") != artifact:
    problems.append(f"intent.expected_artifact={d.get('expected_artifact')!r} != --artifact-path={artifact!r}")
if d.get("role") != lens:
    problems.append(f"intent.role={d.get('role')!r} != --lens={lens!r}")
if problems:
    print("ERR " + "; ".join(problems))
    sys.exit(1)
print("OK " + (d.get("evidence_cap") or ""))
PY
)" || {
  echo "dispatch-family-review: intent cross-check failed" >&2
  echo "    $intent_check" >&2
  exit 1
}

# Parse "OK <cap>" or blank.
intent_cap="${intent_check#OK }"
intent_cap="${intent_cap## }"

# Issue #87 (i87-lean): read the OPTIONAL dispatch-intent prompt_mode for this
# dispatch entry. Read from the already-validated intent, never from worker text.
# Falsification finding [P1]: distinguish KEY ABSENCE (legacy behavior: nothing is
# derived, guarded, or recorded — byte-compatible) from KEY PRESENCE. A present key
# whose value is falsey / non-string (false, 0, null, [], {}, "") must NOT collapse to
# the legacy path — it is a malformed prompt_mode and must fail closed (exit 64) before
# provider execution, like any other non-enum value.
_pm_intent_json="$(python3 - "$intent_file" "$dispatch_id" <<'PY'
import sys, json, yaml
intent_path, dispatch_id = sys.argv[1:3]
with open(intent_path, encoding="utf-8") as handle:
    intent = yaml.safe_load(handle) or {}
entries = [d for d in (intent.get("dispatches") or []) if d.get("dispatch_id") == dispatch_id]
if len(entries) != 1:
    raise SystemExit(1)
d = entries[0]
if "prompt_mode" not in d:
    print(json.dumps({"present": False, "value": ""}))
else:
    v = d["prompt_mode"]
    print(json.dumps({"present": True, "value": v.strip() if isinstance(v, str) else str(v)}))
PY
)" || {
  echo "dispatch-family-review: unable to read intent prompt_mode" >&2
  exit 1
}
intent_prompt_mode_present="$(printf '%s' "$_pm_intent_json" | python3 -c 'import sys,json; print("1" if json.load(sys.stdin)["present"] else "0")')"
intent_prompt_mode="$(printf '%s' "$_pm_intent_json" | python3 -c 'import sys,json; print(json.load(sys.stdin)["value"])')"

# The AGY transcript-final recovery binds its terminal model response to the
# same frontmatter identity that the normal F35 artifact gate requires. Read
# this from the already-validated intent rather than trusting any worker text.
#
# `phase` is deliberately taken from the dispatch-intent row, not from the
# later dispatch-result or worker verdict. A strict receipt phase, when one is
# supplied, must agree with it before a transcript-final recovery is allowed.
# This leaves a portable verifier an independently authored phase source.
intent_deliverable_id="$(python3 - "$intent_file" "$dispatch_id" <<'PY'
import sys, yaml

intent_path, dispatch_id = sys.argv[1:3]
with open(intent_path, encoding="utf-8") as handle:
    intent = yaml.safe_load(handle) or {}
entries = [d for d in (intent.get("dispatches") or []) if d.get("dispatch_id") == dispatch_id]
if len(entries) != 1:
    raise SystemExit(1)
print(str(intent.get("deliverable_id") or "").strip())
PY
)" || {
  echo "dispatch-family-review: unable to derive intent deliverable_id" >&2
  exit 1
}

intent_dispatch_phase="$(python3 - "$intent_file" "$dispatch_id" <<'PY'
import sys, yaml

intent_path, dispatch_id = sys.argv[1:3]
with open(intent_path, encoding="utf-8") as handle:
    intent = yaml.safe_load(handle) or {}
entries = [d for d in (intent.get("dispatches") or []) if d.get("dispatch_id") == dispatch_id]
if len(entries) != 1:
    raise SystemExit(1)
phase = entries[0].get("phase")
if phase is None:
    print("")
elif not isinstance(phase, str):
    raise SystemExit(1)
else:
    print(phase.strip())
PY
)" || {
  echo "dispatch-family-review: unable to derive a valid dispatch-intent phase" >&2
  exit 1
}

# ---- M5 (v1.4+): extract fallback_models chain for this dispatch ----
#
# Optional per-dispatch `fallback_models: [<model>, ...]` field in the
# intent entry names pre-authorized substitute models. On 429 detected
# on the primary invocation, the wrapper iterates the chain bounded at
# 2 attempts. Pre-declaration satisfies P14 (the orchestrator authored
# the chain at intent time; fallback is triggered by a provider-side
# capacity signal, not orchestrator whim at dispatch time).
#
# Output is a JSON array string. Empty array '[]' means no chain
# declared; no fallback will trigger.
fallback_models_out="$(python3 - "$intent_file" "$dispatch_id" "$family" <<'PY'
import re
import sys, yaml, json

intent_path, did, family = sys.argv[1:4]

def norm_model(value):
    return str(value or "").strip().lower()

def same_family_model(family, model):
    m = norm_model(model)
    if not m:
        return False
    if family == "gemini":
        return m.startswith("gemini-")
    if family == "claude":
        return m in {"opus", "sonnet", "haiku"} or m.startswith("claude-")
    if family == "codex":
        return (
            m.startswith("codex")
            or m.startswith("gpt-")
            or re.match(r"^o[0-9]", m) is not None
        )
    if family == "gpt":
        return m == "gpt" or m.startswith("gpt-")
    if family == "glm":
        return "/" not in m and (m == "glm" or m.startswith("glm-"))
    if family == "qwen":
        parts = m.split("/")
        return bool(parts) and all(
            part and re.match(r"^qwen(?:[0-9]+)?(?:[-_.:]|$)", part)
            for part in parts
        )
    return False

def merge_model_restrictions(intent, dispatch, family):
    problems = []
    denied = set()
    allowed_sets = []
    allowed_keys = {"denied_models", "allowed_models"}

    def read_policy(raw, label):
        if raw in (None, ""):
            return
        if not isinstance(raw, dict):
            problems.append(f"{label} must be a mapping")
            return
        extra = sorted(str(k) for k in raw.keys() if k not in allowed_keys)
        if extra:
            problems.append(f"{label} has unsupported key(s): {', '.join(extra)}")
        values = raw.get("denied_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.denied_models must be a list")
        else:
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.denied_models entries must be non-empty strings")
                else:
                    denied.add(norm_model(item))
        values = raw.get("allowed_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.allowed_models must be a list")
        elif values:
            allowed = set()
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.allowed_models entries must be non-empty strings")
                else:
                    allowed.add(norm_model(item))
            if allowed:
                allowed_sets.append(allowed)

    def normalized_top_policies(raw_top):
        policies = {}
        duplicates = []
        for raw_key, raw_policy in raw_top.items():
            key_norm = norm_model(raw_key)
            if key_norm in policies:
                duplicates.append(raw_key)
            else:
                policies[key_norm] = (raw_key, raw_policy)
        if duplicates:
            problems.append(
                "model_restrictions contains duplicate family keys after "
                f"case-normalization: {duplicates!r}"
            )
        return policies

    top = intent.get("model_restrictions") or {}
    if top:
        if not isinstance(top, dict):
            problems.append("model_restrictions must be a mapping keyed by family")
        else:
            top_policies = normalized_top_policies(top)
            dispatch_families = {
                str(item.get("family") or "").strip().lower()
                for item in (intent.get("dispatches") or [])
                if isinstance(item, dict) and str(item.get("family") or "").strip()
            }
            unknown = []
            for key, _policy in top_policies.values():
                key_norm = norm_model(key)
                if not any(fam == key_norm or fam.startswith(key_norm + "-") for fam in dispatch_families):
                    unknown.append(key)
            if unknown:
                problems.append(
                    "model_restrictions contains family keys with no matching dispatch: "
                    f"{unknown!r}"
                )
            family_key = str(family).strip().lower()
            provider_key = family_key.split("-", 1)[0]
            seen_policy_keys = set()
            for key in (family_key, provider_key):
                if key in top_policies and key not in seen_policy_keys:
                    seen_policy_keys.add(key)
                    raw_key, raw_policy = top_policies[key]
                    read_policy(raw_policy, f"model_restrictions.{raw_key}")
    read_policy(dispatch.get("model_restrictions"), f"dispatch {did} model_restrictions")
    return {"denied": denied, "allowed_sets": allowed_sets}, problems

def policy_active(policy):
    return bool(policy["denied"] or policy["allowed_sets"])

def restriction_problem(model, policy):
    m = norm_model(model)
    if not m:
        return None
    if m in policy["denied"]:
        return f"model {model!r} is denied by model_restrictions"
    if policy["allowed_sets"] and not all(m in allowed for allowed in policy["allowed_sets"]):
        return f"model {model!r} is not listed in allowed_models"
    return None

with open(sys.argv[1]) as f:
    intent = yaml.safe_load(f) or {}
for d in (intent.get("dispatches") or []):
    if d.get("dispatch_id") == did:
        policy, policy_problems = merge_model_restrictions(intent, d, family)
        if policy_problems:
            print("ERR:" + "; ".join(policy_problems), end="")
            sys.exit(0)
        chain = d.get("fallback_models") or []
        # Defensive: reject non-list or non-string/empty items.
        if not isinstance(chain, list):
            print("ERR:fallback_models must be a list", end="")
            sys.exit(0)
        bad_items = [x for x in chain if not isinstance(x, str) or not x.strip()]
        if bad_items:
            print("ERR:fallback_models entries must be non-empty strings", end="")
            sys.exit(0)
        chain = [str(x) for x in chain if isinstance(x, str) and x.strip()]
        bad = [x for x in chain if not same_family_model(family, x)]
        if bad:
            print(
                "ERR:fallback_models must stay within dispatch family "
                f"{family!r}; cross-family substitute models require a separate intent entry: {bad!r}",
                end="",
            )
            sys.exit(0)
        blocked = [restriction_problem(x, policy) for x in chain]
        blocked = [x for x in blocked if x]
        if blocked:
            print("ERR:" + "; ".join(blocked), end="")
            sys.exit(0)
        print(json.dumps(chain))
        sys.exit(0)
print("[]")
PY
)"
case "$fallback_models_out" in
  ERR:*)
    echo "dispatch-family-review: refusing — ${fallback_models_out#ERR:}" >&2
    echo "    (P14: fallback_models[] is same-family only; cross-family fallback must be a separate dispatch intent entry)" >&2
    exit 64
    ;;
  *)
    fallback_models_json="$fallback_models_out"
    ;;
esac

# v1.7.1 Workstream A: realpath containment pre-flight runs before F19's
# rb_lexical check. Catches paths whose realpath escapes the adopter repo
# (absolute paths to /etc, symlink escapes) and — in adopter mode — paths
# that resolve under the framework submodule (.llm-dev/framework/...).
v171_containment_check "$artifact_path" "--artifact-path"

# F19: canonicalize the artifact path BEFORE any CLI invocation or file
# write and require it to live under the configured artifact root
# (excluding _invalidated/). Without this gate, a malformed intent with
# something like `expected_artifact: frameworks/llm-dev-v1/playbook.md`
# (or a `<root>/../...` traversal variant) would let the wrapper
# overwrite arbitrary repo files — for Gemini, the wrapper itself
# writes stdout to the resolved path; for Codex/Claude, the CLI is
# driven by a worker prompt that trusts the path. Either way, the write
# happens before the verifier ever sees the result.
#
# M8 (v1.4+): $rb_lexical_abs is either the default `<bundle>/review-board`
# (legacy v1.3 behavior) or the configured `artifact_root` under the
# repo root. All security invariants apply identically under either.
artifact_check="$(python3 - "$artifact_path" "$bundle" "$rb_lexical_abs" "$repo_root" <<'PY'
import os, sys
from pathlib import Path
rel, bundle, rb_lexical_str, repo_root_str = sys.argv[1:5]
bundle = Path(bundle)
rb_lexical = Path(rb_lexical_str)
# F32 (v1.6.2 / Issue #53 follow-up): use the bash-computed adopter root
# directly. The pre-v1.6.2 fallback `bundle.parent.parent if
# bundle.parent.name == "frameworks" else bundle` re-derived repo_root in
# Python and missed the `.llm-dev/framework` adopter layout, so paths
# resolved under `<adopter>/.llm-dev/framework/review-board/` even when
# find_adopter_root/--adopter-root had already anchored at `<adopter>`.
# Single source of truth: the bash wrapper passes its own repo_root in.
repo_root = Path(repo_root_str)
legacy_rb = (bundle / "review-board")
is_legacy = (rb_lexical.resolve() == legacy_rb.resolve()) if legacy_rb.exists() else (str(rb_lexical) == str(legacy_rb))
if rel.startswith("frameworks/"):
    p = repo_root / rel
elif rel.startswith("review-board/") and is_legacy:
    # v1.3 legacy prefix: bundle-relative review-board/
    p = bundle / rel
elif os.path.isabs(rel):
    p = Path(rel)
else:
    # Non-prefix, non-absolute. Legacy = bundle-relative; v1.4
    # deliverable mode = repo-root-relative. Containment is enforced
    # downstream against $rb_lexical.
    p = (bundle / rel) if is_legacy else (repo_root / rel)
# F26: reject a symlink at ANY component along the lexical path from
# the configured root down to the leaf. F25 only checked the final
# leaf, which misses attacks like `<root>/alias -> .` where `alias` is
# a parent-component symlink — os.path.islink(leaf) returns False
# there because the leaf itself is a regular file (reached via the
# parent symlink). The .resolve() boundary check would still accept
# the write because the resolved target is under the configured root.
if os.path.islink(str(rb_lexical)):
    print(f"SYMLINK:{rb_lexical}", end="")
    sys.exit(1)
try:
    rel_parts = p.relative_to(rb_lexical).parts
except ValueError:
    rel_parts = None  # p not under configured root; boundary check handles it
if rel_parts is not None:
    cur = rb_lexical
    for part in rel_parts:
        cur = cur / part
        if os.path.islink(str(cur)):
            print(f"SYMLINK:{cur}", end="")
            sys.exit(1)
resolved = p.resolve()
review_board_root = rb_lexical.resolve()
try:
    resolved.relative_to(review_board_root)
except ValueError:
    print(f"OUTSIDE:{resolved}", end="")
    sys.exit(1)
# R-26 (MIN-01): component-based _invalidated/ check relative to the
# repo root so a repo cloned into a parent directory whose path
# contains "_invalidated/" does NOT false-fail. Prior absolute-path
# substring match fired on any ancestor component.
try:
    rel_to_repo = resolved.relative_to(repo_root)
except ValueError:
    rel_to_repo = None
if rel_to_repo is not None and "_invalidated" in rel_to_repo.parts:
    print(f"INVALIDATED:{resolved}", end="")
    sys.exit(1)
print(f"OK:{resolved}", end="")
PY
)" || true
case "$artifact_check" in
  OK:*)
    resolved_artifact="${artifact_check#OK:}"
    ;;
  OUTSIDE:*)
    echo "dispatch-family-review: refusing — --artifact-path resolves outside $rb_lexical_abs/: ${artifact_check#OUTSIDE:}" >&2
    echo "    (malformed intent would otherwise let the wrapper overwrite repo files during dispatch)" >&2
    exit 64
    ;;
  INVALIDATED:*)
    echo "dispatch-family-review: refusing — --artifact-path resolves under _invalidated/: ${artifact_check#INVALIDATED:}" >&2
    exit 64
    ;;
  SYMLINK:*)
    echo "dispatch-family-review: refusing — --artifact-path is a symlink: ${artifact_check#SYMLINK:}" >&2
    echo "    (the artifact path must be a regular file or nonexistent leaf; a symlink would redirect the wrapper write to the symlink target)" >&2
    exit 1
    ;;
  *)
    echo "dispatch-family-review: artifact-path canonicalization failed: $artifact_check" >&2
    exit 1
    ;;
esac

if [[ "${receipt_round:-1}" =~ ^[0-9]+$ && "${receipt_round:-1}" -gt 1 ]]; then
  prompt_artifact_preflight="$(python3 - "$canonical_prompt_abs" "$artifact_path" "$resolved_artifact" "$receipt_round" <<'PY'
import sys

prompt_path, artifact_path, resolved_artifact, round_str = sys.argv[1:5]
try:
    text = open(prompt_path, encoding="utf-8", errors="replace").read()
except OSError as exc:
    print(f"ERR:could not read canonical prompt: {exc}")
    sys.exit(0)
needles = [artifact_path, resolved_artifact]
needles = [n for n in needles if n and n in text]
if needles:
    print("OK")
else:
    print(
        "ERR:prompt-artifact-path-drift: "
        f"round={round_str} expected artifact path {artifact_path!r} "
        "was not found in the canonical prompt"
    )
PY
)"
  case "$prompt_artifact_preflight" in
    OK) ;;
    ERR:*)
      echo "dispatch-family-review: refusing — ${prompt_artifact_preflight#ERR:}" >&2
      echo "    (round-2+ redispatch prompts must cite the current --artifact-path before dispatch)" >&2
      exit 64
      ;;
    *)
      echo "dispatch-family-review: prompt artifact-path preflight failed: $prompt_artifact_preflight" >&2
      exit 1
      ;;
  esac
fi

# v1.7.1 Workstream A: realpath containment pre-flight for --result-file
# mirrors the artifact-path pre-flight above. Same adopter-root +
# framework-submodule rejection.
v171_containment_check "$result_file" "--result-file"

# F23: canonicalize --result-file and require it to live under the
# configured artifact root. The wrapper writes the result yaml (and
# its .tmp sibling) through python; without this gate, a malformed
# --result-file like manifest/example-manifest.yaml lets the wrapper
# overwrite arbitrary bundle files at commit time. Filename must end
# with `-dispatch-result.yaml` so the result co-locates with an intent.
# Reject if result_file already exists as a symlink — the adopter
# contract is that the result file is a regular committed file.
#
# M8 (v1.4+): same parameterization as F19 — $rb_lexical_abs is either
# legacy `<bundle>/review-board` or a configured `artifact_root` under
# repo root.
result_check="$(python3 - "$result_file" "$bundle" "$rb_lexical_abs" "$repo_root" <<'PY'
import os, sys
from pathlib import Path
raw, bundle, rb_lexical_str, repo_root_str = sys.argv[1:5]
bundle = Path(bundle)
rb_lexical = Path(rb_lexical_str)
# F32 (v1.6.2): see artifact_check above — use the bash-computed
# adopter root rather than re-deriving from bundle.parent.name.
repo_root = Path(repo_root_str)
legacy_rb = (bundle / "review-board")
is_legacy = (rb_lexical.resolve() == legacy_rb.resolve()) if legacy_rb.exists() else (str(rb_lexical) == str(legacy_rb))
if raw.startswith("frameworks/"):
    p = repo_root / raw
elif raw.startswith("review-board/") and is_legacy:
    p = bundle / raw
elif os.path.isabs(raw):
    p = Path(raw)
else:
    p = (bundle / raw) if is_legacy else (repo_root / raw)
# F27: walk every component from the configured root down to the leaf
# and refuse any symlink — mirror of F26 on --artifact-path. Without
# this, a parent-component symlink like `<root>/alias` could route
# --result-file writes to another *-dispatch-result.yaml via the
# alias (still inside the configured root so the boundary check and
# suffix check pass).
if os.path.islink(str(rb_lexical)):
    print(f"SYMLINK:{rb_lexical}", end="")
    sys.exit(1)
try:
    rel_parts = p.relative_to(rb_lexical).parts
except ValueError:
    rel_parts = None  # p not under rb; boundary check handles below
if rel_parts is not None:
    cur = rb_lexical
    for part in rel_parts:
        cur = cur / part
        if os.path.islink(str(cur)):
            print(f"SYMLINK:{cur}", end="")
            sys.exit(1)
# Resolve against parent existence — the file itself may not exist yet
# (first dispatch creates it), but the parent dir must resolve cleanly.
parent = p.parent.resolve()
review_board_root = rb_lexical.resolve()
try:
    parent.relative_to(review_board_root)
except ValueError:
    print(f"OUTSIDE:{parent / p.name}", end="")
    sys.exit(1)
resolved = parent / p.name
# R-26 (MIN-01): component-based _invalidated/ check relative to the
# repo root — see artifact_check for the full rationale.
try:
    rel_to_repo = resolved.relative_to(repo_root)
except ValueError:
    rel_to_repo = None
if rel_to_repo is not None and "_invalidated" in rel_to_repo.parts:
    print(f"INVALIDATED:{resolved}", end="")
    sys.exit(1)
if not str(resolved).endswith("-dispatch-result.yaml"):
    print(f"WRONGSUFFIX:{resolved}", end="")
    sys.exit(1)
print(f"OK:{resolved}", end="")
PY
)" || true
case "$result_check" in
  OK:*)
    result_file="${result_check#OK:}"
    ;;
  OUTSIDE:*)
    echo "dispatch-family-review: refusing — --result-file resolves outside $rb_lexical_abs/: ${result_check#OUTSIDE:}" >&2
    echo "    (malformed --result-file would otherwise let the wrapper overwrite bundle files at commit time)" >&2
    exit 64
    ;;
  INVALIDATED:*)
    echo "dispatch-family-review: refusing — --result-file resolves under _invalidated/: ${result_check#INVALIDATED:}" >&2
    exit 64
    ;;
  WRONGSUFFIX:*)
    echo "dispatch-family-review: refusing — --result-file must end with '-dispatch-result.yaml': ${result_check#WRONGSUFFIX:}" >&2
    echo "    (convention: sibling of the intent file, swap '-intent.yaml' for '-result.yaml')" >&2
    exit 64
    ;;
  SYMLINK:*)
    echo "dispatch-family-review: refusing — --result-file exists as a symlink: ${result_check#SYMLINK:}" >&2
    exit 1
    ;;
  *)
    echo "dispatch-family-review: --result-file canonicalization failed: $result_check" >&2
    exit 1
    ;;
esac

# F6: --evidence-cap may only STRENGTHEN the intent cap (narrower = lower
# rank). Operators can tighten a dispatch at runtime; they cannot widen
# one. The committed intent cap is the authoritative ceiling.
#   direct-run (2) > orchestrator-preflight (1) > static-inspection (0)
if [[ -n "$cap_override" ]]; then
  if ! python3 -c '
import sys
rank = {"direct-run": 2, "orchestrator-preflight": 1, "static-inspection": 0}
intent, override = sys.argv[1:3]
# Absent intent cap = no cap = rank 2 (anything allowed).
i_rank = rank.get(intent, 2) if intent else 2
o_rank = rank.get(override, -1)
sys.exit(0 if 0 <= o_rank <= i_rank else 1)
' "$intent_cap" "$cap_override"; then
    echo "dispatch-family-review: --evidence-cap=$cap_override would weaken intent cap=${intent_cap:-<absent>}; refusing" >&2
    echo "    cap ranks: direct-run=2 > orchestrator-preflight=1 > static-inspection=0" >&2
    exit 64
  fi
  intent_cap="$cap_override"
fi

# ---- Issue #87 (i87-lean): substrate-aware prompt-mode resolution + binding ----
# When the dispatch intent declares prompt_mode, DERIVE the applied mode from the
# RESOLVED dispatch (family / AGY substrate / effective evidence cap after any
# --evidence-cap strengthening above), then BIND the transmitted prompt bytes to
# that decision via the renderer's inert stamp. Fail closed BEFORE any provider
# execution on a malformed mode, an unrendered prompt, or a stamp that disagrees
# with the resolved derivation. When the intent OMITS prompt_mode this is a
# byte-for-byte no-op (legacy dispatches unchanged). prompt_mode is ADVISORY
# dispatch provenance only: it never changes the seat's evidence cap, trust tier,
# countability, or certification (computed elsewhere and untouched here). The
# `auto` derivation lives in scripts/_lib/prompt_render.py (the single seam a
# future effective_route_capabilities engine swaps into).
if [[ "$intent_prompt_mode_present" == "1" ]]; then
  _pm_via_agy=0
  [[ "${gemini_via_agy_substrate:-0}" == "1" ]] && _pm_via_agy=1
  if ! _pm_derive_json="$(python3 "$script_dir/_lib/prompt_render.py" derive \
      --prompt-mode "$intent_prompt_mode" \
      --family "$canonical_family" \
      --via-agy "$_pm_via_agy" \
      --evidence-cap "${intent_cap:-}")"; then
    echo "dispatch-family-review: invalid dispatch-intent prompt_mode='$intent_prompt_mode' (expected auto|full|agentic-lean)" >&2
    exit 64
  fi
  prompt_mode_requested="$intent_prompt_mode"
  prompt_mode_applied="$(printf '%s' "$_pm_derive_json" | python3 -c 'import sys,json; print(json.load(sys.stdin)["prompt_mode_applied"])')"
  prompt_mode_reason="$(printf '%s' "$_pm_derive_json" | python3 -c 'import sys,json; print(json.load(sys.stdin)["prompt_mode_reason"])')"
  # Binding guard: the transmitted canonical prompt MUST carry a renderer stamp, and its
  # FULL rendered shape must equal what the RESOLVED dispatch derives. Comparing only
  # prompt_mode_applied is insufficient (falsification finding [P1]): a stale render — e.g.
  # rendered agentic-lean for a direct-run seat (lean_variant=lean-run-enumerated), then the
  # intent tightened to evidence_cap=static-inspection WITHOUT re-rendering — keeps
  # applied=agentic-lean while the transmitted variant (and its "MAY run" instruction)
  # contradicts the static-seat contract and can recreate the #87 timeout/capability
  # mismatch. So bind prompt_mode_applied, prompt_mode_reason, renderer_version, and
  # lean_variant (derived vs stamped) AND the role (stamped vs the dispatch lens). Fail
  # closed BEFORE provider execution on a missing stamp or any shape mismatch.
  if ! _pm_stamp_json="$(python3 "$script_dir/_lib/prompt_render.py" stamp --prompt-file "$canonical_prompt_abs")"; then
    echo "dispatch-family-review: dispatch-intent declares prompt_mode=$intent_prompt_mode but the prompt at $prompt_path_rel carries no valid renderer stamp; render it with scripts/_lib/prompt_render.py before dispatch" >&2
    exit 1
  fi
  if ! _pm_bind_diag="$(python3 - "$_pm_derive_json" "$_pm_stamp_json" "$lens" <<'PY'
import sys, json
derive = json.loads(sys.argv[1]); stamp = json.loads(sys.argv[2]); lens = sys.argv[3]
problems = []
for k in ("prompt_mode_applied", "prompt_mode_reason", "renderer_version", "lean_variant"):
    if str(derive.get(k)) != str(stamp.get(k)):
        problems.append(f"{k}: derived={derive.get(k)!r} != stamped={stamp.get(k)!r}")
# A prompt rendered for another role must not be dispatched here. Tolerate an empty
# lens (not every caller sets one) and an absent stamp role.
if lens and stamp.get("role") not in (None, "", lens):
    problems.append(f"role: stamped={stamp.get('role')!r} != dispatch-lens={lens!r}")
if problems:
    print("; ".join(problems))
    sys.exit(1)
PY
)"; then
    echo "dispatch-family-review: prompt-mode binding mismatch — the transmitted prompt's renderer stamp disagrees with the mode derived from the resolved dispatch [$_pm_bind_diag]; re-render the prompt against the resolved family/execution-cli/evidence-cap/role" >&2
    exit 1
  fi
  # Trust boundary (B.1 / D.2 advisory + [P1] falsification findings). The binding above
  # verifies the RENDERER's declared shape (applied mode + reason + renderer_version +
  # lean_variant + role) equals what the RESOLVED dispatch derives — catching stale
  # renders (e.g. a cap strengthened after render) and prompt_mode-declared-but-unrendered
  # prompts. It does NOT cryptographically attest the prompt BYTES: the orchestrator that
  # renders + dispatches is trusted for the prompt content, and scripts/_lib/
  # prompt_render.py's render() itself fails closed if an EXEC-ENVELOPE delimiter survives,
  # so a renderer-produced prompt is structurally clean by construction. A renderer-emitted
  # digest of the rendered region, recomputed and compared at dispatch, is noted as future
  # work. (An earlier unrestricted delimiter byte-grep was reverted at D.2: it
  # false-positived on any prompt legitimately quoting the delimiter.)
fi

# ---- R-2 / R-9: resolve --model auto via per-family selection rule --
#
# Under --model auto, the wrapper must not hardcode a competitor model
# name (P14). For each family, the selection rule is:
#
#   claude  — pass published alias 'opus' (CLI resolves to latest
#             opus at runtime); candidate list is parsed from the
#             installed CLI's --help output (aliases only, not
#             hardcoded).
#   codex   — omit -m/--model entirely; CLI falls back to its own
#             config/account default. After dispatch, resolved_model
#             is extracted from the Codex stderr banner line
#             'model: <name>'.
#   gemini  — omit -m entirely; CLI uses its own config default.
#             Gemini's headless -p mode does not banner the model;
#             resolved_model records 'cli-default-unknown' when the
#             actual model cannot be observed. Post-dispatch parse
#             best-effort scans stderr for 'model:' lines.
#
# On --model auto, the wrapper will NEVER pass a competitor-family
# model literal to the CLI. The CLI's own default is the selection.

model_probe_command=""
model_candidate_list_json="[]"
model_selection_rule=""
model_selection_rule_version="v1.3.0"
pre_dispatch_model=""  # value actually passed to the CLI's -m/--model

if [[ "$model" == "auto" ]]; then
  case "$family" in
    claude)
      # Claude CLI publishes model aliases in --help ('opus', 'sonnet').
      # Aliases resolve to the latest concrete model at runtime. Pick
      # the strongest published alias; the CLI decides the concrete
      # model version. No hardcoded version string.
      # INVARIANT (#92): detach stdin (`</dev/null`) on the model-resolution
      # candidate probe. `claude --help` is a live external-CLI invocation;
      # without `</dev/null` it inherits the runner's stdin and can hang
      # under a backgrounded/CI launch (no TTY, stdin never reaches EOF).
      # The recorded model_probe_command STRING is left byte-stable (it
      # documents the logical probe, not the runtime stdin source); only
      # the actual invocation below detaches stdin.
      model_probe_command="claude --help 2>&1 | grep -oE \"'(opus|sonnet|haiku)'\" | sort -u"
      candidates="$(claude --help </dev/null 2>&1 | grep -oE "'(opus|sonnet|haiku)'" | tr -d "'" | sort -u)"
      # Prefer opus > sonnet > haiku.
      if printf '%s\n' "$candidates" | grep -qx "opus"; then
        pre_dispatch_model="opus"
      elif printf '%s\n' "$candidates" | grep -qx "sonnet"; then
        pre_dispatch_model="sonnet"
      elif printf '%s\n' "$candidates" | grep -qx "haiku"; then
        pre_dispatch_model="haiku"
      else
        echo "dispatch-family-review: refusing — --model auto for claude but CLI --help exposes no published alias; cannot resolve without hardcoding (P14 halt)" >&2
        exit 1
      fi
      model_candidate_list_json="$(python3 -c '
import json, sys
text = sys.stdin.read().strip()
aliases = sorted({line.strip() for line in text.splitlines() if line.strip()})
print(json.dumps(aliases))
' <<<"$candidates")"
      model_selection_rule="claude-cli-alias-strongest"
      ;;
    codex)
      # No cheap enumeration; delegate to codex config default. The
      # wrapper omits -m; codex picks per ~/.codex/config.toml or the
      # account's backend default. Post-dispatch parse extracts the
      # actual model from the banner line.
      model_probe_command="(post-dispatch) grep -E '^model: ' <raw_stderr> | head -1"
      model_candidate_list_json='["cli-config-default"]'
      model_selection_rule="cli-config-default+post-dispatch-banner-parse"
      pre_dispatch_model=""  # omit -m
      ;;
    gemini)
      # AGY does not banner the selected model in --print mode.
      # Best-effort post-dispatch scan; record 'cli-default-unknown'
      # when unparsed.
      model_probe_command="(post-dispatch) grep -iE 'model:' <raw_stderr> | head -1"
      model_candidate_list_json='["cli-config-default"]'
      model_selection_rule="cli-config-default+post-dispatch-best-effort"
      pre_dispatch_model=""  # omit -m
      ;;
  esac
else
  # Literal --model (already validated cross-provider-safe above).
  pre_dispatch_model="$model"
  if [[ "$opencode_route" == "1" ]]; then
    model_probe_command="(intent) OpenCode advisory route logical model_id with opencode_model_ref"
    model_selection_rule="operator-declared-advisory-route"
  else
    model_probe_command="(none) same-family literal accepted under P14"
    model_selection_rule="same-family-literal"
  fi
  model_candidate_list_json="[\"$model\"]"
fi

# A model restriction policy is a pre-invocation guarantee, not merely a
# post-hoc audit note. If the target CLI default is opaque, the wrapper
# cannot prove that a denied model will not run, so it refuses before
# invoking the provider. Literal and alias-resolved primary models must
# also satisfy the same policy as fallback candidates.
primary_model_policy_check="$(python3 - "$intent_file" "$dispatch_id" "$family" "$pre_dispatch_model" <<'PY'
import sys, yaml

intent_path, did, family, model = sys.argv[1:5]

def norm_model(value):
    return str(value or "").strip().lower()

def merge_model_restrictions(intent, dispatch, family):
    problems = []
    denied = set()
    allowed_sets = []
    allowed_keys = {"denied_models", "allowed_models"}

    def read_policy(raw, label):
        if raw in (None, ""):
            return
        if not isinstance(raw, dict):
            problems.append(f"{label} must be a mapping")
            return
        extra = sorted(str(k) for k in raw.keys() if k not in allowed_keys)
        if extra:
            problems.append(f"{label} has unsupported key(s): {', '.join(extra)}")
        values = raw.get("denied_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.denied_models must be a list")
        else:
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.denied_models entries must be non-empty strings")
                else:
                    denied.add(norm_model(item))
        values = raw.get("allowed_models") or []
        if not isinstance(values, list):
            problems.append(f"{label}.allowed_models must be a list")
        elif values:
            allowed = set()
            for item in values:
                if not isinstance(item, str) or not item.strip():
                    problems.append(f"{label}.allowed_models entries must be non-empty strings")
                else:
                    allowed.add(norm_model(item))
            if allowed:
                allowed_sets.append(allowed)

    def normalized_top_policies(raw_top):
        policies = {}
        duplicates = []
        for raw_key, raw_policy in raw_top.items():
            key_norm = norm_model(raw_key)
            if key_norm in policies:
                duplicates.append(raw_key)
            else:
                policies[key_norm] = (raw_key, raw_policy)
        if duplicates:
            problems.append(
                "model_restrictions contains duplicate family keys after "
                f"case-normalization: {duplicates!r}"
            )
        return policies

    top = intent.get("model_restrictions") or {}
    if top:
        if not isinstance(top, dict):
            problems.append("model_restrictions must be a mapping keyed by family")
        else:
            top_policies = normalized_top_policies(top)
            dispatch_families = {
                str(item.get("family") or "").strip().lower()
                for item in (intent.get("dispatches") or [])
                if isinstance(item, dict) and str(item.get("family") or "").strip()
            }
            unknown = []
            for key, _policy in top_policies.values():
                key_norm = norm_model(key)
                if not any(fam == key_norm or fam.startswith(key_norm + "-") for fam in dispatch_families):
                    unknown.append(key)
            if unknown:
                problems.append(
                    "model_restrictions contains family keys with no matching dispatch: "
                    f"{unknown!r}"
                )
            family_key = str(family).strip().lower()
            provider_key = family_key.split("-", 1)[0]
            seen_policy_keys = set()
            for key in (family_key, provider_key):
                if key in top_policies and key not in seen_policy_keys:
                    seen_policy_keys.add(key)
                    raw_key, raw_policy = top_policies[key]
                    read_policy(raw_policy, f"model_restrictions.{raw_key}")
    read_policy(dispatch.get("model_restrictions"), f"dispatch {did} model_restrictions")
    return {"denied": denied, "allowed_sets": allowed_sets}, problems

def policy_active(policy):
    return bool(policy["denied"] or policy["allowed_sets"])

def restriction_problem(model, policy):
    m = norm_model(model)
    if not m:
        return None
    if m in policy["denied"]:
        return f"model {model!r} is denied by model_restrictions"
    if policy["allowed_sets"] and not all(m in allowed for allowed in policy["allowed_sets"]):
        return f"model {model!r} is not listed in allowed_models"
    return None

with open(intent_path) as f:
    intent = yaml.safe_load(f) or {}
matches = [d for d in (intent.get("dispatches") or []) if d.get("dispatch_id") == did]
if not matches:
    print(f"ERR:no intent entry with dispatch_id={did!r}", end="")
    sys.exit(0)
dispatch = matches[0]
policy, problems = merge_model_restrictions(intent, dispatch, family)
if problems:
    print("ERR:" + "; ".join(problems), end="")
    sys.exit(0)
if policy_active(policy) and not norm_model(model):
    print(
        "ERR:model_restrictions require a concrete primary model; "
        "--model auto would delegate to an opaque CLI default",
        end="",
    )
    sys.exit(0)
problem = restriction_problem(model, policy)
if problem:
    print("ERR:" + problem, end="")
    sys.exit(0)
print("OK", end="")
PY
)"
case "$primary_model_policy_check" in
  OK) ;;
  ERR:*)
    echo "dispatch-family-review: refusing — ${primary_model_policy_check#ERR:}" >&2
    echo "    (model_restrictions are enforced before invoking the provider CLI)" >&2
    exit 64
    ;;
  *)
    echo "dispatch-family-review: model_restrictions check failed: $primary_model_policy_check" >&2
    exit 1
    ;;
esac

# ---- i205: wrapper-owned per-capture XDG runtime root ---------------
#
# Every OpenCode capture gets ONE private, wrapper-owned, writable runtime root
# (Python tempfile.mkdtemp under a validated absolute temp parent, mode 0700,
# identity recorded) holding distinct XDG_DATA_HOME / XDG_STATE_HOME children.
# It is scoped to the OpenCode `--version` probe and every EXISTING
# primary/fallback attempt of this capture: one capture owns one root, reused
# across its existing bounded attempts, never shared across captures.
#
# R4.1 (exact): the ONLY child-environment rebinding is XDG_DATA_HOME and
# XDG_STATE_HOME. The wrapper does not set, clear, or rebind HOME,
# XDG_CONFIG_HOME, or XDG_CACHE_HOME; existing argv and configuration-discovery
# inputs remain unchanged.
opencode_capture_helper="$bundle/scripts/_lib/opencode_capture.py"
opencode_runtime_root=""
opencode_runtime_root_dev=""
opencode_runtime_root_ino=""
opencode_runtime_sentinel=""
opencode_capture_stable=0
opencode_capture_failed=0
opencode_capture_child_exit=0
opencode_attempt_local_class=""
opencode_local_failure_class=""
opencode_runtime_cleaned=0
opencode_signal_latched=""
opencode_supervisor_pid=""

# Wave 0 portability (umbrella issue: host-portability across macOS/Linux).
#
# `mktemp -t <name>` is NOT portable and was silently macOS-only:
#   * BSD/macOS — `-t` takes a filename PREFIX and appends randomness itself.
#   * GNU coreutils — `-t` takes a TEMPLATE that must end in at least three
#     `X`s, and hard-fails otherwise:
#         mktemp: too few X's in template 'opencode-version-out'
#
# All three OpenCode-path call sites used the BSD form, so on any GNU host the
# very first temp file aborted the dispatch. This is production code, not a test
# artifact — one of two production defects in the Wave 0 portability umbrella
# (the other is the `--model auto` probe ignoring --cli-binary) — and it broke
# every Linux adopter executing the affected OpenCode path.
#
# This helper avoids `-t` entirely and passes an explicit absolute template
# with 10 random placeholders, which both implementations accept identically.
#
# TMPDIR is honoured, but only when it plausibly IS a temp directory. A
# relative path, a traversal segment, or a non-writable/non-existent directory
# falls back to /tmp rather than letting the environment redirect where the
# wrapper writes. A suspicious value is rejected outright rather than
# sanitized. `mktemp` itself still creates the file O_EXCL with 0600 —
# identical to the previous behaviour — so the final path component is not
# symlink-attackable and permissions are unchanged.
#
# Callers own cleanup exactly as before; this helper only mints the path.
opencode_portable_mktemp() {
  local label="$1"
  local dir="${TMPDIR:-/tmp}"
  case "$dir" in
    /*) ;;          # absolute — candidate
    *) dir=/tmp ;;  # relative or empty — reject
  esac
  case "$dir" in
    *..*) dir=/tmp ;;  # traversal segment — reject
  esac
  [[ -d "$dir" && -w "$dir" ]] || dir=/tmp
  dir="${dir%/}"
  mktemp "$dir/$label.XXXXXXXXXX"
}

# Cleanup is identity-checked, fd-rooted, no-follow, and BEST-EFFORT — not
# "safe". It runs ONLY after `capture-stable`; when the capture never reached
# that state the wrapper fails closed and best-effort residue may remain. It
# aborts and leaves residue on ambiguity, repopulation, or a non-empty
# directory. No projection, transaction, or rollback subsystem is added, and no
# result/artifact transaction semantics change.
opencode_runtime_cleanup() {
  [[ "$opencode_route" == "1" ]] || return 0
  [[ -n "$opencode_runtime_root" ]] || return 0
  [[ "$opencode_runtime_cleaned" == "1" ]] && return 0
  [[ "$opencode_capture_stable" == "1" ]] || return 0
  opencode_runtime_cleaned=1
  python3 "$opencode_capture_helper" cleanup-root \
    --root "$opencode_runtime_root" \
    --dev "$opencode_runtime_root_dev" \
    --ino "$opencode_runtime_root_ino" >/dev/null 2>&1 || true
}

# The first catchable HUP/INT/TERM is latched and forwarded to the supervisor,
# which sends TERM and then a bounded KILL to the CHILD PROCESS GROUP. The
# supervisor is backgrounded and waited on interruptibly below — a foreground
# child would make Bash defer these traps.
opencode_forward_signal() {
  local sig="$1"
  if [[ -z "$opencode_signal_latched" ]]; then
    opencode_signal_latched="$sig"
    if [[ -n "$opencode_supervisor_pid" ]]; then
      kill -TERM "$opencode_supervisor_pid" 2>/dev/null || true
    fi
  fi
}

# Supervise one OpenCode invocation (the --version probe, or one existing
# primary/fallback attempt) in a fresh process group/session. Classification,
# sanitization, and persistence happen ONLY after `capture-stable`, from ONE
# wrapper-owned post-capture snapshot; the spool is never reread for
# persistence, and the child is given no capture pathname.
#
# Sets: opencode_capture_failed, opencode_capture_stable,
#       opencode_capture_child_exit, opencode_attempt_local_class.
# Returns the CHILD's exit code (0 when the capture failed closed; the caller
# checks opencode_capture_failed).
opencode_supervised_capture() {
  local stdout_dest="$1" stderr_dest="$2"
  shift 2
  local nonce status_file expected_ack actual_ack stable persisted rc
  # Preserve the caller's errexit state exactly: invoke_cli_attempt calls this
  # with `set +e` and re-enables errexit itself after reading $?.
  local errexit_was_set=0
  [[ $- == *e* ]] && errexit_was_set=1

  opencode_capture_failed=0
  opencode_capture_stable=0
  opencode_attempt_local_class=""
  opencode_capture_child_exit=0
  # Issue #122 (B.1 finding P1b): the OpenCode/glm route honors the wrapper-owned
  # --timeout via the capture supervisor's own deadline; reset the shared
  # timed_out signal so it reflects THIS attempt.
  dispatch_timed_out=0

  nonce="$(python3 -c 'import secrets; print(secrets.token_hex(16))')"
  status_file="$(opencode_portable_mktemp opencode-capture-status)"

  # Existing configuration discovery is unchanged: the inline
  # OPENCODE_CONFIG_CONTENT is passed exactly as before for the model attempts,
  # and (as before) is absent from the --version probe.
  local -a supervisor_args=(
    "$opencode_capture_helper" run
    --root "$opencode_runtime_root"
    --sentinel "$opencode_runtime_sentinel"
    --nonce "$nonce"
    --cwd "$repo_root"
    --stdout-dest "$stdout_dest"
    --stderr-dest "$stderr_dest"
  )
  if [[ -n "${opencode_config_content:-}" ]]; then
    supervisor_args+=(--env "OPENCODE_CONFIG_CONTENT=$opencode_config_content")
  fi
  # Issue #122 (B.1 finding P1b): wire the requested --timeout deadline into the
  # capture supervisor instead of leaving it at the 3600s default, so --timeout
  # actually bounds the OpenCode/glm route. Omitted (supervisor default) when
  # --timeout was not supplied.
  if [[ -n "$dispatch_timeout_seconds" ]]; then
    supervisor_args+=(--timeout "$dispatch_timeout_seconds")
  fi

  set +e
  python3 "${supervisor_args[@]}" -- "$@" >"$status_file" &
  opencode_supervisor_pid=$!
  wait "$opencode_supervisor_pid"
  rc=$?
  [[ "$errexit_was_set" == "1" ]] && set -e
  opencode_supervisor_pid=""

  expected_ack="$(python3 - "$bundle" "$nonce" <<'PY'
import sys
from pathlib import Path
bundle, nonce = sys.argv[1:3]
sys.path.insert(0, str(Path(bundle) / "scripts" / "_lib"))
from opencode_capture import nonce_ack
print(nonce_ack(nonce))
PY
)"
  actual_ack="$(python3 -c 'import json,sys; print((json.load(open(sys.argv[1])) or {}).get("nonce_ack",""))' "$status_file" 2>/dev/null || true)"
  stable="$(python3 -c 'import json,sys; print("1" if (json.load(open(sys.argv[1])) or {}).get("capture_stable") else "0")' "$status_file" 2>/dev/null || printf '0')"
  persisted="$(python3 -c 'import json,sys; print("1" if (json.load(open(sys.argv[1])) or {}).get("persisted") else "0")' "$status_file" 2>/dev/null || printf '0')"
  opencode_capture_child_exit="$(python3 -c 'import json,sys; print(int((json.load(open(sys.argv[1])) or {}).get("exit_code", -1)))' "$status_file" 2>/dev/null || printf -- '-1')"
  opencode_attempt_local_class="$(python3 -c 'import json,sys; print((json.load(open(sys.argv[1])) or {}).get("local_failure_class",""))' "$status_file" 2>/dev/null || true)"
  # Issue #122 (B.1 finding P1b): if the capture supervisor hit its deadline, the
  # status carries the deadline diagnostic. Record a truthful timeout so the
  # result's timed_out reflects a genuine --timeout kill (not a silent 3600s or a
  # generic capture failure).
  if [[ -n "$dispatch_timeout_seconds" ]] \
     && python3 -c 'import json,sys; d=json.load(open(sys.argv[1])) or {}; sys.exit(0 if any("before the deadline" in str(x) for x in (d.get("diagnostics") or [])) else 1)' "$status_file" 2>/dev/null; then
    dispatch_timed_out=1
  fi
  rm -f "$status_file"

  if [[ -n "$opencode_signal_latched" \
     || "$rc" -ne 0 \
     || "$stable" != "1" \
     || "$persisted" != "1" \
     || -z "$actual_ack" \
     || "$actual_ack" != "$expected_ack" ]]; then
    opencode_capture_failed=1
    opencode_capture_stable=0
    return 0
  fi
  opencode_capture_stable=1
  return "$opencode_capture_child_exit"
}

# Fail closed on a capture that never reached `capture-stable` (for example an
# escaped descendant retaining a capture pipe prevents EOF) or on a caught
# signal: no classification, no sanitization, no capture-derived persistence,
# and no cleanup. Best-effort residue may remain.
opencode_fail_closed_if_unstable() {
  [[ "$opencode_capture_failed" == "1" ]] || return 0
  # Issue #122 (B.1 R3 finding): a capture that failed BECAUSE the wrapper-owned
  # --timeout deadline fired is a genuine timeout, not an opaque instability, and
  # its truthful status MUST be reported. The bare fail-closed exit below runs
  # before result serialization, so without this a timed-out OpenCode/glm
  # dispatch would leave NO result file and the requested timed_out would be
  # lost. Persist a truthful timeout result row (exit 124, timed_out: true,
  # dispatch_timeout_seconds) first, then still fail closed. No capture-derived
  # bytes are persisted — only the deadline fact and the honest exit status.
  if [[ "${dispatch_timed_out:-0}" == "1" && -n "${result_file:-}" ]]; then
    python3 - "$result_file" "$dispatch_id" "${capture_id:-}" "${canonical_family:-$family}" "$family" "$lens" "${expected_cli:-opencode}" "${dispatch_timeout_seconds:-}" "${started_at:-}" "${dispatch_round:-1}" "${test_mode:-0}" "${intent_route_resolution_sha256:-}" <<'PY' || true
import os, sys, tempfile
from datetime import datetime, timezone

import yaml

(_s, rf, did, cid, prov, fam, role, ecli, to_s, started, rnd, tm, rrs) = sys.argv
doc = {}
if os.path.exists(rf):
    doc = yaml.safe_load(open(rf, encoding="utf-8")) or {}
rows = [r for r in (doc.get("results") or []) if r.get("dispatch_id") != did]
entry = {
    "dispatch_id": did,
    "capture_id": cid,
    "round": int(rnd or "1"),
    "family": fam,
    "actual_executed_family": fam,
    "role": role,
    "execution_provider": prov,
    "execution_cli": ecli,
    "exit_code": 124,
    "started_at": started,
    "ended_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "status": "failed",
    "dispatch_method": "external-cli",
    "test_mode": tm == "1",
    "fallback_attempts": [],
    "timed_out": True,
}
try:
    entry["dispatch_timeout_seconds"] = float(to_s)
except (TypeError, ValueError):
    pass
# V2-I94 (Move 6, W0-L4): a persisted timeout/failure result row must still
# carry the intent's route_resolution_sha256 binding VERBATIM when present, so
# a failed/timed-out row never silently drops or contradicts the binding its
# sibling completion path would record. Presence never turns this failed row
# (exit 124, status=failed) into a success.
if rrs:
    entry["route_resolution_sha256"] = rrs
rows.append(entry)
doc["results"] = rows
fd, tmp = tempfile.mkstemp(dir=os.path.dirname(rf) or ".")
with os.fdopen(fd, "w", encoding="utf-8") as fh:
    yaml.safe_dump(doc, fh, sort_keys=False)
os.replace(tmp, rf)
PY
    echo "dispatch-family-review: OpenCode dispatch hit the --timeout deadline; recorded timed_out result at $result_file" >&2
  fi
  echo "dispatch-family-review: refusing — the OpenCode capture did not reach capture-stable${opencode_signal_latched:+ (latched signal: $opencode_signal_latched)}." >&2
  echo "    No classification, sanitization, or capture-derived persistence occurred. Best-effort residue may remain." >&2
  exit 1
}

if [[ "$opencode_route" == "1" ]]; then
  if [[ ! -f "$opencode_capture_helper" ]]; then
    echo "dispatch-family-review: refusing — missing capture supervisor helper: $opencode_capture_helper" >&2
    exit 1
  fi
  opencode_runtime_json="$(python3 "$opencode_capture_helper" create-root)" || {
    echo "dispatch-family-review: refusing — could not create the wrapper-owned OpenCode runtime root" >&2
    exit 1
  }
  opencode_runtime_root="$(printf '%s' "$opencode_runtime_json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["root"])')"
  opencode_runtime_sentinel="$(printf '%s' "$opencode_runtime_json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["sentinel"])')"
  opencode_runtime_root_dev="$(printf '%s' "$opencode_runtime_json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["dev"])')"
  opencode_runtime_root_ino="$(printf '%s' "$opencode_runtime_json" | python3 -c 'import json,sys; print(json.load(sys.stdin)["ino"])')"
  opencode_runtime_json=""
  trap 'opencode_runtime_cleanup' EXIT
  trap 'opencode_forward_signal HUP' HUP
  trap 'opencode_forward_signal INT' INT
  trap 'opencode_forward_signal TERM' TERM
fi

# ---- V2-I228 (#228): THE ATOMIC GATE-AND-CLAIM TRANSACTION ------------
#
# ROUND-4 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26, P1/P2-3).
#
# WHAT ROUND 3 GOT WRONG. The claim landed ABOVE pure CLI resolution and above
# every later usage check, so a missing binary, a wrong provider stem, or a later
# path refusal CONSUMED ATTEMPT BUDGET even though no provider and no capability
# probe had run. Round 3 disclosed that as the fail-closed direction; the
# maintainer names it correctly as a DENIAL-OF-BUDGET surface. Fail-closed is the
# right instinct for an attempt that reached a provider — it is not a reason to
# charge for a refusal that reached nothing.
#
# THE ORDER NOW. Everything above this point is side-effect-free validation and
# executable resolution: argument and usage checks, the governing-manifest
# requirement, manifest readability, CLI binary resolution, the provider-stem and
# allowlist guards, the intent cross-check, fallback-chain extraction, prompt-mode
# resolution and binding, --model auto resolution, and the wrapper-owned runtime
# roots. NONE of them touches the ledger, so every refusal among them leaves the
# budget exactly as it was. The transaction runs HERE, immediately before the
# first execution of the provider binary (the AGY preflight below, then the
# `--version` probe, then invoke_cli_attempt).
#
# The transaction itself is unchanged in shape and is still ONE critical section:
#   1. hold the SHARED enforcement lock (kernel flock on fd 9)
#   2. re-read the enforcement ledger + mirror + all authoritative history
#   3. recompute completed rounds and durable attempts
#   4. evaluate the round floor and the attempt budget
#   5. exhausted -> exit 3, before the provider AND before any local probe
#   6. permitted -> append + DURABLY write the pre-spend claim
#   7. release the lock (close fd 9)
#   8. only then execute the provider binary

if [[ -n "$cb_gate_manifest" ]]; then
  # Re-checked here as well as above: the manifest could have been removed between
  # the early readability check and this point, and the gate must not proceed on a
  # manifest it cannot read.
  if [[ ! -f "$cb_gate_manifest" ]]; then
    echo "dispatch-family-review: refusing — circuit-breaker manifest not readable: $cb_gate_manifest (pre-spend gate fails closed; no provider call made)" >&2
    exit 3
  fi

  # ---- ROUND-4 P1-1: TAKE THE KERNEL-BACKED ENFORCEMENT LOCK ------------
  #
  # The round-3 lock was a PID file: create O_EXCL, write the owner pid, reap a
  # lock whose recorded pid is gone, release by unlink. Its own fixtures falsified
  # it — the maintainer forced the stale-replacement interleaving and BOTH
  # contenders returned successfully from acquire(), after which contender 1
  # unlinked contender 2's live lock. Cases 20/2 and 20/3 then entered
  # write_durable concurrently.
  #
  # WHAT REPLACES IT. `fcntl.flock(LOCK_EX)` on a descriptor THIS SHELL holds:
  #
  #   * bash opens fd 9 on the enforcement rendezvous file and keeps it open for
  #     the whole transaction, so the shell IS the long-lived supervisor the lock
  #     needs. A short-lived python child inherits fd 9 and flocks it; because a
  #     flock attaches to the OPEN FILE DESCRIPTION that parent and child share,
  #     the lock SURVIVES the child's exit and is released only when this shell
  #     closes fd 9 — or dies, for any reason, including SIGKILL.
  #   * OWNERSHIP CANNOT BE STOLEN: no code path unlinks the rendezvous file, so
  #     there is no empty-lock window to reap, no read-then-unlink pair to
  #     interleave against, and no release-by-pathname that could delete a
  #     successor's lock. Staleness is the kernel's job, so no PID is consulted to
  #     decide anything.
  #   * There is consequently NOTHING TO CLEAN UP, and no EXIT trap: `exec 9>&-`
  #     is the release, and shell death is the release, so no exit path can leak a
  #     held lock or a stale lockfile.
  #
  # The lock is REPO-WIDE (`<enforcement root>/.enforcement.lock`) rather than
  # per-deliverable, deliberately: bash must open the descriptor BEFORE the
  # binding has VERIFIED the deliverable id against the governing manifest, and a
  # per-deliverable lock would mean a caller-supplied intent choosing which lock to
  # take. See cb_spend_ledger.enforcement_lock_path for the disclosed cost.
  if [[ "$cb_review_dispatch" -eq 1 ]]; then
    cb_lockfile=""
    if ! cb_lockfile="$(python3 "$bundle/scripts/_lib/cb_spend_ledger.py" lockfile "$repo_root" 2>&1)"; then
      printf '%s\n' "$cb_lockfile" | sed 's/^/  /' >&2
      echo "dispatch-family-review: refusing — CB-GATE=unbound (the shared #228 enforcement lock could not be located). NO provider call was made and the binary was not probed (V2-I228 / #228, round-4 P1-1)." >&2
      exit 3
    fi
    # `>>` not `>`: the rendezvous must never be truncated by opening it, and the
    # inode was already materialized with O_NOFOLLOW by `lockfile` above so this
    # open cannot be the one that follows a symlink into place.
    if ! exec 9>>"$cb_lockfile"; then
      echo "dispatch-family-review: refusing — CB-GATE=unbound (could not open the shared #228 enforcement lock $cb_lockfile). NO provider call was made (V2-I228 / #228, round-4 P1-1)." >&2
      exit 3
    fi
    cb_lock_out=""
    if ! cb_lock_out="$(python3 "$bundle/scripts/_lib/cb_spend_ledger.py" lock-fd 9 "$repo_root" 2>&1)"; then
      printf '%s\n' "$cb_lock_out" | sed 's/^/  /' >&2
      echo "dispatch-family-review: refusing — CB-GATE=unbound (could not take the shared #228 enforcement lock within its timeout). The budget decision and the pre-spend claim are ONE transaction, so a dispatch that cannot take the lock cannot know its own budget: it fails CLOSED. NO provider call was made (V2-I228 / #228, round-4 P1-1)." >&2
      exec 9>&-
      exit 3
    fi
    echo "dispatch-family-review: CB-SPEND-LOCK=held $cb_lockfile (kernel flock on fd 9; released by closing it, or by this process dying)"
  fi

  # ---- #228 IDENTITY + DURABLE-HISTORY BINDING -------------------------
  #
  # POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26, P1-A).
  # THE DEFECT: the gate accepted ANY readable manifest. Its identity was never
  # compared to the dispatched deliverable and its review_rounds were never
  # reconciled against durable execution evidence. The maintainer reproduced
  # this with THIS repo's own provider-free fake CLI: an EXHAUSTED real history
  # for deliverable `cbgate` sat in the repo (independently exit 3 /
  # CB-STATE=exhausted), the dispatch instead NAMED the within-budget example
  # manifest whose id is `currency-converter`, and the wrapper returned 0 with
  # CB-GATE=passed, executed the provider marker, and wrote a `cbgate` receipt.
  #
  # That is #228's missing-history failure intact: a stale, unrelated or
  # history-less manifest authorized further spend while durable evidence showed
  # exhaustion. It is STRICTLY WORSE than the manifest-dishonesty residual both
  # board seats accepted — you did not have to author a false manifest, you
  # could point at an unrelated TRUE one.
  #
  # THE BINDING NOW ENFORCED, all of it pre-spend and argument/file-derived —
  # ROUND-4 (P1/P2-3) correction to this note: the binding no longer sits above
  # CLI binary resolution. It now runs immediately before the FIRST provider binary
  # execution, so that a dependency or usage refusal cannot consume attempt budget.
  # The property that mattered is preserved and is stronger: nothing between the
  # start of the script and this point executes the provider binary at all, so an
  # exhausted or unbound seat still refuses before any local execution:
  #   B1 the governing manifest MUST declare an identity (`id`, else
  #      `deliverable_id`). An anonymous manifest cannot be shown to be THIS
  #      deliverable's durable evidence, so it may not authorize its spend.
  #   B2 that identity MUST equal the dispatched deliverable, taken from the
  #      dispatch intent. A dispatch with no deliverable identity at all cannot
  #      be bound either, and is refused.
  #   B3 the RECEIPT INVENTORY named by --append-receipt must agree: its
  #      top-level deliverable_id and every receipt's deliverable_id must be the
  #      same deliverable. Otherwise the manifest, the dispatch and the receipt
  #      could each be about a different thing.
  #   B4 the manifest's review_rounds are RECONCILED against that append-only
  #      receipt history: for every (phase, role, family) the receipts record,
  #      the manifest must declare AT LEAST as many covering rounds. UNDER-
  #      reporting refuses (that is the attack — a manifest that forgets rounds
  #      the receipts prove happened). OVER-reporting does not, because the
  #      manifest is the deliverable's cumulative history while a receipt
  #      inventory may legitimately be a subset (per-seat worktree isolation
  #      means each seat appends its own).
  #   B5 a HISTORY-LESS manifest fails closed for any round >= 2: round N must
  #      find at least N-1 recorded rounds covering the gated seat. Round 1
  #      against an empty history is the one legitimate no-history case, and B4
  #      is what stops "claim round 1 forever" against a real inventory.
  #
  # HONEST RESIDUAL, unchanged and deliberately not overclaimed: an operator with
  # write access can still author a manifest that carries the RIGHT id and
  # under-reports rounds the receipt inventory does not (yet) contain, or fork the
  # manifest and the inventory together. review_rounds still carries no signature
  # or hash chain. Rewriting the INTENT's deliverable_id to match a stale manifest
  # is likewise possible, but it does not launder spend onto the real
  # deliverable's budget: the receipt this dispatch writes then records the OTHER
  # deliverable too, so the forgery is self-consistent about being about
  # something else.
  #
  # What P1-A removes is the ability to authorize spend with a manifest that is
  # not even ABOUT this deliverable. The attack is back to forging THIS
  # deliverable's own history — the manifest-integrity boundary both board seats
  # saw and accepted — rather than pointing at an unrelated true file, which
  # required forging nothing at all.
  #
  # SCOPE — the binding applies to REVIEW DISPATCHES, exactly matching how the
  # mandatory-manifest rule above is already scoped (exit 64 fires only for a
  # dispatch declaring --phase or --append-receipt). A NON-REVIEW-DISPATCH has no
  # review-cycle budget to bind: it cannot emit a strict-P3 receipt and cannot
  # occupy a board seat, proven by the carve-out fixture legs 15c/15d. Such a
  # dispatch may still NAME a manifest — some fixtures pass --manifest purely for
  # its cli_capability_matrix — and the pre-existing "any exhaustion blocks"
  # evaluation below still applies to it unchanged. Binding it would refuse an
  # anonymous capability manifest for no #228 benefit, since there is no budget
  # there to launder.
  #
  # The scope also gives the P2-A report a clean precondition: a review dispatch
  # always declares --phase (because --append-receipt REQUIRES --phase), so the
  # verifier below always runs in GATE mode, so a CB-BUDGET line is always
  # available to report. Outside that scope there is no gate mode and no report.
  cb_bind_rc=0
  cb_bind_out=""
  if [[ "$cb_review_dispatch" -eq 1 ]]; then
  cb_bind_out="$(python3 - \
      "$cb_gate_manifest" "$intent_file" "$dispatch_id" "${append_receipt:-}" \
      "${receipt_phase:-}" "$lens" "${family_as:-$family}" "${receipt_round:-}" \
      "${result_file:-}" "$repo_root" "$capture_id" "$dispatch_round" \
      "$bundle" "$$" 2>&1 <<'PY'
import os, sys, yaml

(mpath, intent_path, dispatch_id, receipts_path,
 gate_phase, gate_role, gate_family, round_s,
 result_path, repo_root, this_capture_id, effective_round_s,
 bundle, owner_pid) = sys.argv[1:15]

# F32 import pattern: the bash caller passes its own $bundle; never derive the
# module path from $(pwd). cb_spend_ledger is the SINGLE source of truth for the
# canonical ledger location, its lock and its identity verification, shared with
# the pre-spend claim and the outcome finalizer below so the three cannot drift.
sys.path.insert(0, os.path.join(bundle, "scripts", "_lib"))
import cb_spend_ledger as cbl

# ROUND-4 POST-BOARD (R4-P1-1): the lock is ALREADY HELD when this process starts.
# bash holds fd 9 on the shared enforcement rendezvous and flocked it before
# invoking this binding, so this process runs entirely inside the critical section
# and does not own the lock — it cannot leak one, and `die()` has nothing to
# release. That is a property of the kernel primitive, not of this code: the lock
# lives on the open file description held by bash, and is freed only when bash
# closes fd 9 or dies. Round 3 needed a `_held_lock` unwind path here precisely
# because its lock was a file this process had created and had to delete.
#
# NOTE FOR EDITORS OF THIS HEREDOC: keep APOSTROPHES OUT OF THE COMMENTS. bash 3.2
# (the system bash on macOS) scans for the closing paren of the enclosing $( ... )
# without honouring `#` comments, so an apostrophe in a comment opens a quote in
# its parser and can hide the matching paren. `bash -n` catches it, but the error
# it reports points at an unrelated line, so it is expensive to diagnose twice.
def die(token, msg, *extra):
    print(f"CB-BIND={token} — {msg}")
    for e in extra:
        print(f"    {e}")
    raise SystemExit(1)

def load(p):
    with open(p) as f:
        return yaml.safe_load(f) or {}

def s(v):
    return v.strip() if isinstance(v, str) else ""

# --- the governing manifest -------------------------------------------------
try:
    m = load(mpath)
except Exception as exc:
    die("manifest-unparseable",
        f"the governing manifest {mpath} is not parseable YAML: {exc}",
        "A governing manifest that cannot be read cannot bound anything; the gate fails closed.")
if not isinstance(m, dict):
    die("manifest-unparseable", f"the governing manifest {mpath} is not a YAML mapping")

# --- B2: the dispatched deliverable ---------------------------------------
try:
    intent = load(intent_path)
except Exception as exc:
    die("dispatch-identity-unknown",
        f"the dispatch intent {intent_path} is not parseable YAML: {exc}")
did = s(intent.get("deliverable_id"))
if not did:
    for d in (intent.get("dispatches") or []):
        if isinstance(d, dict) and s(d.get("dispatch_id")) == dispatch_id:
            did = s(d.get("deliverable_id"))
            break
if not did:
    die("dispatch-identity-unknown",
        f"the dispatch intent {intent_path} declares no deliverable_id for dispatch "
        f"{dispatch_id!r}, so there is no deliverable to bind the #228 budget to",
        "Set intent.deliverable_id (or the entry's deliverable_id). A review dispatch "
        "with no deliverable identity cannot have a governed review budget.")

# --- B1 + B2: the manifest must name THIS deliverable ----------------------
mid, mkey = "", ""
for k in ("id", "deliverable_id"):
    if s(m.get(k)):
        mid, mkey = s(m.get(k)), k
        break
if not mid:
    die("manifest-identity-absent",
        f"the governing manifest {mpath} declares neither `id` nor `deliverable_id`, "
        f"so it cannot be shown to be deliverable {did!r}'s durable review history",
        "An anonymous manifest may not authorize spend: any readable file would do, "
        "which is exactly the #228 bypass (V2-I228 / #228, P1-A).",
        f"Remedy: add `id: {did}` to the manifest that carries this deliverable's "
        f"review_rounds, or name the correct manifest.")
if mid != did:
    die("manifest-identity-mismatch",
        f"the governing manifest {mpath} declares {mkey}={mid!r} but this dispatch is "
        f"for deliverable {did!r}",
        "A manifest for another deliverable carries another deliverable's budget; "
        "naming it would let an unrelated — even entirely truthful — history "
        "authorize this deliverable's spend (V2-I228 / #228, P1-A).")

# --- B3: the receipt inventory must be about the same deliverable ----------
#
# ROUND-2 POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26,
# P1-A) — THE BUDGET IS BOUND TO CANONICAL DURABLE HISTORY, NOT TO A
# PER-INVOCATION OUTPUT PATH.
#
# THE DEFECT that survived round 1: this block reconciled ONLY the inventory
# named by the current --append-receipt argument, and B5 below ran only for a
# declared round >= 2. The maintainer dispatched the SAME deliverable, the SAME
# B.1/peer/claude seat THREE times with --round 1, naming a FRESH NONEXISTENT
# receipt inventory each time and editing NOTHING. All three exited 0 with
# CB-BIND=bound / CB-GATE=passed, ran the provider and wrote a receipt: the
# caller made every repeat look like the first by CHOOSING WHICH DURABLE HISTORY
# THE GATE SEES. That is the missing-history false green of #228, intact, with
# nothing forged.
#
# THE FIX has three parts, all below:
#   (1) CANONICAL SOURCES. Durable history is now the UNION of four sources,
#       deduplicated by capture id (falling back to run id):
#         * the lifecycle_receipt_inventory_path declared by the GOVERNING
#           MANIFEST — the canonical committed receipt inventory of this
#           deliverable. If the
#           manifest declares one it MUST resolve, or the gate fails closed:
#           a canonical inventory that cannot be read cannot be reconciled.
#         * the DERIVED CANONICAL SPEND LEDGER (see below) — wrapper-owned,
#           append-only, written PRE-SPEND, at a path derived from the dispatch
#           own location of the dispatch intent plus the bound deliverable id.
#           It is NOT
#           nameable by any argument, so it cannot be partitioned by choosing an
#           output path.
#         * the caller-named --append-receipt inventory, round-1 behaviour kept.
#         * the caller-named --result-file attempt ledger, which already records
#           FAILED attempts that never produce a receipt (P1-B).
#   (2) B6 ROUND FLOOR (P1-A). The declared round is no longer accepted
#       independently: it must EXCEED the number of COMPLETED rounds canonical
#       durable history already records for this seat. --round 1 against a
#       history showing a completed round refuses.
#   (3) B7 DURABLE ATTEMPT ACCRUAL (P1-B). Every attempt — including failed,
#       aborted and no-verdict attempts that write no receipt — is counted and
#       handed to the breaker as --durable-attempts, so the attempt budget
#       actually binds.
#
# HONEST RESIDUAL, stated rather than overclaimed: an operator with write access
# can still DELETE the canonical spend ledger and the committed inventory from
# the working tree. That is evidence destruction inside a git-tracked tree — a
# visible, attributable act — not the silent, edit-free path-choice the
# maintainer reproduced, and the review_rounds carried by the governing manifest
# itself — which B4 still reconciles in the under-report direction — survive it.
# review_rounds
# remain unsigned; HMAC / attestation stays the CI hardening path.
canonical_declared = s(m.get("lifecycle_receipt_inventory_path"))
canonical_path = ""
if canonical_declared:
    cands = []
    p = os.path.expanduser(canonical_declared)
    if os.path.isabs(p):
        cands.append(p)
    else:
        cands.append(os.path.join(repo_root, p))
        cands.append(os.path.join(os.path.dirname(os.path.abspath(mpath)), p))
        cands.append(os.path.join(os.getcwd(), p))
    canonical_path = next((c for c in cands if os.path.isfile(c)), "")
    if not canonical_path:
        die("canonical-inventory-missing",
            f"the governing manifest {mpath} declares "
            f"lifecycle_receipt_inventory_path={canonical_declared!r} but it does not "
            f"resolve to an existing file (searched: {cands!r})",
            "A manifest that names its canonical receipt inventory and then cannot "
            "produce it offers no durable history to reconcile, so it cannot authorize "
            "spend (V2-I228 / #228, P1-A). Fail closed.")

# THE CANONICAL SPEND LEDGER (ROUND-3 POST-BOARD CORRECTION, P1-1).
#
# WHAT ROUND 2 GOT WRONG. Round 2 anchored the ledger at
#   <dirname(--intent-file)>/<deliverable_id>-cb-spend-ledger.yaml
# and argued that was canonical because moving it required moving the whole
# dispatch bundle. It did not. `cp` the IDENTICAL, still-valid intent into
# another in-repository directory and dispatch through the copy: nothing is
# edited, nothing is forged, B1/B2 still pass (they compare the manifest id
# against intent.deliverable_id — neither mentions a path), and dirname() now
# yields a different directory. A SECOND ledger appears, durable_attempts reads
# 0, and the budget is reset. The original bundle is still sitting there, so the
# tree looks untouched.
#
# THE ANCHORS are a function of a REPOSITORY-CONTROLLED ROOT and the bound
# deliverable id and nothing else. `--intent-file`, `--result-file` and
# `--append-receipt` are not inputs to either and are not reachable from
# cbl.enforcement_ledger_path()/cbl.mirror_ledger_path(), whose whole signature is
# (repo_root, deliverable_id). Copying, renaming or relocating an intent therefore
# resolves to the SAME pair of files.
#
# ROUND-4 POST-BOARD CORRECTION (R4-P1-2): TWO SEPARATED SURFACES, because the two
# requirements are genuinely different and round 3 conflated them.
#
#   ENFORCEMENT  <git common dir>/llm-dev-circuit-breaker/<deliverable_id>.yaml
#       `git rev-parse --git-common-dir` is IDENTICAL in every worktree of a
#       repository, so every per-seat worktree resolves the SAME enforcement
#       ledger and takes the SAME lock. The maintainer created two protocol-
#       compliant detached worktrees at the same SHA and got A=1 attempt, B=0,
#       because round 3 anchored the only ledger at the adopter root of each
#       worktree — which the mandatory per-seat isolation protocol guarantees are
#       different roots. This is the surface that closes that.
#   EVIDENCE MIRROR  <repo_root>/.llm-dev/circuit-breaker/<deliverable_id>.yaml
#       In-tree, committable, reviewable in a diff, surviving a fresh clone —
#       which is what makes the ledger durable REVIEW EVIDENCE rather than
#       machine-local scratch. `.llm-dev/` is the existing repo-controlled state
#       root of this repository (the primary adopter marker, already holding
#       capability-runs/ and goal-cards/), and the ledger is a SIBLING of any
#       `.llm-dev/framework/` checkout rather than inside it, so the adopter-root
#       boundary holds in adopter mode as well as self-test.
#
# The budget is the UNION of the two (plus receipts and the result ledger), so
# neither surface being empty can LOWER the count: a fresh clone has no
# enforcement state but a committed mirror, a fresh worktree has no mirror but the
# shared enforcement state, and a caller cannot pick the emptier one. Both paths
# are symlink-rejecting at every component and realpath-contained under their own
# anchor; see scripts/_lib/cb_spend_ledger.py for the property-by-property
# rationale, including why no manifest-declared location is accepted (the manifest
# schema declares none).
try:
    _enf_ref = cbl.enforcement_ledger_path(repo_root, did, create_root=True)
    _mir_ref = cbl.mirror_ledger_path(repo_root, did, create_root=True)
    spend_ledger_path = str(_mir_ref.path)
    enforcement_ledger = str(_enf_ref.path)
except cbl.LedgerError as exc:
    die("ledger-uncanonical", f"the canonical #228 spend ledger cannot be located: {exc}",
        *exc.remedy,
        "The budget is unaccountable without a canonical ledger, so this fails "
        "closed BEFORE the provider and before the local capability probe "
        "(V2-I228 / #228, round-3 P1-1).")

# ---- THE TRANSACTION IS ALREADY OPEN (ROUND-4 POST-BOARD, R4-P1-1) ----------
#
# bash flocked fd 9 on the shared enforcement rendezvous BEFORE invoking this
# binding, so everything below — the history read, the recompute, the round floor,
# the budget evaluation in scripts/verify-circuit-breaker.sh, and the durable
# pre-spend claim — happens inside ONE critical section that no concurrent caller
# can observe halfway through. This binding therefore does NOT acquire anything.
#
# It DOES verify that the lock bash is holding is the one guarding the enforcement
# root of THIS deliverable, by comparing fstat(9) against lstat() of the rendezvous
# path derived from the VERIFIED deliverable id. That is the unforgeable
# ownership+identity check the round-3 protocol lacked: round 3 read a PID out of a
# file and believed it.
try:
    _lock = cbl.lock_path_for(_enf_ref)
    cbl.assert_fd_is_lock(9, _lock)
except cbl.LedgerError as exc:
    die("ledger-lock-identity", str(exc), *exc.remedy,
        "The gate refuses to read or claim a budget under a lock it cannot prove "
        "guards that budget's enforcement root (V2-I228 / #228, round-4 P1-1).")
except OSError as exc:
    die("ledger-lock-absent",
        f"the wrapper's enforcement lock descriptor (fd 9) is not usable: {exc}",
        "The gate-and-claim transaction requires the shared enforcement lock to be "
        "held for its whole duration. Fail closed.")
print(f"CB-SPEND-LOCK={_lock}", flush=True)

history = {}
receipts_seen = 0
inventory_state = "absent"
_receipt_ids = set()          # dedup keys already ingested from receipt sources
_receipt_rows = []            # (source_label, row) for every DISTINCT receipt

def _rid(r):
    """Stable dedup key for one durable-evidence row."""
    for k in ("capture_id", "run_id"):
        v = s(r.get(k))
        if v:
            return v
    return ""

def ingest_receipts(path, label, required_state=None):
    """Ingest one receipt inventory into the deduplicated durable history."""
    global inventory_state, receipts_seen
    if not path or not os.path.exists(path):
        return False
    try:
        inv = load(path)
    except Exception as exc:
        die("receipt-inventory-unparseable",
            f"the {label} receipt inventory {path} is not parseable YAML: {exc}",
            "The gate cannot reconcile the manifest against unreadable durable history.")
    if not isinstance(inv, dict):
        die("receipt-inventory-unparseable",
            f"the {label} receipt inventory {path} is not a YAML mapping")
    inv_did = s(inv.get("deliverable_id"))
    if inv_did and inv_did != did:
        die("receipt-inventory-identity-mismatch",
            f"the {label} receipt inventory {path} declares deliverable_id={inv_did!r} "
            f"but this dispatch is for {did!r}",
            "The manifest, the dispatch and the receipt inventory must all be about one "
            "deliverable, or none of them constrains the others.")
    for i, r in enumerate(inv.get("receipts") or []):
        if not isinstance(r, dict):
            continue
        rdid = s(r.get("deliverable_id"))
        if rdid and rdid != did:
            die("receipt-identity-mismatch",
                f"{path}: receipts[{i}] declares deliverable_id={rdid!r} but this "
                f"dispatch is for {did!r}",
                "A receipt inventory mixing deliverables cannot be reconciled against one "
                "deliverable's review_rounds.")
        key = _rid(r)
        if key:
            if key in _receipt_ids:
                continue
            _receipt_ids.add(key)
        _receipt_rows.append((label, r))
        seat = (s(r.get("phase")), s(r.get("role")), s(r.get("family")))
        history[seat] = history.get(seat, 0) + 1
        receipts_seen += 1
    return True

# The CANONICAL inventory is ingested FIRST so it, not a caller-chosen file, is
# the reference the deduplication anchors on.
canonical_state = "undeclared"
if canonical_declared:
    ingest_receipts(canonical_path, "canonical")
    canonical_state = "reconciled"
if ingest_receipts(receipts_path, "declared"):
    inventory_state = "reconciled"

# --- B4: reconcile review_rounds against that durable history --------------
rounds = [e for e in (m.get("review_rounds") or []) if isinstance(e, dict)]

def covers(entry, ph, ro, fa):
    if s(entry.get("phase")) != ph:
        return False
    er, ef = s(entry.get("role")), s(entry.get("family"))
    return (not er or er == ro) and (not ef or ef == fa)

for (ph, ro, fa), n in sorted(history.items()):
    if not ph:
        continue  # a receipt with no phase cannot be located in review_rounds
    declared = sum(1 for e in rounds if covers(e, ph, ro, fa))
    if declared < n:
        die("history-divergence",
            f"the governing manifest {mpath} declares {declared} review round(s) covering "
            f"{ph}[{ro or '-'}/{fa or '-'}] but the append-only receipt history in "
            f"{receipts_path} records {n} executed attempt(s) for that seat",
            "The manifest UNDER-REPORTS history that durable evidence proves happened, so "
            "its budget counters are lower than reality and would authorize spend the real "
            "history has already consumed (V2-I228 / #228, P1-A).",
            "The gate trusts the receipts, not the manifest: reconcile review_rounds with "
            "the recorded receipts, or escalate.")

# --- B5: a history-less manifest cannot authorize round >= 2 ---------------
try:
    rnd = int(round_s)
except (TypeError, ValueError):
    rnd = 0
if gate_phase and rnd >= 2:
    declared_gated = sum(1 for e in rounds if covers(e, gate_phase, gate_role, gate_family))
    if declared_gated < rnd - 1:
        die("history-absent",
            f"this dispatch declares --round {rnd} for {gate_phase}"
            f"[{gate_role or '-'}/{gate_family or '-'}] but the governing manifest {mpath} "
            f"records only {declared_gated} round(s) for that seat (>= {rnd - 1} required)",
            "A manifest carrying no history for the seat it governs cannot bound a repeat "
            "round: with no recorded rounds every round looks like the first, which is the "
            "unbounded treadmill #228 exists to stop.",
            "Record the prior round(s) in review_rounds, or escalate.")

# --- CANONICAL DURABLE HISTORY for THIS SEAT (P1-A / P1-B) ------------------
#
# Two counters, deliberately distinct, because #228 models them separately:
#
#   completed_rounds — review cycles that actually produced a verdict. Sourced
#       from receipts (written only on a fully successful dispatch) and from
#       result-ledger rows that record status=completed with exit_code=0. This is
#       what the ROUND declaration must exceed.
#   durable_attempts — EVERY attempt that reached the provider, whatever its
#       outcome: completed, failed, aborted, no-verdict. Sourced from the
#       pre-spend spend ledger plus the result ledger plus receipts. This is what
#       the ATTEMPT budget must bind.
#
# A failed attempt therefore consumes attempt budget WITHOUT advancing the round
# counter, which is exactly why the P1-B exhaustion fixture halts on the attempt
# budget rather than on the round floor.
gate_seat = (gate_phase, gate_role, gate_family)

def _seat_of(r, default_phase=""):
    return (s(r.get("phase")) or default_phase,
            s(r.get("role")), s(r.get("family")))

completed_ids = set()
attempt_ids = set()

# (a) receipts — success-only by construction, so they are both.
for label, r in _receipt_rows:
    if _seat_of(r) != gate_seat:
        continue
    key = _rid(r) or f"{label}:receipt:{len(attempt_ids)}"
    if key == this_capture_id:
        continue
    completed_ids.add(key)
    attempt_ids.add(key)

# (b) the CANONICAL SPEND LEDGER — the pre-spend claim log, RE-READ UNDER THE
#     LOCK bash is holding (P1-2), so no concurrent caller can have claimed between
#     this read and the claim this dispatch will write. Present for every review
#     dispatch that reached the provider, so it is the only source that survives a
#     caller who partitions the receipt inventory AND the result ledger AND
#     relocates the intent.
#
#     ROUND-4 (R4-P1-2): read as the UNION of BOTH separated surfaces — the SHARED
#     enforcement ledger under the git common directory and the COMMITTABLE
#     evidence mirror in this worktree — deduplicated on capture_id by
#     cbl.durable_attempt_rows. Union is the only fail-closed combination:
#       * a per-seat WORKTREE starts with an empty mirror but inherits the
#         enforcement rows of every sibling worktree, which is what makes the
#         two-worktree case (fixture 22) admit exactly one provider call;
#       * a FRESH CLONE starts with an empty enforcement root but a committed
#         mirror, so the reviewed evidence still binds;
#       * and because it is a union, no caller can lower the count by choosing
#         which surface to look at, which is the defect class itself.
#
#     IDENTITY IS VERIFIED BEFORE EITHER LEDGER IS TRUSTED (P1-1, property 4).
#     cbl.load_verified REQUIRES deliverable_id to be present and to match — round
#     2 checked it only `if sl_did`, so an id-LESS ledger was believed wholesale,
#     i.e. absence read as agreement — REQUIRES `ledger_role` to name the surface
#     it was read from, so the two surfaces cannot be substituted for one another,
#     and REQUIRES the self-recorded canonical_path of the document to equal the
#     location it was just read from relative to the anchor of that surface, so a
#     ledger copied or moved into this path is refused rather than counted.
try:
    spend_rows, _spend_states = cbl.durable_attempt_rows(repo_root, did)
except cbl.LedgerError as exc:
    die(f"spend-{exc.token}", str(exc), *exc.remedy)
spend_state = _spend_states.get(cbl.ROLE_ENFORCEMENT, "absent")
mirror_state = _spend_states.get(cbl.ROLE_MIRROR, spend_state)
for a in spend_rows:
    if _seat_of(a) != gate_seat:
        continue
    key = s(a.get("capture_id")) or s(a.get("attempt_uid"))
    if not key or key == this_capture_id:
        continue
    attempt_ids.add(key)
    # A row stamped outcome=completed is a round that actually produced a
    # verdict. This is the source that survives a caller who partitions BOTH
    # the receipt inventory AND the result ledger, because the spend-ledger
    # path is derived rather than argued. A row with no outcome, or a failed
    # one, is an attempt only — so a transient failure may legitimately be
    # retried at the same round, bounded by the attempt budget.
    if s(a.get("outcome")) == "completed":
        completed_ids.add(key)

# (c) the caller-named --result-file attempt ledger. A result file belongs to ONE
#     dispatch bundle, so rows are scoped by dispatch_id; it records FAILED
#     attempts that never produced a receipt, which is the P1-B evidence.
result_state = "absent"
if result_path and os.path.exists(result_path):
    try:
        rl = load(result_path)
    except Exception:
        rl = None          # a malformed result file is not a budget authority
    if isinstance(rl, dict):
        result_state = "reconciled"
        for r in (rl.get("results") or []):
            if not isinstance(r, dict):
                continue
            if s(r.get("dispatch_id")) != dispatch_id:
                continue
            key = s(r.get("capture_id")) or s(r.get("dispatch_id"))
            if not key or key == this_capture_id:
                continue
            attempt_ids.add(key)
            try:
                rc_ok = int(r.get("exit_code")) == 0
            except (TypeError, ValueError):
                rc_ok = False
            if s(r.get("status")) == "completed" and rc_ok:
                completed_ids.add(key)

completed_rounds = len(completed_ids)
durable_attempts = len(attempt_ids)

# --- B6: the ROUND DECLARATION IS CHECKED AGAINST DURABLE HISTORY ----------
#
# Round 1 is the ONE legitimate no-history case; it stops being legitimate the
# moment canonical durable history records a completed round for this seat. A
# caller-supplied round must therefore strictly EXCEED that count. `>` rather
# than `==` deliberately: a LOWER declaration is the reset attack, while a higher
# one is already bounded from above by B5, which requires the manifest to record
# >= rnd-1 rounds, and by the cycle budget of the breaker itself.
try:
    eff_rnd = int(effective_round_s)
except (TypeError, ValueError):
    eff_rnd = 1
if gate_phase and completed_rounds and eff_rnd <= completed_rounds:
    die("round-misdeclared",
        f"this dispatch declares --round {eff_rnd} for {gate_phase}"
        f"[{gate_role or '-'}/{gate_family or '-'}] but canonical durable history already "
        f"records {completed_rounds} COMPLETED round(s) for that seat "
        f"(round must be > {completed_rounds})",
        "The round is no longer accepted on trust: re-declaring round 1 against "
        "a history that shows completed rounds is exactly how the budget was reset — every "
        "repeat looked like the first, i.e. the unbounded treadmill #228 exists to stop "
        "(V2-I228 / #228, "
        "P1-A).",
        f"Canonical sources reconciled: enforcement_ledger={enforcement_ledger} "
        f"({spend_state}), evidence_mirror={spend_ledger_path} ({mirror_state}), "
        f"canonical_inventory={canonical_path or '-'} ({canonical_state}), "
        f"result_ledger={result_path or '-'} ({result_state}).",
        f"Declare --round {completed_rounds + 1}, or escalate.")

print(f"CB-BIND=bound deliverable={did} manifest_id_key={mkey} "
      f"recorded_rounds={len(rounds)} receipt_inventory={inventory_state} "
      f"receipts_reconciled={receipts_seen} history_seats={len(history)} "
      f"canonical_inventory={canonical_state} spend_ledger={spend_state} "
      f"evidence_mirror={mirror_state} enforcement_scope={_enf_ref.kind} "
      f"result_ledger={result_state} completed_rounds={completed_rounds} "
      f"durable_attempts={durable_attempts} round={eff_rnd}")
print(f"CB-SPEND-LEDGER={spend_ledger_path}")
print(f"CB-ENFORCEMENT-LEDGER={enforcement_ledger}")
PY
)" || cb_bind_rc=$?
  # ROUND-4 POST-BOARD (R4-P1-1): the lock is bash's — a kernel flock on fd 9 —
  # so there is no lock PATH to carry back out of the binding and nothing to `rm`
  # on any path. `exec 9>&-` is the only release, and if this shell dies before
  # reaching it the kernel releases it anyway. The binding still ECHOES the
  # rendezvous it verified fd 9 against, purely so the transaction is legible in
  # the log.
  cb_spend_lock="$(printf '%s' "$cb_bind_out" | sed -n 's/^CB-SPEND-LOCK=\(.*\)$/\1/p' | head -1)"
  if [[ "$cb_bind_rc" -ne 0 ]]; then
    printf '%s\n' "$cb_bind_out" | grep -v '^CB-SPEND-LOCK=' | sed 's/^/  /' >&2
    echo "dispatch-family-review: refusing — CB-GATE=unbound (the governing manifest is not bound to this dispatch's deliverable and durable history) on $cb_gate_manifest" >&2
    echo "    NO provider call was made and the provider binary was not executed locally. Fix the binding or escalate; do NOT re-dispatch against an unbound manifest (V2-I228 / #228, P1-A)." >&2
    exec 9>&-
    exit 3
  fi
  if [[ -z "$cb_spend_lock" ]]; then
    echo "dispatch-family-review: refusing — CB-GATE=unbound (the identity binding did not confirm the shared enforcement lock, so the budget decision and the pre-spend claim cannot be one transaction). This is a gate defect, not a caller error; NO provider call was made (V2-I228 / #228, round-4 P1-1)." >&2
    exec 9>&-
    exit 3
  fi
  printf '%s\n' "$cb_bind_out" | grep -v '^CB-SPEND-LOCK=' | sed 's/^/dispatch-family-review: /'
  # The deliverable the binding just PROVED this manifest governs; reused by the
  # budget report below so both lines name the same identity.
  cb_gate_deliverable_id="$(printf '%s' "$cb_bind_out" | sed -n 's/.*[[:space:]]deliverable=\([^[:space:]]*\).*/\1/p' | head -1)"
  # ROUND-2 POST-BOARD (P1-B): the durable attempt count the binding reconciled
  # from canonical history, and the canonical spend-ledger path it derived. Both
  # are carried out of the binding rather than recomputed, so the budget the
  # breaker evaluates and the ledger the wrapper appends to are provably the same
  # ones the identity binding just validated.
  cb_durable_attempts="$(printf '%s' "$cb_bind_out" | sed -n 's/.*[[:space:]]durable_attempts=\([0-9]*\).*/\1/p' | head -1)"
  cb_spend_ledger="$(printf '%s' "$cb_bind_out" | sed -n 's/^CB-SPEND-LEDGER=\(.*\)$/\1/p' | head -1)"
  if [[ -z "$cb_durable_attempts" || -z "$cb_spend_ledger" ]]; then
    echo "dispatch-family-review: refusing — CB-GATE=unbound (the identity binding reported no durable_attempts / spend-ledger anchor, so prior spend cannot be accounted for). This is a gate defect, not a caller error; NO provider call was made (V2-I228 / #228, P1-A/P1-B)." >&2
    exit 3
  fi
  else
    echo "dispatch-family-review: CB-BIND=not-applicable — NON-REVIEW-DISPATCH (no --phase, no --append-receipt) naming a manifest: no review-cycle budget exists to bind, and this invocation cannot emit a strict-P3 receipt or occupy a review-board seat. The manifest is still evaluated below and ANY exhaustion blocks (V2-I228 / #228, P1-A)."
  fi

  cb_gate_rc=0
  cb_gate_out=""
  if [[ -n "$receipt_phase" ]]; then
    # Scope the tuple bound to THIS seat; the deliverable-wide treadmill
    # bound is always in scope (rotating phase/role/family is what it
    # exists to catch).
    # ROUND-2 POST-BOARD CORRECTION (P1-B): --durable-attempts hands the breaker
    # the attempt count reconciled from canonical durable history, so FAILED,
    # ABORTED and NO-VERDICT attempts — which write no receipt and therefore
    # never appeared in review_rounds — actually consume the attempt budget. The
    # maintainer ran three same-seat malformed-artifact dispatches that each
    # passed this gate reporting attempts_used=0 and ran the provider; a
    # success-only receipt inventory cannot enforce an attempt budget.
    cb_gate_out="$(bash "$here/verify-circuit-breaker.sh" \
      --gate-phase "$receipt_phase" \
      --gate-role "$lens" \
      --gate-family "${family_as:-$family}" \
      --durable-attempts "${cb_durable_attempts:-0}" \
      "$cb_gate_manifest" 2>&1)" || cb_gate_rc=$?
  else
    # No phase declared → cannot scope a tuple → ANY exhaustion blocks.
    cb_gate_out="$(bash "$here/verify-circuit-breaker.sh" "$cb_gate_manifest" 2>&1)" || cb_gate_rc=$?
  fi
  if [[ "$cb_gate_rc" -ne 0 ]]; then
    # Transaction step 5: EXHAUSTED. `exec 9>&-` releases the shared enforcement
    # lock, and this `exit 3` happens BEFORE the provider round-trip AND before the
    # local --version/--help capability probe (the AGY preflight and the version
    # probe both sit below this block). Nothing was claimed, so an exhausted seat
    # consumes nothing. Even if this release were forgotten, the kernel would free
    # the flock when the shell exits — that is the whole point of the primitive.
    printf '%s\n' "$cb_gate_out" | sed 's/^/  /' >&2
    echo "dispatch-family-review: refusing — CB-GATE=blocked (verify-circuit-breaker exit $cb_gate_rc on $cb_gate_manifest). NO provider call was made; escalate instead of re-dispatching (V2-I228 / #228)." >&2
    exec 9>&-
    exit 3
  fi
  echo "dispatch-family-review: CB-GATE=passed — circuit-breaker pre-spend gate cleared ($cb_gate_manifest)"

  # ---- P2-A: THE GOVERNED REVIEW-BUDGET REPORT -------------------------
  #
  # POST-BOARD CORRECTION (maintainer falsification pass, 2026-07-26, P2-A).
  # THE DEFECT: on the pass path the verifier's output was captured into
  # $cb_gate_out and then DISCARDED — only `CB-GATE=passed` was printed. So the
  # successful probe exposed no used/limit counters, no attempt count, no
  # blocker count, no target SHA and no next action, and #228's requested
  # MANDATORY PRE-DISPATCH BUDGET REPORTING was simply absent. A caller one
  # round from exhaustion saw the same single line as a caller on its first.
  #
  # The verifier now emits a machine-readable CB-BUDGET line in gate mode; it is
  # surfaced here, together with the deliverable, the governing manifest, and the
  # REVIEW TARGET SHA this dispatch is reviewing (intent.review_target_commit,
  # else the checkout HEAD) so the report identifies WHAT the spend is against.
  # The verifier's full successful output is echoed too, rather than discarded.
  #
  # SCOPED to REVIEW DISPATCHES, for the same reason as the binding above and with
  # a precondition that makes the "mandatory" claim sound: a review dispatch always
  # declares --phase, so the verifier always ran in GATE mode, so a CB-BUDGET line
  # is guaranteed to exist and its absence really is a gate defect. A NON-REVIEW
  # dispatch that merely names a manifest runs the verifier OUTSIDE gate mode,
  # where no budget line is produced and none is owed — demanding one there was a
  # real defect in the first cut of this correction, caught by
  # examples/r27-version-signature-fixture.py, whose --manifest dispatches are
  # non-review and were refused with a spurious CB-BUDGET=unavailable.
  if [[ "$cb_review_dispatch" -eq 1 ]]; then
  cb_target_sha="$(python3 - "$intent_file" <<'PY' 2>/dev/null || true
import sys, yaml
with open(sys.argv[1]) as f:
    intent = yaml.safe_load(f) or {}
v = intent.get("review_target_commit") or ""
print(v.strip() if isinstance(v, str) else "")
PY
)"
  if [[ -z "$cb_target_sha" ]]; then
    cb_target_sha="$(git -C "$repo_root" rev-parse HEAD 2>/dev/null || echo unknown)"
  fi
  cb_budget_line="$(printf '%s\n' "$cb_gate_out" | grep -F 'CB-BUDGET' | head -1 || true)"
  if [[ -n "$cb_budget_line" ]]; then
    printf '%s\n' "dispatch-family-review: ${cb_budget_line#*: }"
  else
    # Fail loud rather than silently reporting nothing: the report is mandatory,
    # so its absence is a defect in the gate, not an acceptable quiet path.
    echo "dispatch-family-review: CB-BUDGET=unavailable — the governing verifier emitted no CB-BUDGET line; the #228 pre-dispatch budget report is MANDATORY, so this is a gate defect. Refusing rather than dispatching unreported." >&2
    exec 9>&-
    exit 3
  fi
  echo "dispatch-family-review: CB-REPORT deliverable=${cb_gate_deliverable_id:-unknown} phase=${receipt_phase:--} role=$lens family=${family_as:-$family} round=${receipt_round:--} target_sha=$cb_target_sha manifest=$cb_gate_manifest"
  printf '%s\n' "$cb_gate_out" | sed 's/^/  cb-gate| /'
  fi

  # ---- #228 PRE-SPEND ATTEMPT CLAIM — TRANSACTION STEPS 6-7 ------------
  #
  # ROUND-4 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26, P1/P2-3
  # and R4-P1-1/R4-P1-2).
  #
  # WHAT ROUND 2 GOT WRONG. The claim lived ~2300 lines below, immediately before
  # invoke_cli_attempt, and took the ledger lock only there. The gate had already
  # decided by then, so the lock protected the WRITE but not the DECISION: two
  # concurrent same-seat callers both read a ledger with 0 attempts, both passed an
  # attempt_budget of 1, and both spent. A lock acquired after the check it guards
  # is not a lock, it is a formality.
  #
  # WHAT ROUND 3 GOT WRONG. It fixed the ordering and then charged budget for
  # refusals that never reached a provider, because the whole transaction sat above
  # CLI resolution and every later usage check.
  #
  # THE CLAIM IS WRITTEN HERE, inside the critical section bash opened before any
  # authoritative history was read, and the whole section now sits immediately
  # before the first provider binary execution:
  #   1. hold the shared enforcement lock (kernel flock on fd 9)   (bash, above)
  #   2. re-read BOTH ledger surfaces + all authoritative history  (binding)
  #   3. recompute completed rounds and durable attempts           (binding)
  #   4. evaluate the round floor and the attempt budget  (binding + verifier)
  #   5. exhausted -> `exec 9>&-` + exit 3, before the provider AND before any
  #      local probe                                              (above)
  #   6. permitted -> append + DURABLY write the pre-spend claim to the shared
  #      enforcement ledger AND the committable evidence mirror    (here)
  #   7. release the lock (`exec 9>&-`)                            (here)
  #   8. only then execute the provider binary   (everything after this block)
  #
  # WHY THE ORDER OF THE TWO SURFACES MATTERS (R4-P1-2). Enforcement is written
  # FIRST. If the process dies between the two writes the surviving state is
  # "budget consumed, evidence mirror behind", which is fail-closed; the reverse
  # would leave a committed mirror row the enforcement surface never learned about.
  #
  # WHAT A REFUSAL COSTS NOW (P1/P2-3). Nothing, unless a provider binary ran.
  # Every usage error, every dependency refusal (missing binary, wrong provider
  # stem, non-allowlisted realpath), the intent cross-check, prompt-mode validation
  # and artifact-path resolution all happen ABOVE this block and leave both
  # surfaces byte-identical. Only a dispatch that is about to execute the binary
  # claims. The round-3 trade — charge for a refusal rather than risk a
  # non-atomic order — was a false choice: the transaction is still atomic, it just
  # starts later.
  #
  # Deliberately NOT recorded here: the outcome. The attempt budget must not
  # depend on any post-spend write succeeding, so an attempt counts from the moment
  # it is claimed; the outcome is stamped later, under the same lock, by the
  # finalizer.
  #
  # Scope: REVIEW DISPATCHES only ($cb_spend_ledger is empty for a
  # NON-REVIEW-DISPATCH, which has no review-cycle budget to consume).
  if [[ -n "${cb_spend_ledger:-}" ]]; then
    cb_claim_out=""
    cb_claim_rc=0
    cb_claim_out="$(python3 "$bundle/scripts/_lib/cb_spend_ledger.py" claim \
      "$repo_root" "$cb_gate_deliverable_id" "$capture_id" "$dispatch_id" \
      "${receipt_phase:-}" "$lens" "${family_as:-$family}" "$dispatch_round" \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$$" 2>&1)" || cb_claim_rc=$?
    if [[ "$cb_claim_rc" -ne 0 ]]; then
      printf '%s\n' "$cb_claim_out" | sed 's/^/  /' >&2
      echo "dispatch-family-review: refusing — could not record the #228 pre-spend attempt claim at $cb_spend_ledger. NO provider call was made and the binary was not probed: an attempt that cannot be accounted for must not be spent (V2-I228 / #228, round-3 P1-2)." >&2
      exec 9>&-
      exit 3
    fi
    # Step 7: the transaction closes. Closing fd 9 IS the release — the kernel
    # drops the flock when the last descriptor on the open file description goes
    # away — so no lockfile is removed and no successor's lock can be affected.
    # Released BEFORE the provider so a long provider round-trip does not hold the
    # repository's enforcement lock; the claim is already durable, so a concurrent
    # caller now reads it and is bounded by it.
    exec 9>&-
    echo "dispatch-family-review: CB-SPEND=claimed capture=$capture_id seat=${receipt_phase}[${lens}/${family_as:-$family}] round=$dispatch_round ledger=$cb_spend_ledger (${cb_claim_out##*CB-LEDGER=})"
  fi
else
  echo "dispatch-family-review: CB-GATE=not-applicable — NON-REVIEW-DISPATCH (no --phase, no --append-receipt): no review-cycle tuple exists to bound, and this invocation cannot emit a strict-P3 receipt or occupy a review-board seat (V2-I228 / #228)."
fi

# BELT AND BRACES (ROUND-4 P1-1): the enforcement lock descriptor must be closed
# before ANY provider binary runs, on every path, because a flock is released only
# when the LAST descriptor on its open file description closes — and every child
# spawned while fd 9 is open inherits it. If a long-lived provider process
# inherited fd 9 it could hold the repository's enforcement lock past the wrapper's
# own exit. Each branch above already closes it; this is idempotent (closing an
# already-closed or never-opened fd is a no-op in bash) and it guarantees the
# invariant at the single point where it starts to matter.
exec 9>&-

# v1.10.0 Slice 2: AGY pre-invocation health preflight. Mirrors
# scripts/cli-probe.sh:agy_health_detail. Refuses to invoke AGY when
# --help is broken / lacks --print / --print-timeout (flag drift) or
# when an advertised `agy auth status` probe yields a classified
# startup/auth failure. The wrapper emits `expected-cli-unavailable`
# and appends no result. F17 cases
# 2 + 3 codify this; the missing-binary case is already handled by
# the resolution halt above and case 4 (kill switch) by the early
# LLM_DEV_AGY_DISABLE check.
#
# There is no env-var bypass: F17 §2 requires the preflight on every
# AGY-substrate dispatch. The executable behavior fixture provides
# health-responsive stubs (the happy-path stub satisfies the preflight;
# the broken stubs intentionally trip it) so no caller needs to skip.
if [[ "$gemini_via_agy_substrate" == "1" ]]; then
  _agy_help_out=""
  # INVARIANT (#92): detach stdin (`</dev/null`) on the bare availability
  # probe too — it builds the same non-interactive command and would hang
  # the same way if it inherited the runner's stdin under a backgrounded/CI
  # launch (acceptance criterion #2). This is a probe; no receipt fields.
  if ! _agy_help_out="$("$resolved_realpath" --help </dev/null 2>&1)"; then
    echo "dispatch-family-review: halting expected-cli-unavailable" >&2
    echo "    (intent expected_cli=agy but \`agy --help\` exited non-zero;" >&2
    echo "    classified as agy-flag-drift; direct Gemini CLI fallback is retired)" >&2
    exit 1
  elif ! agy_help_has_flag "$_agy_help_out" "--print"; then
    # The --print contract is the bare flag, not its prefix. A help
    # output that advertises only --print-timeout must NOT satisfy the
    # --print check (otherwise partial flag drift slips past preflight).
    echo "dispatch-family-review: halting expected-cli-unavailable" >&2
    echo "    (intent expected_cli=agy but \`agy --help\` does not advertise --print;" >&2
    echo "    classified as agy-flag-drift; direct Gemini CLI fallback is retired)" >&2
    exit 1
  elif ! agy_help_has_flag "$_agy_help_out" "--print-timeout"; then
    echo "dispatch-family-review: halting expected-cli-unavailable" >&2
    echo "    (intent expected_cli=agy but \`agy --help\` does not advertise --print-timeout;" >&2
    echo "    classified as agy-flag-drift; direct Gemini CLI fallback is retired)" >&2
    exit 1
  fi
  # AGY 1.1.1 requires an explicit --print argument, but --help still
  # advertises the bare flag.  Do not guess from help text or permit an older
  # binary to receive the new @file form: receipt-bearing AGY dispatch is
  # supported only when a stable, attested version proves the contract.
  _agy_version_out="$("$resolved_realpath" --version </dev/null 2>&1 || true)"
  _agy_version_line="$(printf '%s' "$_agy_version_out" | head -n1)"
  if ! agy_version_supports_print_file_reference "$_agy_version_line"; then
    echo "dispatch-family-review: halting expected-cli-unavailable" >&2
    echo "    (agy-version-incompatible: receipt-bearing AGY dispatch requires stable AGY ${AGY_PRINT_FILE_REFERENCE_MIN_VERSION}+ for --print @<canonical-prompt-file>; got '${_agy_version_line:-unparseable}'; direct Gemini CLI fallback is retired)" >&2
    exit 1
  fi
  if agy_help_advertises_log_file "$_agy_help_out"; then
    agy_log_file_supported=1
    agy_dispatch_log_path_rel="$raw_rel_dir/${capture_id}.agy.log"
    agy_dispatch_log_path_abs="$raw_abs_dir/${capture_id}.agy.log"
    # Auth-status is a distinct AGY invocation.  Never let its startup
    # chatter share the print-dispatch log whose conversation marker binds
    # transcript-final recovery.
    agy_auth_log_path_abs="$raw_abs_dir/${capture_id}.agy-auth.log"
    agy_log_file_mitigated_normal_path=true
  fi
fi

# Auth-status preflight only when AGY is still selected after the
# --help drift check (helper above may have switched state to Gemini).
if [[ "$gemini_via_agy_substrate" == "1" ]]; then
  agy_auth_state="UNOBSERVABLE_NO_STATUS_COMMAND"
  if agy_help_advertises_auth_status "$_agy_help_out"; then
    _agy_auth_stdout="$raw_abs_dir/${capture_id}.agy-auth-status.stdout"
    _agy_auth_stderr="$raw_abs_dir/${capture_id}.agy-auth-status.stderr"
    _agy_auth_log_arg=()
    if [[ "$agy_log_file_supported" == "1" ]]; then
      _agy_auth_log_arg=(--log-file "$agy_auth_log_path_abs")
    fi
    # INVARIANT (#92): detach stdin (`</dev/null`) on the auth-status probe.
    if "$resolved_realpath" "${_agy_auth_log_arg[@]}" auth status >"$_agy_auth_stdout" 2>"$_agy_auth_stderr" </dev/null; then
      agy_auth_state="OBSERVABLE"
    else
      agy_auth_state="UNOBSERVABLE_AUTH_STATUS_ERROR"
    fi
    _agy_auth_class="$(agy_classify_streams "$_agy_auth_stdout" "$_agy_auth_stderr" "$agy_auth_log_path_abs" 2>/dev/null || true)"
    case "$_agy_auth_class" in
      local-listener-blocked)
        echo "dispatch-family-review: halting expected-cli-unavailable" >&2
        echo "    (AGY startup classified local-listener-blocked; localhost listener bind denial is not an auth failure)" >&2
        exit 1
        ;;
      sandbox-filesystem-denied)
        echo "dispatch-family-review: halting expected-cli-unavailable" >&2
        echo "    (AGY startup classified sandbox-filesystem-denied; wrapper log-file mitigation supported=$agy_log_file_supported)" >&2
        exit 1
        ;;
      auth-unavailable)
        echo "dispatch-family-review: halting expected-cli-unavailable" >&2
        echo "    (AGY auth status produced auth-shaped output; classified auth-unavailable)" >&2
        echo "    re-run \`agy auth login\` then retry." >&2
        exit 1
        ;;
      "")
        if [[ "$agy_auth_state" == "UNOBSERVABLE_AUTH_STATUS_ERROR" ]]; then
          echo "dispatch-family-review: halting expected-cli-unavailable" >&2
          echo "    (AGY advertised auth status but the probe failed without a classifiable auth/listener/filesystem shape;" >&2
          echo "    no auth-login guidance emitted without auth-shaped output)" >&2
          exit 1
        fi
        ;;
    esac
  fi
fi

# ---- provider probe -------------------------------------------------

# INVARIANT (#92): detach stdin (`</dev/null`) on the --version probe.
if [[ "$opencode_route" == "1" ]]; then
  # The version probe is supervised inside this capture's runtime root, and its
  # output is a SANITIZED surface: cli_version and provider_probe_hash derive
  # only from the sanitized post-capture snapshot.
  opencode_probe_stdout="$(opencode_portable_mktemp opencode-version-out)"
  opencode_probe_stderr="$(opencode_portable_mktemp opencode-version-err)"
  opencode_supervised_capture "$opencode_probe_stdout" "$opencode_probe_stderr" \
    "$resolved_realpath" --version || true
  opencode_fail_closed_if_unstable
  probe_out="$(cat "$opencode_probe_stdout" "$opencode_probe_stderr" 2>/dev/null || true)"
  rm -f "$opencode_probe_stdout" "$opencode_probe_stderr"
else
  probe_out="$("$resolved_realpath" --version </dev/null 2>&1 || true)"
fi
cli_version="$(printf '%s' "$probe_out" | head -n1)"
provider_probe_hash="sha256:$(printf '%s' "$probe_out" | shasum -a 256 | awk '{print $1}')"

# ---- R-27: per-family --version signature gate ----------------------
#
# When --manifest is passed, look up the selected family's
# expected_version_regex and verify the captured first `--version` line
# matches. AGY-routed Gemini dispatches prefer the execution-CLI branch
# `cli_capability_matrix.gemini.execution_clis.agy.expected_version_regex`.
expected_version_regex_matched=""
if [[ -n "$manifest_file" ]]; then
  if [[ ! -f "$manifest_file" ]]; then
    echo "dispatch-family-review: refusing — --manifest path does not exist: $manifest_file" >&2
    exit 64
  fi
  r27_lookup="$(python3 - "$manifest_file" "$canonical_family" "$family" "$expected_cli" <<'PY'
import sys, yaml

manifest_path, canonical_family, family_stem, execution_cli = sys.argv[1:5]
try:
    with open(manifest_path) as f:
        m = yaml.safe_load(f) or {}
except Exception as exc:
    print("ERR:manifest-load-failed:" + str(exc), end="")
    sys.exit(0)
capmat = m.get("cli_capability_matrix") or {}
if not isinstance(capmat, dict):
    print("ERR:cli_capability_matrix is not a mapping", end="")
    sys.exit(0)

keys = []
for item in (canonical_family, family_stem):
    if item and item not in keys:
        keys.append(item)
provider = (family_stem or canonical_family or "").split("-", 1)[0]
if provider and provider not in keys:
    keys.append(provider)

any_entry = False
for key in keys:
    entry = capmat.get(key)
    if entry is None:
        continue
    any_entry = True
    if not isinstance(entry, dict):
        print("ERR:cli_capability_matrix." + key + " is not a mapping", end="")
        sys.exit(0)
    execs = entry.get("execution_clis") or {}
    if isinstance(execs, dict) and execution_cli:
        exec_entry = execs.get(execution_cli)
        if exec_entry is not None:
            if not isinstance(exec_entry, dict):
                print("ERR:cli_capability_matrix." + key + ".execution_clis." + execution_cli + " is not a mapping", end="")
                sys.exit(0)
            regex = exec_entry.get("expected_version_regex")
            if isinstance(regex, str) and regex:
                print("REGEX")
                print(regex)
                print(key + ".execution_clis." + execution_cli, end="")
                sys.exit(0)
            if regex not in (None, ""):
                print("ERR:cli_capability_matrix." + key + ".execution_clis." + execution_cli + ".expected_version_regex must be a string", end="")
                sys.exit(0)
    regex = entry.get("expected_version_regex")
    if regex in (None, ""):
        continue
    if not isinstance(regex, str):
        print("ERR:cli_capability_matrix." + key + ".expected_version_regex must be a string", end="")
        sys.exit(0)
    print("REGEX")
    print(regex)
    print(key, end="")
    sys.exit(0)

print("DECLARED_NO_REGEX" if any_entry else "NO_ENTRY", end="")
PY
)"
  r27_first_line="$(printf '%s\n' "$r27_lookup" | sed -n '1p')"
  case "$r27_first_line" in
    NO_ENTRY)
      :
      ;;
    DECLARED_NO_REGEX)
      echo "dispatch-family-review: WARN: cli_capability_matrix declared for family=$canonical_family (or stem=$family) but no expected_version_regex — passive provenance only. See R-27." >&2
      ;;
    REGEX)
      expected_regex="$(printf '%s' "$r27_lookup" | sed -n '2p')"
      r27_matched_key="$(printf '%s' "$r27_lookup" | sed -n '3p')"
      if printf '%s' "$cli_version" | grep -qE "$expected_regex"; then
        expected_version_regex_matched="true"
      else
        cat >&2 <<EOF
dispatch-family-review: cli-version-signature-mismatch: family=$canonical_family matched_key=$r27_matched_key expected=/$expected_regex/ got='$cli_version'
dispatch-family-review: refusing to dispatch — provider binary at $resolved_realpath did not match the family's expected --version signature.
dispatch-family-review: remediation — verify the resolved binary is the real $canonical_family CLI (not a shim), or update the manifest's cli_capability_matrix.$r27_matched_key.expected_version_regex if the upstream version-string format changed.
EOF
        exit 64
      fi
      ;;
    ERR:*)
      echo "dispatch-family-review: refusing — ${r27_first_line#ERR:}" >&2
      exit 64
      ;;
    *)
      echo "dispatch-family-review: refusing — R-27 lookup returned unexpected token: $r27_first_line" >&2
      exit 64
      ;;
  esac
fi

# ---- GPT code-mode-host feature detection ---------------------------
#
# Codex 0.143+ exposes code_mode_host as a stable feature.  Earlier
# supported Codex CLIs predate that host and accept unknown --disable keys
# without error, so emitting the flag unconditionally would make the
# provenance claim stronger than the executable contract.  Detect the
# feature through the local CLI only; a missing/failed feature listing is a
# compatibility path, never a reason to block the dispatch.
gpt_code_mode_host_available=0
if [[ "$family" == "gpt" ]]; then
  if gpt_feature_list="$("$resolved_realpath" features list </dev/null 2>/dev/null)" \
    && grep -qE '^[[:space:]]*code_mode_host([[:space:]]|$)' <<<"$gpt_feature_list"; then
    gpt_code_mode_host_available=1
  fi
fi

# ---- invoke CLI -----------------------------------------------------

# (v1.11.0+, issue #64 item 2) name the expected artifact shape up
# front — the contract is checked post-capture; knowing it pre-dispatch
# lets prompt authors pin it before spending the dispatch.
if [[ "$family" == "gemini" ]]; then
  _h1_word="H1 title"
else
  _h1_word="ATX heading"
fi
echo "dispatch-family-review: expected artifact shape — F35 verdict (frontmatter[phase,role,family,deliverable_id,status] + ${_h1_word} + '## Verdict' + bare verdict word); preflight with: scripts/llm-dev lint-artifact --family $family <path|->" >&2

started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
started_epoch="$(date -u +%s)"

raw_stdout="$raw_abs_dir/${capture_id}.raw.txt"
raw_stderr="$raw_abs_dir/${capture_id}.stderr.txt"

# M5 (v1.4+): 429 detection regex. Matches the common provider-
# capacity stderr shapes: HTTP 429 (bounded by non-digit neighbors
# to avoid false-matching random 429-substrings), "too many
# requests", "rate limit" / "rate-limit", "quota exceeded" /
# "quota-exceeded", and Google's "RESOURCE_EXHAUSTED".
M5_429_PATTERN='(^|[^0-9])429([^0-9]|$)|too many requests|rate.?limit|quota.?exceeded|RESOURCE_EXHAUSTED'

opencode_config_content=""
opencode_command_env_redacted_json="{}"
opencode_provider_config_redacted_json="{}"
opencode_endpoint_hash=""
if [[ "$opencode_route" == "1" ]]; then
  opencode_base_url_value="${!opencode_base_url_env:-}"
  opencode_config_content="$(python3 - "$opencode_provider_id" "$opencode_model_ref" "$opencode_base_url_env" "$opencode_api_key_env" <<'PY'
import json
import sys

provider_id, model_ref, base_url_env, api_key_env = sys.argv[1:5]
model_name = model_ref.split("/", 1)[1]
doc = {
    "$schema": "https://opencode.ai/config.json",
    "provider": {
        provider_id: {
            "npm": "@ai-sdk/openai-compatible",
            "name": provider_id,
            "options": {
                "baseURL": "{env:" + base_url_env + "}",
                "apiKey": "{env:" + api_key_env + "}",
            },
            "models": {
                model_name: {
                    "name": model_name,
                },
            },
        },
    },
}
print(json.dumps(doc, separators=(",", ":")))
PY
)"
  opencode_endpoint_hash="$(printf '%s' "$opencode_base_url_value" | python3 -c '
import hashlib
import sys
from urllib.parse import urlsplit

env_name = sys.argv[1]
value = sys.stdin.read()
if value:
    parsed = urlsplit(value)
    invalid_port = False
    try:
        port = parsed.port
    except ValueError:
        port = None
        invalid_port = True
    if invalid_port:
        material = f"env:{env_name}:set-unparseable"
    elif parsed.scheme and parsed.hostname and port is not None:
        material = f"{parsed.scheme}://{parsed.hostname}:{port}"
    elif parsed.scheme and parsed.hostname:
        material = f"{parsed.scheme}://{parsed.hostname}"
    else:
        material = f"env:{env_name}:set-unparseable"
else:
    material = f"env:{env_name}:unset"
print("sha256:" + hashlib.sha256(material.encode("utf-8")).hexdigest())
' "$opencode_base_url_env")"
  opencode_command_env_redacted_json="$(python3 - "$opencode_base_url_env" "$opencode_api_key_env" <<'PY'
import json
import sys

base_url_env, api_key_env = sys.argv[1:3]
# i205 R4.4 exact statement: the producer MUST emit BOTH exact redacted markers
# on every newly produced OpenCode result and appended receipt. The generated
# runtime root is NEVER persisted; only these fixed markers record that the
# wrapper rebound the XDG data/state homes of the child.
print(json.dumps({
    "OPENCODE_CONFIG_CONTENT": "<redacted>",
    "XDG_DATA_HOME": "<redacted>",
    "XDG_STATE_HOME": "<redacted>",
    base_url_env: "<redacted:env>",
    api_key_env: "<redacted:env>",
}, sort_keys=True))
PY
)"
  opencode_provider_config_redacted_json="$(python3 - "$opencode_provider_id" "$opencode_model_ref" "$opencode_base_url_env" "$opencode_api_key_env" <<'PY'
import json
import sys

provider_id, model_ref, base_url_env, api_key_env = sys.argv[1:5]
print(json.dumps({
    "provider_id": provider_id,
    "model_ref": model_ref,
    "npm": "@ai-sdk/openai-compatible",
    "options": {
        "baseURL": "<redacted>",
        "baseURL_env": base_url_env,
        "apiKey": "<redacted:env>",
        "apiKey_env": api_key_env,
    },
}, sort_keys=True))
PY
)"
fi

# Return 0 when $1 (stderr file path) matches the 429 pattern.
is_429_stderr() {
  [[ -f "$1" ]] || return 1
  grep -iqE "$M5_429_PATTERN" "$1"
}

# Return 0 when a stderr 429 match should be treated as provider-capacity.
# Some CLIs echo review/proposal text on stderr; for non-Gemini families,
# a clean exit-0 transcript mentioning "429" is not a provider failure.
attempt_detects_capacity_429() {
  local stderr_path="$1" attempt_exit="$2"
  is_429_stderr "$stderr_path" || return 1
  [[ "$family" == "gemini" || "$attempt_exit" -ne 0 ]]
}

# v1.10.0 Slice 2: AGY-specific error classifiers. AGY stdout and stderr
# are both error-bearing streams (architecture §6, dispatch spec §6).
# These predicates treat the listed shapes as dispatch-fatal even when
# the AGY process exits 0. They are no-ops for non-AGY dispatches.

# Timeout text in either stream. The pattern matches both maintained
# directions from the dispatch spec so we do not depend on AGY emitting
# a single literal message.
AGY_TIMEOUT_PATTERN='(timed[ -]?out|timeout|deadline exceeded).*(waiting|response|request)|(waiting|response|request).*(timed[ -]?out|timeout|deadline exceeded)'

is_agy_stream_match() {
  local pattern="$1" stdout_p="$2" stderr_p="$3"
  if [[ -f "$stdout_p" ]] && grep -iqE "$pattern" "$stdout_p"; then
    return 0
  fi
  if [[ -f "$stderr_p" ]] && grep -iqE "$pattern" "$stderr_p"; then
    return 0
  fi
  return 1
}

is_agy_timeout() {
  is_agy_stream_match "$AGY_TIMEOUT_PATTERN" "$1" "$2"
}

# Authentication / login / credential / permission / sandbox refusal /
# interactive-confirmation shapes. Conservative match — we want to
# fail closed when AGY clearly cannot complete a non-interactive
# verdict run. F6 fixture exercises sandbox + interactive cases; F17
# exercises broken auth.
AGY_AUTH_PATTERN='auth(entication)?[ _-]?(expired|required|failed)|login required|please (log[ -]?in|sign[ -]?in)|credential(s)? (unavailable|missing|invalid)|permission denied|sandbox (refused|unavailable|disabled)|requires confirm(ation)?|interactive prompt|cannot prompt'

is_agy_auth_or_sandbox_or_interactive() {
  is_agy_stream_match "$AGY_AUTH_PATTERN" "$1" "$2"
}

# Combined dispatch-fatal classifier. Returns 0 with one of the
# matched-class names printed to stdout when AGY should be hard-failed
# regardless of exit code.
agy_dispatch_fatal_class() {
  local stdout_p="$1" stderr_p="$2" log_p="${3:-}" startup_class
  startup_class="$(agy_classify_streams "$stdout_p" "$stderr_p" "$log_p" 2>/dev/null || true)"
  if [[ -n "$startup_class" ]]; then
    printf '%s' "$startup_class"
    return 0
  fi
  if is_agy_timeout "$stdout_p" "$stderr_p"; then
    printf 'timeout'
    return 0
  fi
  if is_429_stderr "$stderr_p" \
     || ( [[ -f "$stdout_p" ]] && grep -iqE "$M5_429_PATTERN" "$stdout_p" ); then
    printf 'rate-limit'
    return 0
  fi
  if is_agy_auth_or_sandbox_or_interactive "$stdout_p" "$stderr_p"; then
    printf 'auth-or-sandbox-or-interactive'
    return 0
  fi
  return 1
}

# Hash a file with sha256 and emit `sha256:<hex>`; emit `sha256:missing`
# when the path does not exist. Used by the artifact-status block (F36
# raw-transcript promotion records raw and post-write hashes) and by
# the dispatch-result hashing step further below. Definition lifted
# above the artifact-status block in v1.7.0 so the promotion code can
# call it directly without forward-reference issues.
file_hash() {
  if [[ -f "$1" ]]; then
    printf 'sha256:%s' "$(shasum -a 256 "$1" | awk '{print $1}')"
  else
    printf 'sha256:missing'
  fi
}

# Return a compact stderr audit excerpt. If a 429 signal was detected,
# center the excerpt on the matched text so verification can bind
# fallback authorization to persisted evidence even when later stderr
# chatter would push the match out of the final tail.
#
# v1.10.0 Slice 2: when an AGY-substrate primary detected 429 only on
# stdout (legacy stderr path is empty), fall through to stdout so the
# stderr_tail_200 field carries persistable 429 evidence the verifier
# requires (has_429_evidence(stderr_tail_200)). The field name stays
# stderr_tail_200 for backward compat with existing receipts; only
# AGY-substrate dispatches with stderr lacking the marker switch source.
stderr_audit_excerpt() {
  local stderr_path="$1" detected_429="$2" stdout_path="${3:-}"
  local source_path="$stderr_path"
  if [[ "$detected_429" == "true" && -n "$stdout_path" && -f "$stdout_path" ]]; then
    if [[ ! -f "$stderr_path" ]] || ! grep -iqE "$M5_429_PATTERN" "$stderr_path"; then
      if grep -iqE "$M5_429_PATTERN" "$stdout_path"; then
        source_path="$stdout_path"
      fi
    fi
  fi
  [[ -f "$source_path" ]] || return 0
  python3 - "$source_path" "$detected_429" "$M5_429_PATTERN" <<'PY'
import re
import sys

path, detected, pattern = sys.argv[1:4]
try:
    text = open(path, encoding="utf-8", errors="replace").read().replace("\r", "")
except OSError:
    sys.exit(0)

if detected == "true":
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        start = max(0, match.start() - 90)
        end = min(len(text), match.end() + 90)
        print(text[start:end].strip()[:200])
        sys.exit(0)

print(text[-200:].strip())
PY
}

sanitize_route_stream_text() {
  python3 -c '
import sys
from pathlib import Path

bundle = Path(sys.argv[1])
sys.path.insert(0, str(bundle / "scripts" / "_lib"))
from route_redaction import sanitize_text_for_route_stream

sys.stdout.write(sanitize_text_for_route_stream(sys.stdin.read(), "opencode stderr"))
' "$bundle"
}

sanitize_opencode_stderr_capture() {
  local src="$1" dest="$2"
  python3 - "$bundle" "$src" "$dest" <<'PY'
import os
import sys
from pathlib import Path

bundle, src, dest = sys.argv[1:4]
sys.path.insert(0, str(Path(bundle) / "scripts" / "_lib"))
from route_redaction import sanitize_text_for_route_stream

try:
    text = Path(src).read_text(encoding="utf-8", errors="replace")
except OSError:
    text = ""

dest_path = Path(dest)
dest_path.parent.mkdir(parents=True, exist_ok=True)
tmp = dest_path.with_suffix(dest_path.suffix + ".tmp")
try:
    tmp.unlink()
except FileNotFoundError:
    pass
tmp.write_text(sanitize_text_for_route_stream(text, "opencode stderr"), encoding="utf-8")
os.replace(tmp, dest_path)
PY
}

# F35 (v1.7.0, Issue #17): classify a file via the shared
# scripts/_lib/verdict_shape.py predicate. Emits a single line of JSON:
# {"shape": "verdict_shaped"|"shape_invalid", "missing": [...],
#  "verdict_vocab": "approve"|...|null, "reason": "..."}. The optional
# second arg accepts a comma-separated mode list:
#   strip-gemini-fence — strip an opening ```lang fence + trailing ```
#   strip-preamble     — strip one bounded leading prose preamble before ---
#   require-h1         — require an H1 heading (Gemini parity)
#
# Optional third arg: an output path. When given, the NORMALIZED text
# (after the modes above are applied) is written to it. This lets a
# promotion caller write the EXACT bytes the same function+modes just
# classified as verdict-shaped — no second copy of the fence/preamble
# transforms to drift. Callers passing 1-2 args are unaffected (no write).
#
# The predicate module is shipped IN the framework bundle, so it lives
# at $bundle/scripts/_lib/verdict_shape.py, not under the adopter
# repo's repo_root. In the self-test layout bundle==repo_root, but in
# the adopter layout (.llm-dev/framework symlink) they differ — the
# predicate import MUST resolve via $bundle to avoid
# ModuleNotFoundError under adopter invocations.
classify_verdict_shape_file() {
  local path="$1" mode="${2:-as-is}" out_path="${3:-}"
  if [[ ! -f "$path" ]]; then
    printf '{"shape":"shape_invalid","missing":["file not found: %s"],"verdict_vocab":null,"reason":"file not found"}' "$path"
    return 0
  fi
  python3 - "$bundle" "$path" "$mode" "$out_path" <<'PY'
import json
import re
import sys
from pathlib import Path
bundle_path, path, mode, out_path = sys.argv[1:5]
sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
from verdict_shape import classify_verdict_shape, strip_bounded_leading_preamble
try:
    text = open(path, encoding="utf-8", errors="replace").read()
except OSError:
    print(json.dumps({
        "shape": "shape_invalid",
        "missing": ["file read failed"],
        "verdict_vocab": None,
        "reason": "file read failed",
        "preamble_stripped": False,
    }))
    sys.exit(0)
modes = {part.strip() for part in mode.split(",") if part.strip()}
if "strip-gemini-fence" in modes:
    bt = chr(96)
    text = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", text)
preamble_meta = {
    "preamble_stripped": False,
    "preamble_stripped_lines": 0,
    "preamble_strip_reason": "",
}
if "strip-preamble" in modes:
    # P1-A: candidate selection must use the SAME contract the caller is about
    # to apply, so a require-h1 caller cannot have a non-H1 candidate chosen
    # for it and then rejected.
    text, preamble_meta = strip_bounded_leading_preamble(
        text, require_h1=("require-h1" in modes)
    )
result = classify_verdict_shape(text, require_h1=("require-h1" in modes))
# When an output path is provided, persist the normalized bytes that
# were just classified (the promotion caller writes exactly what passed
# the gate). Only the fields below are returned to bash.
if out_path:
    Path(out_path).write_text(text, encoding="utf-8")
# Avoid leaking the parsed frontmatter back to bash; emit only the
# fields callers consume.
print(json.dumps({
    "shape": result["shape"],
    "missing": result["missing"],
    "verdict_vocab": result["verdict_vocab"],
    "reason": result["reason"],
    "preamble_stripped": preamble_meta.get("preamble_stripped", False),
    "preamble_stripped_lines": preamble_meta.get("preamble_stripped_lines", 0),
    "preamble_strip_reason": preamble_meta.get("preamble_strip_reason", ""),
}))
PY
}

# (v1.11.0+, issue #64 item 2) Print the canonical F35 expected-shape
# contract to stderr so a shape_invalid outcome always NAMES what the
# wrapper expected — operators fix the prompt, not the bytes. Single
# source of truth: verdict_shape.expected_shape_contract(). Pass
# "require-h1" as $1 for Gemini-parity wording.
print_expected_shape_contract() {
  local mode="${1:-}"
  python3 - "$bundle" "$mode" <<'PY' >&2
import sys
from pathlib import Path
bundle_path, mode = sys.argv[1:3]
sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
from verdict_shape import expected_shape_contract
print("F35 verdict artifact shape contract:")
for i, req in enumerate(expected_shape_contract(require_h1=(mode == "require-h1")), 1):
    print(f"  {i}. {req}")
print("preflight a captured artifact or candidate stdout with: scripts/llm-dev lint-artifact [--family <fam>] <path|->")
print("see templates/02-phase-dispatch-handoff.md § Verdict artifact shape contract (F35)")
PY
}

# Extract the "shape" field from a classifier JSON string.
predicate_shape() {
  printf '%s' "$1" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["shape"])'
}

# Extract the "missing" list as a " | "-joined diagnostic string.
predicate_missing() {
  printf '%s' "$1" | python3 -c 'import sys,json; print(" | ".join(json.loads(sys.stdin.read())["missing"]))'
}

predicate_bool_field() {
  local json="$1" field="$2"
  printf '%s' "$json" | python3 -c 'import json,sys; field=sys.argv[1]; doc=json.loads(sys.stdin.read()); print("true" if doc.get(field) is True else "false")' "$field"
}

# Write the exact bytes the F36 gate accepted. The extraction MUST be invoked
# with the same require_h1 contract the gate used, or the written bytes could
# differ from the classified ones. Callers pass the mode they classified with.
write_promotable_raw_transcript() {
  local in_path="$1" out_path="$2" require_h1="${3:-0}"
  python3 - "$bundle" "$in_path" "$out_path" "$require_h1" <<'PY'
import sys
from pathlib import Path
bundle_path, in_path, out_path, require_h1 = sys.argv[1:5]
sys.path.insert(0, str(Path(bundle_path) / "scripts" / "_lib"))
from verdict_shape import strip_bounded_leading_preamble
text = Path(in_path).read_text(encoding="utf-8", errors="replace")
text, _meta = strip_bounded_leading_preamble(text, require_h1=(require_h1 == "1"))
Path(out_path).write_text(text, encoding="utf-8")
PY
}

# Return 0 when a stdout transcript is verdict-shaped per the F35
# predicate (post-fence-strip). Used for the M5 Gemini 429 recovery
# path's `primary_stdout_substantive` flag. The predicate is the
# single source of truth: a verdict-shaped Gemini stdout passes here
# regardless of length heuristics, and a meta-commentary or
# summary-stub stdout fails. Drop-in replacement for the v1.6 length-
# heuristic implementation; F35 is stricter (requires
# phase/role/family/deliverable_id/status frontmatter explicitly).
is_substantive_raw_output() {
  [[ -f "$1" ]] || return 1
  local shape_json
  shape_json="$(classify_verdict_shape_file "$1" strip-gemini-fence,require-h1)"
  [[ "$(predicate_shape "$shape_json")" == "verdict_shaped" ]]
}

is_promotable_raw_verdict_output() {
  # OpenCode-advisory substantiveness gate (used at the primary-attempt
  # 429 classification). OpenCode (e.g. 1.17.9 + GLM) streams a valid
  # verdict wrapped in a whole-artifact ```markdown fence, so strip the
  # fence as well as a bounded preamble before classifying — otherwise a
  # fenced-but-valid stdout reads as non-substantive. A genuine throttle
  # ("HTTP 429 ...") has no verdict and stays non-substantive.
  [[ -f "$1" ]] || return 1
  local shape_json
  shape_json="$(classify_verdict_shape_file "$1" strip-gemini-fence,strip-preamble)"
  [[ "$(predicate_shape "$shape_json")" == "verdict_shaped" ]]
}

# Issue #198: true when AGY dispatch STDOUT itself carries a recoverable
# model review — either a direct verdict-shaped stream or a multiplexed
# narrated stream whose bounded leading agent-loop preamble (F35 #217
# widening) strips to a verdict-shaped, H1-bearing artifact. Such a stream
# is review OUTPUT, so auth/sandbox/listener-shaped text inside it is the
# reviewer's own prose (a self-referential review OF the health-classifier
# code), NOT a provider startup failure. A genuine startup failure never
# produces a review stream — AGY emits an error and no artifact — so its
# stdout fails this predicate and stays subject to the fatal-stream scan.
# This is the "recover the multiplexed channel BEFORE classifying provider
# failure" ordering: it only gates the STDOUT contribution to the fatal
# classification; STDERR and the wrapper-owned LOG (where real auth/listener/
# filesystem faults surface) are always scanned, and the promotion path still
# fully validates F35 + intent binding + hashes before any artifact is used.
agy_stdout_is_review_stream() {
  [[ -f "$1" ]] || return 1
  local shape_json
  shape_json="$(classify_verdict_shape_file "$1" strip-gemini-fence,strip-preamble,require-h1)"
  [[ "$(predicate_shape "$shape_json")" == "verdict_shaped" ]]
}

# Issue #198 POST-BOARD CORRECTION (maintainer falsification pass, finding
# P1-B). agy_stdout_is_review_stream() above is a BOUNDED HEURISTIC: it only
# recognizes a multiplexed review whose leading narration fits the F36 preamble
# caps. 65 ordinary narration lines defeated it, so the fatal-stream scan read
# the reviewer's own auth prose, forced exit_code=1, and the `exit_code -eq 0`
# guard on transcript-final capture then suppressed an ALREADY-BINDABLE
# terminal transcript. A completed review was reported auth-unavailable.
#
# The correction is the ORDERING the original #198/#212 contract asked for —
# "recover multiplexed transcript-final output BEFORE classifying provider
# failure" — not a larger bound. This probe attempts the securely bound
# transcript-final capture FIRST, using the CLI's own genuine exit status (not a
# wrapper-forced one), and a successful bind withdraws stdout from the
# fatal-stream scan. Recovery therefore no longer depends on preamble size.
#
# ROUND-2 POST-BOARD CORRECTION (finding P1-B). Round 1 placed this probe before
# the AUTH/fatal-stream scan but LEFT it after the stdout 429 scan, and the
# `primary_detected_429` guard below then returned early — so one
# `HTTP 429 rate limit exceeded` line inside otherwise bindable review prose
# still reported `fallback_reason=429_no_fallback_for_agy_substrate` /
# `agy_dispatch_fatal_class=auth-unavailable` / `agy_transcript_final_path=null`
# for a completed review. The probe is now invoked before EVERY stdout-derived
# provider-failure classification, and a successful bind withdraws stdout from
# the 429 scan as well as from the fatal-stream scan. Stderr and the
# wrapper-owned log are withdrawn from neither.
#
# WHY THIS CANNOT OVER-RECOVER. The probe is not a text heuristic: it delegates
# to scripts/_lib/agy_transcript.py capture, which must (a) parse a conversation
# id out of the WRAPPER-OWNED log, (b) open the home-state transcript through
# fd-rooted, no-follow, identity-checked directory handles, (c) reconstruct raw
# stdout from the transcript's planner responses and match it EXACTLY (any
# truncation or unbound narration → raw-reconstruction-mismatch), (d) select
# exactly ONE tool-call-free MODEL/DONE terminal response and fail closed on
# ambiguity, tool-call impersonation, or a terminal that is not last, and
# (e) validate that terminal against F35 plus the dispatch intent's
# phase/role/family/deliverable_id. A genuine startup auth/listener/filesystem/
# flag-drift failure produces no conversation and no transcript, so the probe
# cannot bind and stdout stays fully subject to the fatal-stream scan. STDERR
# and the wrapper-owned LOG are never withdrawn from that scan by this probe.
agy_transcript_final_probe_ran=0
agy_transcript_final_probe_ok=0
agy_transcript_final_probe_diag=""
agy_transcript_final_probe_reason=""

agy_probe_transcript_final() {
  [[ "$agy_transcript_final_probe_ran" == "1" ]] && return 0
  [[ "$family" == "gemini" && "${gemini_via_agy_substrate:-0}" == "1" ]] || return 0
  # The CLI's OWN exit status, read before any wrapper-forced demotion. This is
  # the load-bearing ordering property: neither the stdout 429 scan nor the
  # fatal-stream scan has run yet.
  [[ $exit_code -eq 0 ]] || return 0
  # ROUND-2 finding P1-B: at this call site `primary_detected_429` can only have
  # been set from STDERR (`attempt_detects_capacity_429`), because the stdout
  # grep now runs after this probe. A stderr-borne throttle therefore still
  # short-circuits recovery — that is the reviewer's explicit requirement that a
  # bind withdraw only STDOUT from the 429 scan, never stderr or the log.
  [[ "$primary_detected_429" != "true" ]] || return 0
  [[ -f "$raw_stdout" ]] || return 0
  # Only a NON-substantive raw stream needs recovery; a directly verdict-shaped
  # stdout keeps its existing raw_stdout provenance untouched.
  is_substantive_raw_output "$raw_stdout" && return 0
  agy_transcript_final_probe_ran=1
  if [[ -z "$intent_dispatch_phase" ]]; then
    agy_transcript_final_probe_reason="dispatch-intent phase missing"
    return 0
  fi
  if [[ -n "$receipt_phase" && "$receipt_phase" != "$intent_dispatch_phase" ]]; then
    agy_transcript_final_probe_reason="receipt phase '$receipt_phase' disagrees with dispatch-intent phase '$intent_dispatch_phase'"
    return 0
  fi
  if [[ "$agy_log_file_supported" != "1" \
     || -z "${agy_dispatch_log_path_abs:-}" \
     || ! -f "$agy_dispatch_log_path_abs" \
     || -z "${HOME:-}" ]]; then
    agy_transcript_final_probe_reason="wrapper log or HOME missing"
    return 0
  fi
  agy_transcript_final_probe_diag="$(python3 "$bundle/scripts/_lib/agy_transcript.py" capture \
    --artifact-root "$rb_lexical_abs" \
    --evidence-dir "$raw_abs_dir" \
    --raw "$raw_stdout" \
    --agy-log "$agy_dispatch_log_path_abs" \
    --sidecar "$raw_abs_dir/${capture_id}.agy-final.md" \
    --home "$HOME" \
    --started-ns "$attempt_started_ns" \
    --phase "$intent_dispatch_phase" \
    --role "$lens" \
    --family "$canonical_family" \
    --deliverable-id "$intent_deliverable_id" 2>/dev/null || true)"
  if [[ "$(printf '%s' "$agy_transcript_final_probe_diag" | python3 -c 'import json,sys; print("true" if json.load(sys.stdin).get("promoted") else "false")' 2>/dev/null || printf 'false')" == "true" ]]; then
    agy_transcript_final_probe_ok=1
  else
    agy_transcript_final_probe_reason="$(printf '%s' "$agy_transcript_final_probe_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("reason", "capture-invalid"))' 2>/dev/null || printf 'capture-invalid')"
  fi
  return 0
}

# Issue #122 (tactical half): route one provider-CLI attempt either
# through the process-group timeout watchdog (when --timeout was given)
# or, by default, exactly as before. scripts/_lib/process_timeout.py
# launches the child in its own process group (start_new_session=True)
# and, on the deadline, SIGTERMs the whole group, waits a bounded grace
# period, then SIGKILLs any survivor, returning 124. With no --timeout
# the call is a byte-for-byte passthrough of the prior cwd/stdin/stdout/
# stderr redirection, so existing dispatch behavior is unchanged. Used by
# the direct-exec families (codex, gemini, claude, gpt); the OpenCode/glm
# path keeps its own supervisor (opencode_supervised_capture).
#
# Usage: run_dispatch_command <cwd-or-empty> <stdin-or-empty> <stdout> <stderr> <cmd> [args...]
run_dispatch_command() {
  local run_cwd="$1" stdin_path="$2" stdout_path="$3" stderr_path="$4"
  shift 4
  local stdin_arg="${stdin_path:-/dev/null}"
  # Reset the per-attempt timeout signal; only a genuine deadline kill sets it.
  dispatch_timed_out=0
  if [[ -n "$dispatch_timeout_seconds" ]]; then
    # B.1 finding B2: signal a watchdog timeout out-of-band via a marker file
    # (a path the child never receives a descriptor to), so `timed_out` keys on
    # a genuine deadline kill rather than the ambiguous exit code 124 — which a
    # provider may legitimately return on its own. Sidecar the stderr path.
    local timeout_marker="${stderr_path}.timedout"
    rm -f "$timeout_marker"
    local -a runner_args=(
      "$here/_lib/process_timeout.py"
      --timeout-seconds "$dispatch_timeout_seconds"
      --stdout "$stdout_path"
      --stderr "$stderr_path"
      --stdin "$stdin_arg"
      --marker "$timeout_marker"
    )
    if [[ -n "$run_cwd" ]]; then
      runner_args+=(--cwd "$run_cwd")
    fi
    runner_args+=(-- "$@")
    python3 "${runner_args[@]}"
    local _rdc_rc=$?
    [[ -f "$timeout_marker" ]] && dispatch_timed_out=1
    return "$_rdc_rc"
  elif [[ -n "$run_cwd" ]]; then
    ( cd "$run_cwd" && "$@" >"$stdout_path" 2>"$stderr_path" <"$stdin_arg" )
  else
    "$@" >"$stdout_path" 2>"$stderr_path" <"$stdin_arg"
  fi
}

# Invoke the CLI once with the given model + raw path pair. Per-family
# argv branching identical to v1.3 behavior. Returns CLI exit code;
# does NOT inspect stderr for 429 (caller's responsibility).
invoke_cli_attempt() {
  local model_to_use="$1" stdout_path="$2" stderr_path="$3"
  local rc=0
  # F22: remove any pre-existing symlink at the output paths before
  # the shell redirects. `>` follows symlinks and truncates the
  # target; `rm -f` deletes the symlink itself (not its target) so
  # the redirect creates a fresh regular file.
  rm -f "$stdout_path" "$stderr_path"
  set +e
  # R-2: when model_to_use is empty, omit -m/--model entirely so the
  # CLI uses its own config default. Non-empty values are passed
  # through — the CLI chooses whether to accept.
  case "$family" in
    codex)
      # v1.6+: Codex CLI 0.130.0 retired `--full-auto`. The non-deprecated
      # equivalent for non-interactive review dispatch is:
      #   --dangerously-bypass-approvals-and-sandbox (no prompts in exec mode)
      #   --sandbox workspace-write (write within the dispatch worktree)
      #   --skip-git-repo-check (worktrees / fixtures may not be a git tree)
      # Prompt delivery is unchanged (stdin via '-' sentinel) so the dispatch
      # result schema (stdin_path / stdin_sha256) and existing artifact
      # extraction from stdout are preserved. --output-last-message is
      # deliberately omitted for codex-family to keep the artifact pipeline
      # byte-compatible with v1.3-v1.5 receipts; gpt-family dispatch (PR #12)
      # opts into --output-last-message because that family is new.
      if [[ -n "$model_to_use" ]]; then
        run_dispatch_command "" "$canonical_prompt_abs" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" exec \
          --dangerously-bypass-approvals-and-sandbox \
          --sandbox workspace-write \
          --skip-git-repo-check \
          --model "$model_to_use" -
      else
        run_dispatch_command "" "$canonical_prompt_abs" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" exec \
          --dangerously-bypass-approvals-and-sandbox \
          --sandbox workspace-write \
          --skip-git-repo-check \
          -
      fi
      ;;
    gemini)
      # v1.10.0 Slice 2: AGY (Antigravity) execution-CLI substrate
      # for Gemini-family work — selected when intent declares
      # `expected_cli: agy` AND the operator passes `--expected-cli
      # agy`. The wrapper constructs argv itself per
      # docs/specs/v1.10.0-agy-google-dispatch-spec.md §5:
      #   agy --sandbox --print-timeout <duration> --print @<prompt-file>
      # AGY 1.1.1 requires an explicit --print value and no longer reads
      # stdin for it. Pass its @file reference, never the prompt body, and
      # detach stdin so this branch remains safe under a backgrounded runner.
      # The flags are wrapper-owned and not operator-overridable. AGY
      # in v1.10.0 is treated as writes_files_non_interactively:false;
      # the wrapper captures stdout/stderr and writes verdict
      # artifacts through the existing wrapper-controlled path. AGY
      # ignores model selection in v1.10.0 (no -m / --model); the
      # resolved-model extraction below records cli-default-unknown
      # and the model-restriction preflight has already refused
      # active restrictions with --model auto. Direct Gemini CLI is
      # retired; a non-AGY path here is an internal routing defect.
      if [[ "$gemini_via_agy_substrate" == "1" ]]; then
        if [[ "$agy_log_file_supported" == "1" ]]; then
          run_dispatch_command "$repo_root" "" "$stdout_path" "$stderr_path" \
            "$resolved_realpath" --log-file "$agy_dispatch_log_path_abs" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"
        else
          run_dispatch_command "$repo_root" "" "$stdout_path" "$stderr_path" \
            "$resolved_realpath" --sandbox --print-timeout "$agy_print_timeout" --print "@$canonical_prompt_abs"
        fi
      else
        echo "dispatch-family-review: internal error — retired direct Gemini CLI route reached" >&2
        set -e
        return 64
      fi
      ;;
    claude)
      local prompt_body
      prompt_body="$(cat "$canonical_prompt_abs")"
      # INVARIANT (#92): prompt passed via `-p`, so detach stdin (`</dev/null`)
      # to avoid inheriting/blocking on the runner's stdin under a
      # backgrounded/CI launch. Receipt fields are unchanged (stdin_path="").
      if [[ -n "$model_to_use" ]]; then
        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body" --model "$model_to_use"
      else
        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" --permission-mode bypassPermissions --add-dir "$bundle/.." -p "$prompt_body"
      fi
      ;;
    gpt)
      # v1.6 + ADR 0007 section 4: gpt-family dispatches via codex CLI
      # substrate. Distinguishing axes vs codex-family:
      #   --disable code_mode_host when the local CLI advertises it
      #     (prevents asynchronous host-side artifact writes racing
      #     --output-last-message; older CLIs predate that host)
      #   --dangerously-bypass-approvals-and-sandbox (non-interactive)
      #   --sandbox workspace-write (host writes --output-last-message)
      #   --skip-git-repo-check (fixtures may run outside a git tree)
      #   --output-last-message <resolved_artifact> (clean final message)
      #   --model <gpt-* literal> (gpt-* enforced by arg-validation)
      # Prompt passed as positional [PROMPT] arg per codex 0.130+ help.
      local prompt_body
      prompt_body="$(cat "$canonical_prompt_abs")"
      # INVARIANT (#92): codex `exec` here takes the prompt as a positional
      # [PROMPT] arg (not on stdin), so detach stdin (`</dev/null`) to avoid
      # inheriting/blocking on the runner's stdin under a backgrounded/CI
      # launch. Receipt fields are unchanged (stdin_path="").
      if [[ "$gpt_code_mode_host_available" == "1" ]]; then
        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" exec \
          --disable code_mode_host \
          --dangerously-bypass-approvals-and-sandbox \
          --sandbox workspace-write \
          --skip-git-repo-check \
          --output-last-message "$resolved_artifact" \
          --model "$model_to_use" \
          "$prompt_body"
      else
        run_dispatch_command "" "" "$stdout_path" "$stderr_path" \
          "$resolved_realpath" exec \
          --dangerously-bypass-approvals-and-sandbox \
          --sandbox workspace-write \
          --skip-git-repo-check \
          --output-last-message "$resolved_artifact" \
          --model "$model_to_use" \
          "$prompt_body"
      fi
      ;;
    glm|qwen)
      if [[ "$opencode_route" != "1" ]]; then
        echo "dispatch-family-review: internal error — family=$family without OpenCode route" >&2
        set -e
        return 64
      else
        # INVARIANT (#92): opencode `run` takes the prompt as a positional
        # arg (not on stdin), so detach stdin (`</dev/null`) to avoid
        # inheriting/blocking on the runner's stdin under a backgrounded/CI
        # launch. Receipt fields are unchanged (stdin_path="").
        #
        # i205: the argv, the inline config, the prompt, and the working
        # directory are UNCHANGED. Only the capture changed: the attempt runs
        # under the wrapper-owned runtime root, supervised in a fresh process
        # group/session, and its streams are spooled through non-inheritable,
        # unlinked descriptors the child is never given a pathname for.
        local prompt_body
        prompt_body="$(cat "$canonical_prompt_abs")"
        opencode_supervised_capture "$stdout_path" "$stderr_path" \
          "$resolved_realpath" run \
            --model "$opencode_model_ref" \
            --dir "$repo_root" \
            "$prompt_body"
      fi
      ;;
  esac
  rc=$?
  set -e
  return $rc
}

# Append one attempt entry to fallback_attempts_json. Each entry
# captures what was requested + what happened. stderr_tail is capped
# to 200 chars for audit without flooding the result file.
append_attempt() {
  # Arg positions: $1=attempt_n, $2=mode, $3=model_requested,
  # $4=stderr_path, $5=exit_code, $6=started_at, $7=ended_at,
  # $8=stdout_substantive, $9=detected_429 (caller-computed; honors
  # AGY-substrate stdout-429 elevation), $10=stdout_path (used by the
  # audit excerpt fallback when stderr has no 429 marker).
  local attempt_n="$1" mode="$2" model="$3" stderr_p="$4"
  local ec="$5" started="$6" ended="$7"
  local stdout_substantive="${8:-unknown}"
  local detected_429="${9:-false}"
  local stdout_p="${10:-}"
  local tail=""
  tail="$(stderr_audit_excerpt "$stderr_p" "$detected_429" "$stdout_p" || true)"
  if [[ "$opencode_route" == "1" && -n "$tail" ]]; then
    tail="$(printf '%s' "$tail" | sanitize_route_stream_text)"
  fi
  fallback_attempts_json="$(python3 - "$fallback_attempts_json" "$attempt_n" "$mode" "$model" "$ec" "$started" "$ended" "$detected_429" "$tail" "$stdout_substantive" <<'PY'
import sys, json
existing, n, mode, model, ec, started, ended, detected, tail, stdout_substantive = sys.argv[1:11]
arr = json.loads(existing)
if stdout_substantive == "true":
    stdout_value = True
elif stdout_substantive == "false":
    stdout_value = False
else:
    stdout_value = None
arr.append({
    "attempt": int(n),
    "mode": mode,  # 'primary' | 'fallback'
    "model_requested": model,
    "exit_code": int(ec),
    "started_at": started,
    "ended_at": ended,
    "detected_429": (detected == "true"),
    "stderr_tail_200": tail,
    "stdout_substantive": stdout_value,
})
print(json.dumps(arr))
PY
)"
}

# Primary attempt.
fallback_attempts_json='[]'
fallback_reason="none"
wrapper_429_classification="none"
primary_model_requested="$pre_dispatch_model"
effective_model="$pre_dispatch_model"

# Snapshot the exact canonical prompt bytes before any worker opens the file.
# AGY receives a file reference rather than stdin, so accepting a post-run
# hash would create a TOCTOU gap between the receipt's claim and the bytes the
# worker could have read.  The post-dispatch comparison below fails closed.
prompt_sha256_pre_dispatch="$(file_hash "$canonical_prompt_abs")"
if [[ "$prompt_sha256_pre_dispatch" == "sha256:missing" ]]; then
  echo "dispatch-family-review: canonical prompt disappeared before dispatch" >&2
  exit 1
fi

# Issue #212 P1: the transcript-final binding records the exact intent bytes
# that supplied its phase. Snapshot them before the CLI runs so a later intent
# edit cannot be relabeled as the phase authority for a recovered terminal
# response. Ordinary raw-stdout routes retain their existing behavior; this
# snapshot becomes mandatory only when the narrow transcript-final path fires.
intent_sha256_pre_dispatch="$(file_hash "$intent_file")"
if [[ "$intent_sha256_pre_dispatch" == "sha256:missing" ]]; then
  echo "dispatch-family-review: dispatch intent disappeared before dispatch" >&2
  exit 1
fi

# ---- #228 PRE-SPEND ATTEMPT CLAIM — MOVED (ROUND-3 POST-BOARD, P1-2) ----
#
# The pre-spend attempt claim USED TO BE WRITTEN HERE, immediately before the
# first invoke_cli_attempt, taking the ledger lock only at this point. That was
# the round-2 shape and it was not atomic: the budget had already been decided
# ~2300 lines earlier, so the lock guarded the write and not the decision, and
# two concurrent same-seat callers could both clear an attempt_budget of 1 before
# either claimed.
#
# The claim now happens inside the gate transaction, next to the budget
# evaluation it depends on and while the canonical ledger lock is still held —
# search for `TRANSACTION STEPS 6-7` above. Nothing is claimed here any more; by
# the time control reaches this line the attempt is already durably recorded,
# which is why an attempt that dies between the gate and this point still
# consumes budget (the fail-closed direction, disclosed at the claim site).

attempt_started_at="$started_at"
attempt_started_ns="$(python3 -c 'import time; print(time.time_ns())')"
invoke_cli_attempt "$pre_dispatch_model" "$raw_stdout" "$raw_stderr" && exit_code=0 || exit_code=$?
attempt_ended_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# i205 R3 — per attempt, AFTER `capture-stable` and BEFORE M5: the two RAW
# local passes already ran inside the supervisor (strong Bun/SQLite markers
# first, then this capture's exact capture-bound stderr signature). Only the
# CLOSED-enum value crosses back; the snapshot was sanitized before any
# downstream CONTENT use, and no raw byte, generated-root spelling, path,
# excerpt, diagnostic, or pre-sanitization hash is persisted (R4.7).
if [[ "$opencode_route" == "1" ]]; then
  opencode_fail_closed_if_unstable
  if [[ -z "$opencode_local_failure_class" && -n "$opencode_attempt_local_class" ]]; then
    opencode_local_failure_class="$opencode_attempt_local_class"
  fi
fi

primary_detected_429=false
primary_stdout_substantive=true
# STDERR-derived capacity detection. This runs FIRST and is deliberately NOT
# withdrawn by a successful transcript binding (round-2 finding P1-B): stderr and
# the wrapper-owned log are the streams a genuine provider throttle uses, and
# only the multiplexed STDOUT channel carries reviewer prose that can quote 429
# shapes as review content.
if attempt_detects_capacity_429 "$raw_stderr" "$exit_code"; then
  primary_detected_429=true
fi

# Issue #198 ROUND-2 POST-BOARD CORRECTION (maintainer falsification RE-review,
# finding P1-B). Round 1 moved this probe ahead of the AUTH/fatal-stream scan
# only. The stdout 429 scan below still ran BEFORE it, and the probe returns
# early while `primary_detected_429` is true — so adding one
# `HTTP 429 rate limit exceeded` line to otherwise ordinary, SECURELY BINDABLE
# review prose reproduced the same class of defect the round-1 fix was for:
#
#     wrapper exit=1
#     status=failed
#     fallback_reason=429_no_fallback_for_agy_substrate
#     agy_dispatch_fatal_class=auth-unavailable
#     agy_transcript_final_path=null
#
# The terminal review was already bindable from the structured transcript; raw
# review prose suppressed the capture. The correction generalizes round 1 from
# "before the auth scan" to "before EVERY stdout-derived provider-failure
# classification": the probe now runs here, ahead of the stdout 429 grep, and a
# successful bind withdraws only the STDOUT contribution from it.
agy_probe_transcript_final

# v1.10.0 Slice 2: AGY stdout-emitted rate limit detection. AGY can
# emit `429` / `RESOURCE_EXHAUSTED` shapes on stdout with exit 0;
# elevate that to the existing provider-capacity classification so the
# wrapper's fallback chain + classification stay honest.
#
# GENUINE 429s ARE PRESERVED, and not by argument. The probe delegates to
# scripts/_lib/agy_transcript.py, which reconstructs raw stdout from the
# transcript's planner responses and requires an EXACT match. A real throttle
# emits its 429 into the dispatch stream WITHOUT a corresponding planner
# response, so the reconstruction mismatches and the bind fails — leaving this
# grep fully in force and the truthful `429_no_fallback_for_agy_substrate`
# classification intact. A bind can only succeed when the 429 text IS part of
# the model's own securely bound review content. Stderr (above) and the
# wrapper-owned log (in the fatal-class scan below) are never withdrawn.
if [[ "$gemini_via_agy_substrate" == "1" \
   && "$primary_detected_429" != "true" \
   && "$agy_transcript_final_probe_ok" != "1" ]]; then
  if [[ -f "$raw_stdout" ]] && grep -iqE "$M5_429_PATTERN" "$raw_stdout"; then
    primary_detected_429=true
  fi
fi
if [[ "$opencode_route" == "1" && "$primary_detected_429" != "true" ]]; then
  if [[ -f "$raw_stdout" ]] && grep -iqE "$M5_429_PATTERN" "$raw_stdout"; then
    primary_detected_429=true
  fi
fi

# v1.10.0 Slice 2: AGY dispatch-fatal class detection on both streams.
# Hard-fails timeout / auth-broken / sandbox-refused / interactive-
# prompt shapes even when AGY exited 0. Rate-limit class is left to
# the M5 capacity classifier above so the existing fallback chain
# still triggers honestly. F5, F6, F10, and F17 fixtures exercise
# these paths.
# Issue #198 POST-BOARD CORRECTION (finding P1-B): the securely bound
# transcript-final capture is attempted ABOVE, before both the stdout 429 scan
# and this fatal-stream scan, so neither can pre-empt an already-bindable
# terminal transcript. See agy_probe_transcript_final() for why this cannot
# over-recover.

agy_fatal_class=""
if [[ "$gemini_via_agy_substrate" == "1" ]]; then
  # Issue #198: AGY's dispatch STDOUT is the (possibly multiplexed) model
  # review stream. When that stream is itself a recoverable review, exclude
  # it from the fatal-stream scan so a completed self-referential review whose
  # prose mentions auth/sandbox/listener shapes is not misclassified as a
  # provider startup failure (which would force exit_code=1 and suppress the
  # transcript-final recovery below). STDERR and the wrapper-owned LOG are
  # always scanned, so genuine stdout-only startup auth/listener/filesystem
  # failures — which never produce a review stream — remain fatal.
  _agy_fatal_stdout="$raw_stdout"
  if [[ -f "$raw_stdout" ]] && agy_stdout_is_review_stream "$raw_stdout"; then
    _agy_fatal_stdout=""
  fi
  # POST-BOARD CORRECTION (P1-B): a SECURELY BOUND terminal transcript is
  # positive proof this stdout is review output, independent of preamble size.
  # It withdraws only the STDOUT contribution; stderr and the log still decide.
  if [[ "$agy_transcript_final_probe_ok" == "1" ]]; then
    _agy_fatal_stdout=""
  fi
  if class="$(agy_dispatch_fatal_class "$_agy_fatal_stdout" "$raw_stderr" "$agy_dispatch_log_path_abs")"; then
    agy_fatal_class="$class"
    if [[ "$class" != "rate-limit" && $exit_code -eq 0 ]]; then
      exit_code=1
    fi
  fi
fi

if [[ "$family" == "gemini" ]] && ! is_substantive_raw_output "$raw_stdout"; then
  primary_stdout_substantive=false
fi
if [[ "$opencode_route" == "1" ]] && ! is_promotable_raw_verdict_output "$raw_stdout"; then
  primary_stdout_substantive=false
fi
append_attempt 1 primary "$pre_dispatch_model" "$raw_stderr" "$exit_code" "$attempt_started_at" "$attempt_ended_at" "$primary_stdout_substantive" "$primary_detected_429" "$raw_stdout"

if [[ "$primary_detected_429" == true ]]; then
  if [[ $exit_code -eq 0 && "$primary_stdout_substantive" == true ]]; then
    wrapper_429_classification="recovered-internal-retry"
  elif [[ $exit_code -eq 0 ]]; then
    wrapper_429_classification="failed-exit0-non-substantive"
  else
    wrapper_429_classification="failed-nonzero"
  fi
fi

should_try_fallback=false
# v1.10.0 Slice 2: AGY substrate refuses the M5 fallback chain. AGY
# ignores --model in v1.10.0 (docs/specs/v1.10.0-agy-google-dispatch-
# spec.md §7), so a fallback attempt would functionally re-invoke the
# same effective configuration. F10:79 names this as a non-goal. Under
# refusal the wrapper fails closed at the primary attempt; the receipt
# records fallback_reason=429_no_fallback_for_agy_substrate below.
#
# i205 R3: EITHER local class (local-cli-error or sandbox-filesystem-denied)
# suppresses wrapper fallback — a local substrate fault is not a provider
# capacity failure, and re-invoking the same broken substrate would only
# reproduce it. Otherwise the existing fallback behavior is unchanged: no
# fallback attempt runs, and the recorded fallback_reason stays inside the
# frozen closed set the verifier already accepts for a detected 429 with no
# recorded attempts (this slice adds no fallback-reason code; the honest
# substrate signal is the bound failure class plus wrapper_429_classification).
if [[ "$primary_detected_429" == true \
      && "$fallback_models_json" != "[]" \
      && "$gemini_via_agy_substrate" != "1" \
      && -z "$opencode_local_failure_class" ]]; then
  if [[ $exit_code -ne 0 || "$primary_stdout_substantive" == false ]]; then
    should_try_fallback=true
  fi
fi

# M5 retry loop: triggers on 429 + declared chain + primary failure.
# Gemini's headless CLI can return exit 0 on a failed 429 stream, so
# non-verdict Gemini stdout is treated as a provider-capacity failure.
# Bounded at 2 fallback attempts (3 total invocations).
fallback_success=false
if [[ "$should_try_fallback" == true ]]; then
  fallback_reason="429_on_primary_${pre_dispatch_model:-cli-default}"
  num_fallbacks="$(python3 -c 'import json, sys; print(min(len(json.loads(sys.argv[1])), int(sys.argv[2])))' "$fallback_models_json" 2)"
  for i in $(seq 0 $((num_fallbacks - 1))); do
    attempt_n=$((i + 2))
    sleep_s=$((5 + 10 * i))  # 5s before attempt 2, 15s before attempt 3
    echo "dispatch-family-review: primary dispatch 429; sleeping ${sleep_s}s before fallback attempt $attempt_n" >&2
    sleep "$sleep_s"
    candidate_model="$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])[int(sys.argv[2])])' "$fallback_models_json" "$i")"
    fallback_stdout="$raw_abs_dir/${capture_id}.attempt-${attempt_n}.raw.txt"
    fallback_stderr="$raw_abs_dir/${capture_id}.attempt-${attempt_n}.stderr.txt"
    attempt_started_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    invoke_cli_attempt "$candidate_model" "$fallback_stdout" "$fallback_stderr" && attempt_exit=0 || attempt_exit=$?
    attempt_ended_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    # i205 R3: the same per-attempt raw local passes run for every EXISTING
    # fallback attempt of this capture, before M5 evaluates the attempt.
    if [[ "$opencode_route" == "1" ]]; then
      opencode_fail_closed_if_unstable
      if [[ -z "$opencode_local_failure_class" && -n "$opencode_attempt_local_class" ]]; then
        opencode_local_failure_class="$opencode_attempt_local_class"
      fi
    fi
    fallback_detected_429=false
    if attempt_detects_capacity_429 "$fallback_stderr" "$attempt_exit"; then
      fallback_detected_429=true
    fi
    fallback_stdout_substantive=true
    if [[ "$family" == "gemini" ]] && ! is_substantive_raw_output "$fallback_stdout"; then
      fallback_stdout_substantive=false
    fi
    append_attempt "$attempt_n" fallback "$candidate_model" "$fallback_stderr" "$attempt_exit" "$attempt_started_at" "$attempt_ended_at" "$fallback_stdout_substantive" "$fallback_detected_429" "$fallback_stdout"
    # i205 R3 — EITHER local class suppresses wrapper fallback, PER ATTEMPT.
    # This runs BEFORE the acceptance test below: a fallback attempt whose raw
    # capture bound a local class (local-cli-error or sandbox-filesystem-denied)
    # is a LOCAL substrate fault, so it can never be accepted as a success — not
    # even when it exited 0 with verdict-shaped stdout — and no later fallback
    # attempt may run. The chain stops here with the bound class; the frozen
    # fallback-reason enum gains no new code (the tail below records the
    # attempts actually made).
    if [[ "$opencode_route" == "1" && -n "$opencode_local_failure_class" ]]; then
      echo "dispatch-family-review: fallback attempt $attempt_n bound local failure class '$opencode_local_failure_class'; suppressing the remaining fallback chain" >&2
      # Record the fallback attempts actually made, so the tail's
      # 429_exhausted_after_<n>_fallbacks reason matches the recorded attempts.
      num_fallbacks=$((attempt_n - 1))
      break
    fi
    fallback_recovered_internal_retry=false
    if [[ "$family" == "gemini" && $attempt_exit -eq 0 && "$fallback_detected_429" == true && "$fallback_stdout_substantive" == true ]]; then
      fallback_recovered_internal_retry=true
    fi
    if [[ $attempt_exit -eq 0 && "$fallback_stdout_substantive" == true && ( "$fallback_detected_429" != true || "$fallback_recovered_internal_retry" == true ) ]]; then
      # Success. Promote this attempt's raw files to canonical paths
      # so the downstream resolved_model extraction + result-file
      # writing uses the successful attempt's output.
      mv -f "$fallback_stdout" "$raw_stdout"
      mv -f "$fallback_stderr" "$raw_stderr"
      exit_code=0
      effective_model="$candidate_model"
      # pre_dispatch_model is used by the resolved_model extraction
      # block below; update it so extracted model reflects the
      # fallback that succeeded.
      pre_dispatch_model="$candidate_model"
      fallback_success=true
      wrapper_429_classification="recovered-by-wrapper-fallback"
      break
    fi
  done
  if [[ "$fallback_success" != true ]]; then
    exit_code=1
    fallback_reason="429_exhausted_after_${num_fallbacks}_fallbacks"
    wrapper_429_classification="failed-fallback-exhausted"
    echo "dispatch-family-review: fallback chain exhausted; last stderr tail:" >&2
    tail -c 400 "$raw_stderr" 2>/dev/null >&2 || true
    echo "" >&2
  fi
elif [[ "$primary_detected_429" == true && "$wrapper_429_classification" != "recovered-internal-retry" ]]; then
  if [[ "$gemini_via_agy_substrate" == "1" ]]; then
    # v1.10.0 Slice 2: AGY substrate refuses the M5 fallback chain
    # (see should_try_fallback above). When intent declared
    # fallback_models for an AGY dispatch, record an honest reason
    # rather than reusing 429_no_fallback_models (which would imply
    # the intent omitted fallback_models).
    fallback_reason="429_no_fallback_for_agy_substrate"
  else
    fallback_reason="429_no_fallback_models"
  fi
  if [[ "$wrapper_429_classification" == "failed-exit0-non-substantive" ]]; then
    exit_code=1
  fi
fi

ended_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---- R-9: post-dispatch resolved_model extraction -------------------
#
# Extract the actual model used by the CLI so `resolved_model` is
# observed, not claimed. For codex, the stderr banner contains a
# 'model: <name>' line. For gemini/claude, no reliable banner in
# headless mode; record 'cli-default-unknown' when unparsed.

resolved_model=""
case "$family" in
  codex|gpt)
    # Banner line: 'model: <name>' (literal, start-of-line).
    # gpt-family shares this extraction because it executes through the
    # codex CLI; codex's stderr banner emits the actual model used
    # regardless of which family invoked it. R-16 (#31 / CX-B3): `|| true`
    # keeps a no-match grep from tripping pipefail + set -e before the
    # `cli-default-unknown` fallback runs.
    if [[ -f "$raw_stderr" ]]; then
      resolved_model="$(grep -E '^model: ' "$raw_stderr" 2>/dev/null | head -1 | sed 's/^model: //' | tr -d '[:space:]' || true)"
    fi
    ;;
  gemini)
    if [[ "$gemini_via_agy_substrate" == "1" ]]; then
      # v1.10.0 Slice 2: AGY does not expose a model banner in --print
      # mode and does not accept -m / --model. Record cli-default-
      # unknown; the verifier rejects this under active model
      # restrictions per docs/specs/v1.10.0-agy-google-dispatch-spec.md
      # §7. The pre-invocation model-restriction preflight already
      # refuses active restrictions with --model auto.
      resolved_model="cli-default-unknown"
    else
      # Gemini's -p headless mode does not reliably banner the model in
      # stderr; best-effort scan. R-16 (#31 / CX-B3): same empty-stderr
      # guard as the codex branch — without `|| true`, a no-match pipeline
      # under pipefail aborts the wrapper before the documented fallback
      # at the `[[ -z "$resolved_model" ]]` block below can run. Gemini
      # peer dispatch reproduced this in v1.3.0 Phase 2 (raw review wrote
      # to stdout; stderr was 0 bytes; wrapper exited 1 with no result).
      if [[ -f "$raw_stderr" ]]; then
        resolved_model="$(grep -iE '^model:|using model[:[:space:]]' "$raw_stderr" 2>/dev/null | head -1 | sed -E 's/.*model[:[:space:]]+//i' | tr -d '[:space:]' || true)"
      fi
    fi
    ;;
  claude)
    # Claude Code CLI does not banner the model in -p mode; the pre-
    # dispatch alias ('opus' etc.) is the most reliable anchor.
    resolved_model="$pre_dispatch_model"
    ;;
  glm|qwen)
    # OpenCode advisory routes distinguish the logical model_id
    # (`model_id`/`resolved_model`) from the provider/model CLI selector
    # (`opencode_model_ref`) recorded separately below.
    resolved_model="$pre_dispatch_model"
    ;;
esac
if [[ -z "$resolved_model" ]]; then
  if [[ -n "$pre_dispatch_model" ]]; then
    resolved_model="$pre_dispatch_model"
  else
    resolved_model="cli-default-unknown"
  fi
fi

# ---- artifact handling ----------------------------------------------

# resolved_artifact was canonicalized + boundary-checked in the F19 pre-
# dispatch block above. It is guaranteed to live under
# $bundle/review-board/ (not _invalidated/); no further resolution needed.

artifact_status="completed"
problems=()
artifact_source="worker_file"
artifact_write_conflict=false
artifact_prewrite_sha256=""

# Issue #212: AGY's --print stream can multiplex planner narration and the
# terminal model response.  Keep the raw stream immutable, and recover only
# from a transcript-final sidecar whose home-state transcript reconstructs it
# exactly.  These stay empty for ordinary raw-stdout AGY dispatches.
agy_transcript_final_path=""
agy_transcript_final_sha256=""
agy_transcript_capture_log_sha256=""
agy_transcript_full_sha256=""
agy_transcript_conversation_sha256=""
agy_transcript_planner_response_count=""
agy_transcript_raw_reconstruction_sha256=""
agy_transcript_final_protocol=""
agy_transcript_final_phase=""
agy_transcript_binding_path=""
agy_transcript_binding_sha256=""
agy_transcript_binding_protocol=""

# F36 (v1.7.0, Issue #17): provenance fields for raw-transcript
# promotion + Gemini stderr-429 shape-gating. Empty by default; set
# only when the recovery paths fire.
gemini_429_caveat=""
raw_transcript_sha256=""
promoted_artifact_sha256=""
recovery_caveat=""
artifact_caveat_path="<expected-artifact>"

# F38 (Issue: OpenCode dogfood artifact path) — provenance for the
# OpenCode advisory written-file promotion path below. Empty unless the
# F38 recovery fires (an OpenCode advisory dispatch that wrote a verdict-
# shaped sibling file instead of the expected --artifact-path).
opencode_promoted_artifact_path=""
opencode_promoted_artifact_sha256=""

if [[ $exit_code -ne 0 ]]; then
  artifact_status="failed"
  problems+=("CLI exit_code=$exit_code")
fi

if [[ "$wrapper_429_classification" == "failed-exit0-non-substantive" ]]; then
  # Provisional failure: a verdict-shaped artifact (resolved below) may
  # reclassify this as a shape-gated stderr-throttle warning under F36.
  artifact_status="failed"
  problems+=("Gemini stderr matched 429 and stdout was not verdict-shaped despite exit_code=0")
fi

# AGY transcript-final recovery is deliberately narrow.  It is NOT a raw
# preamble-strip: the helper must bind a conversation ID from the wrapper log,
# reconstruct raw stdout from transcript_full planner responses exactly, and
# validate the final terminal MODEL response against F35 plus the intent.
# A missing/unsafe transcript simply falls through to the existing F35 failure.
#
# POST-BOARD CORRECTION (finding P1-B): the capture itself no longer happens
# HERE. It already ran in agy_probe_transcript_final(), BEFORE the fatal-stream
# scan, so the scan could not pre-empt an already-bindable terminal transcript.
# This block only CONSUMES that single capture — re-running it would collide
# with the sidecar the probe already created. The gate is therefore "the probe
# ran" rather than the post-scan `exit_code -eq 0`, which is exactly the
# suppression the review reproduced; the probe's own entry conditions still
# require the CLI's genuine exit 0, no 429, and a non-substantive raw stream.
if [[ "$agy_transcript_final_probe_ran" == "1" ]]; then
  if [[ "$agy_transcript_final_probe_ok" == "1" ]]; then
    _agy_final_diag="$agy_transcript_final_probe_diag"
    agy_transcript_final_path="$agy_transcript_final_path_rel"
    agy_transcript_final_sha256="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("sidecar_sha256", ""))')"
    agy_transcript_capture_log_sha256="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("agy_log_sha256", ""))')"
    agy_transcript_full_sha256="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("transcript_sha256", ""))')"
    agy_transcript_conversation_sha256="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("conversation_sha256", ""))')"
    agy_transcript_planner_response_count="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("planner_response_count", ""))')"
    agy_transcript_raw_reconstruction_sha256="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("raw_reconstruction_sha256", ""))')"
    agy_transcript_final_protocol="$(printf '%s' "$_agy_final_diag" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("protocol", ""))')"
    agy_transcript_final_phase="$intent_dispatch_phase"
    # Fixture-only race seam: production dispatches ignore this environment
    # variable.  It lets the deterministic substrate fixture replace the
    # wrapper-owned log after the secure capture and before the binding-time
    # hash comparison.  The capture now happens earlier (P1-B), but the binding
    # is still downstream of this hook, so the race it models is unchanged.
    if [[ "$test_mode" -eq 1 && -n "${LLM_DEV_TEST_AGY_AFTER_CAPTURE_HOOK:-}" ]]; then
      if ! "$LLM_DEV_TEST_AGY_AFTER_CAPTURE_HOOK" "$agy_dispatch_log_path_abs"; then
        artifact_status="failed"
        problems+=("AGY transcript-final test capture hook failed")
      fi
    fi
  else
    problems+=("AGY transcript-final recovery unavailable: ${agy_transcript_final_probe_reason:-capture-invalid}")
  fi
fi

if [[ "$family" == "gemini" && $exit_code -eq 0 \
   && -z "$agy_transcript_final_path" ]] && ! is_substantive_raw_output "$raw_stdout"; then
  artifact_status="failed"
  problems+=("Gemini stdout was not verdict-shaped — completed Gemini dispatches must stream the FULL artifact to stdout: YAML frontmatter + H1 title (not a bare H1 alone, not a summary) + '## Verdict' with a bare verdict word")
fi

if [[ "$family" == "gemini" && -f "$raw_stdout" ]]; then
  # Gemini's normal artifact source is raw stdout.  The sole exception is a
  # successful Issue #212 transcript-final sidecar; it is copied exactly (no
  # fence/preamble normalization) after its own F35 + intent validation.
  gemini_artifact_input="$raw_stdout"
  gemini_artifact_normalize="true"
  artifact_source="raw_stdout"
  if [[ -n "$agy_transcript_final_path" ]]; then
    gemini_artifact_input="$raw_abs_dir/${capture_id}.agy-final.md"
    gemini_artifact_normalize="false"
    artifact_source="agy_transcript_final"
  fi
  if [[ -d "$resolved_artifact" ]]; then
    artifact_status="failed"
    problems+=("expected artifact path is a directory, not a file: $resolved_artifact")
  else
    _gemini_materialize_args=(
      python3 "$bundle/scripts/_lib/agy_transcript.py" materialize
      --artifact-root "$rb_lexical_abs"
      --source "$gemini_artifact_input"
      --artifact "$resolved_artifact"
    )
    if [[ "$gemini_artifact_normalize" == "true" ]]; then
      _gemini_materialize_args+=(--normalize-gemini-fences)
    fi
    gemini_artifact_diag="$("${_gemini_materialize_args[@]}" 2>/dev/null || true)"
    gemini_artifact_materialized="$(printf '%s' "$gemini_artifact_diag" | python3 -c 'import json,sys; print("true" if json.load(sys.stdin).get("materialized") else "false")' 2>/dev/null || printf 'false')"
    gemini_artifact_error="$(printf '%s' "$gemini_artifact_diag" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read()).get("error", ""))')"
    if [[ "$gemini_artifact_materialized" != "true" || -n "$gemini_artifact_error" ]]; then
      artifact_status="failed"
      problems+=("Gemini wrapper refused artifact write: ${gemini_artifact_error:-materialize-invalid}")
    else
      artifact_write_conflict="$(printf '%s' "$gemini_artifact_diag" | python3 -c 'import sys,json; print(str(json.loads(sys.stdin.read())["artifact_write_conflict"]).lower())')"
      artifact_prewrite_sha256="$(printf '%s' "$gemini_artifact_diag" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["artifact_prewrite_sha256"])')"
    fi
  fi
fi

if [[ $exit_code -eq 0 && ! -f "$resolved_artifact" ]]; then
  # Codex/Claude are expected to have written artifact directly.
  # Absent → fail the dispatch (no fabrication).
  artifact_status="failed"
  problems+=("expected artifact not produced at: $resolved_artifact")
fi

# F7: stale-artifact detection for codex/claude. If the CLI exited 0 but
# did not actually write the expected artifact, and a stale file with that
# name already existed, the wrapper would silently hash the old content
# and record a "completed" dispatch. Compare artifact mtime against the
# dispatch start epoch — any mtime older than start means the CLI didn't
# touch it. Gemini is exempt: the wrapper writes gemini artifacts itself
# from stdout, so the mtime is always post-start by construction.
if [[ "$family" != "gemini" && $exit_code -eq 0 && -f "$resolved_artifact" ]]; then
  artifact_mtime="$(python3 -c 'import os,sys; print(int(os.path.getmtime(sys.argv[1])))' "$resolved_artifact")"
  if (( artifact_mtime < started_epoch )); then
    artifact_status="failed"
    problems+=("stale artifact: mtime ($artifact_mtime) predates dispatch start ($started_epoch) — CLI did not write expected_artifact")
  fi
fi

# F35 + F36 (v1.7.0, Issues #17, #18): post-write predicate gate, raw-
# transcript promotion, and stderr-429 caveat. Sequence matters:
#
# (a) Compute the predicate result for the artifact (if it exists).
# (b) Demote artifact_status from "completed" to "shape_invalid" when
#     the predicate rejects. This must happen BEFORE the promotion
#     branch so promotion treats shape_invalid as recoverable.
# (c) Attempt raw-transcript promotion when artifact is missing or
#     shape_invalid AND raw stdout is itself verdict-shaped. Records
#     artifact_source: raw_transcript_promoted plus provenance hashes
#     and a recovery_caveat naming the prior failure mode. Non-verdict
#     raw content fails closed (no fabrication).
# (d) Record stderr-throttle caveat (gemini_429_caveat) whenever a
#     429 marker was detected and the dispatch ultimately completed
#     with a verdict-shaped artifact. Captures both Gemini's internal
#     retry success and v1.7.0 shape-gated recovery.
artifact_shape="unknown"
artifact_shape_missing=""
if [[ -f "$resolved_artifact" ]]; then
  _artifact_shape_mode="as-is"
  [[ "$family" == "gemini" ]] && _artifact_shape_mode="require-h1"
  _artifact_shape_json="$(classify_verdict_shape_file "$resolved_artifact" "$_artifact_shape_mode")"
  artifact_shape="$(predicate_shape "$_artifact_shape_json")"
  artifact_shape_missing="$(predicate_missing "$_artifact_shape_json")"
fi

# (b) F35 demotion: artifact would otherwise be completed but is
#     shape-invalid. Mark as shape_invalid so the receipt-append gate
#     refuses to write a strict-P3 receipt AND so the promotion
#     branch below can attempt recovery.
if [[ "$artifact_status" == "completed" && "$artifact_shape" == "shape_invalid" ]]; then
  artifact_status="shape_invalid"
  problems+=("F35 shape gate: artifact at $resolved_artifact is shape_invalid (${artifact_shape_missing:-no diagnostic available})")
fi

# (c) Raw-transcript promotion. Triggers only when:
#       - exit_code==0 (CLI completed cleanly),
#       - family != gemini (Gemini's stdout IS the artifact source
#         already; the wrapper's earlier fence-strip path handled it),
#       - artifact is missing or shape_invalid,
#       - raw stdout is itself verdict-shaped.
#     Promotion atomic-writes raw → artifact path and records
#     provenance fields.
if [[ $exit_code -eq 0 \
   && "$family" != "gemini" \
   && "$artifact_status" != "completed" \
   && -f "$raw_stdout" ]]; then
  # OpenCode (e.g. 1.17.9 + GLM) streams a valid verdict to stdout wrapped
  # in a whole-artifact ```markdown fence. For the OpenCode advisory route,
  # also strip that fence (the existing strip-gemini-fence transform) before
  # classifying; other families keep the bounded-preamble-only behavior.
  _raw_modes="strip-preamble"
  [[ "$opencode_route" == "1" ]] && _raw_modes="strip-gemini-fence,strip-preamble"
  _raw_shape_json="$(classify_verdict_shape_file "$raw_stdout" "$_raw_modes")"
  _raw_shape="$(predicate_shape "$_raw_shape_json")"
  if [[ "$_raw_shape" == "verdict_shaped" ]]; then
    _raw_preamble_stripped="$(predicate_bool_field "$_raw_shape_json" preamble_stripped)"
    _raw_missing_summary=""
    case "$artifact_status" in
      shape_invalid)
        _raw_missing_summary="artifact was shape_invalid (${artifact_shape_missing:-no diagnostic})"
        ;;
      *)
        if [[ -f "$resolved_artifact" ]]; then
          _raw_missing_summary="artifact present but failed prior checks"
        else
          _raw_missing_summary="expected artifact not produced at ${artifact_caveat_path}"
        fi
        ;;
    esac
    mkdir -p "$(dirname "$resolved_artifact")"
    raw_transcript_sha256="$(file_hash "$raw_stdout")"
    # F22 / F23 alignment: remove any pre-existing symlink at the
    # artifact path before copy so we never write through a symlink.
    rm -f "$resolved_artifact"
    if [[ "$opencode_route" == "1" ]]; then
      # Write the EXACT bytes the gate just accepted: re-run the same
      # classifier+modes with an output path so the promoted artifact is the
      # fence/preamble-stripped verdict, not the fenced wrapper. No second
      # copy of the transform to drift from the classification above.
      classify_verdict_shape_file "$raw_stdout" "$_raw_modes" "$resolved_artifact" >/dev/null
      recovery_caveat="raw_transcript_promoted_after_fence_or_preamble: ${_raw_missing_summary}"
    elif [[ "$_raw_preamble_stripped" == "true" ]]; then
      write_promotable_raw_transcript "$raw_stdout" "$resolved_artifact"
      recovery_caveat="raw_transcript_promoted_after_bounded_preamble: ${_raw_missing_summary}"
    else
      cp "$raw_stdout" "$resolved_artifact"
      recovery_caveat="raw_transcript_promoted: ${_raw_missing_summary}"
    fi
    promoted_artifact_sha256="$(file_hash "$resolved_artifact")"
    artifact_source="raw_transcript_promoted"
    artifact_status="completed"
    # Clear prior problems related to the recovered artifact-miss /
    # shape-invalid state; preserve unrelated problems for diagnostic
    # surfaces (evidence-cap, frontmatter-execution_provider, etc.).
    filtered_problems=()
    for _p in "${problems[@]}"; do
      case "$_p" in
        "expected artifact not produced"*)            continue ;;
        "F35 shape gate:"*)                            continue ;;
      esac
      filtered_problems+=("$_p")
    done
    problems=("${filtered_problems[@]+"${filtered_problems[@]}"}")
    # Re-classify shape for downstream consumers (pre-receipt gate).
    artifact_shape="verdict_shaped"
    artifact_shape_missing=""
  fi
fi

# F38 (OpenCode dogfood artifact path): OpenCode advisory written-FILE
# promotion. OpenCode is an agentic CLI; on the advisory route it often
# writes its verdict to a SIBLING file under the adopter root
# (e.g. "<dispatch-id>.review.md") and streams only write-chatter
# ("Created `…`", "Wrote file successfully") to stdout, leaving the
# expected --artifact-path empty. F36 above cannot recover this because
# raw stdout is not itself verdict-shaped; F38 is the sibling-FILE
# analogue of F36's raw-STDOUT promotion.
#
# Precedence: F36 runs first. If stdout was verdict-shaped, F36 already
# set artifact_status=completed and this block is skipped — so a worker
# that BOTH streams a verdict AND writes a sibling promotes the stdout
# (deterministic). F38 fires only for the genuine sibling-file case.
#
# Scope: gated on opencode_advisory_route==1 (glm AND qwen advisory
# routes). The safety perimeter is the validation below — verdict-shape,
# adopter-root containment, no-symlink (no-follow walk), frontmatter↔
# intent parity, and secret redaction — identical for both families.
# The route stays self-asserted-router and is never strict-P3 eligible
# (the --append-receipt gate refuses opencode_advisory_route below).
# A detected-but-unrecovered 429 (failed-exit0-non-substantive) is
# excluded so the throttle still fails closed via the failure-class
# block (-> rate-limit-429), never as a silent promotion.
if [[ $exit_code -eq 0 \
   && "$opencode_route" == "1" \
   && "$artifact_status" != "completed" \
   && "$wrapper_429_classification" != "failed-exit0-non-substantive" ]]; then
  _f38_result="$(python3 - \
    "$bundle" "$repo_root" "$dispatch_id" "$family" "$lens" \
    "$raw_stdout" "$raw_stderr" "$resolved_artifact" "$started_epoch" \
    "$manifest_file" <<'PY'
import hashlib
import json
import os
import re
import sys
from pathlib import Path

bundle, repo_root, dispatch_id, family, role, raw_stdout, raw_stderr, dest, started_epoch, manifest_path = sys.argv[1:11]
started_epoch = int(started_epoch)


def discover_and_promote():
    sys.path.insert(0, str(Path(bundle) / "scripts" / "_lib"))
    from verdict_shape import classify_verdict_shape, strip_bounded_leading_preamble
    from route_redaction import (
        allowed_high_entropy_tokens_from_manifest,
        scan_text_for_secrets,
    )
    from adopter_root import assert_path_contained, ContainmentError
    try:
        import yaml
    except ImportError:
        yaml = None

    repo_abs = os.path.abspath(repo_root)
    bt = chr(96)
    allowed_high_entropy_tokens = frozenset()
    if manifest_path and yaml is not None:
        try:
            manifest_doc = yaml.safe_load(Path(manifest_path).read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            manifest_doc = {}
        allowed_high_entropy_tokens = allowed_high_entropy_tokens_from_manifest(manifest_doc)

    def read(path):
        try:
            return Path(path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    # 1. Deterministic candidate discovery (NO recursive scan):
    #    (a) explicit OpenCode write-messages on stdout/stderr, then
    #    (b) a tiny bounded fallback set anchored at the adopter root
    #        (OpenCode runs with cd "$repo_root" / --dir "$repo_root").
    streams = read(raw_stdout) + "\n" + read(raw_stderr)
    candidates = []
    seen = set()

    def add(p):
        p = (p or "").strip().strip('"').strip("'")
        if p and p not in seen:
            seen.add(p)
            candidates.append(p)

    # Backtick-quoted path after a write verb: Created `foo.md`, Wrote `foo.md`.
    for m in re.finditer(
        r"(?:Created|Wrote|Write|Writing|Saved|Updated|Added)\s+" + bt + r"([^" + bt + r"]+)" + bt,
        streams,
    ):
        add(m.group(1))
    # Bare path after a write verb, restricted to *.md to avoid grabbing prose.
    for m in re.finditer(
        r"(?:Created|Wrote|Write|Writing|Saved|Updated|Added)\s+(\S+\.md)\b",
        streams,
    ):
        add(m.group(1))
    # Bounded fallback set: anchored at OpenCode's cwd (the adopter root)
    # AND at the expected artifact's own directory — OpenCode is frequently
    # told the artifact path in the prompt body and writes a sibling next to
    # it. Both anchors stay under the adopter root; no recursive scan.
    dest_dir = os.path.dirname(os.path.abspath(dest))
    for _base in (repo_abs, dest_dir):
        add(os.path.join(_base, "{}.review.md".format(dispatch_id)))
        add(os.path.join(_base, "{}.md".format(dispatch_id)))

    def symlink_in_path(path_abs):
        # No-follow walk from the adopter root to the leaf: refuse if ANY
        # component (including the leaf) is a symlink, even one that stays
        # in-root. F22/F25 parity for an attacker-influenceable path.
        try:
            rel = os.path.relpath(path_abs, repo_abs)
        except ValueError:
            return True
        cur = repo_abs
        for part in rel.split(os.sep):
            cur = os.path.join(cur, part)
            if os.path.islink(cur):
                return True
        return False

    # Destination-side TOCTOU guard. The agentic OpenCode CLI ran with
    # adopter-root write access AFTER the dispatch-start F19/F26 validation
    # of the expected artifact path, so it could have planted a symlink at
    # a PARENT component of the destination. Re-walk the destination's
    # components now (no-follow) so the copy below never writes — and
    # os.remove never deletes — THROUGH a symlink out of the adopter root.
    dest_abs = os.path.abspath(dest)
    if symlink_in_path(dest_abs):
        return {"promote": False, "skips": ["destination path traverses a symlink"]}

    skips = []
    for cand in candidates:
        cand_abs = cand if os.path.isabs(cand) else os.path.join(repo_abs, cand)
        cand_abs = os.path.abspath(cand_abs)  # lexical .. normalization, no symlink follow
        # Lexical containment first (catches traversal / absolute escapes).
        try:
            if os.path.commonpath([repo_abs, cand_abs]) != repo_abs:
                skips.append("{}: outside adopter root".format(cand))
                continue
        except ValueError:
            skips.append("{}: uncomparable path".format(cand))
            continue
        # Realpath containment + framework-submodule rejection (defense in
        # depth). ValueError covers pathological inputs (e.g. embedded NUL)
        # that resolve()/commonpath reject — skip the candidate, don't abort.
        try:
            assert_path_contained(cand_abs, repo_abs, bundle, command_or_field="F38 candidate")
        except (ContainmentError, ValueError):
            skips.append("{}: containment failed".format(cand))
            continue
        if symlink_in_path(cand_abs):
            skips.append("{}: symlink in path".format(cand))
            continue
        if not os.path.isfile(cand_abs):
            continue
        # Freshness: the candidate must have been written DURING this
        # dispatch (mtime >= dispatch start). A stale/leftover sibling from
        # a prior run reusing this dispatch-id — or any pre-existing verdict
        # file the worker did not produce this run — is not promotable.
        # Mirrors the F7 stale-artifact mtime gate (int-second comparison).
        try:
            if int(os.path.getmtime(cand_abs)) < started_epoch:
                skips.append("{}: stale (mtime predates dispatch start)".format(cand))
                continue
        except OSError:
            continue
        raw_text = read(cand_abs)
        text, _meta = strip_bounded_leading_preamble(raw_text)
        shape = classify_verdict_shape(text)
        if shape["shape"] != "verdict_shaped":
            skips.append("{}: not verdict-shaped ({})".format(cand, shape.get("reason")))
            continue
        fm = shape.get("frontmatter") or {}
        if str(fm.get("family") or "") != family:
            skips.append("{}: frontmatter family != intent".format(cand))
            continue
        if str(fm.get("role") or "") != role:
            skips.append("{}: frontmatter role != intent".format(cand))
            continue
        if scan_text_for_secrets(
            text,
            "{} opencode-candidate".format(dispatch_id),
            allowed_high_entropy_tokens=allowed_high_entropy_tokens,
        ):
            skips.append("{}: redaction violation".format(cand))
            continue
        # Promote: write the EXACT validated bytes to the destination so the
        # promoted bytes equal the validated bytes (no TOCTOU re-read). The
        # original sibling file is preserved as debugging evidence (copy).
        promoted = text.encode("utf-8")
        if os.path.islink(dest) or os.path.exists(dest):
            os.remove(dest)  # never write through a destination symlink (F22 parity)
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        Path(dest).write_bytes(promoted)
        digest = "sha256:" + hashlib.sha256(promoted).hexdigest()
        rel = os.path.relpath(cand_abs, repo_abs)
        return {"promote": True, "candidate_rel": rel, "sha256": digest}

    return {"promote": False, "skips": skips}


try:
    print(json.dumps(discover_and_promote()))
except Exception as _exc:  # noqa: BLE001 — fail closed, never crash the wrapper
    # The wrapper runs under `set -euo pipefail`; an unhandled error here
    # must NOT abort the dispatch. Emit a no-promotion verdict so the
    # dispatch falls through to the existing malformed-output classifier.
    print(json.dumps({"promote": False, "error": type(_exc).__name__}))
PY
)"
  if [[ "$(printf '%s' "$_f38_result" | python3 -c 'import sys,json; print("yes" if json.loads(sys.stdin.read()).get("promote") else "no")')" == "yes" ]]; then
    opencode_promoted_artifact_path="$(printf '%s' "$_f38_result" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["candidate_rel"])')"
    opencode_promoted_artifact_sha256="$(printf '%s' "$_f38_result" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["sha256"])')"
    artifact_source="opencode_written_file_promoted"
    artifact_status="completed"
    artifact_shape="verdict_shaped"
    artifact_shape_missing=""
    # The promoted source path lives in opencode_promoted_artifact_path;
    # keep the caveat path-free so the result-row redaction scan never
    # mistakes a long repo path for a high-entropy secret token.
    recovery_caveat="opencode_written_file_promoted"
    # Clear the artifact-miss / F35 shape-gate problems now satisfied by
    # the promoted sibling file; preserve unrelated diagnostics (mirrors
    # F36's filtered_problems loop).
    filtered_problems=()
    for _p in "${problems[@]}"; do
      case "$_p" in
        "expected artifact not produced"*) continue ;;
        "F35 shape gate:"*)                continue ;;
      esac
      filtered_problems+=("$_p")
    done
    problems=("${filtered_problems[@]+"${filtered_problems[@]}"}")
  fi
fi

# (d) Stderr-throttle caveat. Whenever a 429 was detected on the
#     primary attempt AND the dispatch ultimately completed with a
#     verdict-shaped artifact, record gemini_429_caveat so the
#     receipt/result acknowledge the recoverable throttle. This is
#     family-agnostic in code (the schema-level field name preserves
#     the Gemini-historic naming because that's where 429 stderr is
#     most common); a future v1.8 may generalize the field name.
if [[ "$primary_detected_429" == true \
   && "$artifact_status" == "completed" \
   && "$artifact_shape" == "verdict_shaped" \
   && -z "$gemini_429_caveat" ]]; then
  gemini_429_caveat="stderr_throttle_warning"
fi

# ---- hashing --------------------------------------------------------
# file_hash() is defined above (near the M5 fallback helpers) so the
# F36 raw-transcript-promotion path can call it before reaching this
# point in the script.

raw_output_hash="$(file_hash "$raw_stdout")"
stderr_hash="$(file_hash "$raw_stderr")"
agy_dispatch_log_hash=""
if [[ "$gemini_via_agy_substrate" == "1" && -n "$agy_dispatch_log_path_abs" ]]; then
  agy_dispatch_log_hash="$(file_hash "$agy_dispatch_log_path_abs")"
fi
artifact_sha256="$(file_hash "$resolved_artifact")"
prompt_sha256_post_dispatch="$(file_hash "$canonical_prompt_abs")"
prompt_sha256="$prompt_sha256_pre_dispatch"
intent_sha256_post_dispatch="$(file_hash "$intent_file")"

# AGY's @file delivery binds the provider invocation to the canonical prompt
# sidecar.  A changed or removed sidecar means we cannot prove the model saw
# the bytes in prompt_sha256, even when the verdict itself is well-shaped.
# This late check deliberately follows artifact recovery so no F36/F38 path
# can re-promote the failed dispatch.  The receipt append gate sees the failed
# status and withholds the lifecycle receipt.
if [[ "$gemini_via_agy_substrate" == "1" \
   && "$prompt_sha256_post_dispatch" != "$prompt_sha256_pre_dispatch" ]]; then
  artifact_status="failed"
  problems+=("canonical prompt changed during AGY dispatch")
fi

# The only new recovery source needs a stable, independently authored phase
# authority. The intent snapshot is deliberately scoped to transcript-final
# recovery, so historical and ordinary raw-stdout AGY behavior is untouched.
if [[ -n "$agy_transcript_final_path" \
   && "$intent_sha256_post_dispatch" != "$intent_sha256_pre_dispatch" ]]; then
  artifact_status="failed"
  problems+=("dispatch intent changed during AGY transcript-final recovery")
fi

# `capture` reads the wrapper log through a descriptor-relative no-follow
# path.  Bind only if the pathname we are about to record still has those
# exact bytes.  A replacement after capture (including a same-name regular
# file) must withhold the portable binding and any lifecycle receipt.
if [[ -n "$agy_transcript_final_path" \
   && "$agy_dispatch_log_hash" != "$agy_transcript_capture_log_sha256" ]]; then
  artifact_status="failed"
  problems+=("AGY transcript-final dispatch log changed after secure capture")
fi

# Issue #212 P1: commit a compact, capture-local binding for the AGY log,
# transcript-final sidecar, raw stream, and intent-owned phase. The raw AGY
# log is already captured under .raw; this JSON contains only stable paths and
# hashes (never its potentially sensitive contents). The helper writes it by
# descriptor-relative no-follow path so CI can replay the portable evidence
# chain without HOME state.
if [[ -n "$agy_transcript_final_path" \
   && "$prompt_sha256_post_dispatch" == "$prompt_sha256_pre_dispatch" \
  && "$intent_sha256_post_dispatch" == "$intent_sha256_pre_dispatch" \
  && "$agy_dispatch_log_hash" == "$agy_transcript_capture_log_sha256" ]]; then
  _agy_binding_diag="$(python3 - \
    "$repo_root" \
    "$capture_id" "$dispatch_id" "$intent_file" "$intent_sha256_pre_dispatch" \
    "$intent_dispatch_phase" "$receipt_phase" "$canonical_family" "$lens" \
    "$intent_deliverable_id" "$prompt_path_rel" "$prompt_sha256" \
    "$agy_dispatch_log_path_rel" "$agy_dispatch_log_hash" "$agy_transcript_capture_log_sha256" \
    "$raw_output_path_rel" "$raw_output_hash" \
    "$agy_transcript_final_path" "$agy_transcript_final_sha256" \
    "$agy_transcript_full_sha256" "$agy_transcript_conversation_sha256" \
    "$agy_transcript_planner_response_count" "$agy_transcript_raw_reconstruction_sha256" \
    "$agy_transcript_final_protocol" <<'PY'
import hashlib
import json
import re
import sys
from pathlib import Path

(
    repo_root_s,
    capture_id,
    dispatch_id,
    intent_path_s,
    intent_sha256,
    intent_phase,
    receipt_phase,
    family,
    role,
    deliverable_id,
    prompt_path,
    prompt_sha256,
    agy_log_path,
    agy_log_sha256,
    capture_log_sha256,
    raw_output_path,
    raw_output_sha256,
    terminal_sidecar_path,
    terminal_sidecar_sha256,
    transcript_full_sha256,
    conversation_sha256,
    planner_response_count_s,
    raw_reconstruction_sha256,
    terminal_protocol,
) = sys.argv[1:]

HASH_RE = re.compile(r"^sha256:[a-f0-9]{64}$")
PROTOCOL = "agy-transcript-binding-v1"
TERMINAL_PROTOCOL = "agy-transcript-final-v1"


def fail(reason):
    # Keep diagnostics path-free: the result/sidecar holds the portable path,
    # while a dispatcher error must not leak an arbitrary host path.
    print("ERR:" + reason)
    raise SystemExit(0)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


if not all((capture_id, dispatch_id, intent_phase, family, role, deliverable_id,
            prompt_path, agy_log_path, raw_output_path, terminal_sidecar_path)):
    fail("binding-required-field-missing")
if receipt_phase and receipt_phase != intent_phase:
    fail("binding-receipt-phase-mismatch")
if terminal_protocol != TERMINAL_PROTOCOL:
    fail("binding-terminal-protocol-invalid")
if not planner_response_count_s.isdigit() or int(planner_response_count_s) < 1:
    fail("binding-planner-count-invalid")
for value in (
    intent_sha256,
    prompt_sha256,
    agy_log_sha256,
    capture_log_sha256,
    raw_output_sha256,
    terminal_sidecar_sha256,
    transcript_full_sha256,
    conversation_sha256,
    raw_reconstruction_sha256,
):
    if not HASH_RE.fullmatch(value):
        fail("binding-hash-invalid")
if agy_log_sha256 != capture_log_sha256:
    fail("binding-agy-log-hash-changed")

repo_root = Path(repo_root_s)
try:
    intent_path = Path(intent_path_s)
    intent_real = intent_path.resolve(strict=True)
    repo_real = repo_root.resolve(strict=True)
    intent_rel = intent_real.relative_to(repo_real).as_posix()
except (OSError, RuntimeError, ValueError):
    fail("binding-intent-path-unsafe")
try:
    if sha256_file(intent_real) != intent_sha256:
        fail("binding-intent-hash-changed")
except OSError:
    fail("binding-intent-unreadable")

payload = {
    "schema_version": 1,
    "protocol": PROTOCOL,
    "capture_source": "wrapper-owned-agy-log-v1",
    "capture_id": capture_id,
    "dispatch_id": dispatch_id,
    "intent_path": intent_rel,
    "intent_sha256": intent_sha256,
    "intent_phase": intent_phase,
    "receipt_phase": receipt_phase or None,
    "family": family,
    "role": role,
    "deliverable_id": deliverable_id,
    "prompt_path": prompt_path,
    "prompt_sha256": prompt_sha256,
    "agy_log_path": agy_log_path,
    "agy_log_sha256": agy_log_sha256,
    "capture_log_sha256": capture_log_sha256,
    "conversation_sha256": conversation_sha256,
    "raw_output_path": raw_output_path,
    "raw_output_sha256": raw_output_sha256,
    "terminal_sidecar_path": terminal_sidecar_path,
    "terminal_sidecar_sha256": terminal_sidecar_sha256,
    "terminal_protocol": terminal_protocol,
    "transcript_full_sha256": transcript_full_sha256,
    "planner_response_count": int(planner_response_count_s),
    "raw_reconstruction_sha256": raw_reconstruction_sha256,
}
# The fd-safe helper receives these canonical bytes and owns the only
# mutation at the binding destination.
print("OK:" + json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
PY
)"
  case "$_agy_binding_diag" in
    OK:*)
      _agy_binding_write="$(python3 "$bundle/scripts/_lib/agy_transcript.py" binding \
        --artifact-root "$rb_lexical_abs" \
        --evidence-dir "$raw_abs_dir" \
        --agy-log "$agy_dispatch_log_path_abs" \
        --binding "$raw_abs_dir/${capture_id}.agy-binding.json" \
        --payload-json "${_agy_binding_diag#OK:}" 2>/dev/null || true)"
      _agy_binding_written="$(printf '%s' "${_agy_binding_write}" | python3 -c 'import json,sys; print("true" if json.load(sys.stdin).get("bound") else "false")' 2>/dev/null || printf 'false')"
      if [[ "${_agy_binding_written}" == "true" ]]; then
        agy_transcript_binding_path="$agy_transcript_binding_path_rel"
        agy_transcript_binding_sha256="$(printf '%s' "${_agy_binding_write}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("binding_sha256", ""))')"
        agy_transcript_binding_protocol="$(printf '%s' "${_agy_binding_write}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("protocol", ""))')"
      else
        _agy_binding_reason="$(printf '%s' "${_agy_binding_write}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("error", "binding-invalid"))' 2>/dev/null || printf 'binding-invalid')"
        artifact_status="failed"
        problems+=("AGY transcript-final portable binding unavailable: $_agy_binding_reason")
      fi
      ;;
    *)
      artifact_status="failed"
      problems+=("AGY transcript-final portable binding unavailable: ${_agy_binding_diag#ERR:}")
      ;;
  esac
fi

# ---- evidence-cap post-scan -----------------------------------------

evidence_labels_used_json="[]"
evidence_cap_violations=0
frontmatter_error=""

if [[ -f "$resolved_artifact" && "$artifact_status" == "completed" ]]; then
  scan_out="$(python3 - "$resolved_artifact" "$intent_cap" <<'PY'
import sys, yaml, json, re, unicodedata
path, cap = sys.argv[1:3]
cap_rank = {"direct-run": 2, "orchestrator-preflight": 1, "static-inspection": 0}
with open(path) as f:
    text = f.read()
frontmatter_text = text.lstrip()
fm = {}
frontmatter_errors = []
if frontmatter_text.startswith("---"):
    end = frontmatter_text.find("\n---", 3)
    if end <= 0:
        frontmatter_errors.append("unterminated verdict frontmatter")
    else:
        try:
            parsed = yaml.safe_load(frontmatter_text[3:end])
        except yaml.YAMLError as e:
            frontmatter_errors.append(f"malformed verdict frontmatter: {e}")
        else:
            if parsed is None:
                fm = {}
            elif not isinstance(parsed, dict):
                frontmatter_errors.append(
                    f"verdict frontmatter must be a mapping, got {type(parsed).__name__}"
                )
            else:
                fm = parsed
labels = set(fm.get("evidence_labels_used") or [])
# F24: mirror the verifier F21 label scan — no "evidence" keyword
# gate, word-boundary match against alphanumeric/hyphen neighbors so
# `some-direct-run-foo` does not false-match `direct-run`. Body-stance
# is uniform with the verifier: labels appear only in
# evidence_labels_used frontmatter; any in-body mention counts against
# the cap. Without this parity, the wrapper would write
# status: completed + evidence_cap_violations: 0 for a verdict that
# body-labels over the cap, and only the later verifier would catch it.
# R-17 (#32 / Gemini ADV-06): strip fenced code blocks and inline
# code spans before the scan so meta-discussion of label classes
# (e.g., adversarial lenses that quote the F21/F24 regex or name the
# labels they are auditing) does not false-positive. Standard Markdown
# fences + inline code only; unfenced prose mentions still count
# against the cap (authors use code spans for label literals per
# convention). Backtick character built via chr(96) to avoid bash
# consuming it during the enclosing command-substitution parse.
# R-24 (#43 / Gemini ADV-02): NFKC normalize + strip zero-width /
# invisible chars BEFORE the backtick-strip and label regex so a
# label like direct[U+200B]run cannot slip past the regex
# alphanumeric/hyphen boundary. Parity with verify-family-dispatch
# F21 scan so wrapper-rejects == verifier-rejects holds. No literal
# apostrophe in this comment -- odd-count of single-quote chars
# inside a <<PY heredoc that sits inside $(...) breaks bash parse
# of the enclosing command substitution (same class as R-17
# backtick followup, different token).
INVISIBLE_CODEPOINTS = {
    0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF,
    0x00A0,
    0x2028, 0x2029,
}
def _normalize_for_scan(s):
    s = unicodedata.normalize("NFKC", s)
    return "".join(ch for ch in s if ord(ch) not in INVISIBLE_CODEPOINTS)
_bt = chr(96)
scan_text = _normalize_for_scan(text)
scan_text = re.sub(_bt * 3 + r"[\s\S]*?" + _bt * 3, "", scan_text)
scan_text = re.sub(r"~~~[\s\S]*?~~~", "", scan_text)
scan_text = re.sub(_bt + r"[^" + _bt + r"\n]*" + _bt, "", scan_text)
for line in scan_text.splitlines():
    low = line.lower()
    for label in ("direct-run", "orchestrator-preflight", "static-inspection"):
        if re.search(rf"(^|[^a-z0-9-]){re.escape(label)}([^a-z0-9-]|$)", low):
            labels.add(label)
violations = 0
if cap and cap in cap_rank:
    cap_r = cap_rank[cap]
    for l in labels:
        if cap_rank.get(l, -1) > cap_r:
            violations += 1
print(json.dumps({
    "labels": sorted(labels),
    "violations": violations,
    "frontmatter_errors": frontmatter_errors,
}))
PY
)"
  evidence_labels_used_json="$(printf '%s' "$scan_out" | python3 -c 'import sys,json; print(json.dumps(json.loads(sys.stdin.read())["labels"]))')"
  evidence_cap_violations="$(printf '%s' "$scan_out" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["violations"])')"
  frontmatter_error="$(printf '%s' "$scan_out" | python3 -c 'import sys,json; print("; ".join(json.loads(sys.stdin.read()).get("frontmatter_errors") or []))')"
fi

if [[ -n "$frontmatter_error" ]]; then
  artifact_status="failed"
  problems+=("$frontmatter_error")
fi

if [[ "$evidence_cap_violations" -gt 0 ]]; then
  artifact_status="failed"
  problems+=("evidence_cap_violations=$evidence_cap_violations (cap=$intent_cap)")
fi

route_attestation_evidence_json=""
if [[ "$opencode_attested_route" == "1" \
   && "$artifact_status" == "completed" \
   && "$exit_code" -eq 0 ]]; then
  route_attestation_evidence_json="$(python3 - \
    "$result_file" "$repo_root" "$capture_id" \
    "$route_attestation_profile_id" "$family" "$model" \
    "${artifact_source:-worker_file}" "$ended_at" \
    "$prompt_sha256" "$artifact_sha256" <<'PY'
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

(
    result_file,
    repo_root,
    capture_id,
    profile_id,
    family,
    model_id,
    artifact_source,
    captured_at,
    prompt_sha256,
    artifact_sha256,
) = sys.argv[1:11]

safe_id = re.sub(r"[^A-Za-z0-9._-]", "-", capture_id)
root = Path(repo_root).resolve()
sidecar_dir = Path(result_file).resolve().parent / ".route-attestation"
sidecar_path = sidecar_dir / f"{safe_id}.live-probe.yaml"
try:
    sidecar_path.resolve().relative_to(root)
except ValueError:
    print("ERR:route attestation sidecar would escape adopter root", end="")
    sys.exit(0)

for parent in [sidecar_dir] + list(sidecar_dir.parents):
    try:
        parent.resolve().relative_to(root)
    except ValueError:
        break
    if parent.is_symlink():
        print(f"ERR:route attestation sidecar path traverses symlink: {parent}", end="")
        sys.exit(0)
    if parent == root:
        break

sidecar_dir.mkdir(parents=True, exist_ok=True)
if sidecar_dir.is_symlink() or sidecar_path.is_symlink():
    print("ERR:route attestation sidecar destination is a symlink", end="")
    sys.exit(0)

payload = {
    "schema_version": 1,
    "producer": "dispatch-family-review.sh",
    "status": "passed",
    "profile_id": profile_id,
    "family": family,
    "model_id": model_id,
    "artifact_source": artifact_source or "worker_file",
    "captured_at": captured_at,
    "prompt_sha256": prompt_sha256,
    "artifact_sha256": artifact_sha256,
}
tmp = sidecar_path.with_suffix(sidecar_path.suffix + ".tmp")
try:
    tmp.unlink()
except FileNotFoundError:
    pass
tmp.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
os.replace(tmp, sidecar_path)

h = hashlib.sha256()
with sidecar_path.open("rb") as handle:
    for chunk in iter(lambda: handle.read(65536), b""):
        h.update(chunk)
rel_path = sidecar_path.resolve().relative_to(root).as_posix()
print(json.dumps({
    "live_probe": {
        **payload,
        "evidence_artifact_path": rel_path,
        "evidence_artifact_sha256": "sha256:" + h.hexdigest(),
    }
}, sort_keys=True), end="")
PY
)"
  if [[ "$route_attestation_evidence_json" == ERR:* ]]; then
    echo "dispatch-family-review: refusing — ${route_attestation_evidence_json#ERR:}" >&2
    exit 1
  fi
fi

# ---- v1.10.0 Slice 2 post-dispatch fields ---------------------------
#
# Compute three result-entry fields used by the AGY substrate path and
# by the verifier's narrow `is_gemini_via_agy_substrate` predicate:
#
#  - raw_stdout_normalized_path (DC-19): when F35/F36 single-outer-
#    Markdown-fence normalization changes content, record the path
#    holding the normalized bytes. Receipts retain both this AND
#    raw_stdout_path; the verdict-shape gate reads the normalized
#    path when present, else the raw path. Byte-for-byte equality
#    between AGY raw stdout and Gemini raw stdout is NOT required.
#  - credential_class: AGY substrate observable credential class
#    (`consumer`|`enterprise`|`unknown`). Recorded only for AGY
#    dispatches; non-AGY dispatches leave the field absent (legacy
#    receipt shape preserved). Probe never stores tokens, account ids,
#    or refresh tokens — only the non-secret class label.
#  - intent_model_restrictions: snapshot of the merged intent policy
#    for the selected (family, execution_cli). Always populated; the
#    `active` flag carries the policy-active state. Verifier uses this
#    snapshot to enforce cli-default-unknown / credential_class:unknown
#    rejection under active restrictions instead of relying on an
#    implicit / side-channel read.

raw_stdout_normalized_path=""
raw_stdout_normalized_sha256=""
if [[ -f "$raw_stdout" ]]; then
  _normalized_candidate="${raw_stdout%.txt}.normalized.txt"
  _normalization_diag="$(python3 - "$raw_stdout" "$_normalized_candidate" <<'PY'
import hashlib
import json
import re
import sys
raw_path, out_path = sys.argv[1:3]
with open(raw_path, encoding="utf-8", errors="replace") as f:
    raw_text = f.read()
bt = chr(96)
normalized = re.sub(r"^\s*" + bt * 3 + r"[a-zA-Z0-9_+-]*\s*\n", "", raw_text, count=1)
normalized = re.sub(r"\n\s*" + bt * 3 + r"\s*$", "\n", normalized)
changed = normalized != raw_text
result = {"changed": changed, "sha256": ""}
if changed:
    data = normalized.encode("utf-8")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(normalized)
    result["sha256"] = "sha256:" + hashlib.sha256(data).hexdigest()
print(json.dumps(result))
PY
)"
  _normalization_changed="$(printf '%s' "$_normalization_diag" | python3 -c 'import sys,json; print(str(json.loads(sys.stdin.read())["changed"]).lower())')"
  if [[ "$_normalization_changed" == "true" ]]; then
    raw_stdout_normalized_path="$(python3 - "$_normalized_candidate" "$repo_root" <<'PY'
import os, sys
p, root = sys.argv[1], sys.argv[2]
print(os.path.relpath(os.path.abspath(p), os.path.abspath(root)))
PY
)"
    raw_stdout_normalized_sha256="$(printf '%s' "$_normalization_diag" | python3 -c 'import sys,json; print(json.loads(sys.stdin.read())["sha256"])')"
  fi
fi

# AGY credential-class probe. Reuses the advertised auth-status preflight
# output when it exists; no standalone auth-status command is invoked
# here. The wrapper records consumer / enterprise / unknown without
# storing secrets, account identifiers, or token material. Non-AGY
# dispatches leave credential_class empty (treated as absent by the
# result Python).
credential_class=""
if [[ "$gemini_via_agy_substrate" == "1" ]]; then
  credential_class="unknown"
  if [[ "${agy_auth_state:-}" == "OBSERVABLE" && -f "${_agy_auth_stdout:-}" ]]; then
    agy_auth_out="$(cat "$_agy_auth_stdout" "$_agy_auth_stderr" 2>/dev/null || true)"
    case "$(printf '%s' "$agy_auth_out" | tr '[:upper:]' '[:lower:]')" in
      *enterprise*) credential_class="enterprise" ;;
      *consumer*|*personal*|*google[[:space:]-]account*) credential_class="consumer" ;;
    esac
  fi
fi

# Snapshot the merged intent model-restriction policy for the
# selected (family, execution_cli). The same Python policy used by
# the pre-dispatch check at line ~1556 — re-evaluated here so the
# result records the exact normalized policy that gated invocation.
intent_restrictions_json="$(python3 - "$intent_file" "$dispatch_id" "$canonical_family" "$expected_cli" <<'PY'
import json
import sys

intent_path, did, family, execution_cli = sys.argv[1:5]


def norm_model(value):
    return str(value or "").strip().lower()


def merge_for_snapshot(intent, dispatch, family):
    denied = set()
    allowed_sets = []
    allowed_keys = {"denied_models", "allowed_models"}

    def read_policy(raw):
        if raw in (None, "") or not isinstance(raw, dict):
            return
        for k in list(raw.keys()):
            if k not in allowed_keys:
                continue
        for item in raw.get("denied_models") or []:
            if isinstance(item, str) and item.strip():
                denied.add(norm_model(item))
        allowed_raw = raw.get("allowed_models") or []
        if isinstance(allowed_raw, list) and allowed_raw:
            allowed = set()
            for item in allowed_raw:
                if isinstance(item, str) and item.strip():
                    allowed.add(norm_model(item))
            if allowed:
                allowed_sets.append(allowed)

    top = intent.get("model_restrictions") or {}
    if isinstance(top, dict):
        family_key = norm_model(family)
        provider_key = family_key.split("-", 1)[0]
        seen = set()
        for key in (family_key, provider_key):
            for raw_key, raw_policy in top.items():
                if norm_model(raw_key) == key and key not in seen:
                    seen.add(key)
                    read_policy(raw_policy)
    if isinstance(dispatch, dict):
        read_policy(dispatch.get("model_restrictions"))
    return denied, allowed_sets


import yaml

try:
    with open(intent_path) as f:
        intent = yaml.safe_load(f) or {}
except OSError:
    intent = {}
dispatch = {}
for d in intent.get("dispatches") or []:
    if isinstance(d, dict) and d.get("dispatch_id") == did:
        dispatch = d
        break
denied, allowed_sets = merge_for_snapshot(intent, dispatch, family)
allowed_intersection = sorted(
    sorted(set.intersection(*allowed_sets)) if allowed_sets else []
)
active = bool(denied or allowed_sets)
print(json.dumps({
    "family": family,
    "execution_cli": execution_cli,
    "denied_models": sorted(denied),
    "allowed_models": allowed_intersection,
    "active": active,
}))
PY
)"

# v1.10.0 Slice 2: when AGY substrate is selected AND active model
# restrictions are declared AND the credential class is unknown, halt
# closed with `credential-class-unobservable-under-restrictions`. The
# rule mirrors docs/specs/v1.10.0-agy-cli-capability-schema-spec.md §5
# and docs/specs/v1.10.0-agy-google-dispatch-spec.md §7. Same shape as
# the cli-default-unknown rule the verifier enforces post-hoc on
# AGY receipts.
if [[ "$gemini_via_agy_substrate" == "1" \
   && "$artifact_status" == "completed" \
   && "$credential_class" == "unknown" ]]; then
  _policy_active="$(printf '%s' "$intent_restrictions_json" | python3 -c 'import sys,json; print(str(json.loads(sys.stdin.read())["active"]).lower())')"
  if [[ "$_policy_active" == "true" ]]; then
    artifact_status="failed"
    problems+=("credential-class-unobservable-under-restrictions: AGY credential class is unknown and intent declares active model_restrictions for gemini/agy")
  fi
fi

opencode_dispatch_failure_class=""
if [[ "$opencode_route" == "1" && "$artifact_status" != "completed" && -n "$opencode_local_failure_class" ]]; then
  # i205 R3 — the local classes were bound per attempt, BEFORE M5, from the RAW
  # snapshot inside the supervisor:
  #   1. strong Bun/SQLite migration markers -> local-cli-error
  #   2. this capture's exact capture-bound stderr open-denial signature
  #      -> sandbox-filesystem-denied
  # They outrank every generic class, so a local substrate fault is never
  # misattributed to the upstream provider (server-5xx/auth/404/timeout) or
  # collapsed into malformed-output. The generic classes below run ONLY when no
  # local class matched, and then only over the SANITIZED snapshot.
  opencode_dispatch_failure_class="$opencode_local_failure_class"
elif [[ "$opencode_route" == "1" && "$artifact_status" != "completed" ]]; then
  opencode_dispatch_failure_class="$(python3 - "$raw_stdout" "$raw_stderr" "$exit_code" "$artifact_status" <<'PY'
import re
import sys
from pathlib import Path

stdout_path, stderr_path, exit_code, artifact_status = sys.argv[1:5]

def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""

text = (read(stdout_path) + "\n" + read(stderr_path)).lower()
# Local OpenCode CLI/runtime faults are checked FIRST: a corrupt local
# opencode data dir (XDG_DATA_HOME sqlite migration failure at startup)
# makes the LOCAL OpenCode server print "Unexpected server error" before
# any upstream HTTP request is made, which the server-5xx pattern below
# would misattribute to the upstream provider. The local stack dump also
# carries line/byte offsets that can collide with the numeric HTTP
# patterns, so local signatures must win over every HTTP-status class.
# Only STRONG process-local markers qualify: the bun sqlite module tag
# and the OpenCode migration exit-code enum names (camelCase lowercased,
# no spaces — a prose phrase cannot match them). Bare SQL phrases
# ("database is locked", "no such table"), a standalone SQLiteError
# class name, and generic migration prose ("failed to run database
# migrations") can all legitimately appear in a genuine UPSTREAM error
# body and must keep their upstream classification (D2-CX-001,
# D2-CX-005, D2-CX-008). Every observed local fault carries at least
# one strong marker alongside the generic text (bun:sqlite stack frames
# and the databaseMigrations/localMigrations exit codes in the captured
# corrupt-data-dir dump), so recall is preserved.
if re.search(r"(bun:sqlite|databasemigrations|localmigrations)", text):
    print("local-cli-error")
elif re.search(r"\b(429|rate.?limit|too many requests|quota.?exceeded|resource_exhausted)\b", text):
    print("rate-limit-429")
elif re.search(r"\b(401|403|unauthori[sz]ed|forbidden|invalid api key|authentication failed|permission denied)\b", text):
    print("auth-401-403")
elif re.search(r"\b(404|not found|model not found|unknown model)\b", text):
    print("not-found-404")
elif re.search(
    r"\b(?:http(?:/\d(?:\.\d)?)?\s+|status(?:\s+code)?\s*[:=]\s*)"
    r"(?:500|501|502|503|504)\b|"
    r"\b(?:server error|bad gateway|service unavailable|gateway timeout|internal error)\b",
    text,
):
    print("server-5xx")
elif re.search(r"\b(timed out|timeout|deadline exceeded|etimedout|context deadline)\b", text):
    print("timeout")
elif re.search(r"\b(api key missing|missing api key|no api key|missing auth|login required|not authenticated|credential(s)? missing|env var .*not set|environment variable .*not set)\b", text):
    print("missing-auth")
else:
    print("malformed-output")
PY
)"
fi

# The enum stays CLOSED: an unrecognized value collapses to malformed-output,
# exactly as before. `sandbox-filesystem-denied` (i205 R1) is the one new
# member; every existing member is preserved.
if [[ "$opencode_route" == "1" && "$artifact_status" != "completed" ]]; then
  case "$opencode_dispatch_failure_class" in
    missing-auth|auth-401-403|not-found-404|rate-limit-429|server-5xx|local-cli-error|sandbox-filesystem-denied|timeout|malformed-output) ;;
    *) opencode_dispatch_failure_class="malformed-output" ;;
  esac
fi

if [[ "$opencode_route" == "1" ]]; then
  redacted_stderr="$raw_abs_dir/${capture_id}.stderr.redacted.txt"
  sanitize_opencode_stderr_capture "$raw_stderr" "$redacted_stderr"
  rm -f "$raw_stderr" "$raw_abs_dir/${capture_id}".attempt-*.stderr.txt
  raw_stderr="$redacted_stderr"
  stderr_path_rel="$raw_rel_dir/${capture_id}.stderr.redacted.txt"
  stderr_hash="$(file_hash "$raw_stderr")"
fi

# ---- Issue #129: opt-in capture-hygiene finalization ----------------
#
# Finalize the newly produced RAW transcript/stderr captures IN PLACE per the
# frozen order (raw bytes -> deterministic head/tail truncation -> deterministic
# gzip -> atomic commit -> sha256), so the paths/hashes recorded in the dispatch
# result and lifecycle receipt below bind the COMMITTED bytes AS STORED. Runs
# only when --max-capture-bytes and/or --gzip-threshold were supplied (already
# validated to exit 64 before any evidence creation). Default-off: this block is
# skipped and every byte, path, hash, and exit code is identical to prior
# behavior.
#
# This is the single choke point: it runs downstream of every gate that consumes
# raw bytes (F35 shape, F36/F38 promotion, evidence-cap scan, AGY binding) and
# upstream of the result/receipt writers, so it overwrites raw_output_hash /
# stderr_hash / *_path_rel to the finalized values and a finalization failure
# fails closed here — before any result or receipt row references the artifact.
#
# Scope = the opaque stdout/stderr transcript sidecars ONLY. Verdict-DERIVING
# captures are excluded so existing byte-equality/replay checks keep passing:
#   * F36 raw-transcript promotion -> stdout IS the promoted artifact; leave it
#     and its promotion-time raw_transcript_sha256 authoritative.
#   * AGY substrate -> the transcript binding embeds the pre-hygiene stdout hash
#     and verify-family-dispatch byte-replays the AGY transcript; skip both
#     streams there for consistency.
export CAPTURE_HYGIENE_TRANSCRIPT_JSON=""
export CAPTURE_HYGIENE_STDERR_JSON=""
export CAPTURE_HYGIENE_TRANSCRIPT_SHA256=""
if [[ "$capture_hygiene_enabled" == "1" ]]; then
  ch_args=()
  [[ -n "$max_capture_bytes" ]] && ch_args+=(--max-capture-bytes "$max_capture_bytes")
  [[ -n "$gzip_threshold" ]] && ch_args+=(--gzip-threshold "$gzip_threshold")

  ch_skip_stdout=0
  if [[ -n "$raw_transcript_sha256" \
     || "$artifact_source" == "raw_transcript_promoted" \
     || "$gemini_via_agy_substrate" == "1" ]]; then
    ch_skip_stdout=1
  fi
  ch_skip_stderr=0
  if [[ "$gemini_via_agy_substrate" == "1" ]]; then
    ch_skip_stderr=1
  fi

  if [[ "$ch_skip_stdout" != "1" && -f "$raw_stdout" ]]; then
    if ! ch_out_json="$(python3 "$script_dir/_lib/capture_hygiene.py" finalize --src "$raw_stdout" "${ch_args[@]}")"; then
      echo "dispatch-family-review: capture-hygiene finalize failed for transcript $raw_stdout (no receipt written)" >&2
      exit 1
    fi
    # Portable read-loop (macOS default bash 3.2 lacks `mapfile`). Each field
    # is a single newline-free line: committed_path, committed_sha256, hygiene.
    ch_out_fields=()
    while IFS= read -r _ch_line || [[ -n "$_ch_line" ]]; do
      ch_out_fields+=("$_ch_line")
    done < <(printf '%s' "$ch_out_json" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(d["committed_path"])
print(d["committed_sha256"])
print(json.dumps(d["hygiene"], separators=(",", ":")))
')
    raw_stdout="${ch_out_fields[0]}"
    raw_output_path_rel="$raw_rel_dir/$(basename "$raw_stdout")"
    raw_output_hash="${ch_out_fields[1]}"
    CAPTURE_HYGIENE_TRANSCRIPT_SHA256="$raw_output_hash"
    CAPTURE_HYGIENE_TRANSCRIPT_JSON="${ch_out_fields[2]}"
  fi

  if [[ "$ch_skip_stderr" != "1" && -f "$raw_stderr" ]]; then
    if ! ch_err_json="$(python3 "$script_dir/_lib/capture_hygiene.py" finalize --src "$raw_stderr" "${ch_args[@]}")"; then
      echo "dispatch-family-review: capture-hygiene finalize failed for stderr $raw_stderr (no receipt written)" >&2
      exit 1
    fi
    ch_err_fields=()
    while IFS= read -r _ch_line || [[ -n "$_ch_line" ]]; do
      ch_err_fields+=("$_ch_line")
    done < <(printf '%s' "$ch_err_json" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(d["committed_path"])
print(d["committed_sha256"])
print(json.dumps(d["hygiene"], separators=(",", ":")))
')
    raw_stderr="${ch_err_fields[0]}"
    stderr_path_rel="$raw_rel_dir/$(basename "$raw_stderr")"
    stderr_hash="${ch_err_fields[1]}"
    CAPTURE_HYGIENE_STDERR_JSON="${ch_err_fields[2]}"
  fi
fi

# ---- atomic result-file append --------------------------------------

lock_file="$result_file.lock"
# Simple PID-file lock (macOS-safe; flock not guaranteed).
acquire_lock() {
  local attempts=50
  while (( attempts > 0 )); do
    if ( set -C; echo "$$" > "$lock_file" ) 2>/dev/null; then
      return 0
    fi
    # Check if lock owner is alive.
    local owner
    owner="$(cat "$lock_file" 2>/dev/null || true)"
    if [[ -n "$owner" ]] && ! kill -0 "$owner" 2>/dev/null; then
      rm -f "$lock_file"
    fi
    sleep 0.1
    (( attempts -= 1 ))
  done
  return 1
}

if ! acquire_lock; then
  echo "dispatch-family-review: could not acquire lock on $lock_file" >&2
  exit 1
fi
# The existing result-file lock is unchanged; the trap additionally runs the
# best-effort runtime-root cleanup (idempotent, and inert before capture-stable).
trap 'rm -f "$lock_file"; opencode_runtime_cleanup' EXIT

# Build result entry + atomic write via python.
mkdir -p "$(dirname "$result_file")"

# Build argv redaction — replace prompt content with path placeholder.
# F2: Codex receives its prompt via stdin ('-' sentinel); record that
# explicitly so provenance shows how the prompt was delivered.
# F15: stdin_path is the repo-relative canonical path (same as
# prompt_path_rel for codex).
# R-2: when pre_dispatch_model is empty (auto + codex/gemini), the
# -m/--model flag is absent from argv. Record accurately so the
# committed provenance reflects what ran.
case "$family" in
  codex)
    # v1.6+: argv reflects the modernized invocation (Codex CLI 0.130.0
    # retired `--full-auto`). stdin '-' sentinel is preserved so
    # stdin_path / stdin_sha256 stay populated and the dispatch-result
    # schema is byte-compatible with v1.3-v1.5 receipts.
    if [[ -n "$pre_dispatch_model" ]]; then
      argv_redacted='["codex","exec","--dangerously-bypass-approvals-and-sandbox","--sandbox","workspace-write","--skip-git-repo-check","--model","'"$pre_dispatch_model"'","-"]'
    else
      argv_redacted='["codex","exec","--dangerously-bypass-approvals-and-sandbox","--sandbox","workspace-write","--skip-git-repo-check","-"]'
    fi
    stdin_path="$prompt_path_rel"
    stdin_sha256="$prompt_sha256"
    ;;
  gemini)
    if [[ "$gemini_via_agy_substrate" == "1" ]]; then
      # v1.10.0 Slice 2: AGY argv shape (wrapper-owned non-interactive
      # sandbox print form). Operators do not pass arbitrary AGY argv
      # through the dispatch interface; the wrapper supplies sandbox,
      # print, and print-timeout. The redacted form preserves the
      # actual flag order and the timeout value used at dispatch. AGY
      # receives only a canonical @prompt-file reference; the prompt body
      # is never placed in argv and stdin is detached.
      if [[ "$agy_log_file_supported" == "1" ]]; then
        argv_redacted="$(python3 - "$agy_dispatch_log_path_rel" "$agy_print_timeout" "$prompt_path_rel" <<'PY'
import json
import sys

print(json.dumps([
    "agy",
    "--log-file",
    sys.argv[1],
    "--sandbox",
    "--print-timeout",
    sys.argv[2],
    "--print",
    "@" + sys.argv[3],
], separators=(",", ":")))
PY
)"
      else
        argv_redacted="$(python3 - "$agy_print_timeout" "$prompt_path_rel" <<'PY'
import json
import sys

print(json.dumps([
    "agy",
    "--sandbox",
    "--print-timeout",
    sys.argv[1],
    "--print",
    "@" + sys.argv[2],
], separators=(",", ":")))
PY
)"
      fi
      stdin_path=""
      stdin_sha256=""
    else
      echo "dispatch-family-review: internal error — retired direct Gemini CLI argv route reached" >&2
      exit 64
    fi
    if [[ "$gemini_via_agy_substrate" != "1" ]]; then
      stdin_path=""
      stdin_sha256=""
    fi
    ;;
  claude)
    if [[ -n "$pre_dispatch_model" ]]; then
      argv_redacted='["claude","--permission-mode","bypassPermissions","--add-dir",".","-p","<prompt-body-redacted>","--model","'"$pre_dispatch_model"'"]'
    else
      argv_redacted='["claude","--permission-mode","bypassPermissions","--add-dir",".","-p","<prompt-body-redacted>"]'
    fi
    stdin_path=""
    stdin_sha256=""
    ;;
  gpt)
    # v1.6: gpt-family argv shape is distinguishable from codex-family argv
    # by --output-last-message + --model <gpt-* literal> + positional prompt
    # (plus --disable code_mode_host when the local CLI advertises it; vs
    # codex-family's modern three-flag form + stdin '-' sentinel
    # since PR #13 / merge ea7ec35; both families now share
    # --dangerously-bypass-approvals-and-sandbox + --sandbox workspace-write
    # + --skip-git-repo-check). Record the exact capability-conditioned argv:
    # no unsupported flag is claimed for older Codex CLIs. pre_dispatch_model
    # is guaranteed non-empty + gpt-* literal.
    if [[ "$gpt_code_mode_host_available" == "1" ]]; then
      argv_redacted='["codex","exec","--disable","code_mode_host","--dangerously-bypass-approvals-and-sandbox","--sandbox","workspace-write","--skip-git-repo-check","--output-last-message","<artifact-path>","--model","'"$pre_dispatch_model"'","<prompt-body-redacted>"]'
    else
      argv_redacted='["codex","exec","--dangerously-bypass-approvals-and-sandbox","--sandbox","workspace-write","--skip-git-repo-check","--output-last-message","<artifact-path>","--model","'"$pre_dispatch_model"'","<prompt-body-redacted>"]'
    fi
    stdin_path=""
    stdin_sha256=""
    ;;
  glm|qwen)
    if [[ "$opencode_route" == "1" ]]; then
      argv_redacted="$(python3 - "$opencode_model_ref" <<'PY'
import json
import sys

print(json.dumps([
    "opencode",
    "run",
    "--model",
    sys.argv[1],
    "--dir",
    "<repo-root>",
    "<prompt-body-redacted>",
], separators=(",", ":")))
PY
)"
      stdin_path=""
      stdin_sha256=""
    fi
    ;;
esac

python3 - \
  "$result_file" \
  "$dispatch_id" "$canonical_family" "$family" "$lens" "$expected_cli" \
  "$resolved_exec" "$resolved_realpath" "$cli_version" "$provider_probe_hash" \
  "$model" "$argv_redacted" \
  "$prompt_path_rel" "$prompt_sha256" "$stdin_path" "$stdin_sha256" "$exit_code" \
  "$started_at" "$ended_at" \
  "$raw_output_path_rel" "$raw_output_hash" "$stderr_path_rel" "$stderr_hash" \
  "$capture_id" "$dispatch_round" \
  "${intent_cap:-}" "$evidence_labels_used_json" "$evidence_cap_violations" \
  "$artifact_path" "$artifact_sha256" "$artifact_status" \
  "$resolved_model" "$model_probe_command" "$model_candidate_list_json" \
  "$model_selection_rule" "$model_selection_rule_version" \
  "$test_mode" \
  "$primary_model_requested" "$effective_model" \
  "$fallback_models_json" "$fallback_attempts_json" "$fallback_reason" \
  "$wrapper_429_classification" "$artifact_source" \
  "$artifact_write_conflict" "$artifact_prewrite_sha256" \
  "$gemini_429_caveat" "$raw_transcript_sha256" \
  "$promoted_artifact_sha256" "$recovery_caveat" \
  "${dispatch_batch_id:-}" "${sequential_dispatch_caveat_reason:-}" \
  "${sequential_dispatch_caveat_timestamp:-}" \
  "$raw_stdout_normalized_path" "$raw_stdout_normalized_sha256" \
  "$credential_class" "$intent_restrictions_json" \
  "$gemini_via_agy_substrate" "${agy_fatal_class:-}" \
  "$agy_log_file_supported" "${agy_dispatch_log_path_rel:-}" "${agy_dispatch_log_hash:-}" "$agy_log_file_mitigated_normal_path" "${agy_auth_state:-}" \
  "$agy_transcript_final_path" "$agy_transcript_final_sha256" "$agy_transcript_capture_log_sha256" "$agy_transcript_full_sha256" "$agy_transcript_conversation_sha256" "$agy_transcript_planner_response_count" "$agy_transcript_raw_reconstruction_sha256" "$agy_transcript_final_protocol" "$agy_transcript_final_phase" \
  "$agy_transcript_binding_path" "$agy_transcript_binding_sha256" "$agy_transcript_binding_protocol" \
  "$fallback_policy_applied" "$fallback_reason_code" "$fallback_reason_detail" \
  "$preferred_execution_cli" "$fallback_from_execution_cli" \
  "${expected_cli_override:-}" "${intent_expected_cli:-}" \
  "${expected_version_regex_matched:-}" \
  "$opencode_advisory_route" "$opencode_attested_route" "$opencode_dispatch_failure_class" \
  "$opencode_model_ref" "$opencode_provider_id" \
  "$opencode_base_url_env" "$opencode_api_key_env" \
  "$opencode_serving_provider" "$opencode_wire_protocol" \
  "$opencode_evidence_trust_tier" "$opencode_endpoint_hash" \
  "$opencode_endpoint_label" "$opencode_command_env_redacted_json" \
  "$opencode_provider_config_redacted_json" \
  "$opencode_promoted_artifact_path" "$opencode_promoted_artifact_sha256" \
  "$route_attestation_profile_id" \
  "$route_attestation_evidence_json" \
  "$dispatch_timeout_seconds" \
  "$dispatch_timed_out" \
  "${intent_route_resolution_sha256:-}" \
  "${prompt_mode_requested:-}" "${prompt_mode_applied:-}" "${prompt_mode_reason:-}" \
<<'PY'
import sys, yaml, os, json, tempfile, shutil
(_script, result_file,
 dispatch_id, family, execution_provider, role, execution_cli,
 resolved_exec, resolved_realpath, cli_version, provider_probe_hash,
 model_id, argv_redacted_json,
 prompt_path, prompt_sha256, stdin_path, stdin_sha256, exit_code_str,
 started_at, ended_at,
 raw_output_path, raw_output_hash, stderr_path, stderr_hash,
 capture_id, dispatch_round,
 evidence_cap, evidence_labels_json, evidence_cap_violations_str,
 artifact_path, artifact_sha256, status,
 resolved_model, model_probe_command, model_candidate_list_json,
 model_selection_rule, model_selection_rule_version,
 test_mode_str,
 primary_model_requested, effective_model,
 fallback_chain_json, fallback_attempts_json, fallback_reason,
 wrapper_429_classification, artifact_source,
 artifact_write_conflict_str, artifact_prewrite_sha256,
 gemini_429_caveat, raw_transcript_sha256,
 promoted_artifact_sha256, recovery_caveat,
 dispatch_batch_id, sequential_caveat_reason,
 sequential_caveat_timestamp,
 raw_stdout_normalized_path, raw_stdout_normalized_sha256,
 credential_class, intent_restrictions_json,
 gemini_via_agy_substrate_str, agy_fatal_class,
 agy_log_file_supported_str, agy_log_path, agy_log_hash,
 agy_log_file_mitigated_normal_path_str, agy_auth_state,
 agy_transcript_final_path, agy_transcript_final_sha256,
 agy_transcript_capture_log_sha256,
 agy_transcript_full_sha256, agy_transcript_conversation_sha256,
 agy_transcript_planner_response_count, agy_transcript_raw_reconstruction_sha256,
 agy_transcript_final_protocol, agy_transcript_final_phase,
 agy_transcript_binding_path, agy_transcript_binding_sha256,
 agy_transcript_binding_protocol,
 fallback_policy_applied_str, fallback_reason_code_arg,
 fallback_reason_detail_arg, preferred_execution_cli_arg,
 fallback_from_execution_cli_arg,
 expected_cli_override_arg, intent_expected_cli_arg,
 expected_version_regex_matched_str,
 opencode_advisory_route_str, opencode_attested_route_str, opencode_failure_class,
 opencode_model_ref, opencode_provider_id,
 opencode_base_url_env, opencode_api_key_env,
 opencode_serving_provider, opencode_wire_protocol,
 opencode_evidence_trust_tier, opencode_endpoint_hash,
 opencode_endpoint_label, opencode_command_env_redacted_json,
 opencode_provider_config_redacted_json,
 opencode_promoted_artifact_path, opencode_promoted_artifact_sha256,
 route_attestation_profile_id, route_attestation_evidence_json,
 dispatch_timeout_seconds_arg, dispatch_timed_out_arg,
 route_resolution_sha256_arg,
 prompt_mode_requested_arg, prompt_mode_applied_arg, prompt_mode_reason_arg) = sys.argv

entry = {
    "dispatch_id": dispatch_id,
    "capture_id": capture_id,
    "round": int(dispatch_round or "1"),
    "family": family,
    "actual_executed_family": family,
    "role": role,
    "execution_provider": execution_provider,
    "execution_cli": execution_cli,
    "resolved_executable": resolved_exec,
    "resolved_executable_realpath": resolved_realpath,
    "cli_version": cli_version,
    "provider_probe_hash": provider_probe_hash,
    "model_id": model_id,
    "resolved_model": resolved_model,
    "model_probe_command": model_probe_command,
    "model_candidate_list": json.loads(model_candidate_list_json),
    "model_selection_rule": model_selection_rule,
    "model_selection_rule_version": model_selection_rule_version,
    "command_argv_redacted": json.loads(argv_redacted_json),
    "prompt_path": prompt_path,
    "prompt_sha256": prompt_sha256,
    "stdin_path": stdin_path or None,
    "stdin_sha256": stdin_sha256 or None,
    "exit_code": int(exit_code_str),
    "started_at": started_at,
    "ended_at": ended_at,
    "raw_output_path": raw_output_path,
    "raw_output_hash": raw_output_hash,
    "stderr_path": stderr_path,
    "stderr_hash": stderr_hash,
    "evidence_cap": evidence_cap or None,
    "evidence_labels_used": json.loads(evidence_labels_json),
    "evidence_cap_violations": int(evidence_cap_violations_str),
    "artifact_path": artifact_path,
    "artifact_sha256": artifact_sha256,
    "status": status,
    "dispatch_method": "external-cli",
    "test_mode": test_mode_str == "1",
    # M5 (v1.4+) provider-capacity fallback provenance.
    "primary_model_requested": primary_model_requested or None,
    "model_used": effective_model or resolved_model,
    "fallback_candidate_chain": json.loads(fallback_chain_json),
    "fallback_attempts": json.loads(fallback_attempts_json),
    "fallback_reason": fallback_reason,
    "wrapper_429_classification": wrapper_429_classification,
    "artifact_source": artifact_source,
    "artifact_write_conflict": artifact_write_conflict_str == "true",
    "artifact_prewrite_sha256": artifact_prewrite_sha256 or None,
}

# Issue #122 — wrapper-owned --timeout watchdog provenance. Emitted only
# when --timeout was set (dispatch_timeout_seconds_arg non-empty). Keys are
# absent otherwise, so result shapes without --timeout stay byte-compatible
# for legacy verifier consumers.
#
# B.1 finding B2: `timed_out` keys on the process_timeout marker signal
# (dispatch_timed_out_arg == "1"), set ONLY on a genuine deadline kill — NOT
# on exit_code == 124, which a provider may legitimately return on its own.
if dispatch_timeout_seconds_arg:
    try:
        entry["dispatch_timeout_seconds"] = float(dispatch_timeout_seconds_arg)
    except ValueError:
        pass
    if dispatch_timed_out_arg == "1":
        entry["timed_out"] = True

# V2-I94 (Move 6, W0-L4): carry the OPTIONAL route_resolution_sha256 binding
# VERBATIM from the validated intent into the dispatch-result row. Emitted only
# when present so legacy result shapes stay byte-compatible; never recomputed,
# normalized, truncated, or sourced from a worker-supplied replacement. Its
# presence never changes exit_code/status (a failed dispatch stays failed).
if route_resolution_sha256_arg:
    entry["route_resolution_sha256"] = route_resolution_sha256_arg

# Issue #87 (i87-lean): record the resolved prompt-mode provenance on the
# dispatch-RESULT row. Emitted ONLY when the intent declared prompt_mode
# (prompt_mode_applied set), so legacy result shapes stay byte-compatible and
# historical dispatches are never reinterpreted. ADVISORY dispatch provenance
# only: NEVER evidence, trust, receipt, routing, or certification semantics, and
# deliberately absent from the lifecycle receipt (see the receipt writer below).
if prompt_mode_applied_arg:
    entry["prompt_mode"] = prompt_mode_requested_arg or None
    entry["prompt_mode_applied"] = prompt_mode_applied_arg
    entry["prompt_mode_reason"] = prompt_mode_reason_arg or None

# Issue #129 (opt-in capture hygiene) — record the finalized-capture metadata
# and the committed-transcript hash on the dispatch-result row. Present only
# when hygiene was applied (env set by the finalization choke point above);
# absent otherwise so default-off result shapes stay byte-compatible.
# raw_output_hash / stderr_hash above already bind the committed (possibly
# gzipped) bytes; transcript_or_log_sha256 keeps the `sha256:` prefix here to
# match the result's other hash fields.
_ch_streams = {}
for _ch_key, _ch_raw in (
    ("transcript", os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_JSON", "")),
    ("stderr", os.environ.get("CAPTURE_HYGIENE_STDERR_JSON", "")),
):
    if _ch_raw:
        try:
            _ch_streams[_ch_key] = json.loads(_ch_raw)
        except (ValueError, TypeError):
            pass
if _ch_streams:
    entry["capture_hygiene"] = {"policy_version": 1, **_ch_streams}
_ch_transcript_sha = os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_SHA256", "")
if _ch_transcript_sha:
    entry["transcript_or_log_sha256"] = _ch_transcript_sha

# F36 (v1.7.0) — raw-transcript promotion + Gemini stderr-429 shape-
# gating provenance. Emitted only when the corresponding recovery
# path fired; otherwise the keys are absent from the result entry to
# keep legacy ≤v1.6.2 result shapes unchanged.
if gemini_429_caveat:
    entry["gemini_429_caveat"] = gemini_429_caveat
if raw_transcript_sha256:
    entry["raw_transcript_sha256"] = raw_transcript_sha256
if promoted_artifact_sha256:
    entry["promoted_artifact_sha256"] = promoted_artifact_sha256
if recovery_caveat:
    entry["recovery_caveat"] = recovery_caveat

# F37 (v1.7.0, Issue #16) — parallel sibling-slot dispatch attestation.
# Recorded only when the orchestrator passed --dispatch-batch-id or
# --allow-sequential. Pre-v1.7.0 results omit these keys.
if dispatch_batch_id:
    entry["dispatch_batch_id"] = dispatch_batch_id
if sequential_caveat_reason or sequential_caveat_timestamp:
    entry["sequential_dispatch_caveat"] = {
        "reason": sequential_caveat_reason,
        "timestamp": sequential_caveat_timestamp,
    }

# v1.10.0 Slice 2 — AGY substrate + DC-19 + intent_model_restrictions.
# These keys are emitted only when relevant to keep pre-v1.10.0 result
# shapes byte-compatible (legacy verifier consumers expect absence,
# not null, for fields they predate).
if raw_stdout_normalized_path:
    entry["raw_stdout_normalized_path"] = raw_stdout_normalized_path
if raw_stdout_normalized_sha256:
    entry["raw_stdout_normalized_sha256"] = raw_stdout_normalized_sha256
if credential_class:
    entry["credential_class"] = credential_class
try:
    _restrictions_obj = json.loads(intent_restrictions_json) if intent_restrictions_json else {}
except (ValueError, TypeError):
    _restrictions_obj = {}
if _restrictions_obj:
    entry["intent_model_restrictions"] = _restrictions_obj
if gemini_via_agy_substrate_str == "1":
    entry["gemini_via_agy_substrate"] = True
    entry["agy_log_file_supported"] = agy_log_file_supported_str == "1"
    if agy_log_path:
        entry["agy_log_path"] = agy_log_path
    if agy_log_hash:
        entry["agy_log_hash"] = agy_log_hash
    entry["agy_log_file_mitigated_normal_log_path"] = agy_log_file_mitigated_normal_path_str == "true"
    if agy_auth_state:
        entry["agy_auth_state"] = agy_auth_state
if agy_transcript_final_path:
    entry["agy_transcript_final_path"] = agy_transcript_final_path
    entry["agy_transcript_final_sha256"] = agy_transcript_final_sha256
    entry["agy_transcript_capture_log_sha256"] = agy_transcript_capture_log_sha256
    entry["agy_transcript_full_sha256"] = agy_transcript_full_sha256
    entry["agy_transcript_conversation_sha256"] = agy_transcript_conversation_sha256
    try:
        entry["agy_transcript_planner_response_count"] = int(agy_transcript_planner_response_count)
    except (TypeError, ValueError):
        entry["agy_transcript_planner_response_count"] = None
    entry["agy_transcript_raw_reconstruction_sha256"] = agy_transcript_raw_reconstruction_sha256
    entry["agy_transcript_final_protocol"] = agy_transcript_final_protocol
    entry["agy_transcript_final_phase"] = agy_transcript_final_phase
    if agy_transcript_binding_path:
        entry["agy_transcript_binding_path"] = agy_transcript_binding_path
        entry["agy_transcript_binding_sha256"] = agy_transcript_binding_sha256
        entry["agy_transcript_binding_protocol"] = agy_transcript_binding_protocol
if agy_fatal_class:
    entry["agy_dispatch_fatal_class"] = agy_fatal_class

# S3/S6a — OpenCode route. OpenCode is an execution CLI substrate,
# never a review family. Generic routes remain advisory; S6a attestation
# requires a named profile and same-capture live evidence.
if opencode_advisory_route_str == "1" or opencode_attested_route_str == "1":
    if opencode_advisory_route_str == "1":
        entry["opencode_advisory_route"] = True
    entry["opencode_model_ref"] = opencode_model_ref
    entry["opencode_provider_id"] = opencode_provider_id
    entry["opencode_base_url_env"] = opencode_base_url_env
    entry["opencode_api_key_env"] = opencode_api_key_env
    entry["serving_provider"] = opencode_serving_provider
    entry["wire_protocol"] = opencode_wire_protocol
    entry["evidence_trust_tier"] = opencode_evidence_trust_tier
    entry["endpoint_origin_redacted"] = True
    entry["endpoint_origin_hash"] = opencode_endpoint_hash
    entry["endpoint_origin_label"] = opencode_endpoint_label
    try:
        entry["command_env_redacted"] = json.loads(opencode_command_env_redacted_json)
    except (ValueError, TypeError):
        entry["command_env_redacted"] = {}
    try:
        entry["provider_config_redacted"] = json.loads(opencode_provider_config_redacted_json)
    except (ValueError, TypeError):
        entry["provider_config_redacted"] = {}
    if opencode_failure_class:
        entry["opencode_dispatch_failure_class"] = opencode_failure_class
    # F38 — OpenCode advisory written-file promotion provenance. Present
    # only when the F38 recovery promoted a verdict-shaped sibling file.
    if opencode_promoted_artifact_path:
        entry["opencode_promoted_artifact_path"] = opencode_promoted_artifact_path
    if opencode_promoted_artifact_sha256:
        entry["opencode_promoted_artifact_sha256"] = opencode_promoted_artifact_sha256
    if opencode_attested_route_str == "1":
        entry["route_attestation_profile_id"] = route_attestation_profile_id
        try:
            _attestation_evidence = json.loads(route_attestation_evidence_json or "{}")
        except (ValueError, TypeError):
            _attestation_evidence = {}
        if isinstance(_attestation_evidence, dict) and _attestation_evidence:
            entry["route_attestation_evidence"] = _attestation_evidence

# Historical fallback result fields are retained for older result-file
# compatibility. New dispatches reject execution_cli_fallback.allowed=true
# before this writer, so this block is normally inert.
if fallback_policy_applied_str == "1":
    entry["expected_cli"] = preferred_execution_cli_arg
    entry["preferred_execution_cli"] = preferred_execution_cli_arg
    entry["fallback_from_execution_cli"] = fallback_from_execution_cli_arg
    entry["fallback_policy_applied"] = True
    entry["fallback_reason_code"] = fallback_reason_code_arg
    entry["fallback_reason_detail"] = fallback_reason_detail_arg
elif expected_cli_override_arg and expected_cli_override_arg != intent_expected_cli_arg:
    entry["expected_cli"] = expected_cli_override_arg
    entry["intent_expected_cli"] = intent_expected_cli_arg
    entry["expected_cli_override_applied"] = True

if expected_version_regex_matched_str == "true":
    entry["expected_version_regex_matched"] = True

if os.path.isfile(result_file):
    with open(result_file) as f:
        doc = yaml.safe_load(f) or {}
else:
    doc = {}

results = doc.get("results") or []
# Keep prior captures for the same dispatch_id as audit history. A
# re-dispatch supersedes older active captures instead of overwriting or
# deleting them, so existing receipt references remain byte-stable.
superseded_capture_ids = []
for r in results:
    if not isinstance(r, dict):
        continue
    if r.get("dispatch_id") != dispatch_id:
        continue
    if r.get("capture_id") == capture_id:
        continue
    if not r.get("superseded_by_capture_id"):
        old_capture = r.get("capture_id") or r.get("dispatch_id")
        if old_capture:
            superseded_capture_ids.append(old_capture)
        r["superseded_by_capture_id"] = capture_id
        r["superseded_at"] = ended_at
        r["supersession_reason"] = f"redispatch round {dispatch_round}"
if superseded_capture_ids:
    entry["supersedes_capture_ids"] = superseded_capture_ids

# Idempotent retry of the same capture only: replace that exact row.
results = [
    r for r in results
    if not (
        isinstance(r, dict)
        and r.get("dispatch_id") == dispatch_id
        and r.get("capture_id") == capture_id
    )
]
results.append(entry)
doc["results"] = results

tmp = result_file + ".tmp"
# F23: O_EXCL|O_NOFOLLOW refuses to open tmp if it already exists or is
# a symlink. Removing any stale tmp first (unlink removes the symlink
# itself, not its target) guarantees the O_CREAT succeeds on a fresh
# regular file. os.replace(tmp, result_file) on POSIX replaces the
# destination atomically and does not follow a symlink at the
# destination — the symlink itself is swapped out, not its target.
try:
    os.unlink(tmp)
except FileNotFoundError:
    pass
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
with os.fdopen(fd, "w") as f:
    yaml.safe_dump(doc, f, default_flow_style=False, sort_keys=False)
os.replace(tmp, result_file)
PY

rm -f "$lock_file"
trap - EXIT

# ---- #228 SPEND-LEDGER OUTCOME FINALIZE ----------------------------------
#
# ROUND-3 POST-BOARD CORRECTION (maintainer instruction, 2026-07-26, P1-3).
#
# WHAT ROUND 2 GOT WRONG. The finalizer read the ledger, mutated it in memory and
# replaced the file with NO LOCK AT ALL. Two concurrent finalizers therefore each
# read the same base document and each wrote back their own view of it, so the
# second os.replace silently DISCARDED the first outcome stamp — losing exactly
# the completed-round evidence the round floor is built on. Losing a
# `outcome: completed` stamp is a permissive loss: the round it recorded stops
# counting, and the seat can re-declare that round.
#
# WHAT HAPPENS NOW. cb_spend_ledger.py finalize_outcome takes the SAME shared
# enforcement lock the gate transaction used — the kernel flock, which this
# short-lived process can hold on its own descriptor for the whole call because
# nothing has to outlive it here — RE-READS the latest documents while holding it,
# updates ONLY the row whose capture_id matches on BOTH separated surfaces
# (enforcement ledger and committable evidence mirror), atomically and durably
# replaces each file, and releases by closing. Concurrent finalizers serialize, so
# both rows and both outcomes survive (fixture case 21).
#
# The claim itself is still written pre-spend and still counts from the moment it
# is claimed: the ATTEMPT budget must not depend on any post-spend write
# succeeding. This stamp only distinguishes a COMPLETED round from a spent
# attempt, which the ROUND floor needs so that a transient failure may be retried
# at the same round while a round that produced a verdict never can.
#
# HONEST RESIDUAL, unchanged and deliberately not overclaimed: if the wrapper is
# killed between the provider returning and this write, the row keeps its
# pre-spend shape and counts as an ATTEMPT but not as a completed round. Nothing
# is laundered by that — the strict-P3 receipt below was not written either, so no
# evidence exists for the round to be replayed against — but the round floor is,
# in that one window, permissive rather than fail-closed. The attempt budget still
# binds. The concurrency loss above was a DIFFERENT and worse instance of the same
# permissive direction, because it needed no crash: two ordinary finalizers were
# enough.
if [[ -n "${cb_spend_ledger:-}" && -f "$cb_spend_ledger" ]]; then
  cb_spend_outcome="failed"
  if [[ "$artifact_status" == "completed" && "$exit_code" -eq 0 ]]; then
    cb_spend_outcome="completed"
  fi
  cb_finalize_out=""
  if ! cb_finalize_out="$(python3 "$bundle/scripts/_lib/cb_spend_ledger.py" finalize \
      "$repo_root" "${cb_gate_deliverable_id:-}" "$capture_id" "$cb_spend_outcome" \
      "$artifact_status" "$exit_code" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$$" 2>&1)"; then
    printf '%s\n' "$cb_finalize_out" | sed 's/^/  /' >&2
    echo "dispatch-family-review: WARNING — could not stamp the #228 spend-ledger outcome for capture $capture_id; the pre-spend attempt claim stands and still consumes the attempt budget." >&2
  else
    echo "dispatch-family-review: CB-SPEND-OUTCOME=$cb_spend_outcome capture=$capture_id (${cb_finalize_out##*CB-LEDGER=})"
  fi
fi

# ---- issue #5: strict-P3 lifecycle receipt append ------------------
#
# Append one execution receipt to the named inventory after the
# dispatch-result.yaml has been written. We only append on a fully
# successful dispatch (artifact_status=completed AND exit_code=0);
# failed dispatches do not get receipts. The receipt reuses the
# hashes and timestamps already computed for the result entry — there
# is one new sha256 call (input_artifact_sha256 = prompt_sha256, no
# extra hashing needed). Honest-provenance note: receipts are
# unsigned; HMAC / GitHub attestation is the CI hardening path.

if [[ -n "$append_receipt" && "$opencode_advisory_route" == "1" ]]; then
  # F38 / S3–S4 invariant: OpenCode advisory routes are self-asserted-
  # router evidence and are NEVER strict-P3 eligible (proposal §4.4), so
  # they cannot append a strict-P3 lifecycle receipt — not for a directly
  # written artifact, and especially not for an F38-promoted sibling
  # file. The advisory dispatch result was already written to the result
  # file above; only the receipt append is skipped. Emitted as a loud
  # INFO (not a hard error) so an advisory dogfood dispatch that passes
  # --append-receipt still exits 0 with an honest, non-strict receipt-less
  # result. This also closes the latent pre-F38 path where a directly
  # written verdict-shaped OpenCode artifact would have appended a
  # strict-P3 receipt for a self-asserted-router route.
  echo "dispatch-family-review: skipping --append-receipt — OpenCode advisory route (self-asserted-router) is not strict-P3 eligible; no lifecycle receipt appended." >&2
elif [[ -n "$append_receipt" && "$artifact_status" == "completed" && "$exit_code" -eq 0 ]]; then
  # F35 (v1.7.0, Issue #17): pre-receipt strict shape gate. Even after
  # the artifact_status decision marks the dispatch completed, refuse
  # to append a strict-P3 receipt if the artifact at this moment is
  # not verdict-shaped. This is defense-in-depth: the artifact_status
  # gate above already downgrades shape_invalid artifacts to status
  # shape_invalid (so the outer condition fails), but a future code
  # path that flips artifact_status back to completed without re-
  # validating would otherwise produce a receipt for an unshaped
  # artifact. Predicate is the single source of truth.
  _receipt_shape_json="$(classify_verdict_shape_file "$resolved_artifact")"
  if [[ "$family" == "gemini" ]]; then
    _receipt_shape_json="$(classify_verdict_shape_file "$resolved_artifact" require-h1)"
  fi
  _receipt_shape="$(predicate_shape "$_receipt_shape_json")"
  if [[ "$_receipt_shape" != "verdict_shaped" ]]; then
    _receipt_missing="$(predicate_missing "$_receipt_shape_json")"
    echo "dispatch-family-review: refusing --append-receipt — F35 shape gate: artifact at $resolved_artifact is not verdict-shaped (${_receipt_missing:-no diagnostic})" >&2
    echo "    Strict-P3 receipts attest verdict-shaped evidence only. Fix the worker output (Template 02 § GPT/Gemini output contracts) and re-dispatch, or use scripts/llm-dev verify-lifecycle --explain-recovery for raw-transcript-promotion candidacy." >&2
    if [[ "$family" == "gemini" ]]; then
      print_expected_shape_contract require-h1
    else
      print_expected_shape_contract
    fi
    exit 1
  fi

  # Detect provider-limited fallback. A same-family transient 429 that
  # recovers with verdict-shaped output is strict evidence with a
  # throttle caveat, not a provider-limited fallback. Only synthetic
  # fixture mode or an actual wrapper fallback/exhaustion path sets the
  # fallback receipt category.
  receipt_fallback="false"
  if [[ "$test_mode" -eq 1 ]]; then
    receipt_fallback="true"
  elif [[ "$wrapper_429_classification" == "recovered-by-wrapper-fallback" \
       || "$wrapper_429_classification" == "failed-fallback-exhausted" ]]; then
    receipt_fallback="true"
  fi
  receipt_strict="true"
  [[ "$receipt_fallback" == "true" ]] && receipt_strict="false"

  # Resolve deliverable_id from intent: prefer top-level deliverable_id,
  # else derive from artifact basename stem before the first '-<phase>-'.
  receipt_deliverable_id="$(python3 - "$intent_file" "$artifact_path" "$receipt_phase" <<'PY'
import re, sys, yaml
intent_file, artifact_path, phase = sys.argv[1:4]
with open(intent_file) as f:
    intent = yaml.safe_load(f) or {}
did = (intent.get("deliverable_id") or "").strip()
if not did:
    base = artifact_path.rsplit("/", 1)[-1]
    m = re.match(rf"^(.*?)-{re.escape(phase)}-", base)
    if m:
        did = m.group(1)
print(did)
PY
)"
  if [[ -z "$receipt_deliverable_id" ]]; then
    echo "dispatch-family-review: --append-receipt could not derive deliverable_id from intent or artifact-path" >&2
    echo "    (set intent.deliverable_id or use a <deliverable>-<phase>-* artifact filename)" >&2
    exit 1
  fi
  if [[ -z "${dispatch_batch_id:-}" \
     && -z "${sequential_dispatch_caveat_reason:-}" ]]; then
    case "$receipt_phase" in
      B.1|B.2|D.2|D.5)
        # V2-I246 (#246): append the per-invocation wave nonce so that two
        # separate sequential invocations of the SAME deliverable/phase/round
        # can NEVER collide on one auto batch id (the old collision that made
        # sequential runs look like one concurrent wave). Genuine siblings
        # still share a batch id only when the parent passes an explicit
        # --dispatch-batch-id.
        dispatch_batch_id="auto-${receipt_deliverable_id}-${receipt_phase}-round-${receipt_round}-inv-${wave_invocation_nonce}"
        ;;
    esac
  fi

  # When --family-as is set the receipt records the variant (e.g.,
  # claude-sonnet) instead of the wrapper's --family (claude). The
  # provider is always derived from the variant's leading stem so it
  # stays consistent with the binary provider.
  receipt_family="${canonical_family:-$family}"
  receipt_provider="${receipt_family%%-*}"
  receipt_run_id="${capture_id}-${lens}"

  # Canonical repo-relative paths for intent + result. Re-use the same
  # relativization logic as the result.yaml writes (prompt_path_rel /
  # raw_output_path_rel are already repo-relative).
  intent_file_rel="$(python3 - "$intent_file" "$repo_root" <<'PY'
import os, sys
p, root = sys.argv[1], sys.argv[2]
ap = os.path.abspath(p)
ar = os.path.abspath(root)
print(os.path.relpath(ap, ar))
PY
)"
  result_file_rel="$(python3 - "$result_file" "$repo_root" <<'PY'
import os, sys
p, root = sys.argv[1], sys.argv[2]
ap = os.path.abspath(p)
ar = os.path.abspath(root)
print(os.path.relpath(ap, ar))
PY
)"
  artifact_path_rel="$(python3 - "$artifact_path" "$repo_root" <<'PY'
import os, sys
p, root = sys.argv[1], sys.argv[2]
ap = os.path.abspath(p)
ar = os.path.abspath(root)
print(os.path.relpath(ap, ar))
PY
)"

  # claude-sonnet F-2: mkdir BEFORE acquiring the lock — otherwise the
  # `set -C` write of the lock file under a not-yet-existing directory
  # silently fails and the loop spins out, producing an unhelpful
  # "could not acquire lock" exit on first --append-receipt with a new
  # inventory directory.
  mkdir -p "$(dirname "$append_receipt")"

  inventory_lock="$append_receipt.lock"
  acquire_inv_lock() {
    local attempts=50
    while (( attempts > 0 )); do
      if ( set -C; echo "$$" > "$inventory_lock" ) 2>/dev/null; then
        return 0
      fi
      local owner
      owner="$(cat "$inventory_lock" 2>/dev/null || true)"
      if [[ -n "$owner" ]] && ! kill -0 "$owner" 2>/dev/null; then
        rm -f "$inventory_lock"
      fi
      sleep 0.1
      (( attempts -= 1 ))
    done
    return 1
  }
  if ! acquire_inv_lock; then
    echo "dispatch-family-review: could not acquire receipt-inventory lock on $inventory_lock" >&2
    exit 1
  fi
  trap 'rm -f "$inventory_lock"; opencode_runtime_cleanup' EXIT

  python3 - \
    "$append_receipt" \
    "$receipt_deliverable_id" \
    "$receipt_run_id" \
    "$receipt_phase" \
    "$lens" \
    "$receipt_family" \
    "$receipt_provider" \
    "$receipt_template_id" \
    "$receipt_template_version" \
    "$prompt_sha256" \
    "$artifact_path_rel" \
    "$artifact_sha256" \
    "$raw_output_path_rel" \
    "$stderr_path_rel" \
    "$stderr_hash" \
    "$dispatch_id" \
    "$capture_id" \
    "$started_at" \
    "$ended_at" \
    "$exit_code" \
    "$receipt_strict" \
    "$receipt_fallback" \
    "$intent_file_rel" \
    "$result_file_rel" \
    "$receipt_round" \
    "$intent_file" \
    "$artifact_source" \
    "$gemini_429_caveat" \
    "$raw_transcript_sha256" \
    "$promoted_artifact_sha256" \
    "$recovery_caveat" \
    "$dispatch_batch_id" \
    "$sequential_dispatch_caveat_reason" \
    "$sequential_dispatch_caveat_timestamp" \
    "$opencode_attested_route" \
    "$opencode_model_ref" "$opencode_provider_id" \
    "$opencode_base_url_env" "$opencode_api_key_env" \
    "$opencode_serving_provider" "$opencode_wire_protocol" \
    "$opencode_evidence_trust_tier" "$opencode_endpoint_hash" \
    "$opencode_endpoint_label" "$opencode_command_env_redacted_json" \
    "$opencode_provider_config_redacted_json" \
    "$route_attestation_profile_id" \
    "$route_attestation_evidence_json" \
    "${intent_route_resolution_sha256:-}" \
<<'PY'
import json
import os, sys, yaml

(_script, inventory_path,
 deliverable_id, run_id, phase, role, family, provider,
 template_id, template_version,
 prompt_sha256, output_artifact_path, output_artifact_sha256,
 transcript_or_log_path, stderr_path, stderr_sha256,
 dispatch_id, capture_id, started_at, ended_at, exit_code_str,
 strict_str, fallback_str,
 dispatch_intent_path, dispatch_result_path,
 round_str,
 intent_file_abs,
 artifact_source, gemini_429_caveat,
 raw_transcript_sha256, promoted_artifact_sha256, recovery_caveat,
 dispatch_batch_id,
 sequential_caveat_reason, sequential_caveat_timestamp,
 opencode_attested_route_str,
 opencode_model_ref, opencode_provider_id,
 opencode_base_url_env, opencode_api_key_env,
 opencode_serving_provider, opencode_wire_protocol,
 opencode_evidence_trust_tier, opencode_endpoint_hash,
 opencode_endpoint_label, opencode_command_env_redacted_json,
 opencode_provider_config_redacted_json,
 route_attestation_profile_id, route_attestation_evidence_json,
 route_resolution_sha256_arg) = sys.argv

def strip_sha_prefix(s):
    s = (s or "").strip()
    return s[7:] if s.startswith("sha256:") else s

# F34 (v1.7.0, Issue #18): read identity-split fields from intent so
# the receipt records the four identities explicitly. Pre-v1.7.0
# intents omit them; the receipt simply skips the keys. Single-author
# string and multi-author list forms are merged into a deduplicated
# list when both are present.
identity_meta_orchestrator = ""
identity_author_single = ""
identity_author_list = []
try:
    with open(intent_file_abs) as f:
        _intent_doc = yaml.safe_load(f) or {}
except OSError:
    _intent_doc = {}
if isinstance(_intent_doc, dict):
    identity_meta_orchestrator = (_intent_doc.get("meta_orchestrator_family") or "").strip()
    identity_author_single = (_intent_doc.get("deliverable_author_family") or "").strip()
    _list_raw = _intent_doc.get("deliverable_author_families") or []
    if isinstance(_list_raw, str):
        _list_raw = [_list_raw]
    if isinstance(_list_raw, list):
        for _f in _list_raw:
            if isinstance(_f, str) and _f.strip():
                identity_author_list.append(_f.strip())

entry = {
    "run_id": run_id,
    "dispatch_id": dispatch_id,
    "capture_id": capture_id,
    "deliverable_id": deliverable_id,
    "phase": phase,
    "round": int(round_str) if round_str else 1,
    "role": role,
    "family": family,
    "actual_executed_family": family,
    "provider": provider,
    "template_id": template_id,
    "template_version": template_version,
    "prompt_sha256": strip_sha_prefix(prompt_sha256),
    # Input-artifact provenance: in a CLI dispatch the bytes the
    # reviewer was given to assess ARE the prompt body. Adopters who
    # want a separate input artifact (e.g., the raw spec file under
    # review) can hand-edit the receipt or run a follow-up update.
    "input_artifact_sha256": strip_sha_prefix(prompt_sha256),
    "output_artifact_path": output_artifact_path,
    "output_artifact_sha256": strip_sha_prefix(output_artifact_sha256),
    "transcript_or_log_path": transcript_or_log_path,
    "stderr_path": stderr_path,
    "stderr_sha256": strip_sha_prefix(stderr_sha256),
    "started_at": started_at,
    "ended_at": ended_at,
    "exit_code": int(exit_code_str),
    "strict_p3_candidate": strict_str == "true",
    "provider_limited_fallback": fallback_str == "true",
    "dispatch_intent_path": dispatch_intent_path,
    "dispatch_result_path": dispatch_result_path,
}

# V2-I94 (Move 6, W0-L4): copy the OPTIONAL route_resolution_sha256 binding
# VERBATIM from the validated intent/result chain onto this receipt, only when
# present. This does NOT loosen any receipt-append predicate and does NOT
# create a receipt merely because the hash exists (the append gate — completed
# + exit_code == 0 — is unchanged; this only adds a key to an already-permitted
# receipt). The `sha256:` prefix is preserved: this is the frozen L4 content
# address, NOT a legacy digest field, so it is deliberately NOT routed through
# strip_sha_prefix(). Bound by content hash only; never derived from run_id.
if route_resolution_sha256_arg:
    entry["route_resolution_sha256"] = route_resolution_sha256_arg

# F34 (v1.7.0, Issue #18) — identity-split receipt fields. Optional;
# emitted only when the intent declares them.
if identity_meta_orchestrator:
    entry["meta_orchestrator_family"] = identity_meta_orchestrator
if identity_author_single:
    entry["deliverable_author_family"] = identity_author_single
# Always emit the list when at least one entry is present; dedupe and
# preserve order.
_combined_authors = []
_seen = set()
for _f in [identity_author_single] + identity_author_list:
    if _f and _f not in _seen:
        _combined_authors.append(_f)
        _seen.add(_f)
if len(_combined_authors) > 1:
    entry["deliverable_author_families"] = _combined_authors

# F36 (v1.7.0, Issue #17) — raw-transcript promotion + Gemini stderr-
# 429 shape-gating + artifact-source provenance. The dispatcher
# already recorded these on dispatch-result; the receipt re-records
# them so consumers reading only the receipt inventory get the same
# honest provenance.
if artifact_source and artifact_source != "worker_file":
    entry["artifact_source"] = artifact_source
if raw_transcript_sha256:
    entry["raw_transcript_sha256"] = strip_sha_prefix(raw_transcript_sha256)
if promoted_artifact_sha256:
    entry["promoted_artifact_sha256"] = strip_sha_prefix(promoted_artifact_sha256)
if recovery_caveat:
    entry["recovery_caveat"] = recovery_caveat
if gemini_429_caveat:
    entry["gemini_429_caveat"] = gemini_429_caveat

# Issue #129 (opt-in capture hygiene) — record the finalized-capture metadata
# and the committed-transcript hash on the receipt (env set by the dispatcher's
# finalization choke point). Present only when hygiene was applied; absent for
# legacy/default-off rows, which validate and verify unchanged. stderr_sha256
# above already binds the finalized stderr bytes; transcript_or_log_sha256 binds
# the committed transcript_or_log_path bytes (gzip bytes when compressed).
_ch_streams = {}
for _ch_key, _ch_raw in (
    ("transcript", os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_JSON", "")),
    ("stderr", os.environ.get("CAPTURE_HYGIENE_STDERR_JSON", "")),
):
    if _ch_raw:
        try:
            _ch_streams[_ch_key] = json.loads(_ch_raw)
        except (ValueError, TypeError):
            pass
if _ch_streams:
    entry["capture_hygiene"] = {"policy_version": 1, **_ch_streams}
_ch_transcript_sha = os.environ.get("CAPTURE_HYGIENE_TRANSCRIPT_SHA256", "")
if _ch_transcript_sha:
    entry["transcript_or_log_sha256"] = strip_sha_prefix(_ch_transcript_sha)

# S6a — attested third-party route receipts. Only emitted for the named
# GLM/Neuralwatt/OpenCode profile; advisory OpenCode routes never append
# strict receipts.
if opencode_attested_route_str == "1":
    _attested_model_id = ""
    if "/" in opencode_model_ref:
        _attested_model_id = opencode_model_ref.split("/", 1)[1]
    entry["execution_cli"] = "opencode"
    entry["model_id"] = _attested_model_id
    entry["serving_provider"] = opencode_serving_provider
    entry["wire_protocol"] = opencode_wire_protocol
    entry["evidence_trust_tier"] = opencode_evidence_trust_tier
    entry["opencode_model_ref"] = opencode_model_ref
    entry["opencode_provider_id"] = opencode_provider_id
    entry["opencode_base_url_env"] = opencode_base_url_env
    entry["opencode_api_key_env"] = opencode_api_key_env
    entry["endpoint_origin_redacted"] = True
    entry["endpoint_origin_hash"] = opencode_endpoint_hash
    entry["endpoint_origin_label"] = opencode_endpoint_label
    try:
        entry["command_env_redacted"] = json.loads(opencode_command_env_redacted_json)
    except (ValueError, TypeError):
        entry["command_env_redacted"] = {}
    try:
        entry["provider_config_redacted"] = json.loads(opencode_provider_config_redacted_json)
    except (ValueError, TypeError):
        entry["provider_config_redacted"] = {}
    entry["route_attestation_profile_id"] = route_attestation_profile_id
    try:
        _attestation_evidence = json.loads(route_attestation_evidence_json or "{}")
    except (ValueError, TypeError):
        _attestation_evidence = {}
    if isinstance(_attestation_evidence, dict) and _attestation_evidence:
        entry["route_attestation_evidence"] = _attestation_evidence

# F37 (v1.7.0, Issue #16) — parallel sibling-slot dispatch attestation.
if dispatch_batch_id:
    entry["dispatch_batch_id"] = dispatch_batch_id
if sequential_caveat_reason or sequential_caveat_timestamp:
    entry["sequential_dispatch_caveat"] = {
        "reason": sequential_caveat_reason,
        "timestamp": sequential_caveat_timestamp,
    }

if os.path.isfile(inventory_path):
    with open(inventory_path) as f:
        doc = yaml.safe_load(f) or {}
else:
    doc = {}

if not doc:
    doc = {"schema_version": 1, "deliverable_id": deliverable_id, "receipts": []}
elif doc.get("schema_version") not in (1, 2, 3):
    print(
        f"dispatch-family-review: refusing — inventory {inventory_path} schema_version={doc.get('schema_version')!r} (expected 1, 2, or 3)",
        file=sys.stderr,
    )
    sys.exit(1)
elif (doc.get("deliverable_id") or "").strip() != deliverable_id:
    print(
        f"dispatch-family-review: refusing — inventory.deliverable_id={doc.get('deliverable_id')!r} does not match dispatch deliverable_id={deliverable_id!r}",
        file=sys.stderr,
    )
    sys.exit(1)

receipts = doc.get("receipts") or []
# Uniqueness: (phase, role, family, round). Reject duplicate same-round
# dispatches; they're either a re-run that should bump `round` (use
# --round <n>) or a bug.
this_round = entry["round"]
key = (phase, role, family, this_round)
for existing in receipts:
    if not isinstance(existing, dict):
        continue
    ekey = (
        (existing.get("phase") or "").strip(),
        (existing.get("role") or "").strip(),
        (existing.get("family") or "").strip(),
        int(existing.get("round") or 1),
    )
    if ekey == key:
        print(
            f"dispatch-family-review: refusing — receipt already exists for {key}; pass --round <n> to bump or remove the prior entry",
            file=sys.stderr,
        )
        sys.exit(1)
superseded_run_ids = []
if this_round > 1:
    for existing in receipts:
        if not isinstance(existing, dict):
            continue
        ekey = (
            (existing.get("phase") or "").strip(),
            (existing.get("role") or "").strip(),
            (existing.get("family") or "").strip(),
        )
        if ekey != (phase, role, family):
            continue
        try:
            existing_round = int(existing.get("round") or 1)
        except (TypeError, ValueError):
            continue
        if existing_round >= this_round:
            continue
        if existing.get("superseded_by_run_id"):
            continue
        old_run_id = (existing.get("run_id") or "").strip()
        if not old_run_id:
            continue
        existing["superseded_by_run_id"] = run_id
        existing["superseded_at"] = ended_at
        existing["supersession_reason"] = f"redispatch round {this_round}"
        superseded_run_ids.append(old_run_id)
if superseded_run_ids:
    entry["supersedes_run_ids"] = superseded_run_ids
    entry["supersession_reason"] = f"redispatch round {this_round}"
receipts.append(entry)
doc["receipts"] = receipts

tmp = inventory_path + ".tmp"
try:
    os.unlink(tmp)
except FileNotFoundError:
    pass
fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
with os.fdopen(fd, "w") as f:
    yaml.safe_dump(doc, f, default_flow_style=False, sort_keys=False)
os.replace(tmp, inventory_path)
print(f"dispatch-family-review: appended receipt for ({phase}, {role}, {family}) to {inventory_path}")
PY

  rm -f "$inventory_lock"
  trap 'opencode_runtime_cleanup' EXIT
fi

# ---- summary --------------------------------------------------------

# Best-effort runtime-root cleanup, after capture-stable and after every
# capture-derived persistence write. Residue may remain.
opencode_runtime_cleanup

short_hash="${artifact_sha256#sha256:}"
short_hash="${short_hash:0:12}"

if [[ "$artifact_status" == "completed" ]]; then
  echo "dispatch-family-review: OK — $dispatch_id — artifact $(basename "$artifact_path") ($short_hash)"
  exit 0
else
  echo "dispatch-family-review: FAILED — $dispatch_id" >&2
  _shape_failure=0
  for p in "${problems[@]}"; do
    echo "    ↳ $p" >&2
    case "$p" in
      "F35 shape gate:"*|*"was not verdict-shaped"*) _shape_failure=1 ;;
    esac
  done
  # (v1.11.0+, issue #64 item 2) when the failure is shape-related,
  # NAME the expected shape so the operator fixes the prompt instead
  # of re-dispatching blind (two adopter re-dispatches lost to this).
  if [[ "$_shape_failure" -eq 1 || "$artifact_status" == "shape_invalid" ]]; then
    if [[ "$family" == "gemini" ]]; then
      print_expected_shape_contract require-h1
    else
      print_expected_shape_contract
    fi
  fi
  exit 1
fi
