### Task 11 — Correct the docs catalog README adopters receive

**Goal:** Make the README `init` writes into an adopter's docs catalog say what the run driver does with a target list that holds another run's section.

**Depends on:** Task 6. The behaviour to describe, on a delivery run with the driver on:

- After another run's section, the driver surveys what changed since the last survey, adds its own section at the end, and moves every target left open into it. The earlier entry becomes `[-]` with the cause `moved to <run>`.
- The engine session does the docs phase instead when the driver is off, in a hands-on-review round, and when the committed list cannot be read.

### Targets

- `cli/templates/state-dir/docs_catalog/README.md`

**Work:**

- [ ] In the sentence *"The engine session does this work instead when the driver is off, in a hands-on-review round, and for a list holding another run's section."*, replace the last case with a committed list the driver cannot read.
- [ ] In the paragraph on the list's sections (*"The target list has one `## Survey — <run>` section per survey, newest last"*), add that a later run takes over the targets an earlier one left open, and that such an entry stays in the earlier section as `[-]` with the cause `moved to <run>`. This holds for the driver and the engine session alike.

**Verification:**

- `git grep -n "for a list holding another run's section" -- cli/templates` prints nothing.
- The file names no adopter's branch, directory or command as a literal.
