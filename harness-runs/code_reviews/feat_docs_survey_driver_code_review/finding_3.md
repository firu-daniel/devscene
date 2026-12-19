### 3. `validate:graphscene-schema` is refused by its own validator and checks no graph

**File:** root `package.json` (`scripts` → `validate:graphscene-schema`) — "task_docs_survey.graph.json-d"
**Class:** Wrong behaviour
**Failure:** If a maintainer or `scripts/run-gates.sh` leg `3g` runs `npm run validate:graphscene-schema`, then it exits 2 with a usage line and validates no graph.

The branch added the docs-survey graph to this script without a space before the next `-d`:

```
-d cli/templates/scripts/flows/task_docs_survey.graph.json-d cli/templates/scripts/flows/task_branch_statistics.graph.json
```

The shell passes `task_docs_survey.graph.json-d` as one file name, which leaves the branch-statistics path as a second positional argument. `schemas/validate.mjs` → `parseArgs` accepts exactly one, so it refuses the whole command line. The line on `origin/dev` is well formed.

Executed: `npm run validate:graphscene-schema` exits 2 and prints only the `usage: node schemas/validate.mjs validate -s <schema> -d <file>...` line. Both graphs beside the missing space are valid when passed to `schemas/validate.mjs` directly. The whole corrected script was not executed; that it passes is concluded from those two results and from reading `parseArgs`.

**Fix:** in that script, insert the missing space, so the text reads:

```
-d cli/templates/scripts/flows/task_docs_survey.graph.json -d cli/templates/scripts/flows/task_branch_statistics.graph.json
```

Change nothing else on the line. Do not run the gate: the Run gates phase does.
