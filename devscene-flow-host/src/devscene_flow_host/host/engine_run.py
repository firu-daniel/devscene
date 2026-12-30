"""`run_engine`: the run driver's one loop over an engine's phase table, from the drive's opening
checks to a finished table, a stop or a fault.

The rule: one drive, in this order —
1. The kill switch present in the main checkout, or the worktree's `<stateDir>/STOP`, is acted on
   through `act_on_exit` with the graph and narrator of the table's first row, or of the first setup
   row on the `docs` engine and when the table is empty, and the engine's row of
   `REENTRY_COMMANDS`, and returned. On the `docs` engine, `host/catalog_ticks.py` →
   `reopen_uncommitted_ticks` is tried first, so that the watcher does not read an uncommitted
   tick as finished. It is skipped on another branch and while `host/end_of_run_record.py` →
   `unfinished_docs_end_of_run` holds. A `RecordError`, `OSError` or `ValueError` there is
   narrated as `NOT_REOPENED_NARRATION` with `DRIVE_NARRATION` and never changes the answer.
2. The worktree's current branch, `records/worktree_branch.py` → `read_current_branch`, must be the
   run's `branch`; another is a `ValueError` worded `BRANCH_MISMATCH`, and its `RecordError`
   propagates. Nothing is written and no row runs. Then `Observations.start`, on the object the
   command bound before the drive, creates the branch's observations file, so it exists before
   the gate, the setup rows and every agent. A drive that `resumes` a row's flow calls
   `Observations.resume` instead. A step 1 exit returns before either, and its observation is held
   in memory until the command ends the observations. Then, on every engine, the start's
   held-push check: an open question raised by `HELD_PUSH_RAISER` is `park` at once, narrated by
   `host/held_push.py` → `park_held_push`, with no push call and no row run; any other open
   question skips the check, since the row that raised it answers still parked; with none open,
   `answered_held_push` joins `consumed`, then a non-empty `held_push_paths` raises
   `HeldPushError`; an answer consumed here sets its `confirm`, so the push call is made whatever
   the run copy's ref says. A run with nothing left to do meets this check too.
3. When the flow-progress ledger (`records/ledger.py` → `ledger_path`) is a file — on the
   `user_review` engine, only when it is the active round's own (`host/ledger_creation.py` →
   `holds_active_round`), since any other records a task run's or an older round's graphs — the
   graph-change gate, `host/graph_change.py` → `check_graphs`, narrated with `DRIVE_NARRATION` and
   committing through the main checkout's wrapper: `parked` is `park`, `stop` is `graph_stop` with
   its `detail`, either returned with no setup row run; every other kind continues. Its digest
   covers the setup rows' graphs with the phase table's, as `graph_files` lists them. Its `consumed`
   is kept. Before it, on the `user_review` engine, in this order:
   - `host/fix_item_entry.py` → `reopen_uncommitted_tick`, since the gate and the setup row each
     commit the ledger as it is on disk, and `R3`'s, `R5c`'s and `R5`'s ticks must each land in
     their own commit. A headless drive also reopens an uncommitted tick of `R5s` or `R5o` while
     `ClosingFilesRecord` holds a digest of that step's file that is not the SHA-256 of the file's
     bytes at `HEAD`;
   - while `R1` or `R2` is open, `host/fix_plan_entry.py` → `interrupted_paths`, read over the
     graph bound to the active round, since the gate's `continue` discards the walk it goes by;
   - with both resolved, `host/fix_item_entry.py` → `unfinished_fix`. The answer is kept for the
     fix row, and `True` makes the paths `WHOLE_TREE`;
   - with no fix unfinished either, `host/open_ui_test_update.py` → `unfinished_update_paths` of
     the active round;
   - where it names none, in a headless drive, `host/open_test_round_fix.py` →
     `unfinished_test_round_fix` of it, a fix of the round's interactive tests. The answer is kept
     for the round Run gates row, and `True` makes the paths `WHOLE_TREE`;
   - with no such fix unfinished, `host/open_review_gates.py` → `unfinished_gate_fix` of it, its
     `RecordError` read as `False`, and its answer used the same way;
   - with no test fix unfinished either, that module's `unfinished_gate_paths` of it;
   - where it names none, `host/open_docs_step.py` → `unfinished_docs_paths`, never a fix
     unfinished;
   - where it names none, `host/review_statistics_run.py` → `unfinished_statistics_paths` of it,
     never a fix unfinished;
   - where it names none, `host/review_digest_run.py` → `unfinished_digest_paths`, never a fix
     unfinished;
   - where it names none, `host/open_round_summary.py` → `unfinished_summary_paths`, never a fix
     unfinished;
   - where it names none, `host/end_of_run_record.py` → `unfinished_end_of_run`: `True` makes the
     paths `WHOLE_TREE`, never a fix unfinished, since nothing of a fix row is owed.
   Where none of this holds, the paths are `()` and no fix is unfinished.
4. On the `user_review` engine, when step 3 did not run, the table rows' saved walks are an older
   round's and are discarded first (`host/graph_change.py` → `discard_walk`), on every launch until
   the round's ledger is written. A setup row's walk is kept: its open park still holds the run.
   Each setup row in order runs through `host/setup_run.py` → `run_setup`, narrated under its
   phase's prefix and handed the request's agent CLI, plugin, session and engine fields, its
   `graph_files`, its `remote_skipped` and step 3's interrupted paths, with `restart` set on the
   `user_review` engine when step 3 did not run. Any outcome but `passed` is returned at once.
   Setup rows run on every launch; on a fresh drive, and on a new round, the setup graph's
   `write_ledger` node writes the ledger, its graph-hash line being the digest of `graph_files`.
5. A missing ledger is `require_ledger`'s `RecordError`, its message followed by `; ` and
   `planning_run.SETUP_CREATES_LEDGER`, as `run_planning` raises it. Then, only when step 3 did
   not run, the gate as in step 3; on a fresh drive it finds the digest `write_ledger` recorded.
6. Each row in table order: a resolved row narrates `phase <flow>: resolved` and runs nothing — no
   publish, no restore, no session. The planning row is resolved by `planning_resolved`; a loop
   row, a flow in `host/loop_rows.py` → `LOOP_ROWS`, by `loop_resolved` over its `LoopRow`; the
   fix row, over `fix_item_row` of the active round, by `fixes_resolved`, no active round being a
   `RecordError`; the interactive-tests, Run gates, docs-survey, statistics, observations,
   clarification-digest, run-complete, fix-planning, UI-test plan, round interactive-tests, round
   Run gates, round docs, round statistics, round observations, round clarification-digest and round
   completion rows by `_function_row_resolved`, with the rule for a mark at `E` or `R4` below: the
   row's last entry, `E`, `G`, `Dd`, `Ds`, `Do`, `Dc`, `D`, `R2`, `RU`, `R4`, `RG`, `R5d`, `R5s`,
   `R5o`, `R5c` or `R5`, resolved in `read_ledger_entries` and no saved `Interrupt` at a
   `FunctionNode` resuming at itself, a saved walk the store cannot read (its `ValueError`)
   counting as none — both Run gates graphs park after their entry is
   ticked, so a parked row reaches its runner whatever `G`'s or `RG`'s mark says. The
   interactive-tests, docs-survey, statistics, observations,
   clarification-digest, run-complete, fix-planning, UI-test plan, round interactive-tests, round
   docs, round statistics, round observations, round clarification-digest and round completion rows
   are unresolved on a saved `Call` too: each one's commit ticks its entry before the walk leaves
   the node — either docs row's when it lists nothing to write, its `tick` node's otherwise — and
   the re-run finds the commit landed and dispatches nothing. With a `terminal`, a walk saved at a
   function node, as a `Call` or as its park, keeps the docs-survey or the round docs row unresolved
   only where that node can have set the mark of the row's entry, `Dd` or `R5d`, itself: `tick`;
   `switched_off` with the entry at `[-]`; `commit` and `land` with a list on disk whose section for
   the task run, or for the ledger's round, names nothing to write. At any other the mark is the
   user's, and the row is resolved. Either interactive-test fixes row, which owns no entry, is
   resolved with no `terminal`, once `E` or `R4` holds a mark, and when `read_test_round`, or
   `read_review_test_round` of the ledger's round, names no list in `fixing` and no walk of the row
   is saved at a function node's park. Any other row runs its flow's runner
   in `_ROW_RUNNERS`, but for an interactive-tests row of a headless drive or before its fixes, as
   below — a loop row's is `_run_loop_row`, over `run_entry_loop` and
   `act_on_loop_exit`, the fix row's is `_run_fix_items_row`, over the same two with
   `LoopRequest.fix_items` set, told whether the fix-planning row ran in this drive, the
   interactive-test fixes row's is `_run_test_round_fixes_row`, over the same two with
   `test_round_fix_row` of the last failed round, its `own_unit` and `keeps_dispatch_count`, the
   round interactive-test fixes row's is `_run_review_test_round_fixes_row`, over the same with
   `review_test_round_fix_row` of the ledger's round and `fix_items` set, the
   round interactive-tests row's is handed `round_qa` of the ledger's round, and the UI-test plan,
   round Run gates, round docs, round statistics, round observations, round clarification-digest
   and round completion rows' are each told whether any row ran in this drive, the
   round Run gates row also whether step 3 found a fix of any kind unfinished — a flow with
   none being a `ValueError`. The interactive-tests, Run gates, docs-survey, statistics,
   observations, clarification-digest, run-complete, fix-planning, UI-test plan, round
   interactive-tests, round Run gates, round docs, round statistics, round observations, round
   clarification-digest and round completion rows are handed the request's agent CLI, plugin and
   session fields as a loop row is.
   A `handed_off` row starts the table again from its first row, so the committed ledger is
   re-read; any other kind is returned at once.
7. Before an unresolved row runs, an open ledger entry that precedes the row's first entry in
   ledger order and that no table row owns is a `ValueError` worded `UNOWNED_OPEN_ENTRY`, naming
   the first such entry, and the row is not run. The engine's `host/screen_record.py` →
   `SCREEN_ENTRIES` id, which the setup row writes, is not counted. A row whose first entry has no
   ledger line has nothing preceding it. A headless drive never runs an interactive-tests row: its
   setup row has marked an open `E` or `R4` skipped, `R4` also in a round whose session had begun
   the tests, and an `E` or `R4` still open there is the same fault, naming it. With the entry
   marked it passes the row over whatever walk a typed call saved.
8. A row whose walk ended `handed_off` and is picked again unresolved in the same drive is a
   `ValueError` fault naming its open entries: the same entry picked twice without a tick is a
   failure, never a loop. An interactive-tests row and the row of its fixes take turns: when one
   ends, the other may run again. The fixes' row that ended with a finding of its list still open is
   a `ValueError` worded `FIXES_LEFT_OPEN`, naming the list.
9. With every row resolved, the ledger's first open entry is a fault: step 8's when a row owns it,
   step 7's otherwise, the screen's entry included. With none open the drive hands off at
   `NEXT_DONE`, narrated `hand-off: next done` with `DRIVE_NARRATION`.
On the `docs` engine the drive is steps 1 and 2, then, in this order:
- `host/catalog_ticks.py` → `reopen_uncommitted_ticks`, each box it opened narrated as
  `REOPENED_NARRATION` with `DRIVE_NARRATION`. It precedes the setup row, whose commit of an edited
  checklist would land such a tick without its document. It is skipped while
  `host/end_of_run_record.py` → `unfinished_docs_end_of_run` holds: every box was committed before
  the first end-of-run fix, and a killed fix may have rewritten a box line, whose document would
  otherwise be written again;
- step 4's setup row, with `restart` set on every launch;
- the table rows' saved walks discarded, so a changed graph is never continued: each launch takes
  its next step from the files on disk;
- each table row, by its runner in `_ROW_RUNNERS`. It has no resolved check, since it owns no
  ledger entry. Any kind but `handed_off` is returned at once. Once no checklist entry is open, the
  documents row ends by writing and committing the run's section of the run summary; a failed
  write or commit is logged and the row still hands off;
- a hand-off at `NEXT_DONE`, narrated as step 9 narrates, since the documents row hands off only
  when no checklist entry is open.
A `terminal` is taken on every engine. With one, every index added to `consumed` also goes to
`TerminalDrive.note_consumed`, since `AgentsNeeded`, which passes `run_engine` unchanged and with no
reports commit on the way, leaves no outcome to carry it. A `docs` drive differs in this:
- One that `resumes` a row's flow takes none of the start's steps again: no kill-switch or STOP exit
  before the returned answer is recorded, no held-push check and no box opened again. The branch
  check stays. A resumed setup row that passes goes on as above, its documents row started fresh. A
  resumed documents row runs with no setup row before it and keeps its saved walk.
- The documents row is handed `screened_checklist`: the setup row's each time that row passes, and
  the record's (`host/terminal_record.py`) when the documents row is the one that resumes.
- `ChecklistEdited` out of the documents row is narrated as `CHECKLIST_EDITED_NARRATION` with
  `DRIVE_NARRATION`, and the list above is taken again from its first item, in the same call. The
  documents row's walk is discarded then too, also when that row had resumed: the edit left it at an
  interrupt no question was written for. The docs progress record keeps the work done on the entry.
A `task` drive that finds a ledger and resumes no row, with a `terminal` or without, first takes
back the ticks of the `LOOP_ROWS` rows and of the test fix plans that no commit holds, before step
3's gate: the gate and the setup row commit the ledger as it is on disk, and each tick must land in
its own commit.
- In the ledger, the `[x]` of every entry such a row owns: its `ledger_entry`, its generator's
  `review_entry` and its meta-review's `entry` (`host/fix_item_entry.py` →
  `reopen_uncommitted_tick`). A `[-]` stays, since an operator corrects a wrongly seeded parity
  entry by hand that way, and so does any other entry's tick. `G`'s and `Dd`'s are such ticks: the
  pass each records stands. The docs row finishes a walk still saved at a function node, which
  commits `Dd`'s — with a `terminal`, only at a node that can have set that mark itself, any other
  being passed over — and the setup row commits the ledger as it is on disk.
- In each row's index, through `host/set_aside.py` → `reopen_index_ticks`. An index that differs
  from `HEAD` in more than ticks is read as it is on disk.
- While `G` is open, in every test fix plan index of `TASK_GATE_KEY`, the same way: a tick kept
  there would start the next gate round without its fix. A user-review round's test fix plans are
  not touched.
- With a `terminal`, while `E` is open, in the merged index of the last failed round of interactive
  tests, the same way. A `RecordError` there is left to the interactive-tests row.
A `task` drive with a `terminal` differs in this:
- Its table is the engine's whole row of `PHASE_TABLES`, so after the docs-survey row it runs the
  statistics, observations, clarification-digest and run-complete rows. Between the last review and
  the Run gates row it runs the interactive-tests row and the row of its fixes, by turns until `E`
  is ticked, and goes on to the gates in the same drive.
- While `E` is open the interactive-tests row is passed over, with no walk and no server, and the
  fixes' row runs: when that row left `E` open earlier in the pass, or the drive `resumes` the
  fixes' flow, and `read_test_round` names a list in `fixing`; and, once a round has failed, when
  the fixes' walk is saved at a function node's park, so that a commit or push that was asked about
  is finished before the next round. The interactive-tests row that ended with `E` open and no such
  list is step 8's fault.
- A list or a UI-test plan `read_test_round` cannot read raises nothing here: the interactive-tests
  row runs, also when it has ended in this pass, and its `resolve` asks about the file. Whenever
  that row is not passed over, an implementer of the fixes still out is forgotten first, as a tester
  is below, and its finding is made again from its start.
- A mark at `E` the user set, `[-]` or `[x]`, resolves the interactive-tests row whatever walk is
  saved, since that row marks `E` only at `tick`. A walk saved at `tick` or `tick_push`, as a `Call`
  or as its park, is finished first. When the row is resolved, the dev server is stopped, and a
  tester or an implementer of the fixes still out is forgotten.
- A tick set by hand at `Ds`, `Do`, `Dc` or `D` counts as that step being done: with no walk of the
  row saved at a function node, the row is passed over, and the setup row commits the ledger as it
  is on disk.
- The interactive-tests and the Run gates rows are handed `call_ends`. Their `WaitNeeded` passes
  `run_engine` as `AgentsNeeded` does.
- One that `resumes` a row's flow takes no kill-switch, STOP or held-push step of the start again.
  The branch check stays. Resumed at the setup row, it runs that row, then the gate, then the table;
  resumed at a table row, it goes straight to the table. Any other takes the steps in their order.
- `PromptEdited` out of a table row, or out of `require_screened_prompt` before the hand-off of a
  pass that ran a row, is narrated as `PROMPT_EDITED_NARRATION` with `DRIVE_NARRATION`. The drive
  then calls `TerminalDrive.abandon` and `Observations.abandon_sessions`, and runs the setup row
  and the table again in the same call.
  The planning row's saved walk is kept, so nothing its round committed is repeated; a set that was
  partly answered goes out again whole. A review whose commit has not landed starts over whole,
  since its reviewers read the prompt.
- An open entry is steps 7 to 9's fault, so it hands off at `NEXT_DONE` alone. That hand-off has
  `already_finished` set when the whole call ran no table row. One that ran before an edited prompt
  took the table again counts.
- A row's reports are committed by `commit_run_reports`, which compares the record with `HEAD`: an
  earlier call may have written the report, so a snapshot taken before the row would hide it.
A `user_review` drive with a `terminal` has a `task` drive's reports commit, and differs from a
headless one in this:
- The round interactive-tests row and the row of its fixes run by turns until `R4` is ticked, as a
  task run's do until `E` is: the tests' row is passed over, its fixes come first, a list or a
  UI-test plan that cannot be read is asked about, and an agent of the fixes still out is forgotten
  in the same cases. The test round is the one `read_review_test_round` gives for the ledger's
  round, so a list of the task run or of another round is not fixed.
- A mark at `R4` that `HEAD` holds, `[-]` or `[x]`, resolves that row as a mark at `E` does in a
  task run: unless the walk is saved at `tick` or `tick_push`, whatever else is saved, and the dev
  server is stopped and a tester or an agent of the fixes still out is forgotten. Step 3 takes back
  a mark no commit holds.
- A hand-off at `NEXT_DONE` has `already_finished` set when the whole call ran no table row and the
  round owed nothing before it: `round_is_finishing`, asked before that hand-off records the checks
  as owed, does not hold. So a call that only finishes an interrupted round's checks has it unset.
- Its table is the engine's whole one, so it goes from the UI-test plan update through the
  interactive tests and their fixes to the gates in the same drive, and after the round observations
  row it runs the round clarification-digest and the round completion rows. Step 4 discards every
  row's older walk: a headless run that takes over must not find one. With every row resolved the
  drive hands off at `NEXT_DONE`, and at nothing else.
- The round of the fix row and of every row after it, the round clarification-digest and the round
  completion rows included, is the one in the ledger's first line, in the row's runner and, for the
  fix, the round interactive-test fixes and the round docs rows, in its resolved check. So a newer
  review file that comes during any of them or during the interactive tests moves no call to another
  round's plan, target list section, statistics, observations or section of the run summary.
- A mark of `R5s`, `R5o`, `R5c` or `R5` that `HEAD` holds counts as that step being done, one the
  user committed included, unless a walk of the row is saved at a function node.
- The round interactive-tests and the round Run gates rows are handed `call_ends`. Their
  `WaitNeeded` passes `run_engine` as `AgentsNeeded` does.
- One that `resumes` a row's flow takes no kill-switch, STOP or held-push step of the start again.
  The branch check stays. Resumed at the setup row, it discards no walk and sets no `restart`; it
  runs that row, then a check of the input files, since one may have changed while the screen's
  reviewer was out, then the gate, then the table. The check is `require_screened_fixes` when
  `host/fix_item_entry.py` → `fixes_begun` holds for the ledger's round, else
  `require_screened_round`. Resumed at a table row, it goes straight to the table. Any other takes
  the steps in their order.
- In a pass that ran the fix-planning row, `require_screened_round` comes before the fix row starts,
  so a newer review file dropped during the planning takes the round over. In a pass that ran the
  fix row or a later one, one resumed there included, `require_screened_fixes` with the ledger's
  round comes before the hand-off.
- Of step 3's answers, only the one for an open `R1` or `R2` is asked for, and it is `()` when no
  fix-planning walk is saved. With both resolved the paths are `WHOLE_TREE` and no fix is
  unfinished: while `R3` is open the fix row itself tells the user's files from the run's, while
  `RU` is open the UI-test plan row tells the user's plan files from the run's, while `RG` is open
  the round Run gates row tells the user's files from the run's, and while `R4`, `R5d`, `R5s`,
  `R5o`, `R5c` or `R5` is open that entry's row does.
  A resumed setup row is handed the paths too when the ledger is the active round's or its own
  round's fixes have begun.
- Step 3's `reopen_uncommitted_tick` is given `R3` and every entry after it: a step's entry is
  ticked on disk before its commit, and the setup row would commit such a tick without the step's
  artifact. After it, while `RG` is open, every test fix plan index of the ledger's round
  goes through `reopen_index_ticks`: a tick kept there would start the next gate round without its
  fix. Another round's plans and the task run's are not touched. A headless drive learns of such a
  tick from `unfinished_gate_fix` instead. While `R4` is open, the merged index of the ledger
  round's last failed test round goes through `reopen_index_ticks` too. A `RecordError` there is
  left to the round interactive-tests row.
- `PromptEdited` out of a table row or out of one of these checks is narrated as
  `ROUND_EDITED_NARRATION` with `DRIVE_NARRATION`. The drive then calls `TerminalDrive.abandon` and
  `Observations.abandon_sessions` and takes steps 3 to 5 again, not the setup row alone: a newer
  review file needs the older walks discarded and the round's ledger written.
- After a `PromptEdited`, and in a call resumed at the setup row, those steps go by the ledger's
  round once `fixes_begun` holds for it, not by the newest review file, which would leave the
  round's open fixes unmade. A drive that resumes no row goes by it too while
  `host/round_at_work.py` → `round_under_way` or `round_is_finishing` holds, the latter told whether
  this drive used the answer to a held push: a review file dropped during the interactive tests,
  their fixes or any later step changes nothing until `R5` is resolved in `HEAD`, nothing of its
  step is outstanding and the round's end-of-run checks have passed. A headless drive asks neither.
  A `user_review` drive, headless or not, records those checks as owed (`note_checks_owed`) before
  the round completion row runs, so that a drive killed right after the commit of `R5` leaves the
  record, and again when it hands off with no entry open, for an `R5` the user ticked and committed.
  An `OSError` or `RecordError` there is ignored. The engine never records them as passed:
  `host/drive_end.py` → `end_drive` does.
  No walk is discarded, `restart` is unset and the setup row is handed that round as `fixing_round`.
  A newer review file is screened with the others, and its round starts with the next drive that
  resumes no row and finds neither holding.
On the `docs` engine steps 3 and 5 to 9 never run: the run keeps no ledger, so there is no recorded
digest for the gate to compare and no entry to pick, and a ledger file on the branch is another
engine's, neither read nor written.
On every engine a non-empty `held_push_paths` raises `HeldPushError` after a setup row passes and
after a table row ends `handed_off`; a row that stopped for another reason is returned as it is.
`run_engine` catches that error alone, raised by a check or by a row, and stops the drive, in this
order: the kill switch, then the worktree's STOP, each acted on as in step 1; PAUSE, which writes
the pause files under `HELD_PUSH_PHASE` and `HELD_PUSH_NEXT_STEP` and is `pause`; else
`park_held_push`, naming the error's paths, or `unpushed_workflow_paths` when it carries none, with
one `HELD_PUSH_PROBLEM` observation, and is `park`.
With a `run_reports` target, every setup row and every table row a drive runs is bracketed
in the run reports record: `held_run_reports` before the row, then, once it returns and whatever
the row's outcome, before any return, hand-off or table restart, `commit_row_reports` through the
main checkout's wrapper, its non-`None` line narrated with `DRIVE_NARRATION` and the drive going on
as the outcome says. A resolved row commits nothing, nor does step 1, step 3 or a row that raises.
Nothing passes between phases in memory but the facts `run_engine` alone sets on `EngineRequest`:
each row opens its own walker and re-reads the records.
`consumed` follows the order the steps ran — the start check's, then the gate's and the setup rows'
in whichever order steps 3–5 ran them, then each row's — without duplicates.
On a park at a held push, on every engine, `held` is the index of every answered pair not in
`consumed` and not raised by `HELD_PUSH_RAISER`: a row the error stopped reports no answer it used,
and the watcher would archive a pair not held. The three rules below are every other park's.
On a `park`, `held` is the index of every answered escalation a `LOOP_ROWS` row's `UnitAnswers`
keeps, and of every `records/review_park.py` → `pending_review_answers` pair over the rendered
index of a row whose generator has a `questions_origin` and whose `generator.review_entry` is
open or has no line in `read_ledger_entries` — a missing ledger has none — so a pair a resolved
generating entry consumed is never held, and of every `host/gate_rounds.py` →
`resolve_gate_round(…, TASK_GATE_KEY).pairs` pair for the Run gates row, delivered or not, since
the row consumes one only once G.3's commit lands, and of every answered park of that row naming
a finding still open in the same round (`host/fix_loop.py` → `fix_answers`, `open_fix_units`),
since the row consumes one only once its finding's commit lands, and, while `Dd` is open, of every
answered pair raised at the docs-survey row's `switched_off` (`host/docs_phase_off.py` →
`raised_at_switched_off`), since the row consumes one only once `settle_docs_phase_off` acted on it,
and of every answered pair the interactive-tests graph or the graph of its fixes raised, whatever
`E`'s mark says;
each only for a row whose graph is in `graphs` — read from disk once the drive has stopped, less
`consumed`, ascending, a reader's `RecordError` propagating. The watcher leaves each for the unit's,
the review's, G.2's, the finding's or the docs row's re-run whichever step parked; every other
kind's `held` is `()`.
On a `park` of the `user_review` engine, `held` is instead the index of every answered pair not in
`consumed`, less those the driver's own start raised: the screen's (`SCREEN_ORIGIN`), the
graph-change gate's (`GRAPH_CHANGE_RAISER`), the held-push check's (`HELD_PUSH_RAISER`) and a setup
node's (`setup_origin`). The others are the fix plan's, the fixes', the UI-test plan update's, the
round Run gates' and the round's completion check's that the drive did not use, and any whose
origin names no flow, and the watcher would archive a pair not held.
On a `park` of the `docs` engine, `held` is `()`, no ledger read: the only answers such a run can
have are its start's and its documents row's, and the row's only lift a failed call's park.

Deliberately not covered:
- Pins, and rows still without a runner: each its own item. The boundary time check is
  `run_planning`'s and `run_entry_loop`'s (`host/loop_run.py`), through their signals.
- Argv, the stdout line, exit statuses, binding the observations and finishing them at the end of
  the drive, building the run reports target, and the drive-end commit of its record: the
  command over this module.
- `held` on `stop` or `kill-switch`: neither writes a question, so a held pair at the top level
  would read the run as parked and relaunch a run the operator stopped; the watcher archives it.
  A fault, a `graph_stop` or a raised error, exits `2` with no stdout, so it holds nothing either.
"""

import asyncio
import contextlib
import hashlib
from collections.abc import Awaitable, Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, TypeAlias, TypeVar

from graphscene import Call, FlowGraph, FunctionNode, Interrupt, Walker

from devscene_flow_host.host.call_failures import raised_by_node, setup_origin
from devscene_flow_host.host.catalog_run import run_catalog_row
from devscene_flow_host.host.catalog_ticks import reopen_uncommitted_ticks
from devscene_flow_host.host.clarification_digest_run import run_clarification_digest_row
from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.dev_server_record import stop_dev_server
from devscene_flow_host.host.docs_phase_off import raised_at_switched_off
from devscene_flow_host.host.docs_survey_run import run_docs_survey_row
from devscene_flow_host.host.docs_survey_step import (
    COMMIT_DOCS_TARGETS,
    SETTLE_DOCS_PHASE_OFF,
    TICK_DOCS_SURVEY,
)
from devscene_flow_host.host.end_of_run_record import (
    unfinished_docs_end_of_run,
    unfinished_end_of_run,
)
from devscene_flow_host.host.entry_loop import LoopRow, loop_path
from devscene_flow_host.host.fix_item_entry import (
    fixes_begun,
    fixes_resolved,
    reopen_uncommitted_tick,
    unfinished_fix,
)
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.fix_loop import fix_answers, open_fix_units
from devscene_flow_host.host.fix_plan_entry import interrupted_paths
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.fix_plan_run import NO_REVIEW, run_fix_planning_row
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, resolve_gate_round
from devscene_flow_host.host.graph_change import GRAPH_CHANGE_RAISER, check_graphs, discard_walk
from devscene_flow_host.host.held_push import (
    answered_held_push,
    held_push_paths,
    park_held_push,
)
from devscene_flow_host.host.interactive_tests_run import run_interactive_tests_row
from devscene_flow_host.host.ledger_creation import holds_active_round
from devscene_flow_host.host.loop_answers import UnitAnswers
from devscene_flow_host.host.loop_entry import loop_resolved
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_rows import LOOP_ROWS
from devscene_flow_host.host.loop_run import FixItems, LoopRequest, run_entry_loop
from devscene_flow_host.host.node_sessions import RunReportsTarget
from devscene_flow_host.host.observations import Observations, observations_path
from devscene_flow_host.host.observations_run import run_observations_row
from devscene_flow_host.host.open_docs_step import unfinished_docs_paths
from devscene_flow_host.host.open_review_gates import unfinished_gate_fix, unfinished_gate_paths
from devscene_flow_host.host.open_round_summary import unfinished_summary_paths
from devscene_flow_host.host.open_test_round_fix import unfinished_test_round_fix
from devscene_flow_host.host.open_ui_test_update import unfinished_update_paths
from devscene_flow_host.host.phases import (
    CLARIFICATION_DIGEST_PHASE,
    DOCS_CATALOG_PHASE,
    DOCS_SURVEY_PHASE,
    FIX_ITEMS_PHASE,
    FIX_PLANNING_PHASE,
    INTERACTIVE_TESTS_PHASE,
    OBSERVATIONS_PHASE,
    PLANNING_PHASE,
    REVIEW_COMPLETE_PHASE,
    REVIEW_DIGEST_PHASE,
    REVIEW_DOCS_PHASE,
    REVIEW_INTERACTIVE_TESTS_PHASE,
    REVIEW_OBSERVATIONS_PHASE,
    REVIEW_RUN_GATES_PHASE,
    REVIEW_STATISTICS_PHASE,
    REVIEW_TEST_ROUND_FIXES_PHASE,
    RUN_COMPLETE_PHASE,
    RUN_GATES_PHASE,
    STATISTICS_PHASE,
    TEST_ROUND_FIXES_PHASE,
    UI_TEST_PLAN_PHASE,
    Phase,
    first_open_entry,
    owning_phase,
)
from devscene_flow_host.host.planning_entry import planning_resolved
from devscene_flow_host.host.planning_run import (
    SETUP_CREATES_LEDGER,
    PlanningKind,
    PlanningOutcome,
    PlanningRequest,
    run_planning,
)
from devscene_flow_host.host.push_points import HELD_PUSH_RAISER, HeldPushError
from devscene_flow_host.host.qa_scope import round_qa
from devscene_flow_host.host.re_entry import current_step
from devscene_flow_host.host.review_complete_run import run_review_complete_row
from devscene_flow_host.host.review_digest_run import (
    run_review_digest_row,
    unfinished_digest_paths,
)
from devscene_flow_host.host.review_docs_run import run_review_docs_row
from devscene_flow_host.host.review_gates_run import run_review_gates_row
from devscene_flow_host.host.review_observations_run import run_review_observations_row
from devscene_flow_host.host.review_statistics_run import (
    run_review_statistics_row,
    unfinished_statistics_paths,
)
from devscene_flow_host.host.round_at_work import (
    note_checks_owed,
    round_is_finishing,
    round_under_way,
)
from devscene_flow_host.host.run_complete_run import run_run_complete_row
from devscene_flow_host.host.run_control import PAUSE_FILE, FileRunSignals, kill_switch_present
from devscene_flow_host.host.run_exits import (
    FLOW_EFFICIENCY,
    PAUSED_LINE,
    REENTRY_COMMANDS,
    StopKind,
    act_on_exit,
)
from devscene_flow_host.host.run_gates_run import RunGatesRequest, never_ends, run_gates_row
from devscene_flow_host.host.run_records import write_pause
from devscene_flow_host.host.run_reports import (
    commit_row_reports,
    commit_run_reports,
    held_run_reports,
)
from devscene_flow_host.host.screen_calls import SCREEN_ORIGIN
from devscene_flow_host.host.screen_record import SCREEN_ENTRIES
from devscene_flow_host.host.screened_prompt import (
    PromptEdited,
    require_screened_fixes,
    require_screened_prompt,
    require_screened_round,
)
from devscene_flow_host.host.set_aside import reopen_index_ticks
from devscene_flow_host.host.setup_functions import WHOLE_TREE
from devscene_flow_host.host.setup_run import SetupRequest, run_setup
from devscene_flow_host.host.single_row import RowRequest, own_answered_pairs
from devscene_flow_host.host.statistics_run import run_statistics_row
from devscene_flow_host.host.statistics_step import statistics_path
from devscene_flow_host.host.store import saved_walk_stamp
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.test_round_fixes import (
    names_a_review_test_round_fix,
    names_review_test_round_fix,
    names_test_round_fix,
    review_test_round_fix_row,
    test_round_fix_row,
)
from devscene_flow_host.host.ui_test_plan_run import run_ui_test_plan_row
from devscene_flow_host.host.users_changes import ChecklistEdited, bytes_at_head, plain_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.clarifications import (
    AnsweredPair,
    read_answered_pairs,
    read_open_questions,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_targets import (
    TASK_RUN,
    NothingToDocument,
    docs_list_text,
    parse_docs_targets,
    review_round_run,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import unpushed_workflow_paths
from devscene_flow_host.records.ledger import (
    CLARIFICATION_DIGEST_ENTRY,
    DOCS_ENGINE,
    DOCS_ENTRY,
    DONE_VALUE,
    FIX_IMPLEMENTATION_ENTRY,
    FIX_PLANNING_ENTRIES,
    OBSERVATIONS_ENTRY,
    OPEN_VALUE,
    QA_ENTRY,
    RESOLVED_VALUES,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    RUN_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKIPPED_VALUE,
    STATISTICS_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_ENGINE,
    USER_REVIEW_RUN_GATES_ENTRY,
    LedgerEntry,
    ledger_path,
    read_ledger_entries,
    read_ledger_header,
    require_ledger,
)
from devscene_flow_host.records.review_park import pending_review_answers
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.test_fix_plans import list_fix_plan_indices, review_gate_key
from devscene_flow_host.records.ui_test_rounds import (
    TestRound,
    merged_index_path,
    read_review_test_round,
    read_test_round,
)
from devscene_flow_host.records.worktree_branch import read_current_branch

DRIVE_NARRATION: Final = "[run-drive] "
NEXT_DONE: Final = "done"
RESOLVED_NARRATION: Final = "phase {flow}: resolved"
HANDOFF_NARRATION: Final = "hand-off: next {entry}"
REOPENED_NARRATION: Final = "checklist: opened again, since no commit holds its tick: {line}"
NOT_REOPENED_NARRATION: Final = "checklist: uncommitted ticks not opened again: {reason}"
CHECKLIST_EDITED_NARRATION: Final = (
    "checklist: changed since it was screened; it is screened again before the run goes on"
)
PROMPT_EDITED_NARRATION: Final = (
    "the task prompt changed since it was screened; it is screened again before the run goes on"
)
ROUND_EDITED_NARRATION: Final = (
    "a review file or the task prompt changed since it was screened; it is screened again before "
    "the run goes on"
)
NO_RUNNER: Final = "no runner for phase '{flow}'"
ENDED_STILL_OPEN: Final = "phase '{flow}' ended its walk with {open_ids} still open"
FIXES_LEFT_OPEN: Final = "phase '{flow}' ended its walk with a finding of '{index}' still open"
UNOWNED_OPEN_ENTRY: Final = (
    "ledger entry '{entry}' is open, and no row of the '{engine}' engine runs it"
)
_NO_OPEN_IDS: Final = "none"
BRANCH_MISMATCH: Final = "the worktree is on branch '{current}', not '{branch}'"
HELD_PUSH_PHASE: Final = "held push"
HELD_PUSH_NEXT_STEP: Final = "push the commits that change a workflow file by hand"
HELD_PUSH_PROBLEM: Final = "A held push parked the run"
HELD_PUSH_COST: Final = "run parked"
NO_LEDGER_ROUND: Final = "{path}: the first line names no user-review round"
_FIXES_AND_LATER_ENTRIES: Final = (
    FIX_IMPLEMENTATION_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_DIGEST_ENTRY,
    ROUND_COMPLETE_ENTRY,
)
# With a `terminal`, the rows whose round is the ledger's, whatever review file is newest.
_LEDGER_ROUND_FLOWS: Final = (
    FIX_ITEMS_PHASE.flow,
    UI_TEST_PLAN_PHASE.flow,
    REVIEW_INTERACTIVE_TESTS_PHASE.flow,
    REVIEW_TEST_ROUND_FIXES_PHASE.flow,
    REVIEW_RUN_GATES_PHASE.flow,
    REVIEW_DOCS_PHASE.flow,
    REVIEW_STATISTICS_PHASE.flow,
    REVIEW_OBSERVATIONS_PHASE.flow,
    REVIEW_DIGEST_PHASE.flow,
    REVIEW_COMPLETE_PHASE.flow,
)
# The nodes of either interactive-tests graph that follow the run's own mark of that entry.
_OWN_TICK_NODES: Final = ("tick", "tick_push")

EngineKind: TypeAlias = StopKind | Literal["graph_stop"]

_Ran = TypeVar("_Ran")


@dataclass(frozen=True)
class EngineRequest:
    """`PlanningRequest`'s fields but `graph` and `narrate`; `graphs` is keyed by flow and holds
    the setup rows' graphs with the table's, and `narrator` returns the log narrator for a
    prefix. `run_engine` alone sets `fix_unfinished`, whether an earlier drive started a fix or a
    test fix that has not landed, handed the fix row and the round Run gates row, `fixes_planned`,
    whether this drive ran the fix-planning row, and `row_ran`, whether it ran any row of the
    table, handed the UI-test plan, round Run gates, round docs, round statistics, round
    observations, round clarification-digest and round completion rows, the last owning `R5`, and
    `screened_checklist`, the SHA-256 of the checklist a run typed in a terminal may commit, handed
    the documents row. `terminal` is set only in such a run; with one, a round's fix row and every
    row after it are handed the ledger's round. `call_ends` is handed both interactive-tests rows,
    the Run gates row and, with a `terminal`, the round Run gates row, and is read with a
    `terminal` alone."""

    branch: str
    worktree: Path
    main_repo: Path
    plugin_dir: Path
    log_path: Path
    formatter: str
    plugin_dir_added: bool
    command: tuple[str, ...]
    shared_args: tuple[str, ...]
    environ: Mapping[str, str]
    venv: Path | None
    scratch: Path
    observations: Observations
    engine: str
    table: tuple[Phase, ...]
    setup: tuple[Phase, ...]
    graphs: Mapping[str, FlowGraph]
    graph_files: tuple[tuple[str, Path], ...]
    narrator: Callable[[str], Callable[[str], None]]
    remote_skipped: tuple[str, ...] = ()
    run_reports: RunReportsTarget | None = None
    fix_unfinished: bool = False
    fixes_planned: bool = False
    row_ran: bool = False
    terminal: TerminalDrive | None = None
    call_ends: Callable[[], bool] = never_ends
    screened_checklist: str | None = None


@dataclass(frozen=True)
class EngineOutcome:
    """`detail` is the gate's on `graph_stop`. `held` is non-empty only on `park`. On a park at a
    held push it is, on every engine, every answered pair not in `consumed` that no held push
    raised. On any other park it is empty on the `docs` engine; on the `user_review` engine, every
    unused answered pair the driver's own start did not raise; on the `task` engine, the answered
    escalations a loop row keeps for a unit, the review-question pairs still pending for the index
    of a row whose generating entry is still open, the Run gates row's answer-mode pairs, its
    answered parks naming a finding still open, the docs-survey row's answers about the switched-off
    phase and the answered pairs of the interactive tests and of their fixes, less `consumed`,
    ascending. `next_entry` is always `None`. `already_finished` is true only for a `task` or a
    `user_review` drive with a `terminal` that handed off with no entry open and ran no row of the
    table in the whole call, and in a round only when the round owed nothing before that hand-off,
    its end-of-run checks included."""

    kind: EngineKind
    consumed: tuple[int, ...] = ()
    held: tuple[int, ...] = ()
    detail: str | None = None
    next_entry: str | None = None
    already_finished: bool = False


@dataclass(frozen=True)
class _RowResult:
    kind: StopKind
    consumed: tuple[int, ...]


_RowRunner: TypeAlias = Callable[[EngineRequest, Phase, str], Awaitable[_RowResult]]


@dataclass(frozen=True)
class _TestTurns:
    """An interactive-tests row and the row of its fixes, by flow, which take turns while `entry`,
    the ledger entry the first owns, is open; `read` reads the test round they are in. Only a drive
    with a `terminal` runs either."""

    tests: str
    fixes: str
    entry: str
    read: Callable[[Path, str, str], TestRound]


async def run_engine(request: EngineRequest) -> EngineOutcome:
    consumed: list[int] = []
    try:
        return await _drive(request, consumed)
    except HeldPushError as error:
        return await _stop_at_held_push(request, error.paths, consumed)


async def _stop_at_held_push(
    request: EngineRequest, paths: tuple[str, ...], consumed: Sequence[int]
) -> EngineOutcome:
    worktree, branch = request.worktree, request.branch
    state_dir = read_config(worktree).state_dir
    signal = _halting_signal(request, state_dir)
    if signal is not None:
        kind = await _act_before_rows(request, state_dir, signal)
        return EngineOutcome(kind, consumed=tuple(consumed))
    if (worktree / state_dir / PAUSE_FILE).exists():
        write_pause(
            worktree,
            state_dir,
            branch,
            phase=HELD_PUSH_PHASE,
            next_step=HELD_PUSH_NEXT_STEP,
            now=datetime.now(UTC),
        )
        request.narrator(DRIVE_NARRATION)(PAUSED_LINE.format(branch=branch, phase=HELD_PUSH_PHASE))
        return EngineOutcome("pause", consumed=tuple(consumed))
    named = paths or await asyncio.to_thread(unpushed_workflow_paths, worktree)
    outcome = _park_at_held_push(request, state_dir, named, consumed)
    request.observations.add(FLOW_EFFICIENCY, HELD_PUSH_PROBLEM, ", ".join(named), HELD_PUSH_COST)
    return outcome


def _halting_signal(request: EngineRequest, state_dir: str) -> PlanningKind | None:
    if kill_switch_present(request.main_repo):
        return "kill_switch"
    if FileRunSignals(request.worktree, state_dir).stop_requested():
        return "stop_file"
    return None


def _park_at_held_push(
    request: EngineRequest, state_dir: str, paths: Sequence[str], consumed: Sequence[int]
) -> EngineOutcome:
    worktree, branch = request.worktree, request.branch
    park_held_push(
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        paths=paths,
        narrate=request.narrator(DRIVE_NARRATION),
    )
    held = tuple(
        pair.index
        for pair in read_answered_pairs(worktree, state_dir, branch)
        if pair.index not in consumed and raised_by_node(pair.raised_by) != HELD_PUSH_RAISER
    )
    return EngineOutcome("park", consumed=tuple(consumed), held=held)


async def _raise_on_held_push(request: EngineRequest, *, confirm: bool = False) -> None:
    narrate = request.narrator(DRIVE_NARRATION)
    paths = await held_push_paths(request.main_repo, request.worktree, narrate, confirm=confirm)
    if paths:
        raise HeldPushError(paths)


def _held(request: EngineRequest, consumed: Sequence[int]) -> tuple[int, ...]:
    worktree = request.worktree
    branch = request.branch
    state_dir = read_config(worktree).state_dir
    pairs = read_answered_pairs(worktree, state_dir, branch)
    if request.engine == USER_REVIEW_ENGINE:
        return tuple(
            pair.index
            for pair in pairs
            if pair.index not in consumed and not _raised_by_the_start(pair)
        )
    marks = (
        {entry.id: entry.mark for entry in read_ledger_entries(worktree, state_dir, branch)}
        if ledger_path(worktree, state_dir, branch).is_file()
        else {}
    )
    held: set[int] = set()
    for flow, row in LOOP_ROWS.items():
        graph = request.graphs.get(flow)
        if graph is None:
            continue
        kept = list(UnitAnswers(pairs, graph, row.row, repo_root=worktree).kept())
        generator = row.generator
        if (
            generator is not None
            and generator.questions_origin is not None
            and marks.get(generator.review_entry) not in RESOLVED_VALUES
        ):
            index = loop_path(row.index, state_dir=state_dir, branch=branch)
            pending = pending_review_answers(worktree, state_dir, branch, index)
            kept.extend(pair.index for pair in pending)
        held.update(index for index in kept if index not in consumed)
    gates_graph = request.graphs.get(RUN_GATES_PHASE.flow)
    if gates_graph is not None:
        gate_round = resolve_gate_round(worktree, state_dir, branch, TASK_GATE_KEY)
        held.update(pair.index for pair in gate_round.pairs if pair.index not in consumed)
        units = open_fix_units(worktree, state_dir, branch, gate_round)
        findings = fix_answers(pairs, gates_graph, repo_root=worktree).kept(units=units)
        held.update(index for index in findings if index not in consumed)
    docs_flow = DOCS_SURVEY_PHASE.flow
    if docs_flow in request.graphs and marks.get(DOCS_ENTRY) == OPEN_VALUE:
        answers = (pair.index for pair in pairs if raised_at_switched_off(pair, docs_flow))
        held.update(index for index in answers if index not in consumed)
    for flow in (INTERACTIVE_TESTS_PHASE.flow, TEST_ROUND_FIXES_PHASE.flow):
        graph = request.graphs.get(flow)
        if graph is not None:
            own = own_answered_pairs(graph, worktree, state_dir, branch)
            held.update(pair.index for pair in own if pair.index not in consumed)
    return tuple(sorted(held))


def _raised_by_the_start(pair: AnsweredPair) -> bool:
    return (
        (pair.raised_by or "").startswith(SCREEN_ORIGIN)
        or raised_by_node(pair.raised_by) in (GRAPH_CHANGE_RAISER, HELD_PUSH_RAISER)
        or setup_origin(pair) is not None
    )


def _ledger_is_this_drives(request: EngineRequest, state_dir: str) -> bool:
    if request.engine == USER_REVIEW_ENGINE:
        return holds_active_round(request.worktree, state_dir, request.branch)
    return ledger_path(request.worktree, state_dir, request.branch).is_file()


def _left_by_an_earlier_drive(
    request: EngineRequest, state_dir: str
) -> tuple[tuple[str, ...], bool]:
    """The paths an interrupted drive may have left modified, and whether it left a fix
    unfinished, which a drive with a `terminal` never says: its fix row finds that out itself."""
    worktree, branch = request.worktree, request.branch
    typed = request.terminal is not None
    number = _round_number(worktree, state_dir, branch, typed=typed)
    if number is None:
        return (), False
    entries = read_ledger_entries(worktree, state_dir, branch)
    if any(e.id in FIX_PLANNING_ENTRIES and e.mark == OPEN_VALUE for e in entries):
        graph = request.graphs.get(FIX_PLANNING_PHASE.flow)
        if graph is None or (
            typed and saved_walk_stamp(worktree, state_dir, branch, graph.flow) is None
        ):
            return (), False
        walker = open_walker(worktree, branch, bind_review_round(graph, number))
        return interrupted_paths(walker, state_dir, branch), False
    if typed:
        return (WHOLE_TREE,), False
    if unfinished_fix(worktree, state_dir, branch, fix_item_row(number)):
        return (WHOLE_TREE,), True
    updates = unfinished_update_paths(worktree, state_dir, branch, number)
    if updates:
        return updates, False
    if unfinished_test_round_fix(worktree, state_dir, branch, number):
        return (WHOLE_TREE,), True
    try:
        started = unfinished_gate_fix(worktree, state_dir, branch, number)
    except RecordError:
        # A committed index with no readiness section establishes no started fix; the row
        # reads it itself.
        started = False
    if started:
        return (WHOLE_TREE,), True
    gate_paths = unfinished_gate_paths(worktree, state_dir, branch, number)
    if gate_paths:
        return gate_paths, False
    docs_paths = unfinished_docs_paths(worktree, state_dir, branch)
    if docs_paths:
        return docs_paths, False
    statistics_paths = unfinished_statistics_paths(worktree, state_dir, branch)
    if statistics_paths:
        return statistics_paths, False
    digest_paths = unfinished_digest_paths(worktree, state_dir, branch)
    if digest_paths:
        return digest_paths, False
    summary_paths = unfinished_summary_paths(worktree, state_dir, branch)
    if summary_paths:
        return summary_paths, False
    if unfinished_end_of_run(worktree, state_dir, branch):
        return (WHOLE_TREE,), False
    return (), False


def _round_number(worktree: Path, state_dir: str, branch: str, *, typed: bool) -> int | None:
    """The round a drive's rows are of: the ledger's own when `typed`, else the active one."""
    if not typed:
        return active_review_round(worktree, state_dir, branch)
    header = read_ledger_header(worktree, state_dir, branch)
    return None if header is None else header.round_number


def _fix_round(worktree: Path, state_dir: str, branch: str, *, typed: bool) -> int:
    number = _round_number(worktree, state_dir, branch, typed=typed)
    if number is not None:
        return number
    if typed:
        raise RecordError(NO_LEDGER_ROUND.format(path=ledger_path(worktree, state_dir, branch)))
    raise RecordError(NO_REVIEW.format(branch=branch))


def _ledger_rounds_fixes_begun(worktree: Path, state_dir: str, branch: str) -> bool:
    if not ledger_path(worktree, state_dir, branch).is_file():
        return False
    number = _round_number(worktree, state_dir, branch, typed=True)
    return number is not None and fixes_begun(worktree, state_dir, branch, number)


async def _require_screened_fixes(request: EngineRequest, state_dir: str) -> None:
    worktree, branch = request.worktree, request.branch
    number = _fix_round(worktree, state_dir, branch, typed=True)
    await asyncio.to_thread(require_screened_fixes, worktree, state_dir, branch, number)


async def _drive(request: EngineRequest, consumed: list[int]) -> EngineOutcome:
    worktree = request.worktree
    branch = request.branch
    state_dir = read_config(worktree).state_dir
    resumed = _resumed_flow(request)
    push_answered = False
    signal = None if resumed is not None else _halting_signal(request, state_dir)
    if signal is not None:
        return EngineOutcome(await _act_before_rows(request, state_dir, signal))
    current = read_current_branch(worktree)
    if current != branch:
        raise ValueError(BRANCH_MISMATCH.format(current=current, branch=branch))
    if resumed is not None:
        request.observations.resume()
    else:
        request.observations.start()
        questions = read_open_questions(worktree, state_dir, branch)
        if any(raised_by_node(question.raised_by) == HELD_PUSH_RAISER for question in questions):
            return _park_at_held_push(request, state_dir, (), consumed)
        if not questions:
            answered = answered_held_push(worktree, state_dir, branch)
            push_answered = bool(answered)
            _extend(request, consumed, answered)
            await _raise_on_held_push(request, confirm=push_answered)

    if request.engine == DOCS_ENGINE:
        return await _run_docs_rows(request, state_dir, consumed, resumed)
    outcome = await _run_rows(request, state_dir, consumed, resumed, push_answered=push_answered)
    if outcome.kind == "park":
        return replace(outcome, held=_held(request, outcome.consumed))
    return outcome


def _resumed_flow(request: EngineRequest) -> str | None:
    terminal = request.terminal
    if terminal is None:
        return None
    rows = request.setup + request.table
    return next((phase.flow for phase in rows if terminal.resumes(phase.flow)), None)


async def _run_rows(
    request: EngineRequest,
    state_dir: str,
    consumed: list[int],
    resumed: str | None,
    *,
    push_answered: bool,
) -> EngineOutcome:
    """`resumed` is the flow of the row a terminal drive goes on with, or `None`; `push_answered`
    is whether this drive used the answer to a held push."""
    drive = request.narrator(DRIVE_NARRATION)
    of_round = request.engine == USER_REVIEW_ENGINE
    start_is_due = resumed not in [phase.flow for phase in request.table]
    edited = False
    while True:
        try:
            if start_is_due:
                stopped, request = await _run_start(
                    request,
                    state_dir,
                    drive,
                    consumed,
                    resumed=resumed is not None,
                    edited=edited,
                    push_answered=push_answered,
                )
                if stopped is not None:
                    return stopped
            outcome = await _run_table(
                request, state_dir, drive, consumed, push_answered=push_answered
            )
        except PromptEdited:
            if request.terminal is None:
                raise
            # Only a pass that ran a row, or a round's resumed setup row, raises it.
            edited = True
            drive(ROUND_EDITED_NARRATION if of_round else PROMPT_EDITED_NARRATION)
            request.terminal.abandon()
            request.observations.abandon_sessions()
            start_is_due, resumed = of_round, None
            if not of_round:
                stopped, _ = await _run_setup_rows(request, state_dir, consumed, restart=False)
                if stopped is not None:
                    return stopped
        else:
            return replace(outcome, already_finished=outcome.already_finished and not edited)


async def _run_start(
    request: EngineRequest,
    state_dir: str,
    drive: Callable[[str], None],
    consumed: list[int],
    *,
    resumed: bool,
    edited: bool,
    push_answered: bool,
) -> tuple[EngineOutcome | None, EngineRequest]:
    """The outcome that stops the drive, or `None`; then the request the table runs with. With
    `resumed`, the drive goes on in the setup row, so the gate comes after it. `edited` is whether
    an input file was edited earlier in this drive."""
    worktree = request.worktree
    branch = request.branch
    of_round = request.engine == USER_REVIEW_ENGINE
    if resumed or edited:
        fixing = of_round and _ledger_rounds_fixes_begun(worktree, state_dir, branch)
    else:
        fixing = (
            of_round
            and request.terminal is not None
            and (
                round_under_way(worktree, state_dir, branch)
                or round_is_finishing(
                    worktree,
                    state_dir,
                    branch,
                    request.graphs[REVIEW_COMPLETE_PHASE.flow],
                    push_answered=push_answered,
                )
            )
        )
    own_ledger = fixing or _ledger_is_this_drives(request, state_dir)
    gated = not resumed and own_ledger
    interrupted: tuple[str, ...] = ()
    if gated:
        if of_round:
            if request.terminal is None:
                reopen_uncommitted_tick(worktree, state_dir, branch)
                left = _steps_a_session_left(worktree, state_dir, branch)
                if left:
                    reopen_uncommitted_tick(worktree, state_dir, branch, left)
            else:
                reopen_uncommitted_tick(worktree, state_dir, branch, _FIXES_AND_LATER_ENTRIES)
                number = _fix_round(worktree, state_dir, branch, typed=True)
                _reopen_test_fix_ticks(
                    worktree,
                    state_dir,
                    branch,
                    entry_id=USER_REVIEW_RUN_GATES_ENTRY,
                    gate_key=review_gate_key(number),
                )
                _reopen_failed_round_ticks(worktree, state_dir, branch, _ROUND_TURNS)
            interrupted, unfinished = _left_by_an_earlier_drive(request, state_dir)
            request = replace(request, fix_unfinished=unfinished)
        else:
            _reopen_loop_ticks(worktree, state_dir, branch, typed=request.terminal is not None)
        stopped = await _gate(request, state_dir, drive, consumed)
        if stopped is not None:
            return stopped, request
    elif of_round and not resumed:
        discard_walk(worktree, state_dir, branch, [phase.flow for phase in request.table])
    elif of_round and own_ledger:
        interrupted, _ = _left_by_an_earlier_drive(request, state_dir)

    stopped, _ = await _run_setup_rows(
        request,
        state_dir,
        consumed,
        restart=of_round and not gated and not resumed,
        interrupted=interrupted,
        fixing_round=_fix_round(worktree, state_dir, branch, typed=True) if fixing else None,
    )
    if stopped is not None:
        return stopped, request
    if fixing and resumed:
        await _require_screened_fixes(request, state_dir)
    elif of_round and resumed:
        # With `R2` ticked the table would start the fixes without looking for a newer review file.
        await asyncio.to_thread(require_screened_round, worktree, state_dir, branch)

    try:
        require_ledger(worktree, state_dir, branch)
    except RecordError as error:
        raise RecordError(f"{error}; {SETUP_CREATES_LEDGER}") from None
    if not gated:
        stopped = await _gate(request, state_dir, drive, consumed)
        if stopped is not None:
            return stopped, request
    return None, request


def _steps_a_session_left(worktree: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    """`R5s` and `R5o`, each while `ClosingFilesRecord` holds a digest of its file that is not the
    SHA-256 of the file's bytes at `HEAD`: a typed call left it and its commit did not land. The
    file on disk is not asked, since `Observations.start` has dropped the block by then."""
    digests = ClosingFilesRecord(worktree, state_dir, branch).read()
    files = {
        REVIEW_STATISTICS_ENTRY: plain_path(statistics_path(state_dir, branch)),
        REVIEW_OBSERVATIONS_ENTRY: observations_path(worktree, state_dir, branch)
        .relative_to(worktree)
        .as_posix(),
    }

    def is_at_head(rel: str) -> bool:
        head = bytes_at_head(worktree, rel)
        return head is not None and hashlib.sha256(head).hexdigest() == digests[rel]

    return tuple(entry for entry, rel in files.items() if rel in digests and not is_at_head(rel))


def _reopen_loop_ticks(worktree: Path, state_dir: str, branch: str, *, typed: bool) -> None:
    entries = [entry for row in LOOP_ROWS.values() for entry in _owned_entries(row)]
    reopen_uncommitted_tick(worktree, state_dir, branch, entries, marks=(DONE_VALUE,))
    for row in LOOP_ROWS.values():
        reopen_index_ticks(worktree, loop_path(row.index, state_dir=state_dir, branch=branch))
    _reopen_test_fix_ticks(
        worktree, state_dir, branch, entry_id=RUN_GATES_ENTRY, gate_key=TASK_GATE_KEY
    )
    if typed:
        _reopen_failed_round_ticks(worktree, state_dir, branch, _TASK_TURNS)


def _reopen_failed_round_ticks(
    worktree: Path, state_dir: str, branch: str, turns: _TestTurns
) -> None:
    """Does nothing once the tests' ledger entry is resolved."""
    if _entry_mark(worktree, state_dir, branch, turns.entry) != OPEN_VALUE:
        return
    # The interactive-tests row meets the same unreadable file and asks about it.
    with contextlib.suppress(RecordError):
        failed = turns.read(worktree, state_dir, branch).last_failed
        if failed:
            reopen_index_ticks(worktree, merged_index_path(state_dir, branch, failed))


def _reopen_test_fix_ticks(
    worktree: Path, state_dir: str, branch: str, *, entry_id: str, gate_key: str
) -> None:
    """Does nothing once `entry_id`, the gates' ledger entry, is resolved."""
    if _entry_mark(worktree, state_dir, branch, entry_id) == OPEN_VALUE:
        for plan in list_fix_plan_indices(worktree, state_dir, branch, gate_key):
            reopen_index_ticks(worktree, plan.rel)


def _owned_entries(row: LoopRow) -> list[str]:
    entries = [] if row.ledger_entry is None else [row.ledger_entry]
    if row.generator is not None:
        entries.append(row.generator.review_entry)
        if row.generator.meta is not None:
            entries.append(row.generator.meta.entry)
    return entries


async def _run_table(
    request: EngineRequest,
    state_dir: str,
    drive: Callable[[str], None],
    consumed: list[int],
    *,
    push_answered: bool,
) -> EngineOutcome:
    worktree = request.worktree
    branch = request.branch
    rows = request.table
    typed = request.terminal is not None
    ended: set[str] = set()
    index = 0
    while index < len(rows):
        phase = rows[index]
        runner = _runner(phase)
        walker = open_walker(worktree, branch, request.graphs[phase.flow])
        of_tests, of_fixes = _TURNS_BY_TESTS.get(phase.flow), _TURNS_BY_FIXES.get(phase.flow)
        if _resolved(phase, walker, worktree, state_dir, branch, typed=typed):
            drive(RESOLVED_NARRATION.format(flow=phase.flow))
            if of_tests is not None:
                await _end_marked_tests(request, state_dir, drive, of_tests)
            index += 1
            continue
        if of_tests is not None and _fixes_come_first(request, state_dir, of_tests, ended):
            index += 1
            continue
        entries = read_ledger_entries(worktree, state_dir, branch)
        not_run = _unowned_open_entry(request, phase, entries)
        if not_run is None and not typed and of_tests is not None:
            not_run = of_tests.entry
        if not_run is not None:
            raise _unowned_fault(request, not_run)
        if phase.flow in ended:
            raise _ended_fault(phase, entries)
        if typed and phase.flow == FIX_ITEMS_PHASE.flow and request.fixes_planned:
            await asyncio.to_thread(require_screened_round, worktree, state_dir, branch)
        result = await _committing_reports(request, runner(request, phase, state_dir))
        _extend(request, consumed, result.consumed)
        if result.kind != "handed_off":
            return EngineOutcome(result.kind, consumed=tuple(consumed))
        await _raise_on_held_push(request)
        ended.add(phase.flow)
        if of_tests is not None:
            ended.discard(of_tests.fixes)
        elif of_fixes is not None:
            ended.discard(of_fixes.tests)
            left = _test_round(worktree, state_dir, branch, of_fixes)
            if left is not None and left.fixing is not None:
                raise ValueError(FIXES_LEFT_OPEN.format(flow=phase.flow, index=left.fixing))
        request = replace(request, row_ran=True)
        if phase.flow == FIX_PLANNING_PHASE.flow:
            request = replace(request, fixes_planned=True)
        index = 0

    entries = read_ledger_entries(worktree, state_dir, branch)
    entry = first_open_entry(entries)
    if entry is not None:
        owner = owning_phase(request.table, entry)
        if owner is not None:
            raise _ended_fault(owner, entries)
        raise _unowned_fault(request, entry)
    if typed:
        return await _screened_hand_off(
            request, state_dir, drive, consumed, ended=ended, push_answered=push_answered
        )
    await _note_checks_owed(request, state_dir)
    return _hand_off(drive, consumed)


async def _run_setup_rows(
    request: EngineRequest,
    state_dir: str,
    consumed: list[int],
    *,
    restart: bool,
    interrupted: tuple[str, ...] = (),
    fixing_round: int | None = None,
) -> tuple[EngineOutcome | None, str | None]:
    """The outcome that stops the drive, or `None` when every row passed; then the last row's
    `screened_checklist`."""
    screened: str | None = None
    for phase in request.setup:
        setup = await _committing_reports(
            request,
            run_setup(
                SetupRequest(
                    branch=request.branch,
                    worktree=request.worktree,
                    main_repo=request.main_repo,
                    state_dir=state_dir,
                    graph=request.graphs[phase.flow],
                    log_path=request.log_path,
                    formatter=request.formatter,
                    observations=request.observations,
                    narrate=request.narrator(phase.narration),
                    plugin_dir=request.plugin_dir,
                    command=request.command,
                    shared_args=request.shared_args,
                    environ=request.environ,
                    venv=request.venv,
                    scratch=request.scratch,
                    plugin_dir_added=request.plugin_dir_added,
                    engine=request.engine,
                    graph_files=request.graph_files,
                    remote_skipped=request.remote_skipped,
                    run_reports=request.run_reports,
                    restart=restart,
                    interrupted_paths=interrupted,
                    terminal=request.terminal,
                    fixing_round=fixing_round,
                ),
            ),
        )
        _extend(request, consumed, setup.consumed)
        if setup.kind != "passed":
            return EngineOutcome(setup.kind, consumed=tuple(consumed)), None
        screened = setup.screened_checklist
        await _raise_on_held_push(request)
    return None, screened


async def _run_docs_rows(
    request: EngineRequest, state_dir: str, consumed: list[int], resumed: str | None
) -> EngineOutcome:
    """`resumed` is the flow of the row a terminal drive goes on with, or `None`."""
    worktree, branch = request.worktree, request.branch
    drive = request.narrator(DRIVE_NARRATION)
    flows = [phase.flow for phase in request.table]
    if resumed in flows:
        store = TerminalRecordStore(worktree, state_dir, branch)
        record = await asyncio.to_thread(store.read)
        checklist = None if record is None else record.checklist
        request = replace(request, screened_checklist=checklist)
    while True:
        if resumed is None and not unfinished_docs_end_of_run(worktree, state_dir, branch):
            for line in reopen_uncommitted_ticks(worktree, state_dir, branch):
                drive(REOPENED_NARRATION.format(line=line))
        if resumed not in flows:
            stopped, screened = await _run_setup_rows(request, state_dir, consumed, restart=True)
            if stopped is not None:
                return stopped
            request = replace(request, screened_checklist=screened)
            discard_walk(worktree, state_dir, branch, flows)
        try:
            return await _run_docs_table(request, state_dir, drive, consumed)
        except ChecklistEdited:
            if request.terminal is None:
                raise
            drive(CHECKLIST_EDITED_NARRATION)
            resumed = None


async def _run_docs_table(
    request: EngineRequest,
    state_dir: str,
    drive: Callable[[str], None],
    consumed: list[int],
) -> EngineOutcome:
    for phase in request.table:
        result = await _committing_reports(request, _runner(phase)(request, phase, state_dir))
        _extend(request, consumed, result.consumed)
        if result.kind != "handed_off":
            return EngineOutcome(result.kind, consumed=tuple(consumed))
        await _raise_on_held_push(request)
    return _hand_off(drive, consumed)


def _runner(phase: Phase) -> _RowRunner:
    runner = _ROW_RUNNERS.get(phase.flow)
    if runner is None:
        raise ValueError(NO_RUNNER.format(flow=phase.flow))
    return runner


async def _committing_reports(request: EngineRequest, row: Awaitable[_Ran]) -> _Ran:
    target = request.run_reports
    if target is None:
        return await row
    run = (target.repo_root, target.state_dir, target.branch)
    before = held_run_reports(*run)
    ran = await row
    wrapper = commit_wrapper_path(request.main_repo)
    if request.terminal is not None and request.engine != DOCS_ENGINE:
        line = await commit_run_reports(wrapper, *run)
    else:
        line = await commit_row_reports(wrapper, *run, before)
    if line is not None:
        request.narrator(DRIVE_NARRATION)(line)
    return ran


async def _screened_hand_off(
    request: EngineRequest,
    state_dir: str,
    drive: Callable[[str], None],
    consumed: Sequence[int],
    *,
    ended: Collection[str],
    push_answered: bool,
) -> EngineOutcome:
    """`ended` is the flows of the rows this pass ran; `push_answered` is `_run_rows`'."""
    if any(flow in _LEDGER_ROUND_FLOWS for flow in ended):
        await _require_screened_fixes(request, state_dir)
    elif request.row_ran:
        of_round = request.engine == USER_REVIEW_ENGINE
        check = require_screened_round if of_round else require_screened_prompt
        await asyncio.to_thread(check, request.worktree, state_dir, request.branch)
    already_finished = not request.row_ran
    if already_finished and request.engine == USER_REVIEW_ENGINE:
        already_finished = not await asyncio.to_thread(
            round_is_finishing,
            request.worktree,
            state_dir,
            request.branch,
            request.graphs[REVIEW_COMPLETE_PHASE.flow],
            push_answered=push_answered,
        )
    await _note_checks_owed(request, state_dir)
    return replace(_hand_off(drive, consumed), already_finished=already_finished)


async def _note_checks_owed(request: EngineRequest, state_dir: str) -> None:
    if request.engine != USER_REVIEW_ENGINE:
        return
    with contextlib.suppress(OSError, RecordError):
        await asyncio.to_thread(note_checks_owed, request.worktree, state_dir, request.branch)


def _hand_off(drive: Callable[[str], None], consumed: Sequence[int]) -> EngineOutcome:
    drive(HANDOFF_NARRATION.format(entry=NEXT_DONE))
    return EngineOutcome("handed_off", consumed=tuple(consumed))


def _unowned_open_entry(
    request: EngineRequest, phase: Phase, entries: Sequence[LedgerEntry]
) -> str | None:
    ids = [entry.id for entry in entries]
    if not phase.entries or phase.entries[0] not in ids:
        return None
    screen = SCREEN_ENTRIES.get(request.engine)
    screen_id = None if screen is None else screen[0]
    for entry in entries[: ids.index(phase.entries[0])]:
        if (
            entry.mark == OPEN_VALUE
            and entry.id != screen_id
            and owning_phase(request.table, entry.id) is None
        ):
            return entry.id
    return None


def _read_task_test_round(worktree: Path, state_dir: str, branch: str) -> TestRound:
    return read_test_round(worktree, state_dir, branch)


def _read_ledger_rounds_test_round(worktree: Path, state_dir: str, branch: str) -> TestRound:
    number = _fix_round(worktree, state_dir, branch, typed=True)
    return read_review_test_round(worktree, state_dir, branch, number)


_TASK_TURNS: Final = _TestTurns(
    INTERACTIVE_TESTS_PHASE.flow, TEST_ROUND_FIXES_PHASE.flow, QA_ENTRY, _read_task_test_round
)
_ROUND_TURNS: Final = _TestTurns(
    REVIEW_INTERACTIVE_TESTS_PHASE.flow,
    REVIEW_TEST_ROUND_FIXES_PHASE.flow,
    REVIEW_QA_ENTRY,
    _read_ledger_rounds_test_round,
)
_TURNS_BY_TESTS: Final[Mapping[str, _TestTurns]] = MappingProxyType(
    {turns.tests: turns for turns in (_TASK_TURNS, _ROUND_TURNS)}
)
_TURNS_BY_FIXES: Final[Mapping[str, _TestTurns]] = MappingProxyType(
    {turns.fixes: turns for turns in (_TASK_TURNS, _ROUND_TURNS)}
)


def _test_round(worktree: Path, state_dir: str, branch: str, turns: _TestTurns) -> TestRound | None:
    """`None` when a file it is read from cannot be read: the interactive-tests row meets the same
    file and asks about it."""
    try:
        return turns.read(worktree, state_dir, branch)
    except RecordError:
        return None


def _fixes_come_first(
    request: EngineRequest, state_dir: str, turns: _TestTurns, ended: set[str]
) -> bool:
    """Whether the interactive-tests row, which is not resolved, is passed over for the fixes of
    the last failed round. When it is not, an agent of the fixes that is still out is forgotten,
    and a list that cannot be read takes the row out of `ended`."""
    terminal, worktree, branch = request.terminal, request.worktree, request.branch
    if terminal is None or _entry_mark(worktree, state_dir, branch, turns.entry) in RESOLVED_VALUES:
        return False
    test_round = _test_round(worktree, state_dir, branch, turns)
    if test_round is None:
        ended.discard(turns.tests)
    elif test_round.failed:
        if test_round.fixing is not None and (
            turns.tests in ended or terminal.resumes(turns.fixes)
        ):
            return True
        if _parked_at_a_function(
            open_walker(worktree, branch, request.graphs[turns.fixes]), worktree, branch
        ):
            return True
    _forget_agents(request, turns.fixes)
    return False


async def _end_marked_tests(
    request: EngineRequest, state_dir: str, drive: Callable[[str], None], turns: _TestTurns
) -> None:
    """Ends what a tester or an agent of the fixes that is still out leaves once `E` or `R4` is
    marked: the dev server, which only the row or the next `run` stops otherwise, and the return the
    drive still waits for."""
    if request.terminal is None:
        return
    left = await stop_dev_server(request.worktree, state_dir, request.branch)
    if left is not None:
        drive(left)
    _forget_agents(request, turns.tests, turns.fixes)


def _forget_agents(request: EngineRequest, *flows: str) -> None:
    terminal = request.terminal
    if terminal is not None and any(terminal.resumes(flow) for flow in flows):
        terminal.abandon()
        request.observations.abandon_sessions()


async def _gate(
    request: EngineRequest,
    state_dir: str,
    narrate: Callable[[str], None],
    consumed: list[int],
) -> EngineOutcome | None:
    gate = await check_graphs(
        worktree=request.worktree,
        state_dir=state_dir,
        branch=request.branch,
        graphs=request.graph_files,
        wrapper=commit_wrapper_path(request.main_repo),
        narrate=narrate,
    )
    _extend(request, consumed, gate.consumed)
    if gate.kind == "parked":
        return EngineOutcome("park", consumed=tuple(consumed))
    if gate.kind == "stop":
        return EngineOutcome("graph_stop", consumed=tuple(consumed), detail=gate.detail)
    return None


def _reopen_docs_ticks_at_a_signal(request: EngineRequest, state_dir: str) -> None:
    worktree, branch = request.worktree, request.branch
    drive = request.narrator(DRIVE_NARRATION)
    try:
        if read_current_branch(worktree) != branch or unfinished_docs_end_of_run(
            worktree, state_dir, branch
        ):
            return
        opened = reopen_uncommitted_ticks(worktree, state_dir, branch)
    except (RecordError, OSError, ValueError) as error:
        drive(NOT_REOPENED_NARRATION.format(reason=" ".join(str(error).split())))
        return
    for line in opened:
        drive(REOPENED_NARRATION.format(line=line))


async def _act_before_rows(request: EngineRequest, state_dir: str, kind: PlanningKind) -> StopKind:
    on_docs = request.engine == DOCS_ENGINE
    if on_docs:
        _reopen_docs_ticks_at_a_signal(request, state_dir)
    first = (request.setup if on_docs else request.table or request.setup)[0]
    return await _act(
        PlanningOutcome(kind),
        request,
        request.graphs[first.flow],
        state_dir,
        request.narrator(first.narration),
    )


async def _act(
    outcome: PlanningOutcome,
    request: EngineRequest,
    graph: FlowGraph,
    state_dir: str,
    narrate: Callable[[str], None],
) -> StopKind:
    return await act_on_exit(
        outcome,
        graph=graph,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=request.branch,
        wrapper=commit_wrapper_path(request.main_repo),
        observations=request.observations,
        narrate=narrate,
        now=datetime.now(UTC),
        reentry_command=REENTRY_COMMANDS[request.engine],
        users_files=outcome.users_files,
    )


async def _run_planning_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    graph = request.graphs[phase.flow]
    narrate = request.narrator(phase.narration)
    outcome = await run_planning(
        PlanningRequest(
            branch=request.branch,
            worktree=request.worktree,
            main_repo=request.main_repo,
            plugin_dir=request.plugin_dir,
            graph=graph,
            log_path=request.log_path,
            formatter=request.formatter,
            plugin_dir_added=request.plugin_dir_added,
            command=request.command,
            shared_args=request.shared_args,
            environ=request.environ,
            venv=request.venv,
            scratch=request.scratch,
            observations=request.observations,
            narrate=narrate,
            run_reports=request.run_reports,
            terminal=request.terminal,
        )
    )
    kind = await _act(outcome, request, graph, state_dir, narrate)
    return _RowResult(kind, outcome.consumed)


async def _run_loop_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    return await _drive_loop(request, phase, state_dir, LOOP_ROWS[phase.flow])


async def _run_fix_items_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    typed = request.terminal is not None
    number = _fix_round(request.worktree, state_dir, request.branch, typed=typed)
    fix_items = FixItems(
        unfinished=request.fix_unfinished,
        planned_in_this_drive=request.fixes_planned,
        round_number=number if typed else None,
    )
    return await _drive_loop(request, phase, state_dir, fix_item_row(number), fix_items)


async def _drive_loop(
    request: EngineRequest,
    phase: Phase,
    state_dir: str,
    row: LoopRow,
    fix_items: FixItems | None = None,
    *,
    own_unit: Callable[[str], bool] | None = None,
    keeps_dispatch_count: bool = False,
) -> _RowResult:
    graph = request.graphs[phase.flow]
    narrate = request.narrator(phase.narration)
    outcome = await run_entry_loop(
        LoopRequest(
            branch=request.branch,
            worktree=request.worktree,
            main_repo=request.main_repo,
            plugin_dir=request.plugin_dir,
            graph=graph,
            log_path=request.log_path,
            formatter=request.formatter,
            plugin_dir_added=request.plugin_dir_added,
            command=request.command,
            shared_args=request.shared_args,
            environ=request.environ,
            venv=request.venv,
            scratch=request.scratch,
            observations=request.observations,
            narrate=narrate,
            row=row,
            run_reports=request.run_reports,
            fix_items=fix_items,
            terminal=request.terminal,
            own_unit=own_unit,
            keeps_dispatch_count=keeps_dispatch_count,
        )
    )
    kind = await act_on_loop_exit(
        outcome,
        row=row,
        graph=graph,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=request.branch,
        observations=request.observations,
        narrate=narrate,
        now=datetime.now(UTC),
    )
    return _RowResult(kind, outcome.consumed)


async def _run_interactive_tests_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    outcome = await run_interactive_tests_row(
        _single_row_request(request, phase, state_dir), call_ends=request.call_ends
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_interactive_tests_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_interactive_tests_row(
        _single_row_request(request, phase, state_dir),
        call_ends=request.call_ends,
        scope=round_qa(number),
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_test_round_fixes_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    test_round = _test_round(request.worktree, state_dir, request.branch, _TASK_TURNS)
    if test_round is None:
        # The table starts again, and the interactive-tests row asks about the file.
        return _RowResult("handed_off", ())
    return await _drive_loop(
        request,
        phase,
        state_dir,
        test_round_fix_row(test_round.last_failed),
        own_unit=names_test_round_fix(test_round.last_failed),
        keeps_dispatch_count=True,
    )


async def _run_review_test_round_fixes_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    test_round = _test_round(request.worktree, state_dir, request.branch, _ROUND_TURNS)
    if test_round is None:
        # The table starts again, and the interactive-tests row asks about the file.
        return _RowResult("handed_off", ())
    number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    return await _drive_loop(
        request,
        phase,
        state_dir,
        review_test_round_fix_row(number, test_round.last_failed),
        FixItems(unfinished=False, round_number=number, names=names_a_review_test_round_fix),
        own_unit=names_review_test_round_fix(number, test_round.last_failed),
        keeps_dispatch_count=True,
    )


async def _run_gates_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_gates_row(
        RunGatesRequest(
            branch=request.branch,
            worktree=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            graph=request.graphs[phase.flow],
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrator(phase.narration),
            environ=request.environ,
            plugin_dir=request.plugin_dir,
            plugin_dir_added=request.plugin_dir_added,
            command=request.command,
            shared_args=request.shared_args,
            venv=request.venv,
            scratch=request.scratch,
            run_reports=request.run_reports,
            terminal=request.terminal,
            call_ends=request.call_ends,
        )
    )
    return _RowResult(outcome.kind, outcome.consumed)


def _single_row_request(request: EngineRequest, phase: Phase, state_dir: str) -> RowRequest:
    return RowRequest(
        branch=request.branch,
        worktree=request.worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        graph=request.graphs[phase.flow],
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrator(phase.narration),
        environ=request.environ,
        plugin_dir=request.plugin_dir,
        plugin_dir_added=request.plugin_dir_added,
        command=request.command,
        shared_args=request.shared_args,
        venv=request.venv,
        scratch=request.scratch,
        run_reports=request.run_reports,
        terminal=request.terminal,
        screened_checklist=request.screened_checklist,
    )


async def _run_docs_survey_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_docs_survey_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_statistics_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_statistics_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_observations_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_observations_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_clarification_digest_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    outcome = await run_clarification_digest_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_run_complete_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_run_complete_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_fix_planning_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_fix_planning_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_ui_test_plan_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_ui_test_plan_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_gates_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    typed = request.terminal is not None
    outcome = await run_review_gates_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        fix_unfinished=request.fix_unfinished,
        round_number=(
            _fix_round(request.worktree, state_dir, request.branch, typed=True) if typed else None
        ),
        call_ends=request.call_ends if typed else never_ends,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_docs_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_review_docs_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_statistics_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_review_statistics_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_observations_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_review_observations_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_digest_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    outcome = await run_review_digest_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_review_complete_row(
    request: EngineRequest, phase: Phase, state_dir: str
) -> _RowResult:
    number = None
    if request.terminal is not None:
        number = _fix_round(request.worktree, state_dir, request.branch, typed=True)
    # A drive killed right after the row's commit of `R5` leaves the record.
    await _note_checks_owed(request, state_dir)
    outcome = await run_review_complete_row(
        _single_row_request(request, phase, state_dir),
        worked_in_this_drive=request.row_ran,
        round_number=number,
    )
    return _RowResult(outcome.kind, outcome.consumed)


async def _run_catalog_row(request: EngineRequest, phase: Phase, state_dir: str) -> _RowResult:
    outcome = await run_catalog_row(_single_row_request(request, phase, state_dir))
    return _RowResult(outcome.kind, outcome.consumed)


_ROW_RUNNERS: Final[Mapping[str, _RowRunner]] = MappingProxyType(
    {
        PLANNING_PHASE.flow: _run_planning_row,
        **{flow: _run_loop_row for flow in LOOP_ROWS},
        INTERACTIVE_TESTS_PHASE.flow: _run_interactive_tests_row,
        TEST_ROUND_FIXES_PHASE.flow: _run_test_round_fixes_row,
        RUN_GATES_PHASE.flow: _run_gates_row,
        DOCS_SURVEY_PHASE.flow: _run_docs_survey_row,
        STATISTICS_PHASE.flow: _run_statistics_row,
        OBSERVATIONS_PHASE.flow: _run_observations_row,
        CLARIFICATION_DIGEST_PHASE.flow: _run_clarification_digest_row,
        RUN_COMPLETE_PHASE.flow: _run_run_complete_row,
        FIX_PLANNING_PHASE.flow: _run_fix_planning_row,
        FIX_ITEMS_PHASE.flow: _run_fix_items_row,
        UI_TEST_PLAN_PHASE.flow: _run_ui_test_plan_row,
        REVIEW_INTERACTIVE_TESTS_PHASE.flow: _run_review_interactive_tests_row,
        REVIEW_TEST_ROUND_FIXES_PHASE.flow: _run_review_test_round_fixes_row,
        REVIEW_RUN_GATES_PHASE.flow: _run_review_gates_row,
        REVIEW_DOCS_PHASE.flow: _run_review_docs_row,
        REVIEW_STATISTICS_PHASE.flow: _run_review_statistics_row,
        REVIEW_OBSERVATIONS_PHASE.flow: _run_review_observations_row,
        REVIEW_DIGEST_PHASE.flow: _run_review_digest_row,
        REVIEW_COMPLETE_PHASE.flow: _run_review_complete_row,
        DOCS_CATALOG_PHASE.flow: _run_catalog_row,
    }
)


def _resolved(
    phase: Phase, walker: Walker, worktree: Path, state_dir: str, branch: str, *, typed: bool
) -> bool:
    if phase.flow == PLANNING_PHASE.flow:
        return planning_resolved(walker, worktree, state_dir, branch)
    turns = _TURNS_BY_TESTS.get(phase.flow)
    if turns is not None:
        resolved = _function_row_resolved(
            walker, worktree, state_dir, branch, turns.entry, call_is_open=True
        )
        return resolved or _tests_marked_by_hand(
            walker, worktree, state_dir, branch, entry_id=turns.entry, typed=typed
        )
    turns = _TURNS_BY_FIXES.get(phase.flow)
    if turns is not None:
        if not typed or _entry_mark(worktree, state_dir, branch, turns.entry) in RESOLVED_VALUES:
            return True
        test_round = _test_round(worktree, state_dir, branch, turns)
        # Unread, the row must stay open: resolved, it would let the gates start with the tests'
        # entry open.
        return (
            test_round is not None
            and test_round.fixing is None
            and not _parked_at_a_function(walker, worktree, branch)
        )
    if phase.flow == RUN_GATES_PHASE.flow:
        return _function_row_resolved(walker, worktree, state_dir, branch, RUN_GATES_ENTRY)
    if phase.flow == DOCS_SURVEY_PHASE.flow:
        resolved = _function_row_resolved(
            walker, worktree, state_dir, branch, DOCS_ENTRY, call_is_open=True
        )
        return resolved or (
            typed
            and _docs_marked_by_hand(
                walker, worktree, state_dir, branch, entry_id=DOCS_ENTRY, run=TASK_RUN
            )
        )
    if phase.flow == STATISTICS_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, STATISTICS_ENTRY, call_is_open=True
        )
    if phase.flow == OBSERVATIONS_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, OBSERVATIONS_ENTRY, call_is_open=True
        )
    if phase.flow == CLARIFICATION_DIGEST_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, CLARIFICATION_DIGEST_ENTRY, call_is_open=True
        )
    if phase.flow == RUN_COMPLETE_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, RUN_COMPLETE_ENTRY, call_is_open=True
        )
    if phase.flow == FIX_PLANNING_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, FIX_PLANNING_ENTRIES[-1], call_is_open=True
        )
    if phase.flow == FIX_ITEMS_PHASE.flow:
        fixes = fix_item_row(_fix_round(worktree, state_dir, branch, typed=typed))
        return fixes_resolved(walker, worktree, state_dir, branch, fixes)
    if phase.flow == UI_TEST_PLAN_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, UI_TEST_PLAN_ENTRY, call_is_open=True
        )
    if phase.flow == REVIEW_RUN_GATES_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, USER_REVIEW_RUN_GATES_ENTRY
        )
    if phase.flow == REVIEW_DOCS_PHASE.flow:
        resolved = _function_row_resolved(
            walker, worktree, state_dir, branch, REVIEW_DOCS_ENTRY, call_is_open=True
        )
        if resolved or not typed:
            return resolved
        run = review_round_run(_fix_round(worktree, state_dir, branch, typed=True))
        return _docs_marked_by_hand(
            walker, worktree, state_dir, branch, entry_id=REVIEW_DOCS_ENTRY, run=run
        )
    if phase.flow == REVIEW_STATISTICS_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, REVIEW_STATISTICS_ENTRY, call_is_open=True
        )
    if phase.flow == REVIEW_OBSERVATIONS_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, REVIEW_OBSERVATIONS_ENTRY, call_is_open=True
        )
    if phase.flow == REVIEW_DIGEST_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, REVIEW_DIGEST_ENTRY, call_is_open=True
        )
    if phase.flow == REVIEW_COMPLETE_PHASE.flow:
        return _function_row_resolved(
            walker, worktree, state_dir, branch, ROUND_COMPLETE_ENTRY, call_is_open=True
        )
    row = LOOP_ROWS.get(phase.flow)
    if row is None:
        raise ValueError(NO_RUNNER.format(flow=phase.flow))
    return loop_resolved(walker, worktree, state_dir, branch, row)


def _function_row_resolved(
    walker: Walker,
    worktree: Path,
    state_dir: str,
    branch: str,
    entry_id: str,
    *,
    call_is_open: bool = False,
) -> bool:
    """`call_is_open` makes a saved `Call` keep the row unresolved, as a function park does."""
    if _entry_mark(worktree, state_dir, branch, entry_id) not in RESOLVED_VALUES:
        return False
    try:
        saved = current_step(walker, worktree, branch).action
    except ValueError:
        return True
    if isinstance(saved, Call):
        return not call_is_open
    return not _parked_at_a_function(walker, worktree, branch)


def _parked_at_a_function(walker: Walker, worktree: Path, branch: str) -> bool:
    """Whether the saved walk is an `Interrupt` at a function node resuming at itself; a walk the
    store cannot read is none."""
    try:
        saved = current_step(walker, worktree, branch).action
    except ValueError:
        return False
    return (
        isinstance(saved, Interrupt)
        and isinstance(walker.graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    )


def _entry_mark(worktree: Path, state_dir: str, branch: str, entry_id: str) -> str | None:
    entries = read_ledger_entries(worktree, state_dir, branch)
    return next((entry.mark for entry in entries if entry.id == entry_id), None)


def _tests_marked_by_hand(
    walker: Walker, worktree: Path, state_dir: str, branch: str, *, entry_id: str, typed: bool
) -> bool:
    """Whether `entry_id` holds a mark and the row need not finish its own tick of it, which a
    headless drive never does. Asked only of a walk `_function_row_resolved` keeps the row open
    for."""
    if _entry_mark(worktree, state_dir, branch, entry_id) not in RESOLVED_VALUES:
        return False
    if not typed:
        return True
    saved = current_step(walker, worktree, branch).action
    return not (isinstance(saved, Call | Interrupt) and saved.node in _OWN_TICK_NODES)


def _docs_marked_by_hand(
    walker: Walker, worktree: Path, state_dir: str, branch: str, *, entry_id: str, run: str
) -> bool:
    """Whether `entry_id` holds a mark that the function the walk is saved at cannot have set; `run`
    is the run whose section of the target list is meant. Asked only of a walk
    `_function_row_resolved` keeps the row open for. In a round the mark is one `HEAD` holds, since
    a typed start takes back any other."""
    mark = _entry_mark(worktree, state_dir, branch, entry_id)
    if mark not in RESOLVED_VALUES:
        return False
    saved = current_step(walker, worktree, branch).action
    node = walker.graph.nodes.get(saved.node) if isinstance(saved, Call | Interrupt) else None
    function = node.function if isinstance(node, FunctionNode) else None
    if function == TICK_DOCS_SURVEY:
        return False
    if function == SETTLE_DOCS_PHASE_OFF:
        return mark != SKIPPED_VALUE
    if function == COMMIT_DOCS_TARGETS:
        return not _nothing_to_document(worktree, state_dir, branch, run)
    return True


def _nothing_to_document(worktree: Path, state_dir: str, branch: str, run: str) -> bool:
    path = worktree / DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
    try:
        text = docs_list_text(path)
        return text is not None and isinstance(
            parse_docs_targets(text, path, run=run), NothingToDocument
        )
    except RecordError:
        return False


def _extend(request: EngineRequest, consumed: list[int], more: Sequence[int]) -> None:
    for index in more:
        if index not in consumed:
            consumed.append(index)
    if request.terminal is not None:
        request.terminal.note_consumed(more)


def _unowned_fault(request: EngineRequest, entry: str) -> ValueError:
    return ValueError(UNOWNED_OPEN_ENTRY.format(entry=entry, engine=request.engine))


def _ended_fault(phase: Phase, entries: Sequence[LedgerEntry]) -> ValueError:
    open_ids = [
        entry.id for entry in entries if entry.id in phase.entries and entry.mark == OPEN_VALUE
    ]
    return ValueError(
        ENDED_STILL_OPEN.format(flow=phase.flow, open_ids=", ".join(open_ids) or _NO_OPEN_IDS)
    )
