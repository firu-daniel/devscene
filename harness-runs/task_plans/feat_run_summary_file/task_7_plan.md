### Task 7 — Read a task run's review and hand-off facts

**Goal:** Read into plain frozen values the facts behind the run summary's **To check in your review** and **Owed before branch merge** sections, and the commit counts on its **Outcome** line:

- every `**Assumption:**` line of the per-task files, by task;
- the dispositioned units with their causes;
- the dispatch-additions count;
- the story index's manual setup;
- the branch's commits ahead of the default branch's remote-tracking ref, and how many are not on the remote.

**Depends on:** Task 6, which defines in `devscene_flow_host.records` (import each from its module; define none of them again):

- `task_run_phases.Unreadable(cause: str)` — the form every unreadable source takes. Import it; never define a second one.
- `branch_commits.read_branch_commits(repo_root, default_branch) -> BranchCommits(base: str, commits: tuple[BranchCommit(subject: str, body: str), ...])`.
  - It lists `origin/<default_branch>..HEAD`.
  - When `origin/<default_branch>` does not exist, it uses `<default_branch>..HEAD` and reports that in `base`.
  - Any other failure raises `RecordError`.
- `branch_artifacts.STORY_PATH` (`"{state_dir}/story_plans/{branch}_story_plan.md"`) and `branch_artifacts.TASK_PLAN_PATH` (`"{state_dir}/task_plans/{branch}/task_{k}_plan.md"`), the one owner of those path templates, which `host/loop_rows.py` also imports after Task 6. Read the story index and the per-task files through these names, composed with `.format(state_dir=…, branch=…, k=…)`; list the per-task directory as the parent of `TASK_PLAN_PATH` formatted for any `k`. Never retype `story_plans` or `task_plans` here: `records` cannot import `host`, and a second spelling is a second owner (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).

The dispatch-additions directory, `dispatch_additions`, has no owner today; define it here as a module-level `Final` (`DISPATCH_ADDITIONS_DIRECTORY`), since this module is its only reader.

**The values — this task defines them in `records/task_run_review.py`, and Task 8 renders exactly these** (frozen dataclasses):

- `TaskAssumptions(task: int, lines: tuple[str, ...])`.
  - For each `<state_dir>/task_plans/<branch>/task_<N>_plan.md`, in ascending `N`, take every line in the implementer's assumption form: after optional leading whitespace and an optional `- ` or `* ` list marker, the line's content **opens with** the `**Assumption:**` marker. A line that carries the marker anywhere else — prose or a bullet quoting it mid-line, as a plan describing this very reader does — is not an assumption and is skipped.
  - `lines` holds the text after that opening marker, whitespace-trimmed, in file order.
  - A task with none is left out, so an empty tuple overall means the run made no assumption.
  - This is the line form `plugin/agents/layer-implementer.md` → **Ask or assume.** writes.
- `Disposition(unit_label: str, cause: str)` — one per branch commit whose body has a line matching `record disposition of <Task K|Finding K> — <cause>`. The leading word is matched case-insensitively; `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record` writes it.
  - `unit_label` is the subject's text between its `<prefix>: ` and the first ` — `, or to the end when the subject has no ` — `. This is `ucl_subject`'s `<unit label>`, such as `Task 3` or `Code review finding 2`.
  - Keep commit order.
- `DispatchAdditions(count: int, path: str | None)`.
  - When `<state_dir>/dispatch_additions/<branch>.md` is tracked, `count` is its `^## ` block headings and `path` is that repo-relative path.
  - Otherwise `count` is `0` and `path` is `None`.
  - These are the two forms `plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` distinguishes.
- Manual setup: `tuple[str, ...]`, the list items under the `Manual setup required:` line inside the story index's `## Context`.
  - Each item's text has its leading `- ` and any `[ ]` removed.
  - `()` means the index has no such line. The writer adds it only when a task needs a human step: `plugin/agents/task-plan-writer.md` → step 7 (a).
- `Delivery(ahead: int, base: str, unpushed: int | None)`.
  - `ahead` is the number of branch commits.
  - `base` comes from `BranchCommits`.
  - `unpushed` is the output of a fixed-argv `git rev-list --count origin/<branch>..HEAD`. It is `None` when that ref does not exist, meaning no push or fetch has recorded the branch, so none of its commits is known to be on the remote.

`TaskRunReview(assumptions, dispositions, dispatch_additions, manual_setup, delivery)` holds each value or an `Unreadable`. `read_task_run_review(repo_root, config, branch) -> TaskRunReview` builds it, field by field. A failure in one field never blanks another, and the function never raises for an unreadable source.

**Where this layer stops.** Reading only: no wording, no writing. Task 8 turns these values into the section's lines. The dispositioned units appear twice there, under review and under owed-before-merge, and both lines render this one value.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/task_run_review.py` (new)
- `devscene-flow-host/tests/test_task_run_review.py` (new)

**Work:**

- [ ] `records/task_run_review.py`: the five values and `read_task_run_review`, as above. Write the docstring under *"The rule:"*, naming the writer of each line form it reads, and *"Deliberately not covered"*. That section says the dispositions are the branch's, which for the task run, the branch's first run, are that run's.
- [ ] Reuse `records/git_tracked.py` → `is_tracked` / `committed_text` for "tracked". Reuse `records/branch_commits.py` for the commit list. Run `git rev-list` through the same fixed-argument-vector form `records/git_tracked.py` uses, never a shell string.
- [ ] `tests/test_task_run_review.py`, in a fixture repository under `tmp_path`:
  - assumptions in tasks 1 and 3 but not 2, listed under 1 and 3 in order;
  - no assumption anywhere, giving `()`;
  - a per-task file holding one real `**Assumption:** <text>` line (indented under a `**Deviations from plan:**` note, as the implementer writes it) and one bullet that quotes `` `**Assumption:**` `` mid-line: only the real line is listed;
  - a `- **Assumption:** <text>` list-item line, which is listed;
  - two dispositions, one with an upper-case `Record`;
  - a tracked dispatch-additions file with two blocks, and an absent one;
  - a story index with a three-item `Manual setup required:` list, and one without the line;
  - `Delivery` with an `origin/<branch>` ref one commit behind, giving `unpushed` `1`;
  - `Delivery` with no `origin/<branch>`, giving `unpushed` `None`;
  - an unreadable per-task directory giving `Unreadable` in `assumptions` alone.
  - **Deviations from plan:** The unreadable per-task directory is planted as a committed file at the directory's path (`NotADirectoryError`), not a `chmod 000` directory: a process running as root reads a mode-0 directory anyway. The test file's header records why.
    **Assumption:** The manual-setup reader also accepts `* ` and `<n>. ` items, a bold `**Manual setup required:**` line, and a leading `[x]` as well as `[ ]`. Committed story indexes use all of these forms, e.g. `chore_remove_legacy_worktree_arm_story_plan.md` has a numbered bold list. Indented and blank lines inside the list are skipped. This is reversible by narrowing `_ITEM` in `records/task_run_review.py`.
    **Assumption:** A dispatch-additions file that is tracked but staged only (absent at `HEAD`) has its blocks counted from the working tree. A finished run always commits the file, so this is reversible by returning `0` instead.
    **Assumption:** A story index or per-task file that is missing raises `RecordError` (`<path>: does not exist`), so that field is `Unreadable`. A story index with no `Manual setup required:` line still gives `()`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_task_run_review.py` passes.
- `records/task_run_review.py` imports nothing from `host` or `graphscene`, and `git grep -nE 'story_plans|task_plans' -- devscene-flow-host/src/devscene_flow_host/records/task_run_review.py` prints no line.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.
