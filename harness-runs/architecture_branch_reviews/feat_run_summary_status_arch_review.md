# Architecture review — feat_run_summary_status

## Context

Branch `feat_run_summary_status`, reviewed 2026-12-17 against `origin/dev...HEAD` (implemented-solution mode, iteration 0), with the plan index `harness-runs/story_plans/feat_run_summary_status_story_plan.md` read for context only. Reviewed: `cli/templates/scripts/autonomous-watcher.sh` (`classify_run_exit`, the zero-exit `completed` arm), `cli/templates/scripts/remote-run.sh` (`verb_deliver`, `deliver_comment` and the `deliver` header), `cli/test/watcher-completed-summary.test.mjs` (new), `cli/test/remote-deliver.test.mjs`, `plugin/commands/branch-status.md` (step 4's new **Run summary** sub-bullet), and `docs/watcher.md`, `docs/remote-execution.md` and `docs/github-run-control.md`. 10 run-artifact files excluded from the reviewed diff.

Headline: every change sits in the layer its kind belongs to, and no dependency direction is crossed. The two adopter-facing shell changes are under `cli/templates/scripts/`. They only read the committed run summary through `git`, at the run copy's `HEAD` or at `refs/remotes/origin/<branch>`. They never launch `devscene-run-summary`, import `devscene_run_report` or write or commit the file, so `.claude/context/conventions.md` → `## The layers` ("Adopters never import it") and the run-complete step's ownership of the commit both still hold. The plugin command reads the file as task data under `untrusted_input.md` → `## The rule` and writes no adopter value as a literal (`<state_dir>`, `<MAIN_REPO>`), as `.claude/context/plugin.md` → `## What this layer is` requires. The section heading and markers that the shell and plugin readers match (`## Task run`, `**Outcome:** `, `### Owed before branch merge`, `### Owed after branch merge`) agree with the producer's `TASK_RUN_HEADING` and `render/summary_templates/task_run.md`. The `run_summaries` directory name already has a shell spelling in `cli/templates/scripts/lib/unit-commit-lib.sh`. The required accompanying items are present:

- the new `cli` suite opens with its *"The rule this suite enforces"* header;
- the template changes land with suites that drive the shipped scripts against throwaway fixtures;
- neither suite reads a tree of files, so no `treeGuards` entry is owed;
- the docs live under `docs/`, in the `general` layer.

## Phase 2 Readiness — Ordered Fix List

No findings.
