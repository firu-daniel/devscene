### Task 15 — Remove the setting from the configuration reference

**Goal:** `docs/config.md` lists no setting for the run driver, says that every headless run starts with it, and tells a user with a leftover setting what to do.

**Depends on:** Task 1 (the schema without the key), Task 8 and Task 9 (what the commands do with a leftover one), and Task 14, which renamed the section this document links to and gave the deleted row's rules a home there.

**The facts to write from.**

- `execution.scriptDrivenPlanning` was released in 0.7.2 and is removed. A configuration that still holds it, with any value, keeps working, and the value changes nothing. `doctor`, `init`, `config list` and `config set` name it as removed and say it can be deleted. `config set` refuses to write it. `init` never writes it. Any other unknown key is an error.
- Every headless task run, user-review round and docs catalog run starts with the run driver, locally and in a GitHub Actions job. A driver that cannot start logs one `planning driver off for '<branch>': <reason>` line and the run goes to an engine session.
- What the driver runs, and when a launch takes it, is `docs/watcher.md` → `### Script-driven planning`, formerly `### Script-driven planning (opt-in pilot)`.

### Targets

- `docs/config.md`

**Work:**

- [ ] §2, the paragraph on remote execution: it names three `execution` keys that sit beside `target`. Name the two that remain, `progressComments` and `keepAwake`, and delete the sentence on why the third is a boolean rather than a path.
- [ ] §5: delete the `execution.scriptDrivenPlanning` row.
- [ ] §5, the `endOfRunChecks` row and the paragraph **What an `endOfRunChecks` entry's scripts must do.**: drop the condition that the setting is on. The checks are applied by a run the driver finishes. A run an engine session finishes, because the driver could not start or handed over, gets none.
- [ ] Below the table, add a short paragraph, **A removed setting.**, with the first fact above and the remedy: delete the key by hand, since `config set` removes no key. Add that every headless run starts with the driver, and link to the section in `docs/watcher.md`. §5's opening sentence says unknown keys are rejected at any level; point it at this one exception.

**Verification:**

- `git grep -n "scriptDrivenPlanning" -- docs/config.md` prints only the new paragraph.
- Read §5 against `schemas/devscene.config.schema.json` → `execution.properties`: the same keys, with the same types and defaults.
- `git grep -n -i "opt-in pilot\|off by default and opt-in" -- docs/config.md` shows nothing about the driver.
