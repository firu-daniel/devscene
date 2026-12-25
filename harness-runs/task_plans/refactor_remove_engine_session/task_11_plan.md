### Task 11 — Correct the flow host's source comments

**Goal:** no docstring or comment under `devscene-flow-host/src/` speaks of an engine session.

**Depends on:** Task 7, whose plugin text some of these docstrings cite. The headings `<park_answer_lookup>`, `## Mode contract — bindings` and `### G.0 Resolve the round` still exist; the binding `<gate_launcher>` does not.

**The rule for each site.** The code stays: it guards against files that another party left on the branch. Two parties remain, so say which one a sentence means:

- the session of a flow typed in a terminal, which can still raise a park, write an observations or digest block, commit a unit or leave a section uncommitted on a branch the driver later drives;
- nobody, where the sentence only says that an engine session does the next step of a headless run. Then the driver does it, or the sentence goes.

A branch from before this release may also hold files an engine session wrote. They read as a terminal session's do, so no sentence is needed for them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`
- `devscene-flow-host/src/devscene_flow_host/host/` — `clarification_digest.py`, `fix_item_answers.py`, `fix_item_row.py`, `fix_plan_entry.py`, `gate_rounds.py`, `graph_change.py`, `loop_entry.py`, `observations.py`, `open_round_summary.py`, `review_gates_run.py`, `run_complete_step.py`, `run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/records/` — `fix_plan_parks.py`, `review_park.py`, `round_parks.py`, `ui_test_plan_parks.py`, `unit_commits.py`

**Work:**

- [ ] `records/`: the parks a terminal session may have raised carry no driver origin, so they are never returned; the units of the QA fixes are a terminal session's commits.
- [ ] `host/`, the answer and park readers: a pair a terminal session raised is never consumed by the driver.
- [ ] `host/`, the writers and the rounds: name who may have left an uncommitted block, section or tick, and who pushes a graph-hash commit.
- [ ] `commands/run_reports.py`: the command is called, and its record committed, by the session of a flow typed in a terminal.

**Verification:**

- `git grep -n 'engine session' -- devscene-flow-host/src` has no hits.
- `git diff -U0 HEAD -- devscene-flow-host/src` changes only docstrings and comments.
- Each changed sentence matches what the code beside it does.

**Deviations from plan:**

- The plan says a session typed in a terminal can still raise a park. Since Tasks 6 and 7 it asks live and writes no question file but the prompt-injection screen's (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`). So no park or pair sentence names a terminal session. `records/fix_plan_parks.py`, `records/round_parks.py`, `records/ui_test_plan_parks.py` and `host/fix_plan_entry.py` name the screen's park, `host/fix_item_answers.py` says "any other origin", and the clauses in `host/review_gates_run.py` and `host/run_gates_run.py` are gone, their rules already listing which pairs are consumed. Task 12's wording for a planted park or pair should follow this, not "a terminal session's".
