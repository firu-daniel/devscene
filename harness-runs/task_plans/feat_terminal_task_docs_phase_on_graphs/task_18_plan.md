### Task 18 — Document how a typed run takes its docs phase

**Goal:** The documentation says how the documentation phase of a task run typed in a terminal runs, which changes of the user's it asks about and which it cannot tell from its own, which parts of the run still follow the session's instructions, and why it was built this way.

**Depends on:** every earlier task. **What to describe:** once the gates have passed, the flow host goes straight on to the documentation phase. It decides whether a survey is needed, has the survey made, commits the target list, and has each document written, reviewed, revised at most three times and committed, then the `INDEX`. It ticks `Dd` and hands over to the session, which does the branch statistics, the observations, the clarification digest and the end of the run from its instructions, with no end-of-run checks. A failed survey, a skipped document or a refused commit is told as a note and does not stop the run.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/cli.md` §5, **A task run typed in a terminal.**: an item on the documentation phase between the gates and what follows them; what is asked during it (the phase turned off in the middle of the run, a step that failed outright, a ledger commit or a push that failed or was held, your own change) and what each answer does. The line that explains *Both*, the two-families paragraph and every sentence that ends the flow host's part at the gates say how far it now goes.
- [ ] `docs/cli.md`, **Your own changes.**, **When the run cannot tell your edit from its own.** and **Changing routes.**: the files the phase asks about and for how long, each case that cannot be told apart with what happens to the edit, a tick of `Dd` set by hand, which counts as the phase being done, and a headless run that takes over during the phase, which puts back or commits such a change without asking.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh` and `commit-on-branch.sh`, a row for `flows/task_docs_survey.graph.json` with both its readers, and every sentence that ends a typed task run's drive at the gates.
- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's documentation phase typed in a terminal`, after the one on its gates. Each decision with its reason and its cost: the same call goes from the gates to the phase; the state kept between two calls; the user's changes judged by `HEAD` and the progress record, so that a takeover needs no other record; asking where a headless run goes on; the observations taken from notes and committed files; no graph file changed, which leaves the closing sentence of the graph's description on its only reader out of date until that graph changes for another reason. Then which older statements it supersedes, those of the gates' entry on what stays the session's among them, and what no real session has shown yet, with the suites that hold it until then.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each path and symbol the new section names exists, and no older decision's text is rewritten.
- The cases `docs/cli.md` lists for the phase are those the docstring of `host/docs_phase_changes.py` lists as not to be told apart, with the hand-set tick of `Dd` and the headless takeover added.

**Deviations from plan:**

- The plan lists a push that failed among what the phase asks about. Only a held push is asked about: `host/entry_ticks.py` → `report_push` narrates any other push that did not land and goes on. `docs/cli.md` says so, under **What does not stop the documentation phase.**
- `docs/cli.md` names one more loss, outside the list of cases that cannot be told apart: a file made under the documentation root while a writer is out, which is put back or deleted when the writer's answer names it. The docstring of `host/docs_phase_changes.py` does not list it, because no function node meets it; `test_terminal_docs_phase_users_changes.py` holds it.
