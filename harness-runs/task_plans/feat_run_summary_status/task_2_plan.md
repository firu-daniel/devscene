### Task 2 — Carry the run summary's outcome line and link in a task run's `completed` comment

**Goal:** When a GitHub job completes a task run, `remote-run.sh deliver` adds two things to each `completed` comment it posts: the run summary's `**Outcome:**` line, and a link to `<state_dir>/run_summaries/<branch>.md` at the pushed commit. It never copies in the file's contents. A user-review round's `completed` comment, a docs run's, and a task run's without the file are posted exactly as today.

**Constraints this task acts on:**

- The run-complete step alone writes and commits the summary, and the job's own `push-branch.sh` pushes it before `deliver` runs. `deliver` only reads it from origin. It never writes, commits or pushes anything new.
- A missing summary is never an error. Without one, the comment is today's, and `deliver` prints one plain (non-`::warning::`) line saying it has none.
- `deliver` keeps its contract: it always exits 0, and it writes at most the comments, flips and labels its header lists today.
- No file under the repository root's `.github/workflows/` changes, and neither does `cli/templates/github/workflows/devscene-run.yml`. The `deliver` step already fetches the branch and needs no new permission. Edit the shipped template only: the self-adopted `scripts/remote-run.sh` is refreshed by the post-merge re-render, so no task edits it.

**Where this layer stops.** This task changes `deliver` alone. `report completed` keeps posting nothing ("completed is posted by deliver"). The watcher's local notification belongs to Task 1. `docs/github-run-control.md` → the `completed` row and `docs/remote-execution.md` describe the comment, and Task 4 updates them.

### Targets

- `cli/templates/scripts/remote-run.sh` → `verb_deliver` and `deliver_comment`, plus the header's `deliver` paragraph (the one beginning *"Then one `completed` comment"*).
- `cli/test/remote-deliver.test.mjs`: new cases, and its header's rule extended to cover them.

**The contract this task defines (Task 4 restates it):**

- **Applies when:** the bundle's `engine` is `task` or empty, so `noun` is `run`. A `user_review` or `docs` engine is never read for a summary.
- **Read from origin.** After `forge_fetch_branch "$branch"`, which `verb_deliver` already calls:
  - `<state_rel>` is `hr_state_dir "$root"` with any trailing `/` stripped;
  - `<path>` is `<state_rel>/run_summaries/<branch>.md`;
  - `<tip>` is `git -C "$root" rev-parse "refs/remotes/origin/$branch"`;
  - the file is `git -C "$root" show "refs/remotes/origin/$branch:<path>"`.
- **The no-summary case.** An unresolved state directory, an unreadable tip, or a non-zero `show` means there is no summary. `deliver` prints one line, `remote-run.sh: deliver: <branch> has no run summary at <path> on origin; the completed comment carries none` (with `<path>` as `<state_dir>/run_summaries/<branch>.md` when the state directory did not resolve), and posts today's comments.
- **The outcome line** is the first line beginning `**Outcome:** ` that comes after the line exactly `## Task run` and before the next line beginning `## `. The producer's shape is `devscene-run-report/src/devscene_run_report/render/summary_templates/task_run.md`. Take the line verbatim, with any trailing carriage return stripped.
- **The summary block** is appended to each `completed` comment's text, after that text and before the `phases.qa` sentence. It is a blank line, then the outcome line, then `Run summary: <FORGE_SERVER>/<FORGE_REPO>/blob/<tip>/<path>`. A summary with no outcome line gets the blank line and the `Run summary: …` line only. After the block come the `phases.qa` sentence, the run URL and the marker, unchanged.
- **Where it appears:** every `completed` comment of a task run carries the same block:
  - the pull request's comment;
  - the issue's comment that names the pull request;
  - the issue-only comment posted when no pull request could be opened.

**Work:**

- [ ] `verb_deliver`: when `noun` is `run` and the engine is `task` or empty, read the summary once, after the fetch and before any comment is built. Hold the block in one variable, empty for no summary. Every `deliver_comment` call of this invocation reads that variable. Read nothing for any other engine.
- [ ] `deliver_comment`: when the block is non-empty, append it to `<text>` before the `phases.qa` sentence, so all three comment sites receive it through the one function.
- [ ] Header, the `deliver` paragraph: add the block's rule. State which engines it applies to, where the file and tip are read, the outcome-line selection, the link form, the no-summary line, and that a round's comment is unchanged.
- [ ] `cli/test/remote-deliver.test.mjs`: commit `devscene/run_summaries/feat_x.md` to the fixture's origin `feat_x` in the producer's shape: `# Run summary — feat_x`, a blank line, `## Task run`, a blank line, `**Outcome:** ready for review — 3 commit(s) on feat_x ahead of origin/dev, 0 not on the remote`, then the `### Phases` heading. Read the expected `<tip>` from the fixture's origin with `git rev-parse`. Expected texts are literals written in the test. Write cases for:
  - a `task` bundle with an open draft: both comment bodies contain the outcome line and `Run summary: https://github.com/octo/fixture/blob/<tip>/devscene/run_summaries/feat_x.md`, before the marker;
  - a `task` bundle with no summary on origin: neither body contains `Run summary:`, and the output carries the no-summary line;
  - a `user_review` bundle on a branch whose summary is committed: neither body contains `Run summary:`, and no no-summary line is printed;
  - a summary with no `**Outcome:**` line: the bodies carry the `Run summary:` link alone;
  - the create-failure arm (no pull request, issue only): the issue's comment carries the block.

**Verification:**

- `npm test --workspace cli -- test/remote-deliver.test.mjs` passes, run from the repository root as one plain foreground command.
- `git diff -- cli/templates/scripts/remote-run.sh` touches only `verb_deliver`, `deliver_comment` and the header's `deliver` paragraph. `verb_report` is unchanged.
- `git diff --name-only` lists no path under `.github/`, `cli/templates/github/` or `scripts/`.
