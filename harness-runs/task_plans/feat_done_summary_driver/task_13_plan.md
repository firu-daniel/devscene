### Task 13 — Let the observed-run fixture drive the run-complete row

**Goal:** Prepare the shared end-to-end fixture `devscene-flow-host/tests/observed_run.py` for the run-complete row, so that adding the row to the phase table (Task 14) changes no expectation of the suites that use the fixture, and the new end-to-end suite (Task 16) can drive the row. Update the two suites whose expected hand-off this preparation changes.

**Story-wide facts this task acts on.**
- The run-complete row owns `D`. It reads the ledger's recorded `- phases:` and `- remote-skipped:` lines (`records/ledger.py` → `read_recorded_run_mode`), writes the summary with the main checkout's `<scriptsDir>/run-summary.sh write <branch>`, and commits it as `--artifact run-summary --flip D --push`. Its subject is `chore: Add run summary for <branch>` and it stages `<state_dir>/run_summaries/<branch>.md` (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`).
- The real wrapper's exit 4, a ref lock, makes no commit and *"the given paths are left staged"* (`cli/templates/scripts/commit-on-branch.sh` → its `4)` arm).
- The graph-change gate's digest covers the setup rows' and the table's graphs, `host/phases.py` → `table_graph_files(flows, SETUP_TABLES[engine] + PHASE_TABLES[engine])`. A fixture whose planted `- graph-hash:` lists the flows by hand parks the moment a row is added. Deriving the list from the tables makes this fixture follow Task 14 without a second edit.
- Today the fixture plants `D` `[ ]`, and its suites end with a hand-off at `D`.

### Targets

- `devscene-flow-host/tests/observed_run.py`: the ledger template, `_RUN_FLOWS`, the fake wrapper, a fake summary script, the `ObservedRun` options and the module docstring.
- `devscene-flow-host/tests/test_observations_drive.py`: the expected hand-off.
- `devscene-flow-host/tests/test_clarification_digest_drive.py`: the expected hand-off.

**Work:**

- [ ] `observed_run.py` → the ledger and the graph hash:
  - Add the two `## Run mode` lines in the template's exact form after the `- skipped: none` line: `- phases: parity=true, qa=false, docs=false   (from devscene.config.json, read at this write; an unset flag is false)`, matching the planted configuration's `phases`, and `- remote-skipped: none   (from the launch prompt's headless-run clause, read at this write; \`none\` for a session started from a terminal)`.
  - Make `D`'s mark a placeholder, `[x]` by default and `[ ]` when the new `ObservedRun(…, complete_open: bool = False)` asks for it, as `digest_open` does for `Dc`.
  - Replace the literal `_RUN_FLOWS` tuple with the flows of `SETUP_TABLES["task"] + PHASE_TABLES["task"]`, in that order, imported from `devscene_flow_host.host.phases`.
- [ ] `observed_run.py` → the fake wrapper `_WRAPPER`:
  - Add a `run-summary)` arm with subject `chore: Add run summary for feat_x` and path `"$s/run_summaries/feat_x.md"`.
  - Add a marker `lock-<kind>`. For a call of that kind carrying `--push`, it stages the kind's paths (no ledger tick), prints `error: a ref lock is held — the given paths are left staged` and exits `4`. A call without `--push` is unaffected, so the put-back's re-stage call answers normally.
  - Document both in the module docstring's wrapper bullet.
- [ ] `observed_run.py` → a fake `run-summary.sh` planted executable under the main checkout's `<scriptsDir>` beside the wrapper. Called as `write feat_x` from the run copy:
  - It writes `harness-runs/run_summaries/feat_x.md` holding `# Run summary — feat_x\n\n## Task run\n\n**Outcome:** ready for review\n`, prints `written: harness-runs/run_summaries/feat_x.md` then `## Task run` then `**Outcome:** ready for review`, and exits 0.
  - When the file already holds a `## Task run` line, it prints `unchanged: …` and the same two lines.
  - With a `summary-fails` marker beside it, it prints `run-summary: planted failure` on stderr and exits 2.
  - Document it in the module docstring, with `complete_open` in the class docstring.
- [ ] `test_observations_drive.py` and `test_clarification_digest_drive.py`:
  - Rename `_HANDS_OFF_D` to `_HANDS_OFF_DONE`, valued `Answer(0, "consumed:\nnext: done\n", "")`, and use it wherever the old constant was used.
  - Change any `[run-drive] hand-off: next D` expectation to `[run-drive] hand-off: next done`.
  - Update each header sentence naming the hand-off at `D`. Change no other expectation.
- [ ] Keep every other observable answer of the fixture unchanged for a run that sets neither `complete_open` nor a new marker. Its commits, wrapper calls and observations stay as before. The only differences are `D` planted `[x]`, the drive's final hand-off `done`, and the two added `## Run mode` lines, which no reader but the run-complete row acts on. The fixture's other suites are not this task's targets and must need no edit.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_observations_drive.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_clarification_digest_drive.py` pass.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n '"task_clarification_digest",' devscene-flow-host/tests/observed_run.py` prints nothing: the flow list is no longer spelled by hand.
