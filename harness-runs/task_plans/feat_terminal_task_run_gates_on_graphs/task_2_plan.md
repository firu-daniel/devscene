### Task 2 — Keep a round's verdict while the user has uncommitted files

**Goal:** In a typed run, a finished gate round is not run again when nothing the gates read has changed since it started, also when the user has uncommitted files.

**Why it is needed.** `run-test-suite.sh` reuses a finished verdict only when `git status` lists nothing outside the state directory (its header, `ONE RUN PER LABEL`). In a headless run the tree is clean, so an answered question goes on from the finished `fail`. In a typed run one uncommitted file of the user's would run the whole suite again after every answer. After such a round the lane holds `<label>.verdict` and `<label>.log` but no `<label>.commit`: the script writes `.commit` only when it found the tree clean outside the state directory at the round's start and at its finish.

**Depends on:** Task 1: `run_gate_round(…, terminal=TerminalRound(…))` is the typed start. A headless call passes `terminal=None` and must not reach this code.

**How the user gets a fresh run.** Some questions tell the user how to have the same round run again. For a headless run they name the `.commit` file, which a round over uncommitted files does not leave. For a typed run they name the round's `<label>.verdict`, which every finished round leaves: once it is deleted, neither `verdict_stands` nor the script's own reuse holds, so the next start runs the gates, over a clean tree and over uncommitted files alike. The script then overwrites that round's log instead of moving it to `replaced/`, which is accepted. This task gives the path; Task 7 puts it into the questions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/started_round.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/src/devscene_flow_host/records/gate_lane.py`
- `devscene-flow-host/tests/test_started_round.py` (new)
- `devscene-flow-host/tests/test_gate_round.py`
- `devscene-flow-host/tests/test_git_tracked.py`
- `devscene-flow-host/tests/test_gate_lane.py`

**Work:**

- [ ] `git_tracked.py`: `same_content_outside(repo_root, commit, folder) -> bool`, whether `commit` and `HEAD` hold the same files outside the repo-relative `folder`. A commit this checkout does not have is `False`. `gate_lane.py`: `gate_verdict_path(state_dir, branch, gate_key, j) -> str`, the repo-relative `<label>.verdict`, beside `gate_commit_path` and composed the same way.
- [ ] `started_round.py`: `StartedRoundStore`, one file per branch, `<stateDir>/.flow_walker_state/started_rounds/<percent-encoded branch>.json`, written whole under `RefusalStore`'s lock, never committed; a missing file and one that does not decode are both `None`. It holds the round's label, the `HEAD` commit at the start, and the fingerprints `uncommitted_changes` gives for every path outside the state directory, less those `stored_as_committed` names.
- [ ] `verdict_stands(…)` in the same module is true when `uncommitted_changes` lists a path outside the state directory now, the record names this label, the lane holds a `pass` or `fail`, `same_content_outside` holds for the recorded commit and the state directory, and the fingerprints now equal the recorded ones. It never looks at the lane's `<label>.commit`. With nothing uncommitted outside the state directory it is false, and the script's own rule decides: a user who deleted `.commit` because a headless run's question said so then gets the fresh run from a session too.
- [ ] `gate_round.py`: a typed start that is not `resumed` first asks `verdict_stands`. When it holds, the verdict is taken from the lane and no script runs. Otherwise the record is written just before the script starts; a round that is joined writes none.
- [ ] The docstring of `started_round.py` states the rule and what it cannot see: a file changed and changed back while the round ran, and a file git ignores.

**Verification:**

- `test_started_round.py`, over lanes that hold a verdict and no `.commit`, as the script leaves them over uncommitted files: the verdict stands with an unchanged uncommitted file, a new file and a deleted one, and after a commit that touches only the state directory. It does not stand once such a file changed, once a commit changed a file outside the state directory, once the `.verdict` file was deleted, for another label, with no record or an unreadable one, or with nothing uncommitted outside the state directory.
- `test_gate_round.py`: a typed start over a standing verdict runs no script; one over a changed file starts the round and writes the record; one after the `.verdict` file was deleted runs the script, once with an uncommitted file in the tree and once with a clean tree whose lane still holds `.commit`; one over a clean tree with a finished verdict runs the script, which answers it. A headless start writes no file under `started_rounds/`. Its other headless cases do not change.
- `test_gate_lane.py`: `gate_verdict_path` as a literal, for a branch name with a slash.

**Deviations from plan:**

- The plan has the record written just before the script starts and never removed. It is also removed when that start fails or is cancelled. A script that refuses before it moves an older `.verdict` aside would otherwise leave that verdict beside a record of the current files, and the next typed start would take it.
- The plan's first condition of `verdict_stands` is that `uncommitted_changes` lists a path outside the state directory. Paths `stored_as_committed` names do not count towards it: `git status` calls such a tree clean, so the script's own rule decides, as the plan asks for a clean tree.
- The docstring names two more things the rule cannot see: a change inside a submodule or an untracked embedded repository, which `uncommitted_changes` leaves out, and a round of the same label started by anything but a typed run since the record was written.
- **Assumption:** a file with a `filter` attribute (Git LFS) counts as uncommitted, as `uncommitted_changes` lists it. In a repository with one, deleting `.commit` over a clean tree does not give a typed run a fresh round, while deleting `.verdict` does. Reversible: one condition in `started_round.py`.
