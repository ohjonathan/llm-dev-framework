# Advisory Verifier (LEAN) — i87-lean (#87), D.5 (round 3), codex

You are the **Verifier** (round 3, D.5) of an advisory, provider-limited Board C. **Do NOT
run any commands, tests, or tool calls, and do NOT read files.** Confirm — by static
inspection of the excerpts below — that the prior advisory findings are addressed by the
current code and introduce no regression. Respond in **≤ 350 words**. Advisory only —
strict-P3 quorum is infeasible this session (Gemini certifying seat needs AGY ≥ 1.1.1;
only 1.0.8 present); this certifies nothing.

**Reviewed target:** `5f82d3f` (B.1 + D.2 corrections applied).

## Findings to verify addressed

- **B.1-F1 / D.2-F1b** — case/whitespace + string-truthiness in `derive_prompt_mode`.
- **B.1-F2 / D.2-F2b** — mode↔bytes binding; the buggy byte-grep was reverted; trust
  boundary documented.
- **B.1-F3** — firewall (prompt_mode is dispatch-result-only, never receipt/evidence/trust).

## Excerpt 1 — derive_prompt_mode (final)

```python
def derive_prompt_mode(requested, *, family, via_agy, effective_cap):
    if requested not in VALID_MODES: raise UsageError(...)
    fam = (family or "").strip().lower()
    cap = (effective_cap or "").strip().lower() or None
    agy = via_agy is True or (isinstance(via_agy, str)
                              and via_agy.strip().lower() in ("1", "true", "yes"))
    if requested == "full":         return "full", "override-full"
    if requested == "agentic-lean": return "agentic-lean", "override-agentic-lean"
    if fam == "gemini" and agy and cap == "static-inspection":
        return "agentic-lean", "auto-gemini-agy-static-inspection"
    return "full", "auto-default-full"
```

## Excerpt 2 — dispatch guard (final; byte-grep reverted, stamp bind kept + trust boundary documented)

```sh
if [[ -n "$intent_prompt_mode" ]]; then
  # validate enum (exit 64) ; derive applied from resolved family/agy/cap
  # read renderer stamp from transmitted canonical prompt (exit 1 if absent)
  if [[ "$_pm_stamp_applied" != "$prompt_mode_applied" ]]; then exit 1; fi
  # Trust boundary (documented): stamp binding verifies the renderer's declared mode ==
  # the dispatch-derived mode; the orchestrator is trusted for prompt bytes; render()
  # itself fails closed on a surviving EXEC-ENVELOPE delimiter. Byte-digest attestation = future work.
fi
```

## Excerpt 3 — recording + verifier B9.1 (firewall)

Recorded on the dispatch-RESULT row only (`prompt_mode` / `prompt_mode_applied` /
`prompt_mode_reason`), emitted only when the intent declared prompt_mode (legacy rows
byte-unchanged). NOT on the lifecycle receipt. `verify-family-dispatch.sh` B9.1
enum-validates the three fields, field-presence-gated, and forbids the values leaking into
`evidence_labels_used`. Frozen-surface gate: capability / receipt / run-state / route
schemas + verifiers byte-unchanged vs base.

## Verify (concise)
1. Are B.1-F1/D.2-F1b, B.1-F2/D.2-F2b, and B.1-F3 each addressed by the current code as shown?
2. Any regression introduced by the corrections (normalization, the reverted grep, the recording)?
3. Is the residual (F2 byte-attestation as future work) honestly scoped, not a hidden gap?

## Output
Write your verdict to the single artifact path `review-board/i87-lean/advisory/D.5-codex.verdict.md`
(you may also emit it to stdout; the orchestrator captures it).

## Verdict
First non-blank line under `## Verdict`: exactly one of `Approve`, `Request changes`,
`Reject`, `Concur`. Then ≤ 250 words. (`Approve` if the findings are addressed and no
regression; this is an advisory verifier verdict — it certifies nothing.)
