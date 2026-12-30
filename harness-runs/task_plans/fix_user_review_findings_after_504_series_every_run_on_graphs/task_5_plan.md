### Task 5 — Leave an applied and pushed workflow change out of the owed steps

**Goal:** The task run's **Manual setup** no longer lists a planned workflow change that is on the pushed branch. One that is not there yet stays, and so does every other manual step.

**Depends on:**

- **Task 1**, which has the plan writer open each park point's item with exactly `Workflow change (Task <K>): `, `<K>` being the park point's task number.
- **Task 2**, which adds `devscene_flow_host.records.workflow_change`: `read_workflow_change(path: Path) -> str | None` gives a task file's `### Workflow change (applied by hand)` section, `None` when it has none, and raises `RecordError` for an absent file or bytes that are not UTF-8.

**The rule.** An item is left out only when all of this holds; otherwise it stays, word for word:

1. It opens with `Workflow change (Task <K>): `.
2. `Task <K>` is `[x]` in the story index `HEAD` holds, and no commit of the branch records a disposition of it. A park point is ticked once its implementer found the change on the branch.
3. `read_workflow_change` finds the section in `task_<K>_plan.md`.
4. `refs/remotes/origin/<branch>` exists, and no path `devscene_flow_host.records.git_tracked` → `unpushed_workflow_paths` returns stands in that section's text.

> Assumption: a plan written before Task 1 words the item freely, and such an item stays listed. Guessing from free text could drop a step that is still owed, such as a secret the workflow needs, which is the worse mistake. It is reversible: a further form is one more condition.

### Targets

- `devscene-run-report/src/devscene_run_report/records/task_run_review.py`
- `devscene-run-report/tests/test_task_run_review.py`

**Work:**

- [ ] `task_run_review.py`: add `WORKFLOW_CHANGE_ITEM: Final`, the pattern of that opening, and filter `_manual_setup`'s items by the rule. Read the index and the commits only when an item opens that way, so a plan without one reads what it reads today. Ask for the `origin` ref in one place, shared with `read_delivery`.
- [ ] A `RecordError` or an `OSError` while judging one item keeps that item: the list never turns `Unreadable` over it.
- [ ] The module docstring's manual-setup rule: the four conditions, and `plugin/agents/task-plan-writer.md` → **Workflow edits:** as the opening's writer.
- [ ] `test_task_run_review.py`, over a planted repository with an `origin/feat_x` ref: the change landed and pushed, so the item is gone and an ordinary item beside it stays; the task still `[ ]`; the task ticked with a recorded disposition; the workflow commit not on `origin/feat_x`; no such ref; no section in the task file; no task file; and an ordinary item that names the same task and the workflow file, which stays.
- [ ] In the same file, hold the opening to its writer: `plugin/agents/task-plan-writer.md`, read as one fixed file, contains `` `Workflow change (Task <K>): ` ``.

**Verification:**

- The test file passes, and the first case fails without the filter.
- With every item left out, `manual_setup` is `()`, which the section already renders as `- **Manual setup:** none`.
- `bash scripts/python-service.sh --package devscene-run-report lint` reports nothing.
