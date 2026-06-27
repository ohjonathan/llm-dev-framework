---
id: v2-wave1-rp1b-final-approval
deliverable_id: v2-wave1-rp1b
role: final-approval
status: passed
---

# Final-Approval Gate — v2-wave1-rp1b (light track)

Light-track D.6 closure for RP-1b first-run route-profile setup. Per the Wave-1 runbook, RP-1b takes a **lighter review** (no full strict-P3 board) but still clears the D.6 gate. Orchestrator review confirmed: the setup is deterministic, emits/validates `routes.yaml` only, and performs **zero dispatch-time resolution**.

## Gate table

| # | Prerequisite | Result | Evidence class | Reproduction |
|---|--------------|--------|----------------|--------------|
| 1 | RP-1b setup fixture passes (emits/validates routes.yaml; deterministic non-interactive installer; zero dispatch-time resolution). | PASSED | test-pass | `python3 examples/rp1b-setup-fixture.py` |
| 2 | route-profile setup verifier passes. | PASSED | command-exit-0 | `bash scripts/verify-route-profile.sh` |
| 3 | install-adopter setup path present. | PASSED | file-exists | `test -f scripts/install-adopter.sh` |
| 4 | Branch is ahead of origin/main by at least 1 commit. | PASSED | count-gte | `git rev-list --count origin/main..HEAD` |
