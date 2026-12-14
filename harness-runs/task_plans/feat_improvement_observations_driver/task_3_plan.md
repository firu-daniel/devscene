### Task 3 — Say in the state-directory templates when the driver writes observations

**Goal:** Correct the two adopter-facing files that say the driver writes observations only during planning.

**What is true after this branch**, which these files must state. With `execution.scriptDrivenPlanning` on, the run driver creates the file when the run starts and adds each observation when it notices it, in every phase it drives. It commits the file when each drive ends. It also runs the closing step itself when it reaches it. Its sections are headed `# Run driver — <UTC time>`, one per drive that noticed something, and the file ends on the label `# Task run (Phase D)`. An engine session that still runs the closing step writes its entries under that label. A run the driver closed leaves the label empty. So on a driver run the file always exists, and one with no entry means nothing was observed.

**Where this task stops.** The policy is Task 4's module, `plugin/instructions/improvement_observations_instructions.md`; these files point to it. The copies under `harness-runs/` are this repository's own and are not edited.

### Targets

- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/improvement_suggestions.md`

**Work:**

- [ ] **The directory README, first paragraph.** Replace the description of the delivery run's block: without the driver it is the first, unlabelled block; with the driver, the sections and the label described above.
- [ ] **The directory README, second paragraph.** Each block is written by the run's orchestrator at the end of the run, or by the run driver as it happens. Keep the sentences on who reads the file.
- [ ] **The triage ledger, How entries arrive.** Say the same in one clause, with no mention of planning.

**Verification:**

- `git grep -n -i -e "during planning" -e "Script-driven planning" -- cli/templates/state-dir/improvement_observations cli/templates/state-dir/improvement_suggestions.md` prints nothing.
- The example block and the rule on repo-relative paths in the README are unchanged.
