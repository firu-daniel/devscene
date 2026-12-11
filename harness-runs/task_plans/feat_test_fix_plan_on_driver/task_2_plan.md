### Task 2 — Restate `ExecutionConfig.scriptDrivenPlanning`'s doc comment for the test fix plan on the driver

**Goal:** The configuration key's model doc comment says what the run driver now covers in Phase G. Today it covers the gate round: the launch, the wait and the `G` tick. After this branch it also covers G.2's test fix plan, its architecture gate and G.3's commit.

**Where this layer stops.** This is one of the key's four places (`.claude/context/conventions.md` → `### The order files are created…`, item 1). Task 16 restates the other two that describe it, `schemas/devscene.config.schema.json` and `docs/config.md` §5. `cli/src/config/check.ts` checks the key's type only and does not change. Keep the comment one line, condensed from the schema's description as Task 16 words it: *"…the skeptic review and its fixes (Phase C2) and Phase G's gate round and its test fix plan (the round's launch, wait and `G` tick, and G.2's plan, its architecture gate and G.3's commit)…"*.

### Targets

- `cli/src/config/model.ts`

**Work:**

- [ ] `ExecutionConfig.scriptDrivenPlanning`'s `/** … */` comment: replace *"and Phase G's gate round (the round's launch, wait and `G` tick)"* with the wording above. Leave the rest of the comment as it is, including `hr_script_driven_planning` and `{@link scriptDrivenPlanningEnabled}`.

**Verification:**

- `git grep -n "Phase G's gate round" -- cli/src/config/model.ts` shows the new wording, and no other line of `model.ts` changed (`git diff --stat`).
- The type check over the whole tree is the unit loop's own step. A comment edit changes no type.
