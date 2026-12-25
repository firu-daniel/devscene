### Task 5 — Remove the headless entry point from the three autonomous commands and the ledger module

**Goal:** the three autonomous commands and the pause and ledger module address one reader, the session of a flow a person typed in a terminal. That session still finds every step, also on a branch where the run driver already did part of the work.

**Depends on:** Task 2. No watcher launch starts one of these commands any more, and no prompt carries `THE RUN DRIVER STARTED THIS ROUND` or a headless-run clause.

**What the terminal session must still find.** On a branch the driver worked on, the ledger already exists and holds the driver's marks: `[x]` for what it did, `[-]` for what the run leaves out, and `remote-skipped: qa` on its run-mode line. The ordinary rules carry the session on: read the ledger, never reset it, skip every resolved entry, start at the first open one (§1.7). Keep those rules and every sentence that says the driver may have made or ticked an entry.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/commands/branch-start-user-review-fix-autonomous.md`
- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/commands/README.txt`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] The three commands: replace `## Two entry points, one engine` with the one way in: a person types the command on the branch, watches it live, and answers questions there. In the steps drop the headless arm of each "(manual) … (headless)" pair, and describe each fork's `<escalate>` / `<ask>` as surfacing live. Where step 6 of the plan command and step 7 of the user-review command gloss the fork's bindings, cite the binding by its row in the fork's `## Mode contract — bindings` table, and drop both the phrase `the park-and-yield clarification reroute` and the parenthesis that quotes the subsection's heading: Task 7 renames that heading in the fixes fork. Keep the `<MAIN_REPO>` rows and clauses byte for byte, twice in the user-review command.
- [ ] The user-review command: delete **A round the run driver started — after step 3.**, the references to it, and the first paragraph of `## Retaining improvement observations`, all of which fire only on the removed prompt. Its ordinary steps already cover such a round: step 6 resolves the paths and falls through on a resolved `R1`, and step 7 starts at the first open entry.
- [ ] Ledger §1.3: in both templates the parenthesis that ends the `- remote-skipped:` line becomes the text below, byte for byte, with the three spaces before it kept. Change nothing else inside the two fenced blocks. In the marker and switch rules, name the run driver as the writer of a `qa` skip.

  ```
  (written by the run driver of a headless run, read at this write; `none` for a flow started from a terminal)
  ```
- [ ] Ledger §1.4, §1.5 and §2.3: a fork that creates or re-seeds a ledger writes `remote-skipped: none`, reads no launch prompt, and seeds `[-]` from the `phases.*` flags alone. Delete the paragraph **A round the run driver started**, the two exceptions that point at it, and the pause note's launch-prompt sentence. Two more places in the module go with them:
  - §1.6, the `refused` value: the push guard refused the commits to send, and it needs no action. Drop that its record fails the run through the watcher.
  - §2.0: keep the two pauses a terminal session can meet, an operator's `<state_dir>/PAUSE` (§2.2) and the run's own pause on a sustained API overload (§2.5). Drop the usage limit, which the watcher places only on runs it launched, the remote job's time budget, and "in a remote job too". Make the heading's counts agree; nothing cites that heading. In §2.1's table, `PAUSE` is written by the operator.
- [ ] `plugin/commands/README.txt`: the watcher launches no command, so `/devscene:read-mention` is the one a script runs rather than a person.

**Verification:**

- `git grep -nE '[Hh]eadless / watcher|launch prompt|headless-run clause|THE RUN DRIVER STARTED|Two entry points' -- plugin/commands plugin/instructions/autonomous_pause_and_ledger.md` has no hits.
- `git grep -n 'park-and-yield clarification reroute' -- plugin/commands` has no hits.
- `git grep -nE 'remote job|through the watcher|stall-watchdog|usage limit' -- plugin/instructions/autonomous_pause_and_ledger.md` has no hits.
- Walk three branches through the changed text and find the next step each time: a new branch; a task branch whose ledger the driver closed up to `G`; a round whose ledger has `R0` to `R3` and `RU` resolved and `RG` open. Report the step each one reaches.
- `test_ledger_creation.py` of the flow host holds its templates equal to the §1.3 blocks, so it fails from this commit until Task 10 makes the same edit.

**Deviations from plan:**

- In the three commands, the "execution-context-agnostic" paragraph and the `<scripts_dir>` row's `autonomous-watcher.sh` clause also went: both described a launch by the watcher. The paragraph now says the command runs in the checkout it is typed in.
- Ledger §2.5: the `(API overload)` suffix is now said to tell the pause apart from an operator's, not from others "in the notification's log tail", which only a watcher run has.
