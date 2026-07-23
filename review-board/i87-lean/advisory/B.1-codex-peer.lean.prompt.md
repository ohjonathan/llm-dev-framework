# Advisory Peer Review (LEAN) — i87-lean (#87), B.1, codex — attempt 2

Your prior dispatch timed out on a full-review workload (the exact #87 failure mode).
This is a **lean** re-dispatch: **do NOT run any commands, tests, or tool calls, and do
NOT read files.** Review ONLY the three code excerpts pasted below (the load-bearing
logic of the change) and respond in **≤ 350 words**. Advisory only (strict-P3 quorum is
infeasible this session).

The change adds `prompt_mode: auto|full|agentic-lean`. `auto` derives lean for a
Gemini/AGY static-inspection seat, else full; a versioned renderer structurally swaps a
delimited execution-envelope region; dispatch binds the transmitted prompt to the derived
mode via an inert stamp and records it advisory-only on the result row.

## Excerpt 1 — derivation (scripts/_lib/prompt_render.py)

```python
def derive_prompt_mode(requested, *, family, via_agy, effective_cap):
    if requested not in VALID_MODES:
        raise UsageError(...)
    cap = effective_cap or None
    if requested == "full":
        return "full", "override-full"
    if requested == "agentic-lean":
        return "agentic-lean", "override-agentic-lean"
    if family == "gemini" and via_agy and cap == "static-inspection":
        return "agentic-lean", "auto-gemini-agy-static-inspection"
    return "full", "auto-default-full"
```

## Excerpt 2 — dispatch derive + stamp binding guard (scripts/dispatch-family-review.sh), runs after the evidence-cap gate, before provider execution

```sh
if [[ -n "$intent_prompt_mode" ]]; then
  _pm_via_agy=0; [[ "${gemini_via_agy_substrate:-0}" == "1" ]] && _pm_via_agy=1
  if ! _pm_derive_json="$(python3 .../prompt_render.py derive --prompt-mode "$intent_prompt_mode" \
      --family "$canonical_family" --via-agy "$_pm_via_agy" --evidence-cap "${intent_cap:-}")"; then
    echo "... invalid prompt_mode ..." >&2; exit 64; fi
  prompt_mode_applied="$(... json .prompt_mode_applied)"
  if ! _pm_stamp_json="$(python3 .../prompt_render.py stamp --prompt-file "$canonical_prompt_abs")"; then
    echo "... no renderer stamp ..." >&2; exit 1; fi
  _pm_stamp_applied="$(... json .prompt_mode_applied)"
  if [[ "$_pm_stamp_applied" != "$prompt_mode_applied" ]]; then
    echo "... binding mismatch ..." >&2; exit 1; fi
fi
```

## Excerpt 3 — result-row recording (advisory only) + verifier check

Recorded only when the intent declared prompt_mode (legacy rows unchanged); the fields are
on the dispatch-RESULT row only, never the lifecycle receipt; `verify-family-dispatch.sh`
B9.1 enum-validates them, field-presence-gated.

## Assess (concise)

1. Any input to `derive_prompt_mode` that yields the wrong mode (empty/None cap, casing)?
2. Does the stamp binding actually prevent a mode/bytes mismatch reaching the provider? Any hole?
3. Is the advisory-only firewall (result-row only, never receipt/evidence/trust) sound as shown?

## Verdict

First non-blank line under `## Verdict`: exactly one of `Approve`, `Request changes`,
`Reject`, `Concur`. Then ≤ 250 words of reasoning.
