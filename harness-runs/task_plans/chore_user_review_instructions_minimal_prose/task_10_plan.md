### Task 10 — Bring the fixes core's opening, tables and setup to the bar

**Goal:** The binding table of `user_review_fixes_instructions_core.md` lists every site in two other files that uses each binding, and three paragraphs explain the table. An orchestrator meets each binding where it is used. Leave it the meanings, the paths and the safety steps.

**Depends on:** Task 2, which edited **OC** below and, in this file, the opening, three table rows, **Phase-gated rows.**, `## Phase boundaries` and Phase D's record step. Leave those as they are. Task 11 owns Phases QA and G; Task 12 owns everything from Phase D on.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. A sentence stays only if that agent would do something different without it. If a search finds another plugin copy of a sentence you cut, give it the same edit and record it under **Deviations from plan:**.

**Literals that stay byte-identical:** every heading; the placeholder names and backticked paths in Setup step 2's table; both `Halted …` report lines; `MAX_TOTAL_DISPATCHES = 450`; the counter commands; the heartbeat form and examples.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`
- For the QA-helper sentence: `plugin/instructions/plan_orchestration_instructions_core.md` (**OC**) and `plugin/instructions/qa_test_instructions.md`
- For the list of what the fix-plan index holds: `plugin/instructions/unit_loop_core.md` and `plugin/commands/branch-implement-user-review-semi-autonomous.md`

**Work:**

- [ ] **Opening.** In the last **Context discipline.** bullet, keep ``Never read the upstream user-review file, the task prompt, the story plan, or any code-review file: the fix plan is self-contained.`` In the blockquote, keep the first sentence and make the second ``The bindings in effect inside the sections this file cites from other files are your fork's too.``
- [ ] **`<scripts_dir>` row.** Cut the sentence opening `The QA helper scripts` from this file, from OC and from `qa_test_instructions.md`, keeping the row's first sentence in each. Each flow says where the helpers are at the point of use: OC's Phase E, which this file runs, and step 2 of `qa_test_instructions.md`.
- [ ] **Binding table.**
  - Cut the paragraph opening ``The `Used at` column names``, the paragraph opening `**`<planning_command>` is deliberately NOT`, and the paragraph opening `Every **other** `<…>` name`.
  - In the `Used at` cells, name this file's own sections and, for cited files, only the file and section: `unit_loop_core.md`, `## Phase E — QA testing`, `## Phase G — Run gates`. Cut the parentheses that list what happens there.
  - In the meaning cells, keep the first sentence. For `<escalate>` also keep ``Never used for a `<state_dir>/STOP` halt.`` For `<ask>` keep that an answer can bring the flow back.
- [ ] **Setup step 2.**
  - Lead: ``**Establish file paths.** Every `<bracketed-name>` path placeholder in this file, and in the sections it cites, resolves from the table below. `<qa_review_findings_dir>` and `<qa_fix_findings_root>` take the next-free `<round>` values defined here, never the orchestration core's unsuffixed ones.``
  - Notes column: `<fix_plan_path>` keeps that the calling command resolved the round and that you do NOT re-resolve it. `<fix_finding_dir>` keeps the mirrored suffix and the file-name form. `<per_item_findings_root>` becomes `—`. `<ui_test_index>` keeps that its absence does not skip Phase QA. `<qa_review_findings_dir>` keeps who writes which file there and that QA.0 resolves `<round>`. `<gate_key>` keeps how `<n>` is found.
  - The note on `<fix_plan_path>` loses its list of what the index holds. Cut the same parenthesis, the one with `per-finding pointers`, from the `UR-A` row of `unit_loop_core.md` and from step 3 of the command. Change nothing else in either.
  - Cut the paragraph opening `**On the QA-phase paths.**`.
- [ ] **Safety contract step 2.** Cut the parenthesis saying how this cap halt differs from the STOP halt; the two steps already route them differently.

**Kept without change, and who needs it:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| The `<test_cmd>` / `<typecheck_cmd>`, `<qa_port_seed>` and `<default_branch>` rows | An orchestrator that enters the orchestration core's Phases E and G from here, and never reads that core's own table. |
| The path table itself | An orchestrator that writes a round's QA or gate files into the task flow's folder. |
| `A review, QA or test-fix path that does not exist yet …` | An orchestrator that escalates a folder nobody has written yet. |
| Setup steps 3 to 5 | An orchestrator that uses `cd`, parks on the operator's stop, or commits the counter file. |
| Safety contract steps 1, 3 and 4 | An orchestrator that deletes the STOP file, dispatches with no heartbeat, or adds its own verdict to a prompt. |
| OC and `task_plan_writing_instructions_core.md`, safety contract step 2: the parenthesis opening `This flow's cap halt is a plain report` | An orchestrator in either flow that sends its cap halt through `<escalate>` and parks. In this file the step itself names `<escalate>`, so the parenthesis goes. |
| `A commit step is a Bash call, not a dispatch` | An orchestrator that counts commits against the cap. |
| Phase A: the row, its named exceptions, and that a full index ends the loop on entry | A resumed orchestrator that looks for work in a finished index. |

**Where the cut facts live.** Why the citing core's table covers the cited sections: `docs/instruction-files.md` section 2. That an unbound binding of a section never run is no stop: `plan_orchestration_instructions_core.md`, under its binding table, and `mode_contract.md` rule (5). Why the two QA folders differ by family: `docs/instruction-files.md` section 3. Nobody needs the rest.

**Verification:**

- `git grep -n -F -e 'they are plugin assets, addressed as' -e 'per-finding pointers' -- plugin/instructions plugin/commands` prints nothing.
- Every binding this file or a section it cites uses still has a row.
- The path column of Setup step 2 is unchanged in `git diff HEAD`.
- A resumed session can still tell, from this half alone, which round it is on, where each artifact goes, and what halts it.
