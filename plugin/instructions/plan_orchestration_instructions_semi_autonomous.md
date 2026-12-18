# Semi-autonomous orchestrator loop

Run `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` Phases **A → A1.5 → A2 → B → C → C2 → E → G → D** verbatim by reference, with the bindings below.

---

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. `<branch>` and every other path placeholder resolve from the core's `## Setup`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the wrapper scripts live in, `commit-on-branch.sh` among them. It is invoked under `<MAIN_REPO>`. |

---

## Mode contract — bindings

One row per binding declared in `plan_orchestration_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | Report the blocker and the relevant path(s) in your text output, then stop the session and wait for direction — do not continue. |
| `<ask>` | Surface each item of the reviewer's `questions` — `` `branch-reviewer.questions` `` or `` `skeptic-reviewer.questions` `` — verbatim to the user in your text output and wait for their answer — the flow resumes in this same session, which is what distinguishes `<ask>` from `<escalate>`. |
| `<park_answer_lookup>` | `none` — this flow writes no answer file. |
| `<gate_launcher>` | `none` — the core's G.1 issues the run form directly. |
| `<repo_root>` | The supervised checkout root, resolved as `## Resolved values` above states. On a main-repo run that is the main checkout; a worktree run resolves the same way to that worktree's own root. |
| `<app_root>` | `<repo_root>/<app_dir>`. It is **not** a working directory: every `commands.*` string runs from `<repo_root>`. |
| `<per_unit_review>` | **`on`** — the per-unit `layer-reviewer` step runs between implementer and the commit step. Its body is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root>` — the prefix of every commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. No `--push`: leave the commits unpushed. |
| `<reentry_command>` | `/devscene:branch-implement-plan-semi-autonomous` |
| `<planning_command>` | `/devscene:branch-start-plan-semi-autonomous` |
| `<next_step_note>` | **Optional next step.** If you have observations after your hands-on review, write them as a numbered list to `<state_dir>/user_reviews/<branch>_review.md` (round 1) — see `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md` for the format. For follow-up rounds after a first fix cycle, suffix with `_2`, `_3`, … (`<branch>_review_2.md`, etc.). Then run `/devscene:branch-start-user-review-fix-plan` in a fresh session — the writer agent will produce a fix plan at `<state_dir>/user_reviews/<branch>_fix_plan.md` matching the format in `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review_fix_plan.md`. That command lives in a separate supervised flow — this orchestrator does NOT auto-trigger it. |

---

## What this fork does NOT redefine

Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`.
