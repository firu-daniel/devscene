### 1. Three documents still describe a headless run as one engine session

**File:** `README.md` — "one -p session under the generated profile", "launches one headless `-p` session in it", "Inside that session, single-purpose sub-agents", "a run is one headless `claude -p` session"
**File:** `docs/watcher.md` (`## 1. The loop in one page`, step 6) — "one `-p` session of the bound slash command"
**File:** `docs/remote-execution.md` (`## 1. The lifecycle of a remote run`, step 5) — "launches one session through the watcher's own `spawn_engine`"

The task prompt requires the documentation to describe the driver as how every headless run works, and not to describe a launch with the setting off. These passages do the opposite: one `-p` session of a slash command is what a launch was with the setting off. Now `spawn_engine` starts `devscene-run-driver`, which runs one headless session per agent, and an engine session starts only where the driver could not start or handed the run over. The story's derivation command searches for the setting's name and the pilot wording, so it never reached these lines.

This is a description and no documented step fails because of it, so it is a Should Fix. Confirmed by reading `autonomous-watcher.sh` → `spawn_engine` and `planning_driver_run`; no run was launched.

**Fix:**

1. `README.md`, the diagram edge label. Replace `one -p session under the generated profile` with `the run driver, one -p session per agent,<br/>under the generated profile`.
2. `README.md`, the paragraph opening "The filename picks the engine command". Replace its second sentence with:

   > The watcher prepares the working copy, starts the run driver in it, records the exit in `registry.json` and sends one notification per lifecycle event. The driver runs each agent as its own headless `-p` session under the generated permission profile; where it cannot start, or hands the run over, one engine session does the work instead ([`docs/watcher.md`](docs/watcher.md) §2).

3. `README.md`, the next paragraph. Replace "Inside that session, single-purpose sub-agents plan, implement, review, test and report." with "Single-purpose agents plan, implement, review, test and report."
4. `README.md`, the **Claude-bound today.** bullet. Replace "a run is one headless `claude -p` session" with "every session of a run is a headless `claude -p` session".
5. `docs/watcher.md`, step 6. Replace the opening, up to and including "one `-p` session of the bound slash command, run with", with:

   > 6. **The run is launched headless**, in a detached subshell whose working directory is the prepared copy. The run driver starts first and runs each agent as its own `-p` session; an engine session, one `-p` session of the bound slash command, starts only where the driver could not start or handed the run over (§2 → `### Script-driven planning`). Each session is run with

   Leave the rest of the step as it is.
6. `docs/remote-execution.md`, step 5. Replace "launches one session through the watcher's own `spawn_engine` and supervises it (§3)" with "launches the run through the watcher's own `spawn_engine`, the run driver first and an engine session only where the driver could not start or handed over, and supervises it (§3)".
