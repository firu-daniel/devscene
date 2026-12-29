### Task 18 — Delete the orchestration fork, and update this repository's own copies and maintainer notes

**Goal:** Delete the instruction file whose whole content was how a session has a failed round's findings fixed, bring this repository's self-adopted copies, its graph validation and its tree guards in line, and correct the notes for whoever edits the instruction files.

**Depends on:** Tasks 1 and 14, whose files under `cli/templates/` are copied here; Task 14 also for the suites under `cli/test/`, none of which reads the fork any more; Tasks 15 and 16, after which no other file under `plugin/` cites it.

**Why this task deletes a plugin file.** The registered checks `cli/test/main-repo-resolution-corpus.test.mjs` and `cli/test/review-files-corpus.test.mjs` compare the lists in `docs/instruction-files.md` with the plugin files that cite each module, and the fork is on both lists. Neither half can land alone, so one commit holds the deletion and the list entries. For this one deletion the task departs from `.claude/context/conventions.md` → `## The layers`: *"A change whose files sit under another layer's path belongs to that layer, never to `general`"*. `harness-runs/task_plans/feat_terminal_task_reviews_on_graphs/task_19_plan.md` is the precedent.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` (deleted)
- `scripts/flow-walker.sh`, `scripts/flows/task_interactive_tests.graph.json`, `scripts/flows/task_interactive_test_fixes.graph.json` (new)
- `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md`
- `package.json`
- `devscene.config.json`
- `docs/instruction-files.md`

**Work:**

- [ ] Copy the three files under `scripts/` byte for byte from `cli/templates/scripts/`. Make in the three READMEs the changes their templates under `cli/templates/state-dir/` got.
- [ ] `package.json`: add the new graph to `validate:graphscene-schema`, right after `task_interactive_tests.graph.json`.
- [ ] `devscene.config.json` → `treeGuards`: the entry of `test/workflow-park-point-corpus.test.mjs` that covers the deleted file covers `plugin/instructions/task_plan_writing_instructions_autonomous.md` instead.
- [ ] Delete the fork. `plan_orchestration_instructions_core.md` with its `### E.3 Fix loop`, `unit_loop_core.md` with its row `E.3`, the semi-autonomous fork and the user-review fixes fork stay as they are: the semi-autonomous flow and the user-review flow run them. In the same commit, `docs/instruction-files.md`, the lists: take the deleted file out of the lists of `main_repo_resolution.md` and `review_files.md`, out of every other list of citers and of files that declare bindings, and out of the notes that name it. The rule that a session's commit is a commit point now names the user-review fixes fork's own statements, since that fork's session is the only one of an autonomous flow that commits.
- [ ] `docs/instruction-files.md`, the text: `## 2. The mode contract` and the notes on the ledger, the terminal walk and the observations say that the flow host makes the fixes of a task run's failed rounds, that its session orchestrates nothing, that no task run prints `next:` or `findings:`, and that `SESSION_OBSERVATIONS` is only read, for notes an earlier version's session left. Say who still runs the core's Phase E and row `E.3` as steps: the semi-autonomous fork, and both forks of the user-review fixes core.

**Verification:**

- `package.json` parses as JSON, and `validate:graphscene-schema` names every graph file under `cli/templates/scripts/flows/`.
- `git diff --no-index` prints nothing for each of the three files under `scripts/` against its template.
- `git grep -n "plan_orchestration_instructions_autonomous" -- plugin docs/instruction-files.md devscene.config.json` prints nothing.
- For `main_repo_resolution.md` and for `review_files.md`, the files `git grep -l` finds citing it under `plugin/` are the plugin files its list in `docs/instruction-files.md` names.

**Deviations from plan:**

- `git diff --no-index` prints two mode lines, and no content, for `scripts/flow-walker.sh` against its template: this repository tracks its copy as `100755` and every template script as `100644`, as for `scripts/run-summary.sh`. The mode was left as it is.
