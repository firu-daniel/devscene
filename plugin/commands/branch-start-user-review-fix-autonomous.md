---
description: Run the current branch's user-review fix cycle end-to-end autonomously — autonomous fix-plan writing chained straight into autonomous fix implementation in one session, ending at "branch ready for review".
---

# Scope: Run the current branch's user-review fix cycle end-to-end, autonomously (fix plan → fix implementation → branch ready for review)

## Resolved values

The tokens below are not ordinary **path placeholders** (`<branch>`, `<n>`, `<i>`, `<N>`, which this file's own text resolves): they resolve from the adopting repository's `devscene.config.json`, except `<MAIN_REPO>`, which is derived at runtime. The mode-contract **binding** names the body cites (`<terminal_handoff>`, `<existing_artifact_decision>`, `<escalate>` / `<ask>`, `<per_unit_review>`, `<commit_call>`, `<repo_root>`, `<app_root>`) are a third vocabulary: each is declared in its own fork's `## Mode contract — bindings` table, and this command only names the value that table carries. Two of them this command **supplies** — `<repo_root>` and `<app_root>` — and step 1 derives those at runtime, as `$REPO_ROOT` and `$APP_ROOT`. `<fix_plan_path>` and `<fix_finding_dir>` are a fourth case: they are resolved inside step 6's fix-plan loop, or, on a round the run driver started, by `## Steps` → **A round the run driver started — after step 3.**, and passed verbatim into step 7.

| Token | Class | How to resolve it |
|---|---|---|
| `<app_dir>` | config value | `appDir` — the app's directory inside the checkout, repo-relative. Step 1 builds `APP_ROOT=$REPO_ROOT/<app_dir>` from it, and that resolved root is the value the fix-implementation fork's `<app_root>` binding takes. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the directory the outer-loop scripts live in. This file names two of them — `autonomous-watcher.sh`, as the owner of the responsibilities this command deliberately does not have, and `push-branch.sh`, in step 1 and the hard boundary, under `<MAIN_REPO>` — and invokes neither. |
| `<MAIN_REPO>` | derived at runtime | The main checkout — the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none. Spell it as a literal absolute path in the command, never through a substitution or a variable. |
| `<protected_branches>` | config value | `protectedBranches` — the branches the hard boundary below forbids merging into, pushing to, or opening a PR against. The effective set is these together with the branch `defaultBranch` names. |

---

## Context

This is the **one** autonomous **user-review-fix** engine command. It is the **execution-context-agnostic** entry point that chains autonomous **fix-plan writing** straight into autonomous **fix implementation** in one uninterrupted session, ending at "branch ready for review" — **no** approval gate between the fix plan and the fixes, and **no** merge into a branch in `<protected_branches>`, no push to one, and no PR at the end.

You are the **orchestrator** for the whole session. You do not draft the fix plan, you do not review it, you do not edit code, you do not commit — you dispatch the specialist agents the two instruction files name and read only the short contracts they return.

**This command is execution-context-agnostic.** Run-copy handling (reuse-else-recreate), central logging, and exit notification are the **watcher's** responsibility (`<scripts_dir>/autonomous-watcher.sh`), NOT this command's. This command assumes it is already running in the correct checkout (a run copy or the main repo) and resolves every path relative to that checkout.

## Two entry points, one engine

The same command serves both entry points — there is **no** separate `-watch` command (to "watch" is simply to run this engine interactively):

- **(a) Manual / interactive** — the user invokes `/devscene:branch-start-user-review-fix-autonomous` themselves on the branch and watches the heartbeat live (`[fix-plan-write · iter <i>]` lines from the fix-plan loop, then the fix loop's `[A · Item <N> · <layer> · iter <i>]` and `[QA · …]` heartbeats, whose format and examples are canonical in `user_review_fixes_instructions_core.md` → `## Safety contract — applies before EVERY Agent dispatch` step 3 and its `## Phase QA — UI-test augment + QA loop`). It is simplest in the **main** worktree on the current branch, where every path anchor already matches. Clarification questions surface **live** for inline answering (supervised behavior).
- **(b) Watcher / headless** — the watcher (`<scripts_dir>/autonomous-watcher.sh`) launches this same command with `claude -p` plus the generated permission profile via `--settings`, inside the branch's run copy. A park's clarification questions are written together to one `<state_dir>/clarifications/<branch>/question_<n>.md`, the run yields, and the watcher marks it `parked` and resumes once that file is answered.

## Steps

1. **Derive the worktree-relative anchors once, at session start, and use them everywhere — never hardcode an absolute machine path:**
   - `REPO_ROOT=$(git rev-parse --show-toplevel)` — the current checkout's root (the run copy, or the main repo in the manual entry point). Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable.
   - `APP_ROOT=$REPO_ROOT/<app_dir>`.
   `$APP_ROOT` is the `<app_root>` binding value of the fix-implementation fork alone. `$REPO_ROOT` flows into **both** instruction forks as their `<repo_root>` binding value: the fix-plan fork's (whose Override 3 / Override 4 commit and push both name the main checkout's copies, `commit-on-branch.sh` with `--repo` and `push-branch.sh`, spelled exactly as that fork's `## Override 3 — commit the fix plan + source review after the gates converge` states them), and the fix fork's (every project command the flow runs — type-check, tests, the dev server — is invoked through its configured `commands.*` string in `devscene.config.json` **exactly as written**, from `$REPO_ROOT` (each configured string and each wrapper path is repo-relative, so running either from `$APP_ROOT` would resolve a nested `<app_dir>` twice), never rebuilt from its parts and never replaced by an absolute path; if a configured string is **refused**, the run uses `bash <scripts_dir>/<name>.sh` instead and the fork reports which string it ran).

2. **Global kill switch — check at session start.** If `<MAIN_REPO>/<state_dir>/AUTONOMOUS_STOP` exists (the global switch in the **main** repo, distinct from the per-run `<state_dir>/STOP` inside this run copy), halt immediately and report it. Do NOT delete it — the user controls it. (`<MAIN_REPO>` is the path a bare `printenv DEVSCENE_MAIN_REPO` prints, else the path `${CLAUDE_PLUGIN_ROOT}/instructions/main_repo_resolution.md` → `## The fallback` resolves, and a stop with its sentence when it resolves none; `$REPO_ROOT` inside a run points at the run copy, not the main repo.)

3. **Determine the current git branch** with `git branch --show-current` → `<branch>`.

**A round the run driver started — after step 3.** Where the launch prompt itself carries `THE RUN DRIVER STARTED THIS ROUND`, skip steps 4, 5 and 6 and the prompt-injection screen. Resolve `<fix_plan_path>` and `<fix_finding_dir>` for the active round by `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` → `## Flow` steps 2 and 3 alone, then go to step 7 and start it at the first `[ ]` entry of the ledger's `## Fixing` section: `R3` is `[x]`, so run no Phase A and dispatch no fix of the fix plan; `RU` is `[x]` or `[-]`, so also run no QA.0 and dispatch no `ui-tests-plan-writer`; where `RG` is `[x]`, also run no Phase G and dispatch no `test-fix-plan-writer`; where `RG` is `[ ]`, run Phase G from its G.0. Without that text, run every step.

4. **Confirm at least one user-review file exists** for the branch:

   ```zsh
   ls $REPO_ROOT/<state_dir>/user_reviews/ | grep -E '<branch>_review(_[0-9]+)?\.md$'
   ```

   If no match: stop and tell the user to write the review file first at `<state_dir>/user_reviews/<branch>_review.md` (manual — point them at `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md` for the format), or write the blocker to the clarification channel and yield (headless).

**Prompt-injection screen — after step 4 and before step 5.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/prompt_injection_screen.md` and follow it with engine `user_review`; only on its pass does the flow continue.

5. **Tree-state precondition.** Halt if any **tracked** file is modified — i.e. any `git status --short` line **not** beginning with `??` — because uncommitted prior-run edits must not be swept into a fix commit. Untracked files under `<state_dir>/` (the dropped review file, fix-plan files from a parked run) are **expected** and are committed by the flow's normal commits — do NOT treat them as a dirty tree. Do not halt on a modified `<state_dir>/run_summaries/<branch>.md` while the active round's ledger has `R5c` resolved and `R5` `[ ]`: a session stopped before its commit left it, and step 7's Override M commits it. On halt: report it (manual) or write the blocker to the clarification channel and yield (headless).

6. **Fix-plan loop.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md` and follow it. It is this flow's **fork**, and it is the autonomous fix-plan entry point: the loop body is the core's — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` `## Flow` steps 1–8 and step 11 (round resolution, the writer prompts, the business-parity and architecture gates, both run every review round, and the one five-round cap the core applies at step 8's round close), `## Convergence` and `## Context discipline`, all run verbatim by reference. The fork's deltas are the values in its `## Mode contract — bindings` table — `<terminal_handoff>` (no approval gate), `<existing_artifact_decision>` (the non-interactive cases stated in `## Override 2 — resumability`), `<escalate>` / `<ask>` (the headless-vs-manual clarification reroute), worktree-relative `<repo_root>` — plus Override 3 (the fix-plan + source-review commit at convergence), Override 4 (pause/resume + the flow-progress ledger), Override 6 (the commit of each fix-plan review round), the ask-vs-assume policy it carries by reference, and the safety scaffolding. Do not duplicate or reinterpret any of it here. When **both** gates PASS, the fix plan has converged — and per the core's `## Convergence`, a gate `phases.parity` excluded counts as passed for this condition: with `phases.parity` `false` the business-parity gate never runs and convergence is the architecture gate's PASS alone. There is **no** approval gate: emit the convergence summary as a log line and **fall straight through** to step 7 in the same session.

7. **Fix-implementation loop.** Read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md` and follow it, passing the resolved `<fix_plan_path>` (index) and `<fix_finding_dir>` (per-finding folder) for the **active round**, as step 6's fix-plan loop or **A round the run driver started — after step 3.** resolved them. The implementation fork does **not** re-resolve the round. It is this flow's **fork**, and it is the autonomous fix-implementation entry point: the phase bodies are the core's — `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_core.md` Phases A → QA → G → D run verbatim by reference, with the unit loop canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` (row `UR-A`) and the QA loop in `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing` (E.0–E.4). Phase QA is gated: **Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.** Phases A, G and D run either way. The fork's deltas are the values in its `## Mode contract — bindings` table — worktree-relative `<repo_root>` / `<app_root>`, `<escalate>` / `<ask>` = the park-and-yield clarification reroute (stated in full in that section's `` ### `<escalate>` / `<ask>` — the park-and-yield clarification reroute ``), `<per_unit_review>` = `on`, `<commit_call>` = the main checkout's wrapper with `--push` — plus its surviving overrides: the residual worktree-relative reads (Override A), the global kill switch (Override B), the post-user-review statistics commit and its push (Overrides D / E), pause/resume + the flow-progress ledger (Override G), the docs phase (Override H), the improvement-observations intake (Override I), and the round's section of the run summary (Override M). Do not duplicate or reinterpret any of it here.

## Hard boundary

The flow ends at Phase D **"branch ready for review."** It must **never** merge to a branch in `<protected_branches>`, push to one, or open/push a PR. The user does the final hands-on review out-of-band; their feedback arrives as the next round's `<state_dir>/user_reviews/<branch>_review_<n+1>.md` drop.

The flow **does** push its own **non-protected** run/feature branch to its upstream after each commit (via `bash <MAIN_REPO>/<scripts_dir>/push-branch.sh <repo_root>`, both paths literal) — this is expected behaviour, not a boundary violation. The protected-branch prohibition above is unaffected and is enforced by `push-branch.sh` (it self-refuses a branch in `<protected_branches>`) plus the protected-branch guard.

## Retaining improvement observations — read before step 1

Where the launch prompt carries `THE RUN DRIVER STARTED THIS ROUND`, first read this checkout's flow-progress ledger, `<state_dir>/flow_progress/<branch>_progress.md`, with `<branch>` from a bare `git branch --show-current`; where its `R5o` entry is resolved, read neither passage below, retain nothing, and go to step 1. In every other case, a missing ledger included, the rest of this section applies.

Before you begin step 1, read **two passages and nothing else** in `${CLAUDE_PLUGIN_ROOT}/instructions/improvement_observations_instructions.md`: the **Retained during the run, written at the end.** bullet in `## Where it runs & the non-blocking rule`, and the whole of `## What the orchestrator may log — rules`. Do **not** read the rest of that file here — the write mechanics, the trip-wire table and the entry format are Phase-D reading, reached through the fix-implementation fork's `Override I` (step 7).

Both passages bind you from this point on, across **both** the fix-plan half (step 6) and the fix-implementation half (step 7). **Note only: write nothing.** The single write is `Override I`'s, at Phase D.
