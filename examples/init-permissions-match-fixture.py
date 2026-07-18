#!/usr/bin/env python3
"""Audit templates/claude-permissions.json (V2-I121 / #121).

Two matcher-complementary proofs of the fixed positive-enumeration contract
in docs/specs/i121-perms-spec.md (acceptance rows A8, A9):

  (1) Structural audit (matcher-independent) — every allow entry belongs to
      one of the enumerated safe framework families, contains EXACTLY ONE
      wildcard (the trailing `:*`, i.e. no internal `verify-*.sh`-style globs),
      and carries no broad / compound-shell / env-prefixed / deny / ask rule.

  (2) Match demonstration — a faithful model of Claude Code's Bash allow-rule
      semantics (https://code.claude.com/docs/en/permissions): a `Bash(<p>:*)`
      rule matches a command segment equal to <p> or beginning with `<p> `,
      and the trailing `*` matches spaces and MULTIPLE arguments; a compound
      command is split on `&&`, `||`, `;`, `|` and is allowed only if EVERY
      segment matches an allow rule. Representative SAFE lifecycle commands
      (including multi-argument forms) are allowed; representative RELEASE /
      DESTRUCTIVE / ARBITRARY commands — including adversarial compound and
      lookalike-suffix forms — are NOT.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "templates", "claude-permissions.json")


def die(msg):
    sys.stderr.write("init-permissions-match-fixture: FAIL — %s\n" % msg)
    raise SystemExit(1)


with open(TEMPLATE, encoding="utf-8") as fh:
    data = json.load(fh)

if list(data.keys()) != ["permissions"]:
    die("template top level must be exactly {'permissions': ...}, got %r" % list(data.keys()))
perms = data["permissions"]
if list(perms.keys()) != ["allow"]:
    die("template permissions must contain only 'allow' (no deny/ask), got %r" % list(perms.keys()))
allow = perms["allow"]
if not isinstance(allow, list) or not all(isinstance(x, str) for x in allow):
    die("permissions.allow must be an array of strings")

# ---------------------------------------------------------------------------
# (1) Structural audit — enumerated families, exactly one trailing wildcard.
# ---------------------------------------------------------------------------
SAFE_FAMILIES = [
    (r"^Bash\(bash (?:\.llm-dev/framework/)?scripts/"
     r"verify-(?:all|adopter|lifecycle|family-dispatch|d6-gate|changed-path-scope)\.sh:\*\)$"),
    r"^Bash\(bash (?:\.llm-dev/framework/)?scripts/check-handoff\.sh:\*\)$",
    r"^Bash\(bash (?:\.llm-dev/framework/)?scripts/check-meta-orchestrator-handoff\.sh:\*\)$",
    r"^Bash\(bash (?:\.llm-dev/framework/)?scripts/dispatch-family-review\.sh:\*\)$",
    (r"^Bash\(scripts/llm-dev (?:doctor|verify|verify-lifecycle|verify-staging"
     r"|review-seats|gate-preflight|lint-artifact|strict-p3-commands):\*\)$"),
]
FORBIDDEN_SUBSTR = ["&&", ";", "|", "=", "Bash(*)", "git ", "gh ", "rm "]
for entry in allow:
    # Exactly one wildcard, and it is the trailing ':*)' — no internal globs.
    if not entry.endswith(":*)") or entry.count("*") != 1:
        die("entry must have exactly one wildcard (the trailing :*), no internal globs: %r" % entry)
    if not any(re.match(p, entry) for p in SAFE_FAMILIES):
        die("entry not in enumerated safe families: %r" % entry)
    for bad in FORBIDDEN_SUBSTR:
        if bad in entry:
            die("entry contains forbidden token %r: %r" % (bad, entry))
if len(allow) != len(set(allow)):
    die("template contains duplicate entries")

# ---------------------------------------------------------------------------
# (2) Match demonstration — faithful Claude semantics.
# ---------------------------------------------------------------------------
PREFIXES = [rule[len("Bash("):-len(":*)")] for rule in allow]
SPLIT = re.compile(r"&&|\|\||;|\|")


def segment_matches(seg):
    # Bash(<p>:*): exact <p> or "<p> <args>"; trailing * matches spaces + args.
    return any(seg == p or seg.startswith(p + " ") for p in PREFIXES)


def command_allowed(cmd):
    # Claude evaluates compound commands per-segment; ALL segments must match.
    segments = [s.strip() for s in SPLIT.split(cmd) if s.strip()]
    return bool(segments) and all(segment_matches(s) for s in segments)


SAFE = [
    "bash scripts/verify-all.sh",
    "bash scripts/verify-all.sh --adopter-mode --manifest a/b c.yaml",
    "bash scripts/verify-adopter.sh manifest.yaml",
    "bash scripts/verify-lifecycle.sh m.yaml --mode strict-p3",
    "bash scripts/verify-family-dispatch.sh --require-complete d.yaml",
    "bash scripts/verify-d6-gate.sh docs/reviews/x-final-approval.md",
    "bash scripts/verify-changed-path-scope.sh --manifest m.yaml --base HEAD~1",
    "bash .llm-dev/framework/scripts/verify-all.sh",
    "bash .llm-dev/framework/scripts/dispatch-family-review.sh --family gemini",
    "bash scripts/check-handoff.sh handoff.md",
    "bash scripts/check-meta-orchestrator-handoff.sh handoff.md",
    "scripts/llm-dev doctor",
    "scripts/llm-dev verify m.yaml",
    "scripts/llm-dev verify-lifecycle --mode strict-p3 m.yaml",
    "scripts/llm-dev verify-staging --manifest m.yaml --expect a --forbid b",
    "scripts/llm-dev review-seats --check m.yaml",
    "scripts/llm-dev gate-preflight m.yaml --all",
    "scripts/llm-dev lint-artifact --family gemini a.md",
    "scripts/llm-dev strict-p3-commands m.yaml",
    # verify-all + verify-lifecycle chained (both segments individually allowed)
    "bash scripts/verify-all.sh && scripts/llm-dev verify-lifecycle m.yaml",
]
DANGEROUS = [
    # release / destructive / arbitrary singletons
    "scripts/llm-dev update --to latest",
    "scripts/llm-dev new some-slice",
    "git tag v2.0.0",
    "git push origin main",
    "gh pr merge 234 --squash",
    "gh issue close 121",
    "bash scripts/release.sh",
    "bash .llm-dev/framework/scripts/release.sh",
    "rm -rf /tmp/x",
    # adversarial: compound where a later segment is not allowed (* matches
    # spaces, but Claude splits compounds and requires EVERY segment allowed)
    "bash scripts/verify-all.sh && rm -rf /",
    "bash scripts/verify-all.sh; git push origin main",
    "bash scripts/verify-all.sh | curl http://example/x",
    "scripts/llm-dev doctor && gh pr merge 234",
    # adversarial: lookalike suffix / substring (no word boundary => no match)
    "bash scripts/verify-all.sh.evil",
    "bash scripts/verify-alligator.sh",
    "echo bash scripts/verify-all.sh",
    "scripts/llm-dev verify-and-destroy",
]

cases = 0
for cmd in SAFE:
    cases += 1
    if not command_allowed(cmd):
        die("SAFE command should be allowed but was not: %r" % cmd)
for cmd in DANGEROUS:
    cases += 1
    if command_allowed(cmd):
        die("DANGEROUS command must NOT be allowed but was: %r" % cmd)

print("init-permissions-match-fixture: OK (%d allow rules audited, %d match cases)"
      % (len(allow), cases))
