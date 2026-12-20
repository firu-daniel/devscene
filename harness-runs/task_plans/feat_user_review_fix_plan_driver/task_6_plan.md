### Task 6 — Build the fix-planning prompts and check what the writer left

**Goal:** Send the writer and the two reviewers exactly the prompts the core states, and make sure a writer's return is taken only when its files are there, on top of nothing a killed session left behind.

**Depends on:**

- Task 1's blocks: under `### The writer's dispatch blocks` the initial, the per-findings and the per-feedback prompt; one block per gate.
- Task 2's node `fix_plan_writer`, whose `prompts` are `initial`, `revision`, `feedback`.
- Task 3's answers record form: a title line, a blank line, then `- round <k>: question_<a>.md, question_<b>.md` per batch.
- Task 5's `fix_plan_graph.py` names and round-bound graph, and the two names it adds to `records/branch_artifacts.py`: `LESSONS_PATH`, `"{state_dir}/lessons.md"`, and `PLAN_REVISIONS_FOLDER`, `"{state_dir}/plan_revisions/{branch}/"`.

**Where this task stops.** It wraps one dispatch. Committing what the writer left is Task 4's; composing the executor into a drive is Task 8's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/answers_title.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/agent_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/stale_review.py`
- `devscene-flow-host/tests/test_fix_plan_dispatch.py` (new), `tests/test_stale_review.py`, `tests/test_agent_prompts.py`

**Work:**

- [ ] Share two helpers instead of copying them. In `agent_prompts.py`, make the rendering of answered pairs between the untrusted-data markers a module-level function that `CorePromptBuilder` calls. In `stale_review.py`, make the restore to `HEAD` a public function over any list of repo-relative files and folders, reading bytes, that `clear_stale_review` calls. Neither caller's behaviour changes. Add a case to `test_agent_prompts.py` that calls the pair-rendering function directly, over two pairs.
- [ ] `FixPlanPromptBuilder`: cut each dispatch node's blocks at construction, raising on a count that does not match its `prompts`, as `CorePromptBuilder` does. Replace these tokens in one pass, so a value is never read again: `<branch>`, `<state_dir>`, `<user_review_path>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<N>`, `<fix_round>`, `<review_mode>`, `<revision_note>`, `<findings_files>`, `<feedback>`. `<fix_round>` is the dispatch's round number; `<review_mode>` is `converging` or `full`; `<findings_files>` is every file of the closed round, `PASS` and `FAIL` alike, parity first, joined by `, `. A retried dispatch gets the same text.
- [ ] The writer's first dispatch of a drive that has answered pairs takes `feedback` when the plan index is in `HEAD`, `<feedback>` being `the answered questions below`, and `initial` otherwise. Either way the pairs follow the block between the markers. Without pairs it takes the variant the walk gives. The pairs go to no other dispatch.
- [ ] `FixPlanExecutor`, around `PlanningExecutor`, which already refuses a verdict without a usable review file. Before every writer run, a retry included, return to `HEAD`: the plan index and folder, the files named `fix_plan_<N>_*` in `PLAN_REVISIONS_FOLDER`, and `LESSONS_PATH`, both imported from `records/branch_artifacts.py`. No other path is touched. After `returned`, the index must be on disk, and so must the revision note unless the prompt was `initial`; a missing one is `Failed("infra", …)` naming it, so the writer runs again. Without its note a revision cannot be told from an unrevised plan.
- [ ] When a `returned` writer had the pairs, append its line to the answers record before the result is passed on, creating the file from `answers_title.md` when absent. The saved walk then never moves past the writer without the record. `questions` and every failure append nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_dispatch.py` and `… tests/test_stale_review.py` pass.
- Each of the five prompts is asserted whole, as a literal, over the real plugin, for round 1 and round 2.
- A half-written first plan with an extra finding file, and a half-revised plan with its note, are both gone before the writer runs again; another round's files, another file in the revisions folder and an untracked file elsewhere are untouched.
- A pair whose text holds the end marker is passed as its path.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_agent_prompts.py` passes with the new case, its existing cases unedited.

**Deviations from plan:**

- The plan asks both for a restore that reads bytes and for no change in `clear_stale_review`. One case differs: a committed review file that is not UTF-8 is now restored, where it used to raise a `RecordError`.
- **Assumption:** a revision note that `HEAD` already holds for the same review round counts as written, because the plan asks only that the note be on disk. This can happen when an answered round is stopped before its review and answered again. It is reversible: the check is one condition in `FixPlanExecutor._take`, and the module's docstring names the case.
