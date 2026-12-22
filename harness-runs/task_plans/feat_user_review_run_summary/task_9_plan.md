### Task 9 — Add the `write-round` and `put-back` verbs

**Goal:** Give the engine session two commands: one that writes the active round's section, and one that leaves nothing modified or staged when that section could not be committed.

**Depends on:** Task 5, `read_round_number(repo_root, state_dir, branch) -> int` and `RoundScope(repo_root, config, branch, number)`; Task 6, `read_review_round_phases(scope, config)`; Task 7, `read_review_round_review(scope, config)`; Task 8, `render_review_round_section(number, phases, review, *, branch, state_dir)` and `append_section(repo_root, state_dir, branch, heading, section, needles)`.

### Targets

- `devscene-run-report/src/devscene_run_report/render/put_back.py` (new)
- `devscene-run-report/src/devscene_run_report/commands/run_summary.py`
- `devscene-run-report/tests/test_put_back.py` (new)
- `devscene-run-report/tests/test_review_round_command.py` (new)
- `devscene-run-report/tests/test_run_summary_command.py`
- `devscene-run-report/README.md`

**Work:**

- [ ] `write-round <branch>`: takes the round from the ledger, never from the caller. It prints what `write` prints: `written: <path>` or `unchanged: <path>`, then the section. A ledger that is missing or is not a round's exits `2`, because the section could not be named. Any other unreadable source is a line in the section, exit `0`.
- [ ] `put-back <branch>`, in two layers, because writing the summary file is `render`'s work and exit statuses are `commands`':
  - `render/put_back.py`: `put_back_summary(repo_root, state_dir, branch) -> PutBackResult`, a frozen dataclass holding `status: Literal["put back", "unchanged"]`. It is `unchanged` when `git status --porcelain -- <rel>`, through `run_git`, prints nothing or only a `??` line. Otherwise it works in this order: read the file's `HEAD` bytes (`git_tracked` → `committed_bytes`); where `HEAD` holds the file, rewrite it to those bytes through `replace_file`; then clear it from the index with `run_git(repo_root, "reset", "-q", "HEAD", "--", <rel>)`; and raise the `RecordError` for a failed unstage last. The bytes go back first because only the unstage needs `.git/index.lock`, and a launch compares the file on disk with `HEAD`, so a restored file parks nothing even while it is still staged. Where `HEAD` does not hold it, the file stays on disk, untracked and unstaged, so the next round adds its section below this one and commits both. `run_git` does not raise, so a non-zero exit is turned into a `RecordError` naming the command and git's first stderr line. The docstring states the rule, the order and its reason, what it leaves out (committing, and printing or choosing an exit status), and why it exists: a round's launch parks on any modified or staged tracked file, and after exit 4 the commit wrapper leaves its paths staged.
  - `commands/run_summary.py`: checks the verb's one argument, calls `put_back_summary`, prints `<status>: <path>`, the summary's repo-relative path, and exits `2` on a `RecordError` or an `OSError` through today's `failure`. It writes no file and runs no git for the restore.
  - `test_put_back.py`, calling the function directly: a modified file, a staged file, and a file modified again after staging each get their `HEAD` bytes back and a clean index; a new staged file keeps its bytes and becomes untracked; an untracked file, an absent file and an unmodified file are `unchanged`; with a planted `.git/index.lock` over a committed summary that is modified and staged, the call is a `RecordError` and the file holds its `HEAD` bytes; a failed git call is a `RecordError`.
- [ ] `USAGE` names the three forms on one line: `usage: devscene-run-summary write <branch> | write-round <branch> | put-back <branch>`. The one case in `test_run_summary_command.py` that quotes the usage line takes the new text; no other case there changes.
- [ ] `test_review_round_command.py`, in the shape of `test_run_summary_command.py` → `_repo`, with the shipped `commit-on-branch.sh` copied in. Plant one branch with a task run and its section, round 1 and its section, then round 2, each with its own fixes, test fixes, gate rounds, assumptions, dispositions, observations and digest blocks. Then:
  - round 2's section is the literal expected text, and the bytes before it are unchanged;
  - it is committed with `--artifact run-summary --flip R5`, one commit holding the summary and the ledger; a second `write-round` answers `unchanged` and changes no byte;
  - a branch with no summary file gets one;
  - a broken observations file costs its own line only;
  - no planted machine path is in the committed file;
  - the `put-back` verb, through `main`, after a modified file, a staged file, and a new staged file each prints `put back: <path>`, exits `0` and leaves `git status --porcelain` with no line but a `??` one; a later `write-round` over that untracked file keeps its section.
- [ ] `README.md`: `## What it is` says the package writes a task run's and a round's section, and `## The command line` gives the three forms, each one's output, and the exit table.

**Verification:**

- `write <branch>` on a user-review ledger behaves as before this task: the verb still writes the task run's section only.
- `commands/run_summary.py` calls neither `replace_file` nor `run_git`.
- The three test files pass.
- Each command form in the README sits in a fenced block, one per line.
