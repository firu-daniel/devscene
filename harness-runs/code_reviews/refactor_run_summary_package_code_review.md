# Code Review: refactor_run_summary_package

## Context

**Branch:** `refactor_run_summary_package`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev`, 64 files. 36 run-artifact files excluded from the reviewed diff.

- **Tasks 1–2.** `replace_file`, the machine-path functions and `one_line` moved into the flow host's `records`. All callers were repointed. The `report` verb moved to its own console script, `devscene-run-reports` (`commands/run_reports.py`).
- **Tasks 3–9.** The new workspace member `devscene-run-report` was added. Its manifest, `import-linter` contracts, boundary test and layer test are new, and its four boundary and layer tree guards are registered in `devscene.config.json` → `treeGuards`. The moved readers, renderer, template, command and suites are in it.
- **Tasks 4–5.** The `scripts/python/devscene-run-report` link and the re-locked `uv.lock` landed.
- **Tasks 10–11.** The flow host's deletions and README landed.
- **Tasks 12–14.** `FLOW_HOST_PACKAGES`, its `HR_FLOW_HOST_PACKAGES` mirror and `run-summary.sh`'s verb routing changed, with the cli suites behind them. The cli READMEs were updated.
- **Tasks 15–17.** The self-adopted copies, gate 13's legs 13k–13m in `scripts/run-gates.sh` and `scripts/python-service.sh`, and the developer documents were updated.

**Headline conclusions.**

- **Byte-for-byte move.** Each moved file was diffed against its `origin/dev` original:
  - `task_run.md` is identical.
  - `task_run_phases.py`, `task_run_review.py` and the renderer differ only in imports, docstrings and the `files("devscene_run_report.render")` anchor.
  - The command's `write` path is the old `_write` unchanged.
  - The moved suites keep every expected literal. They differ only in imports, in `repo_fixtures` replacing `round_fixtures`, and in the record planted rather than driven.
  - The drive-to-record path stays covered in the flow host by `tests/test_run_reports_drive.py` and `tests/test_run_reports_command.py`.
- **Boundary.** `tests/test_boundary.py` refuses a scene, the flow host outside `records` and any other non-stdlib name. Each refusal has a planted case asserting its exact text, plus a clean case and a real-package case. `tests/test_layers.py` runs both contracts against the real package and planted breaks.
- **Tests.** Every accompanying test the touched layers require is present. Whether they pass is for the Run gates phase to establish: this review ran no suite.
- **Pass 0.** The sweep (`review-sweep.sh`) exited `0` with 0 hits, so 0 became findings. The new-exported-symbol caller check found every new export wired:
  - `FLOW_HOST_PACKAGES`'s new member is read by the stage, provision and launch paths.
  - `records/text.py` → `one_line` has eight callers.
  - Both `main`s are `[project.scripts]` entries reached by `run-summary.sh`.
- **The sweep document was read from `origin/dev`.** `git show dev:.claude/review-sweep.md` failed: this run copy has no local `dev`.
- **Parity.** Off (`phases.parity` is `false`).
- **Planning-round leads and assumptions.** None. No `## Incidental findings (not gating)` section exists in this branch's planning-review folders. The business-parity and both user-review folders do not exist. No task file carries an `**Assumption:** ` line.
- **Pass 2.** A no-op. The supplied `per_task_findings_root` does not exist, so there were no carry-over candidates.

**Checked and weighed, not a finding.**

- **Missing `layers` entry and conventions document.** `devscene-run-report` has neither. Its four tree guards are therefore not runnable by the catch-all layer's single-file command (`harness-runs/lessons.md` → `## Tests and tree guards`). The task prompt's `## Not this branch's work` assigns the conventions document and the `.claude/` files to the maintainer after merge. The harness's own remedy order adds the `layers` entry after that document. Both are returned as `corpus_staleness` entries rather than as a finding this branch could implement.

**Clean layers.**

- **`devscene-flow-host`:** no finding.
  - Every new module sits in its layer, `records` imports only `records` and the standard library, and every docstring states its rule.
  - The `report` command keeps `flow-walker`'s exit scheme and its `run-summary: ` prefix.
  - Each moved name is asserted to be its `records` object (`tests/test_branch_artifacts.py`).
  - `one_line` has its own suite (`tests/test_text.py`).
- **`cli`:** no finding.
  - `FLOW_HOST_PACKAGES` and its one declared shell mirror moved together.
  - No `.sh` name or package name is retyped in `cli/src`.
  - Every changed behaviour lands with a fixture-repository case: routing by verb, the missing-script refusal, shipping and provisioning.
  - Each changed test header states its rule.
- **`plugin`:** not touched. The `run-summary.sh write` and `run-summary.sh report` calls are unchanged, as the task prompt decided.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Repoint four `devscene-run-report` docstrings at the modules they name _(layer: general)_

---

## Should Fix

### 1. Four docstrings in `devscene-run-report` cite modules by paths that do not exist in that package
→ [finding_1.md](refactor_run_summary_package_code_review/finding_1.md)
