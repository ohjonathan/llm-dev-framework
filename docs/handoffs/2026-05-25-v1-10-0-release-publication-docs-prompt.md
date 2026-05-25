---
id: v1-10-0-release-publication-docs-prompt
type: reference
status: draft
date: 2026-05-25
target_release: v1.10.0
parent_deliverable_id: v1-10-0-antigravity-cli-migration
purpose: release-publication-and-client-facing-docs
base_commit: e834a0564d30de1dacd50a514b8643746ca986f9
depends_on:
  - v1.10.0-antigravity-cli-migration-proposal
  - v1.10.0-antigravity-cli-migration-architecture
  - v1.10.0-agy-fallback-contract-spec
  - v1-10-0-antigravity-cli-migration-tracker
---

# v1.10.0 Release Publication + Client-Facing Docs Prompt

Use this prompt to prepare and publish the v1.10.0 release after the AGY
fallback-contract/default-flip workstream has merged. This is a two-gate
release handoff:

1. First, create and merge a release-docs PR that makes the README and
   adopter-facing documentation readable, current, and intuitive.
2. Then tag and publish `v1.10.0` from the final `origin/main` commit that
   includes those docs.

Do not tag `e834a0564d30de1dacd50a514b8643746ca986f9` directly if the
release-docs PR has not landed. The final `v1.10.0` tag must include the
client-facing documentation improvements from this prompt.

## Goal

Publish `v1.10.0 - Antigravity CLI Migration` as a GitHub release with:

- a final docs/readability pass merged into `main`;
- README updated from an internal release-history wall into a clear
  adopter-facing landing page;
- current tag/version language that points adopters at the `v1.10.0` release;
- a concise upgrade/adoption guide for the AGY/Gemini transition;
- full release validation before tag creation;
- an annotated `v1.10.0` git tag that matches the existing tag style;
- a GitHub Release whose notes are drawn from the v1.10.0 changelog and the
  new adopter-facing docs;
- Ontos session logging for both docs preparation and publication.

## Known Release-Train Facts

Verify these facts at runtime; stop and report if they have drifted.

- PR #48 merged Slice 5 at merge commit
  `765d3c40fbdab8d4e27e81b0c845c86445b7b6f8`.
- PR #49 merged the Slice 5 ROADMAP restamp at merge commit
  `e834a0564d30de1dacd50a514b8643746ca986f9`.
- PR #40 (`v1.9.7 R-27 per-family --version signature gate`) is retargeted to
  post-v1.10.0 and is not a v1.10.0 publication blocker. A PR comment dated
  2026-05-25 records that maintainer decision.
- At prompt creation time there was no `v1.10.0` tag and no GitHub Release.
- The current release status string remains:
  `provider_limited_fallback_complete; strict P3 not certified`.

## Non-Goals

- Do not merge PR #40 as part of this release.
- Do not implement issue #47 post-merge reconciliation.
- Do not redesign AGY fallback semantics.
- Do not add `family: agy` or `cli_capability_matrix.agy`.
- Do not delete branches, remove untracked files, or clean local scratch state.
- Do not rewrite existing v1.9.x tags or release bodies.
- Do not broaden this into v1.11.0/F-AUTH work.

## Phase 0 - Activation And State Check

1. Activate Ontos.

   ```bash
   ontos activate || python3 -m ontos activate
   ```

2. Read the Tier 1 context map and the task-critical docs:

   ```bash
   sed -n '1,180p' Ontos_Context_Map.md
   sed -n '1,180p' CHANGELOG.md
   sed -n '1440,1760p' ROADMAP.md
   sed -n '1,220p' docs/retros/v1-10-0-antigravity-cli-migration-fallback-contract-retro.md
   ```

3. Refresh release state.

   ```bash
   git fetch origin main --tags --prune
   gh pr view 40 --repo ohjonathan/llm-dev-framework \
     --json number,title,state,isDraft,mergeStateStatus,comments,url
   gh pr list --repo ohjonathan/llm-dev-framework --state open \
     --json number,title,isDraft,mergeStateStatus,reviewDecision,url
   gh release view v1.10.0 --repo ohjonathan/llm-dev-framework \
     --json tagName,name,publishedAt,isDraft,isPrerelease,url 2>/dev/null || true
   git ls-remote --tags origin 'refs/tags/v1.10.0*'
   git log -1 --oneline origin/main
   git status --short --branch
   ```

   Expected:

   - no `v1.10.0` tag or release exists;
   - PR #40 is open, dirty or not merge-ready is acceptable, and has a
     maintainer comment retargeting it after v1.10.0;
   - `origin/main` is at least PR #49's merge commit `e834a05`;
   - unrelated untracked scratch/session files may exist and must be preserved.

## Phase 1 - Release Docs Branch

Create a docs branch from current `origin/main`.

```bash
git switch -c codex/v1-10-0-release-docs-and-publish origin/main
```

If that branch already exists, inspect it before reusing it. Do not overwrite
someone else's work.

## Phase 2 - Client-Facing Documentation Work

The README is currently too hard to read: it opens with dense historical status
notes and internal PR archaeology. Rewrite it as the public landing page for a
cold adopter. The changelog and ROADMAP can keep the historical detail; the
README should help someone understand and use the framework quickly.

### Required README Shape

Update `README.md` so the first screen answers:

- What is this framework?
- Who is it for?
- How do I install it?
- What changed in v1.10.0?
- What do existing Gemini CLI adopters need to do?
- Where do I go next?

Use a structure close to:

1. `# LLM Development Framework - v1.10.0`
2. Short, plain-language description.
3. `## Quick Start`
4. `## What You Get`
5. `## Daily Workflow`
6. `## v1.10.0: AGY And Gemini CLI`
7. `## Upgrade Notes For Existing Adopters`
8. `## Safety And Evidence Model`
9. `## Docs Map`
10. `## Requirements`
11. `## Versioning`
12. `## License`

The exact headings may vary, but the README must stop using stacked blockquote
status notes as the primary reading experience.

### README Content Requirements

- Bump the displayed version from `v1.9.5` to `v1.10.0`.
- Keep install instructions accurate to actual script behavior. If the
  installer or `update --to latest` docs claim tag pinning, verify that the
  scripts really do that. If behavior and docs diverge, either fix the narrow
  tag-pinning docs/fixture gap or stop and report before widening scope.
- Explain v1.10.0 in adopter language:
  - AGY is an execution CLI substrate for Gemini-family work, not a new review
    family.
  - Existing intents that declare `expected_cli: gemini` or omit
    `expected_cli` keep the legacy Gemini CLI path.
  - New AGY-oriented intents declare `expected_cli: agy`; the operator no
    longer needs to pass `--expected-cli agy` when the intent already declares
    it.
  - AGY -> Gemini fallback is policy-authorized through
    `execution_cli_fallback`.
  - `--expected-cli gemini` and `LLM_DEV_AGY_DISABLE=1` are rollback knobs.
  - AGY and Gemini CLI continue to count as one google/gemini provider slot for
    strict-P3 cardinality.
- Do not say that every ordinary `--family gemini` dispatch silently switches
  existing adopters to AGY. The Slice 5 behavior is intent-driven.
- Say plainly that v1.10.0 is `provider_limited_fallback_complete` and strict
  P3 is not certified for the framework slice.
- Move or collapse old v1.7-v1.9 release archaeology. Link to `CHANGELOG.md`
  instead of making the README a changelog duplicate.
- Keep the one-prompt install useful, but shorten surrounding prose.
- Add a clear "Docs Map" that points to:
  - `CHANGELOG.md` for release history;
  - `ROADMAP.md` for release-line planning;
  - `framework.md` for doctrine;
  - `playbook.md` for operator workflow;
  - `docs/specs/v1.10.0-agy-fallback-contract-spec.md` for the AGY fallback
    contract;
  - the new upgrade guide described below.

### Upgrade Guide

Add a concise adopter-facing guide, recommended path:

```text
docs/adopter-v1-10-0-upgrade-guide.md
```

Minimum content:

- "Who needs this guide?"
- "What changes in v1.10.0?"
- "Existing Gemini CLI users: no immediate intent rewrite required."
- "Opt into AGY for a deliverable."
- "Declare fallback policy."
- "Rollback knobs."
- "Validation commands."
- "Known limitations: strict-P3 not certified for the framework slice;
  F-AUTH deferred until AGY exposes a real auth subcommand."

This guide is client-facing. Use less internal shorthand than the review-board
artifacts. Link back to the spec for readers who need exact receipt/result
fields.

### Release Surface Docs

Update release-facing docs only as needed:

- `CHANGELOG.md`
  - Mark the top v1.10.0 entry as released on 2026-05-25 once the release-docs
    PR is ready to be the tagged commit.
  - Keep the detailed Slice 5 notes, but add a short "Adopter impact" summary
    near the top if it is missing.
- `ROADMAP.md`
  - Mark the v1.10.0 workstream as closing with Slice 5 and publication
    pending or released, depending on when the edit lands.
  - Record that PR #40/R-27 is retargeted to post-v1.10.0 and is not a
    publication blocker.
- Do not edit schema, dispatch, verifier, runtime overlay, or templates unless
  validation proves a narrow docs/script contradiction that must be fixed before
  the release. If that happens, keep it tiny and covered by existing fixtures.

## Phase 3 - Docs Validation

Run:

```bash
bash scripts/verify-frontmatter.sh
bash scripts/verify-schema.sh
bash scripts/verify-version-bump.sh
bash scripts/verify-all.sh
git diff --check
```

Run readability and invariant scans:

```bash
rg -n '^# LLM Development Framework .*v1\.9\.5' README.md
rg -n 'ordinary `--family gemini` dispatch now prefers AGY|silently switches|family: agy|cli_capability_matrix[.]agy' README.md docs/adopter-v1-10-0-upgrade-guide.md
rg -n '^family: agy\b|cli_capability_matrix[.]agy' \
  manifest docs examples review-board templates scripts README.md CHANGELOG.md ROADMAP.md
```

Expected:

- validation passes;
- no old v1.9.5 README banner remains;
- no README/upgrade-guide language claims a silent AGY switch for legacy
  Gemini intents;
- the full invariant scan returns only intentional negative/invariant prose,
  not active declarations.

## Phase 4 - Commit, Push, And Docs PR

Only if explicitly authorized to create the release-docs PR:

```bash
git add README.md CHANGELOG.md ROADMAP.md docs/adopter-v1-10-0-upgrade-guide.md
git diff --cached --name-status
git commit -m "Prepare v1.10.0 release docs"
git push -u origin codex/v1-10-0-release-docs-and-publish
gh pr create --repo ohjonathan/llm-dev-framework \
  --base main \
  --head codex/v1-10-0-release-docs-and-publish \
  --title "Prepare v1.10.0 release docs" \
  --body-file <(cat <<'PR_BODY'
## Summary

Prepares the client-facing documentation surface for v1.10.0 before the tag is
cut:

- rewrites README as an adopter-facing landing page;
- adds a v1.10.0 adopter upgrade guide;
- updates release/tag wording for v1.10.0;
- records PR #40/R-27 as post-v1.10.0 and non-blocking.

## Validation

- [ ] bash scripts/verify-frontmatter.sh
- [ ] bash scripts/verify-schema.sh
- [ ] bash scripts/verify-version-bump.sh
- [ ] bash scripts/verify-all.sh
- [ ] git diff --check
PR_BODY
)
```

If process substitution is not available in the current shell, write the body to
a temporary file outside the repo and pass that file to `--body-file`.

After review/approval, merge this docs PR only with maintainer authorization.
Do not delete the branch unless the maintainer requests it.

## Phase 5 - Final Publication Gate

After the docs PR merges, publish from the final `origin/main`.

1. Refresh and capture the final release SHA.

   ```bash
   git fetch origin main --tags --prune
   release_sha="$(git rev-parse origin/main)"
   git log -1 --oneline origin/main
   echo "$release_sha"
   ```

2. Confirm the docs PR merge is included and no v1.10.0 tag/release exists.

   ```bash
   git branch --contains "$release_sha" -r | sed -n '1,20p'
   git ls-remote --tags origin 'refs/tags/v1.10.0*'
   gh release view v1.10.0 --repo ohjonathan/llm-dev-framework \
     --json tagName,url 2>/dev/null || true
   ```

3. Run final release validation against the release SHA. Use a clean worktree,
   detached checkout, or fresh clone if local scratch files make this unclear.

   ```bash
   bash scripts/verify-frontmatter.sh
   bash scripts/verify-schema.sh
   bash scripts/verify-version-bump.sh
   python3 examples/v1_10_0-agy-substrate-fixture.py
   bash scripts/verify-all.sh
   git diff --check "$release_sha"
   ```

4. Confirm tag style. Existing recent release tags are annotated tags; match
   that style.

   ```bash
   git for-each-ref refs/tags/v1.9.6 \
     --format='tag=%(refname:short) objecttype=%(objecttype) target=%(*objectname:short)'
   ```

5. Create the annotated tag locally.

   ```bash
   git tag -a v1.10.0 "$release_sha" \
     -m "v1.10.0 - Antigravity CLI Migration"
   ```

6. Push the tag.

   ```bash
   git push origin refs/tags/v1.10.0
   ```

7. Create the GitHub Release.

   Draft notes from:

   - top v1.10.0 entry in `CHANGELOG.md`;
   - the README "v1.10.0: AGY And Gemini CLI" section;
   - `docs/adopter-v1-10-0-upgrade-guide.md`.

   The notes must include:

   - release status: `provider_limited_fallback_complete; strict P3 not
     certified`;
   - adopter impact summary;
   - AGY/Gemini rollback knobs;
   - link to the upgrade guide;
   - confirmation that PR #40/R-27 is post-v1.10.0.

   ```bash
   gh release create v1.10.0 \
     --repo ohjonathan/llm-dev-framework \
     --target "$release_sha" \
     --title "v1.10.0 - Antigravity CLI Migration" \
     --notes-file <notes-file>
   ```

8. Verify publication.

   ```bash
   gh release view v1.10.0 --repo ohjonathan/llm-dev-framework \
     --json tagName,name,publishedAt,isDraft,isPrerelease,targetCommitish,url
   gh release list --repo ohjonathan/llm-dev-framework --limit 5
   git ls-remote --tags origin 'refs/tags/v1.10.0'
   ```

## Optional Post-Publish Smoke

If time permits, verify adopter install/update behavior against the published
tag in a temporary directory outside the repo. Keep this non-destructive and
do not commit smoke output.

Suggested checks:

```bash
tmp="$(mktemp -d)"
mkdir -p "$tmp/adopter"
cd "$tmp/adopter"
git init
FW="$tmp/framework"
git clone https://github.com/ohjonathan/llm-dev-framework.git "$FW"
git -C "$FW" checkout v1.10.0
bash "$FW/scripts/install-adopter.sh"
scripts/llm-dev doctor
```

If this fails because of existing installer behavior unrelated to the release,
record the failure and decide whether it blocks publication or becomes a
post-v1.10.0 issue.

## Stop Conditions

Stop without tagging or publishing if:

- Ontos activation fails hard;
- `v1.10.0` tag or GitHub Release already exists unexpectedly;
- PR #40 has been merged or retargeting state is unclear;
- validation fails;
- README or upgrade guide claims AGY is a new review family;
- README or upgrade guide says legacy Gemini intents silently switch to AGY;
- invariant scans find active `family: agy` or `cli_capability_matrix.agy`;
- the docs PR has not merged;
- local tag creation points at a commit other than final `origin/main`;
- GitHub Release creation would use notes that omit the strict-P3 caveat;
- unrelated local scratch files would need deletion/stashing/restoring to
  proceed.

## Session Logging

Archive work with Ontos.

For the docs PR:

```bash
ontos log -e "prepare-v1-10-0-release-docs"
```

For the final publication:

```bash
ontos log -e "publish-v1-10-0"
```

Fill Goal, Key Decisions, Alternatives Considered, Impacts, and Testing. Include
the release SHA, tag object SHA, GitHub Release URL, validation results, and any
post-publish smoke result.

## Final Status

Expected final response after successful publication:

```text
v1.10.0 published: Antigravity CLI Migration; provider_limited_fallback_complete; strict P3 not certified; tag v1.10.0 pushed; GitHub Release created; PR #40 retargeted post-v1.10.0.
```
