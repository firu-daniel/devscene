### Task 3 — State the driver's round label in the observations module's script-driven path

**Goal:** Tell an engine session that reads `plugin/instructions/improvement_observations_instructions.md` that on a user-review round `R5o` is the entry that decides whether it runs the step, and that it leaves every earlier round's block the run driver wrote as it is.

**What the driver writes, for this file to state.** Background for the implementer, not text the file carries: the driver commits a round's closing block and the `R5o` tick together, and on a refused commit ticks `R5o` alone and drops the uncommitted block (Tasks 8 and 10). So a session that reads this file on a round — which it does only while `R5o` is open (Task 4) — never meets the current round's driver block, only earlier rounds' blocks, each under a label `# User-review fix round <fix_round>`, optionally followed by ` — ` and further text. No sentence about where the current round's block sits is added: it would change nothing that session does.

**Where this task stops.** The user-review fork's Override I, which skips the step when `R5o` is resolved and words the Done-summary bullet for that case, is Task 4's. This file's reader is the engine session; the agent-file rule binds it: carry only what that session does differently, as direct instructions.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] **`## The script-driven path — what the run driver writes`, its seam sentence.** Its first paragraph stays as it is. *"the ledger entry the activating Override names — `Do` in the task flow — decides what you do"* becomes *"… — `Do` in the task flow, `R5o` in the user-review-fix flow — decides what you do"*. The two bullets after it stay as they are: **The entry resolved** already skips the whole step, and **The entry open** already says to add no entry for an occurrence a driver section reports.
- [ ] **`## Where it is written` → **Leave every earlier block as it is**.** The list of blocks left as they are gains the driver's round labels, named by the literal `# User-review fix round <fix_round>`, with their entries, beside *"the driver's `# Run driver — <UTC ISO-8601 time>` sections and its `# Task run (Phase D)` label"*. The two allowed edits stay as stated.

**Verification:**

- `git grep -n "R5o" -- plugin/instructions/improvement_observations_instructions.md` prints the seam sentence.
- `git grep -n -F "# User-review fix round <fix_round>" -- plugin/instructions/improvement_observations_instructions.md` prints the existing **The user-review-fix flow labels every write** bullet and the **Leave every earlier block as it is** bullet, and no other line.
- `git diff -- plugin/instructions/improvement_observations_instructions.md` leaves the first paragraph of `## The script-driven path — what the run driver writes` unchanged.
- Every heading of the file, which other files cite by `→ ##`, is unchanged: `git diff -- plugin/instructions/improvement_observations_instructions.md` changes no line opening `#`.
