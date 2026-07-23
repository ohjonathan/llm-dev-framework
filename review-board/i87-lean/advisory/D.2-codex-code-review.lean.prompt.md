# Advisory Code Review (LEAN) — i87-lean (#87), D.2 (round 2), codex

This is round 2 (D.2) of an advisory, provider-limited Board C. **Do NOT run any
commands, tests, or tool calls, and do NOT read files.** Review ONLY the excerpts below
(the change AFTER the B.1 corrections) and respond in **≤ 350 words**. Advisory only —
strict-P3 quorum is infeasible this session (Gemini certifying seat needs AGY ≥ 1.1.1;
only 1.0.8 present), so this certifies nothing.

**Reviewed target:** `d4851c5` (B.1 corrections applied on top of `f1439fa`). The slice
adds `prompt_mode: auto|full|agentic-lean`; `auto` derives lean for a Gemini/AGY
static-inspection seat (else full); a versioned renderer structurally swaps a delimited
execution-envelope region; dispatch binds the transmitted prompt to the derived mode and
records it advisory-only on the dispatch-result row.

At B.1 you (codex) raised 3 findings; the corrections below address them. Confirm the
corrections are sound and hunt for any NEW defect they introduce.

## Excerpt 1 — derive_prompt_mode AFTER F1 (normalization)

```python
def derive_prompt_mode(requested, *, family, via_agy, effective_cap):
    if requested not in VALID_MODES:
        raise UsageError(...)
    fam = (family or "").strip().lower()
    cap = (effective_cap or "").strip().lower() or None
    if requested == "full":            return "full", "override-full"
    if requested == "agentic-lean":    return "agentic-lean", "override-agentic-lean"
    if fam == "gemini" and via_agy and cap == "static-inspection":
        return "agentic-lean", "auto-gemini-agy-static-inspection"
    return "full", "auto-default-full"
```

## Excerpt 2 — dispatch guard AFTER F2 (mode bound to bytes, not just the stamp)

Runs after the evidence-cap gate, before provider execution; only when the intent
declared `prompt_mode`:

```sh
# ... derive applied mode from resolved family/via_agy/intent_cap (exit 64 if malformed) ...
# ... read renderer stamp from the transmitted canonical prompt (exit 1 if absent) ...
if [[ "$_pm_stamp_applied" != "$prompt_mode_applied" ]]; then exit 1; fi   # stamp vs derived
# F2: bind the applied mode to the ACTUAL bytes — a properly rendered prompt never
# retains a raw delimiter:
if grep -qF 'LLM-DEV:EXEC-ENVELOPE' "$canonical_prompt_abs"; then
  echo "... retains an unrendered EXEC-ENVELOPE delimiter ..." >&2; exit 1; fi
```

Recording (dispatch-RESULT row only, emitted only when the intent declared prompt_mode;
never on the lifecycle receipt; `verify-family-dispatch.sh` B9.1 enum-validates it,
field-presence-gated). Documented residual: the orchestrator that renders + dispatches is
trusted for the prompt bytes; the stamp+delimiter bind is an advisory-strength integrity
check against honest mis-renders / cap-strengthening mismatches, not a cryptographic byte
attestation.

## Assess (concise)
1. Do F1 (normalization) and F2 (byte bind) fully resolve your B.1 findings, or is there a residual gap?
2. Any NEW defect introduced by these corrections (e.g. normalization over-accepting, the grep bind false-positiving/negativing)?
3. Any remaining firewall or determinism concern in what's shown?

## Output
Write your verdict to the single artifact path `review-board/i87-lean/advisory/D.2-codex.verdict.md`
(you may also emit it to stdout; the orchestrator captures it).

## Verdict
First non-blank line under `## Verdict`: exactly one of `Approve`, `Request changes`,
`Reject`, `Concur`. Then ≤ 250 words.
