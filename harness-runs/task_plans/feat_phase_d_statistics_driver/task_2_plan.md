### Task 2 — Count all five Phase D entries in `hr_ledger_phases`

**Goal:** Make the shell reader of the flow-progress ledger treat the task engine's last phase as done only when all five Phase D entries are resolved, so neither the watcher nor a GitHub run's progress comment reports a run as finished early.

**The ids this task reads.** Task 3 writes them into the ledger's template. In the order the steps run: `Dd` (docs phase), `Ds` (branch statistics), `Do` (improvement observations), `Dc` (clarification digest), then `D` (completion check and Done summary), which stays last. The user-review engine keeps its single `R5`.

**Where this task stops.** It does not change when the watcher launches the run driver; that is Task 8. `cli/test/watcher-planning-driver.test.mjs` is Task 8's file. The self-adopted copy under `scripts/` is re-rendered after the merge, never edited here.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/test/ledger-phases.test.mjs`
- `cli/test/remote-progress.test.mjs`
- `cli/test/helpers/watcher.mjs`
- `cli/test/watcher-ledger-classification.test.mjs`
- `cli/test/watcher-remote-job.test.mjs`

**Work:**

- [ ] **`hr_ledger_phases`.** In the task arm, `p4` becomes `Dd Ds Do Dc D`. Its header comment says that phase 4 groups the closing phase's five entries. An id absent from the file stays unsettled, with no fallback for a ledger written before this change (decided in the task prompt). The user-review arm is unchanged.
- [ ] **The adopter's ledger README.** In the paragraph opening *"The writer is always the run's **driving fork**"*: a closing step's entry is resolved when the step wrote its artifact, had nothing to write, or failed and logged why, and no resume retries a failed one. Where the run driver is on, it flips the entries of the phases it drives.
- [ ] **The id lists.** The task-engine id constant of each of the five test files above gains the four new ids before `D`, so every "finished" fixture is finished under the new rule.
- [ ] **New cases in `ledger-phases.test.mjs`**, with the file's header rule extended to name them:
  - with every other id settled, leaving each one of the five open in turn keeps phase 4 `pending`, and `hr_run_ledger_state` answers `unfinished`;
  - `Dd` at `[-]` with the other four `[x]` is `done`, and the run is `finished`;
  - a ledger with `D` `[x]` and no `Ds` line is `pending`.
- [ ] **New case in `remote-progress.test.mjs`:** with everything through `G` and `Dd`, `Ds`, `Do`, `Dc` done and `D` open, the comment's last line reads `- Done: in progress`; with `D` done too it reads `- Done: done`.

**Verification:**

- Each of the four edited suites passes when run on its own: `ledger-phases`, `remote-progress`, `watcher-ledger-classification` and `watcher-remote-job`.
- `git grep -n "'G', 'D'\]" -- cli/test` reaches no id constant outside `cli/test/watcher-planning-driver.test.mjs`, which is Task 8's. The missing-entry case in `ledger-phases.test.mjs`, which names `G` and `D` on purpose, may still match.
- The user-review cases in `ledger-phases.test.mjs` pass unedited.

**Deviations from plan:**

- The plan words the best-effort rule for *"a closing step's entry"*. The README limits it to the four steps before `D`, because the story index's `## Context` makes only the first four best-effort. `D` keeps the ordinary `[x]` rule.
- The mutations the `ledger-phases.test.mjs` header names for the new cases were run as a scratch probe. It called `hr_ledger_phases` on mutated copies of the library with ledgers equivalent to those cases. The committed suite itself was not run against a mutated library.
