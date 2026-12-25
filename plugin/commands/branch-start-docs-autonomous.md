---
description: Run the current branch's documentation checklist end-to-end autonomously — one doc written, accuracy-checked and committed per entry, ending at "branch ready for review".
---

# Scope: Run the current branch's docs checklist end-to-end, autonomously (write every doc → branch ready for review)

**Skip this flow unless `phases.docs` is `true` in `devscene.config.json`.**

## Resolved values

`<branch>` is an ordinary path placeholder, which step 2 resolves. The tokens below resolve at runtime or from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this run is executing in — a run copy, or the main repo — which step 1 derives. A command spells it as the literal absolute path it resolves to, never through a substitution or a variable. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<plugin_root>` | derived at runtime | The plugin's absolute root, which step 4 takes. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the hard boundary below forbids merging into, pushing to, or opening a PR against. The effective set is these together with the branch `defaultBranch` names. |

---

## Context

The flow host runs the branch's documentation checklist: it checks and screens the checklist, chooses each entry, builds each prompt, reads each return, ticks, commits and pushes. You are the session it runs from. You start the agents it names, hand back what they return, and put its questions to the user. Do none of the flow host's work yourself, and never write or review a document.

**This command runs in the checkout it is typed in**, a run copy or the main repo. Create no run copy.

## Steps

1. **Take the checkout root** from a **bare** `git rev-parse --show-toplevel` → `<repo_root>`. Never nest it as `$(…)` in another command, or carry it across Bash calls in a shell variable.

2. **Take the branch** from a bare `git branch --show-current` → `<branch>`. If it prints nothing, stop and tell the user that no branch is checked out.

3. **Resolve `<MAIN_REPO>`** per its `## Resolved values` row.

4. **Take `<plugin_root>`**: it is `${CLAUDE_PLUGIN_ROOT}`, the path as this line shows it. A file you open with `Read` shows that token unfilled; put this path in its place there.

5. **Run the flow.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/docs_orchestration_instructions_autonomous.md` and follow it.

## Hard boundary

The flow ends at **"branch ready for review."** It must **never** merge to a branch in `<protected_branches>`, push to one, or open/push a PR. The user does the final review and opens the PR out-of-band.

The flow host pushes the run's own branch, which is expected behaviour and not a boundary violation. Never push yourself.
