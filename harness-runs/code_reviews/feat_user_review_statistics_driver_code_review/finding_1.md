### 1. `validate:graphscene-schema` lost a space before `-d`, so gate 3's leg `3g` exits 2 and validates no graph

**File:** `package.json` (`scripts` → `validate:graphscene-schema`) — "user_review_branch_statistics.graph.json-d cli/templates/scripts/flows/task_implementation.graph.json"
**Class:** Wrong behaviour
**Failure:** If `scripts/run-gates.sh`, or anyone, runs `npm run validate:graphscene-schema` from the repository root, then `schemas/validate.mjs` prints its usage line and exits 2, so gate 3's leg `3g` fails and no shipped graph, the new `user_review_branch_statistics` graph included, is checked against the format-6 schema.

Task 17 inserted the new graph into the script's `-d` list with no space after it. The script now holds the single argument `cli/templates/scripts/flows/user_review_branch_statistics.graph.json-d`, followed by `cli/templates/scripts/flows/task_implementation.graph.json` with no `-d` in front of it. The argument parser in `schemas/validate.mjs` rejects that command line.

Confirmed by running it during this review, from the repository root: `npm run --silent validate:graphscene-schema` exited `2` and printed `usage: node schemas/validate.mjs validate -s <schema> -d <file>... | test -s <schema> -d <file>... --invalid`.

`docs/development.md` → **Gate 3** names this script as leg `3g`, and `.claude/context/graphscene.md` → `## What it owns, and what it is not` makes it the check that keeps every graph under `cli/templates/scripts/flows/` valid.

**Fix:** in `package.json` → `scripts` → `validate:graphscene-schema`, put one space between the new graph's path and the next `-d`:

```
-d cli/templates/scripts/flows/user_review_branch_statistics.graph.json -d cli/templates/scripts/flows/task_implementation.graph.json
```

Change nothing else in the script. This fix edits no test file, so it runs no test; gate 3's leg `3g` in the Run gates phase is what confirms it.
