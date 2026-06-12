# D.5 Verification — v1-11-1-release-integrity

You are the independent VERIFIER (google family; not the author, not a
D.2 reviewer). Verify the five acceptance criteria in
`docs/specs/v1.11.1-release-integrity-spec.md` § 4 against the
implementation as committed (commit `01ec4fd`; read files directly if
git is unavailable in your sandbox).

Files: `scripts/llm-dev` (cmd_verify_live_docs region),
`scripts/verify-version-bump.sh`, `scripts/verify-all.sh` (live-docs
stage + fixture loop), `scripts/install-adopter.sh` (write_config),
`README.md` line 1, `examples/tag-parity-fixture.sh`,
`examples/live-docs-version-fixture.sh`,
`review-board/v1-11-1-release-integrity-B1-pre-fix-catch-evidence.txt`.

## Evidence cap — IMPORTANT

Your cap is `static-inspection` (sandboxed): verify by READING code
and fixtures. For each AC state `verified-static` (with file:line
citations tracing the code path) or `should-verify-dynamic` (say
exactly what command would confirm). Never claim execution results you
did not produce.

## Required output format (mechanically validated)

Print ONLY the artifact: YAML frontmatter (`phase: "D.5"`,
`role: "verifier"`, `family: "gemini"`,
`deliverable_id: "v1-11-1-release-integrity"`, `status: "completed"`),
an H1 title, one section per AC (AC-1…AC-5) with label + citations,
a regression-risk section, then `## Verdict` whose first non-blank
line is EXACTLY one bare word from: Approve | Request changes | Reject.
Nothing before the frontmatter or after the verdict section.
