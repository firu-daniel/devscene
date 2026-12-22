### 1. The new graph is not registered for schema validation, and the malformed entry stops the whole check

**Site:** `package.json` → `scripts` → `validate:graphscene-schema`, at `user_review_clarification_digest.graph.json-d cli/templates/scripts/flows/task_implementation.graph.json`.

**Class:** Broken contract
**Failure:** If the Run gates' leg `3g` runs `npm run validate:graphscene-schema`, then `schemas/validate.mjs` prints its usage line and exits 2, so the leg fails and no flow graph is validated.

**Problem.** `.claude/context/graphscene.md` → `## What this layer owns, and what it is not` states that the harness's graphs under `cli/templates/scripts/flows/` are validated against the format-6 schema from the repository root, through `package.json` → `validate:graphscene-schema`. A new graph there therefore owes a working `-d` entry in that script.

The entry added for `user_review_clarification_digest.graph.json` has no space before the next `-d`. Two things follow:

- The new graph's argument becomes the path `cli/templates/scripts/flows/user_review_clarification_digest.graph.json-d`, which does not exist.
- The next graph's path, `task_implementation.graph.json`, becomes a second positional argument. `parseArgs` accepts exactly one, so it rejects the whole call.

Confirmed in this review: the script printed `usage: node schemas/validate.mjs validate -s <schema> -d <file>... | test -s <schema> -d <file>... --invalid` and exited 2. `docs/development.md` and `schemas/README.md` already say the new graph is validated.

**Fix.** In `package.json` → `validate:graphscene-schema`, insert one space, so that

`user_review_clarification_digest.graph.json-d cli/templates/scripts/flows/task_implementation.graph.json`

reads

`user_review_clarification_digest.graph.json -d cli/templates/scripts/flows/task_implementation.graph.json`

Change nothing else in the script.

**Verification:**

- `git grep -n "graph.json-d" -- package.json` prints nothing.
- `jq empty package.json` exits zero.
