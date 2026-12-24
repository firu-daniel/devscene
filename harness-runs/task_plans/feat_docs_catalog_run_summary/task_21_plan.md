### Task 21 — Update the configuration reference and the schema

**Goal:** Have the reference for `execution.scriptDrivenPlanning` say that the run driver ends a docs catalog run with its section of the run summary.

**Depends on:** Task 6 and Task 7: once no entry is open, the driver commits the run's section, then applies the configured `endOfRunChecks`; a section that cannot be written or committed is logged and the run goes on. Task 15: a docs catalog run an engine session runs writes the section too, and still gets no `endOfRunChecks`.

### Targets

- `docs/config.md` — the `execution.scriptDrivenPlanning` row.
- `schemas/devscene.config.schema.json` — that key's `description`.

**Work:**

- [ ] `docs/config.md`: in the docs catalog run's part of the row, add the section between the documents and the `endOfRunChecks`, with what a failure does. In the sentence on a run an engine session runs, say that it writes the section and gets no `endOfRunChecks`. In the row's last sentence, the checks follow the run's section rather than its last entry.
- [ ] `schemas/devscene.config.schema.json`: the same change in the `description`, in its own plain-text spelling. No key, type or default changes. The matching comment in `cli/src/config/model.ts` is Task 11's.

**Verification:**

- The schema is valid JSON, and its diff touches that one `description` alone.
- The two texts say the same thing about a docs catalog run, and their passages on task runs and rounds are unchanged.
