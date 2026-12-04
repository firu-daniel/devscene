### 3. The watcher suite's `uv` stub stands in for the driver's ledger write but still writes the pre-removal `Source:` and `- skipped:` lines

**File:** `cli/test/watcher-planning-driver.test.mjs` (`UV_STUB_SOURCE`) — "'- skipped: none',"

This branch moved the stub's ledger write from the setup-session stub into the `uv` stub. Its doc comment says the `uv` stub writes the task ledger *"when none exists — the driver's setup row on a fresh drive"*. The lines it writes are still the ones the retired setup session wrote before the run mode was removed:

```js
    'Source: ${TASK_PROMPT} → ' + '\x60### Run mode\x60',
    '- skipped: none',
```

The driver's real write, `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` → `render_ledger`, never writes either line. Its `## Run mode` block is `- phases:`, `- remote-skipped:` and `- graph-hash:`, from the `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` block. No watcher reader acts on the two lines, so no assertion is wrong today. But the stand-in no longer matches the producer it claims to stand in for, and a reader of the suite takes from it a ledger shape the driver does not produce.

**Fix:** in `UV_STUB_SOURCE`, delete the two array elements

```js
    'Source: ${TASK_PROMPT} → ' + '\x60### Run mode\x60',
    '- skipped: none',
```

so that the `## Run mode` block the stub writes is the `- phases: …` line followed by the `- remote-skipped: …` line. Leave every other line as it is, the `TASK_PROMPT` constant included: the fixture still plants and stages the task prompt through it. No assertion reads either removed line. The only ledger assertion on that block is `'- remote-skipped: none\n'`, which still holds.

This test file is the one the fix edits, so it is the only test the fix runs, through the `cli` layer's single-file command: `npm test --workspace cli -- test/watcher-planning-driver.test.mjs`.
