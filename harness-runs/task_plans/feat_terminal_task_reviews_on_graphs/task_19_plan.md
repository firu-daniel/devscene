### Task 19 — Remove the unused report instructions and update the maintainer notes

**Goal:** The instruction file no flow reads any more is gone, and `docs/instruction-files.md` says which part of a typed task run the instruction files serve after Tasks 15 to 17, and what a change to a review reaches.

**Depends on:** Tasks 16 and 17, which removed the last two citations of `plugin/instructions/run_reports.md`. The flow host records the reviewers' reports on every route (`devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`).

**Why one task holds both files.** The registered checks compare the lists in `docs/instruction-files.md` with the plugin files that cite each module, and `run_reports.md` is on one of them. Neither half can land alone, so this catch-all task takes the one plugin file with its list entries.

### Targets

- `plugin/instructions/run_reports.md` (deleted)
- `docs/instruction-files.md`

**Work:**

- [ ] Delete `plugin/instructions/run_reports.md`. In `## 1. Who cites each shared module`, its own section goes, and so do its entries in the lists of `agent_return_contract.md` and `main_repo_resolution.md`. Re-derive by `git grep` over `plugin/` every other list a file changed by Tasks 15 to 17 entered or left, and correct it.
- [ ] `## 2. The mode contract`: the orchestration fork runs its core from Phase E on, and Phases A to C2 of that core serve the semi-autonomous fork as a flow, and every autonomous route as the source of the prompts. The paragraph on family 2 says what the planning file now holds.
- [ ] `## 3. The unit loop`: beside the note on row `A`, that a session runs the rows `A1.5.3`, `A2.3`, `C` and `C2.4` in the semi-autonomous flow alone. A change to one of them, to a review phase of the core, to its question route or to how a review is committed also changes `host/loop_rows.py`, `host/loop_run.py`, `host/loop_prompts.py`, `host/terminal_loop.py` and both copies of that review's graph.
- [ ] `## 4. The ledger and the pause protocol` and its note on the `graph-hash` line: until when the flow host keeps them in a typed task run.

**Deviations from plan:** The note in `## 3. The unit loop` also names `host/entry_loop.py`, whose `commit_review` and `commit_questions` functions commit a review, and `host/loop_answers.py`, whose `ReviewAnswers` hands an answered question to its reviewer. The plan's list left both out, and a change to the question route or to a review's commit reaches them.

**Verification:**

- `git grep -n "run_reports\.md" -- plugin docs/instruction-files.md` prints nothing.
- For each module whose list changed, the plugin files `git grep -l` finds for it are the plugin files listed.
- `git grep -nE "every task is committed|Phase A1\.5 on" -- docs/instruction-files.md` finds no sentence about a typed task run's hand-over.
