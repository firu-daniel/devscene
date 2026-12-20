### 3. Move the per-engine closing label into the host layer

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` → `CLOSING_LABELS: Final[Mapping[str, str]] = {TASK_ENGINE: CLOSING_LABEL, USER_REVIEW_ENGINE: ""}`, read in `_drive` as `closing_label=CLOSING_LABELS[invocation.engine]`.

**Problem**

Which closing label an engine's improvement observations file ends on is a harness rule over a record. The branch puts that table in the `commands` layer, while the label itself, `CLOSING_LABEL`, and the code that writes and strips it live in `host/observations.py`. The table parses nothing, renders nothing and decides no exit status. The branch's other new per-engine table, `REENTRY_COMMANDS`, sits in `host/run_exits.py`, as do the existing engine tables in `host/phases.py` and `host/ledger_creation.py`.

**Rule:** `.claude/context/devscene-flow-host.md` → `## The internal layers`: "answering a GraphScene protocol over it, or a harness rule over it, is `host`; parsing, rendering and exit statuses are `commands`."

**Why Should Fix:** both engines get the right label today, so the misplacement gives no wrong result.

**Fix**

- [ ] In `host/observations.py`, beside `CLOSING_LABEL`, define `CLOSING_LABELS: Final[Mapping[str, str]] = MappingProxyType({TASK_ENGINE: CLOSING_LABEL, USER_REVIEW_ENGINE: ""})`, importing `TASK_ENGINE` and `USER_REVIEW_ENGINE` from `devscene_flow_host.records.ledger`, and add a line to the module docstring's rule saying the table maps an engine to the label its file ends on, empty for none.
- [ ] In `commands/run_driver.py`, delete the table, import `CLOSING_LABELS` from `devscene_flow_host.host.observations` in place of `CLOSING_LABEL`, and drop the `USER_REVIEW_ENGINE` import if nothing else there uses it. `TASK_ENGINE` stays, for the end-of-run condition.
- [ ] Point the command docstring's phrase "its closing label the engine's row of `CLOSING_LABELS`" at `host/observations.py`.

`devscene-flow-host/tests/test_run_driver_command.py` already covers both engines' labels through `main`, so no new case is owed.
