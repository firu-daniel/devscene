### 1. Tell a person to commit a plan edit before answering an agent-failure park

**File:** `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/not_done.md` — "Remove the cause, then answer. The writer's next run reads your answer."
**Class:** Wrong action from operative text
**Failure:** If a person removes the cause by editing the fix plan or `lessons.md` and then answers, as the question says, then the next launch returns both files to `HEAD` and their edit is gone with no message.

When an agent returns `blocker` or fails its last attempt, the round parks with this question. The saved walk is then a `Stop` with reason `blocker` or `error`, for which `host/fix_plan_entry.py` → `interrupted_paths` names every path fix planning writes. So `check_tree` does not report a person's uncommitted edit of the plan or of `lessons.md`, and the answered launch starts at the writer, where `host/fix_plan_dispatch.py` → `restore_writer_files` reverts it.

At the limit and while the writer's questions wait, the same edit parks and stays on disk. Task 5 chose the different treatment here on purpose, because a failed writer leaves unfinished files that must not block the answer. That behaviour stays. What is missing is the warning.

A probe confirmed it: with the walk stopped at `fix_plan_writer` on `blocker`, and again on `error`, the plan was among the exempt paths, and after `restore_writer_files` both edited files held their committed text again.

`docs/flow-graph-walker.md` also understates this. Its **Cost** limits the loss to "with no saved walk".

**Fix:**

1. In `not_done.md`, replace the last line with these two paragraphs:

   ```
   Remove the cause, then answer. The writer's next run reads your answer.

   Commit any edit you make to the fix plan or to `lessons.md` before you answer: an uncommitted one is dropped.
   ```

2. In `devscene-flow-host/tests/test_fix_plan_exits.py` → `_NOT_DONE_TAIL`, add the same text to the literal after "The writer's next run reads your answer.\n":

   ```python
       "\n"
       "Commit any edit you make to the fix plan or to `lessons.md` before you answer: "
       "an uncommitted one is dropped.\n"
   ```

3. In `docs/flow-graph-walker.md` → `### A user-review round's fix planning`, in the bullet **After an interrupted drive, the working-tree check leaves out the paths fix planning writes**, replace the sentence "**Cost:** with no saved walk, a person's uncommitted edit of the plan cannot be told from a killed writer's, and is dropped." with:

   ```
   **Cost:** wherever these paths are left out, a person's uncommitted edit of the plan or of `lessons.md` cannot be told from a killed writer's, and the next writer run, or a walk started again at the review, drops it. The question an agent's `blocker` or failure raises says to commit such an edit first.
   ```

**Verify:** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_exits.py`
