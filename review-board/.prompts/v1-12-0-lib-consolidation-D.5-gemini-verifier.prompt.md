# D.5 Verification — v1-12-0-lib-consolidation

You are the independent VERIFIER (google family; not the author, not a
D.2 reviewer). Verify the five acceptance criteria in
`docs/specs/v1.12.0-lib-consolidation-spec.md` § 4 against the
implementation (read files directly if git is unavailable).

Files: scripts/_lib/{provider_equivalence,semver,visible_text}.py;
the four wired consumers (scripts/verify-p3.sh,
scripts/verify-lifecycle.sh, scripts/verify-lifecycle-claim.sh,
scripts/llm-dev); examples/lib-primitives-fixture.py;
examples/p3-substitute-equivalence-fixture.sh;
examples/live-docs-version-fixture.sh; scripts/verify-all.sh wiring.

## Evidence cap — IMPORTANT

`static-inspection` (sandboxed): verify by READING. For each AC state
`verified-static` (file:line citations tracing the code path) or
`should-verify-dynamic` (exact confirming command). Never claim
execution results you did not produce.

## Required output format (mechanically validated)

Print ONLY the artifact: frontmatter (phase "D.5", role "verifier",
family "gemini", deliverable_id "v1-12-0-lib-consolidation",
status "completed"); H1; one section per AC (AC-1…AC-5); a
regression-risk section; `## Verdict` with a bare
Approve | Request changes | Reject. Nothing outside that structure.
