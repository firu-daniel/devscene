### Task 5 — Keep the watcher suites away from the host's plugin records

**Goal:** no watcher suite can start the real run driver once every headless launch tries it.

**Why.** `createWatcherFixture` links this checkout's real Python environment into each fixture, and its `uv` stub passes `uv run` to the real `uv`. The driver is then held back only when the plugin's runtime root does not resolve. `hr_plugin_runtime_root_var` reads the agent runner's records under `CLAUDE_CONFIG_DIR`, or under `$HOME/.claude` when that variable is empty. The fixtures move `HOME`, but they inherit `CLAUDE_CONFIG_DIR` from the shell that runs the tests. Where it is set, the root resolves to the host's own plugin and a real driver would start once **Task 6** removes the setting. With the variable empty, such a launch logs `planning driver off for '<branch>': the plugin's runtime root could not be resolved from the agent runner's records` (or, on a host with no built environment, that the flow host cannot run the driver) and goes to the stubbed engine session, which is what these suites test.

This task changes no shipped file.

### Targets

- `cli/test/helpers/watcher.mjs`
- `cli/test/watcher-remote-job.test.mjs`
- `cli/test/watcher-remote-park-sequence.test.mjs`
- `cli/test/watcher-headless-qa-skip.test.mjs`

**Work:**

- [ ] `helpers/watcher.mjs` → `watcherEnv`: add `CLAUDE_CONFIG_DIR: ''` before the `...env` spread, so a suite that passes its own value still wins, as `watcher-planning-driver.test.mjs` and `watcher-run-analytics.test.mjs` do. Record it as a tenth entry of the header's list of non-obvious choices, and correct the count in that heading: the fixture has a real environment to run a driver from, so the plugin records are what keep a launch on the stubbed engine session.
- [ ] `watcher-remote-job.test.mjs` and `watcher-remote-park-sequence.test.mjs` compose their own environment, with `HOME`, `XDG_CONFIG_HOME` and `XDG_STATE_HOME` under the fixture. Add the same empty `CLAUDE_CONFIG_DIR` beside them. Keep the one case that already passes its own.
- [ ] `watcher-headless-qa-skip.test.mjs`: its header says the setting stays off so each launch is one engine session. Restate it: no plugin records resolve in this fixture, so the driver is not ready and each launch is one engine session.
- [ ] Where an edited suite asserts the watcher log as a whole, or that a driver line is absent, allow the one `planning driver off for` line each launch will write after Task 6. Do not require it yet: at this task's commit the setting still decides.

**Verification:**

- `watcher-remote-job`, `watcher-remote-park-sequence` and `watcher-headless-qa-skip` pass, each through `npm test --workspace cli -- test/<name>.test.mjs`.
- `git grep -n "HOME: join(" -- cli/test` shows no suite that starts the watcher with a moved `HOME` and an inherited `CLAUDE_CONFIG_DIR`.

**Deviations from plan:**

- **Assumption:** `cli/test/registry-writer.test.mjs` still moves `HOME` and inherits `CLAUDE_CONFIG_DIR` in two cases, and is left unedited. Both only source `autonomous-watcher.sh status` and call `registry_set` or `classify_run_exit`, so neither starts a pass or a session. Reversible: one line in each `env` object.
- No assertion needed widening for the `planning driver off for` line: read in the three edited suites, none asserts the watcher log as a whole or a driver line's absence.
