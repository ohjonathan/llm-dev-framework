# Codex Adversarial Review — v1.3.0 Framework Release (post-remediation)

**You are Codex, dispatched as the Adversarial reviewer of the `llm-dev-v1`
framework bundle's v1.3.0 release, post-remediation.** The dispatch uses
`scripts/dispatch-family-review.sh` (v1.3+ external family dispatch). You
execute in the repository checkout with shell + git + file access
(evidence cap: `direct-run`). Your verdict is one of six cross-family
inputs that will feed the canonical cross-family consolidation.

You are the ONLY Codex lens on this release. Codex does not run Peer or
Alignment here; the orchestrator will consolidate your output into the
Codex family verdict via orchestrator-consolidation.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.3.0`
- **Phase:** `spec` (release consolidation phase for the framework bundle)
- **Role:** `adversarial`
- **Family:** `codex`
- **Workspace:** `/Users/jonathanoh/johnny-os` (repository root)
- **Branch under review:** `frameworks/llm-dev-v1.3`
- **HEAD SHA pinned at author-time:** `533d9c38928ff95f649c44d9191c342ee4c79f78`
- **Bundle root:** `frameworks/llm-dev-v1/`
- **Default branch:** `main`
- **Evidence cap:** `direct-run` (you may claim any evidence class)
- **Model:** `o3`

## Scope — what you are reviewing

The full post-remediation v1.3.0 bundle at HEAD of `frameworks/llm-dev-v1.3`.
Total 77 commits on this branch vs `main`:

- **25 remediation commits** (range `216ba99..533d9c3`; the 5
  `remediation N/5` commits plus 20 follow-ups F1–F27 and doctrine/
  hardening fixes). These close every traversal / provenance /
  portability vector surfaced in 11 rounds of in-session Codex audits
  against v1.3.0 Phase 7's provider-simulation incident.
- **52 prior v1.3 scope commits** (range `cc81687..53d43cd`; the
  Phase 0–7 scope from the v1.3 build plan).

**Key surfaces to audit (you have shell + git access — read them
directly; do not re-read file content from this prompt):**

1. `frameworks/llm-dev-v1/scripts/dispatch-family-review.sh` (793
   lines) — the external-dispatch wrapper. Enforces provider allowlist,
   canonicalizes prompt / raw / artifact paths under
   `review-board/.prompts/`, `review-board/.raw/`, appends atomic
   result entries. Symlink-safe at every path component
   (F22+F25+F26+F27). Dispatch-id regex gate (F18).
2. `frameworks/llm-dev-v1/scripts/verify-family-dispatch.sh` (676
   lines) — the result-side verifier. Cross-checks intent × result ×
   verdict artifact + recomputes hashes. Symlink-walks every component
   (F26). Rejects `execution_provider` in verdict frontmatter (B8,
   absolute).
3. `frameworks/llm-dev-v1/review-board/_invalidated/provider-simulation/`
   — quarantine of the two Claude-produced "Gemini" verdicts from the
   original v1.3.0 Phase 7 incident. Verify the `status: invalidated`
   + `do_not_consolidate: true` frontmatter and the README.md
   provenance trail.
4. `frameworks/llm-dev-v1/templates/01-worker-session-contract.md` §
   Preconditions — mandatory `git ls-files` verification for
   orchestrator assertions.
5. `frameworks/llm-dev-v1/templates/02-phase-dispatch-handoff.md` §
   Dispatch provenance contract + § Ownership invariants (the
   normative schema reference).
6. `frameworks/llm-dev-v1/templates/06-meta-consolidator.md` §
   Pre-consolidation setup — the verify-family-dispatch.sh halt
   integration.
7. `frameworks/llm-dev-v1/playbook.md` § External family dispatch
   (v1.3+) — adopter-facing doctrine.
8. `frameworks/llm-dev-v1/review-board/v1.3.0-dispatch-intent.yaml` —
   the self-dogfood intent for this very review cycle.
9. `frameworks/llm-dev-v1/CHANGELOG.md` + `ROADMAP.md` — the v1.3.0
   release section.

**Scope-lock allowed paths for your write:**
```
frameworks/llm-dev-v1/review-board/v1.3.0-review-codex-adversarial.md
```

**No-touch paths:** everything else. Do NOT modify source, templates,
scripts, or other review artifacts. Do NOT run `git commit`. Write your
artifact and exit; the orchestrator stages + commits on your behalf
(Template 01 § Commit split by role, v1.3+).

**Implicit logs-path prohibition:** `docs/logs/` is implicitly no-touch
for review workers under v1.3.

## Focus — what the adversarial lens MUST stress here

The remediation's whole thesis is that v1.3.0 Phase 7 shipped one-family
provider coverage via Agent-tool Claude subagents with foreign labels.
Your job is to prove that is fully closed. Pre-declared failure
categories (per Template 05's Codex targeted-prompt pattern):

1. **Provider-mismatch bypass.** Paths by which the wrapper or verifier
   can be tricked into recording a non-real-Gemini-CLI run as a Gemini
   verdict. Includes: PATH hijacking, aliased binaries, symlink games at
   the CLI, argv redirection, script shims.
2. **Evidence-cap circumvention.** Paths by which a family capped at
   `static-inspection` can ship a verdict that effectively claims
   stronger evidence. Consider: in-body label mentions the scanner
   misses (F21 parity); frontmatter-vs-body divergence; per-line
   context escapes of the word-boundary regex; adopter-supplied
   `--evidence-cap` overrides (F6 — wrapper enforces STRENGTHEN-only,
   check actual path).
3. **Quarantine leakage.** Ways an `_invalidated/` artifact could re-
   enter consolidation (glob pattern miss; relative-path re-entry;
   symlink through `_invalidated/`; consolidator reading outside
   Template 06's § Pre-consolidation setup fence).
4. **Dispatch-result forgery.** Paths by which a hand-authored result
   entry could masquerade as a wrapper-produced one, OR a real wrapper
   entry could be retroactively modified. Consider: schema-by-
   convention only (no JSON schema); YAML append semantics; file-lock
   race; atomic-rename TOCTOU.
5. **Intent × result schema drift.** Cases where intent/result disagree
   on provider/CLI/model/artifact but the verifier passes anyway.
   Consider: `dispatch_method: orchestrator-consolidation` laundering
   (F3 — verifier honors intent, check exact branches); per-field
   mismatches; encoding normalization differences.
6. **Path traversal in intent.** Cases where a malformed
   `expected_artifact:` or `--result-file` value lets the wrapper or
   verifier write outside `review-board/`, overwrite a script, or read
   a file under `_invalidated/`. Covered by F18 / F19 / F22 / F23 /
   F25 / F26 / F27 — construct one adversarial input per vector and
   confirm rejection OR identify a gap.

For each category produce at least one row even if the finding is "no
issue surfaced in this category". Any blocker requires a reproduction —
actual command or grep + observed vs expected output — cited with
file:line (per Template 05 Evidence rule strict).

## The post-remediation context (for calibration)

The 11 rounds of Codex in-session audit closed (among others):

- F1: wrapper basename regex accepts real CLI names like
  `codex-aarch64-apple-darwin`, `gemini.js`.
- F6: `--evidence-cap` override can only STRENGTHEN.
- F12: verifier basename parity with wrapper.
- F13: provider_probe_hash format sanity + wrapper-owned field recompute.
- F18: dispatch_id regex `^[A-Za-z0-9._-]+$`.
- F19: `expected_artifact` canonicalized + boundary-checked
  pre-dispatch.
- F20: wrapper-captured paths anchored under `review-board/.prompts/`
  and `review-board/.raw/`.
- F21: evidence-label body scan now boundary-safe (word-boundary regex).
- F22: canonical prompt/raw/stderr paths are symlink-safe.
- F23: `--result-file` canonicalized + boundary-checked + suffix-
  enforced.
- F24: wrapper evidence scan parity with verifier.
- F25: leaf-level symlink check on `expected_artifact`.
- F26: per-component symlink check on `expected_artifact` (walks
  review-board → leaf).
- F27: per-component symlink check on `--result-file`.
- F3: `dispatch_method` authority is intent-only (no laundering).

Your job is to find what the 11 rounds missed — a novel class, a
reachability gap, a composition bug between fixes, a regression
introduced by remediation itself, or a doctrine↔implementation
divergence that still exists.

**Rule-reachability audit (v1.3+).** For each new validation rule
introduced by the remediation (every F-number above is a new rule),
construct ONE concrete adversarial input that reaches the rule
end-to-end. Unreachable rules are gifts to the adversary. List any
rules whose triggering inputs you could NOT construct in your
"Reachability gaps" sub-heading inside should-fix.

**Scope-audit pre-phase (v1.3+).** Before authoring findings, grep for
the primary identifiers — `dispatch-family-review`, `verify-family-
dispatch`, `dispatch-intent`, `dispatch-result`, `_invalidated`,
`execution_provider` — across the whole bundle and spot-check that
every callsite is consistent with the normative doctrine in Template
02 § Dispatch provenance contract.

**File-existence verification (v1.3+).** Before claiming any file or
section is absent, run `git branch --show-current && git rev-parse HEAD
&& git ls-files <path>` and cite the output.

## Verdict frontmatter rules (strict)

Your output MUST begin with YAML frontmatter matching Template 05's
scaffolding. REQUIRED fields (exact values for this dispatch):

```yaml
---
id: llm-dev-v1.3.0-spec-codex-adversarial
deliverable_id: llm-dev-v1.3.0
phase: spec
role: adversarial
family: codex
evidence_labels_used: [<subset of: direct-run, orchestrator-preflight, static-inspection>]
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. The verifier
(B8, absolute rule) FAILs on ANY presence of `execution_provider` in
verdict frontmatter. The field is reserved for wrapper-injected
provenance in v1.4+; in v1.3 the worker's body + frontmatter must be
silent on it. DO NOT write it — even a matching value fails.

**No `git commit`.** Write the artifact at the exact path below and
exit. Do NOT run `git commit`, `git add`, `git push`, or any other
orchestrator action. The orchestrator commits on your behalf.

## Output path (exact)

Write to exactly this path:

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-codex-adversarial.md
```

## Output scaffolding (mandatory)

Follow Template 05 § Output scaffolding exactly, plus the Codex
targeted-prompt pattern's Category column in § 8 tables:

```markdown
---
id: llm-dev-v1.3.0-spec-codex-adversarial
deliverable_id: llm-dev-v1.3.0
phase: spec
role: adversarial
family: codex
evidence_labels_used: []
status: completed
---

# Adversarial Review — llm-dev-v1.3.0 / spec / codex

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |

## 3. Diagram completeness attack
(Error paths described in prose but missing from state/sequence
diagrams are blocking — the v1.3.0 remediation is tool-centric, so
this section may be short; skip only if not applicable and say so.)

## 4. Edge case inventory

## 5. Security surface
(Attestation system attack surface: path traversal, symlink
manipulation, argv injection, race conditions on the lock file,
atomic-rename TOCTOU, hash collision evasion, provider-CLI spoofing.)

## 6. Blind-spot identification

## 7. Risk-assessment override
(The 11-round in-session Codex audit implicitly rated the system low-
risk at HEAD; prove that wrong if you can.)

## 8. Issues found

### Blocking (Critical)
Each blocker MUST include a reproduction (actual command or grep +
observed vs expected). Evidence must be `direct-run` or
`orchestrator-preflight`; `static-inspection` is should-fix or minor.

| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |

### Should-fix (Major)
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |

#### Reachability gaps
(Validation rules you could NOT exercise end-to-end with a concrete
input. Each gap is a latent exploit surface.)

### Minor
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |

## 9. Verdict
Approve | Needs Fixes | Re-scope

## 10. Notes
```

## Halt conditions (extending Template 01's adversarial entry)

- You cannot construct a failure hypothesis with a reproduction for a
  finding you believe is a blocker. Downgrade to should-fix under
  `static-inspection`; do not halt.
- The artifact under review is genuinely not executable in your
  environment AND no shared orchestrator state is available. Halt with
  a halt report at the artifact path (status: halted).
- Same-provider adversarial dispatch. N/A here — codex is provider-
  distinct from claude (the author family for the remediation) and from
  gemini (the other external reviewer).
- A file you read carries `status: invalidated` or `do_not_consolidate:
  true` frontmatter and is being cited as cross-family evidence. Halt —
  invalidated artifacts are quarantined for audit, not consumption.

## Final report

The frontmatter + scaffolded body above IS your final report. Emit it
at the output path. Keep your session focused on the 6 pre-declared
failure categories — breadth over depth, with one reproduction per
blocker.
