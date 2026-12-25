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

**Deviations from plan:** Steps 2 and 3 are not applied; `## Disposition` says why. Step 1 was already in the working tree when the `general` layer started. The disposition's part (c) rests partly on reading: the per-run permission profile could not be opened, so that the refusal comes from the tool layer's `.claude/**` guard rests on the target's path, the repeated refusal and the profile template, not on the run's own rules.

## Disposition

**Cause:** tool-layer guard refused the write to `examples/notes-app/.claude/settings.autonomous.json`, the profile re-render this finding asks for

- **(a) What was attempted:** step 2's two replacements, as one `Edit` of `examples/notes-app/.claude/settings.autonomous.json`, made twice. Step 3's sentence was written to `examples/notes-app/README.md` and then taken out again, because it records a re-render that did not happen; that file is unchanged.
- **(b) The refusal, the same both times:** "Permission to use Edit has been denied because Claude Code is running in don't ask mode." The `Edit` of `examples/notes-app/README.md`, issued beside the first attempt, was accepted.
- **(c) Why no permission entry lifts it:** the target sits under a `.claude/` directory, which the tool layer's guard on `.claude/**` writes covers ahead of the permission profile. Profiles read: `.claude/settings.json` holds only `permissions.allow: ["Bash(bash scripts/task-offer-check.sh)"]`, and the checkout has no other `.claude/settings*.json`. The machine-local per-run profile refused both a `grep` and a `Read`. The template it is rendered from, `cli/templates/claude/settings.autonomous.json`, allows `Edit` on every file of the repository and of its sibling run copies.
- **(d) Remedy for an operator:** with step 1's template edit in the checkout, run this once from the root of a checkout of this branch, in your own terminal, then commit the two files. It applies steps 2 and 3 together.

  ```sh
  node --input-type=module <<'EOF'
  import fs from 'node:fs';
  const read = (f) => fs.readFileSync(f, 'utf8');
  const T = 'cli/templates/claude/settings.autonomous.json';
  const P = 'examples/notes-app/.claude/settings.autonomous.json';
  const R = 'examples/notes-app/README.md';
  const entry = (f) => read(f).split('\n').find((l) => l.includes('"THE OUTER-LOOP SCRIPTS AN AGENT RUNS'));
  const sentence = "A later re-render of the `THE OUTER-LOOP SCRIPTS AN AGENT RUNS` `_README` line, through the same three clauses, took its rewritten statement of who runs the listed scripts and changed no entry, so the line names `scripts/run-summary.sh` while `allow` does not carry it yet. ";
  fs.writeFileSync(P, read(P).replace(entry(P), () => entry(T).replaceAll('{{scriptsDir}}', 'scripts')));
  fs.writeFileSync(R, read(R).replace('The file now carries 194', (m) => sentence + m));
  EOF
  ```

  The profile replacement was computed in memory by a probe (`bash scripts/scratch-run.sh harness-runs/scratch/finding_2_remedy_check.mjs`), which wrote nothing: one `_README` entry changes, every other key stays equal, the `/workspace` count does not move, and the README anchor occurs once. The command above was not itself run.
