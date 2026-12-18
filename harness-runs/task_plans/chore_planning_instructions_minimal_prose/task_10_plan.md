### Task 10 — Bring the two semi-autonomous forks to the bar

**Goal:** A semi-autonomous fork binds values. Cut the notes on who reads the file and why it exists, the "not restated here" parentheses, and the section-by-section list of what the core owns.

**Depends on:** Task 6, which cut these files' shared binding-table paragraphs, and Task 9.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Every heading stays byte-identical, and every binding keeps its row. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

### Targets

- `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md`
- `plugin/instructions/mode_contract.md` (one entry)
- Copies, each for the named blocks alone: **FS** `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`; **WS** `plugin/instructions/user_review_fix_plan_writing_instructions.md`; `plugin/instructions/task_plan_writing_instructions_core.md` (one clause)

**Work:**

- [ ] **Openings, both forks, FS and WS.** End the first paragraph at `with the bindings below.` In the orchestration and planning forks, cut the paragraph opening `**This fork is bound by the semi-autonomous`.
- [ ] **`mode_contract.md`.** `### Sanctioned cross-fork anchors` class (iii), first bullet, describes the sentence just cut from the planning fork. Delete that bullet, and in the class's *Reason*, keep only what is still true of its remaining bullet. Task 12 deals with that one.
- [ ] **Rows, orchestration fork, and FS's copies of `<park_answer_lookup>`, `<app_root>`, `<per_unit_review>` and `<commit_call>`, which end up reading the same.**
  - `<ask>`: cut the closing parenthesis.
  - `<park_answer_lookup>`: ``| `<park_answer_lookup>` | `none` — this flow writes no answer file. |``
  - `<app_root>`: keep `` `<repo_root>/<app_dir>` ``, that it is not a working directory, and that every `commands.*` string runs from `<repo_root>`.
  - `<per_unit_review>`: end after the owner's path and heading.
  - `<commit_call>`: replace the last sentence with ``No `--push`: leave the commits unpushed.``
- [ ] **Rows and hand-off, planning fork.**
  - `<escalate>`: keep which paths to show for a cap stop, and that a site naming no path reports the blocker alone; cut `the common case`. `<ask>`: cut the closing parenthesis. `<existing_artifact_decision>`: keep the question, the mapping of each answer, and `This row never selects **continue** or **review**.`; cut the reason and the closing parenthesis. In WS, make the same cuts where it carries them: `the common case` in `<escalate>`, and the closing parentheses of `<ask>` and `<existing_artifact_decision>`.
  - `### <terminal_handoff> — Present to user`: step 2 keeps the count, the paths, the parity list and the three UI-test variants; cut `so omissions are visible to the user at review`, and its copy `so omissions are visible at review` in `task_plan_writing_instructions_core.md` → `## Convergence`. Step 3 ends at `list only those`. Step 5 keeps the line and that `<N>` is the count of blocks you wrote.
- [ ] **`## What this fork does NOT redefine`, both forks, FS and WS.** Replace the bullets with one sentence. Orchestration: ``Everything else is canonical in the core and in `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md`.`` Planning: ``Everything else is canonical in the core, and the heartbeat format, the caps and the phase gates in the planning graph the walker walks.`` FS: ``Everything else is canonical in the core and in the two files it cites, `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_core.md`. Every path placeholder, in the cited sections too, resolves from the core's `## Setup`.`` WS: ``Everything else is canonical in the core.``

**Not copies, so left alone:** WS's paragraph opening `**This is a supervised, single-session flow.**` states that flow's own scaffolding value, and the `<ask>` rows of the four forks name different agents.

**Kept, and who needs it:** the one sentence left in each closing section is for an orchestrator that finds no Setup or phase body in the fork and would otherwise improvise one.

**Verification:**

- `git grep -n -F -e 'deliberately leaves commits unpushed' -e 'so omissions are visible' -e 'What each outcome does, and the' -- plugin` prints nothing.
- `.claude/context/plugin.md` cites the planning fork's `## What this fork does NOT redefine` as its example; the heading is still there.
- Every binding in each core's table has a row with a value in its fork.
- The planning hand-off still stops for the user's approval, names the uncommitted review folders that exist, and gives the next command.

**Deviations from plan:**

- The `<app_root>` and `<per_unit_review>` rows of `plan_orchestration_instructions_autonomous.md` and `user_review_fixes_instructions_autonomous.md` carry some of the same sentences. They were left alone, because Task 16's **Binding rows.** step assigns those rows their own cuts.
- `docs/flow-graph-walker.md` → **Cost.** cites the planning fork's `<existing_artifact_decision>` row for why a saved walk is not continued (the fork keeps no ledger). The row still states that it never selects **continue**, but the reason is now only in that document. The file is outside this layer and was not edited.
