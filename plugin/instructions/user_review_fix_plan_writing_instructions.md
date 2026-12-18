# Supervised user-review fix-plan writing flow

Run `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_core.md` **`## Flow` steps 1–8 and step 11**, its **`## Convergence`**, and its `## Context discipline` verbatim by reference, with the bindings below.

Keep no dispatch counter and check no `STOP` file, around the gates included.

---

## Resolved values

The tokens below resolve from the runtime or from the adopting repository's `devscene.config.json`. The core binds `<branch>`, `<findings_file>`, `<feedback>` and every other path placeholder at their points of use.

| Token | Class | How to resolve it |
|---|---|---|
| `<repo_root>` | derived at runtime | The absolute root of the checkout this session runs in. Take it from a **bare** `git rev-parse --show-toplevel` and build every literal path from it. Never nest the `$(…)` in another command, or carry it across Bash calls in a shell variable. |
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path the core names is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |

---

## Mode contract — bindings

One row per binding declared in `user_review_fix_plan_writing_instructions_core.md` → `## Mode contract — bindings this file uses`, carrying **this flow's value**.

| Binding | Value for this flow |
|---|---|
| `<escalate>` | Stop and surface the blocker, plus whatever path(s) the core's site names, to the user in your text output, then wait for direction. Do not continue. (For the five-round cap at step 8's round close, that is every findings file of the closing round plus the one-paragraph non-convergence summary the core's site words, naming every gate that failed the round. For step 2's missing review file it is that blocker plus the format-reference path the core's site names: tell the user to write the review file first.) |
| `<ask>` | Surface each `` `user-review-fix-plan-writer.questions` `` item to the user in your text output and stop; when their answers come back the flow resumes in this same session. |
| `<terminal_handoff>` | **Present for approval, then stop.** Stated in full in ``### `<terminal_handoff>` — Present for approval, then stop`` below. |
| `<existing_artifact_decision>` | Ask the user to pick **extend** / **rewrite** / **stop**. Their answer is the outcome of the same name in the core's `## Flow` step 4. |
| `<repo_root>` | The checkout root, resolved as `## Resolved values` above states. |

### `<terminal_handoff>` — Present for approval, then stop

**Entered from `## Convergence`:**

9. **Once both gates PASS**, **present the writer's contract summary** to the user — the `` `user-review-fix-plan-writer.fix_plan_file` `` (index) path, the `` `user-review-fix-plan-writer.fix_plan_dir` `` (per-finding folder) path, plus the counts (`` `user-review-fix-plan-writer.valid_must_fix` ``, `` `user-review-fix-plan-writer.valid_should_fix` ``, `` `user-review-fix-plan-writer.valid_nice_to_have` ``, `` `user-review-fix-plan-writer.invalid` ``), plus the mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it, its `none` form included — `<N>` is your own count of the blocks you wrote at the core's `## Convergence` record step. Name any **plan-gate findings folder that exists** for this branch — `<state_dir>/business_parity_user_review_reviews/<branch>/`, `<state_dir>/architecture_user_review_reviews/<branch>/` — as **uncommitted artifacts to include when they commit the fix plan**. Check which of the two are present and list only those. Name `<state_dir>/lessons.md` the same way, only when `git status --short <state_dir>/lessons.md` reports it modified. Ask for approval. Do not paste the fix plan content back.

10. **On approval:** stop and tell the user the next step is to run `/devscene:branch-implement-user-review` in a fresh session.

**On rejection-with-feedback:** carry the user's feedback as `<feedback>` into the core's **step 11**, then present the plan again here once both gates have passed it.

**Entered from `## Flow` step 4's stop outcome** (a fix-plan index already exists for the active round and the user picks **stop**): the existing plan is good, so this loop has nothing to do — end the session and tell the user to run `/devscene:branch-implement-user-review` next.

---

## What this fork does NOT redefine

Everything else is canonical in the core.
