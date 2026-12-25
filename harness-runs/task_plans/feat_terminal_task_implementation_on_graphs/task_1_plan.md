### Task 1 — Let a task's commit leave named files out

**Goal:** `commit-on-branch.sh --unit task` takes `--leave-out <file>`, a list of paths it neither stages nor counts, so that a task's commit can be made beside uncommitted changes of the user's.

**Where this task stops.** No caller passes the flag yet: the flow host starts to in Task 4, and only in a run typed in a terminal. A call without the flag behaves exactly as today. The copies under `scripts/` are Task 17's.

### Targets

- `cli/templates/scripts/commit-on-branch.sh`
- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/test/commit-on-branch-unit.test.mjs`
- `cli/test/unit-commit-lib.test.mjs`

**Work:**

- [ ] `unit-commit-lib.sh`: `ucl_stage_set` takes an eighth, optional argument, the absolute path of a file of NUL-separated repo-relative paths. A listed path that equals one of them whole is skipped as the observations file is: not staged, not work, not counted in `UCL_CHANGED_COUNT`. The plan path is staged whatever the list holds. A list that cannot be read is `ucl_fail`, return `2`. It must run under bash 3.2.
- [ ] `commit-on-branch.sh`: `--leave-out <file>`, taken by `--unit task` alone, once, with a value; any other form refuses it with the usual usage line. The value is judged as `--plan` is: refused with exit `1` and a `refusing to commit:` line naming the flag, before the tick, when it is absolute, has a `..` segment, does not sit under `<stateDir>/`, is reached through a symbolic link or is not a regular file.
- [ ] `commit-on-branch.sh`, text: the `Usage` and `FE_USAGE` lines, `THE UNIT AND ARTIFACT FORMS`, `THE PLAN PATH IS NOT TRUSTED`, `THE STAGE SET` (what is left out, that `--require-work` does not count it, and that it stays as the working copy and its index hold it) and one `REPRO` case.
- [ ] `commit-on-branch-unit.test.mjs`: a task beside a modified, a deleted, a staged and an untracked file that are listed is committed without them, and each is afterwards byte for byte, and in git's index, as it was; `--require-work` with only listed files changed is exit `5` with nothing ticked; a list naming the plan still commits the tick; a path with a blank and one with a newline are left out; every refusal above leaves the index, the git index and the branch byte-identical.
- [ ] `unit-commit-lib.test.mjs`: `ucl_stage_set` with a list, with an empty list, without the argument, and with a list that cannot be read.

**Verification:**

- Both test files pass, their existing cases unchanged.
- A path that only starts with a listed one, such as `src/a.txt.bak` beside a listed `src/a.txt`, is still committed.
- `git diff` shows no change to the staging, commit or push of any other form.

**Deviations from plan:**

- `commit-on-branch.sh` drops the listed paths a second time, after its staging loop and only when `--leave-out` is given. The `--findings` folder is staged whole, so skipping a listed path in `ucl_stage_set` alone would still have committed one under that folder.
- **Assumption:** a ledger line that `--flip` ticks in the same call is committed even when the list names the ledger, as the plan is. Reversible: one condition in that second drop, and no caller lists the ledger yet.
- **Assumption:** `--leave-out ''` is refused (`names no path`), not ignored as an empty `--findings` is, because an ignored list would commit the user's files. Reversible: one condition.
- The list file is not left out by itself: git must ignore it or it must list itself. The wrapper's header says so; Task 2 chooses where the file goes.
