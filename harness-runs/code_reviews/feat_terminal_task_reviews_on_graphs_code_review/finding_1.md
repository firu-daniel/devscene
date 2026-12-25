### 1. Stop saying that every re-routed reviewer return is recorded on every route

**Sites:**

- `docs/structured-agent-returns.md`, the entry **Changed 2026-12-25 (`feat_terminal_task_reviews_on_graphs`).** — "because the flow host records these reports itself on every route"
- `docs/watcher.md`, the `run-summary.sh` row of the script table — "the flow host records the agents' reports itself, on every route"
- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`, module docstring — "so a return the loop re-routed as `questions` is still recorded"

**Problem.** The branch adds the first two sentences. Both say the flow host records the reviewers' reports on every route. On a headless run it does not record a return whose result the loop changed:

- `EntryLoopExecutor` (`host/loop_prompts.py`) turns a reviewer's return with questions into `Completed("questions")`, and a skeptic `PASS` over an index with findings into `Completed("FAIL")`. The usage was recorded before that, with the original result.
- `NodeSessions._pair` compares the two results, finds no usage, and `_observe` then skips `_record_report`. The return's `corpus_staleness` is lost.
- A typed run keeps the return by node (`host/terminal_drive.py` → `TerminalSessions`) and records it.

The branch's own suites state the difference: `devscene-flow-host/tests/test_terminal_reviews_agreement.py`, its docstring ("a return that asks questions is in the run reports record of the typed run alone"), and `test_task_planning_run.py`. So does the **Not yet run.** paragraph of the new section in `docs/flow-graph-walker.md`. The three sites above contradict them, and a maintainer who looks for a missing report is told it cannot be missing.

The questions case is asserted by those tests, which were read and not run. The skeptic `PASS` case was confirmed by reading the code only.

**Fix.** Change text only. Do not change `_pair`: the task prompt allows a headless run no other change in behaviour.

- [ ] In `docs/structured-agent-returns.md`, replace the clause after "no session calls the `report` verb any more," with: "because the flow host records these reports itself (`devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` → `NodeSessions`). A headless run leaves one kind out: a return whose outcome the loop changed, such as one that asks questions." Leave the rest of the entry.
- [ ] In `docs/watcher.md`, replace "No session calls `report`: the flow host records the agents' reports itself, on every route" with: "No session calls `report`: the flow host records the agents' reports itself, but for a return whose outcome the loop changed on a headless run, such as one that asks questions".
- [ ] In the docstring of `host/node_sessions.py`, replace "so a return the loop re-routed as `questions` is still recorded: the `CORPUS_STALENESS_KEY` list's strings, `[]` when the field is absent or not a list." with: "and what it records is the `CORPUS_STALENESS_KEY` list's strings, `[]` when the field is absent or not a list. A return whose result the row's executor changed after the usage was recorded, such as one re-routed as `questions`, pairs with no usage and is not recorded; `host/terminal_drive.py` → `TerminalSessions` keeps returns by node and records it." Wrap the lines at the file's width.

No behaviour changes, so no new test is needed.
