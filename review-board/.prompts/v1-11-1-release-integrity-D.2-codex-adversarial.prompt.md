# D.2 Adversarial Review — v1-11-1-release-integrity

You are the ADVERSARIAL lens (failure stance; provider openai distinct
from the claude author). BREAK this change. Construct and RUN concrete
attack inputs (direct-run evidence cap).

The slice under review is commit `01ec4fd` on branch
`feat/v1-11-1-release-integrity` (cwd is the repo root): `git show 01ec4fd`.
Read the spec first: `docs/specs/v1.11.1-release-integrity-spec.md`
(problem statement, § 2 change table, § 3 fix-the-checker-first
evidence, § 4 acceptance criteria). Manifest:
`manifest/v1.11.1-release-integrity.yaml`. The author family (claude)
is excluded from this board (P3).

## Attack surface

1. **Banner check evasion**: can README satisfy the banner check
   dishonestly (version string elsewhere in line 1, comments, HTML,
   a "v1.11.0" substring inside a longer wrong version like
   "v1.11.0-beta" or "v11.11.0")? Can a policy file NEUTER the check
   silently (empty banners list, current_version override abuse)?
2. **Tag-parity bypass**: CHANGELOG heading-format variants the regex
   misses (the regex is duplicated from verify-version-bump's enum
   stage — test em-dash variants, "Released" capitalization, extra
   spaces); newest-exemption abuse — TWO untagged newest releases
   (does only the first get exempted?); grandfather-list reachability
   (can a NEW release name collide with a grandfathered version?).
3. **Derivation failure modes**: CHANGELOG with the newest entry NOT
   first (out-of-order headings); pre-release headings like
   "(unreleased)" — do they wrongly become current_version?
4. **A4 regressions**: do the new EXIT traps break any
   `scripts/llm-dev` subcommand or installer path (run
   `bash examples/install-adopter-fixture.sh` and a few llm-dev
   subcommands; the intermediate version of this slice broke the
   installer and was caught — try to find a remaining variant)?
5. **A5**: does the escaped config_get still resolve every real key
   (framework_path, framework_ref, manifest_dir, framework_repo_url)?
Frontmatter: phase "D.2", role "adversarial", family "codex". IDs ADV-n.

## Required output format (mechanically validated — deviations fail the dispatch)

Print ONLY the review artifact to stdout, exactly this shape:

1. YAML frontmatter fenced by `---` lines with keys
   `phase`, `role`, `family`, `deliverable_id: "v1-11-1-release-integrity"`,
   `status: "completed"` (phase/role/family per your assignment below).
2. An H1 title line (`# ...`).
3. Findings with stable IDs, severities (`blocker` / `should-fix` /
   `nit`), file:line, and concrete evidence (run your probes — evidence
   cap direct-run — and report observed behavior; undemonstrated claims
   must be labeled speculation and cannot block).
4. A `## Verdict` heading whose first non-blank line is EXACTLY one bare
   word/phrase from: `Approve` | `Request changes` | `Reject` — no label
   prefix, no punctuation. Rationale on subsequent lines.

Do not print anything before the frontmatter or after the verdict section.
