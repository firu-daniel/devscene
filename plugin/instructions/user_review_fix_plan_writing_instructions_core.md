# User-review fix-plan writing loop — core (mode-free)

You are the **orchestrator** for a branch's user-review fix-plan writing phase. Dispatch the `user-review-fix-plan-writer`, put its plan through the two plan-review gates, and hand the converged plan off. Do not draft, review or edit the fix plan yourself.

> **You were dispatched via a mode fork — read that fork's binding table too.**

---

## Resolved values

Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. **Path placeholders** (`<branch>`, `<user_review_path>`, `<fix_plan_path>`, `<fix_finding_dir>`) resolve from `## Flow` steps 1–3, which are this family's Setup. The tokens below resolve from the adopting repository's `devscene.config.json`.

| Token | Class | How to resolve it |
|---|---|---|
| `<state_dir>` | config value | `stateDir` — the run-artifact tree every artifact path in this file is relative to. Default `devscene/`. It is never dot-named: no path segment of it may begin with a dot. |
| `<scripts_dir>` | config value | `scriptsDir` — the repo-relative directory `init` writes `flow-walker.sh` and the other wrapper scripts into. |

---

## Mode contract — bindings this file uses

The fork you were dispatched via binds each name below. **An unbound binding is a stop condition**: halt and report rather than guessing a value.

| Binding | Used at | Meaning (short) |
|---|---|---|
| `<escalate>` | `## Flow` step 2 (no user-review file exists for this branch); `## Flow` step 6 (the writer returns an `outcome` of `blocker`, or fails the check a third time); step 8's round close, at the `fix_round` cap and on a held binding at the join | This flow's path for halting and reporting an **agent/flow blocker**. |
| `<ask>` | `## Flow` step 6 (the writer returns an `outcome` of `questions`) — re-entered from step 8's round close and from step 11, each of which routes back through step 6 | This flow's clarification path — what to do when the flow **needs an answer before it can continue**. Distinct from `<escalate>`: an answer can bring the flow back. |
| `<terminal_handoff>` | `## Flow` step 4's **stop** outcome; `## Convergence`; step 11 | What happens when both gates converge — present-and-stop, or emit-a-summary-and-fall-through — and, at step 4's stop outcome, what happens when there is nothing to converge. |
| `<existing_artifact_decision>` | `## Flow` step 4 | How this flow decides what to do when a fix-plan index already exists at the round-matched output path. |
| `<repo_root>` | `## Flow` steps 2–3 and both gate dispatch blocks — every `<state_dir>/…` path in this file is written relative and resolves against this anchor | Absolute root of the checkout this flow runs in. |

---

## Flow

**Dispatch composition.** Every prompt you send is exactly the block its step defines, plus at most the sanctioned `context_notes:` line. What may go in it, and the record you owe for anything you added, are canonical in `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md`: **read that file once at session start; it binds every dispatch you make.**

1. **Determine the current git branch** with `git branch --show-current` → `<branch>`.

2. **Discover the active user-review file** under `<state_dir>/user_reviews/`. Multiple rounds may exist: `<branch>_review.md` (round 1, unsuffixed), `<branch>_review_2.md`, `<branch>_review_3.md`, … Pick the **latest** (highest numeric suffix; unsuffixed = round 1). Exclude `_fix_plan` matches with a stricter regex:

   ```zsh
   ls <state_dir>/user_reviews/ | grep -E '<branch>_review(_[0-9]+)?\.md$'
   ```

   If no match, halt and report the blocker via `<escalate>`: a review file has to be written first, and `${CLAUDE_PLUGIN_ROOT}/samples/sample_user_review.md` is the format reference to name.

3. **Compute the matching fix-plan output paths**, using the same round number as the active user-review file. The fix plan is **split** into a thin **index** plus a per-finding detail folder (the folder name mirrors the index round suffix):

   | Round | Index (`<fix_plan_path>`) | Per-finding folder (`<fix_finding_dir>`) |
   |---|---|---|
   | Round 1 (unsuffixed review) | `<state_dir>/user_reviews/<branch>_fix_plan.md` | `<state_dir>/user_reviews/<branch>_fix_plan/` |
   | Round N (`_<N>` suffix) | `<state_dir>/user_reviews/<branch>_fix_plan_<N>.md` | `<state_dir>/user_reviews/<branch>_fix_plan_<N>/` |

   `<N>` is the user-review round: `1` for the unsuffixed review, `<N>` for a `_<N>` suffix. It also names the gate folders (steps 7–8) and the revision notes.

4. **If the fix plan already exists** at that index output path, do NOT silently overwrite. Apply `<existing_artifact_decision>`, which decides between:

   - **extend** — preserve existing items, only revise per new feedback (dispatch the writer in revision mode in step 11).
   - **rewrite** — start fresh because the existing plan is wrong or stale (dispatch the writer in initial-write mode in step 5).
   - **stop** — the existing plan is good, so this loop has nothing to do; what happens next is `<terminal_handoff>`'s to state.

   Do not pick one of the three yourself. If no fix plan exists at that path, proceed to step 5.

5. **Dispatch the `user-review-fix-plan-writer` agent** with the initial-write prompt (`<fix_plan_path>` is the index path from step 3; the agent derives the per-finding folder from it):

   ```
   Write the user-review fix plan. Branch: <branch>. User review: <user_review_path>. Output: <fix_plan_path>.
   ```

   Then set `fix_round` to one past the highest `review_<k>.md` index in the two `user_review_<N>/` gate folders (steps 7–8), read with an `ls` (names only, never contents), or `0` when neither holds one; and set `cap_base = fix_round`.

   **The round counters.** `fix_round` is the review round's index `<k>`: it names both gates' round files and the revision note. `cap_base` is `fix_round` at the last step-5 or step-11 writer dispatch, or at a fork's resume of this loop in a new session, which the fork sets. `fix_round − cap_base` alone drives the cap (step 8's round close) and `<review_mode>`; never derive it from round files. For the round under review:

   - `<review_mode>` is `full` while `fix_round − cap_base < 2`, and `converging` from 2.
   - `<revision_note>` is `<state_dir>/plan_revisions/<branch>/fix_plan_<N>_revision_<fix_round>.md` — the note of the revision that feeds round `fix_round`.

6. **Read every writer return** — step 5's, and the revisions of steps 8 and 11, which route back here — as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states, and route it:

   - **An `outcome` of `returned`** → go on to the round's gates (steps 7–8).
   - **An `outcome` of `questions`** → **stop and route each `` `user-review-fix-plan-writer.questions` `` item through `<ask>` verbatim**. If answers come back, redispatch the writer with each answer appended to the prompt between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers` and go back to step 6. Do not invent answers and do not paraphrase the questions.
   - **An `outcome` of `blocker`, or the third consecutive return that fails the check** (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`) → `<escalate>`, quoting `` `user-review-fix-plan-writer.blocker` `` or naming the check that failed.

7. **Business-parity-review gate (plan-review mode).** **Skip this gate unless `phases.parity` is `true` in `devscene.config.json`.** A skipped gate dispatches nothing, writes no round file and is not among the round's due gates: the join counts it as passed, and `## Convergence` reports no verdict for it.

   Once the writer has returned an `outcome` of `returned`, review the *drafted* fix plan for business-logic parity problems **before** the hand-off — catching a parity deviation in the planned fixes before the plan is acted on. Steps 7 and 8 are review round `fix_round`'s set, and the join decides what follows. Do NOT pause between rounds — the plan is handed off only once a round closes with no `FAIL` (or the cap trips).

   **The round's set — due gates, join, held binding.** The **due gates** are step 7 unless `phases.parity` is `false`, and step 8 always — step 7's own skip rule, read once before the set goes out. Once step 6 has cleared, dispatch the due gates **together, in one message**, so they run concurrently. Record each return as it is read, in any order. **The round-file check:** on a gate's `outcome` of `PASS` or `FAIL`, before recording it, run `bash <scripts_dir>/flow-walker.sh check-round-file --findings <findings_file>` from the checkout root as one literal command, `<findings_file>` replaced by its plain value. Exit 0 records the outcome. Exit 3 is a return that fails the check under `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`: record nothing and dispatch that gate again, and on the third consecutive failure take the held binding, naming the printed line. Every other non-zero exit, or a missing script, is a held binding at once, naming the printed line, with no reviewer re-dispatch: exit 1 is a usage refusal or a walker too old to have the subcommand, and no reviewer can fix either. A gate's `outcome` of `blocker`, or its third consecutive return that fails the check (`${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## A return that fails the check`), is a **held binding**: record it — `` `business-parity-reviewer.blocker` `` / `` `architecture-reviewer.blocker` ``, or the check that failed — and act on none until the join. The **join** is the round close at the end of step 8, reached once every due gate has recorded an `outcome` of `PASS` or `FAIL`, or a held binding, and every skip or exclusion is noted. At the join a held binding is `<escalate>`d once, naming every gate that returned one, instead of closing the round; the round files of the recorded `PASS` and `FAIL` outcomes stand.

   Dispatch `business-parity-reviewer` in **plan-review mode**, pointing it at the **fix-plan index + per-finding folder** as the "plan" to review. The arg set is the same plan-review-mode shape the architecture gate uses (`story_path` / `task_files_dir` / `prompt_path` / `findings_folder` / `iteration` / `review_mode` / `revision_note`), with the parity findings folder — the **fix-plan index plays the role of the "story index"** and the **per-finding folder plays the role of `task_files_dir`**:

   ```
   story_path: <fix_plan_path>
   task_files_dir: <fix_finding_dir>
   prompt_path: <user_review_path>
   findings_folder: <state_dir>/business_parity_user_review_reviews/<branch>/user_review_<N>/
   iteration: <fix_round>
   review_mode: <review_mode>
   revision_note: <revision_note>
   ```

   Here `<fix_plan_path>` is the fix-plan index (from step 3), `<fix_finding_dir>` is its per-finding folder (the mirrored folder from step 3), `<user_review_path>` is the active user-review file the writer consumed (from step 2), and `<N>`, `<review_mode>` and `<revision_note>` are as steps 3 and 5 state. The reviewer writes its round file per `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`, creating `<state_dir>/business_parity_user_review_reviews/<branch>/user_review_<N>/` itself with its first round file — do NOT `mkdir -p` it — and reviews a `converging` round per that file's `## Converging mode`.

   Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states: on an `outcome` of `PASS` or `FAIL`, `<findings_file>` is `` `business-parity-reviewer.findings_file` ``: apply **The round-file check** in **The round's set** above, and on its exit 0 record the `outcome` and `<findings_file>`; the round closes at the join.

8. **Architecture-review gate (plan-review mode).** Once the writer has returned an `outcome` of `returned`, review the *drafted* fix plan for architecture problems **before** the hand-off. Do NOT pause between rounds — the plan is handed off only once a round closes with no `FAIL` (or the cap trips).

   Dispatch `architecture-reviewer` in **plan-review mode**, pointing it at the **fix-plan index + per-finding folder** as the "plan" to review. The arg set is the same plan-review-mode shape the planning flow uses for insertion point 1 (`story_path` / `task_files_dir` / `prompt_path` / `findings_folder` / `iteration` / `review_mode` / `revision_note`), with the fix-plan artifacts substituted — the **fix-plan index plays the role of the "story index"** and the **per-finding folder plays the role of `task_files_dir`**, so the reviewer's plan-review reading of "story `## Context` + per-task files" maps cleanly onto "fix-plan `## Context` + per-finding files":

   ```
   story_path: <fix_plan_path>
   task_files_dir: <fix_finding_dir>
   prompt_path: <user_review_path>
   findings_folder: <state_dir>/architecture_user_review_reviews/<branch>/user_review_<N>/
   iteration: <fix_round>
   review_mode: <review_mode>
   revision_note: <revision_note>
   ```

   Here `<fix_plan_path>` is the fix-plan index (from step 3), `<fix_finding_dir>` is its per-finding folder (the mirrored folder from step 3), `<user_review_path>` is the active user-review file the writer consumed (from step 2), and `<N>`, `<review_mode>` and `<revision_note>` are as steps 3 and 5 state. The reviewer writes its round file per `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The round file`, creating `<state_dir>/architecture_user_review_reviews/<branch>/user_review_<N>/` itself with its first round file — do NOT `mkdir -p` it — and reviews a `converging` round per that file's `## Converging mode`.

   Parse the return — read it as `${CLAUDE_PLUGIN_ROOT}/instructions/agent_return_contract.md` → `## Reading a return` states: on an `outcome` of `PASS` or `FAIL`, `<findings_file>` is `` `architecture-reviewer.findings_file` ``: apply **The round-file check** in step 7's **The round's set**, and on its exit 0 record the `outcome` and `<findings_file>` — and go to the join.

   **Round close** — at the join, once per round:

   - **No gate recorded `FAIL` this round** → go to `## Convergence`.
   - **Otherwise** set `fix_round += 1`. When `fix_round − cap_base` has reached 5, `<escalate>` with every findings file of the round plus a one-paragraph summary ("5 review rounds on the fix plan did not converge") **naming every gate that failed the round**, and **naming the fix-plan index's `## Rejected findings` section and its open entries when the index carries any**. Otherwise re-dispatch the `user-review-fix-plan-writer` in **revision mode** (same agent and revision mode as step 11, with this findings prompt rather than step 11's feedback prompt):

     ```
     Revise the fix plan at <fix_plan_path> per review findings: <findings_files>.
     Revision note: <revision_note>
     ```

     `<findings_files>` is every `<findings_file>` the round's gates recorded, `PASS` and `FAIL` alike, listed in gate order — business parity, then architecture, a listing order and never the order the gates ran — joined by `, `; `<revision_note>` is step 5's path at the incremented `fix_round`. The writer revises per `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The writer's revision`.

     Then go back to **step 6** — read the revised plan's return as step 6 states, then (on an `outcome` of `returned`) run the next round's set (steps 7 and 8).

**Steps 9–10 are `<terminal_handoff>` — see the fork you were dispatched via.** They are where the writer's contract summary is delivered and where the flow acts on the response; `## Convergence` below states the facts they carry. Their numbers are not reused for anything else.

11. **When revision feedback arrives for an existing fix plan** — from `<terminal_handoff>`'s rejection-with-feedback branch, or from a fork's own resumability rule — **dispatch the writer in revision mode**:

    ```
    Revise the fix plan at <fix_plan_path> per user feedback: <feedback>.
    Revision note: <revision_note>
    ```

    `<feedback>` travels between the markers of `${CLAUDE_PLUGIN_ROOT}/instructions/untrusted_input.md` → `## The markers`, its marked blocks following the `Revision note:` line, `<source>` being `live answer` for feedback typed in the session, or each appended file's repo-relative path when a fork's resumability rule enters here.

    Before dispatching, set `fix_round += 1` and then `cap_base = fix_round`; `<revision_note>` is step 5's path at that `fix_round`. Where this session has not set `fix_round` — step 4's **extend** outcome, or a fork's resumability rule that enters here — first set it to the highest `review_<k>.md` index in the two `user_review_<N>/` gate folders, read with an `ls` (names only, never contents), or `-1` when neither holds one.

    Then go back to step 6 — read the revised plan's return as step 6 states, then re-run its due gates on it as one round's set — steps 7 and 8 together — and the join before it is re-presented.

    This step is mode-free and stays here: only its **trigger** differs by mode, and each fork names its own entry into it.

---

## Convergence

The flow has converged when **both** gates PASS — business-parity (step 7) and architecture (step 8) — on the same round. A gate `phases.parity` excluded counts as passed for this condition, so when `phases.parity` is `false` convergence is the architecture gate's PASS alone.

**Write the dispatch-additions record.** If this loop owes a block under `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The entry format`, run that file's record step **once here, before the hand-off**. Best-effort, never a gate: log a failure and hand off unchanged.

At that point hand off via `<terminal_handoff>`. Carry these facts into the hand-off — they are what it reports. Every value comes from the writer's own return: **do not paste the fix plan's content**, and do not open the fix-plan files to produce them.

- `` `user-review-fix-plan-writer.fix_plan_file` `` — the fix-plan **index** path (`<fix_plan_path>`).
- `` `user-review-fix-plan-writer.fix_plan_dir` `` — the **per-finding folder** path (`<fix_finding_dir>`).
- The four counts: `` `user-review-fix-plan-writer.valid_must_fix` ``, `` `user-review-fix-plan-writer.valid_should_fix` ``, `` `user-review-fix-plan-writer.valid_nice_to_have` ``, `` `user-review-fix-plan-writer.invalid` ``.
- The mandatory `📌 Dispatch additions: …` disclosure line, in the exact form `${CLAUDE_PLUGIN_ROOT}/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` gives it, its `none` form included. `<N>` is your own count of the blocks you wrote at the record step above.

---

## Context discipline

- Do NOT read the fix-plan index or any per-finding file to verify quality — the writer's contract output is the source of truth.
- Do NOT read that user-review file yourself either — the writer reads it; you only pass the path.
- Do NOT read the business-parity-review round files under `<state_dir>/business_parity_user_review_reviews/<branch>/user_review_<N>/` to verify quality — pass their paths, never their contents, to the writer's revision dispatch; the reviewer's PASS/FAIL contract is the source of truth.
- Do NOT read the architecture-review round files under `<state_dir>/architecture_user_review_reviews/<branch>/user_review_<N>/` to verify quality — pass their paths, never their contents, to the writer's revision dispatch; the reviewer's PASS/FAIL contract is the source of truth.
- Do NOT read the revision notes under `<state_dir>/plan_revisions/<branch>/` — the writer writes them and the reviewers read them; you only pass the path.
- Do NOT edit the fix-plan index or any per-finding file directly. When revision feedback arrives, redispatch the writer in revision mode (step 11).
- Do NOT decide for yourself what happens after `## Convergence`, and do NOT auto-proceed into it. That section states the facts the hand-off carries; `<terminal_handoff>` states what the flow does with them, including any command that is invoked out-of-band in a fresh session rather than by you.
- Do NOT run a section that uses a binding your fork has not bound: halt and report. An unresolved path placeholder is different: go and read `## Flow` steps 1–3.