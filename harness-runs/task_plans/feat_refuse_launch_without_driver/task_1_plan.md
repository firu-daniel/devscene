### Task 1 — Give the watcher test fixture a stand-in run driver, and move the session environment suites to it

**Goal:** `createWatcherFixture` can plant a run driver that starts, so a suite's launch goes through the driver instead of falling to an engine session. Three suites that read the environment a session gets are the first to use it.

**Why now.** Task 6 makes a launch whose driver cannot start a refused launch. Today the shared fixture's launches have no driver: its header choice 10 empties `CLAUDE_CONFIG_DIR` so that no plugin resolves. This task changes no watcher code, because today's watcher already takes a driver that is ready. Tasks 2 to 5 move the other suites and Task 7 builds a new suite on this fixture.

### Targets

- `cli/test/helpers/watcher.mjs`
- `cli/test/watcher-background-wait.test.mjs`
- `cli/test/watcher-main-anchor.test.mjs`
- `cli/test/watcher-session-env.test.mjs`

**Work:**

- [ ] `helpers/watcher.mjs`: add the option `driver` (boolean, default `false`) to `createWatcherFixture`. With `true` it plants what `autonomous-watcher.sh` → `planning_driver_ready` asks for:
  - **The environment.** `<scriptsDir>/python/.venv` stays a symbolic link, because two suites `unlink` it, but it points at a directory under the fixture's recorder directory that holds `pyvenv.cfg` and an executable `bin/devscene-run-driver`.
  - **The plugin.** A plugin directory under the recorder directory, with copies from this checkout's `plugin/` of every file the ready check names for the three engines.
  - **The records.** An `installed_plugins.json` `user` row for `devscene@devscene` under `<fixture>/home/.claude/plugins/`, which resolves while `CLAUDE_CONFIG_DIR` is empty.

  Leave `phases.docs` as `init` writes it. A suite that launches the docs engine turns it on in its own fixture.
- [ ] `helpers/watcher.mjs`: with `driver: true`, the fixture's `uv` stub answers a `run` whose arguments name `devscene-run-driver` with a stand-in driver. Every other `uv` call keeps today's answer; another `run` still reaches the real `uv`, now with `UV_PROJECT_ENVIRONMENT` set to this checkout's own environment, since the fixture's link no longer points there. The stand-in, in Bash 3.2:
  - records the call: the `--engine` value, its whole argument vector, and the names at the top level of the branch's clarification directory at that moment;
  - runs the agent CLI found after `--` once, with `-p` and a fixed prompt, then the shared flags in the order `session_exec` gives them, `--output-format stream-json --verbose` included. It appends the session's output to `<log>.stream.jsonl` and, through `--formatter`, to `--log`, and lets the session's stderr reach its own stderr. A suite's stub body, its own agent stub, its argument and environment assertions and its stream events therefore keep working;
  - answers as the driver would. A session that exits non-zero gives exit `2` and an empty stdout. After a zero exit: `stopped: pause` and exit `3` when `<stateDir>/PAUSE_ACK` exists; `stopped: park` and exit `3` when a top-level `question_<n>.md` has no `answer_<n>.md`; otherwise the two lines `consumed:` and `next: done` and exit `0`.

  It writes no ledger, since suites assert what the watcher does when there is none.
- [ ] `helpers/watcher.mjs`: return `launches()`, the recorded calls in order as `{ engine, argv, topLevel }`. Rewrite header choices 9 and 10 for both values of `driver`, and add a choice stating that the stand-in runs one session per launch, and how its answer follows from what that session left.
- [ ] The three suites pass `driver: true`. Each asserts through `launches()` that the launch took the driver, and keeps every assertion it makes today: the zero wait ceiling, the stopped-tasks line, the main-checkout anchor, the stripped and kept names in both modes, and the refused launch over an `envVars` that is not a list. Correct each header where it says what is launched. Where a header records a case that was run red once, keep the record only if it still describes the case.

**Verification:**

- The three suites pass. In each, every case that launched an engine session before now shows one entry in `launches()`, and the refused-launch case shows none.
- A fixture built without `driver` behaves as before: same `uv` answers, same link to this checkout's environment, no plugin records.
- No case starts a real driver or reaches the host's own plugin records.

**Deviations from plan:**

- The planted environment's `bin/` also links this checkout's other `devscene-*` commands. `hr_flow_host_missing` refuses a command whose `bin/<command>` is absent before `uv` is called, so without them no other `run` from a shipped launcher would reach the real `uv`. Probed: `flow-walker.sh` and `run-summary.sh` answer the same with and without `driver: true`.
- `watcher-background-wait.test.mjs`: the red record for an export written as `"${CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS:-0}"` is removed. Rerun against the fixture's copy, it answers `0` in both cases, because the allow-list `unset` removes the operator's value first. The export-removed record now names the three `env` cases, each rerun red (`unset`); the offset and scan mutations were rerun too: with the offset dropped the earlier line is logged once, with the scan removed none is.
- **Assumption:** `launches()[n].argv` holds the arguments after `devscene-run-driver`, without `uv`'s own, and `topLevel` leaves out `answered`, as the fixture's `topLevel()` does — reversible, test-only.
