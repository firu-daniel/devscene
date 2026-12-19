### Task 6 — Bring the supervised QA file's opening and plan step to the bar

**Goal:** The file opens on a comparison with the automatic QA phase that repeats what its own steps say. Leave what this session does, what it never does, and which parts of Phase E it uses.

Task 7 owns `### 2.` to `### 5.` of the same file. Change nothing there.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the numbers of step 1's items, because `ui-tests-plan-writer.md` cites step 3; the two fenced prompts; the one citation of `untrusted_input.md` → `## The markers`; a citation of `agent_return_contract.md`.

### Targets

- `plugin/instructions/qa_test_instructions.md`, from the top to the end of `### 1. Ensure a UI-test plan exists`
- `plugin/instructions/task_plan_writing_instructions_core.md`, one parenthesis in **No-UI short-circuit.**
- `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/user_review_fixes_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, the `<scripts_dir>` row only

**Work:**

- [ ] **The token table.**
  - `<scripts_dir>`: `` `scriptsDir` — the directory the generated wrapper scripts live in.`` The three other files carry the same tail in their `<scripts_dir>` row, on the configured strings that normally point into the directory. Cut it there too: the two cores' rows get this same text, and the row of `user_review_fixes_instructions_autonomous.md` ends after `the directory the wrapper scripts live in.`
  - `<qa_creds_path>`: keep what it is and that this flow never reads it. Cut the rest.
  - Change no other row.
- [ ] **The opening paragraphs.** Replace the paragraph opening `This is the **supervised** QA flow` and the one after it with ``**Present the findings to the user and stop.** You drive the agents. Never edit app code, never edit the UI-test plan, never fix a finding, and never commit.``
- [ ] **The list of reused conventions.** Keep it as four short bullets, each with its pointer into `plan_orchestration_instructions_core.md`:
  - the dev server is started, checked and stopped by you, as `### E.0 Start the dev server` states; the qa-tester only uses it;
  - dispatch `qa-tester` once per test case, as `### E.1` states, but **never** make E.1's `--unit ui_test_pass` call or change a `**Test N**` checkbox: report the pass to the user;
  - fold the returns into one round result, as `### E.2` states, without its commit;
  - resolve `<qa_review_findings_dir>` in step 3, and go through the placeholder every time, never a literal path.
  Cut the reasons, the file names inside the folder, which step 3 and step 4 give, and how Phase E counts its rounds.
- [ ] **Step 1, items 1 to 3.** In item 2 cut the parenthesis. In item 3, keep: the writer runs only when the index is missing; an existing plan is refreshed only when the user asks; where each of the four placeholders comes from, with the command that finds the latest fix plan and the rule that the unsuffixed file is round 1; that the prompt is sent as quoted. Replace the closing parenthesis with ``Where no fix plan exists, tell the user the plan is current and dispatch nothing.``
- [ ] **Step 1, item 4.** Keep the approval before testing and the four outcomes. In `returned`, keep that the plan's body is not pasted, without the reason. In `no_ui`, keep the reason field, stopping, and starting no server and no tester; cut the parenthesis and `there is no plan to run`. Cut the same parenthesis, `(the writer wrote no plan because the branch renders no interactively-testable UI)`, in `task_plan_writing_instructions_core.md` → **No-UI short-circuit.** Change nothing else there.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| `Skip this flow unless …` | A session with QA off that writes a plan and starts a server. |
| Lead-in and `<repo_root>` row | A session that looks for the root in the configuration, or nests the command in another one. |
| `<state_dir>` row | A session that meets a missing or wrong `stateDir`. |
| `<dev_server_cmd>` row: run as written, add only the port | A session that rebuilds the command and starts the server without the wrapper's checks. |
| — the fallback for a refused call, and reporting it | A session whose configured string is refused, and which stops or invents a command. |
| `<qa_port_seed>` row | A session with no seed configured. |
| The two prompts | The writer, whose own definition reads those fields. |
| `questions`: each item word for word, and the answer between the markers | A session that answers for the user, or puts the answer in the prompt as an instruction. |
| The third failing return beside `blocker` | A session whose writer never returns a valid object. |

**Where the cut facts live.**

- How the automatic phase differs: `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase E — QA testing`: *"loop the fixes back through the normal implementer and reviewer agents and the commit step until QA passes"*. `plugin/commands/branch-qa-test.md`, the heading opening `## Context`: *"This is the opt-in, supervised counterpart to the automatic QA phase (Phase E)"* and *"It does NOT auto-fix and does NOT auto-commit."*
- What the round folder holds: the same core → `#### Notes on the QA-review paths`: *"an index `qa_review_<iteration>_t<T>.md` for each test that passed or failed, and detail files `finding_t<T>_<N>.md` for each failing one"*.
- That the writer and the tester need the story index: `branch-qa-test.md` step 3: *"the UI-test plan writer and the qa-tester need it for context"*.
- That `no_ui` means a branch with no UI to test: the sentence that stays after the cut says *"there is nothing to QA on this branch"*, and in the planning core *"there is no plan to review"*.
- Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'opt-in, hands-on counterpart' -e 'keep it in lockstep' -e 'do not invent parallel ones' -e 'normally point' -e 'because the branch renders no interactively-testable UI' -- plugin/instructions` prints nothing.
- `git diff HEAD` changes one row in each of the two cores of the orchestration and user-review fixes and in the autonomous fork, and one parenthesis in the planning core.
- Both fenced prompts are unchanged in `git diff HEAD`, and so is everything from `### 2.` on.
- A session that reads only this part still knows that it never ticks a test, never commits, and never fixes.
- Every token with a row is used somewhere in the file.
