### Task 9 — Bring `task_plan_writing_instructions_core.md` to the bar

**Goal:** Cut what describes the run driver, argues for a number, or says twice what the walker section already decides. The reader is an orchestrator session running the planning loop.

**Depends on:** Task 2, which stopped a test reading two phrases cut here, and Task 5, which edited this file's shared blocks. Leave what Task 5 left.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:**

- Every heading, and the number of fenced blocks under each `###` heading of `## Loop` and `## UI-test-plan write loop`. The run driver cuts its prompts from them.
- Every fenced block; in the `2. **Paths.**` step, the label, the `Artifact` names and the backticked paths, which `devscene-flow-host/tests/core_agreement.py` and the autonomous orchestration fork's Override I read, and nothing else in that table; `MAX_TOTAL_DISPATCHES = 40`; the halt report with `5-revision caps`.
- The labels **Continuing a saved walk.** and **A set.**, the two citations of `untrusted_input.md` → `## The markers`, and every `` `<agent>.<field>` `` name.

### Targets

- `plugin/instructions/task_plan_writing_instructions_core.md`
- Copies, under `plugin/instructions/`, each for the named block alone:
  - **OC** `plan_orchestration_instructions_core.md` and **FC** `user_review_fixes_instructions_core.md`: the STOP and cap entries and the binding bullet
  - **WC** `user_review_fix_plan_writing_instructions_core.md`: the binding bullet, the one-at-a-time clause and the disclosure tail
  - `task_plan_writing_instructions_semi_autonomous.md` and `user_review_fix_plan_writing_instructions.md`: the disclosure tail

**Work:**

- [ ] **Opening and Setup.**
  - Cut the paragraph opening `On the opt-in script-driven planning path no session reads this file`.
  - Replace the `Context discipline applies just like in implementation` paragraph with `Do not read findings files, and do not echo agent output back verbatim. Pass paths between agents and summarize at the end.`
  - In the paragraph after the binding table, keep only that `<branch>` and `<prompt_path>` resolve from `## Setup` below, and that an unresolved one means you have not read it and is no stop condition. That paragraph holds the last use of two tokens of `## Resolved values`. Search the file for each, then delete the `<layer_names>` row, and reduce the `<parity_vocabulary>` / `<reference_impl>` row to `<parity_vocabulary>` and `parity.referenceName` alone, keeping that it is read only when `phases.parity` is `true`.
  - Setup step 2: cut `Every path this flow reads or writes:`. In the table, cut every parenthesis after a path (what a folder holds, what the writer writes there, and `reached only when …`), except the task-prompt row's, which becomes `(if it is missing, halt and report via `<escalate>`)`.
  - Setup step 4: replace the `MAX_TOTAL_DISPATCHES` bullet with ``- `MAX_TOTAL_DISPATCHES = 40` — a backstop behind both loops' own caps. If you hit it, halt.``
- [ ] **`## The walker`.**
  - Cut `because acting again would repeat the escalation or the hand-off`, `, which tests existence without reading content, so the path-only rule in `## What you must NOT do` still holds`, and ` — or `bash`'s own line where the script is absent, an adoption that has not re-run `init` since the walker shipped`, replacing the last with ``, or `bash`'s own line where the script is absent``.
  - In the fork paragraph, keep that a fork may add conditions and that its durable record wins; cut the clause on why.
- [ ] **`## Safety contract` and `## Loop`.**
  - Cut the paragraph opening `A gate the walker skips never reaches this contract`.
  - In **A set.**, cut `; a run that sends them one at a time produces the same round`. In WC → `## Flow` step 7, cut its form, `; a run that dispatches them one after another produces the same round`.
  - `## Loop`, first paragraph: keep that routing, the counter and the cap are the walker's; that a plan gate's `iteration:` is the round number the walker prints and not the heartbeat's `iter`; and that every plan gate writes its round file on `PASS` and `FAIL`. Cut the rest, `ui_review`'s exception included: its own step states it.
  - Steps 2 and 3: cut the opening sentence of each (`This gate reviews the plan …`). Keep the dispatch line, the block, the parenthesis and the closing line.
- [ ] **`## UI-test-plan write loop` and `## Convergence`.**
  - Replace the loop's first paragraph with ``The walker routes this loop as it routes `## Loop`, with its own revision counter. Apply the safety contract before every dispatch.``
  - **A seeded `P2`**: keep that no plan is written, neither agent is owed, `P2` is never flipped, and the report never uses the `no_ui` wording or a writer's `reason`. Cut the sentence on how such a ledger comes about and the one ranking it among the four end states.
  - Step 2: cut everything from `it validates the split index` to `byte-identical.`, leaving `Dispatch the `ui-tests-plan-reviewer` once per iteration.` and the sentence on its `iteration:`.
  - `## Convergence`: the UI-test bullet states all four variants. Cut from the `ui_test …` report bullet the list of what each key selects, keeping that each key selects exactly one variant of the bullet below. In the disclosure bullet, cut `, so producing it opens no file and leaves the path-only discipline above intact`. Cut the same tail, worded `producing it opens no file` or `so producing it opens no fix-plan file …`, in WC and the two forks under **Targets**; keep that `<N>` is the orchestrator's own count.
- [ ] **`## Stop conditions` and `## What you must NOT do`, in this core, OC and FC; the binding bullet in WC's `## Context discipline` too.**
  - STOP entry, the same in all three: ``**STOP file present** at `<state_dir>/STOP` — halt as `## Safety contract` step 1 words it, never through `<escalate>`.`` Cap entry: ``**`total_dispatches > MAX_TOTAL_DISPATCHES`** — halt as `## Safety contract` step 2 words it, never through `<escalate>`.`` OC takes the same cap entry. FC's cap is an escalation, so its entry ends `halt as `## Safety contract` step 2 words it, through `<escalate>`.`
  - Binding bullet, the same in all four: ``Do NOT run a section that uses a binding your fork has not bound: halt and report. An unresolved path placeholder is different: go and read your entry core's `## Setup`.`` WC has no `## Setup`, so there it ends ``go and read `## Flow` steps 1–3.`` In OC alone, insert before the last sentence: ``A binding of a section your flow never runs is no stop condition.``
  - In this core only, cut the bullet opening `Do NOT choose the next step from anything but the walker's output`, which `## The walker` states in its first paragraph.

**Not copies, so left alone:** each core's paragraph after its binding table names its own placeholders, and each core's `MAX_TOTAL_DISPATCHES` bullet its own number; Task 13 edits the other two bullets.

**Kept, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The `2. **Paths.**` table's names and paths | An orchestrator filling a dispatch block or checking a saved walk's files, which would guess a folder. |
| The task-prompt row's parenthesis | An orchestrator started on a branch with no prompt, which would dispatch a writer with nothing to read. |
| The STOP and cap entries | An orchestrator reading only this list, which would park the operator's stop as a blocker. |
| The binding bullet | An orchestrator that guesses an unbound value, or halts because it has not read the paths yet. |

**Verification:**

- `git grep -n -F -e 'because a STOP file is a user-initiated stop' -e "Do NOT execute this file without a fork's binding table" -e 'produces the same round' -e 'producing it opens no' -- plugin` prints nothing.
- Every token declared in `task_plan_writing_instructions_core.md` → `## Resolved values` appears in that file outside its own row. Search for each one.
- Every literal listed above is still present, and `git diff HEAD` changes no line inside a fence.
- The four UI-test end states are each still reported in their own words: passed, `no_ui`, phase off, seeded.
- The file still says what to do on each walker action, on a refused round file, on a non-zero exit, on a dispatch that did not return, and when a saved walk is unusable.

**Deviations from plan:**

- **Assumption:** the bold label of the seeded-`P2` paragraph, `A seeded `P2` is a third terminal state.`, became `A seeded `P2`.`: it ranked the state as the cut sentence did, and nothing under `plugin`, `cli`, `devscene-flow-host` or `docs` quotes it. Reversible wording.
