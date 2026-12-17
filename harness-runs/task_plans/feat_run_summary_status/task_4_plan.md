### Task 4 — Describe the run summary on the three surfaces in the watcher, remote-execution and run-control docs

**Goal:** The developer documents state what Tasks 1–3 built. A task run's `completed` notification names the run summary. A task run's `completed` comment on GitHub carries the summary's outcome line and a link to it. The focused `/devscene:branch-status` view shows the summary.

**Depends on:** Tasks 1, 2 and 3. This task restates the contract each one defines, and changes none of them:

- **Task 1** (`cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit`):
  - a task run's `completed` detail gains the clause `run summary on the branch: <state_dir>/run_summaries/<branch>.md` when the file is committed at the run copy's `HEAD` and the registry engine is `task` or absent;
  - with the headless interactive-test detail, the clause follows it after `; `;
  - a user-review round, a docs run and a task run without the committed file are notified as before.
- **Task 2** (`cli/templates/scripts/remote-run.sh` → `verb_deliver`):
  - for a bundle whose engine is `task` or empty, each `completed` comment (the pull request's, the issue's, and the issue-only one) carries a blank line, the summary's first `**Outcome:** ` line under `## Task run`, verbatim, and `Run summary: <server>/<repo>/blob/<tip>/<state_dir>/run_summaries/<branch>.md`, where `<tip>` is origin's tip after the fetch;
  - that block sits after the comment's text and before the `phases.qa` sentence;
  - no outcome line leaves the link alone, and no file leaves today's comment;
  - a round's comment is unchanged.
- **Task 3** (`plugin/commands/branch-status.md` → step 4, **Run summary (focused single-branch view only; read-only).**):
  - the focused view reads `<state_dir>/run_summaries/<branch>.md` from the same artifact source as the rest of the view;
  - it prints `Run summary (task run): <path>`, the `Outcome:`, and the owed-before-merge and owed-after-merge items verbatim;
  - during or after a user-review round, it says the section was written when the task run completed;
  - with no file, it prints the single line `Run summary: none on <source> yet — a task run writes it when it completes`.

**Constraints this task acts on:** the run-complete step alone writes and commits the summary, and none of the three surfaces writes it. A missing summary is never an error. A user-review round's own section of the summary is later work, so no document may describe one as existing.

**How this task's implementer reads the conventions.** This is the catch-all (`general`) task, so read `.claude/context/conventions.md` → `## Documents of record`, as well as `.claude/context/cli.md` and `.claude/context/plugin.md` for the surfaces described. Each edit is a clause or a sentence added to the paragraph or table cell that already describes that surface. No new section is added.

### Targets

- `docs/watcher.md` → `## 1. The loop in one page`, list item 8, **One notification per lifecycle event**.
- `docs/remote-execution.md`:
  - `## 1. The lifecycle of a remote run`, item 8, **Done.**;
  - the local-commands table's `/devscene:branch-status` row;
  - `### The interactive-test phase`, the bullet beginning *"the single `completed` notification's detail reads"*.
- `docs/github-run-control.md` → `## 5. Lifecycle comments and state labels`, the table's `completed` row.

**Work:**

- [ ] `docs/watcher.md`, item 8: add one sentence. A task run's `completed` notification names its run summary with the clause above, when the file is committed on the run's branch. Any other `completed` notification carries no such clause.
- [ ] `docs/remote-execution.md`:
  - in item 8, **Done.**, after *"posts the `completed` comment on it and on the source issue"*, add that a task run's comment carries the run summary's outcome line and a link to the file at the pushed commit;
  - in the `/devscene:branch-status` row, add the run summary to the focused view's list of what it reads from that source, and the one `none … yet` line printed when there is none;
  - in the interactive-test bullet, say the detail is followed by `; run summary on the branch: <state_dir>/run_summaries/<branch>.md` when the task run's summary is committed on its branch.
- [ ] `docs/github-run-control.md`, the `completed` row's content cell: add that for a task run each comment also carries the run summary's `**Outcome:**` line and a `Run summary:` link to `<state_dir>/run_summaries/<branch>.md` at the pushed commit, and that a round's comment carries neither.

**Verification:**

- Each quoted literal in the edited text matches, character for character, the string Task 1 or Task 2 emits in `cli/templates/scripts/autonomous-watcher.sh` or `cli/templates/scripts/remote-run.sh`. Check each with `grep -F` against that script.
- `git diff --stat` lists exactly `docs/watcher.md`, `docs/remote-execution.md` and `docs/github-run-control.md`.
- Run the scope register's derivation command from the repository root: ``git grep -nE '`completed` notification|^\| `completed` \||focused view reads|focused single-branch view only|One notification per lifecycle event|posts the `completed` comment|summary.s readers' -- docs plugin README.md ARCHITECTURE.md cli/templates/state-dir harness-runs/run_summaries/README.md ':!docs/*-research*'``. It prints no file outside `docs/development.md`, `docs/github-run-control.md`, `docs/remote-execution.md`, `docs/watcher.md`, `plugin/commands/branch-status.md`, `cli/templates/state-dir/run_summaries/README.md` and `harness-runs/run_summaries/README.md`.
