### 2. The probe route's new sentence repeats the plan writer's rule instead of only carrying the shared literal

**File:** `plugin/instructions/probe_route.md` (`## The route`) — "so a check only a file planted in the tree could prove is proved by a committed test holding the violating input as data"

The sentence this branch adds to `## The route` reads:

> A probe file never sits in the source tree, only under `<state_dir>/scratch/`: a probe that proves a check becomes a committed test, so a check only a file planted in the tree could prove is proved by a committed test holding the violating input as data.

Its trailing `so …` clause repeats, almost word for word, the rule `plugin/agents/task-plan-writer.md` → `## Process` step 7 (b) states: "a check only a file planted in the tree could prove (a lint ban, a type-check rule) is proved by a test the task creates, holding the violating input as data". That same writer bullet then cites `${CLAUDE_PLUGIN_ROOT}/instructions/probe_route.md` → `## The route`. As of this branch the writer is on the probe route's `## Who may cite this` roster, and that roster says "A citer **points and never restates**". The same rule now has two owners, which is what `harness-runs/lessons.md` → `## Agent prose` ("State a new behaviour once, in the section that decides it, and cite it from everywhere else") and `.claude/context/plugin.md` → `## Writing agent prose` ("Each rule is stated once") forbid.

The probe route's own behaviour, that a probe file never goes into the source tree, and the shared literal `a probe that proves a check becomes a committed test` are both needed there. `cli/test/probe-becomes-test-corpus.test.mjs` asserts that the literal sits in `## The route`. Only the restated clause is redundant. The grade is Should Fix: the copies agree today, so the failure sentence cannot be completed, and a drift between them is hypothetical.

**Fix:** replace the sentence with:

```
A probe file never sits in the source tree, only under `<state_dir>/scratch/`: a probe that proves a check becomes a committed test.
```

Keep the literal byte-identical, and leave `plugin/agents/task-plan-writer.md` unchanged. The writer stays the owner of how such a test is written. This fix creates and edits no test file, so it runs no test file of its own. The tree guards whose `covers` glob reaches `plugin/instructions/probe_route.md` run under `unit_loop_core.md` → `## The test-run rule` point 7.
