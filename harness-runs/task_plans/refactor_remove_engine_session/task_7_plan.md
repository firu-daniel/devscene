### Task 7 — Remove the headless arms and the gate launcher binding from the implementation forks and cores

**Goal:** the two autonomous implementation forks and the cores they run hold no text that only a headless session would read. The gate launcher binding goes with them: only headless sessions had a value for it, and every other flow bound `none`.

**Depends on:** Task 5, which left each autonomous command one entry point, a person in a terminal, and deleted **A round the run driver started**; and Task 6, which owns the ask-vs-assume policy and the clarification channel these forks cite.

**What must stay.** The run driver may have parked this branch before a person goes on in a terminal, so each fork keeps `<park_answer_lookup>` and the rules on which answered pairs reach which agent. The ledger may record `remote-skipped: qa`, so the fixes fork keeps Override K.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`
- `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`
- `plugin/instructions/mode_contract.md`

**Work:**

- [ ] Both autonomous forks: `<escalate>` and `<ask>` surface live and write no file. The task fork keeps its heading; the fixes fork's becomes ``### `<escalate>` / `<ask>` — the clarification reroute``, and that fork's own binding rows cite the new heading. The user-review command no longer quotes the heading: Task 5 removed that citation. Keep the policy's exceptions, and tearing down the dev server before stopping. The task fork's **A workflow park point.** surfaces the per-task file's section and the hand route live, for the checkout the session runs in; drop the question file and the GitHub job. **The Phase G answer lookup.** now finds only a park the run driver raised.
- [ ] Remove `<gate_launcher>` everywhere: both cores' binding tables, `mode_contract.md`, the four forks' rows, and the note under Phase G. In G.1, step 2 issues the run form directly. Keep the steps numbered 1 to 4, with steps 1 and 4 byte for byte: the flow host holds its own lines equal to them. "Once per label" now names the run form alone.
- [ ] Cores: delete the sentences about a run resumed in a new GitHub job, in G.1's round cap and in G.2's questions. In G.1 step 2 and in D.2's Run gates bullet, "after a pause or a stall-watchdog restart" becomes "after a pause": the watchdog restarts only runs the watcher launched. In the fixes core, QA.0 also runs when `R4` is `[-]`; drop "in a headless round too". The run driver and its suites read parts of both cores, so keep these byte for byte: every heading that holds a fenced prompt, the fenced blocks themselves, the inline `Heartbeat:` text, and the `fixable: 0` park's routes. The G.2, D.2 and QA.0 edits above change only the prose around them.
- [ ] Fixes fork, on a round the driver partly ran: the roll-up of assumptions applies where `R3` was already resolved when this session entered, instead of citing the deleted paragraph. Keep the rules by which a session that skipped a step reports what the driver did.
- [ ] Task fork: delete the sentence that says the run driver records reports on the script-driven path, and the retired `## Override K` section, whose one citer in the plugin, `plugin/docs/AUTONOMOUS_FLOW.md`, Task 8 repoints to `## Override L`. In both forks a push answered `refused` needs no action; drop that it fails the run through the watcher. In the commit-point list, the copied prompt's commit is the watcher's, on a branch it prepared.

**Verification:**

- `git grep -n 'gate_launcher' -- plugin` finds only `plugin/docs/AUTONOMOUS_FLOW.md`, which Task 8 owns.
- `git grep -n 'the park-and-yield clarification reroute' -- plugin` has no hits.
- `git grep -nE '[Hh]eadless / watcher|PARKED:|GitHub (Actions )?job|launch-sandboxed-gates' -- plugin/instructions` has no hits.
- `git grep -nE 'remote job|through the watcher|stall-watchdog|headless round too' -- plugin/instructions` has no hits. Task 5 already cleared the ledger module's.
- `git diff` of the two cores shows no changed line inside a fenced block that holds a dispatch prompt, no changed heading, no changed `Heartbeat:` text, and no change to the `fixable: 0` park's routes.
- These stay in both forks byte for byte: the `<park_answer_lookup>` command, the `<commit_call>` value and `Phase G test-fix-plan-writer`. The task fork also keeps `Phase B review questions`, `Phase C2 review questions`, `Review park: `, `workflow park point: ` and `### Workflow change (applied by hand)`.
- Every binding a core still declares has a value in each of its forks.
- `cli/test/gate-launcher-entry-points.test.mjs` and `cli/test/run-gates-park-answer.test.mjs` pin the removed text and fail from this commit until Task 9.

**Deviations from plan:**

- Four statements the removal made false were corrected beyond the listed edits: the `<ask>` and `<park_answer_lookup>` rows of `mode_contract.md` and the `<park_answer_lookup>` rows of both cores (an autonomous fork no longer writes an answer file but still has a lookup); the fixes fork's `<next_step_note>` ("the watcher relaunches" the command, now "starts that round"); and that fork's `RU` flip rule ("park", now "run QA.0 again with the answer").
- In G.1's round-cap bullet only the new-GitHub-job sentence was deleted. "Both points above hold only where the checkout still holds that run's files" stays, because G.5 relies on the same condition.
