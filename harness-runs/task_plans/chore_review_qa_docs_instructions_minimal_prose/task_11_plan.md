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
| Step 2, `discarded:` goes back to step 1 | A session that parks although the flagged answer is already gone. |

**Where the cut facts live.** That the screen is no boundary: the root `README.md` → `## Scope and limits` and `plugin/docs/AUTONOMOUS_FLOW.md` (**Containment.**). What is screened for each engine: the header of `cli/templates/scripts/prompt-injection-screen.sh`, under **PLAN**. Where each engine runs it: the three start commands. The run driver's own screen: `devscene-flow-host/README.md` (**The run driver.**) and `docs/flow-graph-walker.md`, at **Changed 2026-12-03 (`feat_setup_screen`).** What is not screened, why the supervised flows do not run it, why the user-review engine runs it before its clean-tree check, and why the docs engine parks: `docs/instruction-files.md` section 8.

**Verification:**

- `git grep -n -F -e 'rubber stamp' -e 'Why it runs ahead of step 5' -e 'an adaptive attacker can pass an LLM screen' -- plugin` prints nothing.
- `git grep -n -F 'prompt_injection_screen.md' -- plugin/commands/branch-start-user-review-fix-autonomous.md` still finds the pointer.
- The `<MAIN_REPO>` row, steps 1 and 2 and everything from step 3 on are unchanged in `git diff HEAD`.
- Every outcome the old step 0 named still halts: compare the old list with the new one, item by item.
- Each of the three start commands names the step at which it runs the screen. Where one does not, stop and return a `blocker`.
