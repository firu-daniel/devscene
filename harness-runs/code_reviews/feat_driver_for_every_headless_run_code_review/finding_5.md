### 5. `config --help` does not mention the refusal of a removed setting

**File:** `cli/src/commands/config.ts` (`CONFIG_USAGE`) — "stateDir is refused there, because the run-artifact tree has to be writable by an unattended run."

The help text lists when `set` refuses and writes nothing. This branch adds a refusal, and documents it in the module header, in `set`'s comment and in `docs/cli.md`, but not in this list. The refusal prints its own clear message, so nothing goes wrong without the line.

**Fix:** add one line to `CONFIG_USAGE` directly after the quoted one, before the empty string that ends the paragraph. It spells no key, because the module header says this module spells none:

```ts
  'So is a setting an earlier release accepted and this one has removed.',
```
