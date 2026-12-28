### 1. Say when the session looks for STOP, PAUSE and the kill switch

**File:** `docs/cli.md`, §5, **A user-review round typed in a terminal**, the item **What ends the round with no question.** — "During the interactive tests and after the observations, the session itself looks for these files and tells you what to delete."

**Problem.** The sentence promises a check of all three files in both parts of the round. The session's instructions make these checks and no others:

- **STOP, once per session.** `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup (once per session)`, step 4, *"STOP file soft-fail at launch"*. It runs when the session first takes over from the flow host.
- **STOP, before every agent.** The same file → `## Safety contract — applies before EVERY Agent dispatch`.
- **PAUSE, before every agent.** `plugin/instructions/autonomous_pause_and_ledger.md` → `### 2.2`, *"Before every Agent dispatch, **immediately after** the safety contract's `<state_dir>/STOP` check"*, and only there.
- **The kill switch, once per session.** `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override B — global kill switch`, *"At session start"*, so also when the session first takes over from the flow host.

When that takeover happens depends on the round:

- **With interactive tests**, the session takes over at `R4`. It comes back at `R5c`, after the observations, and does not run Setup again: *"a later entry in the same session goes on with the values and the dispatch counter of the first run of it"*.
- **Without interactive tests**, or in a new session that finds `R5c` or `R5` open, it first takes over after the observations. STOP and the kill switch are looked for once there. PAUSE is not.

After `R5o` the session dispatches no agent. `## Override G` of the autonomous fork says so: *"Phase D owes none: you dispatch no agent there."* So once the session has started on the steps after the observations, none of them looks for any of the three files. The clarification digest, the completion check and the run summary are file edits and wrapper calls, and neither `plugin/instructions/clarification_digest_instructions.md` nor `plugin/commands/branch-start-user-review-fix-autonomous.md` adds a check.

Before this branch the sentence read *"During the interactive tests and the closing steps"*. It held for the statistics writer, whose dispatch at D.1 ran the safety contract. This branch moved that dispatch to the flow host and kept the claim for the steps that are left.

**Runtime symptom.** An operator places STOP, PAUSE or the kill switch once the session has started on the steps after the observations. The round goes on to its end, with its commits and pushes, and says nothing about the file. The file then stays, and stops the next run it applies to. A PAUSE is missed in the same way when it is placed after the flow host's last check.

It is a Should Fix: the sentence describes behaviour, and no step of it fails. The steps left are short, and the task prompt keeps them as they are, so the text is what has to change.

This was confirmed by reading the files named above. No session was run.

**Fix.** In `docs/cli.md`, replace the sentence quoted above with:

> When the session first takes over from the flow host, it looks for STOP and the kill switch. In a round without interactive tests, that is after the observations. During the interactive tests it looks for STOP and PAUSE before it starts each agent. Each time it stops, it tells you what to delete. Once the session has started on the steps after the observations, nothing looks for the three files: it finishes the round. Delete a file you placed then before you type the next command.

Change no instruction file and no code.
