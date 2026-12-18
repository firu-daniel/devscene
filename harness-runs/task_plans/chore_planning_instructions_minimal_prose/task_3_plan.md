### Task 3 — Cut the shared token-row and roster sentences in every copy

**Goal:** Four sentences are carried by many plugin files as their own copy, and none tells its reader what to do. Cut or reword each one identically in every file that carries it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Change only the sentences named below. Find the copies with the command each bullet gives, run from the checkout root, and edit every file it prints. Headings, table columns and every other cell stay as they are. Leave `docs/` alone: its dated research records quote the old text.

### Targets

- Commands: `plugin/commands/branch-implement-plan.md`, `branch-implement-plan-semi-autonomous.md`, `branch-implement-review.md`, `branch-implement-user-review.md`, `branch-implement-user-review-semi-autonomous.md`, `branch-qa-test.md`, `branch-start-docs-autonomous.md`, `branch-start-plan.md`, `branch-start-plan-autonomous.md`, `branch-start-user-review-fix-autonomous.md`, `branch-start-user-review-fix-plan.md`
- Instructions, under `plugin/instructions/`: `autonomous_pause_and_ledger.md`, `clarification_digest_instructions.md`, `code_review_fixes_instructions.md`, `code_review_instructions.md`, `dispatch_discipline_instructions.md`, `docs_orchestration_instructions_autonomous.md`, `finding_grades.md`, `improvement_observations_instructions.md`, `main_repo_resolution.md`, `mode_contract.md`, `plan_orchestration_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_semi_autonomous.md`, `plan_review_rounds.md`, `probe_route.md`, `prompt_injection_screen.md`, `qa_test_instructions.md`, `review_files.md`, `task_plan_implementation_instructions.md`, `task_plan_writing_instructions_autonomous.md`, `task_plan_writing_instructions_core.md`, `unit_loop_core.md`, `untrusted_input.md`, `user_review_fix_plan_writing_instructions.md`, `user_review_fix_plan_writing_instructions_autonomous.md`, `user_review_fixes_instructions.md`, `user_review_fixes_instructions_autonomous.md`, `user_review_fixes_instructions_core.md`, `user_review_fixes_instructions_semi_autonomous.md`

**Work:**

- [ ] **The checkout-root sentence.** Copies: `git grep -l -F -e 'separate calls do not share shell state' -- plugin`. Replace the run from `Obtain it with a **bare**` to `separate calls do not share shell state.` with the wording the agent files already carry:
  ``Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable.``
  Three commands carry the run inside a numbered step with semicolons; replace it there with the same two sentences. Text before and after the run in a cell stays.
- [ ] **The outer-loop-scripts sentence** in `<scripts_dir>` rows. Copies: `git grep -l -F -e 'rather than generated wrappers' -e 'rather than a generated wrapper' -- plugin`. Cut the sentence that says the named scripts are outer-loop scripts, named by their destination path, and that the item that delivers them settles it. In the two planning forks, `task_plan_writing_instructions_autonomous.md` and `user_review_fix_plan_writing_instructions_autonomous.md`, cut its tail about `--push` running the `push-branch.sh` beside it too. Keep any other sentence in the cell, such as the one saying the two guard hooks are not under `<scripts_dir>`.
- [ ] **The `general` sentence** in `<layer_names>` rows. Copies: `git grep -l -F -e 'not an entry beside the array' -- plugin`. Cut the sentence opening `` `general` is one of the `layers[]` rows a generated config emits``.
- [ ] **The roster-maintenance sentence.** Copies: `git grep -l -F -e 'updates every roster member' -- plugin`. Cut the one sentence `An edit that rewords or moves a heading updates every roster member in the same change.`, or its `the heading` variant. `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` already states it for the maintainer who edits a heading. Keep the rest of each paragraph and the roster itself.

**Kept in these rows, and who needs it:**

| Kept sentence | Who reaches the wrong answer without it |
|---|---|
| The two replacement sentences of the checkout-root row | An unattended orchestrator that writes `$(git rev-parse …)` inside a wrapper call: the permission guard refuses the call. |
| `<state_dir>` row: ``Default `devscene/`.`` | An orchestrator in a repository whose configuration omits `stateDir`. |
| `<state_dir>` row: `It is never dot-named: no path segment of it may begin with a dot.` | An orchestrator whose configuration holds a dot-named value: it would write under a directory the tool layer protects instead of reporting the value. `.claude/context/plugin.md` → `## A worked example` also quotes this row from `mode_contract.md` as a literal. |
| `<MAIN_REPO>` row, all of it | An orchestrator in a run copy that would name its own checkout's wrapper, or spell the path through a variable, and have the commit call refused. |
| `A citer **points and never restates** …` in each roster | An agent reading a shared module from a file not on its roster, which would copy the rule into its own output. |

**Verification:**

- Each bullet's `git grep` prints no file afterwards.
- `git grep -n -F -e 'Take it from a **bare**' -- plugin/instructions plugin/commands` shows the two replacement sentences identical in every copy.
- `git diff HEAD -- plugin` changes no heading and no roster entry.

**Deviations from plan:**

- **Assumption:** in the `<scripts_dir>` rows of `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md` and `improvement_observations_instructions.md`, the outer-loop-scripts sentence is reworded to ``The one script this file names by path, `commit-on-branch.sh` in `## Commit mechanics`, runs the `push-branch.sh` beside it under `--push`.`` rather than cut whole. The plan cuts the `--push` tail only in the two planning forks, and the kept next sentence, `It is invoked under <MAIN_REPO> …`, needs the script named before it. Reversible: one sentence per file.
