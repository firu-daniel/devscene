---
description: Run the current branch's user-review fix cycle end-to-end autonomously — autonomous fix-plan writing chained straight into autonomous fix implementation in one session, ending at "branch ready for review".
---

# Scope: Run the current branch's user-review fix cycle end-to-end, autonomously (fix plan → fix implementation → branch ready for review)

## Resolved values

`<branch>` is an ordinary path placeholder, which step 2 resolves. The tokens below resolve at runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in — a run copy, or the main repo — which step 1 derives. A command spells it as the literal absolute path it resolves to, never through a substitution or a variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory of the generated wrapper scripts; `devscene-scripts/` when the key is absent. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, which step 4 takes. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the hard boundary below forbids merging into, pushing to, or opening a PR against. The effective set is these together with the branch `defaultBranch` names. |

---

## Context

This command runs the whole round in one uninterrupted session, with **no** approval gate between the fix plan and the fixes.

The flow host runs the whole round: the fix plan, each fix with its reviews and its commit, the UI-test plan update, the interactive tests and the gates, each with their fixes, the documentation phase, the closing steps and the end-of-run checks. You start the agents it names, hand back what they return, and put its questions to the user. Do none of its work yourself.

**This command runs in the checkout it is typed in**, a run copy or the main repo. Create no run copy.

## Steps

1. **Take the checkout root** from a **bare** `git rev-parse --show-toplevel` → `<repo_root>`. Never nest it as `$(…)` in another command, or carry it across Bash calls in a shell variable.

2. **Take the branch** from a bare `git branch --show-current` → `<branch>`. If it prints nothing, stop and tell the user that no branch is checked out.

3. **Resolve `<MAIN_REPO>`** per its `## Resolved values` row.

4. **Take `<plugin_root>`**: it is `${CLAUDE_PLUGIN_ROOT}`, the path as this line shows it. A file you open with `Read` shows that token unfilled; put this path in its place there.

5. **Start the flow host.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` and follow its `## The session's part` from its first step. The run ends in this step.

## Hard boundary

The flow ends at **"branch ready for review."** It must **never** merge to a branch in `<protected_branches>`, push to one, or open/push a PR. The user does the final hands-on review out-of-band; their feedback arrives as the next round's `<state_dir>/user_reviews/<branch>_review_<n+1>.md` drop.

The flow **does** push its own **non-protected** run/feature branch to its upstream after each commit (via `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>`, both paths literal) — this is expected behaviour, not a boundary violation. The protected-branch prohibition above is unaffected and is enforced by `push-branch.sh` (it self-refuses a branch in `<protected_branches>`) plus the protected-branch guard.
