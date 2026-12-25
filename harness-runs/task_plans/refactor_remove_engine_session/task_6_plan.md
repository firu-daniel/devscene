### Task 6 — Remove the headless arms from the two planning forks and the prompt-injection screen

**Goal:** the two autonomous planning forks and the screen say what a session typed in a terminal does, and nothing that only a headless session would read.

**Depends on:** Task 5, after which each autonomous command has one entry point, a person in a terminal who answers questions live, and a fork that creates a ledger writes `remote-skipped: none`.

**What must stay readable.** The run driver parks by writing `question_<n>.md`, and a person may then go on from a terminal. So these forks still read answered pairs at the top level of the clarification directory, and the channel's format stays defined here: the driver, `/devscene:branch-answer`, the screen and the digest all rely on it.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
- `plugin/instructions/prompt_injection_screen.md`

**Work:**

- [ ] Both forks: `<escalate>` and `<ask>` surface the questions or the blocker live, verbatim, and write no file. Rename the subsection in both to ``### `<escalate>` / `<ask>` — the clarification reroute`` and repoint its citers in these files. Keep when each binding fires, and that neither reaches a STOP halt.
- [ ] Task planning fork: in Override 5 the ledger's `[-]` entries come from the `phases.*` flags alone. In Override 7 delete the paragraph **Session-run planning only.**. In `## Ask-vs-assume policy` point at the live reroute.
- [ ] Task planning fork, `## Clarification channel — file format (canonical, single source of truth)`: keep the heading, the directory, both file formats, the pairing, and who reads a pair by its origin. Say that the run driver and the screen write question files, that a session typed in a terminal writes none but the screen's, and drop the resume prompt that named the answers. In Override 2(a) drop the same mention.
- [ ] Fix-planning fork: a dispatch cap halts and tells the user; delete the headless half of that sentence.
- [ ] The screen: step 0 reports the failed call, with what came back and the likeliest fix, and ends; it writes no question file of its own. Step 6 shows each park file the screen script wrote and ends. Keep every fail-closed rule, and keep `### The reviewer's dispatch block` byte for byte, because the run driver cuts it by heading.

**Verification:**

- `git grep -nE '[Hh]eadless|launch prompt|PARKED:|resume prompt' -- plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md plugin/instructions/prompt_injection_screen.md` has no hits.
- In `## Override 2 — resumability` of both forks these stay byte for byte: the sentences that keep Phase G, review-question and screen answers from the writer, the driver origins (`user_review_…`), and the sentence opening "Before Phase D, never open, quote or summarise".
- A branch parked by the driver during planning and then answered: the text leads a terminal session to the pair and into the writer's next prompt.

**Deviations from plan:**

- Case (c) of `## Override 2 — resumability` in both forks now appends the pending pairs case (a) admits. A writer may ask before it writes any plan, and case (a) needs the story index or the fix-plan index, so without this the last verification bullet fails for that park. The driver's own fresh start already carries the pairs (`devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`).
- The screen's step 0 names two fixes for a refused call: approve it on the next launch, or `npx devscene init --upgrade` where the session was started with the unattended profile, because a session typed in a terminal does not load that profile by default.
- The screen's `## No override` now says "No run goes past `UNSAFE`", so that it binds a session typed in a terminal.
