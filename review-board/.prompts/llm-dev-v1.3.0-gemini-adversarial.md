# Gemini Adversarial Review — v1.3.0 Framework Release (post-remediation)

**You are Gemini, dispatched as the Adversarial reviewer of the
`llm-dev-v1` framework bundle's v1.3.0 release, post-remediation.** The
dispatch uses `scripts/dispatch-family-review.sh` (v1.3+ external
family dispatch). You have NO repository access — the files you must
read are inlined below. Your evidence cap is `static-inspection`: you
cannot claim `direct-run` or `orchestrator-preflight` evidence. Every
blocker-grade finding will be auto-downgraded at consolidation unless
it carries direct-run/orchestrator-preflight evidence — which you by
design cannot produce. Self-downgrade proactively.

Your verdict is one of three Gemini lens outputs (peer / alignment /
adversarial) that will feed a separate Gemini family meta-consolidator
dispatch.

---

## Runtime facts

- **Deliverable:** `llm-dev-v1.3.0`
- **Phase:** `spec`
- **Role:** `adversarial`
- **Family:** `gemini`
- **Branch under review:** `frameworks/llm-dev-v1.3`
- **HEAD SHA pinned at author-time:** `533d9c38928ff95f649c44d9191c342ee4c79f78`
- **Evidence cap:** `static-inspection` (framework-default for gemini)
- **Model:** `gemini-2.5-flash`

## Scope — what you are reviewing

The v1.3.0 release at HEAD of `frameworks/llm-dev-v1.3` (post-
remediation). 77 commits on branch vs `main`:
- 25 remediation commits (`216ba99..533d9c3`)
- 52 prior v1.3 scope commits (`cc81687..53d43cd`)

Your lens is **Adversarial** — how does this fail? Core question:
What inputs break the dispatch-attestation system? What assumptions
are wrong? What security / regression / edge-case risks remain after
the 11 rounds of in-session Codex adversarial audit + F1–F27 fixes?

**Mandatory stance.** The author rated the remediation low-risk at
HEAD (implicit, by virtue of merging the 25 remediation commits with
Codex's sign-off across 11 rounds). **Prove them wrong.** An artifact
with zero adversarial findings after 11 rounds of prior audit either
means the system is genuinely tight, or you haven't attacked it hard
enough. Default to the latter.

**Family-diversity invariant (v1.2+).** You are Gemini (provider
`gemini`). The author family for the remediation is Claude (provider
`claude`). Provider-distinct, so you are a valid adversarial reviewer
under `manifest_version: 1.2.0+`.

**Evidence rule (strict).** An adversarial blocker MUST include a
reproduction. A failure hypothesis without reproduction is a
should-fix, not a blocker. Since your cap is `static-inspection`, you
CANNOT produce direct-run reproductions — every finding you produce
will fall into should-fix or minor by rule.

**Rule-reachability audit (v1.3+).** For each new validation rule the
remediation introduces (F1–F27 are new rules), construct ONE concrete
adversarial input that reaches the rule end-to-end. A rule that is
statically present but cannot be reached by any dispatched worker is
dead code AND a gift to the adversary. List rules whose triggering
inputs you could NOT construct in your "should-fix" section labeled
"Reachability gaps".

## Codex targeted-prompt pattern (v1.2+) — PRE-DECLARED FAILURE CATEGORIES

Audit these 6 categories (one finding per category even if "no issue
surfaced"):

1. **Provider-mismatch bypass.** Paths by which the wrapper or verifier
   can be tricked into recording a non-real-Gemini-CLI run as a Gemini
   verdict, or vice versa. PATH hijacking. Aliased binaries. Symlink
   games at the CLI (which the wrapper resolves via realpath but
   basename/stem check is separate). Shell function shadowing
   `command -v`. Argv redirection. Script shims that exec the real
   binary. The realpath+basename+stem triple-check is the v1.3.0
   incident guard — validate the triple's completeness.
2. **Evidence-cap circumvention.** Paths by which a family capped at
   `static-inspection` ships a verdict claiming stronger evidence.
   In-body label mentions the F21 word-boundary regex misses (Unicode
   zero-width join, punctuation neighbors, markdown fences, URL
   schemes containing `direct-run` literally). Frontmatter-vs-body
   divergence (F24 claims parity — verify by close reading).
   Per-line context escapes of the regex
   `(^|[^a-z0-9-])(direct-run|...)([^a-z0-9-]|$)`. Adopter-supplied
   `--evidence-cap` override (F6 says STRENGTHEN-only; validate the
   rank table direct-run=2 > orchestrator-preflight=1 >
   static-inspection=0 matches doctrine).
3. **Quarantine leakage.** Ways an `_invalidated/` artifact could
   re-enter consolidation. The verifier uses the string check
   `"/review-board/_invalidated/" in str(resolved).replace("\\", "/")`
   — construct a path that contains that substring but doesn't
   actually live under invalidated (hypothetically). Symlink through
   `_invalidated/` (F26 walks components — but the resolved real path
   is the check; what if the resolved path contains the substring
   coincidentally?). Glob patterns in Template 06 § Pre-consolidation
   setup — item 2 says exclude `_invalidated/**` but depends on the
   orchestrator remembering; is there a mechanical enforcement?
4. **Dispatch-result forgery.** Paths by which a hand-authored result
   entry masquerades as wrapper-produced. The verifier checks
   dispatch_method, family, role, execution_provider, execution_cli,
   model_id, resolved_executable_realpath (basename+stem),
   provider_probe_hash (format only, NOT recomputed — because
   --version output drifts across CLI releases). The probe hash is
   the one wrapper-owned field NOT recomputed by the verifier; is
   there a path to forge a result with a plausible-looking sha256 that
   passes `sha256:<64 hex chars>` format but has no real probe
   backing? The prompt/stdin/raw hashes ARE recomputed — forgery
   would require matching hashes + anchored paths.
5. **Intent × result schema drift.** Cases where intent/result
   disagree but the verifier passes. The `dispatch_method:
   orchestrator-consolidation` exception skips provider/CLI/executable
   checks — does it still enforce artifact presence + hash + frontmatter
   execution_provider-absent? F3 closes laundering (result claiming
   orchestrator-consolidation when intent declared external-cli and
   vice versa) — validate both branches of F3. Are there other
   dispatch_method values the verifier might silently accept?
   (Schema lists only `external-cli` | `orchestrator-consolidation`;
   what happens on unknown values?)
6. **Path traversal in intent.** Cases where a malformed
   `expected_artifact:` or `--result-file` lets the wrapper or
   verifier write outside `review-board/`, overwrite a script, or
   read a file under `_invalidated/`. F18 / F19 / F22 / F23 / F25 /
   F26 / F27 close specific vectors. Construct one adversarial input
   per vector — based on the doctrine alone — and argue whether the
   vector is actually closed. Particular attention: Windows path
   separator `\` vs POSIX `/`; URL-encoded `%2F`; NUL byte
   truncation; relative-path traversal (`../../`); absolute-path
   surprise (absolute expected_artifact under a different frameworks/
   tree).

## Scope-lock — your allowed write

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-adversarial.md
```

**No-touch paths:** everything else. Do NOT run `git commit`.

## Verdict frontmatter rules (strict)

```yaml
---
id: llm-dev-v1.3.0-spec-gemini-adversarial
deliverable_id: llm-dev-v1.3.0
phase: spec
role: adversarial
family: gemini
evidence_labels_used: [static-inspection]
status: completed
---
```

**FORBIDDEN in frontmatter:** `execution_provider`. DO NOT write it.

**Evidence-cap rule.** Every finding MUST carry `static-inspection`.
Self-downgrade blockers to should-fix — the meta-consolidator
auto-downgrades otherwise, and the verifier FAILs on any body mention
of a label above the cap (F21 + F24 word-boundary regex parity between
wrapper and verifier).

**No `git commit`.** Write artifact and exit.

---

# Reference materials (what you need to review without repo access)

1. `CHANGELOG.md` v1.3.0 section — what's shipping
2. `ROADMAP.md` v1.3.0 section — what was promised
3. `framework.md` §§ P3, P13 — normative doctrine
4. `playbook.md` § External family dispatch (v1.3+)
5. `templates/01-worker-session-contract.md` BEGIN/END — worker contract
6. `templates/02-phase-dispatch-handoff.md` § Dispatch provenance
   contract + Ownership invariants — normative schema (the attack
   surface definition)
7. `templates/06-meta-consolidator.md` § Pre-consolidation setup +
   Rules P5 — consolidator contract
8. `templates/05-review-board-adversarial.md` body — your role-specific
   wrapping template
9. `scripts/dispatch-family-review.sh` full summary — wrapper (attack
   surface)
10. `scripts/verify-family-dispatch.sh` full summary — verifier (attack
    surface)

---

## Reference §1 — CHANGELOG.md v1.3.0 section (abbreviated for adversarial focus)

```markdown
## v1.3.0 — Released TBD

**Must-ship (12 items, cross-source OR coherence-critical)** — all the
Phase 1-5 cluster items including file-existence verification preamble
(2.4), rule-reachability audit (5.12), framework-default evidence caps
(5.8). Cross-source = 2+ retros agreed.

**Should-ship (22 items).** Three of these are DECLARATIVE ONLY —
mechanical consumers deferred to v1.4: 1.6
`writes_files_non_interactively`, 5.11 `scope.allowed_path_patterns`,
5.13 `consolidation_mode` author-direct variant. Adversarial note:
these are shipping without a verifier — any doctrine-vs-code test
depends on reviewer discipline.

**v1.3.1 deferrals from Phase 7 review-board fix-pass.**
- CLAUDE-SF-8 sibling reciprocity check: schema + informational NOTE
  ship; mechanical verifier deferred.
- CLAUDE-SF-2 verify-verdict-frontmatter.sh: P13 Rule 2 downgraded
  from MUST to SHOULD with explicit enforcement-gap note. **Deferred
  to v1.4.** Adversarial-relevant: the v1.3 verify-family-dispatch.sh
  DOES check execution_provider absence (B8); but P13 Rule 2's
  self_review: true frontmatter tag is NOT mechanically checked.
- CLAUDE-SF-4 verify-gate-commands.sh fixture-mode wiring deferred.
- CLAUDE-SF-3 mechanical consumers for declarative-only v1.3 fields
  deferred to v1.4.

**v1.3.0 Phase 7 remediation (POST-REVIEW-BOARD, same branch, +25
commits).** Quarantine + dispatch-attestation system + F1-F27
hardening. The 11-round Codex audit is the author's claim of
completeness; you are the external adversarial lens that confirms or
dissents.
```

---

## Reference §2 — ROADMAP.md v1.3.0 section (abbreviated)

```markdown
## v1.3.0 — Released TBD

**Scope shipped.** 34 items Phase 1-5 (Phase 6 → v1.3.1).

**Phase 7 review board + remediation (POST-SCOPE).** Originally a
Claude-family-first 3-lens board. In-session orchestrator reported
"Codex family verdict landed" (no file on disk) and "Gemini 3-lens +
meta-consolidator complete" (all four outputs Claude-produced
subagents labeled family: gemini). Remediation on same branch
introduced the dispatch-attestation system + doctrine integration +
dogfood intent file + F1-F27 hardening via 11 rounds of in-session
Codex adversarial audit. The ROADMAP narrates this explicitly.

**Non-goals held.** No breaking schema changes, no schema renames, no
token removals.

**Exit criteria (pending this re-review).** The 6 external dispatches
(you are one of them) + the Gemini reviewer-of-reviewer audit produce
the committed provenance for the canonical cross-family verdict.
```

---

## Reference §3 — framework.md § P3 (Model diversity — strict)

```markdown
### P3 — Model diversity (strict)

≥3 non-author families per review board. Author excluded. ≤1 role per
family per phase. Single-role sessions (P10). No degraded modes.

**Fast-path exception (v1.2+).** Unanimous + no-conflicts → orchestrator
MAY author canonical verdict directly.

**Adversarial-family invariant (v1.2+).** adversarial family MUST NOT
share provider with author family. Provider = first hyphen segment
(`claude-opus` + `claude-sonnet` share `claude`).

**Framework-default evidence caps (v1.3+).** Missing explicit cap +
shell/git/test_runner false → implicit static-inspection. Gemini
typically lands here by default.

**Reviewer-family unavailability ladder (v1.3+).** Three-tier:
fall-through (1h) → halt (24h) → documented 3-lens + supplementary.
```

---

## Reference §4 — framework.md § P13 (Self-review caveats)

```markdown
### P13 — Self-review caveats (v1.3+)

Family serving >1 role on same artifact lifecycle → self-review caveat
MUST be declared in manifest self_review_caveats[]. D.4 fix-author
EXCLUDED from overlap detection.

**Enforcement.**
1. manifest self_review_caveats[] declaration MUST (verify-p3.sh).
2. verdict artifact frontmatter self_review: true SHOULD — downgraded
   from MUST because `verify-verdict-frontmatter.sh` deferred to v1.4.
   **ADVERSARIAL: this is a declared enforcement gap in v1.3.**
3. D.4 fix-author = D.5 verifier → D.5 MUST include ≥1 non-self-
   review verifier with test_runner: true.
```

---

## Reference §5 — playbook.md § External family dispatch (v1.3+)

```markdown
## External family dispatch (v1.3+)

**Agent tool runs Claude only.** Agent subagent with `family: gemini`
or `family: codex` produces Claude output with foreign labels. P3
violated silently. v1.3.0 Phase 7 incident: ~457K tokens burned
before detection; 2 fake Gemini verdicts + asserted-missing Codex.

**External wrapper for non-Claude families:**

1. Write dispatch-intent.yaml (schema in Template 02).
2. Commit BEFORE launching workers.
3. `bash scripts/dispatch-family-review.sh --family <fam> ...`.
   Workers MAY NOT hand-author result; orchestrators commit
   wrapper-produced file but MAY NOT compose from memory.
4. Before consolidation: `bash scripts/verify-family-dispatch.sh
   --require-complete`. Template 06 halts on mismatch.

**Caps enforced at verification, not consolidation.** v1.3+ verdicts
fail hard at verification; Template 06 still auto-downgrades over-cap
for pre-v1.3 artifacts.

**Claude family continues Agent-tool dispatch unchanged.**
```

---

## Reference §6 — templates/01-worker-session-contract.md (BEGIN/END + Preconditions)

```markdown
## Preconditions (binding, v1.3+)

Before any action relying on an orchestrator assertion:
- "Family X verdict landed at P" → `git ls-files P`. Absent → HALT.
  (Not `test -f P` — symlinks resolve out of tree.)
- "Family X is external-CLI dispatched" → result entry MUST exist
  with status: completed + artifact_sha256 + evidence_cap_violations:0.
- Unverifiable → HALT rather than proceed on assumed state.

## BEGIN WORKER SESSION CONTRACT

Identity / Scope lock / Evidence discipline / Commit discipline per
dispatch preamble.

**Commit split by role (v1.3+).** Review-phase workers DO NOT run
`git commit`. Orchestrator commits on their behalf.

**Implicit logs-path prohibition.** docs/logs/ implicitly no-touch
for review-phase workers.

**Anti-collapse stanza.** You are the worker. Orchestrator is
forbidden to author this artifact. If you need orchestration, halt.

## END WORKER SESSION CONTRACT
```

---

## Reference §7 — templates/02-phase-dispatch-handoff.md § Dispatch provenance contract + Ownership invariants

```markdown
## Dispatch provenance contract (v1.3+)

**dispatch-intent.yaml fields per dispatch:**
dispatch_id, family, role, review_mode, expected_provider,
expected_cli, expected_model, expected_artifact, evidence_cap,
dispatch_method, status.

**dispatch-result.yaml fields per entry:**
dispatch_id, family, role, execution_provider, execution_cli,
resolved_executable, resolved_executable_realpath, cli_version,
provider_probe_hash (sha256:<64hex>), model_id,
command_argv_redacted, prompt_path (review-board/.prompts/<id>.md),
prompt_sha256, stdin_path (codex only else null), stdin_sha256,
exit_code, started_at, ended_at, raw_output_path
(review-board/.raw/<id>.raw.txt), raw_output_hash, evidence_cap,
evidence_labels_used, evidence_cap_violations (MUST be 0),
artifact_path, artifact_sha256, status, dispatch_method.

### Ownership invariants (do not violate)

- Orchestrator owns intent.
- Wrapper owns result. Never hand-authored.
- Worker owns verdict body + frontmatter. MAY NOT write
  `execution_provider` in verdict frontmatter (reserved for v1.4
  wrapper-injected provenance). In v1.3, MUST be absent.
  verify-family-dispatch.sh FAILS on ANY presence (no warn-only).
- Result portability: repo-relative paths for prompt/stdin/raw;
  realpath is host-local with portable checks by default
  (basename+stem).
- **No simulation.** Wrapper refuses `--family gemini` when `command
  -v gemini` resolves to binary with stem != gemini.

### Orchestrator-consolidation exception

Single-lens consolidation may be orchestrator-produced (no CLI
dispatch). Declare `dispatch_method: orchestrator-consolidation` in
both intent and result. Verifier SKIPS provider/CLI/executable
checks on these, but STILL enforces artifact presence + hash +
verdict frontmatter execution_provider-absent.
```

---

## Reference §8 — templates/06-meta-consolidator.md § Pre-consolidation setup + Rules P5

```markdown
**Rules (P5).**
1. Preserve supported blockers.
2. Downgrade unsupported. Evidence-cap rule: exceeded cap →
   auto-downgrade regardless of reproduction.
3. Separate contradictions; halt on unresolvable fact disagreement.
4. Separate should-fix from merge blockers.
5. Consensus is evidence, not arithmetic.
6. Forbidden to author the deliverable artifact.
7. Canonical artifact protection.

## Pre-consolidation setup (v1.3+)

1. `bash scripts/verify-family-dispatch.sh --require-complete`. Any
   FAIL → HALT.
2. Exclude review-board/_invalidated/**.
3. Verdict count = non-orch-consolidation intent entries + Agent-tool
   Claude.

**Halt conditions (adversarial-relevant).**
- verify-family-dispatch.sh FAIL → HALT.
- invalidated or do_not_consolidate: true frontmatter → HALT.
- Two verdicts contradict on fact unresolvable by direct inspection
  → HALT.
- Blocker without evidence raised by ≥2 families → downgrade to
  should-fix (NOT halt).
```

---

## Reference §9 — templates/05-review-board-adversarial.md (your role-specific wrapping template)

```markdown
# Adversarial Review Meta-Prompt (Lens: "How does this fail?")

## BEGIN ADVERSARIAL REVIEW

**Your role.** Adversarial reviewer for <DELIVERABLE_ID> at phase
<PHASE_ID>, family <FAMILY>. Lens is failure.

**Family-diversity invariant (v1.2+).** Must differ in provider from
author. You (gemini) vs claude author → valid.

**Core question.** How does this fail? What inputs break it? What
assumptions are wrong? What security / regression / edge-case risks?

**Mandatory stance.** Default skeptical. Author rated this low-risk;
prove them wrong. Zero adversarial blockers = either sharp adversary
(rare) or insufficient stress (common).

**What to look for.**
- Inputs the author did not consider.
- Race conditions, reentrancy, concurrent-state hazards.
- Regression risks.
- Security: authN, authZ, injection, unsafe defaults, secret
  exposure, path traversal.
- Scope creep / scope regression.
- Mutation of shared state.
- Diagram and prose disagreeing on error paths.

**What is NOT your lens.**
- Clarity / design taste → Peer.
- Compliance → Alignment.

**Evidence rule (strict).** Blocker MUST include reproduction.
Hypothesis without reproduction → should-fix, not blocker. If you
cannot construct reproduction, label static-inspection and place in
should-fix or minor.

**Evidence cap (v1.2+).** Your family cap is the maximum evidence
class for blocker findings. Gemini cap = static-inspection → ALL
findings go in should-fix or minor, not blockers. Template 06
auto-downgrades over-cap anyway; pre-declare correctly to avoid
reactive review.

**Codex targeted-prompt pattern (v1.2+).** Apply sparingly-read file
list + pre-declared failure categories + classified output. Add
Category column to blocker/should-fix/minor tables.

**Rule-reachability audit (v1.3+).** For each new validation rule,
construct ONE concrete adversarial input reaching rule end-to-end.
Unreachable rules in should-fix "Reachability gaps".

**Output scaffolding (mandatory):**

```markdown
---
id: <DELIVERABLE_ID>-<PHASE_ID>-<FAMILY>-adversarial
deliverable_id: <DELIVERABLE_ID>
phase: <PHASE_ID>
role: adversarial
family: <FAMILY>
evidence_labels_used: []
status: completed | halted
---

# Adversarial Review — <DELIVERABLE_ID> / <PHASE_ID> / <FAMILY>

## 1. Assumption attack
| Assumption | Why it might be wrong | Impact if wrong |

## 2. Failure mode analysis
| Failure | How it happens | Would we notice? |

## 3. Diagram completeness attack

## 4. Edge case inventory

## 5. Security surface

## 6. Blind-spot identification

## 7. Risk-assessment override

## 8. Issues found

### Blocking (Critical)
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |

### Should-fix (Major)
| ID | Category | Description | Location | Evidence | Reproduction | Observed vs expected | Suggested action |

#### Reachability gaps

### Minor

## 9. Verdict
Approve | Needs Fixes | Re-scope

## 10. Notes
```

## END ADVERSARIAL REVIEW
```

---

## Reference §10 — scripts/dispatch-family-review.sh (full normative behavior)

```bash
#!/usr/bin/env bash
# dispatch-family-review.sh — v1.3+ external family dispatch wrapper.
# 793 lines. This is the PRIMARY ATTACK SURFACE of the dispatch-
# attestation system.
#
# Exit codes: 0 OK; 1 dispatch failure; 2 prereq missing; 64 arg error.
#
# Normative behaviors in full — critical for adversarial audit:
#
# 1. Args: --family (codex|gemini|claude), --lens, --prompt-file,
#    --model, --dispatch-id, --artifact-path, --intent-file,
#    --result-file. Optional: --cli-binary (test override),
#    --evidence-cap (STRENGTHEN-only).
#
# 2. Dispatch_id regex ^[A-Za-z0-9._-]+$ (F18). Rejects e.g.
#    `../../playbook`, `foo/bar`, `foo bar`, `foo$`.
#
# 3. Canonical dirs: review-board/.prompts/ + review-board/.raw/. F22:
#    refuse if either dir is itself a symlink (mkdir -p would follow
#    symlink). Prompt copied into review-board/.prompts/<id>.md
#    (rm -f before cp removes pre-existing symlink at canonical path).
#    F22: refuse if canonical prompt ends up as symlink post-cp
#    (defense-in-depth for use-as-is branch).
#
# 4. Prereqs: python3 + pyyaml. Absence → exit 2.
#
# 5. CLI resolution:
#    expected_cli := --family
#    resolved_exec := (cli_binary_override OR `command -v <cli>`)
#    resolved_realpath := os.path.realpath(resolved_exec)
#    realpath_base := basename(resolved_realpath)
#    allow_re := ^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$
#    realpath_base !~ allow_re → exit 1
#    stem := (substring before first '.' or '-')
#    stem != --family → exit 1 (v1.3.0 incident guard)
#
# 6. Intent cross-check: intent.dispatches[].dispatch_id match;
#    intent.family == --family, intent.expected_cli == --family,
#    intent.expected_model == --model, intent.expected_artifact ==
#    --artifact-path. Mismatch → exit 1. Outputs intent.evidence_cap
#    for later.
#
# 7. Artifact-path canonicalization (F19+F25+F26):
#    resolve rel/abs: 'frameworks/' → repo_root; 'review-board/' →
#    $bundle; absolute → Path(...); else → $bundle/...
#    F26: walk rb_lexical (=$bundle/review-board) → every part of
#    rel_parts; ANY component islink → exit 1 (SYMLINK).
#    resolved := p.resolve()
#    review_board_root := rb_lexical.resolve()
#    resolved not relative_to review_board_root → exit 64 (OUTSIDE).
#    '/review-board/_invalidated/' in resolved → exit 64
#    (INVALIDATED).
#
# 8. --result-file canonicalization (F23+F27): same pattern.
#    parent := p.parent.resolve() (file may not exist yet).
#    parent not relative_to review_board_root → exit 64 (OUTSIDE).
#    INVALIDATED → exit 64.
#    Suffix MUST be -dispatch-result.yaml → else exit 64 (WRONGSUFFIX).
#    F27: symlink at any component → exit 1.
#
# 9. --evidence-cap override (F6):
#    rank := {direct-run: 2, orchestrator-preflight: 1, static-inspection: 0}
#    intent_cap absent → rank 2 (no cap = anything).
#    override rank > intent rank → exit 64 (weakens, refused).
#    override valid → intent_cap = override.
#
# 10. Provider probe:
#     probe_out := <resolved_realpath> --version 2>&1 || true
#     cli_version := first line
#     provider_probe_hash := sha256:<hash of probe_out>
#
# 11. CLI invocation (set +e around):
#     raw_stdout := review-board/.raw/<id>.raw.txt
#     raw_stderr := review-board/.raw/<id>.stderr.txt
#     F22: rm -f both before redirect (bash `>` follows symlinks).
#     codex: `<realpath> exec --full-auto --model <model> -` (prompt
#       via stdin; F2).
#     gemini: `<realpath> -p "<prompt-body>" -m <model>` (stdout →
#       raw; wrapper later strips ``` fences, writes artifact).
#     claude: `<realpath> --permission-mode bypassPermissions
#       --add-dir <bundle/..> -p "<prompt-body>" --model <model>`.
#     exit_code captured.
#
# 12. Artifact handling:
#     gemini: wrapper reads raw, strips optional leading + trailing
#       ``` fences, writes resolved_artifact.
#     codex/claude: CLI expected to write artifact.
#     F7 stale-artifact: if gemini exception not applicable AND
#       exit_code=0 AND artifact file exists AND artifact_mtime <
#       started_epoch → artifact_status := failed (CLI didn't write).
#
# 13. Hashing: raw_output_hash, artifact_sha256, prompt_sha256 —
#     sha256 of file contents with sha256: prefix.
#
# 14. Evidence-cap post-scan:
#     IF intent_cap set:
#       fm := frontmatter dict, body_labels := set()
#       for each line in artifact text, lowercase:
#         for each label in (direct-run, orchestrator-preflight, static-inspection):
#           if re.search(rf"(^|[^a-z0-9-]){label}([^a-z0-9-]|$)", low):
#             body_labels.add(label)
#       labels := fm[evidence_labels_used] | body_labels
#       violations := count(l in labels where rank[l] > rank[cap])
#     violations > 0 → artifact_status = failed.
#     (F21 body scan, F24 parity with verifier.)
#
# 15. Atomic result append:
#     PID-lock on result_file.lock (50 attempts, 0.1s each; dead-
#     owner cleanup via kill -0).
#     Load result_file as yaml if exists.
#     Filter out any prior entry with same dispatch_id (idempotent
#     retry).
#     Append new entry.
#     tmp := result_file + ".tmp"
#     unlink tmp if exists (removes symlink itself, not target).
#     os.open(tmp, O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW) — refuses
#       pre-existing tmp or pre-existing symlink.
#     yaml.safe_dump(doc, fd).
#     os.replace(tmp, result_file) — atomic POSIX rename; does NOT
#       follow symlink at destination.
#
# 16. Output: `dispatch-family-review: OK — <id> — artifact <basename>
#     (<12-char-hash>)` on success. Exit code reflects
#     artifact_status.
```

---

## Reference §11 — scripts/verify-family-dispatch.sh (full normative behavior)

```bash
#!/usr/bin/env bash
# verify-family-dispatch.sh — cross-verifier. 676 lines. SECONDARY
# ATTACK SURFACE: if the wrapper's guard slips, the verifier is the
# last fence before consolidation.
#
# Exit codes: 0 OK / 1 FAIL / 2 prereq missing.
#
# Modes: --allow-pending (default; verify-all.sh) | --require-complete
# (Template 06 pre-consolidation gate).
#
# Normative behaviors in full — critical for adversarial audit:
#
# Discovery: iterate ALL review-board/*-dispatch-intent.yaml (F8 +
# F16 sort -V). Zero intents → exit 0 (verify-all green for non-
# adopters). Python payload runs per intent file; rc_overall = max.
#
# ALLOW_RE = ^(codex|gemini|claude)(\.(js|mjs|cjs|py|exe)|-[A-Za-z0-9._-]+)?$ (F12)
# PROBE_HASH_RE = ^sha256:[a-f0-9]{64}$
# DISPATCH_ID_RE = ^[A-Za-z0-9._-]+$ (F18)
#
# INTENT PARSE:
# - load yaml; dispatches list required non-empty → exit 1.
# - every dispatch_id match DISPATCH_ID_RE → else exit 1.
# - no duplicate dispatch_ids.
# - every intent.expected_artifact:
#     resolve_artifact_path → lexical Path.
#     F26 first_symlink_component(lexical, rb_lexical): walk rb →
#       every rel component; any islink → exit 1 (SYMLINK).
#     resolved.relative_to(review_board_root) → exit 1 if ValueError.
#
# RESULT LOAD (if file exists):
# - dispatch_id regex + no duplicates + no orphans (each result.id
#   in intent).
#
# PER-DISPATCH:
# res = results_by_id.get(did).
#
# A. Missing result:
#    intent.status=completed → FAIL HARD (provenance lie) regardless
#      of mode.
#    require-complete → FAIL.
#    allow-pending → INFO.
#
# B. Present result:
#    res_status terminal required (completed|failed) → else FAIL/INFO.
#    res_status=failed → FAIL.
#    is_orch_consolidation := (intent.dispatch_method ==
#      'orchestrator-consolidation').
#    res_method := res.get('dispatch_method', 'external-cli').
#    F3: external-cli intent + res_method != external-cli → FAIL
#      (close laundering).
#    F3: orch-consolidation intent + res_method != orch-consolidation
#      → FAIL.
#    res.family != intent.family → problem (F13).
#    res.role != intent.role → problem.
#    NOT orch-consolidation:
#      execution_provider != expected_provider → problem.
#      execution_cli != expected_cli → problem.
#    model_id != expected_model → problem.
#    artifact_path != expected_artifact → problem.
#    resolved_artifact = resolve_artifact_path(bundle, artifact_path).
#    F26 first_symlink_component(resolved_artifact, rb_lexical) →
#      problem if any symlink.
#    elif not is_file → problem 'not on disk'.
#    else:
#      resolved_real = resolved_artifact.resolve().
#      resolved_real not relative_to review_board_root → problem.
#      '/review-board/_invalidated/' in resolved_real path → problem.
#      actual_hash := sha256_file(resolved_artifact).
#      claimed_hash := res.artifact_sha256.
#      empty or mismatch → problem.
#      parse_verdict_frontmatter(path):
#        fm := frontmatter dict.
#        body_labels := set via F21 word-boundary regex (same as F24
#          wrapper parity).
#      B8 ABSOLUTE: 'execution_provider' in fm → problem (no
#        warn-only path).
#      Evidence-cap post-scan (non-orch-consolidation with intent_cap):
#        all_labels := fm[evidence_labels_used] | body_labels.
#        over_cap := any label with rank > cap rank.
#        over_cap → problem.
#        result.evidence_cap_violations != 0 → problem.
#    (non-orch) exit_code != 0 → problem.
#    (non-orch) resolved_executable_realpath:
#      empty → problem.
#      --host-audit + not is_file → problem.
#      basename not match ALLOW_RE → problem (F12).
#      stem(basename) != execution_provider → problem (F13).
#    (non-orch) provider_probe_hash not match PROBE_HASH_RE → problem.
#      **NOTE: format sanity only; NOT recomputed because --version
#      output changes across CLI releases.**
#    (non-orch) F20 wrapper-captured paths:
#      prompts_root := review-board/.prompts.resolve().
#      raw_root := review-board/.raw.resolve().
#      required_roots := {prompt_path: prompts_root, stdin_path:
#        prompts_root, raw_output_path: raw_root}.
#      for each (field_path, field_hash, label):
#        path_val := res[field_path]; empty (stdin null for non-codex)
#          → skip.
#        hash_val missing → problem.
#        p := resolve_artifact_path.
#        F20 p.resolve().relative_to(required) → except ValueError
#          → problem (not anchored).
#        p not is_file → problem.
#        actual_hash := sha256_file(p).
#        actual != hash_val → problem (wrapper hash drift).
#
# Final: fail_count > 0 → FAIL.
#        require-complete + info_count > 0 → FAIL.
#        else PASS.
```

---

# Your task

Produce your Adversarial verdict per the output scaffolding in
Reference §9 above. Write to exactly:

```
frameworks/llm-dev-v1/review-board/v1.3.0-review-gemini-adversarial.md
```

Adversarial-lens questions to prioritize (in addition to the 6
pre-declared failure categories above):

1. **Regression risk.** The remediation introduced 25+ commits to a
   previously working pre-remediation system. What behavior
   regression scenarios could the hardening itself have introduced?
   (E.g., F26's per-component symlink walk adds overhead per
   dispatch; F23's `--result-file` canonicalization rejects some
   previously-valid result-file values; F22's
   canonical-dir-as-symlink check might break adopter setups where
   the review-board is itself a symlink.)
2. **Composition bugs.** 11 rounds of fixes means many interacting
   guards. What happens when F19 (artifact canonicalization) runs
   first, then F26 (per-component symlink) — can a path pass F19 but
   fail F26 on a race? (The wrapper canonicalizes pre-dispatch; if
   the filesystem state changes mid-dispatch, is there a TOCTOU?)
3. **Doctrine-vs-code divergence.** The doctrine in Template 02 §
   Dispatch provenance contract names the wrapper invariants; the
   script source implements them. Does any wrapper check exceed or
   under-implement the doctrine? Any doctrine claim not backed by
   actual script code? (E.g., the doctrine says "result portability
   — wrapper records repo-relative paths"; does every field that
   should be repo-relative actually get that treatment in the script
   summary above?)
4. **Incident-recurrence scenarios.** The v1.3.0 Phase 7 incident was:
   Agent-tool Claude subagent labeled `family: gemini` produced a
   "Gemini" verdict. Now the wrapper refuses provider mismatch. But
   construct the NEXT incident class — what's the minimum-friction
   way to ship a fake verdict under v1.3.0+ doctrine? (Possibly:
   hand-authored dispatch-intent.yaml with a reachable result file;
   CI mode where the wrapper is itself shadowed; ssh-forwarded
   `command -v` that resolves to a trusted-looking binary.)
5. **Evidence-cap foot-guns.** The default cap for gemini under
   framework-default rule (5.8) is static-inspection, but an adopter
   can override via `cli_capability_matrix.gemini.evidence_cap:
   direct-run`. If adopter sets direct-run for a gemini CLI without
   actual `shell: true`, the cap rank math allows body labels the
   worker can't actually produce. Is this an adopter foot-gun, a
   doctrine bug, or correct behavior?
6. **Unreachable rules.** F1–F27: for each F-number, is it reachable
   end-to-end by a dispatch an adopter would actually run? Any
   unreachable rules are dead code (and gift to the adversary, who
   only needs to pick a different attack path). Sub-heading
   "Reachability gaps" for the list you couldn't close.
7. **P13 SHOULD-downgrade.** CHANGELOG says verify-verdict-
   frontmatter.sh is deferred to v1.4, so P13 Rule 2 (`self_review:
   true` in verdict frontmatter) is SHOULD not MUST. Under v1.3,
   can a self-reviewing family quietly ship verdicts without the tag
   + without mechanical enforcement? What's the impact on P3's
   "consensus is evidence, not arithmetic" rule?

Every finding's evidence label MUST be `static-inspection`. Every
blocker MUST be self-downgraded to should-fix (cap rule). Do NOT
include `execution_provider` in frontmatter. Do NOT run `git commit`.

The adversarial lens is stressed HARDER because the 11-round Codex
in-session audit is the author's implicit claim of completeness. Your
job is to find what 11 rounds missed. If you can construct no novel
attack, say so explicitly in § 10 Notes — do not fabricate findings.

End your artifact after `## 10. Notes`. Your output IS the final
report — orchestrator reads verbatim for Gemini consolidator.
