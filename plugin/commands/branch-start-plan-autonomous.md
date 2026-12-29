---
description: Run the current branch's task prompt end-to-end autonomously in one session, ending at "branch ready for review" — the flow host runs planning, implementation, reviews, interactive tests, gates, documentation phase and closing steps, and the session has the findings of a failed round of interactive tests fixed.
---

# Scope: Run the current branch's task prompt end-to-end, autonomously (plan → implement → review → test → branch ready for review)

## Resolved values

`<branch>` is an ordinary path placeholder, which step 2 resolves. The tokens below resolve at runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in — a run copy, or the main repo — which step 1 derives. A command spells it as the literal absolute path it resolves to, never through a substitution or a variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, which step 4 takes. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the hard boundary below forbids merging into, pushing to, or opening a PR against. The effective set is these together with the branch `defaultBranch` names. |

---

## Context

This command runs the whole flow in one uninterrupted session, with **no** approval gate between its parts.

- **Everything but the fixes of a failed round of interactive tests** is the flow host's: planning, implementation, the reviews and the gates, each with its fixes, the interactive tests, the documentation phase, the closing steps and the end-of-run checks. You start the agents it names, hand back what they return, and put its questions to the user. Do none of its work yourself.
- **The fixes of a failed round of interactive tests** are yours to orchestrate. You do not edit code: you dispatch the specialist agents the instruction file names and act on what they return.

**This command runs in the checkout it is typed in**, a run copy or the main repo. Create no run copy.

## Steps

1. **Take the checkout root** from a **bare** `git rev-parse --show-toplevel` → `<repo_root>`. Never nest it as `$(…)` in another command, or carry it across Bash calls in a shell variable. `$APP_ROOT` is `<repo_root>/<app_dir>`. These are the values the implementation fork's `<repo_root>` and `<app_root>` bindings take.

2. **Take the branch** from a bare `git branch --show-current` → `<branch>`. If it prints nothing, stop and tell the user that no branch is checked out.

3. **Resolve `<MAIN_REPO>`** per its `## Resolved values` row.

4. **Take `<plugin_root>`**: it is `${CLAUDE_PLUGIN_ROOT}`, the path as this line shows it. A file you open with `Read` shows that token unfilled; put this path in its place there.

5. **Start the flow host.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/task_plan_writing_instructions_autonomous.md` and follow its `## The session's part` from its first step. Go to step 6 only when it sends you there. Otherwise the run ends in this step.

6. **Have a failed round's findings fixed**, each time step 5 ends at `next: E`. Keep the path its `findings:` line gives. Read `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` and follow it for the fixes of that list alone. After the last fix, go back to step 5 at once and issue the first command again: ask the user nothing, and start no test and no gate yourself. Where the fixes halt, end as that file states and do not go back.

## Hard boundary

The flow ends at Phase D **"branch ready for review."** It must **never** merge to a branch in `<protected_branches>`, push to one, or open/push a PR. The user does the final hands-on review and opens the PR out-of-band.

The flow **does** push its own **non-protected** run/feature branch to its upstream after each commit (via `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>`, both paths literal) — this is expected behaviour, not a boundary violation. The protected-branch prohibition above is unaffected and is enforced by `push-branch.sh` (it self-refuses a branch in `<protected_branches>`) plus the protected-branch guard.
