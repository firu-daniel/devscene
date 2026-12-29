### Task 14 — Update the schema's text and this repository's copy of the script

**Goal:** The configuration schema says which runs apply `endOfRunChecks`, and `scripts/flow-walker.sh` equals its template again.

**Depends on:** Task 11, which corrected the header of `cli/templates/scripts/flow-walker.sh` and the comment in `cli/src/config/model.ts`.

### Targets

- `schemas/devscene.config.schema.json` (the `description` of `endOfRunChecks` only)
- `scripts/flow-walker.sh`

**Work:**

- [ ] Schema: the description says that a run *"that the run driver finishes"* applies the checks. Say that every autonomous task run, user-review round and docs catalog run applies them after its other steps, headless or typed in a terminal, from the main checkout's scripts. Change no keyword, pattern or default.
- [ ] Copy `cli/templates/scripts/flow-walker.sh` to `scripts/flow-walker.sh` byte for byte.

**Verification:**

- `git diff --no-index cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` prints no content hunk, and the copy keeps its executable mode.
- `git diff` of the schema shows one changed `description`, and the file is still valid JSON.
- The comment in `cli/src/config/model.ts` and the schema's description say the same.
