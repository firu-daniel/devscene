### 2. The generated permission profile still says the orchestrating session runs the gate launcher

**File:** `cli/templates/claude/settings.autonomous.json` (`_README`, the entry opening "THE OUTER-LOOP SCRIPTS AN AGENT RUNS ARE LISTED THE SAME WAYS") — "the orchestrating session runs five of them"; `examples/notes-app/.claude/settings.autonomous.json` (the `_README` entry with the same opening) — "the orchestrating session runs four of them"; `examples/notes-app/README.md` (the run of sentences opening "A later re-render of") — "The file now carries 194"

The template entry lists `launch-sandboxed-gates.sh` among five scripts the orchestrating session runs. This branch removed the `<gate_launcher>` binding: no session's instructions issue the launcher, and only the run driver does (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`). `cli/src/generators/outerLoopScripts.ts` was corrected for the same fact, and says that the row stays `agentInvocable: true` so that the profile does not change. Every adopter receives this template, so its explanation has to match. The notes-app profile carries the same false claim, and `.claude/context/conventions.md` → `## Documents of record` requires that file to be re-rendered whenever a token-carrying `cli/templates/` file changes; this template carries `{{scriptsDir}}`. Confirmed by reading.

**Fix:** edit text only, in the three files below. Change no `allow`, `ask`, `deny` or `sandbox` entry in either profile.

**1. `cli/templates/claude/settings.autonomous.json`.** In that one `_README` entry, replace

```
the orchestrating session runs five of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh`, the prompt-injection screen `prompt-injection-screen.sh`, the test-suite runner `run-test-suite.sh` and the gate launcher `launch-sandboxed-gates.sh`, on a bubblewrap host - and they are in `allow`
```

with

```
the session of a flow typed in a terminal runs four of them, the flow walker `flow-walker.sh`, the run-summary writer `run-summary.sh`, the prompt-injection screen `prompt-injection-screen.sh` and the test-suite runner `run-test-suite.sh`. The gate launcher `launch-sandboxed-gates.sh` is listed too, though only the run driver issues it. They are in `allow`
```

In the same entry, replace "Only the ones a dispatched agent or the orchestrating session is itself the thing that runs are listed here - " with "Only the ones a dispatched agent or an orchestrating session is itself the thing that runs are listed here, with one exception named below - ".

**2. `examples/notes-app/.claude/settings.autonomous.json`.** Bring the `_README` entry with the same opening to the rendered text of the corrected template entry, with `{{scriptsDir}}` as `scripts`. Two replacements do it. Replace

```
the orchestrating session runs four of them, the flow walker `flow-walker.sh`, the prompt-injection screen `prompt-injection-screen.sh`, the test-suite runner `run-test-suite.sh` and the gate launcher `launch-sandboxed-gates.sh`, on a bubblewrap host - and they are in `allow`
```

with the same replacement text as in step 1, and make step 1's second replacement ("Only the ones a dispatched agent …") here too. The two entries then differ only in `{{scriptsDir}}` against `scripts`.

This profile has no `allow` row for `run-summary.sh`: it lagged the template before this branch. Do not add one here; step 3 records the gap.

**3. `examples/notes-app/README.md`.** Directly before the sentence opening "The file now carries 194", insert this sentence, followed by a space:

```
A later re-render of the `THE OUTER-LOOP SCRIPTS AN AGENT RUNS` `_README` line, through the same three clauses, took its rewritten statement of who runs the listed scripts and changed no entry, so the line names `scripts/run-summary.sh` while `allow` does not carry it yet.
```

The `/workspace` counts that follow stay as they are: no edited text carries that path.
