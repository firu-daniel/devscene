### Task 3 — Describe branch-status's branch reads in the remote-execution guide

**Goal:** Make `docs/remote-execution.md` describe what `/devscene:branch-status` now reads for a run on GitHub: the run's committed artifacts on `origin/<branch>`, as of the main checkout's last fetch. The phase comes from the flow-progress ledger, and the focused view lists the review findings, documented blocks and statistics. The guide should no longer imply that the synced `<branch>.remote.log` is the digest's only view of the run.

**Depends on:** Tasks 1 and 2. Task 1 makes `plugin/commands/branch-status.md` do the following, and this task restates it for an adopter rather than citing the plugin:

- For a remote record, and for a branch with no local record, the command reads `refs/remotes/origin/<branch>` in the main checkout with `git log` / `git ls-tree` / `git show`. It never fetches.
- It prints the branch tip's short hash, commit time and subject, as of the main checkout's last fetch. It then prints the refresh command in its own fenced block for the operator to run, separate from that line, and does not run it.
- An absent remote-tracking ref, because the branch was never fetched or was deleted after merge, is reported as not available.
- The phase line comes from the committed flow-progress ledger's first open entry, for local runs too.
- The focused view's "reached review" test admits a run when **any** of these holds, ledger or no ledger: the ledger shows `Bg` ticked or is a user-review ledger; review artifacts exist in the source the run is read from (the worktree for a local run, the branch on GitHub otherwise); or, for a local run, its status is `completed` or `failed`. The ledger adds a way in and narrows nothing. A remote run's last-synced status never causes the view to be skipped. That test is applied only when the run's source is available: a run whose source is unavailable (its remote-tracking ref is absent, or a local run's worktree was removed) gets the one-line "artifacts are unavailable" note in place of the "no review artifacts yet" skip, whatever its status.
- The focused view's review findings, test fix plans, user reviews, documented blocks, statistics and run analytics are read from the same source.
- Watcher-side events and the job's `run.log` are not on the branch. `remote-run.sh status` and the run page remain their source.

Task 2 records the command as a ledger reader in the plugin's own contract. This task edits only the adopter-facing guide and changes no plugin file.

**Story-wide constraints this task acts on:**

- Every command an adopter is meant to run sits in a fenced block, one command per line, never inline in a table cell or joined with prose (`harness-runs/lessons.md` → *"Every command an adopter is meant to run sits in a fenced block…"*).
- Name the surface in the adopter's terms, not internal vocabulary, and rename no wire identifier (`harness-runs/lessons.md` → *"Name an adopter-facing surface with the term adopters already arrive with…"*).
- Keep the document's existing `<stateDir>` spelling, which is the guide's own convention for the configured key.
- `docs/` is the `general` layer (`.claude/context/conventions.md` → `## The layers`).

### Targets

- `docs/remote-execution.md`

**Work:**

- [ ] In the table under **What each local command does for a remote run.**, rewrite the `/devscene:branch-status` row.
  - Keep its existing statements: `remote-run.sh status` once; `remote-run.sh list` once with no argument, with the `on GitHub, no local record: <branch> <url>` line byte-for-byte; the bundle read for a branch with no record; *"It writes nothing and never syncs."*
  - Replace *"and reads the synced `<branch>.remote.log`"* with the contract restated above, in prose. Say that the synced log is still shown when it exists.
  - Name no command inline.
- [ ] After the paragraph that follows the table, the one beginning *"Each command's dispatch is `chain: 0`"*, add a short paragraph. It says the branch the digest reads is as current as this checkout's last fetch, and that the digest prints the tip it read. Follow it with a fenced `bash` block holding the one refresh command, run from the main checkout:

  ```bash
  git fetch origin <branch>
  ```

  End the paragraph by saying that `branch-status` itself never runs it, which keeps the command read-only.

**Verification:**

- `grep -n 'remote.log' docs/remote-execution.md` no longer presents the synced log as the digest's only view of the run. Any remaining hit says the log is shown when it exists.
- `grep -nE 'fetch origin <branch>' docs/remote-execution.md` hits only inside the new fenced block, never in a table cell or a prose sentence. The existing bare `git fetch origin` block in the `### Upgrading` procedure does not match this pattern; it is outside this task and stays unchanged.
- `grep -n 'on GitHub, no local record: <branch> <url>' docs/remote-execution.md` still matches the row byte-for-byte.
- Read the rewritten row against the contract restated under **Depends on**. Every behaviour listed there appears in the row or the new paragraph, and nothing in them claims a read the command does not make.
