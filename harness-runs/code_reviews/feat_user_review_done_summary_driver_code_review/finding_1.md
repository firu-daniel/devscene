### 1. `validate:graphscene-schema` fails: a space is missing before the `-d` that follows the new graph

**File:** `package.json` (`scripts` → `validate:graphscene-schema`) — "user_review_run_complete.graph.json-d cli/templates/scripts/flows/task_implementation.graph.json"
**Class:** Wrong action from operative text
**Failure:** If a maintainer or `scripts/run-gates.sh` leg `3g` runs `npm run validate:graphscene-schema`, then the command prints the `usage: node schemas/validate.mjs …` line and fails, and no flow graph is validated.

The new graph's argument was added without the space that separates it from the next `-d`. The shell passes `cli/templates/scripts/flows/user_review_run_complete.graph.json-d` as one file name and `cli/templates/scripts/flows/task_implementation.graph.json` as a stray argument, so `schemas/validate.mjs` refuses the whole command line. `docs/development.md` → **Gate 3** and `schemas/README.md` both tell the reader to run this command.

Executed in this review: `npm run validate:graphscene-schema` printed only the usage line. `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/user_review_run_complete.graph.json -d cli/templates/scripts/flows/task_implementation.graph.json` printed `valid` for both files and exited 0, so the graph itself is good and only the script line is wrong.

**Fix:** in `package.json` → `validate:graphscene-schema`, replace

```
cli/templates/scripts/flows/user_review_run_complete.graph.json-d cli/templates/scripts/flows/task_implementation.graph.json
```

with

```
cli/templates/scripts/flows/user_review_run_complete.graph.json -d cli/templates/scripts/flows/task_implementation.graph.json
```

Change nothing else on the line.

**Verification:** `git grep -n "json-d" -- package.json` prints nothing, and `npm run validate:graphscene-schema` exits zero and prints `cli/templates/scripts/flows/user_review_run_complete.graph.json valid`.

**Deviations from plan:** `npm run validate:graphscene-schema` was not run by this unit: it is leg `3g` of `scripts/run-gates.sh`, which `commands.test` invokes, so it is deferred to the Run gates phase. Until then the claim that it exits zero rests on the corrected script line, read in `package.json`, and on this review's own run of `schemas/validate.mjs` over the two graphs.
