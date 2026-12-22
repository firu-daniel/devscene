### Task 9 — Add the `write-round` and `put-back` verbs

**Goal:** Give the engine session two commands: one that writes the active round's section, and one that leaves nothing modified or staged when that section could not be committed.

**Depends on:** Task 5, `read_round_number(repo_root, state_dir, branch) -> int` and `RoundScope(repo_root, config, branch, number)`; Task 6, `read_review_round_phases(scope, config)`; Task 7, `read_review_round_review(scope, config)`; Task 8, `render_review_round_section(number, phases, review, *, branch, state_dir)` and `append_section(repo_root, state_dir, branch, heading, section, needles)`.

### Targets

- `devscene-run-report/src/devscene_run_report/commands/run_summary.py`
- `devscene-run-report/tests/test_review_round_command.py` (new)
- `devscene-run-report/tests/test_run_summary_command.py`
- `devscene-run-report/README.md`

**Work:**

- [ ] `write-round <branch>`: takes the round from the ledger, never from the caller. It prints what `write` prints: `written: <path>` or `unchanged: <path>`, then the section. A ledger that is missing or is not a round's exits `2`, because the section could not be named. Any other unreadable source is a line in the section, exit `0`.
- [ ] `put-back <branch>`: puts the summary file back to its bytes at `HEAD` through `replace_file`, and clears it from the index with `run_git(repo_root, "reset", "-q", "HEAD", "--", <rel>)`. Where `HEAD` does not hold the file, the file stays on disk, untracked and unstaged, so the next round adds its section below this one and commits both. It prints `put back: <path>`, or `unchanged: <path>` when there was nothing to do. A failed git call exits `2`. The docstring says why it exists: a round's launch parks on any modified or staged tracked file, and after exit 4 the commit wrapper leaves its paths staged.
- [ ] `USAGE` names the three forms on one line: `usage: devscene-run-summary write <branch> | write-round <branch> | put-back <branch>`. The one case in `test_run_summary_command.py` that quotes the usage line takes the new text; no other case there changes.
- [ ] `test_review_round_command.py`, in the shape of `test_run_summary_command.py` → `_repo`, with the shipped `commit-on-branch.sh` copied in. Plant one branch with a task run and its section, round 1 and its section, then round 2, each with its own fixes, test fixes, gate rounds, assumptions, dispositions, observations and digest blocks. Then:
  - round 2's section is the literal expected text, and the bytes before it are unchanged;
  - it is committed with `--artifact run-summary --flip R5`, one commit holding the summary and the ledger; a second `write-round` answers `unchanged` and changes no byte;
  - a branch with no summary file gets one;
  - a broken observations file costs its own line only;
  - no planted machine path is in the committed file;
  - `put-back` after a modified file, a staged file, and a new staged file each leaves `git status --porcelain` with no line but a `??` one; a later `write-round` over that untracked file keeps its section.
- [ ] `README.md`: `## What it is` says the package writes a task run's and a round's section, and `## The command line` gives the three forms, each one's output, and the exit table.

**Verification:**

- `write <branch>` on a user-review ledger behaves as before this task: the verb still writes the task run's section only.
- The two test files pass.
- Each command form in the README sits in a fenced block, one per line.
