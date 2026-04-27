"""M5 (v1.4+) fixture — dispatch wrapper 429-detection + bounded
fallback-chain retry.

Reproduces the 429-detection regex and retry-bound logic in
scripts/dispatch-family-review.sh (invoke_cli_attempt + is_429_stderr
+ fallback loop) across seven scenarios:

  case 1: primary succeeds → no fallback triggered.

  case 2: primary non-zero exit but stderr does NOT match 429
          pattern → no fallback (generic CLI error is not a
          provider-capacity signal).

  case 3: primary stderr matches 429 but exit_code == 0 → no
          fallback (success is success; warning on stderr doesn't
          count).

  case 4: primary 429 + empty fallback_models chain → no retry;
          escalate.

  case 5: primary 429 + chain [model_a] + fallback succeeds →
          2 attempts total, final exit_code == 0, fallback_reason
          set to '429_on_primary_<primary>'.

  case 6: primary 429 + chain [model_a, model_b, model_c] → only
          first 2 candidates tried (bound = 2), ignoring the third.

  case 7: primary 429 + all fallbacks 429 → chain exhausted,
          fallback_reason set to '429_exhausted_after_<N>_fallbacks',
          final exit_code preserves last attempt's failure.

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


def is_429(stderr_text):
    """Port of is_429_stderr helper. Returns True iff stderr matches
    the 429 pattern (case-insensitive)."""
    return bool(M5_429_PATTERN.search(stderr_text or ""))


def simulate_dispatch(primary_exit, primary_stderr, fallback_models, fallback_outcomes):
    """Simulate the wrapper's attempt loop.

    Args:
        primary_exit: int exit code of primary CLI invocation.
        primary_stderr: str stderr of primary CLI invocation.
        fallback_models: list of candidate model ids (declared chain).
        fallback_outcomes: list of (exit_code, stderr) tuples — one per
            declared fallback, consumed in order until bound or success.

    Returns:
        dict with attempts: list of attempt dicts; fallback_reason:
        str; final_exit_code: int.
    """
    attempts = []
    fallback_reason = "none"

    # Primary attempt.
    attempts.append({
        "attempt": 1,
        "mode": "primary",
        "exit_code": primary_exit,
        "detected_429": is_429(primary_stderr),
    })
    final_exit = primary_exit

    # Fallback trigger: all three conditions must hold.
    if primary_exit == 0:
        return {"attempts": attempts, "fallback_reason": fallback_reason, "final_exit_code": final_exit}
    if not is_429(primary_stderr):
        return {"attempts": attempts, "fallback_reason": fallback_reason, "final_exit_code": final_exit}
    if not fallback_models:
        # 429 but no chain → escalate, reason stays 'none' in v1.3-
        # compatibility sense (no fallback attempted). Actually the
        # wrapper only sets fallback_reason when the loop runs; empty
        # chain skips the loop entirely so reason remains 'none'.
        return {"attempts": attempts, "fallback_reason": fallback_reason, "final_exit_code": final_exit}

    # Iterate bounded chain.
    fallback_reason = "429_on_primary_<primary>"
    n_fallbacks = min(len(fallback_models), MAX_FALLBACKS)
    success = False
    for i in range(n_fallbacks):
        if i >= len(fallback_outcomes):
            break  # test-setup error; but allow gracefully
        candidate = fallback_models[i]
        exit_code, stderr = fallback_outcomes[i]
        attempts.append({
            "attempt": i + 2,
            "mode": "fallback",
            "model_requested": candidate,
            "exit_code": exit_code,
            "detected_429": is_429(stderr),
        })
        if exit_code == 0 and not is_429(stderr):
            success = True
            final_exit = 0
            break

    if not success:
        fallback_reason = f"429_exhausted_after_{n_fallbacks}_fallbacks"
        # final_exit remains primary_exit (last non-zero) — in the
        # real wrapper the last attempt's raw files stay in place
        # and exit_code stays whatever the loop left it at.

    return {"attempts": attempts, "fallback_reason": fallback_reason, "final_exit_code": final_exit}


def main():
    failures = []

    # -------- case 1: primary succeeds --------
    r = simulate_dispatch(0, "ok\n", ["model_a"], [])
    if len(r["attempts"]) != 1:
        failures.append(f"case 1: expected 1 attempt (primary success); got {len(r['attempts'])}")
    if r["fallback_reason"] != "none":
        failures.append(f"case 1: fallback_reason should be 'none'; got {r['fallback_reason']!r}")
    if r["final_exit_code"] != 0:
        failures.append(f"case 1: final_exit_code should be 0; got {r['final_exit_code']}")

    # -------- case 2: non-zero exit, no 429 pattern --------
    r = simulate_dispatch(1, "Error: invalid argument\n", ["model_a"], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 2: expected 1 attempt (generic CLI error, not 429); got "
            f"{len(r['attempts'])}"
        )
    if r["fallback_reason"] != "none":
        failures.append(f"case 2: fallback_reason should be 'none'; got {r['fallback_reason']!r}")

    # -------- case 3: exit 0 but stderr mentions 429 --------
    # Real case: CLI wrote a warning about rate-limiting but the
    # dispatch succeeded. No fallback should trigger.
    r = simulate_dispatch(0, "warning: 429 on previous request, but this call succeeded\n", ["model_a"], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 3: expected 1 attempt (exit 0 is success; warning ignored); got "
            f"{len(r['attempts'])}"
        )

    # -------- case 4: 429 + empty chain --------
    r = simulate_dispatch(1, "Error: 429 Too Many Requests\n", [], [])
    if len(r["attempts"]) != 1:
        failures.append(
            f"case 4: expected 1 attempt (empty chain → no fallback); got "
            f"{len(r['attempts'])}"
        )

    # -------- case 5: 429 + 1-model chain + fallback succeeds --------
    r = simulate_dispatch(
        1,
        "Error: 429 Too Many Requests on gemini-3.1-pro-preview\n",
        ["gemini-2.5-flash"],
        [(0, "ok\n")],
    )
    if len(r["attempts"]) != 2:
        failures.append(
            f"case 5: expected 2 attempts (primary + 1 successful fallback); got "
            f"{len(r['attempts'])}"
        )
    if r["final_exit_code"] != 0:
        failures.append(f"case 5: expected final_exit_code 0 after successful fallback; got {r['final_exit_code']}")
    if not r["fallback_reason"].startswith("429_on_primary"):
        failures.append(f"case 5: fallback_reason should start with '429_on_primary'; got {r['fallback_reason']!r}")
    # Case 5 sub: verify primary attempt detected 429.
    if not r["attempts"][0]["detected_429"]:
        failures.append("case 5: primary attempt should record detected_429=True")

    # -------- case 6: 429 + 3-model chain → bounded at 2 --------
    r = simulate_dispatch(
        1,
        "RESOURCE_EXHAUSTED: quota exceeded\n",
        ["model_a", "model_b", "model_c"],
        [(1, "429 again\n"), (1, "429 again\n"), (0, "never reached\n")],
    )
    if len(r["attempts"]) != 3:
        failures.append(
            f"case 6: expected 3 attempts (primary + 2 fallbacks; model_c never "
            f"tried); got {len(r['attempts'])}"
        )
    # The third candidate must NOT appear in attempts.
    models_attempted = [a.get("model_requested") for a in r["attempts"] if a.get("mode") == "fallback"]
    if "model_c" in models_attempted:
        failures.append(
            f"case 6: 'model_c' must NOT be attempted (bound of 2); got "
            f"attempted={models_attempted}"
        )
    if models_attempted != ["model_a", "model_b"]:
        failures.append(
            f"case 6: expected fallbacks in order ['model_a', 'model_b']; got "
            f"{models_attempted}"
        )
    if "429_exhausted_after_2_fallbacks" not in r["fallback_reason"]:
        failures.append(
            f"case 6: fallback_reason should indicate 2-fallback exhaustion; got "
            f"{r['fallback_reason']!r}"
        )

    # -------- case 7: 429 + all fallbacks also 429 --------
    r = simulate_dispatch(
        1,
        "429 on primary\n",
        ["a", "b"],
        [(1, "429 also\n"), (1, "429 also\n")],
    )
    if r["final_exit_code"] == 0:
        failures.append(f"case 7: expected non-zero final_exit_code (all fallbacks 429); got {r['final_exit_code']}")
    if "exhausted" not in r["fallback_reason"]:
        failures.append(
            f"case 7: fallback_reason should indicate exhaustion; got "
            f"{r['fallback_reason']!r}"
        )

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

    if failures:
        print("M5 fallback-chain fixture: FAIL", file=sys.stderr)
        for f in failures:
            print(f"  ↳ {f}", file=sys.stderr)
        sys.exit(1)
    print(
        "M5 fallback-chain fixture: PASS — primary-success no-op, non-429 "
        "errors ignored, empty chain escalates, 1-fallback success promotes, "
        "2-fallback bound enforced (3rd never tried), chain exhaustion "
        "records reason, 429-regex anchored against digit-adjacent "
        "false-positives."
    )


if __name__ == "__main__":
    main()
