### Task 3 — State the driver's round label in the observations module's script-driven path

**Goal:** Tell an engine session that reads `plugin/instructions/improvement_observations_instructions.md` that on a user-review round the run driver closed, the round's closing observations already sit under the round's label after the driver's sections, that `R5o` is the entry that decides whether it runs the step, and that it leaves that block as it is.

**What the driver writes, for this file to state.** On a round the run driver started, once the driver ran the round's observations step, the file holds the driver's `# Run driver — <UTC ISO-8601 time>` sections and then the round's closing block, under the label `# User-review fix round <fix_round>`, optionally followed by ` — ` and text the driver read from committed files. The driver then ticks `R5o`, and the engine session starts at `R5c`.

**Where this task stops.** The user-review fork's Override I, which skips the step when `R5o` is resolved and words the Done-summary bullet for that case, is Task 4's. This file's reader is the engine session; the agent-file rule binds it: carry only what that session does differently, as direct instructions.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] **`## The script-driven path — what the run driver writes`, its first paragraph.** After *"on a task run, the closing label `# Task run (Phase D)` comes after the last of them."*, add one sentence: on a round, once the driver has run the round's step, the round's own label, `# User-review fix round <fix_round>`, optionally followed by ` — ` and further text, comes after the last of them, with the driver's closing entries beneath it.
- [ ] **The same section, its seam sentence.** *"the ledger entry the activating Override names — `Do` in the task flow — decides what you do"* becomes *"… — `Do` in the task flow, `R5o` in the user-review-fix flow — decides what you do"*. The two bullets after it stay as they are: **The entry resolved** already skips the whole step, and **The entry open** already says to add no entry for an occurrence a driver section reports.
- [ ] **`## Where it is written` → **Leave every earlier block as it is**.** The list of blocks left as they are gains the round labels the driver wrote, with their entries, beside *"the driver's `# Run driver — <UTC ISO-8601 time>` sections and its `# Task run (Phase D)` label"*. The two allowed edits stay as stated.

**Verification:**

- `git grep -n "R5o" -- plugin/instructions/improvement_observations_instructions.md` prints the seam sentence.
- `git grep -n -F "# User-review fix round <fix_round>" -- plugin/instructions/improvement_observations_instructions.md` prints the existing **The user-review-fix flow labels every write** bullet and the new sentence, and no other line.
- Every heading of the file, which other files cite by `→ ##`, is unchanged: `git diff -- plugin/instructions/improvement_observations_instructions.md` changes no line opening `#`.
