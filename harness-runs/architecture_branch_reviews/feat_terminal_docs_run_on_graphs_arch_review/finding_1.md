### 1. The two new walker verbs have no entry in the flow host's list of differences

**Site:** `devscene-flow-host/README.md` → `## Differences from flow-walker.sh`, the list under **Chosen**.

**Rule:** `.claude/context/devscene-flow-host.md` → `## Errors`: "Every way the command answers differently from the retired bash walker is an entry in `devscene-flow-host/README.md` → `## Differences from flow-walker.sh`, under **Chosen** or **Still open**, naming the suite it moves."

**Problem:** This branch adds the verbs `run` and `returned` to `devscene-flow-walker` (`devscene-flow-host/src/devscene_flow_host/commands/arguments.py` → `TERMINAL_COMMANDS`). The bash walker refused both as `unknown subcommand`; the command now drives the docs engine for them, and refuses a value carrying a `$`, which no other verb does. `## The command line` describes the verbs and says they "were never bash's", then sends the reader to `## Differences from flow-walker.sh` for everything that differs. That list does not mention them. The entry **No `--skipped`.** shows that a change to the accepted command line belongs there.

The gap breaks no step, so this is a Should Fix.

**Fix:** In `devscene-flow-host/README.md`, add one entry under **Chosen**, directly after **No `--skipped`.**, that says:

- bash had four verbs and refused any other as `unknown subcommand '<verb>'`; the command also takes `run` and `returned`, which drive the docs engine through `run_engine` and are described in `## The command line` → **The verbs of a run typed in a terminal**;
- for those two verbs only, a value carrying a `$` is refused;
- the two refusals that list the verbs keep bash's words and so do not name the new ones (`commands/arguments.py` module docstring);
- the suites: `tests/test_arguments.py` and `tests/test_terminal_run.py` pin the verbs, and `cli/test/flow-walker-hand-off.test.mjs` pins the hand-off.

Change no code.
