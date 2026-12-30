### 1. Repair the new graph's entry in the schema validation

**Site:** `package.json` → `scripts` → `validate:graphscene-schema`, at `user_review_interactive_tests.graph.json-d cli/templates/scripts/flows/user_review_run_gates.graph.json`

**Class:** Broken contract
**Failure:** If `scripts/run-gates.sh` runs its leg `3g`, `npm run validate:graphscene-schema`, then `schemas/validate.mjs` prints its usage line and exits `2`, and no graph is validated.

**Problem.** The entry of the new graph has no space before the next `-d`. The shell therefore passes `…/user_review_interactive_tests.graph.json-d` as one file name, and `cli/templates/scripts/flows/user_review_run_gates.graph.json` as a second positional argument. `schemas/validate.mjs` → `parseArgs` accepts exactly one positional, so it refuses the whole command line. Run in this checkout, the script exited `2` with:

```
usage: node schemas/validate.mjs validate -s <schema> -d <file>... | test -s <schema> -d <file>... --invalid
```

A graph under `cli/templates/scripts/flows/` has to be validated against the format-6 schema by this script (`.claude/context/graphscene.md` → `## What this layer owns, and what it is not`, *"The harness's graphs under `cli/templates/scripts/flows/` are validated against it from the repository root"*; `docs/development.md` → **Gate 3**, leg `3g`). As it stands, neither the new graph nor any of the others is.

**Fix.** In `package.json` → `validate:graphscene-schema`, put one space between `user_review_interactive_tests.graph.json` and the `-d` that follows it, so that the line reads:

```
-d cli/templates/scripts/flows/user_review_ui_test_plan.graph.json -d cli/templates/scripts/flows/user_review_interactive_tests.graph.json -d cli/templates/scripts/flows/user_review_run_gates.graph.json
```

Change nothing else in the file.

**Verification.** Read in `package.json`: `graph.json-d` occurs nowhere, and each `-d` of the line has a space on both sides.
