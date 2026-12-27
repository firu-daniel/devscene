### 1. `<ledger_hash>` is the newest ledger write, so fixes made before a takeover drop out of the round's observations

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override I — improvement observations intake (autonomous fork only)`, step 1 of **D.2 Done summary.**) — "read it newest first, down to the first `chore: Add flow-progress ledger for <branch>`"
**Class:** Wrong action from operative text
**Failure:** If the session of a round follows step 1 after a headless run took the round over between two fixes, then `<ledger_hash>` is a commit made after the first fixes, and a finding closed without a fix before it gets no entry in `<state_dir>/improvement_observations/<branch>.md`.

Step 1 takes the newest commit with the subject `chore: Add flow-progress ledger for <branch>` and calls it the round's own ledger write. One round can hold several commits with that subject:

- `commit_ledger` (`devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`) runs on every start of the round and commits the ledger under that subject whenever the file differs from `HEAD`.
- A headless run that takes over a round started in a terminal marks the open `R4` as `[-]` just before that commit (`devscene-flow-host/src/devscene_flow_host/host/ledger_skips.py` → `skip_interactive_tests`), so the takeover always makes such a commit.
- An uncommitted ledger edit does the same. `devscene-flow-host/tests/test_terminal_fixes_users_changes.py` → `test_an_edit_of_the_ledger_goes_into_the_runs_next_commit` expects that commit between the committed plan and the first fix.

`docs/flow-graph-walker.md` (**The round's own ledger write is the one boundary for every figure.**) and `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` (`RoundScope`) state the right rule: the round starts at the **first** such commit whose ledger names the round, because a relaunch can commit the ledger again.

Step 1 is older than this branch, but this branch makes three more inputs of the observations step depend on it, all in the same override:

- the findings closed without a fix;
- the fixes' index-only commits;
- the review files counted as the fixes' review rounds (`git log --diff-filter=A … <ledger_hash>..HEAD`).

The flow host makes no entry for any of these in a typed round, so what the session misses is recorded nowhere. The recorded assumption in `harness-runs/task_plans/feat_terminal_review_round_fixes_on_graphs/task_17_plan.md`, that "the round's own ledger commit" limits them to this round, holds only when the right commit is found.

Confirmed by reading the files named above. No round was driven through a takeover for this finding.

**Fix:** in `plugin/instructions/user_review_fixes_instructions_autonomous.md`, replace the whole of step 1 under **D.2 Done summary.** in `## Override I` with:

```markdown
1. Read the first line of `<state_dir>/flow_progress/<branch>_progress.md`. Run `git log --format='%h %s'` and read it newest first. At each `chore: Add flow-progress ledger for <branch>` line, run `git show <hash>:<state_dir>/flow_progress/<branch>_progress.md` with that line's hash and compare its first line with the one you read. Go on while the two are equal, and stop at the first that differs or at the end of the log. The last hash whose first line was equal is `<ledger_hash>`.
```

Change nothing else for this finding. The first bullet list of `## Override I`, steps 2 and 3, and step 1 of `## Override J`'s **D.2 Done summary.** all take `<ledger_hash>` from this step, so they are corrected with it.
