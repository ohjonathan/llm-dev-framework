"""M5 (v1.4+) fixture — dispatch wrapper 429-detection + bounded
fallback-chain retry.

Reproduces the 429-detection regex, same-family fallback validation, and
retry-bound logic in
scripts/dispatch-family-review.sh (invoke_cli_attempt + is_429_stderr
+ verdict-shaped stdout classification + fallback loop) across eleven
scenarios, plus a non-Gemini transcript false-positive guard:

  case 1: primary succeeds → no fallback triggered.

  case 2: primary non-zero exit but stderr does NOT match 429
          pattern → no fallback (generic CLI error is not a
          provider-capacity signal).

  case 3: primary stderr matches 429, exit_code == 0, and stdout is
          verdict-shaped → no fallback; classify as recovered internal
          retry.

  case 4: primary stderr matches 429, exit_code == 0, and stdout is
          non-verdict → fallback fires when the chain exists.

  case 5: primary 429 + empty fallback_models chain → no retry;
          escalate.

  case 6: primary 429 + chain [gemini-2.5-flash] + fallback succeeds →
          2 attempts total, final exit_code == 0, fallback_reason
          set to '429_on_primary_<primary>'.

  case 7: primary 429 + chain [gemini-model-a, gemini-model-b,
          gemini-model-c] → only
          first 2 candidates tried (bound = 2), ignoring the third.

  case 8: primary 429 + all fallbacks 429 → chain exhausted,
          fallback_reason set to '429_exhausted_after_<N>_fallbacks',
          final exit_code preserves last attempt's failure.

  case 9: primary 429 + fallback exit 0 with a 429 marker but
          verdict-shaped stdout → fallback is accepted as a recovered
          internal retry, not chain exhaustion.

  case 10: cross-family fallback model literal is rejected before
           dispatch.

  case 11: long non-verdict stdout does not count as recovered 429
           output.

Pure-logic fixture — no subprocess, no tmp files. Ports the
normative check logic into Python to assert the same invariants.

Runs as a self-test under verify-all.sh.
"""

import re
import sys


# Same regex as invoke_cli_attempt's companion is_429_stderr. ERE
# anchored via grep -E in bash; Python's re with IGNORECASE matches
# the identical shape.
M5_429_PATTERN = re.compile(
    r"(^|[^0-9])429([^0-9]|$)|too many requests|rate.?limit|quota.?exceeded|RESOURCE_EXHAUSTED",
    re.IGNORECASE,
)
MAX_FALLBACKS = 2
SUBSTANTIVE_REVIEW = """---
id: fixture-review
status: completed
---

# Fixture Review

## Verdict

Approve

## Notes

""" + ("This is substantive review prose with specific findings and evidence. " * 80)
LONG_ERROR_STDOUT = " ".join(["Gemini provider error page without verdict frontmatter or heading."] * 260)


def is_429(stderr_text):
    """Port of is_429_stderr helper. Returns True iff stderr matches
    the 429 pattern (case-insensitive)."""
    return bool(M5_429_PATTERN.search(stderr_text or ""))


def attempt_detects_capacity_429(stderr_text, exit_code, family):
    return is_429(stderr_text) and (family == "gemini" or exit_code != 0)


def same_family_model(family, model):
    m = (model or "").strip().lower()
    if not m:
        return False
    if family == "gemini":
        return m.startswith("gemini-")
    if family == "claude":
        return m in {"opus", "sonnet", "haiku"} or m.startswith("claude-")
    if family == "codex":
        return m.startswith("codex") or m.startswith("gpt-") or re.match(r"^o[0-9]", m) is not None
    return False


def is_substantive_stdout(stdout_text):
    text = stdout_text or ""
    text = re.sub(r"^\s*```[a-zA-Z0-9_+-]*\s*\n", "", text, count=1)
    text = re.sub(r"\n\s*```\s*$", "\n", text)
    plain = re.sub(r"\s+", " ", text).strip()
    if not plain:
        return False
    nonempty = [line.strip() for line in text.splitlines() if line.strip()]
    if len(nonempty) <= 3 and len(plain) < 512:
        return False
    if nonempty and all(re.match(r"^(print\(|read_file\(|cat\s+)", line) for line in nonempty):
        return False
    has_frontmatter = text.lstrip().startswith("---") and re.search(r"\n---\s*\n", text)
    has_heading = bool(re.search(r"(?m)^#\s+\S", text))
    return has_frontmatter and has_heading and len(plain) >= 512


def simulate_dispatch(
    primary_exit,
    primary_stderr,
    fallback_models,
    fallback_outcomes,
    primary_stdout=SUBSTANTIVE_REVIEW,
    family="gemini",
):
    """Simulate the wrapper's attempt loop.

    Args:
        primary_exit: int exit code of primary CLI invocation.
        primary_stderr: str stderr of primary CLI invocation.
        fallback_models: list of candidate model ids (declared chain).
        fallback_outcomes: list of (exit_code, stderr[, stdout]) tuples
            — one per declared fallback, consumed in order until bound
            or success.

    Returns:
        dict with attempts: list of attempt dicts; fallback_reason:
        str; final_exit_code: int.
    """
    attempts = []
    fallback_reason = "none"
    wrapper_429_classification = "none"
    invalid_fallback_models = [m for m in fallback_models if not same_family_model(family, m)]
    if invalid_fallback_models:
        return {
            "attempts": attempts,
            "fallback_reason": fallback_reason,
            "final_exit_code": 64,
            "wrapper_429_classification": wrapper_429_classification,
            "fallback_model_error": invalid_fallback_models,
        }

    # Primary attempt.
    primary_detected_429 = attempt_detects_capacity_429(primary_stderr, primary_exit, family)
    primary_stdout_substantive = is_substantive_stdout(primary_stdout)
    attempts.append({
        "attempt": 1,
        "mode": "primary",
        "exit_code": primary_exit,
        "detected_429": primary_detected_429,
        "stdout_substantive": primary_stdout_substantive,
    })
    final_exit = primary_exit

    if primary_detected_429:
        if primary_exit == 0 and primary_stdout_substantive:
            wrapper_429_classification = "recovered-internal-retry"
        elif primary_exit == 0:
            wrapper_429_classification = "failed-exit0-non-substantive"
        else:
            wrapper_429_classification = "failed-nonzero"

    # Fallback trigger: 429 + declared chain + primary failure. For
    # Gemini, exit-0 with non-verdict stdout is treated as failure.
    if not primary_detected_429:
        return {
            "attempts": attempts,
            "fallback_reason": fallback_reason,
            "final_exit_code": final_exit,
            "wrapper_429_classification": wrapper_429_classification,
        }
    if primary_exit == 0 and primary_stdout_substantive:
        return {
            "attempts": attempts,
            "fallback_reason": fallback_reason,
            "final_exit_code": final_exit,
            "wrapper_429_classification": wrapper_429_classification,
        }
    if not fallback_models:
        if primary_exit == 0 and not primary_stdout_substantive:
            final_exit = 1
        return {
            "attempts": attempts,
            "fallback_reason": "429_no_fallback_models",
            "final_exit_code": final_exit,
            "wrapper_429_classification": wrapper_429_classification,
        }

    # Iterate bounded chain.
    fallback_reason = "429_on_primary_<primary>"
    n_fallbacks = min(len(fallback_models), MAX_FALLBACKS)
    success = False
    for i in range(n_fallbacks):
        if i >= len(fallback_outcomes):
            break  # test-setup error; but allow gracefully
        candidate = fallback_models[i]
        outcome = fallback_outcomes[i]
        exit_code, stderr = outcome[0], outcome[1]
        stdout = outcome[2] if len(outcome) > 2 else SUBSTANTIVE_REVIEW
        fallback_stdout_substantive = is_substantive_stdout(stdout)
        attempts.append({
            "attempt": i + 2,
            "mode": "fallback",
            "model_requested": candidate,
            "exit_code": exit_code,
            "detected_429": attempt_detects_capacity_429(stderr, exit_code, family),
            "stdout_substantive": fallback_stdout_substantive,
        })
        fallback_detected_429 = attempt_detects_capacity_429(stderr, exit_code, family)
        fallback_recovered_internal_retry = (
            family == "gemini"
            and exit_code == 0
            and fallback_detected_429
            and fallback_stdout_substantive
        )
        if exit_code == 0 and fallback_stdout_substantive and (
            not fallback_detected_429 or fallback_recovered_internal_retry
        ):
            success = True
            final_exit = 0
            wrapper_429_classification = "recovered-by-wrapper-fallback"
            break

    if not success:
        fallback_reason = f"429_exhausted_after_{n_fallbacks}_fallbacks"
        wrapper_429_classification = "failed-fallback-exhausted"
        final_exit = 1

    return {
        "attempts": attempts,
        "fallback_reason": fallback_reason,
        "final_exit_code": final_exit,
        "wrapper_429_classification": wrapper_429_classification,
    }


def main():
    failures = []

    # -------- case 1: primary succeeds --------
    r = simulate_dispatch(0, "ok\n", ["gemini-model-a"], [])
    if len(r["attempts"]) != 1:
        failures.append(f"case 1: expected 1 attempt (primary success); got {len(r['attempts'])}")
    if r["fallback_reason"] != "none":
        failures.append(f"case 1: fallback_reason should be 'none'; got {r['fallback_reason']!r}")
    if r["final_exit_code"] != 0:
        failures.append(f"case 1: final_exit_code should be 0; got {r['final_exit_code']}")

    # -------- case 2: non-zero exit, no 429 pattern --------
    r = simulate_dispatch(1, "Error: invalid argument\n", ["gemini-model-a"], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 2: expected 1 attempt (generic CLI error, not 429); got "
            f"{len(r['attempts'])}"
        )
    if r["fallback_reason"] != "none":
        failures.append(f"case 2: fallback_reason should be 'none'; got {r['fallback_reason']!r}")

    # -------- case 3: exit 0, stderr mentions 429, verdict-shaped stdout --------
    # Real case: gemini-cli internally retried after a 429 and produced
    # a usable verdict. No fallback should trigger.
    r = simulate_dispatch(0, "warning: 429 on previous request, but this call succeeded\n", ["gemini-model-a"], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 3: expected 1 attempt (recovered internal retry); got "
            f"{len(r['attempts'])}"
        )
    if r["wrapper_429_classification"] != "recovered-internal-retry":
        failures.append(
            f"case 3: expected recovered-internal-retry classification; got "
            f"{r['wrapper_429_classification']!r}"
        )

    # -------- case 4: exit 0, 429, non-verdict stdout + fallback succeeds --------
    r = simulate_dispatch(
        0,
        "429 RESOURCE_EXHAUSTED\n",
        ["gemini-2.5-flash"],
        [(0, "ok\n", SUBSTANTIVE_REVIEW)],
        primary_stdout="I have completed the review and written the report.\n",
    )
    if len(r["attempts"]) != 2:
        failures.append(
            f"case 4: expected fallback after exit-0/non-verdict 429; got "
            f"{len(r['attempts'])} attempts"
        )
    if r["wrapper_429_classification"] != "recovered-by-wrapper-fallback":
        failures.append(
            f"case 4: expected recovered-by-wrapper-fallback; got "
            f"{r['wrapper_429_classification']!r}"
        )

    # -------- case 5: 429 + empty chain --------
    r = simulate_dispatch(1, "Error: 429 Too Many Requests\n", [], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 5: expected 1 attempt (empty chain → no fallback); got "
            f"{len(r['attempts'])}"
        )

    # -------- case 6: 429 + 1-model chain + fallback succeeds --------
    r = simulate_dispatch(
        1,
        "Error: 429 Too Many Requests on gemini-3.1-pro-preview\n",
        ["gemini-2.5-flash"],
        [(0, "ok\n", SUBSTANTIVE_REVIEW)],
    )
    if len(r["attempts"]) != 2:
        failures.append(
            f"case 6: expected 2 attempts (primary + 1 successful fallback); got "
            f"{len(r['attempts'])}"
        )
    if r["final_exit_code"] != 0:
        failures.append(f"case 6: expected final_exit_code 0 after successful fallback; got {r['final_exit_code']}")
    if not r["fallback_reason"].startswith("429_on_primary"):
        failures.append(f"case 6: fallback_reason should start with '429_on_primary'; got {r['fallback_reason']!r}")
    # Case 6 sub: verify primary attempt detected 429.
    if not r["attempts"][0]["detected_429"]:
        failures.append("case 6: primary attempt should record detected_429=True")

    # -------- case 7: 429 + 3-model chain → bounded at 2 --------
    r = simulate_dispatch(
        1,
        "RESOURCE_EXHAUSTED: quota exceeded\n",
        ["gemini-model-a", "gemini-model-b", "gemini-model-c"],
        [(1, "429 again\n", ""), (1, "429 again\n", ""), (0, "never reached\n", SUBSTANTIVE_REVIEW)],
    )
    if len(r["attempts"]) != 3:
        failures.append(
            f"case 7: expected 3 attempts (primary + 2 fallbacks; model_c never "
            f"tried); got {len(r['attempts'])}"
        )
    # The third candidate must NOT appear in attempts.
    models_attempted = [a.get("model_requested") for a in r["attempts"] if a.get("mode") == "fallback"]
    if "gemini-model-c" in models_attempted:
        failures.append(
            f"case 7: 'gemini-model-c' must NOT be attempted (bound of 2); got "
            f"attempted={models_attempted}"
        )
    if models_attempted != ["gemini-model-a", "gemini-model-b"]:
        failures.append(
            f"case 7: expected fallbacks in order ['gemini-model-a', 'gemini-model-b']; got "
            f"{models_attempted}"
        )
    if "429_exhausted_after_2_fallbacks" not in r["fallback_reason"]:
        failures.append(
            f"case 7: fallback_reason should indicate 2-fallback exhaustion; got "
            f"{r['fallback_reason']!r}"
        )

    # -------- case 8: 429 + all fallbacks also 429 --------
    r = simulate_dispatch(
        1,
        "429 on primary\n",
        ["gemini-a", "gemini-b"],
        [(1, "429 also\n", ""), (1, "429 also\n", "")],
    )
    if r["final_exit_code"] == 0:
        failures.append(f"case 8: expected non-zero final_exit_code (all fallbacks 429); got {r['final_exit_code']}")
    if "exhausted" not in r["fallback_reason"]:
        failures.append(
            f"case 8: fallback_reason should indicate exhaustion; got "
            f"{r['fallback_reason']!r}"
        )

    # -------- case 9: fallback recovers internally after 429 --------
    r = simulate_dispatch(
        1,
        "429 on primary\n",
        ["gemini-2.5-flash"],
        [(0, "warning: 429 on previous request, retry succeeded\n", SUBSTANTIVE_REVIEW)],
    )
    if len(r["attempts"]) != 2:
        failures.append(
            f"case 9: expected 2 attempts (fallback recovered internally); got {len(r['attempts'])}"
        )
    if r["final_exit_code"] != 0:
        failures.append(f"case 9: expected final_exit_code 0 after recovered fallback; got {r['final_exit_code']}")
    if r["wrapper_429_classification"] != "recovered-by-wrapper-fallback":
        failures.append(
            f"case 9: expected recovered-by-wrapper-fallback; got {r['wrapper_429_classification']!r}"
        )

    # -------- case 10: cross-family fallback literal rejected --------
    r = simulate_dispatch(
        1,
        "429 on primary\n",
        ["claude-3-opus-20240229"],
        [],
    )
    if r.get("final_exit_code") != 64 or r.get("attempts"):
        failures.append(
            "case 10: expected cross-family fallback model to be rejected before dispatch; "
            f"got exit={r.get('final_exit_code')} attempts={r.get('attempts')}"
        )

    # -------- case 11: long non-verdict stdout is not recovered --------
    r = simulate_dispatch(
        0,
        "warning: 429 on previous request\n",
        [],
        [],
        primary_stdout=LONG_ERROR_STDOUT,
    )
    if r["wrapper_429_classification"] != "failed-exit0-non-substantive":
        failures.append(
            "case 11: expected long non-verdict stdout to remain failed-exit0-non-substantive; "
            f"got {r['wrapper_429_classification']!r}"
        )
    if r["final_exit_code"] != 1:
        failures.append(f"case 11: expected final_exit_code 1; got {r['final_exit_code']}")

    # -------- 429-regex boundary checks (false-positive prevention) --------
    # The regex anchors 429 with non-digit neighbors to prevent matches
    # on random substrings like "1429" or "42900". Validate.
    if is_429("HTTP 1429 extended status\n"):
        failures.append("429 regex: '1429' (preceded by digit) must NOT match")
    if is_429("Error 42900 custom\n"):
        failures.append("429 regex: '42900' (followed by digit) must NOT match")
    # But legitimate HTTP 429 forms MUST match.
    for positive in (
        "HTTP 429 Too Many Requests",
        "error code=429",
        "{\"status\": 429, \"message\": \"rate limit\"}",
        "status: 429",
        "quota-exceeded",
        "Rate-Limited: please retry later",
        "google.api_core.exceptions.ResourceExhausted: 429 RESOURCE_EXHAUSTED",
    ):
        if not is_429(positive):
            failures.append(f"429 regex: expected match for {positive!r}")

    # -------- non-Gemini exit-0 transcript false-positive guard --------
    r = simulate_dispatch(
        0,
        "review text mentions Gemini exit-0-on-429 as historical context\n",
        ["codex-fallback"],
        [],
        primary_stdout=SUBSTANTIVE_REVIEW,
        family="codex",
    )
    if r["attempts"][0]["detected_429"]:
        failures.append("non-Gemini exit-0 transcript mention of 429 must not count as provider-capacity")
    if r["wrapper_429_classification"] != "none":
        failures.append(
            f"non-Gemini exit-0 transcript mention should leave classification none; got {r['wrapper_429_classification']!r}"
        )

    if failures:
        print("M5 fallback-chain fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  ↳ {f}", file=sys.stderr)
        sys.exit(1)
    print(
        "M5 fallback-chain fixture: PASS — primary-success no-op, non-429 "
        "errors ignored, recovered-internal-retry classified, exit-0 "
        "non-verdict 429 falls back, empty chain escalates, "
        "1-fallback success promotes, 2-fallback bound enforced "
        "(3rd never tried), chain exhaustion records reason, fallback "
        "recovered-internal-retry promotes, cross-family fallback literals "
        "reject, long non-verdict stdout rejects, 429-regex anchored "
        "against digit-adjacent false-positives."
    )


if __name__ == "__main__":
    main()
