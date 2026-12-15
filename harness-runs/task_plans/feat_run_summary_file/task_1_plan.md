### Task 1 — Add the `run-reports` and `run-summary` artifact kinds and the `run_summaries` state directory

**Goal:** Give the commit wrapper two artifact kinds that commit the run summary file and its reports record, and give `init` a `run_summaries/` state directory with its contract README. Later tasks commit through these kinds and write into this directory.

**What this branch builds, and this task's place in it.** This branch adds a per-branch run summary file, `<state_dir>/run_summaries/<branch>.md`. A script in the flow host writes it, and the task engine commits it. Beside it sits a committed JSON record of agent returns, `<state_dir>/run_summaries/<branch>_reports.json`, which the script reads. This task supplies only the commit kinds and the directory. It writes neither file and decides nothing about their content.

**The contract later tasks rely on — spelled exactly:**

| Kind | Subject (fixed form) | The one path it stages |
|---|---|---|
| `run-reports` | `chore: Record run reports for <branch>` | `<state_dir>/run_summaries/<branch>_reports.json` |
| `run-summary` | `chore: Add run summary for <branch>` | `<state_dir>/run_summaries/<branch>.md` |

- Both kinds take no `--round`, `--iteration` or `--entry`.
- Both accept `--flip` and `--push` exactly as the `observations` kind does.
- `<branch>` is substituted verbatim, as every other kind in `ucl_artifact` substitutes it.
- Exit 3 (`error: nothing to commit`) on an unchanged file is the normal outcome of a repeat call.
- Task 5 (the flow host's drive-end commit) and Task 11 (the session's record step) call `--artifact run-reports`. Task 9's test and Task 12 (the session's Done summary) call `--artifact run-summary`.

**No unit commit ever carries the record.** The run driver writes the record as each return arrives and commits it only at drive end (Task 5), and one drive walks several rows. A session that records a report whose `run-reports` commit is refused also leaves it dirty (Task 11). Meanwhile later rows commit units through `commit-on-branch.sh --unit`, which stages every changed or untracked path except the observations file. So the `--unit` path leaves `<state_dir>/run_summaries/<branch>_reports.json` out exactly as it leaves out the observations file: never staged, never a work file, never counted as a change. Only `--artifact run-reports` commits it. The run summary file itself needs no exclusion: it is written after the last unit commits.

**Where this layer stops.** The self-adopted copies at `scripts/lib/unit-commit-lib.sh` and `scripts/commit-on-branch.sh` sit outside the `cli` layer's path. Task 14 copies them; this task never touches `scripts/`. The two new subjects also belong in `.claude/context/conventions.md` → `## Commit-message policy`. That is a conventions document, so it is not this task's target: it is reported as corpus staleness and settled by a supervised edit.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`, `ucl_stage_set`
- `cli/templates/scripts/commit-on-branch.sh` → the `--unit` path's `ucl_stage_set` call (beside `observations_rel`) and the header sentence on the observations file; plus any list of artifact kinds its header or usage text keeps (see Work)
- `cli/src/generators/stateDir.ts` → `STATE_DIR_ENTRIES`
- `cli/templates/state-dir/run_summaries/README.md` (new)
- `cli/test/unit-commit-lib.test.mjs`, `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] `unit-commit-lib.sh`.
  - `ucl_artifact`: add the two `case` arms per the table above, beside `observations` / `clarification-digest`. Add them to every list of kind names the library keeps, such as a validation list or a usage line. Find those lists with `grep -n "clarification-digest" cli/templates/scripts/lib/unit-commit-lib.sh`, and give each one both new kinds.
  - `ucl_stage_set`: add a seventh optional argument, `[<reports_rel>]`, after `[<observations_rel>]`. A listed path equal to it is left out of the stage set, `UCL_WORK_COUNT`, `UCL_INDEX_ONLY_SET` and `UCL_CHANGED_COUNT`, by the same `continue` the observations path takes. An empty or missing value excludes nothing. Extend the function's header comment and the file header's usage example to name it.
- [ ] `commit-on-branch.sh`.
  - In the `--unit` path, after `observations_rel="${UCL_PATHS[0]}"`, resolve `ucl ucl_artifact run-reports "$state_dir" "$branch"` the same way into `reports_rel`, and pass `"$reports_rel"` as `ucl_stage_set`'s seventh argument.
  - Extend the header sentence *"The branch's observations file, the path `--artifact observations` commits, is never part of a unit's commit"* to name the run reports record too, with its reason: the run driver keeps it uncommitted until its drive ends, and a refused session commit leaves it dirty until the next `run-reports` commit.
  - Run `grep -n "clarification-digest\|dispatch-additions" cli/templates/scripts/commit-on-branch.sh`. Where a hit enumerates the kinds the wrapper accepts, add both new kinds there in the same form.
- [ ] `STATE_DIR_ENTRIES`: add `Object.freeze({ dir: 'run_summaries' })`, ungated: every task run writes it. Place it beside `clarification_digests` and `dispatch_additions`, with a one-line comment saying both files in it are committed. Also add any write-policy or re-run-contract row this table's other entries carry, whichever form `cli/src/core/writer.ts`'s re-run-contract table gives the other state-dir READMEs.
- [ ] `cli/templates/state-dir/run_summaries/README.md`: write it in the shape of `cli/templates/state-dir/clarification_digests/README.md`, which is the template to follow.
  - Name both files.
  - The summary file is one per branch. Each run appends one section, and a written section is never rewritten.
  - A script writes it, never an agent. Agents report through return fields, which reach the record.
  - The record holds what the plan writer, `branch-reviewer` and `skeptic-reviewer` reported as `corpus_staleness`.
  - Both files are committed and pushed by the run, best-effort.
  - An absent record means no report reached it, which is why the summary reads "not reported".
  - The mistake worth naming: hand-editing a written section, which leaves the branch describing a run that did not happen.
- [ ] Tests.
  - `cli/test/unit-commit-lib.test.mjs`: add one row per kind to the table that already holds the `dispatch-additions` and `clarification-digest` rows, in their exact shape, with the subject and path from the table above. Beside `ucl_stage_set leaves out a modified or untracked observations file, and only the named one`, add the same case for the seventh argument: a modified and an untracked reports record, each left out of the stage file and every count, and a different `_reports.json` path still staged.
  - `cli/test/commit-on-branch-unit.test.mjs`: beside `a task beside a modified observations file: committed without it, and it stays modified`, add a case planting a dirty `devscene/run_summaries/feat_w_reports.json` beside a unit change. Assert the commit's changed paths are the story index and the unit's file only, and the record stays modified. Add a second case where the record is the only change besides the index under `--require-work`: exit 5, nothing ticked, as the observations case asserts.
  - If a state-directory suite asserts `STATE_DIR_ENTRIES` against the rendered tree, make it hold `run_summaries` as well; `cli/test/state-dir-readme-force.test.mjs` is the one to check.

**Verification:**

- `npm test --workspace cli -- test/unit-commit-lib.test.mjs` passes, with the two new rows and the stage-set case among the cases it runs.
- `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` passes, with the two record cases among the cases it runs.
- If you edited `cli/test/state-dir-readme-force.test.mjs`, run it the same way.
- Re-run the first Work bullet's `grep -n "clarification-digest" …`. Every line it prints that belongs to a list of kind names also carries `run-reports` and `run-summary`, or has a sibling line in the same list that does.
- No file under `scripts/` is in this task's diff: `git diff --name-only -- scripts` prints nothing.

**Deviations from plan:**

- `cli/src/core/writer.ts` keeps no per-README re-run-contract row (its table is per `WritePolicy`), so no row was added; `run_summaries/README.md` takes the same `create-if-absent` request every state-dir README gets from `readmeRequest`.
- `grep -n "clarification-digest\|dispatch-additions" cli/templates/scripts/commit-on-branch.sh` printed nothing; the wrapper keeps no list of accepted artifact kinds (its `--artifact` usage check names only `ledger | ledger-flip | graph-hash`, the kinds refusing `--flip`), so nothing was added there.
- `cli/test/state-dir-readme-force.test.mjs` neither names a directory nor reads `STATE_DIR_ENTRIES`; left unedited.
- **Assumption:** added `run-reports` and `run-summary` rows to `cli/test/commit-on-branch-unit.test.mjs` → `each artifact kind commits its table path under its table subject` too, so the wrapper end of both kinds is exercised; reversible by deleting the two rows.
