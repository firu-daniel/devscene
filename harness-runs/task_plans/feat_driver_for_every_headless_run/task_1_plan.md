### Task 1 — Remove the setting from the configuration schema

**Goal:** `schemas/devscene.config.schema.json` no longer declares `execution.scriptDrivenPlanning`, so the published contract holds no switch for the run driver.

**Where this task stops.** The schema rejects the key like any other unknown key (`additionalProperties: false`), and an editor then flags it. The CLI does not validate against this file: its own check (`cli/src/config/check.ts`) accepts a leftover key with a warning, which is **Task 8's**. `docs/config.md` is **Task 15's**, and this repository's own `devscene.config.json` is **Task 21's**.

### Targets

- `schemas/devscene.config.schema.json`

**Work:**

- [ ] Delete the whole `execution.properties.scriptDrivenPlanning` property.
- [ ] In the `execution` object's own `description`, change *"Also holds three switches: progressComments, read by the run job, and keepAwake and scriptDrivenPlanning, read by the run watcher."* to name the two that remain: `progressComments`, read by the run job, and `keepAwake`, read by the run watcher. Add one sentence: every headless run starts with the run driver, and no key turns that on or off.

**Verification:**

- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d examples/devscene.config.json -d examples/notes-app/devscene.config.json` exits 0.
- `git grep -n "scriptDrivenPlanning" -- schemas examples` prints nothing.
- No `schemas/negative/` fixture is added: the key is now an ordinary unknown key.
