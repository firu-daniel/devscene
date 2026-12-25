### Task 21 — Document how a docs catalog run typed in a terminal runs

**Goal:** An operator can read how a docs catalog run typed in a terminal runs, what it asks, how to go on after a stop, and that it ends with the configured end-of-run checks. A maintainer finds the decisions and their reasons.

**Depends on:** Task 9 (the actions and stop reasons), Task 12 (`flow-walker.sh run` and `returned`, and the refusal that names `flow-host-provision.sh`) and Task 17 (the session's part of the flow).

### Targets

- `docs/config.md`
- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/config.md`, the `endOfRunChecks` row and **What an `endOfRunChecks` entry's scripts must do.**: a docs catalog run gets the checks on both routes; a task run and a user-review round typed in a terminal still get none. In a terminal the question is asked in the session, and a fix is not started while the user has uncommitted changes, which are never committed with it.
- [ ] `docs/cli.md` §6: beside what it says of `flow-walker.sh`, how a docs catalog run typed in a terminal runs. The session starts each agent as its own sub-agent, and the flow host does the rest from the graphs a headless run walks. Then what is asked and what ends the run, an unsafe file included; how to go on after STOP, PAUSE, the kill switch and an overload; that the command works in a run copy and in the main checkout, and what it does with the user's own changes; that either route takes over from the other; and the command that builds a missing environment, in its own fenced block. Correct who runs `prompt-injection-screen.sh` and `run-summary.sh`.
- [ ] `docs/watcher.md`: the rows of `flow-walker.sh`, `prompt-injection-screen.sh`, `run-summary.sh` and `commit-on-branch.sh` in the script table, and **Where it runs, by execution mode.**, whose last two sentences say that a terminal flow never uses the driver and gets no checks. The first stays true, since no driver process is started, and needs the docs catalog run's shared code beside it. The second does not hold for that run.
- [ ] `docs/flow-graph-walker.md`, a new section `### A docs catalog run typed in a terminal`, **Decision 2026-12-25 (`feat_terminal_docs_run_on_graphs`)**: each call runs to the next agent and exits, with no process left running; a step's results are replayed so that GraphScene counts attempts itself; a typed `run` starts like a headless launch, so every answer costs a new screen; the user's changes are asked about; and the prompt reaches the agent through the session, which copies it. Give each its **Reason** and its **Cost**, and a **Not yet run.** paragraph. Say which earlier statements it supersedes, by section, and leave dated entries as they are.
- [ ] The same section, for the branches that move the other flows: what they reuse, that a set of agents is handed out in one action, and that `--engine` refuses their engines until then.

**Verification:**

- `git grep -nE 'terminal (gets|get) none|never uses the driver' -- docs/config.md docs/watcher.md` shows no sentence that still includes a docs catalog run.
- Every command, action, reason and file name in the new text matches `cli/templates/scripts/flow-walker.sh`'s header.
- Nothing is stated as measured or run that was not, and no time or cost figure is given.

**Deviations from plan:**

- `docs/cli.md`: the new text and the corrected callers are in §5, not §6. What that file says of `flow-walker.sh`, `prompt-injection-screen.sh` and `run-summary.sh` is in §5 → **Two families land in `scriptsDir`**, and §6 names none of them.
- `docs/watcher.md`: the rows of the two docs catalog graphs were corrected too. They said that only the run driver reads those graphs. The `run-summary.sh` row also cited a heading Task 17 removed.
