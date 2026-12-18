# Semi-autonomous user-review fix loop

Run `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` Phases **A → QA → G → D** verbatim by reference, with the bindings below.
---

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. `<branch>` and every other path placeholder resolve from the core's `## Setup (once per session)`.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. The **binding** `<app_root>` below is built from it. |
| `<qa_creds_path>` | config value | `qa.credentialsPath` — the repo-relative path of the gitignored test-account file. Read only when `phases.qa` is `true`. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory the wrapper scripts live in, `commit-on-branch.sh` among them. It is invoked under `<MAIN_REPO>`. |

---

## Mode contract — bindings

One row per binding declared in `user_review_fixes_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**. That declared set covers the sections the core **cites** as well as the core's own, so this one table completes the whole flow (`mode_contract.md` rule (5)).

| Binding | Value for this flow |
|---|---|
| `<escalate>` | Stop, surface the blocker plus whatever path(s) the core's site names (for a non-convergent review loop, the latest findings file and a one-paragraph summary) in your text output, then wait for direction — do not continue. |
| `<ask>` | Stop and surface each `` `ui-tests-plan-writer.questions` `` item, verbatim, in your text output; do **not** run the QA loop with an incomplete plan. |
| `<park_answer_lookup>` | `none` — this flow writes no answer file. |
| `<gate_launcher>` | `none` — the core's G.1 issues the run form directly. |
| `<repo_root>` | The supervised checkout root, resolved as `## Resolved values` above states. On a main-repo run that is the main checkout; a worktree run resolves the same way to that worktree's own root. The core's QA.1+ `test_credentials` clause therefore names `<repo_root>/<qa_creds_path>`. |
| `<app_root>` | `<repo_root>/<app_dir>`. It is **not** a working directory: every `commands.*` string runs from `<repo_root>`. |
| `<per_unit_review>` | **`on`** — the per-unit `layer-reviewer` step runs between implementer and the commit step. Its body is `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `### Per-unit review step`. |
| `<commit_call>` | `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root>` — the prefix of every commit this flow lands, ahead of the call's `--unit` / `--artifact` arguments. No `--push`: leave the commits unpushed. |
| `<reentry_command>` | `/devscene:branch-implement-user-review-semi-autonomous` |
| `<next_step_note>` | **Optional next round.** If the user has further observations after this fix cycle, they write `<state_dir>/user_reviews/<branch>_review_2.md` (round 2) following `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md`, then run `/devscene:branch-start-user-review-fix-plan` (supervised) to produce `<branch>_fix_plan_2.md`, then re-run `/devscene:branch-implement-user-review-semi-autonomous`. This orchestrator does NOT auto-trigger that next round — the user invokes it out-of-band when (and if) they want it. |

---

## What this fork does NOT redefine

Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. Every path placeholder, in the cited sections too, resolves from the core's `## Setup`.
