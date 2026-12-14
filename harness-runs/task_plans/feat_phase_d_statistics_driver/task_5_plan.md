### Task 5 — Tick each Phase D step's own entry in the autonomous task fork

**Goal:** Make the engine session tick one ledger entry per Phase D step and start Phase D at the first open one.

**Depends on:**

- Task 3, which owns the rules in `plugin/instructions/autonomous_pause_and_ledger.md`: the entries `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest and `D`, in that order; `[x]` means the step wrote its artifact, had nothing to write, or failed and logged why; `Dd` is seeded `[-]` when `phases.docs` is `false`. A step that commits an artifact carries its tick with `--flip <id>`. Any other outcome flips alone with `--artifact ledger-flip --entry <id> --push`.
- Task 4, whose core D.2 statistics bullet now states the rate and path, or says none were written. No override here restates that bullet or omits it.

**Where this task stops.** The steps' own procedures are Task 6's modules and Task 4's core. `user_review_fixes_instructions_autonomous.md` keeps its single `R5` and is not touched.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`

**Work:**

- [ ] **Overrides D and E.** The statistics commit becomes `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact statistics --flip Ds --push`. On D.1's `not_written` route, or when that call is refused, log the cause and flip `Ds` alone. Both the commit and the flip are skipped when `Ds` is already resolved, as it is after the run driver wrote the file. Remove the claim that the skip matches an omitted summary bullet. The paragraph naming what follows this commit lists `Do`, `Dc` and `D`.
- [ ] **Override G.** Replace the `D` bullet with five, one per entry.
  - `Dd`: flipped alone when the docs phase ends, whichever way it ended, its auto-skip included; a seeded `[-]` is never flipped.
  - `Ds`, `Do` and `Dc`: as their overrides state.
  - `D`: last, gated by the completion check, followed only by the Done summary.

  The phase's dispatch-additions record keeps its place: after the statistics step and before Override I. A session entering Phase D starts at the first open entry. The sentence that every Implementation entry is flipped alone now excepts `Ds`, `Do` and `Dc`.
- [ ] **Override H.** Its **Ledger / resume** bullet: the docs phase owns `Dd`. A pause before the flip re-enters and re-surveys it; after the flip it is never run again, a failed run of it included.
- [ ] **Overrides I and J.** Their **Ledger / resume** paragraphs: the observations step owns `Do` and the digest step owns `Dc`. Each tick rides the step's own commit, and flips alone when the step changed no file or its commit did not land. Override I's skip with no observation and no tracked intake file flips `Do` alone. Remove the reasoning that the write must precede `D` because the step has no entry.
- [ ] **The commit-point list.** Entries 4, 5 and 11 name the tick each commit carries, and entry 9's list of commits a flip rides on gains Overrides D, I and J. The entries for the user-review flow stay as they are.

**Verification:**

- `grep -n -e "ledger entry of its own" -e "ledger entry of their own" -e "separate ledger entry" -e "re-runnable region" plugin/instructions/plan_orchestration_instructions_autonomous.md` prints nothing.
- Every commit command in the file is one literal call with no `$`.
- Walk the file as a session entering at `Do` after the driver's hand-off: it runs no docs phase, dispatches no statistics writer, and reaches the completion check with `D` the only open entry.
