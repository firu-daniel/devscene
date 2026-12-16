### Task 6 — Mirror Task 1's wrapper comment into the self-adopted `scripts/commit-on-branch.sh`

**Goal:** Keep this repository's self-adopted commit wrapper byte-identical to the template it was copied from. Apply Task 1's comment edit to `scripts/commit-on-branch.sh`, so both copies say the run driver commits the run reports record at the end of each row that changes it and again when its drive ends.

**Depends on:** Task 1, which edits the THE STAGE SET comment in `cli/templates/scripts/commit-on-branch.sh`: the sentence beginning *"The branch's run reports record, the path `--artifact run-reports` commits, is left out the same way:"*. Before this branch the two files were byte-identical (`cmp` exits 0). This task copies Task 1's edit and nothing else.

**How this task reads the conventions.** This is the catch-all `general` task. `scripts/` at the root is `init`'s output in this checkout (`.claude/context/conventions.md` → `## Documents of record`). The outer-loop scripts are copied byte for byte rather than rendered, so the right state is identity with the template, not a reworded copy.

### Targets

- `scripts/commit-on-branch.sh`: the same comment lines Task 1 changed in the template.

**Work:**

- [ ] Apply exactly the hunk Task 1 made to `cli/templates/scripts/commit-on-branch.sh` to `scripts/commit-on-branch.sh`, so the two files are identical again. Change no other line.

**Verification:**

- `cmp cli/templates/scripts/commit-on-branch.sh scripts/commit-on-branch.sh` exits 0.
- `git diff -- scripts/commit-on-branch.sh` shows only comment lines, each starting with `#`.
- `bash -n scripts/commit-on-branch.sh` exits 0.
  - **Deviations from plan:** `bash -n scripts/commit-on-branch.sh` was refused by the tool layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"), so it was not run. The parse claim rests instead on `bash scripts/typecheck.sh`, whose shell-parse step reported `check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed` and which ended `PASS: typecheck`. The edit touches only `#` comment lines, as `git diff -- scripts/commit-on-branch.sh` shows, and `cmp` against the template exited 0.
