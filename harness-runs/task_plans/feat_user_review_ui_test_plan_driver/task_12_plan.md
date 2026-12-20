### Task 12 — Document the update in the flow host's README

**Goal:** Describe the new row, its modules and its record in `devscene-flow-host/README.md`, and correct what the README says about where a round's drive hands off.

**Depends on:** Tasks 2 to 9. Check each statement against the code they landed.

The facts to state: the row `UI_TEST_PLAN_PHASE` walks `user_review_ui_test_plan`, owns `RU` and narrates `[uitests-drive] `. A changed plan is committed with the `RU` tick; nothing to add, or no UI, ticks `RU` in a commit of its own. The record `<stateDir>/.flow_walker_state/open_ui_test_update/<percent-encoded branch>.json` names the round and what the writer left. An update that has not landed is done again from `HEAD`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## The layers`: the public names of the new `records` and `host` modules in their rows.
- [ ] After **A user-review round's fixes.**, a paragraph **A user-review round's UI-test plan update.** with the facts above, which answers the writer gets and when they count as used, and the time check once the drive has done other work. Each module's docstring owns the rest.
- [ ] **The phase table.**: the third `user_review` row and its resolved check. On a new round the hand-off is `RG`, or the first entry after `RU` that is open.
- [ ] The list of records kept beside the walk gains the new one. **Check 11.** names the graph and its function table, and the new agreement check gets its entry where the others are described.

**Verification:**

- `grep -n "it is \`RU\`" devscene-flow-host/README.md` finds nothing.
- Every module, function and constant the new text names exists under that name.
