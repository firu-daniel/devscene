### Task 9 — Refuse to write the removed setting with config set

**Goal:** `config set` never writes `execution.scriptDrivenPlanning`. It refuses, says the setting was removed, and leaves the file as it was.

**Depends on:** Task 8, which grades a leftover setting as a warning, so the structural check no longer stops this write, and which exports from `cli/src/config/check.ts`:

```ts
export function removedSettingWritten(segments: readonly string[], value: unknown): RemovedSetting | undefined
```

It returns the removed setting that writing `value` at the key path `segments` would put in the file, or `undefined`. It covers the setting's own path, a path beneath it, and an object that holds it (`config set execution '{"scriptDrivenPlanning":true}'`). `RemovedSetting` carries `path` and `message`; the message already says that the setting was removed, that its value changes nothing and that the key can be deleted.

### Targets

- `cli/src/commands/config.ts`
- `cli/test/config-set-removed-setting.test.mjs` (new)

**Work:**

- [ ] `config.ts` → `set`: after `parseKeyPath` and `parseValue`, and before the `WritePlan`, throw a `HarnessError` when `removedSettingWritten(segments, value)` answers. The message names the key and carries the setting's own message. The key table stays in `check.ts`: this module imports the answer and spells no key.
- [ ] Update the module header where it says every refusal comes from the structural check over the result: this is the one refusal made on the edit itself, because a leftover setting is only a warning there. Say in `set`'s comment that an edit to another key keeps a leftover setting in the file and warns about it, since this command removes no key.
- [ ] `config-set-removed-setting.test.mjs`: each refused form exits 1, names the setting as removed, and leaves the whole tree byte-identical with no `.bak`: the key set to `true`, `false` and `yes`, a path beneath it, and `execution` set to an object that holds it. Run them on a configuration without the setting and on one that has it.
- [ ] In the same suite: with a leftover setting, `config set execution.keepAwake false` succeeds, keeps the setting's value as it was and warns; `config set execution '{"target":"local"}'` succeeds and the file no longer holds the setting; `--dry-run` refuses the same forms.

**Verification:**

- `npm test --workspace cli -- test/config-set-removed-setting.test.mjs` passes.
- `git grep -n "scriptDrivenPlanning" -- cli/src/commands` prints nothing.

**Deviations from plan:** `cli/test/config-command.test.mjs`, not among the targets, had a header comment saying every refusal of the command comes from the structural check. This task made that false, so the comment now speaks of that suite's own refused edits. No case changed.
