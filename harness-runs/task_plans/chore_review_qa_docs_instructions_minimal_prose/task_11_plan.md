### Task 11 — Bring the screen's opening and steps 0 to 2 to the bar

**Goal:** The session that runs the screen needs its steps. Cut the account of what the screen is, where it runs and what else runs it.

**Depends on:** Task 1, which put the maintainer notes cut here into `docs/instruction-files.md` section 8. Task 12 owns step 3 and everything after it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: an unattended session that its start command sent here with an engine name. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading; the step numbers 0 to 6, which code and commands cite; the line `Raised by: prompt-injection-reviewer (prompt-injection screen)`, which a script, two flows and the run driver match; the output words `plan:`, `parked:`, `discarded:`, `verdict: SAFE …`, `unsafe`, `screen` and `safe`; the last sentence of the `<MAIN_REPO>` row, which a committed test pins as wire text.

### Targets

- `plugin/instructions/prompt_injection_screen.md`, from the top to the end of step 2
- `plugin/commands/branch-start-user-review-fix-autonomous.md`, one sentence

**Work:**

- [ ] **The opening paragraph.** Replace it with ``A `SAFE` verdict permits nothing that the permission profile or a guard withholds.``
- [ ] **`## Where and when it runs`.** Keep the heading. Replace the whole section with ``Run the screen at **every** launch, a resume included, at the point your engine command names, before anything reads a screened file. The script's `plan` lists the files.`` This cuts the three engine bullets, what is and is not screened, the paragraph on the run driver and the one on the supervised flows.
- [ ] **The start command.** In `branch-start-user-review-fix-autonomous.md`, in the paragraph on the screen between steps 4 and 5, cut the sentence opening `Why it runs ahead of step 5`. It points at text this task removes. Keep the rest, so that the command still cites the module.
- [ ] **Step 0, the trigger.** Keep the first sentence whole: every undocumented outcome halts, with the documented last line of each verb, the refused call, the missing script and any other exit. Keep that output without a final `plan:` line is never a pass, and that a refused or failed `git status` or wrapper call of step 4 halts too.
- [ ] **Step 0, the route.**
  - ``**The route is the same in every engine**, the docs engine included.`` Headless: write the halt as the next `question_<n>.md`, by the cited index rule; open it with the `Raised by:` line and put no `Screened file:` line in it; print the `PARKED:` line of step 6; end. Manual: report and end. Cut the reason about the docs engine.
  - What the question holds: one `## Q1` naming the call that failed, what came back, and the likeliest fix, with both fixes as they are. Cut the last sentence, on what the `Raised by:` line does to the answer.
  - Steps 1 and 2: change nothing.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| ``A `SAFE` verdict permits nothing …`` | A session that takes a `SAFE` file as leave to run what the file asks for. |
| `<state_dir>` row | A session that meets a missing or wrong `stateDir`. |
| `<scripts_dir>` row, the default | A session in a repository that sets no `scriptsDir`. |
| `<repo_root>` row, the bare command | A session that nests it in the script call. |
| `<MAIN_REPO>` row: `This file never resolves it again` | A session that resolves it a second time and gets its own run copy. |
| — the literal path | A session whose call carries a `$` and is refused. |
| The line on how each script call is spelled, alone and with no `$` | A session whose call is compounded and refused. |
| Step 0, each listed outcome | A session that reads a refused call, or output that was cut off, as nothing to screen. |
| No `Screened file:` line in a halt | A session whose halt the next `plan` reads as a recorded unsafe file. |
| Step 1, exit 0 or 1 with a final `plan:` line goes on | A session that reads exit 1 as a failed call and halts, where it only means that a file is flagged. |
| — exit 2 halts, with the script's stderr line | A session that goes on with nothing screened, or halts without saying what failed. |
| Step 2, `park` with no agent dispatched | A session that sends a file the script has already flagged to the screening agent, whose `SAFE` would let it through. |
| — any `parked:` line goes to step 6 | A session that parks one file and goes on to screen the others. |
| Step 2, `discarded:` goes back to step 1 | A session that parks although the flagged answer is already gone. |

**Where the cut facts live.**

- That the screen is no boundary: the root `README.md` → `## Scope and limits`: *"An adaptive attacker can get past it."* `plugin/docs/AUTONOMOUS_FLOW.md`, **Containment.**: *"is a tripwire, not a boundary: the containment is the sandbox, the permission profile, the guards and the protected-branch refusals, and the screen relaxes none of them"*.
- What is screened for each engine: the header of `cli/templates/scripts/prompt-injection-screen.sh`, under **PLAN**: for `task`, *"task_prompts/<branch>_task_prompt.md, then the answers"*; for `user_review`, *"the task prompt if present, user_reviews/<branch>_review.md"* with the later rounds and the answers; for `docs`, *"docs_catalog/<branch>_docs.md only"*.
- Where each engine runs it: the three start commands. `branch-start-plan-autonomous.md` step 4: *"Then run the prompt-injection screen"*. The user-review and docs commands: *"**Prompt-injection screen — after step 4 and before step 5.**"*
- The run driver's own screen: `devscene-flow-host/README.md`, **The run driver.**: *"It then enters the prompt-injection screen (`plugin/instructions/prompt_injection_screen.md`), a fixed cycle"*. `docs/flow-graph-walker.md`: *"The task engine's prompt-injection screen joins `task_setup`, after `check_task_prompt`"*.
- `docs/instruction-files.md` section 8, which Task 1 wrote, states the rest: *"the screen does not read repository content, anything the run writes, the lessons ledger or mention comments"*; the supervised flows do not run it, *"because an `UNSAFE` park sends a person there, and a person approves each step"*; the user-review engine runs it before its check for a clean tree, *"so that an edit to a committed screened file is screened and committed"*; a halt parks in the docs engine too, *"because that engine's own missing-input route only logs"*.

**Verification:**

- `git grep -n -F -e 'rubber stamp' -e 'Why it runs ahead of step 5' -e 'an adaptive attacker can pass an LLM screen' -- plugin` prints nothing.
- `git grep -n -F 'prompt_injection_screen.md' -- plugin/commands/branch-start-user-review-fix-autonomous.md` still finds the pointer.
- The `<MAIN_REPO>` row, steps 1 and 2 and everything from step 3 on are unchanged in `git diff HEAD`.
- Every outcome the old step 0 named still halts: compare the old list with the new one, item by item.
- Each of the three start commands names the step at which it runs the screen. Where one does not, stop and return a `blocker`.
