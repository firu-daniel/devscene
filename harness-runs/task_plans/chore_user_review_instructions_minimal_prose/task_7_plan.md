### Task 7 — Bring the supervised fix-plan fork and the semi-autonomous fixes fork to the bar

**Goal:** These two short forks explain how they differ from other modes and repeat rules their core states. Leave the binding values and the hand-off.

**Depends on:** Tasks 2 and 4, which edited the disclosure clause and the `<repo_root>` binding rows; Task 5, after which the fix-plan core declares no `<app_root>`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; in the semi-autonomous fork, the `<gate_launcher>` and `<commit_call>` rows; the `<MAIN_REPO>` row; the text of `<next_step_note>`; every slash-command name.

### Targets

- `plugin/instructions/user_review_fix_plan_writing_instructions.md` (**WS**)
- `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` (**FSA**)
- For copies of two clauses WS loses: `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` (**PS**) and `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` (**OSA**)

**Work:**

- [ ] **WS, opening and tables.** Keep the first paragraph. Replace the second with ``Keep no dispatch counter and check no `STOP` file, around the gates included.`` Cut the `<app_dir>` row and the `<app_root>` binding row. In the `<repo_root>` binding row, keep only ``The checkout root, resolved as `## Resolved values` above states.``
- [ ] **WS, other bindings.** `<escalate>`: keep the value and the parenthesis on what to name at the cap and for a missing review file. `<ask>`: keep the value, and end it at `the flow resumes in this same session.` End the `<ask>` row of PS and of OSA at the same words. `<existing_artifact_decision>`: ``Ask the user to pick **extend** / **rewrite** / **stop**. Their answer is the outcome of the same name in the core's `## Flow` step 4.`` That step already says where each outcome goes.
- [ ] **WS, `### <terminal_handoff>`.**
  - Lead: ``**Entered from `## Convergence`:**`` followed by steps 9 and 10; cut the clause on the numbers they have always had.
  - Step 9: keep what to present, the disclosure line, the request for approval and `Do not paste the fix plan content back`. Keep naming the gate folders that exist, and `lessons.md` when `git status --short` reports it modified, as uncommitted files to include in the commit. Cut the reasons: what a commit would lose, when a folder can be absent, what would be swept into the first fix commit. In PS → ``### `<terminal_handoff>` — Present to user`` item 3, cut the matching reason, from `: no flow step on this path stages them` to `at PR time`.
  - Step 10: cut the sentence saying the file is already on disk.
  - Rejection: ``**On rejection-with-feedback:** carry the user's feedback as `<feedback>` into the core's **step 11**, then present the plan again here once both gates have passed it.``
- [ ] **FSA.** Put the missing blank line before the first `---`, which today turns the opening sentence into a heading. In the paragraph above the binding table, cut the sentence opening `That declared set covers`. In the `<repo_root>` binding row, keep only ``The checkout root, resolved as `## Resolved values` above states.`` In the closing section, cut the sentence on path placeholders, which the lead-in states.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Lead-ins and token rows | An orchestrator that cannot tell where a `<…>` name resolves. |
| `<repo_root>` token row: bare command, no nesting, not across calls | A session that reads a shell variable the next call does not have. |
| FSA `<MAIN_REPO>` and `<scripts_dir>` rows | An orchestrator that commits through the wrong checkout's wrapper. |
| `One row per binding declared in …` | An orchestrator that meets a binding in the core and does not know this table holds it. |
| WS `<existing_artifact_decision>`: the question | A supervised orchestrator that finds a fix plan on disk and picks an outcome itself, or stops because the core gives no default. |
| WS `<existing_artifact_decision>`: the answer is the outcome of the same name | The same orchestrator, which has the user's word and does not know that the core's step 4 says what to do with it. |
| FSA `<app_dir>` and `<app_root>` rows | An orchestrator at E.0 that serves the wrong folder, or runs a command from it. |
| FSA `<per_unit_review>` | An orchestrator that skips the per-unit reviewer. |
| FSA `<commit_call>`: no `--push` | An orchestrator that pushes a branch the user has not reviewed. |
| `<next_step_note>` | The user, who reads it as the session's closing line; the orchestrator prints it as written. |
| `## What this fork does NOT redefine` | An orchestrator that finds no rule here for a step and improvises one. |

**Where the cut facts live.** That the fix-plan family binds no `<app_root>`, and why the lessons ledger is committed on its own: `docs/instruction-files.md` section 7. That a core's table covers the sections it cites: the same document, section 2. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'which is what distinguishes' -e 'loses them at PR time' -- plugin` prints nothing.
- WS binds every binding the fix-plan core declares, and no other; FSA binds every binding the fixes core declares.
- A search of WS for `<app_root>` and `<app_dir>` prints nothing.
- A supervised session can still tell what to do on approval, on rejection, on **stop**, on a question, on a missing review file and at the cap.

**Deviations from plan:**

- The `<repo_root>` binding row of `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` was a copy of the FSA row, so it took the same edit: `The supervised checkout root` is now `The checkout root`.
- The copy of `That declared set covers` in `plugin/instructions/user_review_fixes_instructions_autonomous.md` was left in place: Task 13 cuts it.
