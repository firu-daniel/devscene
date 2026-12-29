### Task 11 — Correct the shipped scripts' texts

**Goal:** No text the npm package ships says that a user-review round typed in a terminal has no end-of-run checks.

**Depends on:** Task 4: `flow-walker.sh run` and `returned` with `--engine user_review` drive the round to its end, the end-of-run checks included, as they do a task run and a docs catalog run.

### Targets

- `cli/templates/scripts/flow-walker.sh` (comments only)
- `cli/templates/scripts/README.md`
- `cli/src/config/model.ts` (a doc comment only)

**Work:**

- [ ] `flow-walker.sh`, the header's paragraph on `run` and `returned`: all three engines go to their end with the checks included. Drop *"which has no end-of-run checks"*. Change no command line of the script.
- [ ] `README.md`, the sentence on the verbs `run` and `returned`: the same correction.
- [ ] `model.ts`, the comment on `endOfRunChecks`: it says only a run the run driver finishes applies them. Say that every autonomous run applies them, headless or typed in a terminal. The schema's own sentence is Task 14's, so use its words here in short: *"every autonomous task run, user-review round and docs catalog run applies them after its other steps, headless or typed in a terminal"*.

**Verification:**

- `git grep -nE "no end-of-run|gets none" -- cli/templates cli/src cli/README.md` finds no sentence about a round.
- `git diff` of `flow-walker.sh` touches comment lines alone.
- The copy under `scripts/` is Task 14's and stays behind until then.
