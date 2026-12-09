### Task 5 — Flow host ledger template: the `remote-skipped` description follows §1.3

**Goal:** Keep the run driver's ledger template byte-equal to the plugin's task-engine template after Task 3 rewords it. The template is the one `write_ledger` lays down under script-driven planning. The headless skip then reaches a ledger the driver creates with the same description an engine session would write.

**Depends on:** Task 3. That task replaces the task-engine template's `- remote-skipped:` line in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` with exactly:
`` - remote-skipped: <phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal) ``
(The outer double backticks are this plan's quoting only. The line starts at `- remote-skipped:`, has three spaces before `(` and keeps every inner backtick.) `devscene-flow-host/tests/test_ledger_creation.py` holds `host/ledger_templates/task.md` byte-equal to that fenced block, so it fails from Task 3's commit until this task lands.

**What this task does not change.** The driver already carries the skip. `commands/run_driver.py` accepts `--remote-skipped qa` (`REMOTE_SKIPPED_FLAG`), and `host/ledger_creation.py` → `create_ledger` writes the ids and seeds `E` `[-]` (`REMOTE_SKIPPABLE`, `_REMOTE_LINE_PREFIX`). Task 1 makes the watcher pass the flag on every headless launch, local or job. No source module, constant, graph or engine row changes here, so the graph hash does not move. The rendered line's placeholder substitution keys on `_REMOTE_PLACEHOLDER` and the `- remote-skipped:` prefix, and neither changes.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md` — the `- remote-skipped:` line.
- `devscene-flow-host/tests/test_ledger_creation.py` — the expected rendered-ledger literal `_ALL_OFF_LEDGER`, which spells that line's parenthetical.

**Work:**

- [ ] `host/ledger_templates/task.md`: replace the `- remote-skipped:` line with the exact line quoted above, so the file stays byte-equal to §1.3's task-engine block.
- [ ] `tests/test_ledger_creation.py`: in the hand-written expected rendered ledger `_ALL_OFF_LEDGER`, replace `"   (from the launch prompt's remote-job clause, read at this write; `none` for a local run)\n"` with `"   (from the launch prompt's headless-run clause, read at this write; `none` for a session started from a terminal)\n"`. Write it as a literal from the rule above, never copied from the module's output. Check the module docstring for any wording that names the old parenthetical and amend it to match.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger_creation.py` passes. That includes its byte-equality case against `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`.
- `git grep -n 'remote-job' -- devscene-flow-host` prints nothing.
- `bash scripts/typecheck.sh` runs clean, or every failure it reports lies outside this task's files.
