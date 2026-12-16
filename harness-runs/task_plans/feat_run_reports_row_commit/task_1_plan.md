### Task 1 — Correct the commit wrapper template's account of when the run driver commits the run reports record

**Goal:** Make the THE STAGE SET comment in the shipped commit wrapper template say when the run reports record is committed once this branch's work lands. The run driver commits it at the end of every row that changes it and again when its drive ends, not only when its drive ends.

**Story-wide facts this task acts on.**
- This branch makes the run driver, `devscene-run-driver`, commit `<state_dir>/run_summaries/<branch>_reports.json` through `--artifact run-reports` at two points. The first is after every row of a drive that changed the record. The second is, as before, at drive end.
- The engine session's own commit of the record, after `devscene-run-reports report`, is unchanged.
- The `devscene-flow-host` tasks of this branch implement that behaviour. This task changes only the comment that describes it.

**Where this layer stops.** This task edits one comment block in `cli/templates/scripts/commit-on-branch.sh` and nothing else. It changes no code line, no stage set and no artifact row. `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` is untouched. The self-adopted copy `scripts/commit-on-branch.sh` is byte-identical to this file today. It sits in the `general` layer, and **Task 6** mirrors this edit into it. Do not edit it here.

### Targets

- `cli/templates/scripts/commit-on-branch.sh`: the THE STAGE SET comment paragraph, the sentence that begins *"The branch's run reports record, the path `--artifact run-reports` commits, is left out the same way:"*.

**Work:**

- [ ] In that sentence, replace *"the run driver keeps it uncommitted until its drive ends"* with wording that says only `--artifact run-reports` commits the record: the run driver does so at the end of each row that changes it and again when its drive ends. Keep the sentence's closing clause, *"and a refused session commit leaves it dirty until the next `run-reports` commit."*, unchanged. Keep the observations sentence before it, *"the run driver keeps it uncommitted until its drive ends"* for the observations file, unchanged: that is still true. Re-wrap the comment lines to the block's existing width, with each line starting `# `. The edited lines must stay comment lines.

**Verification:**

- `git diff -- cli/templates/scripts/commit-on-branch.sh` shows changed lines only inside that comment paragraph, each starting with `#`, and no other hunk.
- `bash -n cli/templates/scripts/commit-on-branch.sh` exits 0.
- The observations sentence and the `refused session commit` clause read exactly as before.

**Deviations from plan:** The `bash -n cli/templates/scripts/commit-on-branch.sh` verification was refused by the tool layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). Its evidence is the configured `bash scripts/typecheck.sh` run instead, whose shell-parse step reported `Check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed` and ended `PASS: typecheck`.
