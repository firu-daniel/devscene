### Task 3 — Give the digest module its driver path and its rule for reading keys

**Goal:** Make `plugin/instructions/clarification_digest_instructions.md` say when an engine session skips the step because the run driver ran it, and how to read a file that holds the driver's blocks.

**What the driver does, as background.** On a task run the driver started, it writes one block per question file with no agent, commits the digest with the ledger entry `Dc` ticked, and ticks `Dc` alone when there is nothing to commit or a write or commit failed. Its block is headed `## question_<n>` and nothing more, and quotes the question file and the answer file whole, each between the untrusted-data markers inside a code fence. Where the quoted text itself holds the end marker of its own path, the block's `<source>` gets a number added, such as `<path> (2)`, so the closing marker cannot occur inside the text. It writes no **carries beyond this branch** line.

**Why the reading rule is needed.** Quoted text can contain a line such as `## question_7 — …`. A session that appends to the file later, the user-review engine's included, must not take that line for a block already written.

**Where this task stops.** The entry format an engine session writes does not change, and neither does the user-review engine's use of it. Task 4 edits the forks, the core and the flow document.

### Targets

- `plugin/instructions/clarification_digest_instructions.md`

**Work:**

- [ ] **A new section, `## The script-driven path — what the run driver writes`,** after `## What is digested`. It says what a session must know and do, in the form `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes` uses:
  - in the task flow's engine session, `Dc` resolved means skip the whole step: write, commit and flip nothing for it; `Dc` open means run the step as this file states;
  - in the user-review-fix flow's session, ignore `Dc` and run the step as this file states;
  - what a driver block looks like, so a session recognises one, and that a session leaves it as it stands and never adds a line to it.
- [ ] **The key, in `## The entry format` → **The heading is the key.**** A block's key is a line at column 0 that opens `## question_<n>`, with or without a problem statement after it. A `## question_<n>` line between a BEGIN marker and the END marker naming the same `<source>` is quoted text, never a key.
- [ ] **The other statements of who writes.** The opening paragraph and `## Ledger / resume` hold for a step the driver ran: the entry is resolved, so a resumed session skips it. Scope `## The entry format`'s shape to a block a session writes. Keep the sentences on the absent-answer arms word for word, because the driver writes the same literals.

**Verification:**

- `git diff` shows the four fields of `## The entry format`'s block and the three `no answer file on disk — …` literals unchanged.
- The file carries the rule pointer to `untrusted_input.md` → `## The rule` once and the citation of its `## The markers` once, as before: a corpus test counts both.
- Walk the file as a task session that finds `Dc` `[x]`: it writes no digest and makes no digest commit. Walk it as one that finds `Dc` `[ ]`: every step it followed before still applies.
- Walk it as a user-review round over a file whose only block is a driver's `## question_1` that quotes the line `## question_2 — x`: it appends a block for `question_2`.
