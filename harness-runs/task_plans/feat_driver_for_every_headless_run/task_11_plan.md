### Task 11 — Describe the driver as standard in the state directory templates

**Goal:** the README files `init` writes into the state directory describe the run driver as how every headless run works, and an engine session as what does the work only where the driver could not start or handed over.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.**

- Every headless task run, user-review round and docs catalog run starts with the run driver. No setting turns it on or off.
- An engine session still does a step in two cases: the driver could not start (its environment is not built, the plugin or one of its files is missing, or `phases.docs` is off for a docs catalog run), or it handed the run over at an open entry.
- A flow started from a terminal has no driver and works as before.

So a sentence such as *"Where the run driver is on (`execution.scriptDrivenPlanning`), the driver …"* becomes *"On a headless run, the run driver …"*. *"Where the driver is off, the engine session …"* becomes *"Where the driver could not start, an engine session …"*. Keep what an engine session or an orchestrator does; only the condition changes. Do not mention the removed setting.

### Targets

- `cli/templates/state-dir/clarification_digests/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/improvement_suggestions.md`
- `cli/templates/state-dir/plan_revisions/README.md`
- `cli/templates/state-dir/test_fix_plans/README.md`
- `cli/templates/state-dir/ui_test_plans/README.md`
- `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md`

**Work:**

- [ ] `docs_catalog/README.md`: the checklist and the target list passages, and the later sentence on a tick no commit holds. Keep the cases where the engine session does the target list's work: the driver could not start, could not read the committed list, or found `phases.docs` off with `R5d` open.
- [ ] `flow_progress/README.md`: who flips which entry, and who creates or replaces a round's ledger. `improvement_observations/README.md`: what the file holds with and without the driver, and what an absent file means.
- [ ] `clarification_digests/README.md`, `ui_test_plans/README.md` and `test_fix_plans/README.md`: who writes and commits the file.
- [ ] `plan_revisions/README.md`, `user_review_fix_plan_point_reviews/README.md` and `improvement_suggestions.md`: drop the setting's name from the parenthesis; the sentence around it stays.

**Verification:**

- `git grep -n -i "scriptDrivenPlanning\|driver is on\|driver is off" -- cli/templates/state-dir` prints nothing.
- Read each edited passage for a flow started from a terminal: it still says who writes the file there.
- The rendered copies under `harness-runs/` are unchanged: they are re-rendered after the merge. `run_analytics/README.md` needs no edit.
