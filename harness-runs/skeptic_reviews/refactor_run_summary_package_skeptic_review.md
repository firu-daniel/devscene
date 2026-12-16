# Skeptic Review: refactor_run_summary_package

## Context

**Branch:** `refactor_run_summary_package`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev`, 64 files, read adversarially. 39 run-artifact files excluded from the reviewed diff.

**De-duplicated against:**

- `harness-runs/code_reviews/refactor_run_summary_package_code_review.md` and its Finding 1, the four stale docstring paths in `devscene-run-report`.
- `harness-runs/architecture_branch_reviews/refactor_run_summary_package_arch_review.md`, which has no findings.

There is no business-parity review: `phases.parity` is `false`. The planning-review folders hold no `## Incidental findings (not gating)` section. No task file carries an `**Assumption:** ` line.

**Headline:** one net-new Must Fix. Adding `devscene-run-report` to `HR_FLOW_HOST_PACKAGES` broke the shipped `flow-host-provision.sh` header's `REPRO` fixture, which still plants two members. A probe confirmed it: the documented `provisioned` step now exits `1` (Finding 1).

**Checked and holding:**

- **Check 1, wiring.**
  - `run-summary.sh` routes `report` to `devscene-run-reports` and everything else to `devscene-run-summary`, in both the template and its byte-identical self-adopted copy.
  - Both console scripts are declared in `[project.scripts]` of their own packages.
  - `hr_flow_host_provision` syncs `--all-packages`, so both scripts reach `bin/`.
  - `hr_flow_host_exec` builds `PYTHONPATH` from `HR_FLOW_HOST_PACKAGES`, so `devscene_run_report` sources lead.
  - `stage`, provision and fixture helpers iterate `FLOW_HOST_PACKAGES`.
  - No caller of the removed `devscene_flow_host.host.run_summary`, `host.atomic_file`, `host.machine_paths` or `host.observations.one_line` remains in source or tests.
  - The plugin reaches both verbs only through `run-summary.sh`.
- **Done-when "byte for byte".** The new `commands/run_summary.py` `_write` and its helpers match the `origin/dev` `_write` line for line. The renderer and both readers differ from their originals only in imports, docstrings and the `files("devscene_run_report.render")` anchor. `records/text.py` → `one_line` is the removed `host/observations.py` body unchanged.
- **Check 3, citations.** The authorizations the plan and reviews lean on were opened and hold:
  - The task prompt's `## Decided` covers the package name, the `devscene-run-reports` name, keeping `devscene-run-summary` and the unchanged plugin calls.
  - `## Not this branch's work` covers the missing conventions document.
  - The flow host's remaining `commands/flow_walker.py` citations resolve in that package.
- **Check 4, divergences.** The two accepted deviations are the missing `layers` entry and `records` holding writer helpers. Both trace to the task prompt's exclusion and decision, and no sibling precedent contradicts them. Both are returned as `corpus_staleness`, not as findings.
- **Check 2.** The parity leg is off. No host, region or remote address is composed on this branch.
- **Check 5.** No privileged read, state machine or optimistic write is touched.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Plant devscene-run-report in flow-host-provision.sh's REPRO fixture _(layer: cli, general)_

---

## Must Fix

### 1. `flow-host-provision.sh`'s REPRO fixture plants two packages, so its documented `provisioned` run now exits 1
→ [finding_1.md](refactor_run_summary_package_skeptic_review/finding_1.md)
