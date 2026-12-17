### Task 1 — Name the run summary in a task run's `completed` notification

**Goal:** When a task run completes and its run summary file is committed on the branch, the watcher's `completed` notification names that file's repo-relative path. Every other `completed` notification is sent exactly as today: a task run without the file, a user-review round, and a docs run.

**Constraints this task acts on:**

- The run-complete step alone writes and commits `<state_dir>/run_summaries/<branch>.md`: the run driver's, or the engine session's when script-driven planning is off. The watcher only reads whether the file is there. It never writes, commits or renders it.
- A missing summary is never an error. Without the file, the notification is the one sent today, and the watcher logs no new line about the file.
- Edit the shipped template only. The self-adopted copy `scripts/autonomous-watcher.sh` is refreshed by the post-merge re-render, so no task edits it.

**Where this layer stops.** This task changes the notification's `detail` argument only. `autonomous-notify.sh` stays as it is: it already appends a non-empty detail to the `completed` message. The GitHub job's `completed` comment belongs to Task 2, which changes `remote-run.sh deliver`. In job mode, the watcher's `job_report` keeps withholding the detail, and `remote-run.sh report completed` keeps posting nothing. `docs/watcher.md` and `docs/remote-execution.md` describe this detail, and Task 4 updates them.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit`, its zero-exit `completed` arm. Also the comment above that arm.
- `cli/test/watcher-completed-summary.test.mjs` (new): this change's own suite.

**The contract this task defines (Task 4 restates it):**

- **The summary clause** is `run summary on the branch: <state_rel>/run_summaries/<branch>.md`. `<state_rel>` is the run copy's resolved state directory, `run_state_dir`'s answer with any trailing `/` stripped. For example: `run summary on the branch: devscene/run_summaries/feat_x.md`.
- **The clause applies only when all of these hold:**
  - the run's registry `engine` is `task`, or is empty (the registry reads an absent engine as `task`);
  - the state directory resolved;
  - the file is committed at the run copy's `HEAD`, checked with `git -C "$worktree" cat-file -e "HEAD:<path>"`. A file present in the working tree but not committed does not count.
- **How the clause enters the detail:**
  - with no other detail, the detail is the clause alone;
  - with the headless interactive-test detail (`headless_qa_skipped`), the detail becomes `ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test <branch> from a terminal session; run summary on the branch: <path>`. That is today's detail, then `; `, then the clause.
  - In every other case the call is exactly today's: `notify completed "$branch" "$log_path"`, or the headless-skip form unchanged.

**Work:**

- [ ] `autonomous-watcher.sh` → `classify_run_exit`: in the `completed` arm, after the registry writes and the `completed — branch ready for review` log line, apply the summary clause under the contract above, then make the single `notify completed` call. Use the `state_rel` and `worktree` that function already resolved; do not re-resolve the state directory. A failed `cat-file` means "no file". It never changes the classification, the registry record or the exit.
- [ ] `autonomous-watcher.sh`: extend the comment on the `completed` arm, or the function's header comment, with one sentence stating the clause, its three conditions, and that the notification is otherwise unchanged.
- [ ] `cli/test/watcher-completed-summary.test.mjs` (new): open the file with the header the testing bar requires (*"The rule this suite enforces"*). Build the fixture as `cli/test/watcher-headless-qa-skip.test.mjs` → `createSkipFixture` does, through `createWatcherFixture` (`cli/test/helpers/watcher.mjs`). The stub (`setStub`) writes, and where a case needs it commits, `devscene/run_summaries/feat_x.md` in the run copy. Its content takes the producer's real shape: `# Run summary — feat_x`, a blank line, `## Task run`, a blank line, then a line `**Outcome:** …`. That shape comes from `devscene-run-report/src/devscene_run_report/render/run_summary.py` → `SUMMARY_HEADER` and `devscene-run-report/src/devscene_run_report/render/summary_templates/task_run.md`. Write one case per arm, each asserting the recorded `completed` notification's `detail` with a literal written in the test:
  - `phases.qa` `false`, a task launch whose stub commits the file: the detail equals `run summary on the branch: devscene/run_summaries/feat_x.md`;
  - `phases.qa` `false`, a task launch with no file: the detail is today's, with no `run summary` text;
  - a task launch whose stub writes the file but does not commit it: no `run summary` text;
  - a `user_review` launch, then a `docs` launch, on a branch whose file is committed: no `run summary` text in either;
  - `phases.qa` `true`, a task launch whose stub commits the file: the detail equals the joined form above, with `feat_x` substituted.

**Verification:**

- `npm test --workspace cli -- test/watcher-completed-summary.test.mjs` passes, run from the repository root as one plain foreground command.
- `git diff -- cli/templates/scripts/autonomous-watcher.sh` shows changes only in `classify_run_exit`'s `completed` arm and its comment. No other `notify` call changed, and `job_report` is untouched.
- `git diff --name-only` lists no path under `scripts/`, and none under `cli/templates/scripts/` other than the watcher.

**Deviations from plan:**

- The fourth case is split into two: a `user_review` launch after a task launch whose stub commits the summary, and a `docs` launch on its own fixture whose stub commits the summary in its copy. A `docs` launch cuts a fresh working copy through `create-worktree.sh (docs)`, which failed over the copy the earlier launches left (`create-worktree.sh failed for 'feat_x'`), so it cannot follow them in one fixture. Both still assert the file is committed at the copy's `HEAD` and that the detail has no `run summary` text.
