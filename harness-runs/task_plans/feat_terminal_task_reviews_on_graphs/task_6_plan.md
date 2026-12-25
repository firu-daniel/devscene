### Task 6 — Let a review row stop for its agents and go on

**Goal:** `run_entry_loop` drives a review row in a terminal: it stops for the reviewer, the meta-reviewer and each finding's implementer, a later call goes on with what the agent returned, and a review that cannot start over the user's changes becomes a question.

**Depends on:**

- Task 5: `TerminalLoop.prepare_review(…)`, which answers a refusal or `None`, and the guards for `commit_review` and `commit_questions`.
- Task 4: `EntryLoopExecutor(heartbeat=…)`.
- Task 2: `EntryLoopFunctions` passes its `leave_out` answer to a review's commits.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/users_files_park.md` (new)
- `devscene-flow-host/tests/test_terminal_loop.py`
- `devscene-flow-host/tests/test_loop_exits.py`

**Work:**

- [ ] `LoopRequest` with a `terminal` takes a row with a `generator`. `fix_items` with one stays a `ValueError`, and `NOT_IN_A_TERMINAL` says so.
- [ ] Where a walk starts at `generate` or `answer`, a terminal drive calls `prepare_review` and never `clear_stale_review`. A refusal is `LoopOutcome("users_files", refusal=<text>)`: a new `LoopKind`, no walk moved, no agent out and no answer used.
- [ ] `ReviewMemory` and `ReviewAnswers` are the restored ones in a call that resumes the row. `consumed` holds the review pairs a landed commit used, whatever ends the call, `AgentsNeeded` included. The heartbeat callable is `TerminalLoop.say_heartbeat`, and `narrate` is the request's.
- [ ] `loop_exits.py`: `users_files` writes a question and is `park`. It is raised by `<flow> commit_review`, a function node of the graph, so an unanswered one still holds the run, and an answered one is used up when the review starts and reaches no agent's prompt. Its body is the new template, with the refusal and one `## Q1` section in the form of `escalation_park.md`. It adds one observation, as every other park does.
- [ ] Both module docstrings: the terminal rules now cover a review row, and the new kind.

**Verification:**

- `test_terminal_loop.py`, whole walks through `run_entry_loop` with a stand-in for the agents: a clean architecture review; one with two findings, each fix its own hand-out and commit; a branch review whose meta-review fails once and passes; a reviewer's question, its answer in the next reviewer's prompt and in no other; a fifth failed meta-review, asked about, and its answer in the next review's prompt; a skeptic review that passes with no meta-review; an unusable return at `generate`, `meta` and `revise`, handed out again.
- The commit subjects, the ledger's ticks and the prompts of each walk are literals.
- A question about the user's files, answered with the files still there, is asked again; answered once they are committed, the reviewer goes out with a prompt that holds nothing of it.
- `test_loop_exits.py`: the park's whole text, raiser and title.
- A drive without a terminal takes no new branch: `clear_stale_review` runs where it ran.

**Deviations from plan:**

- `host/loop_prompts.py` changes too, though no target names it: it holds the `Final` of every park template, so the new one's name is there, and its docstring counted two park bodies where there are now three.
- The review cases of `test_terminal_loop.py` that composed the drive themselves now go through `run_entry_loop`, so a call that starts a walk also notes `publish: pushed`. The case of a held push at `questions_push` holds the push after the hand-out, since the start publishes first.
- `test_terminal_loop.py` has one case of a drive without a terminal, an index left on disk before `generate`. The other headless entries, `answer` among them, are `test_loop_run.py`'s, which this task does not edit: deferred to the Run gates phase.
