## Goal

Remove the `execution.scriptDrivenPlanning` setting, so that every headless run (task, user-review round and docs catalog run), on this machine or in a GitHub Actions job, takes the run driver with nothing to turn on.

Today the driver is an opt-in that is off by default, so in a repository that sets nothing, one orchestrator session still carries out each headless run.

## Decided

- 2026-11-23: the graph driver becomes the default for headless runs, the run watcher's and GitHub's alike.
- 2026-12-19: the default is changed by removing the setting, not by changing its value. No setting sends a headless run back to an orchestrator session.
- 2026-12-24: the setting was released in 0.7.2, so some repositories still have it. A configuration that holds it, with any value, keeps working: the value changes nothing, and the user is told that the setting is gone and can be deleted.

## Not this branch's work

- What happens when the driver cannot start or has to hand off. A launch whose driver is not ready still goes to an engine session, with its log line, and every hand-off to an engine session stays. A later branch removes them.
- Flows started from a terminal.
- What any phase of the driver does.
- The names of commands, files and log lines that contain "planning" or "driver".

## Done when

- With no `execution` section in the configuration, a headless launch or resume of each of the three engines takes the driver, on a local run and in a GitHub job, exactly as it does today with the setting on.
- The same holds in a repository whose configuration still sets it to `true`, to `false`, or to a value that is not a boolean.
- With the setting still in the configuration, `init`, `init --upgrade`, `config` and `doctor` do their work and do not refuse or fail because of it. `doctor` names it as removed and says it can be deleted. Any other unknown key is an error as today.
- `config set` does not write the setting, and a configuration written by `init` does not hold it.
- A driver that is not ready (its environment not built, the plugin not found, a plugin file missing, `phases.docs` off for a docs catalog run) gives the same log line and the same engine session as today with the setting on.
- `doctor` reports a driver environment that is not built as a failure that names the command to build it, and as a warning in a GitHub job's preflight, as it does today with the setting on.
- This repository's own configuration no longer holds the setting.
- Flows started from a terminal behave as they do today.
- The documentation, the configuration reference and schema, the shipped templates and the plugin's documents describe the driver as how every headless run works. None of them calls it opt-in or a pilot, or describes a launch with the setting off, except in a dated record of an earlier decision.
