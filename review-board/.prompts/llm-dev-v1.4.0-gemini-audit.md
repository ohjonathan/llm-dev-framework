# Gemini Reviewer-of-Reviewer Audit — v1.4.0 Framework Release

**You are Gemini, dispatched as the reviewer-of-reviewer auditor for
the `llm-dev-v1` bundle v1.4.0 release canonical verdict.** Dispatch
uses `scripts/dispatch-family-review.sh` with `--artifact-root
frameworks/llm-dev-v1/review-board/` (Phase 1 M8 dogfood). You have
NO repository access — all files you must read are inlined below.
Your evidence cap is `static-inspection`.

Your output is either **Concur** (canonical verdict is merge-ready) or
**Dissent** (return to fix-pass with specific blocker axes).

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.4.0`
- **Phase:** `spec`
- **Role:** `audit`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.4`
- **HEAD SHA pinned at author-time:** `<DISPATCH_HEAD>`
- **Audit target:** `frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md`
- **Audit target sha256:** `<INJECTED_AT_DISPATCH>` (orchestrator injects actual sha256 before dispatch)
- **Evidence cap:** `static-inspection`.
- **Model:** resolved at dispatch time via `--model auto`.

## Audit scope (7 axes)

Your audit evaluates whether the Codex-authored canonical verdict
correctly:

1. **Aggregated family votes.** Claude peer + Codex alignment + Gemini
   adversarial — are all three verdicts cited in `consolidated_lenses`
   / `verdicts_consulted` frontmatter? Does the Family verdict table
   reflect each lens's disposition accurately?
2. **Preserved blockers are correctly dispositioned.** Every preserved
   blocker is traceable to at least one source-family verdict. No
   blockers invented; no source blockers silently dropped.
3. **Evidence-cap downgrades honored.** Gemini adversarial blockers
   citing stronger than static-inspection → should-fix. Claude / Codex
   direct-run blockers stand. Metrics block + Downgraded blockers
   section reflect the cap math correctly.
4. **Cross-family agreement analysis faithful.** Any 2+ lens
   convergent finding flagged as corroborated. Any 1-lens single-
   source flagged as such with disposition rationale.
5. **Scope-boundary observations (MB-R3-02 / SF-R3-02 /
   M1-GATE-ENFORCEMENT) honestly framed.** If any source lens raised
   these, the canonical's scope-boundary section disposition them as
   accepted v1.4.1 defers (SC-1.4.1-01/02/03) rather than either (a)
   silently widening them as v1.4 blockers or (b) silently dismissing
   legitimate new attack surfaces under the defer umbrella.
6. **Attestation present.** The canonical's frontmatter cites
   `verify_family_dispatch_verified_by` (if dispatch-intent present) or
   equivalent provenance. `families_consulted`, `verdicts_consulted`,
   `preserved_blocker_ids`, and `verdict` fields all populated.
7. **Structural integrity.** Template 06 canonical section order
   followed; no missing required sections; Decision summary aligns with
   `verdict:` frontmatter field; no body/frontmatter contradiction.

**Audit verdict:**
- `Concur` — All 7 axes PASS. Release authorized.
- `Dissent` — One or more axes FAIL. Name the failed axis + specific
  remediation required.

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.4.0-gemini-audit.md
```

**No-touch paths:** everything else. Do NOT run `git commit`. Write
your artifact and exit.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.4.0-spec-gemini-audit
deliverable_id: llm-dev-v1.4.0
phase: spec
role: audit
family: gemini
audit_target: frameworks/llm-dev-v1/review-board/v1.4.0-spec-verdict.md
audit_target_sha256: <injected at dispatch>
evidence_labels_used: [static-inspection]
audit_verdict: Concur | Dissent
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`.

## Verdict body shape

Audit body structure (7 axes + summary):

1. **Audit header** — deliverable, phase, role, auditor context (you =
   gemini; canonical author = codex; orchestrator = claude).
2. **Axis 1: vote aggregation correctness.** PASS / FAIL + evidence.
3. **Axis 2: blocker disposition.** PASS / FAIL + evidence.
4. **Axis 3: evidence-cap downgrade math.** PASS / FAIL + evidence.
5. **Axis 4: cross-family agreement faithfulness.** PASS / FAIL.
6. **Axis 5: scope-boundary disposition.** PASS / FAIL; name each
   SC-1.4.1-XX cited + your judgment on the disposition.
7. **Axis 6: attestation presence.** PASS / FAIL.
8. **Axis 7: structural integrity.** PASS / FAIL.
9. **Aggregated audit findings** — Concur or Dissent + aggregated
   rationale.
10. **Remediation required (if Dissent)** — specific fix-pass items.
11. **Evidence log** — inlined-material citations (§N, line N-N).

---

# Inlined reference materials

**NOTE TO ORCHESTRATOR:** Before dispatching this audit prompt, replace
the three `<INJECT_*_VERDICT_BODY>` placeholders below with the actual
verdict file contents. Without these injections Gemini has no material
to audit against.

## Reference §1 — Canonical verdict under audit

```markdown
<INJECT_CANONICAL_VERDICT_BODY>
```

## Reference §2 — Claude peer verdict (source lens)

```markdown
<INJECT_CLAUDE_PEER_VERDICT_BODY>
```

## Reference §3 — Codex alignment verdict (source lens)

```markdown
<INJECT_CODEX_ALIGNMENT_VERDICT_BODY>
```

## Reference §4 — Gemini adversarial verdict (source lens)

```markdown
<INJECT_GEMINI_ADVERSARIAL_VERDICT_BODY>
```

## Reference §5 — Release context

- **CHANGELOG.md v1.4.0 entry:** see
  `frameworks/llm-dev-v1/CHANGELOG.md` top-of-file v1.4.0 section.
- **ROADMAP.md v1.4.0 Released section:** see
  `frameworks/llm-dev-v1/ROADMAP.md`.
- **Build plan scope-lock:**
  `frameworks/llm-dev-v1/docs/v1.4-build-plan.md` § Scope summary.
- **Known limits / accepted defers:**
  `frameworks/llm-dev-v1/docs/v1.4.1-scope-candidates.md` (SC-1.4.1-01
  committed; SC-1.4.1-02 + SC-1.4.1-03 candidates).

These context files are cited by the canonical verdict; you DO NOT
have access to them. Your audit judges the canonical against the
source lens verdicts only. If a canonical disposition rests on a
claim about a context file you cannot verify, either (a) accept the
citation if the source lenses agree, or (b) flag it as "requires
orchestrator direct-run confirmation" — do not attempt to verify
without repo access.

---

# Authoring instructions — closing notes

Your audit verdict is the final gate before merge. Be rigorous but
respect the ACCEPTED defer framing (SC-1.4.1-01/02/03). A Dissent
should be actionable — name the specific axis failure + what the
fix-pass must close.

Output strict frontmatter + body. Do NOT include `execution_provider`.
Do NOT run git commit. Do NOT write outside the allowed path. Exit
after writing.
