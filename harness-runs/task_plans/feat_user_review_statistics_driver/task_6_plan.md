### Task 6 — Tick each closing step's own entry in the autonomous user-review fork

**Goal:** Make the engine session of an autonomous user-review round tick one ledger entry per closing step, start the closing phase at its first open entry, and report in the Done summary statistics the run driver committed.

**Depends on:**

- Task 4, which owns the rules in `plugin/instructions/autonomous_pause_and_ledger.md`, "canonical-doc" in this fork. The round's closing entries are, in order, `R5d` docs, `R5s` statistics, `R5o` observations, `R5c` digest, then `R5`. `[x]` means the step wrote its artifact, had nothing to write, or failed and logged why. `R5d` is seeded `[-]` when `phases.docs` is `false`, and a seeded `[-]` is never flipped. A step that commits an artifact carries its tick with `--flip <id>`. Any other outcome flips alone with `--artifact ledger-flip --entry <id> --push`.
- Task 5, after which the core skips D.1 where this flow keeps a ledger and `R5s` is resolved, and D.2's **Branch statistics** bullet's second arm is *"the driving fork's rule for it"*. This task writes that rule.

**Where this task stops.** The steps' own procedures are the core's and the shared modules' (Task 7). The run driver's statistics commit, which this fork's rule reads back, is made by `--artifact statistics-update --flip R5s --push`, under the fixed subject `chore: Update branch statistics for <branch>`, and a lone tick lands as `chore: Flow progress R5s for <branch>`. The driver parks a round only on a tick that did not land, raised as `Raised by: user_review_branch_statistics <node> (script-driven planning)`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`

**Work:**

- [ ] **Override D.**
  - The commit becomes `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact statistics-update --flip R5s --push`, spelled literally and issued once, alone.
  - On D.1's `not_written` route, or when that call is refused, log the cause and flip `R5s` alone. Skip both the commit and the flip when `R5s` is already resolved, as it is after the run driver updated the file.
  - Add **The D.2 statistics bullet.**, the rule the core's second arm names, for a session that did not run D.1. With `R5s` resolved, run `git log --format=%s` and read it newest first, down to the first `chore: Add flow-progress ledger for <branch>`, which is the round's own ledger write.
    - A `chore: Update branch statistics for <branch>` line: the path `<state_dir>/branch_statistics/<branch>/statistics.md` and the `success_rate` headline read from that file's `## Summary`.
    - No such line: say that no branch statistics were written for this round. Give the cause from the run driver's `silent-failure` entry about the branch statistics in `<state_dir>/improvement_observations/<branch>.md` where there is one; otherwise say that the cause is unreachable to this session.
- [ ] **Override G, the flips.** The `<entry-id>` list becomes `R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o`, `R5c`, `R5`. Replace the `R5` bullet with five bullets, in run order:
  - `R5d`: flipped alone when the docs phase ends, whichever way it ended, its skip included. A seeded `[-]` is never flipped.
  - `R5s`: as Override D states.
  - `R5o`: as Override I states.
  - `R5c`: as Override J states.
  - `R5`: last. First the canonical-doc `### 1.8` completion check over the round's `R1`–`R3`, `RU`, `R4`, `RG`, `R5d`, `R5s`, `R5o` and `R5c`; where it fails, leave `R5` `[ ]`, emit no Done summary, and halt through the core's `## Stop conditions` entry for it. Then the `R5` flip, then the D.2 Done summary.
- [ ] **Override G, the order and the resume.**
  - **The phase's dispatch-additions record precedes its flip.** For Phase D, write and commit the record after the statistics step and before Override I, as today, and before the `R5` flip.
  - **Resume-from-ledger.**: *"at `R5`, run Phase D from its start"* becomes: within Phase D, start at its first open closing entry and run no resolved step again. A session entering at `R5o` runs no docs phase and dispatches no `statistics-plan-writer`.
- [ ] **Overrides H, I and J.**
  - Override H's **Ledger / resume**: the docs phase owns `R5d`. A pause before the flip re-enters it; after the flip it never runs again, a failed run of it included.
  - Override I's opening sentence: it runs after the statistics step and before Override J and the `R5` flip. Its **Ledger / resume** paragraph: the step owns `R5o`, and its tick rides the step's own commit, or flips alone when the step changed no file or its commit did not land. Its skip, when this session observed nothing and the branch has no tracked intake file, flips `R5o` alone. Remove the reasoning that the write must precede `R5` because the step has no entry.
  - Override J's opening sentence and **Ledger / resume**: the step owns `R5c`, ticked in the same two forms, and runs before the completion check and the `R5` flip.
- [ ] **On resume.** In the sentence that never appends a pair whose question opens `Raised by: user_review_fixes`, `Raised by: user_review_ui_test_plan` or `Raised by: user_review_run_gates`, add `Raised by: user_review_branch_statistics`.

**Verification:**

- `grep -n -e "has \*\*no\*\* ledger entry" -e "run Phase D from its start" plugin/instructions/user_review_fixes_instructions_autonomous.md` prints nothing.
- Every commit command in the file is one literal call with no `$`.
- Walk the file as a session entering at `R5o` after the driver's hand-off. It runs no docs phase and dispatches no statistics writer. It reaches the completion check with `R5` the only closing entry open. Its D.2 statistics bullet takes the rule above.
- Walk it as a session entering at `R5d` with `phases.docs` on and `R5s` open. It runs the docs phase, flips `R5d`, then runs D.1 and Override D's `--flip R5s` commit.
