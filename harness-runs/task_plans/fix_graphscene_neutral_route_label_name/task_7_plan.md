### Task 7 — Update the self-adopted copies and the root documentation

**Goal:** This repository's own copies of the shipped graphs and walker match the templates, and the root documentation states graph format 7, walk-state version 4 and the `milestone` key.

**Depends on:** Task 3, which edited the templates copied here, and Tasks 2, 5 and 6, whose finished state this task documents: a route's optional key is `milestone`; the walk lists it as a `MilestonePassage`, saved as `{"kind": "milestone", "name": <label>}`; and a graph of an earlier format and a saved walk of an earlier version are refused.

**What stays as it is.** The research documents under `docs/*-research/`, `docs/converging-plan-reviews.md` and the existing dated entries of `docs/flow-graph-walker.md` record what was true on their dates. `.claude/context/graphscene.md` is a conventions document and is not edited here.

### Targets

- `scripts/flows/*.graph.json`, `scripts/flow-walker.sh`
- `scripts/run-gates.sh`
- `docs/flow-graph-walker.md`, `docs/development.md`, `docs/instruction-files.md`
- `schemas/README.md`, `ROADMAP.md`

**Work:**

- [ ] Copy every `cli/templates/scripts/flows/*.graph.json` over its namesake in `scripts/flows/`, and `cli/templates/scripts/flow-walker.sh` over `scripts/flow-walker.sh`, byte for byte, keeping the script's mode. `scripts/python/` holds links to the packages and needs nothing.
- [ ] `docs/flow-graph-walker.md`: after the last dated entry of `### Format 4 — the graph declares its vocabulary, and format 3 is generated from it`, add one in the same form for this branch, `fix_graphscene_neutral_route_label_name`. It says that the format is 7, because the key set changed: a route's label is the key `milestone`, which GraphScene lists among the next step's passages and does not interpret. It says that the walk-state document is version 4, with an earlier one refused and never migrated. It says that the planning graph's milestones hold DevScene's ledger entry ids, which the flow host reads, and that `flow-walker.sh` still prints them as `ledger: <id>`. In "The loop's shape and routes", "GraphScene format 6" becomes "GraphScene format 7".
- [ ] `docs/development.md`: "format 6" and "format-6" become 7 wherever Gate 3 and Gate 13 state the current format. `scripts/run-gates.sh`: the labels of legs `3g` and `3h` say `format-7`; nothing else in the script changes.
- [ ] `docs/instruction-files.md`: in the `devscene-flow-host/tests/core_agreement.py` row, "the graphs' `ledger` values" becomes "the graphs' `milestone` values". `schemas/README.md`: "format 6" becomes "format 7".
- [ ] `ROADMAP.md`, the GraphScene row: "format 6" and "format-6" become 7, and "walk-state version 3's `call` action" becomes "the walk-state document's `call` action", since a version number there goes stale at every raise.

**Verification:**

- `diff -r cli/templates/scripts/flows scripts/flows` and `diff cli/templates/scripts/flow-walker.sh scripts/flow-walker.sh` both print nothing.
- `git grep -nE 'format-6|[Ff]ormat 6' -- '*.md' '*.sh' ':!harness-runs' ':!examples' ':!docs/*-research/*'` prints only `.claude/context/graphscene.md` and the earlier dated entries of `docs/flow-graph-walker.md`, if any.
- The story's search for the old names, `git grep -nE 'LedgerPassage|"ledger":' -- '*.md' '*.json' ':!harness-runs' ':!examples' ':!docs/*-research/*'`, prints nothing.
