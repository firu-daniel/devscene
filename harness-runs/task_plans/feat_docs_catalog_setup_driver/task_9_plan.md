### Task 9 — Describe the docs engine in the flow host README

**Goal:** Make `devscene-flow-host/README.md` say what the run driver does for a docs catalog run and where it stops.

**Depends on:** Task 6, the last source change. The facts to describe are these, all in the code by now:

- `--engine` takes `task`, `user_review` or `docs`. `PHASE_TABLES["docs"]` is empty and `SETUP_TABLES["docs"]` holds `DOCS_CATALOG_SETUP_PHASE`, the flow `docs_catalog_setup`, narrating `[setup-drive] `.
- The row checks the checklist, screens it with `prompt-injection-reviewer`, and commits an edit that passed. A missing checklist is a fault, exit `2`, with no question.
- Passed contents are kept in `ScreenState` for one drive only. Every launch starts at the graph's start.
- No ledger, graph-change gate, observations file or end-of-run check. The hand-off is always `next: checklist`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] Add a short paragraph on the docs catalog run's start beside the one on the user-review round's setup row, stating the facts above and that the engine session does everything after them.
- [ ] Correct each sentence that lists the engines, the setup graphs or their function bindings: **The phase table.**, **Check 10.**, the function-table paragraph, **Check 15.** with the `docs` engine's exemption, and the list of hand-off words under `## The command line`. Add check 23, `missing-checklist-stops`, beside the other checks.
- [ ] Correct the sentences that say a setup row's answered park re-runs its own node, or that every engine has a ledger, where the docs engine now differs.

**Verification:**

- `grep -nE "user_review_setup|ENGINES|SETUP_TABLES" devscene-flow-host/README.md`: every sentence it finds that lists engines or setup graphs also names the docs one.
- Each name the new text cites exists in the package.
