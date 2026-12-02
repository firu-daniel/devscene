# Architecture review — round 2

verdict: PASS
review_mode: converging

## Nice to Have

1. **`task_3_plan.md` → `### Targets` / Work, the `init.test.mjs` sub-bullet — the new entry is a hand-kept mirror of `OUTER_LOOP_SCRIPTS`.** This round's change is sound for architecture. The edit stays inside `cli/test/`, the `cli` layer's test home (`.claude/CLAUDE.md` → `## File naming conventions`, row *CLI test suite*). It extends an existing list, `cli/test/init.test.mjs` → `OUTER_LOOP_SCRIPT_FILES`, whose own header argues for spelling it out ("choice 3 in the module header"), and it adds no new source for the shipped table. `.claude/context/cli.md` → **One string, one producer.** binds `.sh` literals that are resolved, joined or read as a path in the layer's source tables. A test's exclusion list that asserts against `init`'s output is outside that rule. The `**Verification:**` bullet runs only a file the task edits, which `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 allows. One observation, recorded for a human: each new `OUTER_LOOP_SCRIPTS` row means another hand edit to this list, and round 1 found that edit missing. A comment beside the table naming the mirror would make the coupling visible to whoever adds the next row. No change is needed on this branch.
