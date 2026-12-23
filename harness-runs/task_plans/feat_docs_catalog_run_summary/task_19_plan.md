### Task 19 — Document the section's comments and status view for GitHub runs

**Goal:** Have the two GitHub documents say what a docs catalog run's `completed` comments carry and what the status view prints for its section.

**Depends on:** Task 14: a docs run's `completed` comments carry the outcome line of its own section, `## Docs catalog run`, and the `Run summary:` link at the pushed commit; the link alone when the section has no outcome line; neither when the committed file holds no such section. Task 17: the status view prints the section under `Run summary (docs catalog run): …`, and the absent-file line reads `Run summary: none on <source> yet — a task run, a user-review round or a docs catalog run writes its section when it completes`. Tasks 6 and 7: in a job, a run out of time before the section is continued by the next job, which writes it.

### Targets

- `docs/remote-execution.md`
- `docs/github-run-control.md`

**Work:**

- [ ] `remote-execution.md` → **Done.**: add the docs run's rule after the round's.
- [ ] `remote-execution.md` → the `/devscene:branch-status` row: add the third kind of section, its label and the new absent-file line.
- [ ] `remote-execution.md` → the paragraph on script-driven planning in a job: the driver's docs run includes its section, before the end-of-run checks, and a job that ends before it leaves it to the next one.
- [ ] `github-run-control.md` → the `completed` row: add the docs run's rule after the round's.

**Verification:**

- The quoted status lines are byte-equal to those in `plugin/commands/branch-status.md`.
- The passages on a task run's and a round's comments are unchanged.
