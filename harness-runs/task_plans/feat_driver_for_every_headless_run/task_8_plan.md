### Task 8 — Accept a leftover setting and report it as removed

**Goal:** a configuration that still holds `execution.scriptDrivenPlanning`, with any value, works with every command, and the user is told the setting is gone and can be deleted. Every other unknown key stays an error.

**Depends on:** Task 1, which removed the property from the schema, Task 2, which exports the test helper `plantFlowHostEnvironment(dir)`, and Task 4, which removed the last use of `scriptDrivenPlanningEnabled`.

**Decided in the task prompt.** The setting was released in 0.7.2, so a leftover one is tolerated and named. This overrides the lessons ledger's rule that a breaking rename ships no compatibility path.

**How it reaches each command.** `checkConfigShape` grades the leftover key a `warning`, and the existing callers do the rest: `init` over a kept configuration, `config list` and `config set` print warnings; `doctor`'s `config` check reports them as a `WARN` line; `init --upgrade` and `config get` refuse only on errors. None of those callers needs an edit.

**Where this task stops.** With only a warning, `config set execution.scriptDrivenPlanning true` would succeed. Refusing that write is **Task 9's**. It imports this function from `cli/src/config/check.ts`, under exactly this signature:

```ts
/** The removed setting that writing `value` at the key path `segments` would put in the file, or `undefined`. */
export function removedSettingWritten(segments: readonly string[], value: unknown): RemovedSetting | undefined
```

`RemovedSetting` is exported too, with `path` (`'execution.scriptDrivenPlanning'`) and `message` (the text the warning carries). The function answers in three cases: the path is the removed one, the path lies beneath it, or `value` is an object that holds it at the rest of its path (`execution` set to a whole object).

### Targets

- `cli/src/config/check.ts`
- `cli/src/config/model.ts`
- `cli/test/config-command.test.mjs`
- `cli/test/removed-setting.test.mjs` (new)

**Work:**

- [ ] `check.ts`: add one table, `REMOVED_SETTINGS`, with this one entry, and `removedSettingWritten` over it. `checkUnknownKeys` consults the table by the full dotted path: a removed setting is a warning with its message, whatever its value, and any other unknown key is the error it is today. The message says that the setting was removed, that its value changes nothing because every headless run takes the run driver, and that the key can be deleted. Drop the key from `EXECUTION_KEYS`, its `checkBoolean` call and that function's comment. State the rule in the module header.
- [ ] `model.ts`: delete `HarnessExecution.scriptDrivenPlanning`, its value in `DEFAULTS.execution`, and `scriptDrivenPlanningEnabled` with its comment.
- [ ] `config-command.test.mjs`: delete the `execution.scriptDrivenPlanning` case and take the key out of the header's rule.
- [ ] `removed-setting.test.mjs`: for the values `true`, `false`, `'yes'`, `1`, `null` and `{}` in a wired fixture, assert that `init`, `config list`, `config get defaultBranch` and `config set agentEffort high` exit 0, and that `doctor` prints a `WARN  config` line naming the key as removed and saying it can be deleted, with no `FAIL  config` line. Call `plantFlowHostEnvironment(dir)` from `cli/test/helpers/fixture.mjs` first (synchronous, takes the fixture's root), so an unbuilt driver environment does not fail `doctor`. For one value, assert that `init --upgrade` exits 0, with `CLAUDE_CONFIG_DIR` pointed at a throwaway directory as `cli/test/doctor-upgrade-drift.test.mjs` does.
- [ ] In the same suite: a misspelt neighbour (`execution.scriptDrivenPlaning`) and the same name at the top level are still errors; the file `init` writes, and the one `init --reset-config` writes over a leftover setting, do not hold the key; `removedSettingWritten` answers each of its three cases, and `undefined` for `execution.keepAwake` and for `execution` set to `{ "target": "local" }`.

**Verification:**

- `npm test --workspace cli -- test/removed-setting.test.mjs` and `npm test --workspace cli -- test/config-command.test.mjs` pass.
- `git grep -n "scriptDrivenPlanning" -- cli/src` prints only lines in `cli/src/config/check.ts`.
- The whole-tree type check passes, so nothing still reads the deleted field.
