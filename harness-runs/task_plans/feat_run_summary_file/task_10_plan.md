### Task 10 — Ship `run-summary.sh`, the wrapper that runs the command

**Goal:** Ship the outer-loop script an engine session runs to write the run summary and to record an agent's report, `<scripts_dir>/run-summary.sh`. Register it as agent-invocable so the generated permission profile lists it, and update the two adopter-facing texts that count the scripts a session runs.

**Depends on:** Task 9, which adds the flow host's console script `devscene-run-summary` (`devscene-flow-host/pyproject.toml` → `[project.scripts]`) with exactly this command line:

- `devscene-run-summary write <branch>` — exit `0`. The first stdout line is `written: <path>` or `unchanged: <path>`, followed by the task-run section.
- `devscene-run-summary report <branch> <agent> <return-file>` — exit `0`, printing one `recorded: <agent> <n>` line.
- Exit `1` is a refusal and `2` a fault. Each prints one `run-summary: <cause>` line on stderr and nothing on stdout.

This wrapper passes its arguments through untouched, and never parses or re-words the command's output.

**Where this layer stops.** This task ships the template script and its registration. The self-adopted copy at `scripts/run-summary.sh` is outside the `cli` path, so Task 14 copies it. Which flow step calls the wrapper, and what the session does with its output, is plugin prose (Tasks 11 and 12).

### Targets

- `cli/templates/scripts/run-summary.sh` (new, mode `0755`)
- `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`
- `cli/templates/claude/settings.autonomous.json`, the comment string that names the outer-loop scripts the orchestrating session runs, today "the orchestrating session runs four of them, …".
- `cli/templates/scripts/README.md`, the paragraph on the non-generated family.
- `cli/test/run-summary-script.test.mjs` (new)
- `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES`, the hand-written list of every outer-loop script that `writtenWrappers` and the allow-entry filter subtract from what `init` writes.

**Work:**

- [ ] `run-summary.sh`: model it on `cli/templates/scripts/flow-walker.sh` minus everything walker-specific.
  - Open with a `#!/usr/bin/env bash` shebang and a `# run-summary.sh — …` header stating what it hands off to.
  - Give a `USAGE` block with the two verbs, each one literal command from the repository root:
    - `bash <scripts_dir>/run-summary.sh write <branch>`
    - `bash <scripts_dir>/run-summary.sh report <branch> <agent> <state_dir>/scratch/<file>.json`
  - Add an `EXIT CODES` block naming `0`, `1` and `2` as above, and a `REPRO` block for the unprovisioned refusal.
  - Use `set -uo pipefail`.
  - Source `lib/harness-run-lib.sh` from the script's own directory, with the same "predates this script" refusal for a missing function or constant.
  - When `hr_flow_host_missing "$dir" devscene-run-summary` fails, print `run-summary: the flow host is not provisioned (<cause>): run bash <dir>/flow-host-provision.sh outside the sandbox` to stderr and exit `2`.
  - Otherwise `hr_flow_host_exec "$dir" devscene-run-summary "$@"`.
- [ ] `OUTER_LOOP_SCRIPTS`: add `Object.freeze({ file: 'run-summary.sh', mode: 0o755, agentInvocable: true })` beside `flow-walker.sh`. Give it a one-line comment: run by the orchestrating session at Phase D and after a recorded return, and no `DENY_SCRIPT_BASENAMES` entry because it must be reachable. The permission profile's entries derive from `agentInvocable`, so nothing else in `cli/src/generators/permissionProfile.ts` changes.
- [ ] `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES`: append `'run-summary.sh'`, as every earlier outer-loop script (`review-sweep.sh`, `prompt-injection-screen.sh`) was added. The list is spelled out rather than imported from `OUTER_LOOP_SCRIPTS` by that file's own design, so without the entry `init` writes `run-summary.sh` into each fixture's `scriptsDir`, it survives the subtraction as a "generated wrapper", and the tests *"the wrappers init wrote and the profile that allow-lists them agree in both directions"* and *"a command init could not detect gets no wrapper, and therefore no allow entry"* fail their `deepEqual`s — including the latter's `scriptPaths(profile, 'allow')`, because the new agent-invocable row adds an allow entry. No other `cli/test` file keeps its own list of outer-loop script names.
- [ ] `settings.autonomous.json`'s comment and `cli/templates/scripts/README.md`: name `run-summary.sh` among the scripts the orchestrating session runs, and correct the count in the same sentence. Keep each text's existing wording style; the comment is one JSON string.
- [ ] `cli/test/run-summary-script.test.mjs`. Open its header with the rule it enforces. Build the fixture with `cli/test/helpers/fixture.mjs` under the system temp directory, install the scripts with `init`, and use no environment at `<scriptsDir>/python/.venv`. Then:
  - assert `bash <scriptsDir>/run-summary.sh write feat_x` exits `2`, its stderr one line opening `run-summary: the flow host is not provisioned (` and naming `flow-host-provision.sh`, and its stdout empty;
  - assert the installed `<scriptsDir>/run-summary.sh` exists with mode `0755`;
  - assert the generated permission profile carries an allow entry for it, in whatever form `permissionProfile.ts` writes for `flow-walker.sh`, read from the generated profile rather than restated.

**Verification:**

- `npm test --workspace cli -- test/run-summary-script.test.mjs` passes.
- `npm test --workspace cli -- test/init.test.mjs` passes (a file this task edits).
- Every tree guard registered over this task's paths passes, run as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 states. Those are the `devscene.config.json` → `treeGuards` entries whose `covers` matches `cli/templates/scripts/**`, `cli/src/**/*.ts` or `cli/test/**/*.mjs`.
- `bash -n cli/templates/scripts/run-summary.sh` reports no syntax error.

**Deviations from plan:**

- Targets ask for the template at mode `0755`. `chmod 755 cli/templates/scripts/run-summary.sh` was refused by the permission profile ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"), so the template is left at the file tools' default mode. Its siblings are tracked at `100644` too (`git ls-files -s cli/templates/scripts/flow-walker.sh cli/templates/scripts/review-sweep.sh`), and the installed copy's mode comes from the `OUTER_LOOP_SCRIPTS` row: `cli/test/run-summary-script.test.mjs` → *"init writes the script with mode 0755"* passes.
- Evidence downgrade: `bash -n cli/templates/scripts/run-summary.sh` was refused the same way. Instead the syntax evidence comes from `bash scripts/typecheck.sh` (`check-shell-parse: 131 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`, `PASS: typecheck`) and from the refusal case in `cli/test/run-summary-script.test.mjs`, which executes the installed copy to its exit-2 line.
- **Assumption:** the predates check covers only `hr_flow_host_missing` and `hr_flow_host_exec` and the six `HR_FLOW_HOST_*` names, leaving out `flow-walker.sh`'s `hr_repo_root` and `hr_state_dir`, because this script calls neither. It is reversible by adding them to the function loop.
