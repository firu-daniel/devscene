### Task 16 — Update the command reference for doctor and config

**Goal:** `docs/cli.md` states what `doctor` and `config` now do: an unbuilt driver environment is a failure in every repository, and a leftover setting is named as removed.

**Depends on:** Task 4 (`doctor`'s `flow-host` check), Task 8 (the leftover setting) and Task 9 (`config set`).

**The facts to write from.**

- `flow-host`: package drift warns, as before. An environment that is not built fails and names `bash <scriptsDir>/flow-host-provision.sh`, because every headless run starts with the run driver, which runs from this checkout's environment. Under `--remote-job` it warns, because the job builds the environment after its preflight.
- `config`: a leftover `execution.scriptDrivenPlanning`, with any value, is a warning that names it as removed and says it can be deleted. Any other unknown key is a failure.
- `config get` and `config set` work on a file that holds it, and `config set` keeps it in the file. `config set` refuses to write the setting itself, or an object that holds it, and changes nothing.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §7, the `flow-host` severity entry: rewrite its opening and the sentences on when the finding is a failure. Keep the order of the findings, the `uv` prerequisite, the drift remedy and the two fenced commands as they are.
- [ ] §7, in the same list of severities, state the `config` check's grade for a leftover setting. If the `config` check has no entry there, add a short one.
- [ ] The `config` command's section: at the paragraph on what `set` refuses, add the removed setting. At the paragraph on a file that already fails the check, say that a leftover removed setting is a warning, so `get` and `set` still work.

**Verification:**

- `git grep -n "scriptDrivenPlanning\|script-driven planning is on" -- docs/cli.md` prints only the lines that call the setting removed.
- Every command a reader is meant to run is still in a fenced block, one per line.
