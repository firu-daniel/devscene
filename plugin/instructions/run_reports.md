# Run reports

## Resolved values

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the wrapper scripts this file invokes by path live in. |
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in, from a **bare** `git rev-parse --show-toplevel`, spelled as the literal path it resolves to. Never embed the `$(…)` substitution in another command, and never carry it across Bash calls in a shell variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |

`<branch>` is the citing flow's own branch, and `<agent>` the agent whose return is being recorded; both are bound at the point of use.

## Who may cite this

These documents point at a section of this file:

- `${CLAUDE_PLUGIN_ROOT}/docs/AUTONOMOUS_FLOW.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md`
- `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md`

A citer points here and never restates the steps; a new citer joins this list.

## Recording a report

1. **Which returns.** Every `task-plan-writer` return whose `outcome` is `returned`, with or without `corpus_staleness`. Every `branch-reviewer` return whose `outcome` is `returned`, and every `skeptic-reviewer` return whose `outcome` is `PASS` or `FAIL`, that carries `corpus_staleness`. No other return is recorded.
2. **The file.** Write the return object — the JSON object `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` step 2 parses, not the `Agent` result around it — verbatim with the file tool to `<repo_root>/<state_dir>/scratch/run-report-<agent>.json`, replacing any earlier file of that name.
3. **The report.** Run `bash <scripts_dir>/run-summary.sh report <branch> <agent> <state_dir>/scratch/run-report-<agent>.json` as one plain foreground command, every value spelled literally.
4. **The commit.** On exit `0` (`recorded: <agent> <n>`), issue `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact run-reports --push` once, alone, with `<MAIN_REPO>` and `<repo_root>` written as the literal absolute paths they resolve to and no `$` anywhere in the command.
5. **Best-effort, never a gate.** A non-zero exit from either call is logged with its `run-summary: <cause>` stderr line or its `error:` line, and the flow continues. The commit's exit `3` (nothing to commit) is normal. A record left uncommitted by a refusal is carried by the next `run-reports` commit.
6. **What it never does.** It raises no question and no finding: a recorded entry changes no route and parks nothing.
