### Task 1 — Count the new `RU` entry among a round's ledger phases

**Goal:** Make the run library report a user-review round as finished only when its new ledger entry `RU`, the UI-test plan update, is resolved too.

**Background.** A user-review round's ledger has the entries `R0`, `R1`, `R2`, `R3`, `R4`, `RG` and `R5`. This story adds `RU` between `R3` and `R4`: `RU` is the UI-test plan update, and `R4` keeps only the QA run. `RU` takes the three marks every entry takes: `[ ]`, `[x]` and `[-]`. Task 2 writes `RU` into the ledger template. A user-review ledger written before this change needs no fallback, so a missing `RU` line counts as not resolved.

**Where this task stops.** It changes the reader only. The copy at `scripts/lib/harness-run-lib.sh` is Task 15's.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/test/ledger-phases.test.mjs`
- `cli/test/remote-progress.test.mjs`
- `cli/test/watcher-ledger-classification.test.mjs`

**Work:**

- [ ] `harness-run-lib.sh` → `hr_ledger_phases`: the `user_review` engine's third set becomes `p3="RU R4 RG"`. Its other sets stay. Update the comment above the function if it describes that set.
- [ ] In each of the three test files, add `'RU'` to `REVIEW_IDS` between `'R3'` and `'R4'`.
- [ ] `ledger-phases.test.mjs`: add three cases over a round's ledger. Every entry done but `RU` open: `hr_ledger_phases` prints `user_review <n> done done pending done`, and `hr_run_ledger_state` prints `unfinished` with exit 1. `RU` `[x]` with `R4` `[-]`: `finished`. `RU` and `R4` both `[-]`: `finished`. Add one case with no `RU` line and every other entry done: the third phase is `pending`.

**Verification:**

- `npm test --workspace cli -- test/ledger-phases.test.mjs`, `npm test --workspace cli -- test/remote-progress.test.mjs` and `npm test --workspace cli -- test/watcher-ledger-classification.test.mjs` each pass.
- The task engine's cases in `ledger-phases.test.mjs` pass with no edit.
