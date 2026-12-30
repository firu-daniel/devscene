### Task 22 — Delete the two instruction files and update this repository's own copies

**Goal:** Delete the fixes fork and the observations module, whose only reader was the session that had a failed test round's findings fixed, and bring this repository's self-adopted copies and its graph validation in line.

**Depends on:** Tasks 1 and 17, whose files under `cli/templates/` are copied here, and by which the observation's format is in `improvement_observations/README.md`; Task 4, after which no agreement check names the module; Task 18, after which no suite reads the fork; Tasks 19 to 21, after which no other plugin file cites either.

**Why this task deletes plugin files.** The registered checks `cli/test/main-repo-resolution-corpus.test.mjs` and `cli/test/review-files-corpus.test.mjs` compare lists in `docs/instruction-files.md` with the plugin files that cite each module, and the two files are on them. Neither half can land alone, so one commit holds the deletions and the list entries. For these deletions the task departs from `.claude/context/conventions.md` → `## The layers`: *"A change whose files sit under another layer's path belongs to that layer, never to `general`"*. `harness-runs/task_plans/feat_terminal_task_interactive_test_fixes_on_graphs/task_18_plan.md` is the precedent.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md` (deleted) and `plugin/instructions/improvement_observations_instructions.md` (deleted)
- `scripts/flow-walker.sh`, `scripts/flows/user_review_interactive_tests.graph.json`, `scripts/flows/user_review_interactive_test_fixes.graph.json` (new)
- `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md`, `harness-runs/improvement_suggestions.md`
- `package.json`
- `docs/instruction-files.md` — the lists only
- `README.md` — one link

**Work:**

- [ ] Copy the three files under `scripts/` from `cli/templates/scripts/`, contents byte for byte, keeping the mode git has for `scripts/flow-walker.sh`. Make in the four files under `harness-runs/` the changes their templates under `cli/templates/state-dir/` got. In `improvement_suggestions.md` that is the paragraph on the categories alone; its entries stay.
- [ ] `package.json`: add the new graph to `validate:graphscene-schema`, right after `user_review_interactive_tests.graph.json`.
- [ ] Before deleting, compare each file with the readers that stay. `user_review_fixes_instructions_core.md` with its Phase QA, `plan_orchestration_instructions_core.md` with `### E.3 Fix loop`, `unit_loop_core.md` with row `E.3` and its per-unit review, and both semi-autonomous forks stay as they are: the semi-autonomous flows run them, and `/devscene:branch-qa-test` its own file. None of them may cite either deleted file.
- [ ] Delete both files, and in the same commit take them out of every list of `docs/instruction-files.md` that names them: those of `main_repo_resolution.md` and `review_files.md`, any other list of citers, and the list of documents that declare bindings if it names one. Task 23 rewrites the text around the lists. In the same commit, change the paragraph of the root `README.md` that opens *"The improvement ledger counts the harness's own defects, and no agent reads it."*: its link for the entry categories goes to `cli/templates/state-dir/improvement_observations/README.md`, which holds the entry format since Task 17 and which the paragraph already links to for why there is one file per branch. One link can serve both.

**Verification:**

- `package.json` parses as JSON, and `validate:graphscene-schema` names every graph file under `cli/templates/scripts/flows/`.
- `git diff --no-index` shows no content for each of the three files under `scripts/` against its template.
- `git grep -nE "user_review_fixes_instructions_autonomous|improvement_observations_instructions" -- plugin cli devscene-flow-host devscene-run-report devscene.config.json README.md ARCHITECTURE.md` prints nothing but the header of `devscene-flow-host/tests/test_terminal_round_tests_agreement.py`, which names the fork's history as the source of its expected values.
- For `main_repo_resolution.md` and for `review_files.md`, the files `git grep -l` finds citing it under `plugin/` are the plugin files its list in `docs/instruction-files.md` names.
