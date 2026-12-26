### Task 2 — Keep an answer to its own fix and a check to its own round

**Goal:** Two small pieces the typed fixes need: an answer raised at a push reaches no fix, and the screen check of an input file can go on with the round being fixed when a newer review file has arrived.

**Why.**

- `FixItemAnswers` hands an answered question to the fix its text names. A question raised at `push` or `close_push` is raised after the commit, so the fix it names is already the next one. A task run typed in a terminal keeps such an answer from every agent.
- `require_screened_round` also refuses when a newer review file is on disk. That is right while a round is planned. Once its fixes have begun, a headless drive finishes the round and the newer one starts on a later run.

**Where this task stops.** It changes no caller. Tasks 3 and 5 call both. A headless drive keeps the defaults.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_answers.py`
- `devscene-flow-host/src/devscene_flow_host/host/screened_prompt.py`
- `devscene-flow-host/tests/test_fix_item_answers.py`
- `devscene-flow-host/tests/test_screened_prompt.py`

**Work:**

- [ ] `FixItemAnswers(…, undelivered: Collection[str] = ())`: a question raised at one of these nodes names no fix. `notes_for` never renders it, and `consumed(pending_nodes)` holds it once its node is not among `pending_nodes`, as for any question that names no fix.
- [ ] `require_screened_fixes(repo_root, state_dir, branch, number) -> None` in `screened_prompt.py`. It raises `PromptEdited`, with the messages `require_screened_round` uses, when round `number`'s own review file is missing, when a review file of round `number` or an earlier one is not screened as it is on disk, or when the task prompt exists and is not screened. A review file of a later round changes nothing.
- [ ] Update both docstrings.

**Verification:**

- `test_fix_item_answers.py`: a question at `push` that names `Finding 2 of user-review round 1`, with and without `undelivered`, and its use once the walk has left the node; one at `commit` is delivered as before; an archived pair behaves the same.
- `test_screened_prompt.py`: each refusal with its whole message; a newer review file, screened or not, passes; a branch with no task prompt passes.
- The cases already in both files pass unchanged.
