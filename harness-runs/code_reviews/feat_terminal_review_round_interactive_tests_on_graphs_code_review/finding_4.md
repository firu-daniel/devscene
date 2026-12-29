### 4. Name the validated graphs in `schemas/README.md` by their folder

**File:** `schemas/README.md`, the paragraph that opens "A flow graph's shape is not a schema of this directory.", at "it validates the planning graph"

**Problem.** The paragraph lists by name the graphs that `npm run validate:graphscene-schema` validates. The branch added `cli/templates/scripts/flows/user_review_interactive_tests.graph.json` to that script in `package.json` and to the list in `docs/development.md`, but not here. This list was already incomplete: it leaves out thirteen of the task run's graphs, `task_interactive_tests.graph.json` among them. The script covers all 28 graphs under `cli/templates/scripts/flows/`, so naming the folder is true and stays true with the next graph.

**Fix.** In that paragraph, replace everything from "it validates the planning graph" up to and including "and GraphScene's own fixtures." with:

```
it validates every graph under `cli/templates/scripts/flows/`, all of which `init` copies into the adopter's scripts directory, and GraphScene's own fixtures.
```

Keep the first half of that sentence, and "It is checked from the repository root with:" with the command block after it.

**Verification:** `grep -c "graph.json" schemas/README.md` prints `0`, or counts only lines outside this paragraph.
