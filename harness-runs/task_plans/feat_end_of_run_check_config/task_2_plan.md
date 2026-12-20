### Task 2 — Mirror `endOfRunChecks` in the CLI model and refuse a malformed entry

**Goal:** Make the CLI read `endOfRunChecks`, and refuse a malformed entry with a message that names it.

**Depends on:** Task 1, which declares the key in `schemas/devscene.config.schema.json`. `endOfRunChecks` is an optional array, default `[]`. Each entry takes exactly these fields:

- `name`, required, matching `^[a-z][a-z0-9-]*$`
- `check`, required, a script path
- `fix`, required, a script path
- `helpers`, optional, an array of script paths

A script path matches `^(?!\.{1,2}(/|$))(?!.*/\.{1,2}(/|$))[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$`.

**Where this task stops.** It reads and checks the key. Task 3 turns the paths into profile protection, through the accessor this task exports.

### Targets

- `cli/src/config/model.ts`
- `cli/src/config/check.ts`
- `cli/test/config-end-of-run-checks.test.mjs` (new)

**Work:**

- [ ] `model.ts`: add `HarnessEndOfRunCheck` (`name`, `check`, `fix`, optional `helpers`), the optional `endOfRunChecks` field after `treeGuards`, `endOfRunChecks: []` in `DEFAULTS`, and both patterns as exported constants, `END_OF_RUN_CHECK_NAME_PATTERN` and `SCRIPT_PATH_PATTERN`, each documented as a verbatim mirror of the schema's. Extend the `DEFAULTS` doc comment's sentence on keys no generator seeds.
- [ ] `model.ts`: export `endOfRunCheckScripts(config: HarnessConfig): readonly { path: string; name: string }[]`. It returns each entry's `check`, `fix` and `helpers` in that order, entries in configuration order, each path once, with the name of the first entry that lists it. `loadConfig` can return a configuration that still has errors, so the function must not throw on one: it skips a non-array value, a non-object entry, and any path that is not a string matching `SCRIPT_PATH_PATTERN`.
- [ ] `check.ts`: add `endOfRunChecks` to `TOP_LEVEL_KEYS` and a `checkEndOfRunChecks` beside `checkTreeGuards`, reporting every problem as an error at `endOfRunChecks[<i>]` or `endOfRunChecks[<i>].<field>`. It covers a non-array value, a non-object entry, an unknown key, a missing or non-string required field, a `name` or path outside its pattern, a `helpers` that is not an array, a bad helper at `endOfRunChecks[<i>].helpers[<j>]`, and a `name` an earlier entry already uses. The pattern messages quote the value and say what to write instead. Update the module header's list of what is checked; the duplicate-name check is stricter than the schema, so say so there.
- [ ] `config-end-of-run-checks.test.mjs`, modelled on `cli/test/config-tree-guards.test.mjs`: `config set` accepts two well-formed entries, one with `helpers` and one without, and `config get` reads them back; each malformed shape listed above is refused with exit 1, a message carrying its path, and a byte-identical tree; and `endOfRunCheckScripts` returns the order and de-duplication stated above, and does not throw on malformed values.

**Verification:**

- `config-end-of-run-checks.test.mjs` passes.
- The two patterns in `model.ts` are character-for-character those in `schemas/devscene.config.schema.json`.
- A configuration without the key, and one with `endOfRunChecks: []`, both pass the check with no problem reported.

**Deviations from plan:**

- **Assumption:** `endOfRunCheckScripts` returns a legal path whose entry has a non-string `name` under the name `endOfRunChecks[<i>]`. The plan does not cover that case; dropping the path would leave a script unprotected, and the fallback is one expression.
