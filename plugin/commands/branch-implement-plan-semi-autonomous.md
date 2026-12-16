---
description: Run the current branch's task plan end-to-end — implement, branch reviews, QA — then stop and hand the branch to the user for their hands-on review.
---

# Scope: Implement the current branch's task plan end-to-end (semi-autonomous variant)

## Resolved values

The tokens below are not ordinary **path placeholders** (`<branch>`, `<N>`, which this file's own text resolves): one is derived at runtime and two resolve from the adopting repository's `devscene.config.json`. They are declared here once, and after this table the body uses each one as an ordinary placeholder.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Obtain it with a **bare** `git rev-parse --show-toplevel` and build every literal path from the result. Never embed the `$(…)` substitution inside another shell command, and never stash it in a shell variable across separate Bash calls — separate calls do not share shell state. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The app root is `<repo_root>/<app_dir>`. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |

---

## Context

This is the **semi-autonomous** variant of `/devscene:branch-implement-plan`: it runs every phase of the plan without supervision and stops at Phase D for the user's hands-on review. The phases, their gates and their caps are the core's, which step 4 enters through the fork.

You are the **orchestrator** for this entire session. You do not edit code, you do not commit, and you do not review specialist output beyond reading the return object each agent ends in, as the instruction section that dispatches it states. Never read findings files, never re-verify implementer output, never bundle commits.

## Steps

1. **Working directory.** This command operates on the checkout this session runs in: commands run from `<repo_root>`, and the app itself lives at `<repo_root>/<app_dir>`. Do not change cwd. Git commands work from any cwd inside the checkout. To run a project command — type-check, tests, the dev server — invoke its wrapper through the configured `commands.*` string in `devscene.config.json` **exactly as written**; never rebuild that string from its parts and never write an absolute path in its place; if a configured string is **refused**, the key holds a raw command line rather than the wrapper invocation, so run `bash <scripts_dir>/<name>.sh`, whose body is the line `init` inlined into it and not necessarily the configured string, and report which string you ran.

2. **Determine branch** with `git branch --show-current`.

3. **Confirm prerequisites:**
   - Story index exists at `<state_dir>/story_plans/<branch>_story_plan.md` (the thin index: `## Context` + `## Phase 2 Readiness — Ordered Fix List`; per-task detail lives in `<state_dir>/task_plans/<branch>/task_<N>_plan.md`). If missing, stop and tell the user to run `/devscene:branch-start-plan-semi-autonomous` first.
   - Task prompt exists at `<state_dir>/task_prompts/<branch>_task_prompt.md`.
   - Working tree is clean (`git status --short` empty). If dirty, stop and tell the user.

4. **Read `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_semi_autonomous.md`** and follow it. That file is this flow's **fork**: it carries the mode-specific binding values and runs the shared core by reference. **The canonical loop for every phase — `A → A1.5 → A2 → B → C → C2 → E → G → D` — is `plan_orchestration_instructions_core.md`**, whose implement → [review] → commit unit loop is in turn canonical in `unit_loop_core.md`. Enter through the fork; do not duplicate or reinterpret any of the three here.
