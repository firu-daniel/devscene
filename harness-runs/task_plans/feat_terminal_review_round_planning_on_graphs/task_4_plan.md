### Task 4 — Let no agent of a round work from a file that was not screened

**Goal:** Know, before an agent of a typed user-review round goes out, whether the review files and the task prompt on disk are the ones the screen passed, and whether the round is still the newest one.

**Where this task stops.** It adds the check and proves the setup row for this engine. Task 6 asks it. Task 7 screens again when it raises.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screened_prompt.py`
- `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py`
- `devscene-flow-host/tests/test_screened_prompt.py`
- `devscene-flow-host/tests/test_review_rounds.py`
- `devscene-flow-host/tests/test_terminal_rows.py`

**Work:**

- [ ] `records/review_rounds.py` gains `review_files(repo_root, state_dir, branch) -> tuple[str, ...]`: the repo-relative path of every review file of the branch, by round, as `cli/templates/scripts/prompt-injection-screen.sh` → `PLAN` lists them for `user_review`.
- [ ] `require_screened_round(repo_root, state_dir, branch)` raises `PromptEdited` in three cases: the ledger is not the active round's (`host/ledger_creation.py` → `holds_active_round`), because a newer review file came or the round's own was removed; a review file on disk is not in the ledger's `screened:` lines with its present bytes; or the task prompt exists and is not there. A round of a branch with no task prompt passes without one. The answers are not looked at: the next `run` screens them before anything reads them.
- [ ] `PromptEdited` says in its message which file it was, repo-relative. `require_screened_prompt` keeps its rule and its message for a task run.
- [ ] Update both docstrings: which engine uses which check, and that screening again is the caller's.

**Verification:**

- `test_screened_prompt.py`: each of the three cases with its literal message; an edit undone again passes; a branch with no task prompt; round 2 with round 1's file edited.
- `test_review_rounds.py`: no file, round 1 alone, rounds 1, 2 and 10 in that order, and a fix plan's file never listed.
- `test_terminal_rows.py`, over the real `user_review_setup` graph with a `terminal`: the reviewer is handed out with the prompt a headless drive sends; two files to screen go out one after the other in separate calls; a review file edited while its reviewer is out is screened again; the row passes with `R0` `[x]`, both `screened:` lines, and `R4` still `[ ]` where `phases.qa` is on.
