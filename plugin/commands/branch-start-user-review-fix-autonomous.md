---
description: Run the current branch's user-review fix cycle end-to-end autonomously — autonomous fix-plan writing chained straight into autonomous fix implementation in one session, ending at "branch ready for review".
---

# Scope: Run the current branch's user-review fix cycle end-to-end, autonomously (fix plan → fix implementation → branch ready for review)

## Resolved values

`<branch>` and `<n>`, the round's number, are ordinary path placeholders: step 2 resolves the first, and the ledger's first line, `(engine: user_review, round <n>)`, gives the second. `<fix_plan_path>` and `<fix_finding_dir>` are resolved in step 5. The tokens below resolve at runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in — a run copy, or the main repo — which step 1 derives. A command spells it as the literal absolute path it resolves to, never through a substitution or a variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, which step 4 takes. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the hard boundary below forbids merging into, pushing to, or opening a PR against. The effective set is these together with the branch `defaultBranch` names. |

---

## Context

This command runs the whole round in one uninterrupted session, with **no** approval gate between the fix plan and the fixes.

- **Everything up to the end of the documentation phase but the interactive tests** is the flow host's: the fix plan, each fix with its reviews and its commit, the UI-test plan update, the gates with their fixes, and the documentation phase. You start the agents it names, hand back what they return, and put its questions to the user. Do none of its work yourself.
- **The interactive tests with their fixes**, between the UI-test plan update and the gates, and **the closing steps**, after the documentation phase, are yours to orchestrate. You do not edit code: you dispatch the specialist agents the instruction file names and act on what they return.

**This command runs in the checkout it is typed in**, a run copy or the main repo. Create no run copy.

## Steps

1. **Take the checkout root** from a **bare** `git rev-parse --show-toplevel` → `<repo_root>`. Never nest it as `$(…)` in another command, or carry it across Bash calls in a shell variable. `$APP_ROOT` is `<repo_root>/<app_dir>`. These are the values the `<repo_root>` and `<app_root>` bindings of step 6's instruction file take.

2. **Take the branch** from a bare `git branch --show-current` → `<branch>`. If it prints nothing, stop and tell the user that no branch is checked out.

3. **Resolve `<MAIN_REPO>`** per its `## Resolved values` row.

4. **Take `<plugin_root>`**: it is `${CLAUDE_PLUGIN_ROOT}`, the path as this line shows it. A file you open with `Read` shows that token unfilled; put this path in its place there.

5. **Start the flow host.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` and follow its `## The session's part` from its first step. Go to step 6 only when it sends you there. Otherwise the run ends in this step.

6. **Run your part of the round**, from the entry `next:` named. First read what `## Retaining improvement observations` below names, unless this session has read it. Then read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md` and follow it, with the `<fix_plan_path>` and `<fix_finding_dir>` step 5 resolved:
   - **`next: R4`** — run the interactive tests alone. Once the flip of `R4` is committed, go back to step 5 at once and issue the first command again: ask the user nothing, and start no gate yourself. Where the tests halt with `R4` still open, end as that file states and do not go back.
   - **`next: R5s` or a later entry** — the documentation phase is over: run the closing steps from that entry, to that file's end.

   Where that file returns you to this command because `R5d`, `RG`, `RU` or an earlier entry is the first open one, go back to step 5 at once and issue the first command again.

## Hard boundary

The flow ends at Phase D **"branch ready for review."** It must **never** merge to a branch in `<protected_branches>`, push to one, or open/push a PR. The user does the final hands-on review out-of-band; their feedback arrives as the next round's `<state_dir>/user_reviews/<branch>_review_<n+1>.md` drop.

The flow **does** push its own **non-protected** run/feature branch to its upstream after each commit (via `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>`, both paths literal) — this is expected behaviour, not a boundary violation. The protected-branch prohibition above is unaffected and is enforced by `push-branch.sh` (it self-refuses a branch in `<protected_branches>`) plus the protected-branch guard.

## Retaining improvement observations — read before the rest of the round starts

Read **two passages and nothing else** in `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`: the **Retained during the run, written at the end.** bullet in `## Where it runs & the non-blocking rule`, and the whole of `## What the orchestrator may log — rules`. Do **not** read the rest of that file here: `Override I` of step 6's instruction file sends you to it at Phase D.

Both passages bind you in the parts you run yourself: the interactive tests, and the closing steps after the documentation phase. Keep what you noted of the tests while the flow host runs the gates and the documentation phase. Note nothing about the gates, the documentation phase or any other part the flow host runs: it records what went wrong there. **Note only: write nothing.** The single write is `Override I`'s, at Phase D.
