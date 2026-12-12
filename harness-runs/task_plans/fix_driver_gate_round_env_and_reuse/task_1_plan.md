### Task 1 — Reuse a verdict across state-directory commits and keep a replaced run's log

**Goal:** Make `run-test-suite.sh` answer a finished verdict of a label while nothing outside the state directory has changed since, even when HEAD has moved, and make a run that replaces a finished run of the same label keep that run's log and verdict.

**Why.** `verdict_reusable` compares HEAD with `<label>.commit` as strings, so a commit that touches only the state directory makes the whole suite run again. The run driver makes such a commit at the end of every drive. The new run then truncates the earlier run's log, so the earlier failure cannot be diagnosed.

**Where this layer stops.** This task changes the wrapper and its own suite only. It does not touch `launch-sandboxed-gates.sh`, which reaches this reuse through `run-test-suite.sh --no-detach <label>`; Task 2 proves the behaviour through the launcher and updates the lane's other descriptions under `cli/`. Task 3 rewords the plugin's sentences about the reuse, Task 4 fixes the environment the driver starts the launcher with, and Task 5 updates the developer docs. The self-adopted copy `scripts/run-test-suite.sh` is **not** edited: the owner re-renders it after merge, as #592 did.

**The contract later tasks rely on:**

- *Reusable:* `.verdict` holds a verdict line, `.commit` names a commit, the tree outside the state directory is clean, and that commit and HEAD have the same content outside the state directory.
- *Replaced run:* before a new run of `<label>` starts, a finished earlier run's files move to `<lane>/replaced/<label>.<n>.log`, `.verdict` and `.commit`, where `<lane>` is `<state_dir>/test_run_logs/<sanitized branch>` and `<n>` counts up from 1 per label.

### Targets

- `cli/templates/scripts/run-test-suite.sh` — the reuse test, the cleanliness test, the replaced-run step, the header.
- `cli/test/run-test-suite.test.mjs` — the cases below and the file header's rule.

**Work:**

- [ ] **Reuse on content, not on HEAD.** Add a helper that answers whether two commits are the same outside the state directory. Equal ids are the same. Otherwise both must be full hex object ids (40 or 64 digits) and `git diff-tree -r --quiet --ignore-submodules=none <a> <b> -- . ":(exclude)<state dir>"`, run from the root, must exit 0. `-r` is required: without it a change inside the state directory reads as a difference. Any other exit, such as an object this checkout does not have, means not the same. The hex check comes first because `.commit` is session-writable and its line would otherwise reach git as an option. Use the state directory with leading `./` stripped, as `clean_tree_commit_var` does, from one shared place. `verdict_reusable` uses the helper in place of the string comparison. At the end of a run, write `.commit` when both the start and the finish commit are non-empty and the helper calls them the same, so a state-directory commit made *during* a run does not lose the verdict; the line written stays the start commit.
- [ ] **A sandbox placeholder is not a dirty tree.** Under the launcher's `bwrap` vector each absent protected path is pinned by `--ro-bind /dev/null <p>`. `git status` lists such a path as untracked although it reads as a character device there (`docs/sandbox-verification.md` §5 F9; §6, "Claude Code's built-in protected paths in a run copy"), so on a bubblewrap host `.commit` is never written and no verdict is reusable. In `clean_tree_commit_var`, keep the one `status` call, its `--no-optional-locks` and its failure check, then read its output line by line: a `?? <path>` line whose path, relative to the root, passes `[ -c ]` is skipped, and any other line makes the tree dirty. A path git prints quoted fails `[ -c ]` and so stays dirty, which is the safe answer.
- [ ] **Keep the replaced run.** Both places that clear the lane before a run (the no-detach block and the run form) call one new function first. When `<label>.verdict` exists it creates `<lane>/replaced/`, picks the first `<n>` for which none of the three names exists, and moves the files that exist with `mv`, in the order `.commit`, `.log`, `.verdict`: with `.commit` gone first, an interrupted move can never leave a verdict that is reused without its log. A failed `mkdir` or `mv` is `refuse "cannot keep the replaced run of '<label>' in '<dir>'"`, before any gate starts. With no `.verdict` there is no finished run, and the log is truncated as today. The subdirectory is deliberate: `run-analytics.sh` reads `<lane>/*.verdict` and `gate-round-lib.sh` reads `<lane>/*.gates.tsv`, so a replaced run beside the live files would count as a round of its own. The function deletes nothing, and the existing `rm -f` lines stay as they are. A gate's own records (`<label>.<suffix>`) are not moved.
- [ ] **Header.** Update `THE LOG IS VERSIONED PER ROUND`, `ONE RUN PER LABEL`, `BESIDE THE LOG` and the exit map's `2` entry to the contract above, and the comments over the changed functions. Keep those paragraph titles byte for byte, because other files cite them. State three residuals: a gate that reads the commit history, rather than the tree, is not re-run for a state-directory commit; commits outside the state directory that cancel out leave the verdict reusable, because the content is the same; and a replaced `fail <log path>` line still names the live log's path, so its own log is the `.log` beside it under `replaced/`.
- [ ] **Cases in `run-test-suite.test.mjs`**, each "not reused" case first proving its baseline is reused, as the suite's existing ones do. Update the header's rule to match.
  - Reused after a commit that touches only the state directory, for `pass` and for `fail`, through the existing `assertReused`; and by `--no-detach`, which runs no gate.
  - Reused when that commit lands while the gate is held on its release file.
  - Not reused after a commit touching the state directory and a file outside it together, after an uncommitted edit to a tracked file outside it, and with `.commit` holding `HEAD` or an id the repository does not have. The existing moved-HEAD and untracked-file cases stay.
  - Reused with an untracked `device`-shaped placeholder at the root, planted by `helpers/runner-git-shim.mjs` → `plantPlaceholder` (its link to `/dev/null` is that module's stand-in for the device). Extend that case so an ordinary untracked file beside it starts a fresh run.
  - A replaced `fail` run's log, verdict and commit are byte-equal under `replaced/task_round_1.1.*` after a fresh run by the run form; a second replacement, by `--no-detach`, adds `.2.*` and leaves `.1.*` unchanged; the live files are the newest run's; a reuse creates no `replaced/`.
  - With a regular file planted at `<lane>/replaced`, the run form exits 2 with the refusal line, runs no gate, and leaves the earlier log and verdict as they were.

**Verification:**

- `npm test --workspace cli -- test/run-test-suite.test.mjs` passes. Read the counts and the exit status.
- `grep -nE '^# (THE LOG IS VERSIONED PER ROUND|ONE RUN PER LABEL|BESIDE THE LOG)' cli/templates/scripts/run-test-suite.sh` still finds each title.
- `git diff --stat` touches only the two target files.

**Deviations from plan:**

- Evidence downgrade: the claim "`npm test --workspace cli -- test/run-test-suite.test.mjs` passes" was not met by a foreground run. The tool layer moved the command to the background after 180 s, so by the test-run rule it counts as not run, and its counts were not read. The claim rests on the output returned before the move, which showed only `ok 48` to `ok 54` (the tool cut the lines before them; 54 is the "commit touching the state directory and a file outside it" case), and on the tool layer's own completion notice, which gave exit code 0. No result was read for the cases after 54: the other three "not reused" cases, the placeholder, the two kept-run cases. The Run gates phase's `commands.test` run verifies the file.
